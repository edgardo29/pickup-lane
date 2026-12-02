"""F28 booked spots: confirmed players and active checkout holds (Section 4.3).

Players join through checkout, are added by staff, add guests, leave on time
or late, are removed by staff, and join the waitlist through the real
workflows. A checkout holds its places for two minutes. Refunded places are
added as rows: no workflow refunds a place today, and the database allows it.
"""

from datetime import date, timedelta

import pytest
from sqlalchemy import select

from backend.models import Booking, GameParticipant
from backend.tests.factories import make_participant, make_saved_card, make_user


def card_for(body, game):
    return next(card for card in body["games"] if card["id"] == str(game.id))


def test_booked_spots_count_confirmed_players_and_active_checkout_holds(
    now,
    clock,
    db,
    client,
    firebase,
    staff,
    stripe,
    checkout,
    add_guests,
    official_game,
    official_games,
):
    game = official_game(starts_at=now + timedelta(days=2), total_spots=14)
    # Confirmed: two players through checkout and one added by staff.
    stripe.confirm_status = "succeeded"
    checkout(game)
    host_of_guest, card = checkout(game)
    added = make_user(db, date_of_birth=date(1990, 1, 1))
    response = client.post(
        f"/admin/official-games/{game.id}/players",
        headers=firebase.sign_in(staff),
        json={"user_id": str(added.id), "reason": "Paid at the field."},
    )
    assert response.status_code == 201, response.text
    # Holds: a guest whose payment is processing, a player and guest whose
    # checkout is processing, and a player whose card needs authentication.
    stripe.confirm_status = "processing"
    add_guests(game, player=host_of_guest, card=card)
    checkout(game, guest_count=1)
    stripe.confirm_status = "requires_action"
    checkout(game)

    # One second before the holds expire.
    clock.move_to(now + timedelta(minutes=2) - timedelta(seconds=1))
    card_body = card_for(official_games(), game)

    # 3 confirmed + 1 guest hold + (player + guest) + 1 player.
    assert card_body["booked_spots"] == 7
    assert card_body["total_spots"] == 14


@pytest.mark.parametrize(
    "elapsed",
    [timedelta(minutes=2), timedelta(minutes=2, seconds=1)],
    ids=["at_expiry", "after_expiry"],
)
def test_an_expired_checkout_hold_is_not_counted_as_booked(
    now, clock, db, stripe, checkout, add_guests, official_game, official_games, elapsed
):
    game = official_game(starts_at=now + timedelta(days=2))
    stripe.confirm_status = "succeeded"
    player, card = checkout(game)
    stripe.confirm_status = "processing"
    add_guests(game, player=player, card=card)
    checkout(game, guest_count=1)
    stripe.confirm_status = "requires_action"
    checkout(game)

    # Checkout holds a place for two minutes.
    clock.move_to(now + elapsed)
    card_body = card_for(official_games(), game)

    assert card_body["booked_spots"] == 1
    # The holds have expired but have not been cleaned up yet.
    held = db.scalars(
        select(GameParticipant).where(
            GameParticipant.game_id == game.id,
            GameParticipant.participant_status == "pending_payment",
        )
    ).all()
    assert len(held) == 4
    assert sorted(
        db.scalars(
            select(Booking.payment_status).where(
                Booking.game_id == game.id,
                Booking.booking_status == "pending_payment",
            )
        ).all()
    ) == ["processing", "requires_action"]


def test_places_that_hold_no_spot_are_not_counted(
    now,
    clock,
    db,
    client,
    firebase,
    stripe,
    checkout,
    leave,
    remove_player,
    official_game,
    official_games,
):
    # Six spots, starting in 30 hours: leaving now is on time (24 hours or
    # more before the start), and leaving seven hours later is late.
    game = official_game(
        starts_at=now + timedelta(hours=30), total_spots=6, format_label="3v3"
    )
    stripe.confirm_status = "succeeded"
    on_time, _ = checkout(game)
    late, _ = checkout(game)
    removed, _ = checkout(game)
    checkout(game, guest_count=2)
    leave(game, player=on_time)
    remove_player(game, player=removed)
    clock.move_to(now + timedelta(hours=7))
    leave(game, player=late)
    # The three free spots are booked again, so the game is full and the next
    # player joins the waitlist.
    checkout(game, guest_count=2)
    waiting = make_user(
        db, date_of_birth=date(1990, 1, 1), stripe_customer_id="cus_test_waiting"
    )
    response = client.post(
        f"/games/{game.id}/join",
        headers=firebase.sign_in(waiting),
        json={
            "guest_count": 0,
            "payment_method_id": str(make_saved_card(db, user=waiting).id),
            "auto_charge_consent_accepted": True,
            "auto_charge_consent_version": "waitlist-auto-charge-v1",
        },
    )
    assert response.json()["status"] == "waitlisted", response.text
    make_participant(db, game=game, participant_status="refunded")

    full = official_games(view="full")

    assert card_for(full, game)["booked_spots"] == 6
    assert sorted(
        db.scalars(
            select(GameParticipant.participant_status).where(
                GameParticipant.game_id == game.id,
                GameParticipant.participant_status != "confirmed",
            )
        ).all()
    ) == ["cancelled", "late_cancelled", "refunded", "removed", "waitlisted"]


def test_a_game_filled_only_by_expired_checkout_holds_stays_in_active(
    now, clock, stripe, checkout, official_game, official_games
):
    game = official_game(
        starts_at=now + timedelta(days=2), total_spots=6, format_label="3v3"
    )
    stripe.confirm_status = "processing"
    checkout(game, guest_count=2)
    checkout(game, guest_count=2)
    assert [card["id"] for card in official_games(view="full")["games"]] == [
        str(game.id)
    ]

    clock.move_to(now + timedelta(minutes=2))

    active = official_games(view="active")["games"]
    assert [card["id"] for card in active] == [str(game.id)]
    assert active[0]["booked_spots"] == 0
    assert official_games(view="full")["games"] == []
