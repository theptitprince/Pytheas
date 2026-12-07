<!-- ETDEL © 2026 — tâche monde_recette_quai_c (agent monde_recette) -->
# Recette : les nœuds abaissés par le quai C ne comptent pas dans la cote des plates-formes

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra. **À rendre avant 8 h** le 29/11/2026 (vérifie l'heure avec `date`). Le travail est commité, même partiel et dit tel.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête f4687f4. Son `build\` est au repos : la chaîne C0 vient de s'arrêter sur la recette. Tu peux y relancer la recette.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Journal de la chaîne** : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\chaine_c0.log`, l. 3494-4042 ; rapport dans `build\recette\manche`.

## Constat
La règle du quai, voie C (`outils/monde_s57/fonds.py`, `devant_quais`, décision d'ETDEL du 28/11/2026, journal `.claude\taches\journal\monde_quai_c_code.md`) abaisse à la cote du pied les nœuds lus à terre devant une face de quai. Ces nœuds sont dans l'emprise des LNDARE_A et SLCONS_A cotées. Le contrôle « Cotes » de `outils/monde_recette/recette.py` juge la grille physique sur toute l'emprise d'une plate-forme. Il échoue dans 4 zones, avec 29 écarts : « LHV-LNDARE-0013 : grille physique à 13.10 m de sa cote (4.00 m) sur son emprise », et de même à PDM, SES et HBF.

## À faire
1. **Vérifie** que tous les écarts « grille physique à … de sa cote » viennent des seuls nœuds changés par `devant_quais`. Rejoue `devant_quais` sur les maîtres, ou compare au MNT de 9896e34. Si un écart a une autre cause, arrête-toi et dis lequel.
2. **Dans le contrôle des cotes**, retire de l'emprise jugée les nœuds abaissés par `devant_quais`, en réemployant la fonction de `fonds.py`, sans recopier la règle. Ces nœuds forment une classe listée, avec leur nombre par maître, comme les autres classes admises de la recette. Ne relâche aucune tolérance.
3. **Garde ce qui protège** : un nœud d'une plate-forme qui n'est pas devant une face reste jugé. Ajoute un essai, ou un cas de la preuve, qui le montre.
4. **Relance** `python -m outils.monde_recette.recette --monde`, qui doit être CONFORME. Relance aussi `python -m outils.monde_recette.preuve --monde`, qui doit rester à 0 défaut non détecté sur 27. Elle dure environ 1 h 45 : lance-la en arrière-plan.
5. **Commit** sur `chantier/fusion_seine` :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recette_quai_c.md`, 12 lignes au plus, références à la fin. Il donne :
- la cause vérifiée ;
- le changement, avec `fichier:ligne` ;
- les nœuds exclus par maître ;
- le verdict de la recette et celui de la preuve ;
- le commit.

Réponse finale en trois lignes.
