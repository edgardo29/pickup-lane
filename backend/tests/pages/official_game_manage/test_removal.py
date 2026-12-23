"""F30 previewing and removing a player from an official game (Section 3.5)."""

import time
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import (
    Booking,
    Game,
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    MoneyIssue,
    Notification,
    Payment,
    Refund,
    WaitlistEntry,
)
from backend.tests.pages.official_game_manage.conftest import (
    GUEST_IN_CHECKOUT,
    HISTORICAL_STATUSES,
    REASON,
    add_player,
    admin,
    assign_host,
    book,
    booked_player,
    booking_for,
    fill_spots,
    game_records,
    give_credit,
    give_credits,
    guest_in_checkout,
    guest_spot,
    host_credits,
    join_waitlist,
    make_historical,
    official_game,
    paying_player,
    removal_preview,
    remove,
    roster_spot,
    staff_added_player,
    staff_credit_for_payment,
    start_at_database_time,
    stripe_answers_the_refunds,
    three_a_side_game,
)


def paid_game(clock, db):
    """A paid $10 official game two days out, at the database's time for checkout."""
    start_at_database_time(clock, db)
    return official_game(clock, db)


def refunds(db):
    return [
        (refund.amount_cents, refund.refund_status, refund.origin_workflow)
        for refund in db.scalars(select(Refund).order_by(Refund.created_at))
    ]


def credit_uses(db, booking):
    """The booking's credit uses, as (type, status, amount)."""
    db.expire_all()
    return sorted(
        (use.usage_type, use.usage_status, use.amount_cents)
        for use in db.scalars(
            select(GameCreditUsage).where(GameCreditUsage.booking_id == booking.id)
        )
    )


def credit_left(db, credit):
    db.expire_all()
    return db.get(GameCredit, credit.id).available_cents


def all_notices(db):
    """Every notice, as (ID, user, type, game)."""
    return {
        (notice.id, notice.user_id, notice.notification_type, notice.related_game_id)
        for notice in db.scalars(select(Notification))
    }


def new_notices(db, before):
    """The (user, type, game) of notices sent since ``before``."""
    return sorted(
        (user_id, kind, game_id)
        for _id, user_id, kind, game_id in all_notices(db) - before
    )


def player_removal_notices(db, user):
    """The user's player-removed notices, as (type, game)."""
    return db.execute(
        select(Notification.notification_type, Notification.related_game_id).where(
            Notification.user_id == user.id,
            Notification.notification_type == "game_player_removed_by_admin",
        )
    ).all()


def card_payment(db, booking):
    return db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()


def active_roster_count(db, game):
    db.expire_all()
    return db.scalar(
        select(func.count(GameParticipant.id)).where(
            GameParticipant.game_id == game.id,
            GameParticipant.participant_status.in_(("confirmed", "pending_payment")),
        )
    )


def add_paid_guest(client, firebase, game, user, card):
    """The player adds a paid guest to their booking through checkout."""
    response = client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(user),
        json={"guest_count": 1, "payment_method_id": str(card.id)},
    )
    assert response.status_code == 201, response.text


def remove_own_guest_for_a_refund(client, firebase, game, user):
    """The player removes one of their paid guests, choosing a refund (Game Details)."""
    response = client.post(
        f"/games/{game.id}/guests/remove",
        headers=firebase.sign_in(user),
        json={"remove_count": 1, "relief_choice": "original_payment_method"},
    )
    assert response.status_code == 200, response.text


