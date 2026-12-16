<!-- ETDEL © 2026 — cahier des charges de Pytheas, domaine des postes : trafic, scénarios, poste instructeur, clients Phileas, commandes, Gnomon, matériel (document de travail, non publié) -->
# Pytheas — Postes, instructeur, trafic et matériel

Ce document (§ 9 à § 13) est lu par les agents interface, rendu3d, instructeur, scenarios et gnomon, et par l'agent
principal pour le protocole, après le document 00. Chemins : `pytheas/`, `installation/`, `monde/`, `navires/`,
`enregistrements/` dans `Pytheas` ; `Phileas/` : le dossier Phileas voisin (§ 11).

## 9. Trafic : navires cibles

Tout navire sans cabine est un navire de trafic (« trafic » à l'écran ; identifiants `pnj` dans le protocole, les
journaux et le code). Tout navire de la bibliothèque peut être de trafic ou conduit par une cabine : le choix se fait
à l'exercice (§ 8). Le trafic est uniquement simulé : aucun navire n'est tiré d'un flux AIS réel.

### 9.1 Modèle cinématique (`pytheas/serveur/trafic/cinematique.py`)
- **Cinématique pure** : ni RK4, ni barre, ni machine, ni module de forces ; fonctions pures de l'état, de l'heure et
  du vent effectif du pas ; suivi de route dans `EtatNavire.discrets["route"]`, mouvements dans
  `discrets["mouvements"]` (§ 4.5). La vitesse donnée est la vitesse fond ; ni le vent ni le courant ne déportent le
  navire de sa route ; le pilote automatique ne le conduit pas.
- **Dérive** : sous courant (et vent), le navire prend un angle de crabe cinématique : son cap s'écarte de sa route
  fond, que l'aspect vu et le cap AIS ne disent donc pas (À faire 0.40.0).
- **Vitesse** : accélération et décélération douces bornées, 0,025·(21 617 m³/∇)^⅓ et 0,035·(21 617 m³/∇)^⅓ m/s²,
  au plus 0,15 (ESTIME, `docs/recherches/j10_pnj.md` § 2) ; un arrêt demandé trop court se fait à 3 fois la
  décélération au plus (ESTIME) ; le navire est posé au point s'il y arrive encore en erre.
- **Trajectoire** : droites et arcs tangents aux segments, intégrés exactement ; rayon R(δ, U) =
  max(L/(K′·δ), 1,5·L, U·20 s), K′ = 2 (Nomoto) ; reprise de route par un arc à R(30°) puis une droite.
- **Mouvements illustratifs** : roulis, tangage et pilonnement d'un caisson L × B × d sur la mer du vent de la vue 3D
  (trois trains de vagues, rencontre selon le cap et la vitesse), déterministes (phases tirées de la graine et du nom
  du navire), bornés à 20° de roulis et 8° de tangage ; mer plate sans vent ; aucun effet sur la trajectoire.
- **Objet du monde** : position, caps et vitesses publiés ; vu par les vues 3D, par l'AIS des cabines (transpondeur
  en service par défaut) et par le poste instructeur. Un abordage ou un échouage le fige (§ 5.10). Un navire de cabine
  se calcule au bit près de la même façon avec ou sans trafic.
- **En direct** : ajouté, retiré, routé et déplacé par l'instructeur en préparation comme en cours, en pause ou non ;
  il entre au monde au début du pas suivant, son état de départ complet écrit au journal (rejeu au bit près).
- **Coût** : 89 à 95 µs par pas de 20 ms, environnement local et contacts compris, six à neuf fois moins qu'un navire
  physique (`docs/recherches/j10_pnj.md` § 3).

### 9.2 Routes
- 1 à 50 points tournants ; vitesse du premier segment ; vitesse du segment qui part de chaque point (inchangée par
  défaut) ; attente au point ; rayon **ou** angle de barre de giration (automatique : R(10°)) ; départ à une heure
  d'exercice (avant l'heure, le navire casse son erre et attend, cap tenu). Un point tournant à terre (fond de la grille au-dessus de la PM du coefficient 95, ou polygone de terre) est refusé avec son motif, en préparation comme en direct, **sauf le dernier point de la route** (accostage d'un navire « à quai ») ; un point sur un banc reste admis (le navire s'y échoue). Le même contrôle (position dans l'emprise, route) est fait au chargement d'un scénario et par le serveur lancé seul : le scénario se charge toujours, le navire fautif porte son motif et il est écarté au lancement (01/12/2026).
- **Fin de route** : par défaut, le navire garde cap et vitesse ; au choix : stopper, boucler, disparaître, mouiller
  (arrêt au dernier point jusqu'au mouillage de J14). Après une attente au dernier point, un navire en fin « garder cap
  et vitesse » reste arrêté.
- Une route donnée en direct prend la place de la précédente, suivie depuis le point 0 ; « Sans route » : le navire
  garde cap et vitesse. Une route n'est admise que pour un navire de trafic.
- Scénario : `[navires.route]` (`vitesse_noeuds`, `depart_s`, `fin`, `[[navires.route.points]]` en WGS84 : `lat`,
  `lon`, `vitesse_noeuds`, `attente_s`, `rayon_m` ou `barre_deg`) ; la route part dès le pas 0. Édition : § 10.2.

### 9.3 Statut, feux et marques
- **Statut de navigation** défini à la création du navire de trafic, modifiable à un point de route ; feux et marques
  du RIPAM en découlent (pêche : marque de jour ; en route, feu de mât pour le chalutier seul, règle 26 b, la règle
  26 c n'en prévoyant pas) ; « affichés en permanence, jour et nuit » : question 5.
- **Statuts** (`STATUTS_TRAFIC`, 0.26.0) : route, mouillage, non_maitre, manoeuvre_restreinte, tirant_eau, peche, echoue, a_quai ; vide : pêche pour un navire de pêche, route sinon. Donné à la création (scénario `[[navires]] statut`, préparation, ajout en direct), changé au passage d'un point de route qui porte `statut` (au début du virage sur un point tournant ; question 14), jamais directement en cours d'exercice ; journalisé et rejoué. Table `feux_navire.STATUTS` : feux (r. 23, 26 à 28, 30), feux en plus avec de l'erre (vitesse non nulle), marques jour et nuit, état AIS du message 1. Un navire figé prend échoué ou non maître de sa manœuvre, quel que soit son statut. **À quai** (`a_quai`, AIS 5, version du protocole inchangée) : un navire de trafic posé à moins d'une largeur de navire de la face d'un quai vient s'y coller et tient sa position ; le bord d'accostage est donné par le cap à la pose, l'accostage est calculé par le serveur ; il est collé à la face (à la saillie des défenses si le quai en porte) ; là où la grille des fonds déborde du trait de quai (3 % des points de quai à Port 2000, 11 % au Havre), il est écarté de 5 m au plus, sinon refusé ; aucun feu de navigation (RIPAM), éclairage des ponts la nuit ; mouvements illustratifs gardés ; à l'appareillage par une route à heure de départ, le contact avec son propre quai est ignoré jusqu'au premier point de route ; à basse mer il s'échoue et se fige comme tout navire ; refusé à un point de route et contre un quai à défenses (jusqu'au jalon Amarrage, À faire 0.35.0). Refusé pour un navire de cabine ; pêche refusée pour un modèle sans feux de pêche.
- Règle de base (`feux_navire.feux_pnj`, refaite à chaque pas, rejouée sans journal propre) : feux allumés quand le
  centre du soleil est sous −6° à l'heure de l'exercice, bascule nette (décision ETDEL, 17/11/2026 ; écart voulu au RIPAM
  r. 20 b ; entre 0° et −6° le navire porte ses marques sans feu ; `feux_navire.HAUTEUR_COUCHER`) et par visibilité de moins de 2 milles (ESTIME) ; en
  route : feux de mât, de côté, de poupe ; échoué : deux feux rouges et feux de mouillage, trois boules ; figé par un
  autre contact : deux feux rouges, deux boules ; navire de pêche : feux et marques de pêche. Positions sur chaque
  modèle : § 8.7.
- **Signaux sonores** : le trafic fait entendre son sifflet et ses signaux de brume (r. 35), comme le balisage
  (§ 11.9 ; À faire 0.32.0).

### 9.4 Livrées
Livrée choisie par l'instructeur parmi celles du modèle, ou « Au hasard » : tirage déterministe (graine et modèle,
ou graine et nom pour un navire ajouté en direct) sans reprendre une livrée déjà prise par le même modèle tant qu'il
en reste. Modifiable en place. Le serveur publie la livrée appliquée (`navires[].livree`) et sa seule table.
Définition : § 8.8.

## 10. Scénarios et station instructeur

### 10.1 Scénario
- Un scénario est une **situation de départ**, sans mission : Pytheas fournit le monde et les navires, comme un
  simulateur de vol ; l'instructeur définit l'exercice à l'oral et agit en direct (§ 10.2). Aucun objectif, score,
  texte de mission ni déclencheur programmé.
- Contenu (TOML, format 1, lu et écrit par Python seul ; `pytheas/commun/bibliotheque.py`) : `[simulation]` monde
  (`zone`), graine (§ 4.8), accélération, début `debut` (ISO 8601 avec fuseau ; UTC au poste instructeur), couche de
  séance (§ 10.2) ; `[environnement]` vent, courant, visibilité, `nuages`, `pluie` (0 à 1, défauts 0,4 et 0, écrits
  seulement hors défaut), marée (coefficient et heure de PM d'un port, ou niveau figé `maree_m`), facteur de rafale
  `rafales` (1,23 par défaut), zones d'environnement `[[environnement.zones]]` (vent, courant, visibilité, rafales
  dans un polygone, bordure de raccord) ; `[[navires]]` modèle, position WGS84, cap vrai, vitesse, régime ou pas,
  mode, drapeaux, propulseurs, instruments en service (§ 6.5), cabine attribuée, livrée, route.
- L'instructeur crée ses scénarios en enregistrant sa préparation ; Pytheas livre ses scénarios d'essai dans `bibliotheque/scenarios`. Enregistrés dans
  `enregistrements/scenarios/<nom>.toml` ; `bibliotheque/scenarios` (scénarios livrés) et les dossiers de la variable
  `PYTHEAS_SCENARIOS` (séparés par « ; ») sont cherchés avant eux ; un nom de ces dossiers est refusé à
  l'enregistrement.
- La disposition des cabines n'est pas dans le scénario (§ 11.11).

### 10.2 Station instructeur
**Application.** Pytheas Instructeur (`Pytheas-Instructeur.exe`) : scène `Phileas/instructeur/instructeur.tscn`,
préréglage d'export « Pytheas Instructeur » à fonction personnalisée `instructeur` (autre scène principale, autre nom,
son propre `user://`) ; il réutilise sans copie la carte 2D (`poste/carte_2d.gd`), le protocole et les panneaux de
Phileas. Pytheas l'ouvre par l'exécutable exporté ou par le projet `..\Phileas`.
- Lancé seul, comme Phileas : écran d'accueil avec l'adresse du serveur mémorisée ; fermé et rouvert à volonté, sur le
  PC du serveur ou sur un autre. Fermer le poste n'arrête jamais le serveur ni l'exercice. Bouton « Arrêter le
  serveur » avec confirmation (message `arret_serveur`). Aucune clé : le poste s'ouvre sur tout PC. Un seul poste à la fois : un second est refusé
  (« un poste instructeur est déjà connecté à ce serveur : un seul à la fois »), réessaie toutes les 2 s et entre dès
  que le premier est fermé (1 à 2 s) ; ce poste pourra plus tard avoir plusieurs écrans et plusieurs vues. Un serveur
  lancé seul admet un poste instructeur.
- Le bandeau donne l'adresse où les cabines trouvent le serveur (« Cabines : 192.168.x.y — port N »,
  `bienvenue.reseau`) ; le serveur du lanceur écoute sur toutes les interfaces du réseau local, `python -m
  pytheas.serveur` lancé seul sur 127.0.0.1 ; réglage par `--ecoute` (§ 4.2) ; jamais exposé sur Internet.
- Le lanceur `Pytheas.exe` (`python -m pytheas`) ouvre le serveur avec un poste instructeur ; `--cabine` ajoute une
  cabine sur le même PC, `--sans-instructeur` laisse le serveur seul.

**Droits.** Le poste instructeur paramètre et suit l'exercice ; il ne prend jamais la commande d'un navire conduit
par une cabine : ni barre, ni machine, ni propulseur (le serveur refuse ses ordres de conduite) ; il commande le
trafic (routes, déplacements) et, plus tard, les remorqueurs, dont il joue le patron (J26+). Aucune fenêtre Phileas
ne prend ce rôle. Il voit la vérité, signalée par une mention courte (« Vérité du serveur »).

**Déroulé d'un exercice.**
1. **Serveur** : lancé une fois et laissé ouvert, sans écran ; au démarrage, physique préchargée, aucun monde chargé.
   Mondes (`monde/<zone>/`) et navires (`navires/<id>/`) : un dossier chacun, regardés toutes les 2 s.
2. **Préparation** : monde, navires, positions, conditions initiales (vent, courant, visibilité, nuages, pluie, marée,
   date et heure), couche de séance, cabines, trafic ; les cabines disposent leurs écrans (§ 11.11).
3. **Charger** : le serveur construit le monde (couche de séance appliquée), les navires et le trafic, et les envoie
   aux écrans des cabines (tout écran placé passe en simulation, § 11.11) ; le temps reste figé ; les cabines règlent calmement instruments et commandes (ordres
   déposés, vus aussitôt, appliqués au premier pas ; un réglage d'environnement du pas 0 est une condition initiale,
   sans rampe).
