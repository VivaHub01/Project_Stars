import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from src.schemas.email import EmailMessage
from src.repositories.abstract.email_repository import EmailRepository
from src.core.config import settings

class SMTPEmailRepository(EmailRepository):
    async def send_email(self, email_message: EmailMessage) -> bool:
        if not all([settings.SMTP_HOST, settings.SMTP_PORT, settings.SMTP_USERNAME, settings.SMTP_PASSWORD]):
            raise ValueError("SMTP configuration is incomplete")
        
        message = MIMEMultipart()
        message["From"] = settings.SMTP_USERNAME
        message["To"] = email_message.to
        message["Subject"] = email_message.subject
        
        if email_message.is_html:
            message.attach(MIMEText(email_message.body, "html"))
        else:
            message.attach(MIMEText(email_message.body, "plain"))
        
        try:
            await aiosmtplib.send(
                message,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USERNAME,
                password=settings.SMTP_PASSWORD,
                use_tls=settings.USE_TLS,
                start_tls=settings.START_TLS,
                timeout=10
            )
            return True
        except Exception as e:
            print(f"Email sending failed: {e}")
            return False