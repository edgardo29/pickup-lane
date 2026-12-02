"""F24 invalid edits, safe failures, and transaction rollback."""

from datetime import timedelta
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import IntegrityError

from .conftest import rejected, snapshot


@pytest.mark.page("F24", 12)
@pytest.mark.parametrize(
    "field,value,code",
    [
        ("starts_at", "past", 400),
        ("ends_at", "before", 400),
        ("format_label", "2v2", 422),
        ("skill_level", "pro", 422),
        ("game_player_group", "mixed", 422),
        ("environment_type", "dome", 422),
        ("timezone", "Unknown/Nowhere", 422),
        ("starts_at", None, 422),
        ("format_label", None, 422),
        ("timezone", None, 422),
    ],
)
def test_invalid_game_input_is_refused(case, field, value, code):
    c = case
    if value == "past":
        value = (c.clock.now - timedelta(minutes=1)).isoformat()
        # A past start on the original date, so the date lock is not the rejection.
        c.clock.move_to(c.post.starts_at - timedelta(minutes=1))
        value = (c.clock.now - timedelta(minutes=1)).isoformat()
    if value == "before":
        value = (c.post.starts_at - timedelta(minutes=1)).isoformat()
    rejected(c, {field: value}, code)


@pytest.mark.page("F24", 12)
@pytest.mark.parametrize(
    "field,value",
    [
        ("location_name", " "),
        ("address_line_1", " "),
        ("city", " "),
        ("state", " "),
        ("postal_code", " "),
        ("location_name", None),
        ("price_due_at_venue_cents", -1),
        ("price_due_at_venue_cents", 100000),
        ("notes", "x" * 501),
    ],
)
def test_invalid_location_price_or_notes_is_refused(case, field, value):
    rejected(case, {field: value}, 422)


@pytest.mark.page("F24", 3, 12)
@pytest.mark.parametrize(
    "kind,code",
    [
        ("total", 422),
        ("rows", 422),
        ("duplicate", 400),
        ("incompatible", 400),
        ("any-men", 400),
        ("empty", 422),
    ],
)
def test_invalid_needs_are_refused(case, kind, code):
    c = case
    needs = c.positions()
    payload = {}
    if kind == "total":
        needs[0]["spots_needed"] = 11
    elif kind == "rows":
        needs = needs * 4
    elif kind == "duplicate":
        needs.append(dict(needs[0]))
    elif kind == "incompatible":
        payload["game_player_group"] = "men"
    elif kind == "any-men":
        needs.append({**needs[0], "player_group": "men"})
    else:
        needs = []
    rejected(c, {**payload, "positions": needs}, code)


@pytest.mark.page("F24", 14)
def test_bypassed_schedule_limit_is_refused(case):
    c = case
    c.post.starts_at += timedelta(days=13)
    c.post.ends_at += timedelta(days=13)
    c.post.expires_at = c.post.starts_at
    c.post.starts_on_local = c.post.starts_at.date()
    c.db.commit()
    rejected(
        c,
        {"notes": "Too far"},
        400,
        "Need a Sub posts can be scheduled up to 14 days in advance.",
    )


@pytest.mark.page("F24", 12)
def test_date_conflict_returns_safe_feedback_and_no_changes(case, monkeypatch):
    from backend.services import need_a_sub_post_service as service

    c = case

    def conflict(*args):
        raise IntegrityError(
            "synthetic statement",
            {},
            SimpleNamespace(
                diag=SimpleNamespace(
                    constraint_name="ux_sub_posts_owner_active_starts_on_local"
                )
            ),
        )

    monkeypatch.setattr(service, "schedule_sub_post_expiry", conflict)
    rejected(
        c,
        {"location_name": "Must roll back"},
        409,
        "You already have an active Need a Sub post for this date.",
    )


@pytest.mark.page("F24", 12)
def test_failure_rolls_back_post_needs_notices_and_jobs(case, monkeypatch):
    from backend.services import need_a_sub_post_service as service

    c = case
    c.request()
    before = snapshot(c.db)
    original = service.schedule_sub_post_expiry

    def fail_after_changes(db, post):
        original(db, post)
        db.flush()
        raise RuntimeError("Synthetic save interruption")

    monkeypatch.setattr(service, "schedule_sub_post_expiry", fail_after_changes)
    response = c.patch(
        {
            "location_name": "Must roll back",
            "positions": [
                {**p, "spots_needed": 4 if i == 0 else 1}
                for i, p in enumerate(c.positions())
            ],
        }
    )
    assert response.status_code == 500, response.text
    assert response.json()["detail"] == "An unexpected error occurred."
    assert snapshot(c.db) == before
