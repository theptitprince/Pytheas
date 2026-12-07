ETDEL © 2026 — tâche : le serveur Pytheas lit le monde en tuiles depuis `monde\manche\` (22/11/2026)

## But
Le serveur (moteur, fonds, marée, plans d'eau, radar, sondeur, cartes S-57 du poste instructeur) lit le monde `manche` depuis le dossier `monde\manche\` ; une tuile neuve déposée dans ce dossier (monde refait par `paquet --monde` chez Monde) est prise **au lancement de la séance suivante**, sans toucher au code ni à la configuration (décision d'ETDEL, 22/11/2026 : au lancement seulement, pas de rechargement à chaud, § 4.8). Puis le dossier d'essai embarque ce monde à chaque reconstruction (règle d'ETDEL, 22/11/2026).

## Copie et données
- Copie : `D:\CLAUDE_CODE\_SIMU\chantiers\pyramide`, branche `chantier/pyramide` (5b62681 : monde en tuiles + marée d'un monde, avancée sur `chantier/maree_monde`). Python : `.venv\Scripts\python.exe` de la copie.
- Monde à jour : `chantiers\pyramide\monde\manche\` (copie de `chantiers\3D\build\monde`, version 1c1ef0a3d43e : 187 tuiles, 14 cellules, `maree\`, `plans_eau.json`). Hors git (`monde/*/*`).
- Monde plus ancien pour la preuve « tuile neuve » : `chantiers\maree_monde\monde\manche\` (5fd0733d1a04, 174 tuiles). **Lecture seule** : recopie-le dans `chantiers\pyramide\monde\manche_174\` et travaille sur la recopie.
- Anciennes zones pour comparaison : `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\le_havre` et `port_2000` (lecture seule).
- Ports réseau : **47310/47311** (47300 est pris par l'orchestrateur de la marée). N'arrête que les processus que tu lances.
- Ne touche pas : `pytheas/commun/protocole.py` et `PROTOCOLE_RESEAU.md` (orchestrateur des défauts) ; `pytheas/commun/maree.py`, `pytheas/serveur/environnement/` (orchestrateur de la marée) ; `chantiers\3D`, `chantiers\maree_monde`, `Pytheas\monde\`, `_SIMU_ESSAI`.

## À faire, dans l'ordre
1. **Contrôle de la copie** : les fichiers de `monde\manche\` concordent avec le manifeste (`paquet.json` : présence et taille).
2. **Mesure, avant toute retouche** : serveur sans écran sur `manche` (scénario `manche_eflexer_maquette`, `--sans-instructeur`, une durée courte) : temps de chargement, mémoire (RSS) du serveur **et du processus radar** (qui charge aussi les fonds ; le démarrer comme le fait une cabine radar si besoin), marée et plans d'eau lus depuis le dossier du monde (pas par une variable d'essai), puis `python -m pytheas.outils.rejouer derniere` au bit près.
3. **Preuve « tuile neuve prise sans rien toucher »** : même code, même scénario, sur `manche_174` (renommé ou pointé sans modifier de code ni de configuration suivie) puis sur `manche` : nombre de tuiles et de cellules lues, fonds en un point d'une tuile présente seulement dans le monde à 187 tuiles. Dis comment tu as pointé `manche_174` ; si cela demande une retouche de code ou de config, c'est un défaut à corriger.
4. **Corriger seulement ce qui casse cette promesse ou ne tiendra pas** :
   - fonds lus d'après la liste de l'index du monde, plus par glob (`pytheas/commun/bathymetrie.py` ~l.450) : le moteur ne doit lire que ce que l'empreinte du rejeu compte ;
   - manifeste lu et contrôlé une seule fois (taille des fichiers) au chargement (`pytheas/commun/zone.py` ~l.654-657), au lieu d'être cru ou relu à chaque fichier ;
   - mosaïque de `fonds_25` (201,5 Mo en float32 aujourd'hui, boîte qui grandira à chaque tuile jusqu'à Dunkerque) : choisis d'après les mesures du point 2 (mosaïque par blocs, ou limitée à la boîte des niveaux fins…). **Physique d'abord** : les fonds rendus doivent rester identiques au bit près en tout point déjà servi, résultat déterministe ; aucune valeur réglée.
   - rien d'autre (pas de retrait du format 1 : la zone `essai` du banc s'en sert peut-être, vérifie et dis-le ; pas de sondes hors du monde au poste instructeur : décision à venir).
5. **Le Havre et Port 2000 dans `manche`** (ETDEL veut retirer les anciennes zones) : compare, sans rien corriger, les fonds des anciennes zones `le_havre` et `port_2000` à ceux de `manche` aux mêmes points (statistiques d'écart, au 1e-12 m attendu ou dis l'écart), les faces de quai et les 249 obstacles de contact. Un manque est un défaut de production de Monde : rapporte-le.
6. Si le point 5 est conforme : repointe sur `manche` les scénarios `le_havre_eflexer_maquette.toml`, `port_2000_eflexer_maquette.toml`, `port_2000_eflexer_eure.toml` (mêmes positions WGS84). Ne supprime aucune zone.
7. **Dossier d'essai** : `installation\construire.ps1` copie le monde de `D:\CLAUDE_CODE\_SIMU\Pytheas\monde\manche\` vers `<sortie>\Pytheas\monde\manche\` à chaque construction (miroir de ce seul sous-dossier, jamais de `monde\` entier : les autres dossiers qu'ETDEL y a posés restent). Vérifie aussi : `manche` a-t-il besoin d'un `zone.toml` suivi (exception `!monde/*/zone.toml` du `.gitignore`) ? Les rendus `carte\` que `rendre_monde` écrit dans `monde\manche\` : survivent-ils au miroir, sont-ils refaits quand une cellule change d'édition ? Corrige le plus simple. (Le chantier `consoles`, non fusionné, touche aussi `construire.ps1` : change le moins de lignes possible.)
8. **Essais** : les essais existants qui touchent zone, fonds, radar, marée passent ; banc d'essais complet en arrière-plan (`python -m pytheas.banc_essais --complet --rapport --sortie enregistrements\rapports\banc_monde_tuiles`), comparé au dernier rapport complet : tout écart est dit (les fiches du chalutier et des plages ont changé sur cette branche).
9. **Commit** sur `chantier/pyramide` : identité par la commande (`GIT_AUTHOR_NAME=theptitprince`, `GIT_AUTHOR_EMAIL=36377563+theptitprince@users.noreply.github.com`, de même `GIT_COMMITTER_*`) ; message en français « Pytheas, travail en cours vers 0.29.0 — monde en tuiles : … » ; aucune mention de l'outil de développement, aucune ligne Co-Authored-By ; en-tête ETDEL sur tout fichier neuf ; aucune donnée de monde ni outil de test dans git. Pas de push, pas de fusion.

## Règles
`CLAUDE.md` (règles absolues 1, 5, 7, 8, 9) ; `docs/00_cadre.md` § 4.8 ; `docs/30_monde.md` § 7.12. Scripts de mesure dans le scratchpad, sous-dossier `pytheas_tuiles\`. Rien d'inventé.

## Rapport
Dans `.claude\taches\journal\pytheas_monde_tuiles.md`, 50 lignes au plus : mesures avant/après (temps, RSS serveur et radar), preuve 174 → 187, ce qui a été corrigé (fichiers, lignes), comparaison Le Havre / Port 2000, état du banc, commit, ce qui n'a pas été vérifié. Terminé par une liste de références.
