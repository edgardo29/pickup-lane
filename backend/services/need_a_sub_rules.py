"""Rules and constants for Need a Sub workflows."""

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from fastapi import HTTPException, status

from backend.models import SubPost
from backend.services.game_rules import (
    VALID_ENVIRONMENT_TYPES as GAME_VALID_ENVIRONMENT_TYPES,
)
from backend.services.game_rules import (
    VALID_SKILL_LEVELS as GAME_VALID_SKILL_LEVELS,
)

POST_STATUSES = {"active", "completed", "cancelled", "expired", "removed"}
REQUEST_STATUSES = {
    "pending",
    "confirmed",
    "declined",
    "sub_waitlist",
    "canceled_by_player",
    "canceled_by_owner",
    "no_show_reported",
    "expired",
    "closed_by_admin",
}
PUBLIC_VISIBILITY_STATUSES = {"visible", "hidden"}
ACTIVE_VISIBLE_POST_STATUSES = {"active"}
CHAT_ALLOWED_POST_STATUSES = {"active", "completed", "expired"}
ACTIVE_REQUEST_STATUSES = {"pending", "confirmed", "sub_waitlist"}
QUEUE_HOLD_REQUEST_STATUSES = {"pending", "confirmed"}
EXPIRABLE_REQUEST_STATUSES = {"pending", "sub_waitlist"}
MAX_WAITLIST_REQUESTS_PER_POST = 25
MAX_SUB_POST_SCHEDULE_DAYS_AHEAD = 14
SUB_POST_DATE_CONFLICT_DETAIL = (
    "You already have an active Need a Sub post for this date."
)
# The database's guard for one active post per owner per local date.
SUB_POST_OWNER_DATE_INDEX = "ux_sub_posts_owner_active_starts_on_local"
VALID_SKILL_LEVELS = GAME_VALID_SKILL_LEVELS
VALID_ENVIRONMENT_TYPES = GAME_VALID_ENVIRONMENT_TYPES
VALID_FORMAT_LABELS = {
    "3v3",
    "4v4",
    "5v5",
    "6v6",
    "7v7",
    "8v8",
    "9v9",
    "10v10",
    "11v11",
}
VALID_POSITION_LABELS = {"field_player", "goalkeeper"}
TERMINAL_REQUEST_STATUSES = {
    "declined",
    "canceled_by_player",
    "canceled_by_owner",
    "no_show_reported",
    "expired",
    "closed_by_admin",
}
SUB_POST_UPDATED_RECIPIENT_STATUSES = ACTIVE_REQUEST_STATUSES
SUB_POST_UPDATED_STRUCTURAL_FIELDS = (
    "starts_at",
    "ends_at",
    "location_name",
    "address_line_1",
    "city",
    "state",
    "postal_code",
    "neighborhood",
    "format_label",
    "environment_type",
    "skill_level",
    "game_player_group",
    "price_due_at_venue_cents",
)
POST_STATUS_CHANGE_SOURCES = {"owner", "admin", "system", "scheduled_job"}
VALID_POSITION_GROUPS_BY_POST_GROUP = {
    "men": {"men"},
    "women": {"women"},
    "coed": {"open", "men", "women"},
}
PLAYER_GROUP_DISPLAY_LABELS = {
    "open": "Any",
    "men": "Men's",
    "women": "Women's",
}
POSITION_DISPLAY_LABELS = {
    "field_player": "Field Player",
    "goalkeeper": "Goalkeeper",
}


def ensure_aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def now_utc() -> datetime:
    return datetime.now(UTC)


def get_local_date(value: datetime, timezone: str) -> date:
    """The calendar date of ``value`` in the post's time zone."""
    return ensure_aware(value).astimezone(ZoneInfo(timezone)).date()


def normalize_post_status_change_source(change_source: str) -> str:
    if change_source in POST_STATUS_CHANGE_SOURCES:
        return change_source

    return "system"


def require_before_post_start(sub_post: SubPost, detail: str) -> None:
    if now_utc() >= ensure_aware(sub_post.starts_at):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


def require_live_sub_post(sub_post: SubPost, detail: str) -> None:
    if sub_post.post_status not in ACTIVE_VISIBLE_POST_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )


def sub_post_is_publicly_visible(sub_post: SubPost) -> bool:
    return (
        sub_post.post_status in ACTIVE_VISIBLE_POST_STATUSES
        and sub_post.public_visibility_status == "visible"
        and ensure_aware(sub_post.starts_at) >= now_utc()
    )


def require_publicly_visible_sub_post(sub_post: SubPost, detail: str) -> None:
    if not sub_post_is_publicly_visible(sub_post):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
        )
