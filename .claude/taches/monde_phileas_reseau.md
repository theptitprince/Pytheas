Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `interface` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\interface.md`, et les documents qu'elle cite. Tu travailles pour l'agent principal, sur **Phileas**, dans sa copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\monde_phileas` (branche `chantier/monde`) : tu n'écris que là. Pour cette tâche tu peux aussi toucher, au strict nécessaire, le point d'appel de la vue 3D (`poste/passerelle_3d.gd`, `poste/vue3d/`), qui est le périmètre de `rendu3d`.

## But
Dernier maillon du **premier monde simulable** : qu'un poste Phileas connecté à un serveur Pytheas qui sert une zone livrée par le projet Monde reçoive cette zone, place le navire dans le plan du monde (Lambert Manche) et affiche les tuiles 3D. Côté serveur, c'est fait et commité dans `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde` (lecture seule pour toi) ; côté vue 3D, le chargement des tuiles depuis un dossier local est fait (`Passerelle3D.charger_monde(monde, index, dossier)`, `charger_monde_local`, option `--monde=`). Il manque le miroir du protocole et le branchement.

## Ce que le serveur envoie maintenant (référence : `chantiers\geo_monde\pytheas\commun\PROTOCOLE_RESEAU.md`, `protocole.py`, trames de `exemples_protocole\`, dont `zone_monde.json` et `invalides\zone_plan_sans_proj.json`)
- Message `zone` : champ facultatif `plan`, `{nom, proj}` ou `null`. Absent ou `null` : plan local centré sur `centre`, comme avant. Avec un plan : n = y et e = x du Lambert Manche ; `centre` est le centre de l'emprise ; `terres` est vide ; `balises[].nom` est l'`id_monde` ; `paquet.chemin` est le dossier de la zone.
- Fichiers publiés par rôle : `monde` (`monde.json`), `balisage` (`balisage.json`), `tuiles` (`tuiles/index.json`) ; le préfixe secondaire `tuiles/` s'ajoute aux fichiers demandés à la volée (chaque `.glb` de tuile), avec taille et SHA-256 dans le paquet.
- Les cinq trames `zone_*.json` existantes ont gagné `"plan": null` dans leur forme relue.

## À livrer
1. Le miroir du protocole dans `reseau/` : champ `plan`, rôles et préfixe, validation identique à celle de Python ; toutes les trames d'exemple du serveur relues à l'identique, les invalides refusées (le jeu de trames se lit dans `chantiers\geo_monde\pytheas\commun\exemples_protocole\`, sans le copier si le projet le lit déjà ailleurs : dis comment Phileas y accède).
2. Le plan du monde côté poste : quand la zone a un plan, toutes les conversions du poste (position du navire, latitude et longitude affichées, cap vrai et cap grille, carte) passent par le Lambert Manche de `socle/geo.gd` (`geo_vers_monde`, `monde_vers_geo`, `convergence_monde`, déjà écrits et contrôlés) au lieu de la projection locale centrée sur `centre`. Les coordonnées dépassent 100 km : toute soustraction d'origine se fait en double avant une conversion en `Vector2` ou `Vector3`.
3. Le branchement de la vue 3D : à la réception d'une zone au contrat, le poste obtient `monde.json` et `tuiles/index.json` (lecture directe du dossier sur le PC du serveur, demande au serveur sinon, par le circuit existant des fichiers de paquet), appelle `Passerelle3D.charger_monde(...)`, et les tuiles demandent leurs fichiers avec la taille et le SHA-256 du paquet. L'ancien décor de zone (`decor_zone.gd`) ne dessine rien par-dessus un monde.
4. Un essai de bout en bout **sans affichage** : lance le serveur de `chantiers\geo_monde` sur la zone livrée (`.venv\Scripts\python.exe -m pytheas.serveur --scenario pytheas\banc_essais\scenarios\essai_eflexer_monde.toml --zone essai_monde --port-tcp 0 --port-udp 0 --enregistrements <dossier temporaire>` ; il affiche `PRET tcp=… udp=…`), connecte un poste Phileas en `--headless`, et vérifie : zone reçue avec son plan, 9 tuiles chargées, navire à l'intérieur de l'emprise du monde et dans le bassin (pas à 150 km des tuiles), position WGS84 du navire rendue par le poste égale à celle du serveur. Arrête le serveur à la fin.
5. La commande exacte qu'ETDEL lancera pour **voir** le monde (serveur puis poste avec fenêtre), sans la lancer toi-même.

## Outils et règles
- Godot 4.7.2 : `C:\Users\Etienne\AppData\Local\Programs\Godot\4.7.2-stable\Godot_v4.7.2-stable_win64_console.exe`, **toujours `--headless`** : aucune fenêtre sur l'écran d'ETDEL.
- Python calcule, Godot affiche : aucune physique dans Phileas.
- En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement ; le moins de code possible, dans le style des fichiers voisins. **Aucun commit.** Ne modifie rien dans `chantiers\geo_monde` ni dans `docs/` : dis ce qui devrait y changer. Laisse les `.glsl.import` que l'import marque modifiés.

## Compte rendu, 40 lignes au plus
Ce que tu as écrit, fichier par fichier ; la sortie réelle de la relecture des trames et de l'essai de bout en bout ; les commandes pour voir le monde ; ce que tu n'as pas vérifié.
