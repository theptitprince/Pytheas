<!-- ETDEL © 2026 — compte rendu de la tâche monde_pyramide_sol_decor (agent monde_3d) -->
# Habillage du monde en pyramide : sol dessiné, couleurs unies, décor, mobilier, portiques (tâche 8, seconde moitié) — 17/11/2026

`chantiers\3D` (`chantier/3D`, f42393c) : `monde.py`, `sol.py`, `decor.py`, `construire_blender.py` modifiés, rien d'autre ; aucun commit ni téléchargement. Écrit sous `build/monde/` seulement : les 6 tuiles éprouvées (5 de la tâche + `9/256/174` pour son poids), `remarquables/`, `tuiles/index.json`.

## Ajouté et changé
- `monde.py` : `HORS`, `UNIES`, `TIRAGE_SOL`, `SEUIL_SOL` ; `preparer` garde les nœuds et les pièces de chaque maître, appelle `sol.preparer` et `sol.materiaux` des maîtres habillés, couleurs unies nommées `<matériau>_<maître>` ; `geojson` met ce matériau ; `noeuds(..., sous_dalle=False)` : grille seule ; `cadre(z, x, y)` : carré de l'image ; `image_sol` : PNG de la tuile ; `construire` écrit `sol.png`, `cadre` et `couleurs` dans les entrées de Blender ; `placer` → `habiller` : décor, portiques, mobilier, dédoublonnés par pose ; `controler_habillage`, `controler_sol`, `images_glb`, `pixels`, `uni` (contrôles). En-tête mis à jour.
- `sol.py` (+5) : `image(boite, rvb=False)` : `rvb` rend le tracé fin (RVB, non réduit).
- `decor.py` : `_tuile` (côté entier ou fonction, comme `bati.construire`), `_livrer` sorti de `construire`, `modeles` (décor) et `coller` (mobilier par tuile, clé `None` sautée) séparés ; `construire` = `modeles` + `coller(mobilier(...))` ; sorties `(*clé, placement, octets)`, nom `mobilier_` + clé jointe.
- `construire_blender.py` (+12, −3) : globals `DECALE`, `IMAGE` (l. 42-44) ; `materiau` : image seulement si `IMAGE` (l. 56) ; `objet` : `uv + DECALE` si donné (l. 75-78) ; `main` : `cadre` lu par tuile, terrain avec image, puis ouvrages et flottants sans image (l. 335-342) ; docstring.
- **Mêmes octets, ancien chemin** (scratchpad `preuve\`, versions de f42393c tirées par `git show`) : `build/monde_3d/le_havre` construit par l'ancien puis le nouveau `construire_blender.py` (vues ôtées, sorties au scratchpad) : **20 `.glb` aux mêmes SHA-256** ; Le Havre et Port 2000 : `sol.preparer` (palette, images des 18 et 49 tuiles), `decor.construire` (sorties, octets, registre) et `decor.portiques` d'avant et d'après : **mêmes empreintes**. `generer --zone` non lancé.

## Choix (pris sans pouvoir demander)
- **Rectangle de l'image** : carré en axes Lambert, coin = coin sud-ouest de la boîte du contour (`pyramide.contour`) moins un pas de la grille, au mm inférieur ; côté = le plus grand de la boîte élargie d'un pas de chaque côté, au mm supérieur (les sommets du terrain débordent du contour d'au plus une maille). `15/16393/11186` : 821,119 m, pixel 0,80 m. Coordonnées 0-1 d'après la position dans ce carré.
- **Hors des maîtres habillés** (hors contours, `seine_estuaire`) : classes d'après la **grille de la tuile, dalles comprises** (pas le terrain abaissé sous les dalles : un quai de l'estuaire reste « terre »), bilinéaire au centre des pixels ; **seuils du Havre** (0,5 m, niveau de l'eau de sa BD ORTHO, et PM95 3,15 m), pas le ZH, pour que les couleurs gardent la classe où elles ont été mesurées et qu'il n'y ait pas de marche au bord de son contour ; sous le ZH, c'est le matériau « fond ». Couleurs prises au Havre, sRGB : terre (150, 152, 148), estran (151, 153, 147), estran bas (52, 82, 78), `# ESTIME` dans l'outil (`HORS`).
- Assemblage au tracé fin (pixel au centre dans un contour → couleurs de ce maître), puis réduction 2 × 2 : bord adouci entre maîtres. `unie_px` de Port 2000 non repris : 1 024 px partout, comme dit la tâche.
- Doublons d'habillage : chaque pose (décor, portique, bollard, défense) est un objet `<maître>-<genre>-<rang>` passé à `dedoublonner` (5 cm, contour puis rang) ; listés à part (`r["habillage"]`), hors du bilan du bâti.
- Décor et portiques : posés à leur position Lambert sans tuile (coin (0, 0) passé à `decor`) ; mobilier : `tuile_du_bati`, position = coin.
- Seuil du sol : **0 point différent loin d'un bord de classe** ; un écart n'est admis que si le pixel, ancien ou neuf, a un voisin d'une autre couleur (3 × 3) : pixels de 0,98 m et 0,80 m de grilles décalées et réduits par moyenne, un bord ne tombe pas au même endroit ; loin d'un bord, les deux images tracent la même règle sur les mêmes données.

## Contrôles, sortie réelle (`--controle`, 5 tuiles, 2 min 54 s)
```
controle : deux passes, memes SHA-256 sur 98 fichiers
controle : index, 162 tuiles une fois, ... coins recalcules par pyramide.contour egaux au mm
controle : terrain de 5 tuiles, ... ecart max 0.002 mm ; 1932 sommets sous une dalle (generer.sol) ; aucune face hors des mailles du masque
controle : bord commun 15/16393/11186 - 15/16394/11186 : 166 sommets identiques des deux cotes (tolerance 1.12 mm)
controle : 48 id_monde dans les tuiles de 15 et de 13, ... ; 69 pieces coupees : ... a 9.49e-09 pres (m ou m2), points une fois
controle : 44 ouvrages de Le Havre et Port 2000 a la place de l'ancien decoupage au mm (2818 sommets apparies dans les deux sens, coupes de tuile exclues)
controle : 124 placements une fois, fichiers presents et eux seuls ; 28 remarquables et grues ... retrouves ..., position au mm (ecart max 0.00e+00 m) ...
controle : 14505 batiments construits une fois, ... (inchangé)
controle : 37 decors et portiques de Le Havre et Port 2000 de l'ancien decoupage a la meme position (ecart max 0.00e+00 m), cap, cote, drapeaux et octets, aucun de plus, anneaux proche (decor) et moyen (portiques) ; mobilier colle (20 fichiers, anneau proche) : 64704 sommets apparies au mm dans les deux sens ({'mobilier_bollard': 22944, 'mobilier_defense': 9408} neufs), hors 0 poses ecartees ou hors des tuiles ecrites
controle : sol dessine de 5 tuiles, image dans terrain.glb seul, sur le seul terrain_emerge, 1024 px ; ouvrages.glb et flottants.glb sans image ; coordonnees = position dans le cadre (ecart max 1.5e-07)
controle : sol, le_havre : 10000 points (+ 0 sans ancienne image), 9821 egaux, 179 differents au bord d'une classe (1.79%), 0 differents loin d'un bord []
controle : sol, port_2000 : 10000 points (+ 0 sans ancienne image), 9873 egaux, 127 differents au bord d'une classe (1.27%), 0 differents loin d'un bord []
```

## Comptes
- Placements : 124 (`toujours` 22, `moyen` 81 : 43 bâti, 2 grues, 36 portiques ; `proche` 21 : 1 décor, 20 mobiliers collés, 870 poses). Doublons d'habillage : aucun ; mobilier hors des tuiles écrites : 0.
- Poids avec image (`terrain.glb` / dont image) : 15/16393/11186 365 / 48 ko (+ ouvrages 61 ko) ; 15/16394/11186 222 / 22 ko ; 15/16397/11189 136 / 12 ko ; 13/4098/2798 249 / 5 ko ; 11/1024/699 1 349 / 59 ko ; 9/256/174 1 578 ko (1 270 ko sans image).
- `remarquables/` : 88 fichiers, 22 755 300 octets (dont 43 `bati_*`, 20 `mobilier_*`, `decor_terminal_grande_bretagne`, portiques a et b).
- **Monde entier (non lancé)**, depuis `chantiers\3D` : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe -m outils.monde_3d.monde [--controle]`. Préparation 69 s (+46 s : deux `sol.preparer`), image ≈ 1 s par tuile : **≈ 11 min**, **≈ 35 min avec `--controle`** (estimé).

## Douteux ou non vérifié
- Aucun essai dans Phileas : UV hors de [0, 1] impossibles ici, mais le rendu de l'image par `decor_tuiles.gd` du chantier `pyramide_phileas` n'est pas vu ; matériaux `parement_quai_le_havre`, etc. : noms nouveaux, aucun préfixe lu par Phileas touché.
- Sol hors maîtres non comparé à rien (pas d'ancien) ; aux niveaux 11 et 9, le tracé d'un maître (routes de 6 m sur des pixels de 6 à 25 m) est très lacunaire, non regardé à l'œil.
- Le terrain abaissé sous les dalles de l'estuaire prend le dessus coloré d'après la grille (dalle) : non vu.
- Contrôle du sol sur les 3 tuiles de 15 seulement (13 et 11 éprouvées sous des tuiles de 15 déjà écrites : aucun point visible dans les contours habillés).
- Règle de doublon d'habillage non éprouvée sur un vrai doublon (aucun).

## Références
### Documents utilisés
- `.claude/taches/monde_pyramide_sol_decor.md`, `.claude/agents/monde_3d.md`, `CLAUDE.md` ; `journal/monde_pyramide_contrat.md` (points 1, 2, 6), `journal/monde_pyramide_tuiles_3d.md`, `journal/monde_pyramide_placements_bati.md`.
- `docs/30_monde.md` § 7.3.3, 7.5, 7.8.1 (étapes 8 et 10), 7.8.4, 7.9.5, 7.10.1, 7.12.1.
- Monde (f42393c) : `generer.py` (en-tête, `decouper`, `controler_sol`, `controler_decor`), `sol.py`, `decor.py`, `bati.py`, `monde.py`, `pyramide.py`, `grilles.py`, fiches `le_havre`, `port_2000` ; Pytheas `monde/le_havre`, `monde/port_2000` (lecture) ; Phileas `poste/vue3d/decor_tuiles.gd` (lecture).
### Documents utiles
- Khronos, glTF 2.0 (TEXCOORD_0, images, samplers) ; Blender 5.1, exporteur glTF (UV exportées sans image : essayé).
