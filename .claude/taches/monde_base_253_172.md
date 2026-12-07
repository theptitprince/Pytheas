<!-- ETDEL © 2026 — tâche monde_base_253_172 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite, même si une source locale suggère plus fin ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Seules une contradiction entre deux règles ou une impossibilité physique se signalent. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` du simulateur d'ETDEL (définition : `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`), dans la **voie ouest de la côte anglaise** (base seule, niveaux 9 et 11, cellules en édition 1, aucune zone fine, aucun port au détail). Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`, telles quelles.

**Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253`, branche `chantier/manche_angl_ouest_253`, partie de 775406c (Wight comprise, sur chantier/3D 0ce33c9). Elle est neuve. Recopie d'abord dans `build\`, par robocopy /MIR, le `build\` de `chantiers\manche_angl_ouest` (monde 9886dfbc3399), et les `maitres\base*\mnt_maitre.tif` de cette même copie. Ensuite, n'écris rien dans `chantiers\manche_angl_ouest` : un autre agent y travaille.

Rang : **62**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis ta copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : sous-dossier `angl_poole\` de ton scratchpad.

À lire, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` et `journal\` :
- le journal `monde_sources_253_172.md` : l'inventaire de cette tuile, accordé ; tu t'en sers, tu ne le refais pas ;
- la tâche et le journal `monde_base_254_172`, ainsi que `monde_raccord_254_172` s'il est écrit : Wight, le modèle à suivre (Overpass, OS Terrain 50, `nm_odn`, EMODnet de secours, `[[fonds.chenaux]]`, `voisinage`, classes) ;
- les journaux `monde_base_253_173` et `monde_raccord_253_173` (au sud) ;
- `docs/30_monde.md` § 7.3.4, § 7.4.1, § 7.4.2, § 7.4.4, § 7.5.2, § 7.6.4, § 7.10.5, § 7.12, questions 45 et 59 ;
- l'en-tête de `outils/monde_socle/base_fonds.py` (règle de `[[fonds.chenaux]]`).

**Écarts (§ 7.10.5)** : chaque écart est rangé dans sa classe (A à G) avec son chiffre. Un écart hors classe, par exemple un port simulé coupé de la mer à la BM ou un côté non sûr, **arrête la chaîne** : tu le remontes sans retouche.

## Phase 1 : préparation, sans chaîne du monde
0. **Point de départ** : après la recopie, `python -m outils.monde_s57.paquet --monde --controle`. Attendu : disque = manifeste, version **9886dfbc3399**. Sinon arrête-toi et dis-le.
1. **Téléchargement** (autorisé, sans compte) : `emodnet_bathymetrie_poole`, à l'URL du journal d'inventaire, dans `Monde\sources\telechargements\emodnet_bathymetrie_poole\emodnet_poole.tif`. Avant d'écrire sa ligne au registre (en fin de fichier) et sa ligne dans `TABLE` de `telecharger.py`, lis la licence et l'attribution EMODnet et cite-les. Donne la taille et le SHA-256.
2. **Fenêtre** : une seule, sur toute la tuile : `base_poole`, zone **BPOO**, cellule **XX3POOLE** en édition 1, rang 62. Transformateur exact. `[mentions]` complètes : OS « Contains OS data © Crown copyright and database right 2026 », EMODnet, OSM.
3. **Bords** :
   - Est : les 2 sommets du côté Ouest de `base_wight` ;
   - Sud : les 87 sommets du côté Nord de `base_large_hurd` ;
   - Ouest : le bord du monde, à 2,109375° O ;
   - Nord : fixé par toi, comme `base_wight` (borne sur la grille 1e-7°, arrondie vers le Nord, sommets aux multiples de 0,5' de longitude et aux bouts). Écris ces sommets au compte rendu : 9/253/171 les reprendra.
4. **Terre** : trait OSM des extraits Overpass `dorset` et `solent_sussex`, relevé à la PM95 du lieu ; relief OS Terrain 50, les 13 dalles de l'inventaire.
5. **ODN vers NM** : la liste `nm_odn` de la côte anglaise, celle de `base_wight`, à laquelle tu ajoutes Swanage Pier (+0,27 m OD, CCO « Tide Predictions 2026 », position ESTIME). Les fenêtres faites gardent leurs octets : prouve-le sur `base_wight` et `base_beachy_head`. Mesure la classe D sur le bord Est, contre `base_wight`.
6. **Fonds** : HOMONIM NM ; EMODnet Poole en secours de la frange, selon la règle de a7a68d1. Dis quel jeu couvre quoi et ce qui reste comblé. Carte du SHOM : rien (`France1-12` seule).
7. **Eau, § 7.5.2** : le classement de l'inventaire est accordé.
   - **Poole** est simulé par sa fonction de port de commerce (South Quay, source citée), pas par une ligne de ferry précise. `[[fonds.chenaux]]` va du Swash et du chenal principal jusqu'au poste de Hamworthy : 7,5 m publiés, zéro non dit pris au ZH du lieu, `# ESTIME`, en attente d'une carte ou d'une mesure d'ETDEL. L'axe suit les `fairway` et les portes du balisage OSM ; largeur `# ESTIME`.
   - **Yarmouth** est simulé : `[[fonds.chenaux]]` d'après eOceanic (2,0 à 2,5 m, `# ESTIME`), recoupé par le tirant d'eau publié des ferries Wightlink (2,3 m) plus un pied de pilote, comme Fishbourne. S'ils se contredisent, arrête-toi et dis-le.
   - Le reste est en décor ; pas de `[[plans_eau]]`. Écris-le dans `[eau.classement]`.
   - **Contrôle** : chaque poste simulé est en eau reliée à la mer à la BM.
