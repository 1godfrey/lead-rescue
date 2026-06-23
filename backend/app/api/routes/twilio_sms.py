"""Twilio SMS webhook handlers."""
from __future__ import annotations
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request, Response, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.db.models.business import Business
from app.db.models.message import Message
from app.db.models.lead_ai_run import LeadAIRun
from app.db.models.twilio_event import TwilioEvent
from app.services.twilio_service import send_sms, validate_twilio_signature
from app.services.lead_service import get_or_create_lead, get_conversation, apply_ai_extraction
from app.services.notification_service import notify_owner_new_lead
from app.services import ai_service
from app.utils.twiml import build_empty_twiml

router = APIRouter(prefix="/twilio/sms", tags=["twilio-sms"])


async def _parse_form(request: Request) -> dict:
    form = await request.form()
    return dict(form)


def _check_signature(request: Request, params: dict) -> None:
    if not settings.TWILIO_VALIDATE_SIGNATURES:
        return
    sig = request.headers.get("X-Twilio-Signature", "")
    url = str(request.url)
    if not validate_twilio_signature(url, params, sig):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")


@router.post("/incoming")
async def sms_incoming(request: Request, db: Session = Depends(get_db)):
    params = await _parse_form(request)
    _check_signature(request, params)

    from_phone = params.get("From", "")
    to_phone = params.get("To", "")
    body = params.get("Body", "").strip()
    message_sid = params.get("MessageSid")

    db.add(TwilioEvent(event_type="sms_incoming", message_sid=message_sid, payload=params))

    business = db.query(Business).filter(Business.twilio_phone == to_phone).first()
    if not business:
        db.commit()
        return Response(status_code=204)

    lead, created = get_or_create_lead(db, business.id, from_phone, source="phone_call")

    db.add(Message(
        business_id=business.id,
        lead_id=lead.id,
        twilio_message_sid=message_sid,
        direction="inbound",
        from_phone=from_phone,
        to_phone=to_phone,
        body=body,
        raw_payload=params,
    ))
    lead.last_contacted_at = datetime.now(timezone.utc)
    db.flush()

    # Build conversation history and run AI
    conversation = get_conversation(db, lead.id)
    prompt = ai_service.build_extraction_prompt(
        business_name=business.name,
        niche=business.niche,
        service_area=business.service_area,
        intake_prompt=business.intake_prompt,
        conversation=conversation,
    )

    provider = ai_service.get_provider()
    try:
        extraction = provider.extract(prompt)
        apply_ai_extraction(lead, extraction)

        ai_run = LeadAIRun(
            lead_id=lead.id,
            model_name=type(provider).__name__,
            input_text=prompt,
            extracted_json=extraction.model_dump(),
            summary=extraction.summary,
            suggested_reply=extraction.suggested_owner_reply,
        )
        db.add(ai_run)

        # Send follow-up question if configured
        if business.followup_enabled and extraction.next_question:
            msg_sid = send_sms(
                to=from_phone,
                from_=to_phone,
                body=extraction.next_question,
            )
            db.add(Message(
                business_id=business.id,
                lead_id=lead.id,
                twilio_message_sid=msg_sid,
                direction="outbound",
                from_phone=to_phone,
                to_phone=from_phone,
                body=extraction.next_question,
            ))
        elif created:
            # First reply — notify owner
            notify_owner_new_lead(business, lead)

    except Exception as e:
        print(f"AI extraction failed: {e}")

    db.commit()
    return Response(status_code=204)


@router.post("/status")
async def sms_status(request: Request, db: Session = Depends(get_db)):
    params = await _parse_form(request)
    _check_signature(request, params)

    message_sid = params.get("MessageSid", "")
    status = params.get("MessageStatus", "")

    db.add(TwilioEvent(event_type="sms_status", message_sid=message_sid, payload=params))

    msg = db.query(Message).filter(Message.twilio_message_sid == message_sid).first()
    if msg:
        msg.delivery_status = status

    db.commit()
    return Response(status_code=204)
