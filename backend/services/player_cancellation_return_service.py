"""Value a player gets back for places they cancel in a paid official game.

Game Details, Section 4.3: leaving, or removing guests, 24 or more hours before
start returns each cancelled place's booked price, limited to what the booking
paid and has not already had back. With a refund, the card-paid part is
refunded through Stripe and any part paid with game credit comes back as game
credit; with game credit, all of it comes back as game credit.

A refund is recorded as approved and handed to the refund fulfillment job,
which charges Stripe and raises a Money Issue if Stripe declines it. A refund
that cannot be started, because the payment has no Stripe charge, is recorded
as failed with its own Money Issue. Callers own the transaction.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    Game,
    GameCredit,
    GameParticipant,
    Payment,
    Refund,
    User,
)
from backend.services.admin_money_issue_service import stage_refund_money_issue
from backend.services.booking_paid_value_service import (
    PLAYER_CANCELLATION_CREDIT_REASON,
    booking_returnable_cents,
    card_available_by_payment,
    succeeded_payments,
)
from backend.services.game_credit_service import (
    redeemed_usages_that_fit,
    restore_redeemed_game_credit_usage_record,
)
from backend.services.game_notification_service import (
    create_or_reopen_booking_refunded_notification,
)
from backend.services.game_participant_rules import OFFICIAL_ROSTER_PARTICIPANT_TYPES
from backend.services.game_rules import (
    ACTIVE_JOIN_STATUSES,
    game_requires_app_player_payment,
    is_refund_eligible,
)
from backend.services.payment_job_service import build_production_job_registry
from backend.services.refund_event_service import record_refund_event
from backend.services.refund_fulfillment_service import enqueue_refund_fulfillment_job

REFUND_CHOICE = "original_payment_method"
PLAYER_CANCELLATION_WORKFLOW = "player_cancellation"


@dataclass(frozen=True)
class ReturnLabels:
    """How one workflow labels the refunds, credit, and notice of a return."""

    origin_workflow: str
    refund_reason: str
    credit_reason: str
    restore_reason: str
    notice_context: str
    refund_summary: str
    refund_not_started_summary: str


PLAYER_CANCELLATION_LABELS = ReturnLabels(
    origin_workflow=PLAYER_CANCELLATION_WORKFLOW,
    refund_reason="player_cancelled",
    credit_reason=PLAYER_CANCELLATION_CREDIT_REASON,
    restore_reason="player_cancelled",
    notice_context="player_cancellation",
    refund_summary="Player-cancellation refund recorded.",
    refund_not_started_summary="Player-cancellation refund could not start.",
)


@dataclass(frozen=True)
class CancellationReturn:
    refunded_cents: int
    credited_cents: int

    @property
    def total_cents(self) -> int:
        return self.refunded_cents + self.credited_cents


def require_relief_choice(relief_choice: str | None) -> str:
    if relief_choice is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Choose a refund or game credit.",
        )
    return relief_choice


def cancellation_returns_value(
    db: Session,
    booking: Booking | None,
    cancelled_participants: list[GameParticipant],
    *,
    is_on_time_paid_cancellation: bool,
) -> bool:
    """Whether cancelling these places returns money, so the player must choose how."""
    return (
        is_on_time_paid_cancellation
        and booking is not None
        and any(participant.price_cents > 0 for participant in cancelled_participants)
        and booking_returnable_cents(db, booking) > 0
    )


def leaving_returns_value(
    db: Session, game: Game, user: User, *, now: datetime
) -> bool:
    """Whether this player leaving the game now would get money back.

    Game Details shows the refund-or-credit choice from this answer, so the page
    asks in exactly the cases the leave request requires a choice.
    """
    if not game_requires_app_player_payment(game) or not is_refund_eligible(
        game.starts_at, now
    ):
        return False
    booking = db.scalar(
        select(Booking)
        .join(GameParticipant, GameParticipant.booking_id == Booking.id)
        .where(
            GameParticipant.game_id == game.id,
            GameParticipant.user_id == user.id,
            GameParticipant.participant_type.in_(OFFICIAL_ROSTER_PARTICIPANT_TYPES),
            GameParticipant.participant_status == "confirmed",
        )
        .limit(1)
    )
    if booking is None:
        return False
    places = list(
        db.scalars(
            select(GameParticipant).where(
                GameParticipant.booking_id == booking.id,
                GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
            )
        ).all()
    )
    return cancellation_returns_value(
        db, booking, places, is_on_time_paid_cancellation=True
    )


def return_cancelled_places_value(
    db: Session,
    *,
    game: Game,
    booking: Booking,
    cancelled_participants: list[GameParticipant],
    relief_choice: str,
    player: User,
    now: datetime,
    labels: ReturnLabels = PLAYER_CANCELLATION_LABELS,
    operation_key: str | None = None,
    acting_user: User | None = None,
) -> CancellationReturn:
    """Return the cancelled places' value as a refund or game credit.

    operation_key makes each refund and credit key stable for the workflow;
    acting_user is who requested the refund when it is not the player.
    """
    payments = succeeded_payments(db, booking, for_update=True)
    card_available = card_available_by_payment(db, payments)
    card_available_cents = sum(card_available.values())
    returnable_cents = booking_returnable_cents(db, booking)
    value_cents = min(
        sum(participant.price_cents for participant in cancelled_participants),
        returnable_cents,
    )
    if value_cents <= 0:
        return CancellationReturn(refunded_cents=0, credited_cents=0)

    operation_key = operation_key or f"{PLAYER_CANCELLATION_WORKFLOW}:{uuid.uuid4()}"
    refund_cents = (
        min(value_cents, card_available_cents) if relief_choice == REFUND_CHOICE else 0
    )
    remaining_cents = refund_cents
    for payment in payments:
        amount_cents = min(remaining_cents, card_available[payment.id])
        if amount_cents <= 0:
            continue
        refund_card_payment(
            db,
            payment=payment,
            booking=booking,
            requested_by=acting_user or player,
            amount_cents=amount_cents,
            origin_key=f"{operation_key}:payment:{payment.id}",
            now=now,
            labels=labels,
        )
        remaining_cents -= amount_cents

    credit_cents = value_cents - refund_cents
    # With a refund, credit the player spent goes back onto that credit where a
    # whole use fits (database architecture, Section 3.4); the rest is new credit.
    restored_cents = 0
    if relief_choice == REFUND_CHOICE and credit_cents > 0:
        for usage in redeemed_usages_that_fit(
            db, booking.id, credit_cents, user_id=player.id, for_update=True
        ):
            restore_redeemed_game_credit_usage_record(
                db, usage, now=now, restore_reason=labels.restore_reason
            )
            restored_cents += usage.amount_cents
    new_credit_cents = credit_cents - restored_cents
    if new_credit_cents > 0:
        db.add(
            GameCredit(
                id=uuid.uuid4(),
                user_id=player.id,
                amount_cents=new_credit_cents,
                available_cents=new_credit_cents,
                currency=booking.currency,
                credit_status="active",
                credit_reason=labels.credit_reason,
                source_game_id=game.id,
                source_booking_id=booking.id,
                source_payment_id=None,
                issued_by_user_id=acting_user.id if acting_user is not None else None,
                idempotency_key=f"{operation_key}:credit",
                created_at=now,
                updated_at=now,
            )
        )
        db.flush()
    if credit_cents > 0:
        create_or_reopen_booking_refunded_notification(
            db,
            db_game=game,
            booking=booking,
            now=now,
            stripe_refund_processed=False,
            credit_component=(
                "mixed"
                if restored_cents and new_credit_cents
                else "restored"
                if restored_cents
                else "added"
            ),
            notice_context=labels.notice_context,
        )

    return CancellationReturn(refunded_cents=refund_cents, credited_cents=credit_cents)


def refund_card_payment(
    db: Session,
    *,
    payment: Payment,
    booking: Booking,
    requested_by: User,
    amount_cents: int,
    origin_key: str,
    now: datetime,
    labels: ReturnLabels,
) -> Refund:
    can_refund = bool(payment.provider_charge_id)
    refund_status = "approved" if can_refund else "failed"
    reason_code = (
        "refund_approved_for_fulfillment"
        if can_refund
        else "provider_charge_id_missing"
    )
    refund_id = uuid.uuid4()
    refund = Refund(
        id=refund_id,
        payment_id=payment.id,
        booking_id=booking.id,
        participant_id=None,
        origin_workflow=labels.origin_workflow,
        provider="stripe",
        provider_refund_id=None,
        origin_operation_key=origin_key,
        current_attempt_number=1,
        stripe_request_key=f"refund:{refund_id}:attempt:1",
        provider_attempt_started_at=None,
        automatic_mutation_blocked_reason=None,
        automatic_mutation_blocked_at=None,
        provider_charge_id=payment.provider_charge_id,
        provider_status=None,
        provider_status_observed_at=None,
        last_refund_event_at=now,
        amount_cents=amount_cents,
        currency=payment.currency,
        refund_reason=labels.refund_reason,
        refund_status=refund_status,
        requested_by_user_id=requested_by.id,
        approved_by_user_id=None,
        requested_at=now,
        approved_at=now if can_refund else None,
        refunded_at=None,
        created_at=now,
        updated_at=now,
    )
    db.add(refund)
    db.flush()
    refund_event = record_refund_event(
        db,
        refund=refund,
        event_type="local_status_changed",
        event_source="system",
        actor_user_id=requested_by.id,
        provider="stripe",
        provider_refund_id=None,
        provider_charge_id=payment.provider_charge_id,
        provider_status=None,
        new_refund_status=refund_status,
        reason_code=reason_code,
        summary=labels.refund_summary,
        metadata=None if can_refund else {"provider_call_started": False},
        occurred_at=now,
    )
    if not can_refund:
        stage_refund_money_issue(
            db,
            refund=refund,
            payment=payment,
            issue_type="refund_missing_provider_reference",
            reason_code=reason_code,
            summary=labels.refund_not_started_summary,
            refund_event=refund_event,
            now=now,
        )
        return refund

    enqueue_refund_fulfillment_job(
        db, refund=refund, registry=build_production_job_registry()
    )
    return refund
