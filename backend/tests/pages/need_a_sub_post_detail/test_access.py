"""F22 private detail and account eligibility."""

from datetime import UTC, timedelta

import pytest

from backend.tests.factories import make_user

from .conftest import set_season, snapshot


@pytest.mark.page("F22", 1, 19)
@pytest.mark.parametrize("verified", [True, False])
def test_01_eligible_detail_contains_facts_and_private_fields(case, verified):
    c = case
    r = c.client.get(c.base, headers=c.headers(email_verified=verified))
    assert r.status_code == 200
    data = r.json()
    assert data["owner_user_id"] == str(c.owner.id)
    assert (
        data["address_line_1"],
        data["notes"],
        data["price_due_at_venue_cents"],
    ) == ("1824 S Wood St", "Bring a dark shirt.", 800)
    assert [p["position_label"] for p in data["positions"]] == [
        "field_player",
        "goalkeeper",
    ]


@pytest.mark.page("F22", 21)
def test_02_guest_detail_never_exposes_private_fields(case):
    c = case
    r = c.client.get(c.base)
    assert r.status_code == 200
    assert r.json()["location_name"] == "Harrison Park"
    assert not ({"notes", "address_line_1", "owner_user_id"} & r.json().keys())


@pytest.mark.page("F22", 11)
@pytest.mark.parametrize("viewer", ["owner", "confirmed", "unrelated"])
def test_03_hidden_post_detail_is_unavailable(case, viewer):
    c = case
    c.seeded(user=c.player)
    c.post.public_visibility_status = "hidden"
    c.db.commit()
    user = (
        c.owner
        if viewer == "owner"
        else c.player
        if viewer == "confirmed"
        else make_user(c.db)
    )
    before = snapshot(c.db)
    assert c.client.get(c.base, headers=c.headers(user)).status_code == 404
    assert snapshot(c.db) == before


@pytest.mark.page("F22", 24)
@pytest.mark.parametrize("season", ["summer", "spring-forward", "fall-back"])
@pytest.mark.parametrize("seconds", [-1, 0])
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
def test_04_ended_detail_is_available_through_exact_boundary(
    case, seconds, viewer, season
):
    c = case
    c.seeded(user=c.player)
    end = set_season(c, season)
    c.clock.move_to(end.astimezone(UTC) + timedelta(hours=24, seconds=seconds))
    user = c.owner if viewer == "owner" else c.player
    r = c.client.get(c.base, headers=c.headers(user))
    assert r.status_code == 200
    assert r.json()["id"] == str(c.post.id)


@pytest.mark.page("F22", 24)
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
@pytest.mark.parametrize("season", ["summer", "spring-forward", "fall-back"])
def test_05_ended_detail_closes_after_boundary(case, viewer, season):
    c = case
    c.seeded(user=c.player)
    end = set_season(c, season)
    c.clock.move_to(end.astimezone(UTC) + timedelta(hours=24, microseconds=1))
    user = c.owner if viewer == "owner" else c.player
    assert c.client.get(c.base, headers=c.headers(user)).status_code == 404


@pytest.mark.page("F22", 24)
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
    ],
)
def test_06_only_current_confirmations_retain_ended_detail(case, status):
    c = case
    if status:
        c.seeded(status, user=c.player)
    c.clock.move_to(c.post.ends_at + timedelta(hours=1))
    assert c.client.get(c.base, headers=c.headers()).status_code == 404


@pytest.mark.page("F22", 25)
@pytest.mark.parametrize("status", ["cancelled", "removed"])
@pytest.mark.parametrize("viewer", ["owner", "confirmed"])
def test_07_cancelled_and_removed_details_close_immediately(case, status, viewer):
    c = case
    c.seeded(user=c.player)
    c.post.post_status = status
    if status == "cancelled":
        c.post.canceled_at = c.clock.now
        c.post.canceled_by_user_id = c.owner.id
    else:
        c.post.removed_at = c.clock.now
        c.post.removed_by_user_id = c.owner.id
    c.db.commit()
    user = c.owner if viewer == "owner" else c.player
    assert c.client.get(c.base, headers=c.headers(user)).status_code == 404


@pytest.mark.page("F22", 23)
def test_37_suspended_users_read_their_existing_requests(case):
    c = case
    row = c.seeded(user=c.player)
    c.player.account_status = "suspended"
    c.db.commit()
    r = c.client.get(
        "/need-a-sub/my-requests",
        headers=c.headers(),
        params={"sub_post_id": str(c.post.id)},
    )
    assert r.status_code == 200
    assert [v["id"] for v in r.json()] == [str(row.id)]
    assert c.client.get(c.base, headers=c.headers()).status_code == 200


@pytest.mark.page("F22", 23)
@pytest.mark.parametrize("status", ["pending", "confirmed", "sub_waitlist"])
def test_38_suspended_requester_can_withdraw(case, status):
    c = case
    row = c.seeded(status, user=c.player)
    c.player.account_status = "suspended"
    c.db.commit()
    r = c.action(row, "cancel", c.player)
    assert r.status_code == 200, r.text
    c.db.refresh(row)
    assert row.request_status == "canceled_by_player"


@pytest.mark.page("F22", 23)
@pytest.mark.parametrize(
    "action", ["accept", "decline", "cancel-by-owner", "cancel-post", "edit-post"]
)
def test_39_suspended_owner_can_manage_existing_arrangements(case, action):
    c = case
    row = c.seeded("confirmed" if action == "cancel-by-owner" else "pending")
    c.owner.account_status = "suspended"
    c.db.commit()
    if action == "edit-post":
        reply = c.client.patch(
            c.base,
            headers=c.headers(c.owner),
            json={"notes": "Updated existing arrangement."},
        )
        assert reply.status_code == 200, reply.text
        c.db.refresh(c.post)
        assert c.post.notes == "Updated existing arrangement."
        c.db.refresh(row)
        assert row.request_status == "pending"
        return
    r = (
        c.client.patch(c.base + "/cancel", headers=c.headers(c.owner), json={})
        if action == "cancel-post"
        else c.action(row, action)
    )
    assert r.status_code == 200, r.text
    c.db.refresh(row)
    assert (
        row.request_status
        == {
            "accept": "confirmed",
            "decline": "declined",
            "cancel-by-owner": "canceled_by_owner",
            "cancel-post": "canceled_by_owner",
        }[action]
    )


@pytest.mark.page("F22", 23)
@pytest.mark.parametrize("full", [False, True])
def test_40_suspension_blocks_new_requests_and_waitlisting(case, full):
    c = case
    if full:
        c.seeded("pending")
    c.player.account_status = "suspended"
    c.db.commit()
    before = snapshot(c.db)
    assert c.request().status_code == 403
    assert snapshot(c.db) == before
