<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_raccord_etude (agent monde_s57) -->
# Raccord 13/15 : R3 (carte de la base refaite avec les MNT des maîtres) et toile T1/T1b (18/11/2026)
Étude en lecture seule : `chantiers\3D` (547fd58) et `build/monde/` 2dfed40bc54f lus ; rien écrit au dépôt ni sous `build/`, aucun commit, aucun téléchargement. Dérivés et cellules refaits dans le scratchpad, chemins des outils redirigés (maître de la base copié, fiche copiée en édition 2). Scripts : `journal\raccord_etude\` (lancés par `Monde\.venv\Scripts\python.exe <script>` depuis le scratchpad) ; sorties et journaux : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\2019d350-6900-4e98-bde0-12f06637eeaa\scratchpad\raccord\`.

## 1. Constat refait (`base_ligne.py`, `position.py`, `borne_estran.py`)
- Grilles recalculées = `build/monde` au bit près ; lecture à la maille = `recette.altitude_monde` ; lecture moteur = `BathymetrieNiveaux` (pyramide, b941c66, fonds_25 compris).
- **169 mailles** à la maille (15 : 8, 13 : 161 ; isobathes 46/59, sondes 0), **205** au moteur (15 : 7, 13 : 198 ; isobathes 49/62), comme la recette. Dont **45 (65 au moteur) émergées** : monde au-dessus de la PM95 sous un estran de la carte (DRVAL1 −8,2).
- Amas : 604/465 (49), Sainte-Adresse 601/475 (20 ; 26 au moteur), Seine 618–619/466 (28). 104 mailles sur 169 sont dans un MNT fin, à 812 m en médiane de sa limite (29 à moins de 400 m) : une bande au bord ne peut pas les régler.

## 2. R3 chiffré (`r3lib.py`, `produire.py`, `carte_diff.py`)
MNT de 25 m composé de F5 (comme `grilles.preparer`) et de la base, puis dérivés de bande 3 et XX3SEINE (rang 1, édition 2) ; monde inchangé. Règle sur chaque maille de 25 m : **moy** (moyenne des sous-mailles), **max** (la plus haute), **monde** (le plus haut des nœuds de 15 et de 13 du monde dans la maille). Chacune contour compris (lettre de la tâche) ou `hc` (hors des contours ; la base y reste, la carte de la base n'y est pas jugée).

| Variante | Maille / moteur (isob.) | Borne de l'estran | DRVAL1 moins profond hors contours | Isobathe 0 déplacée |
| --- | --- | --- | --- | --- |
| moy ; max | 27 / 38 au 13 (2/1) | −59,5 ; −145,3 m | 66 ; 108 ha | 394 ; 431 ha |
| monde | **0 / 0** | −129,4 m | 232 ha | 466 ha, 1 010 m au plus |
| hc moy ; hc max | 32 / 40 ; 28 / 38 | −12,0 ; −17,4 m | 53 ; 93 ha | 31 ; 54 ha |
| hc monde (jugé à la maille de 25 m) | **0 / 0** | −17,2 m | 219 ha (≤ 10 m), 1 ha plus profond | 95 ha, 662 m au plus |

- **Le piège, la borne de l'estran.** `derives` pose le DRVAL1 de tout l'estran à −H, la plus grande hauteur au-dessus du ZH sur l'eau de la zone. Une terre fine sous l'eau de la carte de la base le fait dériver : contour compris, le pylône du pont de Normandie (140 m, vers 616 612 / 465 518) ; en hc, 12,2 ha de terre des MNT fins hors contour, jusqu'à 12,2 m (H = 17,2 m, vers 611 412 / 464 588 ; `terre_fine.py`, `sainte_adresse.py`). Une hauteur de découvrement de 17,2 m dépasse le marnage (8,2 m) : c'est faux sur la carte.
- C'est cette borne qui fait passer les 45/65 mailles émergées. Avec la borne d'aujourd'hui, hc monde laisse **45 / 65 mailles, toutes émergées** : Sainte-Adresse (base bilinéaire au 13), et des terres fines au-delà du trait de côte OSM de la base (rive sud 610–612/464–465, plage 603/473).
- Hc monde par ailleurs : bancs découvrants isolés 7 → 5 (1 disparu, englobé), hauts-fonds isolés < 2 m 8 → 7, < 5 et < 10 m inchangés ; DEPARE 243 → 226 ; trait de côte (LNDARE, COALNE) inchangé, puisqu'il vient du maître de la base et non du MNT.
- Contrôles de `derives` et de `exporteur.controler` : 18 « ok » pour chaque variante. XX3SEINE : 1 301 enregistrements (limite 65 535), 925 ko, arêtes sous `POINTS_ARETE`. Durée : dérivés 10 à 13 min (5 en parallèle), export 33 à 38 s.
- **Point 1, la plus petite mesure pour les émergées : W**, la base lue au 15 et au 13 en bilinéaire « eau seule » (un nœud dont la maille de 25 m est en eau n'interpole qu'entre mailles en eau ; `sainte_adresse.py`). Monde changé : 1 021 mailles de 15 (≤ 3,43 m) et 2 854 de 13 (p99 7,68 m, ≤ 9,69 m), plus profondes au pied des falaises.
  - Avec la carte d'aujourd'hui : 108 / 125 (émergées 11 / 23).
  - Avec hc monde et la borne gardée : **11 / 23**, toutes des terres fines sous l'eau de la carte. Elles ne se règlent que par le trait de côte de la base accroché aux terres des MNT fins (`base_terre`, 12 ha, non chiffré), par la borne à −17,2 m ou par R2 local (sur la carte hc max : 414 mailles de 13 abaissées, ≤ 8,31 m → 1 / 0).

## 3. Toile T1 / T1b (`toile.py`)
- **Ce qui est fait.** La bande est hors des MNT fins : aucun contour, aucun DRGARE, F5 et le niveau 15 des maîtres intacts au bit. Sur chaque nœud de 15 et de 13 tiré de la base : base + w × marche, avec w = 1 − d / L et L = max(50 m, |marche| / pente). La marche (MNT fin − base) est prise au point du bord le plus proche, sur un bord en eau des deux côtés (24,8 km sur 56) ; elle vaut p50 0,16 m, p90 1,28 m, max 3,80 m.
- **Pentes et largeurs.** Pentes des fonds de la base à moins de 2 km du bord (`# ESTIME`, percentiles) : p50 0,40 %, p75 0,85 %, p90 1,57 %. L vaut p50 50 m pour les trois pentes ; p90 323 / 151 / 82 m ; max 956 / 447 / 242 m ; L = Lmin sur 65 / 75 / 81 % du bord. La bande reste sous le 15 et le 13 (0 ha sous fonds_25). Tuiles changées : 16–17 de 15 et 15–17 de 13 (grille et `terrain.glb`).
- **Marche au bord.** Aujourd'hui : au 15, p50 0,68 m, max 3,85 m (686 côtés > 1 m sur 1 965) ; au 13, p50 0,16 m, max 3,77 m. T1 et T1b : au 15, p50 0,02–0,03 m, max 2,07–2,29 m (15 à 20 côtés > 1 m) ; au 13, p50 0,04 m, max 2,32–2,47 m. Ce qui reste est aux coins et aux bords à terre d'un côté, non localisé en détail.
- **Écarts carte ≤ fond (maille / moteur).** T1 aggrave : 235/270 (p50), 182/217 (p75), 173/208 (p90), des mailles de 15 relevées au-dessus de la carte de la base. T1b : 167 (15 : 8, 13 : 159) / 202 (7/195) à toutes les pentes. Mailles bornées au plancher : 1 620 au 15 (≤ 1,06 m) et 430 au 13 (≤ 1,96 m) à p50 ; 349 et 97 à p75 ; 127 et 40 à p90.
- **Réalisme (p50 → p90).** Face au MNT fin : 0 ha. Face à la base : plus profond de plus de 1 m, 32 → 6 ha ; moins profond de plus de 1 m, 77 → 23 ha. Découvrants de la base perdus 0,6 → 0,4 ha, gagnés 8,2 → 2,8 ha ; taches découvrantes de la base touchées : 3 au 15 et 7 au 13, sur 2 008, à toutes les pentes.

