<!-- ETDEL © 2026 — compte rendu de la tâche phileas_monde_tuiles (agent rendu3d) -->
# Vue 3D de Phileas sur le monde `manche` en tuiles à jour (22/11/2026)
Copie `chantiers\pyramide_phileas`, branche `chantier/pyramide`, commit **3db3078** (identité theptitprince, sans mention de l'outil, non poussé, non fusionné). Monde lu : `chantiers\pyramide\monde\manche` (1c1ef0a3d43e), lecture seule ; aucun serveur lancé dans `chantiers\pyramide`.

## Correction
- `poste/vue3d/decor_tuiles.gd` l.209 : `fichiers.has("terrain.glb")` au lieu de `fichiers[0]` ; l.213-215 : les autres .glb sont tous ceux qui ne sont pas `terrain.glb` (avant : `slice(1)`, qui perdait un fichier ou relisait le terrain si l'ordre changeait). l.896 : commentaire `shortcut:` sur `MASQUES_MAX`, code inchangé.
- Format 2 relu (niveaux, ordre, champs) : rien d'autre de fragile. Clés par z/x/y, rayons et retraits lus avec `.get`, placements complets (`reference_cote` n'est que la provenance d'une cote déjà résolue). `MASQUES_MAX` = 16 : au plus 16 descendantes en régime sur cet index (13/4099/2797). Le vérificateur passe au-dessus de 16 sous 11/1024/699, mais seulement au milieu des retraits d'un même choix (la mère est retirée avant ses filles), sans aucune image entre deux retraits : sans effet.
- `outils/verifier_tuiles_monde.gd` : l.310, même test ; l.409-438, passage par **toutes** les tuiles à terrain (navire au centre de chacune) ; l.299, mémoire au départ. l.443 : contrôle de retrait fait hors de l'emprise + 80 km. À 100 km au Nord du départ, il ne vaut plus : la tuile 9/256/173 monte jusqu'à n 562 km.

## Vérificateur (sans écran, code 0, aucune erreur ni avertissement dans la sortie)
- Départ (chenal du Havre) : tuiles { 9: 4, 11: 20, 13: 16, 15: 16 }, 155 placements sur 155, chargés en 14,8 s ; écart à coins[0] nul ; masques justes pour 52 tuiles ; débord des coins { 9: 194, 11: 49, 13: 9,2, 15: 4,8 } m (admis) ; mémoire statique 410 Mo.
- **Toutes les tuiles : 156 tuiles à terrain chargées sur 156 en 38,6 s** (31 sans `terrain.glb` ignorées). Mémoire statique au plus 1 189 Mo : c'est un majorant, car sans image entre deux pas les tuiles retirées ne sont pas libérées. Hors de l'emprise : 0 tuile, 72 placements « toujours » gardés.
- `le_havre` et `port_2000` (format 1) : conformes, code 0.
- **Nouvelle tuile au lancement suivant.** L'index est lu au lancement et aucune tuile n'est nommée dans le code. Deux limites seulement : `MASQUES_MAX` (16 descendantes) et le point de départ fixe du vérificateur.

## Le Havre et Port 2000 (`D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\`, planche `00_planche_comparative.png` en tête)
**Méthode.** Les captures viennent du lancement réel : serveur `Pytheas` (main) sur les ports 47320/47321, scénarios arrêtés tirés des maquettes, 21/06 à 11 h Z ; Phileas en vue3d, Forward+, fenêtre 1600 × 900. L'ancien découpage est celui que sert le réseau. Le monde `manche` est lu ensuite dans la même session (`charger_monde_local`) : même pose, même heure, mêmes regards. Fichiers : `pN_<point>_<ancien|manche>_<regard>.png`, 19 paires.
**Limite de la comparaison.** Teinte des fonds, abri et feux de zone restent ceux de `le_havre` ou de `port_2000`, même dans les captures `manche` ; au-delà de leur emprise, la mer est la mer générique.
- **Points de vue** (Lambert, cap grille) :
  - p1 chenal d'accès 1 km avant les musoirs (602 157, 471 803, 104°), dans la tuile d'eau 15/16390/11185 ;
  - p2 avant-port, 450 m après la passe (603 564, 471 452, 104°) ;
  - p3 Port 2000, 650 m avant l'entrée (603 900, 469 875, 131,6°) ;
  - p4 darse de Port 2000 devant le quai du Havre (606 672, 468 653, 101°) ;
  - p5 bassin du Pacifique, cap sur la darse de l'Océan (608 985, 470 121, 110,7°).
- **Défaut de Monde à rapporter : la darse de l'Océan est en terre.** Le bassin (OSM way 87825470, 57,5 ha, centre 610 119, 469 691) est hors de la zone `port_2000` ; il est vu depuis l'eau navigable la plus proche. Contrairement à `docs/30_monde.md` l.861 (« tuiles de 15 sans maître, le 13 y répond »), il est couvert par des tuiles de 15 à terrain : 16400/11187 et 11188 (`port_2000`, `base`). Dans leurs grilles comme dans celles du 13 (4100/2796 et 2797), toute maille du bassin vaut **+3,17 m NM** au moins (médiane 3,17, juste au-dessus de PM95 = 3,15) : aucune eau, la darse est une plaine sèche. La bande sombre de `p5_darse_ocean_manche_avant_jumelles.png` n'est pas de l'eau de la darse (origine non établie). Dans l'ancien découpage, la mer générique occupe la place.
- **Les 20 tuiles de 15 sans `terrain.glb`** (et 7 de 13, 3 de 11, 1 de 9) sont toutes de vraies tuiles d'eau : chaque maille de leur `altitude.bin` est à −4,94 m NM au plus (16395/11190), sous la PBMA (−4,66 m NM). La vue montre la mer, sans trou, sur la mère de 13. Le bord terre/eau (bande de 6 m) n'est pas lisible à 75° de champ ; ce sont les grilles qui le prouvent. Sur ces 20 tuiles, aucun manque de Monde.
- **Écarts du nouveau monde** : il ajoute ce que l'ancien découpage coupait : cap de la Hève et Sainte-Adresse (p1, p2 arrière), ville haute, cheminées EDF, rive Sud de l'estuaire (p3), pont de Normandie (p5). Ports et quais identiques à l'œil (p2, p4). Une bande blanche dentelée apparaît sur les terres lointaines derrière Port 2000 (p2 avant, à droite) ; c'est peut-être la couleur de falaise du terrain grossier, non localisée.
- **Mesures** (vue3d) : 55 à 60 images/s (synchronisation verticale) ; 3,4 à 5,7 M primitives contre 0,45 à 0,94 M ; mémoire vidéo 695 à 925 Mo contre 362 à 506 Mo. Monde chargé en 12,1 à 16,3 s.

## Non vérifié
- Chargement par le réseau (manifeste servi par Pytheas) : tâche suivante. Ici, `manche` est lu sur ce PC.
- Navire immobile : à-coups des changements d'anneau en route non mesurés. Nuit et rendu compatibilité non regardés.
- Monde en maquette grise : le scintillement possible dans la bande de recouvrement 15/13 n'a pas été cherché. Scripts d'essai (scratchpad `phileas_tuiles\`) : `capturer.gd`, `capturer_point.ps1`, `scenarios.py`, `points.py`, `planche.py`.

## Références
### Documents utilisés
- `.claude/taches/phileas_monde_tuiles.md`, `.claude/taches/journal/phileas_monde_pyramide.md`, `CLAUDE.md` ; `docs/30_monde.md` (index au format 2, grilles, l.861 tuiles sans maître) ; `docs/50_postes.md` § 11.2.
- `.claude/taches/journal/monde_pyramide_zone_embouchure.json` (tuiles de la darse de l'Océan) ; cartes `rendu_s57` de `le_havre` et `port_2000` (DRGARE) ; OSM (extrait Overpass de Monde) ; scénarios `le_havre_eflexer_maquette.toml`, `port_2000_eflexer_maquette.toml`.
### Documents utiles
- Khronos, glTF 2.0 ; documentation Godot 4 (SceneTree, `--script`, moniteurs de performance) ; OSM Wiki, « Slippy map tilenames ».
