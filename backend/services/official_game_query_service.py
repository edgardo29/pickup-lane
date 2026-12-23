import uuid
from datetime import UTC, date, datetime

from fastapi import HTTPException, status
from sqlalchemy import and_, func, or_, select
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
    VenueImage,
    WaitlistEntry,
)
from backend.observability.structured_logging import emit_event
from backend.schemas.admin_official_game_schema import (
    AdminOfficialGameBookingPageRead,
    AdminOfficialGameCardRead,
    AdminOfficialGameListRead,
    AdminOfficialGameMoneyRead,
    AdminOfficialGameParticipantPageRead,
    AdminOfficialGameParticipantRead,
    AdminOfficialGameRead,
    AdminOfficialGameWaitlistPageRead,
)
from backend.schemas.booking_schema import BookingRead
from backend.schemas.waitlist_entry_schema import CurrentUserWaitlistEntryRead
from backend.services.game_service import build_capacity_holding_participant_condition
from backend.services.official_game_service import get_official_game_or_404
from backend.services.pagination_cursor import (
    CURSOR_INVALID_DETAIL,
    decode_signed_cursor,
    encode_signed_cursor,
)
from backend.services.query_pagination import (
    DEFAULT_COLLECTION_LIMIT,
    MAX_COLLECTION_LIMIT,
    bounded_collection_limit,
    bounded_collection_offset,
)
from backend.services.r2_storage_service import (
    R2ObjectReference,
    R2StorageConfigError,
    R2StorageError,
    R2StorageTarget,
    R2StorageTargetMismatchError,
    create_object_read_url,
)

OFFICIAL_GAME_LIST_BATCH_SIZE = 24
OFFICIAL_GAME_LIST_VALID_VIEWS = {
    "active",
    "full",
    "completed",
    "cancelled",
    "expired",
    "removed",
}
OFFICIAL_GAME_LIST_VIEW_STATUSES = {
    "completed": {"completed"},
    "cancelled": {"cancelled"},
    "expired": {"expired"},
    "removed": {"removed"},
}
OFFICIAL_GAME_LIST_ASCENDING_VIEWS = {"active", "full"}
OFFICIAL_GAME_LIST_ISSUE_MISSING_HOST = "missing_host"
OFFICIAL_GAME_LIST_ISSUE_MISSING_PHOTO = "missing_photo"
# Official game venues store the two-letter state code the create form offers;
# staff search a state by its name.
US_STATE_NAMES_BY_CODE = {
    "AL": "Alabama",
    "AK": "Alaska",
    "AZ": "Arizona",
    "AR": "Arkansas",
    "CA": "California",
    "CO": "Colorado",
    "CT": "Connecticut",
    "DE": "Delaware",
    "FL": "Florida",
    "GA": "Georgia",
    "HI": "Hawaii",
    "ID": "Idaho",
    "IL": "Illinois",
    "IN": "Indiana",
    "IA": "Iowa",
    "KS": "Kansas",
    "KY": "Kentucky",
    "LA": "Louisiana",
    "ME": "Maine",
    "MD": "Maryland",
    "MA": "Massachusetts",
    "MI": "Michigan",
    "MN": "Minnesota",
    "MS": "Mississippi",
    "MO": "Missouri",
    "MT": "Montana",
    "NE": "Nebraska",
    "NV": "Nevada",
    "NH": "New Hampshire",
    "NJ": "New Jersey",
    "NM": "New Mexico",
    "NY": "New York",
    "NC": "North Carolina",
    "ND": "North Dakota",
    "OH": "Ohio",
    "OK": "Oklahoma",
    "OR": "Oregon",
    "PA": "Pennsylvania",
    "RI": "Rhode Island",
    "SC": "South Carolina",
    "SD": "South Dakota",
    "TN": "Tennessee",
    "TX": "Texas",
    "UT": "Utah",
    "VT": "Vermont",
    "VA": "Virginia",
    "WA": "Washington",
    "WV": "West Virginia",
    "WI": "Wisconsin",
    "WY": "Wyoming",
    "DC": "District of Columbia",
}


