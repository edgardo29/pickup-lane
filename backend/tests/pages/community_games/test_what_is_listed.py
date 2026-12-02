"""F32 lists only community games, and never deleted ones (Section 4.2)."""

from datetime import timedelta

import pytest

from backend.tests.factories import make_game, make_venue


def ids(body):
    return [card["id"] for card in body["games"]]


@pytest.mark.page("F32", 11)
def test_an_official_game_is_not_listed(
    db, now, clock, staff, publish, community_games
):
    community = publish(clock.now + timedelta(days=2))
    # An official game as staff create it: published, titled "<venue> <format>",
    # created by staff, and without a host.
    venue = make_venue(db, name="Union Park")
    make_game(
        db,
        starts_at=clock.now + timedelta(days=1),
        venue=venue,
        created_by=staff,
        title="Union Park 7v7",
    )

    assert ids(community_games()) == [str(community.id)]


@pytest.mark.page("F32", 11)
def test_a_deleted_community_game_is_not_listed(
    now, clock, client, firebase, staff, publish, community_games
):
    kept = publish(clock.now + timedelta(days=2))
    deleted = publish(clock.now + timedelta(days=1))
    # Staff delete a community game after confirming their identity.
    response = client.delete(f"/games/{deleted.id}", headers=firebase.sign_in(staff))
    assert response.status_code == 200, response.text

    assert ids(community_games()) == [str(kept.id)]
