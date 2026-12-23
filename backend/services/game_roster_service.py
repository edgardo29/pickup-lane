"""Roster workflow orchestration for game join, leave, and guest changes."""

import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import Booking, Game, GameParticipant, User
from backend.schemas.game_schema import (
    GameGuestAddCreate,
    GameGuestAddRead,
    GameGuestRemoveCreate,
    GameGuestRemoveRead,
    GameJoinCreate,
    GameJoinRead,
    GameLeaveRead,
)
from backend.services.game_rules import (
    ACTIVE_JOIN_STATUSES,
    HOST_EDITABLE_GAME_STATUSES,
    JOINABLE_GAME_STATUSES,
    build_game_conflict_detail,
    game_requires_app_player_payment,
    is_refund_eligible,
    require_community_game_joining_open,
    require_join_ready_user,
    require_roster_window_open,
    validate_guest_count,
)
from backend.services.game_service import (
    build_booking_participants,
    count_roster_players,
    get_booking_participants,
    get_existing_active_participant,
    get_existing_active_waitlist_entry,
    get_locked_game_or_404,
    get_next_roster_order,
    sync_game_capacity_status,
)
from backend.services.game_waitlist_service import (
    build_waitlist_entry_for_join,
    promote_waitlist_entries,
)
from backend.services.player_cancellation_return_service import (
    CancellationReturn,
    cancellation_returns_value,
    require_relief_choice,
    return_cancelled_places_value,
)
from backend.services.status_history_service import (
    add_booking_status_history_if_changed,
    add_participant_status_history_if_changed,
)
from backend.services.user_service import get_user_display_name


def build_booking(
    db_game: Game,
    joining_user_id: uuid.UUID,
    party_size: int,
    now: datetime,
    *,
    is_confirmed: bool,
) -> Booking:
    subtotal_cents = db_game.price_per_player_cents * party_size
    requires_app_payment = game_requires_app_player_payment(db_game)

    if is_confirmed:
        booking_status = "confirmed"
        payment_status = "paid" if requires_app_payment else "not_required"
    else:
        booking_status = "waitlisted"
        payment_status = "unpaid" if requires_app_payment else "not_required"

    return Booking(
        id=uuid.uuid4(),
        game_id=db_game.id,
        buyer_user_id=joining_user_id,
        booking_status=booking_status,
        payment_status=payment_status,
        reservation_status="confirmed" if is_confirmed else "not_required",
        participant_count=party_size,
        subtotal_cents=subtotal_cents,
        platform_fee_cents=0,
        discount_cents=0,
        total_cents=subtotal_cents,
        currency=db_game.currency,
        price_per_player_snapshot_cents=db_game.price_per_player_cents,
        platform_fee_snapshot_cents=0,
        booked_at=now if is_confirmed else None,
    )


def build_added_booking_guest_participants(
    db_game: Game,
    booking: Booking,
    joining_user_id: uuid.UUID,
    display_name: str,
    guest_count: int,
    current_guest_count: int,
    now: datetime,
    first_roster_order: int,
) -> list[GameParticipant]:
    guests = []
    for index in range(guest_count):
        guest_number = current_guest_count + index + 1
        guests.append(
            GameParticipant(
                id=uuid.uuid4(),
                game_id=db_game.id,
                booking_id=booking.id,
                participant_type="guest",
                user_id=None,
                guest_of_user_id=joining_user_id,
                guest_name=f"Guest {guest_number}",
                display_name_snapshot=f"{display_name} guest {guest_number}",
                participant_status="confirmed",
                attendance_status="unknown",
                cancellation_type="none",
                price_cents=db_game.price_per_player_cents,
                currency=db_game.currency,
                roster_order=first_roster_order + index,
                joined_at=now,
                confirmed_at=now,
            )
        )

    return guests