def list_official_games(
    db: Session,
    *,
    viewer_user_id: uuid.UUID,
    view: str = "active",
    search: str | None = None,
    starts_on: date | None = None,
    cursor: str | None = None,
) -> AdminOfficialGameListRead:
    normalized_view = normalize_official_game_list_view(view)
    normalized_search = normalize_official_game_list_search(search)
    sort_direction = get_official_game_list_sort_direction(normalized_view)
    now = datetime.now(UTC)
    cursor_context = official_game_list_cursor_context(
        view=normalized_view,
        search=normalized_search,
        starts_on=starts_on,
        sort_direction=sort_direction,
        viewer_user_id=viewer_user_id,
    )
    cursor_payload = (
        decode_official_game_list_cursor(cursor, context=cursor_context)
        if cursor
        else None
    )

    statement = select(Game).where(
        Game.game_type == "official",
        Game.deleted_at.is_(None),
    )
    statement = apply_official_game_list_view_filter(
        statement, normalized_view, now=now
    )

    if starts_on is not None:
        statement = statement.where(Game.starts_on_local == starts_on)

    if normalized_search is not None:
        search_pattern = f"%{escape_like_search(normalized_search)}%"
        statement = statement.where(
            or_(
                Game.title.ilike(search_pattern, escape="\\"),
                Game.venue_name_snapshot.ilike(search_pattern, escape="\\"),
                Game.city_snapshot.ilike(search_pattern, escape="\\"),
                Game.state_snapshot.ilike(search_pattern, escape="\\"),
                Game.state_snapshot.in_(find_state_codes_by_name(normalized_search)),
            )
        )

    if cursor_payload is not None:
        statement = statement.where(
            build_official_game_list_cursor_filter(
                cursor_payload,
                sort_direction=sort_direction,
            )
        )

    if sort_direction == "asc":
        statement = statement.order_by(
            Game.starts_at.asc(),
            Game.created_at.asc(),
            Game.id.asc(),
        )
    else:
        statement = statement.order_by(
            Game.starts_at.desc(),
            Game.created_at.desc(),
            Game.id.desc(),
        )

    rows = list(db.scalars(statement.limit(OFFICIAL_GAME_LIST_BATCH_SIZE + 1)).all())
    page_games = rows[:OFFICIAL_GAME_LIST_BATCH_SIZE]
    has_more = len(rows) > OFFICIAL_GAME_LIST_BATCH_SIZE
    (
        booked_spots_by_game_id,
        primary_venue_image_object_key_by_venue_id,
    ) = load_official_game_list_card_data(db, page_games, now=now)

    games = [
        build_official_game_card_read(
            game,
            booked_spots=booked_spots_by_game_id.get(game.id, 0),
            primary_venue_image_object_key=primary_venue_image_object_key_by_venue_id.get(
                game.venue_id
            ),
            include_operational_issues=normalized_view in {"active", "full"},
        )
        for game in page_games
    ]

    next_cursor = None
    if has_more and page_games:
        next_cursor = encode_official_game_list_cursor(
            game=page_games[-1],
            context=cursor_context,
        )

    return AdminOfficialGameListRead(
        games=games,
        next_cursor=next_cursor,
        has_more=has_more,
        limit=OFFICIAL_GAME_LIST_BATCH_SIZE,
    )


