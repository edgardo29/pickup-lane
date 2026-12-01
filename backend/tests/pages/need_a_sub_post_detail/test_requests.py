"""F22 request state, capacity, owner review, and side effects."""

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from sqlalchemy import select

from backend.models import Payment, SubPostRequest, SubPostRequestStatusHistory
from backend.tests.factories import make_sub_post, make_sub_post_request, make_user

from .conftest import build_case, notices, snapshot


@pytest.mark.page("F22", 2)
def test_08_counts_separate_pending_review_holds_from_confirmations(case):
    c = case
    c.seeded("pending")
    c.seeded("confirmed", need=1)
    r = c.client.get(c.base, headers=c.headers(c.owner))
    assert r.status_code == 200
    assert [
        (p["pending_count"], p["confirmed_count"]) for p in r.json()["positions"]
    ] == [(1, 0), (0, 1)]
    assert (r.json()["pending_count"], r.json()["confirmed_count"]) == (1, 1)


@pytest.mark.page("F22", 3)
def test_09_free_need_creates_one_pending_request_and_history(case):
    c = case
    r = c.request()
    assert r.status_code == 201, r.text
    row = c.db.get(SubPostRequest, uuid.UUID(r.json()["id"]))
    assert (row.request_status, row.requester_user_id, row.sub_post_position_id) == (
        "pending",
        c.player.id,
        c.positions[0].id,
    )
    history = c.db.scalars(
        select(SubPostRequestStatusHistory).where(
            SubPostRequestStatusHistory.sub_post_request_id == row.id
        )
    ).all()
    assert [(h.old_status, h.new_status) for h in history] == [(None, "pending")]


@pytest.mark.page("F22", 3)
def test_10_pending_request_notifies_only_its_owner(case):
    c = case
    r = c.request()
    assert r.status_code == 201
    found_notices = notices(c, kind="sub_request_received")
    assert len(found_notices) == 1
    notice = found_notices[0]
    assert (notice.user_id, notice.related_sub_post_request_id, notice.is_read) == (
        c.owner.id,
        uuid.UUID(r.json()["id"]),
        False,
    )


@pytest.mark.page("F22", 4)
def test_11_full_need_creates_its_waitlist_entry(case):
    c = case
    c.seeded("pending")
    r = c.request()
    assert r.status_code == 201
    row = c.db.get(SubPostRequest, uuid.UUID(r.json()["id"]))
    assert row.request_status == "sub_waitlist" and row.sub_waitlisted_at is not None
    assert row.sub_post_position_id == c.positions[0].id


@pytest.mark.page("F22", 4)
def test_12_waitlist_position_uses_need_and_stable_equal_time_order(case):
    c = case
    c.seeded("pending")
    c.seeded("sub_waitlist", id=uuid.UUID(int=1), created_at=c.clock.now)
    target = c.seeded(
        "sub_waitlist", user=c.player, id=uuid.UUID(int=2), created_at=c.clock.now
    )
    c.seeded(
        "sub_waitlist",
        need=1,
        id=uuid.UUID(int=3),
        created_at=c.clock.now - timedelta(seconds=1),
    )
    r = c.client.get(
        "/need-a-sub/my-requests",
        headers=c.headers(),
        params={"sub_post_id": str(c.post.id)},
    )
    assert r.status_code == 200
    assert [(v["id"], v["waitlist_ahead_count"]) for v in r.json()] == [
        (str(target.id), 1)
    ]


@pytest.mark.page("F22", 12)
def test_13_twenty_five_waiting_requests_close_the_waitlist(case):
    c = case
    c.seeded("pending")
    for _ in range(25):
        c.seeded("sub_waitlist", need=1)
    before = snapshot(c.db)
    r = c.request()
    assert r.status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 12)
def test_14_waitlist_cap_does_not_block_a_free_need(case):
    c = case
    for _ in range(25):
        c.seeded("sub_waitlist", need=1)
    r = c.request()
    assert r.status_code == 201
    assert (
        c.db.get(SubPostRequest, uuid.UUID(r.json()["id"])).request_status == "pending"
    )


@pytest.mark.page("F22", 5)
@pytest.mark.parametrize("status", ["pending", "confirmed", "sub_waitlist"])
def test_15_existing_active_request_blocks_second_request(case, status):
    c = case
    c.seeded(status, user=c.player)
    before = snapshot(c.db)
    assert c.request(need=1).status_code == 409
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 7)
def test_16_owner_cannot_request_their_post(case):
    c = case
    before = snapshot(c.db)
    assert c.request(c.owner).status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 13)