4. **Lancer / Pause** : un seul bouton, qui ne fait que démarrer ou figer le chrono. En direct, l'instructeur fait
   varier la météo, ajoute ou retire du trafic, met en pause pour débriefer ou montrer quelque chose.
5. **Décharger** : le monde quitte les écrans, les fenêtres restent ouvertes. À l'arrêt, les écrans sont noirs avec
   « Philéas » au milieu, rien d'autre.

**Tout se modifie à tout moment**, en pause ou non : préparation et monde en direct, environnement, trafic, marée,
déplacement d'un navire (n'importe lequel, cap et vitesse réglés, 0 nœud par défaut ; ordres de la cabine gardés ;
journalisé). Restent figées pendant que le monde est chargé : la disposition des cabines (question 1) et la couche de
séance (question 12). Changer le modèle d'un navire ramène sa vitesse et son régime dans les bornes du nouveau.

**Navires.** Ajout depuis la bibliothèque, retrait, placement d'un clic sur la carte (« Placer sur la carte » armé) ; sur un navire de la préparation, **clic : choisi** (page « Général » s'il est joué, « Trafic et routes » sinon), **glissé : déplacé, cap et vitesse gardés** (silhouette fantôme sous le pointeur, ordre, choix et changement de page au relâchement seul, mêmes validations du serveur ; un dépôt refusé, par exemple « contact au départ », remet le navire à sa place d'avant avec son motif en notification) ; un clic dans l'eau ne déplace rien ; exercice lancé : le navire choisi va au point du clic, comme avant ; cap vrai et vitesse initiale,
attribution à une cabine ; la page « Général » ne liste que les navires joués (attribués à une cabine), le trafic
n'est que dans « Trafic et routes » (ETDEL, 14/11/2026) ; instruments en service par navire (§ 6.5). Navire figé (§ 5.10) : bouton « Libérer » ;
ses ordres sont remis à zéro (Stop, levier ou pas 0, barre et safrans 0, propulseurs 0 ; nombre en service, mode et
drapeaux gardés), journalisés comme ordres. Scénarios : charger, enregistrer la préparation, supprimer un scénario
enregistré.

**Heure de l'exercice** (ETDEL, 16/12/2026 : une seule horloge, § 4.4). Date et heure UTC, saisie ou ±1 h, ±10 min, au volet
d'environnement : en préparation, c'est l'heure de début ; en cours, l'instructeur la change à chaud (message `eclairage`,
journalisé avec son pas, rejoué au bit près). Jour et nuit, marée (hauteur et courant), lune, heure UTC du GPS et des
instruments la suivent. Pas d'heure d'éclairage ni d'heure-marée à part. Accélération ×1 à ×20 (§ 3).

**Environnement.** Vent, facteur de rafale, courant, visibilité, nuages (en octas), pluie (aucune, faible, modérée,
forte), marée, en préparation et à chaud, rampe de 60 s, journalisés et rejoués. **Houle** réglée indépendamment du
vent : direction, hauteur, période (J13 ; § 5.12). **Marée** (ETDEL, 16/12/2026) :
deux réglages seulement, avant et pendant l'exercice, en tête de la page Environnement : le **coefficient** (20 à 120) et
l'**instant d'une pleine mer** (date et heure UTC) au port de référence, Le Havre. La hauteur d'eau se calcule au serveur
depuis l'heure de l'exercice rapportée à cet instant ; la même marée revient toutes les 12 h 25, coefficient constant
(§ 7.7.5) : un exercice de plusieurs jours, ou une heure changée à chaud, la déplace. L'heure de PM n'est pas déduite du
coefficient. Le poste montre la hauteur au port de référence, le sens, les pleines mers voisines et l'effet du dernier
réglage ; courbe d'un port au choix. Scénario : `maree_coefficient`, `maree_pm` (ISO 8601). Préparation neuve : PM à l'heure
de début (question 22). Un scénario antérieur (`maree_port`, `maree_pm_h`) garde sa marée : sa PM devient début +
`maree_pm_h` au même port. Message `environnement`, objet `maree` ; journalisé, rejoué au bit près, suivi par le radar ;
refusé avec son motif en marée fixe ; niveau figeable (§ 5.8). **Zones d'environnement** dessinées sur la carte (vent, courant, visibilité, rafales ; polygone et bordure de
raccord réglable) : elles se superposent à la carte sans la modifier et vont dans le scénario, jamais dans le monde.
Affichages en vérité signalée : champs façon Windy, calculés par le serveur (message `champs`) et seulement
interpolés et animés par le poste (une couche au choix : courant, vent, marée, en teintes lissées ; flèches pour le
courant et le vent (particules retirées, ETDEL, 14/11/2026) ; couche éteinte au départ ; hauteur, montante ou descendante, aux ports pour la marée ; valeur sous le
curseur), courbes de marée des ports (PM, BM, coefficient), état des écluses et phase de marée (l'instructeur cale
son exercice dessus), grandeurs locales et efforts par module de chaque navire.

**Couche de séance** (avis aux navigateurs simulé). Posée sur la carte, enregistrée dans `seance/<nom>.json`
(question 11) : feu éteint ou modifié, bouée déplacée ou retirée, épave ou obstruction signalée, zone temporaire ;
les objets du monde y sont désignés par leur identifiant, ou ajoutés. Appliquée au chargement par le serveur
(physique, instruments, radar) et par Phileas (vue 3D, cartes), sans toucher au monde (§ 7).

**Nom des navires** (ETDEL, 16/12/2026). Chaque navire de l'exercice, joué ou de trafic, peut recevoir un nom (« Nom (AIS) »,
vingt caractères, facultatif), en préparation, ou à la pose pour un navire de trafic ajouté en direct ; vide, il garde celui
de son modèle. Gardé dans la préparation et le scénario (`[[navires]] nom_ais`), il prime partout où le navire porte son
nom : message AIS 5 (cibles de l'ECDIS et du radar), instruments, liste et carte du poste, coque des modèles qui peignent
leur nom. À l'AIS : majuscules, sans accents (œ : OE), coupé à vingt caractères, espace pour un caractère hors de la table à
six bits. Deux navires de même nom AIS sont admis, mais signalés en tête du panneau.

**Poser un navire** (16/12/2026). « Placer » puis un clic sur la carte, Échap annule, comme pour le trafic (question 23) ; un
glissé le déplace. Le serveur s'ouvre sur `manche`. La liste des zones est celle des dossiers de `monde\` (`essai` comprise).

**Trafic** (page « Trafic et routes »). Modèle, livrée (« Au hasard » par défaut), statut, cap vrai, vitesse
(10 nœuds proposés) ; « Placer sur la carte » montre clairement le mode armé (silhouette au curseur, Échap annule) ;
un point refusé laisse le mode armé et affiche un motif durable ; un navire invalide ne bloque pas le reste de la
préparation. Liste du trafic (phase publiée, résumé de la route, statut, livrée ; navire invalide en rouge, motif en
infobulle), retrait ; sous la liste, livrée du navire choisi changée en place (en préparation comme en cours), cap
vrai initial et statut de départ modifiables en préparation, statut en vigueur grisé en cours (§ 9.3). Éditeur de route sur un brouillon :
« Tracer » (clic : point après le point choisi ; glisser : déplacer ; Suppr : supprimer ; élastique avec route vraie
et distance en milles), vitesse du premier segment, départ (hh:mm:ss d'exercice), fin, réglages du point (vitesse,
attente en minutes, giration automatique, rayon en milles ou barre en degrés, statut au passage, « Inchangé » par défaut), « Appliquer » (un seul message
`route`), « Sans route », « Annuler ». Carte : routes de tout le trafic, points numérotés, sens, départ en tirets,
segments parcourus pâlis, point visé plein, point choisi dans l'éditeur cerclé de blanc, fin marquée (barre, croix,
ancre), attente encadrée, route du navire choisi en orange (les autres en ocre pâle).

**Carte.** La plus grande place de l'écran (polices et panneaux réduits, colonne Environnement repliable). Carte
marine S-57 du monde (cellules choisies selon l'échelle d'affichage, SCAMIN ; § 7), dans le plan Lambert Manche tourné de la convergence au centre de la vue, Nord vrai en haut (ETDEL, 30/11/2026 ; À faire 0.38.0), rendue par Python
(`pytheas/outils/rendu_s57.py`) et dessinée par Phileas (`instructeur/carte_marine/`), toujours en couleurs de jour
et sans bascule (ETDEL, 14/11/2026) ; carte de situation (§ 11.1) seulement pour une zone sans rendu S-57 ; traits antialiasés aussi fins que la carte SHOM (1 à 2 px) ; informations au choix (cases Sondes, Isobathes, Balisage, Feux, Noms, toutes cochées au départ, choix gardé côté poste ; ETDEL, 14/11/2026), retirées seulement par le SCAMIN et le manque de place, sans seuil d'échelle, sondes les plus faibles d'abord, valeurs des isobathes sur leur ligne ; four shades réglables, seuils toujours croissants, sans profondeur de
sécurité ; pas de choix jour, crépuscule, nuit ; distances en milles, en mètres sous 0,1 mille. Tous les navires en
vérité avec nom et vecteur, navire choisi entouré, navires figés en rouge ; prédicteur ECDIS comme sur tout client
qui affiche une carte (§ 6.4) ; regard de chaque vue 3D des cabines. Seule mention sur la carte : « Ne pas utiliser
pour la navigation », courte ; sources et droits dans l'écran « À propos ».

**Disposition.** Bandeau (connexion, état de l'exercice, heure, boutons du déroulé, accélération, adresse des
cabines, avertissements des cabines repris dans l'infobulle de Lancer ; tient dans 1 280 px logiques, textes coupés
avec texte entier en infobulle) ; onglets « Exercice » (carte, environnement, panneau de droite en deux pages
« Général » et « Trafic et routes ») et « Cabines » (configurateur, § 11.11). Fenêtres connectées groupées par cabine
puis par PC, avec leurs rôles et les groupes d'organes qu'elles tiennent (§ 11.12).

### 10.3 Enregistrement, rejeu, débriefing
- Le serveur archive le journal de chaque exercice (`enregistrements/sessions`) : scénario de la préparation, ordres avec leur numéro de pas,
  réglages d'environnement et d'afficheurs, éclairage, feux, marques, pilote, signaux, vue, acquittements, prise de
  commande, trafic et routes, déplacements, libérations ; événements (contacts, routes, cabines).
- **Sessions archivées**, pour débriefer quand on veut : une session se rejoue au bit près par recalcul (§ 4.8). Le
  journal note l'édition et l'empreinte de la zone et des navires ; si le monde ou un navire a changé, un message le dit
  au moment du rejeu. Les sessions servent au débriefing et au développement (reproduire un bug au bit près) ; elles
  ne sont pas faites pour être gardées longtemps : l'instructeur les supprime quand il le souhaite. Retour arrière depuis un état de
  contrôle, reprise à un instant donné, séquence à vitesse variable, toutes vues : J17.
- **Matière de débriefing**, sans notation, tirée de la session archivée : grandeurs suivies au choix de l'instructeur
  (CPA réel, hauteur sous quille, vitesse et énergie d'accostage, écart à la route), tracé de l'exercice, son de la
  passerelle au rejeu (J17, J24). Débriefing : J24, à revoir avec ETDEL, sans mission.

### 10.4 Éditeurs
- L'éditeur de scénarios est la préparation du poste instructeur, avec l'enregistrement.
- Les éditeurs sont des clients Godot : ils lisent et modifient les fichiers de bibliothèque **par le protocole** ;
  le serveur (Python) valide puis écrit les TOML (§ 3).
- Mondes et navires vivent chacun dans leur dossier, ajoutés par l'utilisateur
  (`installation/NOTICE_ZONES_NAVIRES.md`). Production du monde : § 7 ; assistant de création de navires : § 8.2
  (J23).

## 11. Clients d'affichage (projet Godot Phileas)

Tous les clients d'affichage sont des scènes Godot 4.7.2 du projet Phileas, en GDScript : dépôt git à part
(`_SIMU\Phileas`, projet à la racine) qui prend les modèles des navires et les consoles dans `..\Pytheas`. Pytheas
l'ouvre (poste instructeur, cabines) par les exécutables exportés ou par le projet : `godot --path ..\Phileas` depuis
Pytheas, `godot --path .` depuis Phileas. Ils affichent ce que publie le serveur et lui envoient les commandes, sans
physique (exceptions du § 2 : interpolation, prédicteur ECDIS, client radar). Phileas tient tout l'affichage du monde,
lu dans son contrat (§ 7) : vue 3D (§ 11.2), carte de situation 2D (§ 11.1), carte S-57 du poste instructeur
(§ 10.2).
- **Applications exportées** : Phileas Vue (`Phileas-Vue.exe`, fonction `vue` : vue 3D, vue + conning, tout-en-un
  d'essai ; plein écran selon sa place, `--fenetre` : jamais plein écran) ; Phileas Instruments (`Phileas-Instruments.exe`,
  fonction `instruments` : conning, onglets, instruments, appareils, ECDIS provisoire ; aussi en APK Android ; aucune
  3D : ni `poste/vue3d`, ni `navires3d`, ni la mer) ; Phileas Radar (`Phileas-Radar.exe`, fonction `radar` : client
  radar seul, § 11.4, J20 ; sans 3D) ; Phileas ECDIS (`Phileas-ECDIS.exe`, fonction `ecdis` : ECDIS définitif, § 11.3,
  J18 ; sans 3D) ; Pytheas Instructeur (§ 10.2). `installation\construire.bat`
  produit `_SIMU_ESSAI\Pytheas` (serveur, poste instructeur, banc, rejeu) et `_SIMU_ESSAI\Phileas` (cabine autonome, copiable sur
  un autre PC).
- **Une copie de Phileas par fenêtre** (une fenêtre peut couvrir plusieurs écrans), lancée une fois et
  tenue sur tout le cycle (Charger, Lancer, Décharger) ; son rôle se change sans la relancer. Sans option : écran
  d'accueil (adresse et port du serveur saisis une fois, mémorisés partout ; navire parmi ceux attribués aux cabines ;
  rôles) ; relancé sans option, Phileas Vue reprend son dernier embarquement. Sans serveur, la fenêtre le dit en clair
  et réessaie toutes les 2 s.
