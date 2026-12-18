<!-- ETDEL © 2026 — tâche : préparation des ports, lot de la nuit du 18 au 19/12/2026 (fiches de zone en brouillon, jeux communs du Sud, amers) -->
# Tâche : préparation des ports, lot de la nuit du 18 au 19/12/2026

Ordre d'ETDEL du 18/12/2026 (« on ne peut pas encore avancer dans les chantiers ? Si je laisse l'ordi tourner » puis « Yes » au lot proposé ; il se lève à 7 h le 19/12). Suite de `preparation_ports` (journal `.claude/taches/journal/preparation_ports.md`).

## Cadre, valable pour tous

- **Rien n'entre dans `main` ni dans `D:\CLAUDE_CODE\_SIMU_ESSAI`.** Le dépôt ne se modifie que dans le chantier `chantiers\preparation_ports` (branche `chantier/preparation_ports`), par une seule session. Les sessions de port n'écrivent que hors dépôt, dans `_SAUVEGARDE_SOURCES_SIMU\sources_monde\preparation\<port>\` et `...\releves_amers\<port>\`.
- **Silence de 23 h à 9 h** (l'ordinateur est dans la chambre d'ETDEL) : avant 23 h tout ce qui calcule (tests, 7z, empreintes, registre, images) ; après 23 h, navigateur, lecture et texte seulement, un script de quelques secondes au plus. Jamais de suite de tests complète, de Godot ni de construction.
- **Aucune prise de contrôle de l'écran, de la souris ni du clavier d'ETDEL** : pas d'outil de pilotage du bureau, pas de demande d'accès à ses applications. Boîte du pare-feu Windows : refuser.
- Aucun compte créé, aucune connexion. Téléchargements rangés aux sources et inscrits au registre ; un fichier d'essai par adresse avant un lot. Fichiers téléchargés jamais exécutés.
- Installations militaires en service (île Longue, base navale de Brest, arsenal de Cherbourg, base navale de Lorient, Indret) : aucune vue cherchée ni rangée ; les vues de la carte marine publique du SHOM ne sont pas visées (règle de l'orchestrateur, à valider par ETDEL).
- Le contour d'une zone, un gel, une validation d'aspect reviennent à ETDEL : tout ce qui est produit ici est un **brouillon**, marqué comme tel.
- Commits sous l'identité `theptitprince`, par variables d'environnement, sans mention de l'outil de développement ; pas de push. Jamais `python` nu : `Pytheas\.venv\Scripts\python.exe` ou l'environnement de `monde_production`.
- Fin : un seul compte rendu, à 5 h 30 au plus tard le 19/12.

## Lot 1 — jeux communs étendus au Sud (session du chantier, le soir)

But : que l'étape 2 de la procédure (`docs/30_monde.md` § 7.8.1) soit faite pour les jeux communs jusqu'à la limite Sud provisoire (47°00′ N) et à l'Ouest jusqu'à Ouessant, emprise visée du § 7.1. Manques relevés au journal `preparation_ports.md` § 6 : balisage OSM par Overpass, RGE ALTI à 25 m, Copernicus DEM, EMODnet, atlas de courants du SHOM, absents au Sud de 48°18′ N.

- Fichier touché : `Pytheas/monde_production/outils/monde_socle/telecharger.py` (table des jeux) ; ses essais s'il en a ; `Pytheas/monde_production/sources/registre.csv`.
- **Des jeux nouveaux, sous des noms et des dossiers nouveaux.** Ne changer ni la boîte d'un jeu existant ni `config/region_manche.toml` : l'extension de l'emprise de la région est une décision à part, avec ETDEL. Boîtes tirées du § 7.1 de `docs/30_monde.md`, citées en commentaire.
- Défaut ancien : la ligne `noaa_wmm2025` range sous `noaa_wmm/` alors que le dossier est `noaa_wmm2025/`. Chercher d'abord tous les lecteurs de ce chemin, corriger ensuite, dire au journal ce qui a été trouvé.
- Marée Copernicus : rien (compte Copernicus Marine, à ETDEL). LiDAR des amers de Loire-Atlantique : rien ce soir.
- Vérifications : essais de l'outil concernés seulement ; `git diff` du registre : les 321 lignes en place identiques (seul le tri peut les déplacer), lignes nouvelles à onze colonnes ; `python -m outils.monde_socle.registre` passé avant 23 h. Ce qui finit de se télécharger après 22 h 15 n'est pas inscrit : le dire au journal.
- Lecture des 112 archives Litto3D sans extraction (liste des fichiers par `7z l`, avant 23 h) : confiée à un sous-agent de l'orchestrateur, rapport dans `preparation\litto3d_contenu.md` ; le journal le résume.

## Lot 2 — brouillons des fiches de zone des seize ports (sessions de port, le soir)

Étape 1 de la procédure, faite après l'étape 2 (écart déjà dit à ETDEL). Chaque session écrit `preparation\<port>\fiche_zone_proposee.toml` sur le modèle du début de `config/zones/antifer.toml` : tables `[zone]`, `[emprise]` (rectangle calé sur les tuiles de 1 km, contour motivé sommet par sommet selon § 7.5.1 et § 7.5.2), `[echelles]`, `[s57]`, `[mnt]`, rien d'autre. En tête : « BROUILLON du 18/12/2026, contour non validé par ETDEL ». Avec elle `contour_propose.geojson` (WGS84) et, si elle est faite avant 23 h, `contour_propose.png` (le contour sur la carte ou l'orthophoto déjà rangée). **Aucun brouillon dans `config/zones/`** : un contour non validé ne doit entrer dans aucune production.

Codes et cellules attribués par l'orchestrateur (ESTIME, choix à valider ; distincts de tous ceux de `config/zones/`) :

| Dossier | Code | Cellule port | Cellule approche |
|---|---|---|---|
| dunkerque | DKQ | DKQPT | DKAPP |
| calais | CAL | CALPT | CAAPP |
| boulogne | BLG | BLGPT | BLAPP |
| le_treport | TRP | TRPPT | TRAPP |
| dieppe | DPE | DPEPT | DPAPP |
| fecamp (port) | FEC | FECPT | FEAPP |
| fecamp (parc éolien, s'il fait une zone à part) | PEF | PEFEC | — |
| caen_ouistreham | CAE | CAEPT | COAPP |
| cherbourg | CHB | CHBPT | CHAPP |
| granville | GRV | GRVPT | GRAPP |
| saint_malo | SML | SMLPT | SMAPP |
| roscoff | RSC | RSCPT | ROAPP |
| brest | BRS | BRSPT | BRAPP |
| concarneau | CCN | CCNPT | CCAPP |
| lorient | LRT | LRTPT | LOAPP |
| loire_estuaire | SNZ | SNZPT | SNAPP |
| nantes_loire | NTE | NTEPT | NTAPP |

Limite commune `loire_estuaire` / `nantes_loire` : x = 448 200 (2°01,0′ W), accordée entre les deux dossiers le 17/12 ; les deux fiches la reprennent, mêmes deux sommets.
Pour un port déjà dans la région, cohérence avec la fenêtre de base `config/zones/base_<port>.toml` (emprise, tuiles) dite dans la fiche.

## Lot 3 — amers sans image et documents manquants (sessions de port, la nuit)

Après le lot 2 : chaque session reprend sa liste (`releves_amers\<port>\`), cherche les vues des amers encore sans image et les documents de port manquants, les range, tient son relevé à jour. Navigateur et texte seulement.

## Ordres d'ETDEL donnés pendant le lot (18/12/2026 au soir)

- **Contour** : « on essaie de ne pas couper rue et bâtiments ? sinon c'est compliqué ». Règle inscrite à `docs/30_monde.md` § 7.5.2 règle 1 ; les seize contours sont repris : un bâtiment en entier dedans ou dehors, une rue longée en entier d'un côté, une traversée inévitable en travers et dite au motif du sommet. Deux zones jointives (estuaire de la Loire et Nantes) portent la même limite commune, sommet pour sommet.
- **Liste des amers** : « il faut trouver une liste des amers et bâtiments remarquables autour de chaque port ». Chaque `releves_amers\<port>\RAPPORT.md` reçoit une section « Bâtiments remarquables hors carte » : ce qui se voit du chenal et que la carte ne porte pas (gare maritime, capitainerie, silos, grues, ponts, écluses, front de mer, églises, tours, cheminées, éoliennes, réservoirs), chaque objet avec nature, position WGS84, hauteur, d'où il se voit, et la source de chaque valeur (LiDAR HD, BD TOPO, OSM, base Mérimée, site du port).
- **Google Earth** : « go Google Earth » puis « on faisait un dossier photo sous plusieurs angles pour recréer les amers ». Pour chaque objet, un sous-dossier `google_earth\` : quatre faces obliques, une vue depuis l'eau au relèvement d'approche, une verticale, un gros plan des matériaux et couleurs, Street View quand il existe ; relevé de chaque vue (date de l'imagerie, point visé, cap, altitude de l'œil). Navigateur intégré de la session seulement, sans compte, avant 23 h (Google Earth charge la carte graphique) ; vues de tiers, rangées au dossier de sauvegarde, jamais dans le dépôt.

## Clôture (orchestrateur, avant 6 h 30)

Journal `.claude/taches/journal/preparation_ports_nuit.md` (sur la branche du chantier), consignes à jour, `main` propre, compte rendu à ETDEL.

## Références

Documents utilisés : `docs/30_monde.md` (§ 7.1, § 7.5, § 7.8.1, § 7.13.3) ; `docs/90_organisation.md` (§ 14.6, § 15) ; `.claude/taches/journal/preparation_ports.md` ; `Pytheas/monde_production/config/zones/antifer.toml`.
Documents utiles : `.claude/taches/journal/amers_ports.md` ; `Pytheas/monde_production/sources/registre.csv` ; `_SAUVEGARDE_SOURCES_SIMU\LISEZMOI.md`.
