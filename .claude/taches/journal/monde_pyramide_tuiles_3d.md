<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_tuiles_3d (agent monde_3d) -->
# Tuiles 3D du monde et leur index (tâche 5 du contrat) — 17/11/2026

`chantiers\3D` (branche `chantier/3D`, cbeacc1) : `outils/monde_3d/monde.py` (nouveau, 540 lignes) et `construire_blender.py` modifiés, rien d'autre ; aucun commit, aucun téléchargement. Écrit : `terrain.glb`, `ouvrages.glb` des 9 tuiles éprouvées et `build/monde/tuiles/index.json` ; grilles `altitude.*` lues seulement (dates inchangées, 18 h 15).

## L'outil (`python -m outils.monde_3d.monde [--tuile z/x/y]… [--controle]`)
- `preparer` : `grilles.preparer`, plus par maître `generer.sol` (terrain sous les dalles), `pieces_cotees` (pièces sur son MNT, comme `generer --zone`), `pentes` (cales) ; maître de chaque maille de 5 m (même règle que F5, vérifiée égale) ; ZH égal entre maîtres (arrêt sinon).
- `dedoublonner` : même classe, deux maîtres, même clé SHOM (`FR…`) ou BD TOPO (cleabs) dans `SORIND`, ou Hausdorff < 5 cm ; gardé : celui du maître dont le contour le contient, sinon le plus ancien ; liste imprimée.
- `morceaux` : `generer.morceaux` avec le contour de la tuile (`pyramide.contour`) au lieu du carré ; point → tuile de ses indices (`pyramide.tuile`).
- `entites`, `geojson` : pièces d'une tuile de 15 (STRtree), cale en plan incliné, repère du coin sud-ouest.
- `noeuds` : nœuds aux centres des mailles, lus dans la grille de la tuile et de ses 8 voisines ; masque des mailles entre nœuds (à la tuile de la maille sud-ouest, quatre cotes présentes) ; au 15, nœuds sous une dalle remplacés par `generer.sol`.
- `construire` : entrées de Blender en dossier temporaire, un lancement de `construire_blender.py`, tuile d'eau (nœuds sous le ZH, sans ouvrage) sans `.glb`.
- `coins`, `source`, `indexer` : index format 2, tuiles triées z, y, x ; `source` = maîtres (bits des mailles, fonds dragués, ouvrages) puis `base` ; pas de clé `placements`.
- `controler_index`, `controler_terrain`, `commun`, `controler_ouvrages`, `apparies`, `lire_glb`, `empreintes` : contrôles.

Repris de `generer.py` (importé, inchangé) : `lire_maitre`, `pieces_cotees`/`ouvrages`/`fond`, `sol`, `plateformes`, `pentes`, `cote_dessus`, `RAYONS`, `texte`, `tableau`, `lire_glb`, `BLENDER` ; de `grilles.py` : `preparer`, `rectangle`, `_lire`, `_blocs`. Écrit : découpe au contour, doublons, nœuds et masque, index, contrôles.

## Choix (pris sans pouvoir demander)
- **Terrain sous les dalles au 15** : la grille porte la dalle à sa cote ; tel quel, le terrain doublerait le dessus des ouvrages et sortirait en talus devant les parements (bas calculé sur le terrain de `generer.sol`). Les nœuds sous une plate-forme de maître prennent donc la valeur de `generer.sol` (1 932 sommets sur les 4 tuiles de 15). Écart à la lettre « chaque sommet à la cote de la grille » : contrôlé contre la grille ainsi abaissée.
- Nœuds aux centres de mailles, maille entre nœuds à la tuile de sa maille sud-ouest : partition exacte du réseau ; tous les nœuds du bord gardés (une arête de 1 pas entre deux nœuds gardés est de Delaunay), faces filtrées par leur centre de gravité.
- Maquette grise : matériau = catégorie, ni image du sol ni couleurs de flancs (tâche 8). Pas de vues de contrôle. Une seule exécution de Blender.

