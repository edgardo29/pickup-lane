"""F16 joining, leaving, and guest changes from Game Details."""

from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import (
    BookingStatusHistory,
    GameParticipant,
    ParticipantStatusHistory,
    Payment,
)
from backend.tests.conftest import database_now
from backend.tests.factories import make_game_credit
from backend.tests.pages.game_details.conftest import (
    book_official_game,
    booking_for,
    community_booking,
    hosted_game,
    official_game,
    paying_player,
    player,
    roster,
)


def join(client, firebase, game, user, **sign_in):
    return client.post(
        f"/games/{game.id}/join", headers=firebase.sign_in(user, **sign_in), json={}
    )


def leave(client, firebase, game, user, **sign_in):
    return client.post(
        f"/games/{game.id}/leave", headers=firebase.sign_in(user, **sign_in), json={}
    )


def remove_guests(client, firebase, game, user, count=1):
    return client.post(
        f"/games/{game.id}/guests/remove",
        headers=firebase.sign_in(user),
        json={"remove_count": count},
    )


def add_booking_guests(client, firebase, game, user, count=1):
    """The add-guest request checkout sends for a community game."""
    return client.post(
        f"/games/{game.id}/booking-guests/add",
        headers=firebase.sign_in(user),
        json={"guest_count": count},
    )


def add_paid_guests(client, firebase, game, user, card, count=1):
    """The add-guest checkout for a paid official game."""
    return client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(user),
        json={"guest_count": count, "payment_method_id": str(card.id)},
    )


def booked_official_player(db, client, firebase):
    """A player who booked a paid official game two days out through checkout."""
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    user, card = paying_player(db)
    book_official_game(client, firebase, game, user, card)
    return game, user, card, booking_for(db, game, user)


def booking_payment_ids(db, booking):
    return set(db.scalars(select(Payment.id).where(Payment.booking_id == booking.id)))


def guest_rows(db, booking):
    return db.scalars(
        select(GameParticipant).where(
            GameParticipant.booking_id == booking.id,
            GameParticipant.participant_type == "guest",
        )
    ).all()


def guest_payment(db, booking, earlier_payment_ids):
    """The booking's payment that is not one of the payments made before."""
    return db.scalars(
        select(Payment).where(
            Payment.booking_id == booking.id, Payment.id.not_in(earlier_payment_ids)
        )
    ).one()


@pytest.mark.page("F16", 5)
def test_a_full_game_with_the_waitlist_on_puts_a_new_party_on_it(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db, total_spots=2)
    community_booking(db, game)

    response = join(client, firebase, game, player(db))

    assert response.status_code == 201, response.text
    assert response.json()["status"] == "waitlisted"
    assert roster(db, game) == [
        ("registered_user", "confirmed"),
        ("registered_user", "waitlisted"),
    ]


@pytest.mark.page("F16", 5)
def test_a_full_game_with_the_waitlist_off_cannot_confirm_a_new_party(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db, total_spots=2, waitlist_enabled=False)
    community_booking(db, game)

    response = join(client, firebase, game, player(db))

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough spots are available for this join."
    assert roster(db, game) == [("registered_user", "confirmed")]


