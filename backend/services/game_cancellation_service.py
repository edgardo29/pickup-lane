"""Game cancellation helper queries and readiness checks."""

import hashlib
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import (
    AdminAction,
    Booking,
    Game,
    GameChat,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    MoneyIssue,
    Notification,
    Payment,
    Refund,
    User,
    WaitlistEntry,
)
from backend.schemas.admin_official_game_schema import (
    AdminOfficialGameCancelExecute,
    AdminOfficialGameCancellationBookingImpactRead,
    AdminOfficialGameCancellationBookingResultRead,
    AdminOfficialGameCancellationPreviewRead,
    AdminOfficialGameCancellationRefundRead,
    AdminOfficialGameCancellationResultRead,
)
from backend.schemas.game_schema import (
    GameCancelCreate,
)
from backend.services.admin_action_service import record_admin_action
from backend.services.admin_money_issue_service import (
    resolve_reexecuted_origin_credit_issues,
    stage_credit_money_issue,
    stage_refund_money_issue,
)
from backend.services.admin_review_service import (
    close_open_content_moderation_case_for_game_lifecycle,
)
from backend.services.auth_service import user_is_active_admin
from backend.services.booking_paid_value_service import (
    RemainingBookingReturnPlan,
    booking_returnable_cents,
    credit_given_back_cents,
    credit_paid_cents,
    plan_remaining_booking_return,
)
from backend.services.game_credit_service import (
    GameCreditLedgerError,
    credit_usage_not_restored,
    release_reserved_game_credits,
    restore_redeemed_game_credit_usage_record,
    restore_redeemed_game_credits,
)
from backend.services.game_notification_service import (
    create_or_reopen_booking_refunded_notification,
    game_updated_aggregation_key,
)
from backend.services.game_rules import (
    ACTIVE_BOOKING_STATUSES,
    ACTIVE_JOIN_STATUSES,
    ACTIVE_WAITLIST_STATUSES,
    CANCELLABLE_GAME_STATUSES,
    CANCELLATION_AUTO_REFUND_PAYMENT_STATUSES,
    CANCELLATION_REFUND_FOLLOWUP_BOOKING_PAYMENT_STATUSES,
    CANCELLATION_REFUND_FOLLOWUP_PAYMENT_STATUSES,
    CANCELLATION_UNCHARGED_PENDING_PAYMENT_STATUSES,
    MAX_CANCEL_REASON_LENGTH,
    build_game_conflict_detail,
    ensure_timezone,
    game_requires_app_player_payment,
    require_game_not_started,
)
from backend.services.notification_event_service import (
    build_game_notification_fields,
    resolve_aggregated_notification,
)
from backend.services.refund_attempt_policy import (
    authoritative_succeeded_amount_for_refunds,
)
from backend.services.refund_event_service import record_refund_event
from backend.services.refund_service import get_refund_payment_ledger
from backend.services.status_history_service import (
    add_booking_status_history_if_changed,
    add_game_status_history_if_changed,
    add_participant_status_history_if_changed,
)

ACTIVE_CANCELLATION_REFUND_STATUSES = {"pending", "approved", "processing"}


class OfficialCancellationCreditFailure(Exception):
    def __init__(
        self,
        *,
        booking_id: uuid.UUID,
        detail: str,
        operation: str,
    ) -> None:
        super().__init__(detail)
        self.booking_id = booking_id
        self.detail = detail
        self.operation = operation


def normalize_cancel_reason(cancel_reason: str | None) -> str | None:
    if cancel_reason is None:
        return None

    normalized_reason = " ".join(cancel_reason.strip().split())
    if not normalized_reason:
        return None

    if len(normalized_reason) > MAX_CANCEL_REASON_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"cancel_reason must be {MAX_CANCEL_REASON_LENGTH} characters or fewer.",
        )

    return normalized_reason


def require_cancel_permission(
    db_game: Game, current_user: User, *, host_only: bool = False
) -> str:
    # A suspended host may still cancel a game they already host.
    if current_user.account_status not in {"active", "suspended"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account cannot cancel games right now.",
        )

    # Game Details cancels only for the community host; staff cancel from the
    # admin workflows, which confirm their identity (Game Details, Section 4.3).
    if host_only:
        if db_game.game_type == "community" and db_game.host_user_id == current_user.id:
            return "host_cancelled"

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the community game host can cancel this game.",
        )

    if db_game.game_type == "community":
        if user_is_active_admin(current_user):
            return "admin_cancelled"

        if db_game.host_user_id == current_user.id:
            return "host_cancelled"

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the community game host or an admin can cancel this game.",
        )

    if db_game.game_type == "official":
        if user_is_active_admin(current_user):
            return "admin_cancelled"

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only an admin can cancel official games.",
        )

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="This game type cannot be cancelled.",
    )


def list_cancellable_game_participants(
    db: Session,
    db_game: Game,
) -> list[GameParticipant]:
    return list(
        db.scalars(
            select(GameParticipant).where(
                GameParticipant.game_id == db_game.id,
                GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
            )
        ).all()
    )


def get_game_cancellation_participant_notification_user_id(
    db_game: Game,
    participant: GameParticipant,
) -> uuid.UUID | None:
    should_notify = (
        participant.user_id is not None
        and participant.user_id != db_game.host_user_id
        and participant.participant_type in {"registered_user", "admin_added"}
        # A player whose payment is still processing or waiting for card
        # confirmation is affected too.
        and participant.participant_status
        in {"confirmed", "waitlisted", "pending_payment"}
    )
    return participant.user_id if should_notify else None


def add_game_cancellation_host_recipient(
    db_game: Game,
    notified_user_ids: list[uuid.UUID],
) -> list[uuid.UUID]:
    if db_game.host_user_id is None:
        return notified_user_ids

    return [*notified_user_ids, db_game.host_user_id]


def list_cancellable_waitlist_entries(
    db: Session,
    db_game: Game,
) -> list[WaitlistEntry]:
    return list(
        db.scalars(
            select(WaitlistEntry).where(
                WaitlistEntry.game_id == db_game.id,
                WaitlistEntry.waitlist_status.in_(ACTIVE_WAITLIST_STATUSES),
            )
        ).all()
    )


def list_cancellable_bookings(db: Session, db_game: Game) -> list[Booking]:
    return list(
        db.scalars(
            select(Booking)
            .where(
                Booking.game_id == db_game.id,
                Booking.booking_status.in_(ACTIVE_BOOKING_STATUSES),
            )
            .order_by(Booking.created_at.asc(), Booking.id.asc())
        ).all()
    )


def list_booking_payments(db: Session, booking: Booking) -> list[Payment]:
    return list(
        db.scalars(
            select(Payment).where(
                Payment.booking_id == booking.id,
                Payment.payment_type == "booking",
            )
        ).all()
    )


def list_booking_refunds(db: Session, booking: Booking) -> list[Refund]:
    return list(
        db.scalars(
            select(Refund)
            .where(Refund.booking_id == booking.id)
            .order_by(Refund.created_at.asc(), Refund.id.asc())
        ).all()
    )


def list_booking_credit_usages(
    db: Session,
    booking: Booking,
) -> list[GameCreditUsage]:
    return list(
        db.scalars(
            select(GameCreditUsage)
            .where(GameCreditUsage.booking_id == booking.id)
            .order_by(GameCreditUsage.created_at.asc(), GameCreditUsage.id.asc())
        ).all()
    )


def list_booking_participants(
    db: Session,
    booking: Booking,
) -> list[GameParticipant]:
    return list(
        db.scalars(
            select(GameParticipant).where(GameParticipant.booking_id == booking.id)
        ).all()
    )