def build_host_guest_participants(
    db_game: Game,
    host_user_id: uuid.UUID,
    display_name: str,
    guest_count: int,
    now: datetime,
    first_roster_order: int,
) -> list[GameParticipant]:
    return [
        GameParticipant(
            id=uuid.uuid4(),
            game_id=db_game.id,
            booking_id=None,
            participant_type="guest",
            user_id=None,
            guest_of_user_id=host_user_id,
            guest_name=f"Guest {index + 1}",
            display_name_snapshot=f"{display_name} guest {index + 1}",
            participant_status="confirmed",
            attendance_status="unknown",
            cancellation_type="none",
            price_cents=0,
            currency=db_game.currency,
            roster_order=first_roster_order + index,
            joined_at=now,
            confirmed_at=now,
        )
        for index in range(guest_count)
    ]


def describe_cancellation_return(returned: CancellationReturn) -> str:
    parts = []
    if returned.refunded_cents > 0:
        parts.append(
            f"Your ${returned.refunded_cents / 100:.2f} refund to your original "
            "payment method is being processed."
        )
    if returned.credited_cents > 0:
        parts.append(
            f"${returned.credited_cents / 100:.2f} in game credit was added to "
            "your account."
        )
    return " ".join(parts)


def join_game_roster_workflow(
    db: Session,
    game_id: uuid.UUID,
    join_request: GameJoinCreate,
    joining_user: User,
) -> GameJoinRead:
    db_game = get_locked_game_or_404(db, game_id)

    if db_game.public_visibility_status != "visible":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game not found.",
        )

    require_join_ready_user(joining_user)

    if db_game.host_user_id == joining_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hosts are already part of their own game.",
        )

    if db_game.game_status not in JOINABLE_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This game is not open for joining.",
        )
    require_community_game_joining_open(db_game)

    now = datetime.now(UTC)
    require_roster_window_open(db_game, now, "Joining is closed for this game.")

    existing_participant = get_existing_active_participant(
        db, db_game.id, joining_user.id
    )
    if existing_participant is not None:
        if existing_participant.participant_status == "waitlisted":
            detail = "You are already on the waitlist for this game."
        else:
            detail = "You already joined this game."
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)

    if get_existing_active_waitlist_entry(db, db_game.id, joining_user.id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You are already on the waitlist for this game.",
        )

    roster_count = count_roster_players(db, db_game.id, now=now)
    display_name = get_user_display_name(joining_user)
    guest_count = validate_guest_count(db_game, join_request.guest_count)
    party_size = guest_count + 1
    spots_left = max(db_game.total_spots - roster_count, 0)

    if party_size <= spots_left:
        if game_requires_app_player_payment(db_game):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Joining this game is temporarily unavailable.",
            )
        booking = build_booking(
            db_game,
            joining_user.id,
            party_size,
            now,
            is_confirmed=True,
        )
        participants = build_booking_participants(
            db_game,
            booking,
            joining_user,
            display_name,
            guest_count,
            now,
            participant_status="confirmed",
            first_roster_order=get_next_roster_order(db, db_game.id),
        )

        try:
            db.add(booking)
            db.add_all(participants)
            db.add(db_game)
            db.commit()
            db.refresh(participants[0])
            db.refresh(booking)
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=build_game_conflict_detail(exc),
            ) from exc

        return GameJoinRead(
            status="joined",
            message="You joined this game.",
            participant_id=participants[0].id,
            booking_id=booking.id,
        )

    if not db_game.waitlist_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough spots are available for this join.",
        )

    booking = build_booking(
        db_game,
        joining_user.id,
        party_size,
        now,
        is_confirmed=False,
    )
    waitlist_entry = build_waitlist_entry_for_join(
        db,
        db_game,
        booking,
        joining_user,
        join_request,
        now,
    )
    participants = build_booking_participants(
        db_game,
        booking,
        joining_user,
        display_name,
        guest_count,
        now,
        participant_status="waitlisted",
        first_roster_order=None,
    )
    try:
        db.add(booking)
        db.add(waitlist_entry)
        db.add_all(participants)
        db.add(db_game)
        db.commit()
        db.refresh(participants[0])
        db.refresh(booking)
        db.refresh(waitlist_entry)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return GameJoinRead(
        status="waitlisted",
        message="You joined the waitlist.",
        participant_id=participants[0].id,
        booking_id=booking.id,
        waitlist_entry_id=waitlist_entry.id,
    )


