"""F30 overlapping games for one host, including two requests at once (Section 3.4)."""

from datetime import timedelta

import pytest

from backend.models import Game
from backend.services import official_game_roster_service, official_game_service
from backend.tests.pages.official_game_manage.conftest import (
    admin,
    game_records,
    official_game,
    overlapping_requests,
    player,
)

OVERLAP = "This person already hosts an official game at an overlapping time."


@pytest.mark.page("F30", 14)
def test_only_one_of_two_overlapping_assignments_made_together_succeeds(
    clock, committed_db, client, firebase, monkeypatch
):
    # Two requests on separate connections overlap; their data must be committed.
    db = committed_db
    staff = admin(db)
    host = player(db)
    first_game = official_game(clock, db)
    second_game = official_game(clock, db, starts_in=timedelta(days=2, minutes=30))
    first_id, second_id, host_id = first_game.id, second_game.id, host.id
    first_headers, second_headers = firebase.sign_in(staff), firebase.sign_in(staff)
    db.commit()

    def assign(game_id, headers):
        return client.post(
            f"/admin/official-games/{game_id}/host",
            headers=headers,
            json={"host_user_id": str(host_id)},
        )

    first, second = overlapping_requests(
        monkeypatch,
        official_game_roster_service,
        "create_official_game_host_assigned_notification",
        lambda: assign(first_id, first_headers),
        lambda: assign(second_id, second_headers),
    )

    assert (first.status_code, second.status_code) == (200, 409)
    assert second.json()["detail"] == OVERLAP
    db.expire_all()
    assert db.get(Game, first_id).host_user_id == host_id
    assert db.get(Game, second_id).host_user_id is None


@pytest.mark.page("F30", 51)
@pytest.mark.page("F31", 21)
def test_hosted_game_time_edit_rejects_overlap(clock, db, client, firebase):
    staff = admin(db)
    host = player(db)
    first = official_game(clock, db)
    second = official_game(clock, db, starts_in=timedelta(days=2, hours=2))
    headers = firebase.sign_in(staff)
    for game in (first, second):
        response = client.post(
            f"/admin/official-games/{game.id}/host",
            headers=headers,
            json={"host_user_id": str(host.id)},
        )
        assert response.status_code == 200, response.text

    before = game_records(db)
    overlapping = client.patch(
        f"/admin/official-games/{first.id}",
        headers=headers,
        json={
            "starts_at": (second.starts_at - timedelta(minutes=30)).isoformat(),
            "ends_at": (second.starts_at + timedelta(minutes=30)).isoformat(),
        },
    )
    assert overlapping.status_code == 409, overlapping.text
    assert overlapping.json()["detail"] == OVERLAP
    assert game_records(db) == before


@pytest.mark.page("F30", 51)
@pytest.mark.page("F31", 21)
def test_hosted_game_time_edit_allows_back_to_back(clock, db, client, firebase):
    staff = admin(db)
    host = player(db)
    first = official_game(clock, db)
    second = official_game(clock, db, starts_in=timedelta(days=2, hours=2))
    headers = firebase.sign_in(staff)
    for game in (first, second):
        response = client.post(
            f"/admin/official-games/{game.id}/host",
            headers=headers,
            json={"host_user_id": str(host.id)},
        )
        assert response.status_code == 200, response.text

    back_to_back = client.patch(
        f"/admin/official-games/{first.id}",
        headers=headers,
        json={
            "starts_at": (second.starts_at - timedelta(hours=1)).isoformat(),
            "ends_at": second.starts_at.isoformat(),
        },
    )
    assert back_to_back.status_code == 200, back_to_back.text
    db.refresh(first)
    assert first.starts_at == second.starts_at - timedelta(hours=1)
    assert first.ends_at == second.starts_at


def two_games_with_one_host(clock, db, client, firebase):
    """One person hosts two official games, two days out and two hours apart."""
    staff = admin(db)
    host = player(db)
    first = official_game(clock, db)
    second = official_game(clock, db, starts_in=timedelta(days=2, hours=2))
    headers = firebase.sign_in(staff)
    for game in (first, second):
        response = client.post(
            f"/admin/official-games/{game.id}/host",
            headers=headers,
            json={"host_user_id": str(host.id)},
        )
        assert response.status_code == 200, response.text
    return headers, first, second


