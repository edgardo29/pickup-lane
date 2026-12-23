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
from dataclasses import dataclass

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    Payment,
)
from backend.services.game_credit_service import redeemed_usages_that_fit
from backend.services.refund_service import get_refund_payment_ledger

# Game credit a player gets back for places they cancel in a paid official game.
PLAYER_CANCELLATION_CREDIT_REASON = "player_cancelled_on_time"
# Game credit a player chose when leaving an official game whose details changed.
GAME_CHANGE_REMOVAL_CREDIT_REASON = "official_game_changed"
# Game credit for a confirmed player's own spot when staff make them host.
OFFICIAL_HOST_ASSIGNMENT_CREDIT_REASON = "official_host_assignment"


GUEST_IN_CHECKOUT_DETAIL = (
    "A guest is still in checkout for this booking. Try again once it finishes."
)


def booking_has_guest_in_checkout(db: Session, booking: Booking) -> bool:
    """Whether a confirmed booking is still paying for a guest it is adding.

    Until that checkout ends, the booking's money is not settled, so staff
    removal and change-request processing wait for it (Official Game Manage,
    Sections 3.5 and 3.6).
    """
    if booking.booking_status == "pending_payment":
        return False
    return (
        db.scalar(
            select(GameParticipant.id)
            .where(
                GameParticipant.booking_id == booking.id,
                GameParticipant.participant_type == "guest",
                GameParticipant.participant_status == "pending_payment",
            )
            .limit(1)
        )
        is not None
    )


def admin_player_removal_operation_key(booking_id: uuid.UUID) -> str:
    return f"player_removal:booking:{booking_id}"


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

    A credit counts when it names the booking or one of the booking's payments:
    staff can issue credit from a payment alone, and staff credit issuing
    counts the same credits against a booking's value.
    """
    booking_payment_ids = select(Payment.id).where(Payment.booking_id == booking_id)
    return int(
        db.scalar(
            select(func.coalesce(func.sum(GameCredit.amount_cents), 0)).where(
                or_(
                    GameCredit.source_booking_id == booking_id,
                    GameCredit.source_payment_id.in_(booking_payment_ids),
                ),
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


@dataclass(frozen=True)
class RemainingBookingReturnPlan:
    """How a workflow can return the value a booking still has available."""

    usages_to_restore: list[GameCreditUsage]
    cash_by_payment: dict[uuid.UUID, int]
    credit_to_issue_cents: int

    @property
    def credit_cents(self) -> int:
        return (
            sum(usage.amount_cents for usage in self.usages_to_restore)
            + self.credit_to_issue_cents
        )


def plan_remaining_booking_return(
    db: Session, booking: Booking, *, for_update: bool = False
) -> RemainingBookingReturnPlan:
    """Restore whole credit uses first, then refund cash and credit any remainder."""
    owed_cents = booking_returnable_cents(db, booking)
    usages = redeemed_usages_that_fit(
        db,
        booking.id,
        owed_cents,
        user_id=booking.buyer_user_id,
        for_update=for_update,
    )
    remaining_cents = owed_cents - sum(usage.amount_cents for usage in usages)
    payments = succeeded_payments(db, booking)
    available = card_available_by_payment(db, payments)
    cash_by_payment: dict[uuid.UUID, int] = {}
    for payment in payments:
        amount_cents = min(remaining_cents, available[payment.id])
        if amount_cents > 0:
            cash_by_payment[payment.id] = amount_cents
            remaining_cents -= amount_cents
    return RemainingBookingReturnPlan(
        usages_to_restore=usages,
        cash_by_payment=cash_by_payment,
        credit_to_issue_cents=remaining_cents,
    )