@pytest.mark.page("F30", 20)
def test_the_preview_of_a_card_paid_booking_shows_the_refund_and_changes_nothing(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    before = game_records(db)

    response = removal_preview(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (preview["booking_id"], preview["booking_total_cents"]) == (
        str(booking.id),
        1000,
    )
    assert [
        (party["id"], party["participant_type"], party["is_selected"])
        for party in preview["affected_participants"]
    ] == [(str(spot.id), "registered_user", True)]
    assert (
        preview["cash_refundable_cents"],
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
    ) == (1000, True, ["refund_cash_and_remove_party"])
    assert game_records(db) == before


@pytest.mark.page("F30", 20)
@pytest.mark.parametrize("reason_length", [999, 1000])
def test_confirming_a_card_paid_removal_refunds_the_card_paid_amount(
    clock, db, client, firebase, stripe, reason_length
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game)

    response = remove(
        client,
        firebase,
        staff,
        game,
        roster_spot(db, game, user),
        reason="x" * reason_length,
    )

    assert response.status_code == 200, response.text
    assert refunds(db) == [(1000, "approved", "player_removal")]
    (refund,) = db.scalars(select(Refund)).all()
    assert (refund.booking_id, refund.payment_id) == (
        booking.id,
        card_payment(db, booking).id,
    )


@pytest.mark.page("F30", 20)
def test_a_refund_waiting_for_stripe_needs_no_money_issue_review(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    answer = response.json()
    assert [
        (refund["amount_cents"], refund["refund_status"])
        for refund in answer["refunds"]
    ] == [(1000, "approved")]
    assert (answer["refund_follow_up_required"], answer["money_issue_ids"]) == (
        False,
        [],
    )
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0


def credited_host(clock, db, client, firebase, *, tender, guests):
    """A player who paid for their spot and guests, then whom staff made host.

    Making them host returns their own spot's $10 as game credit.
    """
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    if tender == "credit":
        give_credit(clock, db, client, firebase, user, 1000 * (1 + guests))
        card = None
    book(client, firebase, game, user, card, guests=guests)
    assignment = assign_host(client, firebase, staff, game, user)
    assert assignment.status_code == 200, assignment.text
    return staff, game, booking_for(db, game, user), roster_spot(db, game, user)


def previewed_return(preview):
    """What the preview says goes back: (card refund, credit restored, credit issued)."""
    return (
        preview["cash_refundable_cents"],
        preview["credit_restorable_cents"],
        preview["credit_issuable_cents"],
    )


def assert_party_removed_and_no_host(db, game, booking):
    db.expire_all()
    assert db.get(Game, game.id).host_user_id is None
    assert db.get(Booking, booking.id).booking_status == "cancelled"


@pytest.mark.page("F30", 58)
@pytest.mark.parametrize("tender", ["card", "credit"])
def test_removing_a_credited_host_without_guests_returns_nothing(
    clock, db, client, firebase, stripe, tender
):
    staff, game, booking, spot = credited_host(
        clock, db, client, firebase, tender=tender, guests=0
    )
    before = game_records(db)

    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert preview["automatic_outcome_available"] is True
    assert preview["clears_host_designation"] is True
    assert previewed_return(preview) == (0, 0, 0)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    assert_party_removed_and_no_host(db, game, booking)
    after = game_records(db)
    for kept in ("Payment", "Refund", "GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 58)
def test_removing_a_credited_host_refunds_only_the_card_paid_guest(
    clock, db, client, firebase, stripe
):
    staff, game, booking, spot = credited_host(
        clock, db, client, firebase, tender="card", guests=1
    )
    before = game_records(db)

    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert preview["automatic_outcome_available"] is True
    assert preview["clears_host_designation"] is True
    assert previewed_return(preview) == (1000, 0, 0)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    assert refunds(db) == [(1000, "approved", "player_removal")]
    assert_party_removed_and_no_host(db, game, booking)
    after = game_records(db)
    for kept in ("GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 58)
def test_removing_a_credited_host_issues_new_credit_only_for_the_credit_paid_guest(
    clock, db, client, firebase, stripe
):
    staff, game, booking, spot = credited_host(
        clock, db, client, firebase, tender="credit", guests=1
    )
    before = game_records(db)

    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert preview["automatic_outcome_available"] is True
    assert preview["clears_host_designation"] is True
    assert previewed_return(preview) == (0, 0, 1000)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    after = game_records(db)
    assert [
        (credit.user_id, credit.credit_reason, credit.amount_cents)
        for credit in after["GameCredit"]
        if credit not in before["GameCredit"]
    ] == [(booking.buyer_user_id, "admin_credit", 1000)]
    for kept in ("Refund", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert_party_removed_and_no_host(db, game, booking)
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 20)
def test_confirming_a_card_paid_removal_removes_the_party_and_cancels_the_booking(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game, guests=1)
    spot = roster_spot(db, game, user)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert sorted(
        db.scalars(
            select(GameParticipant.participant_status).where(
                GameParticipant.booking_id == booking.id
            )
        )
    ) == ["removed", "removed"]


@pytest.mark.page("F30", 58)
def test_a_credited_host_gets_a_combined_notice_when_the_guest_value_is_returned(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 1800)
    book(client, firebase, game, user, card, guests=1)
    booking = booking_for(db, game, user)
    assignment = assign_host(client, firebase, staff, game, user)
    assert assignment.status_code == 200, assignment.text

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))
    assert response.status_code == 200, response.text
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")

    assert refunds(db) == [(200, "succeeded", "player_removal")]
    assert sorted(
        db.execute(
            select(GameCredit.credit_reason, GameCredit.amount_cents).where(
                GameCredit.source_booking_id == booking.id
            )
        )
    ) == [("admin_credit", 800), ("official_host_assignment", 1000)]
    assert db.execute(
        select(Notification.title, Notification.summary).where(
            Notification.user_id == user.id,
            Notification.notification_type == "booking_refunded",
        )
    ).all() == [
        (
            "Refund and credit processed",
            "Your refund was processed and your game credit was added.",
        )
    ]


@pytest.mark.page("F30", 20)
def test_the_removed_player_is_notified(clock, db, client, firebase, stripe):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)

    assert (
        remove(client, firebase, staff, game, roster_spot(db, game, user)).status_code
        == 200
    )

    assert player_removal_notices(db, user) == [
        ("game_player_removed_by_admin", game.id)
    ]


@pytest.mark.page("F30", 20)
def test_after_a_removal_the_roster_count_drops_and_the_spot_opens(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, format_label="5v5", total_spots=10)
    user, _booking = booked_player(client, firebase, db, game)
    for _ in range(9):
        staff_added_player(client, firebase, db, staff, game)
    assert active_roster_count(db, game) == 10

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert active_roster_count(db, game) == 9


@pytest.mark.page("F30", 30)
def test_a_removal_without_recent_identity_confirmation_changes_nothing(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    before = game_records(db)
    stale = firebase.sign_in(staff, auth_time=int(time.time()) - 24 * 60 * 60)

    response = client.post(
        f"/admin/official-games/{game.id}/participants/{spot.id}/remove",
        headers=stale,
        json={
            "preview_token": preview["preview_token"],
            "outcome": preview["allowed_outcomes"][0],
            "reason": REASON,
        },
    )

    assert response.status_code == 403
    assert response.json()["detail"] == {
        "code": "AUTH.RECENT_AUTH_REQUIRED",
        "message": "Confirm your identity to continue.",
    }
    assert game_records(db) == before


@pytest.mark.page("F30", 20)
@pytest.mark.parametrize(
    "reason",
    [None, "", "x" * 1001],
    ids=["no reason", "empty reason", "1001 characters"],
)
def test_a_removal_needs_a_reason_of_up_to_1000_characters(
    clock, db, client, firebase, stripe, reason
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    before = game_records(db)
    body = {
        "preview_token": preview["preview_token"],
        "outcome": preview["allowed_outcomes"][0],
    }
    if reason is not None:
        body["reason"] = reason

    response = client.post(
        f"/admin/official-games/{game.id}/participants/{spot.id}/remove",
        headers=firebase.sign_in(staff),
        json=body,
    )

    assert response.status_code == 422
    assert game_records(db) == before


@pytest.mark.page("F30", 20)
def test_a_removal_needs_a_reason_with_text(clock, db, client, firebase, stripe):
    """Section 3.5: a required reason made only of spaces is refused."""
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    before = game_records(db)

    response = remove(
        client, firebase, staff, game, roster_spot(db, game, user), reason="   "
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert game_records(db) == before


@pytest.mark.page("F30", 21)
def test_removing_a_credit_paid_player_restores_the_credit_without_a_refund(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    credit = give_credit(clock, db, client, firebase, user, 1000)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)
    assert credit_left(db, credit) == 0

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert refunds(db) == []
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 1000),
        ("restore", "restored", 1000),
    ]
    assert credit_left(db, credit) == 1000


@pytest.mark.page("F30", 22)
def test_the_preview_of_a_card_and_credit_paid_booking_shows_both_returns(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 400)
    book(client, firebase, game, user, card)

    response = removal_preview(
        client, firebase, staff, game, roster_spot(db, game, user)
    )

    assert response.status_code == 200, response.text
    preview = response.json()
    assert previewed_return(preview) == (600, 400, 0)
    assert (preview["automatic_outcome_available"], preview["allowed_outcomes"]) == (
        True,
        ["refund_cash_restore_credit_and_remove_party"],
    )


@pytest.mark.page("F30", 22)
def test_a_card_and_credit_paid_removal_restores_the_credit_and_refunds_the_card(
    clock, db, client, firebase, stripe
):
    """Section 3.5: credit is restored and the card-paid part refunded."""
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    credit = give_credit(clock, db, client, firebase, user, 400)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert refunds(db) == [(600, "approved", "player_removal")]
    (refund,) = db.scalars(select(Refund)).all()
    assert refund.payment_id == card_payment(db, booking).id
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 400),
        ("restore", "restored", 400),
    ]
    assert credit_left(db, credit) == 400


@pytest.mark.page("F30", 22)
def test_a_card_and_credit_paid_removal_restores_the_credit_before_refunding_the_card(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.5: credits are handled before cash refunds."""
    from backend.services import official_game_player_removal_service as removal

    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 400)
    book(client, firebase, game, user, card)
    steps = []
    restore_credit = removal.restore_redeemed_game_credits
    refund_card = removal.execute_admin_removal_refunds

    def restoring_credit(*args, **kwargs):
        steps.append("credit restored")
        return restore_credit(*args, **kwargs)

    def refunding_card(*args, **kwargs):
        steps.append("card refunded")
        return refund_card(*args, **kwargs)

    monkeypatch.setattr(removal, "restore_redeemed_game_credits", restoring_credit)
    monkeypatch.setattr(removal, "execute_admin_removal_refunds", refunding_card)

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert steps == ["credit restored", "card refunded"]


def checkout_hold(clock, db, client, firebase, stripe, *, credit_cents=0):
    """A player in the middle of checkout: Stripe still wants the card confirmed."""
    game = paid_game(clock, db)
    user, card = paying_player(db)
    credit = (
        give_credit(clock, db, client, firebase, user, credit_cents)
        if credit_cents
        else None
    )
    stripe.confirm_status = "requires_action"
    book(client, firebase, game, user, card)
    return game, user, credit


@pytest.mark.page("F30", 23)
def test_removing_a_player_during_a_checkout_hold_releases_the_hold(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game, user, _credit = checkout_hold(clock, db, client, firebase, stripe)
    booking = booking_for(db, game, user)
    spot = roster_spot(db, game, user)
    assert (booking.booking_status, spot.participant_status) == (
        "pending_payment",
        "pending_payment",
    )

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    assert response.json()["outcome"] == "release_pending_hold_and_remove_party"
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert (
        db.get(Booking, booking.id).booking_status,
        db.get(Booking, booking.id).reservation_status,
    ) == (
        "cancelled",
        "released",
    )
    # The payment the hold was waiting on can no longer go through.
    assert db.scalars(
        select(Payment.payment_status).where(Payment.booking_id == booking.id)
    ).all() == ["failed"]


@pytest.mark.page("F30", 23)
def test_removing_a_player_during_a_checkout_hold_returns_reserved_credit(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game, user, credit = checkout_hold(
        clock, db, client, firebase, stripe, credit_cents=500
    )
    booking = booking_for(db, game, user)
    assert credit_uses(db, booking) == [("redeem", "reserved", 500)]
    assert credit_left(db, credit) == 0

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert credit_uses(db, booking) == [("redeem", "released", 500)]
    assert credit_left(db, credit) == 500


@pytest.mark.page("F30", 23)
def test_removing_a_player_during_a_checkout_hold_notifies_them(
    clock, db, client, firebase, stripe
):
    """Section 3.5: the removed player is notified, also during a checkout hold."""
    staff = admin(db)
    game, user, _credit = checkout_hold(clock, db, client, firebase, stripe)

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert player_removal_notices(db, user) == [
        ("game_player_removed_by_admin", game.id)
    ]


@pytest.mark.page("F30", 25)
def test_removing_a_player_from_a_full_game_promotes_the_next_waiting_party(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    start_at_database_time(clock, db)
    game = three_a_side_game(clock, db)
    user, *_others = fill_spots(client, firebase, db, game, 6)
    waiting = join_waitlist(client, firebase, db, stripe, game)
    entry = db.scalars(
        select(WaitlistEntry).where(WaitlistEntry.user_id == waiting.id)
    ).one()
    assert entry.waitlist_status == "active"

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    assert response.json()["waitlist_advanced_entry_ids"] == [str(entry.id)]
    db.expire_all()
    assert db.get(WaitlistEntry, entry.id).waitlist_status != "active"


def free_booking_with_a_guest(clock, db, client, firebase):
    """A player who booked a free official game with one guest through checkout."""
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=0)
    user, _card = paying_player(db)
    book(client, firebase, game, user, None, guests=1)
    return game, user, booking_for(db, game, user)


@pytest.mark.page("F30", 24)
def test_removing_a_guest_notifies_the_booking_owner(
    clock, db, client, firebase, stripe
):
    """Section 3.5: the booking owner is notified when their guest is removed."""
    staff = admin(db)
    game, user, booking = free_booking_with_a_guest(clock, db, client, firebase)
    staff_added_player(client, firebase, db, staff, game)
    before = all_notices(db)

    response = remove(client, firebase, staff, game, guest_spot(db, booking))

    assert response.status_code == 200, response.text
    assert new_notices(db, before) == [
        (user.id, "game_player_removed_by_admin", game.id)
    ]
    assert db.scalars(
        select(Notification.title).where(
            Notification.user_id == user.id,
            Notification.notification_type == "game_player_removed_by_admin",
        )
    ).all() == ["Guest removed"]


@pytest.mark.page("F30", 53)
def test_admin_removing_themselves_as_player_gets_removal_notice(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)
    assert add_player(client, firebase, staff, game, staff).status_code == 201
    spot = roster_spot(db, game, staff)
    before = all_notices(db)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, spot.booking_id).booking_status == "cancelled"
    assert new_notices(db, before) == [
        (staff.id, "game_player_removed_by_admin", game.id)
    ]
    notice = db.scalars(
        select(Notification).where(
            Notification.user_id == staff.id,
            Notification.notification_type == "game_player_removed_by_admin",
        )
    ).one()
    assert (notice.related_booking_id, notice.related_participant_id) == (
        spot.booking_id,
        spot.id,
    )


@pytest.mark.page("F30", 53)
def test_admin_removing_guest_from_own_booking_gets_guest_notice(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=0)
    assert book(client, firebase, game, staff, None, guests=1).status_code == 201
    booking = booking_for(db, game, staff)
    guest = guest_spot(db, booking)
    assert guest is not None
    before = all_notices(db)

    response = remove(client, firebase, staff, game, guest)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, guest.id).participant_status == "removed"
    assert db.get(Booking, booking.id).booking_status == "partially_cancelled"
    assert roster_spot(db, game, staff).participant_status == "confirmed"
    assert new_notices(db, before) == [
        (staff.id, "game_player_removed_by_admin", game.id)
    ]
    notice = db.scalars(
        select(Notification).where(
            Notification.user_id == staff.id,
            Notification.notification_type == "game_player_removed_by_admin",
        )
    ).one()
    assert (notice.title, notice.related_booking_id, notice.related_participant_id) == (
        "Guest removed",
        booking.id,
        guest.id,
    )


@pytest.mark.page("F30", 24)
def test_removing_one_unpaid_guest_removes_only_that_guest(
    clock, db, client, firebase, stripe
):
    """Section 3.5: removing an unpaid guest is remove only and keeps the booking."""
    staff = admin(db)
    game, user, booking = free_booking_with_a_guest(clock, db, client, firebase)
    guest = guest_spot(db, booking)

    response = remove(client, firebase, staff, game, guest)

    assert response.status_code == 200, response.text
    assert response.json()["removed_participant_ids"] == [str(guest.id)]
    db.expire_all()
    assert db.get(GameParticipant, guest.id).participant_status == "removed"
    assert roster_spot(db, game, user).participant_status == "confirmed"
    refreshed = db.get(Booking, booking.id)
    assert (refreshed.booking_status, refreshed.participant_count) == (
        "partially_cancelled",
        1,
    )
    assert refunds(db) == []
    assert db.scalar(select(func.count(GameCreditUsage.id))) == 0


@pytest.mark.page("F30", 24)
def test_removing_a_staff_added_player_moves_no_money(clock, db, client, firebase):
    """Section 3.5: a booking that took no payment is removed with no refund or credit."""
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    spot = roster_spot(db, game, user)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    assert response.json()["outcome"] == "remove_only"
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, spot.booking_id).booking_status == "cancelled"
    assert refunds(db) == []
    assert db.scalar(select(func.count(GameCredit.id))) == 0
    assert db.scalar(select(func.count(GameCreditUsage.id))) == 0


def hosted_by_staff_added_player(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    return staff, game, host


@pytest.mark.page("F30", 26)
def test_the_preview_for_the_host_says_the_host_designation_will_also_be_removed(
    clock, db, client, firebase
):
    staff, game, host = hosted_by_staff_added_player(clock, db, client, firebase)

    response = removal_preview(
        client, firebase, staff, game, roster_spot(db, game, host)
    )

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (
        preview["clears_host_designation"],
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
    ) == (True, True, ["remove_only"])


@pytest.mark.page("F30", 26)
def test_removing_the_host_as_a_player_leaves_the_game_without_a_host(
    clock, db, client, firebase
):
    staff, game, host = hosted_by_staff_added_player(clock, db, client, firebase)
    spot = roster_spot(db, game, host)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert (db.get(Game, game.id).host_user_id, db.get(Game, game.id).game_status) == (
        None,
        "active",
    )


@pytest.mark.page("F30", 26)
def test_the_removed_host_gets_only_the_removal_notice(clock, db, client, firebase):
    staff, game, host = hosted_by_staff_added_player(clock, db, client, firebase)
    before = all_notices(db)

    response = remove(client, firebase, staff, game, roster_spot(db, game, host))

    assert response.status_code == 200, response.text
    assert new_notices(db, before) == [
        (host.id, "game_player_removed_by_admin", game.id)
    ]


@pytest.mark.page("F30", 26)
def test_a_removed_credited_host_also_gets_the_credit_notice_for_their_guest(
    clock, db, client, firebase, stripe
):
    staff, game, booking, spot = credited_host(
        clock, db, client, firebase, tender="credit", guests=1
    )
    before = all_notices(db)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    host_id = booking.buyer_user_id
    assert new_notices(db, before) == sorted(
        [
            (host_id, "booking_refunded", game.id),
            (host_id, "game_player_removed_by_admin", game.id),
        ]
    )
    credit_notice = db.scalars(
        select(Notification).where(
            Notification.user_id == host_id,
            Notification.notification_type == "booking_refunded",
        )
    ).one()
    assert credit_notice.title == "Credit added"


@pytest.mark.page("F30", 53)
def test_admin_removing_themselves_as_host_player_gets_one_player_notice(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)
    assert add_player(client, firebase, staff, game, staff).status_code == 201
    assert assign_host(client, firebase, staff, game, staff).status_code == 200
    spot = roster_spot(db, game, staff)
    before = all_notices(db)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, spot.booking_id).booking_status == "cancelled"
    assert (db.get(Game, game.id).host_user_id, db.get(Game, game.id).game_status) == (
        None,
        "active",
    )
    assert new_notices(db, before) == [
        (staff.id, "game_player_removed_by_admin", game.id)
    ]


def booking_with_a_refund_in_progress(clock, db, client, firebase):
    """A player booked with a paid guest, then removed the guest choosing a refund."""
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game, guests=1)
    remove_own_guest_for_a_refund(client, firebase, game, user)
    return game, user, booking


@pytest.mark.page("F30", 27)
def test_a_booking_with_a_refund_in_progress_cannot_be_removed_automatically(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game, user, _booking = booking_with_a_refund_in_progress(
        clock, db, client, firebase
    )

    response = removal_preview(
        client, firebase, staff, game, roster_spot(db, game, user)
    )

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (preview["automatic_outcome_available"], preview["allowed_outcomes"]) == (
        False,
        [],
    )
    assert preview["blocking_reasons"] == [
        "A refund is already pending or processing for this booking."
    ]


@pytest.mark.page("F30", 27)
def test_a_paid_guest_needing_allocation_cannot_be_removed_automatically(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    _user, booking = booked_player(client, firebase, db, game, guests=2)

    response = removal_preview(client, firebase, staff, game, guest_spot(db, booking))

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (preview["automatic_outcome_available"], preview["allowed_outcomes"]) == (
        False,
        [],
    )
    assert preview["blocking_reasons"] == [
        (
            "Payment and credit are stored for the whole booking, so one paid "
            "guest cannot be allocated automatically."
        )
    ]


@pytest.mark.page("F30", 27)
def test_confirming_a_removal_the_preview_could_not_carry_out_changes_nothing(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    _user, booking = booked_player(client, firebase, db, game, guests=1)
    guest = guest_spot(db, booking)
    preview = removal_preview(client, firebase, staff, game, guest).json()
    before = game_records(db)

    response = client.post(
        f"/admin/official-games/{game.id}/participants/{guest.id}/remove",
        headers=firebase.sign_in(staff),
        json={
            "preview_token": preview["preview_token"],
            "outcome": "refund_cash_and_remove_party",
            "reason": REASON,
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This removal outcome cannot be executed automatically."
    )
    assert game_records(db) == before


@pytest.mark.page("F30", 28)
def test_a_removal_after_the_booking_changed_is_rejected_before_money_moves(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    book(client, firebase, game, user, card)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    add_paid_guest(client, firebase, game, user, card)
    before = game_records(db)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Removal impact changed. Review the latest preview before confirming."
    )
    assert game_records(db) == before


@pytest.mark.page("F30", 29)
def test_a_refund_that_fails_during_a_removal_creates_a_money_issue(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game)
    assert (
        remove(client, firebase, staff, game, roster_spot(db, game, user)).status_code
        == 200
    )

    stripe_answers_the_refunds(db, monkeypatch, "failed")

    db.expire_all()
    (refund,) = db.scalars(select(Refund)).all()
    assert refund.refund_status == "failed"
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_refund_id)
    ).all() == [("refund_failed", refund.id)]
    assert db.get(Booking, booking.id).payment_status != "refunded"
    assert card_payment(db, booking).payment_status != "refunded"


@pytest.mark.page("F30", 29)
@pytest.mark.page("F50", 14)
def test_a_removal_whose_payment_has_no_stripe_charge_creates_a_money_issue(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game)
    # State set by hand: no app workflow reaches it yet
    card_payment(db, booking).provider_charge_id = None
    db.commit()
    spot = roster_spot(db, game, user)

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert refunds(db) == [(1000, "failed", "player_removal")]
    (refund,) = db.scalars(select(Refund)).all()
    issues = db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_refund_id, MoneyIssue.id)
    ).all()
    assert [issue[:2] for issue in issues] == [
        ("refund_missing_provider_reference", refund.id)
    ]
    answer = response.json()
    assert (answer["refund_follow_up_required"], answer["money_issue_ids"]) == (
        True,
        [str(issues[0].id)],
    )
    assert db.get(Booking, booking.id).payment_status == "paid"
    assert card_payment(db, booking).payment_status == "succeeded"


@pytest.mark.page("F30", 29)
@pytest.mark.page("F50", 14)
def test_when_reserved_credit_cannot_be_released_no_one_is_removed(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.5: credits are handled first; a failed credit release stops the removal."""
    from backend.services import official_game_roster_service
    from backend.services.game_credit_service import GameCreditLedgerError

    staff = admin(db)
    game, user, _credit = checkout_hold(
        clock, db, client, firebase, stripe, credit_cents=500
    )
    booking = booking_for(db, game, user)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    before = game_records(db)

    def fail_release(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    monkeypatch.setattr(
        official_game_roster_service, "release_reserved_game_credits", fail_release
    )

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Reserved game credit could not be released. No player was removed; "
        "a Money Issue was created."
    )
    db.expire_all()
    assert game_records(db) == before
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_booking_id)
    ).all() == [("credit_release_failed", booking.id)]


