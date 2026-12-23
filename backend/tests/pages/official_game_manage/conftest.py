"""Test data shared by the F30 Official Game Manage tests.

Games, bookings, and staff actions are built the way the app builds them: paid
bookings through checkout, staff-added players and hosts through this page's
own endpoints, and official-game edits through the Edit Official Game service.
"""

from __future__ import annotations

import uuid
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import date, timedelta
from threading import Event

from sqlalchemy import select, text

# App modules are imported inside the helpers: pytest loads this file before
# the test settings are in place when this folder is named on the command line.

REASON = "Rule violation at the last game"
HISTORICAL_STATUSES = ("cancelled", "completed", "expired", "removed")


def make_historical(clock, db, client, firebase, staff, game, status):
    """Move a published game with its players into a historical status.

    Staff cancel it through this page. No workflow completes, expires, or
    removes a game yet, so those statuses are saved directly after its end.
    """
    if status == "cancelled":
        response = cancel(client, firebase, staff, game)
        assert response.status_code == 200, response.text
        db.expire_all()
        return
    clock.move_to(game.ends_at + timedelta(minutes=1))
    # State set by hand: no app workflow reaches it yet
    game.game_status = status
    if status == "completed":
        game.completed_at = clock.now
    db.commit()


def player(db, **overrides):
    """A player whose profile is complete, as Finish Profile leaves it."""
    from backend.tests.factories import make_user

    return make_user(db, date_of_birth=date(1990, 1, 1), **overrides)


def admin(db, **overrides):
    return player(db, role="admin", **overrides)


def start_at_database_time(clock, db):
    """Line the test clock up with PostgreSQL's, for tests that also use checkout."""
    from backend.tests.conftest import database_now

    clock.move_to(database_now(db))


def official_game(clock, db, *, starts_in=timedelta(days=2), **overrides):
    """A paid $10 official game as staff create it: no host, no host guests."""
    from backend.tests.factories import make_game

    return make_game(
        db,
        game_type="official",
        starts_at=clock.now + starts_in,
        host_guest_max=0,
        **overrides,
    )


def three_a_side_game(clock, db, **overrides):
    """A 3v3 official game with 6 spots, the fewest a game can have."""
    return official_game(clock, db, format_label="3v3", total_spots=6, **overrides)


def paying_player(db, stripe=None, **overrides):
    """A complete player with a Stripe customer and one saved card.

    Pass the stripe fixture when Stripe must also know the card, as when the
    waitlist charges it off-session.
    """
    from backend.tests.factories import make_saved_card

    user = player(
        db, stripe_customer_id=f"cus_test_{uuid.uuid4().hex[:10]}", **overrides
    )
    card = make_saved_card(db, user=user)
    if stripe is not None:
        from backend.services.stripe_service import StripePaymentMethodCardResult

        stripe.cards[card.stripe_payment_method_id] = StripePaymentMethodCardResult(
            id=card.stripe_payment_method_id,
            customer_id=user.stripe_customer_id,
            card_fingerprint=card.card_fingerprint,
            card_brand=card.card_brand,
            card_last4=card.card_last4,
            exp_month=card.exp_month,
            exp_year=card.exp_year,
        )
    return user, card


def book(client, firebase, game, user, card, *, guests=0):
    """Book a paid official game through checkout, as the player does.

    Pass no card when game credit pays in full.
    """
    body = {"guest_count": guests}
    if card is not None:
        body["payment_method_id"] = str(card.id)
    response = client.post(
        f"/checkout/games/{game.id}/payment-intent",
        headers=firebase.sign_in(user),
        json=body,
    )
    assert response.status_code == 201, response.text
    return response


def booked_player(client, firebase, db, game, *, guests=0):
    """A player who booked the game through checkout with their card."""
    user, card = paying_player(db)
    book(client, firebase, game, user, card, guests=guests)
    return user, booking_for(db, game, user)


def fill_spots(client, firebase, db, game, count):
    """This many players each book one spot through checkout with their card."""
    return [booked_player(client, firebase, db, game)[0] for _ in range(count)]


def leave(client, firebase, game, user, choice=None):
    """The player leaves the game on Game Details with their whole party."""
    body = {} if choice is None else {"relief_choice": choice}
    return client.post(
        f"/games/{game.id}/leave", headers=firebase.sign_in(user), json=body
    )


