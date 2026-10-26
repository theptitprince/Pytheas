<!-- ETDEL © 2026 — journal des versions de Pytheas -->
# Journal des versions

Toutes les livraisons de Pytheas, de la plus récente à la plus ancienne.

## Comment se lit un numéro de version

`X.Y.Z` : `0.1.0`, `0.1.1`, `0.2.0`…

- **Z** monte pour une correction.
- **Y** monte pour une fonction ou un comportement nouveau, et au moins à chaque jalon livré.
- **X** monte quand les fichiers de bibliothèque, les enregistrements ou le protocole d'une version
  précédente ne se relisent plus. `0.x` tant que le simulateur n'est pas jouable.

Le numéro vit à un seul endroit dans le code, `__version__` dans `pytheas/__init__.py` ; il est recopié
dans `phileas/project.godot`, dans les deux README et ici.

---

## 0.3.0 — 26/10/2026 — Jalon J1b clos : poste 2D minimal

Premier poste jouable : le KVLCC2 se conduit au clavier sur une carte 2D, dans une zone d'essai fictive, à
travers le réseau, même sur un seul PC. Un double-clic sur `lancer_pytheas.bat` démarre le serveur puis le poste ;
fermer le poste arrête le serveur.

- **Protocole réseau v0** (`pytheas/commun/protocole.py`, qui fait foi ; pendant GDScript
  `phileas/reseau/protocole.gd`, constantes comparées automatiquement). TCP 47300 en lignes JSON pour la session :
  `bonjour`/`bienvenue`, description du monde (`zone`, `navires`), `ordres`/`accuse`, `simulation` (pause,
  accélération), `erreur`, `refus`, `fin`/`au_revoir`. UDP 47301 pour les états, publiés à 10 Hz ; le poste s'abonne
  en envoyant le jeton de sa session toutes les secondes, l'abonnement expire au bout de 5 s. NaN, infinis,
  nombres démesurés et JSON trop imbriqués sont refusés. Ordres en tout ou rien, accusés par leur id. Si le calcul
  diverge, un nombre non fini de l'état est publié `null` ; le poste écarte cet état et le signale.
