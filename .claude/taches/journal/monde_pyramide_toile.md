<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_toile (agent monde_3d) -->
# Toile au contour des maîtres (T1b), monde seul retouché (18/11/2026)
`chantiers\3D` (ca234c9), seul `outils/monde_3d/grilles.py` changé (+103 −6), `build/monde/tuiles/` réécrit ; `monde.py` inchangé (il lit les grilles, ne recopie que F5) ; aucun commit, aucun téléchargement ; `monde`, `donnees_moteur`, `paquet`, recette non lancés. Scratchpad `toile\` : `avant\` (grilles d'avant), `pente.py`, `mesurer.py`, `mesurer2.py`, `residu.py`, `controle.log`, `mesures.log`, `mesures2.log`.
## Lignes changées
- `LMIN_TOILE` 50 m ; `PENTE_TOILE` 1,007 % (`# ESTIME` : p75 de |∇| du MNT de la base, 90 475 mailles de 25 m en eau hors contours à moins de 2 km de leur bord ; 0,85 % dans l'étude, prise au bord des MNT et non des contours).
- `_preparer_toile` (dans `preparer`) : bord = mailles de F5 dont un voisin de côté est hors des contours ; marche = F5 − `_base` à la même maille ; gardées si les deux ≤ PM95 ; L = max(50, |marche| / pente) ; exclus : contours et `DRGARE_A` ; plancher = ZH du lieu − DRVAL1 des `DEPARE_A` de `build/derives/base/derives_u3.gpkg`, gravées comme la recette (plus profonde en dernier, rien dans les contours), +inf hors carte.
- `_toile` (vectorielle ; égalité de distance → maille de bord de plus petit rang) et `_toile_point` (force brute) ; `grille` l'applique au 15 et au 13 sur les nœuds tirés de la base ; `_attendue` (13) et le contrôle 2 (15) la suivent ; contrôle ajouté : aucun nœud de fond dragué hors contour changé.
- **Choix** : nœuds en eau seulement (base ≤ PM95). Comme dans l'étude (nœuds à terre compris), des nœuds de terre passaient sous la PM95 : 57 ha au 15 et 178 ha au 13 (côte de la base enfoncée).
## Sortie réelle de `python -m outils.monde_3d.grilles --controle` (37 s)
- 15 : 90 écrites ; 13 : 44 ; 11 : 9 ; 9 : 3 (inchangé). Deux passes, mêmes SHA-256 sur 146 tuiles ; fonds_25 des 3 tuiles de 9 aux mêmes SHA-256 qu'avant ; 146 en-têtes relus.
- 15 : contours = MNT maître au bit (le_havre 496 165, port_2000 1 035 160, seine_estuaire 237 083) ; 507 799 mailles hors contours = base et sa toile (61 941 changées, aucune dans un fond dragué).
- Propriété des mailles ok aux 4 niveaux ; tirages de 2 000 au 13, 11, 9 égaux au bit ; 78 478 mailles de 13 dragués à leur cote ; fonds_25 = MNT de la base au bit (5 463 572).
- En plus (scratch) : `_toile_point` sur 3 000 nœuds de toile tirés par niveau, égaux au bit.
## Mesures
- **Marche au contour** (côtés en eau des deux côtés, ≤ PM95 en float64 comme l'outil) : 15 : médiane 0,79 → 0,04 m, max 12,23 → 2,29, > 1 m 1 225 → 4 ; 13 : médiane 0,68 → 0,09, max 12,95 → 12,12, > 1 m 1 214 → 204. En comptant en eau les mailles à 3,15 m tout juste (float32) : 15 : p95 2,91 → 0,16, max 12,46 → 12,64, > 1 m 1 229 → 8 ; 13 : p95 3,22 → 1,25, > 1 m 1 220 → 209.
- **Dans la bande** (côtés en eau, les deux hors contours) : > 1 m, 115 → 283 au 15 et 2 458 → 2 876 au 13 : changement de maille de bord la plus proche. Les maxima, 9,03 et 14,56 m, existaient avant (618 212 / 465 672 ; 620 795 / 466 115). Sondes et isobathes des dérivés : 0 → 0 plus profondes que le fond.
- **Largeurs** : 6 656 mailles de bord en eau (33 km) ; |marche| p50 0,88, p90 2,67, max 12,23 m. L : p50 88, p75 152, p90 265, p99 706, max 1 214 m ; L = 50 m sur 31 %. Toile coupée par le bord du 13 : 0 ha.
- **Plancher** : 2 485 nœuds de 15 (≤ 0,71 m) et 1 736 de 13 (≤ 2,81 m) bornés. **Face à la base** : 15 : 155 ha changés, plus profonds de plus de 1 m 23 ha, moins profonds 29 ha. 13 : 489 ha, 103 et 118 ha. |Δ| max 12,2 m : les plus grandes marches (−12,2 m, L 1 214 m, vers 605 570 / 471 530) sont des mailles de base à la PM95 (3,15 m) face au fond fin à −9 m. La toile creuse ces plans d'eau de la base. Au bord : 281 marches > 3 m positives, 170 négatives.
- **Tuiles touchées** : 24 de 15, 16 de 13, aucune de 11 ni de 9 (liste dans `mesures.log`).
- **Les 15 mailles de 13** (carte > fond, 1,35 m au plus) : inchangées, la toile ne les règle pas. Elles sont émergées sous l'estran borné de la carte (DRVAL1 −8,20), à terre dans la base, et à 133–1 495 m du contour, au-delà de L (79–331 m). 3 vers 609 940–610 010 / 463 840 ; 11 rive sud vers 611 490–612 440 / 464 640–465 140 (max 611 512 / 464 637) ; 1 vers 612 387 / 468 012.
## Douteux ou à suivre
- **Recette** : `fonds_du_monde` recopie la règle et verra les 110 883 nœuds de toile hors règle. Lignes à faire suivre : docstring 1602–1612, `de_la_base` 1659–1680, `v[manque] = de_la_base(...)` 1704 ; il lui faut la toile (bord, marche, plancher des dérivés et ZH).
- `monde` est à relancer pour le `terrain.glb` des 40 tuiles touchées. Le § 7.12.1 est à amender (toile, dépendance aux dérivés de la base) : à demander à l'agent principal.
- Restes au contour : côté fin à la PM95 et aux coins, au 15 (`residu.py`) ; au 13, mailles à cheval sur le contour, centre dedans, restées à la base. 60 nœuds de 15 et 93 de 13 passent au-dessus de la PM95 (marche positive), sans borne.
- Le tirage de 2 000 au 13 touche peu de nœuds de toile ; la vérification par 3 000 tirés est hors de l'outil. Moteur non relancé.
## Références
### Documents utilisés
`.claude/taches/monde_pyramide_toile.md` ; `.claude/agents/monde_3d.md` ; `CLAUDE.md` ; `docs/30_monde.md` § 7.5.2, § 7.12.1, questions 27 et 34 ; journaux `monde_pyramide_raccord_etude.md` (§ 3, `raccord_etude\toile.py`, `commun.py`) et `monde_pyramide_base_hors_contours.md` ; Monde : `grilles.py`, `recette.py` (`carte_fond`, `fonds_du_monde`), `maree/evaluation.py`, `build/derives/base/derives_u3.gpkg`, `build/recette/manche/rapport.md`.
### Documents utiles
OHI S-57 éd. 3.1 (DEPARE, DRVAL1) ; shapely (`STRtree.query_nearest`), rasterio (`features.rasterize`), numpy.

# Seconde passe : eau ou terre de la base, toile au bord de la mer, PM95 en float32 (18/11/2026)
`chantiers\3D` (ca234c9), seul `outils/monde_3d/grilles.py` changé (+78 −21 sur la première passe), `build/monde/tuiles/` réécrit ; aucun commit, aucun téléchargement ; `monde`, `donnees_moteur`, `paquet` non lancés. Scratchpad `toile2\` : `avant\` (tuiles de la première passe), `grilles_avant.py`, `mesurer.py`, `mesurer3.py`, `mesurer4.py`, `controle.log`, `mesures*.log`, `sans_derives.log`.
## Choix
- **Eau ou terre de la base : le polygone**, comme sa carte. La PM95 locale ne donne pas le même partage : dans la fenêtre, 167 200 mailles de terre et 1 840 d'eau valent exactement la PM95 du lieu (f32), et seul `LNDARE_A` les sépare. Un `assert` dans `preparer` vérifie que, dans la fenêtre, aucune terre n'est sous la PM95 du lieu et aucune eau au-dessus (0 et 0).
- **Liseré hors de la fenêtre** (sans carte, terre OSM non relue) : 11 793 mailles sous les tuiles de 15 et 13 (x de 632,8 à 634 km). Aucune n'est sous la PM95 du lieu, 9 008 sont au-dessus, 2 785 à égalité. Choix : elles ne sont en eau que sous la PM95 du lieu, donc toutes restent en terre, comme avant.
- **Mer, côté base** = `zb < f32(PM95 du lieu)` : les plans d'eau posés à cette PM95 (bassins sans maître) n'en sont pas. Le test se fait sur la maille de 25 m, au bord comme au nœud (`_toile`, `_toile_point`), et non plus sur la valeur interpolée ≤ 3,15.
- **Mer, côté maître** : F5 < f32(PM95), au sens strict, pour que la règle soit la même des deux côtés. Avec ≤, 13 mailles de maître à f32(3,15) devenaient des bords (marche jusqu'à +12,44 m, L jusqu'à 1 235 m) et relevaient la mer jusqu'au plancher (10 m borné).
- **Float32** : `S["pm95_32"]` sert dans `_agreger` et `_attendue` (en eau si ≤). `S["pm95"]` reste en flottant, parce que `monde.py` le lit à la ligne 303. « Eau seule » (`_base`, `_base_point`) suit l'eau de la base. **Dérivés absents** : `sys.exit` avec le chemin et la commande ; essayé avec un `BUILD` déplacé dans un script de scratch.
## Sortie réelle de `--controle` (fichier final ; tout passe)
- Tuiles écrites : 90 de 15, 44 de 13, 9 de 11, 3 de 9. Deux passes donnent les mêmes SHA-256 sur 146 tuiles ; `fonds_25` des 3 tuiles de 9 garde ses SHA-256. Contours au bit : le_havre 496 165, port_2000 1 035 160, seine_estuaire 237 083. Hors contours, 507 799 mailles, dont 54 322 changées par la toile, aucune en fond dragué.
- Contrôle 2b, nouveau (`LNDARE_A` et PM95 du lieu relues dans `controler`) : 6 616 bords, 54 322 nœuds de 15 et 43 997 de 13 changés, tous en mer de la base, hors contours et hors fonds dragués.
- Propriété des mailles juste aux 4 niveaux ; tirages de 2 000 égaux au bit ; 78 478 mailles de 13 en fond dragué, à leur cote ; `fonds_25` égal au MNT de la base au bit. En plus, en scratch : `_toile_point` sur 3 000 nœuds tirés au 15 et au 13, égaux au bit.
## Mesures (avant = première passe)
- **Carte de la base plus profonde que le fond : 15 → 0 maille.**
- **Marche au contour** (côtés en eau des deux côtés, ≤ f32(PM95)) : 15 : médiane 0,04 → 0,04 m, p95 0,16 → 0,19, max 12,64 → 12,64, > 1 m 8 → 47 ; 13 : médiane 0,09 → 0,09, p95 1,25 → 1,26, max 12,12 → 12,63, > 1 m 209 → 209.
- **Selon la maille de la base** :
  - En mer : > 1 m 8 → 8 au 15, 188 → 189 au 13.
  - En terre `LNDARE_A` : 0 → 39 au 15 (médiane 10,04 m), 21 → 20 au 13. La toile ne creuse plus cette terre (3,148 à 3,150 m) ; la mesure la compte en eau.
  - Eau à la PM95 du lieu : aucun côté. Le max de 12,6 m (618 198 / 465 688) : une maille de maître à f32(3,15) face à la base à −9,49 m, sans toile, par choix.
- **Bords** : 6 616 (6 656). |marche| p50 0,88, p90 2,63, max 7,49 m. L p50 87, p90 261, max 744 m.
- **Face à la base** :
  - 15 : 135,8 ha changés ; plus profonds de plus de 1 m 23 → 5,0 ha ; moins profonds 29 → 29,3 ha ; |Δ| max 12,2 → 4,2 m ; 2 485 nœuds bornés (≤ 0,71 m) ; aucun au-dessus de la PM95.
  - 13 : 440 ha changés ; plus profonds 103 → 60,2 ha ; moins profonds 118 → 116,8 ha ; |Δ| max 12,2 → 7,5 m ; 1 736 bornés (≤ 2,81 m) ; 28 au-dessus de la PM95.
- **Changé depuis la première passe** : 7 tuiles de 15, 14 de 13, 2 de 11, 1 de 9. Mailles changées dans les contours : 1 742 au 13, soit 1 729 venues de F5 (float32, comme prévu par le contrôle) et 13 mailles à cheval (base, règle du polygone) ; 437 au 11 ; 88 au 9. **À relancer dans `monde`, depuis avant la toile** : 25 tuiles de 15, 19 de 13, 11/1024/699, 11/1025/699 et 9/256/174 (liste dans `mesures3.log`).
## Douteux
- Les 10 962 mailles de maîtres à f32(3,15) sont en eau pour l'agrégat mais ne bordent pas la mer : leur nature est au maître de la dire. Les bords `LNDARE_A` gardent 10 à 12 m de marche, là où la côte de la base contredit le maître.
- Les 164 côtés de `seine_estuaire` restent en l'état. Restent à faire : la recette (`fonds_du_monde`), `monde`, et le § 7.12.1 (agent principal).
## Références
Documents utilisés : `.claude/taches/monde_pyramide_toile_2.md` ; journal `monde_pyramide_controle_pm95.md` ; Monde : `grilles.py`, `derives.py` (`deriver`, `couverture`), `base_fonds.py` (`terre_de`, PM95), `config/zones/base.toml`. Documents utiles : OHI S-57 éd. 3.1 (LNDARE, DEPARE) ; shapely, numpy.
## Pour le contrat
1. **Maille de 25 m de la base pour un point (x, y)** : ligne `clip(floor((y − by0) / 25))`, colonne `clip(floor((x − bx0) / 25))`.
   - Eau : centre dans `[emprise].contour` de `base.toml` et hors de l'union `LNDARE_A` de `maitres/base/maitre.gpkg` (`contains_xy`), ou `zb < f32(surface("PM95", centre))`.
   - Mer : `zb < f32(surface("PM95", centre))`.
2. **Base au 15 et au 13** : bilinéaire en float64 sur les centres de 25 m. Si la maille du nœud est en eau, l'interpolation se fait entre les coins en eau seulement, poids renormalisés (somme > 0). Résultat arrondi en f32.
3. **Bord** : maille de F5 dont un des 4 voisins de côté est hors de F5. On la garde si F5 < f32(PM95 des fiches), si la base (point 2) à son centre n'est pas NaN et si la maille de 25 m de ce centre est en mer. Rang : ordre de `np.nonzero` sur F5 (lignes du Sud au Nord, puis colonnes d'Ouest en Est).
4. **Marche** = f64(F5) − f64(base au centre du bord). **L** = max(50, |marche| / 0,01007) m.
5. **Nœud** : nœud de 15 sans F5, ou de 13 sans agrégat. Sa valeur de base n'est pas NaN, son centre est hors de l'union des contours et des `DRGARE_A` des maîtres, et sa maille de 25 m est en mer.
6. **Bord retenu** : le plus proche (distance euclidienne entre centres) ; à égalité de distance, le plus petit rang. w = 1 − d / L de ce seul bord ; si w ≤ 0, rien.
7. **Valeur** = f32(min(f64(v) + w × marche, plancher)).
8. **Plancher**, à la maille de 25 m du nœud : ZH du lieu (`surface("ZH")`, f64) − DRVAL1, ou +inf hors carte.
   - DRVAL1 : `DEPARE_A` non nulles de `build/derives/base/derives_u3.gpkg`, gravées aux centres par DRVAL1 croissant.
   - NaN dans l'union des contours, gravée aux centres. Si le fichier manque, l'outil s'arrête.
