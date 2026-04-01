"""
api/schemas/schemas.py
Pydantic models for request validation and response serialization.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ── Auth ─────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Person ───────────────────────────────────────────────────────────────────

class PersonCreate(BaseModel):
    full_name:  str = Field(..., min_length=2, max_length=100)
    person_id:  str = Field(..., min_length=2, max_length=50)
    department: Optional[str] = None
    role:       str = Field(default="student", pattern="^(student|staff|visitor)$")
    email:      Optional[EmailStr] = None

class PersonOut(BaseModel):
    id:            int
    full_name:     str
    person_id:     str
    department:    Optional[str]
    role:          str
    email:         Optional[str]
    is_active:     bool
    registered_at: datetime

    class Config:
        from_attributes = True


# ── Attendance ────────────────────────────────────────────────────────────────

class AttendanceRecordOut(BaseModel):
    id:            int
    person_id:     int
    session_label: Optional[str]
    marked_at:     datetime
    confidence:    Optional[float]
    location:      Optional[str]

    class Config:
        from_attributes = True

class AttendanceMarkRequest(BaseModel):
    person_id_str:  str
    session_label:  str = "General"
    location:       str = "Main Camera"
    confidence:     float = Field(default=1.0, ge=0.0, le=1.0)


# ── Reports ──────────────────────────────────────────────────────────────────

class ReportRequest(BaseModel):
    start_date:    str   # YYYY-MM-DD
    end_date:      str   # YYYY-MM-DD
    session_label: Optional[str] = None
    recipients:    Optional[list[str]] = None
