<!-- ETDEL © 2026 — tâche monde_tuiles15_contour_estuaire (agent monde_3d) -->
# Tuiles de 15 sur tout le contour de l'estuaire (règle générale du contour)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête 792a3dd.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **PC partagé** : une preuve tourne peut-être sur `build\`. Ne lance aucun outil qui écrit dans `build\` : l'orchestrateur relance la chaîne.
- **Contexte** : `.claude\taches\journal\monde_contrat_grilles_options.md` et `monde_ecarts_estuaire_recette.md` ; `D:\CLAUDE_CODE\_SIMU\docs\30_monde.md` § 7.5.2 (règles du découpage) et § 7.12.1.

## Décision (orchestrateur général, par délégation, 26/11/2026)
Toute tuile de 15 qui coupe le contour d'un maître fin est listée, comme c'est déjà le cas pour le Havre, Port 2000, Antifer et les bassins du Havre. Pour l'estuaire, cela fait 38 tuiles à ajouter. La décision d'ETDEL du 17/11/2026 (« chenal au 13 ») attend sa confirmation ; s'il la maintient, on retirera ces tuiles (donnée seule).

## À faire
1. **La règle, pas une liste à la main.** Regarde comment `tuiles_15` (`config/monde.toml:171-185`) est produit pour les autres maîtres fins, par exemple `outils/monde_3d/pyramide.py` (zone_fine ou équivalent, comme pour Antifer).
   - Si un outil sait déjà sortir la liste du contour, sers-t'en pour l'estuaire.
   - Sinon, écris les 38 tuiles dans `monde.toml`, triées comme les autres.
   Dans les deux cas, mets un commentaire daté : « 26/11/2026, orchestrateur général par délégation, règle générale du contour ; décision du 17/11 « chenal au 13 » en attente de confirmation d'ETDEL ».
2. **Contrôle « contour ⊂ tuiles de 15 »** pour tous les maîtres fins.
   - S'il existe (par exemple dans `pyramide --controle`), dis où et vérifie qu'il passe.
   - Sinon, ajoute une assertion, pas plus, dans le contrôle de la pyramide : toute tuile de 15 qui coupe le contour d'un maître fin est listée. Elle doit passer sur les cinq maîtres fins. Elle aurait échoué sur l'estuaire avant ton ajout : dis-le.
3. Vérifie avant le commit :
   - SES-DRGARE-0004 et 0005 sont à 100 % dans des tuiles de 15 listées ;
   - aucune tuile de 13, 11 ou 9 n'est à ajouter (règle 2), les 7 mères de 13 étant déjà listées.
4. **Commit** sur `chantier/fusion_seine` :
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push ;
   - `grep -h '^code' config/zones/*.toml | sort | uniq -d` doit rester vide.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_tuiles15_contour_estuaire.md`, 15 lignes au plus, références à la fin. Il donne :
- les tuiles ajoutées ;
- le contrôle, où il est et son résultat avant et après ;
- le commit ;
- la liste des 7 mères de 13.

Réponse finale en trois lignes.