@pytest.mark.page("F30", 29)
@pytest.mark.page("F50", 14)
def test_when_credit_cannot_be_restored_no_one_is_removed_and_a_money_issue_is_created(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.5: credits are handled first; a failed credit return stops the removal."""
    from backend.services import official_game_player_removal_service
    from backend.services.game_credit_service import GameCreditLedgerError

    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    credit = give_credit(clock, db, client, firebase, user, 1000)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    assert preview["allowed_outcomes"] == ["restore_credit_and_remove_party"]
    before = game_records(db)

    def fail_restore(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    monkeypatch.setattr(
        official_game_player_removal_service,
        "restore_redeemed_game_credits",
        fail_restore,
    )

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 409
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "confirmed"
    assert db.get(Booking, booking.id).booking_status == "confirmed"
    assert credit_uses(db, booking) == [("redeem", "redeemed", 1000)]
    assert credit_left(db, credit) == 0
    assert game_records(db) == before
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_booking_id)
    ).all() == [("credit_restore_failed", booking.id)]


@pytest.mark.page("F30", 20)
def test_the_preview_shows_the_refunds_already_made(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.5: the removal preview shows existing refunds."""
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=500)
    user, _booking = booked_player(client, firebase, db, game, guests=1)
    remove_own_guest_for_a_refund(client, firebase, game, user)
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")
    assert [(amount, status) for amount, status, _origin in refunds(db)] == [
        (500, "succeeded")
    ]

    response = removal_preview(
        client, firebase, staff, game, roster_spot(db, game, user)
    )

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (preview["refund_statuses"], preview["cash_refunded_cents"]) == (
        ["succeeded"],
        500,
    )


