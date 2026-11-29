"""F14 the publish fee: what it costs, how it is charged, and what it waits for."""

import uuid
from dataclasses import replace
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import (
    CommunityPublishAttempt,
    Game,
    HostPublishEntitlement,
    HostPublishFee,
    Payment,
)

from .conftest import (
    PUBLISH_FEE_CENTS,
    game_request,
    make_host,
    make_paying_host,
    paid_fee_request,
    publish,
    publish_first_free_game,
    publishing_state,
)


def games_hosted_by(db, host):
    return db.scalar(select(func.count(Game.id)).where(Game.host_user_id == host.id))


def fee_payment(db, response):
    return db.get(Payment, uuid.UUID(response.json()["payment_id"]))


@pytest.mark.page("F14", 4)
def test_the_hosts_first_publication_has_its_fee_waived(clock, db, client, firebase):
    host = make_host(db)

    response = publish(
        client, firebase, host, game_request(clock.now + timedelta(days=3))
    )

    assert response.status_code == 201, response.text
    game_id = uuid.UUID(response.json()["game"]["id"])
    fee = db.scalar(select(HostPublishFee).where(HostPublishFee.game_id == game_id))
    assert (fee.fee_status, fee.amount_cents, fee.waiver_reason, fee.payment_id) == (
        "waived",
        0,
        "first_game_free",
        None,
    )
    waiver = db.scalar(
        select(HostPublishEntitlement).where(
            HostPublishEntitlement.host_user_id == host.id
        )
    )
    assert (waiver.entitlement_type, waiver.status, waiver.used_by_game_id) == (
        "first_free",
        "used",
        game_id,
    )


@pytest.mark.page("F14", 4)
def test_a_later_publication_charges_the_fee_to_the_saved_card_then_publishes(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))

    response = publish(
        client, firebase, host, paid_fee_request(clock.now + timedelta(days=4), card)
    )

    assert response.status_code == 201, response.text
    # Stripe confirms the charge before the game is created.
    assert response.json()["status"] == "processing"
    assert response.json()["game"] is None
    payment = fee_payment(db, response)
    assert (payment.amount_cents, payment.payer_user_id) == (PUBLISH_FEE_CENTS, host.id)
    assert [charge["amount_cents"] for charge in stripe.created] == [PUBLISH_FEE_CENTS]

    stripe.report(db, payment, "succeeded")

    attempt = db.scalar(
        select(CommunityPublishAttempt).where(
            CommunityPublishAttempt.payment_id == payment.id
        )
    )
    assert attempt.attempt_status == "succeeded"
    fee = db.scalar(
        select(HostPublishFee).where(HostPublishFee.game_id == attempt.created_game_id)
    )
    assert (fee.fee_status, fee.amount_cents, fee.payment_id) == (
        "paid",
        PUBLISH_FEE_CENTS,
        payment.id,
    )
    assert games_hosted_by(db, host) == 2


@pytest.mark.page("F14", 4)
def test_the_fee_check_reports_the_waiver_then_the_fee_without_changing_anything(
    clock, db, client, firebase
):
    host = make_host(db)
    headers = firebase.sign_in(host)

    before_first = client.get("/community-games/publish-fee", headers=headers)

    assert before_first.status_code == 200
    assert before_first.json() == {
        "amount_cents": 0,
        "currency": "USD",
        "waiver_reason": "first_game_free",
    }
    assert before_first.headers["Cache-Control"] == "no-store"
    # Reading the fee creates no waiver record; publishing does.
    assert (
        db.scalar(
            select(func.count(HostPublishEntitlement.id)).where(
                HostPublishEntitlement.host_user_id == host.id
            )
        )
        == 0
    )

    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    after_first = client.get("/community-games/publish-fee", headers=headers)

    assert after_first.json() == {
        "amount_cents": PUBLISH_FEE_CENTS,
        "currency": "USD",
        "waiver_reason": "none",
    }


