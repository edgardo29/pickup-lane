"""Staff processing of requests to leave an official game whose details changed.

Official Game Manage, Section 3.6, and database architecture, Section 3.4:
processing removes the requester's booking party and provides the relief the
player chose. An original-payment-method choice refunds the card-paid part and
restores the game credit the booking used; a game-credit choice grants the
whole eligible value as new game credit. Every refund and credit carries the
request-scoped operation key ``game_change_removal:<request id>``.

A request moves pending -> processing -> completed. It completes once the
booking is removed and every refund it started has succeeded; a refund that
fails marks it failed until the refund is retried from Money Issues, and the
refund's outcome moves the same request on. A failed game credit return removes
no one and marks the request failed until staff process it again. Once the
player has left, a pending request, or one that failed on a credit return, can
only be closed, which marks it rejected.
"""

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    Game,
    GameChangeRemovalRequest,
    GameCreditUsage,
    GameParticipant,
    MoneyIssue,
    Payment,
    Refund,
    User,
)
from backend.schemas.admin_official_game_schema import (
    AdminGameChangeRemovalClose,
    AdminGameChangeRemovalPreviewRead,
    AdminGameChangeRemovalProcess,
    AdminGameChangeRemovalRequestPageRead,
    AdminGameChangeRemovalRequestRead,
    AdminGameChangeRemovalResultRead,
)
from backend.services.admin_action_service import record_admin_action
from backend.services.admin_money_issue_service import (
    resolve_reexecuted_origin_credit_issues,
)
from backend.services.auth_service import require_active_admin_user
from backend.services.booking_paid_value_service import (
    GAME_CHANGE_REMOVAL_CREDIT_REASON,
    GUEST_IN_CHECKOUT_DETAIL,
    booking_has_guest_in_checkout,
    booking_returnable_cents,
    card_available_by_payment,
    credit_given_back_cents,
    succeeded_payments,
)
from backend.services.game_change_removal_request_status_service import (
    OPERATION_KEY_PREFIX,
    operation_key,
    request_refunds,
    settle_request_status,
)
from backend.services.game_credit_service import (
    GameCreditLedgerError,
    redeemed_usages_that_fit,
)
from backend.services.game_rules import (
    ACTIVE_JOIN_STATUSES,
    OPEN_GAME_STATUSES,
    build_game_conflict_detail,
)
from backend.services.official_game_notification_service import (
    create_official_game_player_removed_notification,
)
from backend.services.official_game_player_removal_service import (
    REMOVAL_PREVIEW_ACTIVE_REFUND_STATUSES,
    build_removal_preview_participant,
    cancel_booking_for_admin_removal,
    list_booking_participants_for_removal_preview,
    promote_waitlist_after_removal,
    record_credit_return_failure,
    removal_clears_host,
    removal_preview_snapshot_token,
)
from backend.services.official_game_roster_service import (
    mark_admin_removed_participant,
)
from backend.services.official_game_service import (
    clean_required_text,
    get_official_game_or_404,
)
from backend.services.player_cancellation_return_service import (
    REFUND_CHOICE,
    ReturnLabels,
    return_cancelled_places_value,
)

CONFIRMED_BOOKING_STATUSES = ("confirmed", "partially_cancelled")
UNPROCESSED_REQUEST_STATUSES = {"pending", "failed"}
NO_LONGER_ELIGIBLE_DETAIL = (
    "This request is no longer eligible because the booking is no longer "
    "confirmed for the player who asked to leave."
)

GAME_CHANGE_REMOVAL_LABELS = ReturnLabels(
    origin_workflow="player_removal",
    refund_reason="player_cancelled",
    credit_reason=GAME_CHANGE_REMOVAL_CREDIT_REASON,
    restore_reason=OPERATION_KEY_PREFIX,
    notice_context="player_removal",
    refund_summary="Changed-game removal refund recorded.",
    refund_not_started_summary="Changed-game removal refund could not start.",
)


@dataclass(frozen=True)
class RequestContext:
    request: GameChangeRemovalRequest
    booking: Booking
    requester: User
    party: list[GameParticipant]
    requester_participant: GameParticipant | None


def requester_display_name(
    requester: User, requester_participant: GameParticipant | None
) -> str:
    if requester_participant is not None:
        return requester_participant.display_name_snapshot
    full_name = " ".join(
        part for part in (requester.first_name, requester.last_name) if part
    )
    return full_name or requester.email or "Player"


def find_requester_participant(
    db: Session, booking: Booking, requester_id: uuid.UUID
) -> GameParticipant | None:
    return db.scalar(
        select(GameParticipant)
        .where(
            GameParticipant.booking_id == booking.id,
            GameParticipant.user_id == requester_id,
        )
        .order_by(GameParticipant.created_at.asc(), GameParticipant.id.asc())
        .limit(1)
    )


def build_request_read(
    request: GameChangeRemovalRequest,
    *,
    booking: Booking,
    requester: User,
    requester_participant: GameParticipant | None,
    party_size: int,
) -> AdminGameChangeRemovalRequestRead:
    return AdminGameChangeRemovalRequestRead(
        id=request.id,
        booking_id=request.booking_id,
        booking_status=booking.booking_status,
        requester_user_id=request.requester_user_id,
        requester_name=requester_display_name(requester, requester_participant),
        requester_email=requester.email,
        relief_choice=request.relief_choice,
        request_status=request.request_status,
        party_size=party_size,
        submitted_at=request.submitted_at,
        processed_at=request.processed_at,
    )


def list_game_change_removal_requests(
    db: Session, game_id: uuid.UUID, *, limit: int, offset: int
) -> AdminGameChangeRemovalRequestPageRead:
    """One page of the game's requests, newest first.

    Roster places and party sizes load in two batched queries.
    """
    get_official_game_or_404(db, game_id)
    rows = db.execute(
        select(GameChangeRemovalRequest, User, Booking)
        .join(User, User.id == GameChangeRemovalRequest.requester_user_id)
        .join(Booking, Booking.id == GameChangeRemovalRequest.booking_id)
        .where(GameChangeRemovalRequest.game_id == game_id)
        .order_by(
            GameChangeRemovalRequest.submitted_at.desc(),
            GameChangeRemovalRequest.id.desc(),
        )
        .offset(offset)
        .limit(limit + 1)
    ).all()
    has_more = len(rows) > limit
    rows = rows[:limit]
    page = AdminGameChangeRemovalRequestPageRead(
        requests=[], offset=offset, limit=limit, has_more=has_more
    )
    booking_ids = {request.booking_id for request, _, _ in rows}
    if not booking_ids:
        return page

    party_sizes = dict(
        db.execute(
            select(GameParticipant.booking_id, func.count(GameParticipant.id))
            .where(
                GameParticipant.booking_id.in_(booking_ids),
                GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
            )
            .group_by(GameParticipant.booking_id)
        ).all()
    )
    places: dict[tuple[uuid.UUID, uuid.UUID], GameParticipant] = {}
    for participant in db.scalars(
        select(GameParticipant)
        .where(
            GameParticipant.booking_id.in_(booking_ids),
            GameParticipant.user_id.is_not(None),
        )
        .order_by(GameParticipant.created_at.asc(), GameParticipant.id.asc())
    ):
        places.setdefault((participant.booking_id, participant.user_id), participant)

    page.requests = [
        build_request_read(
            request,
            booking=booking,
            requester=requester,
            requester_participant=places.get((request.booking_id, requester.id)),
            party_size=int(party_sizes.get(request.booking_id, 0)),
        )
        for request, requester, booking in rows
    ]
    return page


def load_request_context(
    db: Session,
    *,
    game: Game,
    request_id: uuid.UUID,
    for_update: bool,
) -> RequestContext:
    request_statement = select(GameChangeRemovalRequest).where(
        GameChangeRemovalRequest.id == request_id
    )
    if for_update:
        request_statement = request_statement.with_for_update()
    request = db.scalar(request_statement)
    booking = None
    if request is not None:
        booking_statement = select(Booking).where(Booking.id == request.booking_id)
        if for_update:
            booking_statement = booking_statement.with_for_update()
        booking = db.scalar(booking_statement)
    if request is None or booking is None or booking.game_id != game.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change-related removal request not found.",
        )

    requester = db.get(User, request.requester_user_id)
    party = list_booking_participants_for_removal_preview(
        db, game_id=game.id, booking_id=booking.id, for_update=for_update
    )
    return RequestContext(
        request=request,
        booking=booking,
        requester=requester,
        party=party,
        requester_participant=find_requester_participant(db, booking, requester.id),
    )


