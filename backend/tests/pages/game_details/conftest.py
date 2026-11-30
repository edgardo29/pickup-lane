"""Test data shared by the F16 Game Details tests.

Games, bookings, and staff edits are built the way the app builds them:
community games as publishing creates them, paid official bookings through
checkout, and official-game changes through the staff edit.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta

from sqlalchemy import select

from backend.models import Booking, GameParticipant, User
from backend.tests.conftest import database_now
from backend.tests.factories import (
    make_booking,
    make_community_game_detail,
    make_game,
    make_participant,
    make_saved_card,
    make_user,
    make_venue,
)

VENMO = {"type": "venmo", "value": "@test-host"}


def player(db, **overrides) -> User:
    """A player whose profile is complete, as Finish Profile leaves it."""
    return make_user(db, date_of_birth=date(1990, 1, 1), **overrides)


def admin(db, **overrides) -> User:
    return player(db, role="admin", **overrides)


def hosted_game(clock, db, host=None, **overrides):
    """A published, active community game two days out, built as publishing builds it.

    The host holds a confirmed place on the roster; the title, address, and
    host guest limit follow the venue and format; a paid game collects payment
    off the app and lists the host's payment method, a free game lists none.
    Returns the game and its host.
    """
    host = host or player(db, hosting_status="eligible")
    venue = make_venue(db)
    format_label = overrides.get("format_label", "7v7")
    price = overrides.get("price_per_player_cents", 1000)
    values = {
        "host": host,
        "venue": venue,
        "created_by": host,
        "starts_at": clock.now + timedelta(days=2),
        "title": f"{venue.name} {format_label}",
        "address_snapshot": (
            f"{venue.address_line_1}, {venue.city}, {venue.state} {venue.postal_code}"
        ),
        "payment_collection_type": "external_host" if price > 0 else "none",
        # The format's side size less one, as publishing sets it.
        "host_guest_max": int(format_label.split("v")[0]) - 1,
    }
    values.update(overrides)
    game = make_game(db, game_type="community", **values)
    make_participant(
        db,
        game=game,
        user=host,
        participant_type="host",
        price_cents=0,
        roster_order=1,
    )
    make_community_game_detail(
        db,
        game=game,
        payment_methods_snapshot=[VENMO] if price > 0 else [],
        payment_instructions_snapshot=None,
    )
    return game, host


def official_game(db, *, starts_at, **overrides):
    """A paid official game as staff create it: no host and no host guests."""
    return make_game(db, game_type="official", starts_at=starts_at, **overrides)


def community_booking(db, game, user=None, *, guests=0):
    """A confirmed community booking as joining creates it: no in-app payment.

    Returns the player and the booking.
    """
    user = user or player(db)
    booking = make_booking(
        db,
        game=game,
        buyer=user,
        payment_status="not_required",
        participant_count=1 + guests,
    )
    make_participant(db, game=game, booking=booking, user=user)
    for _ in range(guests):
        make_participant(
            db, game=game, booking=booking, user=user, participant_type="guest"
        )
    return user, booking


def waitlisted_player(client, firebase, db, game):
    """A player who joined a full community game's waitlist."""
    user = player(db)
    response = client.post(
        f"/games/{game.id}/join", headers=firebase.sign_in(user), json={}
    )
    assert response.json()["status"] == "waitlisted", response.text
    return user


def paying_player(db, **overrides):
    """A complete player with a Stripe customer and one saved card."""
    user = player(
        db, stripe_customer_id=f"cus_test_{uuid.uuid4().hex[:10]}", **overrides
    )
    return user, make_saved_card(db, user=user)


def book_official_game(client, firebase, game, user, card, *, guests=0):
    """Book a paid official game through checkout, as the player does.

    Pass no card when game credit and small-balance coverage pay in full.
    """
    body = {"guest_count": guests}
    if card is not None:
        body["payment_method_id"] = str(card.id)
    response = client.post(
        f"/checkout/games/{game.id}/payment-intent",
        headers=firebase.sign_in(user),
        json=body,
    )
    assert response.status_code == 201, response.text
    return response


