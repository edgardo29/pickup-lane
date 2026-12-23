import hashlib
import json
import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    Game,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    Payment,
    Refund,
    User,
    WaitlistEntry,
)
from backend.schemas.admin_official_game_schema import (
    AdminOfficialGamePlayerRemovalExecute,
    AdminOfficialGamePlayerRemovalPreviewRead,
    AdminOfficialGamePlayerRemovalResultRead,
    AdminOfficialGameRemovalParticipantRead,
    AdminOfficialGameRemovalRefundRead,
)
from backend.services.admin_action_service import record_admin_action
from backend.services.admin_money_issue_service import (
    resolve_reexecuted_origin_credit_issues,
    stage_credit_money_issue,
    stage_refund_money_issue,
)
from backend.services.auth_service import require_active_admin_user
from backend.services.booking_paid_value_service import (
    GUEST_IN_CHECKOUT_DETAIL,
    RemainingBookingReturnPlan,
    admin_player_removal_operation_key,
    booking_has_guest_in_checkout,
    credit_given_back_cents,
    plan_remaining_booking_return,
)
from backend.services.game_credit_service import (
    GameCreditLedgerError,
    credit_usage_not_restored,
    restore_redeemed_game_credit_usage_record,
    restore_redeemed_game_credits,
)
from backend.services.game_notification_service import (
    create_or_reopen_booking_refunded_notification,
)
from backend.services.game_rules import (
    ACTIVE_JOIN_STATUSES,
    OPEN_GAME_STATUSES,
    build_game_conflict_detail,
    ensure_timezone,
)
from backend.services.game_waitlist_service import promote_waitlist_entries
from backend.services.official_game_notification_service import (
    create_official_game_player_removed_notification,
)
from backend.services.official_game_roster_service import (
    ADMIN_REMOVABLE_PLAYER_STATUSES,
    IMMEDIATE_REMOVAL_PAYMENT_STATUSES,
    cancel_pending_booking_payments_for_admin_removal,
    mark_admin_removed_participant,
)
from backend.services.official_game_service import (
    clean_required_text,
    get_official_game_or_404,
)
from backend.services.payment_rules import (
    COLLECTED_PAYMENT_STATUSES,
    SUCCEEDED_PAYMENT_STATUSES,
)
from backend.services.refund_attempt_policy import (
    authoritative_succeeded_amount_for_refunds,
)
from backend.services.refund_event_service import record_refund_event
from backend.services.refund_service import get_refund_payment_ledger
from backend.services.status_history_service import (
    add_booking_status_history_if_changed,
)

REMOVAL_PREVIEW_ACTIVE_REFUND_STATUSES = {
    "pending",
    "approved",
    "processing",
}
REMOVAL_PREVIEW_REFUND_HOLD_STATUSES = {
    *REMOVAL_PREVIEW_ACTIVE_REFUND_STATUSES,
    "succeeded",
}
REMOVAL_PREVIEW_ACTIVE_WAITLIST_STATUSES = {"active", "payment_processing"}
REMOVAL_EXECUTION_OUTCOMES = {
    "remove_only",
    "release_pending_hold_and_remove_party",
    "refund_cash_and_remove_party",
    "restore_credit_and_remove_party",
    "refund_cash_restore_credit_and_remove_party",
}


def list_booking_participants_for_removal_preview(
    db: Session,
    *,
    game_id: uuid.UUID,
    booking_id: uuid.UUID,
    for_update: bool = False,
) -> list[GameParticipant]:
    statement = (
        select(GameParticipant)
        .where(
            GameParticipant.game_id == game_id,
            GameParticipant.booking_id == booking_id,
            GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
        )
        .order_by(
            GameParticipant.participant_type.asc(),
            GameParticipant.roster_order.asc().nulls_last(),
            GameParticipant.created_at.asc(),
        )
    )
    if for_update:
        statement = statement.with_for_update()

    return list(db.scalars(statement).all())


def build_removal_preview_participant(
    participant: GameParticipant,
    *,
    selected_participant_id: uuid.UUID,
) -> AdminOfficialGameRemovalParticipantRead:
    return AdminOfficialGameRemovalParticipantRead(
        id=participant.id,
        display_name=participant.display_name_snapshot,
        participant_type=participant.participant_type,
        participant_status=participant.participant_status,
        price_cents=participant.price_cents,
        is_selected=participant.id == selected_participant_id,
    )


def removal_clears_host(game: Game, participants: list[GameParticipant]) -> bool:
    """Whether removing these places removes the game's host (Section 3.4)."""
    return game.host_user_id is not None and any(
        participant.user_id == game.host_user_id for participant in participants
    )


