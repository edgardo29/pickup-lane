"""F29 the new venue staff enter: reusing a saved facility or creating a new
one (Section 4.3; database architecture, Section 3.6)."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import Game, Venue
from backend.tests.pages.create_official_game.conftest import game_request, new_location


def count_venues(db):
    return db.scalar(select(func.count(Venue.id)))


@pytest.mark.page("F29", 3)
def test_an_approved_facility_with_a_saved_venue_is_reused(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Union Park", address_line_1="1501 W Randolph St", postal_code="60607"
    )
    venues_before = count_venues(db)

    response = create_game(game_request(starts_at=now + timedelta(days=5)))

    assert response.status_code == 201, response.text
    assert db.get(Game, response.json()["game"]["id"]).venue_id == existing.id
    assert count_venues(db) == venues_before


@pytest.mark.page("F29", 3)
def test_a_facility_awaiting_review_is_reused_without_changing_its_status(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Union Park",
        address_line_1="1501 W Randolph St",
        postal_code="60607",
        venue_status="pending_review",
    )
    venues_before = count_venues(db)

    response = create_game(game_request(starts_at=now + timedelta(days=5)))

    assert response.status_code == 201, response.text
    assert db.get(Game, response.json()["game"]["id"]).venue_id == existing.id
    assert count_venues(db) == venues_before
    db.refresh(existing)
    assert (existing.venue_status, existing.approved_by_user_id) == (
        "pending_review",
        None,
    )


@pytest.mark.page("F29", 3)
def test_a_reused_facility_keeps_its_neighborhood_and_the_game_keeps_the_entered_one(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Union Park",
        address_line_1="1501 W Randolph St",
        postal_code="60607",
        neighborhood="Near West Side",
    )

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(neighborhood="West Loop"),
        )
    )

    assert response.status_code == 201, response.text
    game = db.get(Game, response.json()["game"]["id"])
    assert (game.venue_id, game.neighborhood_snapshot) == (existing.id, "West Loop")
    db.refresh(existing)
    assert existing.neighborhood == "Near West Side"


@pytest.mark.page("F29", 16)
def test_a_facility_not_yet_recorded_gets_a_new_venue(db, now, staff, create_game):
    venues_before = count_venues(db)

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(neighborhood="West Loop"),
        )
    )

    assert response.status_code == 201, response.text
    assert count_venues(db) == venues_before + 1
    venue = db.get(Venue, db.get(Game, response.json()["game"]["id"]).venue_id)
    assert (
        venue.name,
        venue.address_line_1,
        venue.city,
        venue.state,
        venue.postal_code,
        venue.country_code,
        venue.neighborhood,
        venue.venue_status,
        venue.created_by_user_id,
        venue.approved_by_user_id,
        venue.is_active,
    ) == (
        "Union Park",
        "1501 W Randolph St",
        "Chicago",
        "IL",
        "60607",
        "US",
        "West Loop",
        "approved",
        staff.id,
        staff.id,
        True,
    )
    assert venue.approved_at is not None


@pytest.mark.page("F29", 16)
def test_a_different_facility_at_an_address_already_in_use_gets_a_new_venue(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Union Park", address_line_1="1501 W Randolph St", postal_code="60607"
    )
    venues_before = count_venues(db)

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(name="West Loop Futsal Center"),
        )
    )

    assert response.status_code == 201, response.text
    venue_id = db.get(Game, response.json()["game"]["id"]).venue_id
    assert venue_id != existing.id
    assert db.get(Venue, venue_id).name == "West Loop Futsal Center"
    assert count_venues(db) == venues_before + 1


@pytest.mark.page("F29", 17)
@pytest.mark.parametrize(
    ("saved", "entered"),
    [
        (
            {"name": "Union Park", "address_line_1": "1501 W Randolph St"},
            {"name": "UNION  park.", "address_line_1": " 1501 w. randolph st, "},
        ),
        (
            {"name": "Union Park", "address_line_1": "1501 W Randolph St"},
            {"name": "Union Park", "address_line_1": "1501 West Randolph Street"},
        ),
        (
            {"name": "Union Park", "address_line_1": "1501 North Ave"},
            {"name": "Union Park", "address_line_1": "1501 N Avenue"},
        ),
        (
            {"name": "Union Park", "address_line_1": "1501 W Randolph St Suite 200"},
            {
                "name": "Union Park",
                "address_line_1": "1501 W Randolph Street Suite 200",
            },
        ),
        (
            {"name": "Lou's Sports-Plex", "address_line_1": "1501 W Randolph St"},
            {"name": "Lous Sports Plex", "address_line_1": "1501 W Randolph St"},
        ),
        (
            {"name": "Union Park", "address_line_1": "1501 Randolph St NW"},
            {"name": "Union Park", "address_line_1": "1501 Randolph Street Northwest"},
        ),
    ],
    ids=[
        "case_spacing_punctuation",
        "street_and_direction",
        "avenue",
        "before_a_suite",
        "apostrophe_and_hyphen",
        "type_before_a_direction",
    ],
)
def test_a_new_venue_differing_only_by_format_or_standard_abbreviation_reuses_it(
    db, now, saved_venue, create_game, saved, entered
):
    existing = saved_venue(postal_code="60607", **saved)
    venues_before = count_venues(db)

    response = create_game(
        game_request(starts_at=now + timedelta(days=5), venue=new_location(**entered))
    )

    assert response.status_code == 201, response.text
    assert db.get(Game, response.json()["game"]["id"]).venue_id == existing.id
    assert count_venues(db) == venues_before


@pytest.mark.page("F29", 3)
def test_a_saved_venue_with_a_zip_plus_four_code_is_reused(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Union Park", address_line_1="1501 W Randolph St", postal_code="60607-1234"
    )
    venues_before = count_venues(db)

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(postal_code="60607-1234"),
        )
    )

    assert response.status_code == 201, response.text
    assert db.get(Game, response.json()["game"]["id"]).venue_id == existing.id
    assert count_venues(db) == venues_before


@pytest.mark.page("F29", 16)
def test_a_facility_in_another_suite_at_the_same_street_address_gets_a_new_venue(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Union Park",
        address_line_1="1501 W Randolph St Suite 200",
        postal_code="60607",
    )
    venues_before = count_venues(db)

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(address_line_1="1501 W Randolph Street Suite 300"),
        )
    )

    assert response.status_code == 201, response.text
    assert db.get(Game, response.json()["game"]["id"]).venue_id != existing.id
    assert count_venues(db) == venues_before + 1


@pytest.mark.page("F29", 16)
def test_a_venue_name_is_never_abbreviated_so_a_different_name_gets_a_new_venue(
    db, now, saved_venue, create_game
):
    existing = saved_venue(
        name="Lincoln Park North",
        address_line_1="1501 W Randolph St",
        postal_code="60607",
    )
    venues_before = count_venues(db)

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(name="Lincoln Park N"),
        )
    )

    assert response.status_code == 201, response.text
    venue_id = db.get(Game, response.json()["game"]["id"]).venue_id
    assert venue_id != existing.id
    assert db.get(Venue, venue_id).name == "Lincoln Park N"
    assert count_venues(db) == venues_before + 1


@pytest.mark.page("F29", 16)
def test_a_street_type_word_outside_its_usual_place_is_not_abbreviated(
    db, now, saved_venue, create_game
):
    # "St" starts the street's name here, so it is not read as "Street".
    existing = saved_venue(
        name="Union Park", address_line_1="1501 St Louis Ave", postal_code="60607"
    )
    venues_before = count_venues(db)

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(address_line_1="1501 Street Louis Ave"),
        )
    )

    assert response.status_code == 201, response.text
    venue_id = db.get(Game, response.json()["game"]["id"]).venue_id
    assert venue_id != existing.id
    assert db.get(Venue, venue_id).address_line_1 == "1501 Street Louis Ave"
    assert count_venues(db) == venues_before + 1