@pytest.mark.page("F30", 59)
def test_a_booking_with_a_guest_still_in_checkout_cannot_be_removed_yet(
    clock, db, client, firebase, stripe
):
    """Section 3.5: removal waits until the guest's checkout ends."""
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = guest_in_checkout(clock, client, firebase, db, stripe, game)
    before = game_records(db)

    response = removal_preview(
        client, firebase, staff, game, roster_spot(db, game, user)
    )

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
        preview["blocking_reasons"],
    ) == (False, [], [GUEST_IN_CHECKOUT])
    assert game_records(db) == before


@pytest.mark.page("F30", 59)
def test_a_removal_sent_while_a_guest_is_still_in_checkout_changes_nothing(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = guest_in_checkout(clock, client, firebase, db, stripe, game)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    before = game_records(db)

    response = client.post(
        f"/admin/official-games/{game.id}/participants/{spot.id}/remove",
        headers=firebase.sign_in(staff),
        json={
            "preview_token": preview["preview_token"],
            "outcome": "refund_cash_and_remove_party",
            "reason": REASON,
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This removal outcome cannot be executed automatically."
    )
    assert game_records(db) == before


@pytest.mark.page("F30", 27)
def test_a_booking_whose_payment_is_still_processing_cannot_be_removed_yet(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    stripe.confirm_status = "processing"
    book(client, firebase, game, user, card)
    before = game_records(db)

    response = removal_preview(
        client, firebase, staff, game, roster_spot(db, game, user)
    )

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
        preview["blocking_reasons"],
    ) == (
        False,
        [],
        ["A payment is processing. Wait for a final payment state before removal."],
    )
    assert game_records(db) == before


@pytest.mark.page("F30", 24)
def test_removing_a_player_who_booked_a_free_game_through_checkout_moves_no_money(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=0)
    user, _card = paying_player(db)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)
    spot = roster_spot(db, game, user)

    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert (
        preview["allowed_outcomes"],
        preview["cash_refundable_cents"],
        preview["credit_restorable_cents"],
        preview["credit_issuable_cents"],
    ) == (["remove_only"], 0, 0, 0)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert refunds(db) == []
    assert db.scalar(select(func.count(GameCredit.id))) == 0
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0
    assert response.json()["refund_follow_up_required"] is False


@pytest.mark.page("F30", 23)
def test_the_removal_answer_reports_the_held_credit_released(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game, user, _credit = checkout_hold(
        clock, db, client, firebase, stripe, credit_cents=500
    )

    response = remove(client, firebase, staff, game, roster_spot(db, game, user))

    assert response.status_code == 200, response.text
    answer = response.json()
    assert (answer["credit_released_cents"], answer["refund_follow_up_required"]) == (
        500,
        False,
    )


@pytest.mark.page("F30", 62)
def test_a_removal_retried_after_a_credit_failure_needs_no_money_issue_review(
    clock, db, client, firebase, stripe, monkeypatch
):
    from backend.services import official_game_player_removal_service
    from backend.services.game_credit_service import GameCreditLedgerError

    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 1000)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)
    spot = roster_spot(db, game, user)

    def fail_restore(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    with monkeypatch.context() as ledger:
        ledger.setattr(
            official_game_player_removal_service,
            "restore_redeemed_game_credits",
            fail_restore,
        )
        assert remove(client, firebase, staff, game, spot).status_code == 409

    response = remove(client, firebase, staff, game, spot)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 1000),
        ("restore", "restored", 1000),
    ]
    assert db.execute(select(MoneyIssue.issue_type, MoneyIssue.status)).all() == [
        ("credit_restore_failed", "resolved")
    ]
    answer = response.json()
    assert (answer["refund_follow_up_required"], answer["money_issue_ids"]) == (
        False,
        [],
    )


