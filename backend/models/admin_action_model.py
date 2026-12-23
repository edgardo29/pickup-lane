import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.database_metadata import Base


# Admin actions store audit rows for important admin/support actions across the
# app. Target columns are typed audit pointers; service policy validates them
# when actions are recorded.
class AdminAction(Base):
    __tablename__ = "admin_actions"
    __table_args__ = (
        CheckConstraint(
            (
                "action_type IN ("
                "'cancel_game', 'refund_booking', 'create_refund', "
                "'update_refund', 'mark_no_show', "
                "'create_payment', 'update_payment', "
                "'reverse_no_show', 'suspend_user', 'unsuspend_user', "
                "'restrict_hosting', 'restore_hosting', 'approve_venue', "
                "'delete_user', "
                "'reject_venue', 'create_venue_image', 'update_venue_image', "
                "'remove_venue_image', 'mark_chat_message_reviewed', "
                "'remove_chat_message', 'restore_chat_message', "
                "'update_game', 'create_game_chat', 'update_game_chat', "
                "'update_booking', "
                "'update_participant', 'issue_credit', 'reverse_credit', "
                "'create_financial_outcome', 'apply_financial_outcome', "
                "'resolve_manual_review', "
                "'create_official_game', 'update_official_game', "
                "'assign_official_host', 'remove_official_host', "
                "'admin_add_player', 'admin_remove_player', 'close_game_change_removal_request', 'waive_payment', "
                "'remove_sub_post', 'hide_unsafe_community_payment_text', "
                "'hide_need_sub_post', 'restore_need_sub_post', "
                "'hide_community_game', 'restore_community_game', "
                "'pause_community_game_joining', "
                "'resume_community_game_joining', "
                "'admin_cancel_community_game', "
                "'restore_community_payment_text', "
                "'create_notification', 'update_notification', "
                "'publish_platform_notice', 'cancel_platform_notice', "
                "'user_role_changed', 'append_audit_note', "
                "'resolve_support_flag', 'resolve_money_issue', "
                "'retry_money_issue_credit', "
                "'reconcile_refund', "
                "'create_review_case', 'close_review_case', "
                "'add_review_case_note', "
                "'read_game_chat_moderation', "
                "'reveal_game_chat_message_content', "
                "'read_need_sub_chat_moderation', "
                "'reveal_need_sub_chat_message_content', "
                "'read_review_case_sensitive_detail', "
                "'read_admin_money_financial_outcome_detail', "
                "'read_admin_money_user_detail', "
                "'read_admin_money_issue_detail', "
                "'read_admin_money_credit_detail', "
                "'read_admin_money_payment_detail', "
                "'read_admin_money_refund_detail', "
                "'read_admin_money_refund_events', "
                "'read_admin_money_issue_list_item', "
                "'read_admin_money_credit_list_item', "
                "'read_admin_money_payment_list_item', "
                "'read_admin_money_refund_list_item', "
                "'read_admin_official_game_money', "
                "'read_admin_official_game_bookings', "
                "'read_admin_official_game_waitlist', "
                "'read_admin_official_game_cancel_preview', "
                "'read_admin_official_game_remove_preview', "
                "'read_admin_community_game_payment_detail', "
                "'read_staff_payment_detail', "
                "'read_staff_refund_detail', "
                "'read_staff_payment_list_item', "
                "'read_staff_refund_list_item', "
                "'read_staff_game_credit_list_item', "
                "'read_staff_booking_detail', "
                "'read_staff_booking_list_item', "
                "'read_staff_waitlist_entry_detail', "
                "'read_staff_waitlist_entry_list_item', "
                "'read_staff_host_publish_fee_detail', "
                "'read_staff_host_publish_fee_list_item', "
                "'read_staff_checkout_status', "
                "'read_staff_hidden_community_payment_detail', "
                "'read_staff_hidden_community_payment_list', "
                "'create_community_game_detail', "
                "'update_community_game_detail', 'delete_game', "
                "'delete_venue', 'update_payment_event'"
                ")"
            ),
            name="ck_admin_actions_action_type",
        ),
        CheckConstraint(
            "outcome IN ('succeeded', 'failed', 'pending')",
            name="ck_admin_actions_outcome",
        ),
        CheckConstraint(
            (
                "target_user_id IS NOT NULL "
                "OR target_game_id IS NOT NULL "
                "OR target_booking_id IS NOT NULL "
                "OR target_participant_id IS NOT NULL "
                "OR target_payment_id IS NOT NULL "
                "OR target_payment_event_id IS NOT NULL "
                "OR target_refund_id IS NOT NULL "
                "OR target_game_credit_id IS NOT NULL "
                "OR target_credit_usage_id IS NOT NULL "
                "OR target_venue_id IS NOT NULL "
                "OR target_venue_image_id IS NOT NULL "
                "OR target_message_id IS NOT NULL "
                "OR target_sub_post_id IS NOT NULL "
                "OR target_sub_post_request_id IS NOT NULL "
                "OR target_sub_post_position_id IS NOT NULL "
                "OR target_sub_chat_message_id IS NOT NULL "
                "OR target_notification_id IS NOT NULL "
                "OR target_platform_notice_id IS NOT NULL "
                "OR target_admin_action_id IS NOT NULL "
                "OR target_support_flag_id IS NOT NULL "
                "OR target_money_issue_id IS NOT NULL "
                "OR target_review_case_id IS NOT NULL "
                "OR target_financial_outcome_id IS NOT NULL "
                "OR target_host_publish_fee_id IS NOT NULL "
                "OR target_host_publish_entitlement_id IS NOT NULL"
                " OR target_waitlist_entry_id IS NOT NULL"
            ),
            name="ck_admin_actions_target_required",
        ),
        Index("ix_admin_actions_admin_user_id", "admin_user_id"),
        Index("ix_admin_actions_action_type", "action_type"),
        Index("ix_admin_actions_correlation_id", "correlation_id"),
        Index(
            "ix_admin_actions_log_created_id",
            text("created_at DESC"),
            text("id DESC"),
        ),
        Index("ix_admin_actions_target_user_id", "target_user_id"),
        Index("ix_admin_actions_target_game_id", "target_game_id"),
        Index("ix_admin_actions_target_booking_id", "target_booking_id"),
        Index("ix_admin_actions_target_participant_id", "target_participant_id"),
        Index("ix_admin_actions_target_payment_id", "target_payment_id"),
        Index(
            "ix_admin_actions_target_payment_event_id",
            "target_payment_event_id",
        ),
        Index("ix_admin_actions_target_refund_id", "target_refund_id"),
        Index("ix_admin_actions_target_game_credit_id", "target_game_credit_id"),
        Index("ix_admin_actions_target_credit_usage_id", "target_credit_usage_id"),
        Index("ix_admin_actions_target_venue_id", "target_venue_id"),
        Index("ix_admin_actions_target_venue_image_id", "target_venue_image_id"),
        Index("ix_admin_actions_target_message_id", "target_message_id"),
        Index("ix_admin_actions_target_sub_post_id", "target_sub_post_id"),
        Index(
            "ix_admin_actions_target_sub_post_request_id",
            "target_sub_post_request_id",
        ),
        Index(
            "ix_admin_actions_target_sub_post_position_id",
            "target_sub_post_position_id",
        ),
        Index(
            "ix_admin_actions_target_sub_chat_message_id",
            "target_sub_chat_message_id",
        ),
        Index("ix_admin_actions_target_notification_id", "target_notification_id"),
        Index(
            "ix_admin_actions_target_platform_notice_id",
            "target_platform_notice_id",
        ),
        Index("ix_admin_actions_target_admin_action_id", "target_admin_action_id"),
        Index("ix_admin_actions_target_support_flag_id", "target_support_flag_id"),
        Index("ix_admin_actions_target_money_issue_id", "target_money_issue_id"),
        Index("ix_admin_actions_target_review_case_id", "target_review_case_id"),
        Index(
            "ix_admin_actions_target_financial_outcome_id",
            "target_financial_outcome_id",
        ),
        Index(
            "ix_admin_actions_target_host_publish_fee_id",
            "target_host_publish_fee_id",
        ),
        Index(
            "ix_admin_actions_target_host_publish_entitlement_id",
            "target_host_publish_entitlement_id",
        ),
        Index("ix_admin_actions_target_waitlist_entry_id", "target_waitlist_entry_id"),
        Index("ix_admin_actions_idempotency_key", "idempotency_key"),
        Index(
            "uq_admin_actions_audit_note_idempotency",
            "admin_user_id",
            "target_admin_action_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'append_audit_note' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_suspend_user_idempotency",
            "admin_user_id",
            "target_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'suspend_user' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_unsuspend_user_idempotency",
            "admin_user_id",
            "target_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'unsuspend_user' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_restrict_hosting_idempotency",
            "admin_user_id",
            "target_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'restrict_hosting' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_restore_hosting_idempotency",
            "admin_user_id",
            "target_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'restore_hosting' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_user_role_changed_idempotency",
            "admin_user_id",
            "target_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'user_role_changed' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_delete_user_idempotency",
            "admin_user_id",
            "target_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'delete_user' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_create_financial_outcome_idempotency",
            "admin_user_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'create_financial_outcome' "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_resolve_manual_review_idempotency",
            "admin_user_id",
            "target_financial_outcome_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'resolve_manual_review' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_review_case_idempotency",
            "admin_user_id",
            "target_review_case_id",
            "action_type",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type IN ("
                "'create_review_case', 'close_review_case', "
                "'add_review_case_note'"
                ") AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_money_issue_idempotency",
            "admin_user_id",
            "target_money_issue_id",
            "action_type",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type IN ("
                "'resolve_money_issue', 'retry_money_issue_credit'"
                ") AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_reconcile_refund_idempotency",
            "admin_user_id",
            "target_refund_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'reconcile_refund' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_update_refund_idempotency",
            "admin_user_id",
            "target_refund_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'update_refund' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_hide_unsafe_community_payment_text_idempotency",
            "admin_user_id",
            "target_game_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'hide_unsafe_community_payment_text' "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_community_game_enforcement_idempotency",
            "admin_user_id",
            "target_game_id",
            "action_type",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type IN ("
                "'hide_community_game', 'restore_community_game', "
                "'pause_community_game_joining', "
                "'resume_community_game_joining', "
                "'admin_cancel_community_game', "
                "'restore_community_payment_text'"
                ") AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_remove_sub_post_idempotency",
            "admin_user_id",
            "target_sub_post_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'remove_sub_post' AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_need_sub_enforcement_idempotency",
            "admin_user_id",
            "target_sub_post_id",
            "action_type",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type IN ('hide_need_sub_post', 'restore_need_sub_post') "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_mark_reviewed_chat_message_idempotency",
            "admin_user_id",
            "target_message_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'mark_chat_message_reviewed' "
                "AND target_message_id IS NOT NULL "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_remove_chat_message_idempotency",
            "admin_user_id",
            "target_message_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'remove_chat_message' "
                "AND target_message_id IS NOT NULL "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_restore_chat_message_idempotency",
            "admin_user_id",
            "target_message_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'restore_chat_message' "
                "AND target_message_id IS NOT NULL "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_mark_reviewed_sub_chat_message_idempotency",
            "admin_user_id",
            "target_sub_chat_message_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'mark_chat_message_reviewed' "
                "AND target_sub_chat_message_id IS NOT NULL "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_remove_sub_chat_message_idempotency",
            "admin_user_id",
            "target_sub_chat_message_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'remove_chat_message' "
                "AND target_sub_chat_message_id IS NOT NULL "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "uq_admin_actions_restore_sub_chat_message_idempotency",
            "admin_user_id",
            "target_sub_chat_message_id",
            "idempotency_key",
            unique=True,
            postgresql_where=text(
                "action_type = 'restore_chat_message' "
                "AND target_sub_chat_message_id IS NOT NULL "
                "AND idempotency_key IS NOT NULL"
            ),
        ),
        Index(
            "ix_admin_actions_log_admin_created_id",
            "admin_user_id",
            text("created_at DESC"),
            text("id DESC"),
        ),
        Index(
            "ix_admin_actions_log_action_created_id",
            "action_type",
            text("created_at DESC"),
            text("id DESC"),
        ),
        Index(
            "ix_admin_actions_log_admin_action_created_id",
            "admin_user_id",
            "action_type",
            text("created_at DESC"),
            text("id DESC"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)

    admin_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    action_type: Mapped[str] = mapped_column(String(60), nullable=False)

    outcome: Mapped[str] = mapped_column(String(20), nullable=False)

    correlation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )

    target_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_game_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_booking_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_participant_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_payment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_payment_event_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_refund_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_game_credit_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_credit_usage_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_venue_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_venue_image_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_message_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_sub_post_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_sub_post_request_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_sub_post_position_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_sub_chat_message_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_notification_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_platform_notice_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_admin_action_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("admin_actions.id", ondelete="RESTRICT"),
        nullable=True,
    )

    target_support_flag_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_money_issue_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_review_case_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_financial_outcome_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_host_publish_fee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_host_publish_entitlement_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    target_waitlist_entry_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    metadata_: Mapped[dict | None] = mapped_column(
        "metadata",
        JSONB,
        nullable=True,
    )

    idempotency_key: Mapped[str | None] = mapped_column(String(160), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
