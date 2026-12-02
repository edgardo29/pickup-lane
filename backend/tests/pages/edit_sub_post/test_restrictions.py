"""F24 authorization and current request/lifecycle restrictions."""

from datetime import timedelta

import pytest

from .conftest import rejected, snapshot


@pytest.mark.page("F24", 6)
def test_signed_out_edit_is_refused(case):
    rejected(case, {"notes": "No access"}, 401, actor=None)


@pytest.mark.page("F24", 6)
@pytest.mark.parametrize("role", ["player", "admin"])
def test_non_owner_edit_is_refused(case, role):
    rejected(
        case,
        {"notes": "No access"},
        403,
        "Only the post owner can perform this action.",
        actor=case.user(role=role),
    )


@pytest.mark.page("F24", 6)
def test_missing_post_edit_is_not_found(case):
    before = snapshot(case.db)
    response = case.client.patch(
        "/need-a-sub/posts/00000000-0000-4000-8000-000000000099",
        headers=case.firebase.sign_in(case.owner),
        json={"notes": "Missing"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Need a Sub post not found."
    assert snapshot(case.db) == before


@pytest.mark.page("F24", 7)
@pytest.mark.parametrize("state", ["completed", "expired", "cancelled", "removed"])
def test_inactive_post_cannot_be_edited(case, state):
    c = case
    c.post.post_status = state
    if state == "completed":
        c.post.filled_at = c.clock.now
    if state == "cancelled":
        c.post.canceled_at = c.clock.now
    if state == "removed":
        c.post.removed_at = c.clock.now
    c.db.commit()
    rejected(c, {"notes": "Inactive"}, 400, "Only active posts can be edited.")


@pytest.mark.page("F24", 7)
@pytest.mark.parametrize("offset", [0, 1])
def test_started_post_cannot_be_edited(case, offset):
    c = case
    c.clock.move_to(c.post.starts_at + timedelta(microseconds=offset))
    rejected(
        c, {"notes": "Started"}, 400, "Posts cannot be edited after the game starts."
    )


@pytest.mark.page("F24", 6, 7)
def test_hidden_post_cannot_be_edited(case):
    c = case
    c.post.public_visibility_status = "hidden"
    c.db.commit()
    rejected(c, {"notes": "Hidden"}, 404, "Need a Sub post not found.")


@pytest.mark.page("F24", 8)
@pytest.mark.parametrize("kind", ["next-date", "previous-date", "timezone"])
def test_edit_cannot_change_local_date(case, kind):
    c = case
    values = {
        "starts_at": (
            c.post.starts_at + timedelta(days=1 if kind == "next-date" else -1)
        ).isoformat()
    }
    if kind == "timezone":
        # Noon Chicago is the next local day in this valid zone.
        values = {"timezone": "Pacific/Auckland"}
    rejected(c, values, 400, "Post date cannot be changed.")


@pytest.mark.page("F24", 12)
@pytest.mark.parametrize("status", ["active", "suspended"])
def test_unverified_owner_cannot_save(case, status):
    c = case
    c.owner.account_status = status
    c.db.commit()
    rejected(c, {"notes": "Unverified"}, 403, email_verified=False)


@pytest.mark.page("F24", 9)
@pytest.mark.parametrize("state", ["pending", "confirmed", "sub_waitlist"])
@pytest.mark.parametrize("change", ["remove", "position", "group"])
def test_requested_need_cannot_be_removed_or_repurposed(case, state, change):
    c = case
    if state == "sub_waitlist":
        c.request()
        c.request()
        c.request()
    c.request(state)
    needs = c.positions()
    if change == "remove":
        needs.pop(0)
    elif change == "position":
        needs[0]["position_label"] = "goalkeeper"
        needs[0]["player_group"] = "men"
        needs[1]["player_group"] = "women"
    else:
        needs[0]["player_group"] = "men"
    rejected(
        c,
        {"positions": needs},
        400,
        "Sub requirements with active requests cannot be removed or changed.",
    )


@pytest.mark.page("F24", 10)
def test_spots_cannot_fall_below_pending_and_confirmed(case):
    c = case
    c.request("confirmed")
    c.request()
    needs = c.positions()
    needs[0]["spots_needed"] = 1
    rejected(
        c,
        {"positions": needs},
        400,
        "Sub requirement spots cannot be lower than pending and confirmed requests.",
    )


@pytest.mark.page("F24", 11)
@pytest.mark.parametrize("change", ["new-request", "more-holds"])
def test_stale_edit_rechecks_current_requests(case, change):
    c = case
    loaded = c.client.get(c.url, headers=c.firebase.sign_in(c.owner))
    assert loaded.status_code == 200
    needs = c.positions()
    if change == "new-request":
        needs.pop(0)
        c.request()
    else:
        needs[0]["spots_needed"] = 1
        c.request()
        c.request()
    rejected(c, {"positions": needs}, 400)
