# ADR-001 — Choix de stack V0

**Date** : 2026-05-30
**Statut** : Acceptée
**Auteur** : architect

## Contexte

asdupass V0 doit tourner end-to-end, démontrable en N=1, en moins d'un week-end de build. Les composants à choisir : langage backend, framework web, ORM, persistance, solveur, framework frontend.

## Décision

- **Backend** : Python 3.11 + FastAPI + Pydantic v2 + SQLAlchemy 2.
- **Persistance V0** : SQLite local (file-based), via `Base.metadata.create_all`.
- **Solveur V0** : greedy déterministe maison dans `app/solver/planner.py`. OR-Tools en dépendance, prêt pour M2.
- **Frontend** : Vue 3 + Vite + Vue Router + Tailwind. Pas d'Astro en V0 (cf D-002 dans `memory/decisions.log`).
- **Auth V0** : HTTP Basic, 2 comptes fixes (parent + student) configurés via env.
- **Infra** : Docker compose, deux services (backend, frontend nginx).

## Conséquences

- **Pour** :
  - Stack maîtrisée par le développeur principal.
  - Boot end-to-end rapide. Backend tourne en < 1 s.
  - SQLite zéro friction pour N=1 ; un changement d'URL suffit pour Postgres.
  - Pydantic + FastAPI fournissent l'OpenAPI gratuit (`/docs`).
  - Greedy lisible et déterministe — sert de baseline pour benchmark le futur CP-SAT.

- **Contre** :
  - Greedy ne sait pas faire d'optimisation jointe sur soft constraints. Acceptable pour V0 où on doit d'abord valider que les hard constraints capturent les vraies règles métier. Le swap est planifié en M2 sans toucher au contrat des règles.
  - `create_all` au lieu d'Alembic = pas de migration. Acceptable car le schéma de V0 est petit et les données sont seedées. Alembic arrive en M2 (cf D-003).

## Alternatives rejetées

- **Django** : trop d'inertie pour une API et la simplicité Pydantic est précieuse pour les schémas de contraintes.
- **Rust / Axum** : sur-investissement V0, écosystème solveur (OR-Tools) moins direct depuis Rust.
- **Astro multipage** : pertinent quand il y aura une landing publique et du SEO. Aujourd'hui, l'app est privée, donc l'overhead Astro n'apporte rien (cf D-002).
- **Postgres dès V0** : sur-engineering. Les bénéfices Postgres (concurrence, JSON queries) n'apparaissent qu'au-delà de quelques utilisateurs.

## Revue planifiée

- **M2** : décider si le greedy reste en parallèle (mode "explain" pédagogique) ou est supprimé une fois CP-SAT validé.
- **V0.5** : revoir l'auth HTTP Basic dès qu'on dépasse 1 utilisateur réel.
