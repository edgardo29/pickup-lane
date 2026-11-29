"""Owners, requests, and table snapshots shared by the F21 Create Sub Post tests."""

from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select

from backend.models import (
    SubPost,
    SubPostPosition,
    SubPostRequest,
    SubPostStatusHistory,
)
from backend.tests.factories import make_user


def chicago_time(day: date, hour: int, minute: int = 0) -> datetime:
    """A June wall-clock time in Chicago (UTC-5) as a UTC instant."""
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=UTC) + timedelta(
        hours=5
    )


def make_owner(db, **overrides):
    """An active player with a finished profile who can post."""
    return make_user(db, date_of_birth=date(1990, 1, 1), **overrides)


def post_request(starts_at: datetime, **overrides) -> dict:
    """A complete post as the Create Sub Post page sends it.

    It needs two open field players and one open goalkeeper. Blank optional
    fields are sent as null, as the page does.
    """
    values = {
        "sport_type": "soccer",
        "format_label": "7v7",
        "environment_type": "outdoor",
        "skill_level": "intermediate",
        "game_player_group": "coed",
        "team_name": None,
        "starts_at": starts_at.isoformat(),
        "ends_at": (starts_at + timedelta(hours=2)).isoformat(),
        "timezone": "America/Chicago",
        "location_name": "Harrison Park",
        "address_line_1": "1824 S Wood St",
        "city": "Chicago",
        "state": "IL",
        "postal_code": "60608",
        "country_code": "US",
        "neighborhood": None,
        "subs_needed": 3,
        "price_due_at_venue_cents": 0,
        "currency": "USD",
        "payment_note": None,
        "notes": None,
        "positions": [
            {
                "position_label": "field_player",
                "player_group": "open",
                "spots_needed": 2,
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
    values.update(overrides)
    return values


def position(label: str, group: str, spots: int = 1, sort_order: int = 0) -> dict:
    return {
        "position_label": label,
        "player_group": group,
        "spots_needed": spots,
        "sort_order": sort_order,
    }


def with_positions(starts_at: datetime, rows: list[dict], **overrides) -> dict:
    """A post request with these sub needs and a matching total."""
    return post_request(
        starts_at,
        positions=rows,
        subs_needed=sum(row["spots_needed"] for row in rows),
        **overrides,
    )


def publish(client, firebase, user, body, **sign_in):
    return client.post(
        "/need-a-sub/posts",
        headers=firebase.sign_in(user, **sign_in),
        json=body,
    )


def posting_state(db):
    """Snapshot the rows a refused publication must leave unchanged."""
    return {
        model.__name__: db.execute(select(model.__table__).order_by(model.id)).all()
        for model in (SubPost, SubPostPosition, SubPostStatusHistory, SubPostRequest)
    }
