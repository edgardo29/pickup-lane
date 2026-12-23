"""F30 previewing and cancelling an official game (Section 3.9)."""

import time
from datetime import timedelta

import pytest
from sqlalchemy import func, select

from backend.models import (
    Booking,
    Game,
    GameChat,
    GameCredit,
    GameCreditUsage,
    MoneyIssue,
    Notification,
    Payment,
    Refund,
    WaitlistEntry,
)
from backend.services.game_cancellation_service import (
    build_official_cancellation_booking_result,
)
from backend.tests.pages.official_game_manage.conftest import (
    admin,
    assign_host,
    book,
    booked_player,
    booking_for,
    cancel,
    cancellation_preview,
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
    staff_added_player,
    staff_credit_for_payment,
    start_at_database_time,
    stripe_answers_the_refunds,
    three_a_side_game,
)

RELEASE_FAILED = (
    "Game credit could not be released. The game was not cancelled and a Money "
    "Issue was created."
)
RESTORE_FAILED = (
    "Game credit could not be restored. The game was not cancelled and a Money "
    "Issue was created."
)


def paid_game(clock, db, **values):
    start_at_database_time(clock, db)
    return official_game(clock, db, **values)


def full_three_a_side_game(clock, db, client, firebase, stripe):
    """A full 3v3 game: three players each with a guest, and one waiting player."""
    start_at_database_time(clock, db)
    game = three_a_side_game(clock, db)
    for _ in range(3):
        booked_player(client, firebase, db, game, guests=1)
    return game, join_waitlist(client, firebase, db, stripe, game)


def card_credit_and_hold_bookings(clock, db, client, firebase, stripe):
    """A card-paid booking, a credit-paid booking, and a checkout hold.

    The hold's player put $5 of game credit toward the $10 place; Stripe still
    wants their card confirmed.
    """
    game = paid_game(clock, db)
    _card_user, card_booking = booked_player(client, firebase, db, game)
    credit_user, _card = paying_player(db)
    give_credit(clock, db, client, firebase, credit_user, 1000)
    book(client, firebase, game, credit_user, None)
    hold_user, hold_card = paying_player(db)
    give_credit(clock, db, client, firebase, hold_user, 500)
    stripe.confirm_status = "requires_action"
    book(client, firebase, game, hold_user, hold_card)
    return (
        game,
        card_booking,
        booking_for(db, game, credit_user),
        booking_for(db, game, hold_user),
    )


def returned_by_the_cancellation(db, booking):
    """What the cancellation sent back to one booking: (refunded, restored, released)."""
    db.expire_all()
    uses = db.scalars(
        select(GameCreditUsage).where(
            GameCreditUsage.booking_id == booking.id,
            GameCreditUsage.reason_code == "game_cancelled",
        )
    ).all()
    return (
        sum(
            db.scalars(
                select(Refund.amount_cents).where(
                    Refund.booking_id == booking.id,
                    Refund.refund_reason == "game_cancelled",
                )
            )
        ),
        sum(use.amount_cents for use in uses if use.usage_type == "restore"),
        sum(use.amount_cents for use in uses if use.usage_status == "released"),
    )


def all_notices(db):
    """Every notice, as (ID, user, type, game)."""
    return {
        (notice.id, notice.user_id, notice.notification_type, notice.related_game_id)
        for notice in db.scalars(select(Notification))
    }


def cancellation_credits(db, user):
    """New game credit the cancellation issued to the player, as amounts."""
    db.expire_all()
    return list(
        db.scalars(
            select(GameCredit.amount_cents).where(
                GameCredit.user_id == user.id,
                GameCredit.credit_reason == "official_game_cancelled",
            )
        )
    )