def test_17_foreign_need_does_not_change_either_post(case):
    c = case
    other = make_sub_post(c.db, owner=make_user(c.db), starts_at=c.post.starts_at)
    from backend.models import SubPostPosition

    need = c.db.scalar(
        select(SubPostPosition).where(SubPostPosition.sub_post_id == other.id)
    )
    before = snapshot(c.db)
    r = c.client.post(
        c.base + "/requests",
        headers=c.headers(),
        json={"sub_post_position_id": str(need.id)},
    )
    assert r.status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 5)
def test_18_current_request_is_private_and_scoped_to_this_post(case):
    c = case
    target = c.seeded(user=c.player, created_at=c.clock.now - timedelta(days=2))
    for _ in range(51):
        post = make_sub_post(c.db, owner=make_user(c.db), starts_at=c.post.starts_at)
        make_sub_post_request(c.db, post=post, requester=c.player)
    c.seeded("pending")
    r = c.client.get(
        "/need-a-sub/my-requests",
        headers=c.headers(),
        params={"sub_post_id": str(c.post.id)},
    )
    assert r.status_code == 200
    assert [v["id"] for v in r.json()] == [str(target.id)]


@pytest.mark.page("F22", 7, 8)
def test_19_owner_reads_all_active_requests_without_old_terminal_rows(case):
    c = case
    for _ in range(51):
        c.seeded("declined", created_at=c.clock.now - timedelta(days=1))
    target = c.seeded("pending")
    r = c.client.get(
        c.base + "/requests", headers=c.headers(c.owner), params={"active_only": "true"}
    )
    assert r.status_code == 200
    assert [v["id"] for v in r.json()] == [str(target.id)]
    before = snapshot(c.db)
    assert c.client.get(c.base + "/requests", headers=c.headers()).status_code == 403
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 6)
@pytest.mark.parametrize("status", ["pending", "confirmed", "sub_waitlist"])
def test_20_withdrawal_ends_only_the_players_request(case, status):
    c = case
    row = c.seeded(status, user=c.player)
    other = c.seeded("pending", need=1)
    r = c.action(row, "cancel", c.player)
    assert r.status_code == 200
    c.db.refresh(row)
    c.db.refresh(other)
    assert row.request_status == "canceled_by_player" and row.canceled_at is not None
    assert other.request_status == "pending"


@pytest.mark.page("F22", 6)
def test_21_pending_withdrawal_resolves_owner_review_notice(case):
    c = case
    r = c.request()
    assert r.status_code == 201
    row = c.db.get(SubPostRequest, uuid.UUID(r.json()["id"]))
    assert c.action(row, "cancel", c.player).status_code == 200
    found_notices = notices(c, c.owner, "sub_request_received")
    assert len(found_notices) == 1
    notice = found_notices[0]
    c.db.refresh(notice)
    assert notice.is_read and notice.read_at is not None


@pytest.mark.page("F22", 6)
def test_22_confirmed_withdrawal_ends_chat_and_notifies_owner(case):
    c = case
    row = c.seeded(user=c.player)
    c.chat()
    assert c.action(row, "cancel", c.player).status_code == 200
    c.db.refresh(row)
    assert row.request_status == "canceled_by_player"
    assert c.client.get(c.base + "/chat", headers=c.headers()).status_code == 403
    found_notices = notices(c, c.owner, "sub_request_canceled_by_player")
    assert len(found_notices) == 1
    notice = found_notices[0]
    assert notice.related_sub_post_request_id == row.id


@pytest.mark.page("F22", 6, 8)
@pytest.mark.parametrize("action", ["cancel", "decline", "cancel-by-owner"])
def test_23_freed_slot_promotes_earliest_request_for_same_need(case, action):
    c = case
    row = c.seeded(
        "confirmed" if action == "cancel-by-owner" else "pending", user=c.player
    )
    earliest = c.seeded("sub_waitlist", id=uuid.UUID(int=1), created_at=c.clock.now)
    later = c.seeded("sub_waitlist", id=uuid.UUID(int=2), created_at=c.clock.now)
    unrelated = c.seeded(
        "sub_waitlist", need=1, created_at=c.clock.now - timedelta(seconds=1)
    )
    r = c.action(row, action, c.player if action == "cancel" else c.owner)
    assert r.status_code == 200
    for v in (earliest, later, unrelated):
        c.db.refresh(v)
    assert (
        earliest.request_status,
        later.request_status,
        unrelated.request_status,
    ) == ("pending", "sub_waitlist", "sub_waitlist")


