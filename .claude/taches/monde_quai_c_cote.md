<!-- ETDEL © 2026 — tâche monde_quai_c_cote (agent monde_s57) -->
# Quai C : choisir le côté eau comme le serveur, et jamais dans la terre

Tu tournes sans personne pour te répondre : ne pose aucune question. Ponytail ultra. **À rendre avant 11 h** le 29/11/2026, commité même partiel et dit tel. Vérifie l'heure avec `date`.

## Cadre
- **Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\quai_c`, branche `chantier/quai_c`, tête 3e8c930. Elle n'a pas de `build\` : n'y crée aucune jonction. Une chaîne tourne dans `chantiers\fusion_seine` : n'y écris rien et n'y lance rien.
- **Python** : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, avec `PYTHONPATH=.` et `PYTHONIOENCODING=utf-8`.
- **À lire** :
  - le constat : `.claude\taches\journal\monde_quai_c_code.md` (ta règle) ;
  - le comptage de la recette : scripts `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\587598b7-da53-4337-8831-51227bc84e4a\scratchpad\qc\compter.py` et `sonde.py`.

## Constat (recette de la chaîne C0, 28/11/2026)
`devant_quais` abaisse 42 nœuds franchement dans la terre, jusqu'à 6,6 m, à cause de deux défauts :
1. **Côté eau inversé.** La sonde de 20 m traverse une plate-forme étroite jusqu'à l'eau d'au-delà. Celle du côté eau tombe sur la terre d'en face, de l'autre côté d'une darse de moins de 20 m. Cas : HBF-SLCONS-0039 (terre-plein de 13 m), PDM-SLCONS-0090, LHV-SLCONS-0010 (môle LHV-LNDARE-0013).
2. **Coins.** Le côté est pris sur le prolongement du segment au-delà de son extrémité. Cas : LHV-LNDARE-0014 (face 0011), SES-LNDARE-0014, 0015, 0017, 0018 et 0020, HBF-0091, HBF-0115.

## À faire, dans `outils/monde_s57/fonds.py` seul
1. **Côté eau** : prends la méthode du serveur, `D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\serveur\physique\contact.py`, l. 405-426, en lecture seule : essai à ±0,25 m de la face, puis vote à un pas. Réemploie-la si elle est importable sans tirer le serveur. Sinon, écris la même chose en citant `contact.py:405-426` en commentaire. Un nœud ne compte que s'il se projette **dans** le segment, sans prolongement aux extrémités.
2. **Garde** : aucun nœud abaissé à plus d'une demi-maille (2,5 m) à l'intérieur de la terre du maître (LNDARE_A, SLCONS_A). C'est une assertion de contrôle.
3. **Essai** dans `essai_quai_c.py` : une plate-forme de 12 m entre deux eaux, et une darse de 15 m, ne voient abaisser aucun nœud de leur terre ; un coin rentrant non plus. Les cas qui passent déjà doivent encore passer.
4. **Refais** les MNT de le_havre, port_2000, havre_bassins, seine_estuaire et antifer, deux passes aux mêmes octets. Rejoue le contrôle « Cotes » avec le script `compter.py` : 0 nœud abaissé à plus de 2,5 m dans une emprise cotée. Donne le compte des nœuds changés par maître, comparé à l'ancien (18, 31, 77, 9, 0), et la liste des faces qui ne sont plus traitées.
5. **Commit** sur `chantier/quai_c` (code, essai, MNT refaits) :
   - `git add` de tes fichiers seuls ;
   - identité `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, la même pour le committer ;
   - message commençant par « Monde, travail en cours vers 0.29.0 — » ;
   - aucune mention d'outil, aucun Co-Authored-By, pas de push.

## Compte rendu
Ajoute 15 lignes au plus à la fin de `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_quai_c_code.md`. Elles donnent :
- le changement, avec `fichier:ligne` ;
- l'essai ;
- la table des nœuds par maître ;
- le contrôle Cotes rejoué ;
- le commit ;
- le texte de la règle mis à jour, en 4 lignes ;
- ce qui n'a pas été vérifié.

Réponse finale en quatre lignes.