- **Vérification** : import Godot (`godot --headless --path . --import`) et lancement réel ; tests GDScript à refaire.
  ETDEL essaie le simulateur tel qu'il est conçu (dossier d'essai reconstruit à chaque jalon), sans lanceur fait pour
  l'occasion.

### 11.1 Poste tout-en-un (outil d'essai)
- Outil d'essai et de développement de la physique, signalé « OUTIL D'ESSAI » ; il reçoit la vérité (flux `etat`).
  **Exclusif** : refusé si une autre fenêtre suit déjà le navire, et aucune autre ne peut le suivre ensuite ; il tient
  tous les groupes d'organes (§ 11.12).
- **Carte de situation** (l'essentiel de l'écran) : vue de dessus, navire à l'échelle, sillage, vecteurs, historique,
  fonds, balisage, ouvrages, décor ; zoom et centrage ; prédicteur ECDIS (§ 6.4, panneau de manœuvre M : vitesses
  transversales avant et arrière, longitudinale, fond, réglages du prédicteur ; V : silhouettes) ; indicateur du vent
  et du courant de l'exercice, réglés au poste instructeur seul (§ 10.2).
- **Panneau de droite** : conning en texte, commandes, barre d'onglets compacte au-dessus (l'onglet choisi s'ouvre en
  grand en incrustation sur la carte, un second appui le referme) ; il tient sans défilement à 1 600 × 900.
- **F3** : passerelle 3D à la place de la carte, sous les mêmes incrustations (§ 11.2) ; **Tab** : pupitre vu du haut
  (leviers, barre, propulseurs, valeurs ordonnées et réelles), aide d'interface sans prétention de réalisme, masqué par
  défaut ; **F4** : mini-carte en vérité, déplaçable, redimensionnable, bouton « Suivre », place gardée.
- **Mode labo** (`--labo` du serveur) : toute fenêtre reçoit la vérité, signalée comme telle ; efforts par module et
  grandeurs locales au poste instructeur ; vecteurs d'efforts par module dessinés sur le navire et courbes en direct
  (À faire 0.31.0) ; courbes aussi à la console de supervision (§ 4.2) ; modules désactivables au lancement
  seulement, jamais à chaud (`--sans-module <module>` du serveur, répétable, noté dans la session et repris par le
  rejeu ; § 4.5).

### 11.2 Vue passerelle 3D (`Phileas/poste/passerelle_3d.gd`, `poste/vue3d/`)
**Principe : « mixte statique ».** L'esprit d'un jeu de simulation navale, avec le sérieux d'un simulateur
professionnel, en fonctions seulement :
- du simulateur professionnel, la justesse de ce qui sert à naviguer : feux et leurs rythmes, bouées, alignements,
  amers, visibilité, horizon ; du jeu, la richesse visuelle : mer, sillage, ciel, météo, navires détaillés ;
- vues **fixées sur la passerelle**, orientables sur 360° ; aucune vue extérieure n'est faite ; ETDEL l'admet en vue
  additionnelle seulement, jamais à la place des vues de passerelle (question 4) ;