def sum_credit_usage_cents(
    usages: list[GameCreditUsage],
    statuses: set[str],
) -> int:
    return sum(usage.amount_cents for usage in usages if usage.usage_status in statuses)


def normalize_preview_value(value: Any) -> Any:
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [normalize_preview_value(item) for item in value]
    if isinstance(value, dict):
        return {
            str(key): normalize_preview_value(item)
            for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))
        }
    return value


def build_official_cancellation_preview_token(payload: dict[str, Any]) -> str:
    serialized_payload = json.dumps(
        normalize_preview_value(payload),
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized_payload.encode("utf-8")).hexdigest()


def hash_sensitive_identifier(value: str | None) -> str | None:
    if not value:
        return None
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def map_stripe_refund_status(stripe_status: str) -> str:
    normalized_status = stripe_status.strip().lower()
    if normalized_status == "succeeded":
        return "succeeded"

    if normalized_status == "failed":
        return "failed"

    if normalized_status in {"canceled", "cancelled"}:
        return "cancelled"

    return "processing"


def refund_follow_up_reason_for(db: Session, booking: Booking) -> str | None:
    """Why staff must review a cancelled booking's money, if they must.

    A refund still waiting for Stripe needs no review; one that failed does
    (Official Game Manage, Section 3.9).
    """
    booking_refunds = list_booking_refunds(db, booking)
    failed_refunds = [
        refund
        for refund in booking_refunds
        if refund.refund_reason == "game_cancelled"
        and refund.refund_status in {"failed", "cancelled"}
    ]
    if any(not refund.provider_charge_id for refund in failed_refunds):
        return "missing_stripe_charge_id"
    if failed_refunds:
        return "stripe_refund_failed"
    if booking.payment_status == "disputed":
        return "payment_state_follow_up"
    if booking.payment_status not in {"paid", "partially_refunded"}:
        return None
    # A free booking is marked paid at checkout with nothing collected, so it
    # has nothing to return (Official Game Manage, Section 3.9).
    paid_nothing = not any(
        payment.payment_status in CANCELLATION_REFUND_FOLLOWUP_PAYMENT_STATUSES
        for payment in list_booking_payments(db, booking)
    ) and not any(
        usage.usage_status in {"redeemed", "restored"}
        for usage in list_booking_credit_usages(db, booking)
    )
    if paid_nothing:
        return None

    return_is_recorded = credit_given_back_cents(db, booking.id) > 0 or any(
        refund.refund_status in ACTIVE_CANCELLATION_REFUND_STATUSES
        for refund in booking_refunds
    )
    if return_is_recorded and booking_returnable_cents(db, booking) == 0:
        return None
    return "payment_state_follow_up"


def all_booking_refundable_payments_refunded(
    payments: list[Payment],
    successful_refunds: list[tuple[Payment, Refund]],
) -> bool:
    refundable_payments = [
        payment
        for payment in payments
        if payment.payment_status in CANCELLATION_REFUND_FOLLOWUP_PAYMENT_STATUSES
    ]
    successful_payment_ids = {payment.id for payment, _refund in successful_refunds}
    return bool(refundable_payments) and all(
        payment.id in successful_payment_ids for payment in refundable_payments
    )


def build_cancellation_payment_summary() -> dict[str, object]:
    return {
        "cancelled_booking_count": 0,
        "paid_booking_count": 0,
        "processing_payment_booking_count": 0,
        "uncharged_pending_booking_count": 0,
        "refund_followup_required": False,
        "payment_refund_created": False,
        "refund_created_count": 0,
        "refund_approved_count": 0,
        "refund_failed_count": 0,
        "refund_processing_count": 0,
        "refund_missing_charge_count": 0,
        "credit_restored_count": 0,
        "credit_restored_cents": 0,
        "credit_released_count": 0,
        "credit_released_cents": 0,
    }


def build_cancellation_refund_summary() -> dict[str, object]:
    return {
        "refund_created_count": 0,
        "refund_approved_count": 0,
        "refund_failed_count": 0,
        "refund_processing_count": 0,
        "refund_missing_charge_count": 0,
        "successful_refunds": [],
    }


def plan_official_cancellation_return(
    db: Session, booking: Booking, *, for_update: bool = False
) -> RemainingBookingReturnPlan | None:
    """Return only what a booking paid and has not had back.

    A player who cancelled some places in Game Details may already have game
    credit back for them (Game Details, Section 4.3). For that booking, credit
    uses that fit are restored first, card money is refunded up to what is
    left, and any remainder comes back as new game credit, so nothing is paid
    twice. Other bookings keep the full refund and restore; None marks them.
    """
    if credit_given_back_cents(db, booking.id) <= 0:
        return None
    return plan_remaining_booking_return(db, booking, for_update=for_update)


def prepare_official_cancellation_credit_outcomes(
    db: Session,
    *,
    bookings: list[Booking],
    now: datetime,
    return_plans: dict[uuid.UUID, RemainingBookingReturnPlan] | None = None,
) -> dict[uuid.UUID, dict[str, list[GameCreditUsage]]]:
    credit_outcomes: dict[uuid.UUID, dict[str, list[GameCreditUsage]]] = {}
    return_plans = return_plans or {}

    for booking in bookings:
        payments = list_booking_payments(db, booking)
        payment_statuses = {payment.payment_status for payment in payments}
        has_paid_payment = bool(
            payment_statuses & CANCELLATION_REFUND_FOLLOWUP_PAYMENT_STATUSES
        ) or (
            booking.payment_status
            in CANCELLATION_REFUND_FOLLOWUP_BOOKING_PAYMENT_STATUSES
        )
        restored_usages: list[GameCreditUsage] = []
        released_usages: list[GameCreditUsage] = []

        try:
            if has_paid_payment and booking.id in return_plans:
                restored_usages = [
                    restore_redeemed_game_credit_usage_record(
                        db, usage, now=now, restore_reason="game_cancelled"
                    )
                    for usage in return_plans[booking.id].usages_to_restore
                ]
            elif has_paid_payment:
                # The ledger also hands back uses an earlier leave or guest
                # removal already restored; only this cancellation's count.
                restored_usages = [
                    usage
                    for usage in restore_redeemed_game_credits(
                        db,
                        booking.id,
                        now=now,
                        restore_reason="game_cancelled",
                        user_id=booking.buyer_user_id,
                    )
                    if usage.reason_code == "game_cancelled"
                ]
        except GameCreditLedgerError as exc:
            raise OfficialCancellationCreditFailure(
                booking_id=booking.id,
                detail=str(exc),
                operation="restore",
            ) from exc

        # Credit still held for a checkout, the booking's own or a guest's it
        # is adding, goes back to the player now (Section 3.9). A payment
        # Stripe later reports as succeeded is refunded then.
        if any(
            usage.usage_status == "reserved"
            for usage in list_booking_credit_usages(db, booking)
        ):
            try:
                released_usages = [
                    usage
                    for usage in release_reserved_game_credits(
                        db,
                        booking.id,
                        now=now,
                        reason_code="game_cancelled",
                        user_id=booking.buyer_user_id,
                    )
                    if usage.reason_code == "game_cancelled"
                ]
            except GameCreditLedgerError as exc:
                raise OfficialCancellationCreditFailure(
                    booking_id=booking.id,
                    detail=str(exc),
                    operation="release",
                ) from exc

        credit_outcomes[booking.id] = {
            "restored": restored_usages,
            "released": released_usages,
        }

    # Surface local ledger constraint errors before any external refund call.
    db.flush()
    return credit_outcomes


def get_game_for_cancellation_or_404(db: Session, game_id: uuid.UUID) -> Game:
    db_game = db.get(Game, game_id)

    if db_game is None or db_game.deleted_at is not None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found.",
        )

    return db_game


