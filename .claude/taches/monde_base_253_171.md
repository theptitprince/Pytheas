<!-- ETDEL © 2026 — tâche monde_base_253_171 (voie ouest de la côte anglaise, 30/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé. Toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Seules une contradiction entre deux règles ou une impossibilité physique se signalent. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise** : base seule, niveaux 9 et 11, cellules en édition 1, aucune zone fine, aucun port au détail. Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`, telles quelles.

**Copie** : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253_171`, branche `chantier/manche_angl_ouest_253_171`, partie de la tête de chantier/3D que l'orchestrateur te donne. Rang : **64**. Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis ta copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : scratchpad, sous-dossier `angl_253_171\`.

**Aucune chaîne lourde** : ETDEL essaie peut-être le simulateur. Pas de `grilles`, `monde`, `donnees_moteur`, `paquet --monde` (sauf le contrôle de départ), `recette` ni preuve.

À lire, dans `D:\CLAUDE_CODE\_SIMU\.claude\taches\` et `journal\` :
- le journal `monde_sources_253_171.md` : l'inventaire de la tuile, accordé ; tu t'en sers, tu ne le refais pas ;
- la tâche et les journaux du Solent : `monde_base_254_171`, `monde_complements_254_171`, `monde_chaine_254_171` (le modèle le plus récent) ;
- le journal `monde_base_253_172` (Poole, bord Nord) ;
- `docs/30_monde.md` § 7.3.4, § 7.4.1, § 7.4.2, § 7.4.4, § 7.5.2, § 7.6.4, § 7.10.5 (classes A à I), § 7.12, questions 45, 59 et 64 ;
- l'en-tête de `outils/monde_socle/base_fonds.py` (`[[fonds.chenaux]]`, seuil à la maille).

**Écarts (§ 7.10.5)** : chaque écart est rangé dans sa classe avec son chiffre. Un écart hors classe, par exemple un port simulé coupé de la mer à la BM, s'arrête : tu le remontes sans retouche.

## Phase 1 : préparation, sans chaîne du monde
0. **Départ** : `build\` est recopié par l'orchestrateur. `paquet --monde --controle` : le disque doit être égal au manifeste, à la version qu'il te dit. Les `mnt_maitre.tif` suivis par git doivent être égaux à HEAD (`git status` propre). Sinon arrête-toi.
1. **Sources** : tout est sur le disque (inventaire). Aucun téléchargement.
2. **Fenêtre** : une seule, sur toute la tuile : `base_southampton`, zone **BSOT**, cellule **XX3SOUTH** en édition 1, rang 64. Transformateur exact. `[mentions]` complètes : OS, EMODnet, OSM, Geofabrik. Ajoute aussi `"shom_balisage"` et `"osm_overpass_manche"` à `[mentions].registre`, sauf si une bouée de la fenêtre tombe au-dessus de la PM95 du lieu. Dans ce cas, n'ajoute rien et liste les bouées concernées.
3. **Bords** :
   - **Sud** : les 87 sommets du côté Nord de `base_poole`, repris de la branche `chantier/manche_angl_ouest_253` (b5e907f) par `git show`, sans la fusionner.
   - **Est** : les 2 sommets du côté Ouest de `base_solent` : [494900.24 ; 658995.91] et [494852.37 ; 609720.99].
   - **Ouest et Nord** : les bords du monde (2,109375° O et 51,1793430° N), avec des sommets aux multiples de 0,5' et aux bouts.
4. **Terre** : trait Overpass `dorset` et `solent_sussex`, relevé à la PM95 du lieu ; relief OS Terrain 50, les dalles de l'inventaire.
   - `nm_odn` : la liste unique de la côte anglaise, celle de `base_poole` avec Swanage. Rien de calculé n'y entre ; Southampton +0,17 sert seulement de recoupement.
   - Prouve que les fenêtres faites gardent leurs octets : au moins `base_wight` et `base_solent`.
   - Classe D au bord Est.
5. **Fonds** : HOMONIM NM ; l'extrait EMODnet commun en secours, avec le seuil à la maille. Dis quel jeu couvre quoi et ce qui reste comblé.
6. **Eau, § 7.5.2** : le classement de l'inventaire est accordé.
   - **Southampton** : le chenal du Test à 12,6 m (Pub 191), qui prolonge celui de `base_solent` aux mêmes valeurs et à la même source, jusqu'aux Western Docks et au Southampton Container Terminal (SCT). Les profondeurs des postes viennent du tableau des postes de la Pub 191, comme à Portsmouth. Marchwood est traité de même.
   - **Lymington** : ferries Wightlink de 62 m, calant 2,3 m. Si le poste est relié à la mer à la BM, rien à faire. S'il est coupé, décision du général (30/11) : prends la profondeur la plus prudente publiée par eOceanic pour le chenal des ferries, citée avec son zéro. Axe et largeur sont `# ESTIME`, avec leur méthode. Ne t'arrête que si le poste reste coupé à la BM malgré elle ; aucune profondeur inventée.
   - **Beaulieu** et le reste : en décor, aucun `[[plans_eau]]`. Écris tout dans `[eau.classement]`.
   - Chaque chenal porte sa source et son zéro tels qu'ils sont dits. La recoupe par le tirant d'eau publié est un contrôle, pas un motif d'arrêt.
7. **ZH du lieu** (question 59) : dis ce qui passe au-dessus du ZH unique du monde.
8. **Tuiles de 11** : celles qui portent de la côte, et elles seules. Dis la distance à la côte de chacune des seize.
9. **Monde**, dans `config/monde.toml` (lignes de ta voie seulement) :
   - `base_southampton = 64` après `base_solent = 63` ;
   - la fenêtre en fin de `base` ;
   - `[253, 171]` dans `tuiles_9` ;
   - les tuiles de 11 retenues ;
   - les commentaires datés.
10. Maître, MNT en deux passes aux mêmes octets, dérivés : le groupe 1 et le contrôle « carte jamais plus profonde que le MNT » doivent passer.
    - Si ce dernier contrôle échoue sur de l'eau en fil diagonal, c'est le défaut de Poole (question 64). Ne retouche rien et remonte le compte des mailles.
    - Fais la couture avec `base_solent` ; la mer doit être égale au bit, et un écart de comblé de mer d'au plus 0,10 m entre en classe I.
    - Mesure la couture avec `base_poole` sur son MNT de la branche 253 (7bf96e0d), sans la fusionner.
    - Puis commit d'étape : « Monde, travail en cours vers 0.29.0 — tuile 9/253/171, préparation ».

**Fin de phase 1 : arrête-toi.** Écris le journal et rends la main en cinq lignes. La chaîne ne part que sur ordre de l'orchestrateur, après Poole.

**Commit** : identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`), aucune mention de l'outil, aucune ligne Co-Authored-By, en-tête ETDEL sur tout fichier neuf, aucun MNT ni donnée tierce dans git, jamais de `mnt_maitre.tif`. N'arrête que tes propres processus. Pas de push. Ne touche ni à `outils/monde_socle/maree_*.py`, ni à `docs/`, ni à `base.toml`, ni à `base_hastings.toml`, ni aux outils communs.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_base_253_171.md`, 25 lignes au plus :
1. départ ;
2. fenêtre et bords ;
3. terre, ODN et classe D ;
4. fonds ;
5. ZH du lieu ;
6. eau, port par port ;
7. balisage et mentions ;
8. tuiles de 11 ;
9. dérivés et coutures (Solent, Poole) ;
10. classes ;
11. pour Fable ;
12. commit ;
13. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.
