"""Admin endpoints: seed and CSV ingest."""

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.auth import require_parent
from app.db import get_db
from app.services.ingest import ingest_courses_csv
from app.services.seed import seed_v0

admin_router = APIRouter(prefix="/admin", tags=["admin"])


@admin_router.post("/seed")
def seed_endpoint(db: Session = Depends(get_db), _: str = Depends(require_parent)):
    counts = seed_v0(db)
    return {"status": "ok", "added": counts}


@admin_router.post("/ingest/csv")
async def ingest_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    text = (await file.read()).decode("utf-8")
    result = ingest_courses_csv(db, text)
    return result
