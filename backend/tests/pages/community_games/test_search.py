"""F32 search (Section 3.2).

Each search test publishes the matching game twice, once active and once
cancelled by its host, and an active game that does not match. Searching the
Active tab must return only the active match. Search terms are chosen so they
match only the field under test: every other game is a 7v7 game in Chicago,
Illinois, at a "Park <hex>" venue, hosted by "Test User <hex>" with an
"user-<hex>@example.test" email.
"""

from datetime import timedelta

import pytest


def ids(body):
    return [card["id"] for card in body["games"]]


@pytest.fixture
def match_in_two_tabs(clock, publish, host_cancel):
    """Publish a matching game in Active and another in Cancelled, plus an
    active game that does not match. Returns the active match. ``hosts`` gives
    each matching game its own host."""

    def create(*, hosts=(None, None), **values):
        active = publish(clock.now + timedelta(days=2), host=hosts[0], **values)
        cancelled = publish(clock.now + timedelta(days=3), host=hosts[1], **values)
        host_cancel(cancelled)
        publish(clock.now + timedelta(days=1))
        return active

    return create


@pytest.mark.page("F32", 4)
def test_a_title_search_returns_matching_games_in_the_current_tab(
    now, match_in_two_tabs, community_games
):
    # The format is only in the title, which is "<venue> <format>".
    match = match_in_two_tabs(format_label="5v5", total_spots=10)

    assert ids(community_games(query="5v5")) == [str(match.id)]


@pytest.mark.page("F32", 4)
def test_a_venue_search_returns_matching_games_in_the_current_tab(
    now, match_in_two_tabs, community_games
):
    match = match_in_two_tabs(venue_name="Harrison Park")

    assert ids(community_games(query="Harrison")) == [str(match.id)]


@pytest.mark.page("F32", 4)
def test_a_host_name_search_returns_matching_games_in_the_current_tab(
    now, match_in_two_tabs, make_host, community_games
):
    hosts = [make_host(first_name="Marisol", last_name="Quintero") for _ in range(2)]
    match = match_in_two_tabs(hosts=hosts)

    assert ids(community_games(query="Marisol Quintero")) == [str(match.id)]


@pytest.mark.page("F32", 4)
def test_a_host_email_search_returns_matching_games_in_the_current_tab(
    now, match_in_two_tabs, make_host, community_games
):
    hosts = [
        make_host(email="goalkeeper22@example.test"),
        make_host(email="goalkeeper22.alt@example.test"),
    ]
    match = match_in_two_tabs(hosts=hosts)

    assert ids(community_games(query="goalkeeper22")) == [str(match.id)]


@pytest.mark.page("F32", 4)
def test_a_city_search_returns_matching_games_in_the_current_tab(
    now, match_in_two_tabs, community_games
):
    match = match_in_two_tabs(city="Evanston")

    assert ids(community_games(query="Evanst")) == [str(match.id)]


@pytest.mark.page("F32", 4)
def test_part_of_a_state_name_returns_the_games_in_that_state_in_the_current_tab(
    now, match_in_two_tabs, community_games
):
    # Games store the two-letter code the form offers: "WI" for Wisconsin.
    match = match_in_two_tabs(city="Milwaukee", state="WI")

    assert ids(community_games(query="wiscon")) == [str(match.id)]


@pytest.mark.page("F32", 10)
def test_a_search_with_no_matches_returns_no_games_and_no_next_batch(
    now, clock, publish, community_games
):
    for days in range(1, 26):
        publish(clock.now + timedelta(days=days % 20 + 1, minutes=days))

    body = community_games(query="Zanzibar")

    assert body["games"] == []
    assert body["total_count"] == 0
    assert body["has_more"] is False
    assert body["next_cursor"] is None
