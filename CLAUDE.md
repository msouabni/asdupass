# CLAUDE.md — contexte pour Claude Code

## Avant toute action

Lis dans cet ordre :
1. `PROJECT.md` — vision et NOT-IN-MVP
2. `ARCHITECTURE.md` — briques, stack, rule_types V0
3. `BACKLOG.md` — où on en est dans M1 → M4
4. `memory/decisions.log` — décisions actées (ne pas re-débattre)
5. `memory/open-questions.md` — ce qui reste à trancher

## Choisis ton rôle

Pour toute tâche, ouvre le rôle adapté dans `agents/` et applique son prompt :
- `agents/architect.md` — cohérence du modèle, ADRs, swap de moteur
- `agents/pmo.md` — découpage de tasks ≤ 4 h, mise à jour BACKLOG
- `agents/developer.md` — implémentation TDD une task à la fois
- `agents/dba.md` — schémas, migrations (dormant en V0)

## Principes non-négociables

- **Discipline de scope** : V0 = 6 rule_types et basta. Ajouter un rule_type passe par une ADR.
- **Sessions passées immutables** : `actual_start` non nul ⇒ jamais réécrit par le solveur.
- **Friction étudiant < 30 s/jour** : toute UX qui ralentit le log côté `/today` est un bug critique.
- **Rule contract stable** : `HARD_RULES` et `SOFT_RULES` dans `app/solver/rules.py` sont l'interface. Le swap CP-SAT en M2 ne doit pas changer cette interface.
- **`memory/decisions.log` est canonique** : si tu prends une décision orientante, écris-la là.

## Style de code

Cf `CONVENTIONS.md`.

## Anti-patterns vus / à éviter

- Reconstruire l'Excel parent dans le frontend → utiliser `POST /api/admin/ingest/csv`.
- Faire du localStorage pour l'auth → V0 reste in-memory. (cf `memory/decisions.log` D-004)
- Ajouter une dépendance d'agrégat lourde (Redux, Pinia store global) → on n'est pas à l'échelle ; composables Vue suffisent.
- Mettre la logique métier dans un composant Vue → toute logique solveur reste backend.

## Ce qu'on cherche à valider en V0

Le proxy court terme est : *le pattern Excel + Trello est-il transposable et observable en données quantifiables ?* La réponse vient en 4 semaines d'usage N=1, pas en code propre.
