"""F32 issue labels on cards (Section 3.3).

Each test changes one game through the staff actions on Community Game Detail,
as the page sends them, and lists it next to an untouched game, which must
stay in its normal state.
"""

import uuid
from datetime import timedelta

import pytest


@pytest.fixture
def cards_by_id(community_games):
    def call():
        return {card["id"]: card for card in community_games()["games"]}

    return call


@pytest.mark.page("F32", 6)
def test_a_hidden_game_with_an_open_review_flag_is_reported_as_hidden_and_needing_review(
    now, clock, publish, staff_action, cards_by_id
):
    game = publish(clock.now + timedelta(days=2))
    untouched = publish(clock.now + timedelta(days=3))
    staff_action(game, "hide")
    staff_action(game, "flag-for-review")

    cards = cards_by_id()
    hidden = cards[str(game.id)]
    normal = cards[str(untouched.id)]

    assert hidden["enforcement_state"]["public_visibility_status"] == "hidden"
    assert hidden["moderation_state"]["review_flag_status"] == "open"
    assert normal["enforcement_state"]["public_visibility_status"] == "visible"
    assert normal["moderation_state"]["review_flag_status"] == "not_flagged"


def test_a_game_with_joining_paused_is_reported_as_paused(
    now, clock, publish, staff_action, cards_by_id
):
    game = publish(clock.now + timedelta(days=2))
    untouched = publish(clock.now + timedelta(days=3))
    staff_action(game, "pause-joining")

    cards = cards_by_id()
    paused = cards[str(game.id)]
    normal = cards[str(untouched.id)]

    assert paused["enforcement_state"]["join_enforcement_status"] == "paused"
    assert normal["enforcement_state"]["join_enforcement_status"] == "open"


def test_a_game_whose_payment_text_staff_hid_is_reported_as_payment_text_hidden(
    now, clock, publish, staff_action, cards_by_id
):
    # Only a paid game lists host payment methods that staff can hide.
    game = publish(clock.now + timedelta(days=2), price_per_player_cents=1000)
    untouched = publish(clock.now + timedelta(days=3), price_per_player_cents=1000)
    staff_action(game, "hide-payment-text")

    cards = cards_by_id()
    hidden = cards[str(game.id)]
    normal = cards[str(untouched.id)]

    assert hidden["moderation_state"]["unsafe_payment_text_hidden"] is True
    assert normal["moderation_state"]["unsafe_payment_text_hidden"] is False


def test_a_game_whose_review_flag_was_resolved_is_not_reported_as_needing_review(
    now, clock, client, firebase, staff, publish, staff_action, cards_by_id
):
    game = publish(clock.now + timedelta(days=2))
    flag = staff_action(game, "flag-for-review")["support_flag"]
    resolved = client.post(
        f"/admin/support-flags/{flag['id']}/resolve",
        headers=firebase.sign_in(staff),
        json={
            "outcome": "no_action_needed",
            "reason": "Checked with the host.",
            "idempotency_key": f"test-{uuid.uuid4().hex}",
        },
    )
    assert resolved.status_code == 200, resolved.text

    card = cards_by_id()[str(game.id)]

    assert card["moderation_state"]["review_flag_status"] == "resolved"
