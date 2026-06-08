# Conventions asdupass

## Code

### Python (backend)
- Python 3.11+.
- Formatting : `black` (line-length 100). Lint : `ruff` (config dans `pyproject.toml`).
- Type hints partout. `from __future__ import annotations` autorisé.
- Pas de variables muettes en signature publique. Pas de `Any` sans commentaire.
- ORM dans `app/models/orm.py`, schémas Pydantic dans `app/models/domain.py`. Pas de leak du `Mapped[…]` dans les réponses API.
- Routers FastAPI : un router par domaine, regroupés sous `/api`.
- Pas de logique métier dans les routers — déléguer à `app/services/` ou `app/solver/`.
- Tests `pytest`, fixtures `conftest.py`, smoke + unit.

### JS / Vue (frontend)
- Vue 3 Composition API (`<script setup>`). Pas d'Options API.
- Pas de store global (Pinia/Vuex) en V0 — `ref` + composables suffisent.
- Tailwind utility classes en place ; les patterns récurrents passent en `@layer components` dans `style.css`.
- Pas de logique métier côté client (le solveur reste backend).
- Pas de `localStorage` sans décision actée dans `memory/decisions.log`.

### Naming
- Tables SQL en pluriel (`subjects`, `courses`).
- IDs en `snake_case_kebab` selon contexte mais cohérents par entité : ici matières en `ue5-anatomie`, cours en `ue5-anatomie-c01`.
- Pas d'abréviations dans le code, sauf `db`, `ctx`, `id`.

## Git

### Branches
- `main` = ce qui tourne.
- Branches feature : `feat/<short-name>`.
- Branches fix : `fix/<short-name>`.

### Commits
Format simple inspiré de Conventional Commits mais sans cérémonie :
```
<type>: <courte description impérative>

<corps optionnel — pourquoi, pas quoi>
```
Types : `feat`, `fix`, `refactor`, `docs`, `chore`, `test`, `adr`.

Exemples :
- `feat: add weekly_hours_max hard rule`
- `fix: planner now respects rest_days`
- `adr: 002 CP-SAT formulation`

### Une décision = une trace
Toute décision orientante va dans `memory/decisions.log` AVANT le code. Si la décision est lourde (change l'archi, casse l'interface), c'est une ADR dans `docs/adr/`.

## Tests

- V0 : smoke tests `tests/test_smoke.py` couvrant seed → plan → log → dashboard.
- Pas de coverage exhaustif ; coverage des chemins critiques (solver, ingestion, auth).
- Avant chaque PR : `pytest && ruff check && black --check .` côté backend.

## Mémoire (workflow agent)

- Chaque session Claude Code commence par lire `CLAUDE.md`, `memory/decisions.log`, `memory/open-questions.md`.
- Chaque session se termine par : (a) update `memory/learnings.md` si un apprentissage non-trivial a émergé, (b) update `memory/open-questions.md` (résolu ou nouveau), (c) update `BACKLOG.md` si une task a avancé.