def booking_is_eligible(context: RequestContext) -> bool:
    return (
        context.booking.booking_status in CONFIRMED_BOOKING_STATUSES
        and context.booking.buyer_user_id == context.request.requester_user_id
        and bool(context.party)
    )


def settled_reason_for(db: Session, request: GameChangeRemovalRequest) -> str | None:
    """Why the request can be neither processed nor closed, if its party was removed.

    A failed request with no refund failed on its credit return, so its party
    is still to be removed.
    """
    if request.request_status == "failed" and request_refunds(db, request.id):
        return "A refund for this request failed. Retry it from Money Issues."
    if request.request_status not in UNPROCESSED_REQUEST_STATUSES:
        return "This request has already been processed."
    return None


def blocking_reason_for(
    db: Session, *, game: Game, context: RequestContext
) -> str | None:
    settled_reason = settled_reason_for(db, context.request)
    if settled_reason is not None:
        return settled_reason
    if game.game_status not in OPEN_GAME_STATUSES:
        return "Only requests for published active official games can be processed."
    if not booking_is_eligible(context):
        return NO_LONGER_ELIGIBLE_DETAIL
    if booking_has_guest_in_checkout(db, context.booking):
        return GUEST_IN_CHECKOUT_DETAIL
    payments_processing = db.scalar(
        select(Payment.id)
        .where(
            Payment.booking_id == context.booking.id,
            Payment.payment_status == "processing",
        )
        .limit(1)
    )
    refund_in_progress = db.scalar(
        select(Refund.id)
        .where(
            Refund.booking_id == context.booking.id,
            Refund.refund_status.in_(REMOVAL_PREVIEW_ACTIVE_REFUND_STATUSES),
        )
        .limit(1)
    )
    if payments_processing is not None or refund_in_progress is not None:
        return (
            "A payment or refund is still in progress for this booking. "
            "Process the request once it finishes."
        )
    return None


@dataclass(frozen=True)
class ReliefPlan:
    return_cents: int
    cash_refund_cents: int
    credit_restore_cents: int
    credit_issue_cents: int


def plan_relief(db: Session, context: RequestContext) -> ReliefPlan:
    """The value processing returns, split the way the player's choice splits it."""
    booking = context.booking
    card_available_cents = sum(
        card_available_by_payment(db, succeeded_payments(db, booking)).values()
    )
    return_cents = min(
        sum(participant.price_cents for participant in context.party),
        booking_returnable_cents(db, booking),
    )
    if context.request.relief_choice != REFUND_CHOICE:
        return ReliefPlan(
            return_cents=return_cents,
            cash_refund_cents=0,
            credit_restore_cents=0,
            credit_issue_cents=return_cents,
        )

    cash_refund_cents = min(return_cents, card_available_cents)
    credit_cents = return_cents - cash_refund_cents
    credit_restore_cents = (
        sum(
            usage.amount_cents
            for usage in redeemed_usages_that_fit(
                db, booking.id, credit_cents, user_id=booking.buyer_user_id
            )
        )
        if credit_cents > 0
        else 0
    )
    return ReliefPlan(
        return_cents=return_cents,
        cash_refund_cents=cash_refund_cents,
        credit_restore_cents=credit_restore_cents,
        credit_issue_cents=credit_cents - credit_restore_cents,
    )


