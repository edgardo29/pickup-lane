import uuid
from datetime import date, datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User
from backend.routes.retired_route_helpers import raise_retired_mutation_route
from backend.schemas import (
    SubPostCancel,
    SubPostChatEnsureCreate,
    SubPostChatMessageCreate,
    SubPostChatMessageParticipantRead,
    SubPostChatRead,
    SubPostChatReadStateRead,
    SubPostCreate,
    SubPostListRead,
    SubPostPublicRead,
    SubPostRead,
    SubPostUpdate,
)
from backend.services.auth_service import (
    get_optional_current_app_user,
    require_active_admin,
    require_active_or_suspended_user,
    require_active_user,
    require_verified_user,
    require_verified_user_allowing_suspended,
)
from backend.services.need_a_sub_post_service import (
    cancel_sub_post_workflow,
    create_sub_post_workflow,
    get_visible_sub_post_detail,
    list_owner_sub_posts,
    list_sub_post_cards,
    list_visible_sub_posts,
    update_sub_post_workflow,
)
from backend.services.query_pagination import (
    DEFAULT_COLLECTION_LIMIT,
    MAX_COLLECTION_LIMIT,
)
from backend.services.sub_post_chat_service import (
    create_sub_post_chat_message_workflow,
    ensure_sub_post_chat_workflow,
    get_sub_post_chat_read_state_workflow,
    get_sub_post_chat_workflow,
    list_sub_post_chat_messages_workflow,
    mark_sub_post_chat_read_workflow,
)

router = APIRouter(prefix="/need-a-sub/posts", tags=["need_a_sub_posts"])


@router.post("", response_model=SubPostRead, status_code=status.HTTP_201_CREATED)
def create_need_a_sub_post(
    sub_post: SubPostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user),
) -> dict:
    return create_sub_post_workflow(db, current_user, sub_post)


@router.get("", response_model=list[SubPostPublicRead], status_code=status.HTTP_200_OK)
def list_need_a_sub_posts(
    city: str | None = None,
    state: str | None = Query(default=None),
    starts_after: datetime | None = None,
    starts_before: datetime | None = None,
    skill_level: str | None = None,
    game_player_group: str | None = None,
    format_label: str | None = None,
    environment_type: str | None = None,
    sport_type: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
) -> list[dict]:
    return list_visible_sub_posts(
        db,
        city=city,
        state_value=state,
        starts_after=starts_after,
        starts_before=starts_before,
        skill_level=skill_level,
        game_player_group=game_player_group,
        format_label=format_label,
        environment_type=environment_type,
        sport_type=sport_type,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/cards",
    response_model=SubPostListRead,
    status_code=status.HTTP_200_OK,
)
def list_need_a_sub_post_cards(
    view: str = Query(default="all"),
    starts_on: date = Query(...),
    limit: int = Query(default=40, ge=1),
    cursor: str | None = Query(default=None, max_length=2000),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_app_user),
) -> SubPostListRead:
    return list_sub_post_cards(
        db,
        view=view,
        starts_on=starts_on,
        current_user=current_user,
        limit=limit,
        cursor=cursor,
    )


@router.get("/mine", response_model=list[SubPostRead], status_code=status.HTTP_200_OK)
def list_my_need_a_sub_posts(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_user),
) -> list[dict]:
    return list_owner_sub_posts(db, current_user, limit=limit, offset=offset)


@router.post(
    "/{sub_post_id}/chat",
    response_model=SubPostChatRead,
    status_code=status.HTTP_200_OK,
)
def ensure_need_a_sub_chat(
    sub_post_id: uuid.UUID,
    payload: SubPostChatEnsureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> SubPostChatRead:
    return ensure_sub_post_chat_workflow(db, sub_post_id, payload, current_user)


@router.get(
    "/{sub_post_id}/chat",
    response_model=SubPostChatRead,
    status_code=status.HTTP_200_OK,
)
def get_need_a_sub_chat(
    sub_post_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_or_suspended_user),
) -> SubPostChatRead:
    return get_sub_post_chat_workflow(db, sub_post_id, current_user)


@router.get(
    "/{sub_post_id}/chat/read-state",
    response_model=SubPostChatReadStateRead,
    status_code=status.HTTP_200_OK,
)
def get_need_a_sub_chat_read_state(
    sub_post_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_or_suspended_user),
) -> SubPostChatReadStateRead:
    return get_sub_post_chat_read_state_workflow(db, sub_post_id, current_user)


@router.post(
    "/{sub_post_id}/chat/read",
    response_model=SubPostChatReadStateRead,
    status_code=status.HTTP_200_OK,
)
def mark_need_a_sub_chat_read(
    sub_post_id: uuid.UUID,
    payload: SubPostChatEnsureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_or_suspended_user),
) -> SubPostChatReadStateRead:
    return mark_sub_post_chat_read_workflow(db, sub_post_id, payload, current_user)


@router.get(
    "/{sub_post_id}/chat/messages",
    response_model=list[SubPostChatMessageParticipantRead],
    status_code=status.HTTP_200_OK,
)
def list_need_a_sub_chat_messages(
    sub_post_id: uuid.UUID,
    before_created_at: datetime | None = Query(default=None),
    before_message_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_or_suspended_user),
) -> list[dict]:
    return list_sub_post_chat_messages_workflow(
        db,
        sub_post_id,
        current_user,
        limit=limit,
        before_created_at=before_created_at,
        before_message_id=before_message_id,
    )


@router.post(
    "/{sub_post_id}/chat/messages",
    response_model=SubPostChatMessageParticipantRead,
    status_code=status.HTTP_201_CREATED,
)
def create_need_a_sub_chat_message(
    sub_post_id: uuid.UUID,
    payload: SubPostChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> dict:
    return create_sub_post_chat_message_workflow(
        db,
        sub_post_id,
        payload,
        current_user,
    )


@router.get(
    "/{sub_post_id}",
    response_model=SubPostRead | SubPostPublicRead,
    status_code=status.HTTP_200_OK,
)
def get_need_a_sub_post(
    sub_post_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_current_app_user),
) -> dict:
    return get_visible_sub_post_detail(db, sub_post_id, current_user)


@router.patch(
    "/{sub_post_id}", response_model=SubPostRead, status_code=status.HTTP_200_OK
)
def update_need_a_sub_post(
    sub_post_id: uuid.UUID,
    payload: SubPostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> dict:
    return update_sub_post_workflow(db, current_user, sub_post_id, payload)


@router.patch(
    "/{sub_post_id}/cancel",
    response_model=SubPostRead,
    status_code=status.HTTP_200_OK,
)
def cancel_need_a_sub_post(
    sub_post_id: uuid.UUID,
    payload: SubPostCancel,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> dict:
    return cancel_sub_post_workflow(
        db,
        current_user,
        sub_post_id,
        payload.cancel_reason,
    )


@router.patch(
    "/{sub_post_id}/remove",
    status_code=status.HTTP_410_GONE,
)
def remove_need_a_sub_post(
    sub_post_id: uuid.UUID,
    current_user: User = Depends(require_active_admin),
) -> None:
    del sub_post_id, current_user
    raise_retired_mutation_route(
        code="need_a_sub_legacy_remove_route_removed",
        message=(
            "This Need-a-Sub removal path is no longer supported. Use the "
            "admin Need-a-Sub removal action."
        ),
    )
