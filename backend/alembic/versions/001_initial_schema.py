"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-22

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "businesses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(255), unique=True, nullable=False),
        sa.Column("niche", sa.String(255)),
        sa.Column("owner_name", sa.String(255)),
        sa.Column("owner_phone", sa.String(20), nullable=False),
        sa.Column("owner_email", sa.String(255)),
        sa.Column("twilio_phone", sa.String(20), unique=True),
        sa.Column("timezone", sa.String(100), server_default="America/Chicago"),
        sa.Column("service_area", sa.Text()),
        sa.Column("business_hours", postgresql.JSONB()),
        sa.Column("intake_prompt", sa.Text()),
        sa.Column("missed_call_sms_template", sa.Text()),
        sa.Column("followup_enabled", sa.Boolean(), server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id")),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255)),
        sa.Column("role", sa.String(50), server_default="owner"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "leads",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=False),
        sa.Column("primary_phone", sa.String(20), nullable=False),
        sa.Column("name", sa.String(255)),
        sa.Column("source", sa.String(50), server_default="phone_call"),
        sa.Column("status", sa.String(50), server_default="new"),
        sa.Column("service_type", sa.String(255)),
        sa.Column("urgency", sa.String(50)),
        sa.Column("location_text", sa.Text()),
        sa.Column("zip_code", sa.String(10)),
        sa.Column("budget_signal", sa.String(255)),
        sa.Column("qualified", sa.Boolean()),
        sa.Column("qualification_score", sa.Numeric(5, 2)),
        sa.Column("ai_summary", sa.Text()),
        sa.Column("suggested_reply", sa.Text()),
        sa.Column("owner_notes", sa.Text()),
        sa.Column("last_contacted_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "calls",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("leads.id")),
        sa.Column("twilio_call_sid", sa.String(100), unique=True, nullable=False),
        sa.Column("from_phone", sa.String(20), nullable=False),
        sa.Column("to_phone", sa.String(20), nullable=False),
        sa.Column("direction", sa.String(20), server_default="inbound"),
        sa.Column("status", sa.String(50), nullable=False),
        sa.Column("dial_call_status", sa.String(50)),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("ended_at", sa.DateTime(timezone=True)),
        sa.Column("duration_seconds", sa.Integer()),
        sa.Column("was_answered", sa.Boolean()),
        sa.Column("missed_call_recovery_triggered", sa.Boolean(), server_default="false"),
        sa.Column("raw_payload", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("leads.id"), nullable=False),
        sa.Column("call_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("calls.id")),
        sa.Column("twilio_message_sid", sa.String(100), unique=True),
        sa.Column("direction", sa.String(20), nullable=False),
        sa.Column("channel", sa.String(20), server_default="sms"),
        sa.Column("from_phone", sa.String(20), nullable=False),
        sa.Column("to_phone", sa.String(20), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("delivery_status", sa.String(50)),
        sa.Column("raw_payload", postgresql.JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "lead_ai_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("leads.id"), nullable=False),
        sa.Column("model_name", sa.String(100)),
        sa.Column("input_text", sa.Text()),
        sa.Column("extracted_json", postgresql.JSONB()),
        sa.Column("summary", sa.Text()),
        sa.Column("suggested_reply", sa.Text()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "twilio_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id")),
        sa.Column("event_type", sa.String(100), nullable=False),
        sa.Column("call_sid", sa.String(100)),
        sa.Column("message_sid", sa.String(100)),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # Indexes
    op.create_index("ix_leads_business_phone", "leads", ["business_id", "primary_phone"])
    op.create_index("ix_calls_business_id", "calls", ["business_id"])
    op.create_index("ix_messages_lead_id", "messages", ["lead_id"])


def downgrade() -> None:
    op.drop_table("twilio_events")
    op.drop_table("lead_ai_runs")
    op.drop_table("messages")
    op.drop_table("calls")
    op.drop_table("leads")
    op.drop_table("users")
    op.drop_table("businesses")
