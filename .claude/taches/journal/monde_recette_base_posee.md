# Recette : base des bâtiments posés (regard indépendant sur abda105)
- `sols_des_murs` est juste : mêmes nœuds de `terrain.glb` (bilinéaire entre centres de mailles, dalles du maître en plus), pas d'erreur trouvée, `recette.py` inchangé.
- Vérif. indépendante (triangles de `terrain.glb`, tuile la plus fine, emprise simplifiée à 1 m) : 22 des 23 posés à ≤ 2 cm de la base inscrite, dont LHV-BUISGL-28107 (6 mm), 28112 (5 mm), 28114 (4 mm) ; reste PDM-BUISGL-10477 (11 m, attendu : base prise sur la dalle de quai, que `terrain.glb` ne porte pas).
- Limite : 28121 (11 cm), 28125 (6 cm), 28039 (6 cm), 16165 (5 cm) s'écartent de `terrain.glb`, simplifié à 0,1 m ; la tolérance de 5 cm tient face à la grille, non face au maillage simplifié.
- `preuve.py` (`defauts_bati`, repris par `defauts_monde`) : base d'un posé décalée de 1 m vers le haut, puis vers le bas (sommets dans l'emprise et inscription ensemble, un bâtiment chacun) : les deux relevés (« base posée à »).
- `preuve --monde` : 24/24 détectés ; `recette --monde` sur `build/monde` : CONFORME 38/38. Aucun commit.