8. **ZH du lieu** (question 59, `monde.py` non touché) : dis ce qui passe au-dessus du ZH unique du monde et entre au `terrain.glb`.
9. **Tuiles de 11** : celles qui portent de la côte, et elles seules. Dis la distance à la côte de chacune des seize.
10. **Outils communs** : seulement aux conditions des règles des voies, toutes les autres fenêtres refaites aux mêmes octets. Dis chaque changement, fichier par fichier.
11. **Monde**, dans `config/monde.toml` (lignes de ta voie seulement) :
    - `base_poole = 62` juste après `base_wight = 61` ;
    - la fenêtre en fin de la liste `base` ;
    - `[253, 172]` dans `tuiles_9`, triée par x dans la rangée y172 ;
    - les tuiles de 11 retenues ;
    - les commentaires datés « voie ouest (Angleterre), 27/11/2026 ».
12. Fais le maître, le MNT (deux passes aux mêmes octets) et les dérivés de la fenêtre, puis commit d'étape : « Monde, travail en cours vers 0.29.0 — tuile 9/253/172, préparation ».

**Fin de phase 1 : arrête-toi là.** Écris le journal (état de phase 1) et rends la main en cinq lignes. La chaîne du monde ne part que sur ordre de l'orchestrateur, qui t'enverra un message (PC partagé, chaînes alternées avec la voie est et « monde »).

## Phase 2 : chaîne, sur ordre seulement
1. `grilles --controle`, une seconde fois s'il s'arrête sur « fonds_25 change » ;
2. `monde --tuile 9/253/172 --tuile 11/…/… --controle` ;
3. `donnees_moteur --monde --controle` ;
4. `paquet --monde --controle` ;
5. `recette --monde` ;
6. preuve ;
7. `monde --controle` ;
8. `paquet --monde --controle` de nouveau, à la même version.

Attendu : deux passes aux mêmes octets, recette CONFORME, preuve 27/27. Lance en arrière-plan, par un script à garde `if __name__ == "__main__":`, ce qui dure plus de 10 min.

Ensuite :
- **cellules** : dis lesquelles changent et pourquoi (`terrain.glb` des voisines par bord ou par coin, catalogue, mentions) ;
- **coutures** avec LHURD et BWIG : mer égale au bit, isobathes jointives ;
- **vues** dans `D:\CLAUDE_CODE\_SIMU\captures\monde_tuiles\` (préfixe `9_253_172_`), trois au plus : la tuile vue de haut avec ses voisines, Poole (relief, côte et chenal), et la cellule neuve relue avec XX3LHURD et XX3WIGHT.

**Plage de calme** : si l'orchestrateur te dit de suspendre, arrête-toi à la fin de l'étape en cours. N'écris que dans ta copie, ton scratchpad, le dossier des vues, et `Monde\sources\telechargements\emodnet_bathymetrie_poole\`. N'arrête que tes propres processus. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni à `config/zones/base.toml`, ni à `base_hastings.toml`.

**Commit** sur `chantier/manche_angl_ouest_253`, après les contrôles :
- identité par la commande : `GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, et de même `GIT_COMMITTER_*` ;
- message en français, commençant par « Monde, travail en cours vers 0.29.0 — tuile 9/253/172 » ;
- aucune mention de l'outil de développement, aucune ligne Co-Authored-By ;
- en-tête ETDEL sur tout fichier neuf ; aucun MNT ni donnée tierce dans git.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_253_172.md`, 25 lignes au plus, dans cet ordre :
1. départ ;
2. fenêtre, codes et bords (sommets du bord Nord) ;
3. terre, relief, ODN et classe D ;
4. fonds par jeu, avec la licence EMODnet lue ;
5. ZH du lieu ;
6. eau : Poole, Yarmouth et le contrôle à la BM ;
7. tuiles de 11 ;
8. outils communs ;
9. fichiers du monde changés et pourquoi ;
10. monde, recette, preuve ;
11. classes ;
12. ce que Fable devra regarder au raccord ;
13. commits ;
14. ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.
