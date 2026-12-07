Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_s57` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_s57.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_pylones_mnt.md`.

## But : un contrôle, rien d'autre
`maitres/seine_estuaire/mnt_maitre.tif` a été régénéré (pylônes du pont de Normandie, `[relief].exclus`) pendant qu'un autre agent modifiait aussi `outils/monde_s57/fonds.py` (étendue `estime`, identifiants). Vérifie que le `fonds.py` d'aujourd'hui, avec la fiche d'aujourd'hui, redonne ce MNT au même octet ou à la même grille. Régénère-le dans un dossier de ton scratchpad, jamais par-dessus le maître ; s'il faut l'écrire en place pour l'outil, sauvegarde d'abord et remets l'original. Si les deux diffèrent, dis où, de combien et à cause de quel changement, et ne corrige rien. L'erreur connue `fonds.py:571` sur la tranche ouverte de seine_estuaire est d'avant : dis seulement si elle empêche ce contrôle, et comment le compte rendu des pylônes a produit le MNT malgré elle.

Aucun commit ; aucun autre fichier changé. Un agent `monde_3d` travaille en même temps dans `outils/monde_3d/`, `banque/` et `terre.py` : n'y touche pas. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`. Ne rends la main qu'une fois conclu, sans rien en arrière-plan.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_seine_mnt_reproduit.md`, 10 lignes au plus. Réponse finale : trois lignes.
