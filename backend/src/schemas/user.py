from pydantic import BaseModel, EmailStr, field_validator, ConfigDict
from datetime import datetime
from enum import Enum
import uuid
import phonenumbers

class Role(str, Enum):
    USER = "user"
    SUPERVISOR = "supervisor"
    ADMIN = "admin"
    SUPERADMIN = "superadmin"

class UserBase(BaseModel):
    email: EmailStr
    role: Role = Role.USER

class UserCreate(UserBase):
    password: str

    @field_validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v

class UserUpdate(BaseModel):
    email: EmailStr | None = None
    role: Role | None = None
    disabled: bool | None = None
    name: str | None = None
    surname: str | None = None
    patronymic: str | None = None
    phone_number: str | None = None

    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, v):
        if not v:
            return v
        try:
            parsed = phonenumbers.parse(v, None)
            if not phonenumbers.is_valid_number(parsed):
                raise ValueError("Invalid phone number")
            return phonenumbers.format_number(
                parsed,
                phonenumbers.PhoneNumberFormat.E164
            )
        except phonenumbers.NumberParseException:
            raise ValueError("Phone number must be in international format (+XXX...)")

class ProfileUpdate(BaseModel):
    name: str | None = None
    surname: str | None = None
    patronymic: str | None = None
    phone_number: str | None = None

    @field_validator('phone_number')
    @classmethod
    def validate_phone(cls, v):
        if not v:
            return v
        try:
            parsed = phonenumbers.parse(v, None)
            if not phonenumbers.is_valid_number(parsed):
                raise ValueError("Invalid phone number")
            return phonenumbers.format_number(
                parsed,
                phonenumbers.PhoneNumberFormat.E164
            )
        except phonenumbers.NumberParseException:
            raise ValueError("Phone number must be in international format (+XXX...)")

class UserResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    role: Role
    disabled: bool
    name: str | None = None
    surname: str | None = None
    patronymic: str | None = None
    phone_number: str | None = None
    photo_url: str | None = None
    group: str | None = None
    direction_of_training: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UserSearchResult(BaseModel):
    id: uuid.UUID
    email: EmailStr
    name: str | None = None
    surname: str | None = None
    patronymic: str | None = None
    role: Role
    photo_url: str | None = None
    
    model_config = ConfigDict(from_attributes=True)
    
class ProfilePhotoResponse(BaseModel):
    photo_url: str | None = None