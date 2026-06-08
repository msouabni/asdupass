"""Pydantic schemas used by the API layer.

Schemas mirror ORM shapes but with validation, optionality, and creation/read variants.
"""

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

# ----- Subject -----


class SubjectBase(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    name: str
    ue_coefficient: float = 1.0
    exam_format: Literal["qcm", "redac", "mixte"] = "qcm"
    final_exam_date: date | None = None


class SubjectRead(SubjectBase):
    model_config = ConfigDict(from_attributes=True)


# ----- Course -----


class CourseBase(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    subject_id: str
    title: str
    introduction_date: date
    weight: float = 1.0
    difficulty: int = Field(default=3, ge=1, le=5)


class CourseRead(CourseBase):
    model_config = ConfigDict(from_attributes=True)


# ----- Event -----


class EventBase(BaseModel):
    subject_id: str
    kind: Literal["td", "examen_blanc", "examen_final"]
    event_date: date
    note: str | None = None


class EventCreate(EventBase):
    pass


class EventRead(EventBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ----- Student -----


class StudentBase(BaseModel):
    id: str
    name: str
    chronotype: Literal["matin", "soir", "mixte"] = "mixte"
    concentration_minutes: int = 50
    rest_days: list[str] = []
    recurring_unavailable: list[dict[str, Any]] = []


class StudentRead(StudentBase):
    fatigue_indicator: float = 0.0
    level_per_subject: dict[str, float] = {}
    model_config = ConfigDict(from_attributes=True)


# ----- Session -----


class SessionPlanned(BaseModel):
    id: int | None = None
    planned_for: datetime
    course_ids: list[str]
    kind: Literal["first_pass", "review", "consolidation", "mock_exam"]
    duration_minutes: int
    model_config = ConfigDict(from_attributes=True)


class SessionLog(BaseModel):
    """Payload to log execution of a planned session."""

    completion: float = Field(ge=0.0, le=1.0)
    perceived_difficulty: int | None = Field(default=None, ge=1, le=5)
    productive: bool | None = None
    note: str | None = None
    actual_start: datetime | None = None


class SessionRead(SessionPlanned):
    student_id: str
    actual_start: datetime | None = None
    completion: float | None = None
    perceived_difficulty: int | None = None
    productive: bool | None = None
    note: str | None = None


# ----- Constraint -----


Family = Literal[
    "temporal",
    "capacity",
    "repetition",
    "relational",
    "conditional",
    "preferential",
    "personal",
]


class ConstraintBase(BaseModel):
    id: str
    family: Family
    category: Literal["hard", "soft"]
    scope: dict[str, Any] = {}
    predicate: dict[str, Any]  # {rule_type: str, rule_params: dict}
    penalty_weight: float = 1.0
    rationale: str = ""
    authored_by: Literal["parent", "tutor", "student", "system"] = "parent"
    active: bool = True


class ConstraintRead(ConstraintBase):
    model_config = ConfigDict(from_attributes=True)


# ----- Plan -----


class PlanRequest(BaseModel):
    student_id: str
    horizon_days: int = 28
    start_date: date | None = None  # default today


class PlanResponse(BaseModel):
    student_id: str
    start_date: date
    horizon_days: int
    sessions: list[SessionPlanned]
    solver_meta: dict[str, Any] = {}
    violated_soft: list[dict[str, Any]] = []


# ----- Observability -----


class WeeklyMetric(BaseModel):
    week_start: date
    planned_minutes: int
    actual_minutes: int
    execution_rate: float
    by_subject: dict[str, int]


class DashboardSummary(BaseModel):
    weeks: list[WeeklyMetric]
    weak_signals: list[str]
    overall_execution_rate: float
