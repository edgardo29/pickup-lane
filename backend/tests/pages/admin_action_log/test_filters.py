"""F27 the Admin and Action type filters."""

from datetime import UTC, datetime, timedelta

import pytest

from backend.services.admin_action_policy import ADMIN_ACTION_TYPES
from backend.tests.factories import make_admin_action, make_game, make_user

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


def remove_admin_access(client, firebase, staff, admin):
    """Staff remove an administrator's access through the staff role change."""
    response = client.patch(
        f"/admin/users/{admin.id}/role",
        headers=firebase.sign_in(staff),
        json={
            "role": "player",
            "reason": "Left the staff team.",
            "idempotency_key": f"role-change-{admin.id}",
        },
    )
    assert response.status_code == 200, response.text


def action_ids(response) -> list[str]:
    return [action["id"] for action in response.json()["actions"]]


@pytest.mark.page("F27", 3)
def test_choosing_an_admin_returns_only_that_admins_actions(db, client, firebase):
    viewer = make_user(db, role="admin")
    chosen = make_user(db, role="admin")
    other = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    chosen_action = make_admin_action(
        db, admin=chosen, created_at=T0, target_game_id=game.id
    )
    make_admin_action(
        db, admin=other, created_at=T0 - timedelta(minutes=1), target_game_id=game.id
    )

    response = client.get(
        "/admin/actions/log",
        params={"admin_user_id": str(chosen.id)},
        headers=firebase.sign_in(viewer),
    )

    assert response.status_code == 200
    assert action_ids(response) == [str(chosen_action.id)]


@pytest.mark.page("F27", 5)
def test_choosing_an_action_type_returns_only_that_type(db, client, firebase):
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    cancelled = make_admin_action(
        db,
        admin=admin,
        action_type="cancel_game",
        created_at=T0,
        target_game_id=game.id,
    )
    make_admin_action(
        db,
        admin=admin,
        action_type="create_game_chat",
        created_at=T0 - timedelta(minutes=1),
        target_game_id=game.id,
    )

    response = client.get(
        "/admin/actions/log",
        params={"action_type": "cancel_game"},
        headers=firebase.sign_in(admin),
    )

    assert response.status_code == 200
    assert action_ids(response) == [str(cancelled.id)]


@pytest.mark.page("F27", 5)
def test_action_type_options_are_readable_names_sorted_alphabetically(
    db, client, firebase
):
    admin = make_user(db, role="admin")

    response = client.get("/admin/actions/log", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    options = response.json()["action_type_options"]
    assert {option["action_type"] for option in options} == set(ADMIN_ACTION_TYPES)
    labels = [option["label"] for option in options]
    assert labels == sorted(labels, key=str.casefold)
    assert all("_" not in label for label in labels)


@pytest.mark.page("F27", 19)
def test_choosing_a_former_admin_isolates_their_actions(db, client, firebase):
    viewer = make_user(db, role="admin")
    former = make_user(db, role="admin")
    current = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    former_action = make_admin_action(
        db, admin=former, created_at=T0 - timedelta(days=30), target_game_id=game.id
    )
    make_admin_action(db, admin=current, created_at=T0, target_game_id=game.id)
    remove_admin_access(client, firebase, viewer, former)

    response = client.get(
        "/admin/actions/log",
        params={"admin_user_id": str(former.id)},
        headers=firebase.sign_in(viewer),
    )

    assert response.status_code == 200
    assert action_ids(response) == [str(former_action.id)]


@pytest.mark.page("F27", 19)
def test_a_former_admins_past_actions_still_show_their_name(db, client, firebase):
    viewer = make_user(db, role="admin")
    former = make_user(db, role="admin", first_name="Riley", last_name="Moss")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    action = make_admin_action(
        db, admin=former, created_at=T0 - timedelta(days=30), target_game_id=game.id
    )
    remove_admin_access(client, firebase, viewer, former)

    response = client.get(
        "/admin/actions/log",
        params={"admin_user_id": str(former.id)},
        headers=firebase.sign_in(viewer),
    )

    assert response.status_code == 200
    [row] = response.json()["actions"]
    assert (row["id"], row["admin_label"]) == (str(action.id), "Riley Moss")
