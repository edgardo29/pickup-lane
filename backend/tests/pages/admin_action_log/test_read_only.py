"""F27 entries cannot be added, edited, or deleted from the log (Section 4.5)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from backend.models import AdminAction
from backend.tests.factories import make_admin_action, make_game, make_user

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


def action_count(db) -> int:
    return db.scalar(select(func.count()).select_from(AdminAction))


@pytest.mark.parametrize("path", ["/admin/actions", "/admin/actions/{id}/notes"])
def test_adding_an_entry_or_a_note_is_refused(db, client, firebase, path):
    """F27 Section 4.5: entries cannot be added from this page."""
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    action = make_admin_action(db, admin=admin, created_at=T0, target_game_id=game.id)
    before = action_count(db)

    response = client.post(
        path.format(id=action.id),
        json={"note": "Added later.", "action_type": "cancel_game"},
        headers=firebase.sign_in(admin),
    )

    assert response.status_code == 410
    assert action_count(db) == before


@pytest.mark.parametrize("method", ["PATCH", "PUT", "DELETE"])
def test_editing_or_deleting_an_entry_is_refused(db, client, firebase, method):
    """F27 Section 4.5: entries cannot be edited or deleted from this page."""
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    action = make_admin_action(
        db, admin=admin, created_at=T0, reason="Field closed.", target_game_id=game.id
    )

    response = client.request(
        method,
        f"/admin/actions/{action.id}",
        json={"reason": "Changed."},
        headers=firebase.sign_in(admin),
    )

    assert response.status_code == 405
    db.expire_all()
    stored = db.get(AdminAction, action.id)
    assert (stored.reason, stored.outcome, stored.created_at) == (
        "Field closed.",
        "succeeded",
        T0,
    )
