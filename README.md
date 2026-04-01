<div align="center">

<img src="static/images/key-person.png" alt="FaceTrack Logo" width="120" />

# FaceTrack

**Production-grade facial recognition attendance system — built for the real world.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.9-5C3EE8?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![SQLite](https://img.shields.io/badge/SQLite-ORM-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-F7C948?style=flat-square)](LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/hassansaleem-aptly/facetrack/ci.yml?style=flat-square&label=CI)](https://github.com/hassansaleem-aptly/facetrack/actions)

*Register faces once. Mark attendance forever — automatically, accurately, instantly.*

[Live Demo](#) · [API Docs](#api-reference) · [Report a Bug](https://github.com/hassansaleem-aptly/facetrack/issues) · [Request a Feature](https://github.com/hassansaleem-aptly/facetrack/issues)

</div>

---

## What Is FaceTrack?

FaceTrack is a **REST API-first attendance system** that uses real-time facial recognition to mark people present — no ID cards, no QR codes, no manual roll calls.

Point any camera at the room. FaceTrack identifies every face in milliseconds, de-duplicates repeat detections, logs each record to a relational database, and makes the data immediately available via REST endpoints or exportable as CSV/Excel.

It was built as a direct answer to a real problem: manual attendance is slow, error-prone, and easy to fake. FaceTrack solves all three at once.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
- [API Reference](#api-reference)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Running Tests](#running-tests)
- [Use Cases](#use-cases)
- [Contributing](#contributing)
- [License](#license)

---

## Features

### Core
- **Real-time face recognition** using 128-D dlib embeddings via the `face_recognition` library
- **Frame-based API** — send any JPEG/PNG from a browser, kiosk, or IoT camera; get recognition results back instantly
- **Smart de-duplication** — prevents the same person being logged twice within a configurable time window
- **Confidence scoring** — every attendance record stores the match confidence (0–1 scale)

### Data & Reporting
- **SQLAlchemy ORM** with normalized schema: `Person`, `AttendanceRecord`, `AuditLog`
- **CSV & Excel export** for any date range via a single API call
- **Email delivery** — schedule or trigger reports sent directly to stakeholders
- **Per-person summaries** — attendance rate, session history, configurable lookback period

### Security & Operations
- **JWT authentication** — all admin endpoints are token-protected
- **bcrypt password hashing** — no plain-text secrets
- **Immutable audit log** — every action (register, deactivate, enroll face) is recorded
- **Soft delete** — deactivating a person preserves their attendance history
- **Environment-based config** — zero hardcoded values; all settings via `.env`

### Developer Experience
- **Auto-generated API docs** at `/docs` (Swagger UI) and `/redoc`
- **Unit + integration tests** with `pytest` and FastAPI `TestClient`
- **GitHub Actions CI** — tests run on every push across Python 3.11 & 3.12
- **Modular architecture** — swap out the DB, swap out the camera source, without touching recognition logic

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FaceTrack v2.0                              │
│                      FastAPI REST Backend                           │
│                                                                     │
│   /api/auth        /api/persons      /api/attendance  /api/reports  │
│        │                │                  │               │        │
│        └────────────────┴──────────────────┴───────────────┘        │
│                                   │                                 │
│              ┌────────────────────┼────────────────────┐            │
│              ▼                    ▼                    ▼            │
│     RecognitionService    AttendanceService      ReportService      │
│     (face_recognition     (mark + dedup          (CSV / Excel /     │
│      + OpenCV)             + history)             Email)            │
│              │                    │                                 │
│              └────────────────────┘                                 │
│                         │                                           │
│                  SQLAlchemy ORM                                     │
│          ┌───────────────┼───────────────┐                          │
│          ▼               ▼               ▼                          │
│       Person      AttendanceRecord    AuditLog                      │
│     (SQLite / PostgreSQL)                                           │
└─────────────────────────────────────────────────────────────────────┘

Camera / Browser  ──POST /api/attendance/scan-frame──▶  Recognition
                                                            │
                                                    Mark Attendance
                                                            │
                                                       SQLite DB
```

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| **API Framework** | FastAPI 0.111 | Async, type-safe, auto-docs out of the box |
| **Face Recognition** | face-recognition + dlib | Industry-standard 128-D embeddings, proven accuracy |
| **Computer Vision** | OpenCV 4.9 | Frame decode, resize, annotation |
| **ORM / DB** | SQLAlchemy 2 + SQLite | Clean models, easy migration to PostgreSQL |
| **Auth** | JWT (python-jose) + bcrypt | Stateless, secure, industry standard |
| **Config** | pydantic-settings | Type-validated env vars, `.env` support |
| **Reporting** | Pandas + openpyxl | CSV/Excel generation in memory |
| **Testing** | pytest + httpx | Unit + integration coverage |
| **CI** | GitHub Actions | Automated test runs on every push |

---

## Screenshots

### System Dashboard

![System Dashboard](static/screenshots/screenshot-1.jpeg)

The main dashboard gives a real-time overview of today's attendance count, recent activity, and quick-action buttons.

---

### Register New Person

![Register New Person](static/screenshots/screenshot-2.jpeg)

Enroll a student, staff member, or visitor with their ID, name, department, and role.

---

### Face Enrollment

![Face Capture](static/screenshots/screenshot-3.jpeg)

Upload or capture a clear, front-facing photo. FaceTrack validates that exactly one face is present before saving.

---

### Live Attendance Scanning

![Attendance Scanning](static/screenshots/screenshot-4.jpeg)

Stream camera frames to the `/scan-frame` endpoint. Recognised faces are highlighted with a bounding box and confidence score in real time.

---

### Daily Attendance Report

![Daily Report](static/screenshots/screenshot-5.jpeg)

Filter attendance by date, session, or department. Export to CSV or Excel with one click.

---

### Person Summary View

![Person Summary](static/screenshots/screenshot-6.jpeg)

Drill down into any individual's attendance history — total sessions, rate over 30/60/90 days, and per-session timestamps.

---

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- `cmake` (required to compile dlib)
- A webcam **or** any camera that can POST JPEG frames to an HTTP endpoint

**Install system dependencies:**

```bash
# Ubuntu / Debian
sudo apt-get install cmake libopenblas-dev liblapack-dev

# macOS (Homebrew)
brew install cmake openblas

# Windows
# Install Visual Studio Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/
```

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/hassansaleem-aptly/facetrack.git
cd facetrack

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Open .env and set SECRET_KEY at minimum

# 5. Create your first admin user
python scripts/create_admin.py \
  --username admin \
  --password yourpassword \
  --email admin@example.com

# 6. Start the server
uvicorn main:app --reload
```

The API is now running at **http://localhost:8000**  
Interactive API docs: **http://localhost:8000/docs**

---

## API Reference

A full interactive reference is available at `/docs` once the server is running. Key endpoints:

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/login` | Get a JWT access token |

### Persons
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/persons/` | Register a new person |
| `POST` | `/api/persons/{id}/enroll-face` | Upload face photo for recognition |
| `GET`  | `/api/persons/` | List all registered persons |
| `GET`  | `/api/persons/{id}` | Get a single person |
| `DELETE` | `/api/persons/{id}` | Soft-delete (deactivate) a person |

### Attendance
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/attendance/scan-frame` | Submit a camera frame for recognition + mark attendance |
| `GET`  | `/api/attendance/today` | Today's full attendance list |
| `GET`  | `/api/attendance/date/{YYYY-MM-DD}` | Attendance for a specific date |
| `POST` | `/api/attendance/reload-faces` | Refresh the in-memory face cache |

### Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/api/reports/export/csv` | Download CSV for a date range |
| `GET`  | `/api/reports/export/excel` | Download Excel for a date range |
| `POST` | `/api/reports/email` | E-mail a CSV report to recipients |
| `GET`  | `/api/reports/summary/{person_id}` | Per-person attendance summary |

---

## Project Structure

```
facetrack/
│
├── main.py                        # FastAPI app entry point
├── requirements.txt               # Python dependencies
├── pyproject.toml                 # Ruff + pytest config
├── .env.example                   # Environment variable template
├── LICENSE                        # MIT License
├── README.md                      # You are here
├── CONTRIBUTING.md                # Contribution guide
├── CHANGELOG.md                   # Version history
├── SECURITY.md                    # Vulnerability disclosure policy
│
├── core/
│   ├── config.py                  # Centralised settings (pydantic-settings)
│   └── security.py                # JWT creation/verification, bcrypt
│
├── api/
│   ├── routers/
│   │   ├── auth.py                # Login → JWT token
│   │   ├── persons.py             # Person CRUD + face enrollment
│   │   ├── attendance.py          # Frame scanning + attendance query
│   │   └── reports.py             # CSV/Excel export + email
│   └── schemas/
│       └── schemas.py             # Pydantic request/response models
│
├── services/
│   ├── recognition_service.py     # Face encoding, matching, registration
│   ├── attendance_service.py      # Mark attendance, de-dup, daily report
│   └── report_service.py          # CSV/Excel generation, email delivery
│
├── db/
│   ├── database.py                # SQLAlchemy engine + session + init_db()
│   └── models.py                  # ORM models: Person, AttendanceRecord, AuditLog
│
├── utils/
│   └── frame_utils.py             # OpenCV frame annotation helpers
│
├── scripts/
│   └── create_admin.py            # CLI tool: seed first admin user
│
├── tests/
│   ├── unit/
│   │   ├── test_recognition_service.py
│   │   └── test_attendance_service.py
│   └── integration/
│       └── test_api_routes.py
│
├── training_images/               # Reference face photos (gitignored)
├── static/                        # CSS, JS, images, screenshots
├── templates/                     # Jinja2 HTML templates
│
└── .github/
    ├── workflows/ci.yml           # GitHub Actions (test on push)
    ├── ISSUE_TEMPLATE/            # Bug report + feature request templates
    └── PULL_REQUEST_TEMPLATE.md
```

---

## Configuration

All configuration is handled through environment variables. Copy `.env.example` to `.env` and adjust:

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | *(required)* | JWT signing secret — use a long random string |
| `DATABASE_URL` | `sqlite:///./facetrack.db` | SQLAlchemy connection URL |
| `RECOGNITION_THRESHOLD` | `0.50` | Face distance threshold (lower = stricter) |
| `TRAINING_IMAGES_DIR` | `training_images` | Directory for reference face photos |
| `SMTP_HOST` | `smtp.gmail.com` | SMTP server for email reports |
| `SMTP_USER` | *(empty)* | SMTP login (Gmail address) |
| `SMTP_PASSWORD` | *(empty)* | SMTP app password |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | JWT token lifetime |

> **Tip:** For higher security environments (e.g. access control), set `RECOGNITION_THRESHOLD=0.40`.

---

## Running Tests

```bash
# All tests
pytest

# Unit tests only
pytest tests/unit/ -v

# Integration tests only
pytest tests/integration/ -v

# With coverage report
pytest --cov=. --cov-report=term-missing
```

---

## Use Cases

| Environment | How FaceTrack Is Used |
|---|---|
| **University** | Automatic attendance for lectures — no roll calls, no proxies |
| **Corporate office** | Daily employee check-in at entry kiosks |
| **School** | Morning assembly attendance, class-by-class session tracking |
| **Co-working space** | Member check-in without app or card |
| **Events / Conferences** | Gate attendance tracking for registered attendees |

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.

Bug reports and feature requests go in [GitHub Issues](https://github.com/hassansaleem-aptly/facetrack/issues).

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

Copyright © 2026 [Hassan Saleem](https://github.com/hassansaleem-aptly)

---

<div align="center">

Built with precision by [Hassan Saleem](https://github.com/hassansaleem-aptly)

⭐ If FaceTrack saved you time, a star means a lot.

</div>
