"""F16 reviewing staff changes to an official game, and asking to leave because of them."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import GameChangeRemovalRequest, GameCredit, Refund
from backend.tests.conftest import database_now
from backend.tests.pages.game_details.conftest import (
    admin,
    book_official_game,
    booking_for,
    edit_official_game,
    official_game,
    paying_player,
    player,
    roster,
    start_at_database_time,
)


def booked_then_changed(clock, db, client, firebase, *, starts_in=timedelta(days=2)):
    """A player books a paid official game through checkout; staff later change its skill level."""
    start_at_database_time(clock, db)
    game = official_game(db, starts_at=database_now(db) + starts_in)
    user, card = paying_player(db)
    book_official_game(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    # The player booked an hour before staff saved the edit.
    booking.booked_at = clock.now - timedelta(hours=1)
    db.commit()
    edit_official_game(db, game, admin(db), skill_level="advanced")
    return game, user, booking


def request_removal(client, firebase, game, user, choice="game_credit"):
    return client.post(
        f"/games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(user),
        json={"relief_choice": choice},
    )


def request_count(db):
    return db.scalar(select(func.count(GameChangeRemovalRequest.id)))


@pytest.mark.page("F16", 21)
def test_the_player_sees_what_changed_in_the_official_game(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_then_changed(clock, db, client, firebase)

    response = client.get(
        f"/games/{game.id}/change-review", headers=firebase.sign_in(user)
    )

    assert response.status_code == 200, response.text
    assert [
        (change["field"], change["before"], change["after"])
        for change in response.json()["changes"]
    ] == [("skill_level", "intermediate", "advanced")]
    assert response.json()["can_request_removal"] is True


@pytest.mark.page("F16", 21)
@pytest.mark.parametrize("choice", ["original_payment_method", "game_credit"])
def test_the_player_can_request_removal_choosing_a_refund_or_game_credit(
    clock, db, client, firebase, stripe, choice
):
    game, user, booking = booked_then_changed(clock, db, client, firebase)

    response = request_removal(client, firebase, game, user, choice)

    assert response.status_code == 201, response.text
    assert (response.json()["relief_choice"], response.json()["request_status"]) == (
        choice,
        "pending",
    )
    saved = db.scalars(select(GameChangeRemovalRequest)).one()
    assert (saved.booking_id, saved.relief_choice) == (booking.id, choice)


@pytest.mark.page("F16", 21)
def test_the_booking_stays_confirmed_after_the_request(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_then_changed(clock, db, client, firebase)

    response = request_removal(client, firebase, game, user)

    assert response.status_code == 201, response.text
    db.refresh(booking)
    assert (booking.booking_status, booking.payment_status) == ("confirmed", "paid")
    assert roster(db, game) == [("registered_user", "confirmed")]


@pytest.mark.page("F16", 21)
def test_a_request_is_accepted_after_the_usual_cancellation_cutoff(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_then_changed(clock, db, client, firebase)
    clock.move_to(game.starts_at - timedelta(hours=2))

    response = request_removal(client, firebase, game, user)

    assert response.status_code == 201, response.text
    assert request_count(db) == 1


@pytest.mark.page("F16", 21)
def test_a_request_is_rejected_after_the_five_minute_roster_cutoff(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_then_changed(clock, db, client, firebase)
    clock.move_to(game.starts_at + timedelta(minutes=5))

    response = request_removal(client, firebase, game, user)

    assert response.status_code == 400
    assert response.json()["detail"] == "Requests to leave are closed for this game."
    assert request_count(db) == 0


@pytest.mark.page("F16", 21)
def test_a_second_active_request_for_the_same_booking_is_rejected(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_then_changed(clock, db, client, firebase)
    assert request_removal(client, firebase, game, user).status_code == 201

    response = request_removal(client, firebase, game, user, "original_payment_method")

    assert response.status_code == 409
    assert response.json()["detail"] == "You already have a request to leave this game."
    assert request_count(db) == 1


@pytest.mark.page("F16", 21)
def test_a_user_without_the_booking_cannot_see_or_request_the_change(
    clock, db, client, firebase, stripe
):
    game, _user, _booking = booked_then_changed(clock, db, client, firebase)
    other = player(db)

    review = client.get(
        f"/games/{game.id}/change-review", headers=firebase.sign_in(other)
    )
    request = request_removal(client, firebase, game, other)

    assert review.json() == {
        "changes": [],
        "active_request": None,
        "can_request_removal": False,
    }
    assert request.status_code == 400
    assert request.json()["detail"] == (
        "You do not have a confirmed booking for this game."
    )
    assert request_count(db) == 0


@pytest.mark.page("F16", 26)
def test_an_official_game_edit_alone_keeps_the_booking_at_its_original_price(
    clock, db, client, firebase, stripe
):
    game, _user, booking = booked_then_changed(clock, db, client, firebase)

    edit_official_game(db, game, admin(db), price_per_player_cents=1500)

    db.refresh(booking)
    assert (
        booking.booking_status,
        booking.price_per_player_snapshot_cents,
        booking.total_cents,
    ) == ("confirmed", 1000, 1000)


@pytest.mark.page("F16", 26)
def test_an_official_game_edit_alone_creates_no_refund_credit_or_request(
    clock, db, client, firebase, stripe
):
    game, _user, _booking = booked_then_changed(clock, db, client, firebase)

    edit_official_game(db, game, admin(db), price_per_player_cents=1500)

    assert db.scalar(select(func.count(Refund.id))) == 0
    assert db.scalar(select(func.count(GameCredit.id))) == 0
    assert request_count(db) == 0