def validate_game_cancellation_request(
    db_game: Game,
    current_user: User,
    *,
    now: datetime,
    host_only: bool = False,
) -> str:
    cancellation_type = require_cancel_permission(
        db_game, current_user, host_only=host_only
    )

    if db_game.game_status == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This game is already cancelled.",
        )

    if db_game.game_status not in CANCELLABLE_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only active games can be cancelled.",
        )

    require_game_not_started(
        db_game, now, "Games cannot be cancelled after start time."
    )
    return cancellation_type


def require_official_game_cancellable(db_game: Game, now: datetime) -> None:
    """Official cancellation answers 409 when the game's state blocks it.

    Runs before the shared check, which community host cancellation also uses
    with its older status codes (Official Game Manage, Section 3.9).
    """
    if db_game.game_status == "cancelled":
        detail = "This game is already cancelled."
    elif db_game.game_status not in CANCELLABLE_GAME_STATUSES:
        detail = "Only active games can be cancelled."
    elif now >= ensure_timezone(db_game.starts_at):
        detail = "Games cannot be cancelled after start time."
    else:
        return
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)


def require_official_game_for_admin_cancellation(db_game: Game) -> None:
    if db_game.game_type != "official":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only official games use the admin cancellation workflow.",
        )


def build_official_cancellation_booking_impact(
    db: Session,
    booking: Booking,
) -> AdminOfficialGameCancellationBookingImpactRead:
    payments = list_booking_payments(db, booking)
    refunds = list_booking_refunds(db, booking)
    credit_usages = list_booking_credit_usages(db, booking)
    participants = list_booking_participants(db, booking)

    payment_statuses = sorted({payment.payment_status for payment in payments})
    refund_statuses = sorted({refund.refund_status for refund in refunds})
    succeeded_payments = [
        payment for payment in payments if payment.payment_status == "succeeded"
    ]
    missing_charge_payments = [
        payment for payment in succeeded_payments if not payment.provider_charge_id
    ]
    payment_ledgers = {
        payment.id: get_refund_payment_ledger(
            db,
            payment_id=payment.id,
            payment_amount_cents=payment.amount_cents,
        )
        for payment in succeeded_payments
    }
    refundable_payments = [
        payment
        for payment in succeeded_payments
        if payment.provider_charge_id
        and payment_ledgers[payment.id].available_cents > 0
    ]
    cash_refundable_cents = sum(
        payment_ledgers[payment.id].available_cents for payment in refundable_payments
    )
    # A use an earlier leave or guest removal already restored is not restored
    # again, so only the credit still spent counts.
    credit_restorable_cents = credit_paid_cents(db, booking.id)
    credit_releasable_cents = sum_credit_usage_cents(credit_usages, {"reserved"})
    return_plan = plan_official_cancellation_return(db, booking)
    if return_plan is not None:
        cash_refundable_cents = sum(
            return_plan.cash_by_payment.get(payment.id, 0)
            for payment in refundable_payments
        )
        # Credit coming back, restored or newly issued.
        credit_restorable_cents = return_plan.credit_cents

    # A payment Stripe is still processing needs no review: if it succeeds,
    # it is refunded automatically (Section 3.9).
    follow_up_reason = "missing_stripe_charge_id" if missing_charge_payments else None

    follow_up_required = follow_up_reason is not None
    if follow_up_required:
        result_category = "follow_up_required"
    elif cash_refundable_cents > 0 and credit_restorable_cents > 0:
        result_category = "stripe_refund_and_credit_restore"
    elif cash_refundable_cents > 0:
        result_category = "stripe_refund"
    elif credit_restorable_cents > 0:
        result_category = "credit_restore"
    elif "processing" in payment_statuses:
        result_category = "payment_processing"
    elif credit_releasable_cents > 0:
        result_category = "pending_hold_release"
    else:
        result_category = "cancel_only"

    return AdminOfficialGameCancellationBookingImpactRead(
        booking_id=booking.id,
        buyer_user_id=booking.buyer_user_id,
        booking_status=booking.booking_status,
        booking_payment_status=booking.payment_status,
        participant_count=len(participants),
        payment_statuses=payment_statuses,
        refund_statuses=refund_statuses,
        result_category=result_category,
        cash_refundable_cents=cash_refundable_cents,
        credit_restorable_cents=credit_restorable_cents,
        credit_releasable_cents=credit_releasable_cents,
        follow_up_required=follow_up_required,
        follow_up_reason=follow_up_reason,
    )


def build_official_cancellation_preview_payload(
    db: Session,
    db_game: Game,
    booking_impacts: list[AdminOfficialGameCancellationBookingImpactRead],
) -> dict[str, Any]:
    active_participants = list_cancellable_game_participants(db, db_game)
    active_waitlist_entries = list_cancellable_waitlist_entries(db, db_game)
    bookings = list_cancellable_bookings(db, db_game)
    payment_snapshots = []
    refund_snapshots = []
    credit_usage_snapshots = []

    for booking in bookings:
        for payment in list_booking_payments(db, booking):
            payment_snapshots.append(
                {
                    "id": payment.id,
                    "booking_id": payment.booking_id,
                    "payment_status": payment.payment_status,
                    "amount_cents": payment.amount_cents,
                    "provider_charge_id_present": bool(payment.provider_charge_id),
                    "provider_charge_id_hash": hash_sensitive_identifier(
                        payment.provider_charge_id
                    ),
                    "updated_at": payment.updated_at,
                }
            )
        for refund in list_booking_refunds(db, booking):
            refund_snapshots.append(
                {
                    "id": refund.id,
                    "booking_id": refund.booking_id,
                    "payment_id": refund.payment_id,
                    "refund_status": refund.refund_status,
                    "amount_cents": refund.amount_cents,
                    "updated_at": refund.updated_at,
                }
            )
        for usage in list_booking_credit_usages(db, booking):
            credit_usage_snapshots.append(
                {
                    "id": usage.id,
                    "booking_id": usage.booking_id,
                    "game_credit_id": usage.game_credit_id,
                    "usage_type": usage.usage_type,
                    "usage_status": usage.usage_status,
                    "amount_cents": usage.amount_cents,
                    "updated_at": usage.updated_at,
                }
            )

    return {
        "game": {
            "id": db_game.id,
            "game_status": db_game.game_status,
            "starts_at": db_game.starts_at,
            "updated_at": db_game.updated_at,
        },
        "participants": [
            {
                "id": participant.id,
                "booking_id": participant.booking_id,
                "status": participant.participant_status,
                "type": participant.participant_type,
                "updated_at": participant.updated_at,
            }
            for participant in sorted(
                active_participants, key=lambda item: str(item.id)
            )
        ],
        "waitlist_entries": [
            {
                "id": entry.id,
                "status": entry.waitlist_status,
                "party_size": entry.party_size,
                "updated_at": entry.updated_at,
            }
            for entry in sorted(active_waitlist_entries, key=lambda item: str(item.id))
        ],
        "bookings": [
            {
                "id": booking.id,
                "booking_status": booking.booking_status,
                "payment_status": booking.payment_status,
                "total_cents": booking.total_cents,
                "updated_at": booking.updated_at,
            }
            for booking in bookings
        ],
        "payments": sorted(payment_snapshots, key=lambda item: str(item["id"])),
        "refunds": sorted(refund_snapshots, key=lambda item: str(item["id"])),
        "credit_usages": sorted(
            credit_usage_snapshots,
            key=lambda item: str(item["id"]),
        ),
        "booking_impacts": [
            impact.model_dump(mode="json") for impact in booking_impacts
        ],
    }


