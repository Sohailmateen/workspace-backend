
from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from workspace_backend.database.connection import engine

router = APIRouter(tags=["Health"])


@router.get("/live")
def liveness_check():
    return {
        "status": "alive"
    }


@router.get("/ready")
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Service unavailable"
        )