def booking_for(db, game, user) -> Booking:
    return db.scalars(
        select(Booking).where(
            Booking.game_id == game.id, Booking.buyer_user_id == user.id
        )
    ).one()


def edit_official_game(db, game, staff, **changes):
    """Save a staff edit to an official game through the Edit Official Game service."""
    # Imported here: this file loads before the test settings are in place,
    # and importing the service at module level would load the app's settings.
    from backend.schemas.admin_official_game_schema import AdminOfficialGameUpdate
    from backend.services.official_game_service import update_official_game

    return update_official_game(
        db,
        admin_user=staff,
        game_id=game.id,
        update_request=AdminOfficialGameUpdate(**changes),
    )


def staff_added_player(db, game, staff, user):
    """A player staff added to an official game through Official Game Manage."""
    # Imported here: this file loads before the test settings are in place.
    from backend.schemas.admin_official_game_schema import AdminOfficialGamePlayerAdd
    from backend.services.official_game_roster_service import add_official_game_player

    return add_official_game_player(
        db,
        admin_user=staff,
        game_id=game.id,
        add_request=AdminOfficialGamePlayerAdd(user_id=user.id, reason="Comped spot"),
    )


def staff_cancel_official_game(db, game, staff):
    """Staff cancel an official game through Official Game Manage's preview and execute."""
    # Imported here: this file loads before the test settings are in place.
    from backend.schemas.admin_official_game_schema import (
        AdminOfficialGameCancelExecute,
    )
    from backend.services.game_cancellation_service import (
        build_official_game_cancellation_preview,
        execute_official_game_cancellation,
    )

    preview = build_official_game_cancellation_preview(
        db, game_id=game.id, admin_user=staff
    )
    return execute_official_game_cancellation(
        db,
        game_id=game.id,
        admin_user=staff,
        cancel_request=AdminOfficialGameCancelExecute(
            preview_token=preview.preview_token, reason="Field closed"
        ),
    )


def staff_removal_preview(db, game, participant):
    """Official Game Manage's preview of removing one roster place."""
    # Imported here: this file loads before the test settings are in place.
    from backend.services.official_game_player_removal_service import (
        preview_official_game_player_removal,
    )

    return preview_official_game_player_removal(
        db, game_id=game.id, participant_id=participant.id
    )


def staff_issue_credit(db, staff, user, booking, amount_cents):
    """Staff issue game credit against a booking through the credit admin service."""
    # Imported here: this file loads before the test settings are in place.
    from backend.schemas.game_credit_schema import GameCreditIssueCreate
    from backend.services.game_credit_admin_service import issue_admin_game_credit

    return issue_admin_game_credit(
        db,
        admin_user=staff,
        payload=GameCreditIssueCreate(
            user_id=user.id,
            amount_cents=amount_cents,
            source_booking_id=booking.id,
            note="Goodwill credit",
        ),
    )


def staff_reverse_credit(db, staff, credit):
    """Staff reverse a game credit through the credit admin service."""
    # Imported here: this file loads before the test settings are in place.
    from backend.schemas.game_credit_schema import GameCreditReverseCreate
    from backend.services.game_credit_admin_service import reverse_admin_game_credit

    return reverse_admin_game_credit(
        db,
        admin_user=staff,
        game_credit_id=credit.id,
        payload=GameCreditReverseCreate(note="Issued in error"),
    )


def roster(db, game):
    """Every non-host roster row as (type, status), sorted."""
    return sorted(
        (row.participant_type, row.participant_status)
        for row in db.scalars(
            select(GameParticipant).where(
                GameParticipant.game_id == game.id,
                GameParticipant.participant_type != "host",
            )
        )
    )


def start_at_database_time(clock, db):
    """Line the test clock up with PostgreSQL's, for tests that also use checkout."""
    clock.move_to(database_now(db))
