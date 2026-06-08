"""V0 plan generator.

Implementation choice: a deterministic greedy scheduler. It is intentionally NOT CP-SAT.
Rationale:
- V0 must boot end-to-end fast; CP-SAT modeling is part of M2 in BACKLOG.md.
- The greedy scheduler is observable and debuggable, which matters for tuning the
  rule library before committing to a solver.
- Swap is local: `PlanGenerator.generate()` keeps its signature; M2 replaces the inner loop.

# TODO M2: replace this greedy core with ortools.sat.python.cp_model formulation.
# The rules module already exposes a clean predicate/penalty contract; the CP-SAT
# version reformulates HARD_RULES as Boolean constraints and SOFT_RULES as objective
# terms with `penalty_weight`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.models import orm
from app.solver.rules import HARD_RULES, SOFT_RULES, SUPPORTED_RULE_TYPES

WEEKDAY_NAMES = [
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
]

# Default day slots — three sessions of 90 min, gives 4.5h/day default ceiling
DEFAULT_SLOTS_LOCAL = [time(9, 0), time(14, 0), time(17, 30)]
DEFAULT_SESSION_MINUTES = 90


@dataclass
class PlanContext:
    """Shared context passed to rules."""

    events: list[orm.Event]
    courses_by_id: dict[str, orm.Course]
    minutes_in_day: dict[str, int] = field(default_factory=dict)
    minutes_in_week: dict[str, int] = field(default_factory=dict)


@dataclass
class Demand:
    """A unit of work needing scheduling."""

    course_id: str
    course_intro_date: date
    subject_id: str
    kind: str  # first_pass | review | consolidation
    priority: float  # higher = scheduled earlier
    weight: float


class PlanGenerator:
    """Generate a daily plan over an horizon."""

    def __init__(self, db: Session):
        self.db = db

    def generate(
        self,
        student_id: str,
        start_date: date,
        horizon_days: int,
    ) -> dict[str, Any]:
        student = self.db.get(orm.Student, student_id)
        if student is None:
            raise ValueError(f"Student {student_id!r} not found")

        courses = self.db.query(orm.Course).all()
        events = self.db.query(orm.Event).all()
        constraints = self.db.query(orm.Constraint).filter(orm.Constraint.active.is_(True)).all()
        past_sessions = (
            self.db.query(orm.StudySession)
            .filter(orm.StudySession.student_id == student_id)
            .filter(orm.StudySession.planned_for < datetime.combine(start_date, time(0)))
            .all()
        )

        ctx = PlanContext(
            events=events,
            courses_by_id={c.id: c for c in courses},
        )

        # Warn (silently) on unknown rule types
        unknown_rules: list[str] = []
        for c in constraints:
            rt = c.predicate.get("rule_type") if isinstance(c.predicate, dict) else None
            if rt is not None and rt not in SUPPORTED_RULE_TYPES:
                unknown_rules.append(rt)

        demands = self._build_demands(
            courses=courses,
            past_sessions=past_sessions,
            start_date=start_date,
            horizon_days=horizon_days,
        )

        planned: list[orm.StudySession] = []
        violated_soft: list[dict[str, Any]] = []

        rest_days = set(student.rest_days or [])
        day_cursor = start_date

        # Sort demands by priority descending, then by intro_date for stability
        demands.sort(key=lambda d: (-d.priority, d.course_intro_date))

        for offset in range(horizon_days):
            current_day = start_date + timedelta(days=offset)
            weekday = WEEKDAY_NAMES[current_day.weekday()]
            if weekday in rest_days:
                continue

            for slot_time in DEFAULT_SLOTS_LOCAL:
                if not demands:
                    break
                candidate_dt = datetime.combine(current_day, slot_time)

                # Try demands in order; pick the first that satisfies all HARD constraints
                placed = None
                best_score = float("inf")
                best_idx = None
                for idx, demand in enumerate(demands):
                    cand = {
                        "planned_for": candidate_dt,
                        "course_id": demand.course_id,
                        "course_introduction_date": demand.course_intro_date,
                        "subject_id": demand.subject_id,
                        "kind": demand.kind,
                        "duration_minutes": DEFAULT_SESSION_MINUTES,
                        "weekday": weekday,
                        "time_of_day": slot_time,
                    }
                    if not self._hard_ok(cand, constraints, ctx):
                        continue
                    score = self._soft_score(cand, constraints, ctx)
                    if score < best_score:
                        best_score = score
                        placed = cand
                        best_idx = idx

                if placed is None:
                    continue  # day has no fitting demand at this slot

                # Commit slot
                day_key = placed["planned_for"].date().isoformat()
                ctx.minutes_in_day[day_key] = (
                    ctx.minutes_in_day.get(day_key, 0) + placed["duration_minutes"]
                )
                week_key = _week_key(placed["planned_for"])
                ctx.minutes_in_week[week_key] = (
                    ctx.minutes_in_week.get(week_key, 0) + placed["duration_minutes"]
                )

                planned.append(
                    orm.StudySession(
                        student_id=student_id,
                        planned_for=placed["planned_for"],
                        course_ids=[placed["course_id"]],
                        kind=placed["kind"],
                        duration_minutes=placed["duration_minutes"],
                    )
                )
                # remove that demand
                if best_idx is not None:
                    demands.pop(best_idx)

        return {
            "sessions": planned,
            "solver_meta": {
                "engine": "greedy_v0",
                "horizon_days": horizon_days,
                "demands_initial": len(demands) + len(planned),
                "demands_remaining_unplaced": len(demands),
                "unknown_rule_types": unknown_rules,
            },
            "violated_soft": violated_soft,
        }

    # ----- helpers -----

    def _hard_ok(self, candidate: dict, constraints: list[orm.Constraint], ctx: PlanContext) -> bool:
        for c in constraints:
            if c.category != "hard":
                continue
            rule_type = c.predicate.get("rule_type")
            resolver = HARD_RULES.get(rule_type)
            if resolver is None:
                continue
            if not resolver(_to_dict(c), candidate, ctx.__dict__):
                return False
        return True

    def _soft_score(
        self,
        candidate: dict,
        constraints: list[orm.Constraint],
        ctx: PlanContext,
    ) -> float:
        score = 0.0
        for c in constraints:
            if c.category != "soft":
                continue
            rule_type = c.predicate.get("rule_type")
            resolver = SOFT_RULES.get(rule_type)
            if resolver is None:
                continue
            penalty = resolver(_to_dict(c), candidate, ctx.__dict__)
            score += penalty * (c.penalty_weight or 1.0)
        return score

    def _build_demands(
        self,
        courses: list[orm.Course],
        past_sessions: list[orm.StudySession],
        start_date: date,
        horizon_days: int,
    ) -> list[Demand]:
        """Build demand list: first-pass for new courses + review demands at intervals."""
        first_passed = set()
        review_counts: dict[str, int] = {}
        for s in past_sessions:
            for cid in s.course_ids or []:
                if s.kind == "first_pass":
                    first_passed.add(cid)
                elif s.kind == "review":
                    review_counts[cid] = review_counts.get(cid, 0) + 1

        demands: list[Demand] = []
        end_date = start_date + timedelta(days=horizon_days)

        for course in courses:
            # First-pass demand if not done and intro_date is within or before horizon
            if course.id not in first_passed and course.introduction_date <= end_date:
                days_since_intro = (start_date - course.introduction_date).days
                priority = 100.0 - max(days_since_intro, 0)  # newer = higher prio
                demands.append(
                    Demand(
                        course_id=course.id,
                        course_intro_date=course.introduction_date,
                        subject_id=course.subject_id,
                        kind="first_pass",
                        priority=priority,
                        weight=course.weight,
                    )
                )
            # Review demands — target 5 spaced reviews per course over time
            target_reviews = 5
            done = review_counts.get(course.id, 0)
            for _ in range(max(0, target_reviews - done)):
                demands.append(
                    Demand(
                        course_id=course.id,
                        course_intro_date=course.introduction_date,
                        subject_id=course.subject_id,
                        kind="review",
                        priority=50.0 - done,
                        weight=course.weight,
                    )
                )

        return demands


def _to_dict(constraint: orm.Constraint) -> dict[str, Any]:
    return {
        "id": constraint.id,
        "family": constraint.family,
        "category": constraint.category,
        "scope": constraint.scope or {},
        "predicate": constraint.predicate or {},
        "penalty_weight": constraint.penalty_weight,
    }


def _week_key(dt: datetime) -> str:
    iso = dt.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"
