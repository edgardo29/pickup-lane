import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import SubPostRequest, User
from backend.schemas import (
    SubPostRequestAction,
    SubPostRequestCreate,
    SubPostRequestRead,
)
from backend.services.auth_service import (
    require_active_or_suspended_user,
    require_verified_user,
    require_verified_user_allowing_suspended,
)
from backend.services.need_a_sub_request_service import (
    create_request,
    list_owner_sub_post_requests,
    list_requester_sub_post_requests,
    owner_accept_request,
    owner_cancel_request,
    owner_decline_request,
    owner_report_no_show,
    requester_cancel_request,
)
from backend.services.query_pagination import (
    DEFAULT_COLLECTION_LIMIT,
    MAX_COLLECTION_LIMIT,
)

router = APIRouter(prefix="/need-a-sub", tags=["need_a_sub_requests"])


@router.post(
    "/posts/{sub_post_id}/requests",
    response_model=SubPostRequestRead,
    status_code=status.HTTP_201_CREATED,
)
def request_need_a_sub_spot(
    sub_post_id: uuid.UUID,
    payload: SubPostRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user),
) -> SubPostRequest:
    return create_request(db, current_user, sub_post_id, payload.sub_post_position_id)


@router.get(
    "/posts/{sub_post_id}/requests",
    response_model=list[SubPostRequestRead],
    status_code=status.HTTP_200_OK,
)
def list_need_a_sub_post_requests(
    sub_post_id: uuid.UUID,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_or_suspended_user),
) -> list[dict]:
    return list_owner_sub_post_requests(
        db,
        sub_post_id,
        current_user,
        limit=limit,
        offset=offset,
        active_only=active_only,
    )


@router.get(
    "/my-requests",
    response_model=list[SubPostRequestRead],
    status_code=status.HTTP_200_OK,
)
def list_my_need_a_sub_requests(
    sub_post_id: uuid.UUID | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=DEFAULT_COLLECTION_LIMIT, ge=1, le=MAX_COLLECTION_LIMIT),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_active_or_suspended_user),
) -> list[dict]:
    return list_requester_sub_post_requests(
        db,
        current_user,
        limit=limit,
        offset=offset,
        sub_post_id=sub_post_id,
    )


@router.patch(
    "/requests/{request_id}/accept",
    response_model=SubPostRequestRead,
    status_code=status.HTTP_200_OK,
)
def accept_need_a_sub_request(
    request_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> SubPostRequest:
    return owner_accept_request(db, current_user, request_id)


@router.patch(
    "/requests/{request_id}/decline",
    response_model=SubPostRequestRead,
    status_code=status.HTTP_200_OK,
)
def decline_need_a_sub_request(
    request_id: uuid.UUID,
    payload: SubPostRequestAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> SubPostRequest:
    return owner_decline_request(db, current_user, request_id, payload.reason)


@router.patch(
    "/requests/{request_id}/cancel",
    response_model=SubPostRequestRead,
    status_code=status.HTTP_200_OK,
)
def cancel_my_need_a_sub_request(
    request_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> SubPostRequest:
    return requester_cancel_request(db, current_user, request_id)


@router.patch(
    "/requests/{request_id}/cancel-by-owner",
    response_model=SubPostRequestRead,
    status_code=status.HTTP_200_OK,
)
def cancel_need_a_sub_request_by_owner(
    request_id: uuid.UUID,
    payload: SubPostRequestAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user_allowing_suspended),
) -> SubPostRequest:
    return owner_cancel_request(db, current_user, request_id, payload.reason)


@router.patch(
    "/requests/{request_id}/no-show",
    response_model=SubPostRequestRead,
    status_code=status.HTTP_200_OK,
)
def report_need_a_sub_no_show(
    request_id: uuid.UUID,
    payload: SubPostRequestAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_verified_user),
) -> SubPostRequest:
    return owner_report_no_show(db, current_user, request_id, payload.reason)
