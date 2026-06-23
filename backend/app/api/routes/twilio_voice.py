"""Twilio voice webhook handlers."""
from __future__ import annotations
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request, Response, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.db.models.business import Business
from app.db.models.call import Call
from app.db.models.message import Message
from app.db.models.twilio_event import TwilioEvent
from app.services.twilio_service import send_sms, validate_twilio_signature
from app.services.lead_service import get_or_create_lead
from app.services.notification_service import notify_owner_new_lead
from app.utils.twiml import build_dial_twiml, build_empty_twiml

router = APIRouter(prefix="/twilio/voice", tags=["twilio-voice"])

MISSED_STATUSES = {"no-answer", "busy", "failed", "canceled"}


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
async def voice_incoming(request: Request, db: Session = Depends(get_db)):
    params = await _parse_form(request)
    _check_signature(request, params)

    call_sid = params.get("CallSid", "")
    from_phone = params.get("From", "")
    to_phone = params.get("To", "")
    call_status = params.get("CallStatus", "ringing")

    # Store raw event
    db.add(TwilioEvent(event_type="voice_incoming", call_sid=call_sid, payload=params))

    business = db.query(Business).filter(Business.twilio_phone == to_phone).first()
    if not business:
        db.commit()
        return PlainTextResponse(build_empty_twiml(), media_type="application/xml")

    # Create call record
    call = Call(
        business_id=business.id,
        twilio_call_sid=call_sid,
        from_phone=from_phone,
        to_phone=to_phone,
        status=call_status,
        started_at=datetime.now(timezone.utc),
        raw_payload=params,
    )
    db.add(call)
    db.commit()

    dial_action_url = f"{settings.PUBLIC_BASE_URL}/api/twilio/voice/dial-action"
    twiml = build_dial_twiml(business.owner_phone, dial_action_url)
    return PlainTextResponse(twiml, media_type="application/xml")


@router.post("/dial-action")
async def voice_dial_action(request: Request, db: Session = Depends(get_db)):
    params = await _parse_form(request)
    _check_signature(request, params)

    call_sid = params.get("CallSid", "")
    dial_status = params.get("DialCallStatus", "")
    from_phone = params.get("From", "")
    to_phone = params.get("To", "")

    db.add(TwilioEvent(event_type="voice_dial_action", call_sid=call_sid, payload=params))

    call = db.query(Call).filter(Call.twilio_call_sid == call_sid).first()
    business = db.query(Business).filter(Business.twilio_phone == to_phone).first()

    if call:
        call.dial_call_status = dial_status
        call.was_answered = dial_status == "completed"
        call.ended_at = datetime.now(timezone.utc)
        call.status = "completed"

    if business and dial_status in MISSED_STATUSES:
        lead, _ = get_or_create_lead(db, business.id, from_phone)
        if call:
            call.lead_id = lead.id
            call.missed_call_recovery_triggered = True

        template = business.missed_call_sms_template or (
            f"Hi! Sorry we missed your call to {business.name}. "
            "What do you need help with, and what's the address or ZIP for the job?"
        )
        msg_sid = send_sms(to=from_phone, from_=business.twilio_phone or to_phone, body=template)

        db.add(Message(
            business_id=business.id,
            lead_id=lead.id,
            call_id=call.id if call else None,
            twilio_message_sid=msg_sid,
            direction="outbound",
            from_phone=business.twilio_phone or to_phone,
            to_phone=from_phone,
            body=template,
        ))

    db.commit()
    return PlainTextResponse(build_empty_twiml(), media_type="application/xml")


@router.post("/status")
async def voice_status(request: Request, db: Session = Depends(get_db)):
    params = await _parse_form(request)
    _check_signature(request, params)

    call_sid = params.get("CallSid", "")
    call_status = params.get("CallStatus", "")
    duration = params.get("CallDuration")

    db.add(TwilioEvent(event_type="voice_status", call_sid=call_sid, payload=params))

    call = db.query(Call).filter(Call.twilio_call_sid == call_sid).first()
    if call:
        call.status = call_status
        if duration:
            call.duration_seconds = int(duration)
        if call_status == "completed":
            call.ended_at = datetime.now(timezone.utc)

    db.commit()
    return Response(status_code=204)
