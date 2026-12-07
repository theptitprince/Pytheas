<!-- ETDEL © 2026 — journal monde_q59_contour_estran (étude, lecture seule) -->
# Q59 : contour de l'estran d'après la carte (étude avant code)
Copie `chantiers\fusion_seine` (0ce33c9), `build\` = monde 4bf48600e5cc. Brouillons dans le dossier temporaire de la session (`q59.py`, `q59b.py`, `q59c.py`), mesurés aux nœuds des grilles livrées. Rien n'a été écrit dans `build\`.

**1. Seuils fixes.** PM95 de la zone, celle du maître le plus ancien (3,15 m) : `grilles.py:90`. Elle sert dans `monde.py:376-378` (`image_sol` : terre si la cote ≥ 3,15, estran entre `niveau_ortho` 0,5 et 3,15, estran bas dessous). ZH du monde (−4,79 m) : `monde.py:121`. Tuile d'eau : `monde.py:410-411`. Coupe des matériaux : la valeur part par `monde.py:399` (`description["zh"]`), plan de coupe dans `construire_blender.py:160-163`.

**2. Source du contour : les DEPARE_A à DRVAL1 < 0 des dérivés de chaque maître**, plus sa terre :
- maîtres fins : `build\derives\<m>\derives.gpkg` ; leur terre est LNDARE_A ∪ SLCONS_A ;
- bases : `derives_u3.gpkg` ; leur terre est LNDARE_A.

Ces dérivés existent pour tous les maîtres fins et pour toutes les bases, sauf les quatre sans [s57] : base_auge, base_risle, base_saint_lo et base_douve, toutes à terre (pour elles : pas d'estran, la terre seule). `derives.py:308-356` trace l'estran entre le trait de côte et l'isobathe 0, au ZH du lieu.
- **Côté anglais** : base_hastings et base_beachy_head n'ont pas de carte du SHOM. Leurs dérivés viennent de leur MNT (EMODnet ou MNT de façade, trait de côte OSM) et du ZH du lieu. C'est la cellule de la base qui fait foi là-bas, pas une carte : 17,0 et 0,6 km² d'estran. base_large_sussex n'a aucun estran.
- **Raccords** : on applique la règle de `grilles.preparer`. Chaque maître fin vaut dans son contour, par rang. Ensuite vient la fenêtre de base qui contient le point (fenêtres jointives). Dans le liseré, aucun polygone : la cote seule, comme aujourd'hui.
- **Écartées** : `S["carte_base"]`, maille de 25 m (en marches aux niveaux 13 et 15, rien pour les maîtres fins) ; les cellules ENC (mêmes polygones, une lecture S-57 de plus).

**3. Règle proposée (une seule, dans `monde.py`).** Dans `image_sol`, on corrige les nœuds N avant l'interpolation bilinéaire, avec le contour du maître qui répond :
- nœud dans la terre : `max(N, pm95)` ;
- nœud dans l'estran de la carte : `min(N, juste sous pm95)` ;
- autre nœud : N inchangé ;
- puis le tracé d'aujourd'hui, sans autre changement.

Une terre n'est donc jamais de l'estran, et l'estran de la carte n'est jamais de la terre. Partout où les nœuds s'accordent déjà avec la cote, l'image reste aux mêmes octets : c'est le cas de toute tuile à 3,15 m dont le contour ne change pas. C'est la règle des maîtres habillés étendue au reste du monde : chez eux, toute LNDARE_A est déjà de la terre (`sol.py:8`, `sol.py:150`).
- **Tuile d'eau, même règle** : `construire` ne compte un nœud ≥ ZH du monde que s'il est dans la terre ou dans l'estran de la carte. Aux Owers, 9/255/172 (nœuds jusqu'à −4,22 m, ZH du lieu de −3,72 à −2,68 m) perd son terrain.glb de 2,1 Mo, et c'est la seule tuile qui change ainsi.
- **Coupe des matériaux : règle à part, inchangée**, au ZH du monde (décision d'ETDEL) ; `construire_blender.py` n'est pas touché. Reste connu : environ 100 km² d'estran de la carte sont sous −4,79 m aux nœuds (niveaux 9, 11 et 13 : 47, 49 et 6 km²). Ils sont rendus avec le matériau du fond. Il y a deux causes : un ZH du lieu jusqu'à −7,24 m, et des mailles moyennées.

**4. Tuiles qui changent (aux nœuds, hors maîtres habillés).**

| Niveau | Tuiles qui changent | Terre repeinte en estran | Estran repeint en terre |
|---|---|---|---|
| 9 | 14 sur 15 | 41 km² | 1 030 km² |
| 11 | 73 sur 80 | 29 km² | 585 km² |
| 13 | 39 sur 50 | 0,3 km² | 3,6 km² |
| 15 | 36 sur 158 | 0,2 km² | 0,3 km² |

Plus 9/255/172, qui devient une tuile d'eau. Il faut compter en plus les voisines touchées par l'anneau de nœuds et le débord d'un pas du cadre : ce n'est pas chiffré.
- **Flandre** : 9/259/171, 672 km² de terre aujourd'hui peints en estran (639 km² mesurés en pixels à la Q59) ; 9/258/171, 44 km² (40,7 km²). Tous dans LNDARE.
- **Ouse** : 11/1024/687, 8,5 km² ; 9/256/171, 14,4 km².
- **11/1024/686 n'existe pas dans ce `build\`** : le chiffre de 19,7 km² de la Q59 est à revoir.
- **Terre repeinte en estran** : l'estran haut de la carte, au-dessus de 3,15 m, là où la PM95 du lieu dépasse cette valeur (baie de Somme 14 km², côte d'Opale 8,4 km², 11/1032-1033/689-692).
- **Tuiles à 3,15 m qui changent quand même** : 15/16394-16396/11184, 13/4098/2796, 13/4099/2795, 13/4109/2797, 15/16410/11191, etc. (0,07 à 0,7 km² chacune). On y trouve des terres de base (Seine aval, bord de Port 2000 hors de son contour) ou de seine_estuaire sous 3,15 m. Leur contour change vraiment ; il ne s'agit pas d'un arrondi.
- **Hors de la terre des maîtres** : 0,19 km² seulement repeints.

**5. Coût.**
- **Fichiers** : `monde.py` seul. `preparer` lit les polygones par rang ; `image_sol` corrige les nœuds ; `construire` change la règle de la tuile d'eau.
- **Inchangés** : les grilles, la recette, `construire_blender.py` et `sol.py`.
- **Chaîne** : `monde --controle` complet, environ 70 min (72 min mesurées sur `manche_ext_nord`). Viennent ensuite `donnees_moteur`, `paquet --monde --controle` et la recette.
- **Une assertion dans `image_sol`** : aucun pixel peint en estran ou en estran bas à plus d'un pas à l'intérieur de la terre du maître qui répond.

**Ce qui manque** :
- le chiffrage en pixels, et non aux nœuds ;
- la liste des voisines touchées par l'anneau ;
- l'identité exacte, maille par maille, du maître de chaque tuile fine.

**Variantes écartées** :
- PM95 du lieu à la place de 3,15 m : c'est un seuil d'altitude, et la terre relevée et l'eau posée y ont la même cote ; écartée par ETDEL le 25/11/2026.
- Terre égale à LNDARE seule, tracée en vecteur dans les pixels : elle change les octets le long de toutes les côtes.
- ZH du lieu pour la coupe : la coupe ne serait plus plane, ce qui touche toutes les tuiles et le ZH du monde.

Références : `docs/30_monde.md` (Q59, § 7.5.1, § 7.12.1) ; `outils/monde_3d/monde.py`, `grilles.py`, `sol.py`, `construire_blender.py` ; `outils/monde_s57/derives.py` ; `config/monde.toml`, `config/zones/*.toml` ; journaux `monde_raccord_255_172.md`, `monde_base_258_172.md`.
