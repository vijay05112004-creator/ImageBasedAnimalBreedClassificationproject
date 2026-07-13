import os


def send_sms_reminder(to_number, message):
    """Twilio-ready SMS integration point; returns dry-run metadata when credentials are absent."""
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    from_number = os.getenv("TWILIO_SMS_FROM")
    if not all([sid, token, from_number]):
        return {"status": "dry_run", "channel": "sms", "to": to_number, "message": message}
    from twilio.rest import Client

    client = Client(sid, token)
    sent = client.messages.create(from_=from_number, to=to_number, body=message)
    return {"status": "sent", "sid": sent.sid}


def send_whatsapp_alert(to_number, message):
    """Twilio WhatsApp integration point using whatsapp:+91... numbers."""
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    from_number = os.getenv("TWILIO_WHATSAPP_FROM")
    if not all([sid, token, from_number]):
        return {"status": "dry_run", "channel": "whatsapp", "to": to_number, "message": message}
    from twilio.rest import Client

    client = Client(sid, token)
    sent = client.messages.create(from_=from_number, to=f"whatsapp:{to_number}", body=message)
    return {"status": "sent", "sid": sent.sid}
