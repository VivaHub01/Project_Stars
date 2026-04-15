from abc import ABC, abstractmethod
from src.schemas.email import EmailMessage

class EmailRepository(ABC):
    @abstractmethod
    async def send_email(self, email_message: EmailMessage) -> bool:
        pass