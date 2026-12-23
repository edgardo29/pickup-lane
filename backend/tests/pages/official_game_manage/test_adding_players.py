"""F30 searching for users and adding them as players without payment."""

from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import Booking, GameParticipant, Notification, Payment
from backend.tests.pages.official_game_manage.conftest import (
    HISTORICAL_STATUSES,
    add_player,
    admin,
    assign_host,
    booked_player,
    fill_spots,
    game_records,
    make_historical,
    make_inactive,
    official_game,
    player,
    staff_added_player,
    start_at_database_time,
    three_a_side_game,
)


def closed_game(clock, db, client, firebase, staff, kind):
    game = official_game(clock, db)
    make_historical(clock, db, client, firebase, staff, game, kind)
    return game


def search(client, firebase, staff, game, query):
    return client.get(
        f"/admin/official-games/{game.id}/user-search",
        headers=firebase.sign_in(staff),
        params={"q": query},
    )


def add_eligibility(client, firebase, staff, game, user):
    """The add-player eligibility search reports for this user."""
    response = search(client, firebase, staff, game, user.email)
    assert response.status_code == 200, response.text
    (result,) = [
        row for row in response.json()["results"] if row["user_id"] == str(user.id)
    ]
    return result["eligibility"]


def roster_count(client, firebase, staff, game):
    rows = client.get(
        f"/admin/official-games/{game.id}/participants",
        headers=firebase.sign_in(staff),
    ).json()["participants"]
    return sum(
        row["participant_status"] in ("confirmed", "pending_payment") for row in rows
    )


def assert_cannot_be_added(client, firebase, db, staff, game, user, detail):
    """Adding the user anyway is rejected and changes nothing."""
    before = game_records(db)

    response = add_player(client, firebase, staff, game, user)

    assert response.status_code == 409
    assert response.json()["detail"] == detail
    assert game_records(db) == before


@pytest.mark.page("F30", 5)
def test_adding_a_user_confirms_them_with_a_booking_that_needs_no_payment(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 5)
    payments = db.scalar(select(func.count(Payment.id)))
    user = player(db)
    clock.move_to(game.starts_at - timedelta(microseconds=1))

    response = add_player(client, firebase, staff, game, user)

    assert response.status_code == 201, response.text
    spot = db.scalars(
        select(GameParticipant).where(GameParticipant.user_id == user.id)
    ).one()
    booking = db.get(Booking, spot.booking_id)
    assert (spot.participant_status, spot.participant_type, spot.price_cents) == (
        "confirmed",
        "admin_added",
        0,
    )
    assert (booking.booking_status, booking.payment_status, booking.total_cents) == (
        "confirmed",
        "not_required",
        0,
    )
    assert roster_count(client, firebase, staff, game) == 6
    assert db.scalar(select(func.count(Payment.id))) == payments


@pytest.mark.page("F30", 5)
def test_adding_a_player_raises_the_roster_count_by_one(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db, format_label="5v5", total_spots=10)
    fill_spots(client, firebase, db, game, 3)
    assert roster_count(client, firebase, staff, game) == 3

    staff_added_player(client, firebase, db, staff, game)

    assert roster_count(client, firebase, staff, game) == 4


@pytest.mark.page("F30", 5)
def test_the_added_player_is_notified(clock, db, client, firebase, stripe):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    booked_player(client, firebase, db, game)
    before = set(db.scalars(select(Notification.id)))

    user = staff_added_player(client, firebase, db, staff, game)

    assert [
        (notice.user_id, notice.notification_type, notice.related_game_id)
        for notice in db.scalars(select(Notification))
        if notice.id not in before
    ] == [(user.id, "game_player_added_by_admin", game.id)]


@pytest.mark.page("F30", 54)
def test_administrator_adding_themselves_gets_player_notice(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)

    response = add_player(client, firebase, staff, game, staff)

    assert response.status_code == 201, response.text
    spot = db.scalars(
        select(GameParticipant).where(
            GameParticipant.game_id == game.id,
            GameParticipant.user_id == staff.id,
        )
    ).one()
    booking = db.get(Booking, spot.booking_id)
    assert (spot.participant_status, spot.participant_type, spot.price_cents) == (
        "confirmed",
        "admin_added",
        0,
    )
    assert (booking.booking_status, booking.payment_status, booking.total_cents) == (
        "confirmed",
        "not_required",
        0,
    )
    assert [
        (
            notice.user_id,
            notice.notification_type,
            notice.related_game_id,
            notice.related_booking_id,
        )
        for notice in db.scalars(select(Notification)).all()
    ] == [(staff.id, "game_player_added_by_admin", game.id, booking.id)]


