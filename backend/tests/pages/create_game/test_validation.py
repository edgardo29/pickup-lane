"""F14 game setup, location, and host payment details publishing refuses."""

from datetime import timedelta

import pytest

from .conftest import game_request, make_host, publish, publishing_state


def with_venue(starts_at, **venue_changes):
    body = game_request(starts_at)
    return {**body, "venue": {**body["venue"], **venue_changes}}


@pytest.mark.page("F14", 3)
def test_a_paid_game_with_no_host_payment_method_is_not_published(
    clock, db, client, firebase
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(clock.now + timedelta(days=3), price_per_player_cents=800),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Add at least one host payment method."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 3)
def test_a_game_with_more_than_two_host_payment_methods_is_not_published(
    clock, db, client, firebase
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(
            clock.now + timedelta(days=3),
            price_per_player_cents=800,
            payment_methods_snapshot=[
                {"type": "venmo", "value": "@host"},
                {"type": "zelle", "value": "host@example.test"},
                {"type": "cash", "value": "Cash"},
            ],
        ),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
def test_capacity_below_the_formats_minimum_is_not_published(
    clock, db, client, firebase
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(clock.now + timedelta(days=3), format_label="7v7", total_spots=13),
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "total_spots must be at least 14 for 7v7."
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
def test_capacity_above_99_is_not_published(clock, db, client, firebase):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(clock.now + timedelta(days=3), total_spots=100),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
@pytest.mark.parametrize("format_label", ["1v1", "2v2", "12v12", "20v20"])
def test_a_format_outside_3v3_to_11v11_is_not_published(
    clock, db, client, firebase, format_label
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(
            clock.now + timedelta(days=3), format_label=format_label, total_spots=40
        ),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
@pytest.mark.parametrize(
    "field", ["name", "address_line_1", "city", "state", "postal_code"]
)
@pytest.mark.parametrize("blank", ["", "   "])
def test_a_blank_required_location_field_is_not_published(
    clock, db, client, firebase, field, blank
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        with_venue(clock.now + timedelta(days=3), **{field: blank}),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
@pytest.mark.parametrize(
    ("field", "stored_length"),
    [
        ("name", 150),
        ("address_line_1", 200),
        ("city", 100),
        ("state", 100),
        ("postal_code", 20),
        ("neighborhood", 120),
    ],
)
def test_a_location_field_longer_than_its_stored_length_is_refused_as_invalid(
    clock, db, client, firebase, field, stored_length
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        with_venue(clock.now + timedelta(days=3), **{field: "x" * (stored_length + 1)}),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("game_player_group", "mixed"),
        ("skill_level", "pro"),
        ("environment_type", "dome"),
    ],
)
def test_an_unknown_setup_choice_is_refused_as_invalid(
    clock, db, client, firebase, field, value
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(clock.now + timedelta(days=3), **{field: value}),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before


@pytest.mark.page("F14", 7)
@pytest.mark.parametrize("price_per_player_cents", [-100, 99_901])
def test_a_negative_or_over_limit_player_price_is_refused_as_invalid(
    clock, db, client, firebase, price_per_player_cents
):
    host = make_host(db)
    before = publishing_state(db)

    response = publish(
        client,
        firebase,
        host,
        game_request(
            clock.now + timedelta(days=3),
            price_per_player_cents=price_per_player_cents,
            payment_methods_snapshot=[{"type": "venmo", "value": "@host"}],
        ),
    )

    assert response.status_code == 422
    assert publishing_state(db) == before
