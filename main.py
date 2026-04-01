"""
FaceTrack – Real-Time Face Recognition Attendance System
Author  : Hassan Saleem (github.com/hassansaleem-aptly)
License : MIT
"""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api.routers import attendance, persons, reports, auth
from db.database import init_db
from core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle hook."""
    init_db()          # create tables if they don't exist yet
    yield              # app runs here
    # (add cleanup if needed, e.g. close camera handles)


app = FastAPI(
    title="FaceTrack API",
    description="Production-grade facial-recognition attendance system.",
    version="2.0.0",
    contact={
        "name": "Hassan Saleem",
        "url": "https://github.com/hassansaleem-aptly",
    },
    license_info={"name": "MIT"},
    lifespan=lifespan,
)

# ── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files & templates ─────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router,       prefix="/api/auth",       tags=["Auth"])
app.include_router(persons.router,    prefix="/api/persons",    tags=["Persons"])
app.include_router(attendance.router, prefix="/api/attendance", tags=["Attendance"])
app.include_router(reports.router,    prefix="/api/reports",    tags=["Reports"])


# ── UI entry-point ─────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
