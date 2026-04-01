"""
services/attendance_service.py

Business logic for marking and querying attendance records.
Keeps duplicate-prevention and de-duplication rules in one place.
"""

import logging
from datetime import datetime, date, timedelta
from sqlalchemy.orm import Session

from db.models import AttendanceRecord, Person
from db.database import SessionLocal

logger = logging.getLogger(__name__)

# Minimum gap between two attendance marks for the SAME person in the SAME session
# (prevents a single recognition event from writing dozens of rows in one scan loop)
DEDUP_SECONDS = 60


def mark_attendance(
    db: Session,
    person_id_str: str,
    confidence: float,
    session_label: str = "General",
    location: str = "Main Camera",
) -> AttendanceRecord | None:
    """
    Mark a person as present – but only if they haven't been marked in the
    last DEDUP_SECONDS for this session.

    Returns the new AttendanceRecord, or None if it was a duplicate.
    """
    person = db.query(Person).filter(Person.person_id == person_id_str, Person.is_active == True).first()
    if not person:
        logger.warning("Attempted to mark attendance for unknown person_id=%s", person_id_str)
        return None

    # De-duplication check
    cutoff = datetime.utcnow() - timedelta(seconds=DEDUP_SECONDS)
    recent = (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.person_id == person.id,
            AttendanceRecord.session_label == session_label,
            AttendanceRecord.marked_at >= cutoff,
        )
        .first()
    )
    if recent:
        return None  # already marked recently – skip silently

    record = AttendanceRecord(
        person_id=person.id,
        session_label=session_label,
        confidence=confidence,
        location=location,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    logger.info("Attendance marked: %s | session=%s | confidence=%.2f", person_id_str, session_label, confidence)
    return record


def get_daily_report(db: Session, target_date: date) -> list[dict]:
    """Return all attendance records for a given date, enriched with person info."""
    start = datetime.combine(target_date, datetime.min.time())
    end = datetime.combine(target_date, datetime.max.time())

    rows = (
        db.query(AttendanceRecord, Person)
        .join(Person, AttendanceRecord.person_id == Person.id)
        .filter(AttendanceRecord.marked_at.between(start, end))
        .order_by(AttendanceRecord.marked_at)
        .all()
    )

    return [
        {
            "person_id":     p.person_id,
            "full_name":     p.full_name,
            "department":    p.department,
            "role":          p.role,
            "session_label": r.session_label,
            "marked_at":     r.marked_at.strftime("%Y-%m-%d %H:%M:%S"),
            "confidence":    r.confidence,
            "location":      r.location,
        }
        for r, p in rows
    ]


def get_person_summary(db: Session, person_id_str: str, days: int = 30) -> dict:
    """
    Return a summary dict for one person:
    - total sessions attended
    - attendance rate (%) over the last *days* days
    - list of recent records
    """
    person = db.query(Person).filter(Person.person_id == person_id_str).first()
    if not person:
        return {}

    since = datetime.utcnow() - timedelta(days=days)
    records = (
        db.query(AttendanceRecord)
        .filter(
            AttendanceRecord.person_id == person.id,
            AttendanceRecord.marked_at >= since,
        )
        .order_by(AttendanceRecord.marked_at.desc())
        .all()
    )

    return {
        "person_id":  person.person_id,
        "full_name":  person.full_name,
        "department": person.department,
        "days_range": days,
        "total_records": len(records),
        "records": [
            {
                "session_label": r.session_label,
                "marked_at":     r.marked_at.strftime("%Y-%m-%d %H:%M:%S"),
                "confidence":    r.confidence,
            }
            for r in records
        ],
    }