def build_official_game_cancellation_preview(
    db: Session,
    *,
    game_id: uuid.UUID,
    admin_user: User,
) -> AdminOfficialGameCancellationPreviewRead:
    db_game = get_game_for_cancellation_or_404(db, game_id)
    require_official_game_for_admin_cancellation(db_game)
    now = datetime.now(UTC)
    require_official_game_cancellable(db_game, now)
    validate_game_cancellation_request(
        db_game,
        admin_user,
        now=now,
    )

    bookings = list_cancellable_bookings(db, db_game)
    booking_impacts = [
        build_official_cancellation_booking_impact(db, booking) for booking in bookings
    ]
    preview_payload = build_official_cancellation_preview_payload(
        db,
        db_game,
        booking_impacts,
    )
    preview_token = build_official_cancellation_preview_token(preview_payload)

    return AdminOfficialGameCancellationPreviewRead(
        game_id=db_game.id,
        game_status=db_game.game_status,
        preview_token=preview_token,
        booking_count=len(bookings),
        participant_count=len(list_cancellable_game_participants(db, db_game)),
        waitlist_entry_count=len(list_cancellable_waitlist_entries(db, db_game)),
        cash_refundable_cents=sum(
            impact.cash_refundable_cents for impact in booking_impacts
        ),
        credit_restorable_cents=sum(
            impact.credit_restorable_cents for impact in booking_impacts
        ),
        credit_releasable_cents=sum(
            impact.credit_releasable_cents for impact in booking_impacts
        ),
        refund_follow_up_required=any(
            impact.follow_up_required for impact in booking_impacts
        ),
        booking_impacts=booking_impacts,
    )


def cancel_game_bookings(
    db: Session,
    db_game: Game,
    current_user: User,
    now: datetime,
    cancellation_type: str,
) -> dict[str, object]:
    bookings = list_cancellable_bookings(db, db_game)
    app_payment_required = game_requires_app_player_payment(db_game)
    payment_summary = build_cancellation_payment_summary()
    # Planned before any credit is restored, from what each booking still has.
    return_plans: dict[uuid.UUID, RemainingBookingReturnPlan] = {}
    if app_payment_required:
        for booking in bookings:
            return_plan = plan_official_cancellation_return(
                db, booking, for_update=True
            )
            if return_plan is not None:
                return_plans[booking.id] = return_plan
    credit_outcomes = (
        prepare_official_cancellation_credit_outcomes(
            db,
            bookings=bookings,
            now=now,
            return_plans=return_plans,
        )
        if app_payment_required
        else {}
    )

    for booking in bookings:
        payments = list_booking_payments(db, booking)

        if app_payment_required:
            payment_statuses = {payment.payment_status for payment in payments}
            has_paid_payment = bool(
                payment_statuses & CANCELLATION_REFUND_FOLLOWUP_PAYMENT_STATUSES
            ) or (
                booking.payment_status
                in CANCELLATION_REFUND_FOLLOWUP_BOOKING_PAYMENT_STATUSES
            )
            has_processing_payment = "processing" in payment_statuses

            if has_paid_payment:
                is_disputed = booking.payment_status == "disputed"
                payment_summary["paid_booking_count"] = (
                    int(payment_summary["paid_booking_count"]) + 1
                )
                return_plan = return_plans.get(booking.id)
                restored_credit_usages = credit_outcomes[booking.id]["restored"]
                restored_credit_cents = sum(
                    usage.amount_cents for usage in restored_credit_usages
                )
                issued_credit_cents = issue_official_cancellation_credit(
                    db, db_game, booking, return_plan, now
                )
                restored_credit_cents += issued_credit_cents
                credit_restored = restored_credit_cents > 0
                credit_component = (
                    "mixed"
                    if issued_credit_cents and restored_credit_usages
                    else "added"
                    if issued_credit_cents
                    else "restored"
                    if credit_restored
                    else "none"
                )
                payment_summary["credit_restored_count"] = int(
                    payment_summary["credit_restored_count"]
                ) + len(restored_credit_usages)
                payment_summary["credit_restored_cents"] = (
                    int(payment_summary["credit_restored_cents"])
                    + restored_credit_cents
                )
                count_released_credit(
                    payment_summary, credit_outcomes[booking.id]["released"]
                )
                refund_summary = create_official_cancellation_refunds(
                    db,
                    db_game,
                    booking,
                    payments,
                    current_user,
                    now,
                    planned_cash_by_payment=(
                        return_plan.cash_by_payment if return_plan else None
                    ),
                )
                successful_refunds = refund_summary.pop("successful_refunds", [])
                for key, value in refund_summary.items():
                    payment_summary[key] = int(payment_summary[key]) + value
                if refund_summary["refund_created_count"] > 0:
                    payment_summary["payment_refund_created"] = True
                if (
                    refund_summary["refund_failed_count"] == 0
                    and refund_summary["refund_processing_count"] == 0
                    and refund_summary["refund_missing_charge_count"] == 0
                    and all_booking_refundable_payments_refunded(
                        payments,
                        successful_refunds,
                    )
                ):
                    record_cancellation_financial_summary(
                        db,
                        booking=booking,
                        payment_status="refunded",
                        current_user=current_user,
                    )
                elif restored_credit_cents > 0:
                    record_cancellation_financial_summary(
                        db,
                        booking=booking,
                        payment_status="credit_restored",
                        current_user=current_user,
                    )
                if is_disputed or refund_follow_up_reason_for(db, booking) is not None:
                    payment_summary["refund_followup_required"] = True
                if successful_refunds:
                    # Notifications store related_refund_id, so persist refund rows
                    # before the notification helper can create/update its row.
                    db.flush()
                for payment, refund in successful_refunds:
                    create_or_reopen_booking_refunded_notification(
                        db,
                        db_game=db_game,
                        booking=booking,
                        payment=payment,
                        refund=refund,
                        now=now,
                        stripe_refund_processed=True,
                        credit_component=credit_component,
                        notice_context="game_cancellation",
                    )
                if credit_restored and not successful_refunds:
                    create_or_reopen_booking_refunded_notification(
                        db,
                        db_game=db_game,
                        booking=booking,
                        payment=None,
                        refund=None,
                        now=now,
                        stripe_refund_processed=False,
                        credit_component=credit_component,
                        notice_context="game_cancellation",
                    )
            elif has_processing_payment:
                payment_summary["processing_payment_booking_count"] = (
                    int(payment_summary["processing_payment_booking_count"]) + 1
                )
                notify_released_credit(
                    db,
                    db_game,
                    booking,
                    payment_summary,
                    credit_outcomes[booking.id]["released"],
                    now,
                )
            elif booking.booking_status == "pending_payment":
                for payment in payments:
                    if (
                        payment.payment_status
                        in CANCELLATION_UNCHARGED_PENDING_PAYMENT_STATUSES
                    ):
                        payment.payment_status = "failed"
                        payment.failure_code = "game_cancelled"
                        payment.failure_message = (
                            "Game was cancelled before payment completed."
                        )
                        payment.updated_at = now
                        db.add(payment)

                notify_released_credit(
                    db,
                    db_game,
                    booking,
                    payment_summary,
                    credit_outcomes[booking.id]["released"],
                    now,
                )

                booking.payment_status = "failed"
                payment_summary["uncharged_pending_booking_count"] = (
                    int(payment_summary["uncharged_pending_booking_count"]) + 1
                )

        mark_booking_cancelled_for_game_cancellation(
            db,
            booking,
            current_user,
            now,
            cancellation_type,
        )
        payment_summary["cancelled_booking_count"] = (
            int(payment_summary["cancelled_booking_count"]) + 1
        )

    return payment_summary


