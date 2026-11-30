"""F16 who can read a game's details, player list, and host payment methods."""

import uuid
from datetime import timedelta

import pytest

from backend.models import CommunityGameDetail
from backend.tests.conftest import database_now
from backend.tests.pages.game_details.conftest import (
    VENMO,
    admin,
    book_official_game,
    community_booking,
    hosted_game,
    official_game,
    paying_player,
    player,
    waitlisted_player,
)


def payment_details(client, game, headers=None):
    return client.get(
        f"/community-game-details?game_id={game.id}", headers=headers or {}
    )


def hide_game(db, game):
    game.public_visibility_status = "hidden"
    db.commit()


@pytest.mark.page("F16", 1)
def test_visible_official_game_details_are_returned_without_sign_in(clock, db, client):
    game = official_game(db, starts_at=clock.now + timedelta(days=2))

    response = client.get(f"/games/{game.id}")

    assert response.status_code == 200, response.text
    assert (response.json()["id"], response.json()["game_type"]) == (
        str(game.id),
        "official",
    )
    assert response.json()["title"] == game.title
    assert response.json()["price_per_player_cents"] == 1000


@pytest.mark.page("F16", 1)
def test_visible_community_game_details_are_returned_without_sign_in(clock, db, client):
    game, _host = hosted_game(clock, db)

    response = client.get(f"/games/{game.id}")

    assert response.status_code == 200, response.text
    assert (response.json()["id"], response.json()["game_type"]) == (
        str(game.id),
        "community",
    )
    assert response.json()["title"] == game.title


@pytest.mark.page("F16", 1)
def test_signed_out_visitor_gets_roster_totals_without_player_names(clock, db, client):
    game, _host = hosted_game(clock, db)
    community_booking(db, game)

    response = client.get(f"/games/{game.id}")

    assert response.status_code == 200, response.text
    assert response.json()["roster_counts"] == {
        "occupied_spots": 2,
        "spots_remaining": 12,
        "waitlist_count": 0,
    }
    assert "participants" not in response.json()
    assert response.json()["host_user_id"] is None


@pytest.mark.page("F16", 2)
def test_host_payment_methods_are_returned_for_an_off_app_payment_game(
    clock, db, client
):
    game, _host = hosted_game(clock, db)

    response = payment_details(client, game)

    assert response.status_code == 200, response.text
    assert response.json()[0]["payment_methods_snapshot"] == [VENMO]
    assert response.json()[0]["payment_text_moderation_status"] == "visible"


@pytest.mark.page("F16", 2)
def test_payment_methods_staff_have_hidden_are_not_returned(clock, db, client):
    game, _host = hosted_game(clock, db)
    staff = admin(db)
    row = db.query(CommunityGameDetail).filter_by(game_id=game.id).one()
    row.payment_text_moderation_status = "hidden"
    row.payment_text_hidden_at = clock.now
    row.payment_text_hidden_by_user_id = staff.id
    row.payment_text_hidden_reason = "Off-platform payment link"
    db.commit()

    response = payment_details(client, game)

    assert response.status_code == 200, response.text
    assert response.json()[0]["payment_methods_snapshot"] == []
    assert response.json()[0]["payment_text_moderation_status"] == "hidden"


