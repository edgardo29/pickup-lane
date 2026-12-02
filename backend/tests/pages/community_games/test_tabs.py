"""F32 lifecycle tabs and their order (Sections 3.1 and 4.1).

Each test adds one community game in every tab, then more games in the tab it
checks, so it proves the tab holds only its own games, in order.
"""

from datetime import timedelta

import pytest


def ids(body):
    return [card["id"] for card in body["games"]]


@pytest.fixture
def one_game_in_each_tab(clock, publish, fill, join, leave, host_cancel, end):
    """One community game in each tab: Active, Full, Completed, Cancelled,
    Expired, and Removed, plus two games that filled and then had a player
    leave, which belong in Active again: one left on time, and one left late,
    under 24 hours before the start. The ended games start within the next
    hours and the clock then moves a day on, so they are in the past; the late
    leaver's game starts 12 hours after that, and the other Active and Full
    games five or six days after that."""

    def create():
        start = clock.now
        ended = {
            status: publish(start + timedelta(hours=1))
            for status in ("completed", "expired", "removed")
        }
        cancelled = publish(start + timedelta(hours=1))
        host_cancel(cancelled)
        clock.advance(timedelta(days=1))
        for status, game in ended.items():
            end(game, status)

        full = publish(clock.now + timedelta(days=5), format_label="3v3", total_spots=6)
        fill(full)
        # Every spot was taken until a player left, freeing a spot.
        reopened = publish(
            clock.now + timedelta(days=6), format_label="3v3", total_spots=6
        )
        join(reopened, guests=2)
        leaving = join(reopened)
        join(reopened)
        leave(reopened, player=leaving)
        # The same, but the player left late: under 24 hours before the start.
        reopened_late = publish(
            clock.now + timedelta(hours=12), format_label="3v3", total_spots=6
        )
        join(reopened_late, guests=2)
        leaving_late = join(reopened_late)
        join(reopened_late)
        leave(reopened_late, player=leaving_late)
        return {
            **ended,
            "cancelled": cancelled,
            "active": publish(clock.now + timedelta(days=5)),
            "full": full,
            "reopened": reopened,
            "reopened_late": reopened_late,
        }

    return create


@pytest.mark.page("F32", 1)
def test_active_lists_only_active_community_games_with_open_spots_soonest_first(
    now, clock, one_game_in_each_tab, publish, community_games
):
    others = one_game_in_each_tab()
    later = publish(clock.now + timedelta(days=3))
    soonest = publish(clock.now + timedelta(days=1))
    # Still active an hour after it started: a game's tab follows its status.
    started = publish(clock.now + timedelta(hours=1))
    clock.advance(timedelta(hours=2))

    assert ids(community_games()) == [
        str(started.id),
        str(others["reopened_late"].id),
        str(soonest.id),
        str(later.id),
        str(others["active"].id),
        str(others["reopened"].id),
    ]


@pytest.mark.page("F32", 2)
def test_full_lists_only_active_community_games_with_every_spot_taken_soonest_first(
    now, clock, one_game_in_each_tab, publish, fill, end, community_games
):
    # A game that filled up, was played, and completed: every spot stays taken.
    played = publish(clock.now + timedelta(hours=1), format_label="3v3", total_spots=6)
    fill(played)
    clock.advance(timedelta(hours=3))
    end(played, "completed")
    others = one_game_in_each_tab()
    later = publish(clock.now + timedelta(days=3), format_label="3v3", total_spots=6)
    soonest = publish(clock.now + timedelta(days=1), format_label="3v3", total_spots=6)
    for game in (later, soonest):
        fill(game)

    assert ids(community_games(view="full")) == [
        str(soonest.id),
        str(later.id),
        str(others["full"].id),
    ]


@pytest.fixture
def two_more_ended(clock, publish, host_cancel, end):
    """Two more games ended with ``game_status``: one that started two hours
    ago and one that started an hour ago."""

    def create(game_status):
        start = clock.now
        earlier = publish(start + timedelta(hours=1))
        recent = publish(start + timedelta(hours=2))
        if game_status == "cancelled":
            host_cancel(earlier)
            host_cancel(recent)
        clock.advance(timedelta(hours=3))
        if game_status != "cancelled":
            end(earlier, game_status)
            end(recent, game_status)
        return earlier, recent

    return create


@pytest.mark.page("F32", 3)
def test_completed_lists_only_completed_games_most_recent_first(
    now, one_game_in_each_tab, two_more_ended, community_games
):
    earlier, recent = two_more_ended("completed")
    others = one_game_in_each_tab()

    assert ids(community_games(view="completed")) == [
        str(others["completed"].id),
        str(recent.id),
        str(earlier.id),
    ]


@pytest.mark.page("F32", 3)
def test_cancelled_lists_only_cancelled_games_most_recent_first(
    now, one_game_in_each_tab, two_more_ended, community_games
):
    earlier, recent = two_more_ended("cancelled")
    others = one_game_in_each_tab()

    assert ids(community_games(view="cancelled")) == [
        str(others["cancelled"].id),
        str(recent.id),
        str(earlier.id),
    ]


@pytest.mark.page("F32", 3)
def test_expired_lists_only_expired_games_most_recent_first(
    now, one_game_in_each_tab, two_more_ended, community_games
):
    earlier, recent = two_more_ended("expired")
    others = one_game_in_each_tab()

    assert ids(community_games(view="expired")) == [
        str(others["expired"].id),
        str(recent.id),
        str(earlier.id),
    ]


@pytest.mark.page("F32", 3)
def test_removed_lists_only_removed_games_most_recent_first(
    now, one_game_in_each_tab, two_more_ended, community_games
):
    earlier, recent = two_more_ended("removed")
    others = one_game_in_each_tab()

    assert ids(community_games(view="removed")) == [
        str(others["removed"].id),
        str(recent.id),
        str(earlier.id),
    ]
