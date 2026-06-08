"""Observability — execution rate, weekly distribution, weak signals."""

from collections import defaultdict
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.auth import authenticate
from app.db import get_db
from app.models import domain, orm

observability_router = APIRouter(prefix="/observability", tags=["observability"])


@observability_router.get("/dashboard", response_model=domain.DashboardSummary)
def dashboard(
    student_id: str,
    weeks: int = 4,
    db: Session = Depends(get_db),
    _: str = Depends(authenticate),
):
    today = date.today()
    start_window = today - timedelta(days=weeks * 7)

    sessions = (
        db.query(orm.StudySession)
        .filter(orm.StudySession.student_id == student_id)
        .filter(orm.StudySession.planned_for >= datetime.combine(start_window, datetime.min.time()))
        .filter(orm.StudySession.planned_for <= datetime.combine(today, datetime.max.time()))
        .all()
    )

    weekly: dict[date, dict] = defaultdict(
        lambda: {"planned": 0, "actual": 0, "by_subject": defaultdict(int)}
    )

    courses_index = {c.id: c.subject_id for c in db.query(orm.Course).all()}

    for s in sessions:
        wk = _monday(s.planned_for.date())
        weekly[wk]["planned"] += s.duration_minutes
        if s.completion is not None:
            weekly[wk]["actual"] += int(s.duration_minutes * (s.completion or 0))
        for cid in s.course_ids or []:
            subj = courses_index.get(cid)
            if subj:
                weekly[wk]["by_subject"][subj] += s.duration_minutes

    weeks_payload = []
    total_planned = 0
    total_actual = 0
    for wk in sorted(weekly.keys()):
        d = weekly[wk]
        total_planned += d["planned"]
        total_actual += d["actual"]
        rate = (d["actual"] / d["planned"]) if d["planned"] else 0.0
        weeks_payload.append(
            domain.WeeklyMetric(
                week_start=wk,
                planned_minutes=d["planned"],
                actual_minutes=d["actual"],
                execution_rate=round(rate, 3),
                by_subject=dict(d["by_subject"]),
            )
        )

    overall_rate = (total_actual / total_planned) if total_planned else 0.0

    # Weak signals — V0 heuristics
    weak_signals: list[str] = []
    recent_sessions = sorted(
        [s for s in sessions if s.planned_for.date() <= today],
        key=lambda s: s.planned_for,
        reverse=True,
    )
    last_seven = recent_sessions[:7]
    missed_in_a_row = 0
    for s in last_seven:
        if s.completion is None or s.completion < 0.5:
            missed_in_a_row += 1
        else:
            break
    if missed_in_a_row >= 3:
        weak_signals.append(
            f"⚠ {missed_in_a_row} sessions consécutives ratées ou faiblement complétées — replan adouci recommandé."
        )

    perceived = [s.perceived_difficulty for s in last_seven if s.perceived_difficulty]
    if perceived and sum(perceived) / len(perceived) >= 4.0:
        weak_signals.append("⚠ Difficulté ressentie élevée sur 7 dernières sessions — surcharge possible.")

    if overall_rate < 0.6 and total_planned > 0:
        weak_signals.append(f"⚠ Taux d'exécution global {overall_rate:.0%} — sous le seuil 60%.")

    if not weak_signals and total_planned > 0:
        weak_signals.append("✓ Aucun signal faible détecté sur la fenêtre courante.")

    return domain.DashboardSummary(
        weeks=weeks_payload,
        weak_signals=weak_signals,
        overall_execution_rate=round(overall_rate, 3),
    )


def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())
