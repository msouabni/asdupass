"""CRUD routers for subjects, courses, events."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import authenticate, require_parent
from app.db import get_db
from app.models import domain, orm

# ----- Subjects -----

subjects_router = APIRouter(prefix="/subjects", tags=["subjects"])


@subjects_router.get("", response_model=list[domain.SubjectRead])
def list_subjects(db: Session = Depends(get_db), _: str = Depends(authenticate)):
    return db.query(orm.Subject).all()


@subjects_router.post("", response_model=domain.SubjectRead, status_code=201)
def create_subject(
    payload: domain.SubjectBase,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    if db.get(orm.Subject, payload.id):
        raise HTTPException(409, f"Subject {payload.id} exists")
    subject = orm.Subject(**payload.model_dump())
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject


@subjects_router.delete("/{subject_id}", status_code=204)
def delete_subject(
    subject_id: str, db: Session = Depends(get_db), _: str = Depends(require_parent)
):
    obj = db.get(orm.Subject, subject_id)
    if not obj:
        raise HTTPException(404)
    db.delete(obj)
    db.commit()


# ----- Courses -----

courses_router = APIRouter(prefix="/courses", tags=["courses"])


@courses_router.get("", response_model=list[domain.CourseRead])
def list_courses(db: Session = Depends(get_db), _: str = Depends(authenticate)):
    return db.query(orm.Course).all()


@courses_router.post("", response_model=domain.CourseRead, status_code=201)
def create_course(
    payload: domain.CourseBase,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    if db.get(orm.Course, payload.id):
        raise HTTPException(409, f"Course {payload.id} exists")
    if not db.get(orm.Subject, payload.subject_id):
        raise HTTPException(400, f"Subject {payload.subject_id} unknown")
    course = orm.Course(**payload.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


@courses_router.delete("/{course_id}", status_code=204)
def delete_course(course_id: str, db: Session = Depends(get_db), _: str = Depends(require_parent)):
    obj = db.get(orm.Course, course_id)
    if not obj:
        raise HTTPException(404)
    db.delete(obj)
    db.commit()


# ----- Events -----

events_router = APIRouter(prefix="/events", tags=["events"])


@events_router.get("", response_model=list[domain.EventRead])
def list_events(db: Session = Depends(get_db), _: str = Depends(authenticate)):
    return db.query(orm.Event).order_by(orm.Event.event_date).all()


@events_router.post("", response_model=domain.EventRead, status_code=201)
def create_event(
    payload: domain.EventCreate,
    db: Session = Depends(get_db),
    _: str = Depends(require_parent),
):
    if not db.get(orm.Subject, payload.subject_id):
        raise HTTPException(400, f"Subject {payload.subject_id} unknown")
    event = orm.Event(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@events_router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), _: str = Depends(require_parent)):
    obj = db.get(orm.Event, event_id)
    if not obj:
        raise HTTPException(404)
    db.delete(obj)
    db.commit()
