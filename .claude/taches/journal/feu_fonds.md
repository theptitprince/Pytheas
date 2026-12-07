<!-- ETDEL © 2026 — compte rendu partiel de la tâche feu_fonds -->
# feu_fonds — compte rendu partiel (preuve sur toutes les zones en attente du signal)
- Feu d'obstacle : `terre.py` (`feu_obstacle`, `MARQUE`, `NOMMES`, boucle des amers) pose le feu d'un pylône (couche `pylons` nommée par `[terre.amers]`) ; CATLIT 6 sans couleur ni caractère reçoit COLOUR 3, LITCHR 2 (Fl), SIGGRP (1), SIGPER 3 s (20 éclats/min), VALNMR 2 M (# ESTIME), HEIGHT = sommet de l'amer − 1 m (# ESTIME, précédent de la Hève) ; au-delà de 150 m non posé et listé. Les trois points `NOMMES` sont repris à l'identique de seine_aval (fusion sans conflit attendu).
- Source : arrêté du 23/04/2018 (Légifrance, TRAA1809923A), tranche 45 à moins de 150 m : feu MI type B rouge à éclats. Texte NON lu en entier (résumé de recherche) : à confronter à l'annexe I.
- Exporteur : `manquants` inchangé (exige COLOUR, LITCHR, SIGPER) ; docstring corrigée.
- Gel 3 : feux de l'étape 7 admis (`aeriens`) ; `porteurs` les ignore (marqueur dans SORIND) ; la table LIGHTS_P n'est réécrite que s'il y a un feu d'obstacle (sinon octets inchangés).
- Essai : `python -m outils.monde_s57.essai_feu_obstacle` conforme.
- Fonds : `refaire_a_neuf` ajouté à `fonds.py` (import tardif), `releve_carte.py`, `squelette.py`. Cause trouvée : le fid de DRGARE_A repartait en autoincrément à chaque passe → `sqlite_sequence` remis à zéro dans `ecrire_dragues`. Preuve le_havre : trois passes `fonds --ecraser` au même sha256 (3eb2f293…), contenu égal couche par couche à a20a518 (hors fid), MNT inchangé.
- Non vérifié, attend le signal : preuve « autres zones aux mêmes octets » pour terre (aucune zone n'a de pylône nommé dans cette copie : feu_obstacle n'agit que sur la couche pylons) ; releve_carte et squelette non rejoués ; feu d'obstacle non essayé sur données réelles (Radicatel, seine_aval, hors copie).
- Commit : chantier/feu_fonds, voir git log.
Références : docs/30_monde.md § 7.8.1 ; arrêté du 23/04/2018 ; tâche feu_fonds.md ; monde_cadre_30_11.md.
