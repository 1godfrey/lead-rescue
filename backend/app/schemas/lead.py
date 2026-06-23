from pydantic import BaseModel
import uuid
from datetime import datetime
from decimal import Decimal


class LeadOut(BaseModel):
    id: uuid.UUID
    business_id: uuid.UUID
    primary_phone: str
    name: str | None
    source: str
    status: str
    service_type: str | None
    urgency: str | None
    location_text: str | None
    zip_code: str | None
    budget_signal: str | None
    qualified: bool | None
    qualification_score: Decimal | None
    ai_summary: str | None
    suggested_reply: str | None
    owner_notes: str | None
    last_contacted_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LeadPatch(BaseModel):
    status: str | None = None
    owner_notes: str | None = None
    name: str | None = None
    service_type: str | None = None
    urgency: str | None = None


class LeadCreate(BaseModel):
    primary_phone: str
    name: str | None = None
    source: str = "manual"
    service_type: str | None = None
    urgency: str | None = None
    location_text: str | None = None
    zip_code: str | None = None
    owner_notes: str | None = None
