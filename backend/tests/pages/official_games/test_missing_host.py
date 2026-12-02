"""F28 Missing host: only active games without an assigned host (Section 3.3).

A host is assigned through the staff host assignment, which needs a confirmed
player. A game without a venue photo also reports the missing photo while it
is active.
"""

from datetime import timedelta

import pytest


def card_for(body, game):
    return next(card for card in body["games"] if card["id"] == str(game.id))


@pytest.mark.page("F28", 5)
def test_an_active_game_without_a_host_is_marked_as_missing_its_host(
    now, stripe, checkout, assign_host, official_game, official_games
):
    hosted = official_game(starts_at=now + timedelta(days=1))
    no_host = official_game(starts_at=now + timedelta(days=2))
    full_no_host = official_game(
        starts_at=now + timedelta(days=3), total_spots=6, format_label="3v3"
    )
    stripe.confirm_status = "succeeded"
    player, _ = checkout(hosted)
    assign_host(hosted, player=player)
    checkout(full_no_host, guest_count=2)
    checkout(full_no_host, guest_count=2)

    active = official_games()
    full = official_games(view="full")

    assert card_for(active, no_host)["host_user_id"] is None
    assert card_for(active, no_host)["issues"] == ["missing_host", "missing_photo"]
    assert card_for(full, full_no_host)["issues"] == ["missing_host", "missing_photo"]
    assert card_for(active, hosted)["host_user_id"] == str(player.id)
    assert card_for(active, hosted)["issues"] == ["missing_photo"]


@pytest.mark.page("F28", 12)
def test_a_completed_game_without_a_host_is_not_marked_as_missing_its_host(
    now, ended_game, official_games
):
    game = ended_game("completed", starts_at=now - timedelta(days=1))

    card = card_for(official_games(view="completed"), game)

    assert card["host_user_id"] is None
    assert card["issues"] == []


@pytest.mark.page("F28", 12)
def test_a_cancelled_game_without_a_host_is_not_marked_as_missing_its_host(
    now, official_game, cancel, official_games
):
    game = official_game(starts_at=now + timedelta(days=1))
    cancel(game)

    card = card_for(official_games(view="cancelled"), game)

    assert card["host_user_id"] is None
    assert card["issues"] == []


@pytest.mark.parametrize("game_status", ["expired", "removed"])
def test_an_expired_or_removed_game_without_a_host_is_not_marked_as_missing_its_host(
    now, ended_game, official_games, game_status
):
    game = ended_game(game_status, starts_at=now - timedelta(days=1))

    card = card_for(official_games(view=game_status), game)

    assert card["host_user_id"] is None
    assert card["issues"] == []
