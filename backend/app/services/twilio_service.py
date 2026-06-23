"""Core Twilio integration: signature validation, sending SMS."""
from __future__ import annotations
import hmac
import hashlib
import base64
from urllib.parse import urlencode

from twilio.rest import Client

from app.core.config import settings


def get_twilio_client() -> Client:
    return Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)


def send_sms(to: str, from_: str, body: str) -> str | None:
    """Send an SMS. Returns the Twilio message SID or None if Twilio is not configured."""
    if not settings.TWILIO_ACCOUNT_SID:
        print(f"[STUB SMS] To={to} From={from_}: {body}")
        return None
    client = get_twilio_client()
    msg = client.messages.create(to=to, from_=from_, body=body)
    return msg.sid


def validate_twilio_signature(
    url: str,
    params: dict,
    signature: str,
) -> bool:
    """Validate X-Twilio-Signature against the request payload."""
    if not settings.TWILIO_AUTH_TOKEN:
        return False
    # Sort params and concatenate
    s = url + "".join(f"{k}{v}" for k, v in sorted(params.items()))
    mac = hmac.new(settings.TWILIO_AUTH_TOKEN.encode(), s.encode(), hashlib.sha1)
    computed = base64.b64encode(mac.digest()).decode()
    return hmac.compare_digest(computed, signature)