def leave_game_roster_workflow(
    db: Session,
    game_id: uuid.UUID,
    leaving_user: User,
    relief_choice: str | None = None,
) -> GameLeaveRead:
    db_game = get_locked_game_or_404(db, game_id)

    is_official_host = (
        db_game.game_type == "official" and db_game.host_user_id == leaving_user.id
    )
    if db_game.host_user_id == leaving_user.id and not is_official_host:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hosts cannot leave their own game from the player flow.",
        )

    participant = get_existing_active_participant(db, db_game.id, leaving_user.id)
    if participant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You are not currently joined to this game.",
        )

    now = datetime.now(UTC)
    require_roster_window_open(
        db_game, now, "Attendance changes are closed for this game."
    )
    refundable = is_refund_eligible(db_game.starts_at, now)
    app_payment_required = game_requires_app_player_payment(db_game)
    app_refund_eligible = refundable and app_payment_required
    was_waitlisted = participant.participant_status == "waitlisted"

    booking = (
        db.get(Booking, participant.booking_id) if participant.booking_id else None
    )
    participants_to_cancel = [participant]
    if booking is not None:
        participants_to_cancel = list(
            db.scalars(
                select(GameParticipant).where(
                    GameParticipant.game_id == db_game.id,
                    GameParticipant.booking_id == booking.id,
                    GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
                )
            ).all()
        )
    returns_value = cancellation_returns_value(
        db,
        booking,
        participants_to_cancel,
        is_on_time_paid_cancellation=app_refund_eligible and not was_waitlisted,
    )
    if returns_value:
        relief_choice = require_relief_choice(relief_choice)

    waitlist_entry = get_existing_active_waitlist_entry(db, db_game.id, leaving_user.id)
    if waitlist_entry is not None:
        waitlist_entry.waitlist_status = "cancelled"
        waitlist_entry.cancelled_at = now
        waitlist_entry.updated_at = now
        db.add(waitlist_entry)

    leave_reason = (
        "waitlist_cancelled"
        if was_waitlisted
        else "player_cancelled_on_time"
        if refundable
        else "player_cancelled_late"
    )
    for booking_participant in participants_to_cancel:
        old_participant_status = booking_participant.participant_status
        old_attendance_status = booking_participant.attendance_status
        booking_participant.cancelled_at = now
        booking_participant.updated_at = now
        booking_participant.cancellation_type = (
            "on_time" if refundable or was_waitlisted else "late"
        )
        booking_participant.participant_status = (
            "cancelled" if refundable or was_waitlisted else "late_cancelled"
        )
        booking_participant.attendance_status = "not_applicable"
        db.add(booking_participant)
        add_participant_status_history_if_changed(
            db,
            booking_participant,
            old_participant_status=old_participant_status,
            old_attendance_status=old_attendance_status,
            reason=leave_reason,
            changed_by_user_id=leaving_user.id,
            change_source="user",
        )

    returned = CancellationReturn(refunded_cents=0, credited_cents=0)
    if returns_value:
        returned = return_cancelled_places_value(
            db,
            game=db_game,
            booking=booking,
            cancelled_participants=participants_to_cancel,
            relief_choice=relief_choice,
            player=leaving_user,
            now=now,
        )

    if booking is not None:
        old_booking_status = booking.booking_status
        old_payment_status = booking.payment_status
        old_reservation_status = booking.reservation_status
        booking.booking_status = "cancelled"
        booking.reservation_status = "not_required" if was_waitlisted else "released"
        booking.expires_at = None
        # A refund shows on the booking only once Stripe completes it.
        if returned.credited_cents > 0 and returned.refunded_cents == 0:
            booking.payment_status = "credit_restored"
        booking.cancelled_at = now
        booking.cancelled_by_user_id = leaving_user.id
        booking.cancel_reason = leave_reason
        booking.updated_at = now
        db.add(booking)
        add_booking_status_history_if_changed(
            db,
            booking,
            old_booking_status=old_booking_status,
            old_payment_status=old_payment_status,
            old_reservation_status=old_reservation_status,
            reason=leave_reason,
            changed_by_user_id=leaving_user.id,
            change_source="user",
        )

    # An official host leaving gives up the host designation in the same change
    # (Official Game Manage, Section 3.4); the game continues without a host.
    if is_official_host:
        db_game.host_user_id = None
    db_game.updated_at = now
    if not was_waitlisted:
        db.flush()
        promote_waitlist_entries(db, db_game, now)

    try:
        db.add(db_game)
        db.commit()
        db.refresh(participant)
        if booking is not None:
            db.refresh(booking)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    if was_waitlisted:
        message = "You left the waitlist."
    elif returned.total_cents > 0:
        message = f"You left the game. {describe_cancellation_return(returned)}"
    elif app_payment_required and not refundable:
        message = "You left the game. This is within 24 hours, so no refund is due."
    else:
        message = "You left the game."

    return GameLeaveRead(
        status="left_waitlist" if was_waitlisted else "left_game",
        message=message,
        refund_eligible=returned.total_cents > 0,
        participant_id=participant.id,
        booking_id=booking.id if booking is not None else None,
    )


