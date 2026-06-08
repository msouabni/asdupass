"""V0 rule_type registry — the 6 implemented constraints.

Each rule resolver takes:
  - constraint: dict with `rule_params` and `scope`
  - candidate: dict describing a candidate session
  - context: dict with auxiliary data (events, courses-by-id, etc.)

Hard rules return bool (True = candidate is acceptable).
Soft rules return float (penalty amount; 0 = no penalty).

If a rule_type is not in this registry the planner skips it and logs a warning —
runtime is strictly V0 even though the schema is open.
"""

from datetime import datetime, time, timedelta
from typing import Any, Callable

# A candidate session passed to rules is shaped as:
#   {
#       "planned_for": datetime,
#       "course_id": str,
#       "course_introduction_date": date,
#       "subject_id": str,
#       "kind": str,
#       "duration_minutes": int,
#       "weekday": str,
#       "time_of_day": time,
#   }


def _scope_matches(scope: dict[str, Any], candidate: dict[str, Any]) -> bool:
    """Return True if the candidate falls within the constraint's scope."""
    if subjects := scope.get("subjects"):
        if candidate.get("subject_id") not in subjects:
            return False
    if courses := scope.get("courses"):
        if candidate.get("course_id") not in courses:
            return False
    if weekdays := scope.get("weekdays"):
        if candidate["weekday"] not in weekdays:
            return False
    if date_range := scope.get("date_range"):
        start, end = date_range
        if start and candidate["planned_for"].date() < _to_date(start):
            return False
        if end and candidate["planned_for"].date() > _to_date(end):
            return False
    return True


def _to_date(d):
    if isinstance(d, str):
        return datetime.fromisoformat(d).date()
    if isinstance(d, datetime):
        return d.date()
    return d


# ---------- Hard rules ----------


def hard_content_age_min(constraint: dict, candidate: dict, ctx: dict) -> bool:
    """Content can only be reviewed if old enough (e.g. dimanche = anciennes)."""
    if not _scope_matches(constraint["scope"], candidate):
        return True  # rule doesn't apply
    min_days = constraint["predicate"]["rule_params"]["days"]
    age = (candidate["planned_for"].date() - candidate["course_introduction_date"]).days
    return age >= min_days


def hard_weekly_hours_max(constraint: dict, candidate: dict, ctx: dict) -> bool:
    """Total hours scheduled in the candidate's week must stay below cap."""
    if not _scope_matches(constraint["scope"], candidate):
        return True
    cap_hours = constraint["predicate"]["rule_params"]["hours"]
    week_total = ctx["minutes_in_week"].get(_week_key(candidate["planned_for"]), 0)
    week_total += candidate["duration_minutes"]
    return week_total <= cap_hours * 60


def hard_daily_hours_max(constraint: dict, candidate: dict, ctx: dict) -> bool:
    """Total hours scheduled in the candidate's day must stay below cap."""
    if not _scope_matches(constraint["scope"], candidate):
        return True
    cap_hours = constraint["predicate"]["rule_params"]["hours"]
    day_total = ctx["minutes_in_day"].get(candidate["planned_for"].date().isoformat(), 0)
    day_total += candidate["duration_minutes"]
    return day_total <= cap_hours * 60


def hard_relative_to_event(constraint: dict, candidate: dict, ctx: dict) -> bool:
    """Forbid session kinds N days before/after an event of given type."""
    if not _scope_matches(constraint["scope"], candidate):
        return True
    params = constraint["predicate"]["rule_params"]
    event_kind = params["event"]
    offset_days = params["offset_days"]
    deny_types = params.get("deny_types", [])
    if candidate["kind"] not in deny_types:
        return True

    # Find any event of the right kind for this subject within offset window
    candidate_date = candidate["planned_for"].date()
    for event in ctx["events"]:
        if event.kind != event_kind:
            continue
        if event.subject_id != candidate["subject_id"]:
            continue
        target_date = event.event_date + timedelta(days=offset_days)
        if offset_days < 0:
            # "N days before event" → forbidden window is [target_date, event_date]
            if target_date <= candidate_date <= event.event_date:
                return False
        else:
            if event.event_date <= candidate_date <= target_date:
                return False
    return True


# ---------- Soft rules ----------


def soft_review_intervals(constraint: dict, candidate: dict, ctx: dict) -> float:
    """Reward sessions that land on target SR intervals from intro_date.

    Returns penalty (lower is better). 0 = on a target interval. Linear distance otherwise.
    """
    if not _scope_matches(constraint["scope"], candidate):
        return 0.0
    if candidate["kind"] != "review":
        return 0.0
    intervals = constraint["predicate"]["rule_params"]["days"]
    age = (candidate["planned_for"].date() - candidate["course_introduction_date"]).days
    if age <= 0:
        return float(max(intervals))
    distances = [abs(age - target) for target in intervals]
    return float(min(distances))


def soft_time_of_day_preference(constraint: dict, candidate: dict, ctx: dict) -> float:
    """Penalize sessions scheduled outside a preferred time-of-day window."""
    if not _scope_matches(constraint["scope"], candidate):
        return 0.0
    params = constraint["predicate"]["rule_params"]
    candidate_time: time = candidate["planned_for"].time()
    penalty = 0.0
    if before := params.get("prefer_before"):
        if candidate_time > _parse_time(before):
            penalty += 1.0
    if after := params.get("prefer_after"):
        if candidate_time < _parse_time(after):
            penalty += 1.0
    return penalty


def _parse_time(t) -> time:
    if isinstance(t, str):
        return time.fromisoformat(t)
    return t


def _week_key(dt: datetime) -> str:
    iso = dt.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


# ---------- Registry ----------

HARD_RULES: dict[str, Callable[[dict, dict, dict], bool]] = {
    "content_age_min": hard_content_age_min,
    "weekly_hours_max": hard_weekly_hours_max,
    "daily_hours_max": hard_daily_hours_max,
    "relative_to_event": hard_relative_to_event,
}

SOFT_RULES: dict[str, Callable[[dict, dict, dict], float]] = {
    "review_intervals": soft_review_intervals,
    "time_of_day_preference": soft_time_of_day_preference,
}

SUPPORTED_RULE_TYPES = set(HARD_RULES) | set(SOFT_RULES)
