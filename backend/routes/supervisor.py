# backend/routes/supervisor.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import schemas, crud
from ..db import get_db

router = APIRouter(prefix="/supervisor", tags=["supervisor"])

@router.post("/respond", response_model=schemas.HelpRequestOut)
def supervisor_respond(payload: schemas.SupervisorAnswer, db: Session = Depends(get_db)):
    req = crud.resolve_request(db, payload.request_id, payload.answer)
    if not req:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Request not found")
    # Simulate notify customer (console/webhook)
    print(f"[SIMULATION] Reply to customer '{req.customer_contact or req.customer_name}': '{payload.answer}' (orig question: {req.question})")
    return req

@router.get("/learned", response_model=list[schemas.LearnedAnswerOut])
def get_learned(db: Session = Depends(get_db)):
    return crud.list_learned_answers(db)