def removal_preview_snapshot_token(
    *,
    game: Game,
    participant: GameParticipant,
    affected_participants: list[GameParticipant],
    booking: Booking | None,
    payments: list[Payment],
    refunds: list[Refund],
    credit_usages: list[GameCreditUsage],
    active_waitlist_entries: list[WaitlistEntry],
    previously_issued_credit_cents: int = 0,
) -> str:
    snapshot = {
        "game": {
            "id": str(game.id),
            "game_status": game.game_status,
            "total_spots": game.total_spots,
            "waitlist_enabled": game.waitlist_enabled,
            "host_user_id": str(game.host_user_id) if game.host_user_id else None,
            "updated_at": game.updated_at.isoformat(),
        },
        "previously_issued_credit_cents": previously_issued_credit_cents,
        "selected_participant": {
            "id": str(participant.id),
            "booking_id": (
                str(participant.booking_id) if participant.booking_id else None
            ),
            "participant_type": participant.participant_type,
            "participant_status": participant.participant_status,
            "price_cents": participant.price_cents,
            "updated_at": participant.updated_at.isoformat(),
        },
        "affected_participants": [
            {
                "id": str(item.id),
                "participant_type": item.participant_type,
                "participant_status": item.participant_status,
                "price_cents": item.price_cents,
                "updated_at": item.updated_at.isoformat(),
            }
            for item in affected_participants
        ],
        "booking": (
            {
                "id": str(booking.id),
                "booking_status": booking.booking_status,
                "payment_status": booking.payment_status,
                "participant_count": booking.participant_count,
                "subtotal_cents": booking.subtotal_cents,
                "platform_fee_cents": booking.platform_fee_cents,
                "discount_cents": booking.discount_cents,
                "total_cents": booking.total_cents,
                "updated_at": booking.updated_at.isoformat(),
            }
            if booking is not None
            else None
        ),
        "payments": [
            {
                "id": str(payment.id),
                "payment_status": payment.payment_status,
                "amount_cents": payment.amount_cents,
                "provider_charge_id": payment.provider_charge_id,
                "updated_at": payment.updated_at.isoformat(),
            }
            for payment in payments
        ],
        "refunds": [
            {
                "id": str(refund.id),
                "payment_id": str(refund.payment_id),
                "refund_status": refund.refund_status,
                "amount_cents": refund.amount_cents,
                "updated_at": refund.updated_at.isoformat(),
            }
            for refund in refunds
        ],
        "credit_usages": [
            {
                "id": str(usage.id),
                "usage_type": usage.usage_type,
                "usage_status": usage.usage_status,
                "amount_cents": usage.amount_cents,
                "updated_at": usage.updated_at.isoformat(),
            }
            for usage in credit_usages
        ],
        "waitlist_entries": [
            {
                "id": str(entry.id),
                "waitlist_status": entry.waitlist_status,
                "party_size": entry.party_size,
                "position": entry.position,
                "updated_at": entry.updated_at.isoformat(),
            }
            for entry in active_waitlist_entries
        ],
    }
    encoded_snapshot = json.dumps(
        snapshot,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded_snapshot).hexdigest()


def plan_partly_returned_booking_removal(
    db: Session, booking: Booking, *, for_update: bool = False
) -> RemainingBookingReturnPlan | None:
    """How removing the party returns what is left of a partly returned booking.

    The player may already have had part of the booking back: game credit for
    a host's own spot or for a removed guest, a removed guest's card refund,
    or a restored credit use (Sections 3.4 and 3.5). Removing the party then
    returns only what the booking paid and has not had back, credit first.
    A refund attempt not yet settled, or reversed credit, stays with money
    support review, so there is no plan.
    """
    payments = list(
        db.scalars(select(Payment).where(Payment.booking_id == booking.id)).all()
    )
    payment_ids = [payment.id for payment in payments]
    refund_conditions = [Refund.booking_id == booking.id]
    if payment_ids:
        refund_conditions.append(Refund.payment_id.in_(payment_ids))
    has_refunds = (
        db.scalar(select(Refund.id).where(or_(*refund_conditions)).limit(1)) is not None
    )
    usage_statuses = set(
        db.scalars(
            select(GameCreditUsage.usage_status).where(
                GameCreditUsage.booking_id == booking.id
            )
        ).all()
    )
    returned_before = (
        has_refunds
        or "restored" in usage_statuses
        or credit_given_back_cents(db, booking.id) > 0
    )
    if not returned_before or "reversed" in usage_statuses:
        return None
    for payment in payments:
        if payment.payment_status not in COLLECTED_PAYMENT_STATUSES:
            continue
        ledger = get_refund_payment_ledger(
            db, payment_id=payment.id, payment_amount_cents=payment.amount_cents
        )
        if ledger.reserved_cents or ledger.unresolved_attempt_cents:
            return None
    return plan_remaining_booking_return(db, booking, for_update=for_update)


