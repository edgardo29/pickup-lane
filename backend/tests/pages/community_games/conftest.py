"""Shared setup for the Community Games page tests.

Community games are built the way the app builds them: each one is published
through Create Game by its own host, whose first publication has no fee. So
the game is titled "<venue> <format>", stores the two-letter state code the
form offers, and holds the host's own confirmed place. Players join and leave
through Game Details, hosts cancel there, and staff hide, pause, flag, and
hide payment text through Community Game Detail. No workflow moves a game to
Completed, Expired, or Removed yet, so those games are published and then
given that status. Publishing reads the app's clock, so every test runs at the
database's current time.

Factories are imported inside the fixtures: pytest loads this file before the
test settings are in place.
"""

import uuid
from datetime import UTC, date, datetime, timedelta

import pytest

VENMO = {"type": "venmo", "value": "@pickup-host"}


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
def community_games(client, firebase, staff):
    """Call the Community Games list as staff and return the successful body."""

    def call(**params):
        response = client.get(
            "/admin/community-games", params=params, headers=firebase.sign_in(staff)
        )
        assert response.status_code == 200, response.text
        return response.json()

    return call


@pytest.fixture
def make_host(db):
    """An active, email-verified account eligible to host."""
    from backend.tests.factories import make_user

    def create(**values):
        return make_user(
            db,
            hosting_status="eligible",
            email_verified_at=datetime.now(UTC),
            date_of_birth=date(1990, 1, 1),
            **values,
        )

    return create


@pytest.fixture
def publish(db, client, firebase, make_host):
    """Publish a community game through Create Game as its own host.

    A paid game lists the host's Venmo, as Create Game requires. A 3v3 game
    needs at least 6 spots and a 7v7 game at least 14. Returns the game.
    """
    from backend.models import Game

    def create(
        starts_at,
        *,
        venue_name=None,
        city="Chicago",
        state="IL",
        format_label="7v7",
        total_spots=14,
        price_per_player_cents=0,
        host=None,
    ):
        host = host or make_host()
        venue_name = venue_name or f"Park {uuid.uuid4().hex[:6]}"
        response = client.post(
            "/community-games/publish",
            headers=firebase.sign_in(host),
            json={
                "starts_at": starts_at.isoformat(),
                "ends_at": (starts_at + timedelta(hours=2)).isoformat(),
                "timezone": "America/Chicago",
                "format_label": format_label,
                "game_player_group": "coed",
                "skill_level": "intermediate",
                "environment_type": "outdoor",
                "total_spots": total_spots,
                "price_per_player_cents": price_per_player_cents,
                "venue": {
                    "name": venue_name,
                    "address_line_1": f"{uuid.uuid4().int % 9000 + 100} W Main St",
                    "city": city,
                    "state": state,
                    "postal_code": "60608",
                    "country_code": "US",
                },
                "payment_methods_snapshot": (
                    [VENMO] if price_per_player_cents > 0 else []
                ),
                "payment_instructions_snapshot": None,
                "custom_rules_text": None,
                "game_notes": None,
                "parking_notes": None,
                "payment_method_id": None,
                "expected_fee_cents": 0,
            },
        )
        assert response.status_code == 201, response.text
        assert response.json()["status"] == "published", response.text
        return db.get(Game, uuid.UUID(response.json()["game"]["id"]))

    return create


@pytest.fixture
def join(db, client, firebase):
    """A player joins through Game Details, bringing ``guests`` guests.

    Returns the player.
    """
    from backend.tests.factories import make_user

    def call(game, *, guests=0, player=None):
        player = player or make_user(db, date_of_birth=date(1990, 1, 1))
        response = client.post(
            f"/games/{game.id}/join",
            headers=firebase.sign_in(player),
            json={"guest_count": guests},
        )
        assert response.status_code == 201, response.text
        return player

    return call


@pytest.fixture
def fill(join):
    """Take every open spot of a 3v3 game of 6 spots: the host holds one, a
    player brings two guests, and another player brings one."""

    def call(game):
        join(game, guests=2)
        join(game, guests=1)

    return call


@pytest.fixture
def leave(client, firebase):
    """A player leaves through Game Details."""

    def call(game, *, player):
        response = client.post(
            f"/games/{game.id}/leave", headers=firebase.sign_in(player), json={}
        )
        assert response.status_code == 200, response.text

    return call


@pytest.fixture
def host_cancel(db, client, firebase):
    """The host cancels the game through Game Details."""
    from backend.models import User

    def call(game):
        host = db.get(User, game.host_user_id)
        response = client.post(
            f"/games/{game.id}/cancel", headers=firebase.sign_in(host), json={}
        )
        assert response.status_code == 200, response.text

    return call


@pytest.fixture
def end(db):
    """Give a published game an ended status no workflow sets yet, with what
    the database requires of it."""

    def call(game, game_status):
        game.game_status = game_status
        if game_status == "completed":
            game.completed_at = game.ends_at
        db.flush()

    return call


@pytest.fixture
def staff_action(client, firebase, staff):
    """Staff take an action on Community Game Detail, such as ``hide``,
    ``pause-joining``, ``flag-for-review``, or ``hide-payment-text``."""

    def call(game, action):
        response = client.post(
            f"/admin/community-games/{game.id}/{action}",
            headers=firebase.sign_in(staff),
            json={
                "reason": "Reported by a player.",
                "idempotency_key": f"test-{uuid.uuid4().hex}",
            },
        )
        assert response.status_code == 200, response.text
        return response.json()

    return call
