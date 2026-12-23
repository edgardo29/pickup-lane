"""F30 sensitive admin views recorded before the data is shown (Section 3.10)."""

import uuid

import pytest
from sqlalchemy import select

from backend.models import AdminAction
from backend.tests.pages.official_game_manage.conftest import (
    admin,
    booked_an_hour_ago,
    booked_player,
    booking_for,
    edit_official_game,
    game_records,
    official_game,
    roster_spot,
    staff_added_player,
    start_at_database_time,
)

UNAVAILABLE = "Administrative audit recording is unavailable."


def cannot_record_views(monkeypatch):
    """The audit log cannot open its own session, as when its database is down."""
    from backend.services import admin_action_service

    def unreachable():
        raise ConnectionError("audit database unreachable")

    monkeypatch.setattr(admin_action_service, "SessionLocal", unreachable)


def change_request(clock, db, client, firebase, staff, game):
    """A player staff added asks to leave after staff changed the game."""
    user = staff_added_player(client, firebase, db, staff, game)
    booking = booking_for(db, game, user)
    booked_an_hour_ago(clock, booking)
    db.commit()
    edit_official_game(db, game, staff, skill_level="advanced")
    response = client.post(
        f"/games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(user),
        json={"relief_choice": "game_credit"},
    )
    assert response.status_code == 201, response.text
    return response.json()["id"], roster_spot(db, game, user)


def views(db, staff):
    return sorted(
        (
            row.action_type,
            row.target_game_id,
            row.target_participant_id,
            row.target_message_id,
        )
        for row in db.scalars(
            select(AdminAction).where(
                AdminAction.admin_user_id == staff.id,
                AdminAction.action_type.like("read_%")
                | AdminAction.action_type.like("reveal_%"),
            )
        )
    )


def error_only(response):
    """The answer carries the error and nothing else."""
    return set(response.json()) <= {"detail", "code", "message", "correlation_id"}


def chat_message(client, firebase, db, game):
    """A player who booked the game opens its chat and sends one message."""
    member, _booking = booked_player(client, firebase, db, game)
    headers = firebase.sign_in(member)
    chat = client.post(
        f"/game-chats/for-game/{game.id}", headers=headers, json={}
    ).json()
    sent = client.post(
        "/chat-messages",
        headers=headers,
        json={"chat_id": chat["id"], "message_body": "Hi all"},
    )
    assert sent.status_code == 201, sent.text
    return sent.json()


@pytest.mark.parametrize(
    "tab, action_type",
    [
        ("bookings", "read_admin_official_game_bookings"),
        ("waitlist", "read_admin_official_game_waitlist"),
        ("money", "read_admin_official_game_money"),
    ],
)
@pytest.mark.page("F30", 48)
def test_opening_a_tab_records_a_view_of_the_game(
    clock, committed_db, client, firebase, tab, action_type
):
    """Section 3.10: opening the Bookings, Waitlist, or Money tab is recorded."""
    # The audit log saves each view in its own session, a separate connection.
    db = committed_db
    staff = admin(db)
    game = official_game(clock, db)

    response = client.get(
        f"/admin/official-games/{game.id}/{tab}", headers=firebase.sign_in(staff)
    )

    assert response.status_code == 200, response.text
    assert views(db, staff) == [(action_type, game.id, None, None)]