@pytest.mark.page("F22", 6, 8, 23)
@pytest.mark.parametrize("status", ["suspended", "pending_deletion", "deleted"])
def test_24_promotion_skips_ineligible_accounts(case, status):
    c = case
    row = c.seeded("pending", user=c.player)
    skipped = c.seeded(
        "sub_waitlist",
        user=make_user(c.db, account_status=status),
        created_at=c.clock.now - timedelta(seconds=1),
    )
    eligible = c.seeded("sub_waitlist", created_at=c.clock.now)
    assert c.action(row, "cancel", c.player).status_code == 200
    c.db.refresh(skipped)
    c.db.refresh(eligible)
    assert (skipped.request_status, eligible.request_status) == (
        "sub_waitlist",
        "pending",
    )


@pytest.mark.page("F22", 6, 8)
def test_25_promoted_request_notifies_requester_and_owner(case):
    c = case
    row = c.seeded("pending", user=c.player)
    queued = c.seeded("sub_waitlist")
    assert c.action(row, "cancel", c.player).status_code == 200
    assert [
        (n.user_id, n.related_sub_post_request_id)
        for n in notices(c, kind="sub_waitlist_promoted_to_pending")
    ] == [(queued.requester_user_id, queued.id)]
    assert [
        (n.user_id, n.related_sub_post_request_id)
        for n in notices(c, kind="sub_request_received")
    ] == [(c.owner.id, queued.id)]


@pytest.mark.page("F22", 8)
def test_26_accepting_pending_request_confirms_and_updates_availability(case):
    c = case
    row = c.seeded("pending")
    assert c.action(row, "accept").status_code == 200
    c.db.refresh(row)
    assert row.request_status == "confirmed" and row.confirmed_at is not None
    r = c.client.get(c.base, headers=c.headers(c.owner))
    assert r.status_code == 200
    assert r.json()["positions"][0]["confirmed_count"] == 1


@pytest.mark.page("F22", 8)
def test_27_acceptance_notifies_its_requester(case):
    c = case
    row = c.seeded("pending")
    assert c.action(row, "accept").status_code == 200
    found_notices = notices(c, kind="sub_request_confirmed")
    assert len(found_notices) == 1
    notice = found_notices[0]
    assert (notice.user_id, notice.related_sub_post_request_id) == (
        row.requester_user_id,
        row.id,
    )


@pytest.mark.page("F22", 8)
@pytest.mark.parametrize("status", ["pending", "sub_waitlist"])
def test_28_decline_ends_active_request_and_notifies_requester(case, status):
    c = case
    row = c.seeded(status)
    assert c.action(row, "decline").status_code == 200
    c.db.refresh(row)
    assert row.request_status == "declined" and row.declined_at is not None
    found_notices = notices(c, kind="sub_request_declined")
    assert len(found_notices) == 1
    notice = found_notices[0]
    assert (notice.user_id, notice.related_sub_post_request_id) == (
        row.requester_user_id,
        row.id,
    )


@pytest.mark.page("F22", 8)
def test_29_owner_removal_frees_spot_closes_chat_membership_and_notifies(case):
    c = case
    row = c.seeded(user=c.player)
    c.chat()
    assert c.action(row, "cancel-by-owner").status_code == 200
    c.db.refresh(row)
    assert row.request_status == "canceled_by_owner"
    assert c.client.get(c.base + "/chat", headers=c.headers()).status_code == 403
    r = c.client.get(c.base, headers=c.headers(c.owner))
    assert r.status_code == 200
    assert r.json()["positions"][0]["confirmed_count"] == 0
    found_notices = notices(c, c.player, "sub_request_canceled_by_owner")
    assert len(found_notices) == 1
    notice = found_notices[0]
    assert notice.related_sub_post_request_id == row.id


@pytest.mark.page("F22", 8)
@pytest.mark.parametrize(
    "action", ["accept", "decline", "cancel-by-owner", "cancel-post"]
)
def test_30_nonowner_management_does_not_change_business_state(case, action):
    c = case
    row = c.seeded("confirmed" if action == "cancel-by-owner" else "pending")
    before = snapshot(c.db)
    r = (
        c.client.patch(c.base + "/cancel", headers=c.headers(), json={})
        if action == "cancel-post"
        else c.action(row, action, c.player)
    )
    assert r.status_code == 403
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 8)
@pytest.mark.parametrize(
    "action,status",
    [
        (a, s)
        for a in ("accept", "decline", "cancel-by-owner")
        for s in (
            "pending",
            "confirmed",
            "declined",
            "sub_waitlist",
            "canceled_by_player",
            "canceled_by_owner",
            "no_show_reported",
            "expired",
            "closed_by_admin",
        )
        if s
        not in {
            "accept": {"pending"},
            "decline": {"pending", "sub_waitlist"},
            "cancel-by-owner": {"confirmed"},
        }[a]
    ],
)
def test_31_incompatible_owner_transition_does_not_change_state(case, action, status):
    c = case
    row = c.seeded(status)
    before = snapshot(c.db)
    assert c.action(row, action).status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 7, 25)
