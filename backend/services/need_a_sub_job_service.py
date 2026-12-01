"""Durable Need a Sub expiry scheduling and its worker consumer."""

import uuid
from datetime import UTC, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import DurableJob, SubPost
from backend.services.durable_job_service import (
    DurableJobRegistry,
    HandlerResult,
    InvalidJobPayloadError,
    JobDefinition,
    enqueue_job,
)
from backend.services.need_a_sub_lifecycle_service import expire_due_posts_and_requests
from backend.services.need_a_sub_rules import ensure_aware, now_utc

NEED_A_SUB_EXPIRY_JOB = "need_a_sub_expiry"


def validate_expiry_payload(payload: dict) -> None:
    if set(payload) != {"sub_post_id"}:
        raise InvalidJobPayloadError("expiry payload must contain only sub_post_id")
    try:
        uuid.UUID(payload["sub_post_id"])
    except (ValueError, TypeError, AttributeError) as exc:
        raise InvalidJobPayloadError("sub_post_id must be a UUID") from exc


def handle_sub_post_expiry(db: Session, job: DurableJob) -> HandlerResult:
    post = db.scalar(
        select(SubPost)
        .where(SubPost.id == uuid.UUID(job.payload["sub_post_id"]))
        .with_for_update()
    )
    if post is None or post.post_status != "active":
        return HandlerResult.success()
    # A saved edit may have moved the deadline since this work was queued.
    deadline = ensure_aware(post.expires_at).astimezone(UTC)
    current_time = now_utc()
    if deadline > current_time:
        if job.protected_identity.get("expires_at") != deadline.isoformat():
            return HandlerResult.success()
        return HandlerResult.transient_failure(
            "sub_post_not_due", retry_delay=deadline - current_time
        )
    result = expire_due_posts_and_requests(db, sub_post_id=post.id)
    return HandlerResult.success(result)


# Local database work uses bounded retries; exhausted jobs remain inspectable in
# the existing worker rather than silently falling back to writes from GET.
EXPIRY_JOB_DEFINITION = JobDefinition(
    job_type=NEED_A_SUB_EXPIRY_JOB,
    payload_version=1,
    maximum_attempts=5,
    handler=handle_sub_post_expiry,
    payload_validator=validate_expiry_payload,
    transient_retry_delay=timedelta(seconds=30),
)


def schedule_sub_post_expiry(db: Session, post: SubPost) -> DurableJob:
    deadline = ensure_aware(post.expires_at).astimezone(UTC)
    return enqueue_job(
        db,
        registry=DurableJobRegistry((EXPIRY_JOB_DEFINITION,)),
        job_type=NEED_A_SUB_EXPIRY_JOB,
        payload_version=1,
        payload={"sub_post_id": str(post.id)},
        protected_identity={
            "sub_post_id": str(post.id),
            "expires_at": deadline.isoformat(),
        },
        idempotency_key=f"need-a-sub-expiry:{post.id}:{deadline.isoformat()}",
        available_at=deadline,
    )


def schedule_existing_sub_post_expiry(db: Session) -> None:
    """Backfill posts created before durable scheduling, at worker startup."""
    for post in db.scalars(
        select(SubPost).where(SubPost.post_status == "active").order_by(SubPost.id)
    ).yield_per(100):
        schedule_sub_post_expiry(db, post)
