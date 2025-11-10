# backend/routes/requests.py
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from .. import schemas, crud
from ..db import get_db

router = APIRouter(prefix="/requests", tags=["requests"])

@router.post("/", response_model=schemas.HelpRequestOut)
def create_request(payload: schemas.HelpRequestCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # We won't call an LLM here; the AI agent will check KB first (outside)
    ai_response = "Let me check with my supervisor and get back to you."
    req = crud.create_help_request(db, payload, ai_response=ai_response)

    # simulate notifying supervisor via background task (webhook/console)
    def notify_supervisor(rid, question):
        print(f"[SIMULATION] Notify supervisor: Hey, I need help answering: '{question}' (request_id={rid})")
    background_tasks.add_task(notify_supervisor, req.id, req.question)

    return req

@router.get("/pending", response_model=list[schemas.HelpRequestOut])
def list_pending(db: Session = Depends(get_db)):
    return crud.get_pending_requests(db)

@router.get("/{request_id}", response_model=schemas.HelpRequestOut)
def get_request(request_id: str, db: Session = Depends(get_db)):
    req = crud.get_request(db, request_id)
    if not req:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Request not found")
    return req