def test_32_post_cancellation_closes_all_arrangements_and_chat_without_money(case):
    c = case
    rows = [c.seeded(s) for s in ("pending", "confirmed", "sub_waitlist")]
    chat = c.chat()
    from backend.models import Booking

    before_bookings = c.db.scalars(select(Booking)).all()
    before_money = c.db.scalars(select(Payment)).all()
    assert (
        c.client.patch(
            c.base + "/cancel", headers=c.headers(c.owner), json={}
        ).status_code
        == 200
    )
    c.db.refresh(c.post)
    assert c.post.post_status == "cancelled"
    for row in rows:
        c.db.refresh(row)
        assert row.request_status == "canceled_by_owner"
    from backend.models import SubPostChat

    assert c.db.get(SubPostChat, uuid.UUID(chat["id"])).chat_status == "closed"
    assert c.db.scalars(select(Payment)).all() == before_money
    assert c.db.scalars(select(Booking)).all() == before_bookings


@pytest.mark.page("F22", 13)
def test_33_concurrent_last_slot_requests_keep_capacity(
    committed_db, client, firebase, clock
):
    c = build_case(committed_db, client, firebase, clock)
    users = [make_user(committed_db), make_user(committed_db)]
    headers = [c.headers(u) for u in users]
    need = str(c.positions[0].id)
    barrier = Barrier(2)

    def send(h):
        barrier.wait(timeout=10)
        return client.post(
            c.base + "/requests", headers=h, json={"sub_post_position_id": need}
        )

    with ThreadPoolExecutor(max_workers=2) as pool:
        replies = list(pool.map(send, headers))
    assert [r.status_code for r in replies] == [201, 201]
    assert sorted(r.json()["request_status"] for r in replies) == [
        "pending",
        "sub_waitlist",
    ]
    committed_db.expire_all()
    assert sorted(
        committed_db.scalars(
            select(SubPostRequest.request_status).where(
                SubPostRequest.sub_post_id == c.post.id
            )
        ).all()
    ) == ["pending", "sub_waitlist"]


@pytest.mark.page("F22", 13)
@pytest.mark.parametrize("status", ["completed", "cancelled", "expired", "removed"])
def test_34_closed_post_rejects_stale_request_without_change(case, status):
    c = case
    c.post.post_status = status
    if status == "completed":
        c.post.filled_at = c.clock.now
    if status == "cancelled":
        c.post.canceled_at = c.clock.now
        c.post.canceled_by_user_id = c.owner.id
    if status == "removed":
        c.post.removed_at = c.clock.now
        c.post.removed_by_user_id = c.owner.id
    c.db.commit()
    before = snapshot(c.db)
    assert c.request().status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 14)
@pytest.mark.parametrize("offset", [0, 1])
@pytest.mark.parametrize(
    "action",
    ["request", "cancel", "accept", "decline", "cancel-by-owner", "cancel-post"],
)
def test_35_start_boundary_rejects_action_without_changing_prior_state(
    case, offset, action
):
    c = case
    row = c.seeded(
        "confirmed" if action == "cancel-by-owner" else "pending", user=c.player
    )
    c.clock.move_to(c.post.starts_at + timedelta(seconds=offset))
    before = snapshot(c.db)
    if action == "request":
        r = c.request(make_user(c.db))
    elif action == "cancel-post":
        r = c.client.patch(c.base + "/cancel", headers=c.headers(c.owner), json={})
    else:
        r = c.action(row, action, c.player if action == "cancel" else c.owner)
    assert r.status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 19)
