"""CSV ingestion service for parent Excel exports.

Expected CSV schema (UTF-8, comma-separated, header row):
    subject_id, subject_name, ue_coefficient, course_id, course_title, introduction_date, weight, difficulty

`introduction_date` must be ISO format (YYYY-MM-DD).

Usage:
    POST /ingest/csv with multipart file upload.
"""

from io import StringIO

import pandas as pd
from sqlalchemy.orm import Session

from app.models import orm

REQUIRED_COLUMNS = [
    "subject_id",
    "subject_name",
    "course_id",
    "course_title",
    "introduction_date",
]


def ingest_courses_csv(db: Session, csv_text: str) -> dict:
    df = pd.read_csv(StringIO(csv_text))
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    subjects_added = 0
    courses_added = 0
    errors: list[str] = []

    for idx, row in df.iterrows():
        sid = str(row["subject_id"]).strip()
        if not db.get(orm.Subject, sid):
            db.add(
                orm.Subject(
                    id=sid,
                    name=str(row["subject_name"]),
                    ue_coefficient=float(row.get("ue_coefficient", 1.0) or 1.0),
                    exam_format="qcm",
                )
            )
            subjects_added += 1

        cid = str(row["course_id"]).strip()
        if db.get(orm.Course, cid):
            continue
        try:
            db.add(
                orm.Course(
                    id=cid,
                    subject_id=sid,
                    title=str(row["course_title"]),
                    introduction_date=pd.to_datetime(row["introduction_date"]).date(),
                    weight=float(row.get("weight", 1.0) or 1.0),
                    difficulty=int(row.get("difficulty", 3) or 3),
                )
            )
            courses_added += 1
        except Exception as exc:  # noqa: BLE001
            errors.append(f"Row {idx}: {exc}")

    db.commit()
    return {
        "subjects_added": subjects_added,
        "courses_added": courses_added,
        "errors": errors,
    }
