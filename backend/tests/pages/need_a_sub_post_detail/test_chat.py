"""F22 chat membership, message boundaries, and read receipts."""

import uuid
from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import SubPostChatMessage, SubPostChatRead
from backend.tests.factories import make_user

from .conftest import notices, snapshot


@pytest.mark.page("F22", 9, 23)
@pytest.mark.parametrize("suspended", [False, True])
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
@pytest.mark.parametrize("post_status", ["active", "completed", "expired"])
def test_41_owner_and_confirmed_sub_can_open_existing_chat(
    case, suspended, viewer, post_status
):
    c = case
    c.seeded(user=c.player)
    if post_status != "active":
        from backend.services.need_a_sub_lifecycle_service import (
            expire_due_posts_and_requests,
        )

        if post_status == "completed":
            c.seeded(user=make_user(c.db), need=1)
        c.clock.move_to(c.post.ends_at + timedelta(hours=1))
        expire_due_posts_and_requests(c.db)
        c.db.refresh(c.post)
    assert c.post.post_status == post_status
    chat = c.chat()
    user = c.owner if viewer == "owner" else c.player
    if suspended:
        user.account_status = "suspended"
        c.db.commit()
    r = c.client.get(c.base + "/chat", headers=c.headers(user))
    assert r.status_code == 200, r.text
    assert r.json()["id"] == chat["id"]
    r = c.client.post(c.base + "/chat", headers=c.headers(user), json={})
    assert r.status_code == 200 and r.json()["id"] == chat["id"]


@pytest.mark.page("F22", 15)
@pytest.mark.parametrize(
    "status",
    [
        None,
        "pending",
        "sub_waitlist",
        "declined",
        "canceled_by_player",
        "canceled_by_owner",
        "expired",
        "no_show_reported",
        "closed_by_admin",
        "guest",
    ],
)
@pytest.mark.parametrize("action", ["read", "send"])
def test_42_nonmembers_cannot_disclose_or_send_chat(case, status, action):
    c = case
    chat = c.chat()
    if status not in {None, "guest"}:
        c.seeded(status, user=c.player)
    before = snapshot(c.db)
    headers = {} if status == "guest" else c.headers()
    r = (
        c.client.get(c.base + "/chat/messages", headers=headers)
        if action == "read"
        else c.client.post(
            c.base + "/chat/messages",
            headers=headers,
            json={"chat_id": chat["id"], "message_body": "hello"},
        )
    )
    assert r.status_code == (401 if status == "guest" else 403)
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 16)
@pytest.mark.parametrize("reason", ["cancelled", "removed", "membership"])
@pytest.mark.parametrize("action", ["read", "send"])
def test_43_revocation_closes_chat_reads_and_sends(case, reason, action):
    c = case
    row = c.seeded(user=c.player)
    chat = c.chat()
    if reason == "membership":
        c.action(row, "cancel-by-owner")
    else:
        c.post.post_status = reason
        if reason == "cancelled":
            c.post.canceled_at = c.clock.now
            c.post.canceled_by_user_id = c.owner.id
        else:
            c.post.removed_at = c.clock.now
            c.post.removed_by_user_id = c.owner.id
        c.db.commit()
    before = snapshot(c.db)
    r = (
        c.client.get(c.base + "/chat/messages", headers=c.headers())
        if action == "read"
        else c.send(chat["id"], user=c.player)
    )
    assert r.status_code == 403
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 9)
def test_44_message_pages_keep_equal_time_messages_in_stable_order(case):
    c = case
    chat = c.chat()
    for i in range(56):
        r = c.send(chat["id"], text=f"Message {i}")
        assert r.status_code == 201, r.text
        c.clock.advance(timedelta(seconds=13))
    rows = c.db.scalars(
        select(SubPostChatMessage).where(
            SubPostChatMessage.chat_id == uuid.UUID(chat["id"])
        )
    ).all()
    for row in rows:
        row.created_at = c.clock.now
    c.db.commit()
    first = c.client.get(c.base + "/chat/messages", headers=c.headers(c.owner))
    assert first.status_code == 200
    assert len(first.json()) == 50
    older = c.client.get(
        c.base + "/chat/messages",
        headers=c.headers(c.owner),
        params={"before_message_id": first.json()[0]["id"]},
    )
    assert older.status_code == 200
    expected = [str(row.id) for row in sorted(rows, key=lambda v: (v.created_at, v.id))]
    assert [v["id"] for v in older.json() + first.json()] == expected


