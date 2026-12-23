import uuid
from datetime import date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User
from backend.routes.retired_route_helpers import raise_retired_mutation_route
from backend.schemas import (
    AdminChatMessageContentRead,
    AdminChatMessageListRead,
    AdminChatModerationActionCreate,
    AdminChatModerationActionResultRead,
    AdminChatSummaryRead,
    AdminGameChangeRemovalClose,
    AdminGameChangeRemovalPreviewRead,
    AdminGameChangeRemovalProcess,
    AdminGameChangeRemovalRequestPageRead,
    AdminGameChangeRemovalRequestRead,
    AdminGameChangeRemovalResultRead,
    AdminOfficialGameBookingPageRead,
    AdminOfficialGameCancelExecute,
    AdminOfficialGameCancellationPreviewRead,
    AdminOfficialGameCancellationResultRead,
    AdminOfficialGameCreate,
    AdminOfficialGameHostAssign,
    AdminOfficialGameHostRemovalExecute,
    AdminOfficialGameHostRemove,
    AdminOfficialGameListRead,
    AdminOfficialGameMoneyRead,
    AdminOfficialGameParticipantPageRead,
    AdminOfficialGamePlayerAdd,
    AdminOfficialGamePlayerRemovalExecute,
    AdminOfficialGamePlayerRemovalPreviewRead,
    AdminOfficialGamePlayerRemovalResultRead,
    AdminOfficialGameRead,
    AdminOfficialGameUpdate,
    AdminOfficialGameUserSearchRead,
    AdminOfficialGameWaitlistPageRead,
    GameParticipantRead,
)
from backend.services.admin_game_sensitive_read_service import (
    read_official_game_bookings,
    read_official_game_cancellation_preview,
    read_official_game_change_removal_preview,
    read_official_game_money,
    read_official_game_removal_preview,
    read_official_game_waitlist,
)
from backend.services.auth_service import (
    require_active_admin,
    require_recent_active_admin,
)
from backend.services.chat_moderation_admin_service import (
    get_admin_game_chat_summary,
    list_admin_game_chat_messages,
    mark_game_chat_message_reviewed,
    remove_game_chat_message,
    restore_game_chat_message,
    reveal_admin_game_chat_message_content,
)
from backend.services.game_cancellation_service import (
    execute_official_game_cancellation,
)
from backend.services.game_change_removal_processing_service import (
    close_game_change_removal_request,
    list_game_change_removal_requests,
    process_game_change_removal,
)
from backend.services.official_game_player_removal_service import (
    execute_official_game_player_removal,
)
from backend.services.official_game_query_service import (
    build_admin_official_game_read,
    list_official_game_participants,
    list_official_games,
)
from backend.services.official_game_roster_service import (
    add_official_game_player,
    assign_official_game_host,
    remove_official_game_host,
    search_official_game_add_player_users,
)
from backend.services.official_game_service import (
    create_official_game,
    get_official_game_or_404,
    update_official_game,
)
from backend.services.query_pagination import (
    DEFAULT_COLLECTION_LIMIT,
    MAX_COLLECTION_LIMIT,
)

router = APIRouter(prefix="/admin/official-games", tags=["admin_official_games"])


