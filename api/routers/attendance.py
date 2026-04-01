"""
api/routers/attendance.py

Two modes:
  1. POST /scan-frame  – accepts a single JPEG frame (from a browser / IoT camera)
                         and returns recognition results + marks attendance.
  2. GET  /live        – starts a local webcam session (server-side, dev only).
  3. GET  /today       – today's attendance report.
"""

import logging
import numpy as np
import cv2
from datetime import date

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from services.recognition_service import recognition_service
from services.attendance_service import mark_attendance, get_daily_report

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/scan-frame")
async def scan_frame(
    session_label: str = "General",
    location: str = "Main Camera",
    file: UploadFile = File(..., description="Single JPEG/PNG webcam frame"),
    db: Session = Depends(get_db),
):
    """
    Accept one camera frame, run face recognition on it, and mark
    any identified persons as present.

    Returns a list of recognised faces with their confidence scores.

    **This is the primary endpoint for browser-based kiosks and IoT cameras.**
    """
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if bgr is None:
        raise HTTPException(status_code=400, detail="Could not decode image frame.")

    results = recognition_service.recognize_frame(bgr)
    marked = []

    for face in results:
        if face["name"] == "Unknown":
            continue

        record = mark_attendance(
            db=db,
            person_id_str=face["name"],
            confidence=face["confidence"],
            session_label=session_label,
            location=location,
        )
        if record:
            marked.append({"person_id": face["name"], "confidence": face["confidence"]})

    return {
        "faces_detected": len(results),
        "faces_recognised": len([f for f in results if f["name"] != "Unknown"]),
        "attendance_marked": marked,
        "all_detections": results,
    }


@router.get("/today")
def today_attendance(db: Session = Depends(get_db)):
    """Return all attendance records for today (UTC date)."""
    records = get_daily_report(db, date.today())
    return {"date": str(date.today()), "count": len(records), "records": records}


@router.get("/date/{target_date}")
def attendance_by_date(target_date: str, db: Session = Depends(get_db)):
    """Return attendance records for a specific date (YYYY-MM-DD)."""
    try:
        d = date.fromisoformat(target_date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
    records = get_daily_report(db, d)
    return {"date": target_date, "count": len(records), "records": records}


@router.post("/reload-faces")
def reload_faces():
    """
    Force the recognition engine to re-scan the training-images directory.
    Call this after bulk-uploading new face images directly to the filesystem.
    """
    count = recognition_service.load_known_faces()
    return {"message": f"Face cache refreshed. {count} identity/identities loaded."}
