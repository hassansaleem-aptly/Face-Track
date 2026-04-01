"""
api/routers/auth.py
Login endpoint – returns a JWT token used to protect all other routes.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.schemas.schemas import LoginRequest, TokenResponse
from core.security import verify_password, create_access_token
from db.database import get_db
from db.models import AdminUser

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """
    Authenticate an admin user and return a JWT access token.

    The token must be sent as `Authorization: Bearer <token>` on
    protected endpoints.
    """
    user = db.query(AdminUser).filter(AdminUser.username == payload.username).first()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password.",
        )

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled.")

    token = create_access_token({"sub": user.username})
    return TokenResponse(access_token=token)
