"""F21 who may publish a Need a Sub post."""

from datetime import date

import pytest
from sqlalchemy import select

from backend.models import SubPost, SubPostRequest
from backend.tests.factories import make_sub_post, make_sub_post_request

from .conftest import (
    chicago_time,
    make_owner,
    post_request,
    posting_state,
    publish,
)

GAME_DAY = date(2026, 6, 18)


@pytest.mark.page("F21", 5)
def test_a_signed_out_visitor_cannot_publish(clock, db, client):
    before = posting_state(db)

    response = client.post(
        "/need-a-sub/posts", json=post_request(chicago_time(GAME_DAY, 19))
    )

    assert response.status_code == 401
    assert posting_state(db) == before


@pytest.mark.page("F21", 5)
def test_an_owner_whose_email_is_not_verified_cannot_publish(
    clock, db, client, firebase
):
    owner = make_owner(db)
    before = posting_state(db)

    response = publish(
        client,
        firebase,
        owner,
        post_request(chicago_time(GAME_DAY, 19)),
        email_verified=False,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert posting_state(db) == before


@pytest.mark.page("F21", 5)
def test_an_owner_whose_account_is_pending_deletion_cannot_publish(
    clock, db, client, firebase
):
    # Deleting an account first marks it pending deletion; its sign-in still
    # works until the Firebase account is removed.
    owner = make_owner(db, account_status="pending_deletion")
    before = posting_state(db)

    response = publish(
        client, firebase, owner, post_request(chicago_time(GAME_DAY, 19))
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found."
    assert posting_state(db) == before


@pytest.mark.page("F21", 11)
def test_a_suspended_owner_cannot_create_another_post_and_the_existing_one_is_unchanged(
    clock, db, client, firebase
):
    owner = make_owner(db, account_status="suspended")
    existing = make_sub_post(db, owner=owner, starts_at=chicago_time(GAME_DAY, 19))
    sub = make_owner(db)
    make_sub_post_request(db, post=existing, requester=sub)
    before = posting_state(db)

    response = publish(
        client, firebase, owner, post_request(chicago_time(date(2026, 6, 19), 19))
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Active account required."
    assert posting_state(db) == before
    db.refresh(existing)
    assert existing.post_status == "active"
    assert db.scalars(select(SubPost)).all() == [existing]
    [request] = db.scalars(select(SubPostRequest)).all()
    assert request.request_status == "confirmed"
