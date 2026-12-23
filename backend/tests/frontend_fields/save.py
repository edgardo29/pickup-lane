"""Save the fields the backend sends for each frontend page's endpoints.

Frontend page tests use made-up backend answers. Each page's
``frontend/tests/pages/<page>/backend_fields.json`` holds the fields the
backend really sends for the endpoints that page uses, taken from the
backend's own OpenAPI description. The page tests check every made-up answer
against it.

Re-save after changing what an endpoint sends, from the repository root:

    backend/.venv/bin/python -m backend.tests.frontend_fields.save
"""

import json
from pathlib import Path

from backend.main import app

REPO_ROOT = Path(__file__).resolve().parents[3]
OPENAPI_REF_PREFIX = "#/components/schemas/"
FILE_REF_PREFIX = "#/$defs/"

# The backend endpoints each frontend page's tests fake.
PAGE_ENDPOINTS = {
    "admin_action_log": [
        "GET /admin/actions/log",
        "GET /admin/actions/admins",
        "GET /admin/actions/{admin_action_id}",
    ],
    "admin_sign_in": [
        "GET /admin/me",
        "GET /auth/me",
    ],
    "official_games": [
        "GET /admin/official-games",
    ],
    "official_game_manage": [
        "GET /admin/official-games/{game_id}",
        "GET /admin/official-games/{game_id}/participants",
        "GET /admin/official-games/{game_id}/bookings",
        "GET /admin/official-games/{game_id}/waitlist",
        "GET /admin/official-games/{game_id}/money",
        "GET /admin/official-games/{game_id}/user-search",
        "POST /admin/official-games/{game_id}/host",
        "POST /admin/official-games/{game_id}/host/remove",
        "POST /admin/official-games/{game_id}/players",
        "POST /admin/official-games/{game_id}/participants/{participant_id}/remove-preview",
        "POST /admin/official-games/{game_id}/participants/{participant_id}/remove",
        "POST /admin/official-games/{game_id}/cancel-preview",
        "POST /admin/official-games/{game_id}/cancel",
        "GET /admin/official-games/{game_id}/change-removal-requests",
        "POST /admin/official-games/{game_id}/change-removal-requests/{request_id}/preview",
        "POST /admin/official-games/{game_id}/change-removal-requests/{request_id}/process",
        "POST /admin/official-games/{game_id}/change-removal-requests/{request_id}/close",
        "GET /admin/official-games/{game_id}/chat/summary",
        "GET /admin/official-games/{game_id}/chat/messages",
        "GET /admin/official-games/{game_id}/chat/messages/{message_id}/content",
        "POST /admin/official-games/{game_id}/chat/messages/{message_id}/review",
        "POST /admin/official-games/{game_id}/chat/messages/{message_id}/remove",
        "POST /admin/official-games/{game_id}/chat/messages/{message_id}/restore",
        "GET /venue-images",
        "GET /admin/actions/log",
        "GET /admin/me",
        # Game Details, where the official host takes part like any player.
        "GET /games/{game_id}",
        "GET /games/{game_id}/participants",
        "GET /game-images",
        "GET /venues/{venue_id}",
        "GET /games/{game_id}/change-review",
        "POST /games/{game_id}/leave",
        "POST /game-chats/for-game/{game_id}",
        "GET /chat-messages",
    ],
    "community_games": [
        "GET /admin/community-games",
    ],
    "profile": [
        "GET /auth/me",
        "GET /users/me",
        "PATCH /users/me",
        "GET /user-settings/me",
        "PATCH /user-settings/me",
        "GET /user-stats/me",
        "GET /game-credits/balance",
        "GET /user-payment-methods",
        "DELETE /auth/account",
    ],
    "finish_profile": [
        "GET /auth/email-availability",
        "GET /auth/me",
        "POST /auth/sync-user",
        "PATCH /users/me",
        "GET /games/{game_id}",
        "GET /need-a-sub/posts/{sub_post_id}",
    ],
    "create_account": [
        "GET /auth/email-availability",
        "GET /auth/me",
        "POST /auth/sync-user",
        "PATCH /users/me",
        "GET /games/{game_id}",
        "GET /need-a-sub/posts/{sub_post_id}",
    ],
    "sign_in": [
        "GET /game-images",
        "GET /games/{game_id}/participants",
        "GET /venues/{venue_id}",
        "GET /community-game-details/games/{game_id}/host-edit",
        "GET /account-suspended",
        "GET /auth/me",
        "POST /auth/sync-user",
        "PATCH /users/me",
        "GET /games/{game_id}",
        "GET /need-a-sub/posts/{sub_post_id}",
    ],
    "email_verification": [
        "GET /auth/me",
        "POST /auth/sync-user",
        "GET /user-payment-methods",
        "GET /community-games/publish-fee",
        "GET /games/browse",
        "GET /need-a-sub/posts/cards",
    ],
    "inbox": [
        "GET /inbox/app-updates",
        "PUT /inbox/app-updates/global-seen",
        "PUT /inbox/app-updates/platform-notices/{notice_id}/read",
        "GET /inbox/game-activity",
        "GET /inbox/counts",
        "PATCH /notifications/{notification_id}/read",
        "GET /account-suspended",
    ],
    "browse_games": ["GET /games/browse"],
    "game_details": [
        "GET /games/{game_id}",
        "GET /games/{game_id}/participants",
        "GET /game-images",
        "GET /venue-images",
        "GET /venues/{venue_id}",
        "GET /community-game-details",
        "POST /games/{game_id}/leave",
        "POST /games/{game_id}/guests/add",
        "POST /games/{game_id}/guests/remove",
        "POST /games/{game_id}/cancel",
        "GET /games/{game_id}/change-review",
        "POST /games/{game_id}/change-removal-requests",
        "POST /game-chats/for-game/{game_id}",
        "GET /game-chats/{game_chat_id}/read-state",
        "POST /game-chats/{game_chat_id}/read",
        "GET /chat-messages",
        "POST /chat-messages",
    ],
    "game_checkout": [
        "GET /games/{game_id}",
        "GET /games/{game_id}/participants",
        "GET /game-images",
        "GET /venue-images",
        "GET /venues/{venue_id}",
        "GET /user-payment-methods",
        "POST /user-payment-methods/setup-intent",
        "POST /user-payment-methods/sync",
        "GET /checkout/games/{game_id}/quote",
        "POST /checkout/games/{game_id}/payment-intent",
        "POST /checkout/games/{game_id}/guest-payment-intent",
        "GET /checkout/bookings/{booking_id}/status",
        "POST /games/{game_id}/join",
        "POST /games/{game_id}/booking-guests/add",
    ],
    "create_game": [
        "GET /user-payment-methods",
        "GET /community-games/publish-fee",
        "POST /community-games/publish",
        "GET /community-games/publish-attempts/{attempt_id}",
    ],
    "need_a_sub_post_detail": [
        "GET /need-a-sub/posts/{sub_post_id}",
        "GET /need-a-sub/my-requests",
        "GET /need-a-sub/posts/{sub_post_id}/requests",
        "POST /need-a-sub/posts/{sub_post_id}/requests",
        "PATCH /need-a-sub/requests/{request_id}/accept",
        "PATCH /need-a-sub/requests/{request_id}/decline",
        "PATCH /need-a-sub/requests/{request_id}/cancel",
        "PATCH /need-a-sub/requests/{request_id}/cancel-by-owner",
        "PATCH /need-a-sub/posts/{sub_post_id}/cancel",
        "GET /need-a-sub/posts/{sub_post_id}/chat",
        "POST /need-a-sub/posts/{sub_post_id}/chat",
        "GET /need-a-sub/posts/{sub_post_id}/chat/messages",
        "POST /need-a-sub/posts/{sub_post_id}/chat/messages",
        "POST /need-a-sub/posts/{sub_post_id}/chat/read",
    ],
    "sub_post_published": ["GET /need-a-sub/posts/{sub_post_id}"],
    "create_official_game": [
        "GET /admin/venues",
        "GET /admin/venues/{venue_id}/images",
        "GET /admin/venue-images/upload-readiness",
        "POST /admin/official-games",
        "POST /admin/venues/{venue_id}/images/upload-url",
        "POST /admin/venue-images/{venue_image_id}/complete",
    ],
    "edit_official_game": [
        "GET /admin/official-games/{game_id}",
        "PATCH /admin/official-games/{game_id}",
    ],
    "create_sub_post": [
        "GET /need-a-sub/posts/cards",
        "POST /need-a-sub/posts",
    ],
    "edit_game": [
        "GET /games/{game_id}",
        "GET /venues/{venue_id}",
        "GET /community-game-details/games/{game_id}/host-edit",
        "PATCH /games/{game_id}/host-edit",
        "PUT /community-game-details/games/{game_id}/host-edit",
    ],
    "edit_sub_post": [
        "GET /need-a-sub/posts/{sub_post_id}",
        "PATCH /need-a-sub/posts/{sub_post_id}",
        "GET /need-a-sub/posts/{sub_post_id}/requests",
        "GET /need-a-sub/my-requests",
        "GET /need-a-sub/posts/{sub_post_id}/chat",
    ],
    "payment_methods": [
        "GET /user-payment-methods",
        "POST /user-payment-methods/setup-intent",
        "POST /user-payment-methods/sync",
        "PATCH /user-payment-methods/{payment_method_id}/default",
        "DELETE /user-payment-methods/{payment_method_id}",
        # Game Checkout, which opens this page from Manage cards.
        "GET /games/{game_id}",
        "GET /games/{game_id}/participants",
        "GET /game-images",
        "GET /venue-images",
        "GET /venues/{venue_id}",
        "GET /checkout/games/{game_id}/quote",
    ],
    "my_games": [
        "GET /my-games",
        "GET /my-games/need-a-sub",
    ],
    "need_a_sub": [
        "GET /need-a-sub/posts/cards",
        "GET /need-a-sub/posts/{sub_post_id}",
        "GET /need-a-sub/my-requests",
        "POST /need-a-sub/posts/{sub_post_id}/requests",
        "GET /auth/email-availability",
        "PATCH /users/me",
    ],
}


