"""F30 staff processing of players' requests to leave a changed official game (Section 3.6)."""

import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event

import pytest
from fastapi import HTTPException
from psycopg.errors import ForeignKeyViolation, LockNotAvailable, UniqueViolation
from sqlalchemy import event, func, select, text
from sqlalchemy.exc import IntegrityError, OperationalError

from backend.database import SessionLocal
from backend.models import (
    AdminAction,
    Booking,
    Game,
    GameChangeRemovalRequest,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    MoneyIssue,
    Notification,
    Payment,
    Refund,
    User,
    WaitlistEntry,
)
from backend.schemas.admin_official_game_schema import AdminGameChangeRemovalProcess
from backend.services import player_cancellation_return_service
from backend.services.game_change_removal_processing_service import (
    process_game_change_removal,
)
from backend.services.game_credit_service import GameCreditLedgerError
from backend.tests.pages.official_game_manage.conftest import (
    GUEST_IN_CHECKOUT,
    HISTORICAL_STATUSES,
    add_guest_in_checkout,
    add_player,
    admin,
    assign_host,
    book,
    booked_an_hour_ago,
    booked_player,
    booking_for,
    cancel,
    edit_official_game,
    fill_spots,
    game_records,
    give_credit,
    give_credits,
    host_credits,
    issue_credit,
    join_waitlist,
    make_historical,
    official_game,
    paying_player,
    staff_credit_for_payment,
    start_at_database_time,
    stripe_answers_the_refunds,
    three_a_side_game,
)

REFUND = "original_payment_method"
CREDIT = "game_credit"
REASON = "Player cannot make the new time"
NO_LONGER_ELIGIBLE = (
    "This request is no longer eligible because the booking is no longer "
    "confirmed for the player who asked to leave."
)
CAN_STILL_PROCESS = "This request can still be processed. Process it instead."
STILL_IN_PROGRESS = (
    "A payment or refund is still in progress for this booking. "
    "Process the request once it finishes."
)


def players_asked_to_leave(
    clock,
    db,
    client,
    firebase,
    choices,
    *,
    credit_cents=0,
    starts_in=None,
    guests=0,
    minutes_apart=0,
):
    """Players booked a paid $10 game, staff changed it, and each asked to leave.

    Game credit a player holds pays first; their card pays the rest. Returns
    staff, the game, and each player's (user, booking, request ID).
    """
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db, starts_in=starts_in or timedelta(days=2))
    players = []
    for _choice in choices:
        user, card = paying_player(db)
        if credit_cents:
            give_credit(clock, db, client, firebase, user, credit_cents)
        book(
            client,
            firebase,
            game,
            user,
            card if credit_cents < 1000 * (1 + guests) else None,
            guests=guests,
        )
        booking = booking_for(db, game, user)
        booked_an_hour_ago(clock, booking)
        players.append((user, booking))
    db.commit()
    edit_official_game(db, game, staff, skill_level="advanced")
    requests = []
    for (user, booking), choice in zip(players, choices, strict=True):
        clock.move_to(clock.now + timedelta(minutes=minutes_apart))
        response = client.post(
            f"/games/{game.id}/change-removal-requests",
            headers=firebase.sign_in(user),
            json={"relief_choice": choice},
        )
        assert response.status_code == 201, response.text
        requests.append((user, booking, response.json()["id"]))
    return staff, game, requests


def requested_removal(clock, db, client, firebase, *, choice, **setup):
    """One player asked to leave the changed game."""
    staff, game, ((user, booking, request_id),) = players_asked_to_leave(
        clock, db, client, firebase, [choice], **setup
    )
    return staff, game, user, booking, request_id


def ask_to_leave(client, firebase, db, clock, staff, game, user):
    """Staff change the game, and the player asks to leave with a refund."""
    db.commit()
    edit_official_game(db, game, staff, skill_level="advanced")
    asked = client.post(
        f"/games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(user),
        json={"relief_choice": REFUND},
    )
    assert asked.status_code == 201, asked.text
    return asked.json()["id"]


def preview(client, firebase, staff, game, request_id):
    return client.post(
        f"/admin/official-games/{game.id}/change-removal-requests/{request_id}/preview",
        headers=firebase.sign_in(staff),
    )


def process(
    client,
    firebase,
    staff,
    game,
    request_id,
    *,
    headers=None,
    token=None,
    body=None,
):
    """Process a request, by default with the latest preview and a reason."""
    token = (
        token
        or preview(client, firebase, staff, game, request_id).json()["preview_token"]
    )
    return client.post(
        f"/admin/official-games/{game.id}/change-removal-requests/{request_id}/process",
        headers=headers or firebase.sign_in(staff),
        json={
            "preview_token": token,
            **(body if body is not None else {"reason": REASON}),
        },
    )


def closings(db, game):
    """Who closed a request as no longer eligible, and why."""
    db.expire_all()
    return [
        (action.admin_user_id, action.reason)
        for action in db.scalars(
            select(AdminAction).where(
                AdminAction.action_type == "close_game_change_removal_request",
                AdminAction.target_game_id == game.id,
            )
        )
    ]


def close(client, firebase, staff, game, request_id, reason="Player already left"):
    return client.post(
        f"/admin/official-games/{game.id}/change-removal-requests/{request_id}/close",
        headers=firebase.sign_in(staff),
        json={"reason": reason},
    )


def request_status(db, request_id):
    db.expire_all()
    return db.get(GameChangeRemovalRequest, uuid.UUID(request_id)).request_status


def party_statuses(db, booking):
    db.expire_all()
    return sorted(
        db.scalars(
            select(GameParticipant.participant_status).where(
                GameParticipant.booking_id == booking.id
            )
        )
    )


def refunds(db):
    return [
        (refund.amount_cents, refund.refund_status)
        for refund in db.scalars(select(Refund))
    ]


def credit_uses(db, booking):
    """The booking's credit uses, as (type, status, amount)."""
    db.expire_all()
    return sorted(
        (use.usage_type, use.usage_status, use.amount_cents)
        for use in db.scalars(
            select(GameCreditUsage).where(GameCreditUsage.booking_id == booking.id)
        )
    )


def removal_actions(db, game):
    db.expire_all()
    return [
        (action.admin_user_id, action.reason)
        for action in db.scalars(
            select(AdminAction).where(
                AdminAction.action_type == "admin_remove_player",
                AdminAction.target_game_id == game.id,
            )
        )
    ]