def load_official_game_list_card_data(
    db: Session,
    games: list[Game],
    *,
    now: datetime,
) -> tuple[dict[uuid.UUID, int], dict[uuid.UUID, R2ObjectReference]]:
    if not games:
        return {}, {}

    game_ids = [game.id for game in games]
    venue_ids = {game.venue_id for game in games if game.venue_id is not None}
    booked_spots_by_game_id: dict[uuid.UUID, int] = {}
    primary_venue_image_object_key_by_venue_id: dict[uuid.UUID, R2ObjectReference] = {}

    for game_id, booked_spots in db.execute(
        select(GameParticipant.game_id, func.count(GameParticipant.id))
        .outerjoin(Booking, GameParticipant.booking_id == Booking.id)
        .where(
            GameParticipant.game_id.in_(game_ids),
            build_capacity_holding_participant_condition(now),
        )
        .group_by(GameParticipant.game_id)
    ).all():
        booked_spots_by_game_id[game_id] = int(booked_spots or 0)

    if venue_ids:
        for venue_id, provider, account_id, bucket_name, object_key in db.execute(
            select(
                VenueImage.venue_id,
                VenueImage.storage_provider,
                VenueImage.storage_account_id,
                VenueImage.storage_bucket,
                VenueImage.publication_object_key,
            )
            .where(
                VenueImage.venue_id.in_(venue_ids),
                VenueImage.image_status == "active",
                VenueImage.is_primary.is_(True),
                VenueImage.deleted_at.is_(None),
            )
            .order_by(VenueImage.venue_id.asc(), VenueImage.sort_order.asc())
        ).all():
            primary_venue_image_object_key_by_venue_id.setdefault(
                venue_id,
                R2ObjectReference(
                    target=R2StorageTarget(
                        provider=provider,
                        account_id=account_id,
                        bucket_name=bucket_name,
                    ),
                    object_key=object_key,
                ),
            )

    return booked_spots_by_game_id, primary_venue_image_object_key_by_venue_id


def build_official_game_booked_spots_subquery(now: datetime):
    """Booked spots as Browse Games counts them: confirmed plus active holds."""
    return (
        select(
            GameParticipant.game_id.label("game_id"),
            func.count(GameParticipant.id).label("booked_spots"),
        )
        .outerjoin(Booking, GameParticipant.booking_id == Booking.id)
        .where(build_capacity_holding_participant_condition(now))
        .group_by(GameParticipant.game_id)
        .subquery()
    )


def apply_official_game_list_view_filter(statement, view: str, *, now: datetime):
    if view in {"active", "full"}:
        roster_counts = build_official_game_booked_spots_subquery(now)
        booked_spots = func.coalesce(roster_counts.c.booked_spots, 0)
        statement = statement.outerjoin(
            roster_counts,
            roster_counts.c.game_id == Game.id,
        ).where(Game.game_status == "active")
        if view == "full":
            return statement.where(booked_spots >= Game.total_spots)
        return statement.where(booked_spots < Game.total_spots)

    return statement.where(Game.game_status.in_(OFFICIAL_GAME_LIST_VIEW_STATUSES[view]))


def normalize_official_game_list_view(view: str) -> str:
    normalized_view = view.strip().lower()
    if normalized_view not in OFFICIAL_GAME_LIST_VALID_VIEWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "view must be 'active', 'full', 'completed', 'cancelled', "
                "'expired', or 'removed'."
            ),
        )

    return normalized_view


def normalize_official_game_list_search(search: str | None) -> str | None:
    if search is None:
        return None

    normalized_search = search.strip()
    return normalized_search or None


def find_state_codes_by_name(search: str) -> list[str]:
    """The codes of the states whose name contains ``search``, ignoring case."""
    lowered_search = search.casefold()
    return [
        code
        for code, name in US_STATE_NAMES_BY_CODE.items()
        if lowered_search in name.casefold()
    ]


def get_official_game_list_sort_direction(view: str) -> str:
    return "asc" if view in OFFICIAL_GAME_LIST_ASCENDING_VIEWS else "desc"


