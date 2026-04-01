# Changelog

All notable changes to FaceTrack are documented here.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).  
Versioning follows [Semantic Versioning](https://semver.org/).

---

## [2.0.0] – 2026-04-02

### ⚡ Major Rewrite — FaceTrack v2

This release replaces the original monolithic Flask prototype with a production-grade FastAPI service.

### Added
- **FastAPI** backend with automatic OpenAPI docs (`/docs`, `/redoc`)
- **JWT authentication** for all admin endpoints
- **SQLAlchemy ORM** with proper models: `Person`, `AttendanceRecord`, `AuditLog`
- **`/api/attendance/scan-frame`** — accepts any JPEG/PNG frame from browser or IoT camera
- **CSV & Excel export** endpoints (`/api/reports/export/csv`, `/api/reports/export/excel`)
- **Email report delivery** via configurable SMTP (`/api/reports/email`)
- **Per-person attendance summary** with configurable date range
- **De-duplication guard** — prevents duplicate rows within a configurable time window
- **Audit log** — every admin action is recorded immutably
- **Soft-delete** for persons — history is preserved on deactivation
- **Unit + integration tests** with `pytest` and FastAPI `TestClient`
- **GitHub Actions CI** — runs tests on Python 3.11 and 3.12
- **`scripts/create_admin.py`** — CLI tool to seed the first admin user
- `CONTRIBUTING.md`, issue templates, PR template, `CHANGELOG.md`

### Changed
- Migrated from Flask → **FastAPI**
- Hardcoded Windows path (`D:\BACKUP\...`) replaced with configurable `TRAINING_IMAGES_DIR`
- All settings now come from `.env` via **pydantic-settings**
- Database schema redesigned (normalized, relational, with foreign keys)
- `attendance.csv` flat-file replaced by SQLite with proper ORM

### Removed
- Hardcoded credentials and file paths
- Commented-out dead code blocks
- Duplicate `click` entry in `requirements.txt`

---

## [1.0.0] – 2024-01-01  *(original prototype)*

### Added
- Flask web app with webcam-based face capture
- OpenCV LBPH model training
- SQLite attendance logging
- CSV attendance export
- Basic HTML dashboard