@pytest.mark.page("F16", 3)
def test_signed_in_viewer_can_load_the_player_list(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    viewer = player(db)

    response = client.get(
        f"/games/{game.id}/participants", headers=firebase.sign_in(viewer)
    )

    assert response.status_code == 200, response.text
    assert sorted(row["participant_type"] for row in response.json()) == [
        "host",
        "registered_user",
    ]
    assert str(booked.id) in [row["user_id"] for row in response.json()]


@pytest.mark.page("F16", 3)
def test_signed_out_visitor_cannot_load_the_player_list(clock, db, client):
    game, _host = hosted_game(clock, db)

    response = client.get(f"/games/{game.id}/participants")

    assert response.status_code == 401


@pytest.mark.page("F16", 12)
def test_a_missing_game_is_not_found(db, client):
    response = client.get(f"/games/{uuid.uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Game not found."


@pytest.mark.page("F16", 12)
def test_a_hidden_game_is_not_found_for_a_signed_out_visitor(clock, db, client):
    game, _host = hosted_game(clock, db)
    hide_game(db, game)

    response = client.get(f"/games/{game.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Game not found."


@pytest.mark.page("F16", 12)
def test_a_hidden_game_is_not_found_for_an_unrelated_signed_in_user(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    hide_game(db, game)

    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(player(db)))

    assert response.status_code == 404
    assert response.json()["detail"] == "Game not found."


@pytest.mark.page("F16", 12)
def test_a_hidden_games_roster_and_payment_methods_are_not_disclosed(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    hide_game(db, game)
    headers = firebase.sign_in(player(db))

    roster = client.get(f"/games/{game.id}/participants", headers=headers)
    payment = payment_details(client, game, headers)

    assert (roster.status_code, payment.status_code) == (404, 404)
    assert "@test-host" not in roster.text + payment.text


@pytest.mark.page("F16", 13)
def test_the_host_can_open_a_hidden_game(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    hide_game(db, game)

    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(host))

    assert response.status_code == 200, response.text
    assert response.json()["public_visibility_status"] == "hidden"


@pytest.mark.page("F16", 13)
def test_a_current_participant_can_open_a_hidden_game(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    hide_game(db, game)

    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(booked))

    assert response.status_code == 200, response.text
    assert response.json()["id"] == str(game.id)


@pytest.mark.page("F16", 13)
def test_staff_can_open_a_hidden_game(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    hide_game(db, game)

    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(admin(db)))

    assert response.status_code == 200, response.text
    assert response.json()["id"] == str(game.id)


@pytest.mark.page("F16", 13)
def test_a_waitlist_member_opens_a_hidden_game_but_not_its_player_list(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db, total_spots=2)
    community_booking(db, game)
    waiting = waitlisted_player(client, firebase, db, game)
    hide_game(db, game)
    headers = firebase.sign_in(waiting)

    detail = client.get(f"/games/{game.id}", headers=headers)
    roster = client.get(f"/games/{game.id}/participants", headers=headers)

    assert detail.status_code == 200, detail.text
    assert roster.status_code == 404


@pytest.mark.page("F16", 16)
def test_a_cancelled_games_details_stay_available_as_cancelled(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    cancelled = client.post(
        f"/games/{game.id}/cancel", headers=firebase.sign_in(host), json={}
    )
    assert cancelled.status_code == 200, cancelled.text

    response = client.get(f"/games/{game.id}")

    assert response.status_code == 200, response.text
    assert response.json()["game_status"] == "cancelled"


@pytest.mark.page("F16", 19)
def test_an_unverified_email_can_read_a_public_game(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    reader = player(db)

    response = client.get(
        f"/games/{game.id}", headers=firebase.sign_in(reader, email_verified=False)
    )

    assert response.status_code == 200, response.text
    assert response.json()["id"] == str(game.id)


def hidden_game_player_list(client, firebase, game, viewer):
    return client.get(
        f"/games/{game.id}/participants", headers=firebase.sign_in(viewer)
    )


@pytest.mark.page("F16", 13)
def test_the_host_can_load_a_hidden_games_player_list(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    community_booking(db, game)
    hide_game(db, game)

    response = hidden_game_player_list(client, firebase, game, host)

    assert response.status_code == 200, response.text
    assert sorted(row["participant_type"] for row in response.json()) == [
        "host",
        "registered_user",
    ]


@pytest.mark.page("F16", 13)
def test_a_current_participant_can_load_a_hidden_games_player_list(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    hide_game(db, game)

    response = hidden_game_player_list(client, firebase, game, booked)

    assert response.status_code == 200, response.text
    assert sorted(row["participant_type"] for row in response.json()) == [
        "host",
        "registered_user",
    ]


@pytest.mark.page("F16", 13)
def test_staff_can_load_a_hidden_games_player_list(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    community_booking(db, game)
    hide_game(db, game)

    response = hidden_game_player_list(client, firebase, game, admin(db))

    assert response.status_code == 200, response.text
    assert sorted(row["participant_type"] for row in response.json()) == [
        "host",
        "registered_user",
    ]


@pytest.mark.page("F16", 13)
def test_a_player_in_the_middle_of_checkout_can_open_a_hidden_game(
    db, client, firebase, stripe
):
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    paying, card = paying_player(db)
    stripe.confirm_status = "processing"
    book_official_game(client, firebase, game, paying, card)
    hide_game(db, game)

    response = client.get(f"/games/{game.id}", headers=firebase.sign_in(paying))

    assert response.status_code == 200, response.text
    assert response.json()["public_visibility_status"] == "hidden"
