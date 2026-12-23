import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import case, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models import (
    Booking,
    Game,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    Payment,
    User,
)
from backend.schemas.admin_official_game_schema import (
    AdminOfficialGameHostAssign,
    AdminOfficialGameHostRemove,
    AdminOfficialGamePlayerAdd,
    AdminOfficialGameUserSearchEligibilityRead,
    AdminOfficialGameUserSearchHostEligibilityRead,
    AdminOfficialGameUserSearchRead,
    AdminOfficialGameUserSearchResultRead,
)
from backend.services.admin_action_service import record_admin_action
from backend.services.booking_paid_value_service import (
    OFFICIAL_HOST_ASSIGNMENT_CREDIT_REASON,
    booking_returnable_cents,
)
from backend.services.game_credit_service import release_reserved_game_credits
from backend.services.game_participant_rules import (
    ACTIVE_ROSTER_PARTICIPANT_STATUSES,
    OFFICIAL_ROSTER_PARTICIPANT_TYPES,
)
from backend.services.game_rules import (
    ACTIVE_JOIN_STATUSES,
    OPEN_GAME_STATUSES,
    build_game_conflict_detail,
    ensure_timezone,
    require_game_not_started,
)
from backend.services.game_service import (
    count_roster_players,
    get_next_roster_order,
    lock_host_and_require_no_overlap,
    sync_game_capacity_status,
)
from backend.services.official_game_notification_service import (
    create_official_game_host_assigned_notification,
    create_official_game_host_removed_notification,
    create_official_game_player_added_notification,
)
from backend.services.official_game_service import (
    clean_required_text,
    get_official_game_or_404,
)
from backend.services.payment_rules import PENDING_PAYMENT_STATUSES
from backend.services.status_history_service import (
    add_booking_status_history_if_changed,
    add_participant_status_history_if_changed,
)
from backend.services.user_service import get_user_display_name

ADMIN_REMOVABLE_PLAYER_STATUSES = ACTIVE_ROSTER_PARTICIPANT_STATUSES
OFFICIAL_HOST_PARTICIPANT_TYPES = OFFICIAL_ROSTER_PARTICIPANT_TYPES
IMMEDIATE_REMOVAL_PAYMENT_STATUSES = {
    "requires_payment_method",
    "requires_action",
    "failed",
    "canceled",
}
USER_SEARCH_MAX_TERMS = 5


def get_active_user_or_404(
    db: Session,
    user_id: uuid.UUID,
    detail: str,
    *,
    for_update: bool = False,
) -> User:
    statement = select(User).where(User.id == user_id)
    if for_update:
        statement = statement.with_for_update()
    user = db.scalar(statement)

    if user is None or user.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)

    if user.account_status != "active":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User account is not active.",
        )

    return user


def get_active_participant_for_user(
    db: Session,
    *,
    game_id: uuid.UUID,
    user_id: uuid.UUID,
) -> GameParticipant | None:
    return db.scalars(
        select(GameParticipant)
        .where(
            GameParticipant.game_id == game_id,
            GameParticipant.user_id == user_id,
            GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
        )
        .limit(1)
    ).first()


def list_active_participants_for_user(
    db: Session,
    *,
    game_id: uuid.UUID,
    user_id: uuid.UUID,
) -> list[GameParticipant]:
    return list(
        db.scalars(
            select(GameParticipant)
            .where(
                GameParticipant.game_id == game_id,
                GameParticipant.user_id == user_id,
                GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
            )
            .order_by(GameParticipant.joined_at.asc())
        ).all()
    )


def get_official_host_roster_participant(
    db: Session,
    *,
    game_id: uuid.UUID,
    user_id: uuid.UUID,
) -> GameParticipant:
    participants = list_active_participants_for_user(
        db,
        game_id=game_id,
        user_id=user_id,
    )

    if len(participants) != 1:
        detail = (
            "Selected host must already be a confirmed roster player for this game."
        )
        if len(participants) > 1:
            detail = "Selected host has multiple active roster rows for this game."
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)

    participant = participants[0]
    if (
        participant.participant_status != "confirmed"
        or participant.participant_type not in OFFICIAL_HOST_PARTICIPANT_TYPES
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Selected host must be a confirmed roster player for this game.",
        )
    return participant


def host_credit_key(participant_id: uuid.UUID) -> str:
    return f"{OFFICIAL_HOST_ASSIGNMENT_CREDIT_REASON}:{participant_id}"


