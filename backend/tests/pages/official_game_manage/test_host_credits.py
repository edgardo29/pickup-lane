"""F30 assigning a confirmed paid player as host and returning their spot as credit."""

import pytest
from sqlalchemy import event, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import (
    AdminAction,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    Payment,
    Refund,
)
from backend.services import official_game_roster_service
from backend.tests.pages.official_game_manage.conftest import (
    admin,
    assign_host,
    book,
    booked_player,
    booking_for,
    game_records,
    give_credit,
    guest_spot,
    issue_credit,
    official_game,
    overlapping_requests,
    paying_player,
    remove_host,
    roster_spot,
    staff_added_player,
    staff_credit_for_payment,
    start_at_database_time,
    three_a_side_game,
)
from backend.tests.pages.official_game_manage.test_host import (
    CURRENT_HOST,
    host_actions,
    host_eligibility,
    host_of,
)

HOST_CREDIT = "official_host_assignment"


def host_credits(db, booking):
    return db.scalars(
        select(GameCredit).where(
            GameCredit.source_booking_id == booking.id,
            GameCredit.credit_reason == HOST_CREDIT,
        )
    ).all()


def payment_records(db, booking):
    return db.execute(
        select(Payment.id, Payment.amount_cents, Payment.payment_status)
        .where(Payment.booking_id == booking.id)
        .order_by(Payment.id)
    ).all()


def used_credit_records(db, booking):
    return db.execute(
        select(
            GameCreditUsage.id,
            GameCreditUsage.amount_cents,
            GameCreditUsage.usage_status,
        )
        .where(GameCreditUsage.booking_id == booking.id)
        .order_by(GameCreditUsage.id)
    ).all()


@pytest.mark.page("F30", 10)
def test_assigning_a_card_paid_player_credits_their_spot_in_place(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db, total_spots=14)
    for _ in range(11):
        staff_added_player(client, firebase, db, staff, game)
    paid, booking = booked_player(client, firebase, db, game)
    participant_id = roster_spot(db, game, paid).id
    original_payments = payment_records(db, booking)
    assert game.host_user_id is None

    response = assign_host(client, firebase, staff, game, paid)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == paid.id
    assert game.price_per_player_cents == 1000
    spot = roster_spot(db, game, paid)
    assert (spot.id, spot.booking_id, spot.price_cents) == (
        participant_id,
        booking.id,
        1000,
    )
    assert booking.booking_status == "confirmed"
    assert (
        db.scalar(
            select(func.count(GameParticipant.id)).where(
                GameParticipant.game_id == game.id,
                GameParticipant.participant_status == "confirmed",
            )
        )
        == 12
    )
    assert payment_records(db, booking) == original_payments
    assert db.scalar(select(func.count(Refund.id))) == 0
    credits = host_credits(db, booking)
    assert len(credits) == 1
    (credit,) = credits
    assert (
        credit.amount_cents,
        credit.available_cents,
        credit.user_id,
        credit.source_game_id,
    ) == (
        1000,
        1000,
        paid.id,
        game.id,
    )
    (action,) = host_actions(db, game)
    assert (action.target_participant_id, action.target_game_credit_id) == (
        participant_id,
        credit.id,
    )


