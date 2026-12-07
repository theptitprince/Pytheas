<!-- ETDEL © 2026 — compte rendu de la tâche monde_recette_fonds_25 (agent monde_recette) -->
# Recette du monde : fonds_25 des tuiles de 9 (18/11/2026)
Copie `chantiers\3D` (`chantier/3D`), seuls `outils/monde_recette/recette.py` (+57 −25) et `preuve.py` (+26 −9) modifiés ; rien commité, rien téléchargé ; `build/monde/` (2dfed40bc54f) lu seulement ; aucun outil de production lancé.

## Changé
- `FONDS_25` (clé 25) et `PAS_LECTURE` {15, 13, fonds_25, 11, 9}, hors de `PAS_NIVEAU` ; `FICHIERS_TUILE` étendu ; « Monde livré » exige `fonds_25.*` sur chaque tuile de 9 et nulle part ailleurs.
- `mosaiques`, `valeurs_niveau`, `altitude_monde` : lecture du fond comme le moteur, le plus fin présent dans l'ordre 15, 13, fonds_25, 11, 9 ; toujours dans la maille qui contient le point (pas en bilinéaire). Écrite d'après le contrat, sans Pytheas ni `grilles.py`. Libellé « fonds_25 » dans le compte par niveau.
- `fonds_du_monde` : la boucle des tuiles refaite une fois pour `fonds_25.*` (en-tête sur le réseau de la base, NaN hors de la tuile, une seule tuile par maille, aucun jour, chaque maille = MNT de la base au bit près). Les mailles de la base sans tuile de 9 sont comptées à part, sans écart.
- Cause du non-conforme réécrite : raccord des niveaux 15 et 13 (question 27) ; elle ne parle plus d'agrégation au 11 et au 9.
- `preuve.py` : `grille()` prend le nom du fichier ; un défaut ajouté : une maille de fonds_25 relevée à 10 cm au-dessus d'une sonde de XX3SEINE, là où ni le 15 ni le 13 ne répondent.

## `recette --monde` (2 min 16 s ; code 1) : NON CONFORME, 1 contrôle en échec sur 38, 4 écarts
- base, carte ≤ fond : DRVAL1 plus profond sur 169 mailles (15 : 8, 13 : 161), dérivés comme cellule ; points d'isobathe : 46 dans les dérivés, 59 dans la cellule, jusqu'à 4,45 m vers 618 340 / 465 715 ; sondes 0. Aucun écart à fonds_25, au 11 ni au 9. C'est E de l'étude, au nombre près.
- Fonds du monde OK : fonds_25 sur 3 tuiles, 12 434 904 mailles, chacune dans une seule tuile (2 à moins de 1 mm d'un côté, non jugées), aucun jour ; 5 463 571 égales au MNT de la base au bit près, 6 971 333 hors de la base ; **754 028 mailles de la base hors de toute tuile de 9** (même nombre que la tâche).
- Monde livré OK (648 fichiers, version 2dfed40bc54f). Les 4 maîtres aux mêmes états qu'avant.

## `preuve --monde` (4 min 38 s ; code 0) : FAITE, 10 défauts sur 10
- Nouveau défaut relevé par « base : Fonds : profondeur » (1 sonde des dérivés, 0,10 m, en 572 112,5 / 495 162,5).
- Il est relevé aussi par « Fonds du monde ».

## Douteux
- Lecture à la maille, pas en bilinéaire : avec la lecture du moteur, l'étude donne 205 mailles et 49/62 points d'isobathe.
- Une maille de base à moins de 1 mm du côté d'une tuile n'est pas jugée.
- Le ZH de la base vient de `maree.evaluation.surface`, comme avant.
- La boîte `emprise` de monde.json reste calculée sur `altitude.*` seuls.

## Références
### Documents utilisés
- `.claude/taches/monde_recette_fonds_25.md`, `.claude/agents/monde_recette.md`, `CLAUDE.md` ; `docs/30_monde.md` § 7.12.1. Journaux `monde_pyramide_recette.md`, `monde_pyramide_fonds_base_etude.md`.
- Monde (`chantiers\3D`) : `recette.py`, `preuve.py`, `grilles.py` (lu), `config/monde.toml`, `build/monde/`.
### Documents utiles
- OHI S-57 éd. 3.1, App. B.1 (DEPARE, DRVAL1, SOUNDG) ; PROJ, `lcc` ; carroyage z/x/y (wiki OpenStreetMap, « Slippy map tilenames »).
