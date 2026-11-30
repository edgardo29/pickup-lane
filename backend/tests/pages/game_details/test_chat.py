"""F16 who can use game chat, and what a message must be."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import ChatMessage, GameChat
from backend.tests.conftest import database_now
from backend.tests.pages.game_details.conftest import (
    admin,
    book_official_game,
    community_booking,
    hosted_game,
    official_game,
    paying_player,
    player,
    staff_added_player,
    start_at_database_time,
    waitlisted_player,
)


def open_chat(client, game, headers):
    return client.post(f"/game-chats/for-game/{game.id}", headers=headers, json={})


def send(client, chat_id, headers, body="See you there"):
    return client.post(
        "/chat-messages",
        headers=headers,
        json={"chat_id": chat_id, "message_body": body},
    )


def message_bodies(db):
    return db.scalars(select(ChatMessage.message_body)).all()


@pytest.mark.page("F16", 3)
def test_the_host_can_open_the_game_chat(clock, db, client, firebase):
    game, host = hosted_game(clock, db)

    response = open_chat(client, game, firebase.sign_in(host))

    assert response.status_code == 200, response.text
    assert response.json()["game_id"] == str(game.id)


@pytest.mark.page("F16", 3)
def test_a_confirmed_player_can_open_the_game_chat(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)

    response = open_chat(client, game, firebase.sign_in(booked))

    assert response.status_code == 200, response.text
    assert response.json()["game_id"] == str(game.id)


@pytest.mark.page("F16", 3)
def test_a_waitlisted_player_cannot_open_the_game_chat(clock, db, client, firebase):
    game, _host = hosted_game(clock, db, total_spots=2)
    community_booking(db, game)
    waiting = waitlisted_player(client, firebase, db, game)

    response = open_chat(client, game, firebase.sign_in(waiting))

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Only confirmed players and the host can use game chat."
    )
    assert db.scalar(select(func.count(GameChat.id))) == 0


@pytest.mark.page("F16", 3)
def test_a_signed_out_visitor_cannot_open_the_game_chat(clock, db, client):
    game, _host = hosted_game(clock, db)

    response = open_chat(client, game, {})

    assert response.status_code == 401
    assert db.scalar(select(func.count(GameChat.id))) == 0


@pytest.mark.page("F16", 3)
def test_a_user_with_no_place_in_the_game_cannot_open_its_chat(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)

    response = open_chat(client, game, firebase.sign_in(player(db)))

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Only confirmed players and the host can use game chat."
    )
    assert db.scalar(select(func.count(GameChat.id))) == 0


@pytest.mark.page("F16", 10)
def test_a_valid_text_message_is_added_to_the_chat(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    headers = firebase.sign_in(host)
    chat_id = open_chat(client, game, headers).json()["id"]

    response = send(client, chat_id, headers, "Bring a white shirt")

    assert response.status_code == 201, response.text
    assert response.json()["message_body"] == "Bring a white shirt"
    assert message_bodies(db) == ["Bring a white shirt"]


@pytest.mark.page("F16", 10)
def test_opening_the_chat_clears_the_viewers_unread_state(clock, db, client, firebase):
    # Messages take PostgreSQL's time and reads the app's, so line them up.
    start_at_database_time(clock, db)
    game, host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    host_headers = firebase.sign_in(host)
    player_headers = firebase.sign_in(booked)
    chat_id = open_chat(client, game, host_headers).json()["id"]
    assert send(client, chat_id, host_headers).status_code == 201
    unread = client.get(f"/game-chats/{chat_id}/read-state", headers=player_headers)
    assert unread.json()["unread_count"] == 1

    read = client.post(f"/game-chats/{chat_id}/read", headers=player_headers, json={})
    after = client.get(f"/game-chats/{chat_id}/read-state", headers=player_headers)

    assert read.status_code == 200, read.text
    assert after.json()["unread_count"] == 0


@pytest.mark.page("F16", 16)
def test_a_cancelled_game_rejects_chat(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    cancelled = client.post(
        f"/games/{game.id}/cancel", headers=firebase.sign_in(host), json={}
    )
    assert cancelled.status_code == 200, cancelled.text

    response = open_chat(client, game, firebase.sign_in(booked))

    assert response.status_code == 400
    assert response.json()["detail"] == "Only active games can create chat rooms."
    assert db.scalar(select(func.count(GameChat.id))) == 0


@pytest.mark.page("F16", 18)
def test_an_empty_message_is_rejected_without_being_added(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    headers = firebase.sign_in(host)
    chat_id = open_chat(client, game, headers).json()["id"]

    response = send(client, chat_id, headers, "   ")

    assert response.status_code == 400
    assert message_bodies(db) == []


@pytest.mark.page("F16", 18)
def test_an_oversized_message_is_rejected_without_being_added(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    headers = firebase.sign_in(host)
    chat_id = open_chat(client, game, headers).json()["id"]

    response = send(client, chat_id, headers, "x" * 301)

    assert response.status_code == 422
    assert message_bodies(db) == []


@pytest.mark.page("F16", 18)
def test_rapid_repeated_messages_are_rate_limited_without_being_added(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    headers = firebase.sign_in(host)
    chat_id = open_chat(client, game, headers).json()["id"]
    for index in range(5):
        assert send(client, chat_id, headers, f"Message {index}").status_code == 201

    response = send(client, chat_id, headers, "Message six")

    assert response.status_code == 429
    assert response.json()["detail"] == (
        "You can send up to 5 chat messages per minute. Try again shortly."
    )
    assert "Message six" not in message_bodies(db)
    assert len(message_bodies(db)) == 5


@pytest.mark.page("F16", 19)
def test_an_unverified_email_cannot_start_the_game_chat(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)

    response = open_chat(client, game, firebase.sign_in(booked, email_verified=False))

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert db.scalar(select(func.count(GameChat.id))) == 0


@pytest.mark.page("F16", 19)
def test_an_unverified_email_cannot_send_a_chat_message(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    chat_id = open_chat(client, game, firebase.sign_in(host)).json()["id"]

    response = send(
        client, chat_id, firebase.sign_in(booked, email_verified=False), "Hello"
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert message_bodies(db) == []


@pytest.mark.page("F16", 3)
def test_a_confirmed_player_staff_added_can_open_the_game_chat(
    clock, db, client, firebase
):
    game = official_game(db, starts_at=clock.now + timedelta(days=2))
    added = player(db)
    staff_added_player(db, game, admin(db), added)

    response = open_chat(client, game, firebase.sign_in(added))

    assert response.status_code == 200, response.text
    assert response.json()["game_id"] == str(game.id)


@pytest.mark.page("F16", 3)
def test_a_player_whose_payment_is_pending_cannot_open_the_game_chat(
    db, client, firebase, stripe
):
    game = official_game(db, starts_at=database_now(db) + timedelta(days=2))
    paying, card = paying_player(db)
    stripe.confirm_status = "processing"
    book_official_game(client, firebase, game, paying, card)

    response = open_chat(client, game, firebase.sign_in(paying))

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Only confirmed players and the host can use game chat."
    )
    assert db.scalar(select(func.count(GameChat.id))) == 0


@pytest.mark.page("F16", 3)
def test_a_player_who_left_cannot_open_the_game_chat(clock, db, client, firebase):
    game, _host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)
    left = client.post(
        f"/games/{game.id}/leave", headers=firebase.sign_in(booked), json={}
    )
    assert left.status_code == 200, left.text

    response = open_chat(client, game, firebase.sign_in(booked))

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Only confirmed players and the host can use game chat."
    )
    assert db.scalar(select(func.count(GameChat.id))) == 0