@pytest.mark.page("F30", 51)
def test_the_general_game_edit_rejects_a_time_that_overlaps_another_hosted_game(
    clock, db, client, firebase
):
    headers, first, second = two_games_with_one_host(clock, db, client, firebase)
    before = game_records(db)

    response = client.patch(
        f"/games/{first.id}",
        headers=headers,
        json={
            "starts_at": (second.starts_at - timedelta(minutes=30)).isoformat(),
            "ends_at": (second.starts_at + timedelta(minutes=30)).isoformat(),
        },
    )

    assert response.status_code == 409, response.text
    assert response.json()["detail"] == OVERLAP
    assert game_records(db) == before


@pytest.mark.page("F30", 51)
def test_the_general_game_edit_allows_a_time_that_ends_when_the_other_game_starts(
    clock, db, client, firebase
):
    headers, first, second = two_games_with_one_host(clock, db, client, firebase)

    response = client.patch(
        f"/games/{first.id}",
        headers=headers,
        json={
            "starts_at": (second.starts_at - timedelta(hours=1)).isoformat(),
            "ends_at": second.starts_at.isoformat(),
        },
    )

    assert response.status_code == 200, response.text
    db.refresh(first)
    assert (first.starts_at, first.ends_at) == (
        second.starts_at - timedelta(hours=1),
        second.starts_at,
    )


def edit_and_assignment(clock, db, client, firebase):
    """A hosted game, a later game without a host, and two requests that conflict.

    Returns both game IDs, the host's ID, a request that moves the hosted game
    onto the later game's time, and a request that makes the same person host of
    the later game.
    """
    staff = admin(db)
    host = player(db)
    hosted = official_game(clock, db)
    later = official_game(clock, db, starts_in=timedelta(days=2, hours=2))
    hosted_id, later_id, host_id = hosted.id, later.id, host.id
    times = {
        "starts_at": later.starts_at.isoformat(),
        "ends_at": later.ends_at.isoformat(),
    }
    edit_headers, assign_headers = firebase.sign_in(staff), firebase.sign_in(staff)
    db.commit()

    def edit():
        return client.patch(
            f"/admin/official-games/{hosted_id}", headers=edit_headers, json=times
        )

    def assign(game_id=later_id):
        return client.post(
            f"/admin/official-games/{game_id}/host",
            headers=assign_headers,
            json={"host_user_id": str(host_id)},
        )

    assigned = assign(hosted_id)
    assert assigned.status_code == 200, assigned.text
    return hosted_id, later_id, host_id, edit, assign


@pytest.mark.page("F30", 52)
@pytest.mark.page("F31", 22)
def test_an_assignment_made_during_a_time_edit_cannot_create_an_overlap(
    clock, committed_db, client, firebase, monkeypatch
):
    # Two requests on separate connections overlap; their data must be committed.
    db = committed_db
    hosted_id, later_id, host_id, edit, assign = edit_and_assignment(
        clock, db, client, firebase
    )

    edited, assigned = overlapping_requests(
        monkeypatch, official_game_service, "record_admin_action", edit, assign
    )

    assert (edited.status_code, assigned.status_code) == (200, 409)
    assert assigned.json()["detail"] == OVERLAP
    db.expire_all()
    hosted, later = db.get(Game, hosted_id), db.get(Game, later_id)
    assert (hosted.host_user_id, hosted.starts_at, hosted.ends_at) == (
        host_id,
        later.starts_at,
        later.ends_at,
    )
    assert later.host_user_id is None


@pytest.mark.page("F30", 52)
@pytest.mark.page("F31", 22)
def test_a_time_edit_made_during_an_assignment_cannot_create_an_overlap(
    clock, committed_db, client, firebase, monkeypatch
):
    # Two requests on separate connections overlap; their data must be committed.
    db = committed_db
    hosted_id, later_id, host_id, edit, assign = edit_and_assignment(
        clock, db, client, firebase
    )
    hosted = db.get(Game, hosted_id)
    original_times = (hosted.starts_at, hosted.ends_at)
    db.commit()

    assigned, edited = overlapping_requests(
        monkeypatch,
        official_game_roster_service,
        "create_official_game_host_assigned_notification",
        assign,
        edit,
    )

    assert (assigned.status_code, edited.status_code) == (200, 409)
    assert edited.json()["detail"] == OVERLAP
    db.expire_all()
    hosted, later = db.get(Game, hosted_id), db.get(Game, later_id)
    assert (hosted.host_user_id, later.host_user_id) == (host_id, host_id)
    assert (hosted.starts_at, hosted.ends_at) == original_times
