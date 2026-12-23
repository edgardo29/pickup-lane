"""Status of players' changed-game removal requests as their refunds settle.

Lower-level than the processing workflow: refund fulfillment and the
processing service both use it to move a request on from its refunds.
"""

import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import GameChangeRemovalRequest, Refund
from backend.services.refund_attempt_policy import (
    authoritative_succeeded_amount_for_refunds,
)

OPERATION_KEY_PREFIX = "game_change_removal"
FINISHED_REQUEST_STATUSES = {"completed", "rejected"}


def operation_key(request_id: uuid.UUID) -> str:
    return f"{OPERATION_KEY_PREFIX}:{request_id}"


def request_refunds(db: Session, request_id: uuid.UUID) -> list[Refund]:
    return list(
        db.scalars(
            select(Refund)
            .where(Refund.origin_operation_key.like(f"{operation_key(request_id)}:%"))
            .order_by(Refund.created_at.asc(), Refund.id.asc())
        ).all()
    )


def settle_request_status(
    db: Session,
    request: GameChangeRemovalRequest,
    *,
    now: datetime,
) -> list[Refund]:
    """Move a request on from the refunds it started; returns those refunds."""
    refunds = request_refunds(db, request.id)
    if any(refund.refund_status in {"failed", "cancelled"} for refund in refunds):
        request.request_status = "failed"
    elif all(
        authoritative_succeeded_amount_for_refunds(db, (refund,)) > 0
        for refund in refunds
    ):
        request.request_status = "completed"
        request.processed_at = now
    else:
        request.request_status = "processing"
    request.updated_at = now
    db.add(request)
    return refunds


def sync_game_change_removal_request_for_refund(
    db: Session, *, refund: Refund, now: datetime
) -> None:
    """Move a changed-game request on when one of its refunds settles.

    Called by refund fulfillment and refund retries; the caller owns the
    transaction.
    """
    key = refund.origin_operation_key or ""
    if not key.startswith(f"{OPERATION_KEY_PREFIX}:"):
        return
    try:
        request_id = uuid.UUID(key.split(":")[1])
    except (IndexError, ValueError):
        return
    request = db.scalar(
        select(GameChangeRemovalRequest)
        .where(GameChangeRemovalRequest.id == request_id)
        .with_for_update()
    )
    if request is None or request.request_status in FINISHED_REQUEST_STATUSES:
        return
    settle_request_status(db, request, now=now)
