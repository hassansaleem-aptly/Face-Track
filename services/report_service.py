"""
services/report_service.py

Export attendance data to CSV or Excel, and optionally e-mail the report.
"""

import io
import smtplib
import logging
from datetime import date, datetime
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from core.config import settings
from db.models import AttendanceRecord, Person

logger = logging.getLogger(__name__)


def _fetch_records(db: Session, start: date, end: date, session_label: str | None) -> pd.DataFrame:
    """Pull attendance records into a Pandas DataFrame."""
    query = (
        db.query(
            Person.person_id,
            Person.full_name,
            Person.department,
            Person.role,
            AttendanceRecord.session_label,
            AttendanceRecord.marked_at,
            AttendanceRecord.confidence,
            AttendanceRecord.location,
        )
        .join(Person, AttendanceRecord.person_id == Person.id)
        .filter(AttendanceRecord.marked_at.between(
            datetime.combine(start, datetime.min.time()),
            datetime.combine(end, datetime.max.time()),
        ))
    )
    if session_label:
        query = query.filter(AttendanceRecord.session_label == session_label)

    rows = query.order_by(AttendanceRecord.marked_at).all()

    return pd.DataFrame(rows, columns=[
        "Person ID", "Full Name", "Department", "Role",
        "Session", "Marked At", "Confidence", "Location",
    ])


def export_csv(db: Session, start: date, end: date, session_label: str | None = None) -> bytes:
    """Return attendance data as a UTF-8 CSV byte string (ready to stream)."""
    df = _fetch_records(db, start, end, session_label)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


def export_excel(db: Session, start: date, end: date, session_label: str | None = None) -> bytes:
    """Return attendance data as an .xlsx byte string (ready to stream)."""
    df = _fetch_records(db, start, end, session_label)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Attendance")
    return buf.getvalue()


def email_report(
    db: Session,
    start: date,
    end: date,
    recipients: list[str],
    session_label: str | None = None,
) -> bool:
    """
    Generate a CSV report and e-mail it to *recipients*.
    Returns True on success, False on SMTP failure.
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.error("SMTP credentials not configured – cannot send report.")
        return False

    csv_bytes = export_csv(db, start, end, session_label)
    filename = f"attendance_{start}_{end}.csv"

    msg = MIMEMultipart()
    msg["Subject"] = f"FaceTrack Attendance Report ({start} – {end})"
    msg["From"] = settings.SMTP_USER
    msg["To"] = ", ".join(recipients)

    body = MIMEText(
        f"<h2>FaceTrack Attendance Report</h2>"
        f"<p>Period: <b>{start}</b> to <b>{end}</b></p>"
        f"<p>Please find the attendance CSV attached.</p>",
        "html",
    )
    msg.attach(body)
    msg.attach(MIMEApplication(csv_bytes, Name=filename))

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, recipients, msg.as_string())
        logger.info("Report e-mailed to %s", recipients)
        return True
    except smtplib.SMTPException as exc:
        logger.error("Failed to send report e-mail: %s", exc)
        return False
