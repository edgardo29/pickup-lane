"""F21 what publishing a complete Need a Sub post creates."""

import uuid
from datetime import date

import pytest
from sqlalchemy import select

from backend.models import (
    Payment,
    SubPost,
    SubPostPosition,
    SubPostStatusHistory,
)

from .conftest import chicago_time, make_owner, post_request, publish

GAME_DAY = date(2026, 6, 18)


def published_post(db, response):
    assert response.status_code == 201, response.text
    return db.get(SubPost, uuid.UUID(response.json()["id"]))


@pytest.mark.page("F21", 3)
def test_publishing_a_complete_post_creates_one_active_post_with_its_sub_needs(
    clock, db, client, firebase
):
    owner = make_owner(db)
    starts_at = chicago_time(GAME_DAY, 19)

    post = published_post(db, publish(client, firebase, owner, post_request(starts_at)))

    assert post.owner_user_id == owner.id
    assert post.post_status == "active"
    assert post.public_visibility_status == "visible"
    assert (post.starts_at, post.starts_on_local) == (starts_at, GAME_DAY)
    assert (
        post.format_label,
        post.skill_level,
        post.game_player_group,
        post.environment_type,
    ) == ("7v7", "intermediate", "coed", "outdoor")
    assert (
        post.location_name,
        post.address_line_1,
        post.city,
        post.state,
        post.postal_code,
    ) == ("Harrison Park", "1824 S Wood St", "Chicago", "IL", "60608")
    assert post.subs_needed == 3
    positions = db.scalars(
        select(SubPostPosition)
        .where(SubPostPosition.sub_post_id == post.id)
        .order_by(SubPostPosition.sort_order)
    ).all()
    assert [
        (row.position_label, row.player_group, row.spots_needed) for row in positions
    ] == [("field_player", "open", 2), ("goalkeeper", "open", 1)]
    history = db.scalars(
        select(SubPostStatusHistory).where(SubPostStatusHistory.sub_post_id == post.id)
    ).all()
    assert [(row.old_status, row.new_status) for row in history] == [(None, "active")]
    assert db.scalars(select(SubPost)).all() == [post]


@pytest.mark.page("F21", 3)
def test_optional_neighborhood_price_and_notes_are_saved_when_given_and_empty_when_not(
    clock, db, client, firebase
):
    owner = make_owner(db)

    with_extras = published_post(
        db,
        publish(
            client,
            firebase,
            owner,
            post_request(
                chicago_time(GAME_DAY, 19),
                neighborhood="Pilsen",
                price_due_at_venue_cents=800,
                notes="Bring a dark shirt.",
            ),
        ),
    )
    without_extras = published_post(
        db,
        publish(
            client,
            firebase,
            owner,
            post_request(chicago_time(date(2026, 6, 19), 19)),
        ),
    )

    assert (
        with_extras.neighborhood,
        with_extras.price_due_at_venue_cents,
        with_extras.notes,
    ) == ("Pilsen", 800, "Bring a dark shirt.")
    assert (
        without_extras.neighborhood,
        without_extras.price_due_at_venue_cents,
        without_extras.notes,
    ) == (None, 0, None)
    # The price is paid at the venue; publishing takes no payment.
    assert (
        db.scalars(select(Payment).where(Payment.payer_user_id == owner.id)).all() == []
    )


@pytest.mark.page("F21", 3)
def test_the_new_posts_public_card_shows_no_street_address_or_notes(
    clock, db, client, firebase
):
    owner = make_owner(db)
    published_post(
        db,
        publish(
            client,
            firebase,
            owner,
            post_request(chicago_time(GAME_DAY, 19), notes="Gate code 4421."),
        ),
    )

    response = client.get(
        "/need-a-sub/posts/cards", params={"starts_on": GAME_DAY.isoformat()}
    )

    assert response.status_code == 200
    [card] = response.json()["posts"]
    assert card["location_name"] == "Harrison Park"
    assert "address_line_1" not in card
    assert "notes" not in card
    assert "owner_user_id" not in card
