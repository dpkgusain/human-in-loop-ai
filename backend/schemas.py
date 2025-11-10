# backend/schemas.py
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from enum import Enum

class RequestStatus(str, Enum):
    PENDING = "Pending"
    RESOLVED = "Resolved"
    UNRESOLVED = "Unresolved"

class HelpRequestCreate(BaseModel):
    customer_name: Optional[str]
    customer_contact: Optional[str]
    question: str

class HelpRequestOut(BaseModel):
    id: str
    customer_name: Optional[str]
    customer_contact: Optional[str]
    question: str
    ai_response: Optional[str]
    supervisor_answer: Optional[str]
    status: RequestStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

class SupervisorAnswer(BaseModel):
    request_id: str
    answer: str

class LearnedAnswerOut(BaseModel):
    id: str
    question: str
    answer: str
    source_request_id: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True
