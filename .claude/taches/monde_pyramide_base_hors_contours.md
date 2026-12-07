Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.5.2 (« Maîtres ») et le § 7.12.1, « Grilles du relief et des fonds » (la phrase « Niveau 15 » porte la décision), et les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_fonds_base_etude.md` (§ 3, R1) et `monde_pyramide_raccord_etude.md` (W). Tu travailles dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, 547fd58).

## Décision d'ETDEL (18/11/2026) : hors du contour d'un maître, la base fait foi
Deux changements dans `outils/monde_3d/grilles.py`, rien d'autre :
1. **R1** : `F5` ne prend le MNT d'un maître que dans son contour ; hors des contours, la base (aujourd'hui « le premier MNT qui couvre », `preparer`, boucle `dans_contour`). Même règle dans la seconde écriture du contrôle (`_attendue`).
2. **W** : la base rééchantillonnée aux niveaux 15 et 13 (`_base`, pas ≤ 10) en bilinéaire « eau seule » : un nœud dont la maille de 25 m de la base est en eau (sous la PM95) n'interpole qu'entre mailles en eau. Implémentation de référence de l'étude : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\raccord_etude\sainte_adresse.py`.
Le plus petit changement qui fait cela. Inchangés : `fonds_25.*`, les mailles de 15 dans les contours (au bit), les fonds dragués à plat.

## Contrôles (`--controle`, par `assert`, en plus de ceux d'aujourd'hui)
- au 15, dans chaque contour, MNT du maître au bit près ; hors des contours, aucune maille tirée d'un MNT de maître ;
- `fonds_25.*` aux mêmes SHA-256 qu'avant ;
- deux passes, mêmes SHA-256.
Puis mesure et donne : la marche au contour des maîtres au niveau 15, en eau (côtés de maille, médiane, p95, maximum, nombre > 1 m), et la surface où le fond change de plus de 1 m face aux grilles d'aujourd'hui (garde-en une copie dans ton scratchpad avant de les réécrire).

Lance toi-même `python -m outils.monde_3d.grilles --controle`. Ne lance ni `monde`, ni `donnees_moteur`, ni `paquet`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`. Aucun commit, aucun téléchargement. Un autre agent travaille en même temps sur `outils/monde_recette/` : n'y touche pas.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_base_hors_contours.md`, 30 lignes au plus : lignes changées, sortie réelle des contrôles, marche et surfaces mesurées, ce qui est douteux, puis les références. Ta réponse finale : six lignes au plus.
