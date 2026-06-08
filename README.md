# asdupass

> Planificateur d'études sous contraintes pour PASS / LAS.
> Une couche méta complémentaire aux prépas existantes — pas un remplacement.

## Démarrage rapide

### Option 1 — Docker (recommandé)

```bash
docker compose up --build
```

Puis ouvre :
- Frontend : http://localhost:8080
- API : http://localhost:8000/docs
- Identifiants démo : `parent / change-me` ou `student / change-me`

**Première fois** : connecte-toi en parent, l'écran d'accueil détecte une base vide et propose un bouton « Seeder la démo » (7 matières PASS, 32 cours, 5 événements, 6 contraintes V0).

### Option 2 — Dev local (hot reload)

Prérequis : Python 3.11+, Node.js 20+.

```bash
# Backend
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000

# Dans un autre terminal — Frontend
cd frontend
npm install
npm run dev
```

Frontend dev : http://localhost:5173 (avec proxy `/api` → backend).

Ou tout en un shot :
```bash
./scripts/dev.sh
```

## Architecture en une phrase

Backend Python (FastAPI + SQLAlchemy + SQLite + solveur greedy V0) qui expose des CRUD sur cours / matières / événements / contraintes / sessions, et un endpoint `/api/plan/generate` qui produit un planning d'études respectant 6 `rule_types` paramétrables. Frontend Vue 3 + Vite + Tailwind, deux modes UI : parent (paramétrage + observation) et étudiant (aujourd'hui, mobile-first, log < 30 s/jour).

Détail : `ARCHITECTURE.md`.

## Discipline V0

- **Runtime limité** à 6 rule_types implémentés (`content_age_min`, `weekly_hours_max`, `daily_hours_max`, `relative_to_event`, `review_intervals`, `time_of_day_preference`). Le schéma de contraintes est ouvert (7 familles) mais le moteur ne sait résoudre que ces 6 prédicats. C'est délibéré, cf `PROJECT.md` § Discipline de scope.
- **Solveur greedy déterministe** — pas de CP-SAT. M2 swappe `app/solver/planner.py` sans toucher au reste. Le contrat des règles (`HARD_RULES`, `SOFT_RULES`) restera compatible.
- **Persistance SQLite** — un fichier, zéro friction. Migration Postgres = un changement d'URL.
- **Auth HTTP Basic + 2 comptes fixes** — V0 mono-tenant. JWT + multi-comptes = post-V0.
- **Tests** — smoke uniquement, pas d'unit coverage exhaustive en V0.

Détail : `BACKLOG.md` et `memory/decisions.log`.

## Le concept en deux gestes

**Parent** entre les cours (CSV ou formulaire), pose les contraintes (sliders, pas de DSL), clique « Générer un plan 28 jours ».
**Étudiant** ouvre `/today` sur son téléphone, voit ses 3 sessions du jour, tape `fait` / `partiel` / `raté` à la fin de chacune. Une phrase + un emoji optionnels. C'est tout.

L'observation de l'écart planifié/réel pilote l'itération du modèle — ce qui constitue l'edge produit, cf `PROJECT.md` § Edge asymétrique.

## Organisation du repo

```
asdupass/
├── PROJECT.md                 vision, scope, NOT-IN-MVP
├── ARCHITECTURE.md            stack, briques, modèle de domaine
├── BACKLOG.md                 milestones M1 → M4
├── CONVENTIONS.md             conventions de code et de commit
├── CLAUDE.md                  contexte pour Claude Code (agents)
├── agents/                    prompts des 4 rôles (architect, pmo, developer, dba)
├── docs/
│   ├── adr/                   décisions architecturales actées
│   ├── domain-model.md        détail du modèle Pydantic + ORM
│   └── constraint-taxonomy.md langage de contraintes formel
├── memory/                    capitalisation Claude Code
│   ├── decisions.log          journal des décisions ponctuelles
│   ├── learnings.md           apprentissages capitalisés
│   └── open-questions.md      questions en attente de réponse
├── backend/                   FastAPI + SQLAlchemy + solveur
├── frontend/                  Vue 3 + Vite + Tailwind
└── scripts/                   dev.sh, seed.sh
```

## Pour Claude Code

Quand tu rouvres ce repo avec Claude Code :
1. Lis `CLAUDE.md` en premier — il pointe vers ce qu'il faut charger.
2. Choisis un rôle dans `agents/` selon la tâche (architecte, PMO, developer, dba).
3. Consulte `memory/decisions.log` et `memory/open-questions.md` avant de proposer une orientation.

## Licence

Privé, V0 — usage interne (N=1 longitudinal).
