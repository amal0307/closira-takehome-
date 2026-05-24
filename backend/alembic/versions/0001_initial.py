"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-05-23 10:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    channel_enum = sa.Enum("whatsapp", "email", "call", name="channel")
    status_enum = sa.Enum(
        "new", "processing", "qualified", "escalated", "resolved", name="status"
    )
    direction_enum = sa.Enum("inbound", "outbound", name="messagedirection")
    sender_enum = sa.Enum("customer", "ai", "agent", name="messagesender")
    followup_status_enum = sa.Enum(
        "pending", "sent", "cancelled", name="followupstatus"
    )

    op.create_table(
        "enquiries",
        sa.Column("id", sa.String(40), primary_key=True),
        sa.Column("tenant_id", sa.String(64), nullable=False),
        sa.Column("customer_name", sa.String(200), nullable=False),
        sa.Column("channel", channel_enum, nullable=False),
        sa.Column("initial_message", sa.Text, nullable=False),
        sa.Column("status", status_enum, nullable=False, server_default="new"),
        sa.Column("matched_sop_key", sa.String(64), nullable=True),
        sa.Column("matched_sop_label", sa.String(200), nullable=True),
        sa.Column("suggested_response", sa.Text, nullable=True),
        sa.Column("escalation_reason", sa.Text, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_enquiries_tenant_id", "enquiries", ["tenant_id"])

    op.create_table(
        "conversation_messages",
        sa.Column("id", sa.String(40), primary_key=True),
        sa.Column(
            "enquiry_id",
            sa.String(40),
            sa.ForeignKey("enquiries.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("direction", direction_enum, nullable=False),
        sa.Column("sender", sender_enum, nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_conversation_messages_enquiry_id",
        "conversation_messages",
        ["enquiry_id"],
    )

    op.create_table(
        "status_events",
        sa.Column("id", sa.String(40), primary_key=True),
        sa.Column(
            "enquiry_id",
            sa.String(40),
            sa.ForeignKey("enquiries.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(64), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("meta", sa.JSON, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_status_events_enquiry_id", "status_events", ["enquiry_id"])

    op.create_table(
        "follow_ups",
        sa.Column("id", sa.String(40), primary_key=True),
        sa.Column(
            "enquiry_id",
            sa.String(40),
            sa.ForeignKey("enquiries.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("scheduled_for", sa.DateTime(timezone=True), nullable=False),
        sa.Column("message_template", sa.Text, nullable=True),
        sa.Column(
            "status",
            followup_status_enum,
            nullable=False,
            server_default="pending",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_follow_ups_enquiry_id", "follow_ups", ["enquiry_id"])


def downgrade() -> None:
    op.drop_index("ix_follow_ups_enquiry_id", table_name="follow_ups")
    op.drop_table("follow_ups")
    op.drop_index("ix_status_events_enquiry_id", table_name="status_events")
    op.drop_table("status_events")
    op.drop_index(
        "ix_conversation_messages_enquiry_id", table_name="conversation_messages"
    )
    op.drop_table("conversation_messages")
    op.drop_index("ix_enquiries_tenant_id", table_name="enquiries")
    op.drop_table("enquiries")

    sa.Enum(name="followupstatus").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="messagesender").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="messagedirection").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="channel").drop(op.get_bind(), checkfirst=True)