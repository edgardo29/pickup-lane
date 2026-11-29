"""F12 self-deletion runs the real account cleanup and database transitions."""

import uuid
from datetime import timedelta

import pytest
from sqlalchemy import select

from backend.models import (
    GameCredit,
    GameParticipant,
    Notification,
    Payment,
    Refund,
    SubPostRequest,
    SupportFlag,
    UserPaymentMethod,
    UserSettings,
    UserStats,
)
from backend.tests.factories import (
    make_booking,
    make_game,
    make_game_credit,
    make_participant,
    make_saved_card,
    make_sub_post,
    make_sub_post_request,
)
from backend.tests.pages.profile.conftest import delete, player, save, snapshot, waiting


def delete_with_caller(client, firebase, db, user, caller):
    if caller == "self":
        return delete(client, firebase, user)
    admin = player(db, role="admin")
    headers = firebase.sign_in(admin)
    preview = client.post(f"/admin/users/{user.id}/delete-preview", headers=headers)
    assert preview.status_code == 200, preview.text
    return client.post(
        f"/admin/users/{user.id}/delete",
        headers=headers,
        json={
            "preview_token": preview.json()["preview_token"],
            "reason": "F12 cleanup caller regression",
            "idempotency_key": "f12-card-cleanup",
        },
    )


def game_with_booking(db, clock, user, *, guests=False, price=0):
    game = make_game(
        db, starts_at=clock.now + timedelta(days=3), price_per_player_cents=price
    )
    booking = make_booking(
        db,
        game=game,
        buyer=user,
        participant_count=2 if guests else 1,
        payment_status="paid" if price else "not_required",
    )
    own = make_participant(db, game=game, booking=booking, user=user)
    guest = (
        make_participant(
            db, game=game, booking=booking, user=user, participant_type="guest"
        )
        if guests
        else None
    )
    return game, booking, own, guest


@pytest.mark.page("F12", 14)
@pytest.mark.parametrize("confirmation", ["", "no", "delete someone else"])
def test_deletion_requires_typed_confirmation(
    db, client, firebase, deletion_services, confirmation
):
    user = player(db)
    headers = firebase.sign_in(user)
    before = snapshot(db)
    response = client.request(
        "DELETE", "/auth/account", headers=headers, json={"confirmation": confirmation}
    )
    assert response.status_code == 422
    assert snapshot(db) == before
    assert deletion_services.deleted == []


@pytest.mark.page("F12", 14)
def test_deletion_requires_recent_sign_in(
    db, client, firebase, deletion_services, clock
):
    user = player(db)
    headers = firebase.sign_in(
        user, auth_time=int((clock.now - timedelta(minutes=6)).timestamp())
    )
    before = snapshot(db)
    response = client.request(
        "DELETE", "/auth/account", headers=headers, json={"confirmation": "delete"}
    )
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "AUTH.RECENT_AUTH_REQUIRED"
    assert snapshot(db) == before
    assert deletion_services.deleted == []


@pytest.mark.page("F12", 7)
@pytest.mark.parametrize("status", ["active", "suspended"])
def test_deletion_removes_identity_and_personal_details(
    db, client, firebase, deletion_services, status
):
    user, other = (
        player(db, account_status=status, phone="+13125550123", home_city="Chicago"),
        player(db),
    )
    uid = user.auth_user_id
    save(
        db,
        UserSettings(
            user_id=user.id, selected_city="Chicago", email_notifications_enabled=True
        ),
    )
    save(db, UserStats(user_id=user.id, games_played_count=7))
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert deletion_services.deleted == [uid] and uid not in firebase.accounts
    assert (user.account_status, user.hosting_status) == ("deleted", "not_eligible")
    assert user.deleted_at is not None
    assert (
        user.auth_user_id,
        user.email,
        user.phone,
        user.date_of_birth,
        user.home_city,
    ) == (None,) * 5
    assert (user.first_name, user.last_name) == ("Deleted", "User")
    settings = db.get(UserSettings, user.id)
    assert not settings.email_notifications_enabled and settings.selected_city is None
    assert db.get(UserStats, user.id).games_played_count == 7
    assert other.email and other.account_status == "active"


