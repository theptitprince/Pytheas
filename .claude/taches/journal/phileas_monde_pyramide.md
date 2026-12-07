<!-- ETDEL © 2026 — compte rendu de la tâche phileas_monde_pyramide (agent rendu3d) -->
# Vue 3D de Phileas sur le monde `manche` en pyramide (tâche 11 du contrat, 17/11/2026)
Copie `chantiers\pyramide_phileas` (branche `chantier/pyramide`, 24b2da3), aucun commit. Touchés : `poste/vue3d/decor_tuiles.gd`, `outils/verifier_tuiles_monde.gd`, et **`poste/vue3d/tuiles.gdshader`** (11 lignes) : le masque d'aujourd'hui ne sait faire qu'une grille de carrés alignés ; les tuiles z/x/y sont des quadrilatères tournés d'environ 1,1° en Lambert, il faut un test par bords dans le shader.

## Fonctions changées (`decor_tuiles.gd`)
- `charger_monde` : index au format 2 → `_charger_pyramide` ; le format 1 reste sur le code d'avant (seule la constante `HORIZON_MONDE` devient `RAYON_LOINTAIN`, même valeur, 40 km).
- `_charger_pyramide` (nouvelle) : une entrée par tuile à `terrain.glb`, dossier tiré de z/x/y, origine `coins[0]`, quadrilatère relatif (en double), retrait par bord, placements gardés. `altitude.*` jamais demandés.
- `charger_index` : clé `z_x_y` si l'entrée en porte une. `vider` : remet à zéro les placements.
- `mettre_a_jour` : distance au quadrilatère (`distance_quadrilatere`, nouvelle), rayons 3/10/40 km par niveau (`RAYONS_NIVEAUX`), même hystérésis de 150 m ; les plus proches d'abord, à égalité la plus grossière ; une ligne « PHILEAS décor : … chargés en x s » au premier chargement.
- `_choisir_placements`, `_placer_placement` (nouvelles) : anneaux `toujours`/`moyen` 10 km/`proche` 3 km, posés à x, y absolus, `cote`, `rotation_deg` (même convention que `_poser`), sous un nœud « Placements ».
- `_gabarit` (nouvelle, sortie de `_poser`, qui l'appelle) : modèle lu une fois.
- `_masquer` (nouvelle) : chaque tuile affichée écarte ses fragments sous ses descendantes affichées les plus proches (filiation par z/x/y, aucune projection) ; appelée à chaque tuile posée ou retirée. `_retirer` l'appelle au lieu de `_marquer` en pyramide.
- `sous_tuile` : teste les quadrilatères affichés. `_recolter` : nœud nommé `z_x_y`.

## Raccord entre niveaux (choix)
Masque rentré **seulement sur les bords sans voisine du même niveau** dans l'index (entre deux 15 voisines, le terrain est cousu : rentrer y ferait réapparaître le 13 sur 2 × 5 m). Retrait **1,2 maille** (6 m au 15, 12 au 13, 60 au 11), `# ESTIME` : mesuré sur `build\monde` (script `bande.py`, shapely, 4 424 points de bord au 15, 1 755 au 13) : bande non couverte médiane 2,45 m, 95 % 4,80 m, **max 5,15 m** au 15 ; médiane 5,20, max 10,40 m au 13. Une maille juste laissait 44 et 22 points au-delà (jour de 0,15 à 0,4 m) ; à 1,2 maille : 0.
Ce qui reste : un **recouvrement** de 0 à 6 m (12 au 13) où les deux niveaux sont dessinés ; marche médiane 0 (compte rendu tuiles 3D), donc scintillement possible sur une bande de quelques mètres à plus de 500 m : **non vu** sur les captures (maquette grise sans image, qui le cacherait aussi). Constaté : le terrain de Monde **déborde** de ses `coins` jusqu'à une maille (4,8 m au 15, 9,2 au 13, 48 au 11) sur les bords est et nord.

## Contrôles (sortie réelle)
```
verifier_tuiles_monde : pyramide, navire en n 471802.58 e 602157.03 ; tuiles affichées par niveau { 9: 2, 11: 7, 13: 16, 15: 16 } en 10.2 s ; écart à coins[0] 0.000000 m ; débord hors de la boîte des coins par niveau { 9: 0.0, 11: 48.09, 13: 9.21, 15: 4.84 } m
verifier_tuiles_monde : affichées hors de leur rayon ou absentes dedans : [] ; nœuds introuvables : []
verifier_tuiles_monde : masques sous la mère affichée justes pour 39 tuiles, faux : [] ; conforme
verifier_tuiles_monde : placements posés 67 sur 67 attendus dans leur anneau (67 dans l'index), écart maximal 0.0000 m et 0.0000° ; conforme
verifier_tuiles_monde : navire à 100 km : 0 tuiles tenues, 1 nœuds affichés sous la racine (Placements), 22 placements gardés pour 22 « toujours » ; conforme
```
(code 0 ; écart à coins[0] au-delà du float32 de la position ; débord admis : une maille + flèche.) `le_havre` (format 1) : sortie **identique au caractère près** à celle d'avant la modification (10 tuiles, 87 ouvrages, 32 placements, conforme), code 0.

## Lancement réel et mesures (RTX 3050, rendu compatibilité, fenêtre 1600 × 900)
Serveur du chantier sur `manche_eflexer_maquette`, poste en `vue3d` : décor, balisage, amers, bâti affichés ; aucune erreur ni avertissement de Godot (seule ligne : « option inconnue : --monde », existante). Au départ : tuiles { 9: 2, 11: 7, 13: 16, 15: 16 }, **67 placements**, chargés en **5,6 à 6,0 s** ; **190–205 images/s** (minimum 173 sur une seconde), 1,64 M triangles, mémoire vidéo 102 Mo, mémoire du processus ≈ 470 Mo (crête 488).
**Le décor n'est pas venu par le réseau** : le serveur envoie `tuiles/index.json` (83 201 octets, réécrit par Monde à 20 h 20) mais `manifeste.json` (20 h 05) porte encore 61 785 octets et un autre SHA-256 : le poste refuse le fichier. Lancement fait avec `--monde=<build\monde>` (monde lu sur ce PC, même code de chargement). À refaire par le réseau quand Monde aura réécrit son manifeste.

## Captures (`D:\CLAUDE_CODE\_SIMU\captures\monde_pyramide\`)
- `01_passerelle_depart.png` : vers le port, digues, feux de musoirs, ville et Saint-Joseph ; rien de faux vu.
- `02_vers_large.png` (aileron tribord, vers l'arrière) : mer et horizon, sillage ; rien à terre de ce côté.
- `03_bord_15_13.png` (jumelles, 005°, ≈ 1,8 km) : falaise de Sainte-Adresse, aucun jour ni marche visible.
- `04_bord_13_11.png` (jumelles, 030°, ≈ 4,8 km) : crête ; un petit cran sur la ligne de crête vers 025°, peut-être la marche 13/11, non localisé.
- `05_bati.png` : front de mer et bâti posés, aucun objet en l'air vu.
- `06_amer_au_loin.png` (jumelles, 105°, 5,2 km) : cheminées EDF, vigie, silos, bâti ; posés au sol.
Terrain blanchâtre partout : maquette grise sans image du sol (gris 0,55 éclairé), pas un défaut de la vue.

## Commandes (depuis les deux chantiers)
- Serveur, `chantiers\pyramide` : `set PYTHONPATH=<scratchpad>\monde_pyramide` puis `..\..\Pytheas\.venv\Scripts\python.exe -m lancer_manche --scenario pytheas\banc_essais\scenarios\manche_eflexer_maquette.toml --sans-journaux --sans-nmea` (greffon `monde_manche.py`, compte rendu pytheas_monde_pyramide).
- Poste, `chantiers\pyramide_phileas` : `godot --path . -- --serveur 127.0.0.1 --port-tcp 47300 --role vue3d --passerelle` ; tant que le manifeste est périmé, ajouter `--monde=D:/CLAUDE_CODE/_SIMU/chantiers/3D/build/monde`.
- Contrôle : `godot --headless --path . --script res://outils/verifier_tuiles_monde.gd -- <dossier du monde>`.

## Douteux ou non vérifié
- Chargement par le réseau non éprouvé (manifeste périmé, ci-dessus). Navire immobile au départ : changements d'anneau en route et à-coups non mesurés ; les modèles des placements se lisent dans le fil principal (shortcut existant ; 43 bâtis de 0,5 Mo en moyenne).
- Bâti collé rendu par `remarquable.gdshader` : pas de fenêtres éclairées la nuit (elles l'étaient à l'ancien découpage si le bâti portait `murs_*`) ; nuit non regardée.
- Scintillement dans la bande de recouvrement et marche : non vus mais pas cherchés de près (maquette grise). `MASQUES_MAX` = 16 : un chargement transitoire avec plus de 16 descendantes sans mère écarte les premières seulement.
- Champ `--champ 15` sans effet en timonerie (07° seul pris : jumelles) : non cherché.
- Niveau 16 : aucun dans l'index ; rayon 3 km et retrait de 6 m pris sans essai.

## Références
### Documents utilisés
- `.claude/taches/phileas_monde_pyramide.md`, `.claude/agents/rendu3d.md`, `CLAUDE.md` ; `docs/30_monde.md` § 7.3.3, 7.5, 7.12.1 ; `docs/50_postes.md` § 11.2.
- Journaux `monde_pyramide_contrat.md` (points 2, 5, 6), `monde_pyramide_tuiles_3d.md`, `monde_pyramide_placements_bati.md`, `pytheas_monde_pyramide.md`.
- Phileas : `decor_tuiles.gd`, `tuiles.gdshader`, `passerelle_3d.gd`, `client_pytheas.gd`, `arguments.gd`, `socle/repere.gd` ; `chantiers\3D\build\monde` (lecture).
### Documents utiles
- Khronos, glTF 2.0 ; documentation Godot 4, tableaux de uniforms des shaders ; OSM Wiki, « Slippy map tilenames ».
