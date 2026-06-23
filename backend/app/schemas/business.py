from pydantic import BaseModel
import uuid
from datetime import datetime


class BusinessOut(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    niche: str | None
    owner_name: str | None
    owner_phone: str
    owner_email: str | None
    twilio_phone: str | None
    timezone: str
    service_area: str | None
    business_hours: dict | None
    intake_prompt: str | None
    missed_call_sms_template: str | None
    followup_enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BusinessUpdate(BaseModel):
    name: str | None = None
    niche: str | None = None
    owner_name: str | None = None
    owner_phone: str | None = None
    owner_email: str | None = None
    twilio_phone: str | None = None
    timezone: str | None = None
    service_area: str | None = None
    business_hours: dict | None = None
    intake_prompt: str | None = None
    missed_call_sms_template: str | None = None
    followup_enabled: bool | None = None
