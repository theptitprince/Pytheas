<!-- ETDEL © 2026 — chiffrage : Nord vrai en haut sur l'ECDIS et la carte du poste instructeur par rotation de la convergence -->
# Chiffrage : Nord vrai en haut par rotation de γ (Phileas main 2578e83, lecture seule, rien codé)

## 1. Constat de départ
- **γ est déjà calculé côté Phileas, rien à recevoir du serveur** : `socle/geo.gd:74 convergence_monde(x, y)` ; `Protocole.Zone.convergence(lat, lon)` et `convergence_plan(n, e)` (`reseau/protocole.gd:718-723`) ; `EtatNavire.convergence()` (`protocole.gd:1049`). `ecran_ecdis._convergence()` (l. 986) et `carte_2d._gamma` (l. 223, 395) s'en servent déjà. Pas de changement de protocole.
- **L'ECDIS sait déjà tourner sa vue** : `ecran_ecdis.gd:369 _rotation`, appliquée dans `vue_ecran()` (l. 855). Le mode « C UP » (l. 1151) fait `_rotation = -(cap_vrai - γ)`. Le N UP met `_rotation = 0` : c'est le Nord grille en haut.
- **Le rendu S-57 (`socle/carte_s57/carte_s57.gd`) est déjà écrit pour une vue tournée** (J18) : boîte englobante par les quatre coins (`_vue_carte`, l. 815), cache de l'image de couche invalidé si la rotation change (l. 854), arcs de feux corrigés de la rotation (l. 1351), canevas WGS84 en courbes de 41 points passées par `vue` (l. 1611-1680) et bornes par quatre coins (`_bornes_wgs84`). L'image de couche n'est pas tournée : elle est rendue en repère écran, le contenu y est dessiné déjà tourné. Aucun bord d'image tournée.
- **La carte du poste instructeur (`poste/carte_2d.gd`) n'a aucune rotation** : `_vue()` (l. 643) met `0.0` en dur, et beaucoup de code suppose des axes alignés. Mais, dès que la zone a une carte S-57 (`instructeur.gd:864 fond_externe_actif`), le fond est le rendu S-57 (prêt) ; `_dessiner_fond` (l. 769) sort avant tout le fond hérité.

## 2. ECDIS (`poste/ecdis/`)
| Point | Où | Lignes | Risque |
|---|---|---|---|
| Rotation Nord vrai | `ecran_ecdis.gd:1151` `_presenter` : N UP → `_rotation = +γ` (signe à confirmer : ψ_g = ψ − γ, Nord vrai = −γ en grille, la vue tourne de +γ ; la trace `PHILEAS ECDIS plan … gamma=` l. 2001 sert à vérifier). Initialisation l. 2400. | 3 | signe |
| γ au centre de la vue, mis à jour au déplacement | nouvelle `_rotation_nord()` = `_zone.convergence_plan(centre.x, centre.y)` arrondi à 0,05° ; appelée depuis `_vue_changee()` (l. 864) et le glissé (l. 1220) seulement si N UP et si le palier change | 8 | voir risque 1 |
| Sélection, glissé, zoom autour du curseur | déjà par `vue_ecran().affine_inverse()` et `basis_xform_inv` (l. 1114, 1149, 1166, 1173, 1220) : validés en C UP | 0 | — |
| Textes droits (sondes, noms, feux) | rendus en repère écran par `carte_s57` | 0 | — |
| Graticule, échelle | canevas WGS84 courbe, déjà générique ; barre d'échelle en px (l. 2771) | 0 | — |
| Rose / flèche du Nord | `_dessiner_nord` (l. 2758) déjà tracée avec γ : pointera droit en haut | 0 | — |
| Symboles orientés (navire, vecteur, coque, cibles) | déjà `basis_xform(vue)` et `− γ` (l. 970, 2218, 2815-2846) | 0 | — |
| Head up / Course up | inchangé (`-(cap − γ)`) ; N UP/C UP bouton l. 3213 | 0 | — |
| Rendu S-57 | rien ; cache refait à chaque palier de γ (l. 854) | 0 | risque 1 |
| Essai | extension de `souris_essai_ecdis.gd` : clic/glissé en N UP, γ ≠ 0 (aller-retour écran↔plan) | ~15 | — |
**Total ECDIS : environ 15 lignes de code + 15 d'essai, 2 fichiers** (`ecran_ecdis.gd`, essai).

## 3. Carte du poste instructeur (`poste/carte_2d.gd`)
Option A (recommandée) : rotation active seulement quand `fond_externe_actif` (carte S-57), Nord grille inchangé sur la carte de situation sans S-57.
| Point | Où | Lignes |
|---|---|---|
| Variable `_rotation` + γ au centre (palier 0,05°) | `_vue()` l. 643-644 : `Transform2D(_rotation, scale, 0, …)` ; `_changer_vue` l. 678 | 12 |
| Écran → carte inverse | `_carte_depuis_ecran` l. 652 (rotation inverse), `_zoomer_autour` l. 674 (`_centre = point − R⁻¹(ecran − central)/échelle`) | 8 |
| Glissé souris | `_gui_input` l. 614 : `_centre -= R⁻¹(delta)/_echelle` | 2 |
| Boîte visible | `rect_vue_carte` l. 479 : quatre coins au lieu de deux (sert aussi à `carte_tuiles.gd:227`) | 6 |
| Directions en repère écran, à passer par `vue.basis_xform` | ligne de cap l. 1241, `_vecteur_fond_ecran` l. 1276, `_points_coque` l. 1342, silhouettes l. 1374, vecteur courbe l. 1385, curseur/relèvement l. 1465-1473 | 15 |
| Flèche et texte « N grille / γ » | `_dessiner_nord` l. 1188 : flèche tournée de γ, texte « N » (le γ chiffré peut rester) | 8 |
| Éditeurs de l'instructeur (`editeur_route`, `trace_routes`, `couche_champs`, `efforts_modules`, `regards_vues`) | passent par `vue_ecran`/`plan_depuis_ecran`, aucun motif axe-aligné trouvé par recherche ; flèches de champs vent/courant à relire | ~10 (estimé, non lu en détail) |
| Essai | `verifier_geo.gd` ou nouveau test : aller-retour écran↔plan avec rotation | 15 |
**Option A : environ 60 lignes, 4 fichiers** (`carte_2d.gd`, `carte_tuiles.gd` aucune ou 1, `instructeur/pnj/*` à relire, essai).

