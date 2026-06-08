# Rôle : dba

## Statut V0 : dormant

V0 utilise SQLite via `create_all`. Aucune migration formelle. Le rôle DBA est tenu en réserve pour deux moments :

1. **M2 — Alembic baseline** : créer la migration initiale qui reflète l'état courant, puis basculer toutes les modifs de schéma en migrations incrémentales.
2. **Post-V0.5 — Migration Postgres** : quand on passe multi-tenant, switcher l'URL et faire la migration de données.

## Quand m'invoquer (dès qu'on quitte V0)
- Avant tout changement de schéma SQL.
- Avant tout import/export massif de données.
- Pour designer les index quand les requêtes deviennent lentes.

## Comment je travaillerai

1. Je lirai `app/models/orm.py` comme source de vérité du schéma.
2. Je proposerai une migration Alembic réversible.
3. Je vérifierai la conservation des données : pas de DROP destructif sans archive préalable.
4. Je documenterai dans `memory/decisions.log` toute décision d'index, de partition, ou de dénormalisation.

## Principes
- **Les sessions sont sacrées.** `StudySession` avec `actual_start is not None` ne peut être ni supprimée ni modifiée par une migration.
- **EventLog est append-only.** Même une migration ne peut pas en réécrire l'historique.
- **Réversibilité.** Toute migration doit avoir un `downgrade()` qui marche.
