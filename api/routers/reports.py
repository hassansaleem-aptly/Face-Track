"""
api/routers/reports.py
Export attendance reports as CSV or Excel, and e-mail them on demand.
"""

from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io

from db.database import get_db
from services.report_service import export_csv, export_excel, email_report
from services.attendance_service import get_person_summary

router = APIRouter()


def _parse_dates(start_str: str, end_str: str) -> tuple[date, date]:
    try:
        return date.fromisoformat(start_str), date.fromisoformat(end_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")


@router.get("/export/csv")
def download_csv(
    start_date: str,
    end_date: str,
    session_label: str | None = None,
    db: Session = Depends(get_db),
):
    """Download attendance records as a CSV file."""
    start, end = _parse_dates(start_date, end_date)
    csv_bytes = export_csv(db, start, end, session_label)
    filename = f"attendance_{start}_{end}.csv"
    return StreamingResponse(
        io.BytesIO(csv_bytes),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/export/excel")
def download_excel(
    start_date: str,
    end_date: str,
    session_label: str | None = None,
    db: Session = Depends(get_db),
):
    """Download attendance records as an Excel (.xlsx) file."""
    start, end = _parse_dates(start_date, end_date)
    xlsx_bytes = export_excel(db, start, end, session_label)
    filename = f"attendance_{start}_{end}.xlsx"
    return StreamingResponse(
        io.BytesIO(xlsx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/email")
def send_report_email(
    start_date: str,
    end_date: str,
    recipients: list[str],
    session_label: str | None = None,
    db: Session = Depends(get_db),
):
    """Generate a CSV report and e-mail it to the specified recipients."""
    start, end = _parse_dates(start_date, end_date)
    success = email_report(db, start, end, recipients, session_label)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to send e-mail. Check SMTP settings.")
    return {"message": f"Report sent to {recipients}."}


@router.get("/summary/{person_id}")
def person_summary(person_id: str, days: int = 30, db: Session = Depends(get_db)):
    """Return an attendance summary for one person over the last N days."""
    summary = get_person_summary(db, person_id, days)
    if not summary:
        raise HTTPException(status_code=404, detail=f"Person '{person_id}' not found.")
    return summary
