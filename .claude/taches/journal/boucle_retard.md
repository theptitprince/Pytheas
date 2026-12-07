<!-- ETDEL © 2026 — journal : retard de la boucle mesuré après le rattrapage, accélération effective au poste instructeur -->
# Retard vrai et accélération effective (30/11/2026)

Copies : `chantiers\boucle_retard` (Pytheas, `chantier/boucle_retard`, partie de 8dad577), `chantiers\boucle_retard_phileas` (Phileas, partie de 2578e83).

## Constat préalable (horloge factice, `scratchpad\boucle\croissance.py`)
Un pas qui coûte 1,7 × dt/accélération (×4) : les fins de tour tombent à 0,07 ; 0,13 ; 0,24 ; 0,42 ; 0,72 ; 1,25 ; 2,2 ; 3,7 ; 6,3 ; 10,8 ; 18,4 ; 31,2 ; 53,1 s. `pas_dus` est figé au début du tour, donc en surcharge chaque tour est 1,7 fois plus long que le précédent. Conséquences :
- une mesure prise seulement en fin de tour reste figée de plus en plus longtemps. Le retard est donc lu à la demande (`retard_actuel`), d'une référence que la boucle pose en début de tour ;
- **non corrigé (boucle intouchée)** : pause et accélération ne sont lues qu'en début de tour. En surcharge soutenue, un changement demandé par l'instructeur ne prend effet qu'au tour suivant, soit au bout de dizaines de secondes. C'est une décision pour l'orchestrateur général.

## Fait
- `boucle.py` :
  - `retard_actuel()` : temps dû à l'instant de la lecture, rattrapage compris, moins l'heure atteinte ; lisible de tout thread.
  - Base de cette mesure : un triplet (horloge, `temps_du`, taux) posé en début de tour, juste après `precedent = maintenant` ; c'est la seule ligne ajoutée à `run`.
  - La l. 120 lit `retard_actuel()`.
  - `acceleration_effective()` : heure gagnée / horloge sur `FENETRE_CADENCE` = 5 s. La fenêtre est vidée en pause et à chaque changement d'accélération ; la valeur reste None en deçà de `DUREE_CADENCE_MIN` = 1 s. Les deux seuils sont `# ESTIME`, avec leur méthode.
  - Sommeil, accumulateur, `pas_dus`, ordre et nombre des pas : inchangés.
- `salle.py` (`BoucleArretee`) : `retard_actuel()` rend 0 et `acceleration_effective()` rend None.
- `reseau.py`, `flux.py`, `publication.py` : `etat.retard` = `retard_actuel()` à la publication ; `etat.acceleration_effective` est publiée seulement si elle est connue.
  - `message_etat` reçoit un paramètre mot-clé à défaut None, que `_examiner` et `lignes_trace` ne passent jamais : aucune grandeur d'horloge nouvelle dans la trace ni dans les empreintes. `retard_s` y était déjà, comme colonne non rejouée.
- `journaux.py` : seule la surveillance du temps réel est touchée (docstring l. 96-99 et `_surveiller`). Elle lit `boucle.retard_actuel()` au lieu de son propre calcul, d'où une seule mesure pour l'instructeur, `anomalies.jsonl`, `session.json` et le bilan de `__main__.py`. Aucun épisode n'est ouvert avant le premier pas.
  - `edition_zone` (l. 247), `PERIODE_EXAMEN`, l'examen des alertes et les l. 164-173 sont intouchés : la fusion avec `chantier/journaux_monde` doit se faire sans conflit.
- Protocole :
  - `etat.acceleration_effective` (nombre ou null, défaut null), PROTOCOLE reste 1.
  - `PROTOCOLE_RESEAU.md` : ligne « En cours (30/11/2026) » et ligne de champ.
  - Exemples : nouveaux `etat_acceleration_effective` et `invalides/etat_acceleration_effective_chaine` ; les `lu` des 29 trames `etat*`, inchangées, ont gagné le défaut null.
- Phileas :
  - `protocole.gd` : `Etat.acceleration_effective`, NAN si absente.
  - `instructeur.gd` : étiquette « tenue ×2,4 » à côté du choix d'accélération, en couleur d'avertissement au-delà de 5 % d'écart (`ECART_ACCELERATION`, `# ESTIME`, avec sa méthode). La bulle donne aussi le retard. L'étiquette est cachée quand le champ est absent ou que le poste est hors ligne.
  - Flux des cabines inchangé.

## Preuves
- `tests/noyau/test_temps_reel.py`, 6 tests nouveaux :
  - retard vrai avec un pas de 30 ms à ×1 (> 4 s, égal au vrai retard) ; retard sous un pas en temps réel tenu ;
  - accélération effective ×1 → 1,0, ×4 → 4,0, pas lent à ×1 → 2/3, pas lent à ×4 → 2,0 (à 0,5 %) ;
  - None en pause et après un changement d'accélération ;
  - deux horloges (pas instantané contre 50 ms, surcharge, mesures lues à chaque pas) : mêmes empreintes après 300 pas.
- `pytest tests/noyau tests/serveur` (avant la consigne de charge) : 819 réussis, 17 ignorés. Depuis la consigne, seulement des tests ciblés.
- Rejeu de `2026-11-30_082112_q41`, `--sans-trace-fine` : IDENTIQUE au bit près, 302 lignes, pas 0 à 15043.
  - Le monde `manche` a été lié par une jonction temporaire de la copie vers `Pytheas\monde\manche`, retirée ensuite ; rien n'a été écrit dans le dossier de séance (dates inchangées).
- `verifier_protocole.gd` : 210 trames valides relues à l'identique, 249 refusées, 0 faute.
- Ancien et nouveau : le lecteur 2578e83 lit la trame neuve, valide et champ ignoré ; le lecteur neuf lit la trame ancienne, valide, NAN.
- Étiquette de l'instructeur, scène instanciée hors écran (port 47995, sans serveur) : ×4 demandé et ×2,4 tenu donnent l'étiquette visible et en couleur ; ×3,9 donne l'étiquette sans couleur ; sans le champ, elle est cachée.
- Aucune mesure de cadence longue.

## À signaler
- Le bandeau « Retard du serveur » de `poste.gd` (tout_en_un, mode labo ; seuil 0,5 s) s'affichera désormais vraiment en surcharge.
- Le « retard max » du bilan de fin, lu par `mesure_charge.py` (`retard_max_ms`), et le `retard` publié qu'il relève changent de sens : ce sont désormais de vrais retards. Les mesures de charge antérieures ne s'y comparent plus.
- En surcharge soutenue, le retard croît sans borne (rattrapage sans saut, comportement inchangé) ; le repasser à ×1 ne l'efface qu'au rythme de la machine.

## Références
Documents utilisés : `.claude\taches\boucle_retard.md`, `CLAUDE.md`, `docs\00_cadre.md` § 4.8, `journal\recette_f1.md` (note de l'orchestrateur), `journal\recette_retard_chargement.md` ; `pytheas/serveur/boucle.py`, `journaux.py`, `reseau.py`, `flux.py`, `publication.py`, `salle.py`, `pytheas/commun/protocole.py`, `PROTOCOLE_RESEAU.md` ; Phileas `reseau/protocole.gd`, `instructeur/instructeur.gd`, `outils/verifier_protocole.gd`.
Documents utiles : `journal\recette_f3.md` ; essais hors dépôt `scratchpad\boucle\` (`croissance.py`, `essai_instructeur.gd`, `essai_compat.gd`, `rejeu_q41.txt`).
