<!-- ETDEL © 2026 — rapport : instructeur, gardes sur dernier_etat, textes d'aide, vitesse du glissé -->
# Instructeur : relecture de chantier/defauts_instructeur (Phileas 6e57c04)

Fichier modifié : `chantiers\defauts_instructeur_phileas\instructeur\instructeur.gd` (rien commité ; patch de référence : scratchpad `relecture_garde\fix.patch`).

## Correctifs
1. **Garde `dernier_etat != null`** : `_navires_prenables()` (l. 1363-1364 : sans état, liste vide) et `_deposer_navire()` (l. 1417-1418 : sans état, retour avant `choisir_navire`).
2. **Textes d'aide** : en-tête (l. 29-30), aide de placement lancé / en cours (l. 2054-2058), aide du panneau « Déplacer » (l. 2061) : le clic choisit, le glissé déplace, cap et vitesse gardés ; « Appliquer sur place » règle cap et vitesse du panneau.
3. **Vitesse du glissé** (l. 1420-1422) : `clampf(etat.u, 0.0, Protocole.VITESSE_DEPLACEMENT_MAX)` ; la constante existe déjà (`reseau/protocole.gd` l. 226, 15,43 m/s = 30 nd, miroir de `pytheas/commun/protocole.py` l. 305). La dérive v n'est pas transmise (le message deplacer n'a qu'une vitesse en avant) ; protocole inchangé.

## Preuves (pilote `--script`, zone `essai`, ports 47976/47977, serveur de la copie Pytheas par `.venv\Scripts\python.exe`, poste hors écran)
Scénario `relecture_garde\astern.toml` (ferry joué, 8 nd, cap 0). Script commun `relecture_garde\t.gd`.
- **a. Avant** : `dernier_etat` mis à null en exercice, appel de `_navires_prenables()` puis `_deposer_navire()` → deux « SCRIPT ERROR: Invalid access … on a base object of type 'Nil' » (instructeur.gd 1363 et 1416). **Après** : `prenables=0`, aucun appel d'erreur, journaux sans SCRIPT ERROR ni erreur de parse.
- **b. Avant** : `u = -1 m/s` dans le dernier état, dépôt du navire → serveur : « refusé : vitesse : nombre ≥ 0 attendu » (validation du message, avant même `salle.py`), navire non déplacé (n, e inchangés, 8 nd). **Après** : « navire déplacé par l'instructeur … 0.0 nœuds », navire en n=85904,9 e=130774,4, vitesse ≈ 0.

## Non vérifié
- Le cas (b) n'est pas joué avec un vrai navire qui cule : le poste instructeur ne peut pas donner d'ordres (« ne conduit aucun navire ») et une vitesse initiale négative est refusée par le chargeur de scénario ; `u` a été forcé à −1 dans le dernier état, puis `_deposer_navire` appelé directement (même chemin que le relâchement du glissé). Le glissé souris lui-même n'a pas été rejoué.
- Le cas (a) force `dernier_etat = null` après la connexion plutôt que d'attraper la courte fenêtre réelle avant le premier `etat`.
- Processus lancés et arrêtés par PID (avant : 28336, 16240, 22836, 22512, 30296, 29964, 13132, 20880 ; après : 8524, 17072, 14500, 17024, 10088) ; ports 47976/47977 libérés.

## Références
Utilisés : CLAUDE.md, docs/50_postes.md § 10.2, journal/instructeur_clic_echap_liste.md, journal/trafic_controle.md (méthode du pilote), `pytheas/serveur/salle.py`, `pytheas/commun/protocole.py`. Utiles : `instructeur/prise_navire.gd`.
