"""Milestone 4 Admin & Evaluation API router protected by verify_admin."""

from fastapi import APIRouter, Depends

from app.core.config import settings
from app.db.persistence import fetch_admin_task_snapshot
from app.routers.auth import verify_admin
from app.services.telemetry import get_telemetry_summary

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/overview")
def get_admin_overview(admin: dict = Depends(verify_admin)):
    """Returns operational telemetry, evaluation metrics, and persisted task snapshot (Admin only)."""
    summary = get_telemetry_summary()
    db_tasks = fetch_admin_task_snapshot(raw_token=admin.get("_raw_token"), limit=25)
    return {
        "admin_email": admin.get("email"),
        "model": settings.gemini_model,
        "telemetry": summary,
        "recent_db_tasks": db_tasks,
    }