@pytest.mark.parametrize(
    "action",
    [
        "request",
        "cancel",
        "accept",
        "decline",
        "cancel-by-owner",
        "cancel-post",
        "chat",
        "send",
    ],
)
def test_36_unverified_actions_are_refused_without_business_changes(case, action):
    c = case
    row = c.seeded(
        "confirmed" if action in {"cancel-by-owner", "send"} else "pending",
        user=make_user(c.db) if action == "request" else c.player,
    )
    chat = c.chat() if action == "send" else None
    user = c.player if action in {"request", "cancel", "send"} else c.owner
    headers = c.headers(user, email_verified=False)
    before = snapshot(c.db)
    if action == "request":
        r = c.client.post(
            c.base + "/requests",
            headers=headers,
            json={"sub_post_position_id": str(c.positions[1].id)},
        )
    elif action == "cancel-post":
        r = c.client.patch(c.base + "/cancel", headers=headers, json={})
    elif action == "chat":
        r = c.client.post(c.base + "/chat", headers=headers, json={})
    elif action == "send":
        r = c.client.post(
            c.base + "/chat/messages",
            headers=headers,
            json={"chat_id": chat["id"], "message_body": "hello"},
        )
    else:
        r = c.client.patch(
            f"/need-a-sub/requests/{row.id}/{action}", headers=headers, json={}
        )
    assert r.status_code == 403
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 11)
def test_55_hidden_post_rejects_new_requests_without_change(case):
    c = case
    c.post.public_visibility_status = "hidden"
    c.db.commit()
    before = snapshot(c.db)
    response = c.request()
    assert response.status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 11)
def test_56_hidden_post_cannot_accept_a_pending_request(case):
    c = case
    pending = c.seeded("pending")
    c.post.public_visibility_status = "hidden"
    c.db.commit()
    before = snapshot(c.db)
    response = c.action(pending, "accept")
    assert response.status_code == 400
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 18)
def test_58_request_conflict_rolls_back_with_safe_feedback(case, monkeypatch):
    from fastapi import HTTPException
    from sqlalchemy.exc import IntegrityError

    from backend.services.need_a_sub_request_service import create_request

    c = case
    before = snapshot(c.db)

    def conflict():
        raise IntegrityError(
            "synthetic insert", {}, Exception("synthetic storage conflict")
        )

    from backend.database import SessionLocal

    # Match the API: its session is separate from the fixture session.
    with SessionLocal() as request_db:
        monkeypatch.setattr(request_db, "commit", conflict)
        with pytest.raises(HTTPException) as caught:
            create_request(request_db, c.player, c.post.id, c.positions[0].id)
    assert caught.value.status_code == 409
    assert (
        caught.value.detail
        == "Your request could not be saved. Refresh the post and try again."
    )
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 2, 7, 20)
@pytest.mark.parametrize("seconds", [-1, 0, 1])
@pytest.mark.parametrize(
    "surface", ["detail", "public", "private-list", "public-list", "staff"]
)
def test_60_due_counts_are_consistent_without_expiry_writes(case, seconds, surface):
    from backend.services.need_a_sub_post_service import (
        serialize_public_sub_post,
        serialize_public_sub_posts_for_list,
        serialize_sub_posts_for_list,
    )

    c = case
    c.seeded("pending")
    c.seeded("sub_waitlist")
    c.seeded("confirmed", need=1)
    c.clock.move_to(c.post.expires_at + timedelta(seconds=seconds))
    before = snapshot(c.db)
    if surface == "detail":
        reply = c.client.get(c.base, headers=c.headers(c.owner))
        assert reply.status_code == 200
        data = reply.json()
    elif surface == "staff":
        admin = make_user(c.db, role="admin")
        reply = c.client.get(f"/admin/need-a-sub/{c.post.id}", headers=c.headers(admin))
        assert reply.status_code == 200, reply.text
        packet = reply.json()
        data = packet["post"]
        assert packet["request_counts"]["pending_count"] == data["pending_count"]
        assert (
            packet["request_counts"]["waitlisted_count"] == data["sub_waitlist_count"]
        )
        assert sorted(row["request_status"] for row in packet["requests"]) == sorted(
            ["pending", "sub_waitlist", "confirmed"]
            if seconds < 0
            else ["expired", "expired", "confirmed"]
        )
    elif surface == "public":
        data = serialize_public_sub_post(c.db, c.post)
    else:
        serializer = (
            serialize_sub_posts_for_list
            if surface == "private-list"
            else serialize_public_sub_posts_for_list
        )
        data = serializer(c.db, [c.post])[0]
    pending = 1 if seconds < 0 else 0
    assert (
        data["pending_count"],
        data["confirmed_count"],
        data["sub_waitlist_count"],
    ) == (pending, 1, pending)
    assert [
        (p["pending_count"], p["confirmed_count"], p["sub_waitlist_count"])
        for p in data["positions"]
    ] == [(pending, 0, pending), (0, 1, 0)]
    assert snapshot(c.db) == before
