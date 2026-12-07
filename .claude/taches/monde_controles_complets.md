Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (commit 7673266, monde produit `build/monde/`, version d66ebee4cd62). Lis les comptes rendus `monde_muma_ensm_placements.md` (point 4) et `monde_edition_4_ecarts.md` dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\`, et la question 35 de `docs/30_monde.md`.

## Le trou
`python -m outils.monde_3d.monde --controle` s'arrête à `controler_ouvrages` (« 101 ouvrages en écart à l'ancien découpage »). Les contrôles suivants (placements, habillage, bâti, sol) n'ont donc jamais tourné sur ce monde final. Les écarts classés plus tôt (28 + 22 + 12 ouvrages, 506 points de sol) l'ont été sur 89 tuiles d'un état antérieur, et ne se raccordent pas aux 101 d'aujourd'hui.

## But : rien qu'un contrôle complet, aucun changement aux outils ni au monde
1. Fais tourner tous les contrôles de `monde.py` sur le monde entier tel qu'il est, sans s'arrêter au premier rouge. Utilise un script qui les appelle un à un ; ne régénère pas le monde. Garde ce script de façon durable dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\` (pas dans un bac à sable), avec la commande pour le relancer.
2. Pour chaque contrôle, donne le résultat. Pour chaque écart, dis à quel changement de l'édition 4 il se rattache : clés `[gels.admis]` des deux fiches, bâti exclu (MuMa, ENSM, Perret, 10477, 15791), amers neufs, surface ajoutée aux contours, mailles de MNT listées dans `monde_contours_bassins_2.md`, partie ôtée de `perret_front_sud`, sol lointain (`sol.py` : il ne doit rien changer dans les maîtres hors des bords de classe).
3. Raccorde les 101 ouvrages et les points de sol à ces changements. Tout écart qui ne s'y rattache pas est listé à part comme défaut possible, avec sa position et une image s'il le faut, dans `D:\CLAUDE_CODE\_SIMU\captures\monde_controles\`.

Aucun commit ; rien dans le dépôt. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Lance tout en avant-plan, et ne rends la main qu'une fois conclu.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets.md`, 15 lignes au plus. Réponse finale : cinq lignes au plus, les défauts possibles d'abord.
