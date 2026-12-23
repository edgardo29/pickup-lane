"""F30 what staff see for one official game: the game, its roster, bookings, waitlist, money, and chat."""

from collections import Counter
from datetime import datetime, timedelta

import pytest
from sqlalchemy import select

from backend.models import (
    GameCredit,
    GameCreditUsage,
    GameParticipant,
    Payment,
    Refund,
    User,
    WaitlistEntry,
)
from backend.tests.factories import make_game
from backend.tests.pages.official_game_manage.conftest import (
    HISTORICAL_STATUSES,
    admin,
    book,
    booked_player,
    booking_for,
    fill_spots,
    give_credit,
    join_waitlist,
    leave,
    make_historical,
    official_game,
    paying_player,
    remove,
    roster_spot,
    start_at_database_time,
    three_a_side_game,
)


def get(client, firebase, staff, path, **params):
    return client.get(path, headers=firebase.sign_in(staff), params=params)


def two_pages(client, firebase, staff, path):
    """The first two pages of a paged list, read 100 at a time as the page reads it."""
    first = get(client, firebase, staff, path, limit=100, offset=0)
    second = get(client, firebase, staff, path, limit=100, offset=100)
    assert (first.status_code, second.status_code) == (200, 200)
    return first.json(), second.json()


def leave_for_credit(client, firebase, db, game, user):
    """The player leaves on time for game credit, which this returns."""
    left = leave(client, firebase, game, user, "game_credit")
    assert left.status_code == 200, left.text
    return db.scalars(
        select(GameCredit).where(
            GameCredit.user_id == user.id,
            GameCredit.credit_reason == "player_cancelled_on_time",
        )
    ).one()


def page_facts(page, rows_key):
    """A page's offset, limit, row count, and whether more rows follow."""
    return page["offset"], page["limit"], len(page[rows_key]), page["has_more"]


