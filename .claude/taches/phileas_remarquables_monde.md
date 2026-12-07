Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `rendu3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md`, et les documents qu'elle cite ; dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md`, lis § 7.3.3, § 7.8.4 (« Remarquables »), § 7.9.3 et § 7.12.1, et l'en-tête de `D:\CLAUDE_CODE\_SIMU\chantiers\3D\outils\monde_3d\generer.py` (format de `mobilier.json`, lecture seule). Tu travailles pour l'agent principal, dans la copie `D:\CLAUDE_CODE\_SIMU\chantiers\monde_phileas` (dépôt Phileas, branche `chantier/monde`). Aucun commit, aucun push. Les fichiers `.import` modifiés de `addons/godot_ocean_waves` ne sont pas à toi : n'y touche pas.

## But
Phileas affiche les remarquables du monde (amers du Havre : églises, vigie, pylônes de l'alignement, silos…). Aujourd'hui `poste/vue3d/decor_tuiles.gd` garde les placements de `mobilier.json` sans rien dessiner, et les deux pylônes de l'alignement n'existent plus en fûts dans le monde aux amers.

## Contrat (monde livré par Monde, format 1)
- `tuiles/<niveau>/<i>_<j>/mobilier.json` : `{"format": 1, "placements": [...]}` ; un placement : `id_monde`, `modele`, `fichier` (chemin du `.glb` depuis la racine du monde : `remarquables/<modèle>.glb`), `position` [Est, Nord] en mètres depuis le coin sud-ouest de la tuile, `rotation_deg` (cap grille vers lequel regarde la façade du modèle, son −Z ; dans Godot `rotation.y = −rotation_deg`), `reference_cote` (« sol »), `cote` (pied du modèle, mètres au-dessus du niveau moyen), `collision`, `radar`, `epouse_terrain`.
- Le modèle a son origine au pied, à l'aplomb du point ; il porte ses propres images dessinées et un nœud « collision-colonly » à ne pas afficher (aucune physique dans Phileas).
- Un même modèle peut avoir plusieurs placements (`colonne_champignon_port` : trois) : chargé une fois.
- Les `.glb` se demandent au serveur comme fichiers secondaires. Pytheas les publie déjà dans le chantier `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde` (fait par l'agent principal : préfixe `remarquables/` ajouté à `PREFIXES_SECONDAIRES` de `pytheas/commun/protocole.py` et `zone.py`) : fais le pendant dans `reseau/protocole.gd`. **Tu ne modifies pas Pytheas.**

## À faire
1. Poser les placements : à la réception d'une tuile, chaque placement devient une instance de son modèle, à sa position, à sa cote et à son cap, retirée avec la tuile. Les images du modèle sont gardées ; il suit la courbure de la Terre, la marée et la nuit comme le reste du décor. Sers-toi de ce que `poste/vue3d/decor_balisage.gd` fait déjà pour les modèles de la banque plutôt que d'écrire un second chargeur.
2. Contrôles sans fenêtre (étends `outils/verifier_tuiles_monde.gd` et `outils/verifier_monde_reseau.gd`) : chaque placement du monde est dans l'arbre, à 5 cm de sa position, à sa cote, à son cap ; une instance par placement ; aucun nœud « colonly » affiché ; au moins une image gardée sur un modèle qui en porte (`vigie_le_havre`) ; rien ne reste après le retrait de la tuile.
3. Essai de bout en bout par le réseau, sans fenêtre : serveur Pytheas du chantier `geo_monde` et poste Phileas, comme le fait déjà `verifier_monde_reseau`.
4. Dis, sans rien changer : ce que devient aujourd'hui un `.glb` de tuile qui porte ses propres images (le bâti arrivera ainsi, un `bati.glb` par tuile avec quelques images répétées partagées par style) : images gardées ou matériaux remplacés ? Et comment se lance la mesure de cadence (`--mesure-ips`) pour une vue et pour trois écrans.

## Monde d'essai
Copie figée du monde aux amers (version `4adf33301dfb`, 12 placements, 10 modèles) : `C:\Users\Etienne\AppData\Local\Temp\claude\3148a620a0928fbc\989c07e0-c1d9-479e-9940-accd38c59b95\scratchpad\monde_amers_4adf\` (lecture seule). **Ne touche pas à `chantiers\geo_monde\monde\le_havre`** : c'est le monde qu'ETDEL essaie. Pour l'essai par le réseau, pose une copie du monde d'essai dans un autre dossier de zone de `chantiers\geo_monde\monde\` et retire-la à la fin ; si le serveur ne l'accepte pas sous un autre nom, dis-le et tiens-t'en au contrôle sur dossier local.

## Règles
**Aucune fenêtre sur l'écran d'ETDEL** : Godot seulement en `--headless` ; pas de capture, pas de mesure de cadence (l'agent principal les fera en prévenant ETDEL). Python calcule, Godot affiche : aucune physique. Repère : X = Est, Y = haut, −Z = Nord, conversion écrite une seule fois (`socle/repere.gd`). En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible.

## Compte rendu, 30 lignes au plus
Ce qui a changé, fichier par fichier ; la sortie réelle des contrôles et de l'essai par le réseau ; les réponses du point 4 ; ce qui est douteux ou non vérifié (tout ce qui ne se voit qu'à l'écran) ; ce qui doit entrer dans les consignes. Écris-le aussi dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\phileas_remarquables_monde.md`, terminé par ses références (documents utilisés, puis documents utiles).