def leave(client, firebase, game, user):
    """The player leaves the game themselves from Game Details."""
    response = client.post(
        f"/games/{game.id}/leave",
        headers=firebase.sign_in(user),
        json={"relief_choice": REFUND},
    )
    assert response.status_code == 200, response.text


def remove_own_guest(client, firebase, game, user, choice):
    """The player removes their paid guest themselves from Game Details."""
    response = client.post(
        f"/games/{game.id}/guests/remove",
        headers=firebase.sign_in(user),
        json={"remove_count": 1, "relief_choice": choice},
    )
    assert response.status_code == 200, response.text


def money_state(db, user):
    """Refunds, the player's new credits, and every credit use, for no-change checks."""
    db.expire_all()
    return (
        refunds(db),
        new_credits(db, user),
        sorted(
            (use.usage_type, use.usage_status, use.amount_cents)
            for use in db.scalars(select(GameCreditUsage))
        ),
    )


def new_credits(db, user):
    return [
        (credit.amount_cents, credit.credit_reason)
        for credit in db.scalars(
            select(GameCredit).where(
                GameCredit.user_id == user.id,
                GameCredit.credit_reason != "admin_credit",
            )
        )
    ]


@pytest.mark.page("F30", 31)
def test_the_requests_are_listed_with_player_booking_relief_and_status(
    clock, db, client, firebase, stripe
):
    staff, game, requests = players_asked_to_leave(
        clock, db, client, firebase, [REFUND, CREDIT]
    )

    response = client.get(
        f"/admin/official-games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    keys = (
        "id",
        "booking_id",
        "booking_status",
        "requester_user_id",
        "requester_email",
        "relief_choice",
        "request_status",
        "party_size",
    )
    rows = response.json()["requests"]
    assert [row.get("booking_status") for row in rows] == ["confirmed", "confirmed"]
    assert sorted(tuple(row[key] for key in keys) for row in rows) == sorted(
        (
            request_id,
            str(booking.id),
            "confirmed",
            str(user.id),
            user.email,
            choice,
            "pending",
            1,
        )
        for (user, booking, request_id), choice in zip(
            requests, [REFUND, CREDIT], strict=True
        )
    )
    db.expire_all()
    assert [
        db.get(Booking, booking.id).booking_status for _user, booking, _id in requests
    ] == ["confirmed", "confirmed"]


@pytest.mark.page("F30", 31)
def test_the_requests_are_listed_page_by_page(clock, db, client, firebase, stripe):
    """backend-structure.md, Collections: every list enforces a page size."""
    staff, game, requests = players_asked_to_leave(
        clock, db, client, firebase, [REFUND, CREDIT, REFUND]
    )
    path = f"/admin/official-games/{game.id}/change-removal-requests"

    pages = [
        client.get(
            path,
            headers=firebase.sign_in(staff),
            params={"limit": 2, "offset": offset},
        )
        for offset in (0, 2)
    ]

    assert [page.status_code for page in pages] == [200, 200]
    answers = [page.json() for page in pages]
    assert [
        (len(answer["requests"]), answer["offset"], answer["limit"], answer["has_more"])
        for answer in answers
    ] == [(2, 0, 2, True), (1, 2, 2, False)]
    assert sorted(
        row["id"] for answer in answers for row in answer["requests"]
    ) == sorted(request_id for _user, _booking, request_id in requests)


@pytest.mark.page("F30", 31)
def test_finished_requests_stay_listed_newest_first(
    clock, db, client, firebase, stripe
):
    staff, game, requests = players_asked_to_leave(
        clock, db, client, firebase, [CREDIT, REFUND, REFUND], minutes_apart=5
    )
    (_, _, completed_id), (second_user, _, rejected_id), (_, _, pending_id) = requests
    assert process(client, firebase, staff, game, completed_id).status_code == 200
    leave(client, firebase, game, second_user)
    assert close(client, firebase, staff, game, rejected_id).status_code == 200

    response = client.get(
        f"/admin/official-games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert [
        (row["id"], row["request_status"]) for row in response.json()["requests"]
    ] == [
        (pending_id, "pending"),
        (rejected_id, "rejected"),
        (completed_id, "completed"),
    ]


@pytest.mark.page("F30", 31)
def test_only_the_games_own_requests_are_listed(clock, db, client, firebase, stripe):
    staff, game, ((_user, _booking, request_id),) = players_asked_to_leave(
        clock, db, client, firebase, [REFUND]
    )
    players_asked_to_leave(clock, db, client, firebase, [CREDIT])

    response = client.get(
        f"/admin/official-games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(staff),
    )

    assert response.status_code == 200, response.text
    assert [row["id"] for row in response.json()["requests"]] == [request_id]


@pytest.mark.page("F30", 31)
def test_a_request_cannot_name_a_game_other_than_its_bookings(
    clock, db, client, firebase, stripe
):
    """database-architecture.md: a request's game is always its booking's game."""
    start_at_database_time(clock, db)
    game = official_game(clock, db)
    other_game = official_game(clock, db)
    user, card = paying_player(db)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)

    with pytest.raises(IntegrityError) as refused, db.begin_nested():
        # Invalid data on purpose: checks the app refuses it
        db.add(
            GameChangeRemovalRequest(
                id=uuid.uuid4(),
                booking_id=booking.id,
                game_id=other_game.id,
                requester_user_id=user.id,
                relief_choice=REFUND,
            )
        )
        db.flush()

    assert isinstance(refused.value.orig, ForeignKeyViolation)
    assert db.scalar(select(func.count(GameChangeRemovalRequest.id))) == 0


def existing_and_second_request(
    clock, db, client, firebase, monkeypatch, existing_status
):
    """A booking's request in the given status, and a second one not yet saved."""
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    if existing_status == "rejected":
        leave(client, firebase, game, user)
        assert close(client, firebase, staff, game, request_id).status_code == 200
    elif existing_status != "pending":
        assert process(client, firebase, staff, game, request_id).status_code == 200
        if existing_status != "processing":
            answer = "succeeded" if existing_status == "completed" else "failed"
            stripe_answers_the_refunds(db, monkeypatch, answer)
    assert request_status(db, request_id) == existing_status
    existing = db.get(GameChangeRemovalRequest, uuid.UUID(request_id))
    second = GameChangeRemovalRequest(
        id=uuid.uuid4(),
        booking_id=booking.id,
        game_id=game.id,
        requester_user_id=user.id,
        relief_choice=CREDIT,
        request_status="pending",
    )
    return existing, second


