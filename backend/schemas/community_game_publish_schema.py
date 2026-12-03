from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from backend.schemas.community_payment_schema import CommunityPaymentMethodSnapshot
from backend.schemas.game_schema import (
    CommunityGameFormat,
    GameEnvironmentType,
    GamePlayerGroup,
    GameRead,
    GameSkillLevel,
)

REQUEST_MODEL_CONFIG = ConfigDict(extra="forbid")
MAX_TOTAL_SPOTS = 99
MIN_TOTAL_SPOTS = 6
MAX_PRICE_PER_PLAYER_CENTS = 99_900


def _location_text(max_length: int, *, required: bool = True):
    """Location text, trimmed and within the length of the column storing it."""
    return Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1 if required else 0,
            max_length=max_length,
        ),
    ]


# Required location fields refuse blank text; lengths match the venue columns.
# A venue name is also the start of the game's title ("<venue> 11v11"), so it
# leaves room for the longest format in the 150-character title column.
VenueName = _location_text(144)
VenueStreet = _location_text(200)
VenueCity = _location_text(100)
VenueState = _location_text(100)
VenuePostalCode = _location_text(20)
VenueNeighborhood = _location_text(120, required=False)


class CommunityGameVenuePayload(BaseModel):
    model_config = REQUEST_MODEL_CONFIG

    name: VenueName
    address_line_1: VenueStreet
    city: VenueCity
    state: VenueState
    postal_code: VenuePostalCode
    country_code: Literal["US"] = "US"
    neighborhood: VenueNeighborhood | None = None


class CommunityGamePublishCreate(BaseModel):
    model_config = REQUEST_MODEL_CONFIG

    starts_at: datetime
    ends_at: datetime
    timezone: str = "America/Chicago"
    format_label: CommunityGameFormat
    game_player_group: GamePlayerGroup = "coed"
    skill_level: GameSkillLevel = "any"
    environment_type: GameEnvironmentType
    total_spots: int = Field(ge=MIN_TOTAL_SPOTS, le=MAX_TOTAL_SPOTS)
    price_per_player_cents: int = Field(ge=0, le=MAX_PRICE_PER_PLAYER_CENTS)
    venue: CommunityGameVenuePayload
    payment_methods_snapshot: list[CommunityPaymentMethodSnapshot] = Field(
        default_factory=list,
        max_length=2,
    )
    payment_instructions_snapshot: None = None
    custom_rules_text: str | None = None
    game_notes: str | None = None
    parking_notes: str | None = None
    payment_method_id: UUID | None = None
    # The publish fee review showed the host; publishing refuses another amount.
    expected_fee_cents: int = Field(ge=0)

    @model_validator(mode="after")
    def reject_duplicate_payment_methods(self) -> "CommunityGamePublishCreate":
        method_types = [method.type for method in self.payment_methods_snapshot]
        if len(method_types) != len(set(method_types)):
            raise ValueError(
                "payment_methods_snapshot must not contain duplicate types."
            )
        return self


# The publish fee due for the host's next community game (Create Game, 4.2).
class CommunityPublishFeeRead(BaseModel):
    amount_cents: int
    currency: Literal["USD"] = "USD"
    waiver_reason: Literal["none", "first_game_free", "admin_comp"]


class CommunityGamePublishRead(BaseModel):
    status: str
    game: GameRead | None = None
    attempt_id: UUID | None = None
    payment_id: UUID | None = None
    attempt_status: str | None = None
    payment_status: str | None = None
    stripe_status: str | None = None
    client_secret: str | None = None
    created_game_id: UUID | None = None
    error_message: str | None = None
