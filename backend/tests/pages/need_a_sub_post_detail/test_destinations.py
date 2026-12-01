"""F22 destinations exposed by Inbox after post visibility or chat-window changes."""

from datetime import UTC, timedelta

import pytest

from backend.tests.factories import make_notification

from .conftest import set_season, snapshot


@pytest.mark.page("F22", 11)
@pytest.mark.page("F25", 6)
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
@pytest.mark.parametrize("kind", ["sub_request_confirmed", "sub_chat_message"])
def test_61_inbox_disables_hidden_post_destinations(case, viewer, kind):
    c = case
    c.seeded(user=c.player)
    chat = c.chat()
    recipient = c.owner if viewer == "owner" else c.player
    notice = make_notification(
        c.db,
        user=recipient,
        sub_post=c.post,
        notification_type=kind,
        event_at=c.clock.now,
        **(
            {"related_sub_post_chat_id": chat["id"]}
            if kind == "sub_chat_message"
            else {}
        ),
    )
    c.post.public_visibility_status = "hidden"
    c.db.commit()
    before = snapshot(c.db)
    response = c.client.get("/inbox/game-activity", headers=c.headers(recipient))
    assert response.status_code == 200, response.text
    item = next(
        item for item in response.json()["items"] if item["source_id"] == str(notice.id)
    )
    assert item["title"] == notice.title
    assert item["message"] == notice.body
    assert item["action"] == {
        "key": "view_sub_post",
        "label": "View post",
        "path": None,
        "disabled": True,
        "disabled_reason": "This Need a Sub post is no longer available.",
        "state": None,
    }
    assert c.client.get(c.base, headers=c.headers(recipient)).status_code == 404
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 16)
@pytest.mark.page("F25", 5, 6)
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
@pytest.mark.parametrize("season", ["summer", "spring-forward", "fall-back"])
@pytest.mark.parametrize("microseconds", [-1, 0, 1])
def test_62_inbox_chat_uses_elapsed_day_boundary(case, viewer, season, microseconds):
    c = case
    c.seeded(user=c.player)
    chat = c.chat()
    recipient = c.owner if viewer == "owner" else c.player
    end = set_season(c, season)
    notice = make_notification(
        c.db,
        user=recipient,
        sub_post=c.post,
        notification_type="sub_chat_message",
        event_at=end,
        related_sub_post_chat_id=chat["id"],
    )
    c.db.commit()
    c.db.expire_all()
    c.clock.move_to(
        end.astimezone(UTC) + timedelta(hours=24, microseconds=microseconds)
    )
    before = snapshot(c.db)
    response = c.client.get("/inbox/game-activity", headers=c.headers(recipient))
    assert response.status_code == 200, response.text
    item = next(
        item for item in response.json()["items"] if item["source_id"] == str(notice.id)
    )
    closed = microseconds > 0
    assert item["action"] == {
        "key": "view_sub_post",
        "label": "View post",
        "path": None if closed else c.base,
        "disabled": closed,
        "disabled_reason": "This Need a Sub chat is closed." if closed else None,
        "state": None,
    }
    assert snapshot(c.db) == before