def removal_after_the_guest_came_back(clock, db, client, firebase, *, choice):
    """A $5 game: the player paid for their spot and one guest, then removed the
    guest in Game Details, getting the guest's $5 back as they chose.
    """
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=500)
    user, card = paying_player(db)
    book(client, firebase, game, user, card, guests=1)
    response = client.post(
        f"/games/{game.id}/guests/remove",
        headers=firebase.sign_in(user),
        json={"remove_count": 1, "relief_choice": choice},
    )
    assert response.status_code == 200, response.text
    return staff, game, user, booking_for(db, game, user)


def assert_only_the_rest_is_refunded(
    db, client, firebase, staff, game, user, booking, *, rest_cents=500
):
    """Staff remove the player: the preview offers to refund the rest the booking
    still holds, $5 unless said otherwise, and confirming refunds just that, with
    nothing else returned."""
    spot = roster_spot(db, game, user)
    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert (
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
        preview["blocking_reasons"],
        previewed_return(preview),
    ) == (True, ["refund_cash_and_remove_party"], [], (rest_cents, 0, 0))
    before = game_records(db)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    after = game_records(db)
    assert [
        (refund.amount_cents, refund.origin_workflow, refund.payment_id)
        for refund in after["Refund"]
        if refund not in before["Refund"]
    ] == [(rest_cents, "player_removal", booking_payment(db, booking).id)]
    for kept in ("GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0


def booking_payment(db, booking):
    return db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()


@pytest.mark.page("F30", 63)
def test_removing_a_player_whose_guest_was_refunded_refunds_only_the_rest(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff, game, user, booking = removal_after_the_guest_came_back(
        clock, db, client, firebase, choice="original_payment_method"
    )
    stripe_answers_the_refunds(db, monkeypatch, "succeeded")
    assert [(amount, status) for amount, status, _origin in refunds(db)] == [
        (500, "succeeded")
    ]

    assert_only_the_rest_is_refunded(db, client, firebase, staff, game, user, booking)


@pytest.mark.page("F30", 63)
def test_removing_a_player_whose_guest_came_back_as_credit_refunds_only_the_rest(
    clock, db, client, firebase, stripe
):
    staff, game, user, booking = removal_after_the_guest_came_back(
        clock, db, client, firebase, choice="game_credit"
    )
    assert [
        (credit.credit_reason, credit.amount_cents)
        for credit in db.scalars(
            select(GameCredit).where(GameCredit.source_booking_id == booking.id)
        )
    ] == [("player_cancelled_on_time", 500)]

    assert_only_the_rest_is_refunded(db, client, firebase, staff, game, user, booking)


@pytest.mark.page("F30", 63)
def test_removing_a_player_staff_credited_through_their_payment_refunds_only_the_rest(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game)
    staff_credit = staff_credit_for_payment(client, firebase, db, staff, booking, 400)

    assert_only_the_rest_is_refunded(
        db, client, firebase, staff, game, user, booking, rest_cents=600
    )
    db.refresh(staff_credit)
    assert (staff_credit.amount_cents, staff_credit.available_cents) == (400, 400)


@pytest.mark.page("F30", 63)
def test_removing_a_player_whose_guest_credit_was_restored_restores_only_the_rest(
    clock, db, client, firebase, stripe
):
    # Two $5 game credits paid for the spot and the guest. Removing the guest
    # with a refund put one $5 use back onto its credit.
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=500)
    user, _card = paying_player(db)
    first, second = give_credits(clock, db, client, firebase, user, [500, 500])
    book(client, firebase, game, user, None, guests=1)
    remove_own_guest_for_a_refund(client, firebase, game, user)
    booking = booking_for(db, game, user)
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 500),
        ("redeem", "redeemed", 500),
        ("restore", "restored", 500),
    ]
    assert sorted([credit_left(db, first), credit_left(db, second)]) == [0, 500]
    spot = roster_spot(db, game, user)

    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert (
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
        preview["blocking_reasons"],
        previewed_return(preview),
    ) == (True, ["restore_credit_and_remove_party"], [], (0, 500, 0))
    before = game_records(db)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    assert (credit_left(db, first), credit_left(db, second)) == (500, 500)
    assert credit_uses(db, booking) == [
        ("redeem", "redeemed", 500),
        ("redeem", "redeemed", 500),
        ("restore", "restored", 500),
        ("restore", "restored", 500),
    ]
    after = game_records(db)
    for kept in ("Refund", "GameCredit"):
        assert len(after[kept]) == len(before[kept])
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0


@pytest.mark.page("F30", 29)
def test_a_credit_failure_after_a_guest_credit_came_back_flags_only_the_spent_credit(
    clock, db, client, firebase, stripe, monkeypatch
):
    from backend.services import official_game_player_removal_service
    from backend.services.game_credit_service import GameCreditLedgerError

    # Two $5 game credits paid for the spot and the guest. Removing the guest
    # with a refund put one $5 use back onto its credit.
    staff = admin(db)
    start_at_database_time(clock, db)
    game = official_game(clock, db, price_per_player_cents=500)
    user, _card = paying_player(db)
    credits = give_credits(clock, db, client, firebase, user, [500, 500])
    book(client, firebase, game, user, None, guests=1)
    remove_own_guest_for_a_refund(client, firebase, game, user)
    (spent,) = [credit for credit in credits if credit_left(db, credit) == 0]
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    assert preview["allowed_outcomes"] == ["restore_credit_and_remove_party"]

    def fail_restore(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    monkeypatch.setattr(
        official_game_player_removal_service,
        "restore_redeemed_game_credit_usage_record",
        fail_restore,
    )

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Game credit could not be restored. No player was removed; "
        "a Money Issue was created."
    )
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "confirmed"
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_game_credit_id)
    ).all() == [("credit_restore_failed", spent.id)]


