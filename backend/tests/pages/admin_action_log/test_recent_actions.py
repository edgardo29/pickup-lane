"""F27 the recent actions list: order, row contents, Load More, and limits."""

import json
from base64 import urlsafe_b64decode, urlsafe_b64encode
from datetime import UTC, datetime, timedelta

import pytest

from backend.tests.factories import make_admin_action, make_game, make_user

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


def action_ids(response) -> list[str]:
    return [action["id"] for action in response.json()["actions"]]


@pytest.mark.page("F27", 1)
def test_recent_actions_load_newest_first(db, client, firebase):
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    middle = make_admin_action(
        db, admin=admin, created_at=T0 - timedelta(hours=1), target_game_id=game.id
    )
    newest = make_admin_action(db, admin=admin, created_at=T0, target_game_id=game.id)
    oldest = make_admin_action(
        db, admin=admin, created_at=T0 - timedelta(hours=2), target_game_id=game.id
    )

    response = client.get("/admin/actions/log", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    assert action_ids(response) == [str(newest.id), str(middle.id), str(oldest.id)]


@pytest.mark.page("F27", 2)
def test_a_row_shows_the_readable_action_admin_record_and_time(db, client, firebase):
    admin = make_user(db, role="admin", first_name="Avery", last_name="Staff")
    game = make_game(db, starts_at=T0 + timedelta(days=3), title="Sunday Pickup")
    action = make_admin_action(
        db,
        admin=admin,
        action_type="cancel_game",
        created_at=T0,
        reason="Field closed.",
        target_game_id=game.id,
    )

    response = client.get("/admin/actions/log", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    [row] = response.json()["actions"]
    assert {key: value for key, value in row.items() if key != "created_at"} == {
        "id": str(action.id),
        "action_label": "Official game cancelled",
        "admin_label": "Avery Staff",
        "target_label": "Sunday Pickup",
        "reason_preview": "Field closed.",
    }
    assert datetime.fromisoformat(row["created_at"]) == T0


@pytest.mark.page("F27", 2)
def test_a_reason_preview_appears_only_when_a_reason_exists(db, client, firebase):
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    with_reason = make_admin_action(
        db, admin=admin, created_at=T0, reason="Field closed.", target_game_id=game.id
    )
    without_reason = make_admin_action(
        db,
        admin=admin,
        created_at=T0 - timedelta(minutes=1),
        reason=None,
        target_game_id=game.id,
    )

    response = client.get("/admin/actions/log", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    previews = {row["id"]: row["reason_preview"] for row in response.json()["actions"]}
    assert previews == {
        str(with_reason.id): "Field closed.",
        str(without_reason.id): None,
    }


@pytest.mark.page("F27", 6)
def test_the_next_actions_continue_in_order_without_duplicates(db, client, firebase):
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    actions = [
        make_admin_action(
            db,
            admin=admin,
            created_at=T0 - timedelta(minutes=index),
            target_game_id=game.id,
        )
        for index in range(52)
    ]
    headers = firebase.sign_in(admin)

    first = client.get("/admin/actions/log", headers=headers)
    second = client.get(
        "/admin/actions/log",
        params={"cursor": first.json()["next_cursor"]},
        headers=headers,
    )

    assert (first.status_code, second.status_code) == (200, 200)
    assert first.json()["has_more"] is True
    assert len(first.json()["actions"]) == 50
    assert second.json()["has_more"] is False
    assert second.json()["next_cursor"] is None
    assert action_ids(first) + action_ids(second) == [
        str(action.id) for action in actions
    ]


@pytest.mark.page("F27", 14)
def test_actions_sharing_a_time_keep_a_stable_order_across_batches(
    db, client, firebase
):
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    actions = [
        make_admin_action(db, admin=admin, created_at=T0, target_game_id=game.id)
        for _ in range(53)
    ]
    headers = firebase.sign_in(admin)

    first = client.get("/admin/actions/log", headers=headers)
    second = client.get(
        "/admin/actions/log",
        params={"cursor": first.json()["next_cursor"]},
        headers=headers,
    )
    repeated = client.get("/admin/actions/log", headers=headers)

    assert (first.status_code, second.status_code) == (200, 200)
    listed = action_ids(first) + action_ids(second)
    assert listed == sorted((str(action.id) for action in actions), reverse=True)
    assert action_ids(repeated) == action_ids(first)


def test_a_changed_load_more_position_is_refused(db, client, firebase):
    """F27 Section 3.1: Load More refuses a position the browser changed."""
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    for index in range(51):
        make_admin_action(
            db,
            admin=admin,
            created_at=T0 - timedelta(minutes=index),
            target_game_id=game.id,
        )
    headers = firebase.sign_in(admin)
    cursor = client.get("/admin/actions/log", headers=headers).json()["next_cursor"]
    body, signature = cursor.split(".")
    # Move the position back to the newest action, keeping the old signature.
    envelope = json.loads(urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    envelope["payload"]["created_at"] = (T0 + timedelta(minutes=1)).isoformat()
    changed_body = urlsafe_b64encode(json.dumps(envelope).encode()).decode().rstrip("=")

    response = client.get(
        "/admin/actions/log",
        params={"cursor": f"{changed_body}.{signature}"},
        headers=headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "cursor is invalid."


def test_a_load_more_position_from_another_filter_is_refused(db, client, firebase):
    """F27 Section 3.1: Load More refuses a position from another filter."""
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    for index in range(51):
        make_admin_action(
            db,
            admin=admin,
            action_type="cancel_game",
            created_at=T0 - timedelta(minutes=index),
            target_game_id=game.id,
        )
    headers = firebase.sign_in(admin)
    cursor = client.get(
        "/admin/actions/log", params={"action_type": "cancel_game"}, headers=headers
    ).json()["next_cursor"]

    response = client.get(
        "/admin/actions/log",
        params={"cursor": cursor, "admin_user_id": str(admin.id)},
        headers=headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "cursor does not match the current query."


@pytest.mark.page("F27", 13)
def test_filters_with_no_matching_actions_return_no_actions(db, client, firebase):
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    make_admin_action(
        db,
        admin=admin,
        action_type="cancel_game",
        created_at=T0,
        target_game_id=game.id,
    )

    response = client.get(
        "/admin/actions/log",
        params={"action_type": "publish_platform_notice"},
        headers=firebase.sign_in(admin),
    )

    assert response.status_code == 200
    body = response.json()
    assert (body["actions"], body["has_more"], body["next_cursor"]) == ([], False, None)


@pytest.mark.parametrize("param", ["created_after", "limit"])
def test_a_date_filter_or_page_size_choice_is_refused(db, client, firebase, param):
    """F27 Section 4.4: the log has no date filter or page-size choice."""
    admin = make_user(db, role="admin")

    response = client.get(
        "/admin/actions/log",
        params={param: "2026-06-01" if param == "created_after" else "10"},
        headers=firebase.sign_in(admin),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == {
        "code": "admin_action_log_unsupported_query_param",
        "message": "Admin Action Log only supports its documented filters.",
        "params": [param],
    }


def test_the_list_carries_no_total_count(db, client, firebase):
    """F27 Section 4.4: the log has no total count."""
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    make_admin_action(db, admin=admin, created_at=T0, target_game_id=game.id)

    response = client.get("/admin/actions/log", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    assert set(response.json()) == {
        "actions",
        "action_type_options",
        "limit",
        "next_cursor",
        "has_more",
    }
