"""Hosts, requests, and Stripe answers shared by the F14 Create Game tests."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from backend.models import (
    CommunityGameDetail,
    CommunityPublishAttempt,
    Game,
    GameParticipant,
    HostPublishEntitlement,
    HostPublishFee,
    Payment,
    Venue,
)
from backend.services import payment_method_service
from backend.tests.factories import make_saved_card, make_user

PUBLISH_FEE_CENTS = 499

REAL_CARD_VERIFICATION = payment_method_service.verify_saved_payment_method_with_stripe


@pytest.fixture
def stripe(stripe, monkeypatch):
    """Fake Stripe for publish fees too, keeping the real saved-card decision.

    Publish fees call Stripe from their own module, which the shared fixture
    does not cover. Only Stripe's answers are fake: the check that a saved card
    is still linked and unexpired runs as it does in the app.
    """
    # Imported here: at module level it would load the app's settings too early.
    from backend.services import community_game_publish_service

    for name in ("create_payment_intent", "confirm_payment_intent"):
        monkeypatch.setattr(community_game_publish_service, name, getattr(stripe, name))
    monkeypatch.setattr(
        community_game_publish_service, "get_stripe_currency", lambda: "USD"
    )
    monkeypatch.setattr(
        payment_method_service,
        "verify_saved_payment_method_with_stripe",
        REAL_CARD_VERIFICATION,
    )
    return stripe


def make_host(db, **overrides):
    """An active, email-verified account eligible to host."""
    values = {"hosting_status": "eligible", "email_verified_at": datetime.now(UTC)}
    values.update(overrides)
    return make_user(db, **values)


def make_paying_host(db, stripe, **card_overrides):
    """A host with a Stripe customer and one saved card Stripe also knows."""
    from backend.services.stripe_service import StripePaymentMethodCardResult

    host = make_host(db, stripe_customer_id=f"cus_test_{uuid.uuid4().hex[:10]}")
    card = make_saved_card(db, user=host, **card_overrides)
    stripe.cards[card.stripe_payment_method_id] = StripePaymentMethodCardResult(
        id=card.stripe_payment_method_id,
        customer_id=host.stripe_customer_id,
        card_fingerprint=card.card_fingerprint,
        card_brand=card.card_brand,
        card_last4=card.card_last4,
        exp_month=card.exp_month,
        exp_year=card.exp_year,
    )
    return host, card


def game_request(starts_at, **overrides):
    """A complete free community game as the Create Game page sends it."""
    values = {
        "starts_at": starts_at.isoformat(),
        "ends_at": (starts_at + timedelta(hours=2)).isoformat(),
        "timezone": "America/Chicago",
        "format_label": "7v7",
        "game_player_group": "coed",
        "skill_level": "intermediate",
        "environment_type": "outdoor",
        "total_spots": 14,
        "price_per_player_cents": 0,
        "venue": {
            "name": "Harrison Park",
            "address_line_1": "1824 S Wood St",
            "city": "Chicago",
            "state": "IL",
            "postal_code": "60608",
            "country_code": "US",
            "neighborhood": "Pilsen",
        },
        "payment_methods_snapshot": [],
        "payment_instructions_snapshot": None,
        "custom_rules_text": "Bring a light and a dark shirt.",
        "game_notes": "Meet at the north field.",
        "parking_notes": "Street parking on Wood St.",
        "payment_method_id": None,
        "expected_fee_cents": 0,
    }
    values.update(overrides)
    return values


def paid_fee_request(starts_at, card, **overrides):
    """A game request that pays the $4.99 publish fee with ``card``."""
    return game_request(
        starts_at,
        payment_method_id=str(card.id),
        expected_fee_cents=PUBLISH_FEE_CENTS,
        **overrides,
    )


def publish(client, firebase, user, body, **sign_in):
    return client.post(
        "/community-games/publish",
        headers=firebase.sign_in(user, **sign_in),
        json=body,
    )


def publish_first_free_game(client, firebase, host, starts_at):
    """Use the host's waived first publication, so the next one owes the fee."""
    response = publish(client, firebase, host, game_request(starts_at))
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "published"
    return response.json()["game"]["id"]


def publishing_state(db):
    """Snapshot the rows a refused publication must leave unchanged."""
    return {
        model.__name__: db.execute(select(model.__table__).order_by(model.id)).all()
        for model in (
            Game,
            CommunityGameDetail,
            GameParticipant,
            HostPublishFee,
            HostPublishEntitlement,
            CommunityPublishAttempt,
            Payment,
            Venue,
        )
    }