def fields_file_path(page: str) -> Path:
    return REPO_ROOT / "frontend" / "tests" / "pages" / page / "backend_fields.json"


def build_fields_file(openapi: dict, endpoints: list[str]) -> str:
    """Return the file text: each endpoint's success answer and the shapes it uses."""
    shapes = openapi["components"]["schemas"]
    answers = {endpoint: _success_answer(openapi, endpoint) for endpoint in endpoints}

    used_names: set[str] = set()
    pending = _ref_names(answers)
    while pending:
        name = pending.pop()
        if name not in used_names:
            used_names.add(name)
            pending |= _ref_names(shapes[name])

    fields = {
        "endpoints": answers,
        "$defs": {name: shapes[name] for name in sorted(used_names)},
    }
    return json.dumps(_point_refs_at_file(fields), indent=2, sort_keys=True) + "\n"


def _success_answer(openapi: dict, endpoint: str) -> dict:
    method, path = endpoint.split(" ", 1)
    operation = openapi["paths"].get(path, {}).get(method.lower())
    if operation is None:
        raise ValueError(f"{endpoint} is not a backend endpoint.")

    answers = [
        response["content"]["application/json"]["schema"]
        for status, response in operation["responses"].items()
        if status.startswith("2") and "application/json" in response.get("content", {})
    ]
    if len(answers) != 1:
        raise ValueError(
            f"{endpoint} must have exactly one JSON success answer; found {len(answers)}."
        )
    return answers[0]


def _ref_names(value: object) -> set[str]:
    names: set[str] = set()
    if isinstance(value, dict):
        ref = value.get("$ref")
        if isinstance(ref, str):
            if not ref.startswith(OPENAPI_REF_PREFIX):
                raise ValueError(f"Unexpected reference {ref!r}.")
            names.add(ref.removeprefix(OPENAPI_REF_PREFIX))
        for item in value.values():
            names |= _ref_names(item)
    elif isinstance(value, list):
        for item in value:
            names |= _ref_names(item)
    return names


def _point_refs_at_file(value: object) -> object:
    """Point each reference at the shape's copy in this file's ``$defs``."""
    if isinstance(value, dict):
        return {
            key: (
                FILE_REF_PREFIX + item.removeprefix(OPENAPI_REF_PREFIX)
                if key == "$ref" and isinstance(item, str)
                else _point_refs_at_file(item)
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_point_refs_at_file(item) for item in value]
    return value


def main() -> None:
    openapi = app.openapi()
    for page, endpoints in PAGE_ENDPOINTS.items():
        path = fields_file_path(page)
        path.write_text(build_fields_file(openapi, endpoints))
        print(f"Saved {path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
