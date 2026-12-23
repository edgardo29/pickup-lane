"""F30 an official game's host as a player on Game Details: adding a guest and
leaving the game (Sections 3.4 and 3.5)."""

import pytest
from sqlalchemy import select

from backend.models import (
    Booking,
    Game,
    GameCredit,
    GameParticipant,
    Notification,
    Payment,
    Refund,
)
from backend.tests.pages.official_game_manage.conftest import (
    add_player,
    admin,
    assign_host,
    booked_player,
    booking_for,
    game_records,
    leave,
    official_game,
    paying_player,
    staff_added_player,
    start_at_database_time,
)

REFUND = "original_payment_method"


def hosted_game(clock, db, client, firebase, *, others=1):
    """An official game two days out whose host and other players staff added."""
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    players = [
        staff_added_player(client, firebase, db, staff, game) for _ in range(others)
    ]
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    return game, host, players


def notices(db, user):
    return {
        notice.id
        for notice in db.scalars(
            select(Notification).where(Notification.user_id == user.id)
        )
    }


def paying_host(clock, db, client, firebase):
    """A player with a saved card whom staff added to a paid game and made host.

    Checkout reads PostgreSQL's clock, so the test clock starts there.
    """
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    host, card = paying_player(db)
    assert add_player(client, firebase, staff, game, host).status_code == 201
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    return game, host, card


def add_paid_guest(client, firebase, game, host, card):
    """The host adds one guest through Game Checkout and pays with their card."""
    response = client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(host),
        json={"guest_count": 1, "payment_method_id": str(card.id)},
    )
    assert response.status_code == 201, response.text


def credited_host(clock, db, client, firebase, *, guests):
    """A player who paid for their spot and guests, then whom staff made host.

    Making them host returns their own spot's value as game credit.
    """
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    host, booking = booked_player(client, firebase, db, game, guests=guests)
    assert assign_host(client, firebase, admin(db), game, host).status_code == 200
    return game, host, booking


def leaving_returns_money(client, firebase, game, user):
    """What Game Details tells the player about leaving now."""
    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(user))
    assert response.status_code == 200, response.text
    return response.json()["viewer_leaving_returns_money"]


def party(db, booking):
    """The booking's roster places as (type, status, price), sorted."""
    return sorted(
        (spot.participant_type, spot.participant_status, spot.price_cents)
        for spot in db.scalars(
            select(GameParticipant).where(GameParticipant.booking_id == booking.id)
        )
    )


def card_payment(db, booking):
    return db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()


def refunds(db):
    return [
        (
            refund.amount_cents,
            refund.payment_id,
            refund.refund_reason,
            refund.refund_status,
        )
        for refund in db.scalars(select(Refund).order_by(Refund.amount_cents))
    ]


def returned_credits(db, user):
    """Game credit the player got back for places they gave up."""
    return [
        credit.amount_cents
        for credit in db.scalars(
            select(GameCredit).where(
                GameCredit.user_id == user.id,
                GameCredit.credit_reason == "player_cancelled_on_time",
            )
        )
    ]


def host_credit(db, booking):
    """The game credit staff issued for the host's own spot on this booking."""
    return db.execute(
        select(
            GameCredit.credit_reason,
            GameCredit.amount_cents,
            GameCredit.available_cents,
        ).where(GameCredit.source_booking_id == booking.id)
    ).all()


@pytest.mark.page("F30", 19)
@pytest.mark.page("F16", 35)
def test_the_host_leaving_follows_the_usual_terms_and_leaves_no_host(
    clock, db, client, firebase
):
    game, host, _others = hosted_game(clock, db, client, firebase)

    response = leave(client, firebase, game, host)

    assert response.status_code == 200, response.text
    assert (response.json()["status"], response.json()["message"]) == (
        "left_game",
        "You left the game.",
    )
    db.expire_all()
    assert (db.get(Game, game.id).host_user_id, db.get(Game, game.id).game_status) == (
        None,
        "active",
    )
    # Two days out, the usual terms make it an on-time cancellation.
    (spot,) = db.scalars(
        select(GameParticipant).where(
            GameParticipant.game_id == game.id,
            GameParticipant.user_id == host.id,
        )
    ).all()
    assert (spot.participant_status, spot.cancellation_type) == ("cancelled", "on_time")
    assert db.get(Booking, spot.booking_id).booking_status == "cancelled"


