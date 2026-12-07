<!-- ETDEL © 2026 — compte rendu de la tâche monde_chenal_ouest (agent monde_s57) -->
# Fin ouest du chenal d'accès dragué du Havre et bord de la zone fine (17/11/2026)
Lecture seule. Scripts et sorties dans `C:\Users\Etienne\AppData\Local\Temp\claude\5c1cbbfa39c7d54f\80d9780f-0290-4dc7-af6b-9d7d2d21d1f9\scratchpad\chenal_ouest\` (`rendu2.py`, `travers.py`, `calcul.py` ; `releve.json`, `tuiles.json`, `avant.json`). Positions : Lambert Manche (m) puis WGS84 (° ′ décimales).
## 1. La fin du chenal
- **Source** : la carte `03-LaHeve-StValery-SHOM.mbtiles` d'ETDEL, que `rendu2.py` recale comme `carte_mbtiles.py` (niveau 16, 2,4 m par pixel, et niveau 14, 6,2 m ; la vue à 1 m de la fiche s'arrête à x = 600 000). Recalage contrôlé sur les bouées LH5 et LH7 du SHOM Balisage : 3 à 6 m. Limite et alignement coïncident à 4 m avec le plan à 1 m (`carte.tif`) à x = 600 300.
- **Limites** (« lu sur la carte », longs tirets noirs de dragage) et **mention** « Profondeur entretenue 15,0 m / Maintained depth 15,0 m » (lue à x ≈ 596 100, y ≈ 473 580, entre les tirets) : c'est `LHV-DRGARE-0001`, 15,0 m. Les tirets **commencent au couple LH3–LH4** (premier tiret Nord à x = 591 771 ; Sud caché par le texte « LH3 », vers 591 840) ; aucun tiret noir plus à l'ouest. Extrémité : la ligne LH3–LH4, **x = 591 700 ± 100 m**, à 8,3 km de x = 600 000. Largeur à peu près constante : 322 à 334 m en y (310 à 320 m en travers). Axe : alignement 106,8° (pente 0,284 en y par x).
- Stations (y des tirets ; marge ± 10 m, ± 30 m à l'extrémité) :

| x | Nord y ; WGS84 | Sud y ; WGS84 |
| --- | --- | --- |
| 591 700 | 474 933 ; 49°31,058′N 0°04,004′W | 474 595 ; 49°30,876′N 0°04,009′W |
| 593 000 | 474 565 ; 49°30,848′N 0°02,932′W | 474 231 ; 49°30,668′N 0°02,937′W |
| 595 000 | 473 997 ; 49°30,523′N 0°01,283′W | 473 673 ; 49°30,348′N 0°01,288′W |
| 596 557 (bord) | 473 559 ; 49°30,272′N 0°00,000′ | 473 239 ; 49°30,099′N 0°00,004′W |
| 598 000 | 473 157 ; 49°30,041′N 0°01,190′E | 472 833 ; 49°29,866′N 0°01,185′E |
| 600 000 | 472 599 ; 49°29,720′N 0°02,838′E | 472 277 ; 49°29,546′N 0°02,833′E |
- **Bouées** (SHOM Balisage, x ; y ; WGS84) : Sud, vertes : LH3 591 518 ; 474 544 ; 49°30,850′N 0°04,160′W · LH5 593 529 ; 474 063 ; 49°30,572′N 0°02,501′W · LH7 595 454 ; 473 522 ; 49°30,262′N 0°00,914′W · LH11 599 255 ; 472 366 ; 49°29,602′N 0°02,217′E. Nord, rouges : LH4 591 720 ; 475 033 ; 49°31,112′N 0°03,986′W · LH6 593 631 ; 474 430 ; 49°30,769′N 0°02,411′W · LH8 595 557 ; 473 887 ; 49°30,458′N 0°00,823′W · LH10 597 483 ; 473 346 ; 49°30,148′N 0°00,764′E. LH12 (cardinale ouest) 599 407 ; 472 807, au Nord. Pas de LH9 (ni carte ni Balisage).
- **Au-delà** : le chenal balisé (FAIRWY « approach channel continuation » du SHOM, limites magenta « Chenal d'accès », sans dragage) se prolonge jusqu'à x = 584 597 (pointe 477 166 ; 49°32,325′N 0°09,861′W), près de LHA (584 624 ; 475 420).
## 2. Le bord de la zone
- **Bord ouest (13/11)** : le méridien 0°00,000′ (tuiles 13/4096/2795 et 2796) **coupe le chenal dragué** de (596 557 ; 473 238) à (596 562 ; 473 561), soit 49°30,098′N à 49°30,273′N : 324 m, toute sa largeur. Sur 8 620 m de chenal à l'ouest de x = 600 000, 3 573 m sont dans la zone (3 323 au 13, 250 au 15), 5 047 m dehors ; 270,7 ha, dont 159,7 hors zone. Le chenal balisé est coupé sur 454 m.
- **Bord 15/13** : les tuiles de 15 ne s'arrêtent pas à x = 600 000 : la tuile 15/16388/11184 commence à x = 599 756–599 762 (0°02,632′E), 240 m à l'ouest du contour du maître. Le dragage la traverse de 472 343 à 472 667 (324 m) ; 7,8 ha de chenal à l'ouest de 600 000 sont au 15, hors maître.
## 3. Tuiles à ajouter (anneaux par `zone_fine` et `_portees`, règle 2 par `controle_ecart` : aucun manquement ; `tuiles.json`)
Avant : 15 : 128, 13 : 46, 11 : 11, 9 : 3.
- **A, dragué seul** (extrémité + 3,3 km vers l'ouest, tampon 150 m) : **+4 de 13**, 4093/2794, 4093/2795, 4094/2795, 4095/2795 ; 15 : 128, 13 : 50, 11 : 11, 9 : 3. Le bord coupe 0 m de dragage ; il passe à 4,7 km de l'extrémité vers l'ouest et à 1,0 km au Nord, en pleine eau ; il coupe encore le chenal balisé sur 711 m.
- **B, chenal balisé entier** (jusqu'à 584 597) : **+8 de 13** (4091-4094/2794, 4092-4095/2795) **et +2 de 11** (1022/698, 1022/699) ; 15 : 128, 13 : 54, 11 : 13, 9 : 3. Le bord ne coupe plus rien (0 m) ; 4 km de marge à l'ouest de la pointe. Défaut : A.
## 4. À dire à part
- Entre x = 600 000 et l'extrémité, le dragage est au niveau 13, pas de 10 m, fonds posés à plat à leur cote de 15,0 m (§ 7.5.1), jamais moyennés ; 3 573 m de chenal restent en pleine zone, 5 047 m à ajouter. Sondes lues le long du chenal : 13,7 à 15,1 m, donc 0 à 1,3 m de moins que la cote d'entretien.
- **Un maître devra couvrir cette partie**, sinon la recette de tuile ne connaît ni la limite ni les 15,0 m (« la base ignore les dragages », § 7.5.2) : un maître jointif de x = 591 000 à 600 000 (`DRGARE_A`, 9 bouées LH, feux, alignement, relevé de la carte), pour les fonds, la cellule `XX4LHAPP` et l'ECDIS. À ouvrir après la pyramide ; d'ici là fonds de base (écart ≤ 1,3 m). La bande 599 760–600 000 (au 15, hors maître) y entre.
## Douteux ou non trouvé
- **Limite Sud à x = 600 000** : 472 277 sur la carte au niveau 16 (et au 14), 472 166 au plan à 1 m (fiche), soit 111 m, avec la limite Nord et l'alignement à 4 m ; la limite Sud du plan passe par LH11 et LH13, celle du niveau 16 par LH5 et LH7. Non tranché.
- Extrémité : ligne LH3–LH4 déduite des tirets et des bouées, sans tiret de fermeture sur la carte ; numéro et échelle des cartes de la collection non lus.
- Bord à x = 596 516 (tâche) : je trouve 596 557 à 596 562 (méridien 0°).
## Questions pour ETDEL (défaut)
1. A ou B ? (A : le dragage entier, +4 de 13 ; B si le chenal balisé doit aussi être dans la zone.)
2. Limite Sud entre 598 500 et 600 000 : plan à 1 m ou carte au niveau 16 ? (Plan à l'est de 600 000 ; carte au niveau 16 à l'ouest, raccord à la bouée LH11, ESTIME.)
3. Un maître `le_havre_chenal` de x = 591 000 à 600 000 ? (Oui, après la pyramide.)
## Références
Utilisés : `.claude/agents/monde_s57.md` ; `CLAUDE.md` ; `docs/30_monde.md` (§ 7.4.2, 7.5.1, 7.5.2, À faire 0.29.0) ; `journal/monde_pyramide_pas.md` ; `journal/monde_pyramide_zone_embouchure.json` ; `config/zones/le_havre.toml` ; `outils/monde_3d/pyramide.py` ; `outils/monde_s57/carte_mbtiles.py` ; cartes SHOM d'ETDEL (`03-LaHeve-StValery`, `04-LeHavre-Caen`) ; SHOM Balisage (17/06/2026) et Réglementation - navigation (FAIRWY).
Utiles : `sources/telechargements/shom_raster_marine_le_havre_1m` ; Pub 191 et cartes du SHOM sur le chenal d'accès du Havre.
