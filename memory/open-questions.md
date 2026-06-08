# Questions ouvertes

Liste des questions non tranchées qui conditionnent le modèle ou les UX. À résoudre par observation terrain, pas par théorisation.

Format :
```
## Q-NNN — <titre court>
- **Question** : <formulation précise>
- **Pourquoi ça compte** : <quel module / quelle décision en dépend>
- **Comment trancher** : <protocole d'observation>
- **Statut** : open | resolved (date, D-NNN si décidé)
```

---

## Q-001 — Type de session : explicite ou plat dans l'Excel parent ?

- **Question** : Dans l'Excel actuel du parent, est-ce que la distinction `first_pass` / `review` / `consolidation` est explicite, déduite, ou inexistante ?
- **Pourquoi ça compte** : conditionne l'ingestion CSV et la signature de `Demand` dans le planner.
- **Comment trancher** : ouvrir l'Excel réel, regarder.
- **Statut** : open

## Q-002 — Replan post-rateage : décale, absorbe, ou marque perdu ?

- **Question** : Quand une session est ratée (completion < 0.5), le solveur doit-il replanifier ce contenu plus tard, l'absorber dans une review, ou le marquer comme acquis insuffisant ?
- **Pourquoi ça compte** : touche la sémantique de `Demand` et le contrat de `PlanGenerator.replan()`.
- **Comment trancher** : 2 semaines d'usage N=1, observer quelle stratégie le parent applique mentalement.
- **Statut** : open

## Q-003 — Typologie TD : prof / tutorat asso / tutorat privé tracée ou uniforme ?

- **Question** : Tous les TDs sont-ils équivalents pour le solveur (déclenchent le même buffer), ou doit-on distinguer la source (cours magistral, tutorat associatif, tutorat privé) ?
- **Pourquoi ça compte** : si distinction nécessaire, il faut ajouter une colonne `source` à `Event` et étendre `relative_to_event`.
- **Comment trancher** : observation parent — est-ce qu'il prépare différemment selon le type ?
- **Statut** : open

## Q-004 — État/fatigue étudiant : tracé explicitement ou évalué à l'œil ?

- **Question** : `fatigue_indicator` doit-il être saisi (slider parent, emoji étudiant), calculé (heuristique sur les sessions ratées), ou simplement ignoré et laissé à l'observation humaine ?
- **Pourquoi ça compte** : conditionne la 5e famille de contraintes (conditionnelles) et la calibration des heuristiques de signaux faibles.
- **Comment trancher** : observer 2 semaines d'usage. Si le parent ajuste les contraintes en réaction à la fatigue qu'il observe → mieux vaut le tracer.
- **Statut** : open
