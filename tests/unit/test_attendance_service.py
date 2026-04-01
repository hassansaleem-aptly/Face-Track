"""
tests/unit/test_attendance_service.py
Unit tests for attendance marking and de-duplication logic.
Run with:  pytest tests/unit/test_attendance_service.py -v
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

from services.attendance_service import mark_attendance, DEDUP_SECONDS
from db.models import AttendanceRecord, Person


def _make_person(pid="stu001"):
    p = Person()
    p.id = 1
    p.person_id = pid
    p.full_name = "Test Student"
    p.is_active = True
    return p


def test_mark_attendance_new_record():
    """Should create and return a new AttendanceRecord for a fresh mark."""
    db = MagicMock()
    person = _make_person()

    # Person found, no recent record
    db.query.return_value.filter.return_value.first.side_effect = [person, None]

    record = mark_attendance(db, "stu001", confidence=0.92)

    assert db.add.called
    assert db.commit.called


def test_mark_attendance_dedup():
    """Should return None (skip) if the person was already marked recently."""
    db = MagicMock()
    person = _make_person()
    recent_record = AttendanceRecord()
    recent_record.marked_at = datetime.utcnow() - timedelta(seconds=10)

    # Person found, then a recent record IS found → de-dup triggers
    db.query.return_value.filter.return_value.first.side_effect = [person, recent_record]

    result = mark_attendance(db, "stu001", confidence=0.88)

    assert result is None
    db.add.assert_not_called()


def test_mark_attendance_unknown_person():
    """Should return None when person_id doesn't exist in DB."""
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    result = mark_attendance(db, "ghost_id", confidence=0.5)

    assert result is None
    db.add.assert_not_called()