STARTED = "Players can only be removed before the game starts."
NOT_ACTIVE = "Players can only be removed from published active official games."


def preview_refused_for(response, reason):
    """The preview explains why no one can be removed and offers no outcome."""
    assert response.status_code == 200, response.text
    preview = response.json()
    assert (
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
        preview["blocking_reasons"],
    ) == (False, [], [reason])


@pytest.mark.page("F30", 64)
def test_a_player_can_be_removed_until_the_game_starts(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    clock.move_to(game.starts_at - timedelta(microseconds=1))

    shown = removal_preview(client, firebase, staff, game, spot)
    assert shown.status_code == 200, shown.text
    preview = shown.json()
    assert (
        preview["automatic_outcome_available"],
        preview["allowed_outcomes"],
        preview["cash_refundable_cents"],
    ) == (True, ["refund_cash_and_remove_party"], 1000)
    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(GameParticipant, spot.id).participant_status == "removed"
    assert refunds(db) == [(1000, "approved", "player_removal")]


@pytest.mark.page("F30", 64)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_the_preview_offers_no_removal_once_the_game_started(
    clock, db, client, firebase, stripe, ticks_after_start
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))
    before = game_records(db)

    response = removal_preview(client, firebase, staff, game, spot)

    preview_refused_for(response, STARTED)
    assert game_records(db) == before