def official_host_credit_cents(
    db: Session, *, participant: GameParticipant, booking: Booking | None
) -> int:
    """The game credit a confirmed paid spot earns when its player becomes host.

    Host search offers it and the assignment issues it, so both use this
    amount: the spot's booked price, up to what its booking paid and has not
    had back, once per spot.
    """
    if participant.price_cents <= 0 or booking is None:
        return 0
    already_credited = db.scalar(
        select(GameCredit.id).where(
            GameCredit.idempotency_key == host_credit_key(participant.id)
        )
    )
    if already_credited is not None:
        return 0
    return max(min(participant.price_cents, booking_returnable_cents(db, booking)), 0)


def build_official_host_credit(
    db: Session, *, participant: GameParticipant, admin_user: User, now: datetime
) -> GameCredit | None:
    """Build the one credit for this confirmed paid spot, inside the assignment."""
    if participant.price_cents <= 0:
        return None

    booking = (
        db.get(Booking, participant.booking_id, with_for_update=True)
        if participant.booking_id is not None
        else None
    )
    if (
        booking is None
        or booking.game_id != participant.game_id
        or booking.buyer_user_id != participant.user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The player's paid spot has no matching booking.",
        )

    amount_cents = official_host_credit_cents(
        db, participant=participant, booking=booking
    )
    if amount_cents <= 0:
        return None

    return GameCredit(
        id=uuid.uuid4(),
        user_id=booking.buyer_user_id,
        amount_cents=amount_cents,
        available_cents=amount_cents,
        currency=booking.currency,
        credit_status="active",
        credit_reason=OFFICIAL_HOST_ASSIGNMENT_CREDIT_REASON,
        source_game_id=booking.game_id,
        source_booking_id=booking.id,
        issued_by_user_id=admin_user.id,
        idempotency_key=host_credit_key(participant.id),
        created_at=now,
        updated_at=now,
    )


def require_official_host_change_allowed(game: Game, *, action: str) -> None:
    if game.game_status not in OPEN_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Host can only be {action} for published active official games.",
        )

    require_game_not_started(
        game,
        datetime.now(UTC),
        f"Host can only be {action} before the game starts.",
        status_code=status.HTTP_409_CONFLICT,
    )


