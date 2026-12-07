<!-- ETDEL © 2026 — compte rendu de la tâche monde_passe_editions (agent monde_s57) -->
# Passe des éditions après Antifer : question 66, le_havre éd. 5, base_bessin

Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`, branche `chantier/3D`.

## Commit
- `9a1009b` (sur 1b30771) : `outils/monde_s57/derives.py` (question 66), essai `outils/monde_s57/essai_derives.py`, éditions de 20 fiches de zone. Identité theptitprince, sans mention d'outil, pas de push. Contrôle avant commit : `grep '^code' config/zones/*.toml | sort | uniq -d` vide ; aussi passé avec `grep -h`, puisque le préfixe de fichier rend le premier toujours vide (36 codes, aucun doublon).

## Question 66 : la règle codée
- `derives.sondes()` : une sonde dans chaque carré de `cote` mailles (3 600 m en bande 3, 240 m au port, 900 m en approche) dont **la moitié au moins** des mailles est sondable : en eau (hors groupe 1 du maître), fond de la carte ≥ 0, donc ni à terre ni sur l'estran découvrant. Le test est entier, `2 × sondables ≥ mailles` : 50 % exactement passe.
- Position : la maille sondable la moins profonde du carré. Les mailles non sondables sont écartées avant l'argmin (le fond de `sans_terre` est fini à terre).
- Valeur : le fond de la carte arrondi au décimètre par défaut, la loi des autres sondes.
- Choix (défaut le plus fidèle) : un carré coupé par le bord du MNT se compte sur ses seules mailles, comme avant. Un dénominateur de carré plein aurait retiré des sondes existantes, alors que la décision dit « et non plus seulement ». Tout carré entièrement sondable garde la sonde de l'ancienne règle.
- Vérifié sur toutes les fenêtres : les anciennes sondes sont toutes gardées, aux mêmes points et aux mêmes valeurs (seuls des ajouts). Les 2 341 sondes des 23 fichiers de dérivés sont toutes dans une zone de profondeur de DRVAL1 ≥ 0. Le contrôle « aucune sonde plus profonde que le MNT » de `derives` passe partout.

## Essai
`python -m outils.monde_s57.essai_derives` (PYTHONPATH=., Python de Monde) : un carré de 4 × 4 mailles, moitié Est en eau, moitié Ouest à terre ou découvrante et moins profonde. Il reçoit une seule sonde, sur la maille en eau la moins profonde (7,89 → 7,8 m). À une maille en eau de moins (moins de 50 %), aucune sonde. Passé.

## Cellules changées
Chaque zone changée prend l'édition suivante, datée du 24/11/2026, avec sa ligne dans la fiche. L'édition est celle de la zone, donc les deux cellules d'une zone de port la portent.

À part, déjà relues par ETDEL dans OpenCPN :

| Cellule | Zone | Édition | Sondes ajoutées | Cause |
|---|---|---|---|---|
| XX5LEHAV | le_havre | 5 | +42 (102 → 144) | Q64 et Q66 |
| XX4LHAPP | le_havre | 5 | +7 (5 → 12) | Q64 et Q66 |
| XX5P2000 | port_2000 | 5 | +80 (82 → 162) | Q66 |
| XX4P2APP | port_2000 | 5 | +9 (1 → 10) | Q66 |

Les autres :

| Cellule | Zone | Édition | Sondes ajoutées | Cause |
|---|---|---|---|---|
| XX5ANTIF | antifer | 2 | +108 (115 → 223) | Q66 (Q64 y était déjà, éd. 1) |
| XX4ANAPP | antifer | 2 | +15 (0 → 15) | Q66 |
| XX3SEINE | base | 9 | +43 (103 → 146) | Q66 |
| XX3BESIN | base_bessin | 4 | +40 (162 → 202) | Q64 et Q66 |
| XX3HAGUE | base_hague | 2 | +46 (38 → 84) | Q64 (voir plus bas) et Q66 |
| XX3LHAGU (BLHG) | base_large_hague | 2 | +20 (24 → 44) | Q66 |
| XX3LBARF | base_large_barfleur | 2 | +55 (233 → 288) | Q66 |
| XX3LBERK | base_large_berck | 2 | +26 (169 → 195) | Q66 |
| XX3VSAIR | base_val_de_saire | 2 | +4 (0 → 4) | Q66 |
| XX3DIEPP | base_dieppe | 2 | +31 (150 → 181) | Q66 |
| XX3LCOSQ | base_large_cosqueville | 2 | +8 (1 → 9) | Q66 |
| XX3LHAVR | base_large_havre | 2 | +23 (0 → 23) | Q66 |
| XX3LSUSX | base_large_sussex | 2 | +39 (161 → 200) | Q66 |
| XX3BSOMM | base_baie_somme | 2 | +8 (0 → 8) | Q66 |
| XX3FECAM | base_fecamp | 2 | +46 (234 → 280) | Q66 |
| XX3LDIEP | base_large_dieppe | 2 | +22 (0 → 22) | Q66 |
| XX3LNEVI | base_large_neville | 2 | +28 (11 → 39) | Q66 |
| XX3LWIGH | base_large_wight | 2 | +28 (0 → 28) | Q66 |
| XX3LCAUX | base_large_caux | 2 | +22 (0 → 22) | Q66 |

Comparaison objet par objet (classe, attributs, géométrie, hors identifiants), faite avec `lecteur_s57`, entre la cellule d'avant (`build/enc/ENC_ROOT`, 21/11) et la nouvelle :
- XX5P2000 et XX4P2APP : seules les sondes changent ;
- XX5LEHAV : 16 objets changent de géométrie, sans changement de classe ni d'attribut (13 DEPARE, 2 SLCONS, 1 LNDARE) ;
- XX4LHAPP : 15 objets (13 DEPARE, 1 SLCONS, 1 LNDARE) ;
- XX3HAGUE : 4 objets (2 DEPARE, 1 LNDARE, 1 COALNE) ;
- XX3BESIN : 3 objets (1 DEPARE, 1 LNDARE, 1 COALNE).

Dans les dérivés, l'écart est celui de la question 64 : des sommets retirés d'une zone de profondeur. Les objets voisins qui partagent cette limite le perdent avec elle par la topologie. Je n'ai pas vérifié sommet par sommet, dans la cellule, que ce sont les mêmes sommets.

Inchangées, aux mêmes octets que leur cellule d'avant (réexportées et comparées) : **XX3MERSB, XX3PCAEN, XX3SAVAL**. Aucun carré de 3 600 m n'y est à moitié en eau (bandes étroites : Mers, Orne maritime et canal de Caen, Seine aval), donc toujours aucune sonde.

Deux passes (dérivés puis cellule) aux mêmes octets pour les 23 cellules changées : SHA-256 égaux entre passe 1 et passe 2. Contrôles de `derives` et d'`exporteur` passés, raccords des bandes 3, 4 et 5 compris.

## Question 64 sur XX3HAGUE
La question 64 dit que « toutes les autres fenêtres gardent leurs octets ». Or le seul écart de DEPARE de base_hague hors des sondes est un sommet de la question 64. Une zone de profondeur 0–2 m, vers 479 309 E, 491 540 N (Lambert Manche), y perd 2 sommets à moins de 11 m l'un de l'autre : le bout d'isobathe que la question 64 coupe. Les DEPCNT sont identiques. C'est le même effet qu'au Havre (5 sommets) et à base_bessin (2 sommets). Contre-épreuve : le `derives.py` d'avant 59fb4e3, sur le maître actuel, donne une zone de profondeur différente de celle du code actuel, à base_hague comme à base_bessin. L'effet vient donc du seul code de la question 64, pas du maître de base_hague (modifié le 23/11, après les dérivés d'avant). XX3HAGUE change de toute façon par la question 66. La phrase de la question 64 est donc inexacte pour XX3HAGUE ; je laisse la correction du document à l'agent principal.

## Limite connue, non corrigée
Les sondes d'obstacle sont écrites en float32 (`outils/monde_s57/navigation.py:407`) : 11 obstacles sur 14, écart au plus de 6e-7 m. Pas de correction : on ne réécrit pas des maîtres gelés pour moins d'un micron (orchestrateur général, 24/11/2026).

## Pas fait, ou pas vérifié
- **Chaîne du monde non lancée** (consigne) : `build/monde/ecdis/ENC_ROOT` garde les cellules d'avant. Les nouvelles éditions ne sont que dans `build/enc/ENC_ROOT` et `build/derives`. L'orchestrateur relance `paquet --monde`.
- **MERSB, PCAEN, SAVAL restent sans sonde.** La règle à la lettre n'y pose rien. Le manque que la question 66 voulait combler y demeure : en Seine aval, aucune sonde sur la cellule. Question proposée, avec son défaut : laisser tel quel, la règle étant la même pour toutes. Elle est à porter dans « Questions ouvertes » de `docs/30_monde.md` par l'agent principal ; je ne l'ai pas écrite, le document étant commun.
- **seine_estuaire** (XX5SESTU, XX4SEAPP) : maître du monde, mais sans dérivés dans cette copie, donc sans cellule. Il n'est pas produit et son édition n'est pas touchée.
- **base_auge, base_douve, base_risle, base_saint_lo** : sans cellule, non dérivées.
- **Recette par zone** : `--zone` lit `build/godot`, qui porte port_2000. Une autre tâche y écrit en ce moment : `tuiles` et `remarquables` sont du 24/11 à 11 h 16.
  - De ce lancement, seules les lignes de port_2000 sur la cellule et les sondes se lisent. La concordance maître ↔ cellule S-57 est conforme. Aucun écart de sonde : les 162 sondes jugées ne sont jamais plus profondes que le fond.
  - Les autres échecs de port_2000 (DRVAL1 face à la grille de `build/godot`, bâti, cotes des DRGARE) jugent un `build/godot` qui n'est pas celui de ces cellules. Ils sont hors de cette tâche.
  - Ces lancements ont écrasé `build/recette/le_havre`, `build/recette/port_2000` et `build/recette/antifer` par des rapports NON CONFORME sans valeur.
  - le_havre et antifer : contrôles interrompus, `build/godot` n'est pas leur zone.
  - base_bessin : la recette `--zone` ne prend pas une fenêtre de base (KeyError `niveaux`).
  - La vraie recette de ces cellules est celle de `--monde`, après la chaîne.
- **OpenCPN** : XX5LEHAV, XX4LHAPP, XX5P2000, XX4P2APP, XX5ANTIF et XX4ANAPP sont à relire par ETDEL. Une sonde d'un carré à moitié en eau tombe souvent près du bord de l'eau, sur la maille la moins profonde.

## Références
### Documents utilisés
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_passe_editions.md` (la tâche).
- `docs/30_monde.md` : questions 64 et 66, § 7.8.1 (éditions, étape 12), § 7.8.2 et § 7.7.4 (dérivés), § 7.11.3 (édition des cellules).
- `docs/00_cadre.md`, `docs/90_organisation.md` (règles communes).
- Code : `outils/monde_s57/derives.py`, `exporteur.py`, `paquet.py`, `outils/monde_recette/recette.py` ; `config/monde.toml`, `config/zones/*.toml`.

### Documents utiles
- S-57 App. B.1 (spécification de produit ENC, éd. 2.0) ; UOC éd. 4.4.0 (sondes, zones de profondeur).
