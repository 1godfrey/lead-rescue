from pydantic import BaseModel
import uuid
from datetime import datetime


class CallOut(BaseModel):
    id: uuid.UUID
    business_id: uuid.UUID
    lead_id: uuid.UUID | None
    twilio_call_sid: str
    from_phone: str
    to_phone: str
    direction: str
    status: str
    dial_call_status: str | None
    started_at: datetime | None
    ended_at: datetime | None
    duration_seconds: int | None
    was_answered: bool | None
    missed_call_recovery_triggered: bool
    created_at: datetime

    model_config = {"from_attributes": True}