- **décor statique** : ports, bâtiments et grues immobiles, sans vie portuaire animée ;
- instruments : sur un poste à un écran, intégrés à la vue (rôle `vue_conning`, ou la tout-en-un d'essai) ; sur un
  poste à plusieurs écrans, vue 3D sur ses écrans, ECDIS, radar et conning sur les autres. Les consoles de la
  timonerie sont un décor à images fixes, jamais nos instruments (§ 8.6).

**Points de vue** (`[postes_de_vue]` de `navire.toml` ; positions et hauteur d'œil : § 8.6) : timonerie (officier debout
derrière le pupitre, recul calculé du pupitre posé, ETDEL, 16/12/2026), aileron
bâbord, aileron tribord, arrière de la passerelle (4 m en arrière des yeux de la fiche, ESTIME), plages de
manœuvre avant et arrière au bordé bâbord et tribord (regardant vers le bas et l'extérieur, l'homme se penche
au-dessus du pavois, site jusqu'à −60°, ESTIME). **Penché borné** : le déplacement des yeux est réduit pour garder 0,25 m entre la caméra et le modèle affiché (ESTIME : plan proche de 0,2 m + 0,05 m), pavois franchi compris, calculé au chargement du modèle (`socle/postes_vue.gd`) ; nul quand les yeux debout sont déjà à moins de 0,25 m (document 40, question 8). Hauteur d'œil réglable dans la vue (À faire 0.31.0).
**Recul réglable de la timonerie** (ETDEL, 16/12/2026) : Ctrl + ↑ vers les vitres, Ctrl + ↓ en arrière, par pas de
0,25 m, ou FWD, STD, AFT de l'onglet VIEW ; F6 de nouveau, ou STD : place de l'officier. Bornes : 0,3 m de la façade, et
le point « arrière de la passerelle » (4 m des yeux de la fiche) ou le fond de la timonerie. Toutes les vues placées de la cabine
changent ensemble (message `vue`, champ `recul`, compté depuis la place de l'officier) : le raccord entre écrans tient. Le secteur vu
ne change pas ; affichage seul, sans effet sur la physique ni sur le rejeu. Ni champ agrandi ni vue inclinée par défaut.
Touches F5 aileron bâbord, F6 timonerie, F7 aileron tribord, F8 arrière, Ctrl + → et Ctrl + ← point suivant et
précédent. **Plan des points de vue** toujours affiché en petit dans le coin bas gauche : schéma élargi du navire (pas
à l'échelle), points cliquables, point actif avec la direction du regard.

**Regard.** Sur 360° et en site (±80°) : bouton droit ou du milieu tenu et glissé (le gauche reste aux incrustations),
touches Suppr et Pg suiv (gauche, droite), Pg préc et Inser (haut, bas), Fin (droit devant ; Maj + Fin : champ par
défaut, le plus large) ; relatif au navire, mémorisé par point de vue. Molette : champ de 75° à 7° (champ vertical
dans une fenêtre 16:9 ; l'ouverture horizontale qui en résulte, 107,5° à 12,4°, est tenue quel que soit le format de la fenêtre, c'est
la hauteur vue qui change ; question 25) ; ouverture au champ le plus large (75°). **Jumelles** : icône (champ de 7°, retour au champ d'avant), masque des
oculaires, réticule gradué en millièmes et relèvement gyro de l'axe de visée au 0,1° (cap gyro + regard ; jamais de
relèvement magnétique). Relèvement précis : arc de l'onglet VIEW (§ 11.9). Plein écran qu'on peut quitter, fenêtres
secondaires comprises. Toutes les touches sont dans la table réglable (F2) et l'aide (F1).

**Scène.**
- **Monde** (contrat : § 7) : `monde.json`, un seul monde en tuiles `z/x/y` de la pyramide, niveaux 9, 11, 13, 15 et
  16, la plus fine présente l'emportant (`tuiles/index.json`, § 7.5),
  `remarquables/*.glb`, `balisage.json` ; glTF « +Y up » (X = Est, Y = haut, −Z = Nord, cap grille 0° vers −Z), tuile
  relative à son coin sud-ouest, axes convertis à un seul endroit (`Phileas/socle/repere.gd`) ; couche de séance
  appliquée au chargement (§ 10.2).
- **Chargement par anneaux autour de chaque caméra** (§ 7.5.3) : proche, 3 km (niveaux 15 et 16, mobilier,
  remarquables détaillés) ; moyen, 10 km (niveau 13, bâti simplifié) ; lointain, jusqu'à l'horizon, environ 40 km
  (niveaux 11 et 9, silhouettes). Hystérésis (déchargement au-delà d'un rayon plus grand que celui de chargement), chargement
  en tâche de fond (l'ancien niveau reste affiché jusqu'à ce que le nouveau soit prêt), anticipation dans l'axe de la
  route. Feux, amers et remarquables toujours chargés, silhouettes lointaines comprises.
- **Chargement en cours de partie** : Phileas exporté charge le monde sans l'import de l'éditeur Godot ; qu'il ait
  bien les niveaux de détail et les collisions des .glb que cet import produit se vérifie au premier monde, sinon ils
  se produisent autrement ; compression des textures à fixer (§ 7.9.3 ; À faire 0.29.0).
- **Origine flottante** : le navire joué reste à l'origine, le monde est déplacé. **Courbure** de la Terre au rendu
  (shaders), rayon effectif R/(1 − k) ≈ 1,15 R, réfraction k = 0,13.
- **Mer** : plan d'eau global, sans tuiles, au niveau de la marée. Au niveau `compatibilite`, somme de vagues de
  Gerstner ; aux niveaux `standard` et `eleve`, FFT de Tessendorf de GodotOceanWaves (MIT,
  `Phileas/addons/godot_ocean_waves/`), du même spectre JONSWAP. État de la mer tiré du vent publié : force de Beaufort
  continue, hauteur probable de l'OMM, croissance par le fetch mesuré sur les terres, abri local des bassins, période
  de pic 4·√Hs (ESTIME), effet du courant (Longuet-Higgins et Stewart) ; la mer suit le vent en 30 s. Moutons d'après
  Monahan et O'Muircheartaigh, traînées d'écume dès la force 7 ; teinte des petits fonds ; mer aplanie dans les
  coques ; mer arrêtée en pause. Calcul dans le repère du monde : la mer ne tourne pas avec le navire. Méthodes et
  sources : `docs/recherches/0151_eau_meteo.md`, `j8_scene_3d.md`.
- **Sillage** : écume du sillage turbulent, bras divergents à l'angle de Kelvin (19,47°), remous des hélices d'après
  les régimes et pas publiés, ressac le long des rivages et des jetées. Affichage seul.
- **Ciel** : soleil à la position publiée (heure de l'exercice) ; **lune calée sur la marée** (ETDEL, 16/12/2026), calculée
  par le serveur (lumière la nuit) : elle passe au méridien du port de référence 9 h 25 avant la pleine mer réglée
  (`lune.RETARDS_PM_H`, ESTIME tiré des journées des scénarios de marée), fait un tour par jour lunaire (deux marées) et se
  tient sur l'écliptique (latitude nulle : écart au réel de 5° environ au plus), d'où sa déclinaison, son lever, son
  coucher et sa hauteur ; phase d'après le coefficient (question 13). Zone sans marée du monde : lune d'après la date.
  Étoiles réelles
  (ETDEL, 16/12/2026), nuages à la couverture publiée qui dérivent avec le vent ; jour, crépuscule, nuit (nuit très sombre, horizon lisible ; timonerie en
  éclairage rouge discret).
- **Étoiles** : les 5 070 étoiles du catalogue HYG jusqu'à la magnitude 6, à leur place vraie pour la date et l'heure
  de l'exercice et la position du navire : le serveur publie l'orientation du ciel (`navires[].ciel`, temps sidéral local
  et précession, `pytheas/commun/etoiles.py`), le poste tourne le catalogue (`vue3d/etoiles.gd`). Éclat selon la
  magnitude, teinte des plus brillantes, extinction selon la masse d'air ; cachées par les nuages, la brume épaisse, la
  clarté du ciel, la lune, le navire et la terre. Ni noms, ni traits, ni Voie lactée, ni planètes, ni scintillement.
- **Météo** : ciel voilé et mer grise au-delà de 55 % de couverture ou sous la pluie ; pluie en traits autour de l'œil,
  inclinés par le vent apparent, rien sur les vitres ni sur l'écran ; brume selon la visibilité publiée (extinction de
  Koschmieder) et brume locale des zones de l'instructeur. Vitres toujours propres, sans essuie-glaces.
- **Balisage et feux** (`balisage.json`) : bibliothèque de balisage AISM région A instanciée (taille réelle, formes,
  couleurs et voyants réglementaires) ; chaque feu joue telle quelle sa séquence allumé/éteint précalculée au pas de
  0,1 s ; point lumineux de taille constante, couleur de son secteur (relèvements vrais du large convertis en
  relèvement grille par la convergence locale, § 4.7) ; vu dans sa portée lumineuse (loi d'Allard selon la visibilité
  publiée, AISM E-200-2 ; seuil de nuit 0,2 µlx, de jour 1 mlx ESTIME) et dans sa portée géographique (courbure) ;
  alignements visibles dans leur secteur. Méthode : `docs/recherches/j12a_passerelle_3d.md`.
- **Navires** (modèles : § 8.5) : le navire joué vu de sa timonerie, les autres du dehors ; feux réglés à chaque état
  publié, vus dans leur secteur et à leur portée ; marques de jour.

**Niveaux de rendu** (`Phileas/socle/rendu.gd`, `Rendu.NIVEAUX`) :

| Niveau | Moteur de Godot | Ombres | Effets | Mer |
|---|---|---|---|---|
| `compatibilite` (défaut) | Compatibility (OpenGL 3.3) | aucune ombre portée | MSAA 2× | Gerstner |
| `standard` | Forward+ | deux cascades, 700 m | MSAA 4×, lueur | FFT, deux cascades |
| `eleve` | Forward+ | quatre cascades, 1 500 m | MSAA 4×, lueur, SSR, SSAO | FFT, trois cascades |

Le projet est en Compatibility : Phileas se relance une fois en Forward+ pour `standard` et `eleve`. Choix au bouton
« Réglages » du bandeau de la cabine (`user://rendu.cfg`) ou par `--rendu` de Phileas, du lanceur et du serveur. Les
trois niveaux tiennent largement plus de 60 i/s sur le PC de développement (RTX 3050, 1 600 × 900) ; à mesurer sur les
PC d'ETDEL. Jugement de l'aspect des modèles à ce niveau : § 8.8.

**Options d'essai** : `--passerelle`, `--vue`, `--regard`, `--site`, `--champ`, `--capture`, `--capture-apres`,
`--capture-heure`, `--mesure-ips`, `--modeles-tiers`, `--rendu` ; `--meteo-essai` (poste instructeur : nuages et
pluie envoyés).

### 11.3 ECDIS
L'appareil (ECDIS provisoire, OpenCPN, ECDIS définitif de J18, symbologie, cibles AIS et ARPA) est au § 6.7. Ici,
l'affichage : rôle de fenêtre `ecdis` de Phileas Instruments (ECDIS provisoire), avec le panneau de manœuvre M et le
répétiteur d'anémomètre ; l'ECDIS définitif sera l'application Phileas ECDIS (J18) ; place dans la cabine : § 11.6, § 11.11. Le prédicteur est tracé par chaque client qui affiche une
carte, avec ses propres réglages, jamais par le serveur (§ 6.4). Radar et ECDIS côte à côte sur un même écran : à venir.
Cartes de l'ECDIS (ETDEL, 15/11/2026) : l'ECDIS a **toutes les cellules du monde** (une par bande et par zone, § 7.5.2), pas seulement celles du lieu de l'exercice, comme un appareil réel qui a toutes ses cellules installées : ce sont les cartes de toutes les zones présentes dans `monde\` du serveur, une zone posée là apparaissant sans autre réglage. Elles arrivent par le serveur et le protocole (règle 2 : Phileas ECDIS peut tourner sur un autre PC), jamais par lecture directe du dossier. Affichage dans le plan Lambert Manche tourné de la convergence au centre de la vue, Nord vrai en haut, comme la carte du poste instructeur (ETDEL, 30/11/2026 ; À faire 0.38.0).

### 11.4 Radar (client radar)
Application **Phileas Radar** (`Phileas-Radar.exe`, Windows, sans 3D) : un client radar par écran radar, sur le PC qui
porte cet écran ; le serveur calcule les échos et envoie la vidéo
brute, le client fait le traitement d'affichage et l'ARPA (§ 6.3). Rôle de fenêtre `radar`, seul (pas d'onglets) :
`Phileas/poste/radar/` (chantier `radar_phileas`), à la manière du BridgeMaster E, vidéo reçue sur `--port-radar`
(47302 par défaut), réglages de l'émetteur par le message `radar` ; ARPA sur la vidéo, RM(R), RM(T), TM, décentrage,
Max View, index parallèles, réglage des valeurs par clic et molette. Application exportée Phileas Radar (fonction
`radar`, `poste/applications.gd`).

### 11.5 Commandes à l'écran
- Leviers par ligne d'arbres (régime ou pas), échelle AV/Stop/AR, mode MANŒUVRE/COMBINÉ, DRAPEAU, air de lancement ;
  barre commune ou cadran par safran, SYNCHRO (§ 11.12) ; propulseurs d'étrave : un ordre commun (−100 à +100 %, au
  pour cent) pour tous les propulseurs en service, bouton lumineux par propulseur sur un plan de l'avant, combinaison
  suivante (N) ; propulseurs grisés quand la machine ne les alimente pas (§ 5.6). Guindeau (filer, virer, frein,
  stoppeur, bord) : J14.
- Dans le langage d'OpenBridge (Web Components v1.0.1, Apache-2.0 ;
  `Phileas/poste/instruments/commandes_openbridge.gd`, `poste/pupitre.gd`), à la souris et au tactile ; mêmes ordres
  et mêmes valeurs voulues partout (`poste/commandes.gd`), rien n'est recalculé.
- Clavier : touches de conduite de la table réglable (§ 12). Sifflet : onglet SIGNALS (§ 11.9).
- Pupitre vu du haut (Tab) : tout-en-un seulement ; aucune fenêtre `vue3d` n'en a.

### 11.6 Postes de conduite multi-écrans
- Une **cabine** conduit un navire ; ses écrans sont répartis sur un ou plusieurs PC, pour ajouter des écrans et
  partager la charge. Le serveur n'envoie que le monde réel en direct ; chaque cabine calcule l'affichage de ce monde et
  de ses instruments.
- Références : 1 écran (vue + conning, rôle `vue_conning` : vue 3D en haut, bande d'instruments à onglets en bas,
  hauteur réglable à la poignée) ; 2 écrans (vue, instruments) ; 3 écrans (vue, instruments, commandes) ; plusieurs
  vues 3D en panoramique. Cible d'ETDEL : vue 3D de la passerelle en haut (un ou trois écrans), en dessous ECDIS,
  conning, radar (`docs/references_visuelles/poste_trois_ecrans_ecdis_vue_conning_radar.png`,
  `poste_vue_avec_bande_conning_en_bas.webp`).
- Un PC de vue peut n'avoir ni clavier ni souris : plein écran d'après sa place (§ 11.11), piloté par l'onglet VIEW.
- Répartition par PC choisie à la création de la cabine : la 3D sur les PC puissants, le reste sur les modestes. Le
  budget du décor se règle sur un PC puissant, un niveau plus léger restant en secours.
- Le monde n'existe que sur le serveur. Un PC à vue 3D demande au serveur les tuiles et fichiers du monde dont il a
  besoin, au lancement de l'exercice puis au fil de ses anneaux, avec de l'avance sur le navire, et ne les garde qu'en
  mémoire : rien sur son disque, rien à purger, un monde mis à jour sert au chargement suivant. Le PC du serveur lit ses
  fichiers directement. Les PC à vue 3D sont reliés au réseau filaire. Seule exception : un OpenCPN sur un autre PC
  reçoit au chargement les cellules S-57, le GRIB et les marées dans un dossier temporaire, effacé au déchargement.
  Tailles, temps du chargement initial et avance de demande se mesurent sur le premier monde (Le Havre, § 7.12.5).
- Changement de disposition sans redémarrer le serveur ; configurations des cabines : § 11.11.

### 11.7 Sortie NMEA 0183
Au § 6.6 : trames NMEA 0183 au format IEC 61162-450, émises par le serveur à partir des mesures des seuls instruments
en service, lues par Phileas Instruments et par un logiciel externe (OpenCPN).

### 11.8 Cabines et fenêtres
- **Phileas = cabine** : conduite et affichage. Ni environnement, ni pause, ni accélération, ni choix du scénario.
  Plusieurs navires joués, une cabine par navire ; chaque cabine voit les autres navires (vues, AIS).
- **Rôles de fenêtre** (`--role`, regroupables par virgule, cases de l'écran d'accueil, ou configurateur ;
  `pytheas/commun/protocole.py`) : `tout_en_un` (défaut, § 11.1), `vue3d` (affichage pur, sans onglets ni pupitre),
  `vue_conning`, `conning` (conning complet, tous les onglets), un rôle par onglet (`conduite`, `feux`,
  `signaux`, `vue`, `mouillage`, `amarrage` ; sondeur et pilote à part : FE-700 et NAVIPILOT), instruments et appareils (§ 6), `mosaique` (appareils côte à
  côte), `ecdis` (§ 11.3), `radar` (§ 11.4), `ecran` (écran en configuration, § 11.11).
- **Droits par organe**, vérifiés par le serveur (refus explicite) : conduite : `tout_en_un`, `conning`,
  `vue_conning`, `conduite` ; feux et marques : `tout_en_un`, `conning`, `vue_conning`, `feux` (et l'appareil
  `nl95`) ; signaux : `tout_en_un`, `conning`, `vue_conning`, `signaux` (et `zoellner`) ; vue : `tout_en_un`,
  `conning`, `vue_conning`, `vue`, `vue3d` ; pilote : `tout_en_un`, `conning`, `vue_conning`,
  `navipilot`. Une fenêtre sans le droit garde ses touches sans effet. Prise de commande : § 11.12.
- **Plusieurs fenêtres par navire**, sur un ou plusieurs PC ; chaque fenêtre a une identité (`--poste` nom du PC,
  `--numero` rang), listée au poste instructeur par cabine et par PC.
- **Bandeau de cabine** : état de l'exercice, badge PAUSE, navire figé en rouge avec sa cause (texte entier en
  infobulle) jusqu'à sa libération, heure ; tient dans 1 280 px logiques ; bouton « Réglages » (niveau de rendu, la
  fenêtre se relance d'elle-même si le moteur change ; modèles 3D téléchargés ; « À propos » : version, sources et
  droits du monde et des modèles).
- Refus du serveur affichés en clair (message de connexion, ou écran d'accueil rouvert avec le motif).
- Aucune alerte « HORS ZONE » en cabine : seul l'instructeur est alerté d'un navire hors du monde.
- **Son** : une seule sortie son par cabine ; son en service par défaut pour la tout-en-un, la vue 3D, le conning et
  les signaux, réglable par rôle. **Sons du bord** : machine selon la puissance, propulseurs, vent, pluie (À faire
  0.32.0). Signaux sonores : § 11.9.
- Navire libéré par l'instructeur : les valeurs voulues de la fenêtre reviennent à zéro au même état publié.

### 11.9 Conning et onglets (`Phileas/poste/conning/`)
**Style.** Conning compact, inspiré des conning de simulateurs professionnels (cible :
`docs/references_visuelles/wartsila_conning_cadrans_ecdis.png`) mêlé au pupitre vu du haut ; inspiration seulement :
ni mise en page, ni marque, ni symbole repris. Il ne prend pas forcément tout l'écran. Dessiné à une taille de
référence et mis à l'échelle de sa place (`panneau_dessine.gd`), lisible à 1 600 × 900 comme dans un petit panneau ;
cibles tactiles de 40 px au moins ; **thème sombre seul**. Le conning ne calcule rien.

**Synoptique comme à bord.** Boutons lumineux : éclairés en service, sombres coupés ; un ordre envoyé pas encore
publié fait clignoter le bord ; l'état publié fait foi. Titres d'un ou deux mots ; aucun mot d'état (« allumé »,
« éteint »), aucun texte d'aide, aucune référence au RIPAM à l'écran.

**Alarmes par onglet.** Tant qu'une alarme d'un onglet n'est pas acquittée, son titre clignote (barres normale et
compacte, onglets regroupés compris) et un buzzer sonne ; acquittée et toujours présente, le titre reste éclairé fixe ;
acquittement dans l'onglet (tenu par le serveur ; codes d'alarme : § 6.10).

**Onglets** (chacun est un rôle, regroupables librement ; aucun rôle n'impose une liste d'onglets ; titres et
libellés en anglais, comme tout ce qui est à bord, § 3) :
- **CONNING** : cap sur rose (cap seul), giration avec la gîte, régime et pas de chaque ligne, jauge de charge
  verticale (puissance absorbée sur puissance maximale ; à défaut, régime en % titré « RPM » ; vert, orange au-delà de
  85 %, rouge au-delà de 100 %), vitesses (fond, surface, transversales avant et arrière, route fond) et fond ; bloc
  COMMAND avec les boutons TAKE COMMAND (§ 11.12).
- **ECHO SOUNDER** et **AUTOPILOT** : § 6.8 et § 6.9 ; dans le conning seulement.
- **LIGHTS**, **SIGNALS**, **VIEW** : ci-dessous.
- **ANCHOR** (J14) et **MOORING** (J15) : à venir.

