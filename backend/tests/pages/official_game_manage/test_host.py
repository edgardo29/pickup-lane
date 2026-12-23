"""F30 assigning the host of an official game (Section 3.4)."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import func, select

from backend.models import (
    AdminAction,
    Booking,
    Game,
    GameCredit,
    GameParticipant,
    Notification,
    Payment,
    Refund,
    WaitlistEntry,
)
from backend.tests.pages.official_game_manage.conftest import (
    HISTORICAL_STATUSES,
    add_player,
    admin,
    assign_host,
    book,
    booking_for,
    cancel,
    fill_spots,
    game_records,
    join_waitlist,
    leave,
    make_historical,
    make_inactive,
    official_game,
    paying_player,
    player,
    remove_host,
    roster_spot,
    staff_added_player,
    start_at_database_time,
    three_a_side_game,
)

CHICAGO = ZoneInfo("America/Chicago")
OVERLAP = "This person already hosts an official game at an overlapping time."
CURRENT_HOST = "This person is already the host of this game."


def closed_game(clock, db, client, firebase, staff, kind, *, hosted=False):
    """A game whose host cannot change, and a free-spot player on its roster.

    With ``hosted`` the player is its host.
    """
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    if hosted:
        assert assign_host(client, firebase, staff, game, user).status_code == 200
    make_historical(clock, db, client, firebase, staff, game, kind)
    return game, user


def host_of(db, game):
    db.expire_all()
    return db.get(Game, game.id).host_user_id


def notices(db, user):
    """The user's notices, by ID, as (ID, type, game)."""
    return {
        (notice.id, notice.notification_type, notice.related_game_id)
        for notice in db.scalars(
            select(Notification).where(Notification.user_id == user.id)
        )
    }


def new_notices(db, user, before):
    """The (type, game) of notices the user got since ``before``."""
    return sorted((kind, game_id) for _id, kind, game_id in notices(db, user) - before)


def host_actions(db, game):
    return db.scalars(
        select(AdminAction).where(
            AdminAction.target_game_id == game.id,
            AdminAction.action_type.in_(
                ("assign_official_host", "remove_official_host")
            ),
        )
    ).all()


def host_eligibility(client, firebase, staff, game, user):
    response = client.get(
        f"/admin/official-games/{game.id}/user-search",
        headers=firebase.sign_in(staff),
        params={"q": user.email},
    )
    assert response.status_code == 200, response.text
    (result,) = [
        row for row in response.json()["results"] if row["user_id"] == str(user.id)
    ]
    return result["host_eligibility"]


def evening(game, hour, minute=0):
    """A time on the game's day, in Chicago."""
    day = game.starts_at.astimezone(CHICAGO).date()
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=CHICAGO)


def timed_game(clock, db, starts_at, ends_at):
    """An official game at these times, as staff created it."""
    game = official_game(clock, db)
    game.starts_at = starts_at
    game.ends_at = ends_at
    game.starts_on_local = starts_at.astimezone(CHICAGO).date()
    db.commit()
    return game


def assert_rejected(client, firebase, db, staff, game, user, detail, host=None):
    """Assigning the user is rejected and nothing changes."""
    before = (game_records(db), host_actions(db, game))

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 409
    assert response.json()["detail"] == detail
    assert host_of(db, game) == (host.id if host else None)
    assert (game_records(db), host_actions(db, game)) == before


