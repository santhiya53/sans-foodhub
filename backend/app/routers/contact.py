"""Contact form submission route."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ContactMessage
from app.schemas import ContactCreateRequest, ContactOut

router = APIRouter(prefix="/api/contact", tags=["Contact"])


@router.post("", response_model=ContactOut, status_code=status.HTTP_201_CREATED)
def submit_contact_message(payload: ContactCreateRequest, db: Session = Depends(get_db)):
    """Save a customer contact message to the database."""
    msg = ContactMessage(
        name=payload.name.strip(),
        email=payload.email.lower(),
        subject=payload.subject.strip(),
        message=payload.message.strip(),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg
