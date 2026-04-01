"""
tests/integration/test_api_routes.py
Integration tests using FastAPI's TestClient.
Run with:  pytest tests/integration/ -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from db.database import Base, get_db

# ── In-memory SQLite for tests ────────────────────────────────────────────────
TEST_DB_URL = "sqlite:///./test_facetrack.db"

engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    """Create tables before each test and drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


# ── Tests ─────────────────────────────────────────────────────────────────────

def test_root_returns_200():
    """Landing page should load successfully."""
    response = client.get("/")
    assert response.status_code == 200


def test_register_person():
    """POST /api/persons/ should create a new person."""
    payload = {
        "full_name": "Hassan Saleem",
        "person_id": "hs001",
        "department": "Computer Science",
        "role": "student",
        "email": "hassan@example.com",
    }
    response = client.post("/api/persons/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["person_id"] == "hs001"
    assert data["full_name"] == "Hassan Saleem"


def test_register_duplicate_person():
    """Registering the same person_id twice should return 409."""
    payload = {"full_name": "Alice", "person_id": "alice01", "role": "student"}
    client.post("/api/persons/", json=payload)
    response = client.post("/api/persons/", json=payload)
    assert response.status_code == 409


def test_list_persons_empty():
    """GET /api/persons/ should return an empty list initially."""
    response = client.get("/api/persons/")
    assert response.status_code == 200
    assert response.json() == []


def test_today_attendance_empty():
    """GET /api/attendance/today should return 200 with empty records."""
    response = client.get("/api/attendance/today")
    assert response.status_code == 200
    data = response.json()
    assert "records" in data
    assert isinstance(data["records"], list)


def test_attendance_invalid_date():
    """GET /api/attendance/date/<bad> should return 400."""
    response = client.get("/api/attendance/date/not-a-date")
    assert response.status_code == 400


def test_reload_faces():
    """POST /api/attendance/reload-faces should succeed (even with empty dir)."""
    response = client.post("/api/attendance/reload-faces")
    assert response.status_code == 200