@pytest.mark.page("F30", 40)
def test_the_cancellation_preview_counts_what_is_affected_and_changes_nothing(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game, _waiting = full_three_a_side_game(clock, db, client, firebase, stripe)
    before = game_records(db)

    response = cancellation_preview(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (
        preview["booking_count"],
        preview["participant_count"],
        preview["waitlist_entry_count"],
    ) == (4, 7, 1)
    assert game_records(db) == before


@pytest.mark.page("F30", 40)
def test_the_cancellation_preview_shows_money_and_each_bookings_result(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game, card_booking, credit_booking, hold_booking = card_credit_and_hold_bookings(
        clock, db, client, firebase, stripe
    )

    response = cancellation_preview(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    preview = response.json()
    assert (
        preview["cash_refundable_cents"],
        preview["credit_restorable_cents"],
        preview["credit_releasable_cents"],
    ) == (1000, 1000, 500)
    assert sorted(
        (
            impact["booking_id"],
            impact["result_category"],
            impact["cash_refundable_cents"],
            impact["credit_restorable_cents"],
            impact["credit_releasable_cents"],
        )
        for impact in preview["booking_impacts"]
    ) == sorted(
        [
            (str(card_booking.id), "stripe_refund", 1000, 0, 0),
            (str(credit_booking.id), "credit_restore", 0, 1000, 0),
            (str(hold_booking.id), "pending_hold_release", 0, 0, 500),
        ]
    )


@pytest.mark.page("F30", 40)
@pytest.mark.parametrize("reason_length", [499, 500])
def test_confirming_the_cancellation_cancels_bookings_roster_and_waitlist(
    clock, db, client, firebase, stripe, reason_length
):
    staff = admin(db)
    game, waiting = full_three_a_side_game(clock, db, client, firebase, stripe)

    clock.move_to(game.starts_at - timedelta(microseconds=1))
    reason = "x" * reason_length
    preview = cancellation_preview(client, firebase, staff, game)
    assert preview.status_code == 200, preview.text

    response = cancel(
        client, firebase, staff, game, preview=preview.json(), reason=reason
    )

    assert response.status_code == 200, response.text
    after = game_records(db)
    assert [(row.game_status, row.cancel_reason) for row in after["Game"]] == [
        ("cancelled", reason)
    ]
    assert [row.booking_status for row in after["Booking"]] == ["cancelled"] * 4
    assert [row.participant_status for row in after["GameParticipant"]] == [
        "cancelled"
    ] * 7
    assert [row.waitlist_status for row in after["WaitlistEntry"]] == ["cancelled"]
    assert db.scalars(
        select(WaitlistEntry.waitlist_status).where(WaitlistEntry.user_id == waiting.id)
    ).all() == ["cancelled"]


@pytest.mark.page("F30", 40)
def test_the_refunds_and_credits_match_the_preview(clock, db, client, firebase, stripe):
    staff = admin(db)
    game, *bookings = card_credit_and_hold_bookings(clock, db, client, firebase, stripe)
    preview = cancellation_preview(client, firebase, staff, game).json()

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    card_booking, credit_booking, hold_booking = bookings
    expected = {
        str(card_booking.id): (1000, 0, 0),
        str(credit_booking.id): (0, 1000, 0),
        str(hold_booking.id): (0, 0, 500),
    }
    assert {
        impact["booking_id"]: (
            impact["cash_refundable_cents"],
            impact["credit_restorable_cents"],
            impact["credit_releasable_cents"],
        )
        for impact in preview["booking_impacts"]
    } == expected
    assert {
        str(booking.id): returned_by_the_cancellation(db, booking)
        for booking in bookings
    } == expected


@pytest.mark.page("F30", 40)
def test_a_refund_waiting_for_stripe_shows_as_in_progress_and_needs_no_review(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    booked_player(client, firebase, db, game)

    response = cancel(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    assert db.execute(select(Refund.amount_cents, Refund.refund_status)).all() == [
        (1000, "approved")
    ]
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["result_category"],
        result["cash_refund_in_progress_cents"],
        result["cash_refunded_cents"],
        result["follow_up_required"],
        result["follow_up_reason"],
    ) == ("stripe_refund_in_progress", 1000, 0, False, None)
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0


@pytest.mark.page("F30", 40)
def test_the_cancellation_archives_the_game_chat(clock, db, client, firebase, stripe):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _booking = booked_player(client, firebase, db, game)
    chat = client.post(
        f"/game-chats/for-game/{game.id}", headers=firebase.sign_in(user), json={}
    ).json()

    assert cancel(client, firebase, staff, game).status_code == 200

    db.expire_all()
    assert db.scalars(
        select(GameChat.chat_status).where(GameChat.id == chat["id"])
    ).one() == ("closed")


@pytest.mark.page("F30", 40)
def test_the_cancellation_notifies_the_affected_players(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    start_at_database_time(clock, db)
    game = three_a_side_game(clock, db)
    owner, _booking = booked_player(client, firebase, db, game, guests=1)
    added = [staff_added_player(client, firebase, db, staff, game) for _ in range(4)]
    waiting = join_waitlist(client, firebase, db, stripe, game)
    before = all_notices(db)

    assert cancel(client, firebase, staff, game).status_code == 200

    assert sorted(
        (user_id, kind, game_id)
        for _id, user_id, kind, game_id in all_notices(db) - before
    ) == sorted(
        (user.id, "game_cancelled", game.id) for user in (owner, *added, waiting)
    )


@pytest.mark.page("F30", 42)
def test_a_cancellation_with_an_old_preview_changes_nothing(
    clock, db, client, firebase, stripe
):
    """Section 3.9: refunds or restores money according to the preview."""
    staff = admin(db)
    start_at_database_time(clock, db)
    game = three_a_side_game(clock, db)
    booked_player(client, firebase, db, game)
    credit_player, _card = paying_player(db)
    give_credit(clock, db, client, firebase, credit_player, 1000)
    book(client, firebase, game, credit_player, None)
    for _ in range(3):
        staff_added_player(client, firebase, db, staff, game)
    preview = cancellation_preview(client, firebase, staff, game).json()
    booked_player(client, firebase, db, game)
    join_waitlist(client, firebase, db, stripe, game)
    before = game_records(db)

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Cancellation impact changed. Refresh the preview before cancelling."
    )
    assert game_records(db) == before
    assert db.get(Game, game.id).game_status == "active"


@pytest.mark.page("F30", 44)
def test_a_cancellation_without_recent_identity_confirmation_keeps_the_game_active(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    booked_player(client, firebase, db, game)
    preview = cancellation_preview(client, firebase, staff, game).json()
    before = game_records(db)

    response = client.post(
        f"/admin/official-games/{game.id}/cancel",
        headers=firebase.sign_in(staff, auth_time=int(time.time()) - 24 * 60 * 60),
        json={"preview_token": preview["preview_token"], "reason": "Field closed"},
    )

    assert response.status_code == 403
    assert response.json()["detail"] == {
        "code": "AUTH.RECENT_AUTH_REQUIRED",
        "message": "Confirm your identity to continue.",
    }
    assert game_records(db) == before
    assert before["Game"][0].game_status == "active"


@pytest.mark.page("F30", 43)
@pytest.mark.parametrize("reason", [None, "x" * 501])
def test_a_cancellation_needs_a_reason_of_up_to_500_characters(
    clock, db, client, firebase, stripe, reason
):
    staff = admin(db)
    game = paid_game(clock, db)
    booked_player(client, firebase, db, game)
    preview = cancellation_preview(client, firebase, staff, game).json()
    body = {"preview_token": preview["preview_token"]}
    if reason is not None:
        body["reason"] = reason
    before = game_records(db)

    response = client.post(
        f"/admin/official-games/{game.id}/cancel",
        headers=firebase.sign_in(staff),
        json=body,
    )

    assert response.status_code == 422
    assert game_records(db) == before
    assert before["Game"][0].game_status == "active"


@pytest.mark.page("F30", 43)
def test_a_cancellation_needs_a_reason_with_text(clock, db, client, firebase, stripe):
    """Section 3.9: a reason is required."""
    staff = admin(db)
    game = paid_game(clock, db)
    booked_player(client, firebase, db, game)
    before = game_records(db)

    response = cancel(client, firebase, staff, game, reason="   ")

    assert response.status_code == 400
    assert response.json()["detail"] == "reason is required."
    assert game_records(db) == before
    assert before["Game"][0].game_status == "active"


def remove_guest(client, firebase, game, user, choice):
    response = client.post(
        f"/games/{game.id}/guests/remove",
        headers=firebase.sign_in(user),
        json={"remove_count": 1, "relief_choice": choice},
    )
    assert response.status_code == 200, response.text


@pytest.mark.page("F30", 41)
def test_a_booking_that_already_had_credit_back_is_never_paid_twice(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 400)
    # $20 for the player and a guest: $4 of game credit and $16 by card.
    book(client, firebase, game, user, card, guests=1)
    booking = booking_for(db, game, user)
    # The player removed their guest and took the guest's $10 as game credit.
    remove_guest(client, firebase, game, user, "game_credit")
    preview = cancellation_preview(client, firebase, staff, game).json()

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    (impact,) = preview["booking_impacts"]
    assert (
        impact["cash_refundable_cents"],
        impact["credit_restorable_cents"],
    ) == (600, 400)
    refunded, restored, _released = returned_by_the_cancellation(db, booking)
    issued = db.scalar(
        select(func.count()).where(
            Refund.booking_id == booking.id, Refund.refund_reason == "game_cancelled"
        )
    )
    assert (refunded, restored, issued) == (600, 400, 1)
    assert cancellation_credits(db, user) == []


@pytest.mark.page("F30", 41)
def test_a_guests_refund_still_in_progress_needs_no_follow_up_when_the_game_is_cancelled(
    clock, db, client, firebase, stripe
):
    """Section 3.9: a refund Stripe has not confirmed yet needs no review."""
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game, guests=1)
    # The guest's $10 is still on its way back to the card.
    remove_guest(client, firebase, game, user, "original_payment_method")

    shown = cancellation_preview(client, firebase, staff, game)

    assert shown.status_code == 200, shown.text
    (impact,) = shown.json()["booking_impacts"]
    assert (
        impact["result_category"],
        impact["cash_refundable_cents"],
        impact["follow_up_required"],
    ) == ("stripe_refund", 1000, False)

    response = cancel(client, firebase, staff, game, preview=shown.json())

    assert response.status_code == 200, response.text
    assert returned_by_the_cancellation(db, booking) == (1000, 0, 0)
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["result_category"],
        result["cash_refund_in_progress_cents"],
        result["follow_up_required"],
    ) == ("stripe_refund_in_progress", 1000, False)
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])


@pytest.mark.page("F30", 41)
def test_the_result_counts_only_credit_this_cancellation_restored(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    give_credits(clock, db, client, firebase, user, [1000, 1000])
    book(client, firebase, game, user, None, guests=1)
    # Removing the guest for a refund put one $10 credit use back.
    remove_guest(client, firebase, game, user, "original_payment_method")

    shown = cancellation_preview(client, firebase, staff, game)

    assert shown.status_code == 200, shown.text
    preview = shown.json()
    (impact,) = preview["booking_impacts"]
    assert (
        impact["result_category"],
        impact["credit_restorable_cents"],
        impact["cash_refundable_cents"],
        preview["credit_restorable_cents"],
    ) == ("credit_restore", 1000, 0, 1000)

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    (result,) = response.json()["booking_results"]
    assert (
        result["result_category"],
        result["credit_restored_cents"],
        response.json()["credit_restored_cents"],
    ) == ("credit_restored", 1000, 1000)


@pytest.mark.page("F30", 41)
def test_a_cancellation_after_staff_credited_the_payment_refunds_only_the_rest(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = booked_player(client, firebase, db, game)
    staff_credit = staff_credit_for_payment(client, firebase, db, staff, booking, 400)

    shown = cancellation_preview(client, firebase, staff, game)

    assert shown.status_code == 200, shown.text
    preview = shown.json()
    (impact,) = preview["booking_impacts"]
    assert (
        impact["cash_refundable_cents"],
        impact["credit_restorable_cents"],
        impact["follow_up_required"],
    ) == (600, 0, False)

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    assert returned_by_the_cancellation(db, booking) == (600, 0, 0)
    assert (
        db.scalar(
            select(func.count()).where(
                Refund.booking_id == booking.id,
                Refund.refund_reason == "game_cancelled",
            )
        )
        == 1
    )
    assert cancellation_credits(db, user) == []
    db.refresh(staff_credit)
    assert (staff_credit.amount_cents, staff_credit.available_cents) == (400, 400)


@pytest.mark.page("F30", 41)
def test_value_no_credit_use_fits_comes_back_as_new_game_credit(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    # $20 for the player and a guest, paid with one $20 game credit.
    give_credit(clock, db, client, firebase, user, 2000)
    book(client, firebase, game, user, None, guests=1)
    booking = booking_for(db, game, user)
    # The player removed their guest and took the guest's $10 as game credit.
    remove_guest(client, firebase, game, user, "game_credit")
    preview = cancellation_preview(client, firebase, staff, game).json()

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    (impact,) = preview["booking_impacts"]
    assert (impact["cash_refundable_cents"], impact["credit_restorable_cents"]) == (
        0,
        1000,
    )
    # The $20 credit use is larger than the $10 left, so it is not restored.
    assert returned_by_the_cancellation(db, booking) == (0, 0, 0)
    assert cancellation_credits(db, user) == [1000]
    assert db.scalar(select(func.count(Refund.id))) == 0
    (result,) = response.json()["booking_results"]
    assert result["credit_restored_cents"] == 1000


@pytest.mark.page("F30", 46)
@pytest.mark.page("F50", 15)
def test_each_refund_that_fails_after_a_cancellation_gets_a_money_issue(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff = admin(db)
    game = paid_game(clock, db)
    bookings = [booked_player(client, firebase, db, game)[1] for _ in range(2)]

    assert cancel(client, firebase, staff, game).status_code == 200
    stripe_answers_the_refunds(db, monkeypatch, "failed")

    db.expire_all()
    refunds = db.scalars(select(Refund)).all()
    assert sorted(refund.booking_id for refund in refunds) == sorted(
        booking.id for booking in bookings
    )
    assert {refund.refund_status for refund in refunds} == {"failed"}
    assert sorted(
        db.execute(select(MoneyIssue.issue_type, MoneyIssue.target_refund_id)).all()
    ) == sorted(("refund_failed", refund.id) for refund in refunds)
    for booking in bookings:
        assert db.get(Booking, booking.id).payment_status != "refunded"
        assert (
            db.scalars(select(Payment).where(Payment.booking_id == booking.id))
            .one()
            .payment_status
            != "refunded"
        )
        result = build_official_cancellation_booking_result(db, booking.id)
        assert result.result_category == "follow_up_required"
        assert result.follow_up_reason == "stripe_refund_failed"
        assert result.cash_refunded_cents == 0
    assert db.get(Game, game.id).game_status == "cancelled"


@pytest.mark.page("F30", 46)
@pytest.mark.page("F50", 14)
def test_cancelling_a_booking_whose_payment_has_no_stripe_charge_creates_a_money_issue(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    _user, booking = booked_player(client, firebase, db, game)
    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()
    # State set by hand: no app workflow reaches it yet
    payment.provider_charge_id = None
    db.commit()

    response = cancel(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).game_status == "cancelled"
    (refund,) = db.scalars(select(Refund)).all()
    assert (refund.amount_cents, refund.refund_status) == (1000, "failed")
    issues = db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_refund_id, MoneyIssue.id)
    ).all()
    assert [issue[:2] for issue in issues] == [
        ("refund_missing_provider_reference", refund.id)
    ]
    assert db.get(Booking, booking.id).payment_status == "paid"
    assert db.get(Payment, payment.id).payment_status == "succeeded"
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["result_category"],
        result["follow_up_reason"],
        result["cash_refunded_cents"],
        result["cash_refund_in_progress_cents"],
    ) == ("follow_up_required", "missing_stripe_charge_id", 0, 0)
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (
        True,
        [str(issues[0].id)],
    )


def fail_credit_ledger(monkeypatch, *names):
    from backend.services import game_cancellation_service
    from backend.services.game_credit_service import GameCreditLedgerError

    def fail(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    for name in names:
        monkeypatch.setattr(game_cancellation_service, name, fail)


def fail_credit_restores(monkeypatch):
    fail_credit_ledger(
        monkeypatch,
        "restore_redeemed_game_credits",
        "restore_redeemed_game_credit_usage_record",
    )


@pytest.mark.page("F30", 47)
def test_when_credit_cannot_be_restored_the_cancellation_stops(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff = admin(db)
    game = paid_game(clock, db)
    booked_player(client, firebase, db, game)
    user, _card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 1000)
    book(client, firebase, game, user, None)
    preview = cancellation_preview(client, firebase, staff, game).json()
    before = game_records(db)
    fail_credit_restores(monkeypatch)

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == RESTORE_FAILED
    assert game_records(db) == before
    assert db.get(Game, game.id).game_status == "active"


@pytest.mark.page("F30", 47)
@pytest.mark.page("F50", 15)
def test_each_unrestored_credit_gets_a_credit_money_issue(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    # The $10 place was paid with two $5 game credits.
    credits = give_credits(clock, db, client, firebase, user, [500, 500])
    book(client, firebase, game, user, None)
    preview = cancellation_preview(client, firebase, staff, game).json()
    fail_credit_restores(monkeypatch)

    assert cancel(client, firebase, staff, game, preview=preview).status_code == 409

    assert sorted(
        db.execute(
            select(MoneyIssue.issue_type, MoneyIssue.target_game_credit_id)
        ).all()
    ) == sorted(("credit_restore_failed", credit.id) for credit in credits)


@pytest.mark.page("F30", 47)
@pytest.mark.page("F50", 14)
def test_when_held_credit_cannot_be_released_the_cancellation_stops(
    clock, db, client, firebase, stripe, monkeypatch
):
    """Section 3.9: a credit release that fails stops the cancellation."""
    staff = admin(db)
    game, _card_booking, _credit_booking, hold_booking = card_credit_and_hold_bookings(
        clock, db, client, firebase, stripe
    )
    preview = cancellation_preview(client, firebase, staff, game).json()
    before = game_records(db)
    fail_credit_ledger(monkeypatch, "release_reserved_game_credits")

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == RELEASE_FAILED
    assert game_records(db) == before
    assert db.get(Game, game.id).game_status == "active"
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_booking_id)
    ).all() == [("credit_release_failed", hold_booking.id)]


@pytest.mark.page("F30", 45)
@pytest.mark.parametrize("micros_after_start", [0, 1], ids=["at-start", "after-start"])
def test_a_started_game_cannot_be_cancelled(
    clock, db, client, firebase, stripe, micros_after_start
):
    staff = admin(db)
    game, _waiting = full_three_a_side_game(clock, db, client, firebase, stripe)
    preview = cancellation_preview(client, firebase, staff, game).json()
    clock.move_to(game.starts_at + timedelta(microseconds=micros_after_start))
    before = game_records(db)

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == "Games cannot be cancelled after start time."
    assert game_records(db) == before


@pytest.mark.page("F30", 55)
def test_admin_cancelling_own_hosted_game_gets_one_game_cancelled_notice(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)
    assert assign_host(client, firebase, staff, game, staff).status_code == 200
    booking = booking_for(db, game, staff)
    before = all_notices(db)
    preview = cancellation_preview(client, firebase, staff, game)
    assert preview.status_code == 200, preview.text

    response = cancel(client, firebase, staff, game, preview=preview.json())

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).game_status == "cancelled"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert [
        (user_id, kind, game_id)
        for _id, user_id, kind, game_id in all_notices(db) - before
    ] == [(staff.id, "game_cancelled", game.id)]


def credited_host(clock, db, client, firebase, *, tender, guests):
    """A player who paid for their spot and guests, then whom staff made host.

    Making them host returns their own spot's $10 as game credit.
    """
    staff = admin(db)
    game = paid_game(clock, db)
    host, card = paying_player(db)
    if tender == "credit":
        give_credit(clock, db, client, firebase, host, 1000 * (1 + guests))
        card = None
    book(client, firebase, game, host, card, guests=guests)
    assignment = assign_host(client, firebase, staff, game, host)
    assert assignment.status_code == 200, assignment.text
    return staff, game, booking_for(db, game, host)


def previewed_return(shown):
    """The one booking's preview: (card refund, credit returned, follow-up)."""
    (impact,) = shown["booking_impacts"]
    return (
        impact["cash_refundable_cents"],
        impact["credit_restorable_cents"],
        impact["follow_up_required"],
    )


def assert_game_and_booking_cancelled(db, game, booking):
    db.expire_all()
    assert db.get(Game, game.id).game_status == "cancelled"
    assert db.get(Booking, booking.id).booking_status == "cancelled"


@pytest.mark.page("F30", 58)
@pytest.mark.parametrize("tender", ["card", "credit"])
def test_cancelling_with_a_credited_host_without_guests_returns_nothing(
    clock, db, client, firebase, stripe, tender
):
    staff, game, booking = credited_host(
        clock, db, client, firebase, tender=tender, guests=0
    )
    before = game_records(db)

    shown = cancellation_preview(client, firebase, staff, game)
    assert shown.status_code == 200, shown.text
    assert previewed_return(shown.json()) == (0, 0, False)

    response = cancel(client, firebase, staff, game, preview=shown.json())

    assert response.status_code == 200, response.text
    assert_game_and_booking_cancelled(db, game, booking)
    after = game_records(db)
    for kept in ("Payment", "Refund", "GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    body = response.json()
    (result,) = body["booking_results"]
    assert (result["result_category"], result["follow_up_required"]) == (
        "cancelled",
        False,
    )
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 58)
def test_cancelling_with_a_credited_host_refunds_only_the_card_paid_guest(
    clock, db, client, firebase, stripe
):
    staff, game, booking = credited_host(
        clock, db, client, firebase, tender="card", guests=1
    )
    before = game_records(db)

    shown = cancellation_preview(client, firebase, staff, game)
    assert shown.status_code == 200, shown.text
    assert previewed_return(shown.json()) == (1000, 0, False)

    response = cancel(client, firebase, staff, game, preview=shown.json())

    assert response.status_code == 200, response.text
    assert returned_by_the_cancellation(db, booking) == (1000, 0, 0)
    assert_game_and_booking_cancelled(db, game, booking)
    after = game_records(db)
    for kept in ("GameCredit", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 58)
def test_cancelling_with_a_credited_host_issues_credit_only_for_the_credit_paid_guest(
    clock, db, client, firebase, stripe
):
    staff, game, booking = credited_host(
        clock, db, client, firebase, tender="credit", guests=1
    )
    before = game_records(db)

    shown = cancellation_preview(client, firebase, staff, game)
    assert shown.status_code == 200, shown.text
    assert previewed_return(shown.json()) == (0, 1000, False)

    response = cancel(client, firebase, staff, game, preview=shown.json())

    assert response.status_code == 200, response.text
    after = game_records(db)
    assert [
        (credit.user_id, credit.credit_reason, credit.amount_cents)
        for credit in after["GameCredit"]
        if credit not in before["GameCredit"]
    ] == [(booking.buyer_user_id, "official_game_cancelled", 1000)]
    for kept in ("Refund", "GameCreditUsage"):
        assert after[kept] == before[kept]
    assert_game_and_booking_cancelled(db, game, booking)
    assert host_credits(db, booking) == [(1000, 1000)]


@pytest.mark.page("F30", 45)
def test_a_cancelled_game_cannot_be_cancelled_again(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    assert cancel(client, firebase, staff, game).status_code == 200
    db.expire_all()
    before = game_records(db)

    response = cancel(
        client, firebase, staff, game, preview={"preview_token": "0" * 64}
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "This game is already cancelled."
    assert game_records(db) == before


@pytest.mark.page("F30", 45)
@pytest.mark.parametrize("game_status", ["completed", "expired", "removed"])
def test_a_finished_or_removed_game_cannot_be_cancelled(
    clock, db, client, firebase, game_status
):
    staff = admin(db)
    game = official_game(clock, db)
    # State set by hand: no app workflow reaches it yet
    make_historical(clock, db, client, firebase, staff, game, game_status)
    before = game_records(db)

    response = cancel(
        client, firebase, staff, game, preview={"preview_token": "0" * 64}
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Only active games can be cancelled."
    assert game_records(db) == before


def admin_credit(db, user):
    """The game credit staff gave the player before they booked."""
    db.expire_all()
    return db.scalars(
        select(GameCredit).where(
            GameCredit.user_id == user.id, GameCredit.credit_reason == "admin_credit"
        )
    ).one()


@pytest.mark.page("F30", 40)
def test_cancelling_a_free_booking_made_through_checkout_needs_no_money_review(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db, price_per_player_cents=0)
    user, _card = paying_player(db)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)
    preview = cancellation_preview(client, firebase, staff, game).json()
    (impact,) = preview["booking_impacts"]
    assert (impact["result_category"], impact["follow_up_required"]) == (
        "cancel_only",
        False,
    )

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).game_status == "cancelled"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["result_category"],
        result["follow_up_required"],
        result["follow_up_reason"],
    ) == ("cancelled", False, None)
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])
    assert db.scalar(select(func.count(Refund.id))) == 0
    assert db.scalar(select(func.count(GameCredit.id))) == 0
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0


@pytest.mark.page("F30", 59)
def test_cancelling_releases_the_credit_held_for_a_guest_still_in_checkout(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, booking = guest_in_checkout(clock, client, firebase, db, stripe, game)
    guest = guest_spot(db, booking)
    preview = cancellation_preview(client, firebase, staff, game).json()
    (impact,) = preview["booking_impacts"]
    assert (impact["cash_refundable_cents"], impact["credit_releasable_cents"]) == (
        1000,
        500,
    )

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    assert returned_by_the_cancellation(db, booking) == (1000, 0, 500)
    assert admin_credit(db, user).available_cents == 500
    db.refresh(guest)
    assert guest.participant_status == "cancelled"
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["cash_refund_in_progress_cents"],
        result["credit_released_cents"],
        result["follow_up_required"],
    ) == (1000, 500, False)
    assert body["credit_released_cents"] == 500


@pytest.mark.page("F30", 40)
def test_players_whose_payment_is_not_finished_also_get_the_cancellation_notice(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    paid, _booking = booked_player(client, firebase, db, game)
    processing, processing_card = paying_player(db)
    stripe.confirm_status = "processing"
    book(client, firebase, game, processing, processing_card)
    confirming, confirming_card = paying_player(db)
    stripe.confirm_status = "requires_action"
    book(client, firebase, game, confirming, confirming_card)
    before = all_notices(db)

    assert cancel(client, firebase, staff, game).status_code == 200

    assert sorted(
        (user_id, kind, game_id)
        for _id, user_id, kind, game_id in all_notices(db) - before
    ) == sorted(
        (user.id, "game_cancelled", game.id) for user in (paid, processing, confirming)
    )


@pytest.mark.page("F30", 60)
def test_a_payment_still_processing_shows_as_processing_and_needs_no_review(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 500)
    stripe.confirm_status = "processing"
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    preview = cancellation_preview(client, firebase, staff, game).json()
    (impact,) = preview["booking_impacts"]
    assert (
        impact["result_category"],
        impact["cash_refundable_cents"],
        impact["credit_releasable_cents"],
        impact["follow_up_required"],
        impact["follow_up_reason"],
    ) == ("payment_processing", 0, 500, False, None)
    assert preview["refund_follow_up_required"] is False

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).game_status == "cancelled"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert db.scalars(
        select(Payment.payment_status).where(Payment.booking_id == booking.id)
    ).all() == ["processing"]
    assert admin_credit(db, user).available_cents == 500
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["result_category"],
        result["credit_released_cents"],
        result["follow_up_required"],
        result["follow_up_reason"],
    ) == ("payment_processing", 500, False, None)
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])