## `construire_blender.py` (51 lignes ajoutées, 25 ôtées)
- `terrain(marge, pas, zh, masque=None, origine=(0, 0))` (108-176) : branche `masque` (nœuds du bord, mesure sur les nœuds intérieurs, filtre des faces, translation finale) ; l'ancien chemin garde `retenir_bord` ; matrice d'erreur rectangulaire ; pentes `nan_to_num`.
- `main` (317-346) : `nom`, `sortie`, `pas_m`, `forme`, `origine` lus par tuile, valeurs d'avant à défaut ; `masque.bin` ; vues seulement si `apercus` ; import `Matrix`, docstring.
- **Preuve** : `build/monde_3d/le_havre` (10 tuiles, sol dessiné, cales, tabliers) construit par le script de cbeacc1 puis par le nouveau, sorties dans le scratchpad : **20 `.glb` identiques au SHA-256**. Les 31 vues PNG diffèrent, mais aussi entre deux lancements du script de cbeacc1 (EEVEE n'est pas reproductible à l'octet ; ancien défaut, hors de mes lignes). `build/godot/` non touché.

## Contrôles, sortie réelle (9 tuiles : les 8 demandées + 13/4098/2796 pour un bord de 13 ; 1 min 53 s)
```
zone embouchure_seine : sources preparees en 22.6 s ; ... 634 pieces a construire, doublons aucun
controle : deux passes, memes SHA-256 sur 13 fichiers
controle : index, 162 tuiles une fois, triees par z, y, x ; dossier present, fichiers = ceux du dossier (terrain.glb d'abord), source non vide, coins recalcules par pyramide.contour egaux au mm
controle : terrain de 9 tuiles, sommets des noeuds a la cote de la grille, ceux de la coupe au ZH : ecart max 0.003 mm ; 1932 sommets sous une dalle (generer.sol) ; aucune face hors des mailles du masque
controle : bord commun 13/4097/2796 - 13/4098/2796 : 327 sommets identiques des deux cotes (tolerance 1.49 mm)
controle : bord commun 15/16393/11186 - 15/16394/11186 : 166 sommets identiques des deux cotes (tolerance 1.12 mm)
controle : 44 id_monde dans les tuiles de 15, ceux de leurs morceaux et eux seuls dans chaque tuile, aucun des 0 doublons construit ; 65 pieces coupees : longueurs et aires des morceaux sommees egales a la piece dans les tuiles a 9.49e-09 pres (m ou m2), points une fois
controle : 44 ouvrages de Le Havre et Port 2000 a la place de l'ancien decoupage au mm (2818 sommets apparies dans les deux sens, coupes de tuile exclues)
```
Tolérance en plan : 1 mm plus le pas des flottants du `.glb` (float32 : 0,06 mm au 15, 3,9 mm à 51 km du coin au 9). « Longueurs et aires » : sur les morceaux coupés (float64), les `.glb` en float32 ne tiennent pas 1 cm² sur une dalle de 1 km.

## Poids par tuile (terrain, tolérance 0,1 m)
| Tuile | Triangles | Octets | Blender |
| --- | --- | --- | --- |
| 15/16393/11186 (+ ouvrages 992 tr., 42 ko) | 12 776 | 256 416 | 1,2 s |
| 15/16394/11186 (+ ouvrages 614 tr., 28 ko) · 16397/11189 (+ 138 tr.) · 16405/11194 | 7 716 · 4 570 · 9 752 | 161 520 · 100 136 · 184 432 | ≈ 1 s |
| 13/4097/2796 · 4098/2796 · 4100/2797 | 13 512 · 68 262 · 28 456 | 0,26 · 1,33 · 0,54 Mo | 12 · 6 · 2 s |
| 11/1024/699 · 9/256/174 | 53 590 · 67 810 | 1,05 · 1,27 Mo | 4 · 16 s |

