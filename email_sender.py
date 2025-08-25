"""
email_sender.py

Handles sending emails via SMTP using credentials stored securely in a `.env` file.
"""

import smtplib
import ssl
import os
from email.message import EmailMessage
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    raise FileNotFoundError("Missing .env file. Please create one in project root.")

EMAIL_ADDRESS = os.getenv("AUTOMATION_EMAIL")
EMAIL_PASSWORD = os.getenv("AUTOMATION_EMAIL_PASSWORD")

if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
    raise EnvironmentError(
        "Email credentials not found. Please set AUTOMATION_EMAIL and AUTOMATION_EMAIL_PASSWORD in .env"
    )


def send_email(to_address: str, subject: str, body: str) -> None:
    """
    Send an email using SMTP (Gmail by default).
    
    Args:
        to_address (str): Recipient email address.
        subject (str): Email subject.
        body (str): Email body text.

    Raises:
        smtplib.SMTPException: If email sending fails.
    """
    msg = EmailMessage()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_address
    msg["Subject"] = subject
    msg.set_content(body)

    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        print(f"[INFO] Email sent successfully to {to_address}")

    except smtplib.SMTPException as e:
        print(f"[ERROR] Failed to send email: {e}")
        # FIXME: Improve logging (DB persistence planned)


if __name__ == "__main__":
    # Quick manual test
    send_email("recipient@example.com", "Test Email", "This is a test email from Automation Suite.")