@pytest.mark.page("F30", 19)
@pytest.mark.page("F16", 35)
def test_other_players_are_not_notified_when_the_host_leaves(
    clock, db, client, firebase
):
    game, host, others = hosted_game(clock, db, client, firebase, others=3)
    before = [notices(db, other) for other in others]

    response = leave(client, firebase, game, host)

    assert response.status_code == 200, response.text
    assert [notices(db, other) for other in others] == before


@pytest.mark.page("F30", 19)
@pytest.mark.page("F16", 35)
def test_the_host_pays_only_for_their_guest_through_checkout(
    clock, db, client, firebase, stripe
):
    game, host, card = paying_host(clock, db, client, firebase)

    add_paid_guest(client, firebase, game, host, card)

    booking = booking_for(db, game, host)
    db.refresh(booking)
    assert card_payment(db, booking).amount_cents == 1000
    assert (booking.payment_status, booking.total_cents) == ("paid", 1000)
    assert party(db, booking) == [
        ("admin_added", "confirmed", 0),
        ("guest", "confirmed", 1000),
    ]


@pytest.mark.page("F30", 19)
@pytest.mark.page("F16", 35)
def test_the_host_with_a_paid_guest_leaves_on_the_usual_terms(
    clock, db, client, firebase, stripe
):
    game, host, card = paying_host(clock, db, client, firebase)
    add_paid_guest(client, firebase, game, host, card)
    booking = booking_for(db, game, host)
    payment = card_payment(db, booking)
    assert leaving_returns_money(client, firebase, game, host) is True

    response = leave(client, firebase, game, host, REFUND)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).host_user_id is None
    assert refunds(db) == [(1000, payment.id, "player_cancelled", "approved")]
    assert party(db, booking) == [
        ("admin_added", "cancelled", 0),
        ("guest", "cancelled", 1000),
    ]


@pytest.mark.page("F30", 58)
@pytest.mark.page("F16", 35)
def test_a_fully_credited_solo_host_leaves_without_a_choice_and_gets_nothing_back(
    clock, db, client, firebase, stripe
):
    game, host, booking = credited_host(clock, db, client, firebase, guests=0)
    assert leaving_returns_money(client, firebase, game, host) is False

    response = leave(client, firebase, game, host)

    assert response.status_code == 200, response.text
    assert response.json()["refund_eligible"] is False
    db.expire_all()
    assert db.get(Game, game.id).host_user_id is None
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert party(db, booking) == [("registered_user", "cancelled", 1000)]
    assert (refunds(db), returned_credits(db, host)) == ([], [])
    assert host_credit(db, booking) == [("official_host_assignment", 1000, 1000)]


@pytest.mark.page("F30", 58)
@pytest.mark.page("F16", 35)
def test_a_credited_host_with_a_paid_guest_must_choose_how_to_get_it_back(
    clock, db, client, firebase, stripe
):
    game, host, booking = credited_host(clock, db, client, firebase, guests=1)
    assert leaving_returns_money(client, firebase, game, host) is True
    before = game_records(db)

    response = leave(client, firebase, game, host)

    assert response.status_code == 422
    assert response.json()["detail"] == "Choose a refund or game credit."
    db.expire_all()
    assert db.get(Game, game.id).host_user_id == host.id
    assert db.get(Booking, booking.id).booking_status == "confirmed"
    assert party(db, booking) == [
        ("guest", "confirmed", 1000),
        ("registered_user", "confirmed", 1000),
    ]
    assert game_records(db) == before


@pytest.mark.page("F30", 58)
@pytest.mark.page("F16", 35)
def test_a_credited_host_with_a_paid_guest_gets_back_only_the_guests_value(
    clock, db, client, firebase, stripe
):
    game, host, booking = credited_host(clock, db, client, firebase, guests=1)
    payment = card_payment(db, booking)

    response = leave(client, firebase, game, host, REFUND)

    assert response.status_code == 200, response.text
    assert response.json()["refund_eligible"] is True
    db.expire_all()
    assert db.get(Game, game.id).host_user_id is None
    assert party(db, booking) == [
        ("guest", "cancelled", 1000),
        ("registered_user", "cancelled", 1000),
    ]
    assert refunds(db) == [(1000, payment.id, "player_cancelled", "approved")]
    assert returned_credits(db, host) == []
    assert host_credit(db, booking) == [("official_host_assignment", 1000, 1000)]
