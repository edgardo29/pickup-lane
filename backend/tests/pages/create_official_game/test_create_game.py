"""F29 creating an official game: what is saved, its title, and its log entry
(Sections 3.1-3.4, 4.1, and 4.6), and the settings staff cannot send."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import AdminAction, Game, GameParticipant, Venue
from backend.tests.pages.create_official_game.conftest import game_request, new_location


def count(db, model):
    return db.scalar(select(func.count(model.id)))


@pytest.mark.page("F29", 1)
def test_the_game_is_created_as_a_published_active_official_game(
    db, now, staff, create_game
):
    starts_at = now + timedelta(days=5)
    request = game_request(
        starts_at=starts_at,
        venue=new_location(neighborhood="West Loop"),
        format_label="8v8",
        game_player_group="women",
        skill_level="advanced",
        environment_type="indoor",
        total_spots=18,
        price_per_player_cents=2000,
        allow_guests=False,
        max_guests_per_booking=1,
        waitlist_enabled=False,
        is_chat_enabled=False,
        parking_notes="Park on Ogden Avenue.",
    )

    response = create_game(request)

    assert response.status_code == 201, response.text
    game = db.get(Game, response.json()["game"]["id"])
    assert (
        game.game_type,
        game.publish_status,
        game.game_status,
        game.public_visibility_status,
        game.join_enforcement_status,
        game.payment_collection_type,
        game.policy_mode,
        game.currency,
        game.host_user_id,
        game.created_by_user_id,
    ) == (
        "official",
        "published",
        "active",
        "visible",
        "open",
        "in_app",
        "official_standard",
        "USD",
        None,
        staff.id,
    )
    assert game.published_at is not None
    assert (game.starts_at, game.ends_at) == (starts_at, starts_at + timedelta(hours=1))
    assert (
        game.format_label,
        game.game_player_group,
        game.skill_level,
        game.environment_type,
        game.total_spots,
        game.price_per_player_cents,
        game.allow_guests,
        game.max_guests_per_booking,
        game.waitlist_enabled,
        game.is_chat_enabled,
        game.parking_notes,
    ) == (
        "8v8",
        "women",
        "advanced",
        "indoor",
        18,
        2000,
        False,
        1,
        False,
        False,
        "Park on Ogden Avenue.",
    )
    assert (
        game.venue_name_snapshot,
        game.address_snapshot,
        game.city_snapshot,
        game.state_snapshot,
        game.neighborhood_snapshot,
    ) == (
        "Union Park",
        "1501 W Randolph St, Chicago, IL 60607",
        "Chicago",
        "IL",
        "West Loop",
    )
    players = db.scalar(
        select(func.count(GameParticipant.id)).where(GameParticipant.game_id == game.id)
    )
    assert players == 0


@pytest.mark.page("F29", 1)
def test_the_title_is_the_reused_facilitys_own_name_and_the_format(
    db, now, saved_venue, create_game
):
    saved_venue(
        name="Union Park", address_line_1="1501 W Randolph St", postal_code="60607"
    )

    response = create_game(
        game_request(
            starts_at=now + timedelta(days=5),
            venue=new_location(name="  union   PARK "),
            format_label="5v5",
            total_spots=10,
        )
    )

    assert response.status_code == 201, response.text
    assert response.json()["game"]["title"] == "Union Park 5v5"
    assert db.get(Game, response.json()["game"]["id"]).title == "Union Park 5v5"


@pytest.mark.page("F29", 1)
def test_the_creation_is_recorded_in_the_admin_action_log(db, now, staff, create_game):
    response = create_game(game_request(starts_at=now + timedelta(days=5)))

    assert response.status_code == 201, response.text
    game = db.get(Game, response.json()["game"]["id"])
    actions = db.scalars(
        select(AdminAction).where(AdminAction.target_game_id == game.id)
    ).all()
    assert [
        (
            action.action_type,
            action.outcome,
            action.admin_user_id,
            action.target_venue_id,
        )
        for action in actions
    ] == [("create_official_game", "succeeded", staff.id, game.venue_id)]


@pytest.mark.page("F29", 14)
@pytest.mark.parametrize(
    "setting",
    [
        {"host_user_id": "00000000-0000-4000-8000-000000000001"},
        {"participants": [{"user_id": "00000000-0000-4000-8000-000000000001"}]},
        {"payment_collection_type": "external_host"},
        {"game_type": "community"},
        {"policy_mode": "custom_hosted"},
        {"title": "Staff typed title"},
    ],
    ids=["host", "roster", "payment", "game_type", "policy", "title"],
)
def test_a_creation_that_sends_settings_staff_cannot_set_is_rejected(
    db, now, create_game, setting
):
    games_before, venues_before = count(db, Game), count(db, Venue)

    response = create_game(game_request(starts_at=now + timedelta(days=5), **setting))

    assert response.status_code == 422, response.text
    assert (count(db, Game), count(db, Venue)) == (games_before, venues_before)


@pytest.mark.page("F29", 19)
def test_a_parking_note_longer_than_160_characters_is_rejected(db, now, create_game):
    games_before, venues_before = count(db, Game), count(db, Venue)

    response = create_game(
        game_request(starts_at=now + timedelta(days=5), parking_notes="P" * 161)
    )

    assert response.status_code == 422, response.text
    assert (count(db, Game), count(db, Venue)) == (games_before, venues_before)


@pytest.mark.page("F29", 19)
def test_a_parking_note_of_160_characters_is_saved(db, now, create_game):
    note = "P" * 160

    response = create_game(
        game_request(starts_at=now + timedelta(days=5), parking_notes=note)
    )

    assert response.status_code == 201, response.text
    assert db.get(Game, response.json()["game"]["id"]).parking_notes == note
