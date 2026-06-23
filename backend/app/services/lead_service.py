"""Lead creation and upsert helpers."""
from __future__ import annotations
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.db.models.lead import Lead
from app.db.models.message import Message
from app.db.models.call import Call


def get_or_create_lead(
    db: Session,
    business_id: uuid.UUID,
    primary_phone: str,
    source: str = "phone_call",
) -> tuple[Lead, bool]:
    """Return (lead, created). Upserts by business_id + primary_phone."""
    lead = (
        db.query(Lead)
        .filter(Lead.business_id == business_id, Lead.primary_phone == primary_phone)
        .first()
    )
    if lead:
        return lead, False

    lead = Lead(
        business_id=business_id,
        primary_phone=primary_phone,
        source=source,
    )
    db.add(lead)
    db.flush()
    return lead, True


def get_conversation(db: Session, lead_id: uuid.UUID) -> list[dict]:
    messages = (
        db.query(Message)
        .filter(Message.lead_id == lead_id)
        .order_by(Message.created_at)
        .all()
    )
    return [{"direction": m.direction, "body": m.body} for m in messages]


def apply_ai_extraction(lead: Lead, extraction: "AIExtraction") -> None:
    if extraction.lead_name:
        lead.name = extraction.lead_name
    if extraction.service_type:
        lead.service_type = extraction.service_type
    if extraction.urgency and extraction.urgency != "unknown":
        lead.urgency = extraction.urgency
    if extraction.location_text:
        lead.location_text = extraction.location_text
    if extraction.zip_code:
        lead.zip_code = extraction.zip_code
    if extraction.budget_signal:
        lead.budget_signal = extraction.budget_signal
    if extraction.summary:
        lead.ai_summary = extraction.summary
    if extraction.suggested_owner_reply:
        lead.suggested_reply = extraction.suggested_owner_reply
    lead.qualified = extraction.qualified
    lead.qualification_score = extraction.qualification_score
    lead.updated_at = datetime.now(timezone.utc)
