"""F30 removing the host designation of an official game (Section 3.4)."""

from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import AdminAction, Booking, Game, GameParticipant, Notification
from backend.tests.pages.official_game_manage.conftest import (
    add_player,
    admin,
    assign_host,
    booked_player,
    game_records,
    official_game,
    paying_player,
    remove_host,
    roster_spot,
    staff_added_player,
    start_at_database_time,
)


def game_now(db, game):
    db.expire_all()
    return db.get(Game, game.id)


def removal_actions(db, game):
    return db.scalars(
        select(AdminAction).where(
            AdminAction.target_game_id == game.id,
            AdminAction.action_type == "remove_official_host",
        )
    ).all()


def all_notices(db):
    """Every notice, as (ID, user, type, game)."""
    return {
        (notice.id, notice.user_id, notice.notification_type, notice.related_game_id)
        for notice in db.scalars(select(Notification))
    }


def game_with_host(client, firebase, db, clock):
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    return staff, game, host


def suspended_host_with_a_paid_guest(client, firebase, db, clock, stripe):
    """A suspended host who paid for a guest, and two other confirmed players."""
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    host, card = paying_player(db, stripe)
    assert add_player(client, firebase, staff, game, host).status_code == 201
    guest_checkout = client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(host),
        json={"guest_count": 1, "payment_method_id": str(card.id)},
    )
    assert guest_checkout.status_code == 201, guest_checkout.text
    staff_added = staff_added_player(client, firebase, db, staff, game)
    booker, _booking = booked_player(client, firebase, db, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    # State set by hand: no app workflow reaches it yet
    host.account_status = "suspended"
    db.commit()
    return staff, game, host, (staff_added, booker)


@pytest.mark.page("F30", 16)
@pytest.mark.parametrize("reason_length", [999, 1000])
def test_removing_the_host_leaves_no_host_and_keeps_the_person_on_the_roster(
    clock, db, client, firebase, reason_length
):
    staff, game, host = game_with_host(client, firebase, db, clock)
    spot = roster_spot(db, game, host)
    clock.move_to(game.starts_at - timedelta(microseconds=1))
    reason = "x" * reason_length

    response = remove_host(client, firebase, staff, game, reason=reason)

    assert response.status_code == 200, response.text
    assert game_now(db, game).host_user_id is None
    assert game_now(db, game).game_status == "active"
    assert db.get(GameParticipant, spot.id).participant_status == "confirmed"
    assert db.get(Booking, spot.booking_id).booking_status == "confirmed"
    assert [
        (action.target_user_id, action.reason) for action in removal_actions(db, game)
    ] == [(host.id, reason)]


@pytest.mark.page("F30", 16)
@pytest.mark.parametrize(
    "body",
    [{}, {"reason": ""}, {"reason": "x" * 1001}],
    ids=["no reason", "empty reason", "1001 characters"],
)
def test_removing_the_host_needs_a_reason_of_up_to_1000_characters(
    clock, db, client, firebase, body
):
    staff, game, host = game_with_host(client, firebase, db, clock)
    before = game_records(db)

    response = client.post(
        f"/admin/official-games/{game.id}/host/remove",
        headers=firebase.sign_in(staff),
        json=body,
    )

    assert response.status_code == 422
    assert game_now(db, game).host_user_id == host.id
    assert removal_actions(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 16)
def test_removing_the_host_needs_a_reason_with_text(clock, db, client, firebase):
    """Section 3.4: a required reason made only of spaces is refused."""
    staff, game, host = game_with_host(client, firebase, db, clock)
    before = game_records(db)

    response = remove_host(client, firebase, staff, game, reason="   ")

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert game_now(db, game).host_user_id == host.id
    assert removal_actions(db, game) == []
    assert game_records(db) == before


@pytest.mark.page("F30", 17)
def test_removing_a_suspended_host_keeps_every_booking_confirmed(
    clock, db, client, firebase, stripe
):
    staff, game, _host, _others = suspended_host_with_a_paid_guest(
        client, firebase, db, clock, stripe
    )

    response = remove_host(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    assert game_now(db, game).host_user_id is None
    assert game_now(db, game).game_status == "active"
    assert (
        sorted(
            db.scalars(select(Booking.booking_status).where(Booking.game_id == game.id))
        )
        == ["confirmed"] * 3
    )
    assert sorted(
        (spot.participant_type, spot.participant_status)
        for spot in db.scalars(
            select(GameParticipant).where(GameParticipant.game_id == game.id)
        )
    ) == [
        ("admin_added", "confirmed"),
        ("admin_added", "confirmed"),
        ("guest", "confirmed"),
        ("registered_user", "confirmed"),
    ]


@pytest.mark.page("F30", 17)
def test_only_the_removed_suspended_host_is_notified(
    clock, db, client, firebase, stripe
):
    staff, game, host, _others = suspended_host_with_a_paid_guest(
        client, firebase, db, clock, stripe
    )
    before = all_notices(db)

    response = remove_host(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    assert [
        (user_id, kind, game_id)
        for _id, user_id, kind, game_id in all_notices(db) - before
    ] == [(host.id, "game_host_removed", game.id)]