def preview_token_for(db: Session, *, game: Game, context: RequestContext) -> str:
    booking = context.booking
    payments = list(
        db.scalars(
            select(Payment)
            .where(Payment.booking_id == booking.id)
            .order_by(Payment.created_at.asc(), Payment.id.asc())
        ).all()
    )
    refunds = list(
        db.scalars(
            select(Refund)
            .where(Refund.booking_id == booking.id)
            .order_by(Refund.created_at.asc(), Refund.id.asc())
        ).all()
    )
    credit_usages = list(
        db.scalars(
            select(GameCreditUsage)
            .where(GameCreditUsage.booking_id == booking.id)
            .order_by(GameCreditUsage.created_at.asc(), GameCreditUsage.id.asc())
        ).all()
    )
    booking_token = removal_preview_snapshot_token(
        game=game,
        participant=context.requester_participant or context.party[0],
        affected_participants=context.party,
        booking=booking,
        payments=payments,
        refunds=refunds,
        credit_usages=credit_usages,
        active_waitlist_entries=[],
    )
    request_state = ":".join(
        (
            booking_token,
            context.request.request_status,
            context.request.relief_choice,
            str(credit_given_back_cents(db, booking.id)),
        )
    )
    return hashlib.sha256(request_state.encode("utf-8")).hexdigest()


def preview_game_change_removal(
    db: Session,
    *,
    game_id: uuid.UUID,
    request_id: uuid.UUID,
    for_update: bool = False,
) -> AdminGameChangeRemovalPreviewRead:
    game = get_official_game_or_404(db, game_id, for_update=for_update)
    context = load_request_context(
        db, game=game, request_id=request_id, for_update=for_update
    )
    blocking_reason = blocking_reason_for(db, game=game, context=context)
    relief = (
        plan_relief(db, context) if blocking_reason is None else ReliefPlan(0, 0, 0, 0)
    )
    return AdminGameChangeRemovalPreviewRead(
        request=build_request_read(
            context.request,
            booking=context.booking,
            requester=context.requester,
            requester_participant=context.requester_participant,
            party_size=len(context.party),
        ),
        can_process=blocking_reason is None,
        can_close=request_can_be_closed(db, context),
        blocking_reason=blocking_reason,
        party=[
            build_removal_preview_participant(
                participant,
                selected_participant_id=(
                    context.requester_participant.id
                    if context.requester_participant is not None
                    else participant.id
                ),
            )
            for participant in context.party
        ],
        return_cents=relief.return_cents,
        cash_refund_cents=relief.cash_refund_cents,
        credit_restore_cents=relief.credit_restore_cents,
        credit_issue_cents=relief.credit_issue_cents,
        currency=context.booking.currency,
        preview_token=(
            preview_token_for(db, game=game, context=context) if context.party else ""
        ),
    )


def request_can_be_closed(db: Session, context: RequestContext) -> bool:
    """An unprocessed request whose player has left can only be closed."""
    return settled_reason_for(db, context.request) is None and not booking_is_eligible(
        context
    )


def reject_ineligible_request(
    db: Session,
    context: RequestContext,
    *,
    admin_user: User,
    reason: str,
    now: datetime,
) -> None:
    """Close the request as no longer eligible and record who closed it."""
    request = context.request
    request.request_status = "rejected"
    request.processed_by_user_id = admin_user.id
    request.processed_at = now
    request.updated_at = now
    db.add(request)
    record_admin_action(
        db,
        admin_user_id=admin_user.id,
        action_type="close_game_change_removal_request",
        outcome="succeeded",
        target_game_id=context.booking.game_id,
        target_user_id=request.requester_user_id,
        target_booking_id=context.booking.id,
        reason=reason,
        metadata={"game_change_removal_request_id": request.id},
    )
    db.commit()


def close_game_change_removal_request(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    request_id: uuid.UUID,
    close_request: AdminGameChangeRemovalClose,
) -> AdminGameChangeRemovalRequestRead:
    """Close a request that can no longer be processed (Section 3.6)."""
    require_active_admin_user(admin_user)
    reason = clean_required_text(close_request.reason, "reason")
    now = datetime.now(UTC)

    game = get_official_game_or_404(db, game_id, for_update=True)
    context = load_request_context(
        db, game=game, request_id=request_id, for_update=True
    )
    settled_reason = settled_reason_for(db, context.request)
    if settled_reason is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=settled_reason,
        )
    if booking_is_eligible(context):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This request can still be processed. Process it instead.",
        )

    reject_ineligible_request(
        db, context, admin_user=admin_user, reason=reason, now=now
    )
    return build_request_read(
        context.request,
        booking=context.booking,
        requester=context.requester,
        requester_participant=context.requester_participant,
        party_size=len(context.party),
    )