def escape_like_search(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def official_game_list_cursor_context(
    *,
    view: str,
    search: str | None,
    starts_on: date | None,
    sort_direction: str,
    viewer_user_id: uuid.UUID,
) -> dict[str, str]:
    """A cursor works only for the same list, tab, search, date, order, and viewer."""
    return {
        "endpoint": "admin.official-games.list",
        "view": view,
        "search": search or "",
        "starts_on": starts_on.isoformat() if starts_on is not None else "",
        "sort": f"starts_at,created_at,id:{sort_direction}",
        "viewer_user_id": str(viewer_user_id),
    }


def encode_official_game_list_cursor(*, game: Game, context: dict[str, str]) -> str:
    return encode_signed_cursor(
        {
            "starts_at": game.starts_at.isoformat(),
            "created_at": game.created_at.isoformat(),
            "id": str(game.id),
        },
        context=context,
    )


def decode_official_game_list_cursor(
    cursor: str,
    *,
    context: dict[str, str],
) -> dict[str, object]:
    payload = decode_signed_cursor(cursor, context=context)
    if not {"starts_at", "created_at", "id"}.issubset(payload.keys()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=CURSOR_INVALID_DETAIL,
        )

    return payload


def parse_official_game_list_cursor_datetime(
    cursor_payload: dict[str, object],
    key: str,
) -> datetime:
    value = cursor_payload[key]
    if not isinstance(value, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=CURSOR_INVALID_DETAIL,
        )

    try:
        return datetime.fromisoformat(value)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=CURSOR_INVALID_DETAIL,
        ) from exc


def parse_official_game_list_cursor_uuid(
    cursor_payload: dict[str, object],
) -> uuid.UUID:
    value = cursor_payload["id"]
    if not isinstance(value, str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=CURSOR_INVALID_DETAIL,
        )

    try:
        return uuid.UUID(value)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=CURSOR_INVALID_DETAIL,
        ) from exc


def build_official_game_list_cursor_filter(
    cursor_payload: dict[str, object],
    *,
    sort_direction: str,
):
    starts_at = parse_official_game_list_cursor_datetime(cursor_payload, "starts_at")
    created_at = parse_official_game_list_cursor_datetime(cursor_payload, "created_at")
    game_id = parse_official_game_list_cursor_uuid(cursor_payload)

    if sort_direction == "asc":
        return or_(
            Game.starts_at > starts_at,
            and_(Game.starts_at == starts_at, Game.created_at > created_at),
            and_(
                Game.starts_at == starts_at,
                Game.created_at == created_at,
                Game.id > game_id,
            ),
        )

    return or_(
        Game.starts_at < starts_at,
        and_(Game.starts_at == starts_at, Game.created_at < created_at),
        and_(
            Game.starts_at == starts_at,
            Game.created_at == created_at,
            Game.id < game_id,
        ),
    )


def build_official_game_card_read(
    game: Game,
    *,
    booked_spots: int,
    primary_venue_image_object_key: R2ObjectReference | None,
    include_operational_issues: bool,
) -> AdminOfficialGameCardRead:
    primary_venue_image_url = build_primary_venue_image_url(
        primary_venue_image_object_key
    )
    has_primary_venue_image = primary_venue_image_object_key is not None
    issues: list[str] = []
    if include_operational_issues:
        if game.host_user_id is None:
            issues.append(OFFICIAL_GAME_LIST_ISSUE_MISSING_HOST)
        if not has_primary_venue_image:
            issues.append(OFFICIAL_GAME_LIST_ISSUE_MISSING_PHOTO)

    return AdminOfficialGameCardRead(
        id=game.id,
        title=game.title,
        venue_name_snapshot=game.venue_name_snapshot,
        starts_at=game.starts_at,
        ends_at=game.ends_at,
        starts_on_local=game.starts_on_local,
        timezone=game.timezone,
        city_snapshot=game.city_snapshot,
        state_snapshot=game.state_snapshot,
        format_label=game.format_label,
        game_player_group=game.game_player_group,
        environment_type=game.environment_type,
        price_per_player_cents=game.price_per_player_cents,
        currency=game.currency,
        total_spots=game.total_spots,
        booked_spots=booked_spots,
        host_user_id=game.host_user_id,
        primary_venue_image_url=primary_venue_image_url,
        issues=issues,
    )


