<!-- ETDEL © 2026 — tâche : dossier de préparation de la zone fine de chaque port de commerce (17/12/2026) -->
# Dossier de préparation de la zone fine d'un port

Une sous-session par port. Rien n'est écrit dans le dépôt, pas de git : tout va, hors dépôt, dans `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde\preparation\<port>\`, document principal `PREPARATION.md`. L'orchestrateur en tire le journal commun.

## Demande d'ETDEL (17/12/2026)
Seize ports de commerce validés, de Dunkerque à Nantes, à préparer pour les prochains chantiers du monde. « Tu lances un max de sous-sessions, il faut que ça avance le plus vite possible dans les travaux préparatoires. »

## Partage du travail, pour ne pas se marcher dessus
- Le 17/12 au soir, les amers et leurs vues de référence de ce port sont relevés par un sous-agent d'une session de secteur, dans `sources_monde\releves_amers\<port>\` : **ne pas y écrire ce soir**.
- Le 18/12 à partir de 9 h, sur le message de l'orchestrateur, cette session reprend aussi les amers du port, d'après le `RAPPORT.md` laissé (`.claude\taches\amers_ports.md`).

## À lire d'abord
`CLAUDE.md` (règles 9 et 10) ; `docs\30_monde.md` § 7.1 (région), § 7.4 (sources, registre), § 7.5.2 (zone fine, tuiles, classement des bassins), § 7.8.1 étapes 1 et 2 (fiche, sources) ; le rapport de collecte du secteur, `chantiers\collecte_<secteur>\.claude\taches\journal\collecte_ports_<secteur>.md` (fiche du port, vues de la carte du SHOM déjà assemblées et où elles sont) ; `Pytheas\monde_production\sources\registre.csv` ; ce qui existe déjà pour le port dans `sources_monde` (`telechargements`, `etdel`, `releves_amers`).

## Le dossier, section par section (chaque valeur avec sa source ; ce qui n'est pas trouvé est dit)
1. **Emprise proposée de la zone fine** : le port, ses bassins de commerce, son chenal et ses approches jusqu'à la bouée d'atterrissage ou la station de pilotage ; en WGS84 et en Lambert Manche (par `Pytheas\pytheas\commun\geo.py`, jamais à la main) ; dans le monde livré ou non ; si la règle du § 7.5.2 s'applique simplement, la liste des tuiles, sinon l'emprise seule.
2. **Postes à quai et ouvrages** : quais et postes de commerce (nom, longueur, cote ou tirant d'eau admis, trafic), écluses et sas (dimensions, seuils), ponts mobiles, chenal (largeur, cote d'entretien), zones d'évitage, digues ; d'après les instructions nautiques (`telechargements\msi_nga`), la carte du SHOM assemblée, et les documents ouverts du port (règlement, plan, avis) cités avec leur adresse.
3. **Ce qui pèse sur la manœuvre** : station de pilotage, navire maximal, fenêtres de marée, courants signalés, remorquage, zones réglementées ; d'après les mêmes sources.
4. **Sources ouvertes pour produire la zone** (§ 7.4) : pour chaque jeu de la procédure (LiDAR HD, Litto3D, MNT de façade, BD TOPO, BD ORTHO, OSM, Balisage maritime et épaves du SHOM, sites RAM), ce qui couvre l'emprise, ce qui est déjà téléchargé, et ce qui manque avec sa référence exacte (adresse, dalles ou département, taille estimée). Finir par **une seule liste des téléchargements à lancer**, sans rien lancer : l'orchestrateur les groupe.
5. **Ce qu'ETDEL a déjà fourni** pour ce port (`sources_monde\etdel`, `releves_amers`) : inventaire.
6. **Difficultés prévisibles** pour la production (port à marée ou à flot, canal, écluses, fleuve, emprise hors du monde livré, données absentes) et questions pour ETDEL, chacune avec un défaut proposé.
En tête, un « État pour une reprise » ; à la fin, les références (documents utilisés, puis documents utiles).

## Règles
- Aucun compte, aucune connexion, aucun formulaire. Navigateur intégré seulement ; aucune prise de contrôle de l'écran, de la souris ni du clavier d'ETDEL (pas d'outil computer-use, aucune demande d'accès à ses applications). Si le navigateur demande d'autoriser un site, le dire en une ligne à l'orchestrateur et passer à une autre source.
- Aucun fichier du dépôt `D:\CLAUDE_CODE\_SIMU` n'est créé ni modifié ; pas de git. Aucun gros téléchargement : seulement de petits documents (plan ou règlement de port en PDF), rangés dans le dossier du port avec leur source ; rien d'exécuté.
- Rien n'est inventé ni reconstitué de mémoire.
- Aucun travail entre 23 h et 9 h : tour fini à 22 h 45 au plus tard, `PREPARATION.md` à jour (regarder `date`). Pas de calcul lourd.

## Références
Documents utilisés : `CLAUDE.md` ; `docs/30_monde.md` § 7.1, § 7.4, § 7.5.2, § 7.8.1 ; `.claude/taches/collecte_ports.md` ; `.claude/taches/amers_ports.md`.
Documents utiles : `docs/90_organisation.md` § 15 (décisions du 17/12/2026) ; `Pytheas/monde_production/sources/registre.csv`.
