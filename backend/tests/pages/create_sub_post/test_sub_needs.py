"""F21 sub needs that publishing refuses (Create Sub Post, Section 4.2)."""

from datetime import date

import pytest

from .conftest import (
    chicago_time,
    make_owner,
    position,
    post_request,
    posting_state,
    publish,
    with_positions,
)

STARTS_AT = chicago_time(date(2026, 6, 18), 19)


def refused(client, firebase, db, body):
    owner = make_owner(db)
    before = posting_state(db)
    response = publish(client, firebase, owner, body)
    assert posting_state(db) == before
    return response


@pytest.mark.page("F21", 7)
def test_more_than_11_subs_in_total_are_not_published(clock, db, client, firebase):
    response = refused(
        client,
        firebase,
        db,
        with_positions(
            STARTS_AT,
            [
                position("field_player", "open", 10, 0),
                position("goalkeeper", "open", 2, 1),
            ],
        ),
    )

    assert response.status_code == 422


@pytest.mark.page("F21", 7)
def test_more_than_six_requirement_rows_are_not_published(clock, db, client, firebase):
    rows = [position("field_player", "men", 1, index) for index in range(7)]

    response = refused(client, firebase, db, with_positions(STARTS_AT, rows))

    assert response.status_code == 422


@pytest.mark.page("F21", 7)
def test_a_repeated_position_and_player_group_is_not_published(
    clock, db, client, firebase
):
    response = refused(
        client,
        firebase,
        db,
        with_positions(
            STARTS_AT,
            [
                position("field_player", "men", 1, 0),
                position("field_player", "men", 2, 1),
            ],
        ),
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Each position and player group row must be unique."
    )


@pytest.mark.page("F21", 7)
@pytest.mark.parametrize("group", ["men", "women"])
def test_an_any_row_with_a_men_or_women_row_for_one_position_is_not_published(
    clock, db, client, firebase, group
):
    response = refused(
        client,
        firebase,
        db,
        with_positions(
            STARTS_AT,
            [
                position("field_player", "open", 1, 0),
                position("field_player", group, 1, 1),
            ],
        ),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Any player rows cannot be combined with Men or Women rows "
        "for the same position."
    )


@pytest.mark.page("F21", 7)
def test_a_total_that_differs_from_the_rows_is_not_published(
    clock, db, client, firebase
):
    response = refused(client, firebase, db, post_request(STARTS_AT, subs_needed=4))

    assert response.status_code == 400
    assert response.json()["detail"] == "Position spots must add up to subs_needed."


@pytest.mark.page("F21", 8)
@pytest.mark.parametrize(
    ("game_group", "row_group"),
    [("men", "women"), ("men", "open"), ("women", "men"), ("women", "open")],
)
def test_a_sub_group_that_does_not_fit_the_games_player_group_is_not_published(
    clock, db, client, firebase, game_group, row_group
):
    response = refused(
        client,
        firebase,
        db,
        with_positions(
            STARTS_AT,
            [position("field_player", row_group, 1, 0)],
            game_player_group=game_group,
        ),
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Position player groups are not compatible with the post group."
    )