@pytest.mark.page("F22", 9)
def test_45_valid_chat_message_is_saved_with_sender(case):
    c = case
    chat = c.chat()
    r = c.send(chat["id"])
    assert r.status_code == 201, r.text
    row = c.db.get(SubPostChatMessage, uuid.UUID(r.json()["id"]))
    assert (row.sender_user_id, row.chat_id, row.message_body, row.message_type) == (
        c.owner.id,
        uuid.UUID(chat["id"]),
        "See you at the field",
        "text",
    )
    assert (
        r.json()["sender_display_name_snapshot"]
        and r.json()["message_body"] == row.message_body
    )


@pytest.mark.page("F22", 9)
def test_46_message_notifies_only_other_current_members(case):
    c = case
    c.seeded(user=c.player)
    excluded = make_user(c.db)
    c.seeded("pending", user=excluded)
    chat = c.chat()
    r = c.send(chat["id"])
    assert r.status_code == 201
    chat_notices = notices(c, kind="sub_chat_message")
    assert [n.user_id for n in chat_notices] == [c.player.id]
    assert (
        chat_notices[0].related_sub_post_id == c.post.id and not chat_notices[0].is_read
    )


@pytest.mark.page("F22", 9)
def test_47_explicit_read_clears_only_that_users_unread_state(case):
    c = case
    c.seeded(user=c.player)
    other = make_user(c.db)
    c.seeded(user=other, need=1)
    chat = c.chat()
    assert c.send(chat["id"]).status_code == 201
    r = c.client.post(c.base + "/chat/read", headers=c.headers(), json={})
    assert r.status_code == 200 and r.json()["unread_count"] == 0
    receipt = c.db.scalar(
        select(SubPostChatRead).where(
            SubPostChatRead.chat_id == uuid.UUID(chat["id"]),
            SubPostChatRead.user_id == c.player.id,
        )
    )
    assert receipt is not None and receipt.last_read_message_id is not None
    assert all(n.is_read for n in notices(c, c.player, "sub_chat_message"))
    assert not any(n.is_read for n in notices(c, other, "sub_chat_message"))


@pytest.mark.page("F22", 17)
@pytest.mark.parametrize("text,status", [("", 400), ("   ", 400), ("a" * 301, 422)])
def test_48_invalid_chat_text_does_not_create_message(case, text, status):
    c = case
    chat = c.chat()
    before = snapshot(c.db)
    assert c.send(chat["id"], text=text).status_code == status
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 17)
def test_49_sixth_message_is_refused_until_rate_window_passes(case):
    c = case
    chat = c.chat()
    for i in range(5):
        assert c.send(chat["id"], text=f"Plan {i}").status_code == 201
    before = snapshot(c.db)
    assert c.send(chat["id"], text="sixth").status_code == 429
    assert snapshot(c.db) == before
    c.clock.advance(timedelta(minutes=1, microseconds=1))
    r = c.send(chat["id"], text="after the window")
    assert r.status_code == 201
    assert (
        c.db.get(SubPostChatMessage, uuid.UUID(r.json()["id"])).message_body
        == "after the window"
    )


@pytest.mark.page("F22", 17)
def test_50_visible_message_cap_allows_200_and_refuses_201(case):
    c = case
    chat = c.chat()
    for i in range(200):
        r = c.send(chat["id"], text=f"Team coordination {i}")
        assert r.status_code == 201, r.text
        c.clock.advance(timedelta(seconds=13))
    before = snapshot(c.db)
    assert c.send(chat["id"], text="over the cap").status_code == 400
    assert snapshot(c.db) == before
    assert len(c.db.scalars(select(SubPostChatMessage)).all()) == 200


@pytest.mark.page("F22", 17)
def test_51_mismatched_chat_does_not_create_messages(case):
    c = case
    c.chat()
    before = snapshot(c.db)
    assert c.send(uuid.uuid4()).status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 9, 18)