def count_released_credit(
    payment_summary: dict[str, object], released_usages: list[GameCreditUsage]
) -> None:
    payment_summary["credit_released_count"] = int(
        payment_summary["credit_released_count"]
    ) + len(released_usages)
    payment_summary["credit_released_cents"] = int(
        payment_summary["credit_released_cents"]
    ) + sum(usage.amount_cents for usage in released_usages)


def notify_released_credit(
    db: Session,
    db_game: Game,
    booking: Booking,
    payment_summary: dict[str, object],
    released_usages: list[GameCreditUsage],
    now: datetime,
) -> None:
    """Count the held credit a booking got back, and tell the player."""
    count_released_credit(payment_summary, released_usages)
    if released_usages:
        create_or_reopen_booking_refunded_notification(
            db,
            db_game=db_game,
            booking=booking,
            payment=None,
            refund=None,
            now=now,
            stripe_refund_processed=False,
            credit_component="released",
            notice_context="game_cancellation",
        )


def issue_official_cancellation_credit(
    db: Session,
    db_game: Game,
    booking: Booking,
    return_plan: RemainingBookingReturnPlan | None,
    now: datetime,
) -> int:
    """Issue the game credit a return plan owes beyond what restoring covers."""
    if return_plan is None or return_plan.credit_to_issue_cents <= 0:
        return 0
    idempotency_key = (
        f"official_game_cancellation:game:{db_game.id}:booking:{booking.id}:credit"
    )
    if db.scalars(
        select(GameCredit.id).where(GameCredit.idempotency_key == idempotency_key)
    ).first():
        return return_plan.credit_to_issue_cents
    db.add(
        GameCredit(
            id=uuid.uuid4(),
            user_id=booking.buyer_user_id,
            amount_cents=return_plan.credit_to_issue_cents,
            available_cents=return_plan.credit_to_issue_cents,
            currency=booking.currency,
            credit_status="active",
            credit_reason="official_game_cancelled",
            source_game_id=db_game.id,
            source_booking_id=booking.id,
            source_payment_id=None,
            issued_by_user_id=None,
            idempotency_key=idempotency_key,
            created_at=now,
            updated_at=now,
        )
    )
    db.flush()
    return return_plan.credit_to_issue_cents


def create_official_cancellation_refunds(
    db: Session,
    db_game: Game,
    booking: Booking,
    payments: list[Payment],
    current_user: User,
    now: datetime,
    planned_cash_by_payment: dict[uuid.UUID, int] | None = None,
) -> dict[str, object]:
    summary = build_cancellation_refund_summary()

    for payment in payments:
        if payment.payment_status not in CANCELLATION_AUTO_REFUND_PAYMENT_STATUSES:
            continue

        payment = db.scalars(
            select(Payment).where(Payment.id == payment.id).with_for_update()
        ).one()
        origin_key = (
            f"official_game_cancellation:game:{db_game.id}:payment:{payment.id}"
        )
        existing_refund = db.scalars(
            select(Refund)
            .where(
                Refund.origin_operation_key == origin_key,
            )
            .limit(1)
        ).first()
        if existing_refund is not None:
            if authoritative_succeeded_amount_for_refunds(db, (existing_refund,)) > 0:
                summary["successful_refunds"].append((payment, existing_refund))
            elif existing_refund.refund_status == "approved":
                summary["refund_approved_count"] += 1
            elif existing_refund.refund_status == "processing":
                summary["refund_processing_count"] += 1
            elif existing_refund.refund_status in {"failed", "cancelled"}:
                summary["refund_failed_count"] += 1
                if not existing_refund.provider_charge_id:
                    summary["refund_missing_charge_count"] += 1
            continue

        available_cents = get_refund_payment_ledger(
            db,
            payment_id=payment.id,
            payment_amount_cents=payment.amount_cents,
        ).available_cents
        if planned_cash_by_payment is not None:
            available_cents = min(
                available_cents, planned_cash_by_payment.get(payment.id, 0)
            )
        if available_cents <= 0:
            continue

        if not payment.provider_charge_id:
            create_cancellation_refund_record(
                db,
                payment,
                booking,
                current_user,
                now,
                origin_key=origin_key,
                provider_refund_id=None,
                refund_status="failed",
                reason_code="provider_charge_id_missing",
                amount_cents=available_cents,
            )
            summary["refund_failed_count"] += 1
            summary["refund_missing_charge_count"] += 1
            continue

        refund = create_cancellation_refund_record(
            db,
            payment,
            booking,
            current_user,
            now,
            origin_key=origin_key,
            provider_refund_id=None,
            refund_status="approved",
            reason_code="refund_approved_for_fulfillment",
            amount_cents=available_cents,
        )
        summary["refund_created_count"] += 1
        summary["refund_approved_count"] += 1
        from backend.services.payment_job_service import build_production_job_registry
        from backend.services.refund_fulfillment_service import (
            enqueue_refund_fulfillment_job,
        )

        enqueue_refund_fulfillment_job(
            db, refund=refund, registry=build_production_job_registry()
        )

    return summary


def create_cancellation_refund_record(
    db: Session,
    payment: Payment,
    booking: Booking,
    current_user: User,
    now: datetime,
    *,
    provider_refund_id: str | None,
    refund_status: str,
    reason_code: str,
    origin_key: str,
    amount_cents: int,
) -> Refund:
    provider_status = (
        "unknown"
        if provider_refund_id is None and reason_code == "stripe_refund_timeout_unknown"
        else refund_status
        if provider_refund_id is not None
        else None
    )
    refund_id = uuid.uuid4()
    attempt_key = f"refund:{refund_id}:attempt:1"
    refund = Refund(
        id=refund_id,
        payment_id=payment.id,
        booking_id=booking.id,
        participant_id=None,
        origin_workflow="official_game_cancellation",
        provider="stripe",
        provider_refund_id=provider_refund_id,
        origin_operation_key=origin_key,
        current_attempt_number=1,
        stripe_request_key=attempt_key,
        provider_attempt_started_at=None,
        automatic_mutation_blocked_reason=None,
        automatic_mutation_blocked_at=None,
        provider_charge_id=payment.provider_charge_id,
        provider_status=provider_status,
        provider_status_observed_at=now if provider_status is not None else None,
        last_refund_event_at=None,
        amount_cents=amount_cents,
        currency=payment.currency,
        refund_reason="game_cancelled",
        refund_status=refund_status,
        requested_by_user_id=current_user.id,
        approved_by_user_id=current_user.id,
        requested_at=now,
        approved_at=(
            now if refund_status in {"approved", "processing", "succeeded"} else None
        ),
        refunded_at=now if refund_status == "succeeded" else None,
        created_at=now,
        updated_at=now,
    )
    db.add(refund)
    db.flush()
    refund_event = record_refund_event(
        db,
        refund=refund,
        event_type=(
            "provider_result_recorded"
            if provider_refund_id is not None
            else "local_status_changed"
        ),
        event_source="system",
        actor_user_id=current_user.id,
        provider="stripe",
        provider_refund_id=provider_refund_id,
        provider_charge_id=payment.provider_charge_id,
        provider_status=provider_status,
        new_refund_status=refund_status,
        reason_code=reason_code,
        summary="Official-game cancellation refund result recorded.",
        metadata=(
            {"provider_call_started": False}
            if provider_refund_id is None and refund_status in {"failed", "cancelled"}
            else None
        ),
        occurred_at=now,
    )
    if refund_status in {"failed", "cancelled"}:
        stage_refund_money_issue(
            db,
            refund=refund,
            payment=payment,
            issue_type=(
                "refund_missing_provider_reference"
                if reason_code == "provider_charge_id_missing"
                else (
                    "refund_cancelled"
                    if refund_status == "cancelled"
                    else "refund_failed"
                )
            ),
            reason_code=reason_code,
            summary="Official-game cancellation refund could not complete.",
            refund_event=refund_event,
            now=now,
        )
    return refund