@pytest.mark.page("F12", 7)
@pytest.mark.parametrize("card_status", ["active", "expired", "detached"])
@pytest.mark.parametrize("caller", ["self", "admin"])
def test_deletion_detaches_and_removes_own_cards(
    db, client, firebase, stripe, deletion_services, card_status, caller
):
    user = player(db, stripe_customer_id="cus_f12_owner")
    other = player(db, stripe_customer_id="cus_f12_other")
    card = make_saved_card(db, user=user, method_status=card_status, is_default=False)
    other_card = make_saved_card(db, user=other)
    payment_id = card.stripe_payment_method_id
    response = delete_with_caller(client, firebase, db, user, caller)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert (payment_id in stripe.detached) is (card_status != "detached")
    assert not list(
        db.scalars(
            select(UserPaymentMethod).where(UserPaymentMethod.user_id == user.id)
        )
    )
    assert db.get(UserPaymentMethod, other_card.id).method_status == "active"
    assert other_card.stripe_payment_method_id not in stripe.detached
    assert user.stripe_customer_id is None


@pytest.mark.page("F12", 8)
def test_deletion_releases_booked_player_and_guest_spots(
    clock, db, client, firebase, deletion_services
):
    user, other = player(db), player(db)
    game, booking, own, guest = game_with_booking(db, clock, user, guests=True)
    other_booking = make_booking(
        db, game=game, buyer=other, payment_status="not_required"
    )
    other_roster = make_participant(db, game=game, booking=other_booking, user=other)
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert booking.booking_status == "cancelled"
    assert own.participant_status == guest.participant_status == "cancelled"
    assert own.display_name_snapshot == "Deleted User"
    assert guest.guest_name == "Deleted Guest" and guest.guest_email is None
    assert (
        other_booking.booking_status == "confirmed"
        and other_roster.participant_status == "confirmed"
    )


@pytest.mark.page("F12", 8)
@pytest.mark.parametrize("caller", ["self", "admin"])
def test_deletion_cancels_own_waitlist_entries(
    clock, db, client, firebase, deletion_services, caller
):
    user, other = player(db), player(db)
    game = make_game(
        db, starts_at=clock.now + timedelta(days=3), price_per_player_cents=0
    )
    entry = waiting(db, game, user)
    other_game = make_game(
        db, starts_at=clock.now + timedelta(days=4), price_per_player_cents=0
    )
    other_entry = waiting(db, other_game, other)
    if caller == "self":
        response = delete(client, firebase, user)
    else:
        admin = player(db, role="admin")
        headers = firebase.sign_in(admin)
        preview = client.post(f"/admin/users/{user.id}/delete-preview", headers=headers)
        assert preview.status_code == 200, preview.text
        response = client.post(
            f"/admin/users/{user.id}/delete",
            headers=headers,
            json={
                "preview_token": preview.json()["preview_token"],
                "reason": "F12 cleanup caller regression",
                "idempotency_key": "f12-waitlist-deletion",
            },
        )
    assert response.status_code == 200, response.text
    db.expire_all()
    assert entry.waitlist_status == "cancelled" and entry.cancelled_at is not None
    assert other_entry.waitlist_status == "active"


@pytest.mark.page("F12", 8)
def test_deletion_promotes_the_waiting_player(
    clock, db, client, firebase, deletion_services
):
    user, next_player = player(db), player(db)
    game, booking, own, _ = game_with_booking(db, clock, user)
    # A free community game has a host roster place and no Stripe promotion charge.
    host = player(db)
    game.game_type = "community"
    game.payment_collection_type = "external_host"
    game.policy_mode = "custom_hosted"
    game.host_user_id = host.id
    game.total_spots = 2
    host_booking = make_booking(
        db, game=game, buyer=host, payment_status="not_required"
    )
    make_participant(db, game=game, booking=host_booking, user=host)
    db.commit()
    entry = waiting(db, game, next_player)
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert entry.waitlist_status == "accepted"
    roster = db.scalar(
        select(GameParticipant).where(
            GameParticipant.game_id == game.id,
            GameParticipant.user_id == next_player.id,
        )
    )
    assert roster is not None and roster.participant_status == "confirmed"
    assert (
        booking.booking_status == "cancelled" and own.participant_status == "cancelled"
    )

    notice = db.scalar(
        select(Notification).where(
            Notification.user_id == next_player.id,
            Notification.related_game_id == game.id,
            Notification.notification_type == "waitlist_promoted",
        )
    )
    assert notice is not None and not notice.is_read


