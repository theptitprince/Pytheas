<!-- ETDEL © 2026 — compte rendu de la tâche monde_recette_toile (agent monde_recette) -->
# Recette du monde : eau de la base et toile au contour des maîtres (18/11/2026)
Copie `chantiers\3D` : seuls `outils/monde_recette/recette.py` (+82 −11) et `preuve.py` (+19) modifiés ; rien commité ni téléchargé ; `build/` lu seulement ; `grilles.py` non ouvert ; aucune tolérance baissée.
## Changé
- `fonds_du_monde` : PM95 en float32 (agrégation comprise) ; mailles de 25 m de la base « eau » (contour de `base.toml` hors des `LNDARE_A` de la base, ailleurs sous la PM95) et « mer » ; bilinéaire « eau seule » sur la maille du nœud (point 1) ; toile (points 3 à 6) : bords de F5 en ordre `np.nonzero`, bord le plus proche par `STRtree.query_nearest` (égalité : plus petit rang), L, w, plancher des `DEPARE_A` de `derives_u3.gpkg`. Mesure : nœuds de base, dont sur la toile, et au bit ; écart : « (N sur la toile) ».
- `preuve.py` : défaut « nœud de la toile relevé de 10 cm » (maille de 15 hors des contours, à moins de 5 m, tuile qu'aucun autre défaut ne touche).
## Éprouvé
- « Fonds du monde » (banc hors dépôt, 10 s) : 0 écart. Base au bit sur tous les nœuds non NaN : 15 : 507 797 (54 322 sur la toile) ; 13 : 3 801 946 (43 997 sur la toile) ; 11 et 9 inchangés.
- Défaut de toile seul injecté dans une copie : relevé, « tuile 15/16388/11183 : 1 mailles hors de la règle des grilles (1 sur la toile), jusqu'à 0.100 m ».
- Recette complète (`controler_monde`, 139 s, sans écrire de rapport) : seul « Monde livré » échoue (empreintes d'`altitude.bin` hors manifeste : attendu) ; « base : carte ≤ fond » OK, 0 maille (2 992 233 mailles jugées) ; « Fonds du monde » OK.
## Ce qui manque au contrat (point 6, point 1)
- « PM95 du lieu » : lue d'abord comme la PM95 des maîtres (3,15 m) : 12 400 nœuds faux, mailles de base posées à la PM95 de la surface (3,145 à 3,150). Au bit avec la surface `maree/PM95.f32` au centre de la maille de 25 m (comme le ZH de la base). Le texte devrait dire « surface maree/PM95.f32 au centre de la maille ».
- Plancher NaN dans les contours : `min(x, NaN)` n'est pas défini ; au bit avec « pas de plancher » (`np.fmin`) sur 901 nœuds. Le texte devrait dire « NaN : pas de plancher ».
## Douteux
- Distance par `sqrt(dx² + dy²)`, « f64(base) » = base déjà arrondie en float32 : au bit, mais choisis par moi, le texte ne les fixe pas.
## Références
### Documents utilisés
- `.claude/taches/monde_recette_toile.md`, journal `monde_recette_base_hors_contours.md`, `.claude/agents/monde_recette.md`, `CLAUDE.md` ; `docs/30_monde.md` § 7.12.1.
### Documents utiles
- OHI S-57 éd. 3.1, App. B.1 (DEPARE, DRVAL1) ; GEOS/shapely, `STRtree.query_nearest`.
