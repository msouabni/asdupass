# asdupass

Planificateur d'études sous contraintes paramétrable, ciblant PASS/LAS (médecine, France). Couche méta complémentaire aux prépas existantes — pas un remplacement, pas un acteur académique de plus.

## Vision

L'échec en PASS est en grande partie comportemental (saturation, désorganisation, sur-révision aveugle, effondrement de mars), pas cognitif. Les prépas existantes (Galien, Médisup, MajorPrépa, tutorats associatifs) couvrent largement le contenu. Aucune ne couvre proprement le pilotage longitudinal de l'effort sur 9 mois sous contraintes réelles d'un étudiant et de sa vie.

asdupass = le tissu conjonctif entre la prépa, la fac et la vie réelle. Un moteur qui planifie, observe, replan, en respectant des contraintes paramétrables riches (temporelles, capacité, répétition espacée, conditionnelles, personnelles).

## Utilisateur cible

- **V0** : N=1 longitudinal — étudiant test direct, observable de l'intérieur, méthode déjà validée empiriquement en Excel/Trello.
- **V0.5** : 2-3 beta users recrutés après que la boucle tourne stable 4 semaines chez N=1.
- **V1+** : ouverture progressive aux étudiants PASS/LAS, parents-tuteurs, tutorats associatifs en partenariat.

## Edge asymétrique

L'edge ne vient pas des composants individuels (spaced repetition existe, planning sous contraintes existe). Il vient de trois choses :

1. Les **règles métier PASS/LAS spécifiques** découvertes empiriquement et formalisées dans le modèle.
2. La **couche d'observation** qui transforme l'écart planifié/réel en signal prédictif.
3. La **séparation parent/tuteur ↔ étudiant** — déchargement cognitif du paramétrage hors de l'étudiant épuisé.

## Proof mechanism

- **Court terme** (M1-M3) : proxies prédictifs — taux d'exécution du plan, qualité auto-évaluée des sessions, performance aux examens blancs vs prédiction du modèle.
- **Long terme** (M12+) : suivi pluriannuel des admis vs cohorte de référence.

Le produit se pilote sur les proxies. La preuve longitudinale sert le pitch et la légitimité, pas l'itération produit.

## Discipline de scope

**Richesse dans le modèle, pas dans le runtime.** Le langage de contraintes est extensible by design (7 familles, schéma ouvert). Le runtime V0 implémente strictement 6 rule_types correspondant aux règles réelles déjà validées en Excel/Trello.

### NOT IN MVP

- Banque de QCM (commodity, déjà couvert par les prépas)
- Tuteur IA matière (commodity)
- Cours / contenu pédagogique (bataille frontale perdue)
- Bibliothèque de méthodes (V1+)
- Communauté / chat (modération coûteuse)
- Éditeur de contraintes générique exposé à l'utilisateur final (V1)
- Multi-tenant / auth complexe (V0 = parent + étudiant fixes)
- Mobile app native (web responsive suffit)
- Généralisation hors PASS/LAS (V2+)

## Contraintes non-négociables

- Friction étudiant < 30 s/jour pour le log. Au-delà, dropout.
- Aucune lecture obligatoire pour l'étudiant côté UI parent — séparation stricte des modes.
- Latence solveur < 2 s sur horizon 4 semaines / ~50 cours.
- Replan ne casse jamais le travail déjà fait : sessions passées immutables, replan du futur uniquement.