def preview_official_game_player_removal(
    db: Session,
    *,
    game_id: uuid.UUID,
    participant_id: uuid.UUID,
    for_update: bool = False,
) -> AdminOfficialGamePlayerRemovalPreviewRead:
    game = get_official_game_or_404(db, game_id, for_update=for_update)
    participant_statement = select(GameParticipant).where(
        GameParticipant.id == participant_id
    )
    if for_update:
        participant_statement = participant_statement.with_for_update()
    participant = db.scalar(participant_statement)
    if participant is None or participant.game_id != game.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Official game participant not found.",
        )

    booking = None
    if participant.booking_id:
        booking_statement = select(Booking).where(Booking.id == participant.booking_id)
        if for_update:
            booking_statement = booking_statement.with_for_update()
        booking = db.scalar(booking_statement)
    affected_participants = [participant]
    removal_scope = "single_participant"
    if booking is not None and (
        participant.participant_type != "guest"
        or booking.booking_status == "pending_payment"
    ):
        affected_participants = list_booking_participants_for_removal_preview(
            db,
            game_id=game.id,
            booking_id=booking.id,
            for_update=for_update,
        )
        removal_scope = "booking_party"

    if not affected_participants:
        affected_participants = [participant]

    payment_statement = None
    if booking is not None:
        payment_statement = (
            select(Payment)
            .where(Payment.booking_id == booking.id)
            .order_by(Payment.created_at.asc(), Payment.id.asc())
        )
        if for_update:
            payment_statement = payment_statement.with_for_update()
    payments = (
        list(db.scalars(payment_statement).all())
        if payment_statement is not None
        else []
    )
    payment_ids = [payment.id for payment in payments]
    participant_ids = [item.id for item in affected_participants]
    refund_conditions = []
    if booking is not None:
        refund_conditions.append(Refund.booking_id == booking.id)
    if payment_ids:
        refund_conditions.append(Refund.payment_id.in_(payment_ids))
    if participant_ids:
        refund_conditions.append(Refund.participant_id.in_(participant_ids))
    refund_statement = None
    if refund_conditions:
        refund_statement = (
            select(Refund)
            .where(or_(*refund_conditions))
            .order_by(Refund.created_at.asc(), Refund.id.asc())
        )
        if for_update:
            refund_statement = refund_statement.with_for_update()
    refunds = (
        list(db.scalars(refund_statement).all()) if refund_statement is not None else []
    )
    credit_usage_statement = None
    if booking is not None:
        credit_usage_statement = (
            select(GameCreditUsage)
            .where(GameCreditUsage.booking_id == booking.id)
            .order_by(GameCreditUsage.created_at.asc(), GameCreditUsage.id.asc())
        )
        if for_update:
            credit_usage_statement = credit_usage_statement.with_for_update()
    credit_usages = (
        list(db.scalars(credit_usage_statement).all())
        if credit_usage_statement is not None
        else []
    )

    cash_collected_cents = sum(
        payment.amount_cents
        for payment in payments
        if payment.payment_status in COLLECTED_PAYMENT_STATUSES
    )
    payment_ledgers = {
        payment.id: get_refund_payment_ledger(
            db,
            payment_id=payment.id,
            payment_amount_cents=payment.amount_cents,
        )
        for payment in payments
        if payment.payment_status in COLLECTED_PAYMENT_STATUSES
    }
    cash_refunded_cents = sum(
        ledger.confirmed_returned_cents for ledger in payment_ledgers.values()
    )
    cash_refund_pending_cents = sum(
        ledger.reserved_cents + ledger.unresolved_attempt_cents
        for ledger in payment_ledgers.values()
    )
    cash_refundable_cents = sum(
        max(
            payment_ledgers[payment.id].available_cents,
            0,
        )
        for payment in payments
        if payment.payment_status in SUCCEEDED_PAYMENT_STATUSES
    )

    credit_totals = {
        usage_status: sum(
            usage.amount_cents
            for usage in credit_usages
            if usage.usage_status == usage_status
        )
        for usage_status in (
            "reserved",
            "redeemed",
            "released",
            "restored",
            "reversed",
        )
    }
    credit_restorable_cents = max(
        credit_totals["redeemed"] - credit_totals["restored"],
        0,
    )
    previously_issued_credit_cents = (
        credit_given_back_cents(db, booking.id) if booking is not None else 0
    )
    remaining_return_plan = (
        plan_partly_returned_booking_removal(db, booking, for_update=for_update)
        if booking is not None and removal_scope == "booking_party"
        else None
    )
    credit_issuable_cents = 0
    if remaining_return_plan is not None:
        cash_refundable_cents = sum(remaining_return_plan.cash_by_payment.values())
        credit_restorable_cents = sum(
            usage.amount_cents for usage in remaining_return_plan.usages_to_restore
        )
        credit_issuable_cents = remaining_return_plan.credit_to_issue_cents
    credit_returnable_cents = credit_restorable_cents + credit_issuable_cents

    affected_capacity_count = sum(
        item.participant_status in ADMIN_REMOVABLE_PLAYER_STATUSES
        for item in affected_participants
    )
    active_roster_count = int(
        db.scalar(
            select(func.count(GameParticipant.id)).where(
                GameParticipant.game_id == game.id,
                GameParticipant.participant_status.in_(ADMIN_REMOVABLE_PLAYER_STATUSES),
            )
        )
        or 0
    )
    available_spots_after_removal = max(
        game.total_spots - (active_roster_count - affected_capacity_count),
        0,
    )
    waitlist_statement = (
        select(WaitlistEntry)
        .where(
            WaitlistEntry.game_id == game.id,
            WaitlistEntry.waitlist_status.in_(REMOVAL_PREVIEW_ACTIVE_WAITLIST_STATUSES),
        )
        .order_by(WaitlistEntry.position.asc(), WaitlistEntry.created_at.asc())
    )
    if for_update:
        waitlist_statement = waitlist_statement.with_for_update()
    active_waitlist_entries = list(db.scalars(waitlist_statement).all())
    next_active_waitlist_entry = next(
        (
            entry
            for entry in active_waitlist_entries
            if entry.waitlist_status == "active"
        ),
        None,
    )

    classification = "remove_only"
    automatic_outcome_available = True
    blocking_reasons: list[str] = []
    allowed_outcomes = ["remove_only"]

    if game.game_status not in OPEN_GAME_STATUSES:
        classification = "blocked_game_state"
        blocking_reasons.append(
            "Players can only be removed from published active official games."
        )
    elif datetime.now(UTC) >= ensure_timezone(game.starts_at):
        classification = "blocked_game_started"
        blocking_reasons.append("Players can only be removed before the game starts.")
    elif participant.participant_status not in ADMIN_REMOVABLE_PLAYER_STATUSES:
        classification = "blocked_participant_status"
        blocking_reasons.append(
            "Only pending or confirmed roster participants can be removed here."
        )
    elif booking is None:
        classification = "blocked_missing_booking"
        blocking_reasons.append(
            "This roster row has no booking record, so its money impact cannot be verified."
        )
    elif booking_has_guest_in_checkout(db, booking):
        classification = "guest_checkout_in_progress"
        blocking_reasons.append(GUEST_IN_CHECKOUT_DETAIL)
    elif any(payment.payment_status == "processing" for payment in payments):
        classification = "payment_processing"
        blocking_reasons.append(
            "A payment is processing. Wait for a final payment state before removal."
        )
    elif booking.payment_status == "processing" and not payments:
        classification = "manual_review_required"
        blocking_reasons.append(
            "The booking is processing but has no payment record to verify."
        )
    elif any(
        refund.refund_status in REMOVAL_PREVIEW_ACTIVE_REFUND_STATUSES
        for refund in refunds
    ):
        classification = "refund_in_progress"
        blocking_reasons.append(
            "A refund is already pending or processing for this booking."
        )
    elif removal_scope == "single_participant" and (
        cash_collected_cents > 0 or credit_totals["redeemed"] > 0 or bool(refunds)
    ):
        classification = "manual_review_required"
        blocking_reasons.append(
            "Payment and credit are stored for the whole booking, so one paid "
            "guest cannot be allocated automatically."
        )
    elif (
        refunds
        and remaining_return_plan is None
        and not (
            credit_restorable_cents > 0
            and cash_collected_cents > 0
            and cash_refunded_cents >= cash_collected_cents
            and cash_refund_pending_cents == 0
        )
    ):
        classification = "manual_review_required"
        blocking_reasons.append(
            "Existing refund history requires money support review before another removal outcome."
        )
    elif credit_totals["reversed"] > 0 or (
        credit_totals["restored"] > 0 and remaining_return_plan is None
    ):
        classification = "manual_review_required"
        blocking_reasons.append(
            "Existing restored or reversed credit requires money support review."
        )
    elif previously_issued_credit_cents > 0 and remaining_return_plan is None:
        # A player who cancelled places may already hold game credit for them
        # (Game Details, Section 4.3), so a full refund could pay twice.
        classification = "manual_review_required"
        blocking_reasons.append(
            "Game credit already given back for this booking requires money support review."
        )
    elif credit_totals["reserved"] > 0 and booking.booking_status != "pending_payment":
        classification = "manual_review_required"
        blocking_reasons.append(
            "Reserved credit exists outside a pending checkout and requires money support review."
        )
    elif (
        booking.booking_status == "pending_payment"
        and cash_collected_cents == 0
        and credit_totals["redeemed"] == 0
        and all(
            payment.payment_status in IMMEDIATE_REMOVAL_PAYMENT_STATUSES
            for payment in payments
        )
    ):
        classification = "release_pending_hold"
        allowed_outcomes = ["release_pending_hold_and_remove_party"]
    elif cash_refundable_cents > 0 and credit_returnable_cents > 0:
        classification = "refund_cash_and_restore_credit"
        allowed_outcomes = ["refund_cash_restore_credit_and_remove_party"]
    elif cash_refundable_cents > 0:
        classification = "refund_cash"
        allowed_outcomes = ["refund_cash_and_remove_party"]
    elif credit_returnable_cents > 0:
        classification = "restore_credit"
        allowed_outcomes = ["restore_credit_and_remove_party"]
    elif remaining_return_plan is None and (
        # A free official booking is marked paid at checkout with nothing
        # collected; only a booking that cost something needs money review.
        (
            booking.payment_status
            in {"paid", "partially_refunded", "refunded", "credit_restored", "disputed"}
            and booking.total_cents > 0
        )
        or cash_collected_cents > 0
        or credit_totals["redeemed"] > 0
    ):
        classification = "manual_review_required"
        blocking_reasons.append(
            "The settled booking state does not have a safe automatic refund or credit outcome."
        )

    if blocking_reasons:
        automatic_outcome_available = False
        allowed_outcomes = []

    next_waitlist_party_size = (
        next_active_waitlist_entry.party_size
        if next_active_waitlist_entry is not None
        else None
    )
    preview_token = removal_preview_snapshot_token(
        game=game,
        participant=participant,
        affected_participants=affected_participants,
        booking=booking,
        payments=payments,
        refunds=refunds,
        credit_usages=credit_usages,
        active_waitlist_entries=active_waitlist_entries,
        previously_issued_credit_cents=previously_issued_credit_cents,
    )
    return AdminOfficialGamePlayerRemovalPreviewRead(
        clears_host_designation=removal_clears_host(game, affected_participants),
        game_id=game.id,
        selected_participant_id=participant.id,
        selected_participant_name=participant.display_name_snapshot,
        booking_id=booking.id if booking is not None else None,
        buyer_user_id=booking.buyer_user_id if booking is not None else None,
        removal_scope=removal_scope,
        classification=classification,
        automatic_outcome_available=automatic_outcome_available,
        preview_token=preview_token,
        blocking_reasons=blocking_reasons,
        allowed_outcomes=allowed_outcomes,
        affected_participants=[
            build_removal_preview_participant(
                item,
                selected_participant_id=participant.id,
            )
            for item in affected_participants
        ],
        booking_status=booking.booking_status if booking is not None else None,
        booking_payment_status=booking.payment_status if booking is not None else None,
        booking_total_cents=booking.total_cents if booking is not None else 0,
        currency=booking.currency if booking is not None else participant.currency,
        payment_statuses=sorted({payment.payment_status for payment in payments}),
        refund_statuses=sorted({refund.refund_status for refund in refunds}),
        cash_collected_cents=cash_collected_cents,
        cash_refunded_cents=cash_refunded_cents,
        cash_refund_pending_cents=cash_refund_pending_cents,
        cash_refundable_cents=cash_refundable_cents,
        credit_reserved_cents=credit_totals["reserved"],
        credit_redeemed_cents=credit_totals["redeemed"],
        credit_released_cents=credit_totals["released"],
        credit_restored_cents=credit_totals["restored"],
        credit_reversed_cents=credit_totals["reversed"],
        credit_restorable_cents=credit_restorable_cents,
        credit_issuable_cents=credit_issuable_cents,
        spots_opened=affected_capacity_count,
        available_spots_after_removal=available_spots_after_removal,
        active_waitlist_entry_count=len(active_waitlist_entries),
        active_waitlist_player_count=sum(
            entry.party_size for entry in active_waitlist_entries
        ),
        next_waitlist_party_size=next_waitlist_party_size,
        waitlist_promotion_possible=bool(
            game.waitlist_enabled
            and next_waitlist_party_size is not None
            and next_waitlist_party_size <= available_spots_after_removal
        ),
    )