def join_waitlist(client, firebase, db, stripe, game, *, guests=0):
    """A player joins the full game's waitlist with a saved card."""
    waiting, card = paying_player(db, stripe)
    joined = client.post(
        f"/games/{game.id}/join",
        headers=firebase.sign_in(waiting),
        json={
            "guest_count": guests,
            "payment_method_id": str(card.id),
            "auto_charge_consent_accepted": True,
            "auto_charge_consent_version": "waitlist-auto-charge-v1",
        },
    )
    assert joined.status_code == 201, joined.text
    return waiting


GUEST_IN_CHECKOUT = (
    "A guest is still in checkout for this booking. Try again once it finishes."
)


def add_guest_in_checkout(
    clock,
    client,
    firebase,
    db,
    stripe,
    game,
    user,
    card,
    *,
    credit_cents=500,
    stripe_status="requires_action",
):
    """The player starts adding one $10 guest and is still in checkout.

    By default $5 of their game credit is held for the guest and Stripe still
    wants the card confirmed for the other $5.
    """
    if credit_cents:
        give_credit(clock, db, client, firebase, user, credit_cents)
    stripe.confirm_status = stripe_status
    response = client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(user),
        json={"guest_count": 1, "payment_method_id": str(card.id)},
    )
    assert response.status_code == 201, response.text
    stripe.confirm_status = "succeeded"


def guest_in_checkout(clock, client, firebase, db, stripe, game):
    """A player who paid $10 by card, adding a guest who is still in checkout."""
    user, card = paying_player(db)
    book(client, firebase, game, user, card)
    add_guest_in_checkout(clock, client, firebase, db, stripe, game, user, card)
    return user, booking_for(db, game, user)


def booking_for(db, game, user):
    from backend.models import Booking

    return db.scalars(
        select(Booking).where(
            Booking.game_id == game.id, Booking.buyer_user_id == user.id
        )
    ).one()


def booked_an_hour_ago(clock, *bookings):
    """The bookings were made an hour ago, before staff change the game."""
    for booking in bookings:
        booking.booked_at = booking.created_at = clock.now - timedelta(hours=1)


def issue_credit(client, firebase, db, staff, booking, amount_cents, *, payment=None):
    """Staff issue the player game credit for a booking from the money pages.

    With ``payment`` the credit names that card payment only, not the booking,
    as a credit issued from a payment does.
    """
    from backend.models import GameCredit

    source = (
        {"source_booking_id": str(booking.id)}
        if payment is None
        else {"source_payment_id": str(payment.id)}
    )
    response = client.post(
        "/admin/game-credits/issue",
        headers=firebase.sign_in(staff),
        json={
            "user_id": str(booking.buyer_user_id),
            "amount_cents": amount_cents,
            "source_game_id": str(booking.game_id),
            "note": "Goodwill credit",
            **source,
        },
    )
    assert response.status_code == 201, response.text
    return db.get(GameCredit, uuid.UUID(response.json()["id"]))


def give_credits(clock, db, client, firebase, user, amounts):
    """Game credits the player can spend, issued by staff for other games.

    Staff can only credit a booking, so the player first pays for one later
    official game per credit with their saved card. Staff credit the bookings
    only after the last one, because checkout spends credit before the card.
    """
    from backend.models import UserPaymentMethod

    card = db.scalars(
        select(UserPaymentMethod).where(UserPaymentMethod.user_id == user.id)
    ).one()
    bookings = []
    for days, amount_cents in enumerate(amounts, start=9):
        other_game = official_game(
            clock,
            db,
            starts_in=timedelta(days=days),
            price_per_player_cents=amount_cents,
        )
        book(client, firebase, other_game, user, card)
        bookings.append(booking_for(db, other_game, user))
    staff = admin(db)
    return [
        issue_credit(client, firebase, db, staff, booking, amount_cents)
        for booking, amount_cents in zip(bookings, amounts, strict=True)
    ]


def give_credit(clock, db, client, firebase, user, amount_cents):
    """One game credit the player can spend; see ``give_credits``."""
    (credit,) = give_credits(clock, db, client, firebase, user, [amount_cents])
    return credit