@pytest.mark.page("F12", 8)
def test_deletion_cancels_hosted_community_game(
    clock, db, client, firebase, deletion_services
):
    host, guest_player = player(db), player(db)
    game = make_game(
        db,
        starts_at=clock.now + timedelta(days=2),
        game_type="community",
        host=host,
        price_per_player_cents=0,
    )
    # Publishing creates the host's own roster place too.
    host_booking = make_booking(
        db, game=game, buyer=host, payment_status="not_required"
    )
    host_row = make_participant(db, game=game, booking=host_booking, user=host)
    booking = make_booking(
        db,
        game=game,
        buyer=guest_player,
        payment_status="not_required",
        participant_count=2,
    )
    own = make_participant(db, game=game, booking=booking, user=guest_player)
    guest = make_participant(
        db, game=game, booking=booking, user=guest_player, participant_type="guest"
    )
    entry = waiting(db, game, player(db))
    response = delete(client, firebase, host)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert game.game_status == "cancelled"
    assert (
        host_row.participant_status
        == own.participant_status
        == guest.participant_status
        == "cancelled"
    )
    assert booking.booking_status == host_booking.booking_status == "cancelled"
    assert entry.waitlist_status == "cancelled"
    assert guest_player.account_status == "active"


@pytest.mark.page("F12", 8)
def test_deletion_cancels_owned_posts_and_their_requests(
    clock, db, client, firebase, deletion_services
):
    owner, requester = player(db), player(db)
    post = make_sub_post(db, owner=owner, starts_at=clock.now + timedelta(days=2))
    request = make_sub_post_request(db, post=post, requester=requester)
    other_post = make_sub_post(
        db, owner=requester, starts_at=clock.now + timedelta(days=3)
    )
    response = delete(client, firebase, owner)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert post.post_status == "cancelled" and post.canceled_at is not None
    assert request.request_status == "canceled_by_owner"
    assert other_post.post_status == "active"


@pytest.mark.page("F12", 8)
@pytest.mark.parametrize("status", ["pending", "confirmed", "sub_waitlist"])
def test_deletion_cancels_requests_on_other_posts(
    clock, db, client, firebase, deletion_services, status
):
    user, owner = player(db), player(db)
    post = make_sub_post(db, owner=owner, starts_at=clock.now + timedelta(days=2))
    request = make_sub_post_request(
        db, post=post, requester=user, request_status=status
    )
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert request.request_status == "canceled_by_player"
    assert request.canceled_at is not None
    assert post.post_status == "active" and owner.account_status == "active"


@pytest.mark.page("F12", 8)
def test_deletion_promotes_a_waiting_sub(
    clock, db, client, firebase, deletion_services
):
    user, owner, next_player = player(db), player(db), player(db)
    post = make_sub_post(
        db, owner=owner, starts_at=clock.now + timedelta(days=2), subs_needed=1
    )
    make_sub_post_request(db, post=post, requester=user)
    next_request = make_sub_post_request(
        db, post=post, requester=next_player, request_status="sub_waitlist"
    )
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert next_request.request_status == "pending"
    assert (
        len(
            list(
                db.scalars(
                    select(SubPostRequest).where(
                        SubPostRequest.sub_post_id == post.id,
                        SubPostRequest.request_status == "pending",
                    )
                )
            )
        )
        == 1
    )


