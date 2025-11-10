# app/routers/supervisor_router.py
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .. import schemas
from .. import crud

from ..db import get_db
from .. import models

router = APIRouter(prefix="/supervisor-ui", tags=["supervisor-ui"])
templates = Jinja2Templates(directory="backend/templates")

@router.get("/", response_class=HTMLResponse)
def get_requests(request: Request, db: Session = Depends(get_db)):
    requests = db.query(models.HelpRequest).all()
    return templates.TemplateResponse("supervisor_dashboard.html", {"request": request, "help_requests": requests})


@router.post("/resolve/{request_id}")
def resolve_request(request_id: str, answer: str = Form(...), db: Session = Depends(get_db)):
    help_request = db.query(models.HelpRequest).filter(models.HelpRequest.id == request_id).first()

    if not help_request:
        return {"error": "Request not found"}

    # Mark as resolved
    help_request.status = "resolved"
    db.commit()

    # Log simulation: AI follows up with the customer
    print(f"[SIMULATION] AI follow-up to {help_request.customer_name}: {answer}")

    # Add to knowledge base
    learned = models.LearnedAnswer(
        question=help_request.customer_query,
        answer=answer
    )
    db.add(learned)
    db.commit()

    return RedirectResponse(url="/supervisor", status_code=303)



@router.post("/respond")
def respond_from_ui(
    request_id: str = Form(...),
    answer: str = Form(...),
    db: Session = Depends(get_db)
):
    req = crud.resolve_request(db, request_id, answer)
    if req:
        print(f"[SIMULATION] Reply to customer '{req.customer_contact or req.customer_name}': '{answer}' (orig question: {req.question})")
    return RedirectResponse(url="/supervisor-ui/", status_code=303)