@pytest.mark.page("F30", 62)
def test_a_cancellation_retried_after_a_credit_failure_needs_no_money_issue_review(
    clock, db, client, firebase, stripe, monkeypatch
):
    from backend.services import game_cancellation_service
    from backend.services.game_credit_service import GameCreditLedgerError

    staff = admin(db)
    game = paid_game(clock, db)
    user, _card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 1000)
    book(client, firebase, game, user, None)
    booking = booking_for(db, game, user)

    def fail(*args, **kwargs):
        raise GameCreditLedgerError("Credit ledger unavailable.")

    with monkeypatch.context() as ledger:
        for name in (
            "restore_redeemed_game_credits",
            "restore_redeemed_game_credit_usage_record",
        ):
            ledger.setattr(game_cancellation_service, name, fail)
        assert cancel(client, firebase, staff, game).status_code == 409

    response = cancel(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    db.expire_all()
    assert db.get(Game, game.id).game_status == "cancelled"
    assert returned_by_the_cancellation(db, booking) == (0, 1000, 0)
    assert db.execute(select(MoneyIssue.issue_type, MoneyIssue.status)).all() == [
        ("credit_restore_failed", "resolved")
    ]
    body = response.json()
    (result,) = body["booking_results"]
    assert result["follow_up_required"] is False
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])