def map_admin_removal_refund_status(provider_status: str) -> str:
    normalized_status = provider_status.strip().lower()
    if normalized_status == "succeeded":
        return "succeeded"
    if normalized_status == "failed":
        return "failed"
    if normalized_status in {"canceled", "cancelled"}:
        return "cancelled"
    return "processing"


def create_admin_removal_refund_record(
    db: Session,
    *,
    admin_user: User,
    booking: Booking,
    payment: Payment,
    now: datetime,
    provider_refund_id: str | None,
    refund_status: str,
    reason_code: str,
    origin_key: str,
    amount_cents: int,
) -> tuple[Refund, uuid.UUID | None]:
    provider_status = (
        "unknown"
        if provider_refund_id is None and reason_code == "stripe_refund_timeout_unknown"
        else refund_status
        if provider_refund_id is not None
        else None
    )
    refund_id = uuid.uuid4()
    refund = Refund(
        id=refund_id,
        payment_id=payment.id,
        booking_id=booking.id,
        participant_id=None,
        origin_workflow="player_removal",
        provider="stripe",
        provider_refund_id=provider_refund_id,
        origin_operation_key=origin_key,
        current_attempt_number=1,
        stripe_request_key=f"refund:{refund_id}:attempt:1",
        provider_attempt_started_at=None,
        automatic_mutation_blocked_reason=None,
        automatic_mutation_blocked_at=None,
        provider_charge_id=payment.provider_charge_id,
        provider_status=provider_status,
        provider_status_observed_at=now if provider_status is not None else None,
        last_refund_event_at=now,
        amount_cents=amount_cents,
        currency=payment.currency,
        refund_reason="admin_refund",
        refund_status=refund_status,
        requested_by_user_id=admin_user.id,
        approved_by_user_id=admin_user.id,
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
        actor_user_id=admin_user.id,
        provider="stripe",
        provider_refund_id=provider_refund_id,
        provider_charge_id=payment.provider_charge_id,
        provider_status=provider_status,
        new_refund_status=refund_status,
        reason_code=reason_code,
        summary="Player-removal refund result recorded.",
        metadata=(
            {"provider_call_started": False}
            if provider_refund_id is None and refund_status in {"failed", "cancelled"}
            else None
        ),
        occurred_at=now,
    )
    money_issue_id = None
    if refund_status in {"failed", "cancelled"}:
        money_issue = stage_refund_money_issue(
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
            summary="Player-removal refund could not complete.",
            refund_event=refund_event,
            now=now,
        )
        money_issue_id = money_issue.id
    return refund, money_issue_id


