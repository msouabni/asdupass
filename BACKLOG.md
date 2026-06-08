# BACKLOG asdupass

État courant : **V0 livrée** — backend + frontend tournent, le seed donne un système démontrable, le solveur greedy produit 42 sessions sur 14 j de démo.

## M1 — Stabiliser V0 (semaines 1-2)

Objectif : N=1 utilise tous les jours. Pas de feature, juste de la friction enlevée.

- [ ] **t-001** Calibrer le seed sur le vrai cursus PASS de l'étudiant test (subjects, courses, dates) — remplacer le sample par l'import CSV réel.
- [ ] **t-002** Tester l'ingestion CSV avec le vrai export Excel parent. Documenter les transformations nécessaires.
- [ ] **t-003** Vérifier que `pre_td_no_new_content` bloque effectivement les `first_pass` la veille des TDs réels.
- [ ] **t-004** Ajouter un endpoint `GET /api/sessions/missed` pour la logique de replan post-ratée (cf open-question Q-002).
- [ ] **t-005** Persistance auth côté frontend → décider si on garde in-memory ou si on passe sessionStorage. (Cf D-004 à revisiter.)
- [ ] **t-006** Smoke test automatisé `pytest` couvrant la chaîne seed → plan → log → dashboard.
- [ ] **t-007** Mise en prod minimale : Cloudflare Tunnel + container HP workstation, mot de passe non-démo.

## M2 — Solveur sérieux (semaines 3-5)

Objectif : remplacer le greedy par CP-SAT sans casser l'interface des règles.

- [ ] **t-010** ADR-002 : formulation CP-SAT du problème (variables, domaines, hard rules → contraintes, soft rules → objectif).
- [ ] **t-011** Implémenter `app/solver/cp_planner.py` avec la même signature `PlanGenerator.generate()`.
- [ ] **t-012** Feature flag `SOLVER_ENGINE=greedy|cpsat` dans config.
- [ ] **t-013** Bench : sur le seed actuel, comparer `greedy_v0` et `cpsat` en (a) temps, (b) score objectif soft, (c) demandes placées.
- [ ] **t-014** Migrer `create_all` → Alembic (initial migration baseline, puis incrémentale).
- [ ] **t-015** Ajouter `unavailable_slots` (recurring_unavailable) côté solveur — actuellement ignoré.

## M3 — Couche observation (semaines 6-8)

Objectif : transformer l'écart planifié/réel en signal exploitable.

- [ ] **t-020** Heuristique 4 : détection de sur-révision (même matière > X% du temps sur fenêtre N jours sans gain de score).
- [ ] **t-021** Heuristique 5 : détection de matière abandonnée (0 session loguée sur 7 jours alors que planifiées).
- [ ] **t-022** Vue parent "matière X dans le temps" : courbe charge planifiée / réelle / score perçu.
- [ ] **t-023** Export CSV des EventLog pour analyse offline.
- [ ] **t-024** Premier rapport hebdo automatique parent (email ou markdown).

## M4 — Premiers beta users (semaines 9-12)

Objectif : sortir du N=1, valider que la friction reste basse pour un user qu'on n'observe pas en face.

- [ ] **t-030** Multi-tenant minimal : `Student` lié à un `User`, l'auth devient JWT, formulaire d'inscription clos.
- [ ] **t-031** Recrutement 2-3 beta : critères (PASS/LAS, parent impliqué, accepte de logger 4 semaines).
- [ ] **t-032** Onboarding parent guidé : tutoriel court pour entrer cours + premières contraintes.
- [ ] **t-033** Mesure friction étudiant : tracker temps moyen pour logger une session.

## Backlog ouvert (sans milestone)

- Templates de contraintes pré-paramétrées par profil (parent PASS Sorbonne, LAS L1 stressé, redoublant).
- DSL d'expression de prédicat → V1.
- Extraction NL → contrainte via LLM (entretien semi-structuré).
- Dashboard "fatigue ressentie" sur 90 jours.
- Mode "examen blanc" : génération de plan dédié J-21 → J0 d'un EB.