def escape_like_search_term(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def normalize_user_search_terms(query: str) -> list[str]:
    return [
        term for term in query.strip().split()[:USER_SEARCH_MAX_TERMS] if len(term) >= 3
    ]


def user_search_condition(term: str):
    pattern = f"%{escape_like_search_term(term)}%"
    return or_(
        User.email.ilike(pattern, escape="\\"),
        User.first_name.ilike(pattern, escape="\\"),
        User.last_name.ilike(pattern, escape="\\"),
    )


def get_add_player_eligibility_reason(
    *,
    game: Game,
    user: User,
    active_participant_user_ids: set[uuid.UUID],
    roster_count: int,
    now: datetime,
) -> str | None:
    if game.game_status not in OPEN_GAME_STATUSES:
        return "game_not_addable"

    if now >= ensure_timezone(game.starts_at):
        return "game_started"

    if user.account_status != "active":
        return "inactive_user"

    if game.host_user_id == user.id:
        return "current_host"

    if user.id in active_participant_user_ids:
        return "already_on_roster"

    if roster_count >= game.total_spots:
        return "game_full"

    return None


def get_host_eligibility_reason(
    *,
    game: Game,
    user: User,
    roster_spot: GameParticipant | None,
    roster_count: int,
    overlapping_host_user_ids: set[uuid.UUID],
    now: datetime,
) -> str | None:
    """Why a user cannot become this game's host, or None (Section 3.4)."""
    if game.game_status not in OPEN_GAME_STATUSES:
        return "game_not_changeable"

    if now >= ensure_timezone(game.starts_at):
        return "game_started"

    if user.account_status != "active":
        return "inactive_user"

    if game.host_user_id == user.id:
        return "current_host"

    if roster_spot is None:
        if roster_count >= game.total_spots:
            return "game_full"
    elif (
        roster_spot.participant_status != "confirmed"
        or roster_spot.participant_type not in OFFICIAL_HOST_PARTICIPANT_TYPES
    ):
        return "spot_not_confirmed"
    if user.id in overlapping_host_user_ids:
        return "overlapping_hosted_game"

    return None


def build_user_search_result(
    *,
    game: Game,
    user: User,
    roster_spots_by_user_id: dict[uuid.UUID, GameParticipant],
    roster_count: int,
    overlapping_host_user_ids: set[uuid.UUID],
    creditable_spot_ids: set[uuid.UUID],
    now: datetime,
) -> AdminOfficialGameUserSearchResultRead:
    reason = get_add_player_eligibility_reason(
        game=game,
        user=user,
        active_participant_user_ids=set(roster_spots_by_user_id),
        roster_count=roster_count,
        now=now,
    )
    roster_spot = roster_spots_by_user_id.get(user.id)
    host_reason = get_host_eligibility_reason(
        game=game,
        user=user,
        roster_spot=roster_spot,
        roster_count=roster_count,
        overlapping_host_user_ids=overlapping_host_user_ids,
        now=now,
    )
    return AdminOfficialGameUserSearchResultRead(
        user_id=user.id,
        display_name=get_user_display_name(user, fallback="User"),
        email=user.email,
        status=user.account_status,
        eligibility=AdminOfficialGameUserSearchEligibilityRead(
            can_add=reason is None,
            reason=reason,
        ),
        host_eligibility=AdminOfficialGameUserSearchHostEligibilityRead(
            can_assign=host_reason is None,
            reason=host_reason,
            credit_paid_spot=(
                host_reason is None
                and roster_spot is not None
                and roster_spot.id in creditable_spot_ids
            ),
        ),
    )


def search_official_game_add_player_users(
    db: Session,
    *,
    game_id: uuid.UUID,
    query: str,
    limit: int,
) -> AdminOfficialGameUserSearchRead:
    game = get_official_game_or_404(db, game_id)
    terms = normalize_user_search_terms(query)
    if not terms:
        return AdminOfficialGameUserSearchRead()

    statement = (
        select(User)
        .where(
            User.deleted_at.is_(None),
            *(user_search_condition(term) for term in terms),
        )
        .order_by(
            case((User.account_status == "active", 0), else_=1),
            User.last_name.asc().nulls_last(),
            User.first_name.asc().nulls_last(),
            User.email.asc().nulls_last(),
            User.id.asc(),
        )
        .limit(limit)
    )
    users = list(db.scalars(statement).all())
    if not users:
        return AdminOfficialGameUserSearchRead()

    user_ids = [user.id for user in users]
    roster_spots_by_user_id = {
        participant.user_id: participant
        for participant in db.scalars(
            select(GameParticipant).where(
                GameParticipant.game_id == game.id,
                GameParticipant.user_id.in_(user_ids),
                GameParticipant.participant_status.in_(ACTIVE_JOIN_STATUSES),
            )
        ).all()
    }
    creditable_spot_ids = {
        spot.id
        for spot in roster_spots_by_user_id.values()
        if official_host_credit_cents(
            db,
            participant=spot,
            booking=(
                db.get(Booking, spot.booking_id)
                if spot.booking_id is not None
                else None
            ),
        )
        > 0
    }
    overlapping_host_user_ids = set(
        db.scalars(
            select(Game.host_user_id).where(
                Game.host_user_id.in_(user_ids),
                Game.id != game.id,
                Game.game_type == "official",
                Game.game_status.in_(OPEN_GAME_STATUSES),
                Game.deleted_at.is_(None),
                Game.starts_at < game.ends_at,
                Game.ends_at > game.starts_at,
            )
        ).all()
    )
    now = datetime.now(UTC)
    roster_count = count_roster_players(db, game.id, now=now)

    return AdminOfficialGameUserSearchRead(
        results=[
            build_user_search_result(
                game=game,
                user=user,
                roster_spots_by_user_id=roster_spots_by_user_id,
                roster_count=roster_count,
                overlapping_host_user_ids=overlapping_host_user_ids,
                creditable_spot_ids=creditable_spot_ids,
                now=now,
            )
            for user in users
        ]
    )


def add_official_game_player(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    add_request: AdminOfficialGamePlayerAdd,
) -> GameParticipant:
    game = get_official_game_or_404(db, game_id, for_update=True)
    if game.game_status not in OPEN_GAME_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Players can only be added to published active official games.",
        )

    now = datetime.now(UTC)
    require_game_not_started(
        game,
        now,
        "Players can only be added before the game starts.",
        status_code=status.HTTP_409_CONFLICT,
    )

    player = get_active_user_or_404(db, add_request.user_id, "Player not found.")
    participant = create_admin_added_player(
        db,
        game=game,
        player=player,
        admin_user=admin_user,
        reason=add_request.reason,
        now=now,
    )

    try:
        db.commit()
        db.refresh(participant)
        return participant
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc


def create_admin_added_player(
    db: Session,
    *,
    game: Game,
    player: User,
    admin_user: User,
    reason: str | None,
    now: datetime,
) -> GameParticipant:
    """Confirm a user on the roster with a free spot (Section 3.3).

    The caller has locked the game and owns the transaction.
    """
    if game.host_user_id == player.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The game host is already on the roster.",
        )

    existing_participant = get_active_participant_for_user(
        db,
        game_id=game.id,
        user_id=player.id,
    )
    if existing_participant is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Selected user already has an active roster row for this game.",
        )

    if count_roster_players(db, game.id, now=now) >= game.total_spots:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot add player because the game is already full.",
        )

    booking = Booking(
        id=uuid.uuid4(),
        game_id=game.id,
        buyer_user_id=player.id,
        booking_status="confirmed",
        payment_status="not_required",
        reservation_status="confirmed",
        participant_count=1,
        subtotal_cents=game.price_per_player_cents,
        platform_fee_cents=0,
        discount_cents=game.price_per_player_cents,
        total_cents=0,
        currency=game.currency,
        price_per_player_snapshot_cents=game.price_per_player_cents,
        platform_fee_snapshot_cents=0,
        booked_at=now,
        expires_at=None,
    )
    participant = GameParticipant(
        id=uuid.uuid4(),
        game_id=game.id,
        booking_id=booking.id,
        participant_type="admin_added",
        user_id=player.id,
        display_name_snapshot=get_user_display_name(player, fallback="Player"),
        participant_status="confirmed",
        attendance_status="unknown",
        cancellation_type="none",
        price_cents=0,
        currency=game.currency,
        roster_order=get_next_roster_order(db, game.id),
        joined_at=now,
        confirmed_at=now,
    )

    db.add(booking)
    db.add(participant)
    db.flush()

    add_booking_status_history_if_changed(
        db,
        booking,
        old_booking_status=None,
        old_payment_status=None,
        changed_by_user_id=admin_user.id,
        change_source="admin",
        reason=reason or "Admin added player with waived payment.",
    )
    add_participant_status_history_if_changed(
        db,
        participant,
        old_participant_status=None,
        old_attendance_status=None,
        changed_by_user_id=admin_user.id,
        change_source="admin",
        reason=reason or "Admin added player with waived payment.",
    )

    sync_game_capacity_status(db, game)
    game.updated_at = now
    db.add(game)

    record_admin_action(
        db,
        admin_user_id=admin_user.id,
        action_type="admin_add_player",
        outcome="succeeded",
        target_game_id=game.id,
        target_user_id=player.id,
        target_booking_id=booking.id,
        target_participant_id=participant.id,
        reason=reason,
        metadata={
            "payment_handling": "waived",
            "game_price_per_player_cents": game.price_per_player_cents,
            "booking_total_cents": booking.total_cents,
            "discount_cents": booking.discount_cents,
            "created_payment": False,
        },
    )
    create_official_game_player_added_notification(
        db,
        game=game,
        participant=participant,
        admin_user=admin_user,
        now=now,
    )

    return participant


def assign_official_game_host(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    host_request: AdminOfficialGameHostAssign,
) -> Game:
    # Lock the game before the person, the same order a game-time edit uses.
    game = get_official_game_or_404(db, game_id, for_update=True)
    host = get_active_user_or_404(
        db,
        host_request.host_user_id,
        "Host not found.",
        for_update=True,
    )
    require_official_host_change_allowed(game, action="assigned")

    if game.host_user_id == host.id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This person is already the host of this game.",
        )

    lock_host_and_require_no_overlap(
        db,
        game=game,
        host_user_id=host.id,
        starts_at=game.starts_at,
        ends_at=game.ends_at,
    )
    try:
        now = datetime.now(UTC)
        if (
            get_active_participant_for_user(db, game_id=game.id, user_id=host.id)
            is None
        ):
            # A user not on the roster is added with a free spot and made host in
            # the same change (Section 3.4).
            host_participant = create_admin_added_player(
                db,
                game=game,
                player=host,
                admin_user=admin_user,
                reason=host_request.reason,
                now=now,
            )
        else:
            host_participant = get_official_host_roster_participant(
                db,
                game_id=game.id,
                user_id=host.id,
            )

        old_host_user_id = game.host_user_id
        old_host_participant = None
        if old_host_user_id is not None:
            old_host_participant = get_active_participant_for_user(
                db,
                game_id=game.id,
                user_id=old_host_user_id,
            )

        credit = build_official_host_credit(
            db, participant=host_participant, admin_user=admin_user, now=now
        )
        if credit is not None:
            db.add(credit)
            db.flush()

        game.host_user_id = host.id
        game.updated_at = now
        db.add(game)

        metadata: dict[str, Any] = {
            "before": {
                "host_user_id": old_host_user_id,
                "host_participant_id": (
                    old_host_participant.id
                    if old_host_participant is not None
                    else None
                ),
                "host_participant_type": (
                    old_host_participant.participant_type
                    if old_host_participant is not None
                    else None
                ),
            },
            "after": {
                "host_user_id": host.id,
                "host_participant_id": host_participant.id,
                "host_participant_type": host_participant.participant_type,
            },
        }

        record_admin_action(
            db,
            admin_user_id=admin_user.id,
            action_type="assign_official_host",
            outcome="succeeded",
            target_game_id=game.id,
            target_user_id=host.id,
            target_participant_id=host_participant.id,
            target_game_credit_id=credit.id if credit else None,
            reason=host_request.reason,
            metadata=metadata,
        )
        if old_host_user_id is not None:
            create_official_game_host_removed_notification(
                db,
                game=game,
                removed_host_user_id=old_host_user_id,
                removed_host_participant=old_host_participant,
                admin_user=admin_user,
                now=now,
            )
        create_official_game_host_assigned_notification(
            db,
            game=game,
            host_participant=host_participant,
            admin_user=admin_user,
            now=now,
        )

        db.commit()
        db.refresh(game)
        return game
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc


def remove_official_game_host(
    db: Session,
    *,
    admin_user: User,
    game_id: uuid.UUID,
    remove_request: AdminOfficialGameHostRemove,
) -> Game:
    reason = clean_required_text(remove_request.reason or "", "reason")
    game = get_official_game_or_404(db, game_id, for_update=True)
    require_official_host_change_allowed(game, action="removed")

    if game.host_user_id is None:
        return game

    old_host_user_id = game.host_user_id
    old_host_participant = get_active_participant_for_user(
        db,
        game_id=game.id,
        user_id=old_host_user_id,
    )

    now = datetime.now(UTC)
    game.host_user_id = None
    game.updated_at = now
    db.add(game)

    record_admin_action(
        db,
        admin_user_id=admin_user.id,
        action_type="remove_official_host",
        outcome="succeeded",
        target_game_id=game.id,
        target_user_id=old_host_user_id,
        target_participant_id=(
            old_host_participant.id if old_host_participant is not None else None
        ),
        reason=reason,
        metadata={
            "before": {
                "host_user_id": old_host_user_id,
                "host_participant_id": (
                    old_host_participant.id
                    if old_host_participant is not None
                    else None
                ),
                "host_participant_type": (
                    old_host_participant.participant_type
                    if old_host_participant is not None
                    else None
                ),
            },
            "after": {
                "host_user_id": None,
                "host_participant_id": None,
                "host_participant_type": None,
            },
        },
    )
    create_official_game_host_removed_notification(
        db,
        game=game,
        removed_host_user_id=old_host_user_id,
        removed_host_participant=old_host_participant,
        admin_user=admin_user,
        now=now,
    )

    try:
        db.commit()
        db.refresh(game)
        return game
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=build_game_conflict_detail(exc),
        ) from exc


def mark_admin_removed_participant(
    db: Session,
    *,
    participant: GameParticipant,
    admin_user_id: uuid.UUID,
    reason: str | None,
    now: datetime,
) -> None:
    old_participant_status = participant.participant_status
    old_attendance_status = participant.attendance_status
    participant.participant_status = "removed"
    participant.cancellation_type = "admin_cancelled"
    participant.attendance_status = "not_applicable"
    participant.cancelled_at = participant.cancelled_at or now
    participant.updated_at = now
    db.add(participant)
    add_participant_status_history_if_changed(
        db,
        participant,
        old_participant_status=old_participant_status,
        old_attendance_status=old_attendance_status,
        changed_by_user_id=admin_user_id,
        change_source="admin",
        reason=reason or "Admin removed player from official game.",
    )


def cancel_pending_booking_payments_for_admin_removal(
    db: Session,
    *,
    booking: Booking,
    reason: str | None,
    now: datetime,
) -> list[GameCreditUsage]:
    released_usages = release_reserved_game_credits(
        db,
        booking.id,
        now=now,
        reason_code="admin_player_removed",
        user_id=booking.buyer_user_id,
    )

    pending_payments = db.scalars(
        select(Payment).where(
            Payment.booking_id == booking.id,
            Payment.payment_status.in_(PENDING_PAYMENT_STATUSES),
        )
    ).all()

    for payment in pending_payments:
        payment.payment_status = "failed"
        payment.failure_code = "admin_player_removed"
        payment.failure_message = (
            "Checkout invalidated after an admin removed the pending player."
        )
        payment.updated_at = now
        db.add(payment)
    return released_usages