@pytest.mark.page("F30", 10)
def test_assigning_a_credit_paid_player_issues_game_credit_without_restoring_the_use(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    paid, _card = paying_player(db)
    give_credit(clock, db, client, firebase, paid, 1000)
    book(client, firebase, game, paid, None)
    booking = booking_for(db, game, paid)
    original_uses = used_credit_records(db, booking)

    response = assign_host(client, firebase, staff, game, paid)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == paid.id
    assert [credit.amount_cents for credit in host_credits(db, booking)] == [1000]
    assert used_credit_records(db, booking) == original_uses
    assert db.scalar(select(func.count(Refund.id))) == 0


@pytest.mark.page("F30", 10)
def test_host_search_offers_credit_to_a_confirmed_paid_player(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = official_game(clock, db, total_spots=14)
    staff = admin(db)
    for _ in range(11):
        staff_added_player(client, firebase, db, staff, game)
    paid, _booking = booked_player(client, firebase, db, game)

    assert host_eligibility(client, firebase, staff, game, paid) == {
        "can_assign": True,
        "reason": None,
        "credit_paid_spot": True,
    }


@pytest.mark.page("F30", 10)
@pytest.mark.page("F31", 18)
def test_assignment_credits_the_booked_spot_price_after_a_game_price_edit(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    paid, booking = booked_player(client, firebase, db, game)
    edit = client.patch(
        f"/admin/official-games/{game.id}",
        headers=firebase.sign_in(staff),
        json={"price_per_player_cents": 700},
    )
    assert edit.status_code == 200, edit.text
    original_payments = payment_records(db, booking)

    response = assign_host(client, firebase, staff, game, paid)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == paid.id
    assert game.price_per_player_cents == 700
    assert roster_spot(db, game, paid).price_cents == 1000
    assert payment_records(db, booking) == original_payments
    assert [credit.amount_cents for credit in host_credits(db, booking)] == [1000]


@pytest.mark.page("F30", 9)
def test_a_card_paid_player_can_become_host_at_capacity(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = three_a_side_game(clock, db)
    staff = admin(db)
    for _ in range(5):
        staff_added_player(client, firebase, db, staff, game)
    user, booking = booked_player(client, firebase, db, game)
    before = game_records(db)
    assert (len(before["Booking"]), len(before["GameParticipant"])) == (6, 6)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    after = game_records(db)
    for kept in ("Booking", "GameParticipant", "Payment"):
        assert after[kept] == before[kept]
    assert [credit.amount_cents for credit in host_credits(db, booking)] == [1000]


@pytest.mark.page("F30", 9)
def test_a_free_spot_player_can_become_host_at_capacity(clock, db, client, firebase):
    game = three_a_side_game(clock, db)
    staff = admin(db)
    for _ in range(5):
        staff_added_player(client, firebase, db, staff, game)
    user = staff_added_player(client, firebase, db, staff, game)
    before = game_records(db)
    assert (len(before["Booking"]), len(before["GameParticipant"])) == (6, 6)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    after = game_records(db)
    for kept in ("Booking", "GameParticipant"):
        assert after[kept] == before[kept]
    assert after["GameCredit"] == []


@pytest.mark.page("F30", 10)
def test_mixed_payment_host_credit_excludes_a_paid_guest(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 1400)
    book(client, firebase, game, user, card, guests=1)
    booking = booking_for(db, game, user)
    guest_id = guest_spot(db, booking).id
    payment = payment_records(db, booking)
    usages = used_credit_records(db, booking)
    assert payment[0][1] == 600
    assert usages[0][1:] == (1400, "redeemed")

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert [credit.amount_cents for credit in host_credits(db, booking)] == [1000]
    guest = db.get(GameParticipant, guest_id)
    assert (guest.booking_id, guest.price_cents, guest.participant_status) == (
        booking.id,
        1000,
        "confirmed",
    )
    assert payment_records(db, booking) == payment
    assert used_credit_records(db, booking) == usages


@pytest.mark.page("F30", 10)
def test_host_credit_is_limited_to_unreturned_booking_value(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, booking = booked_player(client, firebase, db, game)
    original = issue_credit(client, firebase, db, staff, booking, 600)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert [credit.amount_cents for credit in host_credits(db, booking)] == [400]
    db.refresh(original)
    assert (original.amount_cents, original.available_cents) == (600, 600)


@pytest.mark.page("F30", 56)
def test_concurrent_assignments_of_the_same_paid_spot_issue_only_one_credit(
    clock, committed_db, client, firebase, stripe, monkeypatch
):
    # Two requests on separate connections overlap; their data must be committed.
    db = committed_db
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, booking = booked_player(client, firebase, db, game)
    href = f"/admin/official-games/{game.id}/host"
    request = {"host_user_id": str(user.id)}
    first_headers, second_headers = firebase.sign_in(staff), firebase.sign_in(staff)

    first, second = overlapping_requests(
        monkeypatch,
        official_game_roster_service,
        "create_official_game_host_assigned_notification",
        lambda: client.post(href, headers=first_headers, json=request),
        lambda: client.post(href, headers=second_headers, json=request),
    )

    assert (first.status_code, second.status_code) == (200, 409)
    assert second.json()["detail"] == CURRENT_HOST
    assert host_of(db, game) == user.id
    assert [credit.amount_cents for credit in host_credits(db, booking)] == [1000]
    assert len(host_actions(db, game)) == 1


@pytest.mark.page("F30", 56)
@pytest.mark.parametrize("role_change", ["remove", "replace"])
def test_reassigning_the_same_paid_spot_does_not_issue_another_credit(
    clock, db, client, firebase, stripe, role_change
):
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, booking = booked_player(client, firebase, db, game, guests=1)
    other = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, user).status_code == 200
    (credit,) = host_credits(db, booking)
    if role_change == "remove":
        assert remove_host(client, firebase, staff, game).status_code == 200
    else:
        assert assign_host(client, firebase, staff, game, other).status_code == 200
    before = payment_records(db, booking)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    assert booking.booking_status == "confirmed"
    assert [
        (row.id, row.amount_cents, row.available_cents)
        for row in host_credits(db, booking)
    ] == [(credit.id, 1000, 1000)]
    assert payment_records(db, booking) == before
    assert db.scalar(select(func.count(Refund.id))) == 0


@pytest.mark.page("F30", 56)
def test_host_search_offers_no_credit_for_a_spot_already_credited(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, _booking = booked_player(client, firebase, db, game)
    assert assign_host(client, firebase, staff, game, user).status_code == 200
    assert remove_host(client, firebase, staff, game).status_code == 200

    assert host_eligibility(client, firebase, staff, game, user) == {
        "can_assign": True,
        "reason": None,
        "credit_paid_spot": False,
    }


def player_credited_by_staff(clock, db, client, firebase):
    """A card-paid player whose $10 staff already gave back as game credit.

    Staff issued the credit from the money pages, against the player's booking.
    """
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, booking = booked_player(client, firebase, db, game)
    staff_credit = issue_credit(client, firebase, db, staff, booking, 1000)
    return staff, game, user, booking, staff_credit


@pytest.mark.page("F30", 61)
def test_host_search_offers_no_credit_for_a_spot_staff_already_credited(
    clock, db, client, firebase, stripe
):
    staff, game, user, _booking, _credit = player_credited_by_staff(
        clock, db, client, firebase
    )

    assert host_eligibility(client, firebase, staff, game, user) == {
        "can_assign": True,
        "reason": None,
        "credit_paid_spot": False,
    }


@pytest.mark.page("F30", 61)
def test_assigning_a_player_whose_spot_staff_already_credited_issues_no_credit(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, staff_credit = player_credited_by_staff(
        clock, db, client, firebase
    )
    spot = roster_spot(db, game, user)
    spot_before = (spot.id, spot.booking_id, spot.price_cents, spot.participant_status)
    booking_before = (booking.booking_status, booking.payment_status)
    original_payments = payment_records(db, booking)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    assert host_credits(db, booking) == []
    db.refresh(staff_credit)
    assert (staff_credit.amount_cents, staff_credit.available_cents) == (1000, 1000)
    assert db.scalar(select(func.count(GameCredit.id))) == 1
    assert db.scalar(select(func.count(Refund.id))) == 0
    spot = roster_spot(db, game, user)
    assert (
        spot.id,
        spot.booking_id,
        spot.price_cents,
        spot.participant_status,
    ) == spot_before
    db.refresh(booking)
    assert (booking.booking_status, booking.payment_status) == booking_before
    assert payment_records(db, booking) == original_payments


def player_credited_by_staff_for_the_payment(clock, db, client, firebase):
    """A card-paid player whose $10 staff gave back as credit for the payment.

    Staff issued the credit from the money pages against the card payment
    alone, so it does not name the booking.
    """
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    user, booking = booked_player(client, firebase, db, game)
    staff_credit = staff_credit_for_payment(client, firebase, db, staff, booking, 1000)
    return staff, game, user, booking, staff_credit


@pytest.mark.page("F30", 61)
def test_host_search_offers_no_credit_for_a_spot_staff_credited_through_its_payment(
    clock, db, client, firebase, stripe
):
    staff, game, user, _booking, _credit = player_credited_by_staff_for_the_payment(
        clock, db, client, firebase
    )

    assert host_eligibility(client, firebase, staff, game, user) == {
        "can_assign": True,
        "reason": None,
        "credit_paid_spot": False,
    }


@pytest.mark.page("F30", 61)
def test_assigning_a_player_staff_credited_through_their_payment_issues_no_credit(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, staff_credit = player_credited_by_staff_for_the_payment(
        clock, db, client, firebase
    )
    spot = roster_spot(db, game, user)
    spot_before = (spot.id, spot.booking_id, spot.price_cents, spot.participant_status)
    booking_before = (booking.booking_status, booking.payment_status)
    original_payments = payment_records(db, booking)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    assert host_credits(db, booking) == []
    db.refresh(staff_credit)
    assert (staff_credit.amount_cents, staff_credit.available_cents) == (1000, 1000)
    assert db.scalar(select(func.count(GameCredit.id))) == 1
    assert db.scalar(select(func.count(Refund.id))) == 0
    spot = roster_spot(db, game, user)
    assert (
        spot.id,
        spot.booking_id,
        spot.price_cents,
        spot.participant_status,
    ) == spot_before
    db.refresh(booking)
    assert (booking.booking_status, booking.payment_status) == booking_before
    assert payment_records(db, booking) == original_payments


@pytest.mark.page("F30", 57)
@pytest.mark.parametrize("failed_write", ["credit", "assignment"])
def test_host_assignment_and_credit_roll_back_together_on_write_failure(
    clock, db, client, firebase, stripe, failed_write
):
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    staff = admin(db)
    previous_host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, previous_host).status_code == 200
    candidate, _booking = booked_player(client, firebase, db, game)
    before = (game_records(db), host_actions(db, game))

    def reject_write(session, _context, _instances):
        if failed_write == "credit":
            matches = any(isinstance(row, GameCredit) for row in session.new)
        else:
            matches = any(
                isinstance(row, AdminAction)
                and row.action_type == "assign_official_host"
                for row in session.new
            )
        if matches:
            raise IntegrityError(
                None, None, RuntimeError("Injected host assignment write failure")
            )

    event.listen(Session, "before_flush", reject_write)
    try:
        response = assign_host(client, firebase, staff, game, candidate)
    finally:
        event.remove(Session, "before_flush", reject_write)

    assert response.status_code == 409
    assert response.json()["detail"] == "Game could not be saved."
    assert host_of(db, game) == previous_host.id
    assert (game_records(db), host_actions(db, game)) == before
