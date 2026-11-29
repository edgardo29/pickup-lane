"""F14 what publishing a community game creates."""

import uuid
from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import (
    Booking,
    CommunityGameDetail,
    Game,
    GameParticipant,
    Payment,
    Venue,
)

from .conftest import game_request, make_host, publish


def published_game(db, response):
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "published"
    return db.get(Game, uuid.UUID(response.json()["game"]["id"]))


@pytest.mark.page("F14", 2)
def test_a_free_game_with_no_host_payment_method_publishes_with_its_details(
    clock, db, client, firebase
):
    host = make_host(db)
    starts_at = clock.now + timedelta(days=3)

    game = published_game(db, publish(client, firebase, host, game_request(starts_at)))

    assert game.game_type == "community"
    assert game.publish_status == "published"
    assert game.game_status == "active"
    assert game.starts_at == starts_at
    assert game.ends_at == starts_at + timedelta(hours=2)
    assert game.format_label == "7v7"
    assert game.game_player_group == "coed"
    assert game.skill_level == "intermediate"
    assert game.environment_type == "outdoor"
    assert game.total_spots == 14
    assert game.price_per_player_cents == 0
    assert game.payment_collection_type == "none"
    assert game.venue_name_snapshot == "Harrison Park"
    assert game.address_snapshot == "1824 S Wood St, Chicago, IL 60608"
    assert game.neighborhood_snapshot == "Pilsen"
    assert game.game_notes == "Meet at the north field."
    assert game.custom_rules_text == "Bring a light and a dark shirt."
    assert game.parking_notes == "Street parking on Wood St."
    details = db.scalar(
        select(CommunityGameDetail).where(CommunityGameDetail.game_id == game.id)
    )
    assert details.payment_methods_snapshot == []


@pytest.mark.page("F14", 2)
def test_publication_creates_the_game_venue_host_place_and_details_together(
    clock, db, client, firebase
):
    host = make_host(db)

    game = published_game(
        db,
        publish(client, firebase, host, game_request(clock.now + timedelta(days=3))),
    )

    venue = db.get(Venue, game.venue_id)
    assert (venue.name, venue.address_line_1, venue.postal_code) == (
        "Harrison Park",
        "1824 S Wood St",
        "60608",
    )
    places = db.scalars(
        select(GameParticipant).where(GameParticipant.game_id == game.id)
    ).all()
    assert [(p.user_id, p.participant_type, p.participant_status) for p in places] == [
        (host.id, "host", "confirmed")
    ]
    assert game.host_user_id == host.id
    assert game.created_by_user_id == host.id
    assert (
        db.scalar(
            select(CommunityGameDetail).where(CommunityGameDetail.game_id == game.id)
        )
        is not None
    )


@pytest.mark.page("F14", 3)
def test_a_paid_game_publishes_with_two_host_payment_methods_paid_outside_the_app(
    clock, db, client, firebase
):
    host = make_host(db)
    methods = [
        {"type": "venmo", "value": "@harrison-host"},
        {"type": "cash", "value": "Cash"},
    ]

    game = published_game(
        db,
        publish(
            client,
            firebase,
            host,
            game_request(
                clock.now + timedelta(days=3),
                price_per_player_cents=800,
                payment_methods_snapshot=methods,
            ),
        ),
    )

    assert game.price_per_player_cents == 800
    # Players pay the host directly; Pickup Lane takes no player payment.
    assert game.payment_collection_type == "external_host"
    details = db.scalar(
        select(CommunityGameDetail).where(CommunityGameDetail.game_id == game.id)
    )
    assert details.payment_methods_snapshot == methods
    assert db.scalar(select(Booking).where(Booking.game_id == game.id)) is None
    assert (
        db.scalar(
            select(Payment).where(
                Payment.game_id == game.id,
                Payment.payment_type != "community_publish_fee",
            )
        )
        is None
    )


@pytest.mark.page("F14", 17)
def test_the_published_games_title_is_the_venue_name_and_format(
    clock, db, client, firebase
):
    host = make_host(db)

    game = published_game(
        db,
        publish(
            client,
            firebase,
            host,
            game_request(
                clock.now + timedelta(days=3), format_label="9v9", total_spots=18
            ),
        ),
    )

    assert game.title == "Harrison Park 9v9"


@pytest.mark.page("F14", 2)
@pytest.mark.parametrize(
    ("format_label", "total_spots", "host_guest_max"),
    [("3v3", 6, 2), ("7v7", 14, 6), ("11v11", 22, 10)],
)
def test_a_new_game_allows_guests_and_waitlisting_with_a_host_guest_limit_by_format(
    clock, db, client, firebase, format_label, total_spots, host_guest_max
):
    """Create Game, Section 4.3: the host guest limit is one less than a side."""
    host = make_host(db)

    game = published_game(
        db,
        publish(
            client,
            firebase,
            host,
            game_request(
                clock.now + timedelta(days=3),
                format_label=format_label,
                total_spots=total_spots,
            ),
        ),
    )

    assert game.allow_guests is True
    assert game.waitlist_enabled is True
    assert game.host_guest_max == host_guest_max
