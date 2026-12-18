<!-- ETDEL © 2026 — organisation du développement et feuille de route, consignes communes à tous les projets du simulateur (document de travail, non publié) -->
# Pytheas — Organisation et feuille de route

Lu par tous les agents, avec `CLAUDE.md` et le document 00 : projets, agents, chantiers, travail avec ETDEL, ordre des versions.

## 14. Organisation du développement

### 14.1 Projets et agents

`D:\CLAUDE_CODE\_SIMU` est un seul dépôt git, GitHub privé `theptitprince/Pytheas`, qui porte trois projets ; un quatrième, Gnomon, a son dépôt à part :

| Projet | Contenu | Où |
|---|---|---|
| `Pytheas` | Serveur de simulation (Python) et exploitation : le code et ce qui est validé (`monde\<zone>\`, `navires\<id>\`, `modeles_tiers\`) | `_SIMU\Pytheas` |
| `Phileas` | Poste de conduite et poste instructeur (Godot 4) | `_SIMU\Phileas` |
| `Monde` | Production du monde S-57 et 3D selon la procédure de référence (document 30), outillage Python ; ses livrables validés entrent dans `Pytheas\monde\<zone>\` | `_SIMU\Pytheas\monde_production` |
| `Gnomon` | Pupitre matériel (§ 12) | dépôt privé `theptitprince/Gnomon`, `_SIMU\Gnomon` |

Communs, dans le dépôt : `docs\` (consignes, `recherches\`, `captures\` sélection), `.claude\`, `CLAUDE.md`, `LISEZMOI.md`, `REPRISE.md`, `chantier.py`, `nouveau_chantier.bat`. Hors dépôt : `chantiers\` (§ 14.3), `captures\`, `outils\` (Blender, JDK, SDK Android). Disposition détaillée : document 00, § 4.6.

Les agents servent au développement ; à l'exécution, tout est du Python et du GDScript déterministes. Chaque agent, sauf le principal, a une définition qui reprend son périmètre ci-dessous et ses documents. L'agent principal dirige les autres : il avance sans attendre sur ce qui ne demande pas le jugement d'ETDEL et regroupe ce qui l'attend (§ 14.6).

| Agent | Projet | Périmètre (fichiers possédés) | Domaine |
|---|---|---|---|
| **principal** | Pytheas, communs | `pytheas/commun/` (`types.py`, `protocole.py`, `PROTOCOLE_RESEAU.md`, `exemples_protocole/`, `geo.py`, `chemins.py`…) ; `pytheas/serveur/` hors physique, `environnement/`, `capteurs/`, `pilote.py`, `trafic/` et `scenario/` ; registre `pytheas/serveur/physique/__init__.py` ; `supervision/`, `lanceur/` ; `pytheas/outils/` hors outils des navires ; `monde\` (intégration des livrables) ; `installation/`, `pyproject.toml`, README, `CHANGELOG.md`, `.gitignore`, `.gitattributes`, `lancer_pytheas.bat`, `config_locale.exemple.toml` ; communs de `_SIMU` (`docs\`, `CLAUDE.md`, `LISEZMOI.md`, `chantier.py`, `nouveau_chantier.bat`, définitions d'agents) ; fusion dans `main` | 00 |
| `hydro` | Pytheas | `pytheas/serveur/physique/` : `coque_mmg.py`, `roulis.py`, `petits_fonds.py`, `berge.py`, `contact.py` (houle et interactions à venir) ; coefficients de coque publiés des fiches `navires/<id>/navire.toml` | 10 |
| `propulsion` | Pytheas | `helices.py`, `quatre_quadrants.py`, `wageningen_b.py`, `machine.py`, `safrans.py`, `propulseurs_lateraux.py` (mouillage, amarrage et propulsion azimutale à venir) ; données publiées de propulsion, de gouverne et d'apparaux des fiches | 10 |
| `environnement` | Pytheas | `pytheas/serveur/environnement/`, `pytheas/serveur/physique/vent.py` | 10 |
| `validation` | Pytheas | `pytheas/banc_essais/` hors `fiches.py` et `fiches_pdf.py` ; rapports du banc. **Indépendant de `hydro` et `propulsion`** : écrit les essais à partir des documents et des publications, jamais du code testé | 10 |
| `capteurs` | Pytheas | `pytheas/serveur/capteurs/` (radar à venir), `pytheas/serveur/pilote.py` | 20 |
| `scenarios` | Pytheas | `pytheas/serveur/trafic/`, `pytheas/serveur/scenario/` | 50 |
| `navires` | Pytheas, Phileas | `navires/<id>/` (fiche hors coefficients publiés de `hydro` et `propulsion` : identification, `[estimation]`, `[modele_3d]`, `[fiche]`, yeux et plages ; `modele_importe.glb`, `manifeste.json`, vues de la fiche) ; `pytheas/outils/estimer_navire.py`, `holtrop.py`, `importer_modele.py`, `modele3d_*.py` ; `pytheas/banc_essais/fiches.py`, `fiches_pdf.py` ; `modeles_tiers/` ; Phileas : `navires3d/`, `outils/exporter_navire.gd` | 40 |
| `interface` | Phileas | `project.godot`, `socle/`, `reseau/`, `entrees/`, `poste/` hors `vue3d/` et `passerelle_3d.gd` (conning, commandes, appareils, instruments, cartes 2D et ECDIS, accueil, configuration des écrans), `addons/` ; `Pytheas\bibliotheque\cabines\` | 50, 20 |
| `rendu3d` | Phileas | `poste/vue3d/`, `poste/passerelle_3d.gd` | 50, 30 |
| `instructeur` | Phileas | `instructeur/` (carte marine, configurateur de cabine, environnement, trafic) ; éditeurs (J23) | 50 |
| `gnomon` | Gnomon | tout le dépôt : `electronique/`, firmware, `NOMENCLATURE.md`, notice, `REQUETES_PHILEAS.md` ; code du joystick dans Phileas à son heure (J25), avec `interface` | 50 (§ 12) |
| `monde_socle` | Pytheas (`monde_production`) | socle géo et marée, données et outils, pas le module d'exécution (module géo et marée dans `pytheas/commun/`, de l'agent principal, employé par la production du monde) : `monde_production\config/region_manche.yaml`, registre et téléchargement des sources (`monde_production\sources/registre.csv`), `monde_production\maree/` (scénarios VE et ME, liste des ports de marée) | 30 |
| `monde_s57` | Pytheas (`monde_production`) | maître et chaîne S-57 : `monde_production\maitres/` (gabarit, identifiants, base et maîtres des zones fines), `config/zones/`, dérivés cartographiques, exporteur S-57, petites échelles, éditions (`build/enc/`) | 30 |
| `monde_3d` | Pytheas (`monde_production`) | génération 3D et banque : `banque/`, générateur 3D, tuiles, `balisage.json`, `obstacles.json`, tous sous `monde_production\` | 30 |
| `monde_recette` | Pytheas (`monde_production`) | contrôles et recette : contrôles automatiques, recette croisée maître ↔ cellule ↔ 3D, journal des écarts, préparation des contrôles visuels d'ETDEL | 30 |

Arborescence de la production du monde (`Pytheas\monde_production`) : procédure de référence (Versionnement) ; dans `outils/`, un sous-dossier par agent. Chaque agent possède aussi les tests de son périmètre (à refaire, § 15).

**Interfaces.** Le protocole réseau relie Python et Godot : l'agent principal l'écrit côté serveur et dans `PROTOCOLE_RESEAU.md`, l'agent `interface` l'implémente dans `Phileas/reseau/` ; le jeu de trames d'exemple (`pytheas/commun/exemples_protocole/`) sert aux deux côtés. Le contrat du monde (fichiers livrés, module géo et marée : document 30) relie la production du monde au serveur et à Phileas : l'agent principal en tient le côté Pytheas, `interface` et `rendu3d` le côté Phileas.

### 14.2 Règles

- **Un document par domaine**, commun à tous les projets : 00 cadre, 10 physique, 20 instruments, 30 monde, 40 navires, 50 postes, 90 organisation (`docs\<nn>_<domaine>.md`). Un sujet vit dans un seul document ; les autres y renvoient par son §. Numérotation continue d'un document à l'autre, jamais refaite (le code y renvoie) ; un sujet nouveau prend le prochain numéro libre de son domaine.
- **Mêmes consignes pour tous** : chaque agent lit `CLAUDE.md`, 00, 90 et le document de son domaine (colonne Domaine) ; les autres à la demande, par §. Une définition d'agent ne contient que son périmètre et ses documents.
- **Questions et travail à faire dans le document du domaine** : « Questions ouvertes » (question, puis le défaut appliqué sans réponse) et « À faire » par version (§ 15). Aucun autre fichier de consignes ni de questions.
- **Au plus juste** : seulement les décisions en vigueur ; une question réglée ou un travail fait en sort. Aucun historique : il est dans `CHANGELOG.md` et git. La section « Jalon en cours » de `CLAUDE.md` reste courte.
- Un agent ne modifie que son périmètre. Les interfaces (`types.py`, protocole, registre des modules, `geo.py`, contrat du monde) appartiennent à l'agent principal : un changement se demande.
- Deux agents ne travaillent jamais en même temps sur les mêmes fichiers, ni deux sessions dans le même dossier (§ 14.3).
- Chaque module a ses tests unitaires : signes, symétrie bâbord/tribord, ordres de grandeur, continuité des efforts. Les tests sont à refaire ; d'ici là, le banc d'essais et un lancement réel en tiennent lieu.
- Données, coefficients et documents produits : document 00, § 2 (principes 1, 6 et 8) et § 3.
- Un jalon est clos quand ses critères sont remplis **et** qu'ETDEL l'a validé ; l'agent principal met alors à jour « Jalon en cours » de `CLAUDE.md` et reconstruit le dossier d'essai (§ 14.4).

### 14.3 Chantiers et git

Un chantier est une copie de travail temporaire du dépôt entier (git worktree : `Pytheas`, `Phileas`, `docs`, `.claude`), dans `_SIMU\chantiers\<nom>` sur la branche `chantier/<nom>`, une par agent quand plusieurs agents travaillent en même temps ; `chantiers\` est vide sinon :

```
nouveau_chantier.bat <nom>          crée chantiers\<nom> sur la branche chantier/<nom> (sans argument : liste les chantiers)
python chantier.py nouveau <nom>    idem, ou répare les liens d'un chantier existant
python chantier.py liste            les chantiers et leur travail non enregistré
python chantier.py retirer <nom>    retire les liens, puis le dossier ; refusé s'il reste du travail non enregistré ; la branche reste
<nom> : minuscules, chiffres, - et _
```

- **Une session par chantier.** Avant d'écrire, vérifier qu'on est dans son chantier.
- **Partagé par des liens, donc écrit pour tous** : ce que git ne suit pas (`Pytheas\.venv`, `Pytheas\monde_production\.venv`, `enregistrements\`, `config_locale.toml`, mémoire de projet des sessions). Propres au chantier : tout ce que git suit (code, fiches, modèles, monde produit, maîtres) ; les sorties `monde_production\build` aussi.
- Avant d'écrire dans un fichier commun (document, donnée partagée) ou de régénérer un livrable du monde, vérifier qu'aucun autre agent n'y travaille.
- **Commit sur la branche du chantier**, après vérification à la main : en-têtes ETDEL, rien d'interdit publié (§ 14.5), concordance des numéros de version. Message sans mention de l'outil de développement ; identité `theptitprince <36377563+theptitprince@users.noreply.github.com>` ; message d'un commit poussé : « <Dépôt> <version> — <contenu> » pour une version livrée, « <Dépôt>, travail en cours [vers <version>] — <contenu> » sinon.
- **Fusion dans `main`** : une à la fois, à la demande d'ETDEL, par l'agent principal, après vérification (banc d'essais et lancement réel tant que les tests ne sont pas refaits). Chaque chantier reprend ensuite `main` (`git merge main`, puis `python chantier.py nouveau <nom>`, qui remet les liens).
- **Ne jamais supprimer un chantier à la main** : ce qui suit les jonctions effacerait les données communes. `python chantier.py retirer <nom>` retire les liens d'abord.

### 14.4 Projets et exploitation

- Le travail du monde se fait dans `Pytheas\monde_production`, celui du code dans son dossier. `Pytheas\monde\`, `navires\` et `modeles_tiers\` ne reçoivent que ce qu'ETDEL a validé, dans sa version exploitable. Rien n'est gardé en double.
- **Téléchargements** du monde dans `D:\CLAUDE_CODE\_SAUVEGARDE_SOURCES_SIMU\sources_monde` (variable `SIMU_SOURCES`), hors dépôt, inscrits au registre (`Pytheas\monde_production\sources\registre.csv`, document 30) ; accord d'ETDEL : § 14.6.
- **Dossier d'essai** (règle d'ETDEL) : le simulateur compilé, celui qu'ETDEL utilise pour ses essais et ses simulations, est dans `D:\CLAUDE_CODE\_SIMU_ESSAI`, à côté de `_SIMU`, avec un sous-dossier par programme (`Pytheas`, `Phileas`, `Phileas-Android` ; d'autres si nécessaire) ; nulle part ailleurs. Reconstruit depuis Pytheas à chaque jalon clos (`installation\construire.bat`) ; depuis un chantier, la construction reste dans le `dist\` du chantier. ETDEL y essaie le simulateur tel qu'il est conçu, sans lanceur fait pour l'occasion. Jamais de copie en miroir : les fichiers d'ETDEL (`enregistrements\` : scénarios enregistrés au poste instructeur, cabines ; `config_locale.toml`) ne sont ni effacés ni écrasés. Chaque reconstruction livre le monde `manche` (rendus de carte compris), les navires validés et les scénarios livrés (`bibliotheque\scenarios`), sans rien effacer de ce qu'ETDEL y a posé.

### 14.5 Ce qui ne part jamais sur GitHub

- Le dépôt est privé et le reste. N'y vont jamais : les sources du monde et les données d'ETDEL (`_SAUVEGARDE_SOURCES_SIMU`), les vues de référence de tiers (Google Earth, cartes SHOM, photos), `captures\`, `outils\`, `chantiers\`, les enregistrements. Le monde produit, les maîtres, les modèles de navires importés et reçus, les consignes (`docs\`), `CLAUDE.md`, les définitions d'agents et les tâches y sont versionnés, jamais publiés.
- Sur GitHub, seulement le résultat : ce qui construit ou fait marcher le programme. Présentation commune des dépôts publiés : `README.md` en français (fait foi) et `README.en.md`, en-tête ETDEL en commentaire, titre centré et accroche, badges (licence « à définir », statut), encadré NOTE, sommaire, Marques citées, Licence, Références, pied « *<Nom> — ETDEL 2026 — licence à définir* » ; `.gitignore` et `.gitattributes` avec l'en-tête ETDEL ; générateurs et outils dans un dossier ignoré (`outils/`), notes de travail dans `.git/info/exclude` ; texte impersonnel, sans lien vers un fichier non publié.
- Aucun fichier publié ni message de commit ne nomme l'outil de développement ni le prénom d'ETDEL ; ses mesures s'écrivent « mesure ETDEL ». Un crochet local `commit-msg` refuse un message qui nomme l'outil de développement ou un co-auteur.
- Aucune poussée sans demande d'ETDEL ; aucune version dont le jalon n'est pas clos, sauf sa demande.

### 14.6 Travail avec ETDEL

- ETDEL est officier de la marine marchande : pas d'explication des bases de la manœuvre ; échanges en français, concis et techniques. Ses mesures, positions et données priment sur toute autre source. Il essaie une version réelle dans le dossier d'essai (§ 14.4) : livrer tôt, itérer.
- **Le travail se fait dans l'application (Claude desktop), par étapes validées par ETDEL ; la session principale supervise** (depuis le 11/11/2026, la clé API d'ETDEL n'étant plus approvisionnée). Le procédé reste celui des tâches : la session principale écrit le fichier de tâche `_SIMU\.claude\taches\<nom>.md` (première ligne : « Tu tournes sans personne pour te répondre… », périmètre d'écriture, compte rendu court demandé), la détaille à ETDEL avant tout lancement (ce qui va être fait, fichiers touchés, vérifications, effets visibles pour lui) et, sur son ordre seulement, la confie à l'agent du domaine (sous-agent de l'application, qui lit sa définition `_SIMU\.claude\agents\<agent>.md`) ; le rapport va dans `.claude\taches\journal\<nom>.md` ; deux tâches ne tournent ensemble que sur des fichiers disjoints. La session garde la supervision : relire le compte rendu et le travail, relancer les contrôles, regarder un rendu, commiter, tenir les consignes, décider, regrouper ce qui attend ETDEL. **Une étape finie lui est présentée ; la suivante ne commence qu'après sa validation.** Plus de `claude -p` (pas de crédit API) : il ne revient que si ETDEL le redemande, lancé par lui seul.
- **Qui fait quoi, par modèle** (règle d'ETDEL du 17/11/2026, pour toutes les sessions et tous les agents) , revue le 18/11/2026 : **Opus orchestre et contrôle** (écrire les tâches, décider, relire le travail rendu, rejouer un contrôle, commiter) et ne réalise rien lui-même sans l'accord d'ETDEL : ni code, ni image, ni plan, ni document (règle d'ETDEL du 17/11/2026, pour ce projet, ses orchestrateurs et tous ses projets : la réalisation se délègue à Sonnet ou Opus) ; il est autonome pour surveiller, contrôler et déléguer, et pose à ETDEL les choix stratégiques **avant** de faire coder une solution qui pourrait changer selon sa réponse ; **le travail se fait par des sous-agents**, au modèle choisi selon la tâche : **Sonnet** pour une tâche bornée et bien spécifiée (interface, configurateur, essais, consignes, renumérotation), **Opus** pour la physique et le calcul (règle 1), le protocole, un travail à cheval sur deux dépôts, les études avant de coder et le générateur de Monde ; **effort élevé au plus** pour les sous-agents ; **l'orchestrateur tourne en effort élevé** (ETDEL, 18/11/2026), le code restant à des sous-agents Sonnet et Opus. **Fable 5.2 est conseiller seulement** (ETDEL, 18/11/2026 ; conseiller de la session réglé sur Fable) : un avis borné, sans aucune réalisation, demandé par l'orchestrateur ou par ETDEL sur un choix de physique avant de coder, un changement de protocole, une relecture avant une fusion dans `main` ou un désaccord entre un agent et `validation`. Exception (ETDEL, 20/11/2026) : pour le raccord des tuiles de la Manche, un agent Fable (`monde_recette`) contrôle et corrige à la source. Sonnet est à l'essai sur les premières tâches de la reprise : coût et défauts trouvés à la relecture sont comptés avant d'en faire la règle. **Tâches petites** (une étape à la fois) : l'agent écrit le code et ses essais courts ; **les contrôles longs** (suite de tests, banc d'essais, construction du dossier d'essai, essai des exe) **sont lancés par l'orchestrateur**, en arrière-plan. **Sessions neuves** : une session devenue longue se ferme et se remplace par une session neuve, qui repart de `CLAUDE.md`, des consignes et des journaux de tâches.
- **On committe quand ETDEL valide** (règle d'ETDEL du 15/11/2026, pour toutes les sessions) : une étape qu'il a validée est committée aussitôt dans son chantier, sans attendre un ordre de commit à part ; sa validation vaut l'ordre.
- **Questions regroupées** : on continue de coder ; une question nouvelle va dans les « Questions ouvertes » de son document avec son défaut, appliqué en attendant. Elles ne lui sont posées que quand il le dit, regroupées par thème. Seul un vrai blocage (action destructive ou irréversible, publication, achat) attend son accord explicite.
- **Contenu de chaque jalon validé avec lui avant de commencer** ; on lui dit ce que contient chaque version livrée. Une demande nouvelle entre dans le § 15 et dans l'« À faire » du domaine.
- **Ses validations restent les siennes** : une cellule dans OpenCPN, un rendu 3D, une réponse à une question ne se donnent jamais à sa place.
- **Prévenir ETDEL avant d'ouvrir une fenêtre sur son écran** pour un essai.
- **Téléchargements groupés** : lister chaque fichier (source, licence, taille), puis lancer en une fois ceux qu'il accepte. Accord permanent, sans compte ni connexion, pour le LiDAR HD de l'IGN sur les zones et pour les listes de feux de msi.nga (Pub. 113 à 116), Wayback Machine comprise. Pour la Manche, un accord général (ETDEL, 20/11/2026) : sans compte ni connexion, chaque jeu au registre et licence vérifiée ; un jeu dont la licence n'est pas ouverte lui va d'abord. Tout autre téléchargement demande son oui.
- **Captures par sujet** dans `_SIMU\captures\<sujet>\` pour tous les projets, tenues à jour (les périmées à la Corbeille), chemin donné à ETDEL. Vues de passerelle au dézoom maximum (`--champ 75`, `CHAMP_MAX`) ; un zoom de diagnostic se signale.
- **Dire clairement quand c'est fini** : le dernier message d'un travail se termine par « C'est fini. » et ce qu'il peut faire tout de suite ; un message intermédiaire dit ce qui reste et combien de temps.
- Ce qui lui revient (licence, achats, matériel, création et publication des dépôts) n'est jamais décidé à sa place (§ 16).

## 15. Feuille de route

Plan des versions, dans l'ordre validé par ETDEL. Versions livrées : `CHANGELOG.md`. Le critère J5 de l'E-Flexer cité « doc 90 § 15 » (22,4 nœuds à 85–90 % de 25 200 kW, fraction ESTIME) est porté par `docs/recherches/ferry_215_estime.md` (essai E1) et par le banc (§ 5.13). Le détail de chaque version est dans l'« À faire » des documents de domaine. Numéros indicatifs à partir de 0.33.0.

- **État au 18/12/2026** : dernière version livrée 0.29.0 Monde de la Manche (29/11/2026), jalon clos avant 0.28.0. Le travail fait depuis (retours des séances d'essai d'ETDEL des 14 et 17/12/2026, vers 0.28.0, 0.30.0 et 0.31.0, radar et ECDIS en avance) est dans la section « En cours » de `CHANGELOG.md`, sans numéro ; un seul chantier ouvert, `preparation_ports` (lot de la nuit du 18 au 19/12/2026, branche `chantier/preparation_ports` non fusionnée : tâche `.claude\taches\preparation_ports_nuit.md` et journal du même nom sur cette branche). ETDEL est absent environ deux mois à partir du 19/12/2026 : à son retour, les étapes de codage à venir se revoient avec lui avant toute reprise (décisions du 17/12/2026, plus bas). Reprise à froid : `REPRISE.md` (ordinateur neuf), `CLAUDE.md` « Jalon en cours », puis les « À faire » et « Questions ouvertes » des documents de domaine ; pour le monde, les journaux `preparation_ports.md` et `amers_ports.md`, et `preparation_ports_nuit.md` sur la branche du chantier.
- Les agents avancent en parallèle. Une version n'est livrée (numéro, `CHANGELOG.md`, dossier d'essai, captures) qu'à la clôture de son jalon. Les numéros se suivent dans l'ordre des livraisons (le rejeu choisit son comportement par numéro de version) : un jalon clos avant ceux qui le précèdent prend le numéro suivant la dernière version livrée, et les suivants sont renumérotés (ETDEL, 13/11/2026 : Appareils, prévu 0.31.0, livré en 0.27.0).
- **Monde** : le passage d'une phase à la suivante suit les critères de sortie de la procédure (document 30) ; rien ne s'étend à la Manche avant que Le Havre soit validé et que la chaîne entière soit prouvée sur l'embouchure de la Seine (§ 7.13). Programme d'ETDEL du 20/11/2026, qui prime : au détail, Le Havre, Port 2000, Antifer, l'estuaire avec Honfleur et la Seine aval jusqu'à Port-Jérôme ; toute la Manche en base (niveaux 9 et 11), tuile par tuile en partant du Havre, jusqu'à Dunkerque, puis la côte anglaise et le large (suivi : `.claude\taches\monde_manche_tuiles.md`).

| Version | Jalon | Contenu |
|---|---|---|
| 0.24.0 (livrée) | **Dossiers** | `CHANGELOG.md` |
| 0.25.0 (livrée) | **Réorganisation** | Projets séparés (Pytheas, Phileas, Monde, Gnomon), consignes communes, `monde\essai` |
| 0.26.0 (livrée) | **Navires (clôture)** | Pas variable en mode manœuvre, pilote par navire, statut et livrée du trafic, tests de la physique refaits |
| 0.27.0 (livrée) | **Appareils** | Furuno partout, sondeur, compas et gyro, AIS, pilote, alarmes |
| 0.28.0 | **Monde, phase 0 : socle** | Module géo Lambert Manche dans le moteur, marée VE/ME, registre, base de la baie de Seine (tuile de niveau 9, cellule U3), écarts de balisage |
| 0.29.0 (livrée) | **Monde, phase 1 : Le Havre pilote** | 12 étapes ; pyramide de tuiles et un seul monde pour l'embouchure de la Seine (§ 7.5) ; Phileas lit le contrat du monde ; couche de séance |
| 0.30.0 | **Fonctionnement** | Serveur vide, Charger / Lancer / Décharger, instructeur sans clé, heure-marée |
| 0.31.0 | **Instructeur et cabines** | Place pour la carte, traits fins, créateur de cabine, prise de commande par appareil, ECDIS sur S-57, OpenCPN, mode labo |
| 0.32.0 | **Monde** | Zones fines suivantes, base de la Manche, vue de loin ; sons du bord, signaux sonores du trafic et du balisage |
| 0.33.0 | **J13 Houle, tangage, pilonnement** | 6DDL, squat dynamique, état de mer par zone, houle réglable indépendamment du vent, mouvement des bouées, WEATHER et ADAPTIVE |
| 0.34.0 | **J14 Mouillage** | Ancres, chaînette, guindeau, tenue selon le fond, dérapage, évitage sur ancre, cloche et gong, onglet ANCHOR |
| 0.35.0 | **J15 Amarrage** | Amarres, treuils, bollards ; efforts du vent et du courant à quai ; défenses de quai activables (classiques, Yokohama) ; onglet MOORING |
| 0.36.0 | **J16 Capteurs sur mesures** | GNSS, gyro, loch, sondeur, anémomètre, AIS bruités et en panne ; prédicteur ECDIS sur mesures |
| 0.37.0 | **J17 Retour arrière et rejeu des sessions archivées** | Retour arrière, reprise à un instant donné, rejeu d'une session archivée pour débriefer quand on veut ; l'instructeur supprime les sessions quand il le souhaite |
| 0.38.0 | **J18 ECDIS** | Application Phileas ECDIS (OpenCPN ou écran propre), préparation et contrôle de la route, alarmes de l'ECDIS |
| 0.39.0 | **J20 Radar** | Radar de passerelle simulé : échos calculés par le serveur, client radar Phileas Radar (Godot), ARPA |
| 0.40.0 | **J21 Trafic en nombre** | Dispositif de séparation du trafic, RIPAM, AIS et radar, crabe du trafic sous courant |
| 0.41.0 | **J22 Station instructeur complète** | Pannes, messages, reprise après un navire figé |
| 0.42.0 | **J23 Bibliothèques et éditeurs** | Assistant navires, KCS, vraquier, autres modèles physiques |
| 0.43.0 | **J24 Évaluation et débriefing** | Grandeurs suivies au choix de l'instructeur, sans notation ; à revoir avec ETDEL (pas de missions) |
| 0.44.0 | **J25 Joysticks** | Manettes HID, Gnomon vu comme un joystick : barre, leviers, propulseurs, affectation, plusieurs manettes |
| 0.45.0 et + | **J26+ Options** | ARPA avancé, interactions navire-navire, remorqueurs (commandés par l'instructeur), propulsion azimutale et remorqueur ASD (manette à part), écran « À propos » et attributions, VHF et communications, autres zones ; en toute fin, outil utilisateur d'import des scènes |

### Décisions d'ETDEL du 17/12/2026 (après son essai)

Ordre : on finit la Manche et tout le reste de cette feuille de route avant d'ajouter des zones. Toutes les étapes de codage à venir seront revues avec lui à son retour (absent environ deux mois à partir du 19/12/2026).

- **Monde `manche` étendu** : à l'Ouest jusqu'à Ouessant, au Sud jusqu'à Saint-Nazaire, la Loire jusqu'à Nantes comprise (limite Sud provisoire 47°00′ N) ; la Seine ne va pas plus loin que Port-Jérôme. Le monde livré s'arrête aujourd'hui à Cherbourg. Collecte des ports de commerce de Dunkerque à Nantes lancée le 17/12/2026 (`.claude\taches\collecte_ports.md`) ; ce que l'extension au Sud de 48°18′ N demande au socle (déformation, convergence, marée) est chiffré au rapport du secteur Bretagne Sud.
- **Un seul scénario livré** avec le simulateur, « Entrée du port du Havre — Ferry 215 m » ; tout scénario se supprime depuis le poste instructeur (`.claude\taches\scenario_livre.md`, `essai_17_12_scenarios.md`).
- **Navire de service aux éoliennes** (SOV, d'après ceux de Louis Dreyfus Armateurs, cités comme source) avec tout ce qu'il demande : propulsion azimutale, positionnement dynamique, passerelle d'accès ; champ éolien de Fécamp dans le monde.
- **Débriefing** : une fenêtre pour rejouer un exercice sur la carte ; reste à sa place dans la feuille de route (J17, J24).
- **Monde Méditerranée**, plus tard, après tout le reste : de Gibraltar à Rome (Civitavecchia), côte Nord seulement, avec les îles (Baléares, Corse, Sardaigne, île d'Elbe), et dans le détroit un peu de côte Sud avec les ports en face de Gibraltar ; déformation du plan de l'ordre de 0,13 % acceptée (estimation de l'orchestrateur, à chiffrer par le module géo). À étudier avant : sources ouvertes hors de France, courants du détroit, ce qui est propre à la Manche dans le code.

### Pas de missions

Règle permanente : document 00, § 2 (principe 9). Les fonctions qui ressemblent à des missions (déclencheurs programmés, critères d'évaluation, bilan automatique) ne sont pas dans les scénarios (§ 10.1) ; elles se revoient avec ETDEL en J24.

## 16. Données attendues d'ETDEL et points ouverts

Ce qui revient à ETDEL n'est jamais décidé à sa place.

1. **Licence du code** : son choix ; défaut : document 00, Questions ouvertes 1.
2. **Achats et matériel** : aucun achat par un agent. Matériel des cabines connu (§ 13) ; Gnomon : § 12 et document 50, Questions ouvertes 8.
3. **Dépôts GitHub** : Pytheas et Gnomon créés, privés ; Phileas à créer par ETDEL ; Monde jamais diffusé. Publication et poussée seulement à sa demande (§ 14.5).
4. **Validations** : contenu de chaque jalon ; chaque passage de phase du monde ; chaque version dans le dossier d'essai.
5. **Ses mesures** priment et sont versionnées (« mesure ETDEL »). Pas de données de manœuvre de l'E-Flexer : sources ouvertes et estimation (`# ESTIME`). Données non ouvertes qu'il fournit : traitées en priorité.
6. **Monde** (sources, données qu'il fournit, décor) : points ouverts de `docs\30_monde.md`.
7. **Points ouverts** : les « Questions ouvertes » de chaque document ; celles de l'organisation ci-dessous.

## À faire

### 0.25.0 — Réorganisation
- Crochet local `commit-msg` du § 14.5 posé dans le dépôt unique (`_SIMU\.git\hooks`) et dans celui de Gnomon : il n'y en a aucun aujourd'hui. Fin : un message qui nomme l'outil de développement ou un co-auteur est refusé dans les deux dépôts (principal).

## Questions ouvertes

1. **Fichiers à la frontière de deux agents** : `fiches.py` et `fiches_pdf.py` dans `pytheas/banc_essais/` ; `navire.toml` partagé entre `hydro`, `propulsion` et `navires` (`estimer_navire` réécrit la physique des navires estimés) ; `passerelle_3d.gd` (consoles et yeux) ; `pilote.py`. Défaut : le partage du § 14.1 ; un agent qui doit toucher un fichier d'un autre le demande à son propriétaire ; une physique changée par `estimer_navire` est chiffrée au banc et signalée.
2. **Monde et navires dans le dossier d'essai** : `construire.bat` livre `monde\manche` (depuis le 15/11/2026), les navires (depuis le 22/11/2026) et les scénarios livrés dans `bibliotheque\scenarios` (depuis le 01/12/2026), copiés depuis Pytheas, sans miroir.
3. **Chantiers** : un chantier est une copie du dépôt entier ; `chantier.py` crée et retire ses liens (§ 14.3).
4. **Vérification avant commit** : à refaire en contrôle automatique avec les tests ? Défaut : à la main (§ 14.3).
5. **Emplacement de `_SIMU_ESSAI`** : à côté de `_SIMU` ou dedans ? Défaut : à côté (`D:\CLAUDE_CODE\_SIMU_ESSAI`), le compilé hors du dossier de développement ; une ligne de `construire.ps1` à changer sinon.

## Références

### Documents utilisés
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`, `LISEZMOI.md`, `chantier.py`, `nouveau_chantier.bat` — dossiers, chantiers, liens partagés.
- Procédure de référence — Monde de simulation S-57 et 3D (08/11/2026) — Plan de démarrage, Versionnement, Interfaces avec le moteur.
- Arborescence de `D:\CLAUDE_CODE\_SIMU` et du dépôt Gnomon (`git branch -a`, `git worktree list`, `git status`, `git remote -v`) ; `_SAUVEGARDE_SOURCES_SIMU\sources_monde`.
- `_SIMU\.claude\agents\*.md` — périmètres des agents.
- `Pytheas\CHANGELOG.md` — section « En cours ».
- `Pytheas\.gitignore`, `.git\info\exclude`, `.git\hooks\commit-msg` — ce qui ne part jamais sur GitHub.
- `Pytheas\installation\construire.ps1` — dossier d'essai, Phileas en dossier voisin, fichiers d'ETDEL gardés.
- `Pytheas\pytheas\banc_essais\references.py`, `navires\ferry_215\navire.toml`, `docs/recherches/ferry_215_estime.md` — critère J5 de l'E-Flexer.
- Décisions d'ETDEL consignées dans la mémoire du projet : autonomie et chef d'orchestre, questions regroupées, contenu de chaque jalon, documents au plus juste, téléchargements groupés, LiDAR HD et listes de feux, captures par sujet, fin de travail annoncée, GitHub : le résultat seulement, commits sans mention de l'outil, dossier d'essai, matériel.

### Documents utiles
- git — `git worktree`. https://git-scm.com/docs/git-worktree
- OpenCPN — lecture des cellules S-57. https://opencpn.org
- Godot Engine — documentation (mode sans affichage, export). https://docs.godotengine.org
