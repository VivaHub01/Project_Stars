from abc import ABC, abstractmethod
from typing import Optional, Dict
from datetime import timedelta

class SecurityService(ABC):
    @abstractmethod
    def get_password_hash(self, password: str) -> str:
        pass

    @abstractmethod
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        pass

    @abstractmethod
    def create_access_token(self, data: dict, expires_delta: timedelta) -> str:
        pass

    @abstractmethod
    def create_refresh_token(self, data: dict, expires_delta: timedelta) -> str:
        pass

    @abstractmethod
    def create_verification_token(self, data: dict, expires_delta: timedelta) -> str:
        pass

    @abstractmethod
    def create_password_reset_token(self, data: dict, expires_delta: timedelta) -> str:
        pass

    @abstractmethod
    def decode_access_token(self, token: str) -> Optional[Dict]:
        pass

    @abstractmethod
    def decode_refresh_token(self, token: str) -> Optional[Dict]:
        pass

    @abstractmethod
    def decode_verification_token(self, token: str) -> Optional[Dict]:
        pass

    @abstractmethod
    def decode_password_reset_token(self, token: str) -> Optional[Dict]:
        pass