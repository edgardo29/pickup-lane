"""F27 which recorded outcomes the log shows (Section 4.1).

Actions are built the way the app records them. A staff refund retry is
recorded as pending: the retry is queued and Stripe has not finished it. A
failed action is what a staff credit retry records when the credit cannot be
returned; no reachable workflow lets staff retry such a credit today, so the
failed action is recorded with the app's own recorder exactly as the credit
retry's failure branch writes it, on a credit money issue opened by a real
official game cancellation.
"""

import uuid
from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import func, select

from backend.models import AdminAction, Game, GameCredit, MoneyIssue, Refund
from backend.tests.conftest import database_now
from backend.tests.factories import (
    make_game,
    make_game_credit,
    make_saved_card,
    make_user,
)


def action_ids(response) -> list[str]:
    return [action["id"] for action in response.json()["actions"]]


def staff_member(db):
    return make_user(db, role="admin", date_of_birth=date(1990, 1, 1))


def paying_player(db):
    """A complete player with a Stripe customer and one saved card."""
    user = make_user(
        db,
        date_of_birth=date(1990, 1, 1),
        stripe_customer_id=f"cus_test_{uuid.uuid4().hex[:10]}",
    )
    return user, make_saved_card(db, user=user)


def official_game_two_days_out(db):
    return make_game(
        db, game_type="official", starts_at=database_now(db) + timedelta(days=2)
    )


def book(client, firebase, game, user, card=None):
    """Book through checkout, as the player does."""
    body = {"guest_count": 0}
    if card is not None:
        body["payment_method_id"] = str(card.id)
    response = client.post(
        f"/checkout/games/{game.id}/payment-intent",
        headers=firebase.sign_in(user),
        json=body,
    )
    assert response.status_code == 201, response.text


def stripe_declines_the_refund(db, monkeypatch):
    """The worker runs the queued refund, and Stripe answers that it failed."""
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
            status="failed",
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


def staff_retry_a_declined_refund(clock, db, client, firebase, monkeypatch):
    """A player leaves a paid game for a refund Stripe declines; staff retry it.

    Returns the staff member and the action the retry records.
    """
    clock.move_to(database_now(db))
    staff = staff_member(db)
    game = official_game_two_days_out(db)
    user, card = paying_player(db)
    book(client, firebase, game, user, card)
    left = client.post(
        f"/games/{game.id}/leave",
        headers=firebase.sign_in(user),
        json={"relief_choice": "original_payment_method"},
    )
    assert left.status_code == 200, left.text
    stripe_declines_the_refund(db, monkeypatch)
    refund = db.scalars(select(Refund)).one()
    retried = client.post(
        f"/admin/money/refunds/{refund.id}/retry",
        headers=firebase.sign_in(staff),
        json={"reason": "Card issue fixed.", "idempotency_key": "refund-retry-0001"},
    )
    assert retried.status_code == 200, retried.text
    retry = db.scalars(
        select(AdminAction).where(AdminAction.action_type == "update_refund")
    ).one()
    return staff, retry


