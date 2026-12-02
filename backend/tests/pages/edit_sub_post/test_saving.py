"""F24 saved content, need changes, notices, and expiry work."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select

from .conftest import snapshot


@pytest.mark.page("F24", 1)
def test_owner_reads_saved_details_without_changes(case):
    c = case
    before = snapshot(c.db)
    result = c.client.get(c.url, headers=c.firebase.sign_in(c.owner))
    assert result.status_code == 200
    for field in (
        "format_label",
        "environment_type",
        "skill_level",
        "game_player_group",
        "location_name",
        "address_line_1",
        "notes",
    ):
        assert result.json()[field] == c.created[field]
    assert result.json()["positions"] == c.created["positions"]
    assert snapshot(c.db) == before


@pytest.mark.page("F24", 2, 13)
@pytest.mark.parametrize("account_status", ["active", "suspended"])
def test_eligible_owner_saves_facts_and_expiry_atomically(case, account_status):
    from backend.models import DurableJob

    c = case
    req = c.request()
    c.owner.account_status = account_status
    c.db.commit()
    before = snapshot(c.db)["SubPostRequest"]
    starts = c.post.starts_at + timedelta(hours=1)
    result = c.patch({"location_name": "Revised Park", "starts_at": starts.isoformat()})
    assert result.status_code == 200, result.text
    c.db.refresh(c.post)
    assert c.post.location_name == result.json()["location_name"] == "Revised Park"
    assert c.post.starts_at == starts
    assert c.post.expires_at == starts
    assert str(c.post.starts_on_local) == c.created["starts_at"][:10]
    jobs = c.db.scalars(
        select(DurableJob).where(DurableJob.job_type == "need_a_sub_expiry")
    ).all()
    assert any(
        job.available_at == starts
        and datetime.fromisoformat(job.protected_identity["expires_at"]) == starts
        for job in jobs
    )
    assert snapshot(c.db)["SubPostRequest"] == before
    assert req.request_status == "pending"


@pytest.mark.page("F24", 2)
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
def test_key_fact_edits_notify_only_active_requesters(case, finished_status):
    from backend.models import Notification

    c = case
    rows = [c.request("confirmed"), c.request(), c.request()]
    waiting = c.request("sub_waitlist")
    finished = c.request(finished_status, need=1)
    response = c.patch({"location_name": "Updated venue"})
    assert response.status_code == 200, response.text
    notices = c.db.scalars(
        select(Notification).where(Notification.notification_type == "sub_post_updated")
    ).all()
    assert {n.user_id for n in notices} == {
        r.requester_user_id for r in [*rows, waiting]
    }
    assert len(notices) == 4
    assert all(n.related_sub_post_id == c.post.id and not n.is_read for n in notices)
    assert finished.requester_user_id not in {n.user_id for n in notices}
    assert c.owner.id not in {n.user_id for n in notices}


@pytest.mark.page("F24", 3)
@pytest.mark.parametrize("change", ["add", "change"])
def test_unrequested_need_changes_save_total_and_keep_requests(case, change):
    from backend.models import SubPostPosition

    c = case
    c.request()
    before = snapshot(c.db)["SubPostRequest"]
    needs = c.positions()
    if change == "add":
        needs[1]["player_group"] = "men"
        needs.append(
            {
                "position_label": "goalkeeper",
                "player_group": "women",
                "spots_needed": 2,
                "sort_order": 2,
            }
        )
    else:
        needs[1].update(player_group="women", spots_needed=2)
    response = c.patch({"positions": needs})
    assert response.status_code == 200, response.text
    actual = c.db.scalars(
        select(SubPostPosition)
        .where(
            SubPostPosition.sub_post_id == c.post.id,
            SubPostPosition.retired_at.is_(None),
        )
        .order_by(SubPostPosition.sort_order)
    ).all()
    assert [(p.position_label, p.player_group, p.spots_needed) for p in actual] == [
        (p["position_label"], p["player_group"], p["spots_needed"]) for p in needs
    ]
    c.db.refresh(c.post)
    assert (
        c.post.subs_needed
        == response.json()["subs_needed"]
        == sum(p["spots_needed"] for p in needs)
    )
    assert snapshot(c.db)["SubPostRequest"] == before


@pytest.mark.page("F24", 5)
@pytest.mark.parametrize("notes", ["Revised notes", None])
def test_optional_notes_are_saved(case, notes):
    result = case.patch({"notes": notes})
    assert result.status_code == 200, result.text
    case.db.refresh(case.post)
    assert case.post.notes == result.json()["notes"] == notes


@pytest.mark.page("F24", 5)
def test_notes_alone_send_no_key_fact_notice(case):
    from backend.models import Notification

    c = case
    c.request()
    before = c.db.scalars(
        select(Notification.id).where(
            Notification.notification_type == "sub_post_updated"
        )
    ).all()
    result = c.patch({"notes": "Only notes changed"})
    assert result.status_code == 200, result.text
    assert (
        c.db.scalars(
            select(Notification.id).where(
                Notification.notification_type == "sub_post_updated"
            )
        ).all()
        == before
    )


@pytest.mark.page("F24", 10)
def test_exact_pending_and_confirmed_minimum_is_saved(case):
    c = case
    c.request("confirmed")
    c.request()
    needs = c.positions()
    needs[0]["spots_needed"] = 2
    requests = snapshot(c.db)["SubPostRequest"]
    response = c.patch({"positions": needs})
    assert response.status_code == 200, response.text
    assert response.json()["positions"][0]["spots_needed"] == 2
    from backend.models import SubPostPosition

    assert (
        c.db.scalar(
            select(SubPostPosition).where(
                SubPostPosition.sub_post_id == c.post.id,
                SubPostPosition.position_label == "field_player",
            )
        ).spots_needed
        == 2
    )
    assert snapshot(c.db)["SubPostRequest"] == requests


@pytest.mark.page("F24", 14)
def test_last_local_calendar_day_is_permitted(case):
    c = case
    # A pre-existing post on the last allowed day; editing keeps its date.
    start = (
        c.clock.now.astimezone(ZoneInfo("America/Chicago")) + timedelta(days=14)
    ).replace(hour=22)
    c.post.starts_at = start
    c.post.ends_at = start + timedelta(hours=1)
    c.post.expires_at = start
    c.post.starts_on_local = start.date()
    c.db.commit()
    response = c.patch({"starts_at": (start + timedelta(minutes=15)).isoformat()})
    assert response.status_code == 200, response.text
    c.db.refresh(c.post)
    assert c.post.starts_at == start + timedelta(minutes=15)


@pytest.mark.page("F24", 15)
@pytest.mark.parametrize("zone", ["America/Chicago", "America/New_York"])
def test_unchanged_schedule_keeps_instants_and_zone(case, zone):
    c = case
    c.post.timezone = zone
    c.post.starts_on_local = c.post.starts_at.astimezone(ZoneInfo(zone)).date()
    c.db.commit()
    original = {
        key: getattr(c.post, key) for key in ("starts_at", "ends_at", "timezone")
    }
    response = c.patch(
        {
            "starts_at": original["starts_at"].isoformat(),
            "ends_at": original["ends_at"].isoformat(),
            "timezone": original["timezone"],
        }
    )
    assert response.status_code == 200, response.text
    c.db.refresh(c.post)
    for key in ("starts_at", "ends_at"):
        assert datetime.fromisoformat(response.json()[key]) == original[key]
        assert getattr(c.post, key) == original[key]
    assert response.json()["timezone"] == c.post.timezone == original["timezone"]
