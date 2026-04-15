from src.services.abstract.email_service import EmailService
from src.repositories.abstract.email_repository import EmailRepository
from src.schemas.email import EmailMessage
from src.core.config import settings

class EmailServiceImpl(EmailService):
    def __init__(self, email_repository: EmailRepository):
        self._email_repository = email_repository

    async def send_verification_email(self, email: str, verification_token: str) -> bool:
        verification_url = f"{settings.FRONTEND_URL}/verify-email?token={verification_token}"
        subject = "Подтверждение email"
        body = f"""
        <html>
        <body>
            <h2>Подтверждение email адреса</h2>
            <p>Для завершения регистрации перейдите по ссылке:</p>
            <p><a href="{verification_url}">Подтвердить email</a></p>
            <p>Ссылка действительна {settings.VERIFICATION_TOKEN_EXPIRE_HOURS} часов.</p>
            <p>Если вы не регистрировались, проигнорируйте это письмо.</p>
        </body>
        </html>
        """
        
        email_message = EmailMessage(
            to=email,
            subject=subject,
            body=body,
            is_html=True
        )
        
        return await self._email_repository.send_email(email_message)

    async def send_password_reset_email(self, email: str, reset_token: str) -> bool:
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
        subject = "Сброс пароля"
        body = f"""
        <html>
        <body>
            <h2>Сброс пароля</h2>
            <p>Для сброса пароля перейдите по ссылке:</p>
            <p><a href="{reset_url}">Сбросить пароль</a></p>
            <p>Ссылка действительна {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} минут.</p>
            <p>Если вы не запрашивали сброс пароля, проигнорируйте это письмо.</p>
        </body>
        </html>
        """
        
        email_message = EmailMessage(
            to=email,
            subject=subject,
            body=body,
            is_html=True
        )
        
        return await self._email_repository.send_email(email_message)

    async def send_welcome_email(self, email: str) -> bool:
        subject = "Добро пожаловать!"
        body = f"""
        <html>
        <body>
            <h2>Добро пожаловать!</h2>
            <p>Ваш аккаунт был успешно создан.</p>
            <p>Для завершения регистрации подтвердите ваш email адрес.</p>
            <p>Спасибо за регистрацию!</p>
        </body>
        </html>
        """
        
        email_message = EmailMessage(
            to=email,
            subject=subject,
            body=body,
            is_html=True
        )
        
        return await self._email_repository.send_email(email_message)