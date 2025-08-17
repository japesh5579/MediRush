import os
import random
from twilio.rest import Client
from datetime import datetime, timedelta

TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER")

def send_otp_sms(phone_number, otp_code):
    """Send OTP code via SMS using Twilio"""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=f"Your MediRush verification code is: {otp_code}. Valid for 10 minutes.",
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        
        print(f"OTP sent successfully. Message SID: {message.sid}")
        return True
    except Exception as e:
        print(f"Failed to send OTP: {str(e)}")
        return False

def generate_otp():
    """Generate a 6-digit OTP code"""
    return str(random.randint(100000, 999999))

def is_otp_expired(otp_expiry):
    """Check if OTP has expired"""
    if not otp_expiry:
        return True
    return datetime.utcnow() > otp_expiry