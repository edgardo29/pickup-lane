"""F22 expiry runs independently of reads through the existing durable worker."""

import uuid
from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import DurableJob, SubPostRequest, SubPostStatusHistory
from backend.services.need_a_sub_lifecycle_service import expire_due_posts_and_requests

from .conftest import notices


@pytest.mark.page("F22", 14)
def test_53_background_expiry_transitions_due_records_and_resolves_notices(case):
    c = case
    r = c.request()
    assert r.status_code == 201
    pending = c.db.get(SubPostRequest, uuid.UUID(r.json()["id"]))
    waiting = c.seeded("sub_waitlist")
    c.clock.move_to(c.post.starts_at)
    result = expire_due_posts_and_requests(c.db)
    c.db.refresh(c.post)
    c.db.refresh(pending)
    c.db.refresh(waiting)
    assert (c.post.post_status, pending.request_status, waiting.request_status) == (
        "expired",
        "expired",
        "expired",
    )
    assert result == {"posts_completed": 0, "posts_expired": 1, "requests_expired": 2}
    assert all(n.is_read for n in notices(c, c.owner, "sub_request_received"))
    count = len(c.db.scalars(select(SubPostStatusHistory)).all())
    expire_due_posts_and_requests(c.db)
    assert len(c.db.scalars(select(SubPostStatusHistory)).all()) == count


@pytest.mark.page("F22", 14)
def test_54_expiry_jobs_are_durable_and_obsolete_or_repeated_jobs_are_harmless(case):
    from backend.services.need_a_sub_job_service import (
        handle_sub_post_expiry,
        schedule_existing_sub_post_expiry,
        schedule_sub_post_expiry,
    )
    from backend.services.payment_job_service import build_production_job_registry

    c = case
    original = schedule_sub_post_expiry(c.db, c.post)
    c.db.commit()
    assert original.available_at == c.post.expires_at
    assert schedule_sub_post_expiry(c.db, c.post).id == original.id
    assert handle_sub_post_expiry(c.db, original).outcome.value == "transient_failure"
    edit = c.client.patch(
        c.base,
        headers=c.headers(c.owner),
        json={
            "starts_at": (c.post.starts_at + timedelta(hours=1)).isoformat(),
            "ends_at": (c.post.ends_at + timedelta(hours=1)).isoformat(),
        },
    )
    assert edit.status_code == 200, edit.text
    c.db.refresh(c.post)
    schedule_existing_sub_post_expiry(c.db)
    c.db.commit()
    jobs = c.db.scalars(
        select(DurableJob).where(DurableJob.job_type == "need_a_sub_expiry")
    ).all()
    assert len(jobs) == 2
    c.clock.move_to(original.available_at)
    assert handle_sub_post_expiry(c.db, original).outcome.value == "success"
    c.db.refresh(c.post)
    assert c.post.post_status == "active"
    current = next(j for j in jobs if j.id != original.id)
    c.clock.move_to(current.available_at)
    assert handle_sub_post_expiry(c.db, current).outcome.value == "success"
    c.db.refresh(c.post)
    assert c.post.post_status == "expired"
    history = c.db.scalars(select(SubPostStatusHistory)).all()
    handle_sub_post_expiry(c.db, current)
    assert c.db.scalars(select(SubPostStatusHistory)).all() == history
    # A cancelled post's already-queued expiry cannot recreate or expire it.
    starts = c.clock.now + timedelta(days=1)
    reply = c.client.post(
        "/need-a-sub/posts",
        headers=c.headers(c.owner),
        json={
            **c.body,
            "starts_at": starts.isoformat(),
            "ends_at": (starts + timedelta(hours=2)).isoformat(),
        },
    )
    assert reply.status_code == 201, reply.text
    from backend.models import SubPost

    from .conftest import snapshot

    cancelled = c.db.get(SubPost, uuid.UUID(reply.json()["id"]))
    cancellation_job = schedule_sub_post_expiry(c.db, cancelled)
    assert (
        c.client.patch(
            f"/need-a-sub/posts/{cancelled.id}/cancel",
            headers=c.headers(c.owner),
            json={},
        ).status_code
        == 200
    )
    c.clock.move_to(cancellation_job.available_at)
    before = snapshot(c.db)
    assert handle_sub_post_expiry(c.db, cancellation_job).outcome.value == "success"
    assert snapshot(c.db) == before
    registry = build_production_job_registry()
    assert registry.supports("need_a_sub_expiry", 1)
    assert registry.supports("stripe_webhook_event", 1)
    assert registry.supports("stripe_payment_intent_reconcile", 1)
    assert registry.supports("stripe_payment_method_operation_reconcile", 1)
    assert registry.supports("stripe_refund_fulfillment", 1)


@pytest.mark.page("F22", 14)
def test_57_existing_due_posts_are_backfilled_and_processed_by_the_worker(
    committed_db, clock
):
    from datetime import date

    from sqlalchemy import func

    from backend.database import SessionLocal
    from backend.models import SubPost, SubPostPosition
    from backend.services.durable_job_service import DurableJobRunner
    from backend.services.need_a_sub_job_service import (
        schedule_existing_sub_post_expiry,
    )
    from backend.services.need_a_sub_request_service import (
        create_request,
        owner_accept_request,
    )
    from backend.services.payment_job_service import build_production_job_registry
    from backend.tests.factories import make_sub_post, make_user

    db = committed_db
    database_now = db.scalar(select(func.clock_timestamp()))
    clock.move_to(database_now - timedelta(minutes=2))
    owner = make_user(db, date_of_birth=date(1990, 1, 1))
    requester = make_user(
        db, date_of_birth=date(1990, 1, 1), email_verified_at=clock.now
    )
    # Represents a real post created before expiry scheduling was introduced.
    post = make_sub_post(
        db,
        owner=owner,
        starts_at=database_now - timedelta(minutes=1),
        created_at=clock.now,
    )
    position = db.scalar(
        select(SubPostPosition).where(SubPostPosition.sub_post_id == post.id)
    )
    confirmed = create_request(db, requester, post.id, position.id)
    owner_accept_request(db, owner, confirmed.id)
    second_player = make_user(
        db, date_of_birth=date(1990, 1, 1), email_verified_at=clock.now
    )
    second = create_request(db, second_player, post.id, position.id)
    owner_accept_request(db, owner, second.id)
    waiting_player = make_user(
        db, date_of_birth=date(1990, 1, 1), email_verified_at=clock.now
    )
    waiting = create_request(db, waiting_player, post.id, position.id)
    assert waiting.request_status == "sub_waitlist"
    clock.move_to(database_now)
    assert db.scalars(select(DurableJob)).all() == []
    schedule_existing_sub_post_expiry(db)
    db.commit()
    schedule_existing_sub_post_expiry(db)
    db.commit()
    jobs = db.scalars(select(DurableJob)).all()
    assert len(jobs) == 1
    assert jobs[0].payload == {"sub_post_id": str(post.id)}
    assert jobs[0].available_at == post.expires_at
    runner = DurableJobRunner(
        session_factory=SessionLocal,
        registry=build_production_job_registry(),
        worker_identity="f22-expiry-test",
    )
    try:
        assert runner.process_once() == "succeeded"
    finally:
        runner.mark_stopped()
    db.expire_all()
    assert db.get(SubPost, post.id).post_status == "completed"
    assert db.get(SubPostRequest, confirmed.id).request_status == "confirmed"
    assert db.get(SubPostRequest, second.id).request_status == "confirmed"
    assert db.get(SubPostRequest, waiting.id).request_status == "expired"
    assert db.get(DurableJob, jobs[0].id).status == "succeeded"