def staff_credit_retry_fails(clock, db, client, firebase):
    """A staff credit retry fails on a credit money issue from a cancellation.

    A player books with part of a $15 game credit, and staff then reverse the
    rest of that credit, so cancelling the game cannot return it: the cancellation is refused and a credit
    money issue is opened. The credit retry's failure is then recorded as the
    retry records it. Returns the staff member, the reversal, and the failure.
    """
    # Imported here: this file loads before the test settings are in place.
    from backend.schemas.game_credit_schema import GameCreditReverseCreate
    from backend.services.admin_action_service import record_admin_action
    from backend.services.game_credit_admin_service import reverse_admin_game_credit

    clock.move_to(database_now(db))
    staff = staff_member(db)
    game = official_game_two_days_out(db)
    user, _card = paying_player(db)
    make_game_credit(db, user=user, amount_cents=1500)
    book(client, firebase, game, user)
    credit = db.scalars(select(GameCredit).where(GameCredit.user_id == user.id)).one()
    reverse_admin_game_credit(
        db,
        admin_user=staff,
        game_credit_id=credit.id,
        payload=GameCreditReverseCreate(note="Issued in error"),
    )
    headers = firebase.sign_in(staff)
    preview = client.post(
        f"/admin/official-games/{game.id}/cancel-preview", headers=headers
    )
    cancelled = client.post(
        f"/admin/official-games/{game.id}/cancel",
        headers=headers,
        json={
            "preview_token": preview.json()["preview_token"],
            "reason": "Field closed.",
        },
    )
    assert cancelled.status_code == 409, cancelled.text
    assert cancelled.json()["detail"] == (
        "Game credit could not be restored. The game was not cancelled and a "
        "Money Issue was created."
    )
    issue = db.scalars(select(MoneyIssue)).one()
    assert issue.issue_type == "credit_restore_failed"
    failed = record_admin_action(
        db,
        admin_user_id=staff.id,
        action_type="retry_money_issue_credit",
        outcome="failed",
        target_user_id=issue.target_user_id,
        target_game_id=issue.target_game_id,
        target_booking_id=issue.target_booking_id,
        target_payment_id=issue.target_payment_id,
        target_game_credit_id=issue.target_game_credit_id,
        target_credit_usage_id=issue.target_credit_usage_id,
        target_money_issue_id=issue.id,
        reason="Retry the credit return.",
        idempotency_key="credit-retry-0001",
        metadata={
            "issue_type": issue.issue_type,
            "operation_key": issue.operation_key,
            "retry_kind": "restore",
            "failure": "game_credit_ledger_error",
            "source": "admin_money_issue_credit_retry",
        },
    )
    db.commit()
    reversal = db.scalars(
        select(AdminAction).where(AdminAction.action_type == "reverse_credit")
    ).one()
    return staff, reversal, failed


@pytest.mark.page("F27", 17)
def test_a_rejected_admin_action_leaves_no_entry(db, client, firebase):
    admin = make_user(db, role="admin")
    # Cancellation reads the real time, so the game must not have started yet.
    game = make_game(db, starts_at=datetime.now(UTC) + timedelta(days=3))
    headers = firebase.sign_in(admin)

    # Cancelling without the current preview is refused.
    rejected = client.post(
        f"/admin/official-games/{game.id}/cancel",
        json={"preview_token": "0" * 64, "reason": "Field closed."},
        headers=headers,
    )
    response = client.get("/admin/actions/log", headers=headers)

    assert rejected.status_code == 409
    assert rejected.json()["detail"] == (
        "Cancellation impact changed. Refresh the preview before cancelling."
    )
    assert response.status_code == 200
    assert response.json()["actions"] == []
    assert db.scalar(select(func.count()).select_from(AdminAction)) == 0
    assert db.scalar(select(Game.game_status).where(Game.id == game.id)) == "active"


def test_an_action_recorded_as_failed_is_not_listed(
    clock, db, client, firebase, stripe
):
    """F27 Section 4.1: failed attempts are not shown."""
    staff, reversal, failed = staff_credit_retry_fails(clock, db, client, firebase)

    response = client.get("/admin/actions/log", headers=firebase.sign_in(staff))

    assert response.status_code == 200
    listed = action_ids(response)
    assert str(reversal.id) in listed
    assert str(failed.id) not in listed


def test_an_action_recorded_as_failed_does_not_open_in_detail(
    clock, db, client, firebase, stripe
):
    """F27 Section 4.1: failed attempts are not shown."""
    staff, _reversal, failed = staff_credit_retry_fails(clock, db, client, firebase)

    response = client.get(
        f"/admin/actions/{failed.id}", headers=firebase.sign_in(staff)
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Admin action not found."


@pytest.mark.page("F27", 21)
def test_an_action_waiting_for_stripe_is_listed(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, retry = staff_retry_a_declined_refund(
        clock, db, client, firebase, monkeypatch
    )

    response = client.get("/admin/actions/log", headers=firebase.sign_in(staff))

    assert retry.outcome == "pending"
    assert response.status_code == 200
    assert action_ids(response) == [str(retry.id)]


@pytest.mark.page("F27", 21)
def test_an_action_waiting_for_stripe_opens_in_detail(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, retry = staff_retry_a_declined_refund(
        clock, db, client, firebase, monkeypatch
    )

    response = client.get(f"/admin/actions/{retry.id}", headers=firebase.sign_in(staff))

    assert retry.outcome == "pending"
    assert response.status_code == 200
    assert (response.json()["id"], response.json()["action_label"]) == (
        str(retry.id),
        "Refund updated",
    )