- **Serveur en réseau** (`serveur/reseau.py`, `publication.py`) : `python -m pytheas.serveur --scenario <nom>`, avec
  `--zone`, `--ecoute`, `--port-tcp`/`--port-udp` (0 : port libre, annoncé par la ligne `PRET tcp=<p> udp=<q>`),
  `--acceleration`, `--pause`, `--duree`, `--periode-etats`. Arrêt propre par Ctrl+C ou Ctrl+Break : les clients
  reçoivent `fin`. Codes de sortie : 0 normal, 1 boucle physique en erreur, 2 options, scénario ou port invalides.
  Alertes publiées : `a_terre` (milieu, étrave, arrière ou flancs dans une terre), `hors_zone`. Robustesse : boucle
  asyncio `SelectorEventLoop` (sous Windows, la boucle Proactor fermait l'écoute après une connexion remise à zéro
  avant d'être acceptée), lignes découpées par le serveur (un client coupé en pleine ligne est vu), 64 connexions
  au plus, client qui ne lit plus abandonné, journal non bloquant (une sortie qui n'est plus lue ne retient ni
  accusés ni états ; les lignes perdues sont comptées), texte venu d'un client échappé dans le journal. Sans
  `--scenario`, le mode J0 (monde d'essai, rapport de tenue du pas) est inchangé.
- **Bibliothèque** : formats `zone.toml` et `scenario.toml`, validés comme `navire.toml` (`commun/bibliotheque.py`,
  `commun/zone.py`, `serveur/scenario/exercice.py`) ; racine de l'installation (`commun/chemins.py`) et
  configuration locale de chaque poste (`commun/config.py`, `config_locale.toml`, facultatif). **Zone d'essai
  fictive** au large (46° N, 6° W, ±12 km), produite par `python -m pytheas.outils.zone_essai` : passe balisée au
  090 (800 m de large, 6 km de long, région A), deux îles, une côte, un plateau rocheux entouré de quatre
  cardinales, danger isolé, eaux saines, marque spéciale, rade et quart Sud-Ouest en eau libre. **Trois
  scénarios** : `essai_libre` (10 nœuds en eau libre), `essai_chenal` (6 nœuds dans l'axe de la passe),
  `essai_arret` (stoppé dans la rade).
- **KVLCC2** : section `[transmetteur]` (Stop, Très lentement, Lentement, Demi, En avant toute : 0, 26, 38, 52 et
  73,71 tr/min ; régime maximal 76,3 tr/min), ESTIME avec sa méthode dans `navire.toml`. Marche arrière : J4.
- **Phileas, poste 2D tout-en-un** (`phileas/poste/`, `phileas/reseau/client_pytheas.gd`) : carte de la zone (terres,
  balisage, navire à l'échelle et orienté par son cap, zoom de 50 m à 40 km, suivi du navire, relèvement et
  distance sous le curseur) ; conning (position en degrés et minutes, cap vrai, vitesse et route fond, vitesse
  surface, taux de giration, barre ordonnée et réelle, régime ordonné et réel, alertes) ; commandes au clavier
  (barre par 1° ou 5°, barre à zéro, transmetteur, pause, accélération ×1 à ×20 ; chiffres reconnus aussi par leur
  position sur un clavier AZERTY, zoom arrière par la touche 6/− ; aide par F1). Mouvement interpolé entre deux
  états. Bandeau de réception : états absents (seuil de 2 s, ou 3 périodes de publication) distingués des états
  reçus mais illisibles. Sans serveur, le poste le dit, indique comment démarrer un exercice (dépôt ou version
  construite) et réessaie toutes les 2 s. Arguments : `--serveur`, `--port-tcp`, `--port-udp`, `--plein-ecran`,
  `--quitter-apres S` (ligne de bilan pour les essais automatiques), `--ordres-essai`.
- **Lanceur** (`python -m pytheas`, `lancer_pytheas.bat`, `Pytheas.exe`) : démarre le serveur, attend `PRET`, ouvre le
  poste sur les ports annoncés ; options `--scenario`, `--liste`, `--sans-poste`, `--godot`, `--port-tcp`,
  `--port-udp`, `--attente`. Godot est cherché dans `config_locale.toml`, puis `GODOT_PYTHEAS` (y compris la
  variable d'utilisateur posée après l'ouverture de la console), puis le PATH. Sous Windows, un objet tâche
  garantit que ni le serveur ni le poste ne survivent au lanceur ; un serveur arrêté par le Ctrl+Break demandé
  n'est pas compté comme une erreur.
- **Installation et construction** : `installation\installer_dependances.bat` (environnement `.venv`, paquet
  `pytheas` et ses extras, Godot ; arguments `outils`, `modeles`, `sans_pause`, `a_blanc`) ;
  `installation\construire.bat` construit `dist\Pytheas\Pytheas.exe` avec PyInstaller (bibliothèque copiée à côté ;
  `config_locale.toml` et `enregistrements\` déjà présents gardés) et `Phileas.exe` par l'export Godot quand les modèles d'export sont
  installés (`installer_godot.bat modeles`). Nouvel extra `construction` (PyInstaller).
- **Corrections** : `installer_godot.bat` en ASCII pur, comme les autres `.bat` ; aide du banc d'essais et dossier
  de ses rapports corrects dans l'exécutable construit.

**Mesures** (Ryzen 5 5500U, pendant que d'autres calculs tournaient) : publication d'un état 100 µs (556 octets
pour un navire) ; ordre → accusé 0,6 ms en médiane ; ordre → effet visible dans les états 64 ms en médiane,
113 ms au plus à ×1 (un pas plus une période de publication) ; chargement d'un exercice 10 à 20 ms ; message
`zone` de la zone d'essai 6,9 ko ; mouvement interpolé à 60 images par seconde avec 20 ms de gigue : écart de
déplacement par image de 5 % au plus. `dist\Pytheas` pèse environ 80 Mo (matplotlib compris, pour
`banc_essais --tracer`).

**Essais** : 432 essais Python (dont le serveur réel, le lanceur réel arrêté par Ctrl+Break et le vrai Ctrl+C de
console) et 193 vérifications GDScript dans Godot 4.7.2, poste contre le vrai serveur compris. Revue transversale
adversariale du jalon intégré (protocole, concurrence, géométrie, chaîne Windows, poste) : 15 défauts confirmés,
tous corrigés et revérifiés. Route fond publiée égale à la route tirée des positions publiées à 0,001° près, en
giration comme en ligne droite.

**Limites connues** : au-delà d'environ 17 navires, l'état ne tient plus dans un datagramme (découpage au jalon du
trafic) ; la profondeur d'une zone est publiée mais la physique reste en eau profonde (petits fonds : J6) ; pas
d'échouage physique (alerte seulement : le navire traverse la terre) ; pas encore de prédicteur de manœuvre (le
vecteur de la carte est le vecteur vitesse fond de 6 min, droit) ; fermer la fenêtre console du lanceur coupe le serveur sans `fin` (le poste
se reconnecte, l'objet tâche ferme le reste) ; l'export de `Phileas.exe` n'a été essayé qu'avec un modèle de
substitution, faute de modèles d'export installés.

---

## 0.2.1 — 26/10/2026 — Jalon J1 clos : KVLCC2 en eau profonde

J1 clos avec 18 grandeurs sur 20 dans les tolérances de l'article (±3 %, ±1°) et tous les critères OMI
tenus ; les deux écarts restants sont consignés, sans retouche d'aucun coefficient publié. Une revue
indépendante du modèle (coque, hélice, safran, banc), équation par équation contre l'article, n'a trouvé
aucune erreur de formule.

- **Vitesse de barre** : 2,34 °/s à l'échelle réelle et 15,8 °/s pour la maquette L7, valeurs des données
  officielles de SIMMAN 2008 (FORCE Technology, page « Geometry and Conditions » du KVLCC2), identiques aux
  rampes de barre des figures 14, 16 et 17 de l'article, et cohérentes entre elles par similitude de Froude.
  Le texte de l'article (§ 5.1) donne 1,76 °/s : valeur contredite par ses propres figures et non conforme à
  SOLAS II-1/29 (35° → 30° en 37 s) ; divergence consignée dans `navire.toml`.
- **Maquette L7** : vitesse d'essai au nombre de Froude exact du navire réel à 15,5 nœuds (0,1423426,
  U₀ = 1,1793 m/s) au lieu de l'arrondi 0,142.
- **Sources** : R′₀ = 0,022 vient du tableau 2 de l'article (maquette L3 des essais captifs), et non du
  tableau 3 ; numéros d'équations de la coque rétablis.

**Résultats** (pas de 20 ms) :

| Grandeur | Maquette L7 : calculé / publié | Échelle réelle : calculé / publié |
|---|---|---|
| A′_D, +35° / −35° | 3,23 / 3,31 · 3,25 / 3,26 | **3,51 / 3,62 (−3,1 %)** · 3,57 / 3,56 |
| D′_T, +35° / −35° | 3,27 / 3,36 · 3,26 / 3,26 | **3,54 / 3,71 (−4,5 %)** · 3,59 / 3,59 |
| Zig-zag +10/+10 (1er / 2e) | 5,2 / 5,2 · 15,1 / 15,8 | 5,8 / 5,8 · 20,0 / 20,5 |
| Zig-zag −10/−10 (1er / 2e) | 7,5 / 7,6 · 9,6 / 10,2 | 8,7 / 8,8 · 12,0 / 12,6 |
| Zig-zag +20/+20 (1er) | 10,8 / 10,9 | 11,8 / 11,8 |
| Zig-zag −20/−20 (1er) | 14,3 / 14,5 | 16,4 / 16,1 |

**Écarts consignés** : giration de 35° sur tribord à l'échelle réelle, avance −3,1 % et diamètre tactique
−4,5 %. La giration sur bâbord colle à 0,2 % près ; l'article donne une giration sur tribord plus large que
sur bâbord, le modèle la donne un peu plus serrée, aux deux échelles. Cause non établie (piste : termes qui
dépendent du bord, sillage de l'hélice C₂ et redressement de l'écoulement au safran γ_R) ; diagnostic
reporté au jalon J2. Sur la maquette, la même tendance laisse une marge faible (−2,5 % et −2,8 %).

**Coût d'un pas complet** (4 évaluations, 4 modules), mesuré seul sur un Ryzen 5 5500U : **277 µs** pour un
navire, soit ×72 en accéléré ; 1 navire joué + 20 cibles demandent environ 6 ms par pas de 20 ms. Les
720 µs indiqués pour la 0.2.0 avaient été mesurés pendant que d'autres calculs tournaient en parallèle.

---

## 0.2.0 — 26/10/2026 — Jalon J1 en cours : KVLCC2 en eau profonde

Premier navire : le KVLCC2 manœuvre dans le banc d'essais, en 3DDL, avec le modèle MMG standard
(Yasukawa et Yoshimura 2015). Jalon pas encore clos : 15 grandeurs sur 20 dans les tolérances.

- **Coque MMG** (`physique/coque_mmg.py`) : efforts sur la vitesse relative à l'eau ; résistance R′₀
  extrapolée de la maquette des essais captifs (L3) à l'échelle du navire par le frottement de Schoenherr,
  comme dans l'article (§ 5.1, 5.3) ; traitement provisoire des très basses vitesses jusqu'à J4.
- **Machine** (régime constant), **hélice FPP** (premier quadrant, sillage en giration), **safran** MMG et
  **appareil à gouverner** à vitesse limitée (`machine.py`, `helices.py`, `safrans.py`).
- **Assemblage d'un navire** (`pytheas/serveur/navire.py`) depuis `navire.toml` ; contrat des commandes,
  actionneurs et grandeurs partagées entre modules fixé dans le registre.
- **Navires** `kvlcc2` (échelle réelle) et `kvlcc2_l7` (maquette L7) : toutes les données de l'article,
  sourcées ; valeurs non publiées marquées ESTIME.
- **Banc d'essais** (`python -m pytheas.banc_essais`) : point d'autopropulsion, giration ±35°, zig-zag
  ±10/10 et ±20/20, giration initiale, comparaison aux valeurs publiées et aux critères OMI, rapport et
  graphiques.
- Les efforts utilisent la masse volumique de l'eau où se trouve le navire ; la masse du navire, celle de
  son chargement.

**Résultats** (pas de 20 ms ; tolérances ±3 % et ±1° ; écarts consignés sans retouche des coefficients) :

| Grandeur | Maquette L7 : calculé / publié | Échelle réelle : calculé / publié |
|---|---|---|
| A′_D, +35° / −35° | 3,28 / 3,31 · 3,30 / 3,26 | 3,56 / 3,62 · 3,62 / 3,56 |
| D′_T, +35° / −35° | 3,27 / 3,36 · 3,26 / 3,26 | **3,55 / 3,71 (−4,4 %)** · 3,60 / 3,59 |
| Zig-zag +10/+10 (1er / 2e) | 5,6 / 5,2 · 15,9 / 15,8 | 6,2 / 5,8 · 21,0 / 20,5 |
| Zig-zag −10/−10 (1er / 2e) | 8,0 / 7,6 · 10,2 / 10,2 | 9,3 / 8,8 · 12,7 / 12,6 |
| Zig-zag +20/+20 (1er) | **12,2 / 10,9 (+1,3°)** | **13,1 / 11,8 (+1,3°)** |
| Zig-zag −20/−20 (1er) | **15,9 / 14,5 (+1,4°)** | **18,1 / 16,1 (+2,0°)** |

Critères OMI à l'échelle réelle : tous tenus. Coût d'un pas complet (4 évaluations, 4 modules) : environ
720 µs pour un navire, soit ×28 en accéléré : sous l'objectif de ×50, optimisation à prévoir.

---

## 0.1.0 — 25/10/2026 — Jalon J0, fondations

Première version : le socle sur lequel la physique sera construite. Pas encore de navire jouable.

- **État et contrat des modules** (`pytheas/commun/types.py`) : `EtatNavire` 6DDL (`eta`, `nu`,
  `actionneurs`, `discrets`, `aleas`) avec copie et empreinte au bit près ; `Commandes`, `Efforts`,
  `EnvironnementLocal` ; contrat `ModuleForces` (fonctions pures, contexte partagé).
- **Registre des modules** (`pytheas/serveur/physique/__init__.py`) : ordre d'évaluation fixé,
  désactivation par configuration.
- **Intégrateur RK4 6DDL** (`pytheas/serveur/integrateur.py`) : cinématique complète, corps rigide sur la
  vitesse fond, masse ajoutée et hydrodynamique sur la vitesse relative à l'eau, termes C_A\* du MMG,
  degrés de liberté gelés exactement nuls, cap intégré sans bornes, actionneurs intégrés par le même RK4.
- **Monde et boucle temps réel** (`monde.py`, `boucle.py`) : pas fixe de 20 ms, commandes appliquées au
  début du pas et journalisées, sauvegarde et restauration, thread dédié avec rattrapage, accélération
  ×1 à ×20, pause.
- **Générateurs aléatoires** (`pytheas/commun/aleas.py`) : un par sous-système et par navire, état
  sauvegardable.
- **Géodésie** (`pytheas/commun/geo.py`) : transverse de Mercator locale, série de Krüger d'ordre 6,
  convergence des méridiens, conversions de cap. Écart à PROJ sur ±30 km : 3 nm en position,
  3·10⁻¹¹ ° en convergence.
- **Format `navire.toml`** (`pytheas/commun/bibliotheque.py`) et premier fichier `bibliotheque/navires/kvlcc2/`
  (identité, dimensions, masse).
- **Phileas** : squelette Godot 4.7 (`phileas/project.godot`), conversion de repère unique
  (`phileas/socle/repere.gd`).
- **Installation** : `installation/installer_godot.bat` (Godot 4.7.2, empreinte SHA-512 vérifiée).
- `pyproject.toml` (extras serveur, outils, banc, gnomon, dev), `config_locale.exemple.toml`, `.gitignore`,
  `.gitattributes`.

**Mesures consignées** (Python 3.14.7, numpy 2.5.4, Windows 11, un seul navire) :

| Configuration | Coût d'un pas RK4 (4 évaluations) |
|---|---|
| Corps libre 3DDL, sans module | 155 µs |
| 3DDL, 3 modules d'essai (dont un état discret) | 310 µs |
| 6DDL, 3 modules d'essai | 309 µs |

Boucle temps réel : 2,98 s simulées pour 3,00 s d'horloge à ×1, 39,96 s pour 2,01 s à ×20.