def add_booking_game_guests_workflow(
    db: Session,
    game_id: uuid.UUID,
    guest_request: GameGuestAddCreate,
    acting_user: User,
) -> GameGuestAddRead:
    db_game = get_locked_game_or_404(db, game_id)

    if db_game.game_status not in JOINABLE_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only published active games can add guests.",
        )
    require_community_game_joining_open(db_game)

    now = datetime.now(UTC)
    require_roster_window_open(
        db_game, now, "Attendance changes are closed for this game."
    )

    # The legacy direct mutation records a demo payment. Paid official guest
    # additions must go through the real checkout charge and credit flow.
    if game_requires_app_player_payment(db_game):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Guest additions for this game are temporarily unavailable.",
        )

    if guest_request.guest_count <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="guest_count must be greater than 0.",
        )

    participant = get_existing_active_participant(db, db_game.id, acting_user.id)
    if participant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You are not currently joined to this game.",
        )

    if (
        participant.participant_status != "confirmed"
        or participant.participant_type != "registered_user"
        or participant.booking_id is None
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only confirmed players can add guests.",
        )

    booking = db.get(Booking, participant.booking_id)
    if booking is None or booking.booking_status not in {
        "confirmed",
        "partially_cancelled",
    }:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your booking is not eligible for guest changes.",
        )

    booking_participants = get_booking_participants(
        db, db_game.id, booking.id, ACTIVE_JOIN_STATUSES
    )
    current_guest_count = sum(
        booking_participant.participant_type == "guest"
        for booking_participant in booking_participants
    )
    max_guests = db_game.max_guests_per_booking if db_game.allow_guests else 0
    if current_guest_count + guest_request.guest_count > max_guests:
        detail = (
            "This game does not allow guests."
            if max_guests == 0
            else f"This game allows up to {max_guests} guests."
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

    roster_count = count_roster_players(db, db_game.id, now=now)
    if guest_request.guest_count > max(db_game.total_spots - roster_count, 0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough spots are available for guests.",
        )

    added_guests = build_added_booking_guest_participants(
        db_game,
        booking,
        acting_user.id,
        get_user_display_name(acting_user),
        guest_request.guest_count,
        current_guest_count,
        now,
        get_next_roster_order(db, db_game.id),
    )
    booking_id = booking.id
    booking.participant_count += len(added_guests)
    booking.subtotal_cents = db_game.price_per_player_cents * booking.participant_count
    booking.total_cents = (
        booking.subtotal_cents + booking.platform_fee_cents - booking.discount_cents
    )
    booking.booking_status = "confirmed"
    booking.reservation_status = "confirmed"
    booking.expires_at = None
    booking.payment_status = "not_required"
    booking.updated_at = now
    db_game.updated_at = now

    db.add_all(added_guests)
    db.add(booking)
    db.flush()
    sync_game_capacity_status(db, db_game)

    try:
        db.add(db_game)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return GameGuestAddRead(
        status="guests_added",
        message="Guests added to your booking.",
        added_count=len(added_guests),
        booking_id=booking_id,
    )


def add_host_game_guests_workflow(
    db: Session,
    game_id: uuid.UUID,
    guest_request: GameGuestAddCreate,
    acting_user: User,
) -> GameGuestAddRead:
    db_game = get_locked_game_or_404(db, game_id)

    if db_game.host_user_id != acting_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the game host can add host guests.",
        )

    if db_game.game_status not in HOST_EDITABLE_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only published active games can be updated.",
        )
    require_community_game_joining_open(db_game)

    now = datetime.now(UTC)
    require_roster_window_open(
        db_game, now, "Attendance changes are closed for this game."
    )

    if guest_request.guest_count < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="guest_count must be greater than or equal to 0.",
        )

    guest_count = guest_request.guest_count
    if guest_count <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="guest_count must be greater than 0.",
        )

    current_host_guest_count = (
        db.scalar(
            select(func.count())
            .select_from(GameParticipant)
            .where(
                GameParticipant.game_id == db_game.id,
                GameParticipant.guest_of_user_id == acting_user.id,
                GameParticipant.participant_type == "guest",
                GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
            )
        )
        or 0
    )
    max_guests = db_game.host_guest_max if db_game.allow_guests else 0
    if current_host_guest_count + guest_count > max_guests:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"This game allows up to {max_guests} host guests.",
        )

    roster_count = count_roster_players(db, db_game.id, now=now)
    if guest_count > max(db_game.total_spots - roster_count, 0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough spots are available for host guests.",
        )

    guests = build_host_guest_participants(
        db_game,
        acting_user.id,
        get_user_display_name(acting_user),
        guest_count,
        now,
        get_next_roster_order(db, db_game.id),
    )
    db.add_all(guests)
    db.flush()
    sync_game_capacity_status(db, db_game)
    db_game.updated_at = now

    try:
        db.add(db_game)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return GameGuestAddRead(
        status="guests_added",
        message="Host guests added.",
        added_count=len(guests),
    )