## Monde entier (non lancé)
Depuis `D:\CLAUDE_CODE\_SIMU\chantiers\3D` : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -m outils.monde_3d.monde` (162 tuiles à grille : 106 / 44 / 9 / 3). Estimé : préparation 25 s + Blender ≈ 106 × 1,2 + 44 × 7 + 9 × 4 + 3 × 16 ≈ 510 s, soit **10 min environ** ; avec `--controle` (deux passes et contrôles) **25 min environ**.

## Douteux ou non vérifié
- **Entre niveaux** (mesuré sur toutes les grilles, non réglé) : le terrain fin s'arrête aux derniers centres de mailles, une **bande non couverte** de 2,55 m en médiane (5,1 m au plus) au 15/13 (13/11 : 5,35 m en médiane, jusqu’à 900 m là où le 13 a des mailles sans source, à l’est de 634 000) entre lui et le contour, que le masque de Phileas tracé sur les `coins` découvre : un jour, à combler par une jupe ou un masque sur le terrain réel. **Marche** au bord 15/13 : médiane 0, 95 % sous 0,13 m (0,22 m émergé), 23,6 m au plus (non localisé ; dalle abaissée ou bassin de S1 probables) ; 13/11 : 95 % sous 1,0 m, 9,7 m au plus.
- 44 objets de `seine_estuaire` sortent en tout ou partie des tuiles de 15 (Tancarville, canal, quais au 13) : coupés ou non construits, listés par l'outil.
- Doublons : aucun trouvé entre les trois maîtres (contours sans recouvrement ; 6 couples jointifs à la limite Le Havre / Port 2000, Hausdorff 49 à 1 112 m). Règle de clé non éprouvée sur un vrai doublon.
- Jours sous les parements avec le terrain aux centres de mailles (au lieu des nœuds moyennés de `generer`) : non contrôlés (`generer.jours` non repris).
- Un lancement de Blender pour tout ; bits des maîtres sur un octet (8 maîtres par zone, assert).

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_tuiles_3d.md`, `.claude/agents/monde_3d.md`, `CLAUDE.md`, `.claude/taches/journal/monde_pyramide_contrat.md` (points 1, 2, 6, 7).
- `docs/30_monde.md` § 7.3.3, 7.5, 7.8.1 (étape 8), 7.8.4, 7.10.1, 7.12.1.
- Monde (cbeacc1) : `pyramide.py`, `grilles.py`, `generer.py`, `construire_blender.py`, `config/monde.toml`, fiches et maîtres `le_havre`, `port_2000`, `seine_estuaire` ; Pytheas `monde/le_havre` et `monde/port_2000` (tuiles de 1 km, lecture).
### Documents utiles
- Blender 5.1 Python API : `mathutils.geometry.delaunay_2d_cdt`, `bmesh.ops.bisect_plane`, `Mesh.transform`.
- Khronos, glTF 2.0 (accesseurs, float32) ; Cesium, « quantized-mesh » (jupes de raccord entre niveaux).

