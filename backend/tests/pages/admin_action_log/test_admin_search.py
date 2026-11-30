"""F27 the Admin filter's search for current and former administrators."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from backend.models import User
from backend.services.account_deletion_service import anonymize_user
from backend.tests.factories import make_admin_action, make_game, make_user

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


def make_recorded_admin(db, **user_fields) -> User:
    """An administrator account with one recorded action in the log."""
    admin = make_user(db, **{"role": "admin", **user_fields})
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    make_admin_action(db, admin=admin, created_at=T0, target_game_id=game.id)
    return admin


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


def search(client, headers, query):
    return client.get("/admin/actions/admins", params={"query": query}, headers=headers)


@pytest.mark.page("F27", 3)
def test_a_name_finds_an_admin_with_recorded_actions(db, client, firebase):
    viewer = make_user(db, role="admin")
    jordan = make_recorded_admin(
        db, first_name="Jordan", last_name="Reyes", email="jreyes@example.test"
    )

    response = search(client, firebase.sign_in(viewer), "jor")

    assert response.status_code == 200
    assert response.json() == {
        "admins": [
            {
                "id": str(jordan.id),
                "label": "Jordan Reyes",
                "email": "jreyes@example.test",
                "is_former": False,
            }
        ]
    }


@pytest.mark.page("F27", 3)
def test_an_email_finds_an_admin_with_recorded_actions(db, client, firebase):
    viewer = make_user(db, role="admin")
    sam = make_recorded_admin(
        db, first_name="Sam", last_name="Ortiz", email="ops-lead@example.test"
    )

    response = search(client, firebase.sign_in(viewer), "ops-lead")

    assert response.status_code == 200
    assert [admin["id"] for admin in response.json()["admins"]] == [str(sam.id)]


@pytest.mark.page("F27", 3)
def test_a_name_whose_words_are_short_is_found_by_a_full_search(db, client, firebase):
    viewer = make_user(db, role="admin")
    jo = make_recorded_admin(
        db, first_name="Jo", last_name="Wu", email="jw@example.test"
    )
    make_recorded_admin(db, first_name="Jo", last_name="Park", email="jp@example.test")

    response = search(client, firebase.sign_in(viewer), "Jo Wu")

    assert response.status_code == 200
    assert [admin["id"] for admin in response.json()["admins"]] == [str(jo.id)]


@pytest.mark.page("F27", 10)
def test_a_search_shorter_than_three_characters_returns_no_admins(db, client, firebase):
    viewer = make_user(db, role="admin")
    make_recorded_admin(db, first_name="Jo", last_name="Park")

    response = search(client, firebase.sign_in(viewer), "Jo")

    assert response.status_code == 200
    assert response.json() == {"admins": []}


@pytest.mark.page("F27", 11)
def test_a_name_with_no_match_among_recorded_actors_returns_no_admins(
    db, client, firebase
):
    viewer = make_user(db, role="admin")
    make_recorded_admin(db, first_name="Jordan", last_name="Reyes")

    response = search(client, firebase.sign_in(viewer), "Quincy")

    assert response.status_code == 200
    assert response.json() == {"admins": []}


@pytest.mark.page("F27", 11)
def test_a_current_admin_with_no_recorded_actions_is_not_offered(db, client, firebase):
    viewer = make_user(db, role="admin", first_name="Viewer", last_name="Staff")
    make_user(db, role="admin", first_name="Morgan", last_name="Lane")

    response = search(client, firebase.sign_in(viewer), "Morgan")

    assert response.status_code == 200
    assert response.json() == {"admins": []}


@pytest.mark.page("F27", 19)
def test_a_former_admin_with_recorded_actions_is_found_and_labeled_former(
    db, client, firebase
):
    viewer = make_user(db, role="admin")
    former = make_recorded_admin(
        db, first_name="Riley", last_name="Moss", email="riley@example.test"
    )
    remove_admin_access(client, firebase, viewer, former)

    response = search(client, firebase.sign_in(viewer), "Riley")

    assert response.status_code == 200
    assert response.json() == {
        "admins": [
            {
                "id": str(former.id),
                "label": "Riley Moss",
                "email": "riley@example.test",
                "is_former": True,
            }
        ]
    }


@pytest.mark.page("F27", 19)
def test_the_filter_does_not_restore_a_former_admins_access(db, client, firebase):
    viewer = make_user(db, role="admin")
    former = make_recorded_admin(db, first_name="Riley", last_name="Moss")
    remove_admin_access(client, firebase, viewer, former)
    viewer_headers = firebase.sign_in(viewer)

    search(client, viewer_headers, "Riley")
    client.get(
        "/admin/actions/log",
        params={"admin_user_id": str(former.id)},
        headers=viewer_headers,
    )
    former_access = client.get("/admin/me", headers=firebase.sign_in(former))

    assert former_access.status_code == 403
    assert former_access.json()["detail"] == "Admin access required."
    assert db.scalar(select(User.role).where(User.id == former.id)) == "player"


@pytest.mark.page("F27", 22)
def test_an_admin_whose_account_was_deleted_is_not_found(db, client, firebase):
    viewer = make_user(db, role="admin")
    deleted = make_recorded_admin(db, first_name="Casey", last_name="Hart")
    anonymize_user(deleted, T0)
    db.commit()

    response = search(client, firebase.sign_in(viewer), "Deleted")

    assert response.status_code == 200
    assert response.json() == {"admins": []}