def saved_requests(db):
    return sorted(
        db.execute(
            select(GameChangeRemovalRequest.id, GameChangeRemovalRequest.request_status)
        ).tuples()
    )


@pytest.mark.page("F30", 31)
@pytest.mark.page("F16", 21)
@pytest.mark.parametrize("active_status", ["pending", "processing", "failed"])
def test_a_booking_with_an_active_request_cannot_have_a_second(
    clock, db, client, firebase, stripe, monkeypatch, active_status
):
    existing, second = existing_and_second_request(
        clock, db, client, firebase, monkeypatch, active_status
    )

    with pytest.raises(IntegrityError) as refused, db.begin_nested():
        # Invalid data on purpose: checks the app refuses it
        db.add(second)
        db.flush()

    assert isinstance(refused.value.orig, UniqueViolation)
    assert saved_requests(db) == [(existing.id, active_status)]


@pytest.mark.page("F30", 31)
@pytest.mark.page("F16", 21)
@pytest.mark.parametrize("finished_status", ["completed", "rejected"])
def test_a_booking_whose_request_is_finished_can_have_a_new_one(
    clock, db, client, firebase, stripe, monkeypatch, finished_status
):
    existing, second = existing_and_second_request(
        clock, db, client, firebase, monkeypatch, finished_status
    )

    try:
        with db.begin_nested():
            # State set by hand: no app workflow reaches it yet
            db.add(second)
            db.flush()
    except IntegrityError:
        pytest.fail("The database refused a new request after a finished one.")

    assert saved_requests(db) == sorted(
        [(existing.id, finished_status), (second.id, "pending")]
    )


@pytest.mark.page("F30", 31)
@pytest.mark.page("F16", 21)
def test_a_submitted_request_has_not_removed_the_player_or_moved_money(
    clock, db, client, firebase, stripe
):
    _staff, _game, user, booking, _request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )

    db.expire_all()
    assert db.get(Booking, booking.id).booking_status == "confirmed"
    assert party_statuses(db, booking) == ["confirmed"]
    assert money_state(db, user) == ([], [], [])


