"""F14 who can publish a community game."""

import uuid
from datetime import timedelta

import pytest

from backend.models import Game, SubPost
from backend.tests.factories import make_user

from .conftest import game_request, make_host, publish, publishing_state


@pytest.mark.page("F14", 6)
def test_a_signed_out_visitor_cannot_publish(clock, db, client):
    before = publishing_state(db)

    response = client.post(
        "/community-games/publish", json=game_request(clock.now + timedelta(days=3))
    )

    assert response.status_code == 401
    assert publishing_state(db) == before


@pytest.mark.page("F14", 6)
def test_a_host_whose_email_is_not_verified_cannot_publish(clock, db, client, firebase):
    host = make_host(db, email_verified_at=None)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(clock.now + timedelta(days=3)),
        email_verified=False,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 6)
def test_a_host_whose_hosting_is_restricted_cannot_publish(clock, db, client, firebase):
    host = make_host(db, hosting_status="restricted")
    before = publishing_state(db)

    response = publish(
        client, firebase, host, game_request(clock.now + timedelta(days=3))
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Your hosting access is restricted."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 6)
def test_a_suspended_host_cannot_publish(clock, db, client, firebase):
    host = make_host(db, account_status="suspended")
    before = publishing_state(db)

    response = publish(
        client, firebase, host, game_request(clock.now + timedelta(days=3))
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Active account required."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 16)
def test_a_newly_verified_account_can_publish_and_create_a_sub_post(
    clock, db, client, firebase
):
    # A new account is not yet eligible to host until its email is verified.
    player = make_user(db)
    assert (player.email_verified_at, player.hosting_status) == (None, "not_eligible")
    starts_at = clock.now + timedelta(days=3)

    game_response = publish(client, firebase, player, game_request(starts_at))
    post_response = client.post(
        "/need-a-sub/posts",
        headers=firebase.sign_in(player),
        json={
            "starts_at": starts_at.isoformat(),
            "ends_at": (starts_at + timedelta(hours=1)).isoformat(),
            "timezone": "America/Chicago",
            "format_label": "7v7",
            "game_player_group": "coed",
            "skill_level": "any",
            "environment_type": "outdoor",
            "location_name": "Harrison Park",
            "address_line_1": "1824 S Wood St",
            "city": "Chicago",
            "state": "IL",
            "postal_code": "60608",
            "subs_needed": 1,
            "positions": [
                {
                    "position_label": "field_player",
                    "player_group": "open",
                    "spots_needed": 1,
                    "sort_order": 0,
                }
            ],
        },
    )

    assert game_response.status_code == 201, game_response.text
    game = db.get(Game, uuid.UUID(game_response.json()["game"]["id"]))
    assert game.host_user_id == player.id
    assert post_response.status_code == 201, post_response.text
    post = db.get(SubPost, uuid.UUID(post_response.json()["id"]))
    assert post.owner_user_id == player.id
    db.refresh(player)
    assert player.hosting_status == "eligible"