Option B : tourner aussi la carte de situation sans S-57 : `_dessiner_quadrillage` l. 938 (lignes alignées, `_net`), carrés de tuiles l. 836-849 (`Rect2` → polygones), emprise et bord l. 778-980, bornes de sondes l. 881 et 906 (deux coins), bords d'isobathes l. 817 : **+70 à 90 lignes**, aucun gain pour la cabine (ce fond n'est qu'un repli). Non recommandée.

## 4. Risques
1. **Cache de l'image de couche S-57** : toute variation de rotation la refait entièrement (l. 854, coût d'un redessin complet). Donc γ au centre de la vue arrondi à 0,05° et recalculé seulement quand le palier change. En route, γ varie d'environ 0,011° par mille (1,1° au Havre, 2,8° à Dunkerque) : un redessin tous les ~4,5 milles, sans effet visible.
2. **Nord vrai approché** : γ pris au centre, erreur sur le bord d'une vue de 24 NM ≤ 0,15° ; celle de l'arrondi ≤ 0,025°. Inférieure à la lecture d'un trait.
3. **Pixels non alignés** : à 1-3° les traits fins perdent l'alignement aux pixels (`_net` ne sert qu'au repli, Option B). Les traits S-57 sont déjà antialiasés (`draw_polyline(..., true)`) ; léger scintillement possible sur les lignes presque horizontales (graticule). À juger à l'écran.
4. **Coût de dessin** : inchangé (mêmes maillages, transformation matricielle), +quelques % de cellules chargées (boîte englobante d'une vue tournée de γ : +1 à +5 % de largeur).
5. **Bord de l'image tournée** : sans objet, l'image de couche est en repère écran (cadre élargi par `MARGE_COUCHE`).
6. **Cohérence des deux affichages** : si l'ECDIS tourne et la carte de l'instructeur non (ou l'inverse), l'angle de 1 à 3° entre deux écrans à bord est visible. Faire les deux ensemble.
7. **Honnêteté de l'affichage** : le Nord vrai en haut sur le plan Lambert est une rotation d'ensemble ; les méridiens restent légèrement convergents (0,011°/NM), les parallèles légèrement courbes : imperceptible sous 24 NM, visible sur une vue de 100 NM. Une vraie ECDIS en Mercator a des méridiens parallèles.
8. **Signe de la rotation** : à confirmer sur un essai (trace de la ligne `gamma=` et une côte connue, Dunkerque et Le Havre).

## 5. Comparaison avec la Mercator directe
Rotation : ~75 lignes, 2 affichages, rien à retoucher dans le plan de calcul ni dans les données. Mercator directe : reprojeter toute la géométrie S-57 (cellules, sondes, tuiles, trait de côte), transformer l'échelle locale (k de Mercator ≠ échelle Lambert, distances et mesures à corriger par latitude), refaire toutes les conversions plan↔écran (85 emplacements dans 15 fichiers) : de l'ordre de plusieurs centaines à un millier de lignes, avec risque de régression sur ECDIS, radar partagé et poste instructeur.

## 6. Recommandation
**Rotation de γ, Option A, ECDIS et carte instructeur ensemble : environ 75 lignes de code (15 ECDIS, 60 carte instructeur) et 30 d'essai ; 2 fichiers principaux** (`ecran_ecdis.gd`, `carte_2d.gd`). Commencer par l'ECDIS (15 lignes, tout le reste est déjà écrit pour le C UP), contrôler le signe et les paliers, puis la carte de l'instructeur. L'écart restant avec la Mercator (méridiens non parallèles) est de 0,011°/NM. La Mercator directe n'apporte rien de plus dans l'emprise d'une vue d'ECDIS.

Non vérifié : le détail de `_points_coque`, de `couche_champs.gd` et des éditeurs de route de l'instructeur ; aucun essai à l'écran.

## Références
Documents utilisés : `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` (Conventions, Lambert Manche) ; Phileas `poste/ecdis/ecran_ecdis.gd`, `poste/carte_2d.gd`, `poste/carte_tuiles.gd`, `socle/carte_s57/carte_s57.gd`, `socle/geo.gd`, `socle/repere.gd`, `reseau/protocole.gd`, `instructeur/instructeur.gd`.
Documents utiles : `docs/00_cadre.md` § 4.7 ; `docs/50_postes.md` (ECDIS, carte de l'instructeur) ; `docs/30_monde.md` (plan Lambert Manche).
