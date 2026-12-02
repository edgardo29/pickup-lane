"""F28 Load More: batches of 24 and a position that cannot be edited or reused
(Section 3.4; docs/coding-standards/backend-structure.md, Collections)."""

import json
from base64 import urlsafe_b64decode, urlsafe_b64encode
from datetime import date, timedelta

import pytest
from sqlalchemy import select

from backend.models import Game
from backend.tests.factories import make_user


def ids(body):
    return [card["id"] for card in body["games"]]


def b64decode(value: str) -> bytes:
    return urlsafe_b64decode(value + "=" * (-len(value) % 4))


def b64encode(value: bytes) -> str:
    return urlsafe_b64encode(value).decode("ascii").rstrip("=")


def games_in_soonest_first_order(official_game, now, count):
    """``count`` active games; pairs share a start time, so ties are ordered too."""
    games = [
        official_game(starts_at=now + timedelta(days=1, hours=index // 2))
        for index in range(count)
    ]
    return [str(game.id) for game in sorted(games, key=lambda g: (g.starts_at, g.id))]


@pytest.mark.page("F28", 6)
def test_games_come_in_batches_of_24_and_the_next_batch_continues_in_order(
    now, official_game, official_games
):
    expected = games_in_soonest_first_order(official_game, now, 30)

    first = official_games()
    second = official_games(cursor=first["next_cursor"])

    assert len(first["games"]) == 24
    assert first["limit"] == 24
    assert first["has_more"] is True
    assert second["has_more"] is False
    assert second["next_cursor"] is None
    assert ids(first) + ids(second) == expected


@pytest.mark.parametrize("limit", [5, 100])
def test_a_batch_size_the_browser_asks_for_is_ignored(
    now, official_game, official_games, limit
):
    expected = games_in_soonest_first_order(official_game, now, 26)

    body = official_games(limit=limit)

    assert ids(body) == expected[:24]
    assert body["limit"] == 24
    assert body["has_more"] is True


def test_a_changed_load_more_position_is_refused(
    db, now, client, firebase, staff, official_game, official_games
):
    games_in_soonest_first_order(official_game, now, 26)
    cursor = official_games()["next_cursor"]
    encoded_body, signature = cursor.split(".")
    body = json.loads(b64decode(encoded_body))
    body["payload"]["starts_at"] = (now - timedelta(days=30)).isoformat()
    changed = f"{b64encode(json.dumps(body).encode())}.{signature}"
    before = db.execute(select(Game.__table__)).all()

    response = client.get(
        "/admin/official-games",
        params={"cursor": changed},
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "cursor is invalid."
    assert db.execute(select(Game.__table__)).all() == before


@pytest.mark.parametrize(
    "params, other_admin",
    [
        ({"view": "full"}, False),
        ({"search": "field"}, False),
        ({"starts_on": date(2027, 1, 4).isoformat()}, False),
        ({}, True),
    ],
    ids=["tab", "search", "date", "administrator"],
)
def test_a_load_more_position_from_another_list_or_administrator_is_refused(
    db, now, client, firebase, staff, official_game, official_games, params, other_admin
):
    games_in_soonest_first_order(official_game, now, 26)
    cursor = official_games()["next_cursor"]
    viewer = (
        make_user(db, role="admin", date_of_birth=date(1990, 1, 1))
        if other_admin
        else staff
    )
    before = db.execute(select(Game.__table__)).all()

    response = client.get(
        "/admin/official-games",
        params={**params, "cursor": cursor},
        headers=firebase.sign_in(viewer),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "cursor does not match the current query."
    assert db.execute(select(Game.__table__)).all() == before
