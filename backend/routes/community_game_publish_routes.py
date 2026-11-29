import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User
from backend.schemas import (
    CommunityGamePublishCreate,
    CommunityGamePublishRead,
    CommunityPublishAttemptStatusRead,
    CommunityPublishFeeRead,
)
from backend.services.auth_service import require_active_user, require_verified_user
from backend.services.community_game_publish_service import (
    get_community_publish_attempt_status_workflow,
    get_community_publish_fee_workflow,
    publish_community_game_workflow,
)

router = APIRouter(prefix="/community-games", tags=["community_games"])


# The fee the host's next publication would cost, verified before review.
@router.get(
    "/publish-fee",
    response_model=CommunityPublishFeeRead,
    status_code=status.HTTP_200_OK,
)
def get_community_publish_fee(
    response: Response,
    current_user: User = Depends(require_active_user),
    db: Session = Depends(get_db),
) -> CommunityPublishFeeRead:
    response.headers["Cache-Control"] = "no-store"
    return get_community_publish_fee_workflow(db, current_user)


@router.post(
    "/publish",
    response_model=CommunityGamePublishRead,
    status_code=status.HTTP_201_CREATED,
)
def publish_community_game(
    publish_request: CommunityGamePublishCreate,
    current_user: User = Depends(require_verified_user),
    db: Session = Depends(get_db),
) -> CommunityGamePublishRead:
    return publish_community_game_workflow(db, publish_request, current_user)


@router.get(
    "/publish-attempts/{attempt_id}",
    response_model=CommunityPublishAttemptStatusRead,
    status_code=status.HTTP_200_OK,
)
def get_community_publish_attempt_status(
    attempt_id: uuid.UUID,
    current_user: User = Depends(require_active_user),
    db: Session = Depends(get_db),
) -> CommunityPublishAttemptStatusRead:
    return get_community_publish_attempt_status_workflow(db, attempt_id, current_user)
