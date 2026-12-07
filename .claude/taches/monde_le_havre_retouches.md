Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, et les documents qu'elle cite (dans `docs/30_monde.md`, surtout § 7.8.4, § 7.3.6 et § 7.12.1). Tu travailles pour l'agent principal, dans la copie de travail `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (branche `chantier/3D` du dépôt Monde). Tu n'écris que dans `outils/monde_3d/`, ta table `[vues_3d]` de `config/zones/le_havre.toml`, `build/godot/`, `build/apercus/le_havre/` et, pour recopier le monde, `D:\CLAUDE_CODE\_SIMU\chantiers\geo_monde\monde\le_havre\`. D'autres tâches tournent peut-être en même temps sur `outils/monde_s57/` et sur le maître : tu ne modifies ni le maître ni le MNT maître (gelés, gel 2), tu les lis.

## But
ETDEL a essayé la maquette grise du Havre dans le simulateur (commit `ae49b70`) et l'a validée, à quelques défauts près qu'il a vus depuis la passerelle. Trouve leur cause, corrige ce qui relève du générateur 3D, et dis ce qui relève du maître.

## Défauts vus par ETDEL
1. **Un bloc sombre à la racine d'une digue**, côté intérieur, là où elle rejoint la terre : probablement la cale au pied de la digue Augustin-Normand (`LHV-SLCONS-0036`, tête vers 603 678 ; 471 711), aujourd'hui portée par le terrain en plan incliné.
2. **Deux taches sombres de part et d'autre de la racine d'une autre digue**, à sa jonction en T avec le rivage : probablement vers la digue Charles Olsen et les cales voisines (`LHV-SLCONS-0037`, `0038`), ou des trous entre l'ouvrage et le terrain.
3. **Deux « silos » au Sud** : deux buttes rondes à terre, vers (604 050 ; 470 700) et (604 200 ; 470 620), visibles de loin.

## À faire
1. Pour chacun, un rendu rapproché (Blender sans fenêtre) avant correction, et le diagnostic : cale normale mais illisible en gris, trou entre ouvrage et terrain, parement manquant, maille du terrain plus basse que ses voisines, relief réel (tas, réservoir) pris par le MNT… Donne les cotes du terrain et des ouvrages autour.
2. Cherche les mêmes défauts ailleurs par un contrôle automatique, ajouté aux contrôles du générateur : à la jonction d'un ouvrage et du terrain, aucun jour (terrain plus bas que le pied de l'ouvrage sans parement entre les deux) ; liste des cas avec leur position.
3. Corrige dans le générateur ce qui en relève. Une cale doit se lire comme une rampe (plan incliné continu de la tête au pied, flancs fermés), pas comme un creux.
4. Ce qui relève du maître ou du MNT, ne le corrige pas : dis quoi, où, et la correction à faire (objet, champ, valeur et sa source). En particulier l'épi `LHV-SLCONS-0035`, sans `x3d_hauteur`, donc non construit : propose sa cote d'après le LiDAR HD (`Monde\sources\telechargements\ign_lidar_hd_le_havre\`), sans l'écrire. Pour les deux buttes : dis ce que c'est (regarde la BD ORTHO, `build/apercus/le_havre/ortho.vrt`) et si elles sont dans le contour du patch.
5. Régénère le monde (`python -m outils.monde_3d.generer --zone le_havre`, puis `donnees_moteur`), tous les contrôles verts, recopie-le dans `chantiers\geo_monde\monde\le_havre\`, et refais les mêmes rendus rapprochés après correction. Regarde-les toi-même.
6. Réponds, chiffres à l'appui, à la question d'ETDEL : **les élévations suffisent-elles avec la marée ?** Pour chaque quai, digue et terre-plein du maître : sa cote, et sa revanche au-dessus de la pleine mer la plus haute des scénarios de marée (`maree/`, VE du coefficient 95) ; la liste de ceux qui sont couverts ou à moins de 0,5 m. À basse mer la plus basse : les parements descendent-ils partout sous l'eau (aucun jour sous un quai), et quelle hauteur d'eau reste-t-il dans chaque fond dragué ?

## Règles
Python de Monde : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` ; Blender : `D:\CLAUDE_CODE\_SIMU\outils\blender\` (`--background`). Rien n'est inventé : chaque valeur avec sa source ou `# ESTIME` et sa méthode. En-tête « ETDEL © 2026 — <rôle> » ; identifiants en français sans accents ; aucune mention de l'outil de développement. Le moins de code possible. **Aucun commit.** Ne touche pas à `docs/` : dis ce qui devrait y entrer. Aucun téléchargement. N'ouvre aucune fenêtre.

## Compte rendu, 35 lignes au plus
Le diagnostic de chaque défaut (cause, cotes) ; ce que tu as corrigé et la liste du contrôle des jours ; ce qui relève du maître, avec la correction proposée ; le tableau des revanches à pleine mer et des hauteurs d'eau à basse mer ; la sortie réelle des contrôles ; les chemins des rendus avant / après ; ce qui est douteux ou non vérifié.