**Feux.** Feux et marques du navire propre se règlent dans cet onglet, jamais au tableau des feux façon NL95 (code
gardé, inutilisé, jamais proposé comme tableau des feux : § 6.8). Ne pas redessiner l'onglet sans demande d'ETDEL.
- Navire vu de dessus (contour tiré de la silhouette publiée, largeur exagérée jusqu'à 2,5 fois), chaque feu à sa place,
  allumé dans sa couleur avec son secteur de visibilité ; feu éteint en gris cerclé de sa couleur, un clic sur le feu
  le bascule ; schéma du mât de signalisation (vergue, drisse, feux de la colonne rouge-blanc-rouge-rouge de haut en
  bas, marques hissées aux proportions de l'annexe I § 6).
- Boutons lumineux par feu, groupés : route ; mouillage et éclairage des ponts ; signalisation ; pêche pour
  un navire de pêche.
- Programmes du RIPAM en un appui (route, NUC stoppé, NUC en route, capacité restreinte en route, tirant d'eau (pêche
  à sa place pour un navire de pêche), échoué, aucun) : ils fixent tous les feux et, **de
  jour** (soleil publié au-dessus de −0,833°), hissent aussi les marques correspondantes ; de nuit, ils ne touchent pas
  aux marques.
- Marques de jour composées forme par forme (boule, losange, cylindre, cône pointe en haut, cône pointe en bas ;
  quatre au plus) ou par programme (aucune, mouillage, NUC, capacité restreinte, tirant d'eau, échoué, pêche).
- Le serveur tient l'état (`EtatNavire.discrets["feux"]` et `["marques"]`, messages `feux` et `marques`), appliqué au
  début du pas suivant, journalisé et rejoué ; feux éteints au lancement ; un navire figé garde ses feux et en reçoit
  les ordres. Pas de feu de manœuvre (RIPAM r. 34 b : facultatif ; retiré par ETDEL le 14/11/2026) : le sifflet
  n'allume aucun feu.
  Positions des feux : § 8.7.

**Signaux.** Sifflet tenu (relâché quand on quitte le bouton, qu'on change d'onglet ou que la fenêtre perd le focus ;
coupé par le serveur à la fermeture de la fenêtre, et par la fenêtre au bout de 30 s sans fin), son bref (1 s) et
prolongé (5 s) (r. 32), signaux de manœuvre et d'avertissement (r. 34) à intervalles d'environ 1 s, 0,5 s pour les
cinq sons brefs et rapides (ESTIME), signaux par visibilité réduite automatiques toutes les 110 s (r. 35). Le serveur
relaie le son à toutes les fenêtres de cabine avec la position du navire, la fréquence et la portée de son sifflet
(annexe III selon la longueur : 200 m ou plus 2 milles, 75 à 200 m 1,5 mille, 20 à 75 m 1 mille, moins de 20 m
0,5 mille ; fréquence retenue : moyenne géométrique de la plage, 118, 213 et 418 Hz, ESTIME,
`feux_navire.sifflet_navire`) ; chaque fenêtre le joue avec le retard du parcours (343 m/s) et un gain
(30 m/d)^0,73 (ESTIME), muet au-delà de 1,5 fois la portée. Sons générés par le code (`sons.gd`), aucune ressource
sous licence. Cloche et gong : J14. Le trafic (sifflet, signaux de brume de la r. 35) et le balisage (signaux de
brume de `balisage.json`, § 7.8.5) se font entendre aussi, en son directionnel qui s'éteint avec la distance (À faire
0.32.0).

**Vue.** Plan du navire avec les points de vue cliquables ; cercle gradué tous les 10° autour du contour, arc épais de
la largeur réellement vue (`Phileas/socle/panorama.gd`, `secteurs` : même calcul pour la caméra, cet arc et le cône de
la carte de l'instructeur) : vue libre, 2·atan(tan(champ/2)·16/9), soit 107,5° au champ de 75° et 12,4° aux jumelles ;
vue placée par la cabine, bords de l'écran vus de l'œil (§ 11.11), que le serveur joint au message `vue` (une fenêtre libre les
reçoit ainsi) ; arc tourné du relèvement du regard : glissé au dixième de
degré (plus fin loin du centre), appui sur le cercle, molette 1° (Maj 5°) ; pendant un glissé, 10 ordres par seconde
au plus, le dernier au relâchement ; relèvement en convention marine (« 30° STBD ») ; site, horizon, droit devant,
jumelles ; yeux de la timonerie (FWD, STD, AFT, § 11.2). L'onglet pilote les vues 3D du navire, même sur un autre PC (message `vue` relayé par le serveur,
journalisé) ; il suit le point de vue publié par une vue 3D changé à son clavier ou à sa souris (au plus quatre envois
par seconde) ; un secteur par écran de vue de la cabine. Dans la tout-en-un, il pilote sa propre passerelle 3D.

### 11.10 Instruments et commandes séparés de la vue (`pytheas/serveur/flux.py`)
- Le serveur est le monde réel ; une fenêtre ne reçoit que ce que voit ou mesure son poste. Flux construits une fois à
  chaque publication (10 Hz) :
  - `etat` (vérité complète) : poste instructeur, tout-en-un d'essai, toute fenêtre en mode labo ;
  - `monde` (fenêtres de vue) : par navire, pose et mouvements, gîte, vitesse surface, régimes et pas réels (remous),
    feux et marques ; environnement visible ; soleil à l'heure de l'exercice ; nombres arrondis à la précision de
    l'affichage ;
  - `instruments` (autres fenêtres de cabine, et `vue_conning`) : état des commandes du navire de la cabine, alarmes,
    instruments en service, afficheurs éteints ; aucune grandeur mesurée ;
  - NMEA des instruments en service et AIS (§ 6.6). Un champ sans instrument en service s'affiche en tirets.
- Instruments en service et afficheurs, copies d'un appareil : § 6.5. Doublons d'appareils au choix de l'instructeur,
  ou quand la cabine a plusieurs postes de commande ; réglés en préparation ou au configurateur (§ 11.11).

### 11.11 Cabine dessinée, panoramique, Android
**Écrans de cabine.** Phileas Vue ou Phileas Instruments lancé sur chaque écran (« Écran de cabine »,
`--configuration --ecran N`, `installation/ecran_cabine.bat`) s'annonce au serveur (message `ecran`). Identité stable :
nom du PC, numéro d'écran de Windows, résolution, identifiant d'appareil tiré au premier lancement ; jamais l'adresse
IP. En configuration, l'écran affiche son grand numéro, le nom du PC, l'écran et la résolution ; un écran jamais vu est
non attribué ; un écran connu garde son grand numéro et reprend sa place (`enregistrements/cabines/etat.json`) ; deux
fenêtres sur un même écran se distinguent par « /2 ». Le numéro suit la fenêtre (ETDEL, 14/11/2026) : passée sur un
autre écran du PC, elle garde son grand numéro et sa place tant qu'elle tourne ; relancée, elle prend ceux de l'écran
où elle s'ouvre, d'abord une place de son application. Deux fenêtres d'un même écran se placent toutes deux dans une
cabine (la vue et les instruments sur un moniteur), sauf avec une fenêtre étendue à plusieurs écrans. Un téléphone ou
une tablette garde son numéro et sa place dans les deux sens. Une fenêtre qui se reconnecte (même processus) annonce son dernier écran (`ecran.reprise`) et le retrouve, avec son numéro et sa place, si l'ancienne session est muette depuis plus de 1,5 s (`DELAI_REPRISE`) ; Phileas attend 2 s avant de se reconnecter (`DELAI_RECONNEXION`), donc une coupure vue passe. **Limite** : un processus relancé n'a pas de dernier écran à annoncer ; relancé moins de 5 s après le gel ou la coupure, c'est-à-dire avant l'expiration de l'abonnement de l'ancienne session (`DUREE_ABONNEMENT` = 5 s), il devient l'écran « /2 », sans place, et le reste après l'expiration de l'ancienne ; relancé après les 5 s, il prend l'écran de base et sa place. Deux fenêtres vivantes sur un même écran : la seconde reste « /2 ». Chaque fenêtre donne ses informations à l'instructeur, dont la
taille physique de l'écran donnée par Windows, saisie à la main en secours, et la taille de la fenêtre. Rien ne se
configure dans Phileas.

**Configurateur** (onglet « Cabines » du poste instructeur, `Phileas/instructeur/configurateur/`) :
- cabines créées, nommées, supprimées (toutes ne servent pas) ; liste des écrans par cabine et par PC, liste des non
  attribués ;
- plan de la cabine vu de dessus : œil, écrans glissés et orientés à leur distance, taille de l'image, hauteur du bord
  bas, pose debout ou à plat (un écran de vue reste debout : refusé à plat par le serveur) ; magnétisme entre écrans,
  réglable ; suppression d'un écran depuis le plan ; plusieurs écrans réunis en une fenêtre ; bouton « Raccorder les
  vues » : écrans de vue jointifs autour de l'œil, à leur distance ;
- **hauteur utile d'un écran de vue** (ETDEL, 16/12/2026, pour un vidéoprojecteur) : part de la hauteur de l'écran où la
  vue est montrée, de 30 à 100 % (100 % par défaut : tout l'écran), le reste noir ; image centrée (défaut), en haut ou en
  bas. Le secteur horizontal ne change pas ; l'ouverture verticale est celle de la bande. L'horizon garde sa place vraie
  sur l'écran (hauteur de l'œil) ; si la bande ne le contient pas, elle glisse du nécessaire pour le garder à 10 % de sa
  hauteur de ses bords (ESTIME), sans inclinaison de la vue (`pytheas/serveur/cabines.py`, `zone_image`) ;
- **ouverture d'un écran de vue limitée à 60° de part et d'autre de sa normale** (120° pour un écran de face ; ESTIME) :
  l'image plane étire ses bords de 1/cos² en largeur et 1/cos en hauteur (90° : 2,0 et 1,4 fois ; 120° : 4,0 et 2,0 ;
  150° : 14,8 et 3,9). Vu depuis l'œil placé au configurateur, l'étirement se compense exactement ; il se voit de toute
  autre place. Le configurateur refuse un geste qui la dépasse ; une cabine déjà enregistrée s'ouvre quand même (question 26) ;
- nom lisible de chaque place ; rôles et onglets au choix : une fenêtre Instruments affiche les onglets cochés, eux seuls (ETDEL, 16/12/2026) ; « Conning complet » coche les siens, en cocher ou décocher un passe à « Onglets au choix » (radar et ECDIS ne s'y choisissent pas : `Phileas-Radar.exe` et `Phileas-ECDIS.exe` ne font qu'une chose ; la place d'un écran radar ou ECDIS porte son type d'office, liste grisée affichant « Radar » ou « ECDIS », l'instructeur la rattache seulement à une cabine ; une vue déposée sur une telle place la recentre debout) ; GPS (1 ou 2) et gyro (1 ou 2) montrés par la place, proposés quand elle montre une position ou un cap (FA-170 et RD-33 : premier en service, § 6.5) ; plein écran de la fenêtre de la place (case « Plein écran », décochée par défaut, ETDEL, 15/11/2026 : en fenêtre sur son écran ; sans effet sur téléphone et tablette ni pour des écrans joints ; une fenêtre sans place s'ouvre en fenêtre ; F11 bascule toujours) ;
  instruments en service (appliqués au navire de la cabine) ;
  identification (le numéro clignote sur le vrai écran) ; remplacement, retrait ; suppression d'un écran absent non
  attribué (ETDEL, 14/11/2026) ; répartition par PC (§ 11.6) ;
- bascule d'un écran, d'une cabine ou de tous en simulation ou en configuration, par l'instructeur seul ; en
  simulation, le serveur lie la session à sa place et lui envoie son affectation ; la fenêtre suit sans relance ;
  charger le monde passe en simulation tous les écrans placés, comme celui qui arrive ensuite (la disposition est alors
  figée : un écran laissé en configuration y resterait) ;
- écrans absents : place grisée, avertissement par cabine, en rouge sans écran de conduite présent ; le lancement n'est
  jamais bloqué ; un écran qui revient reprend sa place ;
- configurations enregistrées sur le serveur par cabine et type de navire (`enregistrements/cabines/<nom>.toml`, angles
  en degrés ; premier mot de `[identite] type`), chargées en une action, renommées, supprimées, exportées et importées
  (archives zip) ;
- disposition figée pendant que le monde est chargé (question 1) ;
- fenêtres libres (rôle de la ligne de commande ou de l'écran d'accueil) : annoncées, listées, pilotées seulement si
  l'instructeur les bascule, ou les place avant leur embarquement ; embarquées, elles gardent rôle et navire quand il
  dessine la cabine ;
- sortie du mode « Écran de cabine » : bouton « Changer de rôle » sous le grand numéro, retour à l'accueil.

**Arrêt et rechargement d'un exercice (ETDEL, 16/12/2026).** Aucune fenêtre n'est à fermer ni à relancer.
- À l'arrêt, chaque écran placé dans une cabine reste ouvert et connecté et passe à son écran d'attente : grand numéro et
  données techniques.
- Au lancement du même exercice ou d'un autre, chacun reprend seul ce que l'instructeur a configuré : rôle, navire,
  instruments cochés. Cela vaut pour Vue, Instruments, ECDIS et radar, et pour une fenêtre libre dont l'écran a une place
  aux rôles de son application. Une fenêtre libre sans place garde son rôle et se vide à l'arrêt.
- Les appareils restent comme on les a laissés à l'arrêt, allumés ou éteints (§ 6.5) : GP-170 allumé, l'ECDIS a sa position
  dès la relance. Éteints au premier lancement et après une relance du serveur.
- Une fenêtre en attente dont la connexion est tombée se reconnecte seule et suit la même règle.
- Une vue reprend son secteur et sa hauteur utile ; restée ouverte, elle garde aussi son regard et son recul. Une vue qui
  s'ouvre ou se reconnecte prend le regard, les jumelles et le recul des vues de la cabine déjà là, sans leur imposer les siens.

**Retour d'un poste** (`Phileas/reseau/client_pytheas.gd`). Serveur relancé, réseau coupé ou appareil en veille : la
fenêtre le voit seule, rouvre sa session et reprend son rôle et son navire, ou le nouveau navire de sa cabine. La commande
des organes, rendue à la coupure (§ 11.12), est à reprendre à la main.

**Vue panoramique** (Python calcule : `pytheas/serveur/cabines.py`, `vue_place`). Pour un écran de centre C,
d'orientation θ (normale n = (sin θ, cos θ), axe r = (cos θ, −sin θ)), de largeur L, de hauteur H, de bord bas z_b, vu
de l'œil E à la hauteur h : d = (C − E)·n, s = (C − E)·r ; bords en projection décentrée à distance unité :
gauche (s − L/2)/d, droite (s + L/2)/d, bas (z_b − h)/d, haut (z_b + H − h)/d ; caméra orientée selon la normale,
frustum décentré (Camera3D en KEEP_HEIGHT, `Phileas/socle/panorama.gd`). Écrans jointifs : bords communs dans
la même direction ; écrans de tailles différentes admis. **Regards liés** : le regard tourne l'ensemble, le point de
vue d'une vue liée est relayé aux autres vues liées du navire. **Jumelles liées** : grossissement
k = tan(champ normal/2)/tan(champ/2) sur tous les écrans, azimuts des bords divisés par k. Plusieurs écrans de vue dans
une même fenêtre partagent un monde 3D (`--panorama`) ; vue + conning : frustum réduit à la partie 3D. Repères
mesurés sur le PC de développement (Compatibilité, moyenne) : 675 i/s pour une vue, 338 i/s pour trois écrans dans un
processus, 256 à 270 i/s pour trois processus séparés.

