<!-- ETDEL © 2026 — tâche monde_recoupe_254_172 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé ; toute part de cette tâche que le besoin ne justifie pas, conteste-la avant de la faire. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite ; l'écart au réel se dit au compte rendu comme écart connu et accepté, sans exception codée ni question. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix dans ton compte rendu.

Tu es l'agent `monde_socle` (définition `D:\CLAUDE_CODE\_SIMU\.claude\agents\monde_socle.md`) de la **voie ouest de la côte anglaise**. Règles des voies : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md`. Copie `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest`, branche `chantier/manche_angl_ouest` (775406c). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe` depuis la copie, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`. Scripts de mesure : scratchpad, sous-dossier `angl_ouest\`.

À lire : journaux `monde_base_254_172` et `monde_raccord_254_172` (Medina, § 8 ; XX3SEINE, § 9), et la preuve `.claude\taches\journal\monde_base_254_172_preuve_derives.txt`. Lis aussi l'en-tête de `outils/monde_socle/base_fonds.py` (`[[fonds.chenaux]]`) et `docs/30_monde.md` § 7.10.5.

## 1. Recoupe sur chantier/3D
Fusionne `chantier/3D` au SHA **<SHA donné par l'orchestrateur>**. Ce SHA porte la question 59, `base_tuile`, `octets.py` et la date fixe des `.gpkg`. Résous les conflits en gardant chantier/3D, avec les seuls ajouts de la voie ouest. Ne touche ni à `config/zones/base.toml` ni à `base_hastings.toml`. Recopie ensuite `build\` depuis la copie que l'orchestrateur te nommera (robocopy /MIR), avec les `maitres\base*\mnt_maitre.tif` qui y manquent. Enfin, `paquet --monde --controle` : attendu disque = manifeste, à la version de ce monde, dite par l'orchestrateur.

## 2. Medina jusqu'à Newport (décision de l'orchestrateur général, 27/11/2026, règle d'ETDEL du 26/11 appliquée telle quelle)
Dans `config/zones/base_wight.toml`, ajoute un `[[fonds.chenaux]]` de la Folly Inn au quai de Newport :
- cote publiée « Newport dries 1.6 m » (IoW Council), soit `profondeur = -1.6` sous le ZH du lieu. Cite la source et son zéro tel qu'elle le dit ;
- axe sur l'eau OSM de la Medina (`relation/4091032`), `# ESTIME` ;
- largeur `# ESTIME`, au plus celle du lit OSM.

**Aucun changement de code.** Si `fonds_chenaux` refuse une profondeur négative ou la traite autrement que z = min(z, ZH du lieu + 1,6), arrête-toi et dis-le. Contrôle : la Medina forme un seul bief, de la Folly Inn au quai de Newport, en eau à la PM95. Elle reste asséchante à la BM, comme le réel. MNT en deux passes aux mêmes octets.

## 3. Chaîne (une seule, sur ordre de l'orchestrateur seulement : il te l'enverra)
1. `grilles --controle`, une seconde fois s'il s'arrête sur « fonds_25 change » ;
2. `monde --tuile 9/254/172` et les cinq tuiles de 11 du journal, avec `--controle` ;
3. `donnees_moteur --monde --controle` ;
4. `paquet --monde --controle` ;
5. `recette --monde` ;
6. preuve ;
7. `monde --controle` ;
8. `paquet` de nouveau, à la même version.

Attendu : deux passes aux mêmes octets, recette CONFORME, preuve 27/27. Lance en arrière-plan ce qui dure plus de 10 min. Si la chaîne de `base_balisage` est arrivée par chantier/3D, lance `python -m outils.monde_s57.base_balisage --zone base_wight --compter`. S'il trouve des objets, ajoute `"shom_balisage"` et `"osm_overpass_manche"` à `[mentions].registre` de la fiche, avant la chaîne.

## 4. Preuve des dérivés, complétée
Refais la preuve sur le monde recoupé : quelles cellules changent face au monde de chantier/3D, et pourquoi. Pour XX3SEINE, dis :
- le sommet retiré ;
- l'isobathe de 20 m refermée ;
- **pourquoi 24 isobathes changent de LNAM à géométrie égale** : trouve dans `derives.py` ou `exporteur.py` d'où vient le rang qui fait le LNAM, et dis si ce décalage est l'effet attendu de la fermeture ou un défaut.

Mets la preuve à jour dans `.claude\taches\journal\monde_base_254_172_preuve_derives.txt`.

## Commit
Sur `chantier/manche_angl_ouest`, après les contrôles :
- message « Monde, travail en cours vers 0.29.0 — tuile 9/254/172 : recoupe sur chantier/3D (<SHA>), Medina jusqu'à Newport au fond publié » ;
- identité theptitprince par la commande (`GIT_AUTHOR_*` et `GIT_COMMITTER_*`) ;
- aucune mention de l'outil, aucune ligne Co-Authored-By.

Plage de calme : arrête-toi à la fin de l'étape en cours si l'orchestrateur le dit. N'écris que dans ta copie, ton scratchpad, la preuve et le journal. N'arrête que tes propres processus.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_recoupe_254_172.md`, 15 lignes au plus :
1. recoupe et départ ;
2. Medina : chiffres et contrôle ;
3. balisage ;
4. chaîne, monde, recette, preuve ;
5. cellules changées et pourquoi, dont les LNAM ;
6. commit ;
7. ce qui n'a pas été fait ou vérifié.

Références à la fin. Réponse finale : cinq lignes.
