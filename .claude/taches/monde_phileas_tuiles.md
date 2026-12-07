Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `rendu3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md`, et les documents qu'elle cite. Tu travailles pour l'agent principal, sur **Phileas**, dans sa copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\monde_phileas` (branche `chantier/monde`) : tu n'écris que là, dans ton périmètre (`poste/vue3d/`), plus un script de contrôle dans `outils/`.

## But
Le projet Monde produit le décor au **contrat du monde** (`docs/30_monde.md`, § 7.12.1, § 7.5.2, § 7.3.3) : des tuiles de 1 km en Lambert Manche. Un premier monde réel existe, la maquette grise du port d'essai : `D:\CLAUDE_CODE\_SIMU\chantiers\3D\build\godot\` (lecture seule ; vues de contrôle dans `...\chantiers\3D\build\apercus\essai\`). La vue 3D de Phileas doit savoir **charger ces tuiles depuis un dossier local**. La partie réseau (message `zone`, fichiers publiés par le serveur) s'écrit en ce moment côté Pytheas : prépare l'entrée, ne l'invente pas.

## Format des tuiles
- `monde.json` : `emprise` {`x_min`, `x_max`, `y_min`, `y_max`} en mètres Lambert Manche, `niveaux` {`zh`, `pm95`} en mètres par rapport au niveau moyen, `tuiles` {`index`, `niveaux_m`}. Tous les JSON portent `"format": 1`.
- `tuiles/index.json` : {`niveaux`: {"1000": [{`i`, `j`, `dossier` ("1000/<i>_<j>", relatif à `tuiles/`), `source`, `fichiers`, `version`}]}} ; seules les tuiles qui ont une 3D y figurent ; coin sud-ouest d'une tuile en (i·1000, j·1000).
- Par tuile : `terrain.glb` (un nœud `terrain`, matériaux `terrain_emerge` et `fond`) ; `ouvrages.glb` s'il y en a (un nœud par ouvrage nommé par son `id_monde`, avec un enfant `<id_monde>-colonly` qui partage le maillage : collision simplifiée, que `GLTFDocument` n'interprète pas en cours de partie) ; `mobilier.json` s'il y en a ({`placements`: [{`id_monde`, `modele`, `position` [x Est, y Nord] depuis le coin sud-ouest, `rotation_deg` (cap grille, `rotation.y = −radians`), `reference_cote` (`absolue` ou `sol`), `cote`, `collision`, `radar`, `epouse_terrain`}]}) ; `altitude.bin` et `altitude.json` (float32, lignes du Sud vers le Nord, valeur au centre de maille).
- Repère de chaque `.glb` : X = Est, Y = haut en mètres au-dessus du **niveau moyen**, −Z = Nord, depuis le coin sud-ouest (X de 0 à 1000, Z de −1000 à 0). Aucune texture : maquette grise.

## À livrer
1. Le chargement de ces tuiles dans la vue 3D, en réemployant ce qui existe (`decor_tuiles.gd` charge déjà des tuiles glTF selon la position du navire, hors de l'image ; `decor_zone.gd`, `decor_objets.gd`, shaders, courbure) plutôt qu'en le doublant. Chaque tuile posée à sa place par rapport à l'origine flottante : les coordonnées Lambert dépassent 100 km, la soustraction de l'origine se fait en double avant toute conversion en `Vector3`. Les nœuds `-colonly` deviennent des collisions ou sont masqués, jamais affichés. Les placements de `mobilier.json` sont lus et gardés ; la banque de modèles n'existe pas encore : un repère discret ou rien, sans planter.
2. Le niveau de l'eau : le zéro des tuiles est le niveau moyen, pas le zéro hydrographique de l'ancien décor ; dis comment la mer et la marée s'y raccordent, et fais le strict nécessaire.
3. Un contrôle sans affichage, `outils/verifier_tuiles_monde.gd`, lancé par `"%GODOT_PYTHEAS%" --headless --path D:\CLAUDE_CODE\_SIMU\chantiers\monde_phileas --script res://outils/verifier_tuiles_monde.gd -- <dossier du monde>` : les 9 tuiles de l'index chargées, chacune à sa place (boîte englobante dans son carré, par rapport à l'emprise), les 17 ouvrages retrouvés par leur `id_monde`, aucun `-colonly` visible ; code de sortie 0 ou 1.
4. Ce qu'il faudra pour brancher la partie réseau, sans l'écrire.

## Outils et règles
- Godot 4.7.2 : `C:\Users\Etienne\AppData\Local\Programs\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe`, **toujours `--headless`** : aucune fenêtre sur l'écran d'ETDEL. L'import de la copie de travail est fait. `socle/geo.gd` a le Lambert Manche (`geo_vers_monde`, `monde_vers_geo`, `convergence_monde`) : tu l'emploies sans le modifier.
- Python calcule, Godot affiche : aucune physique dans Phileas.
- En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement ; le moins de code possible, dans le style des fichiers voisins. **Aucun commit.** Ne touche pas à `docs/` ni à `socle/`, `reseau/`, `project.godot` : dis ce qui devrait y changer. Laisse les `.glsl.import` que l'import marque modifiés.

## Compte rendu, 40 lignes au plus
Ce que tu as écrit et où ça se branche ; la commande du contrôle et sa sortie réelle ; le raccord du niveau de l'eau ; ce qu'il faut côté réseau ; ce que tu n'as pas vérifié.