## Monde entier et ouvrages au niveau 13 (17/11/2026)
**Cause de l'échec : le contrôle, pas la construction.** `controler_ouvrages` ôtait de l'ancien découpage les sommets posés sur une ligne du kilomètre (coupes des carrés de 1 km), puis cherchait chaque sommet neuf dans cet ancien filtré. Or deux sommets du maître tombent exactement sur x = 610 000 : `PDM-LNDARE-0047` (tuiles 15/16399/11190 et 16400/11190, 8 sommets neufs sur 59 sans partenaire, en (610 000,000 ; 468 007,720) et (610 000,000 ; 467 992,650), cotes 5,80 et 1,126 m) et `PDM-SLCONS-0038` (mêmes tuiles, 2 sur 16). Dans le sens « neuf sans ancien » seulement ; contre l'ancien non filtré, les 10 sommets s'apparient à moins de 1 mm (relu sur les `.glb` du monde entier de l'orchestrateur). Écart en plan et en cote : 0 au mm près.
- **Corrigé à la racine, sans toucher la tolérance (1 mm)** : un sommet neuf se cherche dans tout l'ancien. Dans l'autre sens, un ancien sommet sur une ligne du kilomètre n'est écarté que s'il n'est pas un sommet du maître. Le contrôle est donc plus strict qu'avant. Il liste tous les objets en écart (« ecart a l'ancien decoupage : … ») puis s'arrête. **Aucun objet admis en écart.**
- Relu sur les 106 tuiles de 15 du monde entier construites par l'orchestrateur, sans rien reconstruire : `357 ouvrages de Le Havre et Port 2000 a la place de l'ancien decoupage au mm (36912 sommets apparies dans les deux sens)`, et 407 `id_monde` une fois, 592 pièces sommées à 2,3e-8 près.

**Ouvrages dans la tuile la plus fine écrite** (`emprise`, `entites`, `morceaux`) :
- au 15, le contour de la tuile ;
- au 13, son contour moins ses tuiles de 15 écrites (sommets communs exacts : `pyramide`) ; un point va au 13 si sa tuile de 15 n'est pas écrite ;
- aux niveaux 11 et 9, rien.

Les 44 objets de `seine_estuaire` sont maintenant construits, en partie au 13 : 5 tuiles de 13 portent des ouvrages (4098 à 4102 / 2798). Hors de toute tuile de 15 ou de 13 écrite : **aucun** (« 0 [] »). La liste reste imprimée à chaque lancement.

**Terrain sous les dalles au 13**, même raison qu'au 15 : la grille agrégée porte la dalle (majorité terre, moyenne), donc le terrain doublerait le dessus et sortirait devant les parements. Une maille de 10 m dont une maille de 5 m est abaissée par `generer.sol` prend le plus bas de ses quatre valeurs `generer.sol`. La règle est appliquée partout au 13, y compris sous les tuiles de 15, que le poste masque. C'est une fonction de la position seule, donc les bords communs restent identiques. Effet visible : `13/4098/2796` passe de 68 262 à 69 098 triangles.

**Éprouvé, `--controle` sur 14 tuiles** (2 min 37 s) : les 2 de `PDM-LNDARE-0047`, 13/4098/2798 (voisine de 15/16392/11191), 13/4101/2798 (trouée par les tuiles de 15 de Honfleur), 13/4102/2798, et les 9 d'avant.
```
  hors des tuiles de 15 et de 13 ecrites, non construits en tout ou partie : 0 []
controle : deux passes, memes SHA-256 sur 23 fichiers
controle : index, 162 tuiles une fois, triees par z, y, x ; ... coins recalcules par pyramide.contour egaux au mm
controle : terrain de 14 tuiles, ... ecart max 0.003 mm ; 6199 sommets sous une dalle (generer.sol) ; aucune face hors des mailles du masque
controle : bord commun 13/4101/2798 - 13/4102/2798 : 328 sommets identiques des deux cotes (tolerance 1.49 mm)   (et 3 autres)
controle : 82 id_monde dans les tuiles de 15 et de 13, ... aucun des 0 doublons construit ; 113 pieces coupees : ... a 9.49e-09 pres (m ou m2), points une fois
controle : 52 ouvrages de Le Havre et Port 2000 a la place de l'ancien decoupage au mm (3238 sommets apparies dans les deux sens, coupes de tuile exclues)
```
Ouvrages au 13 : 44 à 684 triangles, 4 à 25 ko par tuile. Le monde entier se relance par la même commande, durée inchangée à la minute près (environ 14 min avec `--controle`, d'après le lancement de l'orchestrateur).

**Douteux** :
- Le bas des parements de l'estuaire est calculé sur le MNT de 5 m du maître (`pieces_cotees`), alors que le terrain du 13 est à 10 m : jours sous les parements et talus devant eux possibles, non contrôlés, comme au 15.
- Un ouvrage coupé au bord 15/13 garde ses deux morceaux à des niveaux différents : la jointure est exacte en plan, mais le terrain diffère de part et d'autre (marche mesurée plus haut).
