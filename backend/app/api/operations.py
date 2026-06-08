"""Routers: students, constraints, sessions (planned + logged), plan generation."""

from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.api.auth import authenticate, require_parent
from app.config import settings
from app.db import get_db
from app.models import domain, orm
from app.solver.planner import PlanGenerator

# ----- Students -----

students_router = APIRouter(prefix="/students", tags=["students"])


@students_router.get("", response_model=list[domain.StudentRead])
def list_students(db: Session = Depends(get_db), _: str = Depends(authenticate)):
    return db.query(orm.Student).all()


@students_router.post("", response_model=domain.StudentRead, status_code=201)
def create_student(
    payload: domain.StudentBase,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    if db.get(orm.Student, payload.id):
        raise HTTPException(409)
    student = orm.Student(**payload.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@students_router.get("/{student_id}", response_model=domain.StudentRead)
def get_student(student_id: str, db: Session = Depends(get_db), _: str = Depends(authenticate)):
    obj = db.get(orm.Student, student_id)
    if not obj:
        raise HTTPException(404)
    return obj


# ----- Constraints -----

constraints_router = APIRouter(prefix="/constraints", tags=["constraints"])


@constraints_router.get("", response_model=list[domain.ConstraintRead])
def list_constraints(db: Session = Depends(get_db), _: str = Depends(authenticate)):
    return db.query(orm.Constraint).all()


@constraints_router.post("", response_model=domain.ConstraintRead, status_code=201)
def create_constraint(
    payload: domain.ConstraintBase,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    if db.get(orm.Constraint, payload.id):
        raise HTTPException(409)
    c = orm.Constraint(**payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@constraints_router.delete("/{cid}", status_code=204)
def delete_constraint(cid: str, db: Session = Depends(get_db), _: str = Depends(require_parent)):
    obj = db.get(orm.Constraint, cid)
    if not obj:
        raise HTTPException(404)
    db.delete(obj)
    db.commit()


@constraints_router.patch("/{cid}", response_model=domain.ConstraintRead)
def toggle_constraint(
    cid: str,
    active: bool,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    obj = db.get(orm.Constraint, cid)
    if not obj:
        raise HTTPException(404)
    obj.active = active
    db.commit()
    db.refresh(obj)
    return obj


# ----- Sessions -----

sessions_router = APIRouter(prefix="/sessions", tags=["sessions"])


@sessions_router.get("", response_model=list[domain.SessionRead])
def list_sessions(
    student_id: str,
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
    _: str = Depends(authenticate),
):
    q = db.query(orm.StudySession).filter(orm.StudySession.student_id == student_id)
    if from_date:
        q = q.filter(orm.StudySession.planned_for >= datetime.combine(from_date, datetime.min.time()))
    if to_date:
        q = q.filter(orm.StudySession.planned_for <= datetime.combine(to_date, datetime.max.time()))
    sessions = q.order_by(orm.StudySession.planned_for).all()
    # add student_id explicitly so the response model is happy
    return [
        domain.SessionRead(
            id=s.id,
            student_id=s.student_id,
            planned_for=s.planned_for,
            course_ids=s.course_ids or [],
            kind=s.kind,
            duration_minutes=s.duration_minutes,
            actual_start=s.actual_start,
            completion=s.completion,
            perceived_difficulty=s.perceived_difficulty,
            productive=s.productive,
            note=s.note,
        )
        for s in sessions
    ]


@sessions_router.get("/today", response_model=list[domain.SessionRead])
def today_sessions(
    student_id: str, db: Session = Depends(get_db), _: str = Depends(authenticate)
):
    today = date.today()
    start = datetime.combine(today, datetime.min.time())
    end = datetime.combine(today, datetime.max.time())
    sessions = (
        db.query(orm.StudySession)
        .filter(
            and_(
                orm.StudySession.student_id == student_id,
                orm.StudySession.planned_for >= start,
                orm.StudySession.planned_for <= end,
            )
        )
        .order_by(orm.StudySession.planned_for)
        .all()
    )
    return [
        domain.SessionRead(
            id=s.id,
            student_id=s.student_id,
            planned_for=s.planned_for,
            course_ids=s.course_ids or [],
            kind=s.kind,
            duration_minutes=s.duration_minutes,
            actual_start=s.actual_start,
            completion=s.completion,
            perceived_difficulty=s.perceived_difficulty,
            productive=s.productive,
            note=s.note,
        )
        for s in sessions
    ]


@sessions_router.post("/{session_id}/log", response_model=domain.SessionRead)
def log_session(
    session_id: int,
    payload: domain.SessionLog,
    db: Session = Depends(get_db),
    _: str = Depends(authenticate),
):
    obj = db.get(orm.StudySession, session_id)
    if not obj:
        raise HTTPException(404)
    obj.completion = payload.completion
    obj.perceived_difficulty = payload.perceived_difficulty
    obj.productive = payload.productive
    obj.note = payload.note
    obj.actual_start = payload.actual_start or datetime.utcnow()
    db.add(
        orm.EventLog(
            kind="session_logged",
            student_id=obj.student_id,
            payload={
                "session_id": obj.id,
                "completion": obj.completion,
                "productive": obj.productive,
            },
        )
    )
    db.commit()
    db.refresh(obj)
    return domain.SessionRead(
        id=obj.id,
        student_id=obj.student_id,
        planned_for=obj.planned_for,
        course_ids=obj.course_ids or [],
        kind=obj.kind,
        duration_minutes=obj.duration_minutes,
        actual_start=obj.actual_start,
        completion=obj.completion,
        perceived_difficulty=obj.perceived_difficulty,
        productive=obj.productive,
        note=obj.note,
    )


# ----- Plan -----

plan_router = APIRouter(prefix="/plan", tags=["plan"])


@plan_router.post("/generate", response_model=domain.PlanResponse)
def generate_plan(
    payload: domain.PlanRequest,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    start = payload.start_date or date.today()
    horizon = payload.horizon_days or settings.solver_horizon_days

    # Wipe future-only sessions for this student (past is immutable)
    cutoff = datetime.combine(start, datetime.min.time())
    db.query(orm.StudySession).filter(
        orm.StudySession.student_id == payload.student_id,
        orm.StudySession.planned_for >= cutoff,
        orm.StudySession.actual_start.is_(None),
    ).delete(synchronize_session=False)

    gen = PlanGenerator(db)
    result = gen.generate(payload.student_id, start, horizon)
    for s in result["sessions"]:
        db.add(s)
    db.add(
        orm.EventLog(
            kind="plan_generated",
            student_id=payload.student_id,
            payload={
                "start": start.isoformat(),
                "horizon": horizon,
                "sessions_count": len(result["sessions"]),
                "solver_meta": result["solver_meta"],
            },
        )
    )
    db.commit()

    sessions_dto = [
        domain.SessionPlanned(
            id=s.id,
            planned_for=s.planned_for,
            course_ids=s.course_ids,
            kind=s.kind,
            duration_minutes=s.duration_minutes,
        )
        for s in result["sessions"]
    ]
    return domain.PlanResponse(
        student_id=payload.student_id,
        start_date=start,
        horizon_days=horizon,
        sessions=sessions_dto,
        solver_meta=result["solver_meta"],
        violated_soft=result["violated_soft"],
    )