## 4. Comparaison et recommandation
- **R1 + R2** (étude précédente ; 15 et 13 inchangés depuis) : 0 / 0, mais 4 835 ha de MNT fin perdus, une marche au contour sur 16,1 km (médiane 0,76 m, max 12,49 m) et 970 mailles de 13 abaissées de 8,31 m au plus.
- **R3 hc monde** : 0 / 0 sans toucher le monde, ni MNT fin perdu, ni marche nouvelle. Mais la borne de l'estran passe de −8,2 à −17,2 m sur toute la carte de la base, et 219 ha de DRVAL1 sont moins profonds (jusqu'à 10 m), dans le sens de la sécurité. Borne gardée : 45 / 65 émergées, 11 / 23 avec W.
- **T1b** ne règle pas les écarts (167 / 202). Elle efface la marche (p50 0,68 → 0,02 m) pour 30 à 110 ha de base retouchés.
- **Combinaison refaite en mémoire** (`combo.py`) : carte R3 hc monde, monde W puis T1b à la pente p75, bornée au plancher de cette carte.
  - Écarts : **0 / 0** avec la borne produite (−17,2 m) ; **10 / 22**, toutes émergées, avec la borne remise à −8,2 m.
  - Marche au bord : au 15, p50 0,02 m et max 0,87 m (0 côté > 1 m) ; au 13, max 2,07 m.
  - Nœuds bornés : 340 au 15 (≤ 0,66 m) et 89 au 13 (≤ 0,56 m). Face à la base : 10 ha plus profonds et 44 ha moins profonds de plus de 1 m. Taches découvrantes touchées : 3 + 6. Tuiles changées : 17 de 15 et 19 de 13.
