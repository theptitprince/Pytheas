<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_cellules (agent monde_s57) -->
# Cellules S-57 du monde en pyramide : FIDN par rang de maître (17/11/2026)
Copie `chantiers\3D`, rien commité. Python du Monde, depuis `chantiers\3D`. `build/enc/` et `Pytheas\` non touchés (lus seulement).

## Lignes changées
- `exporteur.py` : `FIDN_RANG = 10_000_000` et `fidn_maitre(zone)` (table `ids`) ajoutés.
- `rassembler(…, rang=0)` : FIDN = rang × FIDN_RANG + FIDN de `ids` ; FIDS 2 (dérivés, méta-objets) décalés du même rang.
- `controler(…, rang=0)` : le FOID attendu porte le rang.
- `exporter(zone, rang=0, racine=None)` : avec `racine` (monde), cellules dans ce dossier, sans catalogue ni raccords ; sans argument, comportement d'avant.
- `paquet.py` : `_cellules_monde` (export par maître de `[maitres]`, motifs d'absence, CATALOG.031), `_comparer_a_l_edition`, `monde(controle)`, options `--monde` et `--controle` (exclusives de `--zone`) ; `sceller` appelé si `build/monde/monde.json` existe.

## Ancien chemin, mêmes octets
`exporter(zone, 0, <dossier temporaire>)` (rang 0 = chemin d'avant), SHA-256 comparés à `Pytheas\monde\<zone>\ecdis\ENC_ROOT\` :
- XX4LHAPP `7aa9d7363bfa9f7a…` = Pytheas ; XX5LEHAV `bb14287062f292de…` = Pytheas ; XX4P2APP `61d7b4f6dda3b376…` = Pytheas ; XX5P2000 `8caddd72caddd6b0…` = Pytheas (quatre égalités).

## Sortie réelle de `--monde --controle` (1 min 39 s, 133 lignes « ok »)
- Contrôles de l'exporteur (GDAL, lecteur, M_COVR, attributs, relations, fonds) : tous passés avec le rang, pour les 4 cellules, aux deux passes.
- `ok : deux passes, mêmes octets (4 cellules)`.
- Chaque cellule égale à celle de `build/enc/ENC_ROOT`, enregistrement par enregistrement (classe, attributs, géométrie, vecteurs), seuls FOID et LNAM de FFPT différant de rang × 10⁷ : XX5LEHAV (rang 2) 1258 objets, 4281 vecteurs ; XX4LHAPP (2) 362, 762 ; XX5P2000 (3) 1258, 2723 ; XX4P2APP (3) 696, 1514.
- `ok : LNAM uniques entre maîtres ; 491 LNAM de dérivés (FIDS 2) communs à deux bandes d'un même maître, laissés`.
- Raccords sur le dossier commun : `ok`, aucun recouvrement dans une bande (bande 5 : Havre et Port 2000 ; bande 4 : LHAPP et P2APP, jointives), chaque cellule de bande 5 couverte par les deux de bande 4 (0,0 m² hors d'elles).

## Cellules écrites (`build/monde/ecdis/ENC_ROOT/`, édition 3, UPDN 0)
| cellule | maître | rang | bande | date | octets |
| XX5LEHAV | le_havre | 2 | 5 | 14/11/2026 | 842 454 |
| XX4LHAPP | le_havre | 2 | 4 | 14/11/2026 | 334 029 |
| XX5P2000 | port_2000 | 3 | 5 | 15/11/2026 | 1 089 688 |
| XX4P2APP | port_2000 | 3 | 4 | 15/11/2026 | 584 007 |
Et `CATALOG.031` (1 019 octets). Octets identiques à ceux de `build/enc/ENC_ROOT` et de `Pytheas\monde\` pour ces quatre fichiers.

## Cellules manquantes
- `base` (rang 1, XX3SEINE, bande 3, édition 1) : `build/derives/base/derives_u3.gpkg` absent de cette copie ; il est dans `chantiers\base\build\derives\base\derives_u3.gpkg` (15/11/2026). À faire : le copier là (ou relancer `python -m outils.monde_s57.derives --zone base` dans `chantiers\3D`, long, non lancé), puis relancer `paquet --monde`.
- `seine_estuaire` (rang 4, XX5SESTU et XX4SEAPP) : `derives.gpkg` et `derives_u4.gpkg` absents partout (aucune copie n'en a) : `derives --zone seine_estuaire` à lancer (maître d'étape 4, non validé).

## Douteux ou non vérifié
- `monde.json` existait au moment du passage (écrit par un autre agent) : `sceller(build/monde)` a donc été appelé deux fois (passes de test comprises), pendant que cet agent écrivait encore ; à refaire par lui si le manifeste est périmé.
- Cellules de même bande de deux maîtres dans un même dossier : non vérifié pour OpenCPN ni pour le rendu du poste instructeur (ici elles sont jointives, sans recouvrement).
- Édition : les cellules sont aux mêmes éditions et dates qu'avant alors que leurs FIDN changent ; ce n'est pas une mise à jour (UPDN 0) : numéro d'édition à décider si une cellule déjà publiée change de FIDN.
- Base et estuaire de la Seine : FIDN décalés non éprouvés (cellules non produites). La base a 1 400 enregistrements environ (shortcut b12 de `ecrire`, 65 535).
- `mentions.md` et `paquet.json` format 2 : hors tâche.

## Références
### Documents utilisés
- `.claude/agents/monde_s57.md`, `CLAUDE.md`, `.claude/taches/monde_pyramide_cellules.md` et `journal/monde_pyramide_contrat.md` (points 4, 6, question 33).
- `docs/30_monde.md` (§ 7.3.7, 7.8.3, 7.11.3) ; `config/monde.toml` ; `outils/monde_3d/generer.py` (`sceller`).
### Documents utiles
- OHI S-57 éd. 3.1, partie 3, § 2.1 (FOID et LNAM) ; S-58 éd. 8.0.0.
