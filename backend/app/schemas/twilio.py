from pydantic import BaseModel
from typing import Any


class AIExtraction(BaseModel):
    lead_name: str | None = None
    service_type: str = ""
    urgency: str = "unknown"
    location_text: str = ""
    zip_code: str = ""
    budget_signal: str = ""
    qualified: bool = False
    qualification_score: float = 0
    summary: str = ""
    suggested_owner_reply: str = ""
    next_question: str = ""