@pytest.mark.page("F30", 7)
def test_assigning_a_roster_player_with_a_free_spot_makes_them_host(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    assert roster_spot(db, game, user).price_cents == 0
    before = game_records(db)
    clock.move_to(game.starts_at - timedelta(microseconds=1))

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    after = game_records(db)
    assert (after["GameParticipant"], after["Booking"]) == (
        before["GameParticipant"],
        before["Booking"],
    )
    assert [
        (action.action_type, action.target_user_id, action.admin_user_id)
        for action in host_actions(db, game)
    ] == [("assign_official_host", user.id, staff.id)]


@pytest.mark.page("F30", 7)
def test_replacing_the_host_notifies_the_old_host(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    old_host = staff_added_player(client, firebase, db, staff, game)
    new_host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, old_host).status_code == 200
    before = notices(db, old_host)

    response = assign_host(client, firebase, staff, game, new_host)

    assert response.status_code == 200, response.text
    assert new_notices(db, old_host, before) == [("game_host_removed", game.id)]


@pytest.mark.page("F30", 7)
def test_assigning_the_host_notifies_the_new_host(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    before = notices(db, user)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert new_notices(db, user, before) == [("game_host_assigned", game.id)]


@pytest.mark.page("F30", 7)
def test_other_players_are_not_notified_of_a_host_change(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    old_host = staff_added_player(client, firebase, db, staff, game)
    new_host = staff_added_player(client, firebase, db, staff, game)
    others = [staff_added_player(client, firebase, db, staff, game) for _ in range(3)]
    assert assign_host(client, firebase, staff, game, old_host).status_code == 200
    before = [notices(db, other) for other in others]

    response = assign_host(client, firebase, staff, game, new_host)

    assert response.status_code == 200, response.text
    assert [notices(db, other) for other in others] == before


@pytest.mark.page("F30", 8)
def test_staff_assigning_themselves_as_host_are_not_notified(
    clock, db, client, firebase
):
    """Section 3.4: hosts are notified only of changes made by someone else."""
    staff = admin(db)
    game = official_game(clock, db)
    assert add_player(client, firebase, staff, game, staff).status_code == 201
    before = notices(db, staff)

    response = assign_host(client, firebase, staff, game, staff)

    assert response.status_code == 200, response.text
    assert notices(db, staff) == before


@pytest.mark.page("F30", 8)
def test_staff_removing_their_own_host_designation_are_not_notified(
    clock, db, client, firebase
):
    """Section 3.4: hosts are notified only of changes made by someone else."""
    staff = admin(db)
    game = official_game(clock, db)
    assert add_player(client, firebase, staff, game, staff).status_code == 201
    assert assign_host(client, firebase, staff, game, staff).status_code == 200
    before = notices(db, staff)

    response = remove_host(client, firebase, staff, game)

    assert response.status_code == 200, response.text
    assert notices(db, staff) == before


@pytest.mark.parametrize("account_status", ["suspended", "pending_deletion"])
@pytest.mark.page("F30", 9)
def test_a_roster_player_whose_account_is_not_active_cannot_become_host(
    clock, db, client, firebase, monkeypatch, account_status
):
    """Section 3.4: the host must be an active user."""
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    make_inactive(client, firebase, db, monkeypatch, staff, user, account_status)

    assert_rejected(
        client, firebase, db, staff, game, user, "User account is not active."
    )


@pytest.mark.page("F30", 9)
def test_the_current_host_cannot_be_assigned_again(clock, db, client, firebase):
    """Section 3.4: assigning the current host is blocked."""
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200

    assert_rejected(client, firebase, db, staff, game, host, CURRENT_HOST, host=host)


@pytest.mark.page("F30", 12)
def test_a_user_not_on_the_roster_is_added_free_and_made_host_in_one_change(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 5)
    payments = db.scalar(select(func.count(Payment.id)))
    user = player(db)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    spot = roster_spot(db, game, user)
    booking = db.get(Booking, spot.booking_id)
    assert host_of(db, game) == user.id
    assert (spot.participant_status, spot.participant_type, spot.price_cents) == (
        "confirmed",
        "admin_added",
        0,
    )
    assert (booking.booking_status, booking.payment_status, booking.total_cents) == (
        "confirmed",
        "not_required",
        0,
    )
    assert db.scalar(select(func.count(Payment.id))) == payments
    assert (
        db.scalar(
            select(func.count(GameParticipant.id)).where(
                GameParticipant.game_id == game.id,
                GameParticipant.participant_status == "confirmed",
            )
        )
        == 6
    )


@pytest.mark.page("F30", 54)
def test_self_host_assignment_from_outside_roster_sends_only_player_notice(
    clock, db, client, firebase
):
    staff = admin(db)
    game = official_game(clock, db)

    response = assign_host(client, firebase, staff, game, staff)

    assert response.status_code == 200, response.text
    spot = roster_spot(db, game, staff)
    booking = db.get(Booking, spot.booking_id)
    assert host_of(db, game) == staff.id
    assert (spot.participant_status, spot.participant_type, spot.price_cents) == (
        "confirmed",
        "admin_added",
        0,
    )
    assert (booking.booking_status, booking.payment_status, booking.total_cents) == (
        "confirmed",
        "not_required",
        0,
    )
    assert db.scalar(select(func.count(Payment.id))) == 0
    assert new_notices(db, staff, set()) == [("game_player_added_by_admin", game.id)]


@pytest.mark.page("F30", 12)
def test_a_user_not_on_the_roster_cannot_become_host_of_a_full_game(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 6)
    user = player(db)

    assert_rejected(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Cannot add player because the game is already full.",
    )


@pytest.mark.page("F30", 11)
def test_a_player_whose_own_spot_is_free_but_whose_guests_paid_can_become_host(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db)
    user, card = paying_player(db, stripe)
    assert add_player(client, firebase, staff, game, user).status_code == 201
    guest_checkout = client.post(
        f"/checkout/games/{game.id}/guest-payment-intent",
        headers=firebase.sign_in(user),
        json={"guest_count": 2, "payment_method_id": str(card.id)},
    )
    assert guest_checkout.status_code == 201, guest_checkout.text

    def money_state():
        db.expire_all()
        booking = booking_for(db, game, user)
        return (
            booking.booking_status,
            booking.participant_count,
            booking.total_cents,
            sorted(
                (payment.amount_cents, payment.payment_status)
                for payment in db.scalars(
                    select(Payment).where(Payment.payer_user_id == user.id)
                )
            ),
        )

    before = money_state()
    assert before[3] == [(2000, before[3][0][1])]

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    assert money_state() == before
    assert db.scalar(select(func.count(GameCredit.id))) == 0
    assert db.scalar(select(func.count(Refund.id))) == 0


@pytest.mark.page("F30", 11)
def test_a_confirmed_player_in_a_free_game_can_become_host(
    clock, db, client, firebase, stripe
):
    start_at_database_time(clock, db)
    staff = admin(db)
    game = official_game(clock, db, price_per_player_cents=0)
    user, _card = paying_player(db)
    book(client, firebase, game, user, None)

    response = assign_host(client, firebase, staff, game, user)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == user.id
    assert db.scalar(select(func.count(GameCredit.id))) == 0


@pytest.mark.page("F30", 15)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_a_host_cannot_be_assigned_once_the_game_started(
    clock, db, client, firebase, ticks_after_start
):
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))

    assert_rejected(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Host can only be assigned before the game starts.",
    )


@pytest.mark.page("F30", 15)
@pytest.mark.parametrize("kind", sorted(HISTORICAL_STATUSES))
def test_a_host_cannot_be_assigned_to_a_game_whose_host_cannot_change(
    clock, db, client, firebase, kind
):
    staff = admin(db)
    game, user = closed_game(clock, db, client, firebase, staff, kind)

    assert_rejected(
        client,
        firebase,
        db,
        staff,
        game,
        user,
        "Host can only be assigned for published active official games.",
    )


@pytest.mark.page("F30", 15)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_the_host_cannot_be_removed_once_the_game_started(
    clock, db, client, firebase, ticks_after_start
):
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))
    before = (game_records(db), host_actions(db, game))

    response = remove_host(client, firebase, staff, game)

    assert response.status_code == 409
    assert (
        response.json()["detail"] == "Host can only be removed before the game starts."
    )
    assert host_of(db, game) == host.id
    assert (game_records(db), host_actions(db, game)) == before


