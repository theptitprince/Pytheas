<!-- ETDEL © 2026 — tâche monde_sources_254_171 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix.

Tu es un agent `monde_socle` de la **voie ouest de la côte anglaise** (base seule, niveaux 9 et 11, cellules `XX3…` en édition 1). Cette tâche est un **inventaire, en lecture seule** :
- **aucun téléchargement** ;
- aucun fichier écrit hors de ton scratchpad (sous-dossier `angl_ouest\`) et du journal ;
- aucune chaîne du monde lancée (PC partagé).

Copie de lecture : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest` (branche à 775406c ; n'y écris rien, un autre agent y travaille). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire :
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ;
- les journaux `monde_sources_254_172.md` et `monde_base_254_172.md` (Wight : le modèle le plus récent, avec `nm_odn`, EMODnet de secours, Geofabrik pour l'eau, `[[fonds.chenaux]]`, `voisinage`) ;
- `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.4.4, § 7.5.2, § 7.10.5, question 45 ;
- `sources/registre.csv` (Monde).

## Tuile 9/254/171
Bornes : `pyramide.bornes(9, 254, 171)`, soit 1,40625° O à 0,703125° O, de 50,7364° N au bord Nord de la tuile. Le monde s'arrête à 51,179° N : dis où la borne Nord de la tuile tombe par rapport à cette limite. La tuile couvre :
- Portsmouth, Gosport, Langstone et Chichester Harbour ;
- Southampton Water à l'est de 1,40625° O (Fawley, Hamble), Cowes et la Medina au nord du bord ;
- Wootton Creek (Fishbourne, chenal coupé par le bord Sud) ;
- Selsey, Bognor.

1. **Ce qui est déjà sur le disque** (`Monde\sources\telechargements\` et registre), jeu par jeu. Pour chacun, dis s'il couvre la tuile entière, en partie (avec l'emprise manquante) ou pas du tout :
   - trait de côte OSM (`solent_sussex` ou autre extrait Overpass) ;
   - eau OSM (Geofabrik : `isle-of-wight`, Hampshire, West Sussex) ;
   - dalles OS Terrain 50 de la terre ;
   - HOMONIM NM, avec les pixels de mer sans valeur, leur nombre et leur emprise ;
   - EMODnet (`emodnet_wight`, `angleterre_est`) ;
   - `maree/ZH.f32` et `PM95.f32` ;
   - carte SHOM de la collection ;
   - niveau moyen en ODN : la liste `nm_odn` de la côte anglaise (journal de Wight) et les marégraphes à y ajouter (Portsmouth, Southampton, Chichester), d'après CCO « Tide Predictions 2026 » ou PSMSL.
2. **Ce qui manque**, jeu par jeu, en tableau :
   - colonnes : nom, source, URL exacte, licence (ouverte, sans compte, sinon écarté et pourquoi), taille estimée, usage, sous-dossier prévu ;
   - seulement ce que le besoin justifie.
3. **Classement par § 7.5.2** (lu sur la carte ou les instructions nautiques, jamais demandé) des ports, rivières et plans d'eau de la tuile, en base seule. Points à couvrir :
   - **Portsmouth** (port de commerce et ferries vers la France et l'Espagne) ;
   - la part de **Southampton Water** dans la tuile (Fawley, chenal de Southampton) ;
   - **Cowes** et la Medina (Red Funnel East Cowes) ;
   - **Fishbourne** au nord du bord : reprise du chenal `[[fonds.chenaux]]` de `base_wight` ;
   - Gosport, Hamble, Langstone, Chichester Harbour, Bosham, Emsworth ;
   - pour chaque port de commerce : les navires, leur longueur et leur tirant d'eau publiés, le chenal balisé, sa profondeur publiée et la source de cette profondeur avec son zéro ;
   - tout bassin tenu par une écluse (`[[plans_eau]]`) ;
   - ce qui est simulé et ce qui reste en décor.
4. **Codes libres** proposés pour la fenêtre : zone de 4 caractères, cellule de 5 caractères, rang **63**. Vérifie-les sur toutes les branches `chantier/*`, les copies et les cellules du disque, **sans les écrire nulle part** ; la voie est utilise les rangs 90 et plus.
5. **Bords** :
   - Sud : les sommets du côté Nord de `base_wight` ;
   - Est, méridien 0,703125° O : la voie est fixe ces sommets dans `base_brighton` (9/255/171, rang 92, branche `chantier/manche_angl_est`), en partant du coin Nord-Est de Wight [544489.69, 609905.24]. Dis s'ils sont déjà écrits, sans rien en déduire d'autre ;
   - Nord : le bord du monde ou non ;
   - dis la taille de la tuile et si une seule fenêtre suffit, comme à Wight.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_sources_254_171.md`, 30 lignes au plus :
- ce qui est sur le disque ;
- les téléchargements, en tableau ;
- le classement des ports ;
- les codes ;
- les bords ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.
