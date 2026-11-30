"""F27 sensitive views recorded by other admin pages (Section 4.2)."""

from datetime import UTC, datetime, timedelta

import pytest

from backend.tests.factories import make_game, make_user

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


@pytest.mark.page("F27", 9)
def test_opening_a_sensitive_record_records_a_matching_view(
    committed_db, client, firebase
):
    # The view is saved by its own audit session, a separate connection.
    db = committed_db
    viewer = make_user(db, role="admin", first_name="Avery", last_name="Staff")
    other_admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3), title="Sunday Pickup")

    opened = client.get(
        f"/admin/official-games/{game.id}/bookings",
        headers=firebase.sign_in(viewer),
    )
    response = client.get("/admin/actions/log", headers=firebase.sign_in(other_admin))

    assert opened.status_code == 200
    assert response.status_code == 200
    actions = response.json()["actions"]
    assert len(actions) == 1
    row = actions[0]
    assert (row["action_label"], row["admin_label"], row["target_label"]) == (
        "Official game bookings viewed",
        "Avery Staff",
        "Sunday Pickup",
    )