def process_game_change_removal(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    request_id: uuid.UUID,
    process_request: AdminGameChangeRemovalProcess,
) -> AdminGameChangeRemovalResultRead:
    require_active_admin_user(admin_user)
    reason = clean_required_text(process_request.reason, "reason")
    now = datetime.now(UTC)

    game = get_official_game_or_404(db, game_id, for_update=True)
    context = load_request_context(
        db, game=game, request_id=request_id, for_update=True
    )
    request = context.request
    booking = context.booking
    if request_can_be_closed(db, context):
        reject_ineligible_request(
            db, context, admin_user=admin_user, reason=reason, now=now
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=NO_LONGER_ELIGIBLE_DETAIL,
        )
    blocking_reason = blocking_reason_for(db, game=game, context=context)
    if blocking_reason is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=blocking_reason,
        )
    if process_request.preview_token != preview_token_for(
        db, game=game, context=context
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The request's removal impact changed. Review the latest preview.",
        )

    request.request_status = "processing"
    request.processing_started_at = now
    request.processed_by_user_id = admin_user.id
    request.updated_at = now
    db.add(request)

    party = context.party
    try:
        # A failed return rolls back its refund and credit writes while the
        # outer transaction still owns the game and request locks.
        with db.begin_nested():
            returned = return_cancelled_places_value(
                db,
                game=game,
                booking=booking,
                cancelled_participants=party,
                relief_choice=request.relief_choice,
                player=context.requester,
                now=now,
                labels=GAME_CHANGE_REMOVAL_LABELS,
                operation_key=operation_key(request.id),
                acting_user=admin_user,
            )
    except GameCreditLedgerError as exc:
        # Nothing was removed; the request stays active as failed and is
        # processed again through the same record (Database Architecture 3.4).
        request.request_status = "failed"
        db.add(request)
        record_credit_return_failure(
            db,
            admin_user=admin_user,
            game_id=game_id,
            booking_id=booking.id,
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

    for participant in party:
        mark_admin_removed_participant(
            db,
            participant=participant,
            admin_user_id=admin_user.id,
            reason=reason,
            now=now,
        )
    payment_status = (
        "credit_restored"
        if returned.credited_cents > 0 and returned.refunded_cents == 0
        else booking.payment_status
    )
    cancel_booking_for_admin_removal(
        db,
        booking=booking,
        admin_user=admin_user,
        reason=reason,
        payment_status=payment_status,
        now=now,
    )
    host_designation_cleared = removal_clears_host(game, party)
    if host_designation_cleared:
        game.host_user_id = None
    game.updated_at = now
    db.add(game)
    waitlist_advanced_entry_ids = promote_waitlist_after_removal(db, game=game, now=now)

    refunds = settle_request_status(db, request, now=now)
    money_issue_ids = (
        list(
            db.scalars(
                select(MoneyIssue.id).where(
                    MoneyIssue.target_refund_id.in_([refund.id for refund in refunds])
                )
            ).all()
        )
        if refunds
        else []
    )
    target_participant = context.requester_participant or party[0]
    admin_action = record_admin_action(
        db,
        admin_user_id=admin_user.id,
        action_type="admin_remove_player",
        outcome="succeeded",
        target_game_id=game.id,
        target_user_id=request.requester_user_id,
        target_booking_id=booking.id,
        target_participant_id=target_participant.id,
        target_refund_id=refunds[0].id if refunds else None,
        reason=reason,
        metadata={
            "game_change_removal_request_id": request.id,
            "relief_choice": request.relief_choice,
            "removed_participant_ids": [participant.id for participant in party],
            "removed_count": len(party),
            "refund_created_count": len(refunds),
            "refund_follow_up_required": request.request_status == "failed",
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
        participant=target_participant,
        booking=booking,
        admin_user=admin_user,
        now=now,
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return AdminGameChangeRemovalResultRead(
        request=build_request_read(
            request,
            booking=booking,
            requester=context.requester,
            requester_participant=context.requester_participant,
            party_size=0,
        ),
        removed_participant_ids=[participant.id for participant in party],
        cash_refund_cents=returned.refunded_cents,
        credit_returned_cents=returned.credited_cents,
        refund_follow_up_required=request.request_status == "failed",
        money_issue_ids=money_issue_ids,
    )
