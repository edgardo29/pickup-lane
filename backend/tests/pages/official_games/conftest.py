"""Shared setup for the Official Games page tests.

Official games are built as the admin create form saves them: published,
titled "<venue> <format>", created by staff, and without a host until one is
assigned. Players join through real checkout, and games are cancelled through
the real staff cancellation. Checkout and cancellation read PostgreSQL's clock,
so every test runs at the database's current time.

Factories are imported inside the fixtures: pytest loads this file before the
test settings are in place.
"""

import uuid
from datetime import date, timedelta

import pytest


@pytest.fixture
def now(clock, db):
    """The database's current time, with the app's clock moved to it."""
    from backend.tests.conftest import database_now

    current = database_now(db)
    clock.move_to(current)
    return current


@pytest.fixture
def staff(db):
    from backend.tests.factories import make_user

    return make_user(db, role="admin", date_of_birth=date(1990, 1, 1))


@pytest.fixture
def official_games(client, firebase, staff):
    """Call the Official Games list as staff and return the successful body."""

    def call(**params):
        response = client.get(
            "/admin/official-games", params=params, headers=firebase.sign_in(staff)
        )
        assert response.status_code == 200, response.text
        return response.json()

    return call


@pytest.fixture
def official_game(db, staff):
    """Create an official game as the admin create form saves it. Its title is
    always "<venue> <format>": Create and Edit Official Game generate it, and
    staff cannot type their own. A 7v7 game needs at least 14 spots and a 3v3
    game at least 6."""
    from backend.tests.factories import make_game, make_venue

    def create(*, starts_at, venue=None, format_label="7v7", **values):
        venue = venue or make_venue(db, name=f"Field {uuid.uuid4().hex[:6]}")
        return make_game(
            db,
            starts_at=starts_at,
            venue=venue,
            created_by=staff,
            title=f"{venue.name} {format_label}",
            format_label=format_label,
            **values,
        )

    return create


@pytest.fixture
def ended_game(official_game):
    """An official game that started in the past and ended as completed,
    expired, or removed. No workflow sets these statuses yet; the game carries
    what the database requires of each."""

    def create(game_status, *, starts_at, **values):
        if game_status == "completed":
            values["completed_at"] = starts_at + timedelta(hours=1)
        return official_game(starts_at=starts_at, game_status=game_status, **values)

    return create


@pytest.fixture
def cancel(client, firebase, staff):
    """Cancel an official game through the staff cancellation."""

    def call(game):
        headers = firebase.sign_in(staff)
        preview = client.post(
            f"/admin/official-games/{game.id}/cancel-preview", headers=headers
        )
        assert preview.status_code == 200, preview.text
        cancelled = client.post(
            f"/admin/official-games/{game.id}/cancel",
            headers=headers,
            json={
                "preview_token": preview.json()["preview_token"],
                "reason": "Field closed.",
            },
        )
        assert cancelled.status_code == 200, cancelled.text

    return call


@pytest.fixture
def checkout(db, client, firebase, stripe):
    """A player books through checkout with a saved card, as on Game Details.

    ``stripe.confirm_status`` decides whether the payment succeeds or is still
    processing, which keeps the places on a checkout hold. Returns the player
    and their card, so the same player can add guests later.
    """

    from backend.tests.factories import make_saved_card, make_user

    def book(game, *, guest_count=0, player=None, card=None):
        if player is None:
            player = make_user(
                db,
                date_of_birth=date(1990, 1, 1),
                stripe_customer_id=f"cus_test_{uuid.uuid4().hex[:10]}",
            )
            card = make_saved_card(db, user=player)
        response = client.post(
            f"/checkout/games/{game.id}/payment-intent",
            headers=firebase.sign_in(player),
            json={"guest_count": guest_count, "payment_method_id": str(card.id)},
        )
        assert response.status_code == 201, response.text
        return player, card

    return book


@pytest.fixture
def add_guests(client, firebase, stripe):
    """A player with a confirmed place adds guests through guest checkout."""

    def call(game, *, player, card, guest_count=1):
        response = client.post(
            f"/checkout/games/{game.id}/guest-payment-intent",
            headers=firebase.sign_in(player),
            json={"guest_count": guest_count, "payment_method_id": str(card.id)},
        )
        assert response.status_code == 201, response.text

    return call


@pytest.fixture
def leave(client, firebase):
    """A player leaves the game for a refund to their card, as on Game Details."""

    def call(game, *, player):
        response = client.post(
            f"/games/{game.id}/leave",
            headers=firebase.sign_in(player),
            json={"relief_choice": "original_payment_method"},
        )
        assert response.status_code == 200, response.text

    return call


@pytest.fixture
def remove_player(db, client, firebase, staff):
    """Staff remove a paid player and refund their card, as on Official Game Manage."""
    from sqlalchemy import select

    from backend.models import GameParticipant

    def call(game, *, player):
        participant = db.scalars(
            select(GameParticipant).where(
                GameParticipant.game_id == game.id,
                GameParticipant.user_id == player.id,
            )
        ).one()
        headers = firebase.sign_in(staff)
        path = f"/admin/official-games/{game.id}/participants/{participant.id}"
        preview = client.post(f"{path}/remove-preview", headers=headers)
        assert preview.status_code == 200, preview.text
        removed = client.post(
            f"{path}/remove",
            headers=headers,
            json={
                "preview_token": preview.json()["preview_token"],
                "outcome": "refund_cash_and_remove_party",
                "reason": "Asked to be removed.",
            },
        )
        assert removed.status_code == 200, removed.text

    return call


@pytest.fixture
def assign_host(client, firebase, staff):
    """Staff assign a confirmed player as the game's host."""

    def call(game, *, player):
        response = client.post(
            f"/admin/official-games/{game.id}/host",
            headers=firebase.sign_in(staff),
            json={"host_user_id": str(player.id)},
        )
        assert response.status_code == 200, response.text

    return call