**Android.** Phileas Instruments seulement (pas de page web) : préréglage « Phileas Android »
(`fr.etdel.phileas.instruments`, arm64-v8a, Compatibility, permission INTERNET seule, orientation capteur, écran
toujours allumé), étape facultative de `installation/construire.ps1`, interface tactile portrait et paysage
(`Phileas/socle/android.gd`), pages mises à l'échelle sur téléphone ; notice `installation/NOTICE_ANDROID.md`. Rôles
légers visés : sondeur, anémomètre, guindeau, feux.

### 11.12 Prise de commande organe par organe (`pytheas/serveur/poste_commande.py`, `Phileas/poste/commandes.gd`)
- **Tenue par le serveur, par navire et par groupe d'organes** : machines (leviers ou régime, pas, mode, drapeaux) ;
  chaque safran commandé un à un (`safran_<nom>`, navire à plusieurs safrans) ou la barre commune ; propulseurs (ordre
  commun et choix). Plusieurs postes se partagent un navire et voient la même chose ; un poste est une fenêtre, un
  pupitre Gnomon ou une manette (même identifiant opaque ; pupitres et manettes en J25, § 12). Au départ, personne n'a
  la commande (`PREMIER_POSTE_PREND_TOUT` faux) ; la tout-en-un, exclusive, tient tout.