def execute_admin_removal_refunds(
    db: Session,
    *,
    admin_user: User,
    game: Game,
    booking: Booking,
    payments: list[Payment],
    now: datetime,
    cash_by_payment: dict[uuid.UUID, int] | None = None,
) -> tuple[list[Refund], list[uuid.UUID]]:
    refunds: list[Refund] = []
    money_issue_ids: list[uuid.UUID] = []

    for payment in payments:
        if payment.payment_status != "succeeded":
            continue

        origin_key = (
            f"{admin_player_removal_operation_key(booking.id)}:payment:{payment.id}"
        )
        existing = db.scalars(
            select(Refund).where(Refund.origin_operation_key == origin_key).limit(1)
        ).first()
        if existing is not None:
            refunds.append(existing)
            continue

        available_cents = get_refund_payment_ledger(
            db,
            payment_id=payment.id,
            payment_amount_cents=payment.amount_cents,
        ).available_cents
        if cash_by_payment is not None:
            available_cents = min(available_cents, cash_by_payment.get(payment.id, 0))
        if available_cents <= 0:
            continue

        if not payment.provider_charge_id:
            refund, money_issue_id = create_admin_removal_refund_record(
                db,
                admin_user=admin_user,
                booking=booking,
                payment=payment,
                now=now,
                provider_refund_id=None,
                refund_status="failed",
                reason_code="provider_charge_id_missing",
                origin_key=origin_key,
                amount_cents=available_cents,
            )
            refunds.append(refund)
            if money_issue_id is not None:
                money_issue_ids.append(money_issue_id)
            continue

        refund, money_issue_id = create_admin_removal_refund_record(
            db,
            admin_user=admin_user,
            booking=booking,
            payment=payment,
            now=now,
            provider_refund_id=None,
            refund_status="approved",
            reason_code="refund_approved_for_fulfillment",
            origin_key=origin_key,
            amount_cents=available_cents,
        )
        from backend.services.payment_job_service import build_production_job_registry
        from backend.services.refund_fulfillment_service import (
            enqueue_refund_fulfillment_job,
        )

        enqueue_refund_fulfillment_job(
            db, refund=refund, registry=build_production_job_registry()
        )

        refunds.append(refund)
        if money_issue_id is not None:
            money_issue_ids.append(money_issue_id)

    return refunds, money_issue_ids


