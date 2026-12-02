"""F24 actors, real publication/request setup, and business snapshots."""

import uuid
from copy import deepcopy
from datetime import date, timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy import select


def snapshot(db):
    from backend import models

    db.flush()
    return {
        name: db.execute(
            select(getattr(models, name).__table__).order_by(getattr(models, name).id)
        ).all()
        for name in (
            "SubPost",
            "SubPostPosition",
            "SubPostRequest",
            "SubPostRequestStatusHistory",
            "SubPostStatusHistory",
            "Notification",
            "DurableJob",
        )
    }


@pytest.fixture
def case(db, client, firebase, clock, monkeypatch):
    from backend import models
    from backend.tests.factories import make_user

    monkeypatch.setattr(client._transport, "raise_server_exceptions", False)
    owner = make_user(db, date_of_birth=date(1990, 1, 1))

    def user(**kw):
        return make_user(db, date_of_birth=date(1990, 1, 1), **kw)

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
        "subs_needed": 4,
        "price_due_at_venue_cents": 800,
        "currency": "USD",
        "notes": "Bring a dark shirt.",
        "positions": [
            {
                "position_label": "field_player",
                "player_group": "open",
                "spots_needed": 3,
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

    def publish(actor=owner, **values):
        result = client.post(
            "/need-a-sub/posts",
            headers=firebase.sign_in(actor),
            json={**body, **values},
        )
        assert result.status_code == 201, result.text
        return result.json()

    created = publish()
    post = db.get(models.SubPost, uuid.UUID(created["id"]))
    url = f"/need-a-sub/posts/{post.id}"

    def patch(payload, actor=owner, **claims):
        return client.patch(
            url,
            headers=firebase.sign_in(actor, **claims) if actor else {},
            json=payload,
        )

    def request(status="pending", need=0):
        actor = user()
        result = client.post(
            url + "/requests",
            headers=firebase.sign_in(actor),
            json={"sub_post_position_id": created["positions"][need]["id"]},
        )
        assert result.status_code == 201, result.text
        row = db.get(models.SubPostRequest, uuid.UUID(result.json()["id"]))
        if status == "confirmed":
            result = client.patch(
                f"/need-a-sub/requests/{row.id}/accept",
                headers=firebase.sign_in(owner),
                json={},
            )
            assert result.status_code == 200, result.text
        elif status == "declined":
            result = client.patch(
                f"/need-a-sub/requests/{row.id}/decline",
                headers=firebase.sign_in(owner),
                json={},
            )
            assert result.status_code == 200, result.text
        elif status not in {"pending", "sub_waitlist"}:
            from backend.services.need_a_sub_lifecycle_service import (
                change_request_status,
            )

            change_request_status(db, row, status, owner.id, "owner", None, clock.now)
            db.commit()
        db.refresh(row)
        assert row.request_status == status, row.request_status
        return row

    def positions():
        return deepcopy(body["positions"])

    return SimpleNamespace(
        db=db,
        client=client,
        firebase=firebase,
        clock=clock,
        owner=owner,
        user=user,
        body=body,
        created=created,
        post=post,
        url=url,
        patch=patch,
        request=request,
        positions=positions,
        publish=publish,
    )


def rejected(c, payload, code, detail=None, actor="owner", **claims):
    before = snapshot(c.db)
    response = c.patch(payload, actor=c.owner if actor == "owner" else actor, **claims)
    assert response.status_code == code, response.text
    if detail:
        assert response.json()["detail"] == detail
    assert snapshot(c.db) == before
    return response
