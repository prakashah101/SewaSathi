import os
import aiosmtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

async def send_otp_email(to_email: str, otp_code: str):
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        print(f"WARNING: Email credentials not set. OTP for {to_email} is {otp_code}")
        return

    message = EmailMessage()
    message["From"] = SMTP_EMAIL
    message["To"] = to_email
    message["Subject"] = "Your SewaSathi Verification Code"
    
    html_content = f"""
    <html>
      <body style="font-family: Arial, sans-serif; padding: 20px; color: #333;">
        <div style="max-width: 600px; margin: auto; background: #fff; padding: 20px; border-radius: 10px; border: 1px solid #ddd;">
            <h2 style="color: #6C63FF; text-align: center;">SewaSathi</h2>
            <p>Hello,</p>
            <p>Thank you for registering with SewaSathi. Please use the following One-Time Password (OTP) to complete your signup process:</p>
            <div style="text-align: center; margin: 30px 0;">
                <span style="font-size: 32px; font-weight: bold; background: #f0f0f0; padding: 10px 20px; border-radius: 8px; letter-spacing: 5px; color: #333;">
                    {otp_code}
                </span>
            </div>
            <p style="color: #777; font-size: 14px; text-align: center;">This code will expire in 10 minutes. If you did not request this, please ignore this email.</p>
        </div>
      </body>
    </html>
    """
    message.set_content(html_content, subtype="html")

    try:
        import ssl
        tls_context = ssl.create_default_context()
        tls_context.check_hostname = False
        tls_context.verify_mode = ssl.CERT_NONE

        await aiosmtplib.send(
            message,
            hostname="smtp.gmail.com",
            port=587,
            start_tls=True,
            username=SMTP_EMAIL,
            password=SMTP_PASSWORD,
            tls_context=tls_context,
        )
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")
        raise e
