Tu tournes sans personne pour te répondre : ne pose aucune question, décide, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_3d` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_3d.md` ; lis aussi `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`). Copie `D:\CLAUDE_CODE\_SIMU\chantiers\3D`. Lis les comptes rendus `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_pose.md` et `monde_muma_ensm_maitre.md`.

## Où on en est
Le MuMa est entré au maître du Havre (LHV-BUISGL-8591, `[[terre.ajouts]]`) ; l'ENSM entre en ce moment au maître de port_2000 de la même façon (un autre agent). Leurs entrées de portique `[[habillage.portiques]]` sont ôtées : chacun est posé une seule fois, par son objet du maître, comme les fronts Perret. L'agent du maître annonce que `controler_placements` de `monde.py` s'arrêtera sur LHV-BUISGL-8591, que le MuMa serait posé 1,05 m trop haut et qu'il faudrait `charte.origine_ign69_m = 5.47` dans son entrée du catalogue. **Vérifie ces affirmations avant d'agir.**

## But
Le plus petit changement pour que les deux modèles faits de zéro soient posés par leur objet du maître à la bonne cote (celle de leur pose validée ce matin par portique, `cote` 4,89 et 4,40 m NM ; dis d'où vient l'écart), avec `controler_placements` passant : entrée du catalogue (`banque/catalogue.json`) et, s'il le faut, `monde.py`. Tout ce que la pose par portique avait ajouté et qui n'a plus d'objet (exclusion du bâti dans `monde.py` par motif « déjà dans le modèle », si le maître ne porte plus ces bâtiments) : ôte-le s'il est mort, dis-le s'il sert encore.

**Contrôles** : `python -m outils.monde_3d.monde --tuile 15/<tuile du MuMa> --tuile 15/<tuile de l'ENSM> --controle` passant, une fois l'ENSM au maître de port_2000 (attends le compte rendu `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_ensm_port_2000.md` pour cette tuile ; le MuMa d'abord). Cote de pose de chacun comparée à celle du matin ; une capture de chacun dans `D:\CLAUDE_CODE\_SIMU\captures\monde_muma_ensm\` si l'outil d'aperçu le permet sans fenêtre.

**Fichiers** : `banque/catalogue.json`, `outils/monde_3d/` ; pas les fiches de zone ni les maîtres. Ne lance ni `grilles`, ni le monde entier, ni la recette ; aucun commit. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis `chantiers\3D`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_muma_ensm_placements.md`, 15 lignes au plus. Réponse finale : cinq lignes au plus.
