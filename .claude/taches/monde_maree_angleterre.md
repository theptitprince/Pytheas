Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`). Copie Monde `D:\CLAUDE_CODE\_SIMU\chantiers\maree_angleterre`, branche `chantier/maree_angleterre` (depuis `chantier/3D` 498ee8a). Git : `git -C D:\CLAUDE_CODE\_SIMU\chantiers\maree_angleterre`. Python : celui employé pour `maree_cours_eau.py` dans `chantiers\maree_seine` (voir `.claude\taches\journal\monde_maree_seine.md`), sinon `D:\CLAUDE_CODE\_SIMU\Pytheas\.venv\Scripts\python.exe` avec `PYTHONPATH` sur la copie.

## But
La marée de la Manche (`maree/VE`, `maree/ME`, grille de 1 500 m) a été vérifiée aux ports français : PM à ±5 s de `ports.json`, Seine aux marégraphes HAROPA. **Côte anglaise : rien n'a été comparé.** Il faut mesurer l'écart du modèle à des marégraphes anglais réels de la Manche.

## Source accordée
API Environment Agency, mesures de hauteur d'eau des marégraphes (licence OGL v3, sans compte). Lis d'abord `D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\etude_references_maree.md`. Accord donné par l'orchestrateur général au titre de l'accord d'ETDEL du 20/11 (Manche, licence ouverte, sans compte), aux conditions suivantes :
- **Quelques marégraphes** de la côte anglaise de la Manche seulement, au plus 6, répartis d'ouest en est : par exemple vers Plymouth, Weymouth, Portsmouth ou Southampton, Newhaven, Dover, selon ce que l'API propose.
- **Journées** : les deux journées de calage de la Seine, VE le 26/10/2026 et ME le 03/11/2026 (`outils/monde_socle/maree_cours_eau.py`, `JOURNEES`). Si l'API ne les donne plus (fenêtre glissante d'environ 4 semaines), prends les archives quotidiennes de l'API ou les journées les plus proches de même régime, avec leurs coefficients SHOM (tu peux lire https://maree.info/82/coefficients). Dis lesquelles.
- **Rangement** : dans `D:\CLAUDE_CODE\_SIMU\Monde\sources\telechargements\ea_maregraphes_manche\`, un fichier par station et par jour. Ajoute l'entrée à `outils/monde_socle/telecharger.py`, dans la forme des entrées Hub'Eau, et la ligne au registre (`sources/registre.csv`), avec la licence et l'attribution exigée : « contains public sector information licensed under the Open Government Licence v3.0 ».
- Aucune donnée d'utilisateur ni adresse dans les requêtes. Rien d'autre à télécharger.

## À faire
1. Télécharge, puis contrôle chaque série : pas de temps, trous, unité et zéro des hauteurs (sans doute mètres au-dessus de l'Ordnance Datum Newlyn, à vérifier dans les métadonnées de la station).
2. Compare au modèle aux positions des stations, au coefficient réel de chaque journée. Employé tel quel : l'évaluateur de Monde (`maree/evaluation.py`) ou le moteur de Pytheas (`D:\CLAUDE_CODE\_SIMU\Pytheas\pytheas\serveur\environnement\maree_monde.py`, comme `controle_seine.py` le fait avec une zone simulée). Les zéros diffèrent (ODN contre niveau moyen) : compare ce qui ne dépend pas du zéro.
   - **Heure** : heure de chaque PM et BM.
   - **Marnage** : PM − BM.
   - **Hauteurs** : hauteurs de PM et de BM après retrait de l'écart moyen sur la journée. Donne cet écart moyen à part, comme le zéro de la station.
   Fais comme pour la Seine : part lente ôtée si utile, et dis la méthode.
3. Tableau par station : écart d'heure de PM (min), écart de marnage (cm et %), écart de PM et de BM (cm), en VE et en ME. Une figure par station (mesure et modèle) dans `D:\CLAUDE_CODE\_SIMU\captures\maree_angleterre\`, et une planche.
4. **Ne corrige rien du modèle.** Si les écarts sont grands (plus de 15 min, ou plus de 10 % de marnage), dis où et propose une cause, sans retoucher aucune grille.

## Limites
Fichiers accordés : `outils/monde_socle/telecharger.py`, `sources/registre.csv`, et un outil de contrôle neuf `outils/monde_socle/maree_angleterre_controle.py` (en-tête ETDEL), à commiter. Ni `docs/`, ni Pytheas, ni cabine. N'arrête que tes propres processus.

## Commit
Sur `chantier/maree_angleterre` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message « Monde, travail en cours vers 0.29.0 — marée : comparaison aux marégraphes anglais de la Manche (Environment Agency) » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; aucune donnée téléchargée dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_maree_angleterre.md`, 20 lignes au plus, avec le tableau des écarts, terminé par les références. Réponse finale : trois lignes.
