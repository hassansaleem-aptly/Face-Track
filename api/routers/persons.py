"""
api/routers/persons.py
CRUD for registered persons + face enrollment via image upload.
"""

import logging
import numpy as np
import cv2

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from api.schemas.schemas import PersonCreate, PersonOut
from db.database import get_db
from db.models import Person, AuditLog
from services.recognition_service import recognition_service

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_person_or_404(db: Session, person_id: str) -> Person:
    person = db.query(Person).filter(Person.person_id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail=f"Person '{person_id}' not found.")
    return person


def _log(db: Session, actor: str, action: str, target: str, detail: str = ""):
    db.add(AuditLog(actor=actor, action=action, target=target, detail=detail))
    db.commit()


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/", response_model=PersonOut, status_code=status.HTTP_201_CREATED)
def register_person(payload: PersonCreate, db: Session = Depends(get_db)):
    """Register a new person in the system (without a face image yet)."""
    if db.query(Person).filter(Person.person_id == payload.person_id).first():
        raise HTTPException(status_code=409, detail=f"Person ID '{payload.person_id}' already exists.")

    person = Person(**payload.model_dump())
    db.add(person)
    db.commit()
    db.refresh(person)
    _log(db, "admin", "REGISTER_PERSON", payload.person_id)
    logger.info("Registered new person: %s (%s)", payload.full_name, payload.person_id)
    return person


@router.post("/{person_id}/enroll-face", status_code=status.HTTP_200_OK)
async def enroll_face(
    person_id: str,
    file: UploadFile = File(..., description="JPEG or PNG image containing exactly one clear face."),
    db: Session = Depends(get_db),
):
    """
    Upload a face photo to enroll a person for recognition.
    The image must contain exactly one face, well-lit and front-facing.
    """
    _get_person_or_404(db, person_id)

    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    bgr_frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if bgr_frame is None:
        raise HTTPException(status_code=400, detail="Could not decode uploaded image.")

    success = recognition_service.register_face(person_id, bgr_frame)
    if not success:
        raise HTTPException(
            status_code=422,
            detail="No face detected in the uploaded image. Please use a clear, front-facing photo.",
        )

    _log(db, "admin", "ENROLL_FACE", person_id)
    return {"message": f"Face enrolled successfully for '{person_id}'."}


@router.get("/", response_model=list[PersonOut])
def list_persons(active_only: bool = True, db: Session = Depends(get_db)):
    """List all registered persons (optionally filter to active only)."""
    q = db.query(Person)
    if active_only:
        q = q.filter(Person.is_active == True)
    return q.order_by(Person.full_name).all()


@router.get("/{person_id}", response_model=PersonOut)
def get_person(person_id: str, db: Session = Depends(get_db)):
    """Fetch a single person by their person_id string."""
    return _get_person_or_404(db, person_id)


@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_person(person_id: str, db: Session = Depends(get_db)):
    """
    Soft-delete: mark person inactive and remove their face image.
    Attendance history is retained for audit purposes.
    """
    person = _get_person_or_404(db, person_id)
    person.is_active = False
    recognition_service.delete_face(person_id)
    db.commit()
    _log(db, "admin", "DEACTIVATE_PERSON", person_id)
