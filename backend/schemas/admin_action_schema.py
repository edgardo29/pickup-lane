from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

REQUEST_MODEL_CONFIG = ConfigDict(extra="forbid")


# AdminActionCreate defines the fields allowed when recording an admin/support
# audit action.
class AdminActionCreate(BaseModel):
    model_config = REQUEST_MODEL_CONFIG

    action_type: str
    target_user_id: UUID | None = None
    target_game_id: UUID | None = None
    target_booking_id: UUID | None = None
    target_participant_id: UUID | None = None
    target_payment_id: UUID | None = None
    target_payment_event_id: UUID | None = None
    target_refund_id: UUID | None = None
    target_game_credit_id: UUID | None = None
    target_credit_usage_id: UUID | None = None
    target_venue_id: UUID | None = None
    target_venue_image_id: UUID | None = None
    target_message_id: UUID | None = None
    target_sub_post_id: UUID | None = None
    target_sub_post_request_id: UUID | None = None
    target_sub_post_position_id: UUID | None = None
    target_sub_chat_message_id: UUID | None = None
    target_notification_id: UUID | None = None
    target_platform_notice_id: UUID | None = None
    target_admin_action_id: UUID | None = None
    target_support_flag_id: UUID | None = None
    target_money_issue_id: UUID | None = None
    target_review_case_id: UUID | None = None
    target_financial_outcome_id: UUID | None = None
    target_host_publish_fee_id: UUID | None = None
    target_host_publish_entitlement_id: UUID | None = None
    target_waitlist_entry_id: UUID | None = None
    reason: str | None = None
    metadata: dict[str, Any] | None = None
    idempotency_key: str | None = None


# AdminActionRead defines the admin action payload returned by the API.
class AdminActionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    admin_user_id: UUID
    admin_user_display_name: str | None = None
    admin_user_email: str | None = None
    action_type: str
    outcome: str
    correlation_id: UUID
    target_user_id: UUID | None
    target_user_display_name: str | None = None
    target_user_email: str | None = None
    target_game_id: UUID | None
    target_booking_id: UUID | None
    target_participant_id: UUID | None
    target_payment_id: UUID | None
    target_payment_event_id: UUID | None
    target_refund_id: UUID | None
    target_game_credit_id: UUID | None
    target_credit_usage_id: UUID | None
    target_venue_id: UUID | None
    target_venue_image_id: UUID | None
    target_message_id: UUID | None
    target_sub_post_id: UUID | None
    target_sub_post_request_id: UUID | None
    target_sub_post_position_id: UUID | None
    target_sub_chat_message_id: UUID | None
    target_notification_id: UUID | None
    target_platform_notice_id: UUID | None
    target_admin_action_id: UUID | None
    target_support_flag_id: UUID | None
    target_money_issue_id: UUID | None
    target_review_case_id: UUID | None
    target_financial_outcome_id: UUID | None
    target_host_publish_fee_id: UUID | None
    target_host_publish_entitlement_id: UUID | None
    target_waitlist_entry_id: UUID | None
    reason: str | None
    metadata: dict[str, Any] | None = Field(
        validation_alias="metadata_",
        serialization_alias="metadata",
    )
    idempotency_key: str | None
    created_at: datetime


class AdminActionTargetDetailRead(BaseModel):
    target_field: str
    target_type: str
    target_type_label: str
    target_id: UUID
    label: str
    destination_path: str | None = None
    is_primary: bool = False


class AdminActionTargetSummaryRead(BaseModel):
    target_type_label: str
    label: str
    destination_path: str | None = None


class AdminActionDetailRead(BaseModel):
    id: UUID
    action_type: str
    action_label: str
    admin_label: str
    admin_email: str | None = None
    created_at: datetime
    reason: str | None = None
    primary_target: AdminActionTargetSummaryRead | None = None


class AdminActionNoteCreate(BaseModel):
    model_config = REQUEST_MODEL_CONFIG

    note: str
    idempotency_key: str | None = None


class AdminActionLogActionTypeOptionRead(BaseModel):
    action_type: str
    label: str


class AdminActionLogTargetSummaryRead(BaseModel):
    target_field: str
    target_type: str
    target_type_label: str
    target_id: UUID
    label: str
    destination_path: str | None = None


class AdminActionLogItemRead(BaseModel):
    id: UUID
    action_label: str
    admin_label: str
    target_label: str
    reason_preview: str | None = None
    created_at: datetime


class AdminActionLogListRead(BaseModel):
    actions: list[AdminActionLogItemRead]
    action_type_options: list[AdminActionLogActionTypeOptionRead]
    limit: int = 50
    next_cursor: str | None = None
    has_more: bool = False


class AdminActionLogAdminRead(BaseModel):
    id: UUID
    label: str
    email: str | None = None
    is_former: bool


class AdminActionLogAdminListRead(BaseModel):
    admins: list[AdminActionLogAdminRead]
