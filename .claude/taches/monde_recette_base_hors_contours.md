Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_recette` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_recette.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.5.2 (« Maîtres »), le § 7.10.1 (« grilles ») et le § 7.12.1, « Grilles du relief et des fonds » (la phrase « Niveau 15 » porte la décision), et le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_fonds_25.md`. Tu travailles dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, 547fd58).

## Décision d'ETDEL (18/11/2026) : hors du contour d'un maître, la base fait foi
Un autre agent change en même temps `outils/monde_3d/grilles.py` : au niveau 15, le MNT d'un maître seulement dans son contour, la base ailleurs ; aux niveaux 15 et 13, la base rééchantillonnée en bilinéaire « eau seule » (un nœud dont la maille de 25 m de la base est en eau, sous la PM95, n'interpole qu'entre mailles en eau). La recette recalcule aujourd'hui la règle des grilles depuis les MNT (« Fonds du monde », « le premier MNT qui la couvre ») : porte-la à la nouvelle règle, écrite par toi d'après le contrat, indépendamment de `grilles.py`. Le plus petit changement qui fait cela ; aucune tolérance baissée.

**Fichiers** : `outils/monde_recette/recette.py`, et `preuve.py` si une preuve doit suivre (une maille hors contour prise dans un MNT de maître doit être relevée). Aucun commit, aucun téléchargement ; `build/` lu seulement ; aucun outil de production lancé. Ne touche pas `outils/monde_3d/`.

Éprouve ta lecture sur `build/monde/` d'aujourd'hui (règle ancienne) : « Fonds du monde » doit y relever l'écart hors des contours, et le dire ; l'orchestrateur relancera la recette sur le monde refait.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_base_hors_contours.md`, 20 lignes au plus : lignes changées, sortie réelle sur le monde d'aujourd'hui, preuve, douteux, références. Ta réponse finale : cinq lignes au plus.
