# backend/models.py
import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Enum, Text, ForeignKey
from sqlalchemy.dialects.sqlite import BLOB
from sqlalchemy.orm import relationship
from .db import Base

def gen_uuid():
    return str(uuid.uuid4())

class RequestStatus(str, enum.Enum):
    PENDING = "Pending"
    RESOLVED = "Resolved"
    UNRESOLVED = "Unresolved"

class HelpRequest(Base):
    __tablename__ = "help_requests"
    id = Column(String, primary_key=True, default=gen_uuid)
    customer_name = Column(String, nullable=True)
    customer_contact = Column(String, nullable=True)  # phone/email (simulated)
    question = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=True)
    supervisor_answer = Column(Text, nullable=True)
    status = Column(Enum(RequestStatus), default=RequestStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # link to learned answer (optional)
    learned_answer = relationship("LearnedAnswer", back_populates="source_request", uselist=False)

class LearnedAnswer(Base):
    __tablename__ = "learned_answers"
    id = Column(String, primary_key=True, default=gen_uuid)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    source_request_id = Column(String, ForeignKey("help_requests.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    source_request = relationship("HelpRequest", back_populates="learned_answer")