@router.get("", response_model=AdminOfficialGameListRead)
def list_admin_official_games(
    view: str = Query(default="active"),
    search: str | None = Query(default=None, max_length=120),
    starts_on: date | None = Query(default=None),
    cursor: str | None = Query(default=None, max_length=2000),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameListRead:
    return list_official_games(
        db,
        viewer_user_id=current_admin.id,
        view=view,
        search=search,
        starts_on=starts_on,
        cursor=cursor,
    )


@router.post(
    "",
    response_model=AdminOfficialGameRead,
    status_code=status.HTTP_201_CREATED,
)
def create_admin_official_game(
    create_request: AdminOfficialGameCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameRead:
    game = create_official_game(
        db,
        admin_user=current_admin,
        create_request=create_request,
    )
    return build_admin_official_game_read(db, game)


@router.get("/{game_id}", response_model=AdminOfficialGameRead)
def get_admin_official_game(
    game_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameRead:
    del current_admin
    game = get_official_game_or_404(db, game_id)
    return build_admin_official_game_read(db, game)


@router.get("/{game_id}/chat/summary", response_model=AdminChatSummaryRead)
def get_admin_official_game_chat_summary_route(
    game_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminChatSummaryRead:
    get_official_game_or_404(db, game_id)
    return get_admin_game_chat_summary(
        db,
        game_id=game_id,
        viewer_user=current_admin,
    )


@router.get("/{game_id}/chat/messages", response_model=AdminChatMessageListRead)
def list_admin_official_game_chat_messages_route(
    game_id: uuid.UUID,
    view: str = Query(default="needs_review"),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=20),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminChatMessageListRead:
    get_official_game_or_404(db, game_id)
    return list_admin_game_chat_messages(
        db,
        game_id=game_id,
        viewer_user=current_admin,
        view=view,
        offset=offset,
        limit=limit,
        expected_game_type="official",
    )


@router.get(
    "/{game_id}/chat/messages/{message_id}/content",
    response_model=AdminChatMessageContentRead,
)
def reveal_admin_official_game_chat_message_content_route(
    game_id: uuid.UUID,
    message_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminChatMessageContentRead:
    return reveal_admin_game_chat_message_content(
        db,
        game_id=game_id,
        message_id=message_id,
        viewer_user=current_admin,
        expected_game_type="official",
    )


@router.post(
    "/{game_id}/chat/messages/{message_id}/review",
    response_model=AdminChatModerationActionResultRead,
    status_code=status.HTTP_200_OK,
)
def mark_admin_official_game_chat_message_reviewed_route(
    game_id: uuid.UUID,
    message_id: uuid.UUID,
    payload: AdminChatModerationActionCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminChatModerationActionResultRead:
    get_official_game_or_404(db, game_id)
    return mark_game_chat_message_reviewed(
        db,
        game_id=game_id,
        message_id=message_id,
        admin_user=current_admin,
        payload=payload,
        expected_game_type="official",
    )


@router.post(
    "/{game_id}/chat/messages/{message_id}/remove",
    response_model=AdminChatModerationActionResultRead,
    status_code=status.HTTP_200_OK,
)
def remove_admin_official_game_chat_message_route(
    game_id: uuid.UUID,
    message_id: uuid.UUID,
    payload: AdminChatModerationActionCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminChatModerationActionResultRead:
    get_official_game_or_404(db, game_id)
    return remove_game_chat_message(
        db,
        game_id=game_id,
        message_id=message_id,
        admin_user=current_admin,
        payload=payload,
        expected_game_type="official",
    )


@router.post(
    "/{game_id}/chat/messages/{message_id}/restore",
    response_model=AdminChatModerationActionResultRead,
    status_code=status.HTTP_200_OK,
)
def restore_admin_official_game_chat_message_route(
    game_id: uuid.UUID,
    message_id: uuid.UUID,
    payload: AdminChatModerationActionCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminChatModerationActionResultRead:
    get_official_game_or_404(db, game_id)
    return restore_game_chat_message(
        db,
        game_id=game_id,
        message_id=message_id,
        admin_user=current_admin,
        payload=payload,
        expected_game_type="official",
    )


@router.get(
    "/{game_id}/participants",
    response_model=AdminOfficialGameParticipantPageRead,
)
def list_admin_official_game_participants(
    game_id: uuid.UUID,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameParticipantPageRead:
    del current_admin
    return list_official_game_participants(db, game_id, limit=limit, offset=offset)


@router.get(
    "/{game_id}/bookings",
    response_model=AdminOfficialGameBookingPageRead,
)
def list_admin_official_game_bookings(
    game_id: uuid.UUID,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameBookingPageRead:
    return read_official_game_bookings(
        db, admin=current_admin, game_id=game_id, limit=limit, offset=offset
    )


@router.get(
    "/{game_id}/waitlist",
    response_model=AdminOfficialGameWaitlistPageRead,
)
def list_admin_official_game_waitlist(
    game_id: uuid.UUID,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameWaitlistPageRead:
    return read_official_game_waitlist(
        db, admin=current_admin, game_id=game_id, limit=limit, offset=offset
    )


@router.get(
    "/{game_id}/money",
    response_model=AdminOfficialGameMoneyRead,
)
def get_admin_official_game_money(
    game_id: uuid.UUID,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameMoneyRead:
    return read_official_game_money(
        db, admin=current_admin, game_id=game_id, limit=limit, offset=offset
    )


@router.get(
    "/{game_id}/user-search",
    response_model=AdminOfficialGameUserSearchRead,
)
def search_admin_official_game_add_player_users(
    game_id: uuid.UUID,
    q: str = Query(..., min_length=3, max_length=100),
    limit: int = Query(default=10, ge=1, le=25),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameUserSearchRead:
    del current_admin
    return search_official_game_add_player_users(
        db,
        game_id=game_id,
        query=q,
        limit=limit,
    )


@router.patch("/{game_id}", response_model=AdminOfficialGameRead)
def update_admin_official_game(
    game_id: uuid.UUID,
    update_request: AdminOfficialGameUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameRead:
    game = update_official_game(
        db,
        admin_user=current_admin,
        game_id=game_id,
        update_request=update_request,
    )
    return build_admin_official_game_read(db, game)


@router.post(
    "/{game_id}/cancel-preview",
    response_model=AdminOfficialGameCancellationPreviewRead,
)
def preview_admin_official_game_cancellation(
    game_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameCancellationPreviewRead:
    return read_official_game_cancellation_preview(
        db, admin=current_admin, game_id=game_id
    )


@router.post(
    "/{game_id}/cancel",
    response_model=AdminOfficialGameCancellationResultRead,
)
def execute_admin_official_game_cancellation(
    game_id: uuid.UUID,
    cancel_request: AdminOfficialGameCancelExecute,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_recent_active_admin),
) -> AdminOfficialGameCancellationResultRead:
    return execute_official_game_cancellation(
        db,
        game_id=game_id,
        admin_user=current_admin,
        cancel_request=cancel_request,
    )


@router.post("/{game_id}/host", response_model=AdminOfficialGameRead)
def assign_admin_official_game_host(
    game_id: uuid.UUID,
    host_request: AdminOfficialGameHostAssign,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameRead:
    game = assign_official_game_host(
        db,
        admin_user=current_admin,
        game_id=game_id,
        host_request=host_request,
    )
    return build_admin_official_game_read(db, game)


@router.post(
    "/{game_id}/players",
    response_model=GameParticipantRead,
    status_code=status.HTTP_201_CREATED,
)
def add_admin_official_game_player(
    game_id: uuid.UUID,
    add_request: AdminOfficialGamePlayerAdd,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> GameParticipantRead:
    participant = add_official_game_player(
        db,
        admin_user=current_admin,
        game_id=game_id,
        add_request=add_request,
    )
    return participant


@router.delete(
    "/{game_id}/participants/{participant_id}",
    status_code=status.HTTP_410_GONE,
)
def remove_admin_official_game_player(
    game_id: uuid.UUID,
    participant_id: uuid.UUID,
    current_admin: User = Depends(require_active_admin),
) -> None:
    del game_id, participant_id, current_admin
    raise_retired_mutation_route(
        code="official_game_player_delete_removed",
        message=(
            "Direct official-game player DELETE removal is no longer supported. "
            "Use the official-game player removal preview and execute actions."
        ),
    )


@router.post(
    "/{game_id}/participants/{participant_id}/remove-preview",
    response_model=AdminOfficialGamePlayerRemovalPreviewRead,
)
def preview_admin_official_game_player_removal(
    game_id: uuid.UUID,
    participant_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGamePlayerRemovalPreviewRead:
    return read_official_game_removal_preview(
        db, admin=current_admin, game_id=game_id, participant_id=participant_id
    )


@router.post(
    "/{game_id}/participants/{participant_id}/remove",
    response_model=AdminOfficialGamePlayerRemovalResultRead,
)
def execute_admin_official_game_player_removal(
    game_id: uuid.UUID,
    participant_id: uuid.UUID,
    execute_request: AdminOfficialGamePlayerRemovalExecute,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_recent_active_admin),
) -> AdminOfficialGamePlayerRemovalResultRead:
    return execute_official_game_player_removal(
        db,
        admin_user=current_admin,
        game_id=game_id,
        participant_id=participant_id,
        execute_request=execute_request,
    )


@router.get(
    "/{game_id}/change-removal-requests",
    response_model=AdminGameChangeRemovalRequestPageRead,
)
def list_admin_official_game_change_removal_requests(
    game_id: uuid.UUID,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminGameChangeRemovalRequestPageRead:
    del current_admin
    return list_game_change_removal_requests(db, game_id, limit=limit, offset=offset)


@router.post(
    "/{game_id}/change-removal-requests/{request_id}/preview",
    response_model=AdminGameChangeRemovalPreviewRead,
)
def preview_admin_official_game_change_removal(
    game_id: uuid.UUID,
    request_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminGameChangeRemovalPreviewRead:
    return read_official_game_change_removal_preview(
        db, admin=current_admin, game_id=game_id, request_id=request_id
    )


@router.post(
    "/{game_id}/change-removal-requests/{request_id}/process",
    response_model=AdminGameChangeRemovalResultRead,
)
def process_admin_official_game_change_removal(
    game_id: uuid.UUID,
    request_id: uuid.UUID,
    process_request: AdminGameChangeRemovalProcess,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_recent_active_admin),
) -> AdminGameChangeRemovalResultRead:
    return process_game_change_removal(
        db,
        admin_user=current_admin,
        game_id=game_id,
        request_id=request_id,
        process_request=process_request,
    )


@router.post(
    "/{game_id}/change-removal-requests/{request_id}/close",
    response_model=AdminGameChangeRemovalRequestRead,
)
def close_admin_official_game_change_removal_request(
    game_id: uuid.UUID,
    request_id: uuid.UUID,
    close_request: AdminGameChangeRemovalClose,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminGameChangeRemovalRequestRead:
    return close_game_change_removal_request(
        db,
        admin_user=current_admin,
        game_id=game_id,
        request_id=request_id,
        close_request=close_request,
    )


@router.delete("/{game_id}/host", status_code=status.HTTP_410_GONE)
def remove_admin_official_game_host(
    game_id: uuid.UUID,
    current_admin: User = Depends(require_active_admin),
) -> None:
    del game_id, current_admin
    raise_retired_mutation_route(
        code="official_game_host_delete_removed",
        message=(
            "Direct official-game host DELETE removal is no longer supported. "
            "Use the official-game host removal action."
        ),
    )


@router.post("/{game_id}/host/remove", response_model=AdminOfficialGameRead)
def remove_admin_official_game_host_action(
    game_id: uuid.UUID,
    remove_request: AdminOfficialGameHostRemovalExecute,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_active_admin),
) -> AdminOfficialGameRead:
    game = remove_official_game_host(
        db,
        admin_user=current_admin,
        game_id=game_id,
        remove_request=AdminOfficialGameHostRemove(reason=remove_request.reason),
    )
    return build_admin_official_game_read(db, game)
