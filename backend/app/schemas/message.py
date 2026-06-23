from pydantic import BaseModel
import uuid
from datetime import datetime


class MessageOut(BaseModel):
    id: uuid.UUID
    lead_id: uuid.UUID
    direction: str
    channel: str
    from_phone: str
    to_phone: str
    body: str
    delivery_status: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SendMessageRequest(BaseModel):
    body: str
