"""F27 the action detail and actions whose affected record was deleted."""

import uuid
from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy import select

from backend.models import AdminAction, VenueImage
from backend.tests.factories import (
    make_admin_action,
    make_community_game_detail,
    make_game,
    make_participant,
    make_user,
    make_venue,
)

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


def staff_delete_a_community_game(db, client, firebase):
    """A free community game, built as publishing builds it, that staff delete.

    The host holds a place on the roster. Staff delete the game through the
    game delete, which records the "Game deleted" action. Returns the staff
    member, the game, and that action.
    """
    staff = make_user(db, role="admin", date_of_birth=date(1990, 1, 1))
    host = make_user(db, hosting_status="eligible", date_of_birth=date(1990, 1, 1))
    venue = make_venue(db)
    game = make_game(
        db,
        game_type="community",
        starts_at=datetime.now(UTC) + timedelta(days=2),
        host=host,
        created_by=host,
        venue=venue,
        title=f"{venue.name} 7v7",
        price_per_player_cents=0,
        payment_collection_type="none",
        host_guest_max=6,
    )
    make_participant(
        db, game=game, user=host, participant_type="host", price_cents=0, roster_order=1
    )
    make_community_game_detail(
        db, game=game, payment_methods_snapshot=[], payment_instructions_snapshot=None
    )
    deleted = client.delete(f"/games/{game.id}", headers=firebase.sign_in(staff))
    assert deleted.status_code == 200, deleted.text
    action = db.scalars(
        select(AdminAction).where(AdminAction.action_type == "delete_game")
    ).one()
    return staff, game, action


@pytest.mark.page("F27", 7)
def test_the_detail_returns_the_action_and_the_records_admin_page(db, client, firebase):
    admin = make_user(
        db,
        role="admin",
        first_name="Avery",
        last_name="Staff",
        email="avery@example.test",
    )
    game = make_game(db, starts_at=T0 + timedelta(days=3), title="Sunday Pickup")
    action = make_admin_action(
        db,
        admin=admin,
        action_type="cancel_game",
        created_at=T0,
        reason="Field closed.",
        target_game_id=game.id,
    )

    response = client.get(
        f"/admin/actions/{action.id}", headers=firebase.sign_in(admin)
    )

    assert response.status_code == 200
    body = response.json()
    assert datetime.fromisoformat(body.pop("created_at")) == T0
    assert body == {
        "id": str(action.id),
        "action_type": "cancel_game",
        "action_label": "Official game cancelled",
        "admin_label": "Avery Staff",
        "admin_email": "avery@example.test",
        "reason": "Field closed.",
        "primary_target": {
            "target_type_label": "Official game",
            "label": "Sunday Pickup",
            "destination_path": f"/admin/official-games/{game.id}",
        },
    }


@pytest.mark.page("F27", 7)
def test_a_record_with_no_admin_page_has_no_admin_page_link(db, client, firebase):
    admin = make_user(db, role="admin")
    venue = make_venue(db)
    # A photo staff removed keeps its row; venue photos have no admin page.
    photo = VenueImage(
        id=uuid.uuid4(),
        venue_id=venue.id,
        storage_object_key="venues/front.jpg",
        storage_bucket="test-bucket",
        storage_account_id="test-account",
        content_type="image/jpeg",
        size_bytes=1024,
        caption="Front entrance",
        image_status="removed",
    )
    db.add(photo)
    db.commit()
    action = make_admin_action(
        db,
        admin=admin,
        action_type="remove_venue_image",
        created_at=T0,
        target_venue_id=venue.id,
        target_venue_image_id=photo.id,
    )

    response = client.get(
        f"/admin/actions/{action.id}", headers=firebase.sign_in(admin)
    )

    assert response.status_code == 200
    assert response.json()["primary_target"] == {
        "target_type_label": "Venue photo",
        "label": "Front entrance",
        "destination_path": None,
    }


@pytest.mark.page("F27", 12)
def test_a_row_whose_record_was_deleted_shows_its_type_and_identifier(
    db, client, firebase, stripe
):
    staff, game, action = staff_delete_a_community_game(db, client, firebase)

    response = client.get("/admin/actions/log", headers=firebase.sign_in(staff))

    assert response.status_code == 200
    [row] = response.json()["actions"]
    assert (row["id"], row["target_label"]) == (str(action.id), f"Game {game.id}")


@pytest.mark.page("F27", 12)
def test_the_detail_of_a_deleted_record_shows_the_fallback_and_no_link(
    db, client, firebase, stripe
):
    staff, game, action = staff_delete_a_community_game(db, client, firebase)

    response = client.get(
        f"/admin/actions/{action.id}", headers=firebase.sign_in(staff)
    )

    assert response.status_code == 200
    assert response.json()["primary_target"] == {
        "target_type_label": "Game",
        "label": f"Game {game.id}",
        "destination_path": None,
    }
