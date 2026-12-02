"""F24 need edits preserve finished requests and current availability."""

import uuid

import pytest

from .conftest import snapshot


@pytest.mark.page("F24", 3)
@pytest.mark.parametrize("change", ["remove", "repurpose"])
@pytest.mark.parametrize(
    "finished_status",
    [
        "declined",
        "canceled_by_player",
        "canceled_by_owner",
        "no_show_reported",
        "expired",
        "closed_by_admin",
    ],
)
def test_finished_requests_do_not_block_need_changes(case, change, finished_status):
    from backend.models import SubPostPosition

    c = case
    request = c.request(finished_status, need=1)
    old_id = request.sub_post_position_id
    before = snapshot(c.db)
    needs = c.positions()
    if change == "remove":
        needs.pop()
    else:
        needs[1]["player_group"] = "women"
    response = c.patch({"positions": needs})
    assert response.status_code == 200, response.text
    assert [
        (p["position_label"], p["player_group"]) for p in response.json()["positions"]
    ] == [(p["position_label"], p["player_group"]) for p in needs]
    c.db.refresh(c.post)
    assert (
        c.post.subs_needed
        == response.json()["subs_needed"]
        == sum(p["spots_needed"] for p in needs)
    )
    retired = c.db.get(SubPostPosition, old_id)
    c.db.refresh(retired)
    assert (retired.position_label, retired.player_group) == ("goalkeeper", "open")
    assert retired.retired_at is not None
    after = snapshot(c.db)
    for table in ("SubPostRequest", "SubPostRequestStatusHistory"):
        assert after[table] == before[table]

    # Re-adding the same kind of need creates a new opening, leaving history intact.
    restored = c.patch({"positions": c.positions()})
    assert restored.status_code == 200, restored.text
    new_id = uuid.UUID(restored.json()["positions"][1]["id"])
    assert new_id != old_id
    assert c.db.get(SubPostPosition, new_id).retired_at is None
    c.db.refresh(request)
    assert (request.sub_post_position_id, request.request_status) == (
        old_id,
        finished_status,
    )
    admin = c.user(role="admin")
    detail = c.client.get(
        f"/admin/need-a-sub/{c.post.id}", headers=c.firebase.sign_in(admin)
    )
    assert detail.status_code == 200, detail.text
    historical = next(
        r for r in detail.json()["requests"] if r["id"] == str(request.id)
    )
    assert (
        historical["position_label"],
        historical["player_group"],
        historical["request_status"],
    ) == ("goalkeeper", "open", finished_status)
    assert [p["id"] for p in detail.json()["post"]["positions"]] == [
        p["id"] for p in restored.json()["positions"]
    ]


@pytest.mark.page("F24", 3)
def test_removed_need_cannot_receive_new_requests(case):
    c = case
    request = c.request("declined", need=1)
    result = c.patch({"positions": c.positions()[:1]})
    assert result.status_code == 200, result.text
    player = c.user()
    headers = c.firebase.sign_in(player)
    before = snapshot(c.db)
    response = c.client.post(
        c.url + "/requests",
        headers=headers,
        json={"sub_post_position_id": str(request.sub_post_position_id)},
    )
    assert response.status_code == 404, response.text
    assert response.json()["detail"] == "Need a Sub position not found."
    assert snapshot(c.db) == before


@pytest.mark.page("F24", 3)
def test_removed_need_is_excluded_from_current_availability(case):
    c = case
    c.request("declined", need=1)
    result = c.patch({"positions": c.positions()[:1]})
    assert result.status_code == 200, result.text
    for _ in range(3):
        c.request("confirmed")
    c.db.refresh(c.post)
    assert c.post.filled_at is not None
    detail = c.client.get(c.url, headers=c.firebase.sign_in(c.owner))
    assert detail.status_code == 200, detail.text
    assert all(
        p["confirmed_count"] == p["spots_needed"] for p in detail.json()["positions"]
    )
    assert [p["position_label"] for p in detail.json()["positions"]] == ["field_player"]
    positions = c.client.get(c.url + "/positions")
    assert positions.status_code == 200, positions.text
    assert [p["position_label"] for p in positions.json()] == ["field_player"]
    cards = c.client.get(
        "/need-a-sub/posts/cards",
        params={"view": "all", "starts_on": c.post.starts_on_local.isoformat()},
    )
    assert cards.status_code == 200, cards.text
    card = next(p for p in cards.json()["posts"] if p["id"] == str(c.post.id))
    assert all(p["confirmed_count"] == p["spots_needed"] for p in card["positions"])
    assert [p["position_label"] for p in card["positions"]] == ["field_player"]
    admin = c.user(role="admin")
    listing = c.client.get(
        "/admin/need-a-sub", params={"view": "full"}, headers=c.firebase.sign_in(admin)
    )
    assert listing.status_code == 200, listing.text
    assert str(c.post.id) in {p["id"] for p in listing.json()["posts"]}


@pytest.mark.page("F24", 3)
@pytest.mark.page("F19", 1)
@pytest.mark.parametrize("relationship", ["owner", "confirmed"])
@pytest.mark.parametrize("view", ["upcoming", "history"])
def test_my_games_cards_use_current_needs_after_an_edit(case, relationship, view):
    from datetime import timedelta

    from backend.models import User

    c = case
    c.request("declined", need=1)
    result = c.patch({"positions": c.positions()[:1]})
    assert result.status_code == 200, result.text
    for _ in range(3):
        confirmed = c.request("confirmed")
    viewer = (
        c.owner
        if relationship == "owner"
        else c.db.get(User, confirmed.requester_user_id)
    )
    if view == "history":
        c.clock.move_to(c.post.ends_at + timedelta(minutes=1))
    headers = c.firebase.sign_in(viewer)
    before = snapshot(c.db)
    response = c.client.get(
        "/my-games/need-a-sub", params={"view": view}, headers=headers
    )
    assert response.status_code == 200, response.text
    assert len(response.json()["items"]) == 1
    card = response.json()["items"][0]
    assert card["bucket"] == view
    assert card["is_owner"] is (relationship == "owner")
    assert card["post"]["id"] == str(c.post.id)
    assert [
        (p["position_label"], p["spots_needed"], p["confirmed_count"])
        for p in card["post"]["positions"]
    ] == [("field_player", 3, 3)]
    assert card["post"]["subs_needed"] == card["post"]["confirmed_count"] == 3
    assert snapshot(c.db) == before
