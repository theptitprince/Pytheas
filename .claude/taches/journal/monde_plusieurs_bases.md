<!-- ETDEL © 2026 — compte rendu de la tâche monde_plusieurs_bases (agent monde_3d, 20/11/2026) -->
# Plusieurs bases par tuile : tuile 9/256/174 avec base, base_fecamp, base_dieppe et base_seine_aval
- **grilles.py** : `_bases` neuve (l. 133-193). Elle lit chaque fenêtre sur son rectangle : empreinte, règle de la PM95, LNDARE_A, carte (DEPARE_A de `derives_u3`, aucune sans `[s57]`). Elle en fait une mosaïque de 25 m : la fenêtre qui contient le centre répond, sinon le premier MNT de la liste (liseré). Elle s'arrête sur une maille de 25 m dans deux fenêtres ou sur un chevauchement plus large que `JOINT` = 1 cm (l. 69). base ∩ base_seine_aval mesure 18,9 m² sur 40,9 km, moins de 2 mm de large : c'est l'arrondi des sommets, admis.
  - `preparer` l. 102-108. Plancher de la toile pris dans la mosaïque, l. 219.
  - Bilinéaire repéré depuis l'origine de la première fenêtre, l. 312 et 462. Sinon, le décalage de la boîte de 1 km change des bits (jusqu'à 7,6e-6 m) loin des fenêtres neuves.
  - Contrôles 2b (LNDARE_A de toutes les fenêtres, l. 520) et 5 (l. 606).
- **recette.py** : `fonds_du_monde` réécrit la même mosaïque, l. 1894-1942 et 1985. `bases` est désormais une liste ordonnée, l. 2168.
- **preuve.py** : l. 422, la sonde est prise dans la première fenêtre.
- **config/monde.toml** : `base = [...]`, l. 30.
- **Non-régression** (`base` seule, rejouée avant l'ajout) : `grilles --controle`, puis `monde --tuile 9/256/174`, `donnees_moteur --monde --controle`, `recette --monde` et `paquet --monde --controle`. Résultat : les 666 fichiers du manifeste aux mêmes SHA-256, version 203432b4defc, paquet.json identique, rapport de recette identique, CONFORME 38/38, preuve 27/27.
- **Quatre bases** : `grilles --controle` deux fois, `monde` (23 tuiles) `--controle`, deux passes aux mêmes SHA-256 sur 155 fichiers. `donnees_moteur --monde --controle`, puis `recette --monde`, puis `paquet --monde --controle` : deux passes aux mêmes octets.
  - Monde **6f6d008eed03** : recette **CONFORME 38/38**, preuve **27/27**.
  - La première recette a échoué, comme attendu : paquet.json était encore à l'ancienne version. Je l'ai relancée après `paquet`.
  - Bâti et remarquables inchangés.
- **Tuiles ajoutées** : 8 tuiles de 11 (y696 et y697, de 1024 à 1027 ; `pyramide.enfants` de 9/256/174), dont 1024/696 toute en mer. Aucune tuile de 9 ni de 13 ajoutée.
  - Écrites en plus : 6 tuiles de 13 (4108-4110 × 2796-2798) et 2 tuiles de 11 (1027/698, 1027/699), sans source jusqu'ici.
  - Changées : 9/255/174 (bande Nord par base_fecamp), 9/256/175 (liseré de base_seine_aval au sud de sa fenêtre), 9/256/174 (plus aucune maille sans source), 11/1026/698-699, 13/4107/2796-2797. 7 505 330 mailles dans `fonds_25`.
- **Seine sèche** (base_seine_aval) : le fleuve est une plaque à la PM95 du lieu (3,18 m) dans les 6 tuiles de 13 neuves. Il n'y a pas d'eau navigable à l'est de 0°30' E.
  - `seine_estuaire` s'arrête à l'ouest de 0°30' E : aucun bord de maître face à cette base. Les 88 mailles de bord « base à terre face à l'eau du maître » sont inchangées (médiane 12,8 m).
  - Les tuiles de 15 des quais S05 à S15 restent non écrites, faute de maître.
- **Marches aux bords communs** (mailles de 25 m voisines de deux fenêtres ; brut, puis hors pente locale) :
  - base/fecamp : médiane 0,045 / 0,013 m ; maximum 53,8 / 44,6 m, sur la falaise à 0,345° E 49,750° N.
  - base/seine_aval : 0,235 / 0,078 m ; maximum 9,3 / 4,9 m.
  - fecamp/dieppe : 0,055 / 0,011 m ; maximum 24,8 / 11,0 m.
  - dieppe/seine_aval : 1,01 / 0,19 m ; maximum 11,8 / 5,7 m.
  - Référence dans une même fenêtre : médiane 0,01 à 0,09 m, p95 0,10 à 0,97 m.
  - Au 11 (50 m), médianes de 0,18 à 1,84 m.
- **Vues** dans `captures\monde_base_256_174\` : `01_tuile_9_256_174_relief_eau_quatre_fenetres.png`, `02_coupe_base_fecamp.png` (en mer, 0,15° E), `03_coupe_base_seine_aval.png` (à terre, 49,52° N). Aucune marche visible au bord.
- **Ce qui reste, hors de mon périmètre** :
  - Les trois fenêtres neuves n'ont pas de rang dans `[maitres]` : leurs fiches n'ont pas de `[mentions]`, et `paquet` s'arrêterait. XX3FECAM et XX3DIEPP ne sont donc pas dans `ENC_ROOT` du monde, la règle carte ≤ fond n'y est pas jugée, et leurs sources manquent à `mentions.md`.
  - `monde_s57/bati.py` l. 364 s'arrêterait sur plusieurs bases. `urbanisme.py` l. 135 prend `[0]`.
  - `visibilite.py` prend le premier rectangle par ordre alphabétique ; sans effet ici.
  - § 7.12.1, points 1 et 6, nomme `base.toml` et `derives/base` : à mettre au pluriel.
- **Commit** `bf42c14` sur `chantier/3D` (4 fichiers).

## Références
Utilisés : tâches `monde_plusieurs_bases.md` et `monde_manche_tuiles.md` ; journaux `monde_base_256_174.md` et `monde_base_par_lot_plan.md` ; `docs/30_monde.md` § 7.5.2, 7.10.1 et 7.12.1, questions 27 et 34 ; `outils/monde_3d/grilles.py`, `pyramide.py`, `monde.py`, `donnees_moteur.py` et `visibilite.py` ; `outils/monde_recette/recette.py` et `preuve.py` ; `outils/monde_s57/paquet.py` ; fiches des quatre bases.
Utiles : `docs/90_organisation.md` § 14.6 ; `outils/monde_socle/base_couture.py`.