@pytest.mark.page("F30", 48)
def test_opening_a_removal_preview_records_a_view_of_the_roster_row(
    clock, committed_db, client, firebase
):
    """Section 3.10: a removal preview is recorded for the admin and the roster row."""
    # The audit log saves each view in its own session, a separate connection.
    db = committed_db
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    spot = roster_spot(db, game, user)

    response = client.post(
        f"/admin/official-games/{game.id}/participants/{spot.id}/remove-preview",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert views(db, staff) == [
        ("read_admin_official_game_remove_preview", None, spot.id, None)
    ]


@pytest.mark.page("F30", 48)
def test_opening_the_cancellation_preview_records_a_view_of_the_game(
    clock, committed_db, client, firebase
):
    """Section 3.10: the cancellation preview is recorded for the admin and the game."""
    # The audit log saves each view in its own session, a separate connection.
    db = committed_db
    staff = admin(db)
    game = official_game(clock, db)

    response = client.post(
        f"/admin/official-games/{game.id}/cancel-preview",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert views(db, staff) == [
        ("read_admin_official_game_cancel_preview", game.id, None, None)
    ]


@pytest.mark.page("F30", 48)
def test_opening_a_change_request_preview_records_a_view_of_the_requester(
    clock, committed_db, client, firebase
):
    """Section 3.10: a change request's preview is recorded against the requester's place."""
    # The audit log saves each view in its own session, a separate connection.
    db = committed_db
    staff = admin(db)
    game = official_game(clock, db)
    request_id, spot = change_request(clock, db, client, firebase, staff, game)

    response = client.post(
        f"/admin/official-games/{game.id}/change-removal-requests/{request_id}/preview",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert views(db, staff) == [
        ("read_admin_official_game_remove_preview", None, spot.id, None)
    ]


@pytest.mark.page("F30", 49)
@pytest.mark.parametrize("tab", ["bookings", "waitlist", "money"])
def test_a_tab_whose_view_cannot_be_recorded_returns_an_error_and_no_data(
    clock, db, client, firebase, monkeypatch, tab
):
    staff = admin(db)
    game = official_game(clock, db)
    staff_added_player(client, firebase, db, staff, game)
    cannot_record_views(monkeypatch)

    response = client.get(
        f"/admin/official-games/{game.id}/{tab}", headers=firebase.sign_in(staff)
    )

    assert response.status_code == 503
    assert response.json()["detail"] == UNAVAILABLE
    assert error_only(response)


@pytest.mark.page("F30", 49)
@pytest.mark.parametrize("preview", ["removal", "cancellation", "change request"])
def test_a_preview_whose_view_cannot_be_recorded_returns_an_error_and_changes_nothing(
    clock, db, client, firebase, monkeypatch, preview
):
    staff = admin(db)
    game = official_game(clock, db)
    request_id, spot = change_request(clock, db, client, firebase, staff, game)
    base = f"/admin/official-games/{game.id}"
    path = {
        "removal": f"{base}/participants/{spot.id}/remove-preview",
        "cancellation": f"{base}/cancel-preview",
        "change request": f"{base}/change-removal-requests/{request_id}/preview",
    }[preview]
    before = game_records(db)
    cannot_record_views(monkeypatch)

    response = client.post(path, headers=firebase.sign_in(staff))

    assert response.status_code == 503
    assert response.json()["detail"] == UNAVAILABLE
    assert error_only(response)
    assert game_records(db) == before


@pytest.mark.page("F30", 48)
@pytest.mark.page("F33", 34)
def test_listing_chat_messages_is_recorded(
    clock, committed_db, client, firebase, stripe
):
    """Section 3.10: listing the chat messages is recorded as a view of the game chat."""
    # The audit log saves each view in its own session, a separate connection.
    db = committed_db
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    chat_message(client, firebase, db, game)

    response = client.get(
        f"/admin/official-games/{game.id}/chat/messages",
        headers=firebase.sign_in(staff),
        params={"view": "all"},
    )

    assert response.status_code == 200, response.text
    assert views(db, staff) == [("read_game_chat_moderation", game.id, None, None)]


@pytest.mark.page("F30", 48)
@pytest.mark.page("F33", 34)
def test_opening_a_message_full_text_is_recorded(
    clock, committed_db, client, firebase, stripe
):
    """Section 3.10: opening one message's full text is recorded for that message."""
    # The audit log saves each view in its own session, a separate connection.
    db = committed_db
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    message = chat_message(client, firebase, db, game)

    response = client.get(
        f"/admin/official-games/{game.id}/chat/messages/{message['id']}/content",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert views(db, staff) == [
        (
            "reveal_game_chat_message_content",
            game.id,
            None,
            uuid.UUID(message["id"]),
        )
    ]


@pytest.mark.page("F30", 49)
@pytest.mark.page("F33", 35)
def test_failed_chat_list_audit_returns_no_messages_or_changes(
    clock, db, client, firebase, stripe, monkeypatch
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    chat_message(client, firebase, db, game)
    before = game_records(db)
    before_views = views(db, staff)
    cannot_record_views(monkeypatch)

    response = client.get(
        f"/admin/official-games/{game.id}/chat/messages",
        headers=firebase.sign_in(staff),
        params={"view": "all"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == UNAVAILABLE
    assert error_only(response)
    assert b"Hi all" not in response.content
    assert game_records(db) == before
    assert views(db, staff) == before_views


@pytest.mark.page("F30", 49)
@pytest.mark.page("F33", 35)
def test_failed_chat_reveal_audit_returns_no_full_text_or_changes(
    clock, db, client, firebase, stripe, monkeypatch
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    message = chat_message(client, firebase, db, game)
    before = game_records(db)
    before_views = views(db, staff)
    cannot_record_views(monkeypatch)

    response = client.get(
        f"/admin/official-games/{game.id}/chat/messages/{message['id']}/content",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 503
    assert response.json()["detail"] == UNAVAILABLE
    assert error_only(response)
    assert b"Hi all" not in response.content
    assert game_records(db) == before
    assert views(db, staff) == before_views
