<!-- ETDEL © 2026 — tâche monde_sources_253_171 (voie ouest de la côte anglaise, 30/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix.

Tu es un agent `monde_socle` de la **voie ouest de la côte anglaise** : base seule, niveaux 9 et 11, cellules `XX3…` en édition 1. Cette tâche est un **inventaire, en lecture seule** :
- aucun téléchargement ;
- aucun fichier écrit hors de ton scratchpad (sous-dossier `angl_253_171\`) et du journal ;
- aucune chaîne du monde lancée (ETDEL essaie peut-être le simulateur).

Copies de lecture, où tu n'écris rien :
- `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_253` : Poole, branche à b5e907f, non fusionnée dans chantier/3D ;
- `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest_171` : le Solent ; un autre agent y travaille.

Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire :
- `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ;
- les journaux `monde_sources_254_171.md`, `monde_base_254_171.md`, `monde_complements_254_171.md` (Solent, le modèle le plus récent) et `monde_base_253_172.md` (Poole, bord Nord) ;
- `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.4.4, § 7.5.2, § 7.10.5, questions 45 et 59 ;
- `sources/registre.csv` (Monde).

## Tuile 9/253/171
Bornes : `pyramide.bornes(9, 253, 171)`, soit de 2,109375° O à 1,40625° O, et de 50,7364552° N à la borne Nord de la tuile. Le monde s'arrête à 2,109375° O et à 51,1793430° N. Elle couvre :
- les docks de Southampton (Western et Eastern Docks, à l'ouest de 1,40625° O), le Test et Marchwood ;
- Hythe, Beaulieu River, Lymington, Keyhaven et Hurst ;
- la côte de la New Forest ;
- au Nord, de la terre jusqu'au bord du monde.

1. **Ce qui est déjà sur le disque** (`Monde\sources\telechargements\` et registre), jeu par jeu. Pour chacun, dis s'il couvre la tuile entière, en partie (avec l'emprise manquante) ou pas du tout :
   - trait de côte OSM (`solent_sussex`, `dorset` ou autre extrait Overpass) ;
   - eau OSM (Geofabrik : `hampshire`, `dorset`, `isle-of-wight`) ;
   - dalles OS Terrain 50 ;
   - HOMONIM NM, avec les pixels de mer sans valeur ;
   - EMODnet commun (`emodnet_bathymetrie_angleterre`) ;
   - `maree/ZH.f32` et `PM95.f32` ;
   - la liste `nm_odn` de la côte anglaise (celle de Poole avec Swanage), avec les marégraphes de la tuile (Lymington y est déjà ; Southampton +0,17 n'est qu'un recoupement).
2. **Ce qui manque**, jeu par jeu, en tableau :
   - colonnes : nom, source, URL exacte, licence (ouverte, sans compte, sinon écarté et pourquoi), taille estimée, usage, sous-dossier prévu ;
   - seulement ce que le besoin justifie.
3. **Classement par § 7.5.2** des ports, rivières et plans d'eau de la tuile, en base seule, lu sur les instructions nautiques (Pub 191) et les sites des ports, jamais demandé :
   - **Southampton** : les Western Docks (conteneurs, croisières, Mayflower et City Cruise Terminals) et la part des Eastern Docks à l'ouest du bord, Marchwood, le chenal du Test ;
   - **Lymington** : les ferries Wightlink vers Yarmouth ; leur longueur et leur tirant d'eau publiés, le chenal balisé et sa profondeur publiée ;
   - Hythe, Beaulieu, Keyhaven, Hurst ;
   - pour chaque port de commerce ou de ferry : navires, chenal balisé, profondeur publiée, source et zéro ;
   - tout bassin à écluse (`[[plans_eau]]`) ;
   - ce qui est simulé et ce qui reste en décor ;
   - les chenaux de la Pub 191 déjà posés par le Solent (Southampton 12,6 m, Test Quays 7,1 m, Ocean Dock 10,2 m) et coupés par le bord Est : leur part dans cette tuile.
4. **Codes libres** proposés : zone de 4 caractères, cellule de 5 caractères, rang **64**. Vérifie-les sur toutes les branches `chantier/*`, les copies et les cellules du disque, **sans les écrire nulle part** ; la voie est utilise les rangs 90 et plus.
5. **Bords** :
   - Sud : les 87 sommets du côté Nord de `base_poole`, sur la branche chantier/manche_angl_ouest_253, non fusionnée. Dis ce qu'il faut pour que cette tuile parte avant ou après Poole.
   - Est : les 2 sommets du côté Ouest de `base_solent`, [494900.24 ; 658995.91] et [494852.37 ; 609720.99] ;
   - Ouest et Nord : les bords du monde.
   - Dis si une seule fenêtre suffit.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_sources_253_171.md`, 30 lignes au plus :
- ce qui est sur le disque ;
- les téléchargements, en tableau ;
- le classement des ports ;
- les codes ;
- les bords et la dépendance à Poole ;
- ce qui n'a pas été fait ou vérifié.

Termine par les références. Réponse finale : cinq lignes.
