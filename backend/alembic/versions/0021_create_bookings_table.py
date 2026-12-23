"""create bookings table"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0021_bookings"
down_revision = "0020_venue_images"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "bookings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("game_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("buyer_user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "booking_status",
            sa.String(length=30),
            nullable=False,
            server_default=sa.text("'pending_payment'"),
        ),
        sa.Column(
            "payment_status",
            sa.String(length=30),
            nullable=False,
            server_default=sa.text("'unpaid'"),
        ),
        sa.Column(
            "reservation_status",
            sa.String(length=30),
            nullable=False,
            server_default=sa.text("'held'"),
        ),
        sa.Column("participant_count", sa.Integer(), nullable=False),
        sa.Column("subtotal_cents", sa.Integer(), nullable=False),
        sa.Column(
            "platform_fee_cents",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column(
            "discount_cents", sa.Integer(), nullable=False, server_default=sa.text("0")
        ),
        sa.Column("total_cents", sa.Integer(), nullable=False),
        sa.Column(
            "currency",
            sa.CHAR(length=3),
            nullable=False,
            server_default=sa.text("'USD'"),
        ),
        sa.Column("price_per_player_snapshot_cents", sa.Integer(), nullable=False),
        sa.Column(
            "platform_fee_snapshot_cents",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
        sa.Column("booked_at", sa.DateTime(timezone=True)),
        sa.Column("cancelled_at", sa.DateTime(timezone=True)),
        sa.Column("cancelled_by_user_id", postgresql.UUID(as_uuid=True)),
        sa.Column("cancel_reason", sa.Text()),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "booking_status IN ('pending_payment', 'confirmed', 'waitlisted', 'partially_cancelled', 'cancelled', 'expired', 'failed', 'capacity_conflict')",
            name="ck_bookings_booking_status",
        ),
        sa.CheckConstraint(
            "(booking_status <> 'cancelled' OR cancelled_at IS NOT NULL)",
            name="ck_bookings_cancelled_requires_cancelled_at",
        ),
        sa.CheckConstraint(
            "(booking_status <> 'confirmed' OR booked_at IS NOT NULL)",
            name="ck_bookings_confirmed_requires_booked_at",
        ),
        sa.CheckConstraint(
            "reservation_status IN ('not_required', 'held', 'confirmed', 'released', 'capacity_conflict')",
            name="ck_bookings_reservation_status",
        ),
        sa.CheckConstraint(
            "(booking_status = 'pending_payment' AND reservation_status = 'held' AND expires_at IS NOT NULL) OR (booking_status IN ('confirmed', 'partially_cancelled') AND reservation_status = 'confirmed' AND expires_at IS NULL) OR (booking_status = 'waitlisted' AND reservation_status = 'not_required' AND expires_at IS NULL) OR (booking_status IN ('expired', 'failed') AND reservation_status = 'released' AND expires_at IS NULL) OR (booking_status = 'capacity_conflict' AND reservation_status = 'capacity_conflict' AND expires_at IS NULL) OR (booking_status = 'cancelled' AND reservation_status IN ('released', 'not_required') AND expires_at IS NULL)",
            name="ck_bookings_reservation_lifecycle",
        ),
        sa.CheckConstraint(
            "reservation_status <> 'held' OR payment_status NOT IN ('partially_refunded', 'refunded', 'credit_restored')",
            name="ck_bookings_held_financial_summary",
        ),
        sa.CheckConstraint("currency = 'USD'", name="ck_bookings_currency"),
        sa.CheckConstraint("discount_cents >= 0", name="ck_bookings_discount_cents"),
        sa.CheckConstraint(
            "participant_count > 0", name="ck_bookings_participant_count"
        ),
        sa.CheckConstraint(
            "payment_status IN ('not_required', 'unpaid', 'requires_action', 'processing', 'paid', 'failed', 'partially_refunded', 'refunded', 'credit_restored', 'disputed')",
            name="ck_bookings_payment_status",
        ),
        sa.CheckConstraint(
            "platform_fee_cents >= 0", name="ck_bookings_platform_fee_cents"
        ),
        sa.CheckConstraint(
            "platform_fee_snapshot_cents >= 0",
            name="ck_bookings_platform_fee_snapshot_cents",
        ),
        sa.CheckConstraint(
            "price_per_player_snapshot_cents >= 0",
            name="ck_bookings_price_per_player_snapshot_cents",
        ),
        sa.CheckConstraint("subtotal_cents >= 0", name="ck_bookings_subtotal_cents"),
        sa.CheckConstraint("total_cents >= 0", name="ck_bookings_total_cents"),
        sa.CheckConstraint(
            "total_cents = subtotal_cents + platform_fee_cents - discount_cents",
            name="ck_bookings_total_cents_formula",
        ),
        sa.ForeignKeyConstraint(["buyer_user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["cancelled_by_user_id"], ["users.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(["game_id"], ["games.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "game_id", name="uq_bookings_id_game_id"),
    )
    op.create_index(
        "ix_bookings_booking_status", "bookings", ["booking_status"], unique=False
    )
    op.create_index(
        "ix_bookings_buyer_user_id", "bookings", ["buyer_user_id"], unique=False
    )
    op.create_index(
        "ix_bookings_buyer_user_id_booking_status",
        "bookings",
        ["buyer_user_id", "booking_status"],
        unique=False,
    )
    op.create_index(
        "ix_bookings_game_created",
        "bookings",
        ["game_id", "created_at", "id"],
        unique=False,
    )
    op.create_index(
        "ix_bookings_game_id_booking_status",
        "bookings",
        ["game_id", "booking_status"],
        unique=False,
    )
    op.create_index(
        "ix_bookings_game_status_expires_payment",
        "bookings",
        ["game_id", "booking_status", "expires_at", "payment_status"],
        unique=False,
    )
    op.create_index(
        "ix_bookings_payment_status", "bookings", ["payment_status"], unique=False
    )


def downgrade() -> None:
    op.drop_table("bookings")
