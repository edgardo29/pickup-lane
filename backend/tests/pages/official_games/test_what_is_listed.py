"""F28 what is listed: published official games only (Section 4.1).

A community game is built as publishing creates it, with its details and the
host's own roster place. No workflow deletes or unpublishes an official game
today, so those games carry what the database allows.
"""

from datetime import timedelta

import pytest

from backend.models import User
from backend.tests.factories import (
    make_community_game_detail,
    make_game,
    make_participant,
)


def ids(body):
    return [card["id"] for card in body["games"]]


@pytest.mark.page("F28", 10)
def test_a_community_game_is_not_listed(db, now, official_game, official_games):
    listed = official_game(starts_at=now + timedelta(days=1))
    community = make_game(db, game_type="community", starts_at=now + timedelta(days=1))
    make_community_game_detail(db, game=community)
    make_participant(
        db,
        game=community,
        user=db.get(User, community.host_user_id),
        participant_type="host",
        price_cents=0,
        roster_order=1,
    )

    assert ids(official_games()) == [str(listed.id)]


@pytest.mark.page("F28", 10)
def test_a_deleted_official_game_is_not_listed(now, official_game, official_games):
    listed = official_game(starts_at=now + timedelta(days=1))
    official_game(starts_at=now + timedelta(days=1), deleted_at=now)

    assert ids(official_games()) == [str(listed.id)]


@pytest.mark.parametrize("publish_status", ["draft", "archived"])
def test_an_unpublished_official_game_is_not_listed(
    now, official_game, official_games, publish_status
):
    listed = official_game(starts_at=now + timedelta(days=1))
    official_game(
        starts_at=now + timedelta(days=1),
        publish_status=publish_status,
        published_at=None,
    )

    assert ids(official_games()) == [str(listed.id)]
