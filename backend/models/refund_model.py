import uuid
from datetime import datetime

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.database_metadata import Base


# Refunds track Stripe refund records against a payment, optionally scoped to
# a full booking, one specific participant, or a host publish fee.
class Refund(Base):
    __tablename__ = "refunds"
    __table_args__ = (
        CheckConstraint(
            (
                "refund_reason IN ("
                "'player_cancelled', 'late_cancel', 'host_cancelled', "
                "'game_cancelled', 'weather', 'admin_refund', "
                "'duplicate_payment', 'dispute_resolution', "
                "'publish_fee_refund', 'unfulfilled_booking'"
                ")"
            ),
            name="ck_refunds_refund_reason",
        ),
        CheckConstraint(
            (
                "refund_status IN ("
                "'pending', 'approved', 'processing', 'succeeded', "
                "'failed', 'cancelled'"
                ")"
            ),
            name="ck_refunds_refund_status",
        ),
        CheckConstraint(
            (
                "origin_workflow IN ("
                "'player_removal', 'official_game_cancellation', "
                "'community_publish_fee_refund', 'direct_admin_refund', "
                "'official_game_checkout', 'pending_checkout_expiration', "
                "'pending_checkout_cancellation', 'admin_game_update', "
                "'player_cancellation'"
                ")"
            ),
            name="ck_refunds_origin_workflow",
        ),
        CheckConstraint(
            "provider IN ('stripe')",
            name="ck_refunds_provider",
        ),
        CheckConstraint(
            (
                "provider_status IS NULL OR provider_status IN ("
                "'processing', 'succeeded', 'failed', 'cancelled', 'unknown'"
                ")"
            ),
            name="ck_refunds_provider_status",
        ),
        CheckConstraint(
            "currency = 'USD'",
            name="ck_refunds_currency",
        ),
        CheckConstraint(
            "amount_cents > 0",
            name="ck_refunds_amount_cents",
        ),
        CheckConstraint(
            "((current_attempt_number = 0 AND stripe_request_key IS NULL "
            "AND provider_refund_id IS NOT NULL) OR "
            "(current_attempt_number > 0 AND stripe_request_key = "
            "'refund:' || id::text || ':attempt:' || current_attempt_number::text))",
            name="ck_refunds_attempt_identity",
        ),
        CheckConstraint(
            "((automatic_mutation_blocked_reason IS NULL AND "
            "automatic_mutation_blocked_at IS NULL) OR "
            "(automatic_mutation_blocked_reason = 'historical_attempt_conflict' "
            "AND automatic_mutation_blocked_at IS NOT NULL))",
            name="ck_refunds_automatic_mutation_block",
        ),
        CheckConstraint(
            "(refund_status <> 'approved' OR approved_at IS NOT NULL)",
            name="ck_refunds_approved_requires_approved_at",
        ),
        CheckConstraint(
            "(refund_status <> 'succeeded' OR refunded_at IS NOT NULL)",
            name="ck_refunds_succeeded_requires_refunded_at",
        ),
        CheckConstraint(
            (
                "booking_id IS NOT NULL "
                "OR participant_id IS NOT NULL "
                "OR host_publish_fee_id IS NOT NULL"
            ),
            name="ck_refunds_target_required",
        ),
        Index("ix_refunds_payment_created", "payment_id", "created_at", "id"),
        Index("ix_refunds_booking_created", "booking_id", "created_at", "id"),
        Index("ix_refunds_participant_created", "participant_id", "created_at", "id"),
        Index("ix_refunds_host_publish_fee_id", "host_publish_fee_id"),
        Index("ix_refunds_refund_status_created", "refund_status", "created_at", "id"),
        Index(
            "ix_refunds_origin_workflow_created", "origin_workflow", "created_at", "id"
        ),
        Index(
            "ix_refunds_provider_status_created", "provider_status", "created_at", "id"
        ),
        Index("ix_refunds_amount_cents_id", "amount_cents", "id"),
        Index(
            "ix_refunds_last_refund_event_at",
            "last_refund_event_at",
            "id",
        ),
        Index("ix_refunds_refund_reason", "refund_reason"),
        Index("ix_refunds_requested_by_user_id", "requested_by_user_id"),
        Index("ix_refunds_approved_by_user_id", "approved_by_user_id"),
        Index("ix_refunds_provider_refund_id", "provider_refund_id"),
        Index("uq_refunds_origin_operation_key", "origin_operation_key", unique=True),
        Index(
            "uq_refunds_stripe_request_key",
            "stripe_request_key",
            unique=True,
            postgresql_where=text("stripe_request_key IS NOT NULL"),
        ),
        Index("ix_refunds_provider_charge_id", "provider_charge_id"),
        Index(
            "uq_refunds_provider_refund_id",
            "provider",
            "provider_refund_id",
            unique=True,
            postgresql_where=text("provider_refund_id IS NOT NULL"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    payment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("payments.id", ondelete="RESTRICT"),
        nullable=False,
    )
    booking_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bookings.id", ondelete="RESTRICT"),
        nullable=True,
    )
    participant_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("game_participants.id", ondelete="RESTRICT"),
        nullable=True,
    )
    host_publish_fee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("host_publish_fees.id", ondelete="RESTRICT"),
        nullable=True,
    )
    provider_refund_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    origin_operation_key: Mapped[str] = mapped_column(String(255), nullable=False)
    current_attempt_number: Mapped[int] = mapped_column(Integer, nullable=False)
    stripe_request_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    provider_attempt_started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    automatic_mutation_blocked_reason: Mapped[str | None] = mapped_column(
        String(80), nullable=True
    )
    automatic_mutation_blocked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    origin_workflow: Mapped[str] = mapped_column(
        String(80), nullable=False, server_default=text("'direct_admin_refund'")
    )
    provider: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default=text("'stripe'")
    )
    provider_status: Mapped[str | None] = mapped_column(String(30), nullable=True)
    provider_status_observed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    provider_charge_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    last_refund_event_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    amount_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(
        CHAR(3), nullable=False, server_default=text("'USD'")
    )
    refund_reason: Mapped[str] = mapped_column(String(40), nullable=False)
    refund_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'pending'")
    )
    requested_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    approved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    refunded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