def cancel_game_participants(
    db: Session,
    db_game: Game,
    now: datetime,
    cancellation_type: str,
    changed_by_user_id: uuid.UUID,
    change_source: str,
) -> list[uuid.UUID]:
    notified_user_ids: set[uuid.UUID] = set()
    participants = list_cancellable_game_participants(db, db_game)

    for participant in participants:
        old_participant_status = participant.participant_status
        old_attendance_status = participant.attendance_status
        notification_user_id = get_game_cancellation_participant_notification_user_id(
            db_game,
            participant,
        )
        if notification_user_id is not None:
            notified_user_ids.add(notification_user_id)

        participant.participant_status = "cancelled"
        participant.cancellation_type = cancellation_type
        participant.cancelled_at = now
        participant.attendance_status = "not_applicable"
        # A guest still in checkout no longer holds a place.
        participant.hold_expires_at = None
        participant.updated_at = now
        db.add(participant)
        add_participant_status_history_if_changed(
            db,
            participant,
            old_participant_status=old_participant_status,
            old_attendance_status=old_attendance_status,
            changed_by_user_id=changed_by_user_id,
            change_source=change_source,
            reason="Game cancelled.",
            changed_at=now,
        )

    return list(notified_user_ids)


def cancel_game_waitlist_entries(db: Session, db_game: Game, now: datetime) -> None:
    waitlist_entries = list_cancellable_waitlist_entries(db, db_game)

    for waitlist_entry in waitlist_entries:
        waitlist_entry.waitlist_status = "cancelled"
        waitlist_entry.cancelled_at = now
        waitlist_entry.updated_at = now
        db.add(waitlist_entry)


def record_cancellation_financial_summary(
    db: Session,
    *,
    booking: Booking,
    payment_status: str,
    current_user: User,
) -> None:
    old_payment_status = booking.payment_status
    if old_payment_status == payment_status:
        return
    old_booking_status = booking.booking_status
    old_reservation_status = booking.reservation_status
    booking.payment_status = payment_status
    db.add(booking)
    add_booking_status_history_if_changed(
        db,
        booking,
        old_booking_status=old_booking_status,
        old_payment_status=old_payment_status,
        old_reservation_status=old_reservation_status,
        changed_by_user_id=current_user.id,
        change_source="admin" if user_is_active_admin(current_user) else "user",
        reason=(
            "credit_return_committed"
            if payment_status == "credit_restored"
            else "refund_summary_recalculated"
        ),
    )


def mark_booking_cancelled_for_game_cancellation(
    db: Session,
    booking: Booking,
    current_user: User,
    now: datetime,
    cancellation_type: str,
) -> None:
    old_booking_status = booking.booking_status
    old_payment_status = booking.payment_status
    old_reservation_status = booking.reservation_status
    booking.booking_status = "cancelled"
    booking.reservation_status = (
        "not_required" if booking.reservation_status == "not_required" else "released"
    )
    booking.expires_at = None
    booking.cancelled_at = now
    booking.cancelled_by_user_id = current_user.id
    booking.cancel_reason = cancellation_type
    booking.updated_at = now
    db.add(booking)
    add_booking_status_history_if_changed(
        db,
        booking,
        old_booking_status=old_booking_status,
        old_payment_status=old_payment_status,
        old_reservation_status=old_reservation_status,
        changed_by_user_id=current_user.id,
        change_source="admin" if user_is_active_admin(current_user) else "user",
        reason="game_cancelled",
    )


def close_game_chats(db: Session, db_game: Game, now: datetime) -> None:
    game_chats = db.scalars(
        select(GameChat).where(
            GameChat.game_id == db_game.id,
            GameChat.chat_status == "active",
        )
    ).all()

    for game_chat in game_chats:
        game_chat.chat_status = "closed"
        game_chat.closed_at = now
        game_chat.updated_at = now
        db.add(game_chat)


def resolve_unread_game_notification_rows(
    db: Session,
    *,
    db_game: Game,
    recipient_user_id: uuid.UUID,
    notification_type: str,
    read_at: datetime,
) -> None:
    notifications = db.scalars(
        select(Notification).where(
            Notification.user_id == recipient_user_id,
            Notification.related_game_id == db_game.id,
            Notification.notification_type == notification_type,
            Notification.is_read.is_(False),
        )
    ).all()

    for notification in notifications:
        notification.is_read = True
        if notification.read_at is None:
            notification.read_at = read_at
        notification.updated_at = read_at
        db.add(notification)


def create_game_cancelled_notifications(
    db: Session,
    db_game: Game,
    recipient_user_ids: list[uuid.UUID],
    now: datetime,
    actor_user_id: uuid.UUID | None = None,
) -> None:
    if not recipient_user_ids:
        return

    for recipient_user_id in sorted(set(recipient_user_ids), key=str):
        resolve_aggregated_notification(
            db,
            user_id=recipient_user_id,
            aggregation_key=game_updated_aggregation_key(db_game.id, recipient_user_id),
            read_at=now,
        )
        resolve_unread_game_notification_rows(
            db,
            db_game=db_game,
            recipient_user_id=recipient_user_id,
            notification_type="waitlist_promoted",
            read_at=now,
        )
        resolve_unread_game_notification_rows(
            db,
            db_game=db_game,
            recipient_user_id=recipient_user_id,
            notification_type="game_host_assigned",
            read_at=now,
        )
        resolve_unread_game_notification_rows(
            db,
            db_game=db_game,
            recipient_user_id=recipient_user_id,
            notification_type="game_player_added_by_admin",
            read_at=now,
        )
        db.add(
            Notification(
                id=uuid.uuid4(),
                user_id=recipient_user_id,
                notification_type="game_cancelled",
                notification_category="game_activity",
                notification_domain="game",
                **build_game_notification_fields(
                    db_game,
                    "game_cancelled",
                    event_at=now,
                    force_action_null=True,
                    body=(
                        "This community game was canceled. Payment disputes and "
                        "refunds remain between you and the original organizer. "
                        "Pickup Lane does not process or guarantee refunds."
                        if db_game.game_type == "community"
                        else None
                    ),
                ),
                actor_user_id=actor_user_id,
                related_game_id=db_game.id,
                is_read=False,
                read_at=None,
                created_at=now,
                updated_at=now,
            )
        )


def create_game_cancellation_history(
    db: Session,
    db_game: Game,
    current_user: User,
    old_game_status: str,
    cancel_reason: str | None,
    change_source: str,
    now: datetime,
) -> None:
    add_game_status_history_if_changed(
        db,
        db_game,
        old_game_status=old_game_status,
        new_game_status="cancelled",
        changed_by_user_id=current_user.id,
        change_source=change_source,
        reason=cancel_reason,
        changed_at=now,
    )


def create_game_cancellation_admin_action(
    db: Session,
    db_game: Game,
    current_user: User,
    cancellation_type: str,
    old_game_status: str,
    cancel_reason: str | None,
    notified_user_ids: list[uuid.UUID],
    payment_summary: dict[str, object],
    now: datetime,
    idempotency_key: str | None = None,
    action_type: str = "cancel_game",
) -> AdminAction | None:
    if cancellation_type != "admin_cancelled":
        return None

    cancellation_source = "admin" if cancellation_type == "admin_cancelled" else "host"
    return record_admin_action(
        db,
        admin_user_id=current_user.id,
        action_type=action_type,
        outcome="succeeded",
        target_game_id=db_game.id,
        target_user_id=db_game.host_user_id,
        reason=cancel_reason,
        metadata={
            "old_game_status": old_game_status,
            "new_game_status": "cancelled",
            "cancellation_source": cancellation_source,
            "notified_user_count": len(set(notified_user_ids)),
            "cancelled_at": now,
            **payment_summary,
        },
        idempotency_key=idempotency_key,
    )


