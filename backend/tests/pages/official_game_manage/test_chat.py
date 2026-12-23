"""F30 the Chat tab's moderation of an official game's chat (Section 3.8)."""

import uuid

import pytest

from backend.models import ChatMessage, GameChat
from backend.tests.pages.official_game_manage.conftest import (
    HISTORICAL_STATUSES,
    admin,
    booked_player,
    game_records,
    make_historical,
    official_game,
    start_at_database_time,
)


def chatty_game(clock, db, client, firebase, bodies):
    """An official game whose players booked it with a card and sent these chat messages.

    Chat allows five messages a minute per sender, so the messages are spread
    over as many players as needed; the first player sends the first five.
    """
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    members = [
        booked_player(client, firebase, db, game)[0]
        for _ in range(max(1, -(-len(bodies) // 5)))
    ]
    chat = client.post(
        f"/game-chats/for-game/{game.id}", headers=firebase.sign_in(members[0]), json={}
    ).json()
    ids = []
    for index, body in enumerate(bodies):
        sent = client.post(
            "/chat-messages",
            headers=firebase.sign_in(members[index // 5]),
            json={"chat_id": chat["id"], "message_body": body},
        )
        assert sent.status_code == 201, sent.text
        ids.append(sent.json()["id"])
    return game, members[0], chat, ids


def messages(client, firebase, staff, game, view, offset=0):
    response = client.get(
        f"/admin/official-games/{game.id}/chat/messages",
        headers=firebase.sign_in(staff),
        params={"view": view, "offset": offset},
    )
    assert response.status_code == 200, response.text
    return response.json()


def moderate(client, firebase, staff, game, message_id, action, reason=None):
    body = {"idempotency_key": f"test-{uuid.uuid4().hex}"}
    if reason is not None:
        body["reason"] = reason
    return client.post(
        f"/admin/official-games/{game.id}/chat/messages/{message_id}/{action}",
        headers=firebase.sign_in(staff),
        json=body,
    )


def message_row(db, message_id):
    db.expire_all()
    return db.get(ChatMessage, uuid.UUID(message_id))


FLAGGED = "Call me at 312-555-0199"
DETECTIONS = [
    {"category": "phone_number", "severity": "medium"},
    {"category": "off_platform_contact", "severity": "medium"},
]


def chat_summary(client, firebase, staff, game):
    response = client.get(
        f"/admin/official-games/{game.id}/chat/summary",
        headers=firebase.sign_in(staff),
    )
    assert response.status_code == 200, response.text
    return response.json()


def end_game_and_chat(clock, db, client, firebase, staff, game, chat, game_status):
    """The game ends and its chat closes, as cancelling a game does."""
    make_historical(clock, db, client, firebase, staff, game, game_status)
    chat_row = db.get(GameChat, uuid.UUID(chat["id"]))
    if game_status != "cancelled":
        # State set by hand: no app workflow reaches it yet
        chat_row.chat_status = "closed"
        chat_row.closed_at = clock.now
        db.commit()
    assert chat_row.chat_status == "closed"


@pytest.mark.page("F30", 50)
@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
def test_historical_chat_messages_remain_visible_to_staff(
    clock, db, client, firebase, stripe, game_status
):
    staff = admin(db)
    game, _member, chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])
    end_game_and_chat(clock, db, client, firebase, staff, game, chat, game_status)

    response = client.get(
        f"/admin/official-games/{game.id}/chat/messages",
        headers=firebase.sign_in(staff),
        params={"view": "all"},
    )

    assert response.status_code == 200, response.text
    assert [
        (row["id"], row["visibility_status"], row["review_status"])
        for row in response.json()["messages"]
    ] == [(ids[0], "visible", "needs_review")]


@pytest.mark.page("F30", 50)
@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
def test_historical_chat_summary_keeps_status_and_message_counts(
    clock, db, client, firebase, stripe, game_status
):
    staff = admin(db)
    game, _member, chat, _ids = chatty_game(clock, db, client, firebase, [FLAGGED])
    end_game_and_chat(clock, db, client, firebase, staff, game, chat, game_status)

    response = client.get(
        f"/admin/official-games/{game.id}/chat/summary",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert response.json() == {
        "chat_status": "closed",
        "message_count": 1,
        "needs_review_count": 1,
        "removed_count": 0,
    }


def flagged(number):
    """A message the chat flags for review: it shares a phone number."""
    return f"Call me at 312-555-01{number:02d}"


@pytest.mark.page("F30", 37)
def test_the_chat_summary_counts_visible_needs_review_and_removed_messages(
    clock, db, client, firebase, stripe
):
    """Section 3.8: the chat summary shows the chat status and message counts."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(
        clock,
        db,
        client,
        firebase,
        ["See you there", "Bring water", "Running late", flagged(1), flagged(2)],
    )
    assert (
        moderate(
            client, firebase, staff, game, ids[0], "remove", reason="Off topic"
        ).status_code
        == 200
    )

    summary = chat_summary(client, firebase, staff, game)

    assert summary == {
        "chat_status": "active",
        "message_count": 4,
        "needs_review_count": 2,
        "removed_count": 1,
    }


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 31)
def test_messages_are_listed_by_view_twenty_at_a_time(
    clock, db, client, firebase, stripe
):
    """Section 3.8: all, needs review, and removed views, 20 messages a page."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(
        clock,
        db,
        client,
        firebase,
        ["See you there", "Bring water", "Running late"]
        + [flagged(number) for number in range(25)],
    )
    removed_id, needs_review_ids = ids[0], ids[3:]
    assert (
        moderate(
            client, firebase, staff, game, removed_id, "remove", reason="Off topic"
        ).status_code
        == 200
    )

    pages = {
        view: [
            messages(client, firebase, staff, game, view),
            messages(client, firebase, staff, game, view, offset=20),
        ]
        for view in ("all", "needs_review", "removed")
    }

    def listed(view):
        return [row["id"] for page in pages[view] for row in page["messages"]]

    assert [
        (page["total_count"], len(page["messages"]))
        for view in ("all", "needs_review", "removed")
        for page in pages[view]
    ] == [(28, 20), (28, 8), (25, 20), (25, 5), (1, 1), (1, 0)]
    assert sorted(listed("all")) == sorted(ids)
    assert sorted(listed("needs_review")) == sorted(needs_review_ids)
    assert listed("removed") == [removed_id]


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 27)
def test_opening_a_message_shows_its_full_text_and_state(
    clock, db, client, firebase, stripe
):
    """Section 3.8: a message shows its full text, visibility, review status, and flags."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])

    listed = messages(client, firebase, staff, game, "needs_review")["messages"][0]
    content = client.get(
        f"/admin/official-games/{game.id}/chat/messages/{ids[0]}/content",
        headers=firebase.sign_in(staff),
    )

    assert content.status_code == 200, content.text
    assert content.json() == {"id": ids[0], "message_body": FLAGGED}
    assert (listed["visibility_status"], listed["review_status"]) == (
        "visible",
        "needs_review",
    )
    assert listed["detections"] == DETECTIONS


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 27)
def test_marking_a_message_reviewed_clears_it_from_needs_review(
    clock, db, client, firebase, stripe
):
    """Section 3.8: Mark reviewed clears a message that needs review."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])

    response = moderate(client, firebase, staff, game, ids[0], "review")

    assert response.status_code == 200, response.text
    assert message_row(db, ids[0]).review_status == "reviewed"
    assert messages(client, firebase, staff, game, "needs_review")["messages"] == []


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 28)
def test_a_message_that_does_not_need_review_cannot_be_marked_reviewed(
    clock, db, client, firebase, stripe
):
    """Section 3.8: only messages needing review can be marked reviewed."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(
        clock, db, client, firebase, ["See you there"]
    )
    before = game_records(db)

    response = moderate(client, firebase, staff, game, ids[0], "review")

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Only messages needing review can be marked reviewed."
    )
    assert message_row(db, ids[0]).review_status == "clear"
    assert game_records(db) == before


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 29)
def test_removing_a_message_hides_it_from_players_and_their_unread_count(
    clock, db, client, firebase, stripe
):
    """Section 3.8: a removed message is hidden, reviewed, and not counted as unread."""
    staff = admin(db)
    game, _member, chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])
    reader, _booking = booked_player(client, firebase, db, game)

    response = moderate(
        client, firebase, staff, game, ids[0], "remove", reason="Personal number"
    )

    assert response.status_code == 200, response.text
    row = message_row(db, ids[0])
    assert (row.visibility_status, row.review_status, row.removed_source) == (
        "removed",
        "reviewed",
        "admin",
    )
    seen = client.get(
        "/chat-messages",
        headers=firebase.sign_in(reader),
        params={"chat_id": chat["id"]},
    )
    unread = client.get(
        f"/game-chats/{chat['id']}/read-state", headers=firebase.sign_in(reader)
    )
    assert seen.status_code == 200, seen.text
    assert [message["id"] for message in seen.json()] == []
    assert unread.json()["unread_count"] == 0


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 3)
def test_removing_a_message_needs_a_reason(clock, db, client, firebase, stripe):
    """Section 3.8: Remove needs a reason."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])
    before = game_records(db)

    response = moderate(client, firebase, staff, game, ids[0], "remove")

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert message_row(db, ids[0]).visibility_status == "visible"
    assert game_records(db) == before


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 3)
def test_restoring_a_message_needs_a_reason(clock, db, client, firebase, stripe):
    """Section 3.8: Restore needs a reason."""
    staff = admin(db)
    game, _member, _chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])
    removed = moderate(
        client, firebase, staff, game, ids[0], "remove", reason="Off topic"
    )
    assert removed.status_code == 200, removed.text
    before = game_records(db)

    response = moderate(client, firebase, staff, game, ids[0], "restore")

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert message_row(db, ids[0]).visibility_status == "removed"
    assert game_records(db) == before


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 29)
def test_restoring_an_admin_removed_message_shows_it_again(
    clock, db, client, firebase, stripe
):
    """Section 3.8: staff can restore a message staff removed."""
    staff = admin(db)
    game, member, chat, ids = chatty_game(clock, db, client, firebase, [FLAGGED])
    assert (
        moderate(
            client, firebase, staff, game, ids[0], "remove", reason="Off topic"
        ).status_code
        == 200
    )

    response = moderate(
        client, firebase, staff, game, ids[0], "restore", reason="Removed by mistake"
    )

    assert response.status_code == 200, response.text
    assert message_row(db, ids[0]).visibility_status == "visible"
    seen = client.get(
        "/chat-messages",
        headers=firebase.sign_in(member),
        params={"chat_id": chat["id"]},
    )
    assert seen.status_code == 200, seen.text
    assert [(message["id"], message["message_body"]) for message in seen.json()] == [
        (ids[0], FLAGGED)
    ]


@pytest.mark.page("F30", 37)
@pytest.mark.page("F33", 30)
def test_a_message_its_sender_removed_cannot_be_restored(
    clock, db, client, firebase, stripe
):
    """Section 3.8: only a message staff removed can be restored."""
    staff = admin(db)
    game, member, _chat, ids = chatty_game(
        clock, db, client, firebase, ["Wrong game, sorry"]
    )
    row = message_row(db, ids[0])
    # State set by hand: no app workflow reaches it yet
    row.visibility_status = "removed"
    row.removed_at = clock.now
    row.removed_source = "sender"
    row.removed_by_user_id = member.id
    db.commit()
    before = game_records(db)

    response = moderate(
        client, firebase, staff, game, ids[0], "restore", reason="Restore it"
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Only messages removed by an admin can be restored."
    )
    assert message_row(db, ids[0]).visibility_status == "removed"
    assert game_records(db) == before
