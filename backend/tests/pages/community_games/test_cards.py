"""F32 card contents and the overall count (Section 3.3)."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

CHICAGO = ZoneInfo("America/Chicago")


def card_for(body, game):
    return next(card for card in body["games"] if card["id"] == str(game.id))


def test_a_card_carries_the_game_details_the_card_shows(
    now, clock, make_host, publish, community_games
):
    host = make_host(first_name="Marisol", last_name="Quintero")
    # 8:30 PM in Chicago is already the next day in UTC.
    local_date = (clock.now.astimezone(CHICAGO) + timedelta(days=3)).date()
    starts_at = datetime(
        local_date.year, local_date.month, local_date.day, 20, 30, tzinfo=CHICAGO
    )
    game = publish(
        starts_at,
        venue_name="Harrison Park",
        city="Chicago",
        state="IL",
        price_per_player_cents=1250,
        host=host,
    )

    card = card_for(community_games(), game)

    assert card["title"] == "Harrison Park 7v7"
    assert card["venue_name"] == "Harrison Park"
    assert card["city"] == "Chicago"
    assert card["state"] == "IL"
    assert datetime.fromisoformat(card["starts_at"]) == starts_at
    assert datetime.fromisoformat(card["ends_at"]) == starts_at + timedelta(hours=2)
    assert card["starts_on_local"] == local_date.isoformat()
    assert card["timezone"] == "America/Chicago"
    assert card["host"]["display_name"] == "Marisol Quintero"
    assert card["total_spots"] == 14
    assert card["price_per_player_cents"] == 1250


def test_confirmed_spots_count_the_host_players_and_guests_but_not_the_waitlist_or_players_who_left(
    now, clock, publish, join, leave, community_games
):
    game = publish(clock.now + timedelta(days=2), format_label="3v3", total_spots=6)
    left = join(game, guests=1)
    leave(game, player=left)
    # Under 24 hours before the start, a player who leaves leaves late.
    clock.advance(timedelta(days=1, hours=12))
    left_late = join(game)
    leave(game, player=left_late)
    join(game, guests=2)
    join(game, guests=1)
    # The game is full: the next player waits.
    join(game)

    card = card_for(community_games(view="full"), game)

    # The host, a player with two guests, and a player with one guest.
    assert card["participant_summary"]["confirmed_count"] == 6


def test_the_overall_count_is_every_game_in_the_tab_and_search_not_only_the_batch(
    now, clock, publish, host_cancel, community_games
):
    for number in range(25):
        publish(
            clock.now + timedelta(days=1, hours=number),
            venue_name=f"Harrison Park {number}",
        )
    host_cancel(publish(clock.now + timedelta(days=3), venue_name="Harrison Park 99"))
    publish(clock.now + timedelta(days=3))

    body = community_games(query="Harrison")

    assert len(body["games"]) == 24
    assert body["total_count"] == 25
