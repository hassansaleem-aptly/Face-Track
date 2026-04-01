"""
db/models.py
ORM models – one class per database table.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

from db.database import Base


class AdminUser(Base):
    """System administrator who can manage persons and view reports."""
    __tablename__ = "admin_users"

    id            = Column(Integer, primary_key=True, index=True)
    username      = Column(String(50), unique=True, nullable=False, index=True)
    email         = Column(String(120), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    is_active     = Column(Boolean, default=True)
    created_at    = Column(DateTime, default=datetime.utcnow)


class Person(Base):
    """A registered individual whose face is enrolled in the system."""
    __tablename__ = "persons"

    id            = Column(Integer, primary_key=True, index=True)
    full_name     = Column(String(100), nullable=False)
    person_id     = Column(String(50), unique=True, nullable=False, index=True)
    department    = Column(String(100), nullable=True)
    role          = Column(String(50), default="student")   # student | staff | visitor
    email         = Column(String(120), nullable=True)
    image_path    = Column(String(255), nullable=True)       # path to reference image
    is_active     = Column(Boolean, default=True)
    registered_at = Column(DateTime, default=datetime.utcnow)

    # One person → many attendance records
    attendance_records = relationship("AttendanceRecord", back_populates="person")


class AttendanceRecord(Base):
    """One row = one recognition event (a person marked present)."""
    __tablename__ = "attendance_records"

    id            = Column(Integer, primary_key=True, index=True)
    person_id     = Column(Integer, ForeignKey("persons.id"), nullable=False)
    session_label = Column(String(100), nullable=True)   # e.g. "CS101 – Morning"
    marked_at     = Column(DateTime, default=datetime.utcnow, index=True)
    confidence    = Column(Float, nullable=True)          # 1 - face_distance
    location      = Column(String(100), nullable=True)    # room / camera label

    person = relationship("Person", back_populates="attendance_records")


class AuditLog(Base):
    """Immutable audit trail: every important action is logged here."""
    __tablename__ = "audit_logs"

    id         = Column(Integer, primary_key=True, index=True)
    actor      = Column(String(100), nullable=False)   # username or "system"
    action     = Column(String(100), nullable=False)   # e.g. "REGISTER_PERSON"
    target     = Column(String(200), nullable=True)    # e.g. person_id
    detail     = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
