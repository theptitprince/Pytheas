<!-- ETDEL © 2026 — tâche monde_base_254_171 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Seules une contradiction entre deux règles ou une impossibilité physique se signalent. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise** : base seule, niveaux 9 et 11, cellules en édition 1, aucune zone fine, aucun port au détail. Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`, telles quelles.

**Copie** : celle que l'orchestrateur te nomme au lancement, sur la branche qu'il te donne. Elle part de la branche de Wight et de ses remèdes (fusion de dfe30ca, seuil à la maille de la voie est). Rang : **63**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis ta copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : scratchpad, sous-dossier `angl_solent\`.

À lire, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` et `journal\` :
- le journal `monde_sources_254_171.md` : l'inventaire, accordé ; tu t'en sers, tu ne le refais pas ;
- les tâches et journaux de Wight : `monde_base_254_172`, `monde_raccord_254_172` (§ 3, bord Nord), `monde_recoupe_78fcd81`, `monde_mesures_253_172` (§ 4, bord Nord de Wight) ;
- le journal `monde_base_253_172` (Poole, `nm_odn` avec Swanage) ;
- `docs/30_monde.md` § 7.3.4, § 7.4.1, § 7.4.2, § 7.4.4, § 7.5.2, § 7.6.4, § 7.10.5, § 7.12, questions 45 et 59 ;
- l'en-tête de `outils/monde_socle/base_fonds.py` (`[[fonds.chenaux]]`, seuil à la maille).

**Écarts (§ 7.10.5)** : chaque écart est rangé dans sa classe (A à G) avec son chiffre. Un écart hors classe, par exemple un port simulé coupé de la mer à la BM ou un côté non sûr, **arrête la chaîne** : tu le remontes sans retouche.

## Phase 1 : préparation, sans chaîne du monde
0. **Départ** : `paquet --monde --controle` ; disque = manifeste, à la version que l'orchestrateur te dit.
1. **Téléchargement** (autorisé, sans compte, rangé) : `osm_geofabrik_hampshire`, à l'URL de l'inventaire. Lis la licence (ODbL) avant d'écrire sa ligne en fin de registre et sa ligne dans `TABLE`. Donne la taille et le MD5 publié par Geofabrik, vérifié.
2. **Secours EMODnet** : l'extrait commun `emodnet_bathymetrie_angleterre`, déjà sur le disque (décision du général). Ne télécharge rien d'EMODnet.
   - Fichier : `Monde\sources\telechargements\emodnet_bathymetrie_angleterre\emodnet_angleterre.tif`, 14 680 560 octets, 3504×998 px ; emprise de −2,1302 à 1,5198° E et de 50,1802 à 51,2198° N.
   - SHA-256 : `dbbb3774f793fec33682e3e82331f238efb123f0e946cadee483c8418ef91c8a`. Vérifie-le avant emploi.
   - La voie est l'a prouvé égal au bit à wight (307 582 pixels), poole (311 641) et beachy (307 582).
   - Les lignes de `TABLE` (`outils/monde_socle/telecharger.py`, en fin) et du registre (`sources/registre.csv`, en fin) sont à reprendre telles quelles du commit 14b8cb1 de `chantier/manche_angl_est_255` (`git show 14b8cb1`). Ajoute-les à la main, en fin de fichier : l'outil `registre` retrie tout le fichier.
   - Couture `base_brighton`/`base_wight` mesurée par la voie est, sur ton MNT 02246197 : égale au bit, 9 600 mailles de mer.
3. **Fenêtre** : une seule, sur toute la tuile : `base_solent`, zone **BSOL**, cellule **XX3SOLNT** en édition 1, rang 63. Transformateur exact. `[mentions]` complètes : OS, EMODnet, OSM et Geofabrik.
4. **Bords** :
   - **Sud** : les 86 sommets du côté Nord de `base_wight`.
   - **Est** (0,703125° O) : les 2 sommets du côté Ouest de `base_brighton` (voie est, commit 793575d) : NO [544076.01 ; 659178.45], SO [544489.69 ; 609905.24].
   - **Nord** : le bord du monde, à 51,1793430° N, avec des sommets aux multiples de 0,5' et aux bouts.
   - **Ouest** (1,40625° O) : un méridien à 2 sommets, que tu fixes et écris au compte rendu ; 9/253/171 les reprendra.
5. **Terre** : trait Overpass `solent_sussex` relevé à la PM95 du lieu ; relief OS Terrain 50, les 36 dalles de l'inventaire. `nm_odn` : la liste unique de la côte anglaise, celle de `base_poole` avec Swanage. **Rien de calculé n'y entre** : Portsmouth +0,15 et Southampton +0,17 servent seulement de recoupement au compte rendu. Prouve que les fenêtres faites gardent leurs octets (au moins `base_wight` et `base_poole`). Classe D aux bords Sud et Est.
6. **Reprise de `base_wight` au bord Sud** (à faire tel quel) : `rivieres` (relation/4091032, 50 m), `osm_eau` (Geofabrik `isle-of-wight`, plus `hampshire` et `west-sussex`), `voisinage`, `relief_odn`, `transformateur_exact`, `large_secours`, et les deux `[[fonds.chenaux]]` coupés par le bord :
   - Fishbourne : 3,0 m, axe à 6 points ;
   - Medina, de la Folly Inn à Newport : −1,6 m.
   Ces deux chenaux reprennent, aux mêmes valeurs et à la même source, la part de leur axe qui est dans ta tuile.
7. **Fonds** : HOMONIM NM ; le secours commun, avec le seuil à la maille. Dis quel jeu couvre quoi et ce qui reste comblé. Carte du SHOM : rien.
8. **Eau, § 7.5.2** : le classement de l'inventaire est accordé.
   - **Portsmouth** : chenal de 9,5 m (Pub 191, zéro des cartes), par `[[fonds.chenaux]]` si le MNT ne porte pas le dragage.
   - **Southampton Water** : chenal de 12,6 m (Pub 191). Fawley et Hamble Oil Terminal simulés. Le bord à 1,40625° O coupe les Eastern Docks : dis au compte rendu ce qui manque jusqu'à 9/253/171.
   - **Cowes et la Medina** : comme Wight.
   - **Langstone, Kendall's Wharf** : si le quai est relié à la mer à la BM, rien à faire. S'il est coupé, cherche une profondeur publiée (Pub 191, Langstone Harbour Board). Faute de source, arrête ce point et remonte-le avec son chiffre. Aucune profondeur inventée.
   - Le reste en décor ; aucun `[[plans_eau]]`. Écris tout dans `[eau.classement]`.
   - Pour chaque chenal : la source, son zéro tel qu'elle le dit, et la recoupe par le tirant d'eau publié des navires dite comme contrôle, pas comme motif d'arrêt. Seule la coupure d'un poste simulé à la BM arrête.
9. **Liaisons à prouver** (raccord de Wight, à faire ici) : Fishbourne et la Medina sont reliés à la mer par le Nord de leur bord. Montre dans ton MNT que les deux têtes de passerelle de Fishbourne et le bief de la Medina rejoignent la mer à la BM, la Medina à la PM95 jusqu'à Newport.
10. **Bord Nord de Wight**, trois points exposés (mesure `monde_mesures_253_172`, § 4) : l'égalité au bit du secours avec celui de Wight ; les 18 mailles EMODnet de la bande que le seuil à la maille change ; les 3 mailles comblées de la Medina, qui dépendent du rectangle. `base_couture base_wight base_solent` doit passer.
11. **ZH du lieu** (question 59, `monde.py` non touché) : dis ce qui passe au-dessus du ZH unique du monde.
12. **Tuiles de 11** : celles qui portent de la côte, et elles seules. Dis la distance à la côte de chacune des seize.
13. **Outils communs** : seulement aux conditions des règles des voies, toutes les autres fenêtres refaites aux mêmes octets. Dis chaque changement, fichier par fichier.
14. **Monde**, dans `config/monde.toml` (lignes de ta voie seulement) :
    - `base_solent = 63` après `base_poole = 62`, ou après `base_wight = 61` si Poole n'est pas dans ta branche ;
    - la fenêtre en fin de `base` ;
    - `[254, 171]` dans `tuiles_9` ;
    - les tuiles de 11 retenues ;
    - les commentaires datés.
15. Maître, MNT en deux passes aux mêmes octets, dérivés (le contrôle du groupe 1 doit passer), puis commit d'étape : « Monde, travail en cours vers 0.29.0 — tuile 9/254/171, préparation ».

**Fin de phase 1 : arrête-toi.** Écris le journal et rends la main en cinq lignes. La chaîne ne part que sur ordre de l'orchestrateur.

## Phase 2 : chaîne, sur ordre seulement
1. `grilles --controle` ;
2. `monde --tuile 9/254/171 --tuile 11/…/… --controle` ;
3. `donnees_moteur --monde --controle` ;
4. `paquet --monde --controle` ;
5. `recette --monde` ;
6. preuve ;
7. `monde --controle` ;
8. `paquet` de nouveau, à la même version.

Attendu : deux passes aux mêmes octets, recette CONFORME, preuve 27/27.

Ensuite :
- **cellules** : dis lesquelles changent et pourquoi ;
- **coutures** avec BWIG et BBRI ;
- **vues** dans `captures\monde_tuiles\` (préfixe `9_254_171_`), trois au plus : la tuile vue de haut, le Solent (Portsmouth et Southampton Water), la cellule relue avec XX3WIGHT.

**Commit** : identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, en-tête ETDEL sur tout fichier neuf, aucun MNT ni donnée tierce dans git. Plage de calme : arrête-toi à la fin de l'étape en cours si l'orchestrateur le dit. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni à `base.toml`, ni à `base_hastings.toml`.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_254_171.md`, 25 lignes au plus :
1. départ ;
2. fenêtre et bords (sommets Ouest) ;
3. terre, ODN et classe D ;
4. fonds ;
5. ZH du lieu ;
6. eau, port par port ;
7. liaisons de Fishbourne et de la Medina ;
8. bord Nord de Wight et couture ;
9. tuiles de 11 ;
10. outils communs ;
11. monde, recette, preuve ;
12. classes ;
13. pour Fable ;
14. commits ;
15. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.