def build_primary_venue_image_url(
    object_reference: R2ObjectReference | None,
) -> str | None:
    if object_reference is None:
        return None

    try:
        return create_object_read_url(
            target=object_reference.target,
            object_key=object_reference.object_key,
        )
    except R2StorageConfigError as exc:
        emit_event(
            "storage.operation_failed",
            "error",
            {
                "provider_kind": "r2",
                "operation": "r2.read_url.create",
                "result": "configuration_error",
                "stable_error_code": (
                    "STORAGE.TARGET_MISMATCH"
                    if isinstance(exc, R2StorageTargetMismatchError)
                    else "STORAGE.CONFIG_UNAVAILABLE"
                ),
            },
        )
        return None
    except R2StorageError:
        emit_event(
            "storage.operation_failed",
            "error",
            {
                "provider_kind": "r2",
                "operation": "r2.read_url.create",
                "result": "provider_error",
                "stable_error_code": "STORAGE.READ_URL_FAILED",
            },
        )
        return None


def build_admin_official_game_read(db: Session, game: Game) -> AdminOfficialGameRead:
    """The game for staff, with its host's account status so a suspended host
    can be marked (Official Game Manage, Section 3.4)."""
    host_account_status = (
        db.scalar(select(User.account_status).where(User.id == game.host_user_id))
        if game.host_user_id is not None
        else None
    )
    return AdminOfficialGameRead(game=game, host_account_status=host_account_status)


def list_official_game_participants(
    db: Session,
    game_id: uuid.UUID,
    *,
    limit: int = DEFAULT_COLLECTION_LIMIT,
    offset: int = 0,
) -> AdminOfficialGameParticipantPageRead:
    """One page of the game's roster rows, each with the player's email."""
    get_official_game_or_404(db, game_id)
    offset = bounded_collection_offset(offset)
    limit = bounded_collection_limit(limit, max_limit=MAX_COLLECTION_LIMIT)
    participants = list(
        db.scalars(
            select(GameParticipant)
            .where(GameParticipant.game_id == game_id)
            .order_by(
                GameParticipant.roster_order.asc().nulls_last(),
                GameParticipant.created_at.asc(),
                GameParticipant.id.asc(),
            )
            .offset(offset)
            .limit(limit + 1)
        ).all()
    )
    has_more = len(participants) > limit
    participants = participants[:limit]
    user_ids = {
        participant.user_id
        for participant in participants
        if participant.user_id is not None
    }
    emails_by_user_id = (
        dict(db.execute(select(User.id, User.email).where(User.id.in_(user_ids))).all())
        if user_ids
        else {}
    )
    return AdminOfficialGameParticipantPageRead(
        participants=[
            AdminOfficialGameParticipantRead.model_validate(participant).model_copy(
                update={
                    "user_email": participant.guest_email
                    or emails_by_user_id.get(participant.user_id),
                }
            )
            for participant in participants
        ],
        offset=offset,
        limit=limit,
        has_more=has_more,
    )


def list_official_game_bookings(
    db: Session,
    game_id: uuid.UUID,
    *,
    limit: int = DEFAULT_COLLECTION_LIMIT,
    offset: int = 0,
) -> AdminOfficialGameBookingPageRead:
    """One page of the game's bookings, newest first."""
    get_official_game_or_404(db, game_id)
    offset = bounded_collection_offset(offset)
    limit = bounded_collection_limit(limit, max_limit=MAX_COLLECTION_LIMIT)
    bookings = list(
        db.scalars(
            select(Booking)
            .where(Booking.game_id == game_id)
            .order_by(Booking.created_at.desc(), Booking.id.desc())
            .offset(offset)
            .limit(limit + 1)
        ).all()
    )
    return AdminOfficialGameBookingPageRead(
        bookings=[BookingRead.model_validate(booking) for booking in bookings[:limit]],
        offset=offset,
        limit=limit,
        has_more=len(bookings) > limit,
    )