@pytest.mark.page("F30", 40)
def test_a_card_and_credit_booking_shows_its_refund_in_progress_and_credit_restored(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 400)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)

    response = cancel(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    assert returned_by_the_cancellation(db, booking) == (600, 400, 0)
    assert db.execute(select(Refund.amount_cents, Refund.refund_status)).all() == [
        (600, "approved")
    ]
    body = response.json()
    (result,) = body["booking_results"]
    assert (
        result["result_category"],
        result["cash_refund_in_progress_cents"],
        result["cash_refunded_cents"],
        result["credit_restored_cents"],
        result["follow_up_required"],
    ) == ("stripe_refund_in_progress_and_credit_restored", 600, 0, 400, False)
    assert (body["refund_follow_up_required"], body["money_issue_ids"]) == (False, [])


@pytest.mark.page("F30", 60)
def test_a_payment_that_succeeds_after_the_cancellation_is_refunded_automatically(
    clock, db, client, firebase, stripe
):
    staff = admin(db)
    game = paid_game(clock, db)
    user, card = paying_player(db)
    stripe.confirm_status = "processing"
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    response = cancel(client, firebase, staff, game)
    assert response.status_code == 200, response.text
    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()

    stripe.report(db, payment, "succeeded")

    db.expire_all()
    assert db.get(Payment, payment.id).payment_status == "succeeded"
    assert db.get(Booking, booking.id).booking_status == "cancelled"
    assert [
        (refund.payment_id, refund.amount_cents, refund.refund_reason)
        for refund in db.scalars(select(Refund))
    ] == [(payment.id, 1000, "unfulfilled_booking")]
    assert db.scalar(select(func.count(MoneyIssue.id))) == 0


@pytest.mark.page("F30", 47)
def test_a_credit_failure_after_a_guest_credit_came_back_flags_only_the_spent_credit(
    clock, db, client, firebase, stripe, monkeypatch
):
    staff = admin(db)
    game = paid_game(clock, db, price_per_player_cents=500)
    user, _card = paying_player(db)
    # Two $5 game credits paid for the spot and the guest. Removing the guest
    # with a refund put one $5 use back onto its credit.
    credits = give_credits(clock, db, client, firebase, user, [500, 500])
    book(client, firebase, game, user, None, guests=1)
    remove_guest(client, firebase, game, user, "original_payment_method")
    db.expire_all()
    (spent,) = [
        credit
        for credit in credits
        if db.get(GameCredit, credit.id).available_cents == 0
    ]
    preview = cancellation_preview(client, firebase, staff, game).json()
    fail_credit_restores(monkeypatch)

    response = cancel(client, firebase, staff, game, preview=preview)

    assert response.status_code == 409
    assert response.json()["detail"] == RESTORE_FAILED
    db.expire_all()
    assert db.get(Game, game.id).game_status == "active"
    assert db.execute(
        select(MoneyIssue.issue_type, MoneyIssue.target_game_credit_id)
    ).all() == [("credit_restore_failed", spent.id)]