@pytest.mark.page("F14", 9)
def test_a_fee_that_needs_card_authentication_returns_that_step_and_no_game(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    stripe.confirm_status = "requires_action"

    response = publish(
        client, firebase, host, paid_fee_request(clock.now + timedelta(days=4), card)
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "requires_action"
    assert body["client_secret"]
    assert body["game"] is None
    assert body["created_game_id"] is None
    assert games_hosted_by(db, host) == 1


@pytest.mark.page("F14", 9)
def test_a_pending_fee_creates_no_game_until_stripe_reports_success(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    stripe.confirm_status = "processing"
    headers = firebase.sign_in(host)

    response = publish(
        client, firebase, host, paid_fee_request(clock.now + timedelta(days=4), card)
    )
    attempt_path = f"/community-games/publish-attempts/{response.json()['attempt_id']}"
    pending = client.get(attempt_path, headers=headers)

    assert pending.status_code == 200
    assert pending.json()["status"] == "processing"
    assert pending.json()["created_game_id"] is None
    assert games_hosted_by(db, host) == 1

    stripe.report(db, fee_payment(db, response), "succeeded")
    published = client.get(attempt_path, headers=headers)

    assert published.json()["status"] == "published"
    game = db.get(Game, uuid.UUID(published.json()["created_game_id"]))
    assert game.host_user_id == host.id
    assert games_hosted_by(db, host) == 2


@pytest.mark.page("F14", 10)
def test_a_fee_bearing_publication_without_a_saved_card_is_refused(
    clock, db, client, firebase, stripe
):
    host = make_host(db, stripe_customer_id=f"cus_test_{uuid.uuid4().hex[:10]}")
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(
            clock.now + timedelta(days=4), expected_fee_cents=PUBLISH_FEE_CENTS
        ),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Choose a saved card before publishing."
    assert publishing_state(db) == before
    assert stripe.created == []


@pytest.mark.page("F14", 10)
def test_an_expired_card_cannot_pay_the_fee(clock, db, client, firebase, stripe):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    card.exp_year = clock.now.year - 1
    stripe.cards[card.stripe_payment_method_id] = replace(
        stripe.cards[card.stripe_payment_method_id], exp_year=card.exp_year
    )
    db.commit()
    before = publishing_state(db)

    response = publish(
        client, firebase, host, paid_fee_request(clock.now + timedelta(days=4), card)
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"] == "This saved card is expired. Choose another card."
    )
    assert publishing_state(db) == before
    assert stripe.created == []


@pytest.mark.page("F14", 10)
def test_a_card_no_longer_linked_at_stripe_cannot_pay_the_fee(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    # Stripe now reports the card under another customer.
    stripe.cards[card.stripe_payment_method_id] = replace(
        stripe.cards[card.stripe_payment_method_id],
        customer_id="cus_test_someone_else",
    )
    before = publishing_state(db)

    response = publish(
        client, firebase, host, paid_fee_request(clock.now + timedelta(days=4), card)
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This saved card is no longer linked to your Stripe customer."
    )
    assert publishing_state(db) == before
    assert stripe.created == []


@pytest.mark.page("F14", 10)
def test_a_declined_card_fails_the_attempt_and_publishes_no_game(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    stripe.confirm_status = "requires_payment_method"

    response = publish(
        client, firebase, host, paid_fee_request(clock.now + timedelta(days=4), card)
    )

    assert response.status_code == 201, response.text
    assert response.json()["status"] == "failed"
    assert response.json()["error_message"] == (
        "This saved card could not be charged. Choose another card."
    )
    attempt = db.get(CommunityPublishAttempt, uuid.UUID(response.json()["attempt_id"]))
    assert (attempt.attempt_status, attempt.created_game_id) == ("failed", None)
    assert games_hosted_by(db, host) == 1


@pytest.mark.page("F14", 15)
def test_a_fee_other_than_the_one_shown_is_refused_before_any_charge(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    before = publishing_state(db)

    # Review showed a free publication, but the first-game waiver is now used.
    response = publish(
        client,
        firebase,
        host,
        game_request(
            clock.now + timedelta(days=4),
            payment_method_id=str(card.id),
            expected_fee_cents=0,
        ),
    )

    assert response.status_code == 409
    assert response.json()["code"] == "PUBLISH.FEE_CHANGED"
    assert response.json()["detail"]["amount_cents"] == PUBLISH_FEE_CENTS
    assert response.json()["message"] == (
        "Your publish fee is now $4.99. Review it before publishing."
    )
    assert publishing_state(db) == before
    assert stripe.created == []
