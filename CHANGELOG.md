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
