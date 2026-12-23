import uuid
from datetime import datetime

from sqlalchemy import (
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


# This table tracks users waiting for game spots and the short promotion window
# when a spot opens before the waitlist entry reaches a final lifecycle state.
class WaitlistEntry(Base):
    __tablename__ = "waitlist_entries"
    __table_args__ = (
        CheckConstraint(
            (
                "waitlist_status IN ("
                "'active', 'promoted', 'accepted', 'declined', 'expired', "
                "'cancelled', 'removed', 'payment_processing', 'payment_failed'"
                ")"
            ),
            name="ck_waitlist_entries_waitlist_status",
        ),
        CheckConstraint(
            "party_size > 0",
            name="ck_waitlist_entries_party_size",
        ),
        CheckConstraint(
            "position > 0",
            name="ck_waitlist_entries_position",
        ),
        CheckConstraint(
            "(waitlist_status <> 'promoted' OR promoted_at IS NOT NULL)",
            name="ck_waitlist_entries_promoted_requires_promoted_at",
        ),
        CheckConstraint(
            "(waitlist_status <> 'promoted' OR promotion_expires_at IS NOT NULL)",
            name="ck_waitlist_entries_promoted_requires_promotion_expires_at",
        ),
        CheckConstraint(
            "(waitlist_status <> 'cancelled' OR cancelled_at IS NOT NULL)",
            name="ck_waitlist_entries_cancelled_requires_cancelled_at",
        ),
        CheckConstraint(
            "(waitlist_status <> 'expired' OR expired_at IS NOT NULL)",
            name="ck_waitlist_entries_expired_requires_expired_at",
        ),
        CheckConstraint(
            "(authorized_amount_cents IS NULL OR authorized_amount_cents >= 0)",
            name="ck_waitlist_entries_authorized_amount_non_negative",
        ),
        Index(
            "ix_waitlist_entries_game_position",
            "game_id",
            "position",
            "joined_at",
            "created_at",
            "id",
        ),
        Index("ix_waitlist_entries_user_id", "user_id"),
        Index("ix_waitlist_entries_waitlist_status", "waitlist_status"),
        Index(
            "ix_waitlist_entries_game_id_waitlist_status_position",
            "game_id",
            "waitlist_status",
            "position",
        ),
        Index(
            "ix_waitlist_entries_user_id_waitlist_status",
            "user_id",
            "waitlist_status",
        ),
        Index(
            "ix_waitlist_entries_game_user_status",
            "game_id",
            "user_id",
            "waitlist_status",
        ),
        Index(
            "ux_waitlist_entries_active_user_per_game",
            "game_id",
            "user_id",
            unique=True,
            postgresql_where=text(
                "waitlist_status IN ('active', 'payment_processing')"
            ),
        ),
        Index(
            "ux_waitlist_entries_active_position_per_game",
            "game_id",
            "position",
            unique=True,
            postgresql_where=text("waitlist_status = 'active'"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    game_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("games.id", ondelete="RESTRICT"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    party_size: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("1")
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    waitlist_status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'active'")
    )
    promoted_booking_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("bookings.id", ondelete="SET NULL"),
        nullable=True,
    )
    promotion_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    auto_charge_consent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    auto_charge_consent_version: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    authorized_payment_method_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("user_payment_methods.id", ondelete="SET NULL"),
        nullable=True,
    )
    authorized_stripe_payment_method_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    authorized_payment_method_brand: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    authorized_payment_method_last4: Mapped[str | None] = mapped_column(
        String(4), nullable=True
    )
    authorized_amount_cents: Mapped[int | None] = mapped_column(Integer, nullable=True)
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    promoted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    expired_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
