"""F27 readable names instead of identifiers or technical keys (Section 4.3)."""

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from backend.models import PaymentEvent, VenueImage, WaitlistEntry
from backend.services.account_deletion_service import anonymize_user
from backend.tests.factories import (
    make_admin_action,
    make_game,
    make_user,
    make_venue,
)

T0 = datetime(2026, 6, 15, 17, 0, tzinfo=UTC)


def only_row(response) -> dict:
    assert response.status_code == 200
    [row] = response.json()["actions"]
    return row


@pytest.mark.page("F27", 18)
def test_every_action_type_has_a_readable_name(db, client, firebase):
    admin = make_user(db, role="admin")

    response = client.get("/admin/actions/log", headers=firebase.sign_in(admin))

    assert response.status_code == 200
    technical = [
        option["action_type"]
        for option in response.json()["action_type_options"]
        if option["label"] == option["action_type"].replace("_", " ").title()
        or "_" in option["label"]
    ]
    assert technical == []


@pytest.mark.page("F27", 18)
def test_a_sensitive_view_row_names_the_record(committed_db, client, firebase):
    # The view is saved by its own audit session, a separate connection.
    db = committed_db
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3), title="Sunday Pickup")
    headers = firebase.sign_in(admin)
    assert (
        client.get(f"/admin/official-games/{game.id}/bookings", headers=headers)
    ).status_code == 200

    row = only_row(client.get("/admin/actions/log", headers=headers))

    assert (row["action_label"], row["target_label"]) == (
        "Official game bookings viewed",
        "Sunday Pickup",
    )


@pytest.mark.page("F27", 18)
def test_a_sensitive_view_detail_names_the_record(committed_db, client, firebase):
    # The view is saved by its own audit session, a separate connection.
    db = committed_db
    admin = make_user(db, role="admin")
    game = make_game(db, starts_at=T0 + timedelta(days=3), title="Sunday Pickup")
    headers = firebase.sign_in(admin)
    assert (
        client.get(f"/admin/official-games/{game.id}/bookings", headers=headers)
    ).status_code == 200
    action_id = only_row(client.get("/admin/actions/log", headers=headers))["id"]

    response = client.get(f"/admin/actions/{action_id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["primary_target"] == {
        "target_type_label": "Official game",
        "label": "Sunday Pickup",
        "destination_path": f"/admin/official-games/{game.id}",
    }


@pytest.mark.page("F27", 18)
def test_a_payment_event_target_shows_a_readable_name(db, client, firebase):
    admin = make_user(db, role="admin")
    event = PaymentEvent(
        id=uuid.uuid4(),
        provider_event_id=f"evt_{uuid.uuid4().hex}",
        event_type="payment_intent.succeeded",
        event_envelope={},
        provider_created_at=T0,
        processing_status="processed",
        processed_at=T0,
    )
    db.add(event)
    db.commit()
    make_admin_action(
        db,
        admin=admin,
        action_type="update_payment_event",
        created_at=T0,
        target_payment_event_id=event.id,
    )

    row = only_row(client.get("/admin/actions/log", headers=firebase.sign_in(admin)))

    assert row["target_label"] == "Payment event Processed"


@pytest.mark.page("F27", 18)
def test_a_waitlist_entry_target_shows_a_readable_name(db, client, firebase):
    admin = make_user(db, role="admin")
    player = make_user(db)
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    entry = WaitlistEntry(
        id=uuid.uuid4(), game_id=game.id, user_id=player.id, position=1
    )
    db.add(entry)
    db.commit()
    make_admin_action(
        db,
        admin=admin,
        action_type="read_staff_waitlist_entry_detail",
        created_at=T0,
        reason=None,
        target_waitlist_entry_id=entry.id,
    )

    row = only_row(client.get("/admin/actions/log", headers=firebase.sign_in(admin)))

    assert row["target_label"] == "Waitlist entry Active"


@pytest.mark.page("F27", 18)
def test_an_account_or_admin_with_no_name_is_shown_by_email(db, client, firebase):
    viewer = make_user(db, role="admin")
    admin = make_user(
        db, role="admin", first_name=None, last_name=None, email="ops@example.test"
    )
    player = make_user(db, first_name=None, last_name=None, email="player@example.test")
    make_admin_action(
        db,
        admin=admin,
        action_type="user_role_changed",
        created_at=T0,
        target_user_id=player.id,
    )

    row = only_row(client.get("/admin/actions/log", headers=firebase.sign_in(viewer)))

    assert (row["admin_label"], row["target_label"]) == (
        "ops@example.test",
        "player@example.test",
    )


@pytest.mark.page("F27", 18)
def test_a_venue_photo_with_no_caption_is_shown_as_venue_photo(db, client, firebase):
    admin = make_user(db, role="admin")
    venue = make_venue(db)
    image = VenueImage(
        id=uuid.uuid4(),
        venue_id=venue.id,
        storage_object_key="venues/photo.jpg",
        storage_bucket="test-bucket",
        storage_account_id="test-account",
        content_type="image/jpeg",
        size_bytes=1024,
        image_status="removed",
    )
    db.add(image)
    db.commit()
    make_admin_action(
        db,
        admin=admin,
        action_type="remove_venue_image",
        created_at=T0,
        target_venue_id=venue.id,
        target_venue_image_id=image.id,
    )

    row = only_row(client.get("/admin/actions/log", headers=firebase.sign_in(admin)))

    assert row["target_label"] == "Venue photo"


@pytest.mark.page("F27", 22)
def test_a_deleted_admins_action_stays_listed_as_deleted_user(db, client, firebase):
    viewer = make_user(db, role="admin")
    deleted = make_user(db, role="admin", first_name="Casey", last_name="Hart")
    game = make_game(db, starts_at=T0 + timedelta(days=3))
    action = make_admin_action(db, admin=deleted, created_at=T0, target_game_id=game.id)
    anonymize_user(deleted, T0 + timedelta(days=1))
    db.commit()

    row = only_row(client.get("/admin/actions/log", headers=firebase.sign_in(viewer)))

    assert (row["id"], row["admin_label"]) == (str(action.id), "Deleted User")