@pytest.mark.page("F30", 1)
def test_opening_a_game_returns_its_summary_and_overview_details(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(
        clock,
        db,
        title="Union Park 7v7",
        environment_type="indoor",
        format_label="7v7",
        game_player_group="coed",
        skill_level="advanced",
        price_per_player_cents=1500,
        total_spots=16,
        neighborhood_snapshot="West Loop",
    )

    response = get(client, firebase, staff, f"/admin/official-games/{game.id}")

    assert response.status_code == 200, response.text
    body = response.json()["game"]
    assert {
        key: body[key]
        for key in (
            "title",
            "environment_type",
            "format_label",
            "game_player_group",
            "skill_level",
            "price_per_player_cents",
            "total_spots",
            "venue_name_snapshot",
            "game_status",
            "address_snapshot",
            "neighborhood_snapshot",
        )
    } == {
        "title": "Union Park 7v7",
        "environment_type": "indoor",
        "format_label": "7v7",
        "game_player_group": "coed",
        "skill_level": "advanced",
        "price_per_player_cents": 1500,
        "total_spots": 16,
        "venue_name_snapshot": game.venue_name_snapshot,
        "game_status": "active",
        "address_snapshot": game.address_snapshot,
        "neighborhood_snapshot": "West Loop",
    }
    assert (
        datetime.fromisoformat(body["starts_at"]),
        datetime.fromisoformat(body["ends_at"]),
    ) == (game.starts_at, game.ends_at)


@pytest.mark.page("F30", 4)
def test_the_roster_returns_every_row_beyond_one_page(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db, format_label="11v11", total_spots=99)
    # Parties of three, and one of two, leave 23 rows removed and 23 cancelled.
    for guests in [2] * 7 + [1]:
        removed, _booking = booked_player(client, firebase, db, game, guests=guests)
        spot = roster_spot(db, game, removed)
        assert remove(client, firebase, staff, game, spot).status_code == 200
        user, _booking = booked_player(client, firebase, db, game, guests=guests)
        left = leave(client, firebase, game, user, "original_payment_method")
        assert left.status_code == 200, left.text
    for _ in range(20):
        booked_player(client, firebase, db, game, guests=2)
    saved = db.scalars(
        select(GameParticipant).where(GameParticipant.game_id == game.id)
    ).all()
    assert Counter(row.participant_status for row in saved) == {
        "confirmed": 60,
        "removed": 23,
        "cancelled": 23,
    }

    first, second = two_pages(
        client, firebase, staff, f"/admin/official-games/{game.id}/participants"
    )

    assert (page_facts(first, "participants"), page_facts(second, "participants")) == (
        (0, 100, 100, True),
        (100, 100, 6, False),
    )
    rows = first["participants"] + second["participants"]

    assert sorted(row["id"] for row in rows) == sorted(str(row.id) for row in saved)


@pytest.mark.page("F30", 35)
def test_the_bookings_return_every_booking_beyond_one_page(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    # The game starts in less than 24 hours, so a player who leaves is late and
    # their cancelled booking stays paid.
    game = official_game(
        clock,
        db,
        starts_in=timedelta(hours=20),
        format_label="11v11",
        total_spots=99,
    )
    bookings = []
    for index in range(105):
        user, booking = booked_player(client, firebase, db, game, guests=index % 3)
        if index < 75:
            left = leave(client, firebase, game, user)
            assert left.status_code == 200, left.text
        bookings.append(booking)
    db.expire_all()
    assert Counter(booking.booking_status for booking in bookings) == {
        "cancelled": 75,
        "confirmed": 30,
    }
    # A booking keeps the party size it was paid for, also once it is cancelled.
    party_sizes = {booking.id: 1 + index % 3 for index, booking in enumerate(bookings)}

    first, second = two_pages(
        client, firebase, staff, f"/admin/official-games/{game.id}/bookings"
    )

    assert (page_facts(first, "bookings"), page_facts(second, "bookings")) == (
        (0, 100, 100, True),
        (100, 100, 5, False),
    )
    rows = first["bookings"] + second["bookings"]

    assert sorted(
        (
            row["id"],
            row["booking_status"],
            row["payment_status"],
            row["participant_count"],
            row["subtotal_cents"],
            row["total_cents"],
            row["price_per_player_snapshot_cents"],
            datetime.fromisoformat(row["booked_at"]),
            datetime.fromisoformat(row["created_at"]),
        )
        for row in rows
    ) == sorted(
        (
            str(booking.id),
            booking.booking_status,
            "paid",
            party_sizes[booking.id],
            1000 * party_sizes[booking.id],
            1000 * party_sizes[booking.id],
            1000,
            booking.booked_at,
            booking.created_at,
        )
        for booking in bookings
    )


@pytest.mark.page("F30", 35)
def test_the_waitlist_returns_every_entry_beyond_one_page(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 6)
    # The game is full, so each player who joins goes on the waitlist, every
    # other one with a guest.
    for position in range(1, 106):
        join_waitlist(client, firebase, db, stripe, game, guests=position % 2)
    entries = db.scalars(
        select(WaitlistEntry).where(WaitlistEntry.game_id == game.id)
    ).all()
    assert sorted((entry.position, entry.party_size) for entry in entries) == [
        (position, 1 + position % 2) for position in range(1, 106)
    ]

    first, second = two_pages(
        client, firebase, staff, f"/admin/official-games/{game.id}/waitlist"
    )

    assert (
        page_facts(first, "waitlist_entries"),
        page_facts(second, "waitlist_entries"),
    ) == ((0, 100, 100, True), (100, 100, 5, False))
    rows = first["waitlist_entries"] + second["waitlist_entries"]

    assert sorted(
        (
            row["id"],
            row["user_id"],
            row["position"],
            row["party_size"],
            row["waitlist_status"],
            datetime.fromisoformat(row["auto_charge_consent_at"]),
            row["authorized_payment_method_brand"],
            row["authorized_payment_method_last4"],
            row["authorized_amount_cents"],
            datetime.fromisoformat(row["joined_at"]),
        )
        for row in rows
    ) == sorted(
        (
            str(entry.id),
            str(entry.user_id),
            entry.position,
            entry.party_size,
            "active",
            entry.auto_charge_consent_at,
            "visa",
            "4242",
            1000 * entry.party_size,
            entry.joined_at,
        )
        for entry in entries
    )


@pytest.mark.page("F30", 35)
def test_the_money_ledger_returns_payments_refunds_credits_and_credit_usage(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    # The player pays $6 by card and $4 with game credit, and Stripe confirms
    # the card payment; staff then remove them, refunding the card part.
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 400)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()
    stripe.report(db, payment, "succeeded")
    assert (
        remove(client, firebase, staff, game, roster_spot(db, game, user)).status_code
        == 200
    )
    # Another player left on time and got their booking back as game credit.
    issued = leave_for_credit(
        client, firebase, db, game, booked_player(client, firebase, db, game)[0]
    )

    response = get(client, firebase, staff, f"/admin/official-games/{game.id}/money")

    assert response.status_code == 200, response.text
    money = response.json()
    refund = db.scalars(select(Refund).where(Refund.booking_id == booking.id)).one()
    usages = db.scalars(
        select(GameCreditUsage).where(GameCreditUsage.booking_id == booking.id)
    ).all()
    assert usages
    assert (str(payment.id), 600, "succeeded") in [
        (row["id"], row["amount_cents"], row["payment_status"])
        for row in money["payments"]
    ]
    assert [(row["id"], row["amount_cents"]) for row in money["refunds"]] == [
        (str(refund.id), 600)
    ]
    assert (str(issued.id), 1000) in [
        (row["id"], row["amount_cents"]) for row in money["credits"]
    ]
    assert sorted(
        (row["id"], row["amount_cents"]) for row in money["credit_usages"]
    ) == sorted((str(usage.id), 400) for usage in usages)


@pytest.mark.page("F30", 35)
def test_money_ledger_pages_each_record_kind_without_loss(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    bookings = []
    for _ in range(3):
        user, card = paying_player(db)
        give_credit(clock, db, client, firebase, user, 400)
        book(client, firebase, game, user, card)
        bookings.append(booking_for(db, game, user))
        payment = db.scalars(
            select(Payment).where(Payment.booking_id == bookings[-1].id)
        ).one()
        stripe.report(db, payment, "succeeded")
    # Staff remove two of the players, and the third leaves for game credit.
    *removed, leaving = [db.get(User, booking.buyer_user_id) for booking in bookings]
    for user in removed:
        spot = roster_spot(db, game, user)
        assert remove(client, firebase, staff, game, spot).status_code == 200
    assert leave_for_credit(client, firebase, db, game, leaving).amount_cents == 1000
    booking_ids = [booking.id for booking in bookings]
    usages = db.scalars(
        select(GameCreditUsage).where(GameCreditUsage.booking_id.in_(booking_ids))
    ).all()
    # The money page also lists the credits the players spent on this game.
    credits = db.scalars(
        select(GameCredit.id).where(
            GameCredit.user_id.in_([booking.buyer_user_id for booking in bookings])
        )
    ).all()
    refunds = db.scalars(
        select(Refund.id).where(Refund.booking_id.in_(booking_ids))
    ).all()
    payments = db.scalars(
        select(Payment.id).where(Payment.booking_id.in_(booking_ids))
    ).all()
    assert (len(payments), len(refunds), len(credits), len(usages)) == (3, 2, 4, 5)
    expected = {
        "payments": {str(row) for row in payments},
        "refunds": {str(row) for row in refunds},
        "credits": {str(row) for row in credits},
        "credit_usages": {str(usage.id) for usage in usages},
    }

    seen = {kind: [] for kind in expected}
    offset = 0
    while True:
        response = get(
            client,
            firebase,
            staff,
            f"/admin/official-games/{game.id}/money",
            limit=1,
            offset=offset,
        )
        assert response.status_code == 200, response.text
        page = response.json()
        for kind, ids in seen.items():
            assert len(page[kind]) <= 1
            ids.extend(row["id"] for row in page[kind])
        if page["next_offset"] is None:
            break
        assert page["next_offset"] == offset + 1
        offset = page["next_offset"]
        assert offset < 20

    for kind, ids in seen.items():
        assert len(ids) == len(set(ids))
        assert expected[kind] == set(ids)


@pytest.mark.page("F30", 2)
def test_a_community_game_id_is_not_found(clock, db, client, firebase):
    staff = admin(db)
    community = make_game(
        db, game_type="community", starts_at=clock.now + timedelta(days=2)
    )

    response = get(client, firebase, staff, f"/admin/official-games/{community.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Official game not found."
    assert "game" not in response.json()


@pytest.mark.page("F30", 2)
def test_a_missing_game_id_is_not_found(clock, db, client, firebase):
    staff = admin(db)

    response = get(
        client,
        firebase,
        staff,
        "/admin/official-games/00000000-0000-4000-8000-000000000000",
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Official game not found."


@pytest.mark.page("F30", 3)
@pytest.mark.page("F31", 18)
def test_after_a_price_edit_existing_bookings_keep_their_original_paid_amounts(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    _user, booking = booked_player(client, firebase, db, game)

    edited = client.patch(
        f"/admin/official-games/{game.id}",
        headers=firebase.sign_in(staff),
        json={"price_per_player_cents": 1500},
    )
    assert edited.status_code == 200, edited.text
    game_response = get(client, firebase, staff, f"/admin/official-games/{game.id}")
    bookings = get(client, firebase, staff, f"/admin/official-games/{game.id}/bookings")

    assert game_response.status_code == 200, game_response.text
    assert bookings.status_code == 200, bookings.text
    assert game_response.json()["game"]["price_per_player_cents"] == 1500
    assert [
        (row["id"], row["price_per_player_snapshot_cents"], row["total_cents"])
        for row in bookings.json()["bookings"]
    ] == [(str(booking.id), 1000, 1000)]


@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
@pytest.mark.page("F30", 50)
def test_finished_and_removed_games_still_open(
    clock, db, client, firebase, game_status
):
    """Section 3.11: finished and removed games stay viewable for history."""
    staff = admin(db)
    game = official_game(clock, db)
    make_historical(clock, db, client, firebase, staff, game, game_status)

    response = get(client, firebase, staff, f"/admin/official-games/{game.id}")

    assert response.status_code == 200, response.text
    assert response.json()["game"]["game_status"] == game_status


@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
@pytest.mark.page("F30", 50)
def test_historical_roster_returns_saved_places_and_dates(
    clock, db, client, firebase, stripe, game_status
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    earlier, _booking = booked_player(client, firebase, db, game)
    previous = roster_spot(db, game, earlier)
    assert remove(client, firebase, staff, game, previous).status_code == 200
    user, _booking = booked_player(client, firebase, db, game)
    current = roster_spot(db, game, user)
    make_historical(clock, db, client, firebase, staff, game, game_status)
    db.expire_all()
    assert (current.participant_status, previous.participant_status) == (
        "cancelled" if game_status == "cancelled" else "confirmed",
        "removed",
    )

    response = get(
        client, firebase, staff, f"/admin/official-games/{game.id}/participants"
    )

    assert response.status_code == 200, response.text
    assert {
        (row["id"], row["participant_status"], row["joined_at"], row["cancelled_at"])
        for row in response.json()["participants"]
    } == {
        (
            str(place.id),
            place.participant_status,
            place.joined_at.isoformat(),
            place.cancelled_at.isoformat() if place.cancelled_at else None,
        )
        for place in (current, previous)
    }


@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
@pytest.mark.page("F30", 50)
def test_historical_bookings_return_saved_payment_party_and_timeline(
    clock, db, client, firebase, stripe, game_status
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    _user, booking = booked_player(client, firebase, db, game, guests=1)
    make_historical(clock, db, client, firebase, staff, game, game_status)
    db.expire_all()
    assert booking.booking_status == (
        "cancelled" if game_status == "cancelled" else "confirmed"
    )

    response = get(client, firebase, staff, f"/admin/official-games/{game.id}/bookings")

    assert response.status_code == 200, response.text
    assert [
        (
            row["id"],
            row["booking_status"],
            row["payment_status"],
            row["participant_count"],
            row["total_cents"],
            row["booked_at"],
            row["created_at"],
            datetime.fromisoformat(row["cancelled_at"])
            if row["cancelled_at"]
            else None,
        )
        for row in response.json()["bookings"]
    ] == [
        (
            str(booking.id),
            booking.booking_status,
            booking.payment_status,
            2,
            booking.total_cents,
            booking.booked_at.isoformat(),
            booking.created_at.isoformat(),
            booking.cancelled_at,
        )
    ]


@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
@pytest.mark.page("F30", 50)
def test_historical_waitlist_returns_saved_party_authorization_and_timeline(
    clock, db, client, firebase, stripe, game_status
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 6)
    waiting = [
        join_waitlist(client, firebase, db, stripe, game, guests=1) for _ in range(3)
    ]
    entries = db.scalars(
        select(WaitlistEntry)
        .where(WaitlistEntry.game_id == game.id)
        .order_by(WaitlistEntry.position)
    ).all()
    assert [entry.user_id for entry in entries] == [user.id for user in waiting]
    make_historical(clock, db, client, firebase, staff, game, game_status)
    if game_status != "cancelled":
        for waiting_entry in entries:
            # State set by hand: no app workflow reaches it yet
            waiting_entry.waitlist_status = "expired"
            waiting_entry.expired_at = clock.now
        db.commit()
    db.expire_all()
    entry = entries[2]
    assert entry.waitlist_status == (
        "cancelled" if game_status == "cancelled" else "expired"
    )

    response = get(client, firebase, staff, f"/admin/official-games/{game.id}/waitlist")

    assert response.status_code == 200, response.text
    assert [
        (
            row["id"],
            row["user_id"],
            row["position"],
            row["party_size"],
            row["waitlist_status"],
            row["authorized_payment_method_brand"],
            row["authorized_payment_method_last4"],
            row["authorized_amount_cents"],
            row["auto_charge_consent_at"],
            row["joined_at"],
        )
        for row in response.json()["waitlist_entries"]
        if row["id"] == str(entry.id)
    ] == [
        (
            str(entry.id),
            str(entry.user_id),
            3,
            2,
            entry.waitlist_status,
            "visa",
            "4242",
            2000,
            entry.auto_charge_consent_at.isoformat(),
            entry.joined_at.isoformat(),
        )
    ]


@pytest.mark.parametrize("game_status", HISTORICAL_STATUSES)
@pytest.mark.page("F30", 50)
def test_historical_money_returns_saved_payments_refunds_credits_and_usage(
    clock, db, client, firebase, stripe, game_status
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, card = paying_player(db)
    give_credit(clock, db, client, firebase, user, 400)
    book(client, firebase, game, user, card)
    booking = booking_for(db, game, user)
    payment = db.scalars(select(Payment).where(Payment.booking_id == booking.id)).one()
    stripe.report(db, payment, "succeeded")
    assert (
        remove(client, firebase, staff, game, roster_spot(db, game, user)).status_code
        == 200
    )
    refund = db.scalars(select(Refund).where(Refund.booking_id == booking.id)).one()
    usages = db.scalars(
        select(GameCreditUsage).where(GameCreditUsage.booking_id == booking.id)
    ).all()
    assert usages
    other, other_booking = booked_player(client, firebase, db, game)
    other_payment = db.scalars(
        select(Payment).where(Payment.booking_id == other_booking.id)
    ).one()
    credit = leave_for_credit(client, firebase, db, game, other)
    assert credit.amount_cents == 1000
    make_historical(clock, db, client, firebase, staff, game, game_status)

    response = get(client, firebase, staff, f"/admin/official-games/{game.id}/money")

    assert response.status_code == 200, response.text
    ledger = response.json()
    for kind, record in (
        ("payments", payment),
        ("payments", other_payment),
        ("refunds", refund),
        ("credits", credit),
    ):
        assert str(record.id) in {row["id"] for row in ledger[kind]}
    assert {str(usage.id) for usage in usages} <= {
        row["id"] for row in ledger["credit_usages"]
    }
