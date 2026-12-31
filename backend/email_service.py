import os
import resend
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("RESEND_API_KEY")

if not api_key:
    raise ValueError("RESEND_API_KEY is missing from .env")

resend.api_key = api_key


def send_welcome_email(to_email: str):
    params = {
        "from": "Acme <onboarding@resend.dev>",
        "to": [to_email],
        "subject": "Welcome to SocialMedia!",
        "html": """
            <h2>Welcome!</h2>
            <p>Your account has been successfully created.</p>
            <p>Thank you for joining our platform.</p>
        """
    }

    response = resend.Emails.send(params)

    return response