def make_inactive(client, firebase, db, monkeypatch, staff, user, status):
    """The user's account stops being active, as the app does it.

    Staff suspend them, or they delete their account and Firebase does not
    answer, which leaves the deletion pending.
    """
    if status == "suspended":
        headers = firebase.sign_in(staff)
        preview = client.post(
            f"/admin/users/{user.id}/suspension-preview", headers=headers
        )
        assert preview.status_code == 200, preview.text
        response = client.post(
            f"/admin/users/{user.id}/suspend",
            headers=headers,
            json={
                "preview_token": preview.json()["preview_token"],
                "reason": REASON,
                "idempotency_key": f"suspend-{uuid.uuid4().hex}",
            },
        )
        assert response.status_code == 200, response.text
    else:
        from firebase_admin import auth

        def no_answer(*args, **kwargs):
            raise TimeoutError("Firebase did not answer.")

        headers = firebase.sign_in(user)
        with monkeypatch.context() as outage:
            outage.setattr(auth, "delete_user", no_answer)
            # The browser gets the app's error answer, not the exception itself.
            outage.setattr(client._transport, "raise_server_exceptions", False)
            response = client.request(
                "DELETE",
                "/auth/account",
                headers=headers,
                json={"confirmation": "delete"},
            )
        assert response.status_code == 503, response.text
    db.expire_all()
    assert user.account_status == status


def staff_credit_for_payment(client, firebase, db, staff, booking, amount_cents):
    """Game credit staff issued for the booking's card payment, not the booking."""
    from backend.models import Payment

    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()
    return issue_credit(
        client, firebase, db, staff, booking, amount_cents, payment=payment
    )


def roster_spot(db, game, user):
    """The user's own active roster place in the game."""
    from backend.models import GameParticipant

    return db.scalars(
        select(GameParticipant).where(
            GameParticipant.game_id == game.id,
            GameParticipant.user_id == user.id,
            GameParticipant.participant_status.in_(("confirmed", "pending_payment")),
        )
    ).one()


def guest_spot(db, booking):
    from backend.models import GameParticipant

    return db.scalars(
        select(GameParticipant).where(
            GameParticipant.booking_id == booking.id,
            GameParticipant.participant_type == "guest",
        )
    ).first()


def add_player(client, firebase, staff, game, user):
    return client.post(
        f"/admin/official-games/{game.id}/players",
        headers=firebase.sign_in(staff),
        json={"user_id": str(user.id)},
    )


def staff_added_player(client, firebase, db, staff, game):
    """A player staff added through this page: a free, confirmed spot."""
    user = player(db)
    response = add_player(client, firebase, staff, game, user)
    assert response.status_code == 201, response.text
    return user


def assign_host(client, firebase, staff, game, user):
    return client.post(
        f"/admin/official-games/{game.id}/host",
        headers=firebase.sign_in(staff),
        json={"host_user_id": str(user.id)},
    )


def host_credits(db, booking):
    """The (amount, amount still available) of each host credit on this booking."""
    from backend.models import GameCredit

    db.expire_all()
    return db.execute(
        select(GameCredit.amount_cents, GameCredit.available_cents).where(
            GameCredit.source_booking_id == booking.id,
            GameCredit.credit_reason == "official_host_assignment",
        )
    ).all()


def remove_host(client, firebase, staff, game, reason=REASON):
    return client.post(
        f"/admin/official-games/{game.id}/host/remove",
        headers=firebase.sign_in(staff),
        json={"reason": reason},
    )


def removal_preview(client, firebase, staff, game, participant):
    return client.post(
        f"/admin/official-games/{game.id}/participants/{participant.id}/remove-preview",
        headers=firebase.sign_in(staff),
    )


def remove(client, firebase, staff, game, participant, *, reason=REASON, preview=None):
    """Confirm a removal with the latest preview's token and outcome."""
    preview = (
        preview or removal_preview(client, firebase, staff, game, participant).json()
    )
    return client.post(
        f"/admin/official-games/{game.id}/participants/{participant.id}/remove",
        headers=firebase.sign_in(staff),
        json={
            "preview_token": preview["preview_token"],
            "outcome": (preview["allowed_outcomes"] or ["remove_only"])[0],
            "reason": reason,
        },
    )


def cancellation_preview(client, firebase, staff, game):
    return client.post(
        f"/admin/official-games/{game.id}/cancel-preview",
        headers=firebase.sign_in(staff),
    )


def cancel(client, firebase, staff, game, *, reason="Field closed", preview=None):
    preview = preview or cancellation_preview(client, firebase, staff, game).json()
    return client.post(
        f"/admin/official-games/{game.id}/cancel",
        headers=firebase.sign_in(staff),
        json={"preview_token": preview["preview_token"], "reason": reason},
    )