@pytest.mark.page("F30", 5)
def test_searching_by_part_of_a_name_or_an_email_finds_the_user(
    clock, db, client, firebase, stripe
):
    """Section 3.3: staff search users by name or email; deleted users never appear."""
    staff = admin(db)
    game = official_game(clock, db)
    jordan = player(db, first_name="Jordan", last_name="Lake")
    sam = player(db, first_name="Sam", last_name="Rivers", email="sam@example.test")
    # Deleting an account renames it "Deleted User" and clears its email.
    deleted = player(db, first_name="Jordan", last_name="Lake")
    deletion = client.request(
        "DELETE",
        "/auth/account",
        headers=firebase.sign_in(deleted),
        json={"confirmation": "delete"},
    )
    assert deletion.status_code == 200, deletion.text

    by_name = search(client, firebase, staff, game, "jord")
    by_email = search(client, firebase, staff, game, "sam@ex")
    by_deleted_name = search(client, firebase, staff, game, "Deleted User")

    assert [row["user_id"] for row in by_name.json()["results"]] == [str(jordan.id)]
    assert [row["user_id"] for row in by_email.json()["results"]] == [str(sam.id)]
    assert by_deleted_name.json()["results"] == []


@pytest.mark.page("F30", 6)
def test_search_shows_a_roster_player_cannot_be_added(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)

    assert add_eligibility(client, firebase, staff, game, user) == {
        "can_add": False,
        "reason": "already_on_roster",
    }


@pytest.mark.page("F30", 6)
@pytest.mark.parametrize("account_status", ["suspended", "pending_deletion"])
def test_search_shows_an_inactive_user_cannot_be_added(
    clock, db, client, firebase, monkeypatch, account_status
):
    staff = admin(db)
    game = official_game(clock, db)
    user = player(db)
    make_inactive(client, firebase, db, monkeypatch, staff, user, account_status)

    assert add_eligibility(client, firebase, staff, game, user) == {
        "can_add": False,
        "reason": "inactive_user",
    }


@pytest.mark.page("F30", 6)
def test_search_shows_the_current_host_cannot_be_added(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200

    assert add_eligibility(client, firebase, staff, game, host) == {
        "can_add": False,
        "reason": "current_host",
    }


@pytest.mark.page("F30", 6)
def test_search_shows_no_one_can_be_added_to_a_full_game(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 6)
    user = player(db)

    assert add_eligibility(client, firebase, staff, game, user) == {
        "can_add": False,
        "reason": "game_full",
    }


@pytest.mark.page("F30", 6)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_search_shows_no_one_can_be_added_once_the_game_started(
    clock, db, client, firebase, ticks_after_start
):
    staff = admin(db)
    game = official_game(clock, db)
    user = player(db)
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))

    assert add_eligibility(client, firebase, staff, game, user) == {
        "can_add": False,
        "reason": "game_started",
    }


@pytest.mark.page("F30", 5)
def test_search_shows_a_user_can_be_added_until_the_game_starts(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)
    user = player(db)
    clock.move_to(game.starts_at - timedelta(microseconds=1))

    assert add_eligibility(client, firebase, staff, game, user) == {
        "can_add": True,
        "reason": None,
    }


@pytest.mark.parametrize("kind", sorted(HISTORICAL_STATUSES))
@pytest.mark.page("F30", 6)
def test_search_shows_no_one_can_be_added_to_a_closed_game(
    clock, db, client, firebase, kind
):
    """Section 3.3: closed games cannot add players."""
    staff = admin(db)
    game = closed_game(clock, db, client, firebase, staff, kind)
    user = player(db)

    assert add_eligibility(client, firebase, staff, game, user) == {
        "can_add": False,
        "reason": "game_not_addable",
    }


@pytest.mark.page("F30", 6)
def test_a_user_already_on_the_roster_cannot_be_added(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)

    assert_cannot_be_added(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Selected user already has an active roster row for this game.",
    )


@pytest.mark.page("F30", 6)
def test_the_current_host_cannot_be_added(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200

    assert_cannot_be_added(
        client,
        firebase,
        db,
        staff,
        game,
        host,
        "The game host is already on the roster.",
    )


@pytest.mark.page("F30", 6)
@pytest.mark.parametrize("account_status", ["suspended", "pending_deletion"])
def test_an_inactive_user_cannot_be_added(
    clock, db, client, firebase, monkeypatch, account_status
):
    staff = admin(db)
    game = official_game(clock, db)
    user = player(db)
    make_inactive(client, firebase, db, monkeypatch, staff, user, account_status)

    assert_cannot_be_added(
        client, firebase, db, staff, game, user, "User account is not active."
    )


@pytest.mark.page("F30", 6)
def test_no_one_can_be_added_to_a_full_game(clock, db, client, firebase, stripe):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 6)
    user = player(db)

    assert_cannot_be_added(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Cannot add player because the game is already full.",
    )
    assert roster_count(client, firebase, staff, game) == 6


@pytest.mark.page("F30", 6)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_no_one_can_be_added_once_the_game_started(
    clock, db, client, firebase, ticks_after_start
):
    staff = admin(db)
    game = official_game(clock, db)
    user = player(db)
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))

    assert_cannot_be_added(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Players can only be added before the game starts.",
    )


@pytest.mark.page("F30", 6)
@pytest.mark.parametrize("kind", sorted(HISTORICAL_STATUSES))
def test_no_one_can_be_added_to_a_closed_game(clock, db, client, firebase, kind):
    staff = admin(db)
    game = closed_game(clock, db, client, firebase, staff, kind)
    user = player(db)

    assert_cannot_be_added(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Players can only be added to published active official games.",
    )