def build_community_game_review_case_closure(
    *,
    cancellation_type: str,
    admin_action_type: str,
) -> tuple[str, str, str, str]:
    if cancellation_type == "admin_cancelled":
        if admin_action_type == "admin_cancel_community_game":
            return (
                "enforcement_applied",
                "admin_moderation_cancelled",
                "admin",
                (
                    "Community Game was cancelled by an admin enforcement "
                    "action before moderation review was completed."
                ),
            )
        return (
            "no_action_needed",
            "admin_operational_cancelled",
            "admin",
            (
                "Community Game was cancelled by an admin operational action "
                "before moderation review was completed."
            ),
        )
    return (
        "no_action_needed",
        "host_cancelled",
        "host",
        (
            "Community Game was cancelled by its host before moderation review "
            "was completed."
        ),
    )


def list_official_cancellation_money_issue_ids(
    db: Session,
    *,
    db_game: Game,
    payment_summary: dict[str, object],
) -> list[uuid.UUID]:
    if not payment_summary.get("refund_followup_required"):
        return []

    return list(
        db.scalars(
            select(MoneyIssue.id)
            .where(
                MoneyIssue.target_game_id == db_game.id,
                MoneyIssue.status == "open",
            )
            .order_by(MoneyIssue.first_detected_at.asc(), MoneyIssue.id.asc())
        ).all()
    )


def record_official_cancellation_credit_failure(
    db: Session,
    *,
    admin_user: User,
    failure: OfficialCancellationCreditFailure,
    game_id: uuid.UUID,
) -> uuid.UUID | None:
    usage_status = "reserved" if failure.operation == "release" else "redeemed"
    credit_usages = list(
        db.scalars(
            select(GameCreditUsage)
            .join(GameCredit, GameCreditUsage.game_credit_id == GameCredit.id)
            .where(
                GameCreditUsage.booking_id == failure.booking_id,
                GameCreditUsage.usage_type == "redeem",
                GameCreditUsage.usage_status == usage_status,
                # Only credit still spent is unresolved (Section 3.9).
                credit_usage_not_restored(),
            )
            .order_by(GameCreditUsage.created_at.asc(), GameCreditUsage.id.asc())
            .with_for_update()
        ).all()
    )
    if not credit_usages:
        return None

    first_issue_id = None
    for credit_usage in credit_usages:
        money_issue = stage_credit_money_issue(
            db,
            credit_usage=credit_usage,
            game_credit=db.get(GameCredit, credit_usage.game_credit_id),
            issue_type=(
                "credit_release_failed"
                if failure.operation == "release"
                else "credit_restore_failed"
            ),
            origin_workflow="official_game_cancellation",
            reason_code=f"credit_{failure.operation}_failed",
            summary=(
                "Official-game cancellation could not complete an internal "
                "game-credit return."
            ),
        )
        first_issue_id = first_issue_id or money_issue.id
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return first_issue_id


def abort_official_cancellation_for_credit_failure(
    db: Session,
    *,
    admin_user: User,
    failure: OfficialCancellationCreditFailure,
    game_id: uuid.UUID,
) -> None:
    db.rollback()
    record_official_cancellation_credit_failure(
        db,
        admin_user=admin_user,
        failure=failure,
        game_id=game_id,
    )
    operation_label = "restored" if failure.operation == "restore" else "released"
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=(
            f"Game credit could not be {operation_label}. The game was not "
            "cancelled and a Money Issue was created."
        ),
    )


def apply_game_cancellation_state(
    db: Session,
    db_game: Game,
    cancel_request: GameCancelCreate,
    current_user: User,
    admin_action_idempotency_key: str | None = None,
    admin_action_type: str = "cancel_game",
    admin_action_reason: str | None = None,
    include_admin_host_notification: bool = True,
    host_only: bool = False,
) -> tuple[
    Game, dict[str, object], list[uuid.UUID], AdminAction | None, list[uuid.UUID]
]:
    now = datetime.now(UTC)
    cancellation_type = validate_game_cancellation_request(
        db_game,
        current_user,
        now=now,
        host_only=host_only,
    )
    old_game_status = db_game.game_status
    cancel_reason = normalize_cancel_reason(cancel_request.cancel_reason)
    change_source = "admin" if cancellation_type == "admin_cancelled" else "host"
    notified_user_ids = cancel_game_participants(
        db,
        db_game,
        now,
        cancellation_type,
        current_user.id,
        change_source,
    )
    if cancellation_type == "admin_cancelled" and include_admin_host_notification:
        notified_user_ids = add_game_cancellation_host_recipient(
            db_game,
            notified_user_ids,
        )
    cancel_game_waitlist_entries(db, db_game, now)
    payment_summary = cancel_game_bookings(
        db, db_game, current_user, now, cancellation_type
    )
    close_game_chats(db, db_game, now)
    create_game_cancelled_notifications(
        db,
        db_game,
        notified_user_ids,
        now,
        actor_user_id=current_user.id,
    )
    create_game_cancellation_history(
        db,
        db_game,
        current_user,
        old_game_status,
        cancel_reason,
        change_source,
        now,
    )
    admin_action = create_game_cancellation_admin_action(
        db,
        db_game,
        current_user,
        cancellation_type,
        old_game_status,
        admin_action_reason if admin_action_reason is not None else cancel_reason,
        notified_user_ids,
        payment_summary,
        now,
        admin_action_idempotency_key,
        admin_action_type,
    )
    # A run after a credit failure closes the Money Issues that failure
    # created; closed issues need no review, so the answer leaves them out.
    if admin_action is not None:
        resolve_reexecuted_origin_credit_issues(
            db,
            origin_workflow="official_game_cancellation",
            target_game_id=db_game.id,
            target_booking_id=None,
            admin_action=admin_action,
            now=now,
        )
    money_issue_ids = list_official_cancellation_money_issue_ids(
        db,
        db_game=db_game,
        payment_summary=payment_summary,
    )

    db_game.game_status = "cancelled"
    db_game.cancelled_at = now
    db_game.cancelled_by_user_id = current_user.id
    db_game.cancellation_source = (
        "admin" if cancellation_type == "admin_cancelled" else "host"
    )
    db_game.cancel_reason = cancel_reason
    db_game.completed_at = None
    db_game.completed_by_user_id = None
    db_game.updated_at = now

    db.add(db_game)
    if db_game.game_type == "community":
        (
            closure_outcome,
            lifecycle_action,
            trigger_actor_type,
            closure_reason,
        ) = build_community_game_review_case_closure(
            cancellation_type=cancellation_type,
            admin_action_type=admin_action_type,
        )
        close_open_content_moderation_case_for_game_lifecycle(
            db,
            game_id=db_game.id,
            closure_outcome=closure_outcome,
            closure_reason=closure_reason,
            lifecycle_action=lifecycle_action,
            trigger_actor_type=trigger_actor_type,
            trigger_actor_user_id=current_user.id,
            closed_by_user_id=(
                current_user.id if trigger_actor_type == "admin" else None
            ),
            admin_action=admin_action,
            previous_game_status=old_game_status,
            new_game_status="cancelled",
            closed_at=now,
        )
    return db_game, payment_summary, notified_user_ids, admin_action, money_issue_ids


