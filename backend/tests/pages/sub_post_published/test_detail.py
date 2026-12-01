"""F23 reads the actual post without publishing or changing arrangements."""

from datetime import datetime, timedelta

import pytest

from .conftest import snapshot


@pytest.mark.page("F23", 3, 6)
@pytest.mark.parametrize("post_status", ["active", "completed", "expired"])
@pytest.mark.parametrize("viewer", ["owner", "player"])
@pytest.mark.parametrize("account_status", ["active", "suspended"])
@pytest.mark.parametrize("verified", [True, False])
def test_readable_post_returns_real_summary_without_business_changes(
    publication, post_status, viewer, account_status, verified
):
    c = publication
    c.status(post_status)
    user = getattr(c, viewer)
    user.account_status = account_status
    c.db.commit()
    headers = c.firebase.sign_in(user, email_verified=verified)
    before = snapshot(c.db)
    response = c.client.get(c.base, headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()
    for key in (
        "id",
        "owner_user_id",
        "location_name",
        "address_line_1",
        "city",
        "state",
        "timezone",
        "subs_needed",
        "notes",
        "price_due_at_venue_cents",
        "currency",
    ):
        assert data[key] == c.created[key]
    for key in ("starts_at", "ends_at"):
        assert datetime.fromisoformat(data[key]) == datetime.fromisoformat(
            c.created[key]
        )
    assert data["post_status"] == post_status
    assert data["public_visibility_status"] == "visible"
    assert (
        data["confirmed_count"]
        == {"active": 0, "completed": 2, "expired": 1}[post_status]
    )
    assert data["pending_count"] == data["sub_waitlist_count"] == 0
    assert len(data["positions"]) == 1
    assert data["positions"][0]["id"] == c.created["positions"][0]["id"]
    assert data["positions"][0]["spots_needed"] == 2
    assert data["positions"][0]["confirmed_count"] == data["confirmed_count"]
    assert snapshot(c.db) == before


@pytest.mark.page("F23", 6)
@pytest.mark.parametrize(
    "viewer,kind",
    [
        (viewer, kind)
        for kind in (
            "missing",
            "hidden-active",
            "hidden-completed",
            "hidden-expired",
            "hidden-cancelled",
            "hidden-removed",
            "cancelled",
            "removed",
            "after-access-window",
            "unrelated-after-start",
        )
        for viewer in ("owner", "player")
        if kind != "unrelated-after-start" or viewer == "player"
    ],
)
def test_inaccessible_post_returns_404_without_detail_or_business_changes(
    publication, kind, viewer
):
    c = publication
    url = c.base
    if kind == "missing":
        url = "/need-a-sub/posts/00000000-0000-4000-8000-000000000099"
    elif kind.startswith("hidden-"):
        c.status(kind.removeprefix("hidden-"))
        c.post.public_visibility_status = "hidden"
        c.db.commit()
    elif kind in {"cancelled", "removed"}:
        c.status(kind)
    elif kind == "after-access-window":
        c.clock.move_to(c.post.ends_at + timedelta(hours=24, microseconds=1))
    elif kind == "unrelated-after-start":
        # A player with no confirmed arrangement loses access as discovery closes.
        c.clock.move_to(c.post.starts_at + timedelta(microseconds=1))
    headers = c.firebase.sign_in(getattr(c, viewer))
    before = snapshot(c.db)
    response = c.client.get(url, headers=headers)
    assert response.status_code == 404, response.text
    assert response.json()["code"] == "API.NOT_FOUND"
    assert response.json()["detail"] == "Need a Sub post not found."
    assert not ({"owner_user_id", "address_line_1", "notes"} & response.json().keys())
    assert snapshot(c.db) == before


@pytest.mark.page("F23", 4)
def test_signed_out_read_contains_only_public_summary_and_changes_nothing(publication):
    c = publication
    before = snapshot(c.db)
    response = c.client.get(c.base)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == c.created["id"]
    assert data["location_name"] == "Harrison Park"
    assert data["subs_needed"] == 2
    assert data["confirmed_count"] == 0
    assert set(data) == {
        "id",
        "post_status",
        "public_visibility_status",
        "sport_type",
        "format_label",
        "environment_type",
        "skill_level",
        "game_player_group",
        "starts_at",
        "ends_at",
        "timezone",
        "location_name",
        "city",
        "state",
        "neighborhood",
        "subs_needed",
        "price_due_at_venue_cents",
        "currency",
        "expires_at",
        "created_at",
        "updated_at",
        "positions",
        "pending_count",
        "confirmed_count",
        "sub_waitlist_count",
    }
    assert snapshot(c.db) == before


@pytest.mark.page("F23", 5)
def test_firebase_unavailability_returns_safe_503_and_changes_nothing(publication):
    c = publication
    headers = c.firebase.sign_in(c.owner)
    c.firebase.unavailable = True
    before = snapshot(c.db)
    response = c.client.get(c.base, headers=headers)
    assert response.status_code == 503
    assert response.json()["code"] == "API.SERVICE_UNAVAILABLE"
    assert response.json()["detail"] == "Firebase authentication is unavailable."
    assert not ({"owner_user_id", "address_line_1", "notes"} & response.json().keys())
    assert snapshot(c.db) == before