def record_credit_return_failure(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    booking_id: uuid.UUID,
    detail: str,
    operation: str = "restore",
) -> None:
    is_release = operation == "release"
    usage_status = "reserved" if is_release else "redeemed"
    credit_usages = list(
        db.scalars(
            select(GameCreditUsage)
            .join(GameCredit, GameCreditUsage.game_credit_id == GameCredit.id)
            .where(
                GameCreditUsage.booking_id == booking_id,
                GameCreditUsage.usage_type == "redeem",
                GameCreditUsage.usage_status == usage_status,
                # Only credit still spent is unresolved (Section 3.5).
                credit_usage_not_restored(),
            )
            .order_by(GameCreditUsage.created_at.asc(), GameCreditUsage.id.asc())
            .with_for_update()
        ).all()
    )
    if not credit_usages:
        return

    now = datetime.now(UTC)
    for credit_usage in credit_usages:
        game_credit = db.get(GameCredit, credit_usage.game_credit_id)
        stage_credit_money_issue(
            db,
            credit_usage=credit_usage,
            game_credit=game_credit,
            issue_type="credit_release_failed"
            if is_release
            else "credit_restore_failed",
            origin_workflow="player_removal",
            reason_code=f"credit_{operation}_failed",
            summary=(
                "Pickup Lane could not release reserved credit before removing an "
                "official-game booking."
                if is_release
                else (
                    "Pickup Lane could not restore redeemed credit before removing "
                    "an official-game booking."
                )
            ),
            now=now,
        )


