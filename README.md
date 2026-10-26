<!-- ETDEL © 2026 — présentation de Pytheas (français, fait foi) -->
<div align="center">

# Pytheas — simulateur de passerelle et de manœuvre

**La physique d'abord : un navire qui répond comme le vrai, puis la passerelle autour.**

![Version](https://img.shields.io/badge/version-0.2.1-2ea44f)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![Godot](https://img.shields.io/badge/Godot-4.7-478CBF?logo=godotengine&logoColor=white)
![numpy](https://img.shields.io/badge/numpy-RK4%206DDL-013243?logo=numpy&logoColor=white)
![Plateforme](https://img.shields.io/badge/plateforme-Windows%2010%2F11-4a4a4a)
![Licence](https://img.shields.io/badge/licence-%C3%A0%20d%C3%A9finir-lightgrey)
![Statut](https://img.shields.io/badge/statut-J1%20clos-orange)

</div>

**Français** · [English](README.en.md)

---

> [!NOTE]
> **Le jalon J1 (KVLCC2 en eau profonde) est clos : il n'y a pas encore de poste jouable.** Le premier
> navire tourne dans le banc d'essais (modèle MMG : coque, hélice, safran), comparé aux valeurs publiées :
> 18 grandeurs sur 20 dans les tolérances, tous les critères OMI tenus ; les deux écarts restants (giration
> sur tribord à l'échelle réelle) sont consignés. Le premier poste 2D jouable arrive au jalon J1b.

Pytheas est un simulateur de passerelle et de manœuvre pour navires de commerce, inspiré dans son
fonctionnement des simulateurs professionnels (fonctions, pas noms ni interfaces). Un **serveur de
simulation sans écran**, écrit en Python, calcule tout : physique du navire, environnement, capteurs,
radar, prédicteurs de manœuvre, scénarios. Des **clients d'affichage**, écrits avec Godot 4, montrent la
passerelle et transmettent les commandes, sur un ou plusieurs écrans, sur un ou plusieurs PC.

Principe technique : **Python calcule, Godot affiche.** Tout passe par le réseau, même sur un seul PC.

Version actuelle : 0.2.1 — l'historique des livraisons est dans [CHANGELOG.md](CHANGELOG.md).

## Sommaire

- [1. Les composants](#1-les-composants)
- [2. Avancement](#2-avancement)
- [3. Prérequis](#3-prérequis)
- [4. Installation](#4-installation)
- [5. Utilisation](#5-utilisation)
- [6. Architecture](#6-architecture)
- [7. Conventions](#7-conventions)
- [8. Déterminisme et temps réel](#8-déterminisme-et-temps-réel)
- [9. Données, sources et attributions](#9-données-sources-et-attributions)
- [10. Marques citées](#10-marques-citées)
- [11. Licence](#11-licence)
- [Références](#références)

## 1. Les composants

| Nom | Rôle | Origine du nom |
|---|---|---|
| **Pytheas** | La suite et son serveur de simulation (Python, dossier `pytheas/`) | Pythéas le Massaliote, navigateur grec, le premier à relier les marées à la Lune |
| **Phileas** | Le poste de conduite (Godot 4, dossier `phileas/`) : vue passerelle, ECDIS, radar, conning, commandes | Phileas Fogg, le voyageur de Jules Verne : celui qui est à la manœuvre |
| **Gnomon** | Le pupitre matériel (barre, leviers, servomoteurs, firmware), dans un dépôt séparé | L'instrument avec lequel Pythéas mesurait la latitude |

Première zone prévue : Calais. Navire de validation : KVLCC2. Premier navire joué : ferry classe E-Flexer.

## 2. Avancement

| Jalon | Contenu | État |
|---|---|---|
| **J0 Fondations** | État 6DDL, contrat des modules, RK4, boucle temps réel, géodésie, format `navire.toml`, squelette Godot | **livré (0.1.0)** |
| **J1 KVLCC2 en eau profonde** | Coque MMG, hélice, safran ; giration et zig-zag comparés aux valeurs publiées | **livré (0.2.1)** : 18/20 dans les tolérances, 2 écarts consignés |
| J1b Poste 2D minimal | Protocole réseau v0, poste tout-en-un 2D, zone d'essai synthétique, lanceur | à venir |
| J2 à J5 | Banc d'essais complet, roulis, basse vitesse et 4 quadrants, ferry E-Flexer | à venir |
| J6 et au-delà | Premier poste complet, environnement, mouillage, capteurs, rejeu, Calais réel, radar, 3D, trafic, instructeur, multi-écrans, Gnomon | à venir |

Chaque jalon livre une version utilisable et testée ; la physique est validée par des essais chiffrés
avant toute évolution de l'affichage.

## 3. Prérequis

- Windows 10 ou 11, 64 bits (le code Python tourne aussi sous Linux, hors fonctions propres à Windows).
- **Python 3.13 ou plus récent, 64 bits** (développé sous Python 3.14).
- **Godot 4.7.2**, version standard (GDScript) : installée par le script fourni (§ 4).
- Git.

## 4. Installation

**Python** — depuis la racine du dépôt :

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -e ".[serveur,outils,banc,gnomon,dev]"
```

Les dépendances sont déclarées par usage dans `pyproject.toml` : `serveur` (simulation), `outils`
(atelier de zones : rasterio, pyogrio, pyproj, shapely, requests, laspy), `banc` (graphiques des rapports),
`gnomon` (port série du pupitre), `dev` (outils de développement). Le cœur n'utilise que numpy.

**Godot** — double-cliquer sur `installation\installer_godot.bat`, ou :

```powershell
installation\installer_godot.bat
```

Le script télécharge Godot 4.7.2 depuis la page officielle de publication (github.com/godotengine/godot),
vérifie son empreinte SHA-512, l'installe dans `%LOCALAPPDATA%\Programs\Godot\` sans droits
administrateur, crée la commande `godot`, la variable d'utilisateur `GODOT_PYTHEAS` et un raccourci dans
le menu Démarrer. Il peut être relancé sans risque. `installer_godot.bat modeles` installe en plus les
modèles d'export de Godot (environ 1 Go), nécessaires pour construire les exécutables.

**Exécutables** — aucune version publiée ne contient de fichier compilé. À partir du jalon J1b, le
serveur se construit avec PyInstaller et Phileas par l'export Godot pour Windows ; la marche à suivre sera
décrite ici.

## 5. Utilisation

Au jalon J0, le serveur fait tourner sa boucle physique temps réel sur un monde d'essai et rend compte de
la tenue du pas :

```powershell
python -m pytheas.serveur --duree 10
python -m pytheas.serveur --duree 5 --acceleration 20
```

Le banc d'essais fait les essais de giration et de zig-zag du KVLCC2 (maquette L7 et échelle réelle),
les compare aux valeurs publiées et aux critères OMI, et écrit un rapport avec ses graphiques dans
`enregistrements/banc_essais/` :

```powershell
python -m pytheas.banc_essais --navire kvlcc2 kvlcc2_l7 --rapport --tracer
```

Le squelette du poste s'ouvre avec :

```powershell
godot --path phileas
```

Zones, scénarios, réseau et poste 2D arrivent au jalon J1b. Le serveur utilisera alors des ports TCP et
UDP locaux : Windows demandera l'autorisation de les ouvrir dans son pare-feu.

## 6. Architecture

```
        SERVEUR DE SIMULATION (Python, sans écran)
  scénario · environnement · navires (modules de forces → RK4 6DDL)
  capteurs · radar et prédicteur (processus séparés) · enregistreur
                         │  TCP (commandes) · UDP (états, mesures, vidéo radar)
     ┌───────────────┬───┴───────────┬────────────────┬──────────────┐
  Phileas         Phileas         Station         Supervision    Passerelle
  tout-en-un      vue 3D,         instructeur     (Python)       Gnomon
  (1 écran)       instruments     et rejeu                       (Python)
     └──────── clients Godot (projet phileas/) ────┘
```

| Dossier | Contenu |
|---|---|
| `pytheas/commun/` | Types (`EtatNavire`, `Commandes`, `Efforts`, `EnvironnementLocal`, contrat des modules), géodésie (`geo.py`), générateurs aléatoires, bibliothèque |
| `pytheas/serveur/` | Intégrateur RK4, monde, boucle temps réel ; `physique/` : registre et modules de forces |
| `pytheas/serveur/navire.py` | Assemblage d'un navire (masses, masses ajoutées, modules) à partir de `navire.toml` |
| `pytheas/banc_essais/` | Manœuvres scriptées (giration, zig-zag), grandeurs OMI, rapport |
| `pytheas/outils/`, `pytheas/passerelle_gnomon/` | Atelier de zones, passerelle du pupitre (à venir) |
| `phileas/` | Projet Godot 4.7 : `socle/repere.gd` (seule conversion de repère), `poste/` |
| `bibliotheque/` | Navires (`navires/<navire>/navire.toml`), zones, scénarios, postes |
| `installation/` | Installation de Godot |

**Contrat des modules de forces.** Tout ce qui évolue est dans l'état du navire (`eta`, `nu`,
`actionneurs`, `discrets`, `aleas`), jamais dans un module ; un module fournit des fonctions pures
(`derivees`, `efforts`, `maj_discrete`) et publie ses grandeurs intermédiaires dans un contexte lu par les
modules suivants. L'ordre d'évaluation est fixé par le registre : petits fonds, machine, hélices, safrans,
coque, propulseurs latéraux, vent, mouillage, contacts.

**Équations du mouvement.** Corps rigide sur la vitesse fond ν, masse ajoutée et efforts hydrodynamiques
sur la vitesse relative à l'eau ν_r = ν − ν_c :
M_RB·ν̇ + C_RB(ν)·ν + M_A·ν̇_r + C_A\*(ν_r)·ν_r = τ, avec C_A\* réduit aux termes du MMG (pas de moment
de Munk explicite). L'état est en 6DDL dès le départ ; les degrés de liberté non activés (3DDL d'abord)
sont gelés exactement à zéro.

## 7. Conventions

- **Unités :** SI en interne ; affichage marin (nœuds, degrés, mètres, encablures, milles).
- **Positions :** WGS84 pour toute position visible, saisie ou échangée (degrés et minutes décimales).
- **Plan de calcul :** transverse de Mercator locale propre à chaque zone (centre de la zone, facteur
  d'échelle 1, GRS80), série de Krüger d'ordre 6. La convergence des méridiens γ est appliquée :
  cap grille ψ_g = ψ − γ, γ > 0 quand le Nord grille est à l'Est du Nord vrai.
- **Repères :** origine O au milieu de Lpp, dans le plan diamétral, à la flottaison au repos ; repère
  navire x avant, y tribord, z bas ; repère de calcul Nord grille–Est–Bas ; angles d'Euler zyx.
- **Signes :** K > 0 gîte sur tribord ; M > 0 cabrage ; N > 0 et r > 0 abattée sur tribord ;
  barre δ > 0 à tribord.
- **Godot :** X = Est, Y = haut, Z = Sud ; `rotation.y = −ψ_g` ; conversion écrite une seule fois.
- **Références verticales :** sondes et marée au zéro hydrographique ; altitudes en NGF-IGN69.

## 8. Déterminisme et temps réel

- Pas fixe de 20 ms, Runge-Kutta d'ordre 4 ; heure de simulation = numéro du pas × 20 ms.
- Chaque commande est appliquée au début d'un pas et journalisée avec son numéro.
- Un générateur aléatoire par sous-système et par navire, dérivé de la graine du scénario ; son état fait
  partie de l'état sauvegardé. Mêmes conditions et mêmes commandes donnent la même trajectoire au bit près.
- Boucle physique dans un thread dédié, cadencée sur l'horloge haute résolution, avec rattrapage des pas en
  retard : l'heure de simulation ne dérive pas. Accélération de ×1 à ×20, pause.

## 9. Données, sources et attributions

Pytheas n'utilise que des données ouvertes : IGN (Licence Ouverte 2.0), SHOM en Licence Ouverte 2.0,
OpenStreetMap (ODbL, © contributeurs OpenStreetMap) et des mesures propres. **Aucune donnée tierce n'est
versionnée** : les paquets de zone sont construits localement par l'atelier de zones, à partir des sources
téléchargées. Aucun produit SHOM commercial n'est utilisé. Les mentions de source sont affichées par les
clients.

Les caractéristiques de navire ont toutes une source citée dans leur fichier ; une valeur non publiée est
marquée `ESTIME` avec sa méthode.

## 10. Marques citées

Kongsberg, K-Sim, Furuno, Sperry, Wärtsilä, Google, Stena et DFDS sont cités comme références ; ces noms
sont des marques de leurs propriétaires respectifs. Pytheas n'utilise aucun logo ni aucune livrée de
compagnie réelle ; ses navires portent des noms génériques (« Ferry classe E-Flexer »).

## 11. Licence

La licence de Pytheas n'est pas encore choisie. En attendant, le dépôt ne contient pas de fichier
`LICENSE` : le code reste protégé par le droit d'auteur (ETDEL, tous droits réservés).

## Références

### Documents utilisés
- Yasukawa H., Yoshimura Y. (2015). *Introduction of MMG standard method for ship maneuvering predictions.* J Mar Sci Technol 20:37–52.
- Fossen T. I. (2011). *Handbook of Marine Craft Hydrodynamics and Motion Control.* Wiley.
- Karney C. F. F. (2011). *Transverse Mercator with an accuracy of a few nanometers.* Journal of Geodesy 85.
- Moritz H. (1980). *Geodetic Reference System 1980.* Bulletin Géodésique 54.
- Godot Engine — documentation et publications officielles. https://docs.godotengine.org · https://github.com/godotengine/godot/releases

### Documents utiles
- OMI — Résolution MSC.137(76), *Normes de manœuvrabilité des navires* ; MSC/Circ.1053.
- Kongsberg — *K-Sim Navigation*, brochure.
- SHOM — *Références Altimétriques Maritimes*, Licence Ouverte 2.0. https://www.data.gouv.fr/datasets/references-altimetriques-maritimes
- IGN — LiDAR HD, BD TOPO, BD ORTHO, Licence Ouverte 2.0. https://geoservices.ign.fr
- OpenStreetMap — balisage `seamark:*`, ODbL. https://www.openstreetmap.org/copyright
- DNV-ST-0033 — *Maritime simulator systems.*

---

*Pytheas — ETDEL 2026 — licence à définir*
