"""F16 what a player gets back for leaving, or removing guests from, a paid official game."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import (
    DurableJob,
    Game,
    GameCredit,
    GameParticipant,
    MoneyIssue,
    Notification,
    Payment,
    Refund,
)
from backend.tests.conftest import database_now
from backend.tests.factories import make_game_credit
from backend.tests.pages.game_details.conftest import (
    admin,
    book_official_game,
    booking_for,
    edit_official_game,
    official_game,
    paying_player,
    roster,
    staff_added_player,
    staff_cancel_official_game,
    staff_issue_credit,
    staff_removal_preview,
    staff_reverse_credit,
    start_at_database_time,
)

REFUND = "original_payment_method"
CREDIT = "game_credit"


def booked_official_game(clock, db, client, firebase, *, guests=0, credit_cents=0):
    """A player books a paid $10 official game two days out through checkout.

    Game credit the player already holds pays first; their card pays the rest.
    """
    start_at_database_time(clock, db)
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    user, card = paying_player(db)
    if credit_cents:
        make_game_credit(db, user=user, amount_cents=credit_cents)
    book_official_game(client, firebase, game, user, card, guests=guests)
    return game, user, booking_for(db, game, user)


def held_credit_available(db, user):
    """What is left on the game credit the player held before booking."""
    db.expire_all()
    return db.scalars(
        select(GameCredit.available_cents).where(
            GameCredit.user_id == user.id,
            GameCredit.credit_reason != "player_cancelled_on_time",
        )
    ).one()


def leave(client, firebase, game, user, choice=None):
    body = {} if choice is None else {"relief_choice": choice}
    return client.post(
        f"/games/{game.id}/leave", headers=firebase.sign_in(user), json=body
    )


def remove_guest(client, firebase, game, user, choice=None):
    body = {"remove_count": 1}
    if choice is not None:
        body["relief_choice"] = choice
    return client.post(
        f"/games/{game.id}/guests/remove", headers=firebase.sign_in(user), json=body
    )


def refunds(db):
    return [
        (refund.amount_cents, refund.refund_reason, refund.refund_status)
        for refund in db.scalars(select(Refund).order_by(Refund.amount_cents))
    ]


def returned_credits(db, user):
    return [
        credit.amount_cents
        for credit in db.scalars(
            select(GameCredit).where(
                GameCredit.user_id == user.id,
                GameCredit.credit_reason == "player_cancelled_on_time",
            )
        )
    ]


def card_payment(db, booking):
    return db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()


@pytest.mark.page("F16", 30)
def test_leaving_with_the_refund_choice_refunds_the_card_paid_amount(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(
        clock, db, client, firebase, credit_cents=400
    )

    response = leave(client, firebase, game, user, REFUND)

    assert response.status_code == 200, response.text
    created = db.scalars(select(Refund)).all()
    assert len(created) == 1
    refund = created[0]
    assert (refund.payment_id, refund.amount_cents, refund.refund_status) == (
        card_payment(db, booking).id,
        600,
        "approved",
    )
    assert refund.provider_charge_id == card_payment(db, booking).provider_charge_id
    queued = db.scalars(
        select(DurableJob).where(DurableJob.origin_reference_id == str(refund.id))
    ).one()
    assert queued.job_type == "stripe_refund_fulfillment"


@pytest.mark.page("F16", 30)
def test_leaving_with_the_refund_choice_returns_credit_used_as_game_credit(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(
        clock, db, client, firebase, credit_cents=400
    )

    response = leave(client, firebase, game, user, REFUND)

    assert response.status_code == 200, response.text
    # The $4 of credit the player spent goes back onto that same credit.
    assert held_credit_available(db, user) == 400
    assert returned_credits(db, user) == []


@pytest.mark.page("F16", 30)
def test_leaving_with_the_credit_choice_returns_the_whole_paid_amount_as_credit(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(
        clock, db, client, firebase, credit_cents=400
    )

    response = leave(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert returned_credits(db, user) == [1000]
    assert refunds(db) == []


@pytest.mark.page("F16", 30)
@pytest.mark.parametrize("choice", [REFUND, CREDIT])
def test_either_choice_removes_the_player_and_their_guests(
    clock, db, client, firebase, stripe, choice
):
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)

    response = leave(client, firebase, game, user, choice)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [
        ("guest", "cancelled"),
        ("registered_user", "cancelled"),
    ]


@pytest.mark.page("F16", 30)
def test_leaving_two_days_out_without_a_choice_is_rejected(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase)

    response = leave(client, firebase, game, user)

    assert response.status_code == 422
    assert response.json()["detail"] == "Choose a refund or game credit."
    assert roster(db, game) == [("registered_user", "confirmed")]
    db.refresh(booking)
    assert booking.booking_status == "confirmed"
    assert (refunds(db), returned_credits(db, user)) == ([], [])


@pytest.mark.page("F16", 31)
def test_removing_a_guest_with_the_refund_choice_refunds_the_guests_price(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase, guests=1)

    response = remove_guest(client, firebase, game, user, REFUND)

    assert response.status_code == 200, response.text
    created = db.scalars(select(Refund)).all()
    assert len(created) == 1
    refund = created[0]
    assert (refund.payment_id, refund.amount_cents) == (
        card_payment(db, booking).id,
        1000,
    )


@pytest.mark.page("F16", 31)
def test_removing_a_guest_with_the_credit_choice_returns_the_guests_price_as_credit(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)

    response = remove_guest(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert returned_credits(db, user) == [1000]
    assert refunds(db) == []


@pytest.mark.page("F16", 31)
def test_the_value_returned_never_exceeds_what_was_paid_and_not_yet_returned(
    clock, db, client, firebase, stripe
):
    # $9.70 of game credit paid for the $10 place; Pickup Lane covered the
    # last 30 cents, so checkout charged no card.
    start_at_database_time(clock, db)
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    user, _card = paying_player(db)
    make_game_credit(db, user=user, amount_cents=970)
    book_official_game(client, firebase, game, user, None)

    response = leave(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert returned_credits(db, user) == [970]


@pytest.mark.page("F16", 31)
def test_the_rest_of_the_booking_stays_confirmed_after_a_guest_is_removed(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase, guests=1)

    response = remove_guest(client, firebase, game, user, REFUND)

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


@pytest.mark.page("F16", 32)
def test_leaving_within_24_hours_of_start_returns_nothing(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)
    clock.move_to(game.starts_at - timedelta(hours=23))

    response = leave(client, firebase, game, user)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [("registered_user", "late_cancelled")]
    assert (refunds(db), returned_credits(db, user)) == ([], [])


@pytest.mark.page("F16", 32)
def test_removing_guests_within_24_hours_of_start_returns_nothing(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)
    clock.move_to(game.starts_at - timedelta(hours=23))

    response = remove_guest(client, firebase, game, user)

    assert response.status_code == 200, response.text
    assert (refunds(db), returned_credits(db, user)) == ([], [])


def stripe_answers_the_refund(db, monkeypatch, refund_status):
    """The worker runs the queued refund, and Stripe answers with this status."""
    # Imported here: this file loads before the test settings are in place.
    from backend.services import refund_fulfillment_service
    from backend.services.durable_job_service import DurableJobRegistry, claim_job
    from backend.services.payment_job_service import build_production_job_registry
    from backend.services.stripe_service import StripeRefundResult

    # Stripe refunds are configured in production; only Stripe's answer is fake.
    monkeypatch.setattr(
        refund_fulfillment_service, "validate_refund_preflight", lambda currency: None
    )
    monkeypatch.setattr(
        refund_fulfillment_service,
        "create_refund",
        lambda **request: StripeRefundResult(
            id="re_test_refund",
            status=refund_status,
            amount_cents=request["amount_cents"],
            currency=request["currency"],
            charge_id=request["charge_id"],
            payment_intent_id=None,
            metadata={key: str(value) for key, value in request["metadata"].items()},
        ),
    )
    # Checkout queued its own payment job too; the worker here runs refunds only.
    refunds_only = DurableJobRegistry(
        [
            build_production_job_registry().definition_for(
                refund_fulfillment_service.STRIPE_REFUND_FULFILLMENT_JOB,
                refund_fulfillment_service.REFUND_JOB_PAYLOAD_VERSION,
            )
        ]
    )
    claim = claim_job(db, registry=refunds_only, worker_identity="test-worker")
    refund_fulfillment_service.handle_refund_fulfillment(db, claim.job)
    # The worker commits the job's outcome.
    db.commit()


def leave_then_stripe_answers(
    clock, db, client, firebase, monkeypatch, refund_status, *, credit_cents=0
):
    """Leave choosing a refund; the worker then runs the refund and Stripe answers."""
    game, user, booking = booked_official_game(
        clock, db, client, firebase, credit_cents=credit_cents
    )
    assert leave(client, firebase, game, user, REFUND).status_code == 200
    stripe_answers_the_refund(db, monkeypatch, refund_status)
    return game, user, booking


def leave_with_a_refund_stripe_declines(clock, db, client, firebase, monkeypatch):
    return leave_then_stripe_answers(clock, db, client, firebase, monkeypatch, "failed")


@pytest.mark.page("F16", 33)
def test_when_the_refund_cannot_complete_the_player_still_leaves(
    clock, db, client, firebase, stripe, monkeypatch
):
    game, _user, _booking = leave_with_a_refund_stripe_declines(
        clock, db, client, firebase, monkeypatch
    )

    assert roster(db, game) == [("registered_user", "cancelled")]


@pytest.mark.page("F16", 33)
def test_when_the_refund_cannot_complete_a_money_issue_is_created(
    clock, db, client, firebase, stripe, monkeypatch
):
    leave_with_a_refund_stripe_declines(clock, db, client, firebase, monkeypatch)

    issues = db.scalars(select(MoneyIssue)).all()
    assert len(issues) == 1
    issue = issues[0]
    assert (issue.issue_type, issue.origin_workflow) == (
        "refund_failed",
        "player_cancellation",
    )


@pytest.mark.page("F16", 33)
def test_when_the_refund_cannot_complete_the_booking_is_not_shown_as_refunded(
    clock, db, client, firebase, stripe, monkeypatch
):
    _game, _user, booking = leave_with_a_refund_stripe_declines(
        clock, db, client, firebase, monkeypatch
    )

    db.refresh(booking)
    assert booking.payment_status == "paid"
    assert db.scalars(select(Refund)).one().refund_status == "failed"


def leaving_returns_money(client, firebase, game, user):
    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(user))
    assert response.status_code == 200, response.text
    return response.json().get("viewer_leaving_returns_money")


@pytest.mark.page("F16", 30)
def test_the_game_details_tell_a_booked_player_when_leaving_returns_money(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)

    assert leaving_returns_money(client, firebase, game, user) is True


@pytest.mark.page("F16", 32)
def test_the_game_details_tell_a_booked_player_within_24_hours_that_leaving_returns_nothing(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)
    clock.move_to(game.starts_at - timedelta(hours=23))

    assert leaving_returns_money(client, firebase, game, user) is False


@pytest.mark.page("F16", 30)
def test_after_a_price_drop_to_free_a_player_who_paid_is_still_told_leaving_returns_money(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)
    edit_official_game(db, game, admin(db), price_per_player_cents=0)

    assert leaving_returns_money(client, firebase, game, user) is True


@pytest.mark.page("F16", 34)
def test_returned_game_credit_arrives_as_an_inbox_notice(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)

    response = leave(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    notices = db.scalars(
        select(Notification).where(
            Notification.user_id == user.id,
            Notification.notification_type == "booking_refunded",
        )
    ).all()
    assert [(notice.title, notice.body) for notice in notices] == [
        (
            "Credit added",
            (
                "Your Pickup Lane game credit was added for the places you "
                "cancelled in this official game."
            ),
        )
    ]


@pytest.mark.page("F16", 32)
def test_exactly_24_hours_before_start_leaving_still_requires_the_choice(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase)
    clock.move_to(game.starts_at - timedelta(hours=24))

    response = leave(client, firebase, game, user)

    assert response.status_code == 422
    assert response.json()["detail"] == "Choose a refund or game credit."
    assert roster(db, game) == [("registered_user", "confirmed")]
    db.refresh(booking)
    assert booking.booking_status == "confirmed"


def refund_notices(db, user):
    return [
        (notice.title, notice.body)
        for notice in db.scalars(
            select(Notification).where(
                Notification.user_id == user.id,
                Notification.notification_type == "booking_refunded",
            )
        )
    ]


@pytest.mark.page("F16", 34)
def test_when_stripe_completes_the_refund_its_inbox_notice_arrives(
    clock, db, client, firebase, stripe, monkeypatch
):
    _game, user, _booking = leave_then_stripe_answers(
        clock, db, client, firebase, monkeypatch, "succeeded"
    )

    assert refund_notices(db, user) == [
        (
            "Refund processed",
            (
                "Your refund was processed for the places you cancelled in this "
                "official game."
            ),
        )
    ]


@pytest.mark.page("F16", 34)
def test_a_completed_refund_notice_still_states_the_game_credit_returned(
    clock, db, client, firebase, stripe, monkeypatch
):
    # Game credit paid $4 of the $10 place: the refund choice restores that $4
    # credit at once, and refunds the card's $6 when Stripe completes it.
    _game, user, _booking = leave_then_stripe_answers(
        clock, db, client, firebase, monkeypatch, "succeeded", credit_cents=400
    )

    assert refund_notices(db, user) == [
        (
            "Refund and credit processed",
            (
                "Your Stripe refund was processed and your Pickup Lane game credit "
                "was restored for the places you cancelled in this official game."
            ),
        )
    ]


@pytest.mark.page("F16", 34)
def test_after_leaving_with_the_refund_choice_the_player_is_told_the_refund_is_being_processed(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)

    response = leave(client, firebase, game, user, REFUND)

    assert response.status_code == 200, response.text
    assert response.json()["message"] == (
        "You left the game. Your $10.00 refund to your original payment method "
        "is being processed."
    )


@pytest.mark.page("F16", 34)
def test_after_leaving_with_the_credit_choice_the_player_is_told_the_game_credit_was_added(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase)

    response = leave(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert response.json()["message"] == (
        "You left the game. $10.00 in game credit was added to your account."
    )


@pytest.mark.page("F16", 34)
def test_after_removing_a_guest_the_player_is_told_what_is_coming_back(
    clock, db, client, firebase, stripe
):
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)

    response = remove_guest(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert response.json()["message"] == (
        "Guest attendance updated. $10.00 in game credit was added to your account."
    )


@pytest.mark.page("F16", 31)
def test_the_value_returned_never_exceeds_what_has_not_already_come_back(
    clock, db, client, firebase, stripe
):
    # $19.70 of game credit paid for two $10 places; Pickup Lane covered the
    # last 30 cents, so checkout charged no card.
    start_at_database_time(clock, db)
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    user, _card = paying_player(db)
    make_game_credit(db, user=user, amount_cents=1970)
    book_official_game(client, firebase, game, user, None, guests=1)
    assert remove_guest(client, firebase, game, user, CREDIT).status_code == 200

    response = leave(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert sorted(returned_credits(db, user)) == [970, 1000]


@pytest.mark.page("F16", 31)
def test_removing_a_guest_from_a_booking_paid_with_game_credit_keeps_the_rest_confirmed(
    clock, db, client, firebase, stripe
):
    # Game credit paid $15 of two $10 places; the card paid $5.
    game, user, booking = booked_official_game(
        clock, db, client, firebase, guests=1, credit_cents=1500
    )

    response = remove_guest(client, firebase, game, user, CREDIT)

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


@pytest.mark.page("F16", 26)
@pytest.mark.page("F16", 31)
def test_after_a_price_change_removing_a_guest_keeps_the_rest_at_its_booked_price(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase, guests=1)
    edit_official_game(db, game, admin(db), price_per_player_cents=1500)

    response = remove_guest(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    db.refresh(booking)
    assert (booking.subtotal_cents, booking.total_cents) == (1000, 1000)


@pytest.mark.page("F16", 33)
def test_when_the_payment_has_no_stripe_charge_the_refund_fails_and_a_money_issue_is_created(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase)
    # Stripe reported the payment succeeded without naming its charge.
    payment = card_payment(db, booking)
    payment.provider_charge_id = None
    db.commit()

    response = leave(client, firebase, game, user, REFUND)

    assert response.status_code == 200, response.text
    assert refunds(db) == [(1000, "player_cancelled", "failed")]
    assert [
        (issue.issue_type, issue.origin_workflow)
        for issue in db.scalars(select(MoneyIssue))
    ] == [("refund_missing_provider_reference", "player_cancellation")]


@pytest.mark.page("F16")
def test_leaving_a_free_official_game_asks_no_choice_and_returns_nothing(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    game = official_game(
        db, starts_at=database_now(db) + timedelta(days=2), price_per_player_cents=0
    )
    user, _card = paying_player(db)
    book_official_game(client, firebase, game, user, None)

    response = leave(client, firebase, game, user)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [("registered_user", "cancelled")]
    assert (refunds(db), returned_credits(db, user)) == ([], [])


@pytest.mark.page("F16", 31)
def test_game_credit_staff_issued_for_the_booking_counts_as_already_given_back(
    clock, db, client, firebase, stripe
):
    game, user, booking = booked_official_game(clock, db, client, firebase)
    staff_issue_credit(db, admin(db), user, booking, 1000)

    response = leave(client, firebase, game, user)

    assert response.status_code == 200, response.text
    assert roster(db, game) == [("registered_user", "cancelled")]
    assert (refunds(db), returned_credits(db, user)) == ([], [])


@pytest.mark.page("F16", 31)
def test_returned_game_credit_staff_reversed_no_longer_counts_as_given_back(
    clock, db, client, firebase, stripe
):
    # $19.70 of game credit paid for two $10 places; Pickup Lane covered the
    # last 30 cents, so checkout charged no card.
    start_at_database_time(clock, db)
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    user, _card = paying_player(db)
    make_game_credit(db, user=user, amount_cents=1970)
    book_official_game(client, firebase, game, user, None, guests=1)
    assert remove_guest(client, firebase, game, user, CREDIT).status_code == 200
    guest_credit = db.scalars(
        select(GameCredit).where(GameCredit.credit_reason == "player_cancelled_on_time")
    ).one()
    staff_reverse_credit(db, admin(db), guest_credit)

    response = leave(client, firebase, game, user, CREDIT)

    assert response.status_code == 200, response.text
    assert [
        credit.amount_cents
        for credit in db.scalars(
            select(GameCredit).where(
                GameCredit.credit_reason == "player_cancelled_on_time",
                GameCredit.credit_status == "active",
            )
        )
    ] == [1000]


@pytest.mark.page("F16", 31)
def test_removing_a_guest_with_the_refund_choice_returns_the_credit_paid_share_as_credit(
    clock, db, client, firebase, stripe
):
    # Game credit paid $15 of two $10 places and the card paid $5. The guest's
    # $10 comes back as the card's $5 and $5 of new game credit; the $15
    # credit use is larger than the guest's share, so it is not restored.
    game, user, _booking = booked_official_game(
        clock, db, client, firebase, guests=1, credit_cents=1500
    )

    response = remove_guest(client, firebase, game, user, REFUND)

    assert response.status_code == 200, response.text
    assert returned_credits(db, user) == [500]


def cancellation_refunds(db):
    return [
        refund.amount_cents
        for refund in db.scalars(
            select(Refund).where(Refund.origin_workflow == "official_game_cancellation")
        )
    ]


@pytest.mark.page("F16")
def test_after_a_guests_value_came_back_as_credit_staff_cancelling_refund_only_the_rest(
    clock, db, client, firebase, stripe
):
    # The card paid $20 for two places; the guest's $10 already came back as
    # game credit, so cancelling the game refunds the other $10.
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)
    assert remove_guest(client, firebase, game, user, CREDIT).status_code == 200

    staff_cancel_official_game(db, game, admin(db))

    assert cancellation_refunds(db) == [1000]


@pytest.mark.page("F16")
def test_after_a_guests_value_came_back_on_a_credit_paid_booking_staff_cancelling_return_only_the_rest(
    clock, db, client, firebase, stripe
):
    # $19.70 of game credit paid for two $10 places; Pickup Lane covered the
    # last 30 cents. The guest's $10 already came back as game credit, so
    # cancelling returns the other $9.70, not the whole $19.70 credit use.
    start_at_database_time(clock, db)
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    user, _card = paying_player(db)
    make_game_credit(db, user=user, amount_cents=1970)
    book_official_game(client, firebase, game, user, None, guests=1)
    assert remove_guest(client, firebase, game, user, CREDIT).status_code == 200

    staff_cancel_official_game(db, game, admin(db))

    db.expire_all()
    given_back = db.scalar(
        select(func.sum(GameCredit.available_cents)).where(
            GameCredit.user_id == user.id
        )
    )
    assert given_back == 1970


@pytest.mark.page("F16")
def test_staff_removal_of_a_booking_that_already_had_credit_back_refunds_only_the_rest(
    clock, db, client, firebase, stripe
):
    # $20 by card for two $10 places; the guest's $10 already came back as
    # game credit, so staff removal offers to refund only the other $10.
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)
    assert remove_guest(client, firebase, game, user, CREDIT).status_code == 200
    place = db.scalars(
        select(GameParticipant).where(
            GameParticipant.game_id == game.id,
            GameParticipant.user_id == user.id,
            GameParticipant.participant_type == "registered_user",
        )
    ).one()

    preview = staff_removal_preview(db, game, place)

    assert (
        preview.classification,
        preview.blocking_reasons,
        preview.cash_refundable_cents,
        preview.credit_restorable_cents,
        preview.credit_issuable_cents,
    ) == ("refund_cash", [], 1000, 0, 0)


@pytest.mark.page("F16", 34)
def test_a_refund_complete_notice_for_a_staff_cancellation_does_not_claim_credit_came_back(
    clock, db, client, firebase, stripe, monkeypatch
):
    # The guest's $10 came back as game credit, with its own notice; staff
    # then cancel the game and refund the other $10 to the card.
    game, user, _booking = booked_official_game(clock, db, client, firebase, guests=1)
    assert remove_guest(client, firebase, game, user, CREDIT).status_code == 200
    staff_cancel_official_game(db, game, admin(db))

    stripe_answers_the_refund(db, monkeypatch, "succeeded")

    assert refund_notices(db, user) == [
        (
            "Refund processed",
            "Your refund was processed for this canceled official game.",
        )
    ]


def official_host(clock, db, client, firebase):
    """A player staff added to a paid official game two days out and made host."""
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    host, card = paying_player(db)
    staff_added_player(db, game, staff, host)
    assigned = client.post(
        f"/admin/official-games/{game.id}/host",
        headers=firebase.sign_in(staff),
        json={"host_user_id": str(host.id)},
    )
    assert assigned.status_code == 200, assigned.text
    return game, host, card


def add_paid_guest(client, firebase, game, host, card):
    response = client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(host),
        json={"guest_count": 1, "payment_method_id": str(card.id)},
    )
    assert response.status_code == 201, response.text
    return response


@pytest.mark.page("F16", 35)
def test_an_official_host_pays_only_for_their_guest_through_checkout(
    clock, db, client, firebase, stripe
):
    game, host, card = official_host(clock, db, client, firebase)

    add_paid_guest(client, firebase, game, host, card)

    booking = booking_for(db, game, host)
    db.refresh(booking)
    assert card_payment(db, booking).amount_cents == 1000
    assert (booking.payment_status, booking.total_cents) == ("paid", 1000)
    assert roster(db, game) == [("admin_added", "confirmed"), ("guest", "confirmed")]
    party = db.scalars(
        select(GameParticipant).where(GameParticipant.booking_id == booking.id)
    ).all()
    assert sorted(spot.price_cents for spot in party) == [0, 1000]


@pytest.mark.page("F16", 35)
def test_an_official_host_with_a_paid_guest_leaves_on_the_usual_terms(
    clock, db, client, firebase, stripe
):
    game, host, card = official_host(clock, db, client, firebase)
    add_paid_guest(client, firebase, game, host, card)
    booking = booking_for(db, game, host)
    assert leaving_returns_money(client, firebase, game, host) is True

    response = leave(client, firebase, game, host, REFUND)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).host_user_id is None
    assert [
        (refund.amount_cents, refund.payment_id)
        for refund in db.scalars(select(Refund))
    ] == [(1000, card_payment(db, booking).id)]
    assert roster(db, game) == [("admin_added", "cancelled"), ("guest", "cancelled")]


def credited_official_host(clock, db, client, firebase, *, guests):
    """A booked $10 player made host, so staff credit their own spot in full."""
    game, host, booking = booked_official_game(
        clock, db, client, firebase, guests=guests
    )
    assigned = client.post(
        f"/admin/official-games/{game.id}/host",
        headers=firebase.sign_in(admin(db)),
        json={"host_user_id": str(host.id)},
    )
    assert assigned.status_code == 200, assigned.text
    return game, host, booking


def host_credit(db, booking):
    return db.execute(
        select(
            GameCredit.credit_reason,
            GameCredit.amount_cents,
            GameCredit.available_cents,
        ).where(GameCredit.source_booking_id == booking.id)
    ).all()


@pytest.mark.page("F16", 35)
def test_a_fully_credited_solo_host_leaves_without_a_choice_and_gets_nothing_back(
    clock, db, client, firebase, stripe
):
    game, host, booking = credited_official_host(clock, db, client, firebase, guests=0)
    assert leaving_returns_money(client, firebase, game, host) is False

    response = leave(client, firebase, game, host)

    assert response.status_code == 200, response.text
    assert response.json()["refund_eligible"] is False
    db.refresh(game)
    db.refresh(booking)
    assert game.host_user_id is None
    assert booking.booking_status == "cancelled"
    assert roster(db, game) == [("registered_user", "cancelled")]
    assert (refunds(db), returned_credits(db, host)) == ([], [])
    assert host_credit(db, booking) == [("official_host_assignment", 1000, 1000)]


@pytest.mark.page("F16", 35)
def test_a_credited_host_with_a_paid_guest_gets_back_only_the_guests_value(
    clock, db, client, firebase, stripe
):
    game, host, booking = credited_official_host(clock, db, client, firebase, guests=1)
    assert leaving_returns_money(client, firebase, game, host) is True

    missing_choice = leave(client, firebase, game, host)

    assert missing_choice.status_code == 422
    assert missing_choice.json()["detail"] == "Choose a refund or game credit."
    db.refresh(game)
    db.refresh(booking)
    assert game.host_user_id == host.id
    assert booking.booking_status == "confirmed"
    assert roster(db, game) == [
        ("guest", "confirmed"),
        ("registered_user", "confirmed"),
    ]
    assert (refunds(db), returned_credits(db, host)) == ([], [])

    response = leave(client, firebase, game, host, REFUND)

    assert response.status_code == 200, response.text
    assert response.json()["refund_eligible"] is True
    db.refresh(game)
    db.refresh(booking)
    assert game.host_user_id is None
    assert booking.booking_status == "cancelled"
    assert roster(db, game) == [
        ("guest", "cancelled"),
        ("registered_user", "cancelled"),
    ]
    assert refunds(db) == [(1000, "player_cancelled", "approved")]
    assert returned_credits(db, host) == []
    assert host_credit(db, booking) == [("official_host_assignment", 1000, 1000)]
