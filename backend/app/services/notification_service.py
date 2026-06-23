"""Notify the business owner about new leads."""
from __future__ import annotations
from app.db.models.business import Business
from app.db.models.lead import Lead
from app.services.twilio_service import send_sms


def notify_owner_new_lead(business: Business, lead: Lead) -> None:
    if not business.owner_phone:
        return

    urgency_label = (lead.urgency or "unknown").upper()
    body = (
        f"New lead for {business.name}\n"
        f"Service: {lead.service_type or 'unknown'}\n"
        f"Urgency: {urgency_label}\n"
        f"Caller: {lead.primary_phone}\n"
    )
    if lead.ai_summary:
        body += f"Summary: {lead.ai_summary}\n"

    send_sms(
        to=business.owner_phone,
        from_=business.twilio_phone or "",
        body=body[:1600],
    )
