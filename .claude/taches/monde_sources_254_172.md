<!-- ETDEL © 2026 — tâche monde_sources_254_172 (voie ouest de la côte anglaise, 25/11/2026) -->
**Règles de travail (ETDEL, 24/11/2026, pour tous les agents)** : le plus petit changement complet ; réemploi de l'existant avant tout code neuf ; rien d'ajouté qui n'est pas demandé. Quand une règle ou une décision d'ETDEL couvre le cas, applique-la telle qu'elle est écrite. Le compte rendu finit par ce qui n'a pas été fait ou vérifié.

Tu tournes sans personne pour te répondre : ne pose aucune question, décide sur le défaut le plus fidèle, et note tes choix.

Tu es un agent `monde_socle` de la **voie ouest de la côte anglaise** (base seule, niveaux 9 et 11, cellules `XX3…` en édition 1). Cette tâche est un **inventaire, en lecture seule** : **aucun téléchargement**, aucun fichier écrit hors de ton scratchpad (sous-dossier `angl_ouest\`) et du journal. Aucune chaîne du monde lancée (PC partagé). Copie de lecture : `D:\CLAUDE_CODE\_SIMU\chantiers\manche_angl_ouest` (branche figée à 674e3b3, n'y écris rien). Python : `D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe`, `PYTHONPATH=.`, `PYTHONIOENCODING=utf-8`.

À lire : `D:\CLAUDE_CODE\_SIMU\.claude\taches\monde_voies_regles.md` ; journaux `monde_base_256_172.md` et `monde_raccord_256_172.md` (modèle de terre anglaise : Overpass, OS Terrain 50, ODN → NM, EMODnet) ; `docs/30_monde.md` § 7.3.4, § 7.4.2, § 7.5.2, question 45 ; `sources/registre.csv` (Monde).

## Tuile 9/254/172
Bornes : `pyramide.bornes(9, 254, 172)` (1,40625° O à 0,703125° O, 50,2893° N à 50,7364° N) : l'île de Wight au sud et à l'est, Spithead au nord-est, le large au sud.

1. **Ce qui est déjà sur le disque** (`Monde\sources\telechargements\` et registre) et couvre la tuile, jeu par jeu :
   - trait de côte OSM (extraits Overpass `osm_overpass_etendue` ou autres) ;
   - relief OS Terrain 50 : quelles dalles 10 km (SZ…) couvrent la terre de la tuile ;
   - HOMONIM NM, et `maree/ZH.f32` et `PM95.f32` jusqu'aux bords de la tuile ;
   - EMODnet ;
   - marégraphes et niveau moyen en ODN des ports de Wight et du Solent (pages déjà lues ou fichiers).
   Dis ce qui couvre la tuile entière, en partie (avec l'emprise manquante) ou pas du tout.
2. **Ce qui manque**, jeu par jeu, pour faire la tuile comme `base_beachy_head` : nom, source (organisme), URL exacte de téléchargement, licence (ouverte, sans compte ni inscription, sinon écarte-le et dis pourquoi), taille estimée, usage dans la tuile, sous-dossier prévu sous `sources\telechargements\`. Ne liste que ce que le besoin justifie, et rien sous compte.
3. **Classement par § 7.5.2** (lu sur la carte ou les instructions nautiques, jamais demandé) des ports, rivières et plans d'eau de la tuile, en base seule : ce qui est simulé et ce qui reste en décor, et tout bassin tenu par une écluse (`[[plans_eau]]`).
4. Codes libres proposés pour la fenêtre (zone 4 car., cellule 5 car.), vérifiés sur toutes les branches `chantier/*` et les copies, **sans les écrire nulle part**.

## Compte rendu
`D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_sources_254_172.md`, 30 lignes au plus : ce qui est sur le disque ; la liste des téléchargements, en tableau (nom, source, URL, licence, taille, usage) ; le classement des ports et plans d'eau ; les codes proposés ; ce qui n'a pas été fait ou vérifié. Termine par les références. Réponse finale : cinq lignes.