@pytest.mark.page("F30", 15)
@pytest.mark.parametrize("kind", sorted(HISTORICAL_STATUSES))
def test_the_host_cannot_be_removed_from_a_game_whose_host_cannot_change(
    clock, db, client, firebase, kind
):
    staff = admin(db)
    game, host = closed_game(clock, db, client, firebase, staff, kind, hosted=True)
    before = (game_records(db), host_actions(db, game))

    response = remove_host(client, firebase, staff, game)

    assert response.status_code == 409
    assert (
        response.json()["detail"]
        == "Host can only be removed for published active official games."
    )
    assert host_of(db, game) == host.id
    assert (game_records(db), host_actions(db, game)) == before


@pytest.mark.page("F30", 13)
@pytest.mark.parametrize(
    "proposed_first", [True, False], ids=["first-tick", "last-tick"]
)
def test_a_host_cannot_be_assigned_to_a_game_that_overlaps_one_they_host(
    clock, db, client, firebase, proposed_first
):
    staff = admin(db)
    base = official_game(clock, db)
    start, end = evening(base, 18), evening(base, 19)
    hosted = timed_game(clock, db, start, end)
    tick = timedelta(microseconds=1)
    if proposed_first:
        game = timed_game(clock, db, evening(base, 17), start + tick)
    else:
        game = timed_game(clock, db, end - tick, evening(base, 20))
    host = player(db)
    assert assign_host(client, firebase, staff, hosted, host).status_code == 200

    assert_rejected(client, firebase, db, staff, game, host, OVERLAP)


