from twilio.twiml.voice_response import VoiceResponse, Dial


def build_dial_twiml(owner_phone: str, dial_action_url: str, timeout: int = 20) -> str:
    response = VoiceResponse()
    dial = Dial(action=dial_action_url, method="POST", timeout=timeout)
    dial.number(owner_phone)
    response.append(dial)
    return str(response)


def build_empty_twiml() -> str:
    return str(VoiceResponse())
