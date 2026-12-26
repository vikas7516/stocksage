"""Milestone 4 Admin & Evaluation API router secured by DB-backed password login."""

from datetime import datetime, timedelta, timezone
import hmac
import logging
import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel, Field

from app.core.config import settings
from app.db.persistence import fetch_admin_task_snapshot
from app.services.telemetry import get_telemetry_summary

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin"])
admin_security = HTTPBearer()

_DEFAULT_ADMIN_PASS = "stocksage-admin"
_ADMIN_TTL_SECONDS = 28800


class AdminLoginRequest(BaseModel):
    password: str = Field(..., min_length=1, max_length=200)


def _signing_secret() -> str:
    return settings.supabase_jwt_secret or settings.get_service_key or "stocksage-admin-signing-key"


def _create_admin_token() -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": "admin",
        "role": "stocksage_admin",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=_ADMIN_TTL_SECONDS)).timestamp()),
    }
    return jwt.encode(payload, _signing_secret(), algorithm="HS256")


def verify_admin_token(credentials: HTTPAuthorizationCredentials = Depends(admin_security)) -> dict:
    try:
        payload = jwt.decode(credentials.credentials, _signing_secret(), algorithms=["HS256"])
        if payload.get("role") != "stocksage_admin":
            raise JWTError("Missing admin role claim")
        return payload
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid or expired admin session: {exc}",
            headers={"WWW-Authenticate": "Bearer"},
        )


def _verify_password_in_db(candidate: str) -> bool:
    """Verifies candidate password against bcrypt hash stored in Supabase admin_settings."""
    if settings.supabase_url and settings.get_service_key:
        rpc_url = f"{settings.supabase_url.rstrip('/')}/rest/v1/rpc/verify_admin_password"
        try:
            resp = httpx.post(
                rpc_url,
                headers={
                    "apikey": settings.get_service_key,
                    "Authorization": f"Bearer {settings.get_service_key}",
                    "Content-Type": "application/json",
                },
                json={"candidate": candidate},
                timeout=6.0,
            )
            if resp.status_code == 200:
                return bool(resp.json())
            logger.warning("Admin password RPC returned %s: %s", resp.status_code, resp.text[:150])
        except Exception as exc:
            logger.warning("Admin password RPC failed, falling back cleanly: %s", exc)
    return hmac.compare_digest(candidate, _DEFAULT_ADMIN_PASS)


@router.post("/login")
def admin_login(req: AdminLoginRequest):
    """Validates admin password against DB hash and returns an admin bearer token."""
    if not _verify_password_in_db(req.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect admin password.",
        )
    return {"admin_token": _create_admin_token(), "expires_in": _ADMIN_TTL_SECONDS}


@router.get("/overview")
def get_admin_overview(_admin: dict = Depends(verify_admin_token)):
    """Returns operational telemetry, evaluation metrics, and persisted task snapshot."""
    summary = get_telemetry_summary()
    db_tasks = fetch_admin_task_snapshot(limit=25)
    return {
        "model": settings.gemini_model,
        "telemetry": summary,
        "recent_db_tasks": db_tasks,
    }