@pytest.mark.page("F30", 31)
@pytest.mark.page("F16", 21)
def test_a_player_can_ask_to_leave_after_the_general_game_edit_changed_the_game(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, card = paying_player(db)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    booked_an_hour_ago(clock, booking)
    db.commit()
    edited = client.patch(
        f"/games/{game.id}",
        headers=firebase.sign_in(staff),
        json={"skill_level": "advanced"},
    )
    assert edited.status_code == 200, edited.text

    response = client.post(
        f"/games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(user),
        json={"relief_choice": REFUND},
    )

    assert response.status_code == 201, response.text
    saved = db.get(GameChangeRemovalRequest, uuid.UUID(response.json()["id"]))
    assert (saved.booking_id, saved.request_status) == (booking.id, "pending")
    listed = client.get(
        f"/admin/official-games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(staff),
    )
    assert listed.status_code == 200, listed.text
    assert [
        (row["id"], row["booking_id"], row["relief_choice"], row["request_status"])
        for row in listed.json()["requests"]
    ] == [(str(saved.id), str(booking.id), REFUND, "pending")]


@pytest.mark.page("F30", 32)
def test_processing_a_refund_request_removes_the_party_and_refunds_the_card(
    clock, db, client, firebase, stripe
):
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert refunds(db) == [(1000, "approved")]
    (refund,) = db.scalars(select(Refund)).all()
    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()
    assert refund.payment_id == payment.id
    assert refund.booking_id == booking.id
    assert (
        refund.origin_operation_key
        == f"game_change_removal:{request_id}:payment:{payment.id}"
    )


@pytest.mark.page("F30", 32)
def test_processing_after_staff_credited_the_payment_refunds_only_the_rest(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    staff_credit = staff_credit_for_payment(client, firebase, db, staff, booking, 400)

    shown = preview(client, firebase, staff, game, request_id)
    assert shown.status_code == 200, shown.text
    relief = shown.json()
    assert (
        relief["return_cents"],
        relief["cash_refund_cents"],
        relief["credit_restore_cents"],
        relief["credit_issue_cents"],
    ) == (600, 600, 0, 0)

    response = process(
        client, firebase, staff, game, request_id, token=relief["preview_token"]
    )

    assert response.status_code == 200, response.text
    assert refunds(db) == [(600, "approved")]
    (refund,) = db.scalars(select(Refund)).all()
    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()
    assert refund.payment_id == payment.id
    assert new_credits(db, user) == []
    assert credit_uses(db, booking) == []
    db.refresh(staff_credit)
    assert (staff_credit.amount_cents, staff_credit.available_cents) == (400, 400)
    assert party_statuses(db, booking) == ["removed"]
    assert db.get(Booking, booking.id).booking_status == "cancelled"


@pytest.mark.page("F30", 32)
def test_processing_a_credit_request_grants_the_full_amount_as_game_credit(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=CREDIT, credit_cents=400
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert refunds(db) == []
    assert new_credits(db, user) == [(1000, "official_game_changed")]
    assert credit_uses(db, booking) == [("redeem", "redeemed", 400)]
    (credit,) = db.scalars(
        select(GameCredit).where(GameCredit.source_booking_id == booking.id)
    ).all()
    assert credit.idempotency_key == f"game_change_removal:{request_id}:credit"


@pytest.mark.page("F30", 32)
def test_a_refund_request_for_a_card_and_credit_booking_refunds_the_card_and_restores_credit(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, credit_cents=400
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert refunds(db) == [(600, "approved")]
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 400),
        ("restore", "restored", 400),
    ]
    assert new_credits(db, user) == []
    assert db.scalars(
        select(GameCredit.available_cents).where(GameCredit.user_id == user.id)
    ).all() == [400]


@pytest.mark.page("F30", 32)
def test_a_request_is_processed_inside_the_usual_24_hour_cutoff(
    clock, db, client, firebase, stripe
):
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    clock.move_to(game.starts_at - timedelta(hours=12))

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert refunds(db) == [(1000, "approved")]


@pytest.mark.page("F30", 32)
@pytest.mark.parametrize("length", [999, 1000])
def test_processing_a_request_is_recorded(
    clock, db, client, firebase, stripe, monkeypatch, length
):
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    reason = "x" * length

    response = process(
        client, firebase, staff, game, request_id, body={"reason": reason}
    )

    assert response.status_code == 200, response.text
    db.expire_all()
    request = db.get(GameChangeRemovalRequest, uuid.UUID(request_id))
    assert request.processed_by_user_id == staff.id
    assert request.processing_started_at == clock.now
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")
    db.refresh(request)
    assert request.processed_at == clock.now
    assert [
        (
            action.admin_user_id,
            action.target_game_id,
            action.target_booking_id,
            action.reason,
            action.metadata_["game_change_removal_request_id"],
            action.metadata_["relief_choice"],
        )
        for action in db.scalars(
            select(AdminAction).where(AdminAction.action_type == "admin_remove_player")
        )
    ] == [(staff.id, game.id, booking.id, reason, request_id, REFUND)]


@pytest.mark.page("F30", 32)
@pytest.mark.parametrize(
    "body",
    [{}, {"reason": ""}, {"reason": "x" * 1001}],
    ids=["missing", "empty", "too long"],
)
def test_a_request_is_not_processed_without_a_valid_reason(
    clock, db, client, firebase, stripe, body
):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    before = game_records(db)

    response = process(
        client, firebase, staff, game, request_id, token=token, body=body
    )

    assert response.status_code == 422
    assert request_status(db, request_id) == "pending"
    assert game_records(db) == before


@pytest.mark.page("F30", 32)
def test_a_request_is_not_processed_with_a_reason_of_only_spaces(
    clock, db, client, firebase, stripe
):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    before = game_records(db)

    response = process(
        client, firebase, staff, game, request_id, token=token, body={"reason": "   "}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert request_status(db, request_id) == "pending"
    assert game_records(db) == before


@pytest.mark.page("F30", 32)
def test_processing_a_request_notifies_the_player_once(
    clock, db, client, firebase, stripe
):
    """Section 3.5: the removed player is notified."""
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert db.execute(
        select(Notification.user_id, Notification.related_game_id).where(
            Notification.notification_type == "game_player_removed_by_admin"
        )
    ).all() == [(user.id, game.id)]


def request_in_a_full_game(clock, db, client, firebase, stripe):
    """Six card-paid players fill a 3v3 game, one of them asked to leave after it
    changed, and another player waits with a saved card.
    """
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    players = fill_spots(client, firebase, db, game, 6)
    bookings = [booking_for(db, game, user) for user in players]
    booked_an_hour_ago(clock, *bookings)
    request_id = ask_to_leave(client, firebase, db, clock, staff, game, players[0])
    waiting = join_waitlist(client, firebase, db, stripe, game)
    entry = db.scalars(
        select(WaitlistEntry).where(WaitlistEntry.user_id == waiting.id)
    ).one()
    assert entry.waitlist_status == "active"
    return staff, game, bookings[0], request_id, waiting, entry


@pytest.mark.page("F30", 25)
def test_processing_a_request_in_a_full_game_advances_the_next_waiting_player(
    clock, db, client, firebase, stripe
):
    staff, game, _booking, request_id, _waiting, entry = request_in_a_full_game(
        clock, db, client, firebase, stripe
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(WaitlistEntry, entry.id).waitlist_status != "active"


@pytest.mark.page("F30", 28)
def test_a_request_is_not_processed_with_an_outdated_preview(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, guests=1
    )
    shown = preview(client, firebase, staff, game, request_id).json()
    assert shown["cash_refund_cents"] == 2000
    remove_own_guest(client, firebase, game, user, CREDIT)
    before = game_records(db)

    response = process(
        client, firebase, staff, game, request_id, token=shown["preview_token"]
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "The request's removal impact changed. Review the latest preview."
    )
    assert request_status(db, request_id) == "pending"
    assert party_statuses(db, booking) == ["cancelled", "confirmed"]
    assert game_records(db) == before


@pytest.mark.page("F30", 27)
def test_the_preview_waits_for_a_refund_still_in_progress(
    clock, db, client, firebase, stripe
):
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, guests=1
    )
    remove_own_guest(client, firebase, game, user, REFUND)

    response = preview(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    shown = response.json()
    assert (shown["can_process"], shown["can_close"], shown["blocking_reason"]) == (
        False,
        False,
        STILL_IN_PROGRESS,
    )


@pytest.mark.page("F30", 27)
def test_a_request_is_not_processed_while_a_refund_is_in_progress(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, guests=1
    )
    remove_own_guest(client, firebase, game, user, REFUND)
    before = game_records(db)

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 409
    assert response.json()["detail"] == STILL_IN_PROGRESS
    assert request_status(db, request_id) == "pending"
    assert party_statuses(db, booking) == ["cancelled", "confirmed"]
    assert game_records(db) == before


@pytest.mark.page("F30", 32)
def test_processing_a_refund_request_returns_only_the_value_still_owed(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, booking = booked_player(client, firebase, db, game, guests=1)
    booked_an_hour_ago(clock, booking)
    earlier_credit = issue_credit(client, firebase, db, staff, booking, 500)
    request_id = ask_to_leave(client, firebase, db, clock, staff, game, user)

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed", "removed"]
    assert refunds(db) == [(1500, "approved")]
    assert new_credits(db, user) == []
    db.refresh(earlier_credit)
    assert (earlier_credit.amount_cents, earlier_credit.available_cents) == (500, 500)


def credited_hosts_request(clock, db, client, firebase, choice, *, guests=1):
    """A player asked to leave, then staff made them host.

    Making them host returns their own spot's $10 as game credit, so only their
    guest's $10, if they have one, is left to return.
    """
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=choice, guests=guests
    )
    assignment = assign_host(client, firebase, staff, game, user)
    assert assignment.status_code == 200, assignment.text
    return staff, game, booking, request_id


def previewed_relief(shown):
    """What the preview says goes back: (total, card refund, new game credit)."""
    return (
        shown["return_cents"],
        shown["cash_refund_cents"],
        shown["credit_issue_cents"],
    )


@pytest.mark.page("F30", 58)
def test_a_credited_hosts_refund_request_refunds_only_the_guest(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, booking, request_id = credited_hosts_request(
        clock, db, client, firebase, REFUND
    )
    before = game_records(db)

    shown = preview(client, firebase, staff, game, request_id).json()
    assert previewed_relief(shown) == (1000, 1000, 0)

    response = process(
        client, firebase, staff, game, request_id, token=shown["preview_token"]
    )

    assert response.status_code == 200, response.text
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")
    assert refunds(db) == [(1000, "succeeded")]
    assert request_status(db, request_id) == "completed"
    assert party_statuses(db, booking) == ["removed", "removed"]
    assert db.get(Game, game.id).host_user_id is None
    after = game_records(db)
    for kept in ("GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 58)
def test_a_credited_hosts_credit_request_issues_credit_only_for_the_guest(
    clock, db, client, firebase, stripe
):
    staff, game, booking, request_id = credited_hosts_request(
        clock, db, client, firebase, CREDIT
    )
    before = game_records(db)

    shown = preview(client, firebase, staff, game, request_id).json()
    assert previewed_relief(shown) == (1000, 0, 1000)

    response = process(
        client, firebase, staff, game, request_id, token=shown["preview_token"]
    )

    assert response.status_code == 200, response.text
    after = game_records(db)
    assert [
        (credit.user_id, credit.credit_reason, credit.amount_cents)
        for credit in after["GameCredit"]
        if credit not in before["GameCredit"]
    ] == [(booking.buyer_user_id, "official_game_changed", 1000)]
    for kept in ("Refund", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert request_status(db, request_id) == "completed"
    assert party_statuses(db, booking) == ["removed", "removed"]
    assert db.get(Game, game.id).host_user_id is None
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 58)
@pytest.mark.parametrize("choice", [REFUND, CREDIT])
def test_a_credited_host_without_guests_is_removed_with_nothing_returned(
    clock, db, client, firebase, stripe, choice
):
    staff, game, booking, request_id = credited_hosts_request(
        clock, db, client, firebase, choice, guests=0
    )
    before = game_records(db)

    shown = preview(client, firebase, staff, game, request_id).json()
    assert shown["can_process"] is True
    assert previewed_relief(shown) == (0, 0, 0)

    response = process(
        client, firebase, staff, game, request_id, token=shown["preview_token"]
    )

    assert response.status_code == 200, response.text
    after = game_records(db)
    for kept in ("Refund", "GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert request_status(db, request_id) == "completed"
    assert party_statuses(db, booking) == ["removed"]
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert db.get(Game, game.id).host_user_id is None
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 32)
def test_a_refund_request_completes_once_the_refund_succeeds(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )

    assert process(client, firebase, staff, game, request_id).status_code == 200
    waiting = request_status(db, request_id)
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")

    assert (waiting, request_status(db, request_id)) == ("processing", "completed")


@pytest.mark.page("F30", 32)
def test_processing_a_request_twice_creates_no_second_removal_or_refund(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    assert (
        process(client, firebase, staff, game, request_id, token=token).status_code
        == 200
    )
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")
    before = game_records(db)

    # Staff submit the same confirmation again from a tab left open.
    again = process(client, firebase, staff, game, request_id, token=token)

    assert again.status_code == 409
    assert refunds(db) == [(1000, "succeeded")]
    assert game_records(db) == before
    assert removal_actions(db, game) == [(staff.id, REASON)]


def refund_request_whose_refund_failed(clock, db, client, firebase, monkeypatch):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    assert process(client, firebase, staff, game, request_id).status_code == 200
    stripe_answers_the_refunds(db, monkeypatch, "failed")
    return staff, game, request_id


@pytest.mark.page("F30", 33)
def test_a_declined_refund_marks_the_request_failed_with_a_money_issue(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.6: a failed refund creates a Money Issue."""
    _staff, _game, request_id = refund_request_whose_refund_failed(
        clock, db, client, firebase, monkeypatch
    )

    assert request_status(db, request_id) == "failed"
    (refund,) = db.scalars(select(Refund)).all()
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_refund_id)
    ).all() == [("refund_failed", refund.id)]


@pytest.mark.page("F30", 33)
@pytest.mark.page("F50", 14)
def test_a_request_whose_payment_has_no_stripe_charge_fails_with_a_money_issue(
    clock, db, client, firebase, stripe
):
    """Section 3.6: a failed refund creates a Money Issue."""
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    # State set by hand: no app workflow reaches it yet
    db.scalars(
        select(Payment).where(Payment.booking_id == booking.id)
    ).one().provider_charge_id = None
    db.commit()

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert refunds(db) == [(1000, "failed")]
    assert request_status(db, request_id) == "failed"
    (refund,) = db.scalars(select(Refund)).all()
    issues = db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_refund_id, MoneyIssue.id)
    ).all()
    assert [issue[:2] for issue in issues] == [
        ("refund_missing_provider_reference", refund.id)
    ]
    answer = response.json()
    assert (answer["refund_follow_up_required"], answer["money_issue_ids"]) == (
        True,
        [str(issues[0].id)],
    )


@pytest.mark.page("F30", 33)
def test_a_retried_refund_that_succeeds_completes_the_same_request(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, _game, request_id = refund_request_whose_refund_failed(
        clock, db, client, firebase, monkeypatch
    )
    (refund,) = db.scalars(select(Refund)).all()

    retried = client.post(
        f"/admin/money/refunds/{refund.id}/retry",
        headers=firebase.sign_in(staff),
        json={
            "reason": "Card is valid again",
            "idempotency_key": f"retry-{uuid.uuid4().hex}",
        },
    )
    assert retried.status_code == 200, retried.text
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")

    assert request_status(db, request_id) == "completed"
    assert refunds(db) == [(1000, "succeeded")]
    assert db.scalar(select(func.count(GameChangeRemovalRequest.id))) == 1


def credit_return_fails(clock, db, client, firebase, monkeypatch):
    """A refund request for a $4 credit and $6 card booking; restoring the credit fails.

    Only a refund choice restores spent credit through the credit ledger; a
    game-credit choice adds new credit directly.
    """
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, credit_cents=400
    )
    restore = (
        player_cancellation_return_service.restore_redeemed_game_credit_usage_record
    )

    def ledger_unavailable(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    monkeypatch.setattr(
        player_cancellation_return_service,
        "restore_redeemed_game_credit_usage_record",
        ledger_unavailable,
    )
    failed = process(client, firebase, staff, game, request_id)
    monkeypatch.setattr(
        player_cancellation_return_service,
        "restore_redeemed_game_credit_usage_record",
        restore,
    )
    return staff, game, user, booking, request_id, failed


@pytest.mark.page("F30", 33)
@pytest.mark.page("F50", 14)
def test_a_credit_return_failure_marks_the_request_failed_and_removes_no_one(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.6: a failed credit return creates a Money Issue."""
    _staff, _game, user, booking, request_id, failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )

    assert failed.status_code == 409
    assert request_status(db, request_id) == "failed"
    assert party_statuses(db, booking) == ["confirmed"]
    assert credit_uses(db, booking) == [("redeem", "redeemed", 400)]
    assert (refunds(db), new_credits(db, user)) == ([], [])
    assert db.execute(select(MoneyIssue.issue_type, MoneyIssue.status)).all() == [
        ("credit_restore_failed", "open")
    ]


@pytest.mark.page("F30", 33)
def test_a_failed_request_processed_again_completes_and_closes_the_issue(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.6: a failed request is processed again through the same record."""
    staff, game, user, booking, request_id, _failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )

    retried = process(client, firebase, staff, game, request_id)
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")

    assert retried.status_code == 200, retried.text
    assert party_statuses(db, booking) == ["removed"]
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 400),
        ("restore", "restored", 400),
    ]
    assert (refunds(db), new_credits(db, user)) == ([(600, "succeeded")], [])
    assert request_status(db, request_id) == "completed"
    assert db.scalars(select(MoneyIssue.status)).all() == ["resolved"]


@pytest.mark.page("F30", 33)
def test_a_failed_credit_return_keeps_the_request_claim_until_failure_is_recorded(
    clock, committed_db, client, firebase, stripe, monkeypatch
):
    db = committed_db
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, credit_cents=400
    )
    staff_id, game_id = staff.id, game.id
    command = AdminGameChangeRemovalProcess(
        preview_token=preview(client, firebase, staff, game, request_id).json()[
            "preview_token"
        ],
        reason=REASON,
    )
    rolled_back = Event()
    resume_failure = Event()
    restore = (
        player_cancellation_return_service.restore_redeemed_game_credit_usage_record
    )

    def submit(session):
        return process_game_change_removal(
            session,
            admin_user=session.get(User, staff_id),
            game_id=game_id,
            request_id=uuid.UUID(request_id),
            process_request=command,
        )

    def first_submission():
        with SessionLocal() as session:

            @event.listens_for(session, "after_soft_rollback", once=True)
            def pause_after_rollback(_session, _transaction):
                rolled_back.set()
                assert resume_failure.wait(10)

            with pytest.raises(HTTPException) as failure:
                submit(session)
            return failure.value

    def fail_first_return(session, *args, **kwargs):
        if not rolled_back.is_set():
            raise GameCreditLedgerError("Credit ledger unavailable.")
        return restore(session, *args, **kwargs)

    monkeypatch.setattr(
        player_cancellation_return_service,
        "restore_redeemed_game_credit_usage_record",
        fail_first_return,
    )
    with ThreadPoolExecutor(max_workers=1) as pool:
        first = pool.submit(first_submission)
        try:
            assert rolled_back.wait(10)
            with SessionLocal() as concurrent:
                concurrent.execute(text("SET LOCAL lock_timeout = '500ms'"))
                with pytest.raises(OperationalError) as blocked:
                    submit(concurrent)
                assert isinstance(blocked.value.orig, LockNotAvailable)
        finally:
            resume_failure.set()
        assert first.result(timeout=10).status_code == 409

    assert request_status(db, request_id) == "failed"
    assert party_statuses(db, booking) == ["confirmed"]
    assert refunds(db) == []
    assert db.execute(select(MoneyIssue.issue_type, MoneyIssue.status)).all() == [
        ("credit_restore_failed", "open")
    ]

    retried = process(client, firebase, staff, game, request_id)
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")

    assert retried.status_code == 200, retried.text
    assert request_status(db, request_id) == "completed"
    assert party_statuses(db, booking) == ["removed"]
    assert db.scalar(select(func.count(GameChangeRemovalRequest.id))) == 1
    assert refunds(db) == [(600, "succeeded")]
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 400),
        ("restore", "restored", 400),
    ]
    assert db.scalars(select(MoneyIssue.status)).all() == ["resolved"]


@pytest.mark.page("F30", 34)
def test_a_request_whose_booking_is_no_longer_confirmed_is_rejected(
    clock, db, client, firebase, stripe
):
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    leave(client, firebase, game, user)
    money_after_leaving = money_state(db, user)

    response = process(client, firebase, staff, game, request_id, token=token)

    assert response.status_code == 409
    assert response.json()["detail"] == NO_LONGER_ELIGIBLE
    assert request_status(db, request_id) == "rejected"
    assert closings(db, game) == [(staff.id, REASON)]
    assert money_state(db, user) == money_after_leaving


@pytest.mark.page("F30", 34)
def test_the_preview_of_a_request_whose_player_left_offers_only_closing(
    clock, db, client, firebase, stripe
):
    """Section 3.6: a request that can no longer be processed can only be closed."""
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    leave(client, firebase, game, user)
    before = game_records(db)

    response = preview(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    shown = response.json()
    assert (shown["can_process"], shown["can_close"], shown["blocking_reason"]) == (
        False,
        True,
        NO_LONGER_ELIGIBLE,
    )
    assert request_status(db, request_id) == "pending"
    assert game_records(db) == before


@pytest.mark.page("F30", 34)
def test_a_request_whose_player_left_can_be_closed_with_a_reason(
    clock, db, client, firebase, stripe
):
    """Section 3.6: a request that can no longer be processed is closed, not left waiting."""
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    leave(client, firebase, game, user)
    money_after_leaving = money_state(db, user)

    response = close(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert response.json()["request_status"] == "rejected"
    assert request_status(db, request_id) == "rejected"
    assert closings(db, game) == [(staff.id, "Player already left")]
    assert money_state(db, user) == money_after_leaving


@pytest.mark.page("F30", 34)
def test_closing_a_request_after_the_player_left_rejects_a_whitespace_reason(
    clock, db, client, firebase, stripe
):
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    leave(client, firebase, game, user)
    before = game_records(db)

    response = close(client, firebase, staff, game, request_id, reason="  \t ")

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert request_status(db, request_id) == "pending"
    assert closings(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 34)
def test_a_request_that_can_still_be_processed_cannot_be_closed(
    clock, db, client, firebase, stripe
):
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    before = game_records(db)

    response = close(client, firebase, staff, game, request_id)

    assert response.status_code == 409
    assert response.json()["detail"] == CAN_STILL_PROCESS
    assert request_status(db, request_id) == "pending"
    assert party_statuses(db, booking) == ["confirmed"]
    assert closings(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 34)
@pytest.mark.parametrize("body", [{}, {"reason": ""}], ids=["missing", "empty"])
def test_a_request_is_not_closed_without_a_reason(
    clock, db, client, firebase, stripe, body
):
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    leave(client, firebase, game, user)
    before = game_records(db)

    response = client.post(
        f"/admin/official-games/{game.id}/change-removal-requests/{request_id}/close",
        headers=firebase.sign_in(staff),
        json=body,
    )

    assert response.status_code == 422
    assert request_status(db, request_id) == "pending"
    assert closings(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 34)
def test_a_request_that_failed_on_credit_can_be_closed_once_the_player_left(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.6: closing also covers a request that failed on game credit."""
    staff, game, user, _booking, request_id, _failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )
    leave(client, firebase, game, user)
    money_after_leaving = money_state(db, user)

    response = close(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert response.json()["request_status"] == "rejected"
    assert request_status(db, request_id) == "rejected"
    assert closings(db, game) == [(staff.id, "Player already left")]
    assert money_state(db, user) == money_after_leaving


@pytest.mark.page("F30", 34)
def test_the_preview_of_a_failed_request_whose_player_left_offers_only_closing(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, user, _booking, request_id, _failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )
    leave(client, firebase, game, user)

    response = preview(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    shown = response.json()
    assert (shown["can_process"], shown["can_close"], shown["blocking_reason"]) == (
        False,
        True,
        NO_LONGER_ELIGIBLE,
    )
    assert request_status(db, request_id) == "failed"


@pytest.mark.page("F30", 34)
def test_a_request_whose_refund_failed_cannot_be_closed(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.6: a failed refund is retried, never closed."""
    staff, game, request_id = refund_request_whose_refund_failed(
        clock, db, client, firebase, monkeypatch
    )
    before = game_records(db)

    response = close(client, firebase, staff, game, request_id)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "A refund for this request failed. Retry it from Money Issues."
    )
    assert request_status(db, request_id) == "failed"
    assert closings(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 34)
def test_a_request_that_failed_on_credit_cannot_be_closed_while_the_player_is_confirmed(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, _user, booking, request_id, _failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )
    before = game_records(db)

    response = close(client, firebase, staff, game, request_id)

    assert response.status_code == 409
    assert response.json()["detail"] == CAN_STILL_PROCESS
    assert request_status(db, request_id) == "failed"
    assert party_statuses(db, booking) == ["confirmed"]
    assert closings(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 34)
def test_processing_a_failed_request_whose_player_left_rejects_it(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, user, _booking, request_id, _failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    leave(client, firebase, game, user)
    money_after_leaving = money_state(db, user)

    response = process(client, firebase, staff, game, request_id, token=token)

    assert response.status_code == 409
    assert response.json()["detail"] == NO_LONGER_ELIGIBLE
    assert request_status(db, request_id) == "rejected"
    assert closings(db, game) == [(staff.id, REASON)]
    assert money_state(db, user) == money_after_leaving


@pytest.mark.page("F30", 32)
def test_processing_without_recent_identity_confirmation_changes_nothing(
    clock, db, client, firebase, stripe
):
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    stale = firebase.sign_in(staff, auth_time=int(time.time()) - 24 * 60 * 60)
    before = game_records(db)

    response = process(client, firebase, staff, game, request_id, headers=stale)

    assert response.status_code == 403
    assert response.json()["detail"] == {
        "code": "AUTH.RECENT_AUTH_REQUIRED",
        "message": "Confirm your identity to continue.",
    }
    assert request_status(db, request_id) == "pending"
    assert party_statuses(db, booking) == ["confirmed"]
    assert game_records(db) == before


@pytest.mark.page("F30", 32)
def test_a_recently_authenticated_player_cannot_process_a_change_removal_request(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    before = game_records(db)

    response = process(
        client, firebase, staff, game, request_id, headers=firebase.sign_in(user)
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required."
    assert request_status(db, request_id) == "pending"
    assert db.get(Booking, booking.id).booking_status == "confirmed"
    assert party_statuses(db, booking) == ["confirmed"]
    assert removal_actions(db, game) == []
    assert game_records(db) == before


def asked_to_leave_then_adding_a_guest(clock, db, client, firebase, stripe, **guest):
    """A player paid $10 by card, asked to leave the changed game, then started
    adding a guest who is still in checkout.
    """
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, card = paying_player(db)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    booked_an_hour_ago(clock, booking)
    db.commit()
    edit_official_game(db, game, staff, skill_level="advanced")
    asked = client.post(
        f"/games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(user),
        json={"relief_choice": REFUND},
    )
    assert asked.status_code == 201, asked.text
    add_guest_in_checkout(
        clock, client, firebase, db, stripe, game, user, card, **guest
    )
    return staff, game, booking, asked.json()["id"]


@pytest.mark.page("F30", 59)
def test_a_request_is_not_processed_while_a_guest_is_still_in_checkout(
    clock, db, client, firebase, stripe
):
    staff, game, booking, request_id = asked_to_leave_then_adding_a_guest(
        clock, db, client, firebase, stripe
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    before = game_records(db)

    response = process(client, firebase, staff, game, request_id, token=token)

    assert response.status_code == 409
    assert response.json()["detail"] == GUEST_IN_CHECKOUT
    assert request_status(db, request_id) == "pending"
    assert party_statuses(db, booking) == ["confirmed", "pending_payment"]
    assert game_records(db) == before


@pytest.mark.page("F30", 59)
def test_a_request_is_not_processed_while_a_guest_payment_is_processing(
    clock, db, client, firebase, stripe
):
    staff, game, booking, request_id = asked_to_leave_then_adding_a_guest(
        clock, db, client, firebase, stripe, credit_cents=0, stripe_status="processing"
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    before = game_records(db)

    response = process(client, firebase, staff, game, request_id, token=token)

    assert response.status_code == 409
    assert response.json()["detail"] == GUEST_IN_CHECKOUT
    assert request_status(db, request_id) == "pending"
    assert party_statuses(db, booking) == ["confirmed", "pending_payment"]
    assert game_records(db) == before


@pytest.mark.page("F30", 59)
def test_the_preview_waits_for_a_guest_still_in_checkout(
    clock, db, client, firebase, stripe
):
    staff, game, _booking, request_id = asked_to_leave_then_adding_a_guest(
        clock, db, client, firebase, stripe
    )

    response = preview(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    shown = response.json()
    assert (shown["can_process"], shown["can_close"], shown["blocking_reason"]) == (
        False,
        False,
        GUEST_IN_CHECKOUT,
    )


@pytest.mark.page("F30", 32)
def test_processing_a_request_for_a_staff_added_player_returns_nothing(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, _card = paying_player(db)
    assert add_player(client, firebase, staff, game, user).status_code == 201
    booking = booking_for(db, game, user)
    booked_an_hour_ago(clock, booking)
    request_id = ask_to_leave(client, firebase, db, clock, staff, game, user)

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert request_status(db, request_id) == "completed"
    assert (refunds(db), new_credits(db, user)) == ([], [])


@pytest.mark.page("F30", 32)
def test_processing_a_request_for_a_free_checkout_booking_returns_nothing(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db, price_per_player_cents=0)
    user, _card = paying_player(db)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)
    booked_an_hour_ago(clock, booking)
    request_id = ask_to_leave(client, firebase, db, clock, staff, game, user)

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert request_status(db, request_id) == "completed"
    assert (refunds(db), new_credits(db, user)) == ([], [])


@pytest.mark.page("F30", 32)
def test_a_refund_request_for_a_credit_paid_booking_restores_the_credit(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND, credit_cents=1000
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 1000),
        ("restore", "restored", 1000),
    ]
    assert (refunds(db), new_credits(db, user)) == ([], [])
    assert request_status(db, request_id) == "completed"


@pytest.mark.page("F30", 62)
def test_a_request_processed_again_after_a_credit_failure_needs_no_money_issue_review(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, _user, _booking, request_id, _failed = credit_return_fails(
        clock, db, client, firebase, monkeypatch
    )

    retried = process(client, firebase, staff, game, request_id)

    assert retried.status_code == 200, retried.text
    assert db.scalars(select(MoneyIssue.status)).all() == ["resolved"]
    answer = retried.json()
    assert (answer["refund_follow_up_required"], answer["money_issue_ids"]) == (
        False,
        [],
    )


@pytest.mark.page("F30", 33)
def test_a_credit_failure_after_a_guest_credit_came_back_flags_only_the_spent_credit(
    clock, db, client, firebase, stripe, monkeypatch
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, _card = paying_player(db)
    # Two $10 game credits paid for the spot and the guest. Removing the guest
    # with a refund put one $10 use back onto its credit.
    credits = give_credits(clock, db, client, firebase, user, [1000, 1000])
    book(client, firebase, game, user, None, guests=1)
    remove_own_guest(client, firebase, game, user, REFUND)
    booking = booking_for(db, game, user)
    booked_an_hour_ago(clock, booking)
    db.commit()
    db.expire_all()
    (spent,) = [
        credit
        for credit in credits
        if db.get(GameCredit, credit.id).available_cents == 0
    ]
    edit_official_game(db, game, staff, skill_level="advanced")
    asked = client.post(
        f"/games/{game.id}/change-removal-requests",
        headers=firebase.sign_in(user),
        json={"relief_choice": REFUND},
    )
    assert asked.status_code == 201, asked.text
    request_id = asked.json()["id"]

    def ledger_unavailable(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    monkeypatch.setattr(
        player_cancellation_return_service,
        "restore_redeemed_game_credit_usage_record",
        ledger_unavailable,
    )

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 409
    assert request_status(db, request_id) == "failed"
    assert party_statuses(db, booking) == ["cancelled", "confirmed"]
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_game_credit_id)
    ).all() == [("credit_restore_failed", spent.id)]


NOT_ACTIVE = "Only requests for published active official games can be processed."


@pytest.mark.page("F30", 65)
def test_a_request_can_be_processed_after_the_game_started(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, _user, booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    clock.move_to(game.starts_at + timedelta(hours=1))

    shown = preview(client, firebase, staff, game, request_id)
    assert shown.status_code == 200, shown.text
    assert (shown.json()["can_process"], shown.json()["blocking_reason"]) == (
        True,
        None,
    )
    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")
    assert party_statuses(db, booking) == ["removed"]
    assert refunds(db) == [(1000, "succeeded")]


@pytest.mark.page("F30", 65)
def test_processing_a_request_once_joining_closed_does_not_advance_the_waitlist(
    clock, db, client, firebase, stripe
):
    staff, game, booking, request_id, waiting, entry = request_in_a_full_game(
        clock, db, client, firebase, stripe
    )
    clock.move_to(game.starts_at + timedelta(minutes=6))

    response = process(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    assert party_statuses(db, booking) == ["removed"]
    assert db.get(WaitlistEntry, entry.id).waitlist_status == "active"
    assert db.scalars(
        select(GameParticipant.participant_status).where(
            GameParticipant.user_id == waiting.id
        )
    ).all() == ["waitlisted"]
    assert (
        db.scalars(select(Payment.id).where(Payment.payer_user_id == waiting.id)).all()
        == []
    )


@pytest.mark.page("F30", 65)
@pytest.mark.parametrize("status", HISTORICAL_STATUSES)
def test_the_preview_refuses_a_request_of_a_game_no_longer_active(
    clock, db, client, firebase, stripe, status
):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    # Completed, expired, removed: State set by hand: no app workflow reaches it yet
    make_historical(clock, db, client, firebase, staff, game, status)
    before = game_records(db)

    response = preview(client, firebase, staff, game, request_id)

    assert response.status_code == 200, response.text
    shown = response.json()
    assert (shown["can_process"], shown["blocking_reason"]) == (False, NOT_ACTIVE)
    assert game_records(db) == before


@pytest.mark.page("F30", 65)
@pytest.mark.parametrize("status", ["completed", "expired", "removed"])
def test_a_request_is_not_processed_once_the_game_ended(
    clock, db, client, firebase, stripe, status
):
    staff, game, _user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    # State set by hand: no app workflow reaches it yet
    make_historical(clock, db, client, firebase, staff, game, status)
    before = game_records(db)

    response = process(client, firebase, staff, game, request_id, token=token)

    assert response.status_code == 409
    assert response.json()["detail"] == NOT_ACTIVE
    assert request_status(db, request_id) == "pending"
    assert game_records(db) == before


@pytest.mark.page("F30", 65)
def test_a_request_processed_after_staff_cancelled_the_game_is_rejected(
    clock, db, client, firebase, stripe
):
    staff, game, user, _booking, request_id = requested_removal(
        clock, db, client, firebase, choice=REFUND
    )
    token = preview(client, firebase, staff, game, request_id).json()["preview_token"]
    cancelled = cancel(client, firebase, staff, game)
    assert cancelled.status_code == 200, cancelled.text
    money_after_cancelling = money_state(db, user)
    assert money_after_cancelling == ([(1000, "approved")], [], [])

    response = process(client, firebase, staff, game, request_id, token=token)

    assert response.status_code == 409
    assert response.json()["detail"] == NO_LONGER_ELIGIBLE
    assert request_status(db, request_id) == "rejected"
    assert money_state(db, user) == money_after_cancelling
