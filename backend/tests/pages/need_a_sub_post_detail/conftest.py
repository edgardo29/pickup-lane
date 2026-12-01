"""F22 post workflows, actors, and business-state snapshots."""

import uuid
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select, text

from backend import models
from backend.services.need_a_sub_lifecycle_service import add_request_status_history
from backend.tests.factories import make_sub_post_request, make_user

BUSINESS_MODELS = tuple(
    getattr(models, name)
    for name in (
        "SubPost",
        "SubPostPosition",
        "SubPostStatusHistory",
        "SubPostRequest",
        "SubPostRequestStatusHistory",
        "SubPostChat",
        "SubPostChatMessage",
        "SubPostChatRead",
        "Notification",
        "DurableJob",
    )
)


def snapshot(db):
    db.flush()
    return {
        m.__name__: db.execute(select(m.__table__).order_by(m.id)).all()
        for m in BUSINESS_MODELS
    }


def build_case(db, client, firebase, clock):
    owner = make_user(db, date_of_birth=date(1990, 1, 1))
    player = make_user(db, date_of_birth=date(1990, 1, 1))

    def headers(user=player, **claims):
        return firebase.sign_in(user, **claims)

    starts = clock.now + timedelta(days=2)
    body = {
        "sport_type": "soccer",
        "format_label": "7v7",
        "environment_type": "outdoor",
        "skill_level": "intermediate",
        "game_player_group": "coed",
        "timezone": "America/Chicago",
        "starts_at": starts.isoformat(),
        "ends_at": (starts + timedelta(hours=2)).isoformat(),
        "location_name": "Harrison Park",
        "address_line_1": "1824 S Wood St",
        "city": "Chicago",
        "state": "IL",
        "postal_code": "60608",
        "country_code": "US",
        "subs_needed": 2,
        "price_due_at_venue_cents": 800,
        "currency": "USD",
        "notes": "Bring a dark shirt.",
        "positions": [
            {
                "position_label": "field_player",
                "player_group": "open",
                "spots_needed": 1,
                "sort_order": 0,
            },
            {
                "position_label": "goalkeeper",
                "player_group": "open",
                "spots_needed": 1,
                "sort_order": 1,
            },
        ],
    }
    result = client.post("/need-a-sub/posts", headers=headers(owner), json=body)
    assert result.status_code == 201, result.text
    post = db.get(models.SubPost, uuid.UUID(result.json()["id"]))
    positions = db.scalars(
        select(models.SubPostPosition)
        .where(models.SubPostPosition.sub_post_id == post.id)
        .order_by(models.SubPostPosition.sort_order)
    ).all()
    base = f"/need-a-sub/posts/{post.id}"

    def request(user=player, need=0):
        return client.post(
            base + "/requests",
            headers=headers(user),
            json={"sub_post_position_id": str(positions[need].id)},
        )

    def seeded(status="confirmed", user=None, need=0, **values):
        user = user or make_user(db)
        row = make_sub_post_request(
            db,
            post=post,
            requester=user,
            request_status=status,
            sub_post_position_id=positions[need].id,
            **values,
        )
        add_request_status_history(db, row, None, status, owner.id, "owner")
        db.commit()
        return row

    def action(row, kind, user=owner):
        return client.patch(
            f"/need-a-sub/requests/{row.id}/{kind}", headers=headers(user), json={}
        )

    def chat(user=owner):
        response = client.post(base + "/chat", headers=headers(user), json={})
        assert response.status_code == 200, response.text
        return response.json()

    def send(chat_id, text="See you at the field", user=owner):
        response = client.post(
            base + "/chat/messages",
            headers=headers(user),
            json={"chat_id": str(chat_id), "message_body": text},
        )
        if response.status_code == 201:
            # PostgreSQL now() is fixed at transaction start; make message time
            # explicit so controlled rate-window and paging checks see the clock.
            row = db.get(models.SubPostChatMessage, uuid.UUID(response.json()["id"]))
            row.created_at = clock.now
            row.updated_at = clock.now
            db.commit()
        return response

    return SimpleNamespace(
        db=db,
        client=client,
        firebase=firebase,
        clock=clock,
        owner=owner,
        body=body,
        player=player,
        post=post,
        positions=positions,
        base=base,
        headers=headers,
        request=request,
        seeded=seeded,
        action=action,
        chat=chat,
        send=send,
    )


def notices(c, user=None, kind=None):
    query = select(models.Notification).where(
        models.Notification.related_sub_post_id == c.post.id
    )
    if user:
        query = query.where(models.Notification.user_id == user.id)
    if kind:
        query = query.where(models.Notification.notification_type == kind)
    return c.db.scalars(query).all()


@pytest.fixture
def case(db, client, firebase, clock):
    return build_case(db, client, firebase, clock)


def set_season(c, season):
    end = datetime.fromisoformat(
        {
            "summer": "2026-06-18T01:00:00+00:00",
            "spring-forward": "2026-03-08T07:30:00+00:00",
            "fall-back": "2026-11-01T06:30:00+00:00",
        }[season]
    ).astimezone(ZoneInfo("America/Chicago"))
    c.post.starts_at = end.astimezone(UTC) - timedelta(hours=2)
    c.post.expires_at = c.post.starts_at
    c.post.ends_at = end
    c.db.commit()
    c.db.execute(text("SET LOCAL TIME ZONE 'America/Chicago'"))
    c.db.expire_all()
    assert c.post.ends_at.tzinfo == ZoneInfo("America/Chicago")
    return end