def remove_game_guests_workflow(
    db: Session,
    game_id: uuid.UUID,
    guest_request: GameGuestRemoveCreate,
    acting_user: User,
) -> GameGuestRemoveRead:
    db_game = get_locked_game_or_404(db, game_id)

    if guest_request.remove_count <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="remove_count must be greater than 0.",
        )

    if db_game.game_status not in JOINABLE_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only published active games can update guests.",
        )
    require_community_game_joining_open(db_game)

    participant = get_existing_active_participant(db, db_game.id, acting_user.id)
    if participant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You are not currently joined to this game.",
        )

    now = datetime.now(UTC)
    require_roster_window_open(
        db_game, now, "Attendance changes are closed for this game."
    )
    refundable = is_refund_eligible(db_game.starts_at, now)
    app_payment_required = game_requires_app_player_payment(db_game)
    was_waitlisted = participant.participant_status == "waitlisted"
    booking = (
        db.get(Booking, participant.booking_id) if participant.booking_id else None
    )

    if booking is not None:
        booking_participants = get_booking_participants(
            db, db_game.id, booking.id, ACTIVE_JOIN_STATUSES
        )
        guests = [
            booking_participant
            for booking_participant in booking_participants
            if booking_participant.participant_type == "guest"
        ]
    else:
        guests = list(
            db.scalars(
                select(GameParticipant)
                .where(
                    GameParticipant.game_id == db_game.id,
                    GameParticipant.guest_of_user_id == acting_user.id,
                    GameParticipant.participant_type == "guest",
                    GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
                )
                .order_by(
                    GameParticipant.roster_order.desc().nulls_last(),
                    GameParticipant.joined_at.desc(),
                )
            ).all()
        )
        booking_participants = [participant, *guests]

    if len(guests) < guest_request.remove_count:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You do not have that many guests to remove.",
        )

    guests_to_remove = guests[: guest_request.remove_count]
    removed_guest_ids = {guest.id for guest in guests_to_remove}
    returns_value = cancellation_returns_value(
        db,
        booking,
        guests_to_remove,
        is_on_time_paid_cancellation=(
            refundable and app_payment_required and not was_waitlisted
        ),
    )
    relief_choice = (
        require_relief_choice(guest_request.relief_choice) if returns_value else None
    )

    guest_removal_reason = (
        "guests_removed_on_time"
        if refundable or was_waitlisted
        else "guests_removed_late"
    )
    for guest in guests_to_remove:
        old_participant_status = guest.participant_status
        old_attendance_status = guest.attendance_status
        guest.cancelled_at = now
        guest.updated_at = now
        guest.cancellation_type = "on_time" if refundable or was_waitlisted else "late"
        guest.participant_status = (
            "cancelled" if refundable or was_waitlisted else "late_cancelled"
        )
        guest.attendance_status = "not_applicable"
        db.add(guest)
        add_participant_status_history_if_changed(
            db,
            guest,
            old_participant_status=old_participant_status,
            old_attendance_status=old_attendance_status,
            reason=guest_removal_reason,
            changed_by_user_id=acting_user.id,
            change_source="user",
        )

    if booking is not None:
        old_booking_status = booking.booking_status
        old_payment_status = booking.payment_status
        old_reservation_status = booking.reservation_status
        remaining_participants = [
            booking_participant
            for booking_participant in booking_participants
            if booking_participant.id not in removed_guest_ids
        ]
        booking.participant_count = len(remaining_participants)
        if was_waitlisted:
            booking.subtotal_cents = db_game.price_per_player_cents * len(
                remaining_participants
            )
        else:
            # A confirmed booking keeps each remaining place at its booked price.
            booking.subtotal_cents = sum(
                booking_participant.price_cents
                for booking_participant in remaining_participants
            )
        # Credit applied at checkout can exceed what the remaining places cost.
        booking.discount_cents = min(
            booking.discount_cents,
            booking.subtotal_cents + booking.platform_fee_cents,
        )
        booking.total_cents = (
            booking.subtotal_cents + booking.platform_fee_cents - booking.discount_cents
        )
        if was_waitlisted:
            booking.booking_status = "waitlisted"
            booking.reservation_status = "not_required"
            booking.expires_at = None
            booking.payment_status = (
                "unpaid" if app_payment_required else "not_required"
            )
        else:
            booking.booking_status = "partially_cancelled"
            booking.reservation_status = "confirmed"
            booking.expires_at = None
        booking.updated_at = now
        db.add(booking)
        add_booking_status_history_if_changed(
            db,
            booking,
            old_booking_status=old_booking_status,
            old_payment_status=old_payment_status,
            old_reservation_status=old_reservation_status,
            reason=guest_removal_reason,
            changed_by_user_id=acting_user.id,
            change_source="user",
        )

        waitlist_entry = get_existing_active_waitlist_entry(
            db, db_game.id, acting_user.id
        )
        if waitlist_entry is not None:
            waitlist_entry.party_size = booking.participant_count
            waitlist_entry.updated_at = now
            db.add(waitlist_entry)

    returned = CancellationReturn(refunded_cents=0, credited_cents=0)
    if returns_value:
        returned = return_cancelled_places_value(
            db,
            game=db_game,
            booking=booking,
            cancelled_participants=guests_to_remove,
            relief_choice=relief_choice,
            player=acting_user,
            now=now,
        )

    db_game.updated_at = now
    db.flush()
    promote_waitlist_entries(db, db_game, now)

    try:
        db.add(db_game)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc

    return GameGuestRemoveRead(
        status="guests_removed",
        message=(
            f"Guest attendance updated. {describe_cancellation_return(returned)}"
            if returned.total_cents > 0
            else "Guest attendance updated."
        ),
        removed_count=len(guests_to_remove),
        booking_id=booking.id if booking is not None else None,
    )