def list_official_game_waitlist_entries(
    db: Session,
    game_id: uuid.UUID,
    *,
    limit: int = DEFAULT_COLLECTION_LIMIT,
    offset: int = 0,
) -> AdminOfficialGameWaitlistPageRead:
    """One page of the game's waitlist entries, in waitlist order."""
    get_official_game_or_404(db, game_id)
    offset = bounded_collection_offset(offset)
    limit = bounded_collection_limit(limit, max_limit=MAX_COLLECTION_LIMIT)
    entries = list(
        db.scalars(
            select(WaitlistEntry)
            .where(WaitlistEntry.game_id == game_id)
            .order_by(
                WaitlistEntry.position.asc(),
                WaitlistEntry.joined_at.asc(),
                WaitlistEntry.created_at.asc(),
                WaitlistEntry.id.asc(),
            )
            .offset(offset)
            .limit(limit + 1)
        ).all()
    )
    return AdminOfficialGameWaitlistPageRead(
        waitlist_entries=[
            CurrentUserWaitlistEntryRead.model_validate(entry)
            for entry in entries[:limit]
        ],
        offset=offset,
        limit=limit,
        has_more=len(entries) > limit,
    )


def get_official_game_money(
    db: Session,
    game_id: uuid.UUID,
    *,
    limit: int,
    offset: int,
) -> AdminOfficialGameMoneyRead:
    get_official_game_or_404(db, game_id)
    page_limit = bounded_collection_limit(limit, max_limit=MAX_COLLECTION_LIMIT)
    page_offset = bounded_collection_offset(offset)
    has_more = False

    def page(query):
        nonlocal has_more
        rows = list(db.scalars(query.offset(page_offset).limit(page_limit + 1)).all())
        has_more |= len(rows) > page_limit
        return rows[:page_limit]

    booking_ids = select(Booking.id).where(Booking.game_id == game_id)
    participant_ids = select(GameParticipant.id).where(
        GameParticipant.game_id == game_id
    )
    payment_ids = select(Payment.id).where(
        or_(
            Payment.game_id == game_id,
            Payment.booking_id.in_(booking_ids),
        )
    )
    scoped_credit_usage_ids = select(GameCreditUsage.game_credit_id).where(
        or_(
            GameCreditUsage.game_id == game_id,
            GameCreditUsage.booking_id.in_(booking_ids),
            GameCreditUsage.payment_id.in_(payment_ids),
        )
    )

    payments = page(
        select(Payment)
        .where(
            or_(
                Payment.game_id == game_id,
                Payment.booking_id.in_(booking_ids),
            )
        )
        .order_by(Payment.created_at.desc(), Payment.id.desc())
    )
    refunds = page(
        select(Refund)
        .where(
            or_(
                Refund.payment_id.in_(payment_ids),
                Refund.booking_id.in_(booking_ids),
                Refund.participant_id.in_(participant_ids),
            )
        )
        .order_by(Refund.created_at.desc(), Refund.id.desc())
    )
    credits = page(
        select(GameCredit)
        .where(
            or_(
                GameCredit.source_game_id == game_id,
                GameCredit.source_booking_id.in_(booking_ids),
                GameCredit.source_payment_id.in_(payment_ids),
                GameCredit.id.in_(scoped_credit_usage_ids),
            )
        )
        .order_by(GameCredit.created_at.desc(), GameCredit.id.desc())
    )
    credit_usages = page(
        select(GameCreditUsage)
        .where(
            or_(
                GameCreditUsage.game_id == game_id,
                GameCreditUsage.booking_id.in_(booking_ids),
                GameCreditUsage.payment_id.in_(payment_ids),
            )
        )
        .order_by(
            GameCreditUsage.created_at.desc(),
            GameCreditUsage.id.desc(),
        )
    )

    return AdminOfficialGameMoneyRead(
        payments=payments,
        refunds=refunds,
        credits=credits,
        credit_usages=credit_usages,
        offset=page_offset,
        limit=page_limit,
        next_offset=page_offset + page_limit if has_more else None,
    )