@pytest.mark.page("F30", 13)
@pytest.mark.parametrize("proposed", ["starts-at-end", "ends-at-start", "gap"])
def test_a_host_can_be_assigned_to_a_game_that_starts_when_their_other_game_ends(
    clock, db, client, firebase, proposed
):
    staff = admin(db)
    base = official_game(clock, db)
    hosted = timed_game(clock, db, evening(base, 18), evening(base, 19))
    start, end = {
        "starts-at-end": (19, 20),
        "ends-at-start": (17, 18),
        "gap": (20, 21),
    }[proposed]
    game = timed_game(clock, db, evening(base, start), evening(base, end))
    host = player(db)
    assert assign_host(client, firebase, staff, hosted, host).status_code == 200

    response = assign_host(client, firebase, staff, game, host)

    assert response.status_code == 200, response.text
    assert (host_of(db, hosted), host_of(db, game)) == (host.id, host.id)


@pytest.mark.page("F30", 13)
def test_a_cancelled_game_the_person_hosted_does_not_block_an_overlapping_assignment(
    clock, db, client, firebase
):
    """Section 3.4: only official games the person still hosts can overlap."""
    staff = admin(db)
    base = official_game(clock, db)
    hosted = timed_game(clock, db, evening(base, 18), evening(base, 19, 30))
    game = timed_game(clock, db, evening(base, 19), evening(base, 20))
    host = player(db)
    assert assign_host(client, firebase, staff, hosted, host).status_code == 200
    assert cancel(client, firebase, staff, hosted).status_code == 200

    response = assign_host(client, firebase, staff, game, host)

    assert response.status_code == 200, response.text
    assert host_of(db, game) == host.id


def cannot_host(client, firebase, staff, game, user):
    """The reason host search gives for this user, who cannot be chosen."""
    eligibility = host_eligibility(client, firebase, staff, game, user)
    assert eligibility["can_assign"] is False
    return eligibility["reason"]


@pytest.mark.parametrize("account_status", ["suspended", "pending_deletion"])
@pytest.mark.page("F30", 9)
def test_host_search_shows_an_inactive_user_cannot_become_host(
    clock, db, client, firebase, monkeypatch, account_status
):
    """Section 3.4: inactive user."""
    staff = admin(db)
    game = official_game(clock, db)
    user = player(db)
    make_inactive(client, firebase, db, monkeypatch, staff, user, account_status)

    assert cannot_host(client, firebase, staff, game, user) == "inactive_user"


@pytest.mark.page("F30", 9)
def test_host_search_shows_the_current_host_cannot_be_assigned_again(
    clock, db, client, firebase
):
    """Section 3.4: current host."""
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200

    assert cannot_host(client, firebase, staff, game, host) == "current_host"


@pytest.mark.page("F30", 9)
def test_host_search_shows_a_user_not_on_a_full_games_roster_cannot_become_host(
    clock, db, client, firebase, stripe
):
    """Section 3.4: game full."""
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 6)

    assert cannot_host(client, firebase, staff, game, player(db)) == "game_full"


@pytest.mark.page("F30", 9)
def test_host_search_shows_a_free_spot_player_on_a_full_game_can_become_host(
    clock, db, client, firebase, stripe
):
    """Section 3.4: a full game blocks only users not on the roster."""
    start_at_database_time(clock, db)
    staff = admin(db)
    game = three_a_side_game(clock, db)
    fill_spots(client, firebase, db, game, 5)
    user = staff_added_player(client, firebase, db, staff, game)

    assert host_eligibility(client, firebase, staff, game, user) == {
        "can_assign": True,
        "reason": None,
        "credit_paid_spot": False,
    }


@pytest.mark.page("F30", 9)
@pytest.mark.parametrize("ticks_after_start", [0, 1], ids=["at-start", "after-start"])
def test_host_search_shows_no_one_can_become_host_once_the_game_started(
    clock, db, client, firebase, ticks_after_start
):
    """Section 3.4: game started."""
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    clock.move_to(game.starts_at + timedelta(microseconds=ticks_after_start))

    assert cannot_host(client, firebase, staff, game, user) == "game_started"