def edit_official_game(db, game, staff, **changes):
    """Save a staff edit to an official game through the Edit Official Game service."""
    # Imported here: this file loads before the test settings are in place.
    from backend.schemas.admin_official_game_schema import AdminOfficialGameUpdate
    from backend.services.official_game_service import update_official_game

    return update_official_game(
        db,
        admin_user=staff,
        game_id=game.id,
        update_request=AdminOfficialGameUpdate(**changes),
    )


def game_records(db):
    """Every saved record this page's actions can change, with every column.

    Comparing it before and after shows any row a request added, removed, or
    changed.
    """
    from backend import models

    db.flush()
    return {
        name: db.execute(select(model.__table__).order_by(model.id)).all()
        for name in (
            "Game",
            "Booking",
            "GameParticipant",
            "WaitlistEntry",
            "GameChangeRemovalRequest",
            "Payment",
            "Refund",
            "GameCredit",
            "GameCreditUsage",
            "GameChat",
            "ChatMessage",
            "Notification",
        )
        if (model := getattr(models, name))
    }


def overlapping_requests(monkeypatch, module, last_step, first, second):
    """Send ``second`` after ``first`` made its change but before it is saved.

    ``last_step`` names the function in ``module`` that ``first`` calls just
    before it commits. ``first`` waits there until ``second`` has finished or
    is waiting for a database lock, so the two requests always overlap.
    """
    original = getattr(module, last_step)
    first_changed, save_first = Event(), Event()

    def hold_the_first(*args, **kwargs):
        result = original(*args, **kwargs)
        if not first_changed.is_set():
            first_changed.set()
            assert save_first.wait(10)
        return result

    monkeypatch.setattr(module, last_step, hold_the_first)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first_response = pool.submit(first)
        try:
            assert first_changed.wait(10)
            second_response = pool.submit(second)
            wait_until_finished_or_locked(second_response)
        finally:
            save_first.set()
        return first_response.result(), second_response.result()


def wait_until_finished_or_locked(request):
    """Return once the request has finished or is waiting for a database lock."""
    from backend.database import engine

    waiting = text(
        "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
        "AND wait_event_type = 'Lock' AND wait_event <> 'advisory'"
    )
    for _ in range(200):
        if wait([request], timeout=0.05).done:
            return
        with engine.connect() as connection:
            if connection.scalar(waiting):
                return
    raise AssertionError("The second request neither finished nor waited for a lock.")


def stripe_answers_the_refunds(db, monkeypatch, refund_status):
    """The worker runs every queued refund, and Stripe answers with this status."""
    # Imported here: this file loads before the test settings are in place.
    from backend.services import refund_fulfillment_service
    from backend.services.durable_job_service import (
        DurableJobRegistry,
        claim_job,
        complete_job,
    )
    from backend.services.payment_job_service import build_production_job_registry
    from backend.services.stripe_service import StripeRefundResult

    # Stripe refunds are configured in production; only Stripe's answer is fake.
    monkeypatch.setattr(
        refund_fulfillment_service, "validate_refund_preflight", lambda currency: None
    )
    monkeypatch.setattr(
        refund_fulfillment_service,
        "create_refund",
        lambda **request: StripeRefundResult(
            id=f"re_test_{uuid.uuid4().hex[:8]}",
            status=refund_status,
            amount_cents=request["amount_cents"],
            currency=request["currency"],
            charge_id=request["charge_id"],
            payment_intent_id=None,
            metadata={key: str(value) for key, value in request["metadata"].items()},
        ),
    )
    # Checkout queued its own payment jobs too; the worker here runs refunds only.
    refunds_only = DurableJobRegistry(
        [
            build_production_job_registry().definition_for(
                refund_fulfillment_service.STRIPE_REFUND_FULFILLMENT_JOB,
                refund_fulfillment_service.REFUND_JOB_PAYLOAD_VERSION,
            )
        ]
    )
    while (
        claim := claim_job(db, registry=refunds_only, worker_identity="test-worker")
    ) is not None:
        # A real worker runs in a fresh session; drop what this test session
        # remembers so the handler reads the current rows.
        db.expire_all()
        result = refund_fulfillment_service.handle_refund_fulfillment(db, claim.job)
        # The worker records the job's outcome and commits it.
        complete_job(
            db,
            job_id=claim.job.id,
            lease_token=claim.lease_token,
            result_metadata=result.result_metadata,
        )
        db.commit()