def execute_official_game_player_removal(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    participant_id: uuid.UUID,
    execute_request: AdminOfficialGamePlayerRemovalExecute,
) -> AdminOfficialGamePlayerRemovalResultRead:
    require_active_admin_user(admin_user)
    reason = clean_required_text(execute_request.reason, "reason")
    if len(reason) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="reason must be 1000 characters or fewer.",
        )

    preview = preview_official_game_player_removal(
        db,
        game_id=game_id,
        participant_id=participant_id,
        for_update=True,
    )
    # A removal the preview cannot carry out is refused as such, before the
    # comparison with the earlier preview, which has no outcome to match.
    if (
        execute_request.outcome not in REMOVAL_EXECUTION_OUTCOMES
        or not preview.automatic_outcome_available
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This removal outcome cannot be executed automatically.",
        )

    expected_outcome = (
        preview.allowed_outcomes[0] if len(preview.allowed_outcomes) == 1 else None
    )
    if (
        execute_request.preview_token != preview.preview_token
        or execute_request.outcome != expected_outcome
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Removal impact changed. Review the latest preview before confirming.",
        )

    # One guest leaves alone only when the preview found no money to move;
    # every other removal takes the whole booking party.
    removes_single_guest = preview.removal_scope == "single_participant"
    if preview.booking_id is None or (
        removes_single_guest and execute_request.outcome != "remove_only"
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Paid removal execution requires an unambiguous booking party.",
        )

    game = db.get(Game, game_id)
    booking = db.get(Booking, preview.booking_id)
    participant = db.get(GameParticipant, participant_id)
    if game is None or booking is None or participant is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Removal records changed. Review the latest preview.",
        )

    booking_participants = list_booking_participants_for_removal_preview(
        db,
        game_id=game.id,
        booking_id=booking.id,
        for_update=True,
    )
    participants_to_remove = (
        [participant] if removes_single_guest else booking_participants
    )
    payments = list(
        db.scalars(
            select(Payment)
            .where(Payment.booking_id == booking.id)
            .order_by(Payment.created_at.asc(), Payment.id.asc())
            .with_for_update()
        ).all()
    )
    now = datetime.now(UTC)
    old_booking_status = booking.booking_status
    old_payment_status = booking.payment_status
    old_reservation_status = booking.reservation_status

    remaining_return_plan = (
        None
        if removes_single_guest
        else plan_partly_returned_booking_removal(db, booking, for_update=True)
    )
    restored_credit_usages: list[GameCreditUsage] = []
    credit_issued_cents = 0
    if execute_request.outcome in {
        "restore_credit_and_remove_party",
        "refund_cash_restore_credit_and_remove_party",
    }:
        try:
            if remaining_return_plan is None:
                restored_credit_usages = restore_redeemed_game_credits(
                    db,
                    booking.id,
                    now=now,
                    restore_reason="admin_player_removed",
                    user_id=booking.buyer_user_id,
                )
            else:
                restored_credit_usages = [
                    restore_redeemed_game_credit_usage_record(
                        db, usage, now=now, restore_reason="admin_player_removed"
                    )
                    for usage in remaining_return_plan.usages_to_restore
                ]
                credit_issued_cents = remaining_return_plan.credit_to_issue_cents
                if credit_issued_cents > 0:
                    db.add(
                        GameCredit(
                            id=uuid.uuid4(),
                            user_id=booking.buyer_user_id,
                            amount_cents=credit_issued_cents,
                            available_cents=credit_issued_cents,
                            currency=booking.currency,
                            credit_status="active",
                            credit_reason="admin_credit",
                            source_game_id=game.id,
                            source_booking_id=booking.id,
                            issued_by_user_id=admin_user.id,
                            idempotency_key=f"{admin_player_removal_operation_key(booking.id)}:credit",
                            created_at=now,
                            updated_at=now,
                        )
                    )
                    db.flush()
        except (GameCreditLedgerError, IntegrityError) as exc:
            db.rollback()
            record_credit_return_failure(
                db,
                admin_user=admin_user,
                game_id=game_id,
                booking_id=preview.booking_id,
                detail=str(exc),
            )
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Game credit could not be restored. No player was removed; "
                    "a Money Issue was created."
                ),
            ) from exc

    refunds: list[Refund] = []
    money_issue_ids: list[uuid.UUID] = []
    released_credit_usages: list[GameCreditUsage] = []
    if execute_request.outcome in {
        "refund_cash_and_remove_party",
        "refund_cash_restore_credit_and_remove_party",
    }:
        refunds, money_issue_ids = execute_admin_removal_refunds(
            db,
            admin_user=admin_user,
            game=game,
            booking=booking,
            payments=payments,
            now=now,
            cash_by_payment=remaining_return_plan.cash_by_payment
            if remaining_return_plan
            else None,
        )

    if execute_request.outcome == "release_pending_hold_and_remove_party":
        try:
            released_credit_usages = cancel_pending_booking_payments_for_admin_removal(
                db,
                booking=booking,
                reason=reason,
                now=now,
            )
        except GameCreditLedgerError as exc:
            db.rollback()
            record_credit_return_failure(
                db,
                admin_user=admin_user,
                game_id=game_id,
                booking_id=preview.booking_id,
                detail=str(exc),
                operation="release",
            )
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Reserved game credit could not be released. No player was "
                    "removed; a Money Issue was created."
                ),
            ) from exc

    for participant_to_remove in participants_to_remove:
        mark_admin_removed_participant(
            db,
            participant=participant_to_remove,
            admin_user_id=admin_user.id,
            reason=reason,
            now=now,
        )

    refund_statuses = {refund.refund_status for refund in refunds}
    successful_refunds = [
        refund
        for refund in refunds
        if authoritative_succeeded_amount_for_refunds(db, (refund,)) > 0
    ]
    credit_restored_cents = sum(usage.amount_cents for usage in restored_credit_usages)
    new_payment_status = booking.payment_status
    if execute_request.outcome == "release_pending_hold_and_remove_party":
        new_payment_status = "failed"
    elif refunds and refund_statuses == {"succeeded"}:
        new_payment_status = "refunded"
    elif old_payment_status in {"partially_refunded", "refunded"}:
        new_payment_status = old_payment_status
    elif credit_restored_cents > 0 or credit_issued_cents > 0:
        new_payment_status = "credit_restored"

    financial_reason = (
        "credit_return_committed"
        if new_payment_status == "credit_restored"
        and old_payment_status != new_payment_status
        else "refund_summary_recalculated"
        if new_payment_status in {"partially_refunded", "refunded"}
        and old_payment_status != new_payment_status
        else None
    )
    if financial_reason is not None:
        booking.payment_status = new_payment_status
        booking.updated_at = now
        db.add(booking)
        add_booking_status_history_if_changed(
            db,
            booking,
            old_booking_status=old_booking_status,
            old_payment_status=old_payment_status,
            old_reservation_status=old_reservation_status,
            changed_by_user_id=admin_user.id,
            change_source="admin",
            reason=financial_reason,
        )

    # Removing the host as a player clears the host designation in the same
    # change; the removal notice is the person's only notice (Section 3.5).
    host_designation_cleared = removal_clears_host(game, participants_to_remove)
    if host_designation_cleared:
        game.host_user_id = None

    if removes_single_guest:
        lifecycle_old_booking_status = booking.booking_status
        lifecycle_old_payment_status = booking.payment_status
        lifecycle_old_reservation_status = booking.reservation_status
        remaining_participants = [
            item for item in booking_participants if item.id != participant.id
        ]
        booking.participant_count = len(remaining_participants)
        booking.subtotal_cents = sum(
            item.price_cents for item in remaining_participants
        )
        booking.discount_cents = min(
            booking.discount_cents,
            booking.subtotal_cents + booking.platform_fee_cents,
        )
        booking.total_cents = (
            booking.subtotal_cents + booking.platform_fee_cents - booking.discount_cents
        )
        booking.booking_status = "partially_cancelled"
        booking.updated_at = now
        db.add(booking)
        add_booking_status_history_if_changed(
            db,
            booking,
            old_booking_status=lifecycle_old_booking_status,
            old_payment_status=lifecycle_old_payment_status,
            old_reservation_status=lifecycle_old_reservation_status,
            changed_by_user_id=admin_user.id,
            change_source="admin",
            reason="guest_removed",
        )
    else:
        cancel_booking_for_admin_removal(
            db,
            booking=booking,
            admin_user=admin_user,
            reason=reason,
            payment_status=new_payment_status,
            now=now,
        )
    game.updated_at = now
    db.add(game)

    waitlist_advanced_entry_ids = promote_waitlist_after_removal(db, game=game, now=now)

    # A refund waiting for Stripe needs no review; one that failed does.
    refund_follow_up_required = any(
        refund.refund_status in {"failed", "cancelled"} for refund in refunds
    )
    admin_action = record_admin_action(
        db,
        admin_user_id=admin_user.id,
        action_type="admin_remove_player",
        outcome="succeeded",
        target_game_id=game.id,
        target_user_id=participant.user_id,
        target_booking_id=booking.id,
        target_participant_id=participant.id,
        target_payment_id=payments[0].id if payments else None,
        target_refund_id=refunds[0].id if refunds else None,
        reason=reason,
        metadata={
            "removed_participant_ids": [item.id for item in participants_to_remove],
            "removed_count": len(participants_to_remove),
            "payment_refund_created": bool(refunds),
            "removal_outcome": execute_request.outcome,
            "refund_created_count": len(refunds),
            "refund_approved_count": sum(
                refund.refund_status == "approved" for refund in refunds
            ),
            "refund_failed_count": sum(
                refund.refund_status in {"failed", "cancelled"} for refund in refunds
            ),
            "refund_processing_count": sum(
                refund.refund_status == "processing" for refund in refunds
            ),
            "refund_follow_up_required": refund_follow_up_required,
            "credit_restored_count": len(restored_credit_usages),
            "credit_restored_cents": credit_restored_cents,
            **(
                {"credit_issued_cents": credit_issued_cents}
                if credit_issued_cents
                else {}
            ),
            "waitlist_advanced_entry_ids": waitlist_advanced_entry_ids,
            "host_designation_cleared": host_designation_cleared,
        },
    )
    # A run after a credit failure closes the Money Issues that failure
    # created; closed issues need no review, so the answer leaves them out.
    resolve_reexecuted_origin_credit_issues(
        db,
        origin_workflow="player_removal",
        target_game_id=game.id,
        target_booking_id=booking.id,
        admin_action=admin_action,
        now=now,
    )

    create_official_game_player_removed_notification(
        db,
        game=game,
        participant=participant,
        booking=booking,
        admin_user=admin_user,
        now=now,
    )
    credit_component = "none"
    if credit_restored_cents and credit_issued_cents:
        credit_component = "mixed"
    elif credit_issued_cents:
        credit_component = "added"
    elif credit_restored_cents:
        credit_component = "restored"
    for refund in successful_refunds:
        payment = next(item for item in payments if item.id == refund.payment_id)
        create_or_reopen_booking_refunded_notification(
            db,
            db_game=game,
            booking=booking,
            payment=payment,
            refund=refund,
            now=now,
            stripe_refund_processed=True,
            credit_component=credit_component,
            notice_context="player_removal",
        )
    if credit_component != "none" and not successful_refunds:
        create_or_reopen_booking_refunded_notification(
            db,
            db_game=game,
            booking=booking,
            now=now,
            stripe_refund_processed=old_payment_status
            in {"partially_refunded", "refunded"},
            credit_component=credit_component,
            notice_context="player_removal",
        )
    if released_credit_usages:
        create_or_reopen_booking_refunded_notification(
            db,
            db_game=game,
            booking=booking,
            now=now,
            stripe_refund_processed=False,
            credit_component="released",
            notice_context="player_removal",
        )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return AdminOfficialGamePlayerRemovalResultRead(
        game_id=game.id,
        selected_participant_id=participant.id,
        booking_id=booking.id,
        outcome=execute_request.outcome,
        removed_participant_ids=[item.id for item in participants_to_remove],
        booking_status=booking.booking_status,
        booking_payment_status=booking.payment_status,
        refunds=[
            AdminOfficialGameRemovalRefundRead(
                id=refund.id,
                payment_id=refund.payment_id,
                amount_cents=refund.amount_cents,
                currency=refund.currency,
                refund_status=refund.refund_status,
            )
            for refund in refunds
        ],
        refund_created_count=len(refunds),
        refund_approved_count=sum(
            refund.refund_status == "approved" for refund in refunds
        ),
        refund_processing_count=sum(
            refund.refund_status == "processing" for refund in refunds
        ),
        credit_restored_count=len(restored_credit_usages),
        credit_restored_cents=credit_restored_cents,
        # Only what this removal released: the ledger also hands back uses an
        # earlier checkout attempt already released.
        credit_released_cents=sum(
            usage.amount_cents
            for usage in released_credit_usages
            if usage.reason_code == "admin_player_removed"
        ),
        credit_issued_cents=credit_issued_cents,
        refund_follow_up_required=refund_follow_up_required,
        money_issue_ids=money_issue_ids,
        waitlist_advanced_entry_ids=waitlist_advanced_entry_ids,
    )


