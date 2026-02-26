import os
from twilio.rest import Client
from django.conf import settings

def send_twilio_sms(to_number, message_body):
    """
    Standardized utility to send SMS via Twilio with proper formatting and logging.
    """
    if not to_number:
        print("❌ ERROR: SMS cancelled - No phone number provided.")
        return False

    # Standardize phone format (Ensure + prefix for Twilio)
    if not str(to_number).startswith('+'):
        to_number = '+' + str(to_number).lstrip('0')

    # Check for credentials
    if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_PHONE_NUMBER]):
        print(f"ℹ️ INFO: Real SMS skipped (Missing credentials). Target: {to_number}")
        print(f"📝 MOCK MESSAGE: {message_body}")
        return True # Return true to avoid UI errors in mock mode

    if "your" in settings.TWILIO_ACCOUNT_SID or "your" in settings.TWILIO_AUTH_TOKEN:
         print(f"ℹ️ INFO: Real SMS skipped (Placeholder credentials). Target: {to_number}")
         print(f"📝 MOCK MESSAGE: {message_body}")
         return True

    try:
        print(f"📡 ATTEMPTING SMS: To={to_number}, BodyLength={len(message_body)}")
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=message_body,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to_number
        )
        print(f"✅ SUCCESS: SMS sent to {to_number}")
        return True
    except Exception as e:
        print(f"❌ ERROR: SMS Failed to {to_number}: {e}")
        return False
