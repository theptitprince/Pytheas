<!-- ETDEL © 2026 — journal : largeur et feux de côté à l'import des modèles reçus -->
# Import : largeur du manifeste et feux de côté

Chantier `import_largeur` (agent navires, 01/12/2026). Aucun modèle de `navires\` réimporté ; imports d'essai sortis au scratchpad `import_largeur\sortie\`, comparés au `.glb` en place par `tests\outils\comparer_glb.py` (chunk binaire et nœuds).

## Fait (`pytheas/outils/importer_modele.py`)
- **Correction 3** : `manifeste.navire.B` = largeur mesurée du modèle posé = `B_modele × facteur en X` (`mettre_a_l_echelle` la calcule déjà : 2 × plus grand |x| des sommets du tiers inférieur de la coque, à ±15 % de L du milieu ; en mode LB elle redonne B de la fiche). Phileas étire donc le modèle de `B_fiche / B_manifeste` après réimport comme aujourd'hui.
- **Correction 1** : `h_bord` de `poser_cote` = le plus haut des deux premiers points de la grille qui touchent le modèle.
- Commentaire des trois `navire.toml` (Barfleur, Pride of Kent, Côte d'Opale) corrigé, aucune valeur.
- Outil de test `tests\outils\comparer_glb.py` + `test_comparer_glb.py` (deux .glb ne différant que par `generator` : égaux ; un nœud déplacé : signalé).

## Résultat des imports d'essai (12 navires)
Chunk binaire identique pour les 12. Feux de côté qui bougeraient (x, y, z navire en mètres ; le `.glb` stocke x tribord, y haut, z arrière) :

| navire | ancien | nouveau |
|---|---|---|
| ferry_barfleur | y ±11,315 ; z 15,630 | y ±11,150 ; z 18,348 (avec la correction 1 seule, sans changer B : voir ci-dessous) |
| ferry_pride_of_kent | y −13,94 / +14,19 ; z 23,929 | y −13,90 / +14,15 ; z inchangé |
| ferry_cote_d_opale | y ±12,5 ; z 22,269 | z 22,302 (+3 cm) |
| conteneurs_cma_cgm_marco_polo | y ±27,42 ; z 25,692 | z 25,879 (+19 cm) |
| peche_chalutier_use | y ±2,615 ; z 2,514 | z 2,515 (+1 mm) |
| 7 autres | inchangés | |

Barfleur : le nouveau résultat vient de la grille de B 23,3 (fiche), pas de la correction 1 ; z 18,35 = livet du pont (bon). Pride of Kent : phase de grille, 4 cm.

## À savoir avant tout réimport réel
Avec la correction 3, `manifeste.navire.B` change pour les modèles dont la largeur mesurée diffère de la fiche, donc l'étirement de Phileas aussi : Blandine Delmas 30,0 → 29,698 (étirement × 1,010), Coraggio 26,6 → 27,051 (× 0,983), chalutier 20 m 6,6 → 6,57 (× 1,005) ; ferries : Côte d'Opale 25,55 (inchangé), Barfleur 22,63 → 22,626, Pride of Kent 28,88 → 28,882 (inchangés). Les 8 autres : écart < 0,2 %. Ces manifestes valent aujourd'hui la B de la fiche (étirement 1).

## Texte proposé, `docs/40_navires.md` § 8, l. 104
> Blandine Delmas et Coraggio sont à leurs dimensions réelles ; quand l'échelle uniforme du modèle (sur L_OA seule) donne une largeur différente de la largeur réelle, `[dimensions] B` reste la largeur publiée ou ESTIMÉE de la fiche. L'import ne rééchelonne pas le modèle en largeur et écrit dans `manifeste.navire.B` la largeur mesurée du modèle ; Phileas étire le modèle en largeur de `B` de la fiche à cette valeur, pour que la coque vue concorde avec la coque physique. B de la fiche agit aussi sur la position des feux de côté posés à l'import (départ de la grille de recherche du bordé, portée du bras).

## Références
Documents utilisés : `journal\reimport_cause.md` ; `pytheas/outils/importer_modele.py` (`mettre_a_l_echelle`, `poser_cote`, `importer`) ; `Phileas\navires3d\modele_tiers.gd` (correction d'échelle, lecture seule).
Documents utiles : `docs/40_navires.md` § 8.
