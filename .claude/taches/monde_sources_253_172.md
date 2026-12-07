<!-- ETDEL © 2026 — tâche monde_sources_253_172 (voie ouest de la côte anglaise, 27/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix.

Tu es un agent `monde_socle` de la **voie ouest de la côte anglaise** (base seule, niveaux 9 et 11, cellules `XX3…` en édition 1). Cette tâche est un **inventaire, en lecture seule** :
- **aucun téléchargement** ;
- aucun fichier écrit hors de ton scratchpad (sous-dossier `angl_ouest\`) et du journal ;
- aucune chaîne du monde lancée (PC partagé).

Copie de lecture : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest` (branche à 775406c ; n'y écris rien, un autre agent y travaille). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire :
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ;
- les journaux `monde_sources_254_172.md` et `monde_base_254_172.md` (Wight : le modèle le plus récent, avec `nm_odn`, EMODnet de secours, Geofabrik pour l'eau, `[[fonds.chenaux]]`) ;
- `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.4.4, § 7.5.2, § 7.10.5, question 45 ;
- `sources/registre.csv` (Monde).

## Tuile 9/253/172
Bornes : `pyramide.bornes(9, 253, 172)` (2,109375° O à 1,40625° O, 50,2893° N à 50,7364° N ; 2,109375° O est le bord Ouest du monde). Elle couvre l'île de Purbeck, Poole et sa baie, Bournemouth, Christchurch, Hurst, les Needles, l'ouest de Wight (Yarmouth) et Lymington.

1. **Ce qui est déjà sur le disque** (`Monde\sources\telechargements\` et registre), jeu par jeu. Pour chacun, dis s'il couvre la tuile entière, en partie (avec l'emprise manquante) ou pas du tout :
   - trait de côte OSM (`solent_sussex` ou autre extrait Overpass) ;
   - eau OSM (Geofabrik : `isle-of-wight`, et un extrait du Dorset ou du Hampshire s'il existe) ;
   - dalles OS Terrain 50 de la terre ;
   - HOMONIM NM, avec les pixels de mer sans valeur, leur nombre et leur emprise ;
   - EMODnet (`emodnet_wight` couvre-t-il la frange ?) ;
   - `maree/ZH.f32` et `PM95.f32` ;
   - carte SHOM de la collection ;
   - niveau moyen en ODN : la liste `nm_odn` de la côte anglaise (journal de Wight), et les marégraphes proches à y ajouter (Poole, Bournemouth, Christchurch, Swanage), d'après CCO « Tide Predictions 2026 » ou PSMSL.
2. **Ce qui manque**, jeu par jeu, en tableau :
   - colonnes : nom, source, URL exacte, licence (ouverte, sans compte, sinon écarté et pourquoi), taille estimée, usage, sous-dossier prévu ;
   - seulement ce que le besoin justifie.
3. **Classement par § 7.5.2** (lu sur la carte ou les instructions nautiques, jamais demandé) des ports, rivières et plans d'eau de la tuile, en base seule. Points à couvrir :
   - **Poole** : port de commerce, ferries de Brittany Ferries et de Condor ; simulé sur le principe, accordé. Donne les navires, leur longueur et leur tirant d'eau publiés, le chenal balisé, sa profondeur publiée et la source de cette profondeur avec son zéro, et si `[[fonds.chenaux]]` s'impose comme à Fishbourne ;
   - Yarmouth (ferry Wightlink de Lymington), Lymington, Christchurch, Swanage, Studland, Keyhole, la rivière Beaulieu si elle entre, Hurst ;
   - tout bassin tenu par une écluse (`[[plans_eau]]`) ;
   - ce qui est simulé et ce qui reste en décor.
4. **Codes libres** proposés pour la fenêtre : zone de 4 caractères, cellule de 5 caractères, rang **62**. Vérifie-les sur toutes les branches `chantier/*`, les copies et les cellules du disque, **sans les écrire nulle part** ; la voie est utilise les rangs 90 et plus.
5. **Bords** :
   - Est : les sommets du côté Ouest de `base_wight` (fiche `config/zones/base_wight.toml`) ;
   - Sud : les sommets du côté Nord de la fenêtre de 9/253/173 (`base_large_hurd`) ;
   - dis s'il y a d'autres fenêtres au contact ;
   - le bord Ouest est le bord du monde.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_sources_253_172.md`, 30 lignes au plus :
- ce qui est sur le disque ;
- les téléchargements, en tableau ;
- le classement des ports ;
- les codes ;
- les bords ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.
