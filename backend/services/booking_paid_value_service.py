"""What a paid official booking paid and has not yet had back.

Game Details (player cancellations) and Official Game Manage (staff
cancellation and removal) return a booking's value from the same figures, so
no workflow pays back value another workflow already returned. The refund,
credit, and credit-usage ledgers are the record (database architecture,
Section 3.4): card money a payment still has available to refund, game credit
spent on the booking less credit restored, and less every unreversed game
credit already issued against the booking.
"""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Booking, GameCredit, GameCreditUsage, Payment
from backend.services.refund_service import get_refund_payment_ledger

# Game credit a player gets back for places they cancel in a paid official game.
PLAYER_CANCELLATION_CREDIT_REASON = "player_cancelled_on_time"


def succeeded_payments(
    db: Session, booking: Booking, *, for_update: bool = False
) -> list[Payment]:
    statement = (
        select(Payment)
        .where(
            Payment.booking_id == booking.id,
            Payment.payment_status == "succeeded",
        )
        .order_by(Payment.created_at.asc(), Payment.id.asc())
    )
    if for_update:
        statement = statement.with_for_update()
    return list(db.scalars(statement).all())


def card_available_by_payment(
    db: Session, payments: list[Payment]
) -> dict[uuid.UUID, int]:
    """Card money each payment still has available to refund."""
    return {
        payment.id: max(
            get_refund_payment_ledger(
                db,
                payment_id=payment.id,
                payment_amount_cents=payment.amount_cents,
            ).available_cents,
            0,
        )
        for payment in payments
    }


def credit_paid_cents(db: Session, booking_id: uuid.UUID) -> int:
    """Game credit spent on the booking, less credit already restored."""
    totals = dict(
        db.execute(
            select(GameCreditUsage.usage_status, func.sum(GameCreditUsage.amount_cents))
            .where(
                GameCreditUsage.booking_id == booking_id,
                GameCreditUsage.usage_status.in_(("redeemed", "restored")),
            )
            .group_by(GameCreditUsage.usage_status)
        ).all()
    )
    return int(totals.get("redeemed") or 0) - int(totals.get("restored") or 0)


def credit_given_back_cents(db: Session, booking_id: uuid.UUID) -> int:
    """Unreversed game credit already issued against the booking, for any reason.

    Staff credit issuing counts the same credits against a booking's value.
    """
    return int(
        db.scalar(
            select(func.coalesce(func.sum(GameCredit.amount_cents), 0)).where(
                GameCredit.source_booking_id == booking_id,
                GameCredit.credit_status != "reversed",
            )
        )
        or 0
    )


def booking_returnable_cents(db: Session, booking: Booking) -> int:
    """What the booking paid, by card and game credit, and has not had back."""
    card_available_cents = sum(
        card_available_by_payment(db, succeeded_payments(db, booking)).values()
    )
    return max(
        card_available_cents
        + credit_paid_cents(db, booking.id)
        - credit_given_back_cents(db, booking.id),
        0,
    )
