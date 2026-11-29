"""F21 location and game choices that publishing refuses."""

from datetime import date

import pytest

from .conftest import chicago_time, make_owner, post_request, posting_state, publish

STARTS_AT = chicago_time(date(2026, 6, 18), 19)


@pytest.mark.page("F21", 6)
@pytest.mark.parametrize(
    "field", ["location_name", "address_line_1", "city", "state", "postal_code"]
)
@pytest.mark.parametrize("blank", ["", "   "])
def test_a_blank_required_location_field_is_not_published(
    clock, db, client, firebase, field, blank
):
    owner = make_owner(db)
    before = posting_state(db)

    response = publish(
        client, firebase, owner, post_request(STARTS_AT, **{field: blank})
    )

    assert response.status_code == 422
    assert posting_state(db) == before


@pytest.mark.page("F21", 6)
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("format_label", "2v2"),
        ("format_label", "12v12"),
        ("skill_level", "pro"),
        ("game_player_group", "mixed"),
        ("environment_type", "dome"),
    ],
)
def test_an_unsupported_game_choice_is_not_published(
    clock, db, client, firebase, field, value
):
    owner = make_owner(db)
    before = posting_state(db)

    response = publish(
        client, firebase, owner, post_request(STARTS_AT, **{field: value})
    )

    assert response.status_code == 422
    assert posting_state(db) == before
