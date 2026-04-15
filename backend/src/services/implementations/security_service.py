import jwt
import uuid
import bcrypt
from typing import Optional, Dict
from jwt.exceptions import PyJWTError
from datetime import datetime, timedelta, timezone

from src.services.abstract.security_service import SecurityService
from src.core.config import settings

class JWTSecurityService(SecurityService):
    def get_password_hash(self, password: str, cost: int = 12) -> str:
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters")
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(cost)).decode('utf-8')

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    def create_access_token(self, data: dict, expires_delta: timedelta) -> str:
        expire = datetime.now(timezone.utc) + expires_delta
        payload = {
            **data,
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "jti": str(uuid.uuid4()),
            "token_type": "access",
        }
        return jwt.encode(payload, settings.ACCESS_SECRET_KEY, algorithm=settings.ALGORITHM)
    
    def create_refresh_token(self, data: dict, expires_delta: timedelta) -> str:
        expire = datetime.now(timezone.utc) + expires_delta
        payload = {
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "jti": str(uuid.uuid4()),
            "user_id": data.get("user_id"),
            "token_type": "refresh",
        }
        return jwt.encode(payload, settings.REFRESH_SECRET_KEY, algorithm=settings.ALGORITHM)
    
    def create_verification_token(self, data: dict, expires_delta: timedelta) -> str:
        expire = datetime.now(timezone.utc) + expires_delta
        payload = {
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "jti": str(uuid.uuid4()),
            "user_id": data.get("user_id"),
            "token_type": "verification",
        }
        return jwt.encode(payload, settings.VERIFICATION_SECRET_KEY, algorithm=settings.ALGORITHM)
    
    def create_password_reset_token(self, data: dict, expires_delta: timedelta) -> str:
        expire = datetime.now(timezone.utc) + expires_delta
        payload = {
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "jti": str(uuid.uuid4()),
            "user_id": data.get("user_id"),
            "token_type": "password_reset",
        }
        return jwt.encode(payload, settings.PASSWORD_RESET_SECRET_KEY, algorithm=settings.ALGORITHM)

    def decode_access_token(self, token: str) -> Optional[Dict]:
        try:
            payload = jwt.decode(token, settings.ACCESS_SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("token_type") != "access":
                return None
            return payload
        except PyJWTError:
            return None

    def decode_refresh_token(self, token: str) -> Optional[Dict]:
        try:
            payload = jwt.decode(token, settings.REFRESH_SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("token_type") != "refresh":
                return None
            return payload
        except PyJWTError:
            return None

    def decode_verification_token(self, token: str) -> Optional[Dict]:
        try:
            payload = jwt.decode(token, settings.VERIFICATION_SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("token_type") != "verification":
                return None
            return payload
        except PyJWTError:
            return None
        
    def decode_password_reset_token(self, token: str) -> Optional[Dict]:
        try:
            payload = jwt.decode(token, settings.PASSWORD_RESET_SECRET_KEY, algorithms=[settings.ALGORITHM])
            if payload.get("token_type") != "password_reset":
                return None
            return payload
        except PyJWTError:
            return None