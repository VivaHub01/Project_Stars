from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime
from typing import List
import json

from src.models.question import QuestionType


class ApplicationFormQuestionBase(BaseModel):
    text: str
    description: str | None = None
    question_type: QuestionType
    order: int
    is_required: bool = True
    options: List[str] | None = None
    validation_rules: dict | None = None


class ApplicationFormQuestionCreate(ApplicationFormQuestionBase):
    pass


class ApplicationFormQuestionUpdate(BaseModel):
    text: str | None = None
    description: str | None = None
    question_type: QuestionType | None = None
    order: int | None = None
    is_required: bool | None = None
    options: List[str] | None = None
    validation_rules: dict | None = None


class ApplicationFormQuestionResponse(ApplicationFormQuestionBase):
    id: int
    form_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator('options', mode='before')
    @classmethod
    def parse_options(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return None
        return v
    
    @field_validator('validation_rules', mode='before')
    @classmethod
    def parse_validation_rules(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return None
        return v


class ApplicationFormResponse(BaseModel):
    id: int
    accelerator_id: int
    is_active: bool
    questions: List[ApplicationFormQuestionResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)