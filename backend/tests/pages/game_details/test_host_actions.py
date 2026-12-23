"""F16 community host actions: host guests, editing, and cancelling."""

from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import Game, Notification
from backend.tests.pages.game_details.conftest import (
    admin,
    community_booking,
    hosted_game,
    official_game,
    player,
    roster,
)


def add_host_guests(client, headers, game, count):
    return client.post(
        f"/games/{game.id}/guests/add", headers=headers, json={"guest_count": count}
    )


def cancel(client, headers, game):
    return client.post(f"/games/{game.id}/cancel", headers=headers, json={})


def game_status(db, game):
    db.expire_all()
    return db.get(Game, game.id).game_status


@pytest.mark.page("F16", 6)
def test_a_community_host_cannot_leave_through_the_player_flow(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)

    response = client.post(
        f"/games/{game.id}/leave", headers=firebase.sign_in(host), json={}
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Hosts cannot leave their own game from the player flow."
    )
    assert game_status(db, game) == "active"
    assert db.get(Game, game.id).host_user_id == host.id
    assert (
        client.get(f"/games/{game.id}").json()["roster_counts"]["occupied_spots"] == 1
    )


@pytest.mark.page("F16", 8)
def test_saving_an_allowed_host_guest_count_updates_roster_occupancy(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)

    response = add_host_guests(client, firebase.sign_in(host), game, 2)

    assert response.status_code == 201, response.text
    assert roster(db, game) == [("guest", "confirmed"), ("guest", "confirmed")]
    assert (
        client.get(f"/games/{game.id}").json()["roster_counts"]["occupied_spots"] == 3
    )


@pytest.mark.page("F16", 8)
def test_host_guests_beyond_the_host_guest_limit_are_rejected(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)

    response = add_host_guests(client, firebase.sign_in(host), game, 7)

    assert response.status_code == 400
    assert response.json()["detail"] == "This game allows up to 6 host guests."
    assert roster(db, game) == []


@pytest.mark.page("F16", 8)
def test_host_guests_beyond_the_open_capacity_are_rejected(clock, db, client, firebase):
    game, host = hosted_game(clock, db, total_spots=3)
    community_booking(db, game)

    response = add_host_guests(client, firebase.sign_in(host), game, 2)

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Not enough spots are available for host guests."
    )
    assert roster(db, game) == [("registered_user", "confirmed")]


@pytest.mark.page("F16", 9)
def test_the_hosts_cancellation_cancels_the_game(clock, db, client, firebase):
    game, host = hosted_game(clock, db)

    response = cancel(client, firebase.sign_in(host), game)

    assert response.status_code == 200, response.text
    assert response.json()["game_status"] == "cancelled"
    assert game_status(db, game) == "cancelled"


@pytest.mark.page("F16", 9)
def test_connected_players_are_told_payment_stays_with_the_original_organizer(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    booked, _booking = community_booking(db, game)

    response = cancel(client, firebase.sign_in(host), game)

    assert response.status_code == 200, response.text
    notice = db.scalars(
        select(Notification).where(
            Notification.user_id == booked.id,
            Notification.notification_type == "game_cancelled",
        )
    ).one()
    assert notice.body == (
        "This community game was canceled. Payment disputes and refunds remain "
        "between you and the original organizer. Pickup Lane does not process "
        "or guarantee refunds."
    )


@pytest.mark.page("F16", 14)
def test_a_host_edit_is_rejected_from_the_moment_the_game_starts(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    clock.move_to(game.starts_at)

    response = client.patch(
        f"/games/{game.id}/host-edit",
        headers=firebase.sign_in(host),
        json={"game_notes": "Moved to the south field."},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Games cannot be edited after start time."
    db.refresh(game)
    assert game.game_notes is None


@pytest.mark.page("F16", 14)
def test_a_host_cancellation_is_rejected_from_the_moment_the_game_starts(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    clock.move_to(game.starts_at)

    response = cancel(client, firebase.sign_in(host), game)

    assert response.status_code == 400
    assert response.json()["detail"] == "Games cannot be cancelled after start time."
    assert game_status(db, game) == "active"


@pytest.mark.page("F16", 15)
def test_a_host_guest_change_after_the_game_was_cancelled_changes_nothing(
    clock, db, client, firebase
):
    game, host = hosted_game(clock, db)
    headers = firebase.sign_in(host)
    assert cancel(client, headers, game).status_code == 200

    response = add_host_guests(client, headers, game, 1)

    assert response.status_code == 400
    assert response.json()["detail"] == "Only published active games can be updated."
    assert roster(db, game) == []


@pytest.mark.page("F16", 19)
def test_an_unverified_email_cannot_make_host_changes(clock, db, client, firebase):
    game, host = hosted_game(clock, db)

    response = cancel(client, firebase.sign_in(host, email_verified=False), game)

    assert response.status_code == 403
    assert response.json()["detail"] == "Verified email required."
    assert game_status(db, game) == "active"


@pytest.mark.page("F16", 20)
def test_a_suspended_host_can_still_add_host_guests_to_a_hosted_game(
    clock, db, client, firebase
):
    host = player(db, hosting_status="eligible", account_status="suspended")
    game, _host = hosted_game(clock, db, host=host)

    response = add_host_guests(client, firebase.sign_in(host), game, 1)

    assert response.status_code == 201, response.text
    assert roster(db, game) == [("guest", "confirmed")]


@pytest.mark.page("F16", 29)
def test_staff_who_do_not_host_a_community_game_cannot_cancel_it_here(
    clock, db, client, firebase
):
    game, _host = hosted_game(clock, db)

    response = cancel(client, firebase.sign_in(admin(db)), game)

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Only the community game host can cancel this game."
    )
    assert game_status(db, game) == "active"


@pytest.mark.page("F16", 29)
def test_staff_cannot_cancel_an_official_game_here(clock, db, client, firebase):
    game = official_game(db, starts_at=clock.now + timedelta(days=2))

    response = cancel(client, firebase.sign_in(admin(db)), game)

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Only the community game host can cancel this game."
    )
    assert game_status(db, game) == "active"


@pytest.mark.page("F16", 14)
def test_a_host_edit_just_before_start_succeeds(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    clock.move_to(game.starts_at - timedelta(seconds=1))

    response = client.patch(
        f"/games/{game.id}/host-edit",
        headers=firebase.sign_in(host),
        json={"game_notes": "Moved to the south field."},
    )

    assert response.status_code == 200, response.text
    db.refresh(game)
    assert game.game_notes == "Moved to the south field."


@pytest.mark.page("F16", 14)
def test_a_host_cancellation_just_before_start_succeeds(clock, db, client, firebase):
    game, host = hosted_game(clock, db)
    clock.move_to(game.starts_at - timedelta(seconds=1))

    response = cancel(client, firebase.sign_in(host), game)

    assert response.status_code == 200, response.text
    assert game_status(db, game) == "cancelled"
