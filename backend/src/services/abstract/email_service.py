from abc import ABC, abstractmethod

class EmailService(ABC):
    @abstractmethod
    async def send_verification_email(self, email: str, verification_token: str) -> bool:
        pass

    @abstractmethod
    async def send_password_reset_email(self, email: str, reset_token: str) -> bool:
        pass

    @abstractmethod
    async def send_welcome_email(self, email: str) -> bool:
        pass