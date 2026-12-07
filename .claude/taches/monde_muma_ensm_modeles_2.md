Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` les § 7.9.1 à 7.9.4 (pas le document entier), la tâche de la première passe `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_muma_ensm_modeles.md` (ses règles valent toujours : sources, charte, sorties, contrôles) et son compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_modeles.md`, puis l'outil `outils/monde_3d/banque_remarquables_neufs.py` et son `_blender.py`. Regarde les planches de la première passe (`D:\CLAUDE_CODE\_SIMU\captures\monde_muma_ensm\`) et le modèle de référence `banque/remarquables/vigie_le_havre.glb`. Tu travailles pour l'orchestrateur du monde dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`).

**Un autre agent travaille en ce moment dans cette copie** sur `outils/monde_recette/recette.py` et `preuve.py` et lit `build/monde/` : n'y touche pas. Tu ne modifies que `outils/monde_3d/banque_remarquables_neufs.py` et `banque_remarquables_neufs_blender.py`.

## But : seconde passe des modèles du MuMa et de l'ENSM (ETDEL, 17/11/2026 : « oui, affine »)
La première passe a les bons volumes (emprise, hauteurs, pied, cap : à garder, contrôles compris) mais reste en dessous du niveau de la vigie : 105 et 47 triangles, une trame de fenêtres sur des emprises extrudées. Il manque ce qui fait reconnaître chaque bâtiment depuis une passerelle. À porter au niveau de détail de la vigie (432 triangles, 12 matériaux, 11 images dessinées) : volumes simples, couleurs unies, fenêtres et bandeaux dessinés, des triangles là où la silhouette le demande ; 2 000 triangles et 300 ko par modèle au plus, images dessinées de 512 px au plus.

Pistes relevées à la relecture, **à vérifier en regardant** des photos publiques (regarder seulement, rien d'enregistré, rien de décalqué, pas de capture de Google Earth) et sur le MNS du LiDAR HD ; ce ne sont pas des faits :
- **MuMa** : le paralume au-dessus du toit (lames claires en porte-à-faux, côté mer) ; la grande verrière sur ossature d'acier et son soubassement ; « Le Signal », sculpture de béton évidée sur l'esplanade, aujourd'hui un bloc plein : sa silhouette (profil en long, évidement) d'après le MNS et l'aspect regardé.
- **ENSM** : la forme en étrave vers le bassin (porte-à-faux, faces inclinées si le MNS et les photos les montrent) ; la peau du bâtiment (teinte et matière : la première passe l'a faite anthracite, à vérifier, elle pourrait être claire et métallique) ; le rythme réel des vitrages (bandeaux, grandes baies) au lieu d'une trame de bureaux ; l'entrée vitrée.

Règles inchangées : dimensions tirées des sources (BD TOPO, MNS du LiDAR HD `ign_lidar_hd_port_2000`, BD ORTHO), chaque cote avec sa source ; ce qui est dessiné d'après l'aspect regardé est marqué `# ESTIME` avec sa méthode ; aucun photoplacage ; aucun téléchargement ; rien dans `banque/`, ni `banque/catalogue.json`, ni maîtres, ni fiches, ni `build/monde/` ; aucun commit. Origine, cap, pied, cotes du sommet et fiches `<nom>.json` pour le maître : inchangés, sauf erreur trouvée, que tu signales.

## Sorties
- `build/banque_neufs/` : les deux `.glb`, les deux `.json`, `catalogue_ajouts.json`, refaits ;
- planches dans `D:\CLAUDE_CODE\_SIMU\captures\monde_muma_ensm\`, les anciennes remplacées : par modèle, une vue de trois quarts côté eau, une vue de trois quarts côté opposé, une vue aux jumelles depuis l'eau (œil à 20 m, à 1 000 m, champ 7°), une vue depuis l'eau au champ de 75° à 300 m, et la vue de dessus avec l'emprise de la BD TOPO ; noms parlants.

## Contrôles (ceux de la première passe restent, par `assert`)
Emprise au sol à 2 m de la BD TOPO ; sommet à 0,5 m du MNS ; hauteurs des volumes principaux à 1 m de leur mesure ; un élément en porte-à-faux ou évidé n'est pas jugé contre l'emprise au sol : dis lesquels ; nœuds « corps » et « collision-colonly » ; triangles, images et octets sous les bornes ; deux passes, mêmes SHA-256.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`. Fichiers temporaires dans ton scratchpad.

## Compte rendu
À la suite du premier, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_modeles.md`, sous un titre « Seconde passe » avant les références, 35 lignes au plus : ce qui a changé par modèle (volumes et images ajoutés, source de chaque cote, ce qui est `# ESTIME`), ce que tu as vérifié en regardant et ce que tu n'as pas pu vérifier (teinte de l'ENSM surtout), la sortie réelle des contrôles, triangles, images et poids, le chemin des planches, ce qui est douteux. Ta réponse finale : dix lignes au plus.
