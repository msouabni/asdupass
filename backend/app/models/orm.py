"""SQLAlchemy ORM models for asdupass.

V0 design notes:
- Single-tenant (one Student row expected) but schema supports multi.
- JSON columns for scope and rule_params keep the constraint language extensible
  without schema migrations for every new rule_type.
- EventLog is append-only and feeds the future predictive-proxies module.
"""

from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Subject(Base):
    """An academic subject (UE) — e.g. UE5, biostatistiques, anatomie."""

    __tablename__ = "subjects"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    ue_coefficient: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    exam_format: Mapped[str] = mapped_column(String(32), default="qcm")  # qcm|redac|mixte
    final_exam_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    courses: Mapped[list["Course"]] = relationship(back_populates="subject", cascade="all, delete")
    events: Mapped[list["Event"]] = relationship(back_populates="subject", cascade="all, delete")


class Course(Base):
    """A specific course or chapter within a subject."""

    __tablename__ = "courses"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    subject_id: Mapped[str] = mapped_column(ForeignKey("subjects.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    introduction_date: Mapped[date] = mapped_column(Date, nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    difficulty: Mapped[int] = mapped_column(Integer, default=3)  # 1..5

    subject: Mapped[Subject] = relationship(back_populates="courses")


class Event(Base):
    """A calendar event tied to a subject — TD, examen blanc, examen final."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject_id: Mapped[str] = mapped_column(ForeignKey("subjects.id"), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), nullable=False)  # td|examen_blanc|examen_final
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    note: Mapped[str | None] = mapped_column(String(500), nullable=True)

    subject: Mapped[Subject] = relationship(back_populates="events")


class Student(Base):
    """The student to plan for. V0 expects a single row."""

    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    chronotype: Mapped[str] = mapped_column(String(16), default="mixte")  # matin|soir|mixte
    concentration_minutes: Mapped[int] = mapped_column(Integer, default=50)
    rest_days: Mapped[list] = mapped_column(JSON, default=list)  # ["sunday"]
    recurring_unavailable: Mapped[list] = mapped_column(JSON, default=list)
    # State (denormalized for V0)
    fatigue_indicator: Mapped[float] = mapped_column(Float, default=0.0)
    level_per_subject: Mapped[dict] = mapped_column(JSON, default=dict)


class StudySession(Base):
    """A planned or executed study session.

    Past sessions are immutable (replan never modifies them).
    """

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.id"), nullable=False)
    planned_for: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    course_ids: Mapped[list] = mapped_column(JSON, default=list)
    kind: Mapped[str] = mapped_column(String(32), default="first_pass")
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)

    # Execution state — null until the student logs
    actual_start: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completion: Mapped[float | None] = mapped_column(Float, nullable=True)  # 0..1
    perceived_difficulty: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 1..5
    productive: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


class Constraint(Base):
    """A scheduling constraint, hard or soft.

    The `predicate` JSON encodes `{rule_type, rule_params}`. The runtime resolves
    rule_type against the registry in app.solver.rules.
    """

    __tablename__ = "constraints"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    family: Mapped[str] = mapped_column(String(32), nullable=False)
    category: Mapped[str] = mapped_column(String(8), nullable=False)  # hard|soft
    scope: Mapped[dict] = mapped_column(JSON, default=dict)
    predicate: Mapped[dict] = mapped_column(JSON, nullable=False)
    penalty_weight: Mapped[float] = mapped_column(Float, default=1.0)
    rationale: Mapped[str] = mapped_column(String(500), default="")
    authored_by: Mapped[str] = mapped_column(String(16), default="parent")
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class EventLog(Base):
    """Append-only event log feeding observability and future predictive proxies."""

    __tablename__ = "event_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    kind: Mapped[str] = mapped_column(String(64), nullable=False)
    student_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