@pytest.mark.page("F12", 8)
def test_deletion_creates_no_refund_or_credit(
    clock, db, client, firebase, deletion_services
):
    user = player(db)
    game, booking, _, _ = game_with_booking(db, clock, user, price=1200)
    payment = save(
        db,
        Payment(
            id=uuid.uuid4(),
            payer_user_id=user.id,
            booking_id=booking.id,
            game_id=game.id,
            payment_type="booking",
            provider="stripe",
            provider_payment_intent_id="pi_f12_paid",
            provider_charge_id="ch_f12_paid",
            provider_status="succeeded",
            amount_cents=1200,
            currency="USD",
            payment_status="succeeded",
            paid_at=clock.now,
            idempotency_key="f12-paid-booking",
        ),
    )
    credit = make_game_credit(db, user=user, amount_cents=500)
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert booking.booking_status == "cancelled" and booking.payment_status == "paid"
    assert payment.payment_status == "succeeded" and payment.amount_cents == 1200
    assert list(db.scalars(select(Refund))) == []
    credits = list(db.scalars(select(GameCredit)))
    assert len(credits) == 1 and credits[0].id == credit.id
    assert (credit.amount_cents, credit.available_cents) == (500, 500)


@pytest.mark.page("F12", 15)
def test_last_active_admin_cannot_delete_their_account(
    db, client, firebase, deletion_services
):
    user = player(db, role="admin")
    player(db, role="admin", account_status="suspended")
    headers = firebase.sign_in(user)
    before = snapshot(db)
    response = client.request(
        "DELETE", "/auth/account", headers=headers, json={"confirmation": "delete"}
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "The last active admin cannot be deleted."
    assert snapshot(db) == before and deletion_services.deleted == []


@pytest.mark.page("F12", 15)
def test_admin_can_delete_when_another_active_admin_remains(
    db, client, firebase, deletion_services
):
    user, other = player(db, role="admin"), player(db, role="admin")
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert user.account_status == "deleted" and other.account_status == "active"
    assert other.auth_user_id is not None


@pytest.mark.page("F12", 16)
def test_official_host_deletion_keeps_the_game_scheduled(
    clock, db, client, firebase, deletion_services
):
    user = player(db)
    game = make_game(db, starts_at=clock.now + timedelta(days=3), host=user)
    response = delete(client, firebase, user)
    assert response.status_code == 200, response.text
    db.expire_all()
    assert user.account_status == "deleted"
    assert (
        game.host_user_id is None
        and game.game_status == "active"
        and game.cancelled_at is None
    )


@pytest.mark.page("F12", 11, 14)
def test_failed_firebase_deletion_restores_the_account(
    db, client, firebase, deletion_services
):
    user = player(db)
    headers = firebase.sign_in(user)
    before = snapshot(db)
    deletion_services.fail_identity = True
    response = client.request(
        "DELETE", "/auth/account", headers=headers, json={"confirmation": "delete"}
    )
    assert response.status_code == 503
    assert user.auth_user_id in firebase.accounts
    assert snapshot(db) == before and deletion_services.deleted == []


@pytest.mark.page("F12", 11)
@pytest.mark.parametrize("card_status", ["active", "expired"])
def test_failed_card_cleanup_records_a_partial_deletion(
    db, client, firebase, stripe, deletion_services, card_status
):
    user = player(db, stripe_customer_id="cus_f12_partial")
    card = make_saved_card(db, user=user, method_status=card_status, is_default=False)
    uid = user.auth_user_id
    stripe.failing.add("detach_payment_method")
    response = delete(client, firebase, user)
    assert response.status_code == 503
    db.expire_all()
    assert uid not in firebase.accounts and deletion_services.deleted == [uid]
    assert user.account_status == "pending_deletion" and user.deleted_at is None
    flag = db.scalar(select(SupportFlag).where(SupportFlag.target_user_id == user.id))
    assert (
        flag is not None
        and flag.flag_type == "account_delete_partial_failure"
        and flag.flag_status == "open"
    )
    assert db.get(UserPaymentMethod, card.id).method_status == card_status