def lock_official_cancellation_state(db: Session, game_id: uuid.UUID) -> Game:
    db_game = db.scalars(
        select(Game)
        .where(Game.id == game_id, Game.deleted_at.is_(None))
        .with_for_update()
    ).first()
    if db_game is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found.",
        )

    bookings = list_cancellable_bookings(db, db_game)
    booking_ids = [booking.id for booking in bookings]

    db.scalars(
        select(GameParticipant)
        .where(GameParticipant.game_id == db_game.id)
        .with_for_update()
    ).all()
    db.scalars(
        select(WaitlistEntry)
        .where(WaitlistEntry.game_id == db_game.id)
        .with_for_update()
    ).all()

    if booking_ids:
        db.scalars(
            select(Booking).where(Booking.id.in_(booking_ids)).with_for_update()
        ).all()
        db.scalars(
            select(Payment).where(Payment.booking_id.in_(booking_ids)).with_for_update()
        ).all()
        db.scalars(
            select(Refund).where(Refund.booking_id.in_(booking_ids)).with_for_update()
        ).all()
        db.scalars(
            select(GameCreditUsage)
            .where(GameCreditUsage.booking_id.in_(booking_ids))
            .with_for_update()
        ).all()

    return db_game


def build_official_cancellation_booking_result(
    db: Session,
    booking_id: uuid.UUID,
) -> AdminOfficialGameCancellationBookingResultRead:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    payments = list_booking_payments(db, booking)
    refunds = [
        refund
        for refund in list_booking_refunds(db, booking)
        if refund.refund_reason == "game_cancelled"
    ]
    # Count only what this cancellation returned: an earlier leave or guest
    # removal may already have restored some of the booking's credit uses.
    cancellation_credit_usages = [
        usage
        for usage in list_booking_credit_usages(db, booking)
        if usage.reason_code == "game_cancelled"
    ]
    issued_credit_cents = int(
        db.scalar(
            select(func.coalesce(func.sum(GameCredit.amount_cents), 0)).where(
                GameCredit.source_booking_id == booking.id,
                GameCredit.credit_reason == "official_game_cancelled",
            )
        )
        or 0
    )
    credit_restored_cents = (
        sum_credit_usage_cents(cancellation_credit_usages, {"restored"})
        + issued_credit_cents
    )
    credit_released_cents = sum_credit_usage_cents(
        cancellation_credit_usages, {"released"}
    )
    succeeded_refunds = [
        refund
        for refund in refunds
        if authoritative_succeeded_amount_for_refunds(db, (refund,)) > 0
    ]
    waiting_refunds = [
        refund
        for refund in refunds
        if refund.refund_status in ACTIVE_CANCELLATION_REFUND_STATUSES
    ]

    # A payment Stripe is still processing needs no review: if it succeeds,
    # it is refunded automatically (Section 3.9).
    follow_up_reason = refund_follow_up_reason_for(db, booking)

    follow_up_required = follow_up_reason is not None
    if follow_up_required:
        result_category = "follow_up_required"
    elif waiting_refunds and credit_restored_cents > 0:
        result_category = "stripe_refund_in_progress_and_credit_restored"
    elif waiting_refunds:
        result_category = "stripe_refund_in_progress"
    elif succeeded_refunds and credit_restored_cents > 0:
        result_category = "stripe_refunded_and_credit_restored"
    elif succeeded_refunds:
        result_category = "stripe_refunded"
    elif credit_restored_cents > 0:
        result_category = "credit_restored"
    elif any(payment.payment_status == "processing" for payment in payments):
        result_category = "payment_processing"
    elif credit_released_cents > 0:
        result_category = "pending_hold_released"
    else:
        result_category = "cancelled"

    return AdminOfficialGameCancellationBookingResultRead(
        booking_id=booking.id,
        buyer_user_id=booking.buyer_user_id,
        booking_status=booking.booking_status,
        booking_payment_status=booking.payment_status,
        result_category=result_category,
        refunds=[
            AdminOfficialGameCancellationRefundRead(
                id=refund.id,
                payment_id=refund.payment_id,
                amount_cents=refund.amount_cents,
                currency=refund.currency,
                refund_status=refund.refund_status,
            )
            for refund in refunds
        ],
        cash_refunded_cents=sum(refund.amount_cents for refund in succeeded_refunds),
        cash_refund_in_progress_cents=sum(
            refund.amount_cents for refund in waiting_refunds
        ),
        credit_restored_cents=credit_restored_cents,
        credit_released_cents=credit_released_cents,
        follow_up_required=follow_up_required,
        follow_up_reason=follow_up_reason,
    )


def execute_official_game_cancellation(
    db: Session,
    *,
    game_id: uuid.UUID,
    admin_user: User,
    cancel_request: AdminOfficialGameCancelExecute,
) -> AdminOfficialGameCancellationResultRead:
    cancel_reason = normalize_cancel_reason(cancel_request.reason)
    if cancel_reason is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="reason is required.",
        )

    db_game = lock_official_cancellation_state(db, game_id)
    preview = build_official_game_cancellation_preview(
        db,
        game_id=game_id,
        admin_user=admin_user,
    )
    if preview.preview_token != cancel_request.preview_token:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cancellation impact changed. Refresh the preview before cancelling.",
        )

    booking_ids = [impact.booking_id for impact in preview.booking_impacts]
    try:
        (
            db_game,
            payment_summary,
            notified_user_ids,
            _admin_action,
            money_issue_ids,
        ) = apply_game_cancellation_state(
            db,
            db_game,
            GameCancelCreate(cancel_reason=cancel_reason),
            admin_user,
        )
    except OfficialCancellationCreditFailure as exc:
        abort_official_cancellation_for_credit_failure(
            db,
            admin_user=admin_user,
            failure=exc,
            game_id=game_id,
        )
    db.flush()

    booking_results = [
        build_official_cancellation_booking_result(db, booking_id)
        for booking_id in booking_ids
    ]
    result = AdminOfficialGameCancellationResultRead(
        game=db_game,
        preview_token=preview.preview_token,
        cancelled_booking_count=int(payment_summary["cancelled_booking_count"]),
        cancelled_participant_count=preview.participant_count,
        cancelled_waitlist_entry_count=preview.waitlist_entry_count,
        notified_user_count=len(set(notified_user_ids)),
        refund_created_count=int(payment_summary["refund_created_count"]),
        refund_approved_count=int(payment_summary["refund_approved_count"]),
        refund_failed_count=int(payment_summary["refund_failed_count"]),
        refund_processing_count=int(payment_summary["refund_processing_count"]),
        refund_missing_charge_count=int(payment_summary["refund_missing_charge_count"]),
        credit_restored_count=int(payment_summary["credit_restored_count"]),
        credit_restored_cents=int(payment_summary["credit_restored_cents"]),
        credit_released_count=int(payment_summary["credit_released_count"]),
        credit_released_cents=int(payment_summary["credit_released_cents"]),
        refund_follow_up_required=bool(payment_summary["refund_followup_required"]),
        money_issue_ids=money_issue_ids,
        booking_results=booking_results,
    )

    try:
        db.commit()
        db.refresh(db_game)
        result.game = db_game
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return result


def cancel_game_state_workflow(
    db: Session,
    game_id: uuid.UUID,
    cancel_request: GameCancelCreate,
    current_user: User,
) -> Game:
    """A community host cancels their own game from Game Details."""
    db_game = get_game_for_cancellation_or_404(db, game_id)
    apply_game_cancellation_state(
        db, db_game, cancel_request, current_user, host_only=True
    )

    try:
        db.commit()
        db.refresh(db_game)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return db_game
