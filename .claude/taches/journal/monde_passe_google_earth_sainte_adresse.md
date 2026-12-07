<!-- ETDEL © 2026 — compte rendu de la tâche monde_passe_google_earth, secteur sainte_adresse (agent monde_recette) -->
# Passe Google Earth, secteur Sainte-Adresse (cap de la Hève → plage du Havre, avant-port exclu), 19/11/2026 : chantier 3D en lecture, monde 930221bf845e ; rien corrigé, rien commité
**Points de vue** (œil 25 m, 20° puis 8° de champ vertical, mêmes caps des deux côtés) : 1 large de la Hève 49,5040 N 0,0420 E ; 2 large de Sainte-Adresse 49,5010 N 0,0640 E ; 3 chenal à 2 milles 49,4790 N 0,0500 E (monde seul) ; 4 devant la plage 49,4905 N 0,0830 E ; 5 approche de la passe 49,4855 N 0,0871 E. Panoramas de `captures\monde_urbanisme_panoramas\` absents : rendu du monde par Blender (scripts au scratchpad `pge\`). Google Earth regardé dans un onglet à moi, fermé ; aucune image enregistrée de lui.
**Tableau** : `monde_passe_google_earth_sainte_adresse.csv`, 563 lignes = 15 écarts vus à la comparaison + 548 par règle du LiDAR HD (monde : toits construits échantillonnés au mètre sous l'emprise, modèles posés compris ; seuils ESTIME en tête de `pge\classer.py` : 3 m, sol à 1 m, arbres si MNS p95 − p10 > 6 m). Distance à l'eau : à la maille du monde sous le ZH.
**Par classe** (vue / LiDAR) : en trop 1 / 14 ; hauteur fausse 0 / 201 (8 à moins de 300 m de l'eau, 93 à 300-600 m) ; toit faux 2 / 333 (28 ; 178) ; teinte ou matériau faux 7 / — ; silhouette marquante oubliée 3 ; sol, quai ou relief faux 2 ; manquant 0 ; modèle mal proportionné 0. Toits en pointes : 19 (tâche monde_toits_pointes).
**Par endroit** : cap 36 (en trop 2, hauteur 10, toit 20, silhouettes 3, falaise 1) ; Sainte-Adresse 181 (hauteur 38, toit 139, teinte 2, en trop 1, végétation 1) ; plage et boulevard 346 (hauteur 153, toit 176, en trop 12, teinte 5).
**Causes** :
- Source, matériau des murs des fichiers fonciers (structure, non parement) : 62 % du bâti vu en brique rouge, alors que les façades sont surtout enduites claires à toits d'ardoise ; même cause pour l'immeuble blanc à gradins LHV-BUISGL-8454, rendu en brique, et pour 4 bâtiments blancs construits en brique ou en bac gris (15438, 1469, 1454, 8436).
- Source BD TOPO, en trop : 10 cabines de plage (0027-0033, 8456-8461, 8651) que le LiDAR ne voit pas (saisonnières ou démontées, probable). Exclusion par la fiche.
- Faîtage de la BD TOPO sur un bâtiment non enrichi : 101 hauteurs fausses.
- Outils : `bati_enrichi.py`, 93 toits loin du MNS ; `bati.py`, 248 toits plats là où le LiDAR voit des pans et 85 formes fausses, dont les gradins de 8454 ; réservoir enterré LHV-SILTNK-0058 construit en disque blanc de 1 430 m² ; `sol.py` dessine la falaise de la Hève en pente verte lisse (niveau 13, pas de 10 m).
- Fiche ou exclusion : phare, tour radar et pylône de la Hève absents (non repris, étape 6) ; positions au LiDAR HD, identité probable.
- Modèle de la bibliothèque : Dufayel plat et à moitié crème, au lieu d'une mansarde d'ardoise et d'une façade blanche (à juger par ETDEL). 7 hauteurs sous les modèles Perret et Saint-Vincent-de-Paul.
- Monde sans arbres : le coteau boisé de Sainte-Adresse montre tout son bâti.
**Images** : `captures\monde_passe_google_earth\sainte_adresse\` : 24 vues du monde annotées (grand cercle nommé : vue comparée ; petit : règle LiDAR, occultés compris) et 5 planches `00_planche_<point>.png`.
**Modèles propres proposés** (coût ESTIME, à l'aune des huit de l'horizon, environ 300 triangles et 25 ko pour Docks Vauban, 60 triangles et 7 ko pour la Cloche) :
1. LHV-BUISGL-8454, 49,4901 N 0,0980 E. Immeuble blanc à gradins courbes au pied de la digue Nord, premier plan de l'entrée du port. 2 528 m², sommet 27,9 m NM au LiDAR, à 53 m de l'eau. Environ 300 triangles, un huitième de la tâche des huit.
2. Phare (49,5124 N 0,0693 E, 30 m), tour radar (49,5095 N 0,0708 E, 42 m) et pylône (49,5113 N 0,0689 E, 41 m) de la Hève. Amers connus des marins, au sommet d'une falaise de 95 m, à 280-460 m de l'eau. Si la bibliothèque d'ETDEL les a, seulement la pose ; sinon trois modèles simples, environ 60-150 triangles chacun.
3. Dufayel (LHV-BUISGL-8593) : reprise du toit et de la teinte d'un modèle existant, à décider par ETDEL.
- Non proposés comme modèles : les pavillons de plage (gabarit par la fiche) et le réservoir (exclusion ou forme enterrée).
- Total : un modèle neuf, trois petits ou leur pose, une reprise, soit environ un tiers de la tâche des huit.
**Douteux** :
- Les règles du LiDAR ne sont pas vérifiées une à une : arbres sur les toits, cheminées.
- Une bande sans LiDAR vers 49,4975 N : ces bâtiments ne sont pas jugés.
- Mât noir et blanc de la digue Nord et tour de l'hôtel de ville sombre : hors secteur, non portés au tableau.
**Références** — Utilisés : la tâche ; `docs/30_monde.md` § 7.8.4 et question 36 ; journaux `monde_bati_niveaux`, `monde_urbanisme_visible_le_havre`, `monde_modeles_horizon`, `monde_lidar_sainte_adresse`, `monde_toits_pointes`. IGN LiDAR HD et BD TOPO (LO 2.0). Google Earth, regardé seulement. Utiles : `outils/monde_recette/recette.py` ; Cerema, fiche DMATGM.
