"""F14 one active community game per host per local date, and repeated submits."""

import uuid
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import CommunityPublishAttempt, Game, Payment

from .conftest import (
    game_request,
    make_paying_host,
    paid_fee_request,
    publish,
    publish_first_free_game,
    publishing_state,
)

DATE_CONFLICT = "You already have a community game on this date."


@pytest.mark.page("F14", 8)
def test_a_second_game_on_the_same_local_date_is_refused_and_the_first_is_unchanged(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    starts_at = clock.now + timedelta(days=3)
    first_id = publish_first_free_game(client, firebase, host, starts_at)
    first = db.get(Game, uuid.UUID(first_id))
    first_values = (first.starts_at, first.title, first.game_status)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        paid_fee_request(starts_at + timedelta(hours=3), card),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == DATE_CONFLICT
    assert publishing_state(db) == before
    db.refresh(first)
    assert (first.starts_at, first.title, first.game_status) == first_values


@pytest.mark.page("F14", 8)
def test_a_paid_publication_on_a_date_with_the_hosts_game_is_refused_before_any_charge(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    starts_at = clock.now + timedelta(days=3)
    publish_first_free_game(client, firebase, host, starts_at)

    response = publish(
        client, firebase, host, paid_fee_request(starts_at + timedelta(hours=3), card)
    )

    assert response.status_code == 409
    assert stripe.created == []
    assert (
        db.scalar(
            select(func.count(Payment.id)).where(Payment.payer_user_id == host.id)
        )
        == 0
    )
    assert (
        db.scalar(
            select(func.count(CommunityPublishAttempt.id)).where(
                CommunityPublishAttempt.host_user_id == host.id
            )
        )
        == 0
    )


@pytest.mark.page("F14", 12)
def test_submitting_the_same_free_publication_twice_creates_one_game_and_no_fee(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    body = game_request(clock.now + timedelta(days=3), payment_method_id=str(card.id))

    first = publish(client, firebase, host, body)
    repeat = publish(client, firebase, host, body)

    assert first.status_code == 201, first.text
    assert repeat.status_code == 409
    assert repeat.json()["detail"] == DATE_CONFLICT
    assert (
        db.scalar(select(func.count(Game.id)).where(Game.host_user_id == host.id)) == 1
    )
    assert stripe.created == []
    assert (
        db.scalar(
            select(func.count(Payment.id)).where(Payment.payer_user_id == host.id)
        )
        == 0
    )


@pytest.mark.page("F14", 12)
def test_a_second_paid_submission_while_the_first_fee_is_pending_is_refused(
    clock, db, client, firebase, stripe
):
    host, card = make_paying_host(db, stripe)
    publish_first_free_game(client, firebase, host, clock.now + timedelta(days=3))
    stripe.confirm_status = "processing"
    body = paid_fee_request(clock.now + timedelta(days=4), card)

    first = publish(client, firebase, host, body)
    repeat = publish(client, firebase, host, body)

    assert first.status_code == 201, first.text
    assert first.json()["status"] == "processing"
    assert repeat.status_code == 409
    assert repeat.json()["detail"] == (
        "You already have a community game publish payment in progress for this date."
    )
    assert (
        db.scalar(
            select(func.count(Payment.id)).where(Payment.payer_user_id == host.id)
        )
        == 1
    )
    assert len(stripe.created) == 1