- **Recommandation : R3 hc monde + W + T1b (p75)**.
  - Il reste 10 / 22 mailles où les terres fines dépassent le trait de côte OSM de la base, à régler en y accrochant ce trait (non chiffré) plutôt qu'en faussant la borne de l'estran.
  - Coût : réédition de XX3SEINE, une dépendance nouvelle (monde → carte de la base → plancher de la toile), 3 875 mailles du monde changées par W, 36 tuiles. À défaut, R1 + R2 est la seule voie à 0 démontrée, au prix du MNT fin hors contour.
- **Outils et production (R3).** `derives` : MNT de carte de la base composé, et règle de la borne de l'estran à décider. `exporteur.controler` relit `mnt_maitre.tif` : il lui faut le même MNT de carte. Fiche de la base : `[s57]` édition 2 et date, empreinte d'un MNT de carte s'il est écrit. Ordre : maîtres → `grilles` → dérivés de la base → export → paquet, une passe de 11 à 19 min. `grilles.py` porte W et T1b (`_base` « eau seule », toile après `_base`, plancher lu dans les dérivés de la base) ; contrat § 7.12.1 à amender ; recette inchangée ; `terrain.glb` des tuiles touchées refaits.

## 5. Choix d'ETDEL
1. Raccord : R3 hc monde (carte réécrite, monde intact) ou R1 + R2 (carte intacte, MNT fin hors contour perdu) ?
2. Borne de l'estran de la base : garder −H du marnage (−8,2 m) et accrocher le trait de côte de la base aux terres fines (défaut), ou laisser `derives` la porter à −17,2 m ?
3. W, la base en bilinéaire « eau seule » au 15 et au 13 (fond plus profond au pied des falaises, ≤ 9,7 m) : oui ou non ?
4. Toile : T1b et sa pente (p75 : L ≤ 447 m, 561 m avec W ; défaut), ou rien ?

## Douteux ou non vérifié
- La combinaison est refaite en mémoire et non par une production ; les mailles « borne remise à −8,2 » sont relevées en changeant l'estran de la carte à la main (`borne_estran.py`, `combo.py`), sans relancer `derives`.
- Le point le plus proche du bord fait la toile : un coin peut changer de point d'appui. La toile ne joue qu'aux bords en eau des deux côtés. Les bancs sont des taches de 25 m en 4-connexité ; « hors contours » est jugé au centre de la maille de 25 m. Durées prises en parallèle, pas sur la machine de référence.

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_raccord_etude.md` et ses ajouts ; `.claude/agents/monde_s57.md` ; `CLAUDE.md` ; `docs/30_monde.md` (§ 7.8.2, § 7.12.1, questions 27 et 34) ; journaux `monde_pyramide_fonds_base_etude.md` (avec `fonds_base_etude\`) et `monde_recette_fonds_25.md`.
- Monde (`chantiers\3D`, 547fd58) : `derives.py`, `exporteur.py`, `grilles.py`, `recette.py`, `base_fonds.py`, `config/zones/base.toml`, `config/monde.toml`, maîtres et MNT, `build/derives/`, `build/monde/`. Pytheas (`chantiers\pyramide`, b941c66) : `bathymetrie.py`.
### Documents utiles
- OHI S-57 éd. 3.1, App. B.1 et UOC éd. 4.4.0 (DEPARE, DRVAL1 de l'estran, § 5.4.3) ; GDAL, pilote S-57 ; rasterio, shapely.