@pytest.mark.page("F16", 7)
def test_leaving_removes_the_player_from_the_roster(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)

    response = leave(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "left_game"
    assert roster(db, game) == [("registered_user", "cancelled")]


@pytest.mark.page("F16", 7)
def test_removing_a_guest_updates_the_roster_and_keeps_the_booking(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    booked, booking = community_booking(db, game, guests=1)

    response = remove_guests(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [
        ("guest", "cancelled"),
        ("registered_user", "confirmed"),
    ]
    db.refresh(booking)
    assert (booking.booking_status, booking.participant_count) == (
        "partially_cancelled",
        1,
    )


@pytest.mark.page("F16", 7)
def test_paid_official_guests_cannot_be_added_outside_checkout(
    db, client, firebase, stripe
):
    game, user, _card, booking = booked_official_player(db, client, firebase)

    response = add_booking_guests(client, firebase, game, user)

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Guest additions for this game are temporarily unavailable."
    )
    assert roster(db, game) == [("registered_user", "confirmed")]
    db.refresh(booking)
    assert booking.participant_count == 1


@pytest.mark.page("F16", 14)
def test_joining_succeeds_just_before_the_five_minute_cutoff(
    clock, db, client, firebase
):
    game, _host = hosted_game(
        clock, db, starts_at=clock.now - timedelta(minutes=4, seconds=59)
    )

    response = join(client, firebase, game, player(db))

    assert response.status_code == 201, response.text
    assert roster(db, game) == [("registered_user", "confirmed")]


@pytest.mark.page("F16", 14)
def test_joining_is_rejected_exactly_five_minutes_after_start(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db, starts_at=clock.now - timedelta(minutes=5))

    response = join(client, firebase, game, player(db))

    assert response.status_code == 400
    assert response.json()["detail"] == "Joining is closed for this game."
    assert roster(db, game) == []


@pytest.mark.page("F16", 14)
def test_guest_changes_are_rejected_after_the_five_minute_cutoff(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db, starts_at=clock.now - timedelta(minutes=5))

    response = client.post(
        f"/games/{game.id}/guests/add",
        headers=firebase.sign_in(host),
        json={"guest_count": 1},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Attendance changes are closed for this game."
    assert roster(db, game) == []


@pytest.mark.page("F16", 15)
def test_a_guest_addition_after_the_last_spot_was_taken_changes_nothing(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db, total_spots=3)
    booked, booking = community_booking(db, game)
    community_booking(db, game)

    response = add_booking_guests(client, firebase, game, booked)

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough spots are available for guests."
    assert roster(db, game) == [
        ("registered_user", "confirmed"),
        ("registered_user", "confirmed"),
    ]
    db.refresh(booking)
    assert booking.participant_count == 1


@pytest.mark.page("F16", 16)
def test_a_cancelled_game_rejects_joining(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    cancelled = client.post(
        f"/games/{game.id}/cancel", headers=firebase.sign_in(host), json={}
    )
    assert cancelled.status_code == 200, cancelled.text

    response = join(client, firebase, game, player(db))

    assert response.status_code == 400
    assert response.json()["detail"] == "This game is not open for joining."
    assert roster(db, game) == []


@pytest.mark.page("F16", 19)
def test_an_unverified_email_cannot_join(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)

    response = join(client, firebase, game, player(db), email_verified=False)

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert roster(db, game) == []


@pytest.mark.page("F16", 19)
def test_an_unverified_email_cannot_change_attendance(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, booking = community_booking(db, game)

    response = leave(client, firebase, game, booked, email_verified=False)

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert roster(db, game) == [("registered_user", "confirmed")]
    db.refresh(booking)
    assert booking.booking_status == "confirmed"


@pytest.mark.page("F16", 20)
def test_a_suspended_confirmed_player_can_leave_an_existing_game(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(
        db, game, player(db, account_status="suspended")
    )

    response = leave(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [("registered_user", "cancelled")]


@pytest.mark.page("F16", 20)
def test_a_suspended_player_cannot_join_a_new_game(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)

    response = join(client, firebase, game, player(db, account_status="suspended"))

    assert response.status_code == 403
    assert response.json()["detail"] == "Active account required."
    assert roster(db, game) == []


@pytest.mark.page("F16", 20)
def test_a_suspended_player_cannot_add_guests_to_an_existing_booking(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    booked, booking = community_booking(
        db, game, player(db, account_status="suspended")
    )

    response = add_booking_guests(client, firebase, game, booked)

    assert response.status_code == 403
    assert response.json()["detail"] == "Active account required."
    assert roster(db, game) == [("registered_user", "confirmed")]
    db.refresh(booking)
    assert booking.participant_count == 1


@pytest.mark.page("F16", 22)
def test_paid_official_guests_are_added_only_after_their_charge_succeeds(
    db, client, firebase, stripe
):
    game, user, card, booking = booked_official_player(db, client, firebase)
    earlier = booking_payment_ids(db, booking)
    stripe.confirm_status = "processing"
    assert add_paid_guests(client, firebase, game, user, card).status_code == 201
    assert [guest.participant_status for guest in guest_rows(db, booking)] == [
        "pending_payment"
    ]

    stripe.report(db, guest_payment(db, booking, earlier), "succeeded")

    assert [guest.participant_status for guest in guest_rows(db, booking)] == [
        "confirmed"
    ]
    db.refresh(booking)
    assert booking.participant_count == 2


@pytest.mark.page("F16", 22)
def test_available_game_credit_is_applied_to_added_guests(db, client, firebase, stripe):
    game, user, card, booking = booked_official_player(db, client, firebase)
    earlier = booking_payment_ids(db, booking)
    make_game_credit(db, user=user, amount_cents=400)

    response = add_paid_guests(client, firebase, game, user, card)

    assert response.status_code == 201, response.text
    assert response.json()["credit_applied_cents"] == 400
    assert guest_payment(db, booking, earlier).amount_cents == 600


@pytest.mark.page("F16", 22)
def test_a_failed_guest_charge_leaves_attendance_and_capacity_unchanged(
    db, client, firebase, stripe
):
    game, user, card, booking = booked_official_player(db, client, firebase)
    stripe.confirm_status = "requires_payment_method"

    response = add_paid_guests(client, firebase, game, user, card)

    assert response.status_code == 201, response.text
    assert response.json()["payment_status"] == "requires_payment_method"
    assert [guest.participant_status for guest in guest_rows(db, booking)] == [
        "cancelled"
    ]
    db.refresh(booking)
    assert booking.participant_count == 1
    assert (
        client.get(f"/games/{game.id}").json()["roster_counts"]["occupied_spots"] == 1
    )


@pytest.mark.page("F16", 24)
def test_an_existing_participant_can_leave_a_paused_game(clock, db, client, firebase):
    game, _host = hosted_game(clock, db, join_enforcement_status="paused")
    booked, _booking = community_booking(db, game)

    response = leave(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [("registered_user", "cancelled")]


@pytest.mark.page("F16", 25)
def test_a_paused_game_rejects_a_new_join(clock, db, client, firebase):
    game, _host = hosted_game(clock, db, join_enforcement_status="paused")

    response = join(client, firebase, game, player(db))

    assert response.status_code == 400
    assert response.json()["detail"] == "This game is not open for joining."
    assert roster(db, game) == []


@pytest.mark.page("F16", 25)
def test_a_paused_game_rejects_a_guest_change(clock, db, client, firebase):
    game, _host = hosted_game(clock, db, join_enforcement_status="paused")
    booked, booking = community_booking(db, game, guests=1)

    response = remove_guests(client, firebase, game, booked)

    assert response.status_code == 400
    assert response.json()["detail"] == "This game is not open for joining."
    assert roster(db, game) == [
        ("guest", "confirmed"),
        ("registered_user", "confirmed"),
    ]
    db.refresh(booking)
    assert booking.participant_count == 2


@pytest.mark.page("F16", 25)
def test_joining_succeeds_again_after_the_pause_is_lifted(clock, db, client, firebase):
    game, _host = hosted_game(clock, db, join_enforcement_status="paused")
    game.join_enforcement_status = "open"
    db.commit()

    response = join(client, firebase, game, player(db))

    assert response.status_code == 201, response.text
    assert response.json()["status"] == "joined"
    assert roster(db, game) == [("registered_user", "confirmed")]


def booking_history(db, booking):
    return [
        (row.old_booking_status, row.new_booking_status, row.change_source)
        for row in db.scalars(
            select(BookingStatusHistory).where(
                BookingStatusHistory.booking_id == booking.id
            )
        )
    ]


def participant_history(db, booking):
    return sorted(
        (
            participant.participant_type,
            row.old_participant_status,
            row.new_participant_status,
        )
        for row, participant in db.execute(
            select(ParticipantStatusHistory, GameParticipant)
            .join(
                GameParticipant,
                GameParticipant.id == ParticipantStatusHistory.participant_id,
            )
            .where(GameParticipant.booking_id == booking.id)
        )
    )


@pytest.mark.page("F16", 7)
def test_leaving_records_the_bookings_and_the_rosters_status_history(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    booked, booking = community_booking(db, game)

    response = leave(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert booking_history(db, booking) == [("confirmed", "cancelled", "user")]
    assert participant_history(db, booking) == [
        ("registered_user", "confirmed", "cancelled")
    ]


@pytest.mark.page("F16", 7)
def test_removing_a_guest_records_the_bookings_and_the_guests_status_history(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    booked, booking = community_booking(db, game, guests=1)

    response = remove_guests(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert booking_history(db, booking) == [
        ("confirmed", "partially_cancelled", "user")
    ]
    assert participant_history(db, booking) == [("guest", "confirmed", "cancelled")]


@pytest.mark.page("F16", 14)
def test_leaving_is_rejected_at_the_five_minute_roster_cutoff(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db, starts_at=clock.now - timedelta(minutes=5))
    booked, booking = community_booking(db, game)

    response = leave(client, firebase, game, booked)

    assert response.status_code == 400
    assert response.json()["detail"] == "Attendance changes are closed for this game."
    assert roster(db, game) == [("registered_user", "confirmed")]
    db.refresh(booking)
    assert booking.booking_status == "confirmed"


@pytest.mark.page("F16", 14)
def test_a_guest_change_just_before_the_five_minute_cutoff_succeeds(
    clock, db, client, firebase
):
    game, host = hosted_game(
        clock, db, starts_at=clock.now - timedelta(minutes=4, seconds=59)
    )

    response = client.post(
        f"/games/{game.id}/guests/add",
        headers=firebase.sign_in(host),
        json={"guest_count": 1},
    )

    assert response.status_code == 201, response.text
    assert roster(db, game) == [("guest", "confirmed")]