@pytest.mark.page("F30", 64)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_a_removal_previewed_before_the_start_is_refused_once_the_game_started(
    clock, db, client, firebase, stripe, ticks_after_start
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    assert preview["allowed_outcomes"] == ["refund_cash_and_remove_party"]
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))
    before = game_records(db)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This removal outcome cannot be executed automatically."
    )
    assert game_records(db) == before


@pytest.mark.page("F30", 64)
@pytest.mark.parametrize("status", HISTORICAL_STATUSES)
def test_the_preview_offers_no_removal_from_a_game_no_longer_active(
    clock, db, client, firebase, stripe, status
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    # Completed, expired, removed: State set by hand: no app workflow reaches it yet
    make_historical(clock, db, client, firebase, staff, game, status)
    before = game_records(db)

    response = removal_preview(client, firebase, staff, game, spot)

    preview_refused_for(response, NOT_ACTIVE)
    assert game_records(db) == before


@pytest.mark.page("F30", 64)
@pytest.mark.parametrize("status", HISTORICAL_STATUSES)
def test_a_removal_is_refused_once_the_game_is_no_longer_active(
    clock, db, client, firebase, stripe, status
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    spot = roster_spot(db, game, user)
    preview = removal_preview(client, firebase, staff, game, spot).json()
    # Completed, expired, removed: State set by hand: no app workflow reaches it yet
    make_historical(clock, db, client, firebase, staff, game, status)
    before = game_records(db)

    response = remove(client, firebase, staff, game, spot, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This removal outcome cannot be executed automatically."
    )
    assert game_records(db) == before
