"""Seed a realistic PASS-like sample dataset.

Designed so an empty DB becomes a complete, demoable system after `seed_v0()`.
"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models import orm

# Sample subjects modeled loosely on PASS UEs
SAMPLE_SUBJECTS = [
    {"id": "ue1-biochimie", "name": "UE1 — Atomes, Biomolécules, Génome", "ue_coefficient": 4.0, "exam_format": "qcm"},
    {"id": "ue2-bio-cell", "name": "UE2 — Biologie cellulaire & reproduction", "ue_coefficient": 3.0, "exam_format": "qcm"},
    {"id": "ue3-biophysique", "name": "UE3 — Biophysique", "ue_coefficient": 3.0, "exam_format": "qcm"},
    {"id": "ue4-biostat", "name": "UE4 — Biostatistiques", "ue_coefficient": 2.0, "exam_format": "qcm"},
    {"id": "ue5-anatomie", "name": "UE5 — Anatomie", "ue_coefficient": 4.0, "exam_format": "qcm"},
    {"id": "ue6-pharmaco", "name": "UE6 — Pharmacologie", "ue_coefficient": 3.0, "exam_format": "qcm"},
    {"id": "ue7-shs", "name": "UE7 — Sciences humaines & sociales", "ue_coefficient": 2.0, "exam_format": "mixte"},
]


def _course(idx: int, subj_id: str, title: str, days_ago: int) -> dict:
    return {
        "id": f"{subj_id}-c{idx:02d}",
        "subject_id": subj_id,
        "title": title,
        "introduction_date": date.today() - timedelta(days=days_ago),
        "weight": 1.0,
        "difficulty": 3 if idx % 3 else 4,
    }


SAMPLE_COURSES = [
    # UE1
    _course(1, "ue1-biochimie", "Acides aminés & protéines", 35),
    _course(2, "ue1-biochimie", "Glucides et métabolisme", 28),
    _course(3, "ue1-biochimie", "Lipides et membranes", 21),
    _course(4, "ue1-biochimie", "Acides nucléiques & génome", 14),
    _course(5, "ue1-biochimie", "Enzymes & cinétique", 7),
    # UE2
    _course(1, "ue2-bio-cell", "Membrane plasmique", 30),
    _course(2, "ue2-bio-cell", "Cytosquelette", 23),
    _course(3, "ue2-bio-cell", "Mitose et méiose", 16),
    _course(4, "ue2-bio-cell", "Gamétogenèse", 9),
    _course(5, "ue2-bio-cell", "Fécondation & développement précoce", 2),
    # UE3
    _course(1, "ue3-biophysique", "Mécanique des fluides", 32),
    _course(2, "ue3-biophysique", "Bioélectricité", 25),
    _course(3, "ue3-biophysique", "Optique géométrique", 18),
    _course(4, "ue3-biophysique", "Imagerie médicale", 11),
    _course(5, "ue3-biophysique", "RMN & IRM", 4),
    # UE4
    _course(1, "ue4-biostat", "Probabilités & lois", 28),
    _course(2, "ue4-biostat", "Estimation & intervalles", 21),
    _course(3, "ue4-biostat", "Tests d'hypothèse", 14),
    _course(4, "ue4-biostat", "Régression", 7),
    # UE5
    _course(1, "ue5-anatomie", "Ostéologie membre supérieur", 34),
    _course(2, "ue5-anatomie", "Myologie membre supérieur", 27),
    _course(3, "ue5-anatomie", "Ostéologie membre inférieur", 20),
    _course(4, "ue5-anatomie", "Myologie membre inférieur", 13),
    _course(5, "ue5-anatomie", "Anatomie tête & cou", 6),
    # UE6
    _course(1, "ue6-pharmaco", "Pharmacocinétique", 22),
    _course(2, "ue6-pharmaco", "Pharmacodynamie", 15),
    _course(3, "ue6-pharmaco", "Voies d'administration", 8),
    _course(4, "ue6-pharmaco", "Effets indésirables", 1),
    # UE7
    _course(1, "ue7-shs", "Histoire de la médecine", 33),
    _course(2, "ue7-shs", "Éthique médicale", 26),
    _course(3, "ue7-shs", "Sociologie de la santé", 19),
    _course(4, "ue7-shs", "Économie de la santé", 12),
]


def _seed_constraints(today: date) -> list[dict]:
    return [
        {
            "id": "sunday_legacy_only",
            "family": "temporal",
            "category": "hard",
            "scope": {"weekdays": ["sunday"]},
            "predicate": {"rule_type": "content_age_min", "rule_params": {"days": 14}},
            "penalty_weight": 1.0,
            "rationale": "Dimanche réservé aux anciennes matières (ancrage long terme).",
            "authored_by": "parent",
            "active": True,
        },
        {
            "id": "weekly_workload_cap",
            "family": "capacity",
            "category": "hard",
            "scope": {},
            "predicate": {"rule_type": "weekly_hours_max", "rule_params": {"hours": 42}},
            "penalty_weight": 1.0,
            "rationale": "Soutenabilité sur 9 mois — plafond hebdo 42h.",
            "authored_by": "parent",
            "active": True,
        },
        {
            "id": "daily_workload_cap",
            "family": "capacity",
            "category": "hard",
            "scope": {},
            "predicate": {"rule_type": "daily_hours_max", "rule_params": {"hours": 8}},
            "penalty_weight": 1.0,
            "rationale": "Plafond quotidien 8h pour préserver sommeil et concentration.",
            "authored_by": "parent",
            "active": True,
        },
        {
            "id": "pre_td_no_new_content",
            "family": "temporal",
            "category": "hard",
            "scope": {},
            "predicate": {
                "rule_type": "relative_to_event",
                "rule_params": {"event": "td", "offset_days": -1, "deny_types": ["first_pass"]},
            },
            "penalty_weight": 1.0,
            "rationale": "Veille de TD : consolidation seulement, pas de nouveau cours.",
            "authored_by": "parent",
            "active": True,
        },
        {
            "id": "spaced_repetition_default",
            "family": "repetition",
            "category": "soft",
            "scope": {},
            "predicate": {"rule_type": "review_intervals", "rule_params": {"days": [1, 3, 7, 14, 30]}},
            "penalty_weight": 1.0,
            "rationale": "Intervalles de répétition espacée par défaut.",
            "authored_by": "parent",
            "active": True,
        },
        {
            "id": "anatomie_matin",
            "family": "preferential",
            "category": "soft",
            "scope": {"subjects": ["ue5-anatomie", "ue1-biochimie"]},
            "predicate": {
                "rule_type": "time_of_day_preference",
                "rule_params": {"prefer_before": "12:00"},
            },
            "penalty_weight": 0.5,
            "rationale": "Matières lourdes le matin, concentration plus haute.",
            "authored_by": "parent",
            "active": True,
        },
    ]


def _seed_events(today: date) -> list[dict]:
    """Generate sample TD and exam events spaced over the next 6 weeks."""
    events = []
    # TDs every two weeks across subjects
    for i, subj in enumerate(["ue4-biostat", "ue3-biophysique", "ue5-anatomie", "ue1-biochimie"]):
        events.append(
            {
                "subject_id": subj,
                "kind": "td",
                "event_date": today + timedelta(days=7 + i * 4),
                "note": f"TD {subj}",
            }
        )
    # One mock exam at week 4
    events.append(
        {
            "subject_id": "ue5-anatomie",
            "kind": "examen_blanc",
            "event_date": today + timedelta(days=28),
            "note": "EB anatomie",
        }
    )
    return events


def seed_v0(db: Session, student_id: str = "etu-01", student_name: str = "Étudiant test") -> dict:
    """Populate DB with a complete demo dataset. Idempotent."""
    today = date.today()
    counts = {"subjects": 0, "courses": 0, "events": 0, "constraints": 0, "students": 0}

    for s in SAMPLE_SUBJECTS:
        if not db.get(orm.Subject, s["id"]):
            db.add(orm.Subject(**s, final_exam_date=today + timedelta(days=90)))
            counts["subjects"] += 1

    for c in SAMPLE_COURSES:
        if not db.get(orm.Course, c["id"]):
            db.add(orm.Course(**c))
            counts["courses"] += 1

    for e in _seed_events(today):
        existing = (
            db.query(orm.Event)
            .filter(
                orm.Event.subject_id == e["subject_id"],
                orm.Event.kind == e["kind"],
                orm.Event.event_date == e["event_date"],
            )
            .first()
        )
        if not existing:
            db.add(orm.Event(**e))
            counts["events"] += 1

    for c in _seed_constraints(today):
        if not db.get(orm.Constraint, c["id"]):
            db.add(orm.Constraint(**c))
            counts["constraints"] += 1

    if not db.get(orm.Student, student_id):
        db.add(
            orm.Student(
                id=student_id,
                name=student_name,
                chronotype="matin",
                concentration_minutes=50,
                rest_days=[],  # sunday is partially constrained, not full rest
                recurring_unavailable=[],
                fatigue_indicator=0.0,
                level_per_subject={},
            )
        )
        counts["students"] += 1

    db.commit()
    return counts