def cancel_booking_for_admin_removal(
    db: Session,
    *,
    booking: Booking,
    admin_user: User,
    reason: str,
    payment_status: str,
    now: datetime,
) -> None:
    """Cancel a booking whose whole party staff removed from the game."""
    old_booking_status = booking.booking_status
    old_payment_status = booking.payment_status
    old_reservation_status = booking.reservation_status
    booking.booking_status = "cancelled"
    booking.reservation_status = (
        "not_required" if booking.reservation_status == "not_required" else "released"
    )
    booking.expires_at = None
    booking.payment_status = payment_status
    booking.cancelled_at = booking.cancelled_at or now
    booking.cancelled_by_user_id = admin_user.id
    booking.cancel_reason = reason
    booking.updated_at = now
    db.add(booking)
    add_booking_status_history_if_changed(
        db,
        booking,
        old_booking_status=old_booking_status,
        old_payment_status=old_payment_status,
        old_reservation_status=old_reservation_status,
        changed_by_user_id=admin_user.id,
        change_source="admin",
        reason="player_removed",
    )


def promote_waitlist_after_removal(
    db: Session, *, game: Game, now: datetime
) -> list[uuid.UUID]:
    """Promote waiting parties into opened spots; returns the advanced entry ids."""
    db.flush()
    waitlist_candidates = list(
        db.scalars(
            select(WaitlistEntry)
            .where(
                WaitlistEntry.game_id == game.id,
                WaitlistEntry.waitlist_status == "active",
            )
            .order_by(WaitlistEntry.position.asc(), WaitlistEntry.id.asc())
        ).all()
    )
    waitlist_status_before = {
        entry.id: entry.waitlist_status for entry in waitlist_candidates
    }
    promote_waitlist_entries(db, game, now)
    db.flush()
    return [
        entry.id
        for entry in waitlist_candidates
        if waitlist_status_before[entry.id] == "active"
        and entry.waitlist_status in {"accepted", "payment_processing"}
    ]
