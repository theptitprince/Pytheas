<!-- ETDEL © 2026 — tâche monde_s57_bati_reservoirs (agent monde_s57) -->
# Maîtres : la règle du faîtage au MNS s'applique aux réservoirs (question 73)

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\reservoirs`, branche `chantier/reservoirs` (tête 9896e34). N'écris rien dans `chantiers\fusion_seine` : une chaîne y tourne.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Étude faite** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_bati_reservoirs.md`. La règle est dans `outils/monde_s57/bati.py` : à la l. 481, `not o["cleabs"].startswith("BATIMENT")` écarte les réservoirs.
- **Seine aval** a changé `controler` (l. 591 et suivantes) sur sa branche : n'y touche pas.

## Décision (ETDEL, 27/11/2026)
La règle du faîtage repris au MNS au-delà de 3 m (centile 95 sur l'emprise, exception « le MNS ne voit rien » gardée) s'applique aux `SILTNK_A`. Les écarts aux gels 4 du Havre et de Port 2000 sont admis par ETDEL. Seine aval reprend sa zone de son côté : ne la fais pas.

## À faire
1. **Dans `outils/monde_s57/bati.py`** :
   - la mesure (`mesure`) s'applique aussi aux réservoirs ;
   - le relèvement `haut` reste aux seuls bâtiments (la décision ne parle que d'abaisser) ;
   - la règle de la robe (l. 518 et suivantes) reste telle quelle, après.
   Remplace le commentaire des l. 479-480 par une ligne qui cite la décision (ETDEL, 27/11/2026, question 73).
2. **Petit essai**, dans le fichier d'essais existant du bâti s'il y en a un :
   - un réservoir dont le faîtage dépasse de plus de 3 m le centile 95 du MNS est abaissé ;
   - un réservoir sur lequel le MNS ne voit rien reste tel quel.
3. **Regénère** les maîtres `le_havre`, `port_2000`, `antifer` et `seine_estuaire` par l'outil, dans la copie : `terre --ecraser`, ou ce qui produit le bâti du maître ; regarde comment Seine aval l'a lancé (journaux de `.claude\taches\journal\` sur `terre --ecraser`). Pour chaque maître, compare l'ancien et le nouveau couche par couche :
   - **attendu** : seuls changent les réservoirs LHV-SILTNK-0079, PDM-SILTNK-0137, 0178 et 0019. Donne leur HEIGHT avant et après ;
   - **antifer** : cinq cuves passent sous le centile 95, puis la robe les relève. Dis ce qui change dans leurs attributs (HEIGHT, texte de relevé) ;
   - **arrête-toi** si quoi que ce soit d'autre change, et dis quoi.
   Fais deux passes : le maître doit sortir aux mêmes octets.
4. **Commit** sur `chantier/reservoirs` (code, essai, maîtres regénérés) :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_s57_bati_reservoirs.md`, 15 lignes au plus, références à la fin. Il donne :
- le changement, avec `fichier:ligne` ;
- la table par réservoir ;
- ce qui change dans chaque maître ;
- les deux passes ;
- le commit ;
- ce qui n'a pas été vérifié.

Réponse finale en trois lignes.
