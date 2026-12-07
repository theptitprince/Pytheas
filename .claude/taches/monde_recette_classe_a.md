<!-- ETDEL © 2026 — tâche monde_recette_classe_a (agent monde_recette) -->
# Recette, contrôle « Cotes » : classe (a), nœuds du quai C au bord d'une emprise

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra. **Code et essai commités avant 19 h 45.** Vérifie l'heure avec `date`.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine`, branche `chantier/fusion_seine`, tête 1990c4c.
- **Tu ne touches qu'à `outils/monde_recette/recette.py`**, plus son essai. Rien d'autre : ni le monde, ni `build\monde`, ni aucun autre outil. Ne lance pas la recette : je la lance moi-même après ton commit.
- **N'écris rien** dans `monde_D\` ni dans `build\monde`.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **Constat** : la chaîne D (`C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\chaine_D.log`, l. 3625 et suivantes) échoue sur 3 écarts du Havre :
  - LHV-LNDARE-0017 : grille physique à 17,52 m de sa cote ;
  - LHV-LNDARE-0038 et LHV-SLCONS-0044 : grille physique à 12,83 m.
  Ils viennent des nœuds abaissés par `outils/monde_s57/fonds.py` `devant_quais` (journal `.claude\taches\journal\monde_quai_c_code.md` : 7 nœuds au Havre, à 0,58 m du bord au plus).
- **Comptage déjà fait par la recette** : scripts `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\qc\compter.py`, à réemployer.

## Décision (orchestrateur général, 29/11/2026)
Dans le contrôle « Cotes », les nœuds abaissés par `devant_quais` **à moins de 2,5 m du bord** d'une emprise cotée forment une classe admise.
- Chacun est listé au rapport : identifiant de l'emprise, distance au bord, écart.
- Tout nœud abaissé à 2,5 m ou plus du bord reste un échec.
- Aucune tolérance n'est relâchée.

## À faire
1. Dans le contrôle des cotes de `recette.py`, retire de l'emprise jugée les nœuds de cette classe. Prends-les en rejouant `fonds.devant_quais`, par import et sans recopie, sur le maître et le MNT, comme `compter.py`. Liste-les au rapport.
2. Essai de la classe :
   - un nœud abaissé à 1 m du bord est admis et listé ;
   - un nœud abaissé à 3 m du bord reste un échec ;
   - un nœud non abaissé, hors de sa cote, reste un échec.
   Mets-le avec les essais existants de la recette s'il y en a, sinon dans un petit `essai_classe_a.py`.
3. Vérifie à vide, avec un script de brouillon et sans lancer toute la recette, que les 3 écarts du Havre tombent dans la classe. Donne leurs distances au bord.
4. **Commit** sur `chantier/fusion_seine` :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Réponse finale
Quatre lignes : le changement (`fichier:ligne`), l'essai, les nœuds du Havre admis avec leurs distances au bord, le SHA.
