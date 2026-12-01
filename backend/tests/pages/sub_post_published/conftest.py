"""F23 publication setup and snapshots of state that an informational read must preserve."""

import uuid
from datetime import date, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import select


def snapshot(db):
    from backend import models

    db.flush()
    return {
        name: db.execute(select(model.__table__).order_by(model.id)).all()
        for name in (
            "User",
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
        if (model := getattr(models, name))
    }


@pytest.fixture
def publication(db, client, firebase, clock):
    from backend import models
    from backend.services.need_a_sub_lifecycle_service import (
        expire_due_posts_and_requests,
    )
    from backend.tests.factories import make_user

    owner = make_user(db, date_of_birth=date(1990, 1, 1))
    player = make_user(db, date_of_birth=date(1990, 1, 1))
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
                "spots_needed": 2,
                "sort_order": 0,
            }
        ],
    }
    created = client.post(
        "/need-a-sub/posts", headers=firebase.sign_in(owner), json=body
    )
    assert created.status_code == 201, created.text
    data = created.json()
    post = db.get(models.SubPost, uuid.UUID(data["id"]))
    base = f"/need-a-sub/posts/{post.id}"

    def confirm(user):
        request = client.post(
            base + "/requests",
            headers=firebase.sign_in(user),
            json={"sub_post_position_id": data["positions"][0]["id"]},
        )
        assert request.status_code == 201, request.text
        accepted = client.patch(
            f"/need-a-sub/requests/{request.json()['id']}/accept",
            headers=firebase.sign_in(owner),
            json={},
        )
        assert accepted.status_code == 200, accepted.text

    def status(value):
        if value in {"completed", "expired"}:
            confirm(player)
            if value == "completed":
                confirm(make_user(db, date_of_birth=date(1990, 1, 1)))
            clock.move_to(starts)
            expire_due_posts_and_requests(db, sub_post_id=post.id)
            db.refresh(post)
            assert post.post_status == value
        elif value == "cancelled":
            result = client.patch(
                base + "/cancel", headers=firebase.sign_in(owner), json={}
            )
            assert result.status_code == 200, result.text
        elif value == "removed":
            # An already moderated historical post, with the model's required actor/time.
            admin = make_user(db, role="admin")
            post.post_status = "removed"
            post.removed_at = clock.now
            post.removed_by_user_id = admin.id
            db.commit()

    return SimpleNamespace(
        db=db,
        client=client,
        firebase=firebase,
        clock=clock,
        owner=owner,
        player=player,
        post=post,
        base=base,
        created=data,
        status=status,
    )