- **Boutons lumineux TAKE COMMAND** dans le bloc COMMAND du conning, près de leurs organes (croquis
  `Gnomon/Sans titre.png`) : sous les leviers (machines, avec le mode et les drapeaux), sous chaque safran, sous les
  propulseurs (avec leur choix) ; seuls ceux qui servent au navire (KVLCC2 et chalutier : machine et barre ; ferry
  d'Hiroshima : machines, barre, propulseur ; E-Flexer : les cinq). Allumé : ce poste a la commande.
- **Rien ne bascule** : un appui prend toujours la commande, même répété ; on ne la rend jamais : elle se perd quand un
  autre poste la prend, ou quand le poste se ferme (groupe vacant, ordres gardés). Organe non tenu : grisé, sans effet,
  à jour. Le serveur refuse les ordres d'un groupe non tenu.
- **SYNCHRO**, à côté du bouton du safran bâbord : SYNCHRO et TAKE COMMAND du safran tribord s'excluent, ils disent où
  va la commande du safran tribord. SYNCHRO prend aussi le safran bâbord (les deux allumés) ; le bâbord commande alors
  les deux, le tribord s'aligne aussitôt et son curseur est sans effet. TAKE COMMAND du tribord sort de la synchro
  (SYNCHRO s'éteint, le tribord s'allume, le bâbord reste allumé) ; aucun ordre ne part, le tribord garde la valeur
  reçue sous synchro (question 10). **Locale à la fenêtre, comme à bord** : pour le serveur, le bouton prend les deux
  safrans, et la fenêtre leur donne la même valeur, chacun par son ordre.
- Pendant la synchro de la fenêtre A : B prend le bâbord → A éteint son bâbord, garde SYNCHRO, et son cadran du bâbord
  commande le seul tribord ; B prend la synchro → tout s'éteint chez A ; B prend le tribord → A garde le bâbord,
  SYNCHRO s'éteint.
- **Pilote automatique** : il demande tous les safrans (TAKE COMMAND de l'onglet Pilote, TAKE OVER du NAVIPILOT) ;
  pilote engagé, prendre un safran ne le débraye pas ; le premier ordre de barre le met en manuel (§ 6.9).
- Protocole : `commande.groupe`, message `etat_commande`, `salle.fenetres[].groupes`. Changements de poste journalisés
  comme événements sans effet sur le monde ; rejeu au bit près.

## 12. Commandes et périphériques
- **Clavier et souris** : table de touches reconfigurable (F2, `Phileas/entrees/touches.gd`), touches à leur position
  sur le clavier et affichées selon sa disposition (AZERTY, QWERTY), aide F1 ; aucun contrôle ne prend le focus ;
  échelle du texte Ctrl + +, Ctrl + −, Ctrl + 0 (75 % à 200 % ; Ctrl + 0 : celle de l'écran), en cabine comme au poste
  instructeur (ETDEL, 15/11/2026 : « densifier »).
- **Écran tactile** : Godot émule la souris au toucher ; cibles de 40 px au moins.
- **Manettes HID** du commerce : affectation des axes configurable (J25).
- Plusieurs périphériques simultanés, sur un ou plusieurs PC ; chaque pupitre ou manette est un poste qui tient des
  groupes d'organes comme une fenêtre (§ 11.12).

**Pupitre Gnomon** (dépôt `Gnomon` cloné à côté de Pytheas ; agent gnomon). Joystick USB fait maison, disposé comme le
bloc COMMAND du conning de l'E-Flexer.
- **Organes** : 5 leviers sur servomoteurs (machines bâbord et tribord, safrans bâbord et tribord, propulseurs) ;
  5 boutons de prise de commande avec une LED au-dessus de chacun : 1 machines, 2 safran bâbord, 3 synchro (le levier du
  safran bâbord commande aussi le tribord), 4 safran tribord, 5 propulseurs.
- **Prise de commande** : un appui prend toujours la commande, même répété ; on ne la rend jamais, elle est prise
  ailleurs (autre pupitre, conning). 3 et 4 s'excluent et montrent où va la commande du safran tribord ; 3 allume 2 et 3.
  Le conning à l'écran fonctionne de la même façon (§ 11.12).
- **Liaison : USB seul**, vu par Windows comme un joystick, sans pilote, sans port série ni passerelle. Le pupitre
  publie les 5 axes, les 5 boutons et son adresse ; il gère 3 et 4 lui-même : quand il a la commande, il envoie barre
  bâbord et barre tribord, en synchro comme hors synchro (en synchro, le tribord reçoit ce que donne le levier bâbord).
  La prise de commande passe par Phileas, qui sait toujours où est la commande ; par le même câble (rapport HID de
  sortie), Phileas dit au pupitre ce qu'il tient (voyants) et où amener les leviers machines. Sans PC : voyants éteints,
  moteurs débrayés, axes et boutons lisibles.
- **Moteurs : leviers machines seulement.** Sans la commande, le servo amène le levier sur l'ordre en cours ; à la
  commande, couple coupé (« débrayé »), levier libre, sans saut. Leviers des safrans et des propulseurs : capteurs
  seuls, couple toujours coupé, la réduction retient le levier ; à la prise de commande, et pour le safran tribord à
  la sortie de la synchro, l'ordre saute à la position du levier.
- **Plusieurs pupitres** : adresse de chaque pupitre par interrupteur DIP (16 adresses, indépendante du port USB,
  donnée dans le rapport et dans le nom USB « Gnomon 3 ») ; plusieurs fenêtres de conning et plusieurs pupitres
  peuvent se partager un navire. Pupitre débranché alors qu'il tient la commande : commande vacante, ordres gardés.
- **Matériel proposé** (`Gnomon/NOMENCLATURE.md`, `Gnomon/electronique/CABLAGE.md`, `schema_cablage.svg`) : carte
  Olimex ESP32-S3-DevKit-LiPo (USB natif en USB-C), 5 servos Feetech à bus (STS3215-C046 ou SCS0009, un modèle par
  pupitre) et adaptateur Waveshare Bus Servo Adapter (A), 5 boutons simples et 5 LED, interrupteur DIP à 4 positions,
  chargeur USB 5 V de 2,4 A au moins pour les servos avec des STS3215 (masses communes, jamais le 5 V du chargeur sur
  le +5 V de la carte) ; avec des SCS0009, variante sans chargeur, à un seul câble USB, à essayer. Proposé, ni acheté
  ni monté ; achats et choix du servo par ETDEL, en France de préférence, au meilleur prix ; proposé : un servo, la
  carte et l'adaptateur d'abord, pour juger la sensation au levier.
- **Ordre de travail voulu par ETDEL** : définir le joystick, le construire, puis coder ensemble le firmware et la
  lecture par Phileas (requêtes : `Gnomon/REQUETES_PHILEAS.md`). Aucun code de joystick dans Phileas avant.
- **Périmètre** : électronique et firmware seulement ; la partie physique (leviers, boîtier, fixations) est l'affaire
  d'ETDEL. Livrables : nomenclature, câblage et alimentation, firmware, étalonnage, notice ; chaque document se
  termine par ses références.

## 13. Matériel

**Matériel d'ETDEL** : un PC à écran tactile ; un gros PC (le PC de développement : Intel i7-14700K, NVIDIA RTX 3050) ;
deux petits PC ; un portable ; 3 ou 4 écrans en tout ; une tablette Android et deux téléphones Android (rôles légers :
sondeur, anémomètre, guindeau, feux).

| Rôle | Exigence | Repères mesurés (PC de développement) |
|---|---|---|
| Serveur de simulation (Python) | processeur puissant | physique 0,7 à 0,9 ms par navire et par pas de 20 ms ; réseau : 3 % d'un cœur au plus, 4 navires et jusqu'à 21 sessions |
| Vue 3D (Phileas Vue) | carte graphique correcte ; niveau `compatibilite` (OpenGL 3.3) par défaut | plusieurs centaines d'i/s à 1 600 × 900 sur la RTX 3050 |
| Instruments, commandes (Phileas Instruments) | PC modestes, tablette et téléphones Android | — |
| Poste instructeur | PC modeste | — |

La répartition se choisit à la création de chaque cabine (§ 11.6, § 11.11). En développement, tout tourne sur un
seul PC. Aucun achat n'est décidé à la place d'ETDEL.

## À faire

### 0.29.0 — Monde phase 1 : Le Havre pilote
- Phileas lit le contrat du monde (§ 11.2 « Scène » : monde, anneaux, remarquables, mer, balisage ; § 7) à la place
  du paquet de zone (`decor3d/index.json`, `objets3d/index.json`, phases des feux du message `zone` ;
  `poste/vue3d/decor_*.gd`, `reseau/paquet_zone.gd`, `socle/feux.gd`), carte de situation (`poste/carte_tuiles.gd`)
  et carte S-57 du poste instructeur comprises ; la lecture du paquet de zone reste tant que la zone d'essai existe
  (gardée jusqu'à la validation du Havre, puis retirée, sans passer au format du contrat : § 7.16).
- Couche de séance (§ 10.2).
- Vue 3D : tuiles de la pyramide chargées par niveau autour de chaque caméra, la plus fine présente l'emportant
  (§ 11.2, § 7.5.3 ; ETDEL, 16/11/2026 ; ordre de reprise : document 30, À faire 0.29.0).
- Phileas exporté sur le monde du Havre : niveaux de détail et collisions des .glb vérifiés, sinon produits
  autrement ; compression des textures fixée (§ 11.2, § 7.9.3).
- Fluidité au moins égale à la cible sur la machine de référence avec le monde du Havre (budgets de la banque : § 7) ;
  mesure sur les PC d'ETDEL.
- Tests GDScript de Phileas à refaire.

### 0.30.0 — Fonctionnement
- Déroulé du § 10.2 : serveur lancé une fois, sans monde, physique préchargée ; fermer un poste ne l'arrête jamais
  (cabine de `--cabine` comprise) ; Charger, Lancer/Pause (chrono seul), Décharger, écran d'attente « Philéas » (dans
  `salle.py`, Lancer ouvre l'exercice en pause et « Déclencher » démarre le temps) ; copie de Phileas tenue sur tout le
  cycle, rôle changé sans relance.
- Tout modifiable à tout moment : préparation et monde en direct.
- Changement de modèle d'un navire en préparation : vitesse et régime ramenés dans ses bornes (Lancer refusé à
  388,83 tr/min pour 241 au plus).
- Bord du monde : alerte à l'instructeur seul, aucune alerte « HORS ZONE » en cabine (comportement au bord du monde :
  à définir avec le premier monde, § 7.12.5).
- Monde demandé au serveur et gardé en mémoire seulement sur les PC à vue 3D (§ 11.6), éprouvé sur le premier monde,
  en 0.29.0 ou 0.30.0 ; le cache disque de Phileas (`user://paquets`, `reseau/paquet_zone.gd`) est retiré, après la
  fusion du travail en cours sur les tuiles ; copie temporaire pour un OpenCPN sur un autre PC (§ 7.12.5).
- Marée au poste instructeur (§ 10.2) : coefficient, heure de PM d'un port, niveau figeable, journalisés ; vue 3D :
  niveau de la mer, estran, balises posées et flottantes ; écluses et phase de marée ; lune (§ 11.2).

### 0.31.0 — Instructeur et cabines
- **Remarque d'ETDEL du 16/11/2026 à l'essai, à traiter à la reprise dans une session propre** :
  - **Trafic : vérification d'ensemble** (« plutôt bogué ou difficile à utiliser ») : toute la page « Trafic et routes » et le comportement des navires de trafic sont à éprouver en vrai, défauts et gênes d'emploi listés et montrés à ETDEL avant toute correction. Premier cas relevé : donner une vitesse de zéro à un navire de trafic est presque impossible, et le laisser à quai à vitesse nulle l'est quasiment (poste instructeur : agent `instructeur` ; côté serveur : agent `scenarios`).
- Place pour la carte : polices et panneaux réduits, colonne Environnement repliable (à 1 600 × 900, la carte n'a que
  527 px ; Environnement ≈ 320 px, droite ≈ 410 px). Traits S-57 aussi fins que la carte SHOM
  (`instructeur/carte_marine/carte_marine.gd` : 1 à 2 px), comparés au raster.
- Carte de l'instructeur selon le § 10.2 : sans choix jour, crépuscule, nuit ; mètres sous 0,1 mille (l'ECDIS reste
  en milles) ; four shades sans profondeur de sécurité ; regard des vues 3D.
- Mentions : « Vérité du serveur » raccourci ; aucune mention sur la vue 3D (un texte y a été vu : origine à trouver).
- Mode labo : vecteurs d'efforts par module dessinés sur le navire et courbes en direct (§ 11.1).
- Trafic : création et placement à revalider avec ETDEL, route comprise (blocage signalé non reproduit) ; mode armé
  visible ; point refusé sans désarmer, motif durable ; un navire invalide ne bloque pas la préparation. Suppression
  d'un scénario enregistré depuis le poste.
- Créateur de cabine : créer, nommer, supprimer une cabine (le code propose Cabine 1 à 4) ; suppression d'un écran
  depuis le plan ; magnétisme réglable ; plusieurs écrans en une fenêtre ; informations de chaque fenêtre à
  l'instructeur (taille physique de l'écran) ; une sortie son par cabine ; doublons d'appareils ; répartition par PC
  (afficheurs et copies d'un appareil : § 6.5) ; orientation de chaque écran (paysage ou portrait) au configurateur,
  automatique sur téléphone et tablette pour afficher les instruments le plus grand possible (décision d'ETDEL,
  11/11/2026).
- Prise de commande par organe et par appareil (§ 11.12) : à valider à l'essai avec ETDEL (question 3).
- Vue 3D : plein écran choisi par place (§ 11.11), fenêtres secondaires comprises ; plusieurs vues côte à côte : le dézoom
  plante ; hauteur d'œil réglable dans la vue (1,70 m au-dessus du plancher : document 40, § 8.6).
- **Défauts relevés à l'essai des exe hors écran sur `manche`** (23/11/2026, journal `essai_exe_manche.md`), non corrigés, à corriger quand ETDEL le demandera :
  - un exe lancé avec `--navire <nom inconnu du scénario>` (par exemple `eflexer` quand le navire joué s'appelle `propre`) ne suit aucun navire, et le radar n'envoie rien, sans aucun message ;
  - radar d'essai : `--radar-essai portee=0.75` demandé, vidéo reçue à 1,5 NM, cause non cherchée ;
  - ECDIS : trois fois « 3 bips (Alarm) » au départ sur `manche`, sans savoir si c'est l'alarme attendue.
- Android : pages mises à l'échelle sur téléphone, APK refaite ; essai sur un vrai appareil.
- Fenêtre de cabine : la reconnexion du même processus reprend son écran (fait, 27/11/2026). Reste : un processus relancé moins de 5 s après le gel devient « /2 » (cause : pas de dernier écran dans un processus neuf, ancienne session non expirée). Défaut : accepté, à reprendre si ETDEL le demande (identifier l'appareil et l'écran plutôt que la session).
- Essais réels jamais faits : état « à quai » à Port 2000 et au Havre ; poste instructeur ouvert par le lanceur (`Pytheas.exe`, Entrée dans la console) ; page « Trafic et routes » avec le vrai poste (les quatre gênes corrigées n'ont pas été vues à l'écran) ; panneau du configurateur sans radar ni ECDIS dans la liste, flèches ▲ ▼ du conning, homme penché borné en cabine ; cabine sur plusieurs écrans physiques (choix de l'écran, plein écran), gestes du
  configurateur avec un vrai pointeur, relance d'une fenêtre Phileas Vue quand la bascule en simulation change son
  moteur de rendu.
- Adresse du serveur saisie une fois et mémorisée partout ; bandeau « navire figé » : texte entier en infobulle.
- ECDIS provisoire sur S-57 et essai réel d'OpenCPN : § 6.7.

### 0.32.0 — Monde : zones fines suivantes, base de la Manche, vue de loin
- Brume et pluie vues de loin : bancs et rideaux, d'après les zones de l'instructeur.
- Feux éteints le jour : fait pour les feux du trafic (§ 9.3) et du balisage (§ 11.2) : soleil sous −6°, bascule nette ; visibilité de moins de 2 milles pour le trafic seul ; feux du navire joué, d'obstacle, lampadaires et fenêtres non concernés ; feux de jour ou permanents (`exhibition` 1 et 2) allumés jour et nuit ; seuil écrit côté serveur (`feux_navire.HAUTEUR_COUCHER`) et côté poste (`socle/feux.gd`). Écart voulu au RIPAM r. 20 b et à l'AISM. Restent : à voir à l'écran (balisage éteint à midi et à −3°, allumé à −7°) ; à confirmer par ETDEL : `exhibition` 1 allumé de jour (10 feux du maître `port_2000`) et `exhibition` 3 (feu de brume) traité en feu de nuit ; éclairage des ponts du trafic au même seuil (côté serveur, aucun emploi du seuil relevé : à vérifier) ; décor et paysage de la zone d'essai.
- Lumières (feux, villes) selon leur portée et la distance.
- Nuit sans lune sombre, à juger à l'écran avec ETDEL.
- Remous des propulseurs d'étrave.
- Moutons du niveau `compatibilite` très en dessous de la loi (0,5 à 8,8 % de la surface contre 6 à 18 %).
- Mer près des côtes un peu moins saturée au niveau `compatibilite` sans ombres : à surveiller avec ETDEL.
- Sons du bord : machine selon la puissance, propulseurs, vent, pluie (§ 11.8) ; ressources libres d'abord (sons
  Freesound CC0, principe 11).
- Signaux sonores du trafic et du balisage : sifflet et signaux de brume (r. 35), son directionnel qui s'éteint avec
  la distance (§ 9.3, § 11.9).

### 0.33.0 — J13 Houle, tangage, pilonnement
- Roulis et tangage du trafic selon la mer et le vent à sa position (reporté de 0.26.0, décision d'ETDEL du 12/11/2026 : il faut l'état de mer).
- Vue 3D : houle, tangage et pilonnement du navire joué et du trafic ; mouvement des bouées par gros temps.
- Sillage refait sur la mer à houle, selon le § 11.2 : écume du sillage turbulent, bras divergents à l'angle de Kelvin, remous des hélices d'après les régimes et pas publiés, remous des propulseurs latéraux d'après leurs ordres publiés, du côté où le jet sort (poussée vers tribord : remous à bâbord) (jugé insuffisant par ETDEL le 12/11/2026 : trop uniforme, pas de bras de Kelvin, pas de remous d'hélice ni de propulseur ; `poste/vue3d/sillages.gd`).
- Houle réglée par l'instructeur indépendamment du vent : direction, hauteur, période (§ 10.2).
- Origine flottante recentrée par pas discrets alignés sur la tuile de mer, pour que la houle ne saute pas (§ 11.2 ;
  `docs/recherches/bridge_command.md`, q).

### 0.34.0 — J14 Mouillage
- Onglet Mouillage ; commandes du guindeau à l'écran ; cloche et gong à l'onglet SIGNALS ; fin de route « mouiller »
  du trafic.

### 0.35.0 — J15 Amarrage
- Onglet Amarrage.
- Défenses activables sur les quais accostables, classiques ou Yokohama (demande d'ETDEL du 17/11/2026, placée par lui à ce jalon) : étude rendue, `.claude\taches\journal\defenses_quais_etude.md` (existant, valeurs publiées, trois variantes ; la variante recommandée fait choisir par l'instructeur, en préparation, la face de quai, le type et l'espacement). Choix à lui poser avant de coder : variante, seuil de figeage sur une défense (en énergie, elle fige aujourd'hui plus tôt que le quai nu à 0,4 m/s), sources des défenses classiques (table d'ETDEL ou catalogues à lire avec son accord), espacement ; physique : document 10, À faire 0.35.0. Le statut « à quai » du trafic (§ 9.3) est refusé à un point de route et contre un quai à défenses jusque-là.

### 0.37.0 — J17 Retour arrière et rejeu des sessions archivées
- Retour arrière depuis le plus proche état de contrôle, reprise à un instant donné, rejeu d'une séquence à vitesse
  variable avec toutes les vues, depuis une session archivée (§ 10.3).
- Liste des sessions archivées au poste instructeur, rejeu et suppression ; édition et empreinte de la zone et des
  navires notées au journal, rejeu signalé si elles ont changé.
- Tracé de l'exercice et son de la passerelle au rejeu (§ 10.3).

### 0.38.0 — J18 ECDIS
- Application Phileas ECDIS (`Phileas-ECDIS.exe`, fonction `ecdis`, sans 3D ; § 11, § 11.3) : préréglage d'export dans `installation/export_presets.modele.cfg`, construite par `installation\construire.bat`, proposée à l'accueil et au configurateur ; l'ECDIS provisoire de Phileas Instruments reste jusqu'à son remplacement.
- Reste de l'ECDIS (15/11/2026) : cartes de toutes les zones de `monde\` lues (tous les `carte_s57` reçus, cellules chargées à la demande au-delà de 4 zones, `socle/carte_s57/carte_s57.gd` `choisir_cellules`), après la publication côté serveur (champ `zones`, chemins `<zone>/carte/rendu_s57/…`) ; **Nord vrai en haut par rotation de la convergence au centre de la vue** (ETDEL, 30/11/2026, à la place de la Mercator directe) : l'ECDIS et la carte du poste instructeur restent dans le plan Lambert Manche, tournés de γ au centre de la vue (écart Nord grille–Nord vrai : 0,2° à Cherbourg, 1,1° au Havre, 2,0° à Douvres, 2,8° à Dunkerque) ; la physique, la 3D, les tuiles et le monde restent en Lambert Manche (socle) ; fait le 30/11/2026 (`Geo.rotation_nord_vrai`, palier de 0,05°) ; EBL tracée en loxodromie et coordonnées de plan en double précision à grande échelle (tremblement possible à 1:500 sur une zone du monde) ; phrases RPM, RSA, TRD émises par Pytheas pour le bloc Propulsion et le HUD Bow Thruster ; Day Black ; RTZ ; retrait de la transverse de Mercator encore appelée par `poste/radar/ecran_radar.gd`, `instructeur/environnement/` (panneau_environnement, editeur_zones, couche_champs) et la branche sans `plan_proj` de `Zone`.

### 0.39.0 — J20 Radar
- Reste de l'écran radar : lecture canonique du message `radar` et trame d'exemple `radar.json` ; `--port-radar` dans la notice ; deux émetteurs X et S (§ 6.3).
- Application Phileas Radar (`Phileas-Radar.exe`, fonction `radar`, sans 3D ; § 11, § 11.4) : préréglage d'export dans `installation/export_presets.modele.cfg`, construite par `installation\construire.bat` ; rôle `radar` (client radar ; appareil : § 6.3), proposé à l'accueil et au configurateur ; radar et ECDIS côte à côte sur un écran.

### 0.40.0 — J21 Trafic en nombre
- Comportements réactifs du trafic (RIPAM), dispositif de séparation du trafic, maintien de position, suivi d'un autre
  navire ; trafic vu par l'AIS et le radar en nombre.
- Angle de crabe cinématique du trafic sous courant et vent (§ 9.1) ; le code tient le cap dans l'axe de la route.

### 0.41.0 — J22 Station instructeur complète
- Déclenchement des pannes par l'instructeur : machine, propulseurs, guindeau ou frein, gyro, GNSS, radar, AIS
  (modèle : § 5 ; capteurs : § 6).
- Messages aux cabines ; reprise après un navire figé ; vue de ce que voit une cabine.
- Homme à la mer largué depuis le poste instructeur (modèle : document 10, À faire 0.41.0 ;
  `docs/recherches/bridge_command.md`, r).

### 0.43.0 — J24 Évaluation et débriefing
- À revoir avec ETDEL, sans mission : annotations horodatées pour le débriefing, bilan.
- Grandeurs suivies au choix de l'instructeur, sans notation, tirées de la session archivée : CPA réel, hauteur sous
  quille, vitesse et énergie d'accostage, écart à la route (§ 10.3).

### 0.44.0 — J25 Joysticks
- Gnomon : firmware de l'ESP32-S3 et lecture par Phileas, codés ensemble après le montage ; reconnaissance de chaque
  pupitre par son adresse DIP ; affectation à un navire ; groupes tenus par un pupitre comme par une fenêtre ; rapport
  HID de sortie (organes tenus, position voulue des leviers machines ; extension Godot à licence MIT, BSD ou zlib si
  Godot ne sait pas l'envoyer) ; pupitre débranché : commande vacante ; sans rapport du PC : moteurs débrayés
  après un délai fixé dans le firmware ; leviers et boutons des navires à moins d'organes ; axes changés en ordres
  pour les seuls organes tenus, mêmes ordres et mêmes bornes que `commandes.gd` ; détenteur montré au conning et au
  poste instructeur (« pupitre 3 ») ; numéro de série USB lu par `Input.get_joy_info()`, à confirmer sur la carte.
- Manettes HID du commerce : affectation des axes, plusieurs manettes. Les crans et l'étalonnage de Gnomon se règlent dans son firmware.

### 0.45.0 et + — J26+ Options
- Correction de la carte d'OpenCPN par la couche de séance (option).
- Écran « À propos » et attributions, quand le simulateur tourne de bout en bout : au poste instructeur et en
  cabine ; crédits CC-BY des modèles reçus (§ 10.2, § 11.8).
- VHF et communications, sans priorité : ordres aux plages, pilote, VTS joué par l'instructeur, enregistrement pour
  le débriefing.
- Remorqueurs commandés par l'instructeur, qui joue leur patron (§ 10.2) ; interactions navire-navire et
  remorqueurs : document 10.

## Questions ouvertes
1. **Cabines non modifiables** : à partir de quand ? Défaut : disposition verrouillée une fois le monde chargé,
   modifiable après Décharger.
2. **Fin de route du trafic** : garder cap et vitesse par défaut ; stopper, boucler, disparaître restent-ils au
   choix ? Défaut : oui.
3. **Prise de commande** : les choix du § 11.12 sont à valider à l'essai. Défaut : ceux du § 11.12.
4. **Vue extérieure** (caméra qui suit le navire, vue du dessus et de l'arrière), admise en vue additionnelle
   seulement : la faire, et à quel jalon ? Défaut : aucune.
5. **Statut du trafic « affiché en permanence, jour et nuit »** : feux allumés aussi de jour, ou feux la nuit et
   marques le jour ? Défaut : feux soleil sous −6° (bascule nette) et par visibilité de moins de 2 milles, marques de
   jour selon le statut.
6. **Regard de la vue 3D publié « à l'instructeur seul »** : l'onglet VIEW des cabines cesse-t-il de suivre la vue 3D ?
   Défaut : le regard est publié aussi au poste instructeur, et l'onglet VIEW continue de le suivre.
7. **Déclencheurs programmés** (panne, météo, apparition de cible à une heure ou à une position) : en veut-on, et à
   quel jalon ? Défaut : aucun ; à revoir en J24 ; l'instructeur agit en direct.
8. **Gnomon, servomoteurs** : STS3215-C046 ou SCS0009 (en STS3215, chargeur ; en SCS0009, un câble USB à
   essayer) ; valeur des résistances des voyants (références des LED d'ETDEL). Défaut : rien n'est acheté ni décidé
   à la place d'ETDEL.
9. **Champs façon Windy** : couche des rafales, légende, densité et palette réglables ? Défaut : non faits.
10. **Sortie de la synchro à l'écran** : le safran tribord doit-il reprendre une consigne propre (décision « tribord
    reprend sa consigne au recouplage » ; sur Gnomon, l'ordre saute à la position de son levier, § 12) ? Défaut : il
    garde la valeur reçue sous synchro, aucun ordre ne part (`presser`, `Phileas/poste/commandes.gd`).
11. **Rangement de la couche de séance** : où vit `seance\`, et comment le scénario la désigne-t-il ? Défaut :
    `enregistrements/seance/<nom>.json`, nommée dans `[simulation]` du scénario.
12. **Couche de séance monde chargé** : modifiable ? Défaut : non, appliquée à Charger, changée après Décharger ; un
    feu qui s'éteint en cours d'exercice relève des pannes (J22).
13. **Lune et régime de marée** : pleine ou nouvelle lune en VE, et quelle phase entre VE et ME ? Défaut : pleine lune
    à partir du coefficient 70, premier quartier au-dessous ; nouvelle lune au choix de l'instructeur. La place de la lune
    vient de la marée et sa phase du coefficient (ETDEL, 16/12/2026) : les deux étant libres, la phase peut contredire
    l'écart au soleil. Des deux passages au méridien par jour, le supérieur est celui qui s'accorde le mieux avec la phase :
    l'écart reste de 90° au plus. Au Havre (heures de PM UTC) : pleine lune bien placée pour une PM vers 9 h 30 ou 22 h, au
    plus faux (pleine lune à 90° du soleil) vers 3 h 30 ou 16 h ; premier quartier, l'inverse. Défaut : ainsi.
14. **Statut au point tournant** : le statut change-t-il au début du virage ou au point lui-même ? Défaut : au début du virage.
15. **Statut changé sans route** en cours d'exercice ? Défaut : non, seulement au passage d'un point de route (§ 9.3).
16. **Feux de pont au mouillage sous 100 m** (r. 30 c : facultatifs) ? Défaut : allumés.
17. **Manœuvre restreinte au mouillage** (statuts combinés) ? Défaut : non, un seul statut à la fois.
18. **Navire de trafic rendu joué** depuis le poste instructeur (la page « Général » ne liste que les navires joués) ? Défaut : non ; un navire s'ajoute joué depuis « Général ».
19. **Navire joué en attente de cabine** (ETDEL, 16/11/2026 ; fait : un navire ajouté sans cabine libre prend une cabine nommée d'office, « Cabine k », visible au configurateur sans écran avec l'avertissement « aucun écran de conduite présent » ; donner à un navire une cabine déjà prise échange les deux). Restent à confirmer : le signal au lancement (défaut : l'avertissement rouge et l'infobulle de « Lancer », sans notification de plus) ; supprimer une cabine au configurateur envoie ses navires au trafic (défaut : inchangé) ; des navires ajoutés l'un sur l'autre au centre de la carte sont invalides (contact) et sortent du scénario enregistré tant qu'ils ne sont pas déplacés (défaut : inchangé, relevé pour la vérification d'ensemble du trafic).
20. **Coût du penché borné au chargement du modèle** (§ 11.2 ; Phileas `main` 83864ab) : le calcul des fractions de penché ajoute au chargement du modèle jusqu'à 4,5 s sur `ferry_pride_of_kent` (719 000 triangles), 0,4 s sur `petrolier_panamax`, 57 ms sur l'E-Flexer (`.claude\taches\journal\penche_degagement.md`, contrôle rejoué). Défaut : gardé ainsi, calcul une fois par navire au chargement ; à revoir si la gêne se voit à l'essai (calcul en tâche de fond ou faces réduites autour des plages).
21. **Heure de PM réglée hors des coefficients 45 et 95** : le décalage de la PM d'un port (`maree/ports.json`) n'est connu qu'en ME et VE et s'interpole entre les deux ; la PM du Havre tombe à −8,7 min de l'heure réglée au coefficient 20, +2,8 à 70, −5,7 à 120 (`.claude\taches\journal\pytheas_maree_reglage.md`). Réglé au port de référence (16/12/2026) : l'origine est recalée, la PM tombe à l'instant fixé à tout coefficient ; l'écart ne reste que pour les anciens scénarios à port nommé. Défaut gardé : après un réglage, toute la courbe est redessinée, passé compris ; le lot radar du pas même du réglage, quand ce pas est multiple de 5, garde l'ancienne marée.
22. **Marée d'après la date de l'exercice** (comme l'annuaire : coefficient et heures de PM tirés de la date, réglage forcé en option) ? Défaut : réglage par coefficient et instant de PM gardé (ETDEL, 16/12/2026) ; la date s'y ajouterait sans toucher au moteur (date → les deux clés). À confirmer aussi : la PM d'une préparation neuve, défaut : à l'heure de début, au Havre. Source à confirmer avant : constantes harmoniques ouvertes de Brest (SHOM, Références Altimétriques Maritimes, Licence Ouverte 2.0, page non lue) ou modèle EOT20 (CC BY 4.0, environ 2 Go) avec pyTMD (MIT) ; formule du coefficient à lire chez le SHOM (`.claude\taches\journal\etude_references_maree.md`).
23. **Pose d'un navire joué** : au point cliqué, ou au centre de la carte comme avant le 16/12/2026 ? Défaut : au point cliqué.
24. **Nom d'un navire changé en cours d'exercice** ? Défaut : non, en préparation seulement (à la pose pour le trafic en direct).
25. **Vue libre dans une fenêtre qui n'est pas en 16:9** : tenir l'ouverture horizontale (la hauteur vue change : très haute en
    portrait, réduite en vue et conning) ou la verticale ? Défaut : l'horizontale, celle que le marin règle et que montre l'arc.
26. **Vue de plus de 120° sur un seul projecteur** : projection cylindrique (trois caméras et un redressement au rendu) ? Utile
    sur un écran courbe, ou pour plusieurs spectateurs. Ampleur moyenne, rendu deux à trois fois plus lourd, à refaire pour le
    secteur, la mire et les jumelles. Défaut : non ; sur un mur plat, l'image plane est la seule juste depuis l'œil, et plusieurs
    écrans de vue raccordés couvrent déjà plus large.

## Références

### Documents utilisés
- *Procédure de référence — Monde de simulation S-57 et 3D* (ETDEL, 08/11/2026) : repères 3D, grille de tuiles,
  chargement autour du navire, courbure terrestre, balisage et feux, banque 3D, interfaces, couche de séance, marée
  (heure-marée et coefficient).
- Pytheas — code : `pytheas/serveur/trafic/cinematique.py`, `feux_navire.py`, `salle.py`, `poste_instructeur.py`,
  `poste_commande.py`, `flux.py`, `cabines.py`, `boucle.py` ; `pytheas/commun/protocole.py`, `bibliotheque.py`,
  `chemins.py`, `maree.py`, `lune.py`, `etoiles.py`, `PROTOCOLE_RESEAU.md` ; `pytheas/lanceur/__init__.py` ;
  `installation/construire.ps1`, `ecran_cabine.bat`, `export_presets.modele.cfg` ; `monde/essai/zone.toml` ;
  `CHANGELOG.md`.
- Phileas — code : `project.godot`, `export_presets.cfg`, `poste/poste.gd`, `arguments.gd`, `passerelle_3d.gd`,
  `commandes.gd`, `pupitre.gd`, `carte_tuiles.gd`, `conning/`, `vue3d/`, `socle/rendu.gd`, `feux.gd`, `ciel.gd`,
  `repere.gd`, `postes_vue.gd`, `navires3d/modele_tiers.gd`, `reseau/paquet_zone.gd`, `instructeur/`.
- Notes de recherche : `docs/recherches/j10_pnj.md`, `j8_scene_3d.md`, `j12a_passerelle_3d.md`, `0151_eau_meteo.md`,
  `0151_plages_adresse.md`, `j6a_contacts_accostage.md`.
- Références visuelles : `docs/references_visuelles/wartsila_conning_cadrans_ecdis.png`,
  `panneau_feux_navigation_mat.webp`, `vue_cercle_360_arc_champ.png`, `poste_trois_ecrans_ecdis_vue_conning_radar.png`,
  `poste_vue_avec_bande_conning_en_bas.webp`, `kongsberg_vue_panoramique_port.webp`.
- Gnomon — `README.md`, `NOMENCLATURE.md`, `electronique/CABLAGE.md`, `REQUETES_PHILEAS.md`.
- OMI — *Convention sur le règlement international pour prévenir les abordages en mer* (COLREG 1972, RIPAM) : règles
  20 à 23, 26 à 28, 30, 32 à 35 ; annexes I et III.
- OMI — MSC/Circ.982, *Guidelines on ergonomic criteria for bridge equipment and layout* (2000).
- AISM (IALA) — Recommandations E-110 (rythmes des feux), E-200-2 (portée lumineuse, loi d'Allard), O-139 (système de
  balisage, région A).
- OMM — échelle de Beaufort et hauteurs probables des vagues ; *Guide des instruments et des méthodes d'observation*
  (portée optique météorologique).
- Monahan E. C., O'Muircheartaigh I. G. (1980). *Optimal power-law description of oceanic whitecap coverage
  dependence on wind speed*. Journal of Physical Oceanography 10.
- Hasselmann K. et al. (1973). *Measurements of wind-wave growth and swell decay during the JONSWAP*.
- Longuet-Higgins M. S., Stewart R. W. (1961). *The changes in amplitude of short gravity waves on steady non-uniform
  currents*. Journal of Fluid Mechanics 10.
- Nomoto K., Taguchi T., Honda K., Hirano S. (1957). *On the steering qualities of ships*. International Shipbuilding
  Progress 4 (35).
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control*. Wiley.
- Truong E. — GodotOceanWaves, licence MIT. https://github.com/2Retr0/GodotOceanWaves
- OpenBridge Design System — OpenBridge Web Components v1.0.1, Apache-2.0.
  https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents
- Godot Engine 4.7 — documentation : fonctions d'export (feature tags), Camera3D (projection frustum), Window et
  DisplayServer, export Android, `AudioStreamGenerator`. https://docs.godotengine.org
- Bourke P. — *Off-axis projection* (projection décentrée pour écrans plans multiples).
- Kongsberg — *K-Sim Instructor System* (fonctions de l'instructeur, inspiration).

### Documents utiles
- Khronos — *glTF 2.0 Specification* (axes, +Y haut). https://registry.khronos.org/glTF/
- OHI — S-57 Édition 3.1 (attributs des feux : LITCHR, SIGGRP, SIGPER, COLOUR, SECTR1, SECTR2, VALNMR).
- Kongsberg — *K-Sim Navigation* (inspiration : conning, postes de bureau, vues panoramiques).
- DNV-ST-0033 — *Maritime simulator systems* ; STCW, règle I/12 (utilisation des simulateurs).
- IEC 62288 — présentation des informations de navigation sur les afficheurs de passerelle.
- IEC 62616 — *Bridge navigational watch alarm system* (acquittement des alarmes).
- Tessendorf J. (2001). *Simulating Ocean Water*. SIGGRAPH Course Notes.
- Lewandowski E. M. (2004). *The Dynamics of Marine Craft: Maneuvering and Seakeeping*. World Scientific (J13).
- Espressif — *ESP32-S3 Series Datasheet* ; composant USB (HID, appareils composites).
- Godot Engine — *Input* (joysticks) ; SDL — `SDL_GetJoystickSerial` ; hidapi. https://github.com/libusb/hidapi
- Pytheas — `installation/NOTICE_ANDROID.md`, `NOTICE_OPENCPN.md`, `NOTICE_ZONES_NAVIRES.md`.
- `docs/recherches/bridge_command.md` — mécanismes retenus de Bridge Command (origine flottante, homme à la mer).
