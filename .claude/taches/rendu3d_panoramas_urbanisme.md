Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `rendu3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\rendu3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Serveur : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide` (branche `chantier/pyramide`). Cabine : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide_phileas` (branche `chantier/pyramide`). Le monde `manche` (version 930221bf845e) est dans `chantiers\pyramide\monde\manche`. Lis les comptes rendus `phileas_bati_niveaux.md`, `monde_bati_niveaux.md` et `monde_urbanisme_visible_le_havre.md` dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`.

## But
ETDEL veut des **captures panoramiques de différents endroits pour apprécier le rendu** de l'urbanisme du Havre, Sainte-Adresse comprise, et des huit modèles de la ligne d'horizon. Fais-les dans la vraie cabine, vue passerelle, à hauteur d'œil, de jour et par bonne visibilité, depuis au moins ces sept endroits :
1. passe d'entrée, entre les musoirs, vers la ville et Sainte-Adresse ;
2. chenal d'accès à environ 2 milles, la ville en entier ;
3. avant-port, vers le front de mer sud (Perret, MuMa, Horizon 360°) ;
4. bassins, vers les Docks Vauban, si un navire peut y être posé ; sinon, le point navigable le plus proche ;
5. au large du cap de la Hève, vers Sainte-Adresse ;
6. Port 2000, vers la ville ;
7. embouchure, vers le pont de Normandie.

Pour chaque endroit, fais un panorama de 180° au moins, en plusieurs vues assemblées ou côte à côte. Fais aussi une vue rapprochée, à moins de 300 m, où l'on voit les détails des bâtiments, corniches et débords. Fais enfin un contrôle de bascule : un même bâtiment vu à 500 m avec ses détails, puis à 700 m sans eux.

Prends un scénario qui pose le navire à chaque endroit, cap choisi. Garde ces scénarios dans ton scratchpad, ou dans `chantiers\pyramide` sans les commiter. Utilise les outils de capture existants (`--capture`, `--capture-apres`, `--fenetre`, `--sans-reglages`, `poste/arguments.gd`). Ajoute au besoin une option pour orienter la vue, sans rien commiter qui ne soit pas prêt. Lance la cabine avec `PYTHEAS_MODELES_TIERS=D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`. Prends un navire à passerelle haute, l'E-Flexer, sauf raison notée.

Une fenêtre Godot peut s'ouvrir le temps des captures, car Godot ne rend rien sans fenêtre : en `--fenetre`, ni plein écran ni premier plan forcé. Un autre orchestrateur fait tourner ses propres serveurs et cabines sur cette machine. N'arrête que les processus que tu as lancés, par PID, et vérifie en fin de tâche qu'il n'en reste aucun. Prends des ports libres.

## Rendu
Les images vont dans `D:\CLAUDE_CODE\_SIMU\captures\monde_urbanisme_panoramas\`, numérotées et nommées par endroit. Fais aussi une planche d'ensemble, `00_planche.png`. Regarde chaque image toi-même et note ce qui choque : trou dans le sol, bâtiment flottant ou enterré, doublon, modèle mal posé, détails qui manquent ou qui clignotent, bascule visible. Ne corrige rien dans Monde ; décris et localise.

Aucun commit, sauf un petit outil de capture dans `pyramide_phileas`, s'il est propre et sert à nouveau. Dans ce cas : identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` par variables d'environnement, sans mention d'outil, en-tête « ETDEL © 2026 ». Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\rendu3d_panoramas_urbanisme.md`, 15 lignes au plus : endroits (position WGS84, cap), images, ce qui choque, bascule à 600 m. Réponse finale : cinq lignes au plus.
