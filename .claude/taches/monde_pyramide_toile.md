Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL : lis d'abord ta définition, `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md`, puis `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, dans `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` le § 7.5.2 (« Maîtres »), le § 7.12.1 (« Grilles du relief et des fonds ») et les questions ouvertes 27 et 34, puis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_raccord_etude.md` (§ 3, la toile T1b ; script `journal\raccord_etude\toile.py`) et `monde_pyramide_base_hors_contours.md`. Tu travailles dans `D:\CLAUDE_CODE\_SIMU\chantiers\3D` (dépôt Monde, branche `chantier/3D`, ca234c9).

## Décision d'ETDEL (18/11/2026) : la « toile » au contour des maîtres, le monde seul retouché
Depuis que la base fait foi hors des contours, la marche au contour des maîtres au niveau 15, en eau, va jusqu'à 12,46 m (médiane 0,79 m, 1 229 côtés > 1 m). ETDEL veut l'adoucir par une bande hors du contour où une surface est tendue entre le MNT du maître et la base, de largeur fonction de la marche : variante T1b de l'étude, L = max(50 m, |marche| / pente), pente p75 des fonds de la base près du bord (`# ESTIME`, valeur et méthode écrites dans l'outil), fond de la bande jamais moins profond que la carte de la base (plancher : ZH − DRVAL1 de ses dérivés de bande 3). Le plus petit changement dans `outils/monde_3d/grilles.py`, et `monde.py` seulement si une règle y est recopiée.

Contraintes : la bande n'entre jamais dans un contour (niveau 15 des maîtres égal au MNT au bit) ; elle ne touche aucune maille d'un `DRGARE_A` ; fonction de la position seule (bords communs des tuiles identiques) ; `fonds_25.*` inchangés ; elle ne joue que sur les niveaux 15 et 13, en eau des deux côtés du bord, comme dans l'étude.

## Contrôles (`--controle`, par `assert`, en plus de ceux d'aujourd'hui)
Contours au bit, `fonds_25.*` aux mêmes SHA-256, aucune maille de `DRGARE_A` changée, deux passes aux mêmes SHA-256. Puis mesure et donne : marche au contour au 15 et au 13 après la toile (médiane, p95, maximum, côtés > 1 m), distribution des largeurs, mailles bornées au plancher, surfaces changées de plus de 1 m face à la base, tuiles touchées, et où sont les 15 mailles de 13 que la recette relève encore (`build/recette/manche/`, carte plus profonde que le fond, 1,35 m au plus) : la toile les règle-t-elle ?

Lance toi-même `python -m outils.monde_3d.grilles --controle`. Ne lance ni `monde`, ni `donnees_moteur`, ni `paquet`. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, depuis `chantiers\3D`. Aucun commit, aucun téléchargement. Si la recette (`outils/monde_recette/recette.py`) recopie la règle des grilles, dis lesquelles de ses lignes doivent suivre ; ne la modifie pas.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_pyramide_toile.md`, 30 lignes au plus : lignes changées, sortie réelle des contrôles, mesures, les 15 mailles, ce qui est douteux, puis les références. Ta réponse finale : six lignes au plus.
