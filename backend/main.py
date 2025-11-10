# backend/main.py
from fastapi import FastAPI, BackgroundTasks
from .db import engine, Base
from .routes import requests, supervisor, supervisor_ui
from . import crud, schemas
from .db import get_db
from fastapi import Depends
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Human-in-the-loop AI (Phase 1)")

app.include_router(requests.router)
app.include_router(supervisor.router)
app.include_router(supervisor_ui.router)

# Simulated AI incoming call endpoint
@app.post("/call")
def incoming_call(customer_name: str | None = None, customer_contact: str | None = None, question: str = "", db: Session = Depends(get_db)):
    """
    Simulate an incoming call from a customer asking `question`.
    Flow:
      - check KB for exact match
      - if found -> return answer
      - if not -> create help request and return AI fallback response
    """
    # 1. check KB
    learned = crud.find_answer_for_question(db, question)
    if learned:
        # AI knows the answer
        return {"handled_by": "AI", "answer": learned.answer}
    # 2. AI does not know -> create help request (simulate fallback response)
    payload = schemas.HelpRequestCreate(customer_name=customer_name, customer_contact=customer_contact, question=question)
    req = crud.create_help_request(db, payload, ai_response="Let me check with my supervisor and get back to you.")
    # simulate notify supervisor
    print(f"[SIMULATION] Notify supervisor: Need help with '{question}' (request_id={req.id})")
    return {"handled_by": "AI", "status": "escalated", "request_id": req.id, "ai_response": req.ai_response}
