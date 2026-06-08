# Modèle de domaine asdupass

## Vue d'ensemble

Sept entités, deux niveaux de représentation :
- **ORM** (SQLAlchemy 2) dans `backend/app/models/orm.py` — persistance.
- **Pydantic** (v2) dans `backend/app/models/domain.py` — schémas API I/O.

Les deux niveaux miroirs pour éviter le leak de `Mapped[…]` dans les réponses.

## Entités

### Subject — Unité d'enseignement
Granularité large : UE1, UE5, etc. Un Subject groupe des Course et des Event.

```python
id: str (PK, slug)
name: str
ue_coefficient: float          # coeff matière au concours
exam_format: "qcm"|"redac"|"mixte"
final_exam_date: date | None
```

### Course — Cours / chapitre
Granularité fine : "Acides aminés & protéines", "Mitose et méiose".

```python
id: str (PK)
subject_id: FK → Subject
title: str
introduction_date: date        # date d'apparition au cursus (clé pour SR)
weight: float                  # importance relative dans la matière
difficulty: int                # 1..5, GUESS si absent
```

### Event — TD, examen blanc, examen final
Événements calendaires tirant des contraintes via `relative_to_event`.

```python
id: int (PK auto)
subject_id: FK → Subject
kind: "td"|"examen_blanc"|"examen_final"
event_date: date
note: str | None
```

### Student
Le profil de l'étudiant suivi. V0 attend une seule ligne.

```python
id: str (PK)
name: str
chronotype: "matin"|"soir"|"mixte"
concentration_minutes: int     # session unitaire confortable
rest_days: [str]               # ["sunday"] pour repos complet
recurring_unavailable: [dict]  # slots récurrents inutilisables
fatigue_indicator: float       # 0..1, observation parent ou auto
level_per_subject: dict[str, float]  # matière → niveau perçu
```

### StudySession
Le grain de planification et d'observation. **Sessions passées immutables**.

```python
id: int (PK auto)
student_id: FK → Student
planned_for: datetime
course_ids: [str]              # généralement 1, parfois plusieurs (consolidation)
kind: "first_pass"|"review"|"consolidation"|"mock_exam"
duration_minutes: int

# Exécution — null tant que pas loguée
actual_start: datetime | None
completion: float | None       # 0..1
perceived_difficulty: int | None  # 1..5
productive: bool | None
note: str | None
```

### Constraint
La règle de planification. La richesse vit ici.

```python
id: str (PK)
family: temporal|capacity|repetition|relational|conditional|preferential|personal
category: "hard"|"soft"
scope: {                       # vide = global
    students?: [str],
    subjects?: [str],
    courses?: [str],
    weekdays?: [str],
    date_range?: [date, date]
}
predicate: {
    rule_type: str             # parmi les 6 supportés V0
    rule_params: dict          # selon rule_type
}
penalty_weight: float          # utilisé si category=soft
rationale: str                 # phrase humaine, affichée dans l'UI parent
authored_by: parent|tutor|student|system
active: bool
```

### EventLog — Append-only
Trace toute l'activité, base future des proxies prédictifs.

```python
id: int (PK auto)
ts: datetime                   # default utcnow
kind: str                      # plan_generated|session_logged|…
student_id: str | None
payload: dict
```

## Invariants

1. **Sessions passées immutables** : si `actual_start is not None`, ni le solveur ni l'API ne peuvent réécrire la ligne. Seul un `EventLog` peut être ajouté autour.
2. **EventLog append-only** : pas d'UPDATE, pas de DELETE en code applicatif.
3. **Constraint.predicate.rule_type** : si non listé dans `SUPPORTED_RULE_TYPES` (cf `app/solver/rules.py`), le solveur ignore silencieusement et trace l'inconnu dans `solver_meta.unknown_rule_types`. C'est volontaire — permet d'écrire des contraintes en avance sur l'implémentation.
4. **JSON columns** : les colonnes `scope`, `predicate`, `course_ids`, `rest_days`, `recurring_unavailable`, `level_per_subject`, `payload` sont JSON ouvertes. Toute évolution structurelle se fait sans migration.

## Choix conscients de simplification V0

- Pas de `prerequisites` entre `Course`. (open-question Q-001)
- Pas de `relational` constraints implémentées (4ème famille, schéma OK, runtime non).
- `level_per_subject` n'est jamais mis à jour automatiquement en V0 — donnée saisie parent.
- `fatigue_indicator` idem — observation manuelle, pas de calcul.

Ces simplifications sont listées comme tasks M2-M3 dans `BACKLOG.md`.