@pytest.mark.page("F30", 9)
def test_host_search_shows_a_player_can_become_host_until_the_game_starts(
    clock, db, client, firebase
):
    """Section 3.4: the host can be assigned any time before the game starts."""
    staff = admin(db)
    game = official_game(clock, db)
    user = staff_added_player(client, firebase, db, staff, game)
    clock.move_to(game.starts_at - timedelta(microseconds=1))

    assert host_eligibility(client, firebase, staff, game, user) == {
        "can_assign": True,
        "reason": None,
        "credit_paid_spot": False,
    }


@pytest.mark.parametrize("kind", sorted(HISTORICAL_STATUSES))
@pytest.mark.page("F30", 9)
def test_host_search_shows_no_one_can_become_host_of_a_game_whose_host_cannot_change(
    clock, db, client, firebase, kind
):
    """Section 3.4: game cannot change hosts."""
    staff = admin(db)
    game, user = closed_game(clock, db, client, firebase, staff, kind)

    assert cannot_host(client, firebase, staff, game, user) == "game_not_changeable"


@pytest.mark.page("F30", 9)
def test_host_search_shows_a_user_hosting_an_overlapping_game_cannot_become_host(
    clock, db, client, firebase
):
    """Section 3.4: already hosting an overlapping official game."""
    staff = admin(db)
    base = official_game(clock, db)
    hosted = timed_game(clock, db, evening(base, 18), evening(base, 19, 30))
    game = timed_game(clock, db, evening(base, 19), evening(base, 20))
    host = player(db)
    assert assign_host(client, firebase, staff, hosted, host).status_code == 200

    assert cannot_host(client, firebase, staff, game, host) == "overlapping_hosted_game"


@pytest.mark.page("F30", 17)
def test_the_game_reports_a_suspended_host(clock, db, client, firebase):
    staff = admin(db)
    game = official_game(clock, db)
    host = staff_added_player(client, firebase, db, staff, game)
    assert assign_host(client, firebase, staff, game, host).status_code == 200
    # State set by hand: no app workflow reaches it yet
    host.account_status = "suspended"
    db.commit()

    response = client.get(
        f"/admin/official-games/{game.id}", headers=firebase.sign_in(staff)
    )

    assert response.status_code == 200, response.text
    assert (
        response.json()["game"]["host_user_id"],
        response.json()["host_account_status"],
    ) == (str(host.id), "suspended")


def waitlisted_host_candidate(clock, db, client, firebase, stripe):
    """A waitlisted party of two on a 6-spot game with one spot open.

    The game was full when they joined; then one player left, and one spot is
    not enough for both of them.
    """
    start_at_database_time(clock, db)
    game = three_a_side_game(clock, db)
    leaving, *_others = fill_spots(client, firebase, db, game, 6)
    user = join_waitlist(client, firebase, db, stripe, game, guests=1)
    left = leave(client, firebase, game, leaving, "original_payment_method")
    assert left.status_code == 200, left.text
    db.expire_all()
    entry = db.scalars(
        select(WaitlistEntry).where(WaitlistEntry.user_id == user.id)
    ).one()
    assert (entry.position, entry.waitlist_status, entry.party_size) == (
        1,
        "active",
        2,
    )
    assert db.scalars(
        select(GameParticipant.participant_status).where(
            GameParticipant.booking_id == booking_for(db, game, user).id
        )
    ).all() == ["waitlisted", "waitlisted"]
    return game, user, booking_for(db, game, user), entry


@pytest.mark.page("F30", 9)
def test_host_search_refuses_a_waitlisted_player_without_a_confirmed_spot(
    clock, db, client, firebase, stripe
):
    game, user, _booking, _entry = waitlisted_host_candidate(
        clock, db, client, firebase, stripe
    )

    assert cannot_host(client, firebase, admin(db), game, user) == "spot_not_confirmed"


@pytest.mark.page("F30", 9)
def test_assignment_does_not_treat_a_waitlist_entry_as_a_confirmed_spot(
    clock, db, client, firebase, stripe
):
    game, user, booking, entry = waitlisted_host_candidate(
        clock, db, client, firebase, stripe
    )

    assert_rejected(
        client,
        firebase,
        db,
        admin(db),
        game,
        user,
        "Selected host must be a confirmed roster player for this game.",
    )
    assert booking.booking_status == "waitlisted"
    assert (entry.waitlist_status, entry.party_size) == ("active", 2)
