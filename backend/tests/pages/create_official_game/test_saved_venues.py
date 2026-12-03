"""F29 searching saved venues and creating a game at a selected one
(Sections 3.2 and 4.3)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from backend.models import Game, Venue
from backend.services.official_game_service import SELECTED_VENUE_UNAVAILABLE_DETAIL
from backend.tests.pages.create_official_game.conftest import game_request


@pytest.fixture
def search_venues(client, firebase, staff):
    def call(search):
        response = client.get(
            "/admin/venues", params={"search": search}, headers=firebase.sign_in(staff)
        )
        assert response.status_code == 200, response.text
        return response.json()["venues"]

    return call


def result(venue):
    """A search result as staff see it: the venue's name and saved location."""
    return {
        "id": str(venue.id),
        "name": venue.name,
        "address_line_1": venue.address_line_1,
        "city": venue.city,
        "state": venue.state,
        "postal_code": venue.postal_code,
        "neighborhood": venue.neighborhood,
    }


def saved_fields(venue):
    """Everything the venue record holds that a game could change."""
    return (
        venue.name,
        venue.address_line_1,
        venue.city,
        venue.state,
        venue.postal_code,
        venue.neighborhood,
        venue.venue_status,
        venue.approved_by_user_id,
        venue.approved_at,
        venue.is_active,
        venue.deleted_at,
    )


def retire(venue, *, deleted):
    """A venue staff took out of use: deleted as the venue delete leaves it, or
    only marked inactive."""
    venue.is_active = False
    venue.venue_status = "inactive"
    if deleted:
        venue.deleted_at = datetime.now(UTC)


@pytest.mark.page("F29", 5)
@pytest.mark.parametrize(
    "search",
    ["union", "Randolph", "Unon Park"],
    ids=["part_of_the_name", "part_of_the_address", "small_typo"],
)
def test_a_search_finds_matching_venues_with_their_name_and_address(
    saved_venue, search_venues, search
):
    union_park = saved_venue(
        name="Union Park",
        address_line_1="1501 W Randolph St",
        postal_code="60607",
        neighborhood="West Loop",
    )
    saved_venue(
        name="Skyline Dome", address_line_1="200 E Ontario St", postal_code="60611"
    )

    assert search_venues(search) == [result(union_park)]


@pytest.mark.page("F29", 5)
@pytest.mark.parametrize("deleted", [True, False], ids=["deleted", "inactive"])
def test_inactive_and_deleted_venues_are_not_found(
    db, saved_venue, search_venues, deleted
):
    union_park = saved_venue(
        name="Union Park", address_line_1="1501 W Randolph St", postal_code="60607"
    )
    retired = saved_venue(
        name="Union Park Annex",
        address_line_1="1525 W Randolph St",
        postal_code="60607",
    )
    retire(retired, deleted=deleted)
    db.flush()

    assert search_venues("union park") == [result(union_park)]


@pytest.mark.page("F29", 6)
def test_a_selected_venue_awaiting_review_is_used_as_saved(
    db, now, saved_venue, create_game
):
    venue = saved_venue(
        name="Union Park",
        address_line_1="1501 W Randolph St",
        postal_code="60607",
        neighborhood="West Loop",
        venue_status="pending_review",
    )
    venues_before = db.scalar(select(func.count(Venue.id)))
    fields_before = saved_fields(venue)

    response = create_game(
        game_request(starts_at=now + timedelta(days=5), venue_id=venue.id)
    )

    assert response.status_code == 201, response.text
    game = db.get(Game, response.json()["game"]["id"])
    assert (
        game.venue_id,
        game.title,
        game.venue_name_snapshot,
        game.address_snapshot,
        game.city_snapshot,
        game.state_snapshot,
        game.neighborhood_snapshot,
    ) == (
        venue.id,
        "Union Park 7v7",
        "Union Park",
        "1501 W Randolph St, Chicago, IL 60607",
        "Chicago",
        "IL",
        "West Loop",
    )
    assert db.scalar(select(func.count(Venue.id))) == venues_before
    db.refresh(venue)
    assert saved_fields(venue) == fields_before
    assert venue.venue_status == "pending_review"


@pytest.mark.page("F29", 22)
def test_a_saved_venue_name_too_long_for_the_title_is_shortened_to_fit(
    db, now, saved_venue, create_game
):
    # A host's location edit can save a venue name of up to 150 characters,
    # longer than a title leaves room for once the format is added.
    long_name = "Union Park " + "North Field Complex " * 7
    long_name = long_name[:150]
    venue = saved_venue(
        name=long_name, address_line_1="1501 W Randolph St", postal_code="60607"
    )

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue_id=venue.id,
            format_label="11v11",
            total_spots=22,
        )
    )

    assert response.status_code == 201, response.text
    expected_title = f"{long_name[:144].rstrip()} 11v11"
    assert len(expected_title) <= 150
    assert response.json()["game"]["title"] == expected_title
    assert db.get(Game, response.json()["game"]["id"]).title == expected_title


@pytest.mark.page("F29", 18)
@pytest.mark.parametrize("deleted", [True, False], ids=["deleted", "inactive"])
def test_a_selected_venue_that_is_no_longer_in_use_is_rejected(
    db, now, saved_venue, create_game, deleted
):
    venue = saved_venue(
        name="Union Park", address_line_1="1501 W Randolph St", postal_code="60607"
    )
    retire(venue, deleted=deleted)
    db.flush()
    games_before = db.scalar(select(func.count(Game.id)))

    response = create_game(
        game_request(starts_at=now + timedelta(days=5), venue_id=venue.id)
    )

    assert response.status_code == 404, response.text
    assert response.json()["detail"] == SELECTED_VENUE_UNAVAILABLE_DETAIL
    assert db.scalar(select(func.count(Game.id))) == games_before
