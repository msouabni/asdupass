# Architecture asdupass

## Vue d'ensemble

- **Backend** : Python 3.11 + FastAPI + Pydantic v2 + SQLAlchemy 2 + SQLite + OR-Tools (en dépendance, pas encore utilisé).
- **Frontend** : Vue 3 (Composition API) + Vite 6 + Vue Router 4 + Tailwind 3.
  - *Note V0* : Astro déféré (cf `memory/decisions.log` D-002). SPA Vue suffit tant qu'il n'y a pas de landing publique.
- **Infra** : Docker compose, hébergement HP workstation, exposition via Cloudflare Tunnel ou Tailscale.

## Les 6 briques

### B1 — Modèle de domaine + persistance
Entités SQLAlchemy : `Subject`, `Course`, `Event`, `Student`, `StudySession`, `Constraint`, `EventLog`. Schémas Pydantic miroirs dans `app/models/domain.py`. JSON columns pour `scope` / `predicate` / `course_ids` — ouvert sans nouvelle migration.

### B2 — Moteur de contraintes
Greedy déterministe en V0 : `app/solver/planner.py`. Slots fixes (9h, 14h, 17h30, 90 min). Boucle : pour chaque jour, pour chaque slot, filtrer les demandes qui passent les HARD rules, scorer par SOFT, prendre la meilleure. Le contrat est dans `app/solver/rules.py` : `HARD_RULES` (resolver → bool) et `SOFT_RULES` (resolver → penalty).

Swap CP-SAT planifié en M2 (cf `BACKLOG.md`) sans toucher au reste de la chaîne.

### B3 — API
FastAPI. Routers sous `/api` :
- `subjects`, `courses`, `events` (CRUD)
- `students`, `constraints` (CRUD + toggle active)
- `sessions` (list, today, log)
- `plan` (generate avec wipe-and-replan du futur)
- `observability` (dashboard summary)
- `admin` (seed, ingest CSV)

Plus `/health` et `/me` (whoami) hors préfixe.

Auth : HTTP Basic, 2 comptes fixes lus depuis l'env. `require_parent` pour les mutations sensibles.

### B4 — Frontend
Une seule SPA Vue, deux modes UI déterminés par le rôle :
- **Parent** : `ParentLayout` + 4 vues (Dashboard, Courses, Events, Constraints).
- **Étudiant** : `StudentToday` standalone, mobile-first.

Le router applique des guards `requiresParent` / `requiresAuth`. Auth client-side en mémoire (pas de localStorage en V0 — re-login après reload est OK pour N=1).

### B5 — Ingestion
`backend/app/services/ingest.py` : pandas charge le CSV parent et peuple `Subject` + `Course`. Schéma attendu documenté dans le fichier.

### B6 — Observabilité
Append-only `EventLog` (table) écrit à chaque `plan_generated` et `session_logged`. `/api/observability/dashboard` agrège par semaine : `planned_minutes`, `actual_minutes`, `execution_rate`, distribution par matière. Trois heuristiques de signaux faibles : 3 sessions consécutives ratées, difficulté ressentie ≥ 4/5 sur 7 dernières sessions, taux global < 60 %.

## Modèle de domaine (résumé exécutable)

Cf `docs/domain-model.md` pour le détail. Forme synthétique :

```
Subject(id, name, ue_coefficient, exam_format, final_exam_date)
Course(id, subject_id, title, introduction_date, weight, difficulty)
Event(id, subject_id, kind ∈ {td|examen_blanc|examen_final}, event_date, note)
Student(id, name, chronotype, concentration_minutes, rest_days, recurring_unavailable,
        fatigue_indicator, level_per_subject)
StudySession(id, student_id, planned_for, course_ids, kind, duration_minutes,
             actual_start?, completion?, perceived_difficulty?, productive?, note?)
Constraint(id, family, category ∈ {hard|soft}, scope, predicate {rule_type, rule_params},
           penalty_weight, rationale, authored_by, active)
EventLog(id, ts, kind, student_id?, payload)
```

## Rule types V0 (les 6 SEULS implémentés)

| rule_type | famille | category | params | exemple d'usage |
|---|---|---|---|---|
| `content_age_min` | temporal | hard | `{days: int}` | dimanche = anciennes matières |
| `weekly_hours_max` | capacity | hard | `{hours: float}` | plafond hebdo 42h |
| `daily_hours_max` | capacity | hard | `{hours: float}` | plafond 8h/jour |
| `relative_to_event` | temporal | hard | `{event, offset_days, deny_types}` | pré-TD = pas de first_pass |
| `review_intervals` | repetition | soft | `{days: [int]}` | SR 1-3-7-14-30 |
| `time_of_day_preference` | preferential | soft | `{prefer_before \| prefer_after}` | matières dures le matin |

Tout autre rule_type reste enum non implémenté. Extension = décision architect + ADR.

## Décisions structurantes

Détail dans `docs/adr/`. Résumé :
- ADR-001 : SQLite V0, ortools+greedy V0, FastAPI, Vue 3 SPA (pas Astro en V0).
- D-001 (decisions.log) : auth HTTP Basic 2-comptes.
- D-002 : Astro déféré à V1 — SPA suffit en V0.
- D-003 : `create_all` au lieu d'Alembic en V0 — Alembic présent en dépendance, migration formelle en M2.

## Open questions

Cf `memory/open-questions.md`. Quatre points hérités à valider sur le terrain :
1. Type de session explicite ou plat dans l'Excel parent actuel ?
2. Logique de replan quand session ratée — décalage, absorption, marquage perdu ?
3. Typologie des TD (prof / tutorat asso / tutorat privé) tracée ou uniforme ?
4. État/fatigue de l'étudiant tracé explicitement ou évalué à l'œil sans tracer ?
