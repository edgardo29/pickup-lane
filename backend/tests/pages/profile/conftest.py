"""F12 data and outside-service answers; application workflows run unchanged."""

import uuid
from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from backend.models import (
    Booking,
    Game,
    GameCredit,
    GameParticipant,
    Refund,
    SubPost,
    SubPostRequest,
    SupportFlag,
    User,
    UserPaymentMethod,
    UserSettings,
    UserStats,
    WaitlistEntry,
)
from backend.tests.factories import make_booking, make_participant, make_user


@pytest.fixture(autouse=True)
def fixed_profile_time(clock):
    return clock


def player(db, **overrides):
    values = {
        "first_name": "Jordan",
        "last_name": "Player",
        "date_of_birth": date(1990, 1, 1),
        "email_verified_at": datetime.now(UTC),
        "hosting_status": "eligible",
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    }
    values.update(overrides)
    return make_user(db, **values)


def save(db, row):
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def waiting(db, game, user, position=1, **overrides):
    booking = make_booking(
        db,
        game=game,
        buyer=user,
        booking_status="waitlisted",
        payment_status="not_required",
        reservation_status="not_required",
        booked_at=None,
    )
    make_participant(
        db, game=game, booking=booking, user=user, participant_status="waitlisted"
    )
    values = {
        "id": uuid.uuid4(),
        "game_id": game.id,
        "user_id": user.id,
        "position": position,
    }
    values.update(overrides)
    return save(db, WaitlistEntry(**values))


def snapshot(db):
    db.expire_all()
    models = (
        User,
        UserSettings,
        UserStats,
        Game,
        Booking,
        GameParticipant,
        WaitlistEntry,
        UserPaymentMethod,
        Refund,
        GameCredit,
        SubPost,
        SubPostRequest,
        SupportFlag,
    )
    return {
        model.__tablename__: sorted(
            repr(tuple(row)) for row in db.execute(select(model.__table__))
        )
        for model in models
    }


@pytest.fixture
def deletion_services(firebase, stripe, monkeypatch):
    from backend.firebase_admin_client import FirebaseAdminConfigError
    from backend.services import account_deletion_service as service

    real_delete = service.delete_firebase_user
    state = SimpleNamespace(deleted=[], fail_identity=False)

    def delete(uid):
        if state.fail_identity:
            raise FirebaseAdminConfigError("Firebase deletion is unavailable.")
        real_delete(uid)
        state.deleted.append(uid)

    monkeypatch.setattr(service, "delete_firebase_user", delete)
    monkeypatch.setattr(service, "detach_payment_method", stripe.detach_payment_method)
    return state


def delete(client, firebase, user, **overrides):
    headers = firebase.sign_in(user)
    return client.request(
        "DELETE",
        "/auth/account",
        headers=headers,
        json={"confirmation": overrides.get("confirmation", "delete")},
    )
