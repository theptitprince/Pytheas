<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_fonds_base_etude (agent monde_3d) -->
# Fonds de la base face au monde : étude des variantes (nuit du 17 au 18/11/2026)
Étude en lecture seule : `chantiers\3D` (`chantier/3D`, f8aaa6a : ef61a3e + un commit de banque seulement), `build/monde/` f7d9cb5e1754 et maîtres lus, rien écrit, aucun commit, aucun téléchargement, aucun outil de production lancé. Scripts et journaux : `C:\Users\Etienne\AppData\Local\Temp\claude\fc22ab40b5abb9b8\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\fonds_base\` (`commun.py`, `constat.py`, `raccord.py`, `etude.py` → `etude.log`/`etude.json`, `complements.py`, `finales.py`, `carte.py`), lancés par `Monde\.venv\Scripts\python.exe <script>` (le script se place dans `chantiers\3D` ; `pytheas` lu dans `chantiers\pyramide`). Carte : `D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\fonds_base_ecarts_carte_fond_niveaux.png`.

## 1. Constat refait
- Contrôles d'abord : grilles recalculées par `grilles.grille` = `build/monde` au bit près sur les 4 niveaux ; ma lecture moteur = `BathymetrieNiveaux.cotes` (physique, `_bilineaire_eau`) sur 20 000 points ; face au MNT de la base : 0.
- **À la maille (recette)** : 5 294 mailles (15 : 8 ; 13 : 161 ; 11 : 243 ; 9 : 4 882), jusqu'à 90,96 m ; points d'isobathe 2 298 (dérivés) et 2 888 (cellule), au 9 sauf 46/59 au 13 ; sondes 0. Mêmes chiffres que la recette. Émergées (monde > PM95 du lieu + 1 cm sous une eau de la carte) : 3 067 (9 : 2 779, 11 : 243, 13 : 42, 15 : 3) ; les 3 032 de la recette ne se retrouvent pas (définition non écrite dans son code).
- **Lecture du moteur** (bilinéaire, plus fin niveau aux 4 nœuds) : 5 622 mailles (15 : 7 ; 13 : 198 ; 11 : 409 ; 9 : 5 008), jusqu'à 53,9 m ; isobathes 714 / 923 ; 4 612 mailles de plus hors du monde (bord où 4 nœuds manquent). Les comptes changent donc, sans changer le diagnostic.
- Où : côte de Caux de 600 à 621 km x (falaises), côte du Calvados vers 597–605 / 451–462, et au large des lignes au 9 le long des isobathes (moyenne de 200 m sous le plancher d'une bande). Au 9 et au 11, hors de F5, la grille est la **moyenne simple** des mailles de 25 m de la base (la règle de majorité ne joue que sur F5) : c'est elle qui fait la côte.

## 2. Variantes (hors des contours des maîtres ; « maille / moteur » : mailles en écart, isobathes dérivés/cellule ; réalisme face au MNT de la base, lecture à la maille)
| Variante | Écarts maille / moteur | Coût au réalisme | Ce qu'elle change |
| --- | --- | --- | --- |
| A, aujourd'hui | 5 294 (iso 2 298/2 888) / 5 622 (714/923) | plus profond > 1 m : 1 964 ha (> 5 m : 67) ; moins profond > 1 m : 2 197 ha ; découvrant perdu 95 ha sur 10 356 ; 12 bancs sur 1 675 perdus à moitié ; terre→eau 126 ha (277 m), eau→terre 1 492 ha (336 m) ; terrain du 9 seul : eau→terre 3 575 ha | — |
| B, eau dès une sous-maille, moyenne de l'eau | 2 207 (2 135/2 677) / 2 044 (669/866) | > 1 m : 2 104 ha ; découvrant perdu 117 ha ; terre→eau 1 114 ha ; terrain du 9 : terre→eau 2 185 ha, 513 m | `_agreger`, base 11/9 ; ne suffit pas |
| C, eau dès une sous-maille, la plus profonde | 282 (42/54) / 1 192 (42/53) | > 1 m : **12 661 ha** (> 5 m : 651) ; découvrant perdu 437 ha (191 ha à 2 m et plus au ZH) ; 21 bancs ; terrain du 9 ronge 2 203 ha, 513 m | idem ; ne suffit pas en bilinéaire |
| D, carte tirée de la grille | 6 216 / 5 118 (toutes émergées) | carte plus profonde sur 5 439 ha (1 518 taches : hauts-fonds effacés de la carte), estran perdu 86 ha | ne tient que si le trait de côte de la carte vient aussi de la grille de 200 m ; `derives`, réédition de XX3SEINE ; approché en raster (fond_carte + lisser de `derives`, sans polygones) |
| E, moteur sur la base à 25 m où ni 15 ni 13 ne répond | 169 (46/59) / 205 (49/62), au 13 et au 15 seulement | ≈ 0 hors du 13/15 (> 1 m : 190 ha, découvrant perdu 2 ha, tous au 13/15) | grille de 25 m pour le moteur : 4,76 M mailles, **19,0 Mo** (24,9 Mo le rectangle de la base) contre 2,6 Mo pour le 11 et le 9 aujourd'hui ; terrain inchangé (grille moteur ≠ terrain au 11/9) ; contrat § 7.12.1, `grilles.py`, `BathymetrieNiveaux` (un niveau de pas 25) ; pas validés intacts pour le terrain |
| F, plancher de la carte (ZH − DRVAL1 des dérivés) à la maille, 11 et 9 | 169 / 1 546 (284/381) | > 1 m : 2 080 ha ; découvrant perdu 179 ha | `grilles.py` lit `derives_u3` de la base |
| Fb, plancher sur le support bilinéaire (± 1 pas), 11 et 9 | 169 / 205, au 13/15 seulement | > 1 m : **3 205 ha** (> 5 m : 416) ; découvrant perdu 435 ha, dont 206 ha à 2 m et plus au ZH (navigables) ; 21 bancs ; terrain du 9 ronge 419 ha, 294 m | idem F ; aucun fichier en plus ; 2,8 s au lieu de 2,2 s en mémoire |

## 3. Raccord aux niveaux 13 et 15 (`raccord.py`)
- **15 (8)** : MNT d'un maître hors de son contour (`le_havre` 3, plage vers 603/473 ; `port_2000` 4, vers 603/466–467 ; `seine_estuaire` 1), jusqu'à 5,5 m moins profond que la base.
- **13 (161)** : 96 où F5 est le MNT de `seine_estuaire` hors de son contour (rive sud vers 604/465, Seine 618–620/466) ; 65 où le 13 est la base **bilinéaire** à 10 m (falaises de Sainte-Adresse vers 601/475).
- **R1, MNT d'un maître seulement dans son contour** : 15 → 0, 13 → 91 ; perd 4 835 ha de MNT de maître à 5 m hors contour ; la marche passe de la limite de ses MNT (9,8 km de côtés en eau, médiane 0,70 m, max 4,43 m) au contour (16,1 km, médiane 0,76 m, max 12,49 m, 1 217 côtés > 1 m).
- **R2, plancher de la carte de la base au 15 et au 13 hors contours** : avec R1, 0 / 0 ; abaisse 87 mailles de 15 (≤ 3,65 m) et 970 de 13 (≤ 8,31 m). Seul (sans R1) : 15 restent au 13.
- **N, base au plus proche au 13/15** au lieu du bilinéaire : règle les 65, mais marches de 25 m dans le terrain (3,09 M mailles de 13 changées, p99 3,7 m, max 36,6 m) : écarté au profit de R2.
- R1 applique le défaut de la question 27 (priorité stricte au contour) ; il règle ce contrôle, **pas la question 27** : les marches restent, au contour.

## 4. Combinaisons et recommandation
- **E + R1 + R2** : 0 / 0 (mailles, isobathes, sondes, dérivés et cellule) ; face à la base : > 1 m plus profond 3 ha, découvrant perdu 4 ha, eau→terre 454 ha à 18 m au plus (bilinéaire du 13 à la côte) ; terrain 3D inchangé.
- **Fb + R1 + R2** : 0 / 0 ; > 1 m plus profond 3 017 ha (> 5 m : 397), découvrant perdu 437 ha, 21 bancs, terrain du 9 rongé de 377 ha (294 m).
- **Recommandation : E + R1 + R2** : plus aucun écart à aucune lecture, aucun haut-fond ni banc perdu hors du raccord ; coût : 19 Mo de grilles de 25 m pour le moteur, une grille moteur séparée du terrain au 11 et au 9 (contrat § 7.12.1), la marche au contour des maîtres (question 27 ouverte), aucune réédition de XX3SEINE ; recalcul en mémoire 2,8 s.

## 5. Choix d'ETDEL
1. E (19 Mo, monde fidèle à la base) ou Fb (aucun fichier, mer creusée sur 3 000 ha et 437 ha d'estran perdus) ?
2. R1 (MNT des maîtres limités à leur contour, marche de 16 km au contour, 12,5 m au plus) ou garder le MNT des maîtres hors contour et refaire le MNT de la base avec eux, cellule XX3SEINE rééditée (R3, non chiffré : il faut lancer `derives`) ?
3. Où vit la grille de 25 m : un fichier moteur par tuile de 11 et de 9 (défaut), ou le pas du 11 passé à 25 m avec des tuiles de 11 sur toute la côte de la base (§ 7.5.2 ; non chiffré, liste de tuiles à faire) ?
4. Terrain lointain du 9 (moyenne de 200 m : la côte avance de 3 575 ha dans la vue) : admis, vue seulement ?

## Douteux ou non vérifié
- Isobathes jugées sur la plus profonde des neuf mailles de 25 m autour, comme la recette, aussi en lecture moteur (indulgent) ; aucun point jugé entre les centres de 25 m.
- Réalisme lu à la maille ; terre = au-dessus de la PM95 du lieu + 1 cm (ESTIME : plans d'eau de la base posés à la PM95, arrondi float32) ; bancs = taches découvrantes de la base en 4-connexité.
- D approché en raster ; R3 et le pas de 25 m au 11 non chiffrés. E limité à l'emprise du monde d'aujourd'hui. Plancher tiré des dérivés (mêmes zones que la cellule).

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_fonds_base_etude.md`, `.claude/agents/monde_3d.md`, `CLAUDE.md` ; `docs/30_monde.md` § 7.5.1, 7.5.2, 7.10.1, 7.12.1, question 27.
- Journaux `monde_pyramide_recette.md`, `monde_pyramide_grilles.md`, `monde_pyramide_pas.md` ; `build/recette/manche/rapport.md`, `journal_ecarts.csv`.
- Monde (`chantiers\3D`) : `grilles.py`, `pyramide.py`, `recette.py`, `derives.py`, `maree/evaluation.py`, `config/monde.toml`, fiches et MNT des maîtres et de la base, `derives_u3.gpkg`, `XX3SEINE.000`, `build/monde/`.
- Pytheas (`chantiers\pyramide`, 047ffa3) : `pytheas/commun/bathymetrie.py` (`BathymetrieNiveaux`, `_bilineaire_eau`).
### Documents utiles
- OHI S-57 éd. 3.1, App. B.1 (UOC, DEPARE, DRVAL1) ; GDAL, pilote S-57 ; rasterio, `features.rasterize` et `shapes`.
