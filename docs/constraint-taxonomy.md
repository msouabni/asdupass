# Taxonomie de contraintes

Le langage de contraintes asdupass couvre ~95 % des règles tacites qu'un parent, tuteur ou étudiant pourrait formuler, sans recourir à du code custom.

## Hard vs soft

- **Hard** : viole = plan invalide. Le solveur la respecte absolument ou émet une erreur.
- **Soft** : contribue à la fonction objectif. Le solveur tente de la respecter, mais peut la violer si compensée par d'autres soft. Chaque soft a un `penalty_weight`.

## Les 7 familles

### 1. Temporelles
Slots autorisés/interdits, périodes bloquées, buffers relatifs à un événement.
- « Dimanche AM réservé aux anciennes matières » (hard, scope `weekday=sunday`)
- « Pas de travail après 21 h » (hard)
- « Veille de TD : pas de first_pass » (hard, `relative_to_event`)
- « Vacances de Noël : -50 % charge » (soft, `date_range`)

### 2. Capacité
Budgets temps par jour, semaine, matière. Bornes min/max de session.
- « Max 7 h/jour effectif » (hard)
- « Max 42 h/semaine » (hard)
- « Session ∈ [25, 90] min » (hard)
- « Max 3 sessions consécutives sans pause longue » (hard)

### 3. Répétition
Logique de spaced repetition : intervalles cibles, seuils de réinjection selon perf.
- « Intervals 1-3-7-14-30 jours » (soft, défaut)
- « Si EB UE5 < 12 → × 1.5 fréquence UE5 » (conditionnelle ∩ répétition)

### 4. Relationnelles
Ordonnancement, priorités, exclusivités entre cours/matières.
- « Anatomie avant Histologie » (hard, prerequisite)
- « UE5 coeff 4 > UE2 coeff 1 sur l'arbitrage temps » (soft, priority)
- « Pas 2 matières lourdes le même jour » (soft, exclusivity)

### 5. Conditionnelles / réactives
Règles qui s'activent en fonction de l'état observé.
- « Si EB UE5 < 12 → +50 % temps UE5 semaine suivante »
- « Si 3 sessions ratées d'affilée → alerte parent + replan adouci -30 % charge »
- « Si fatigue > seuil → bascule matières dures vers révision matières maîtrisées »

### 6. Préférentielles (soft uniquement)
Préférences douces qui orientent sans contraindre.
- « Préférer matin pour matières dures » (penalty 0.5)
- « Éviter samedi soir » (penalty 0.3)
- « Préférer sessions courtes l'après-midi » (penalty 0.2)

### 7. Personnelles
Profil cognitif et contraintes vie de l'étudiant.
- « Chronotype matin : performance dégradée après 16 h sur matières conceptuelles »
- « Sport mardi/jeudi 18-20 h » (hard, `recurring_unavailable`)
- « Fatigue cyclique : -20 % capacité semaine M-1 EB » (soft, conditionnelle)

## Rule types V0 (les 6 implémentés)

| rule_type | famille | category | params |
|---|---|---|---|
| `content_age_min` | temporal | hard | `{days: int}` |
| `weekly_hours_max` | capacity | hard | `{hours: float}` |
| `daily_hours_max` | capacity | hard | `{hours: float}` |
| `relative_to_event` | temporal | hard | `{event: str, offset_days: int, deny_types: [str]}` |
| `review_intervals` | repetition | soft | `{days: [int]}` |
| `time_of_day_preference` | preferential | soft | `{prefer_before \| prefer_after: "HH:MM"}` |

## Convention d'écriture

```yaml
- id: <snake_case unique>
  family: <one of 7>
  category: hard | soft
  scope:
    students: [Student.id]      # vide = tous
    subjects: [Subject.id]      # vide = tous
    courses: [Course.id]        # vide = tous
    weekdays: [monday..sunday]  # vide = tous
    date_range: [date, date]    # null = pas de borne
  predicate:
    rule_type: <one of V0 list>
    rule_params: <dict according to rule_type>
  penalty_weight: 1.0           # utilisé si soft
  rationale: "<phrase humaine pour debug et explication student>"
  authored_by: parent | tutor | student | system
  active: true
```

## Extension future (V1+, hors MVP)

- DSL d'expression de prédicat (booléen sur attributs Session/Course/Student/Calendar) pour règles custom sans nouveau rule_type.
- Extraction NL → contrainte via LLM (interview semi-structurée parent/tuteur).
- Templates pré-paramétrés par profil (« parent PASS Sorbonne », « LAS L1 stressé », « redoublant »).
