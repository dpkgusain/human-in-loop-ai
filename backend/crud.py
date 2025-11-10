# backend/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from datetime import datetime

def create_help_request(db: Session, req: schemas.HelpRequestCreate, ai_response: str = None):
    db_req = models.HelpRequest(
        customer_name=req.customer_name,
        customer_contact=req.customer_contact,
        question=req.question,
        ai_response=ai_response,
        status=models.RequestStatus.PENDING
    )
    db.add(db_req)
    db.commit()
    db.refresh(db_req)
    return db_req

def get_pending_requests(db: Session):
    return db.query(models.HelpRequest).filter(models.HelpRequest.status == models.RequestStatus.PENDING).order_by(models.HelpRequest.created_at).all()

def get_request(db: Session, request_id: str):
    return db.query(models.HelpRequest).filter(models.HelpRequest.id == request_id).first()

def resolve_request(db: Session, request_id: str, answer: str):
    req = get_request(db, request_id)
    if not req:
        return None
    req.supervisor_answer = answer
    req.status = models.RequestStatus.RESOLVED
    req.updated_at = datetime.utcnow()
    # create learned answer
    learned = models.LearnedAnswer(question=req.question, answer=answer, source_request_id=req.id)
    db.add(learned)
    db.commit()
    db.refresh(req)
    return req

def list_learned_answers(db: Session):
    return db.query(models.LearnedAnswer).order_by(models.LearnedAnswer.created_at.desc()).all()

def find_answer_for_question(db: Session, question: str):
    # basic exact match lookup; later we can use fuzzy/vector lookup
    return db.query(models.LearnedAnswer).filter(models.LearnedAnswer.question == question).first()
