"""F21 one active Need a Sub post per owner per local game date."""

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from threading import Barrier

import pytest
from sqlalchemy import select

from backend.models import SubPost
from backend.services import need_a_sub_post_service
from backend.tests.factories import make_sub_post, make_user

from .conftest import chicago_time, make_owner, post_request, posting_state, publish

GAME_DAY = date(2026, 6, 18)
TODAY = date(2026, 6, 15)
DATE_CONFLICT = "You already have an active Need a Sub post for this date."


@pytest.mark.page("F21", 9)
def test_a_second_post_on_the_same_local_date_is_refused_and_the_first_is_unchanged(
    clock, db, client, firebase
):
    owner = make_owner(db)
    make_sub_post(db, owner=owner, starts_at=chicago_time(GAME_DAY, 10))
    before = posting_state(db)

    response = publish(
        client, firebase, owner, post_request(chicago_time(GAME_DAY, 19))
    )

    assert response.status_code == 409
    assert response.json()["detail"] == DATE_CONFLICT
    assert posting_state(db) == before


def ended_post_fields(db, clock, owner, status):
    """The fields the app sets when a post reaches ``status``."""
    if status == "cancelled":
        return {
            "canceled_at": clock.now - timedelta(days=1),
            "canceled_by_user_id": owner.id,
            "cancel_reason": "Found enough players.",
        }
    if status == "completed":
        return {"filled_at": clock.now - timedelta(days=1)}
    if status == "removed":
        return {
            "public_visibility_status": "hidden",
            "removed_at": clock.now - timedelta(days=1),
            "removed_by_user_id": make_user(db, role="admin").id,
            "remove_reason": "Duplicate post.",
        }
    return {}


@pytest.mark.page("F21", 9)
@pytest.mark.parametrize("status", ["cancelled", "completed", "expired", "removed"])
def test_a_post_that_is_no_longer_active_leaves_its_date_free(
    clock, db, client, firebase, status
):
    owner = make_owner(db)
    # A 9 AM game earlier today; it is noon in Chicago now.
    earlier = make_sub_post(
        db,
        owner=owner,
        starts_at=chicago_time(TODAY, 9),
        post_status=status,
        **ended_post_fields(db, clock, owner, status),
    )

    response = publish(client, firebase, owner, post_request(chicago_time(TODAY, 19)))

    assert response.status_code == 201, response.text
    new_post = db.get(SubPost, uuid.UUID(response.json()["id"]))
    assert (new_post.post_status, new_post.starts_on_local) == ("active", TODAY)
    db.refresh(earlier)
    assert earlier.post_status == status


@pytest.mark.page("F21", 9)
def test_two_posts_for_the_same_date_saved_at_once_leave_one_post(
    clock, committed_db, client, firebase, monkeypatch
):
    owner = make_owner(committed_db)
    committed_db.commit()
    headers = firebase.sign_in(owner)
    starts_at = chicago_time(GAME_DAY, 19)
    both_checked = Barrier(2)
    check_date = need_a_sub_post_service.validate_owner_live_post_date_limit

    # Each request finds no post on the date before either one saves.
    def check_then_wait(*args, **kwargs):
        check_date(*args, **kwargs)
        both_checked.wait(timeout=10)

    monkeypatch.setattr(
        need_a_sub_post_service, "validate_owner_live_post_date_limit", check_then_wait
    )
    with ThreadPoolExecutor(max_workers=2) as pool:
        submissions = [
            pool.submit(
                client.post,
                "/need-a-sub/posts",
                headers=headers,
                json=post_request(starts_at),
            )
            for _ in range(2)
        ]
        responses = [submission.result(timeout=30) for submission in submissions]

    assert sorted(response.status_code for response in responses) == [201, 409]
    [refusal] = [response for response in responses if response.status_code == 409]
    assert refusal.json()["detail"] == DATE_CONFLICT
    committed_db.expire_all()
    posts = committed_db.scalars(
        select(SubPost).where(SubPost.owner_user_id == owner.id)
    ).all()
    assert len(posts) == 1


@pytest.mark.page("F21", 9)
def test_the_date_check_finds_the_owners_active_post_on_that_date_only(
    clock, db, client, firebase
):
    owner = make_owner(db)
    existing = make_sub_post(db, owner=owner, starts_at=chicago_time(GAME_DAY, 19))
    headers = firebase.sign_in(owner)

    def mine_on(day):
        response = client.get(
            "/need-a-sub/posts/cards",
            params={"view": "mine", "starts_on": day.isoformat(), "limit": 1},
            headers=headers,
        )
        assert response.status_code == 200
        return [post["id"] for post in response.json()["posts"]]

    assert mine_on(GAME_DAY) == [str(existing.id)]
    assert mine_on(date(2026, 6, 19)) == []
