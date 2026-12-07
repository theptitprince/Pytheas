<!-- ETDEL © 2026 — tâche monde_quai_c_code (agent monde_s57) -->
# Quai, voie C, lecture étroite : coder la règle dans fonds.py

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra. **À rendre avant 23 h 15** (vérifie l'heure avec `date`) : travail commité, même partiel et dit tel, et compte rendu écrit.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\quai_c`, branche `chantier/quai_c` (tête 9896e34). Elle n'a pas de `build\`. Si un outil en a besoin, copie les entrées utiles depuis `D:\CLAUDE_CODE\_SIMU\chantiers\fusion_seine\build\`, en lecture seule : une chaîne y tourne, n'y écris rien et n'y lance rien.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **L'étude, à suivre** : `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_quai_c_creux.md`, lecture (c). Ses scripts de simulation sont dans `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\creux\` (`lectures.py`, `derives_sim.py`) : réemploie-les.
- **Ton périmètre** : `outils/monde_s57/` seul. Ne touche pas `outils/monde_3d/monde.py` : un autre agent y fera 3 lignes après toi.

## Décision (ETDEL, 28/11/2026 : « ok pour la lecture étroite du quai C »)
Dans `outils/monde_s57/fonds.py`, pour chaque maille de 5 m coupée par une face de quai, seuls les nœuds situés du côté eau de la face, devant elle, passent en eau à la cote du pied de la face. Les nœuds derrière la face restent à terre. Pas de cas particulier, toutes zones.

Deux règles de mesure, chacune marquée `# ESTIME` avec sa méthode :
- **côté eau d'une face** : celui où la terre ne revient pas à moins de 20 m ;
- **cote du pied** : la plus profonde des mailles d'eau voisines.

## À faire
1. **Code** dans `fonds.py`, en réemployant ce qui existe : faces de quai (`Milieux.quais`, `pied`), `PIED`, prolongement du pied. Environ 25 lignes d'après l'étude.
2. **Essai** dans le fichier d'essais de `fonds` s'il existe, sinon dans un petit `essai_quai_c.py` sur le modèle de `outils/monde_socle/essai_chenaux.py` :
   - un nœud à terre devant une face passe au pied ;
   - un nœud derrière la face ne bouge pas.
3. **Maîtres** : régénère par l'outil, deux passes aux mêmes octets, les maîtres touchés, attendus le_havre, port_2000, havre_bassins et seine_estuaire. Régénère aussi antifer, qui doit sortir aux mêmes octets. Donne :
   - le compte des nœuds changés par maître, que tu compares à l'étude (18, 31, 77, 9, 0) ;
   - la **preuve** qu'un maître sans face touchée sort aux mêmes octets que celui de 9896e34 ;
   - les dérivés du Havre repassés : le nombre de DEPARE et de DEPCNT redécoupés, le plus grand écart de DRVAL1 et les SOUNDG changées, comparés à `fusion_seine\build\derives\le_havre\` par lecture des couches.
4. **Commit** sur `chantier/quai_c` (code, essai, maîtres régénérés) :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.
5. **Texte de la règle**, prêt pour les consignes, en 4 lignes au plus : côté eau, cote du pied, les deux estimations et leur méthode.

## Compte rendu
Écris `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_quai_c_code.md`, 20 lignes au plus, références à la fin. Il donne :
- le changement, avec `fichier:ligne` ;
- l'essai ;
- la table des nœuds par maître et la preuve des octets ;
- les dérivés du Havre ;
- le commit ;
- le texte de la règle ;
- ce qui n'a pas été vérifié.

Réponse finale en quatre lignes.
