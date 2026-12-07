<!-- ETDEL © 2026 — compte rendu : plages de manœuvre aux coins extrêmes -->
# Plages aux coins : compte rendu (19/11/2026)

16 fiches à plages (et non 17), dans `chantiers\plages`, non commité. Points au bordé, avant puis arrière (m) : x ; y ; yeux.

| Navire | Avant | Arrière | | Navire | Avant | Arrière |
|---|---|---|---|---|---|---|
| ferry_eflexer | 106,45 ; 0,73 ; 15,70 | −106,90 ; 12,64 ; 15,70 | | ferry_pride_of_kent | 89,82 ; 1,95 ; 10,79 | −86,91 ; 6,77 ; 10,79 |
| ferry_hiroshima | 51,75 ; 0,71 ; 9,05 | −53,65 ; 8,08 ; 8,50 | | peche_chalutier_20m | 8,98 ; 0,70 ; 3,89 | −9,42 ; 2,66 ; 3,31 |
| kvlcc2 | 166,40 ; 0,99 ; 13,70 | −166,20 ; 17,74 ; 13,70 | | peche_chalutier_use | 11,10 ; 0,73 ; 4,23 | −10,28 ; 2,39 ; 2,55 |
| peche_chalutier | 6,85 ; 1,52 ; 5,13 | −7,60 ; 2,78 ; 2,90 | | petrolier_panamax | 128,29 ; 0,71 ; 9,38 | −127,32 ; 5,12 ; 9,38 |
| ferry_barfleur | 78,51 ; 0,70 ; 10,92 | −76,38 ; 3,50 ; 10,92 | | petrolier_vlcc | 159,85 ; 1,66 ; 10,50 | −159,72 ; 3,74 ; 7,90 |
| conteneurs_blandine_delmas | 86,85 ; 1,32 ; 12,68 | −87,78 ; 12,22 ; 12,57 | | roulier_coraggio | 98,23 ; 0,85 ; 11,30 | −98,25 ; 13,22 ; 10,77 |
| conteneurs_cma_cgm_marco_polo | 195,82 ; 3,97 ; 17,66 | −197,26 ; 25,47 ; 17,40 | | transporteur_voitures_k | 92,23 ; 13,99 ; 26,19 | −97,92 ; 1,76 ; 26,18 |
| conteneurs_elance | 142,70 ; 3,24 ; 15,90 | −146,72 ; 10,22 ; 12,56 | | ferry_cote_d_opale | 105,30 ; 0,96 ; 10,43 | −104,02 ; 12,31 ; 16,10 |

- **Méthode.** Modèles reçus : lancers verticaux sur le LOD0 de `modele_importe.glb` (script hors dépôt), marche vers le bout sur le même pont (3 cm de pente au plus par pas de 5 cm) ; bord = première colonne libre depuis l'extérieur (pont, rien de +0,10 à +1,85 m), au cm ; bord le plus étroit des deux. Générés : `coque.gd` et pièces du registre, Godot sans fenêtre. Cartes et coupes vues navire par navire.
- **Choix.** Règle d'ETDEL (demi-largeur ≥ 1,0 m ; tableau à 0,3 m) ; ajouté (question 9) : yeux à 0,25 m au moins du modèle et au-dessus du pont, ce qui arrête l'avant d'Elance, Coraggio et K. Coin arrondi : début de l'arrondi (panamax). Ponts relus : Barfleur, Pride of Kent (9,09 m, non le toit à 15,19), Coraggio (9,07), VLCC (gaillard 8,80) ; CMA arrière : point en dedans des bittes. K arrière : rampe de quartier à tribord, point au tableau près de l'axe ; K avant : rebord de 2,5 m (questions 6 et 7). `x_plage_*` = point, sauf hiroshima avant (47,0 : tonture) et E-Flexer arrière (−97,0 : pavois arrière) ; chalutier : shelter +3 mm.
- **Phileas (à décider, rien codé).** `postes_vue.penche` : caméra penchée à moins de 0,2 m du modèle sur 6 points (question 8) ; `coherence_navires3d.gd` lit `..\Pytheas` en dur (contrôle fait par jonctions, retirées) et ne couvre pas les modèles reçus ; `vitrine.gd` cadre `coherence_bord_*` sur `x_plage_*` ; un point par bord demanderait le protocole.
- **Contrôles.** `coherence_navires3d` sur la copie : 14 679 vérifications, 0 défaut (y faux → 2 défauts, rétabli) ; 18 fiches lues (`pytheas.__file__` = copie) ; coque et pièces des générés identiques à `main` sauf chalutier (3 mm). Feux publiés changés : poupe Barfleur (10,72), poupe et mouillages Pride of Kent (11,5 ; 16,5 ; 12,0) : à la fusion, `importer_modele --fiches ferry_barfleur ferry_pride_of_kent`.
- **Non vérifié.** Aucune capture (`vitrine` exige une fenêtre) ; vue en cabine non essayée. Règle au § 8.6, questions 6 à 9 de `docs/40_navires.md`.
- Références — utilisés : `docs/40_navires.md` § 8.6 ; `docs/recherches/0151_plages_adresse.md` ; Phileas `socle\postes_vue.gd`, `navires3d\gabarits.gd`, `coque.gd`, `tests\coherence_navires3d.gd` ; `pytheas\serveur\feux_navire.py`. Utiles : `pytheas\outils\modele3d_gltf.py`, `modele3d_scene.py`.
