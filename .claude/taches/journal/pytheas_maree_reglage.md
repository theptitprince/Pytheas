<!-- ETDEL © 2026 — journal de la tâche pytheas_maree_reglage (agent environnement, 22/11/2026) -->
# Marée réglée par l'instructeur, avant et pendant l'exercice (`chantier/maree_reglage`, non commité)
- **Fichiers touchés** :
  - protocole : `protocole.py` (`maree` du message `environnement`, ajouté à `_au_moins_un`, `lire_maree`, `COEFFICIENT_MAREE_MIN/MAX`) ; `PROTOCOLE_RESEAU.md` (une ligne au tableau, phrase « au moins l'un de » complétée) ;
  - exemples : trois neufs (`environnement_maree`, `invalides/environnement_maree_coefficient_hors_bornes`, `invalides/environnement_maree_port_absent`), et **`"maree": null` ajouté au `lu` des six `environnement*.json` valides (Phileas doit faire de même)** ;
  - serveur : `maree_monde.py`, `monde.py`, `reseau.py`, `journaux.py`, `rejouer.py`, `publication_champs.py`. `champs.py` et `salle.py` ne changent pas, ni la forme de `champs` et de `marees`.
- **Conversion** : l'heure UTC est convertie une fois, à la réception, en `maree_pm_h`. C'est la PM du jour (veille, jour, lendemain) la plus proche de l'instant du pas en cours (pas 0 en préparation). Le pas d'application suit d'un pas ou deux ; l'écart ne compte qu'à 12 h pile.
- **Remplacement** (`maree_monde.fournisseur_regle`) :
  - même fabrique qu'au chargement, dans le fil réseau (50 à 70 ms) ; elle rend un `EnvironnementZone` neuf, caches neufs, car le cache des navires n'est pas repéré par la marée ;
  - `Monde.avancer` fait seulement l'affectation au début du pas, après les zones ;
  - un refus (`ErreurMaree`, donc `erreur` avec motif) se décide avant tout dépôt : rien du message n'est appliqué, vent compris.
- **Publication** :
  - `Monde.environnement_retenu()` donne le dernier fournisseur déposé, comme `reglages_retenus`. `champs` et `marees` le montrent aussitôt, entre le lancement et le déclenchement compris (vérifié : 60 dès l'accusé) ;
  - l'identité du fournisseur entre dans la clé d'envoi de `marees` ;
  - en préparation, les réglages vont dans `salle.preparation["_maree_monde"]` et l'aperçu est remplacé ; le lancement les écrit au scénario (`maree_pm_h = 6.0`).
- **Journal** : `{"pas", "genre": "maree", "reglages": {maree_coefficient, maree_port, maree_pm_h}}`, sur une ligne à part ; le rejeu repasse par `fournisseur_regle`.
- **Port par défaut** : la cause est côté serveur. « PK 364,775 : Balise A » est vraiment le plus proche du navire (0,26 M, contre 3,04 M pour Le Havre). `maree_port` passe désormais en tête s'il est dans l'emprise. Avec le défaut Brest (hors emprise), l'ordre reste par distance : un scénario sans `maree_port` ouvre encore sur Balise A.
- **Contrôles hors réseau** (`essais_maree\essais_reglage.py`, 0 échec) :
  - modèle réglé identique au modèle du scénario réglé (origine, amplitudes, écluses, port) ;
  - réglage au pas 0 : états identiques sur 1 500 pas, `champs` et `marees` identiques, depuis le même état de départ. Le lancement règle vitesse sur l'eau et pas d'autopropulsion sur la marée de départ, donc deux lancements diffèrent par cet état ;
  - réglage au pas 500 : `EnvironnementLocal` et `champs` identiques au scénario réglé (même état, même pas) ;
  - minuit : 23 h 40 avec PM à 00 h 20 donne +39,97 min ; 00 h 10 avec PM à 23 h 50 donne −20,03 min ;
  - refus avec motif, marée inchangée : port inconnu, `maree_m`, zone `essai`, cours d'eau à 127° de phase.
- **Saut à BM au coefficient 120** dans le chenal : marée au navire de 7,46 à 0,57 m au-dessus du ZH, aucun NaN, aucune exception ; pas d'application de 2 à 3 ms (médiane des suivants 1,3 ms).
- **Réseau** (TCP 47320) :
  - port inconnu et coefficient 121 refusés ; coefficient 45, puis 120 avec vent ; Le Havre en tête ;
  - temps réel avec réglages : calcul max 28,6 puis 31,3 ms, retard max 19,2 puis 17,4 ms ;
  - même script sans réglage : 56,5 ms et 22,6 ms. Le retard est en dents de scie toutes les 3 à 4 s pendant toute la session, déjà là sans réglage.
- **Rejeu et non-régression** :
  - rejeu IDENTIQUE au bit près des sessions avec réglages : en cours, en préparation, lancé non déclenché ;
  - sessions à marée fixe (`essai`, `manche` avec `maree_m`) enregistrées avec l'ancien code et rejouées avec le nouveau : IDENTIQUE ;
  - banc KVLCC2 identique à `main` hors temps de calcul ; exemples : 200 valides, 238 invalides, 0 échec.
- **Monde des essais** : `pyramide\monde\manche` copié dans `monde\manche\` de la copie (ignoré par git) ; sessions dans `essais_maree\enreg*`.
- **Questions** :
  - la PM réglée n'est exacte qu'aux coefficients 45 et 95 ; ailleurs, le décalage de `ports.json` est interpolé linéairement. Maximum de la courbe du Havre : −8,7 min (coefficient 20), +2,8 (70), −5,7 (120). Faut-il une courbe de décalage par coefficient chez Monde ? Défaut : tel quel ;
  - en préparation, changer ensuite `debut` déplace la PM en UTC ;
  - après un réglage, toute la courbe est redessinée, passé compris.
- **Radar (agent `capteurs`)** :
  - dans `ServeurRadar.rappel`, détecter un nouvel élément de `monde.journal_maree` ;
  - mettre sur `_controle` `("maree", numero_exercice, (MareeMonde neuf, debut_unix, dt), pas)`, avec `pas = journal_maree[-1][0]`. Le modèle est picklable comme dans `monde_radar` ;
  - le processus prend ce modèle pour les lots de pas ≥ `pas`. Le cache `reperes_maree` reste valable : la géométrie ne change pas.

## Références
Utilisés : la tâche ; journaux `pytheas_maree_monde`, `pytheas_maree_publication`, `pytheas_maree_radar_cache`, `phileas_maree_captures_instructeur` ; `docs/00_cadre.md` § 4.5 et § 4.8 ; `docs/30_monde.md` § 7.7 ; `maree_monde.py`, `champs.py`, `monde.py`, `reseau.py`, `journaux.py`, `rejouer.py`, `protocole.py`, `PROTOCOLE_RESEAU.md` ; lus : `salle.py`, `commun/maree.py`, `capteurs/radar/processus.py` et `grille.py`.
Utiles : `monde\manche\maree\ports.json` ; `docs/50_postes.md` § 10.
