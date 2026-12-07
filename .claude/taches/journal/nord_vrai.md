<!-- ETDEL © 2026 — journal : Nord vrai en haut par rotation de γ -->
# Nord vrai par rotation de γ

## Étape 1 (interface) : fonction commune et ECDIS
- Fonction commune : `socle/geo.gd`, `Geo.rotation_nord_vrai(x: float, y: float) -> float` (x, y en Lambert Manche ; une zone passe (e, n) ; rad, = γ arrondi à `Geo.PAS_ROTATION_NORD` = 0,05°). Placée dans `geo.gd` car elle ne dépend que de `convergence_monde` et sert deux écrans sans dépendance entre eux. L'instructeur l'appelle avec `(x, y)` = centre de la vue ; vue Godot : rotation = +γ.
- ECDIS (`poste/ecdis/ecran_ecdis.gd`) : `vue_ecran()` prend `_rotation_nord()` en N UP (γ au centre `_centre`, soit n = −centre.y, e = centre.x), `_rotation` seule en C UP/H UP (inchangés). Palier : l'arrondi fait le palier, le cache S-57 ne se refait qu'à son changement.
- Preuves (serveur recette 47993, ECDIS en rôle `ecdis`, pilote hors dépôt, événements réels pour le glissé) :
  - Méridien (écart à la verticale à l'écran, 0,1° attendu) : Dunkerque 0,024° (γ 2,827°, rotation 2,850°) ; Le Havre 0,006° (γ 1,094°, 1,100°) ; Cherbourg 0,019° (γ −0,219°, −0,200°). Parallèles à l'horizontale à 0,02-0,03° près.
  - Relèvement : points (49,48 N ; 0,05 E) → (49,52 N ; 0,15 E), vrai géodésique WGS84 (pyproj) 58,405°, lu entre leurs pixels 58,449° : écart 0,044°.
  - Clic, aller-retour pixel → plan : 0,06 m. Glissé réel (12 déplacements, 120 × 80 px) : le point pris reste sous le curseur à 0,40 m (≈ 0,01 px à 1:12 000 : palier changé en cours de glissé).
  - C UP : rotation = −(cap vrai − γ), identique à avant (−1,823°).
  - Capture `captures\nord_vrai\ecdis_nord_havre.png` (Le Havre, N UP : flèche du Nord droite, textes droits). Zéro SCRIPT ERROR. Pas de capture « avant » (copie de `main` non rejouée).
- Non vérifié : zoom/échelle autour du curseur (la molette change l'échelle sur le centre), « triangulation failed » (carte de l'instructeur, étape 2).

## Étape 2 (instructeur) : carte du poste instructeur
- `poste/carte_2d.gd` : `_rotation_nord()` = `Geo.rotation_nord_vrai(centre.x, −centre.y)` seulement si `fond_externe_actif` (sinon 0 : carte de situation et cabine inchangées) ; `_vue()` tourne autour du centre ; `_carte_depuis_ecran`, zoom autour du curseur, glissé, marge basse et `rect_vue_carte` (boîte des quatre coins) en tiennent compte ; ligne de cap et vecteur vitesse par `basis_xform` de la vue ; le basculement du fond externe émet `vue_changee` ; cartouche « N vrai » sur la carte S-57. `instructeur/environnement/couche_champs.gd` (teintes tracées avec la matrice de la vue, flèches de champs par la matrice) et `instructeur/pnj/trace_routes.gd` (silhouette fantôme) : directions par la matrice de la vue. `socle/geo.gd` et `poste/ecdis/` non touchés.
- Zone `essai` : son plan est le Lambert Manche (message `plan`), γ serveur −3,520° contre rotation −3,55° (palier) sur la carte, −3,50° sur l'ECDIS (centre différent) : la rotation suit γ, rien à neutraliser, pas de rotation à tort sur l'ECDIS.
- Preuves (serveur recette 47993, Le Havre ; instructeur réel hors écran) : méridien à la verticale 0,023° Dunkerque, 0,006° Le Havre, 0,019° Cherbourg (ECDIS : 0,024 / 0,006 / 0,019) ; relèvement 49,48 N 0,05 E → 49,52 N 0,15 E : carte 58,4497°, ECDIS 58,4494° (vrai 58,405°) ; deux écrans, même centre et même échelle (0,2976 px/m) : rotation 1,1000° des deux, méridien 0,0060° / 0,0062°. Clic réel : écart max 0,03 m. Glissé réel (bouton droit, 12 mouvements) : 2,25 m (0,11 px à 0,05 px/m ; le palier de rotation a changé en cours de glissé). Zoom molette autour du curseur : 0,00000 m. Navire : pris au centre et aux deux extrémités de la coque, rejeté à 0,8 Lpp au travers ; glissé réel déposé à 0,0000 m du plan attendu.
- Recette G2 rejouée : portes forcées/levées au poste (clic réel), zoom de 0,0026 à 19 px/m, navire hors champ : 0 « triangulation failed », 0 SCRIPT ERROR.
- Captures : `captures\nord_vrai\cote_a_cote_ecdis_carte_havre.png` (ECDIS à gauche, carte à droite), `g2_*`, `nav_instructeur.png`.
- Non vérifié : cache S-57 sur un glissé très long (rotation 1,10 → 1,65°, sans erreur) ; flèches et teintes de champs (couche_champs) à l'écran ; silhouette fantôme de placement.