@pytest.mark.parametrize(
    "path",
    [
        "detail",
        "my-requests",
        "requests",
        "chat",
        "messages",
        "admin-list",
        "admin-post",
        "admin-request",
        "admin-activity",
    ],
)
def test_52_get_requests_leave_business_data_and_read_state_unchanged(case, path):
    c = case
    c.seeded(user=c.player)
    reply = c.request(make_user(c.db), need=1)
    assert reply.status_code == 201
    pending_id = uuid.UUID(reply.json()["id"])
    chat = c.chat()
    assert c.send(chat["id"]).status_code == 201
    c.clock.move_to(c.post.starts_at + timedelta(seconds=1))
    admin = make_user(c.db, role="admin")
    if path == "admin-activity":
        # This unchanged caller consumes the worker's persisted lifecycle result.
        from backend.services.need_a_sub_lifecycle_service import (
            expire_due_posts_and_requests,
        )

        expire_due_posts_and_requests(c.db)
    before = snapshot(c.db)
    if path.startswith("admin-"):
        from backend.services.admin_need_a_sub_service import (
            get_admin_need_a_sub_post_detail,
            get_admin_need_a_sub_request_detail,
            list_admin_need_a_sub_posts,
        )

        if path == "admin-list":
            posts, total, _, _ = list_admin_need_a_sub_posts(
                c.db, viewer_user=admin, view="expired"
            )
            assert total == 1 and [(row.id, row.post_status) for row in posts] == [
                (c.post.id, "expired")
            ]
        elif path == "admin-post":
            result = get_admin_need_a_sub_post_detail(
                c.db, post_id=c.post.id, viewer_user=admin
            )
            assert result.post.post_status == "expired"
            assert (
                next(
                    row for row in result.requests if row.id == pending_id
                ).request_status
                == "expired"
            )
        elif path == "admin-request":
            result = get_admin_need_a_sub_request_detail(
                c.db, request_id=pending_id, viewer_user=admin
            )
            assert (result.post.post_status, result.request.request_status) == (
                "expired",
                "expired",
            )
        else:
            from backend.services.admin_user_service import (
                get_admin_user_need_a_sub_activity,
            )

            result = get_admin_user_need_a_sub_activity(
                c.db, user_id=c.owner.id, limit=50
            )
            assert [(row.post_id, row.post_status) for row in result.items] == [
                (c.post.id, "expired")
            ]
    else:
        url = {
            "detail": c.base,
            "my-requests": "/need-a-sub/my-requests",
            "requests": c.base + "/requests",
            "chat": c.base + "/chat",
            "messages": c.base + "/chat/messages",
        }[path]
        response = c.client.get(
            url,
            headers=c.headers(c.owner if path in {"detail", "requests"} else c.player),
        )
        assert response.status_code == 200, response.text
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 16)
@pytest.mark.parametrize("season", ["summer", "spring-forward", "fall-back"])
@pytest.mark.parametrize("microseconds,expected", [(-1, 200), (0, 200), (1, 403)])
def test_59_chat_uses_exact_elapsed_day_across_dst(
    case, season, microseconds, expected
):
    from datetime import UTC

    from .conftest import set_season

    c = case
    c.chat()
    end = set_season(c, season)
    c.clock.move_to(
        end.astimezone(UTC) + timedelta(hours=24, microseconds=microseconds)
    )
    before = snapshot(c.db)
    reply = c.client.get(c.base + "/chat/messages", headers=c.headers(c.owner))
    assert reply.status_code == expected, reply.text
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 16)
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
@pytest.mark.parametrize("season", ["summer", "spring-forward", "fall-back"])
def test_63_chat_send_after_deadline_changes_nothing(case, viewer, season):
    from datetime import UTC

    from .conftest import set_season

    c = case
    c.seeded(user=c.player)
    chat = c.chat()
    end = set_season(c, season)
    c.clock.move_to(end.astimezone(UTC) + timedelta(hours=24, microseconds=1))
    before = snapshot(c.db)
    reply = c.send(chat["id"], user=c.owner if viewer == "owner" else c.player)
    assert reply.status_code == 403, reply.text
    assert reply.json()["message"] == "This Need a Sub chat is closed."
    assert snapshot(c.db) == before
