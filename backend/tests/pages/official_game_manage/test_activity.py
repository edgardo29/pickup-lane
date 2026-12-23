"""F30 the Activity tab: staff actions recorded against the game."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy import select

from backend.models import AdminAction
from backend.tests.factories import make_admin_action
from backend.tests.pages.official_game_manage.conftest import (
    HISTORICAL_STATUSES,
    admin,
    assign_host,
    cancel,
    make_historical,
    official_game,
    remove,
    remove_host,
    roster_spot,
    staff_added_player,
)


def activity(client, firebase, staff, game):
    """What the Activity tab reads for this game: (action, admin, target, timed)."""
    response = client.get(
        "/admin/actions/log",
        headers=firebase.sign_in(staff),
        params={"target_game_id": str(game.id)},
    )
    assert response.status_code == 200, response.text
    return [
        (
            row["action_label"],
            row["admin_label"],
            row["target_label"],
            row["created_at"] is not None,
        )
        for row in response.json()["actions"]
    ]


@pytest.mark.page("F30", 39)
def test_host_assignments_and_removals_are_recorded_against_the_game(
    clock, db, client, firebase
):
    staff = admin(db, first_name="Avery", last_name="Staff")
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)

    assert assign_host(client, firebase, staff, game, host).status_code == 200
    assert remove_host(client, firebase, staff, game).status_code == 200

    rows = activity(client, firebase, staff, game)
    assert ("Official host assigned", "Avery Staff", game.title, True) in rows
    assert ("Official host removed", "Avery Staff", game.title, True) in rows


@pytest.mark.page("F30", 39)
def test_player_additions_and_removals_are_recorded_against_the_game(
    clock, db, client, firebase
):
    staff = admin(db, first_name="Avery", last_name="Staff")
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)

    assert (
        remove(client, firebase, staff, game, roster_spot(db, game, user)).status_code
        == 200
    )

    rows = activity(client, firebase, staff, game)
    name = f"{user.first_name} {user.last_name}"
    assert sorted(rows) == [
        ("Player added by admin", "Avery Staff", name, True),
        ("Player removed by admin", "Avery Staff", name, True),
    ]


@pytest.mark.page("F30", 39)
def test_the_cancellation_is_recorded_against_the_game(clock, db, client, firebase):
    staff = admin(db, first_name="Avery", last_name="Staff")
    game = official_game(clock, db)

    assert cancel(client, firebase, staff, game).status_code == 200

    assert activity(client, firebase, staff, game) == [
        ("Official game cancelled", "Avery Staff", game.title, True)
    ]


@pytest.mark.page("F30", 39)
def test_older_activity_of_one_game_loads_page_by_page(clock, db, client, firebase):
    staff = admin(db)
    game, other_game = official_game(clock, db), official_game(clock, db)
    actions = [
        make_admin_action(
            db,
            admin=staff,
            action_type="update_official_game",
            created_at=clock.now - timedelta(minutes=index + 1),
            target_game_id=game.id,
        )
        for index in range(52)
    ]
    make_admin_action(
        db,
        admin=staff,
        action_type="update_official_game",
        created_at=clock.now,
        target_game_id=other_game.id,
    )
    headers = firebase.sign_in(staff)
    of_this_game = {"target_game_id": str(game.id)}

    first = client.get("/admin/actions/log", headers=headers, params=of_this_game)
    assert first.status_code == 200, first.text
    second = client.get(
        "/admin/actions/log",
        headers=headers,
        params={**of_this_game, "cursor": first.json()["next_cursor"]},
    )

    assert second.status_code == 200, second.text
    pages = [first.json(), second.json()]
    assert [(len(page["actions"]), page["has_more"]) for page in pages] == [
        (50, True),
        (2, False),
    ]
    assert pages[1]["next_cursor"] is None
    assert [row["id"] for page in pages for row in page["actions"]] == [
        str(action.id) for action in actions
    ]


@pytest.mark.page("F30", 50)
@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
def test_historical_game_activity_keeps_earlier_action(
    clock, db, client, firebase, game_status
):
    staff = admin(db, first_name="Avery", last_name="Staff")
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    # Completed, expired, removed: State set by hand: no app workflow reaches it yet
    make_historical(clock, db, client, firebase, staff, game, game_status)

    saved = db.scalars(
        select(AdminAction).where(
            AdminAction.target_game_id == game.id,
            AdminAction.action_type == "admin_add_player",
        )
    ).one()
    response = client.get(
        "/admin/actions/log",
        headers=firebase.sign_in(staff),
        params={"target_game_id": str(game.id)},
    )

    assert response.status_code == 200, response.text
    rows = response.json()["actions"]
    cancelled = ["Official game cancelled"] if game_status == "cancelled" else []
    assert sorted(row["action_label"] for row in rows) == [
        *cancelled,
        "Player added by admin",
    ]
    (row,) = [row for row in rows if row["id"] == str(saved.id)]
    assert (
        row["id"],
        row["action_label"],
        row["admin_label"],
        row["target_label"],
    ) == (
        str(saved.id),
        "Player added by admin",
        "Avery Staff",
        f"{user.first_name} {user.last_name}",
    )
    assert datetime.fromisoformat(row["created_at"]) == saved.created_at
