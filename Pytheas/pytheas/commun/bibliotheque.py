# ETDEL © 2026 — bibliothèque : lecture et validation des fichiers navire.toml, zone.toml et scenario.toml
"""Lecture des fichiers de bibliothèque (TOML). Seul Python lit et écrit ces fichiers (§ 3).

Zones dans `monde/<nom>/`, navires dans `navires/<nom>/` (`pytheas.commun.chemins` : à la racine du dépôt en
développement, du dossier de l'exécutable une fois construit ; `bibliotheque/` lue en repli), scénarios parmi les
enregistrements ; chaque fonction de lecture accepte aussi le chemin d'un fichier .toml. Fichiers en UTF-8 (un BOM
éventuel est ignoré). Un fichier absent, illisible, mal formé ou incomplet lève ErreurBibliotheque, dont le message
cite le fichier et la clé fautive. Positions WGS84 en degrés décimaux ; angles en degrés (suffixe _deg) dans les
fichiers.

Format `navire.toml` (version 1) — toutes les positions dans le repère O du navire (§ 4.7) :

    [identite]   nom, type, format = 1
    [sources]    publications et mesures utilisées (une clé par source)
    [dimensions] Lpp, B, d (m), C_b, deplacement_volume (m³)
    [masse]      masse_volumique_eau (kg/m³), x_G, y_G, z_G (m),
                 k_xx, k_yy, k_zz (rayons de giration rapportés respectivement à B, Lpp, Lpp)
    [transmetteur]  facultative, exigée pour un navire joué (J1b) : transmetteur d'ordres de la machine
                 positions = [{position = "stop", libelle = "Stop", regime_tr_min = 0.0}, ...]
                     position : identifiant unique ; libelle : texte affiché par le poste ; regime_tr_min : régime
                     d'hélice ordonné (tr/min), strictement croissant d'une position à la suivante, ≥ 0 (en avant).
                 positions_arriere (J4, facultatif) : crans arrière, même forme, du plus proche du Stop à l'arrière
                     toute : regime_tr_min < 0 strictement décroissant (pas fixe) ; pas < 0 strictement décroissant
                     (pas variable). Identifiants uniques avec ceux de positions.
                 regime_max_tr_min : régime maximal que le poste peut ordonner (tr/min), au moins le plus grand
                     régime des positions.
                 regime_min_tr_min (J4, facultatif) : régime minimal que le poste peut ordonner (tr/min, ≤ 0, au
                     plus le plus petit régime des positions) ; à défaut, le plus petit régime des positions s'il est
                     négatif, sinon 0 (pas de marche arrière).
                 Navire à pas variable (0.6.0, hélices « CPP ») : chaque position porte aussi pas (fraction du pas
                     maximal P_D_max des hélices, strictement croissant d'une position à la suivante ; Stop : pas
                     nul ; J4 : les crans arrière, en pas négatif, vont dans positions_arriere, jusqu'à −1 (levier
                     d'une machine à modes, [machine.dynamique]) ou au pas_arriere_max des hélices) ; regime_tr_min y
                     est le régime constant des
                     lignes embrayées, égal au
                     regime_tr_min de chaque [[helices]] (le même pour toutes les lignes : la machine n'a pas de
                     combinateur, le régime ne varie pas avec la position ; c'est celui que publie le transmetteur),
                     donné par position ou une fois pour toutes par [transmetteur] regime_tr_min (une position qui
                     n'en donne pas prend celui-là) ; regime_max_tr_min facultatif (au moins le régime des
                     positions). pas est refusé pour un navire à pas fixe.

    [machine]    (vérifiée ici : sa cohérence avec les hélices, 0.6.0 ; le reste par le module machine)
                 type = "regime_constant" : régime de chaque ligne imposé par l'ordre (hélices à pas fixe) ;
                 type = "regime_constant_pas_variable" (0.6.0) : chaque ligne embrayée tourne à son régime constant,
                     le pas est commandé ; toutes les hélices sont à pas variable ; puissance_max_kW (puissance
                     maximale de chaque ligne, kW, > 0) exigée.
    [[helices]]  (vérifié ici : nom, type et ce que publie le serveur ; le reste par le module hélices) une entrée
                 par ligne d'arbres ;
                 nom : identifiant de la ligne d'arbres (lettres minuscules sans accent, chiffres et « _ », sans
                     chiffre en tête, unique), obligatoire dès qu'il y a plus d'une hélice, et alors sur toutes
                     (« babord », « tribord ») : il donne la commande regime_<nom> (pas_<nom> et drapeau_<nom> à pas
                     variable) du protocole ; y_P (m, > 0 à tribord) exigé avec un nom ;
                 type : "FPP" (pas fixe, défaut) ou "CPP" (pas variable, 0.6.0) ; une hélice à pas variable est
                     toujours nommée, et exige P_D_max (pas maximal en avant, rapport pas/diamètre, > 0) et
                     regime_tr_min (régime constant de la ligne embrayée, tr/min, > 0), publiés aux postes ;
                     vitesse_pas_P_D_s (vitesse de variation du pas, P/D par seconde), si elle est donnée, > 0 ;
                     pas_arriere_max (J4, facultatif : pas arrière maximal d'une machine sans mode, fraction de
                     P_D_max, de ORDRE_PAS_MIN à 0 ; 0 par défaut, pas inversé impossible), publié aux postes et borne
                     basse des ordres de pas (vérifié aussi par le module machine).
    [machine.dynamique] (J4, facultative : machine réelle du jeu, que le serveur met à la place de [machine], module
                 machine `avec_machine_dynamique` ; [machine] garde la machine à régime imposé du banc J1) : vérifiée
                 par le module machine ; 0.15.1 : propulseurs_mode_requis (facultatif, vérifié ici : « manoeuvre » ou
                 « combine », machine à modes type = "pas_variable_dynamique" et [[propulseurs]] exigés) : mode sans
                 lequel les propulseurs latéraux n'ont pas de puissance (module propulseurs_lateraux).
    [[safrans]]  (vérifié ici : nom et position publiée, 0.6.0 ; le reste par le module safrans)
                 nom : même règle que pour les hélices, unique ; obligatoire dès qu'il y a plusieurs safrans sans
                     [safran_equivalent] (safrans séparés, braqués un à un : commande barre_<nom>), et alors sur
                     tous ; facultatif sinon. Un safran nommé publie sa position transversale : y_R (m, > 0 à
                     tribord), à défaut le y_P de son hélice (clé helice : indice dans [[helices]]).
    [[propulseurs]] facultative (0.5.0), une entrée par propulseur latéral (vérifiée ici ; le module
                 propulseurs_lateraux lit le reste) : nom (même règle que pour les hélices, unique : commande
                 propulseur_<nom>), x_prime (position longitudinale / Lpp, > 0 vers l'avant, dans [−1, 1]),
                 D_B (m, diamètre de la roue, > 0), poussee_max_N (N, > 0), temps_montee_s (s, de 0 à 100 % du
                 régime, > 0), Fn, f_X, f_Y, f_N : courbes de réduction des efforts avec le nombre de Froude, tableaux
                 de nombres de même longueur (au moins deux points), Fn ≥ 0 strictement croissant ; facultatives,
                 les quatre ou aucune (à défaut, celles du module : ferry de 155 m, § 5.6).
    [compas]     facultative : deviation_A … deviation_E (degrés, absents : 0) ; une courbe que le compas ne peut pas
                 résoudre (|B| + |C| + 2|D| + 2|E| > 0,5 rad, § 6.2) est refusée.

    [roulis]     facultative (J3, 0.9.0 ; vérifiée ici, lue par le module roulis) : ddl (entier 3 ou 4 : degrés de
                 liberté du navire joué ; 4 exige z_G et k_xx dans [masse]), GM (m, > 0), z_H_sur_d, z_R_sur_d,
                 z_T_sur_d, alpha_z_sur_d (bras des efforts latéraux de coque, de safran, des propulseurs et cote de
                 la masse ajoutée latérale, rapportés au tirant d'eau, de −2 à 2), a, b_par_deg (coefficients
                 d'extinction de Froude, ≥ 0 ; b en 1/°), J_xx_sur_I_xx (≥ 0) ; KM (m, > 0) facultatif, pour
                 mémoire (z_G = GM − KM + d). Sans [roulis], le navire est joué en 3DDL.
    [postes_de_vue] facultative (J12a, 0.11.0), exige [silhouette] : yeux de l'officier sur la passerelle (vue 3D) :
                 x (m, position longitudinale de la timonerie depuis le milieu de Lpp, > 0 vers l'avant),
                 y_aileron (m, ≥ 0, demi-distance entre les postes des ailerons bâbord et tribord), hauteur_oeil (m,
                 > 0, hauteur des yeux au-dessus de la flottaison au tirant d'eau d'essai) ; J7 (0.14.0),
                 facultatives deux à deux : x_plage_avant et hauteur_plage_avant, x_plage_arriere et
                 hauteur_plage_arriere (m : yeux sur les plages de manœuvre avant et arrière, hauteur > 0) ;
                 0.15.1, facultatives deux à deux, chaque paire avec sa plage : x_borde_plage_avant et
                 y_borde_plage_avant, x_borde_plage_arriere et y_borde_plage_arriere (m : yeux des points de vue au
                 bordé de la plage, bâbord à −y et tribord à +y ; y ≥ 0) ; 0.26.0, facultative : z_feu_cote (m, > 0 :
                 feux de côté sur le toit d'un aileron fermé, à ±y_aileron) ; x_feu_cote (m : feux de côté à cette abscisse
                 plutôt qu'à celle des yeux, quand la timonerie est en avant du feu de mât avant, annexe I 3 b).
    [silhouette] facultative (J12a), exige [postes_de_vue] : forme simple du navire pour la vue 3D (m) : L_OA (> 0),
                 franc_bord (> 0, du pont au-dessus de la flottaison), chateau_arriere < chateau_avant (abscisses du
                 château depuis le milieu de Lpp), chateau_hauteur (> 0, sommet du château au-dessus du pont).
    [sondeur]    facultative (0.15.1, vérifiée ici) : x_avant, x_arriere (m, abscisses des transducteurs avant et
                 arrière du sondeur depuis le milieu de Lpp, dans le plan diamétral, au ras de la quille ; dans
                 [−Lpp/2, Lpp/2], x_avant > x_arriere) ; défaut : ±Lpp/4 (`positions_sondeur`).
    [fiche]      facultative (0.26.0, lue par la fiche de manœuvre, `pytheas.banc_essais.fiches`, sans effet sur la physique) : ce
                 que le simulateur ne calcule pas : estime (true : navire estimé dans son ensemble ; [estimation] le dit
                 d'elle-même), estimees (valeurs marquées ESTIME en plus : ["L_OA"]), mat_avant (true : mât avant sur la
                 silhouette), precision_helice (texte, ex. « en voûte »), notes (liste de textes imprimés sur la fiche).
Sections ajoutées par les agents à partir de J1 : [coque] (coefficients MMG et masses ajoutées, agent hydro),
[helices], [machine], [safrans], [propulseurs] (agent propulsion), [fardage], [mouillage], [postes_de_vue],
[capteurs], [feux]. Chaque valeur porte sa source en commentaire, ou la mention ESTIME avec sa méthode.
y_G vaut 0 par défaut (symétrie) ; z_G, k_xx et k_yy ne sont exigés qu'avec les degrés de liberté qui
en dépendent (roulis, tangage, pilonnement). `noms_helices`, `noms_helices_pas_variable`, `noms_safrans` et
`noms_propulseurs` rendent les noms d'un navire lu.

Format `zone.toml` (version 1) — zone de navigation (§ 7), dans `monde/<nom>/zone.toml` :

    [identite]     nom (titre lisible), format = 1, synthetique (booléen), description (facultative)
    [centre]       lat, lon : centre de la zone (le plan de calcul est le Lambert Manche, § 4.7)
    [emprise]      n_min, n_max, e_min, e_max (m) : rectangle du plan de calcul couvert par la zone, compté depuis
                   la projection de [centre]
    [eau]          profondeur = "infinie" (eau profonde partout), nombre > 0 (m, la même partout) ou
                   "bathymetrie" (J5 : cotes de la section [bathymetrie], alors exigée) ;
                   masse_volumique (kg/m³, avec sa source ou ESTIME)
    [bathymetrie]  (J5, avec profondeur = "bathymetrie" seulement ; `pytheas.commun.bathymetrie`) cotes au zéro
                   hydrographique, m, positives vers le bas : fond (> 0), pente_cotiere (m/m, ≥ 0, défaut 0 : talus
                   vers les terres), pas_grille_message (m, > 0, défaut 300 : grille publiée aux postes), isobathes
                   (liste de cotes > 0 croissantes, défaut []) ;
                   [[bathymetrie.plateaux]] nom, lat, lon (centre), demi_axe, demi_largeur (m, > 0), orientation_deg
                   ([0, 360[, cap vrai de l'axe), cote (m, ≥ 0, au sommet, au plus fond), talus (m, > 0) ;
                   [[bathymetrie.chenaux]] nom, debut = [lat, lon], fin = [lat, lon] (axe), largeur (m, > 0, au
                   plafond), cote (m, > 0, de dragage), pente_talus (m/m, > 0)
    [[terres]]     nom, points = [[lat, lon], ...] : polygone simple d'au moins 3 points, fermé implicitement
                   (le premier point n'est pas répété), sens quelconque ; section facultative
    [[balises]]    nom (unique), genre (un de protocole.GENRES_BALISES : balisage AISM, région A), lat, lon ;
                   feu (J12a, facultatif) : table de feu (ci-dessous), sans nom ni position (ceux de la balise) ;
                   section facultative
    Terres (J12a, clés facultatives) : genre (chaîne : "cote", "ile", "roche", "jetee", "terre_plein"…, défaut "") et
                   altitude (m au-dessus du zéro hydrographique, ≥ 0, défaut protocole.ALTITUDE_TERRE_DEFAUT) : relief
                   simple de la vue 3D (prisme du contour à cette hauteur).
    Décor (J12a, sections facultatives, vue 3D et carte ; hauteurs en m au-dessus du zéro hydrographique) :
    [[feux]]       feux à terre (phares, feux de jetée, d'alignement) : nom (unique parmi feux et balises), lat, lon,
                   puis la table de feu ; support (facultatif : "phare", "tourelle", "mat", défaut "mat")
                   Table de feu : hauteur (élévation du foyer, ≥ 0), caractere (texte du Livre des feux, ex.
                   "Fl(2) R 6s"), couleur (un de protocole.COULEURS_FEUX), phases (s : durées alternées lumière,
                   obscurité, …, nombre pair, chacune > 0 ; [] ou absente : feu fixe), portee_milles (portée
                   nominale, > 0), secteurs (facultatif : [{debut_deg, fin_deg, couleur}], relèvements vrais du feu
                   depuis le large, dans le sens des aiguilles d'une montre de debut à fin ; hors secteur : feu
                   invisible ; absent : feu visible sur tout l'horizon dans sa couleur)
    [[amers]]      nom, genre ("chateau_eau", "clocher", "cheminee", "grue"…), lat, lon, base (≥ 0, pied), hauteur (> 0)
    [[batiments]]  nom, genre (facultatif), base (≥ 0), hauteur (> 0), points = [[lat, lon], ...] (polygone simple)
    [[ouvrages]]   nom, genre ("defense", "quai", "duc_albe"…), base (≥ 0), hauteur (> 0), largeur (> 0),
                   points = [[lat, lon], ...] (ligne d'au moins 2 points : défense le long du quai, arête d'un quai)
    [[alignements]] nom, avant, arriere : noms de deux [[feux]] ; la direction (relèvement vrai de l'arrière depuis
                   l'avant, route d'approche dans l'alignement) est calculée au chargement de la zone
    [attributions] liste = ["..."] : mentions de source à afficher (§ 3), vide pour une zone synthétique
    Zones réelles, livrées avec leur paquet par le projet Monde (§ 7.16) :
    [eau]          profondeur = "grille" : cotes de la grille du paquet ([paquet] bathymetrie), au zéro hydrographique
    [paquet]       elements (chemin relatif au paquet de la zone, `paquet/` à côté de zone.toml : fichier JSON des
                   éléments tirés de l'extrait figé, mêmes tables que ci-dessus, en WGS84 : terres, balises, feux,
                   amers, batiments, ouvrages, alignements, plus "carte" : objets de la carte S-57 seulement),
                   bathymetrie (chemin relatif, grille .npz : cotes, n0, e0, pas), isobathes (cotes croissantes > 0),
                   pas_grille_message (m, > 0, défaut 300). Ces fichiers dérivent de données tierces : jamais versionnés
                   (§ 7.1). Les tables du paquet s'ajoutent à celles de zone.toml.
    [maree]        hauteur_m : hauteur d'eau au-dessus du zéro hydrographique, la même partout (marée fixe en attendant
                   J12 ; défaut 0, marée nulle) ; reference = "ZH" ; un scénario peut la changer
                   ([environnement] maree_m)
                   J12 (0.22.0) : modele = "fixe" (défaut), "synthetique" (z0_m, amplitude_m, periode_h, phase_deg :
                   zone d'essai) ou "harmonique" ([[maree.ports]] nom, lat, lon, zh_ign69, role, source… et
                   [[maree.atlas]] : constantes et atlas de courants du paquet) ;
                   [[eau.masses_volumiques]] lat, lon, masse_volumique (kg/m³) :
                   eau douce ou saumâtre (Seine), interpolée entre ces points
    [verticale]    facultative, documentaire : zh_ign69 (cote du ZH dans le système IGN69, m), niveaux de la marée
                   (PHMA, PMVE, PMME, NM, BMME, BMVE, PBMA, m au-dessus du ZH), source
    Terres (J11, clé facultative) : trous = [[[lat, lon], ...], ...] : bassins et plans d'eau enclos dans la terre
                   (règle pair-impair sur tous les anneaux).
    Balises (J11, clés facultatives) : forme ("charpente", "cylindrique", "conique", "espar", "spherique",
                   "tonne", "tourelle", "pieu", "perche"…) et couleurs (texte, de haut en bas, séparées par des virgules,
                   ex. "noir,jaune") : marques telles que décrites par la source ; absentes : forme du genre.
Les sections inconnues sont ignorées (ajouts compatibles des jalons suivants).

Format `scenario.toml` (version 1) — exercice au départ (§ 10.1), dans `scenarios/<nom>.toml` (0.13.2 : ou parmi les
scénarios enregistrés par l'instructeur, `<enregistrements>/scenarios/<nom>.toml`, voir `chemin_scenario`) :

    [identite]     nom (titre lisible), format = 1, description (facultative)
    [simulation]   zone (nom d'une zone de la bibliothèque), graine (entier ≥ 0, § 4.8),
                   acceleration (> 0, au plus ACCELERATION_MAX du serveur ; défaut 1.0), pause (défaut false),
                   debut (J12a, facultatif : date et heure du début de l'exercice, ISO 8601 avec fuseau, défaut
                   DEBUT_DEFAUT ; éclairage des vues : jour, crépuscule, nuit)
    [environnement] facultative (défaut : calme) : vent et courant uniformes au départ de l'exercice (§ 10.2),
                   modifiables ensuite depuis les postes (message « environnement » du protocole) :
                   vent_noeuds (vent vrai moyen à 10 m, [0, VENT_MAX] du protocole, soit 97,19 nœuds au plus),
                   vent_direction_deg (direction vraie d'où il vient, [0, 360[),
                   courant_noeuds ([0, COURANT_MAX] du protocole, soit 9,72 nœuds au plus),
                   courant_direction_deg (direction vraie vers où il porte, [0, 360[) ; chaque clé vaut 0.0 par défaut ;
                   visibilite_milles (J12a : visibilité météorologique, milles, bornes du protocole, défaut 10) ;
                   nuages, pluie (0.15.1 : météo visuelle, de 0 à 1, défauts 0,4 et 0 ; affichage seul, clés gardées
                   seulement quand elles sont écrites) ; maree_m (0.19.0 : hauteur de la marée fixe, m au-dessus du
                   zéro hydrographique, de MAREE_MIN à MAREE_MAX ; absente : celle de la zone, [maree] hauteur_m) ;
                   0.29.0, marée d'un monde (sans maree_m ; gardées seulement quand elles sont écrites) :
                   maree_coefficient (20 à 120, VE = 95, ME = 45 ; défaut 95), maree_port (port de maree/ports.json
                   du monde, défaut "Brest"), maree_pm_h (heure de la PM de ce port, en heures depuis le début de
                   l'exercice, de -MAREE_PM_MAX_H à MAREE_PM_MAX_H ; défaut 0) ; depuis le 16/12/2026, à la place de
                   maree_pm_h : maree_pm (instant ISO 8601 d'une PM au port de référence, ou à maree_port)
    [[navires]]    au moins un, exactement un navire joué (J1b) :
                   nom (identifiant unique dans l'exercice), modele (navire de la bibliothèque), joue (booléen),
                   lat, lon (degrés), cap_vrai_deg ([0, 360[), vitesse_noeuds (≥ 0 : route droite établie à cette
                   vitesse surface, par rapport à l'eau), barre_deg (défaut 0.0), et exactement l'un des quatre :
                   regime = "autopropulsion" (régime du point d'autopropulsion à vitesse_noeuds ; pour un navire à
                       pas variable, le pas : voir l'exercice)
                   regime_tr_min = nombre (régime imposé, toutes les lignes d'arbres ; J4 : négatif en arrière,
                       borné par le navire à [regime_min, regime_max])
                   regimes_tr_min = { <nom> = nombre, ... } (0.5.0 : régime imposé de chaque ligne d'arbres
                       nommée, table non vide ; J4 : négatif en arrière)
                   pas = { <nom> = nombre de ORDRE_PAS_MIN à 1, ... } (0.6.0 : pas imposé de chaque ligne à pas
                       variable, fraction de P_D_max, table non vide ; J4, machine à modes : position du levier de
                       chaque ligne, de −1 à +1 ; machine sans mode : négatif jusqu'au pas_arriere_max de la ligne) ;
                   mode = "combine" ou "manoeuvre" (J4, facultatif, navire à machine à modes : mode de toutes ses
                       lignes au départ ; défaut : le mode par défaut de sa machine) ;
                   drapeaux = { <nom> = true, false, 1 ou 0, ... } (facultatif, 0.6.0 : ligne débrayée, hélice en
                       drapeau, au départ) ;
                   propulseurs = { <nom> = nombre de −1 à +1, ... } (facultatif, 0.5.0 : ordre de départ de chaque
                       propulseur latéral, fraction du régime maximal).
                   Noms d'hélice et de propulseur : même règle que dans navire.toml ; leur concordance avec le
                   navire est vérifiée à la construction de l'exercice.
Une clé inconnue de [simulation], de [environnement] ou de [[navires]] est refusée (faute de frappe).

`lire_zone` et `lire_scenario` rendent les données complétées des valeurs par défaut des clés facultatives.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tomllib
from pathlib import Path
from typing import Any

import numpy as np

from pytheas.commun import chemins, geo
from pytheas.commun.chemins import DOSSIER_SCENARIOS_ENREGISTRES, RACINE, RACINE_BIBLIOTHEQUE   # réexportés
from pytheas.commun.chemins import DOSSIER_CABINES
from pytheas.commun.protocole import (
    ALTITUDE_TERRE_DEFAUT, COULEURS_FEUX, COURANT_MAX, GENRES_BALISES, HELICE_PAS_FIXE, HELICE_PAS_VARIABLE,
    INSTRUMENTS, LIVREE_HASARD, MODES_PAS_VARIABLE, ORDRE_PAS_MAX, ORDRE_PAS_MIN, ORDRE_PROPULSEUR_MAX, VENT_MAX, VISIBILITE_MAX, VISIBILITE_MIN,
    RAFALES_MAX, RAFALES_MIN, ZONE_POINTS_MAX,
    FIN_ROUTE_DEFAUT, FINS_ROUTE, ROUTE_ATTENTE_MAX, ROUTE_POINTS_MAX, STATUTS_POINT_ROUTE, STATUTS_TRAFIC,
    VITESSE_DEPLACEMENT_MAX,
    lire_instruments,
)
from pytheas.commun.soleil import lire_date
from pytheas.commun.maree import COEFFICIENT_MAX, COEFFICIENT_MIN
from pytheas.commun.types import VISIBILITE_DEFAUT

FORMAT_NAVIRE = 1
FORMAT_ZONE = 1
FORMAT_SCENARIO = 1
FICHIER_MONDE = "monde.json"   # zone livrée par le projet Monde (contrat du § 7.12.1), à côté du format zone.toml
FORMAT_MONDE = 1

NOEUD = 1852.0 / 3600.0      # m/s, exact (mille marin international : 1 852 m)

PROFONDEUR_INFINIE = "infinie"
PROFONDEUR_BATHYMETRIE = "bathymetrie"     # J5 : cotes de la section [bathymetrie]
PROFONDEUR_GRILLE = "grille"               # J11 : grille de cotes du paquet de la zone ([paquet] bathymetrie)
# J11 : tables du décor et de la physique qu'apporte le paquet d'une zone réelle.
FICHIER_OUVRAGES_SCENE = "decor3d/ouvrages_scene.json"
SECTIONS_ELEMENTS = ("terres", "balises", "feux", "amers", "batiments", "ouvrages", "alignements")
MAREE_MIN = -5.0             # m au-dessus du ZH (bornes larges : marée de vive-eau exceptionnelle comprise)
MAREE_MAX = 20.0
# 0.29.0 : réglages de la marée d'un monde ([environnement]) ; la marée revient toutes les 12 h 25 (§ 7.7.5) : une PM
# à plus d'une journée du début n'apporte rien.
CLES_MAREE_MONDE = ("maree_coefficient", "maree_port", "maree_pm_h", "maree_pm")
MAREE_PM_MAX_H = 24.0
# J12 (0.22.0) : modèles de marée d'une zone ([maree] modele) : fixe (hauteur_m, comme avant), synthétique (zone
# d'essai : z0_m + amplitude_m·cos(2π·t/periode_h − phase_deg)), harmonique (constantes des ports du paquet).
MAREE_FIXE = "fixe"
MAREE_SYNTHETIQUE = "synthetique"
MAREE_HARMONIQUE = "harmonique"
MODELES_MAREE = (MAREE_FIXE, MAREE_SYNTHETIQUE, MAREE_HARMONIQUE)
PERIODE_M2_H = 12.4206012    # h : période de M2 (28,9841042 °/h, Doodson ; table de pytheas.commun.maree)
_CLES_BATHYMETRIE = ("fond", "pente_cotiere", "pas_grille_message", "isobathes", "plateaux", "chenaux")
_CLES_PLATEAU = ("nom", "lat", "lon", "demi_axe", "demi_largeur", "orientation_deg", "cote", "talus")
_CLES_CHENAL = ("nom", "debut", "fin", "largeur", "cote", "pente_talus")
REGIME_AUTOPROPULSION = "autopropulsion"
# Plage plausible de la masse volumique d'une eau naturelle (kg/m³) : écarte une erreur d'unité (1.025 en t/m³).
MASSE_VOLUMIQUE_MIN = 950.0
MASSE_VOLUMIQUE_MAX = 1100.0

_OBLIGATOIRES = {
    "identite": ("nom", "format"),
    "dimensions": ("Lpp", "B", "d", "deplacement_volume"),
    "masse": ("masse_volumique_eau", "x_G", "k_zz"),
}
_OBLIGATOIRES_ZONE = {
    "identite": ("nom", "format", "synthetique"),
    "centre": ("lat", "lon"),
    "emprise": ("n_min", "n_max", "e_min", "e_max"),
    "eau": ("profondeur", "masse_volumique"),
    "attributions": ("liste",),
}
_OBLIGATOIRES_SCENARIO = {
    "identite": ("nom", "format"),
    "simulation": ("zone", "graine"),
}
_CLES_SIMULATION = ("zone", "graine", "acceleration", "pause", "debut")
# J12a : date et heure UTC du début d'un exercice sans [simulation] debut (éclairage des vues : jour, crépuscule, nuit).
# ESTIME, choix de conception : matinée d'été, soleil haut (21/06/2026, 10 h UTC ; question ouverte à ETDEL).
DEBUT_DEFAUT = "2026-06-21T10:00:00Z"
# J12a : [environnement] visibilite_milles, bornes du protocole (VISIBILITE_MIN, VISIBILITE_MAX), défaut
# types.VISIBILITE_DEFAUT (10 milles).
_CLES_POSTES_DE_VUE = ("x", "y_aileron", "hauteur_oeil")
# J7 : plages de manœuvre avant et arrière, facultatives (par paire : abscisse, hauteur des yeux).
_CLES_PLAGES = ("x_plage_avant", "hauteur_plage_avant", "x_plage_arriere", "hauteur_plage_arriere",
                # 0.15.1 : points de vue au bordé (abscisse et distance des yeux au plan diamétral), avec leur plage.
                "x_borde_plage_avant", "y_borde_plage_avant", "x_borde_plage_arriere", "y_borde_plage_arriere",
                # 0.26.0 : feux de côté sur le toit d'un aileron fermé (hauteur au-dessus de la flottaison).
                "z_feu_cote", "x_feu_cote")
_CLES_SILHOUETTE = ("L_OA", "franc_bord", "chateau_arriere", "chateau_avant", "chateau_hauteur")
_CLES_SONDEUR = ("x_avant", "x_arriere")           # 0.15.1 : transducteurs du sondeur
# 0.15.1 : machine du jeu ([machine.dynamique]) dont les propulseurs n'ont de puissance que dans un mode.
CLE_PROPULSEURS_MODE_REQUIS = "propulseurs_mode_requis"
MACHINE_A_MODES = "pas_variable_dynamique"
_CLES_FEU = ("hauteur", "caractere", "couleur", "phases", "portee_milles", "secteurs",
             "estimees", "reference")       # J11 : valeurs ESTIME du feu (noms de clés), référence du Livre des feux
# J6a : fiche physique d'une défense dans [[ouvrages]] (genre = "defense") : énergie nominale (kJ), écrasement nominal
# (m, au plus la largeur de la défense), coefficient de frottement ; facultatives (défauts : physique/contact.py).
_CLES_DEFENSE_PHYSIQUE = ("energie_kJ", "ecrasement_m", "frottement")
# [environnement] : clé → vitesse maximale en nœuds (bornes du protocole), None pour une direction en degrés.
# J12 (0.22.0) : [environnement] rafales (facteur de rafale : rafale de 3 s sur vent moyen de 10 min ; 1 : aucune
# rafale ; borne haute : rafale de 3 s double du vent moyen, au-delà de tout facteur publié pour la mer et la côte) ;
# zones d'environnement de l'instructeur ([[environnement.zones]]).
ZONE_ENVIRONNEMENT_CLES = ("nom", "points", "vent_noeuds", "vent_direction_deg", "courant_noeuds",
                           "courant_direction_deg", "visibilite_milles", "rafales", "bordure_m")
_CLES_ENVIRONNEMENT = {"vent_noeuds": VENT_MAX / NOEUD, "vent_direction_deg": None,
                       "courant_noeuds": COURANT_MAX / NOEUD, "courant_direction_deg": None}
_CLES_NAVIRE_SCENARIO = ("nom", "modele", "joue", "lat", "lon", "cap_vrai_deg", "vitesse_noeuds")
_CLES_NAVIRE_SCENARIO_FACULTATIVES = ("barre_deg", "regime", "regime_tr_min", "regimes_tr_min", "pas", "drapeaux",
                                      "propulseurs", "mode", "cabine",
                                      # 0.16.0 : instruments en service sur le navire (défaut : tous).
                                      "instruments",
                                      # 0.18.0 : livrée ("" : par défaut ; "hasard" : tirée), route d'un navire non joué.
                                      "livree", "route",
                                      # nom du navire propre à l'exercice, émis à l'AIS ("" : celui du modèle).
                                      "nom_ais",
                                      # 0.26.0 : statut de navigation d'un navire non joué ("" : par défaut).
                                      "statut")
# 0.18.0 (J10) : route d'un navire non joué ([navires.route] et [[navires.route.points]]) : clés et bornes ; 0.26.0 :
# statut pris au passage du point.
_CLES_ROUTE = ("points", "vitesse_noeuds", "depart_s", "fin")
_CLES_POINT_ROUTE = ("lat", "lon", "vitesse_noeuds", "attente_s", "rayon_m", "barre_deg", "statut")
# J6a : cabine par défaut d'un navire joué sans clé cabine : « Cabine <i> », i rang parmi les navires joués (1, 2…).
PREFIXE_CABINE = "Cabine"
_CLES_REGIME_SCENARIO = ("regime", "regime_tr_min", "regimes_tr_min", "pas")     # exactement l'une des quatre

# Nom d'une hélice, d'un safran ou d'un propulseur latéral (0.5.0, safrans 0.6.0) : il entre dans le nom d'une
# commande du protocole (regime_<nom>, pas_<nom>, barre_<nom>, propulseur_<nom>…), d'où des lettres minuscules sans
# accent, « _ » et (0.6.0 : etrave_1, etrave_2…) des chiffres, le premier caractère n'étant pas un chiffre.
MOTIF_NOM_EQUIPEMENT = re.compile(r"[a-z_][a-z0-9_]*")
_CLES_PROPULSEUR = ("nom", "x_prime", "D_B", "poussee_max_N", "temps_montee_s")
_COURBES_PROPULSEUR = ("Fn", "f_X", "f_Y", "f_N")      # facultatives, les quatre ou aucune (§ 5.6 : courbes par défaut)
# Sections de navire.toml d'un navire joué, avec [machine.dynamique] (§ 8.1).
SECTIONS_NAVIRE_JOUE = ("transmetteur", "helices", "safrans", "postes_de_vue", "silhouette")

# Types de machine ([machine] type) et d'hélice ([[helices]] type, 0.6.0).
MACHINE_REGIME_CONSTANT = "regime_constant"
MACHINE_PAS_VARIABLE = "regime_constant_pas_variable"
TYPES_HELICE = (HELICE_PAS_FIXE, HELICE_PAS_VARIABLE)
_CLES_HELICE_PAS_VARIABLE = ("P_D_max", "regime_tr_min")      # publiées aux postes (message navires)


class ErreurBibliotheque(ValueError):
    """Fichier de bibliothèque absent, mal formé ou incomplet."""


# --- Chemins ----------------------------------------------------------------------------------------
# 0.24.0 : point unique de résolution des zones et des navires. Un nom se cherche d'abord dans monde/ ou navires/ à côté
# du programme, puis dans l'ancienne disposition bibliotheque/ (lecture seule) ; le nom d'une zone ou d'un navire est
# celui de son dossier. Lus à chaque appel : un dossier ajouté serveur ouvert est vu sans relancer.
def dossiers_navires() -> list[Path]:
    return [chemins.RACINE_NAVIRES, chemins.RACINE_BIBLIOTHEQUE / "navires"]


def dossiers_zones() -> list[Path]:
    return [chemins.RACINE_ZONES, chemins.RACINE_BIBLIOTHEQUE / "zones"]


def _chemin_element(nom: str, dossiers: list[Path], fichier: str) -> Path:
    """Fichier de l'élément `nom`, le premier trouvé ; absent partout : celui (absent) du premier dossier."""
    for dossier in dossiers:
        chemin = dossier / nom / fichier
        if chemin.is_file():
            return chemin
    return dossiers[0] / nom / fichier


def _lister_elements(dossiers: list[Path], fichier: str) -> list[str]:
    noms: set[str] = set()
    for dossier in dossiers:
        try:
            noms.update(sous.name for sous in dossier.iterdir() if (sous / fichier).is_file())
        except OSError:                    # absent, retiré à l'instant, ou sans droit de lecture : rien à lister
            continue
    return sorted(noms)


def _empreinte_fichier(chemin: Path) -> tuple:
    try:
        etat = chemin.stat()
    except OSError:
        return ()
    return etat.st_size, etat.st_mtime_ns


def empreinte_dossier(dossier: Path, niveaux: int = 2) -> tuple:
    """Noms, tailles et dates d'un dossier et de ses sous-dossiers, sur `niveaux` : haut d'un paquet et ses rubriques
    (physique, carte, maree...), sans descendre dans les tuiles."""
    lignes = []
    try:
        for entree in os.scandir(dossier):
            chemin = Path(entree.path)
            lignes.append((entree.name, *_empreinte_fichier(chemin),
                           empreinte_dossier(chemin, niveaux - 1) if niveaux > 1 and entree.is_dir() else ()))
    except OSError:
        return ()
    return tuple(sorted(lignes))


def releve_bibliotheque() -> tuple:
    """0.24.0 : ce que le serveur surveille : zones (zone.toml et paquet), navires et scénarios, avec tailles et dates,
    pour voir arriver la fin d'une copie même quand les noms ne changent plus."""
    zones = tuple((nom, _empreinte_fichier(chemin_zone(nom)), empreinte_dossier(dossier_paquet(chemin_zone(nom))))
                  for nom in lister_zones())
    navires = tuple((nom, _empreinte_fichier(chemin_navire(nom))) for nom in lister_navires())
    scenarios = tuple((nom, _empreinte_fichier(chemin_scenario(nom))) for nom in lister_scenarios())
    return zones, navires, scenarios


# Navires retirés ou renommés (ETDEL, 16/12/2026 : type et longueur, aucun nom réel) : un scénario ou une session
# enregistrés qui portent l'ancien identifiant prennent le nouveau ; un ancien dossier resté sur le disque n'est plus proposé.
NAVIRES_REMPLACES = {
    "ferry_eflexer": "ferry_215", "ferry_cote_d_opale": "ferry_215", "petrolier_vlcc": "kvlcc2",
    "ferry_barfleur": "ferry_158", "ferry_pride_of_kent": "ferry_180", "ferry_hiroshima": "ferry_108",
    "roulier_coraggio": "roulier_199", "transporteur_voitures_k": "porte_voitures_200",
    "conteneurs_blandine_delmas": "conteneurs_176", "conteneurs_elance": "conteneurs_294",
    "conteneurs_cma_cgm_marco_polo": "conteneurs_396", "petrolier_panamax": "petrolier_260",
    "peche_chalutier": "chalutier_16", "peche_chalutier_20m": "chalutier_20", "peche_chalutier_use": "chalutier_24",
}


def chemin_navire(nom: str) -> Path:
    return _chemin_element(nom, dossiers_navires(), "navire.toml")


def chemin_zone(nom: str) -> Path:
    """zone.toml de la zone, ou monde.json d'une zone livrée par le projet Monde (contrat du § 7.12.1)."""
    monde = _chemin_element(nom, dossiers_zones(), FICHIER_MONDE)
    return monde if monde.is_file() else _chemin_element(nom, dossiers_zones(), "zone.toml")


def lister_navires() -> list[str]:
    """Noms des navires installés (dossiers qui contiennent un navire.toml), triés ; liste vide si aucun."""
    return [nom for nom in _lister_elements(dossiers_navires(), "navire.toml") if nom not in NAVIRES_REMPLACES]


def lister_zones() -> list[str]:
    """Noms des zones installées (dossiers qui contiennent un zone.toml ou un monde.json), triés ; liste vide si
    aucune."""
    return sorted({*_lister_elements(dossiers_zones(), "zone.toml"), *_lister_elements(dossiers_zones(), FICHIER_MONDE)})


def dossier_paquet(chemin_zone_toml: str | Path) -> Path:
    """J11 : paquet d'une zone (§ 7.1, hors git), `paquet/` à côté de son zone.toml ; pour une zone livrée par le
    monde, le dossier de son monde.json."""
    dossier = Path(chemin_zone_toml).absolute().parent
    return dossier if Path(chemin_zone_toml).name == FICHIER_MONDE else dossier / "paquet"


# 0.13.2 : scénarios enregistrés par l'instructeur, dans <enregistrements>/scenarios (jamais dans
# bibliotheque/scenarios, que remplace une mise à jour du dossier de Pytheas). Dossier des enregistrements : celui
# donné au serveur (`regler_enregistrements`, option --enregistrements), sinon [chemins] enregistrements de
# config_locale.toml. Un nom se cherche d'abord dans la bibliothèque, puis parmi les scénarios enregistrés : un nom en
# double désigne celui de la bibliothèque (`scenarios_en_double` le signale).
_enregistrements: Path | None = None


def regler_enregistrements(dossier: str | Path | None) -> None:
    """Dossier des enregistrements où chercher et écrire les scénarios enregistrés (None : configuration locale)."""
    global _enregistrements
    _enregistrements = None if dossier is None else Path(dossier).resolve()


def dossier_scenarios_enregistres() -> Path:
    """<enregistrements>/scenarios : `regler_enregistrements`, sinon config_locale.toml (illisible : défaut)."""
    if _enregistrements is not None:
        return _enregistrements / DOSSIER_SCENARIOS_ENREGISTRES
    from pytheas.commun.config import ENREGISTREMENTS_DEFAUT, lire_config_locale

    try:
        enregistrements = lire_config_locale().enregistrements
    except ValueError:                          # ErreurConfig : le serveur et le lanceur la signalent eux-mêmes
        enregistrements = RACINE / ENREGISTREMENTS_DEFAUT
    return enregistrements / DOSSIER_SCENARIOS_ENREGISTRES


def dossier_cabines_enregistrees() -> Path:
    """0.17.0 : <enregistrements>/cabines (écrans, dispositions et configurations des cabines), comme
    `dossier_scenarios_enregistres`."""
    return dossier_scenarios_enregistres().parent / DOSSIER_CABINES


def _noms_scenarios(dossier: Path) -> list[str]:
    if not dossier.is_dir():
        return []
    return sorted(chemin.stem for chemin in dossier.glob("*.toml") if chemin.is_file())


VARIABLE_SCENARIOS = "PYTHEAS_SCENARIOS"


def dossiers_scenarios_livres() -> list[Path]:
    """Dossiers cherchés avant les scénarios enregistrés (§ 10.1) : bibliotheque/scenarios (un seul scénario livré,
    entree_du_havre_ferry_215.toml ; ETDEL, 17/12/2026)
    et ceux de la variable d'environnement PYTHEAS_SCENARIOS, séparés par « ; »."""
    return [chemins.RACINE_BIBLIOTHEQUE / "scenarios",
            *(Path(d) for d in os.environ.get(VARIABLE_SCENARIOS, "").split(";") if d.strip())]


def chemin_scenario(nom: str) -> Path:
    """Fichier du scénario `nom` : celui de la bibliothèque s'il existe, sinon celui des scénarios enregistrés s'il
    existe, sinon celui (absent) des enregistrés, seul dossier de scénarios du livrable."""
    dossiers = dossiers_scenarios_livres()
    for dossier in (*dossiers, dossier_scenarios_enregistres()):
        if (dossier / f"{nom}.toml").is_file():
            return dossier / f"{nom}.toml"
    return dossier_scenarios_enregistres() / f"{nom}.toml"


def lister_scenarios_bibliotheque() -> list[str]:
    """Noms (sans extension) des scénarios de `dossiers_scenarios_livres`, triés, sans doublon ; liste vide sinon."""
    return sorted({nom for dossier in dossiers_scenarios_livres() for nom in _noms_scenarios(dossier)})


def lister_scenarios_enregistres() -> list[str]:
    """Noms des scénarios enregistrés par l'instructeur (<enregistrements>/scenarios), triés."""
    return _noms_scenarios(dossier_scenarios_enregistres())


def lister_scenarios() -> list[str]:
    """Noms (sans extension) des scénarios de la bibliothèque et des scénarios enregistrés, triés, sans doublon ;
    liste vide si aucun dossier n'existe."""
    return sorted({*lister_scenarios_bibliotheque(), *lister_scenarios_enregistres()})


def scenarios_en_double() -> list[str]:
    """Noms à la fois dans la bibliothèque et parmi les scénarios enregistrés (c'est celui de la bibliothèque qui
    est pris)."""
    return sorted(set(lister_scenarios_bibliotheque()) & set(lister_scenarios_enregistres()))


def _resoudre(nom_ou_chemin: str | Path, chemin_par_nom) -> Path:
    """Un chemin de fichier .toml est pris tel quel ; sinon c'est un nom dans la bibliothèque."""
    chemin = Path(nom_ou_chemin)
    return chemin if chemin.suffix == ".toml" else chemin_par_nom(str(nom_ou_chemin))


def _lire_toml(chemin: Path, quoi: str) -> dict:
    """Contenu d'un fichier TOML en UTF-8 ; une marque d'ordre d'octets (BOM, ajoutée par certains éditeurs et par
    PowerShell 5.1) est ignorée. Toute panne de lecture devient une ErreurBibliotheque qui cite le fichier."""
    try:
        octets = chemin.read_bytes()
    except FileNotFoundError as erreur:
        raise ErreurBibliotheque(f"{quoi} introuvable : {chemin}") from erreur
    except OSError as erreur:
        raise ErreurBibliotheque(f"{chemin} : lecture impossible ({erreur})") from erreur
    try:
        texte = octets.decode("utf-8-sig")
        contenu = tomllib.loads(texte)
    except UnicodeDecodeError as erreur:
        # Le codec décode le fichier privé de son BOM : position ramenée au début du fichier.
        position = erreur.start + len(octets) - len(erreur.object)
        octet = erreur.object[erreur.start]
        raise ErreurBibliotheque(f"{chemin} : fichier qui n'est pas en UTF-8 (octet 0x{octet:02x} à la position "
                                 f"{position}) ; l'enregistrer en UTF-8") from erreur
    except tomllib.TOMLDecodeError as erreur:
        raise ErreurBibliotheque(f"{chemin} : {erreur}") from erreur
    if _contient_nul(contenu):
        # Une chaîne avec NUL (écrite \u0000 en TOML) partirait vers les postes, qui la refusent (protocole, règle 1).
        raise ErreurBibliotheque(f"{chemin} : chaîne qui contient le caractère NUL (U+0000, écrit \\u0000)")
    return contenu


def _contient_nul(valeur) -> bool:
    """Vrai si une clé ou une chaîne de `valeur` (tables, tableaux imbriqués) contient le caractère NUL."""
    if isinstance(valeur, str):
        return "\x00" in valeur
    if isinstance(valeur, dict):
        return any(_contient_nul(cle) or _contient_nul(element) for cle, element in valeur.items())
    if isinstance(valeur, list):
        return any(_contient_nul(element) for element in valeur)
    return False


# --- Vérifications ----------------------------------------------------------------------------------
class _Verification:
    """Contrôles de présence, de type et de domaine ; chaque message cite le fichier et l'endroit fautif."""

    def __init__(self, chemin: Path) -> None:
        self.chemin = chemin

    def erreur(self, message: str) -> ErreurBibliotheque:
        return ErreurBibliotheque(f"{self.chemin} : {message}")

    def obligatoires(self, donnees: dict, obligatoires: dict[str, tuple[str, ...]]) -> None:
        for section, cles in obligatoires.items():
            if section not in donnees:
                raise self.erreur(f"section [{section}] absente")
            self.table(f"[{section}]", donnees[section])
            self.cles(f"[{section}]", donnees[section], cles)

    def cles(self, lieu: str, table: dict, cles: tuple[str, ...]) -> None:
        manquantes = [cle for cle in cles if cle not in table]
        if manquantes:
            raise self.erreur(f"{lieu} incomplète, il manque {manquantes}")

    def inconnues(self, lieu: str, table: dict, permises: tuple[str, ...]) -> None:
        inconnues = sorted(set(table) - set(permises))
        if inconnues:
            raise self.erreur(f"{lieu} : clé(s) inconnue(s) {inconnues} (clés permises : {list(permises)})")

    def format(self, identite: dict, attendu: int) -> None:
        version = identite["format"]
        if isinstance(version, bool) or version != attendu:
            raise self.erreur(f"format {version!r} non pris en charge (attendu {attendu})")

    def table(self, lieu: str, valeur: Any) -> dict:
        if not isinstance(valeur, dict):
            raise self.erreur(f"{lieu} doit être une table")
        return valeur

    def liste_tables(self, lieu: str, valeur: Any) -> list[dict]:
        if not isinstance(valeur, list) or not all(isinstance(element, dict) for element in valeur):
            raise self.erreur(f"{lieu} doit être une liste de tables")
        return valeur

    def chaine(self, lieu: str, valeur: Any, vide_permise: bool = False) -> str:
        if not isinstance(valeur, str) or (not vide_permise and not valeur.strip()):
            raise self.erreur(f"{lieu} doit être une chaîne{'' if vide_permise else ' non vide'} (lu : {valeur!r})")
        return valeur

    def booleen(self, lieu: str, valeur: Any) -> bool:
        if not isinstance(valeur, bool):
            raise self.erreur(f"{lieu} doit valoir true ou false (lu : {valeur!r})")
        return valeur

    def nombre(self, lieu: str, valeur: Any, bas: float | None = None, haut: float | None = None,
               bas_exclu: bool = False, haut_exclu: bool = False) -> float:
        """Nombre fini (entier ou flottant, pas un booléen) dans l'intervalle donné."""
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)) or not math.isfinite(valeur):
            raise self.erreur(f"{lieu} doit être un nombre fini (lu : {valeur!r})")
        trop_bas = bas is not None and (valeur <= bas if bas_exclu else valeur < bas)
        trop_haut = haut is not None and (valeur >= haut if haut_exclu else valeur > haut)
        if trop_bas or trop_haut:
            ouvert_bas, ouvert_haut = bas is None or bas_exclu, haut is None or haut_exclu
            intervalle = (f"{']' if ouvert_bas else '['}{'−∞' if bas is None else f'{bas:g}'}, "
                          f"{'+∞' if haut is None else f'{haut:g}'}{'[' if ouvert_haut else ']'}")
            raise self.erreur(f"{lieu} = {valeur!r} hors de {intervalle}")
        return float(valeur)

    def entier(self, lieu: str, valeur: Any, bas: int | None = None) -> int:
        if isinstance(valeur, bool) or not isinstance(valeur, int):
            raise self.erreur(f"{lieu} doit être un entier (lu : {valeur!r})")
        if bas is not None and valeur < bas:
            raise self.erreur(f"{lieu} = {valeur} : au moins {bas} attendu")
        return valeur

    def nom_equipement(self, lieu: str, valeur: Any) -> str:
        """Nom d'hélice, de safran ou de propulseur : lettres minuscules sans accent, chiffres et « _ », sans chiffre
        en tête (MOTIF_NOM_EQUIPEMENT)."""
        if not isinstance(valeur, str) or not MOTIF_NOM_EQUIPEMENT.fullmatch(valeur):
            raise self.erreur(f"{lieu} = {valeur!r} : nom fait de lettres minuscules sans accent, de chiffres et de "
                              "« _ », sans chiffre en tête, attendu (il entre dans le nom d'une commande : "
                              "regime_<nom>, pas_<nom>, barre_<nom>, propulseur_<nom>…)")
        return valeur

    def latitude(self, lieu: str, valeur: Any) -> float:
        return self.nombre(f"{lieu} (latitude)", valeur, -90.0, 90.0)

    def longitude(self, lieu: str, valeur: Any) -> float:
        return self.nombre(f"{lieu} (longitude)", valeur, -180.0, 180.0)


# --- Fichiers livrés par le monde (§ 7.12.1) ----------------------------------------------------------
def lire_json_monde(chemin: Path, cles: dict[str, tuple[str, ...]], cles_objets: tuple[str, ...] = (),
                    formats: tuple[int, ...] = (FORMAT_MONDE,)) -> dict:
    """Fichier JSON d'une zone livrée par le monde : `"format"` parmi `formats` (1 ; 0.29.0 : l'index des tuiles d'un
    monde en pyramide est au format 2, § 7.12.1), les `cles` attendues ({clé: sous-clés}) et, pour chaque objet de
    « objets », les `cles_objets` ; un défaut cite le fichier et la clé fautive. `projection.proj`, s'il est demandé,
    doit être la chaîne du module géo."""
    v = _Verification(chemin)
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise v.erreur("fichier absent : la zone est à relivrer (projet Monde)") from None
    except (OSError, ValueError) as panne:
        raise v.erreur(f"illisible ({panne})") from panne
    v.cles("le fichier", v.table("le fichier", donnees), ("format", *cles))
    version = donnees["format"]
    if isinstance(version, bool) or version not in formats:
        raise v.erreur(f"format {version!r} non pris en charge (attendu {' ou '.join(map(str, formats))})")
    for cle, sous_cles in cles.items():
        if sous_cles:
            v.cles(f"« {cle} »", v.table(f"« {cle} »", donnees[cle]), sous_cles)
    for identifiant, objet in (donnees["objets"].items() if cles_objets else ()):
        v.cles(f"objet « {identifiant} »", v.table(f"objet « {identifiant} »", objet), cles_objets)
    if "proj" in cles.get("projection", ()) and donnees["projection"]["proj"] != geo.PROJ_LAMBERT_MANCHE:
        raise v.erreur(f"« projection.proj » = {donnees['projection']['proj']!r} : seul le Lambert Manche du module "
                       f"géo est calculé ({geo.PROJ_LAMBERT_MANCHE})")
    return donnees


# --- Navires ----------------------------------------------------------------------------------------
def lire_navire(nom_ou_chemin: str | Path) -> dict:
    """Données d'un navire, par son nom dans la bibliothèque ou par le chemin de son navire.toml."""
    chemin = _resoudre(nom_ou_chemin, chemin_navire)
    donnees = _lire_toml(chemin, "navire")
    v = _Verification(chemin)
    v.obligatoires(donnees, _OBLIGATOIRES)
    v.format(donnees["identite"], FORMAT_NAVIRE)
    pas_variable = False
    if "helices" in donnees:
        pas_variable = _verifier_helices(v, donnees["helices"])
    if "machine" in donnees:
        _verifier_machine(v, donnees["machine"], donnees.get("helices", []), pas_variable)
        _verifier_mode_requis(v, donnees["machine"], "propulseurs" in donnees)
    if "transmetteur" in donnees:
        machine = donnees.get("machine")
        dynamique = isinstance(machine, dict) and isinstance(machine.get("dynamique"), dict)
        _verifier_transmetteur(v, donnees["transmetteur"], pas_variable, donnees.get("helices", []), dynamique)
    if "safrans" in donnees:
        _verifier_safrans(v, donnees["safrans"], donnees.get("helices", []), "safran_equivalent" in donnees)
    if "propulseurs" in donnees:
        _verifier_propulseurs(v, donnees["propulseurs"])
    if "roulis" in donnees:
        _verifier_roulis(v, donnees["roulis"], donnees["masse"])
    if "postes_de_vue" in donnees or "silhouette" in donnees:
        _verifier_passerelle(v, donnees)
    if "sondeur" in donnees:
        _verifier_sondeur(v, donnees["sondeur"], float(donnees["dimensions"]["Lpp"]))
    if "compas" in donnees:
        _verifier_compas(v, donnees["compas"])
    return donnees


def navire_joue(donnees: dict) -> bool:
    """Vrai pour un navire joué (§ 8.1) : sections de `SECTIONS_NAVIRE_JOUE` et [machine.dynamique] présentes ; faux
    pour une maquette du banc d'essais, sans cabine ni fiche de manœuvre."""
    machine = donnees.get("machine")
    return (all(section in donnees for section in SECTIONS_NAVIRE_JOUE)
            and isinstance(machine, dict) and "dynamique" in machine)


def _verifier_compas(v: _Verification, section: Any) -> None:
    """[compas] (§ 6.2) : courbe de déviation refusée ici si le compas ne peut pas la résoudre, plutôt qu'à chaque
    mesure pendant l'exercice."""
    from pytheas.serveur.capteurs.compas import cap_compas, coefficients_deviation     # la règle est celle du capteur

    try:
        cap_compas(0.0, coefficients_deviation(v.table("[compas]", section)))
    except (TypeError, ValueError) as panne:
        if isinstance(panne, ErreurBibliotheque):
            raise
        raise v.erreur(f"[compas] : {panne} (deviation_A à deviation_E en degrés, "
                       "|B| + |C| + 2|D| + 2|E| ≤ 0,5 rad)") from panne


def _verifier_mode_requis(v: _Verification, machine: Any, propulseurs: bool) -> None:
    """0.15.1 : propulseurs_mode_requis, seulement dans [machine.dynamique] d'une machine à modes, avec des
    [[propulseurs]] ; « manoeuvre » ou « combine »."""
    if not isinstance(machine, dict):
        return
    if CLE_PROPULSEURS_MODE_REQUIS in machine:
        raise v.erreur(f"[machine] {CLE_PROPULSEURS_MODE_REQUIS} : à mettre dans [machine.dynamique] (machine à "
                       "modes du jeu)")
    dynamique = machine.get("dynamique")
    if not isinstance(dynamique, dict) or CLE_PROPULSEURS_MODE_REQUIS not in dynamique:
        return
    lieu = f"[machine.dynamique] {CLE_PROPULSEURS_MODE_REQUIS}"
    mode = dynamique[CLE_PROPULSEURS_MODE_REQUIS]
    if mode not in MODES_PAS_VARIABLE:
        raise v.erreur(f"{lieu} = {mode!r} : l'un de {MODES_PAS_VARIABLE} attendu")
    if dynamique.get("type") != MACHINE_A_MODES:
        raise v.erreur(f"{lieu} : machine à modes (type = \"{MACHINE_A_MODES}\") exigée")
    if not propulseurs:
        raise v.erreur(f"{lieu} sans [[propulseurs]]")


def _verifier_sondeur(v: _Verification, section: Any, Lpp: float) -> None:
    """[sondeur] (0.15.1) : abscisses des deux transducteurs, sur la longueur du navire, l'avant devant l'arrière."""
    sondeur = v.table("[sondeur]", section)
    v.cles("[sondeur]", sondeur, _CLES_SONDEUR)
    v.inconnues("[sondeur]", sondeur, _CLES_SONDEUR)
    avant = v.nombre("[sondeur] x_avant", sondeur["x_avant"], -0.5 * Lpp, 0.5 * Lpp)
    arriere = v.nombre("[sondeur] x_arriere", sondeur["x_arriere"], -0.5 * Lpp, 0.5 * Lpp)
    if not avant > arriere:
        raise v.erreur(f"[sondeur] x_avant = {avant:g} m : en avant de x_arriere = {arriere:g} m attendu")


def positions_loch(donnees: dict) -> tuple[float, float]:
    """0.16.0 : (x_avant, x_arriere) des transducteurs du loch Doppler bi-axe (m depuis le milieu de Lpp, > 0 vers
    l'avant) : [loch] de navire.toml, à défaut ±Lpp/2 (ESTIME, méthode : vitesses transversales publiées aux
    perpendiculaires depuis la 0.4.0, v_avant et v_arriere, celles que montrait le conning)."""
    loch = donnees.get("loch")
    if isinstance(loch, dict) and all(cle in loch for cle in ("x_avant", "x_arriere")):
        return float(loch["x_avant"]), float(loch["x_arriere"])
    demi = 0.5 * float(donnees["dimensions"]["Lpp"])
    return demi, -demi


def positions_sondeur(donnees: dict) -> tuple[float, float]:
    """(x_avant, x_arriere) des transducteurs du sondeur (m depuis le milieu de Lpp, 0.15.1) : [sondeur] de
    navire.toml, à défaut ±Lpp/4 (ESTIME, même méthode que les navires de la bibliothèque : quart avant et quart
    arrière de Lpp, sur l'axe)."""
    sondeur = donnees.get("sondeur")
    if isinstance(sondeur, dict) and all(cle in sondeur for cle in _CLES_SONDEUR):
        return float(sondeur["x_avant"]), float(sondeur["x_arriere"])
    quart = 0.25 * float(donnees["dimensions"]["Lpp"])
    return quart, -quart


def _verifier_passerelle(v: _Verification, donnees: dict) -> None:
    """Sections [postes_de_vue] et [silhouette] (J12a), l'une n'allant pas sans l'autre."""
    for section, cles in (("postes_de_vue", _CLES_POSTES_DE_VUE), ("silhouette", _CLES_SILHOUETTE)):
        if section not in donnees:
            raise v.erreur(f"[{section}] absente : [postes_de_vue] et [silhouette] vont ensemble")
        table = v.table(f"[{section}]", donnees[section])
        v.cles(f"[{section}]", table, cles)
        v.inconnues(f"[{section}]", table, cles + (_CLES_PLAGES if section == "postes_de_vue" else ()))
    vue, silhouette = donnees["postes_de_vue"], donnees["silhouette"]
    v.nombre("[postes_de_vue] x", vue["x"])
    v.nombre("[postes_de_vue] y_aileron", vue["y_aileron"], 0.0)
    v.nombre("[postes_de_vue] hauteur_oeil", vue["hauteur_oeil"], 0.0, bas_exclu=True)
    if "x_feu_cote" in vue:
        v.nombre("[postes_de_vue] x_feu_cote", vue["x_feu_cote"])
    if "z_feu_cote" in vue:
        v.nombre("[postes_de_vue] z_feu_cote", vue["z_feu_cote"], 0.0, bas_exclu=True)
    for plage in ("plage_avant", "plage_arriere"):     # J7 : abscisse et hauteur des yeux, l'une avec l'autre
        x, hauteur = f"x_{plage}", f"hauteur_{plage}"
        if (x in vue) != (hauteur in vue):
            raise v.erreur(f"[postes_de_vue] : {x} et {hauteur} vont ensemble")
        if x in vue:
            v.nombre(f"[postes_de_vue] {x}", vue[x])
            v.nombre(f"[postes_de_vue] {hauteur}", vue[hauteur], 0.0, bas_exclu=True)
        x_borde, y_borde = f"x_borde_{plage}", f"y_borde_{plage}"     # 0.15.1 : yeux au bordé, avec leur plage
        if (x_borde in vue) != (y_borde in vue):
            raise v.erreur(f"[postes_de_vue] : {x_borde} et {y_borde} vont ensemble")
        if x_borde in vue:
            if x not in vue:
                raise v.erreur(f"[postes_de_vue] : {x_borde} et {y_borde} exigent {x} et {hauteur}")
            v.nombre(f"[postes_de_vue] {x_borde}", vue[x_borde])
            v.nombre(f"[postes_de_vue] {y_borde}", vue[y_borde], 0.0)
    for cle in ("L_OA", "franc_bord", "chateau_hauteur"):
        v.nombre(f"[silhouette] {cle}", silhouette[cle], 0.0, bas_exclu=True)
    arriere = v.nombre("[silhouette] chateau_arriere", silhouette["chateau_arriere"])
    v.nombre("[silhouette] chateau_avant", silhouette["chateau_avant"], arriere, bas_exclu=True)


def noms_helices(donnees: dict) -> tuple[str, ...]:
    """Noms des hélices d'un navire lu ([[helices]] nom), dans l'ordre du fichier ; () pour un navire sans hélice
    nommée (une hélice sans nom : seule la commande « regime » existe, comme en 0.4.0)."""
    helices = donnees.get("helices", [])
    if not helices or not all(isinstance(helice, dict) and "nom" in helice for helice in helices):
        return ()
    return tuple(str(helice["nom"]) for helice in helices)


def noms_helices_pas_variable(donnees: dict) -> tuple[str, ...]:
    """Noms des hélices à pas variable d'un navire lu ([[helices]] type = "CPP", 0.6.0 ; toujours nommées), dans
    l'ordre du fichier ; () pour un navire à pas fixe."""
    return tuple(str(helice["nom"]) for helice in donnees.get("helices", [])
                 if isinstance(helice, dict) and helice.get("type", HELICE_PAS_FIXE) == HELICE_PAS_VARIABLE
                 and "nom" in helice)


def noms_safrans(donnees: dict) -> tuple[str, ...]:
    """Noms des safrans d'un navire lu ([[safrans]] nom, 0.6.0), dans l'ordre du fichier ; () pour des safrans sans
    nom (barre commune : seule la commande « barre » existe, comme en 0.5.0)."""
    safrans = donnees.get("safrans", [])
    if not safrans or not all(isinstance(safran, dict) and "nom" in safran for safran in safrans):
        return ()
    return tuple(str(safran["nom"]) for safran in safrans)


def ordonnee_safran(donnees: dict, indice: int) -> float:
    """Position transversale (m, > 0 à tribord) du safran `indice` de [[safrans]] d'un navire lu : y_R, à défaut le
    y_P de son hélice (clé helice), à défaut 0 (plan diamétral)."""
    safran = donnees["safrans"][indice]
    if "y_R" in safran:
        return float(safran["y_R"])
    if "helice" in safran:
        return float(donnees["helices"][int(safran["helice"])].get("y_P", 0.0))
    return 0.0


def noms_propulseurs(donnees: dict) -> tuple[str, ...]:
    """Noms des propulseurs latéraux d'un navire lu ([[propulseurs]] nom), dans l'ordre du fichier."""
    return tuple(str(propulseur["nom"]) for propulseur in donnees.get("propulseurs", []))


def _verifier_noms(v: _Verification, section: str, pieces: list[dict], toutes_ou_aucune: str, deja: str) -> None:
    """Noms des [[helices]] ou des [[safrans]] : toutes les pièces nommées, ou aucune ; noms au motif des
    commandes, uniques. `deja` : motif du doublon, où {} est le nom."""
    nommees = ["nom" in piece for piece in pieces]
    if any(nommees) and not all(nommees):
        numero = nommees.index(False) + 1
        raise v.erreur(f"[[{section}]] n° {numero} : clé « nom » absente ; {toutes_ou_aucune}")
    noms: set[str] = set()
    for numero, piece in enumerate(pieces, start=1):
        if "nom" in piece:
            lieu = f"[[{section}]] n° {numero}"
            nom = v.nom_equipement(f"{lieu} nom", piece["nom"])
            if nom in noms:
                raise v.erreur(f"{lieu} : {deja.format(nom)}")
            noms.add(nom)


def _verifier_helices(v: _Verification, section: Any) -> bool:
    """[[helices]] : noms (0.5.0), obligatoires sur toutes les hélices dès qu'il y en a plus d'une, uniques ; y_P exigé
    avec un nom (position publiée aux postes) ; type (0.6.0) et clés publiées d'une hélice à pas variable, toujours
    nommée. Les autres clés sont vérifiées par le module hélices. Rend vrai pour un navire à pas variable (toutes ses
    hélices le sont : pas de navire mixte)."""
    helices = v.liste_tables("[[helices]]", section)
    _verifier_noms(v, "helices", helices, "toutes les hélices sont nommées, ou aucune", "hélice « {} » déjà déclarée")
    if len(helices) > 1 and not all("nom" in helice for helice in helices):
        raise v.erreur(f"[[helices]] : {len(helices)} hélices sans « nom » ; chaque ligne d'arbres doit être nommée "
                       "dès qu'il y en a plus d'une (commande regime_<nom>)")
    types = []
    for numero, helice in enumerate(helices, start=1):
        lieu = f"[[helices]] n° {numero}" + (f" ({helice['nom']})" if "nom" in helice else "")
        if "nom" in helice:
            v.cles(lieu, helice, ("y_P",))
            v.nombre(f"{lieu} y_P", helice["y_P"])
        type_helice = helice.get("type", HELICE_PAS_FIXE)
        if type_helice not in TYPES_HELICE:
            raise v.erreur(f"{lieu} type = {type_helice!r} : {' ou '.join(map(repr, TYPES_HELICE))} attendu")
        types.append(type_helice)
        if type_helice != HELICE_PAS_VARIABLE:
            continue
        if "nom" not in helice:
            raise v.erreur(f"{lieu} : une hélice à pas variable est nommée (clé « nom » : commandes pas_<nom> et "
                           "drapeau_<nom>)")
        v.cles(lieu, helice, _CLES_HELICE_PAS_VARIABLE)
        for cle in _CLES_HELICE_PAS_VARIABLE:
            v.nombre(f"{lieu} {cle}", helice[cle], 0.0, bas_exclu=True)
        if "vitesse_pas_P_D_s" in helice:
            v.nombre(f"{lieu} vitesse_pas_P_D_s", helice["vitesse_pas_P_D_s"], 0.0, bas_exclu=True)
        if "pas_arriere_max" in helice:      # J4 : pas arrière maximal (machine sans mode)
            v.nombre(f"{lieu} pas_arriere_max", helice["pas_arriere_max"], ORDRE_PAS_MIN, 0.0)
    if HELICE_PAS_VARIABLE in types and HELICE_PAS_FIXE in types:
        raise v.erreur("[[helices]] : hélices à pas fixe et à pas variable sur le même navire (non pris en charge)")
    return HELICE_PAS_VARIABLE in types


def _verifier_machine(v: _Verification, section: Any, helices: list[dict], pas_variable: bool) -> None:
    """[machine] (0.6.0) : machine à pas variable si et seulement si les hélices sont à pas variable ; puissance
    maximale par ligne exigée avec le pas variable. Le type lui-même est vérifié par le module machine."""
    v.table("[machine]", section)
    type_machine = section.get("type")
    if pas_variable and type_machine != MACHINE_PAS_VARIABLE:
        raise v.erreur(f"[machine] type = {type_machine!r} : hélices à pas variable "
                       f"(type = \"{HELICE_PAS_VARIABLE}\"), \"{MACHINE_PAS_VARIABLE}\" attendu")
    if type_machine == MACHINE_PAS_VARIABLE:
        if not pas_variable:
            raise v.erreur(f"[machine] type = \"{MACHINE_PAS_VARIABLE}\" : chaque [[helices]] doit être à pas variable "
                           f"(type = \"{HELICE_PAS_VARIABLE}\")" if helices else
                           f"[machine] type = \"{MACHINE_PAS_VARIABLE}\" sans [[helices]]")
        v.cles("[machine]", section, ("puissance_max_kW",))
        v.nombre("[machine] puissance_max_kW", section["puissance_max_kW"], 0.0, bas_exclu=True)


def _verifier_safrans(v: _Verification, section: Any, helices: Any, equivalent: bool) -> None:
    """[[safrans]] (0.6.0) : noms, obligatoires sur tous dès qu'il y en a plusieurs sans [safran_equivalent] (safrans
    séparés, barre_<nom>), uniques ; un safran nommé a une position transversale publiable (y_R, ou le y_P de son
    hélice). Les autres clés sont vérifiées par le module safrans."""
    safrans = v.liste_tables("[[safrans]]", section)
    _verifier_noms(v, "safrans", safrans, "tous les safrans sont nommés, ou aucun", "safran « {} » déjà déclaré")
    if len(safrans) > 1 and not equivalent and not all("nom" in safran for safran in safrans):
        raise v.erreur(f"[[safrans]] : {len(safrans)} safrans séparés sans « nom » ; chaque safran doit être nommé "
                       "(commande barre_<nom>) s'il n'y a pas de [safran_equivalent]")
    for numero, safran in enumerate(safrans, start=1):
        if "nom" not in safran:
            continue
        lieu = f"[[safrans]] n° {numero} ({safran['nom']})"
        if "y_R" in safran:
            v.nombre(f"{lieu} y_R", safran["y_R"])
        elif "helice" in safran:
            indice = v.entier(f"{lieu} helice", safran["helice"], 0)
            if not isinstance(helices, list) or indice >= len(helices) or "y_P" not in helices[indice]:
                raise v.erreur(f"{lieu} helice = {indice} : aucune [[helices]] n° {indice + 1} avec y_P (position du "
                               "safran nommé, à défaut de y_R)")
        else:
            raise v.erreur(f"{lieu} : y_R (ou helice) exigé avec un nom (position publiée aux postes)")


_CLES_ROULIS = ("ddl", "GM", "z_H_sur_d", "z_R_sur_d", "z_T_sur_d", "alpha_z_sur_d", "a", "b_par_deg",
                "J_xx_sur_I_xx")


def _verifier_roulis(v: _Verification, section: Any, masse: dict) -> None:
    """[roulis] (J3) : clés présentes et seules permises, ddl 3 ou 4, grandeurs dans leur domaine."""
    roulis = v.table("[roulis]", section)
    v.cles("[roulis]", roulis, _CLES_ROULIS)
    v.inconnues("[roulis]", roulis, _CLES_ROULIS + ("KM",))
    ddl = v.entier("[roulis] ddl", roulis["ddl"])
    if ddl not in (3, 4):
        raise v.erreur(f"[roulis] ddl = {ddl} : 3 ou 4 attendu")
    v.nombre("[roulis] GM", roulis["GM"], 0.0, bas_exclu=True)
    if "KM" in roulis:
        v.nombre("[roulis] KM", roulis["KM"], 0.0, bas_exclu=True)
    for cle in ("z_H_sur_d", "z_R_sur_d", "z_T_sur_d", "alpha_z_sur_d"):
        v.nombre(f"[roulis] {cle}", roulis[cle], -2.0, 2.0)
    for cle in ("a", "b_par_deg", "J_xx_sur_I_xx"):
        v.nombre(f"[roulis] {cle}", roulis[cle], 0.0)
    if ddl == 4:
        v.cles("[masse] (roulis, ddl = 4)", masse, ("z_G", "k_xx"))
        v.nombre("[masse] k_xx", masse["k_xx"], 0.0, bas_exclu=True)


def _verifier_propulseurs(v: _Verification, section: Any) -> None:
    """[[propulseurs]] (0.5.0) : clés présentes, nom unique, grandeurs dans leur domaine, courbes f(Fn) cohérentes."""
    propulseurs = v.liste_tables("[[propulseurs]]", section)
    noms: set[str] = set()
    for numero, propulseur in enumerate(propulseurs, start=1):
        lieu = f"[[propulseurs]] n° {numero}"
        v.cles(lieu, propulseur, _CLES_PROPULSEUR)
        nom = v.nom_equipement(f"{lieu} nom", propulseur["nom"])
        if nom in noms:
            raise v.erreur(f"{lieu} : propulseur « {nom} » déjà déclaré")
        noms.add(nom)
        lieu = f"{lieu} ({nom})"
        v.nombre(f"{lieu} x_prime", propulseur["x_prime"], -1.0, 1.0)
        for cle in ("D_B", "poussee_max_N", "temps_montee_s"):
            v.nombre(f"{lieu} {cle}", propulseur[cle], 0.0, bas_exclu=True)
        if not any(cle in propulseur for cle in _COURBES_PROPULSEUR):
            continue
        v.cles(lieu, propulseur, _COURBES_PROPULSEUR)
        courbes = {}
        for cle in _COURBES_PROPULSEUR:
            valeurs = propulseur[cle]
            if not isinstance(valeurs, list) or len(valeurs) < 2:
                raise v.erreur(f"{lieu} {cle} : tableau d'au moins deux nombres attendu (lu : {valeurs!r})")
            courbes[cle] = [v.nombre(f"{lieu} {cle}[{indice}]", valeur) for indice, valeur in enumerate(valeurs)]
        longueurs = {cle: len(valeurs) for cle, valeurs in courbes.items()}
        if len(set(longueurs.values())) != 1:
            raise v.erreur(f"{lieu} : courbes Fn, f_X, f_Y, f_N de longueurs différentes {longueurs}")
        fn = courbes["Fn"]
        if fn[0] < 0.0 or any(suivant <= precedent for precedent, suivant in zip(fn, fn[1:])):
            raise v.erreur(f"{lieu} Fn = {fn} : nombres de Froude ≥ 0 strictement croissants attendus")


def _verifier_transmetteur(v: _Verification, section: Any, pas_variable: bool = False,
                           helices: Any = (), machine_dynamique: bool = False) -> None:
    """[transmetteur] : positions de régime strictement croissant, en avant (≥ 0), et régime maximal ; J4 : crans
    arrière (positions_arriere, régime < 0 strictement décroissant) et régime minimal facultatif (≤ 0, au plus le plus
    petit régime des positions). Navire à pas variable (0.6.0) : positions de pas strictement croissant dans [0,
    ORDRE_PAS_MAX], régime ≥ 0 par position ou commun ([transmetteur] regime_tr_min) égal au régime constant de chaque
    ligne ([[helices]] regime_tr_min, déjà vérifié par _verifier_helices : c'est le régime que le transmetteur publie
    aux postes, celui du mode manœuvre), régime maximal facultatif ; J4 : crans arrière en pas < 0 strictement
    décroissant, jusqu'à ORDRE_PAS_MIN (levier d'une machine à modes, `machine_dynamique`) ou au plus grand
    pas_arriere_max des lignes."""
    v.table("[transmetteur]", section)
    regimes_lignes: set[float] = set()
    if pas_variable:
        regimes_lignes = {float(helice["regime_tr_min"]) for helice in helices}
        if len(regimes_lignes) > 1:
            liste = ", ".join(f"{regime:g}" for regime in sorted(regimes_lignes))
            raise v.erreur(f"[[helices]] regime_tr_min différents ({liste} tr/min) : le transmetteur publie un seul "
                           "régime par position (pas de combinateur)")
    v.cles("[transmetteur]", section, ("positions",) if pas_variable else ("positions", "regime_max_tr_min"))
    positions = v.liste_tables("[transmetteur] positions", section["positions"])
    if not positions:
        raise v.erreur("[transmetteur] positions : au moins une position attendue")
    arriere = v.liste_tables("[transmetteur] positions_arriere", section.get("positions_arriere", []))
    # J4 : borne basse des pas des crans arrière.
    if machine_dynamique:
        pas_bas = ORDRE_PAS_MIN
    else:
        pas_bas = max((float(helice.get("pas_arriere_max", 0.0)) for helice in helices), default=0.0)
    commun = None
    if pas_variable and "regime_tr_min" in section:
        commun = v.nombre("[transmetteur] regime_tr_min", section["regime_tr_min"], 0.0)
    identifiants: set[str] = set()
    regimes: list[float] = []
    for liste, en_avant in ((positions, True), (arriere, False)):
        precedent: float | None = None
        for numero, position in enumerate(liste, start=1):
            lieu = f"[transmetteur] {'position' if en_avant else 'position arrière'} n° {numero}"
            exigees = ("position", "libelle") + (("pas",) if pas_variable else ())
            v.cles(lieu, position, exigees + (() if commun is not None else ("regime_tr_min",)))
            identifiant = v.chaine(f"{lieu} position", position["position"])
            if identifiant in identifiants:
                raise v.erreur(f"{lieu} : position « {identifiant} » déjà déclarée")
            identifiants.add(identifiant)
            v.chaine(f"{lieu} libelle", position["libelle"])
            regime = v.nombre(f"{lieu} regime_tr_min", position.get("regime_tr_min", commun))
            regimes.append(regime)
            if pas_variable:
                if regime < 0.0:
                    raise v.erreur(f"{lieu} : régime {regime:g} tr/min négatif ; à pas variable, la marche arrière "
                                   "se fait au pas (pas négatif)")
                if regimes_lignes and regime not in regimes_lignes:
                    raise v.erreur(f"{lieu} : regime_tr_min = {regime:g} tr/min, régime constant des lignes "
                                   f"([[helices]] regime_tr_min = {next(iter(regimes_lignes)):g}) attendu (pas de "
                                   "combinateur : le régime ne varie pas avec la position)")
                if en_avant:
                    pas = v.nombre(f"{lieu} pas", position["pas"], 0.0, ORDRE_PAS_MAX)
                else:
                    pas = v.nombre(f"{lieu} pas", position["pas"], pas_bas, 0.0, haut_exclu=True)
                if precedent is not None and (pas <= precedent if en_avant else pas >= precedent):
                    sens = "croissants" if en_avant else "décroissants"
                    raise v.erreur(f"{lieu} : pas strictement {sens} exigés ({precedent:g} puis {pas:g})")
                precedent = pas
                continue
            if "pas" in position:
                raise v.erreur(f"{lieu} : pas impossible, navire à pas fixe (pas d'hélice de type "
                               f"\"{HELICE_PAS_VARIABLE}\") ; positions en régime seulement")
            if en_avant and regime < 0.0:
                raise v.erreur(f"{lieu} : régime {regime:g} tr/min négatif ; positions en avant seulement (crans "
                               "arrière : positions_arriere)")
            if not en_avant and regime >= 0.0:
                raise v.erreur(f"{lieu} : régime {regime:g} tr/min, négatif attendu (cran arrière)")
            if precedent is not None and (regime <= precedent if en_avant else regime >= precedent):
                sens = "croissants" if en_avant else "décroissants"
                raise v.erreur(f"{lieu} : régimes strictement {sens} exigés ({precedent:g} puis {regime:g} tr/min)")
            precedent = regime
    plus_haut = max(regimes[:len(positions)])
    if "regime_max_tr_min" in section:
        regime_max = v.nombre("[transmetteur] regime_max_tr_min", section["regime_max_tr_min"], 0.0, bas_exclu=True)
        if regime_max < plus_haut:
            raise v.erreur(f"[transmetteur] regime_max_tr_min = {regime_max:g} inférieur au régime de la dernière "
                           f"position ({plus_haut:g} tr/min)")
    if "regime_min_tr_min" in section:     # J4 : marche arrière
        if pas_variable:
            raise v.erreur("[transmetteur] regime_min_tr_min : sans objet à pas variable (marche arrière au pas)")
        v.nombre("[transmetteur] regime_min_tr_min", section["regime_min_tr_min"], None, min(*regimes, 0.0))


# --- Zones ------------------------------------------------------------------------------------------
def cle_ouvrage(ouvrage: dict) -> str:
    """Empreinte d'un ouvrage de la table de zone, par ses points (lat, lon) : le désigne d'une construction à l'autre."""
    return hashlib.sha256(json.dumps(ouvrage["points"], separators=(",", ":")).encode("ascii")).hexdigest()[:16]


def _sans_ouvrages_absents(chemin: Path, ouvrages: list, v) -> list:
    """0.25.0 : ouvrages de l'extrait OpenStreetMap que la scène assemblée d'un port dément (FICHIER_OUVRAGES_SCENE, écrit
    dans le paquet par le projet Monde) : rien ne les dresse dans la scène, ils ne sont donc ni obstacles ni sur les
    cartes."""
    fichier = dossier_paquet(chemin) / FICHIER_OUVRAGES_SCENE
    if not fichier.is_file():
        return ouvrages
    try:
        absents = {o["cle"] for o in json.loads(fichier.read_text(encoding="utf-8"))["absents"]}
    except (OSError, ValueError, KeyError, TypeError) as panne:
        raise v.erreur(f"{fichier} : illisible ({panne})") from panne
    return [o for o in ouvrages if cle_ouvrage(o) not in absents]


def lire_zone(nom_ou_chemin: str | Path) -> dict:
    """Données d'une zone, par son nom (dossier de `monde/`) ou par le chemin de son zone.toml.

    Rend les données complétées : [identite] description ("" par défaut), terres et balises (listes vides).
    """
    chemin = _resoudre(nom_ou_chemin, chemin_zone)
    donnees = _lire_toml(chemin, "zone")
    v = _Verification(chemin)
    v.obligatoires(donnees, _OBLIGATOIRES_ZONE)

    identite = donnees["identite"]
    v.format(identite, FORMAT_ZONE)
    v.chaine("[identite] nom", identite["nom"])
    v.booleen("[identite] synthetique", identite["synthetique"])
    identite["description"] = v.chaine("[identite] description", identite.get("description", ""), vide_permise=True)

    v.latitude("[centre] lat", donnees["centre"]["lat"])
    v.longitude("[centre] lon", donnees["centre"]["lon"])

    emprise = donnees["emprise"]
    for cle in _OBLIGATOIRES_ZONE["emprise"]:
        v.nombre(f"[emprise] {cle}", emprise[cle])
    for axe in ("n", "e"):
        if not emprise[f"{axe}_min"] < emprise[f"{axe}_max"]:
            raise v.erreur(f"[emprise] {axe}_min doit être inférieur à {axe}_max "
                           f"({emprise[f'{axe}_min']!r} ≥ {emprise[f'{axe}_max']!r})")

    eau = donnees["eau"]
    if eau["profondeur"] not in (PROFONDEUR_INFINIE, PROFONDEUR_BATHYMETRIE, PROFONDEUR_GRILLE):
        if isinstance(eau["profondeur"], str):
            raise v.erreur(f"[eau] profondeur = {eau['profondeur']!r} : \"{PROFONDEUR_INFINIE}\", "
                           f"\"{PROFONDEUR_BATHYMETRIE}\", \"{PROFONDEUR_GRILLE}\" ou un nombre (m)")
        v.nombre("[eau] profondeur", eau["profondeur"], 0.0, bas_exclu=True)
    if eau["profondeur"] == PROFONDEUR_BATHYMETRIE:
        if "bathymetrie" not in donnees:
            raise v.erreur(f"[eau] profondeur = \"{PROFONDEUR_BATHYMETRIE}\" sans section [bathymetrie]")
        donnees["bathymetrie"] = _verifier_bathymetrie(v, donnees["bathymetrie"])
    elif "bathymetrie" in donnees:
        raise v.erreur(f"section [bathymetrie] avec [eau] profondeur = {eau['profondeur']!r} : "
                       f"profondeur = \"{PROFONDEUR_BATHYMETRIE}\" attendue")
    v.nombre("[eau] masse_volumique", eau["masse_volumique"], MASSE_VOLUMIQUE_MIN, MASSE_VOLUMIQUE_MAX)

    liste = donnees["attributions"]["liste"]
    if not isinstance(liste, list) or not all(isinstance(mention, str) and mention.strip() for mention in liste):
        raise v.erreur("[attributions] liste doit être une liste de chaînes non vides")

    # J11 : marée fixe, paquet de la zone (éléments et grille de cotes).
    maree = v.table("[maree]", donnees.get("maree", {}))
    maree["hauteur_m"] = v.nombre("[maree] hauteur_m", maree.get("hauteur_m", 0.0), MAREE_MIN, MAREE_MAX)
    maree["reference"] = v.chaine("[maree] reference", maree.get("reference", "ZH"))
    # J12 (0.22.0) : modèle de la marée (MODELES_MAREE) ; synthétique : z0_m, amplitude_m, periode_h, phase_deg.
    modele = maree.setdefault("modele", MAREE_FIXE)
    if modele not in MODELES_MAREE:
        raise v.erreur(f"[maree] modele = {modele!r} : l'un de {list(MODELES_MAREE)} attendu")
    if modele == MAREE_SYNTHETIQUE:
        maree["z0_m"] = v.nombre("[maree] z0_m", maree.get("z0_m", maree["hauteur_m"]), MAREE_MIN, MAREE_MAX)
        maree["amplitude_m"] = v.nombre("[maree] amplitude_m", maree.get("amplitude_m", 0.0), 0.0, 10.0)
        maree["periode_h"] = v.nombre("[maree] periode_h", maree.get("periode_h", PERIODE_M2_H), 1.0, 30.0)
        maree["phase_deg"] = v.nombre("[maree] phase_deg", maree.get("phase_deg", 0.0), -360.0, 360.0)
    for port in v.liste_tables("[[maree.ports]]", maree.get("ports", [])):
        v.cles("[[maree.ports]]", port, ("nom", "lat", "lon"))
    donnees["maree"] = maree
    # J12 : masse volumique de l'eau par points ([[eau.masses_volumiques]] : lat, lon, masse_volumique, source).
    for point in v.liste_tables("[[eau.masses_volumiques]]", eau.get("masses_volumiques", [])):
        v.cles("[[eau.masses_volumiques]]", point, ("lat", "lon", "masse_volumique"))
        v.nombre("[[eau.masses_volumiques]] masse_volumique", point["masse_volumique"], MASSE_VOLUMIQUE_MIN,
                 MASSE_VOLUMIQUE_MAX)
    donnees["carte"] = {}
    if "paquet" in donnees:
        paquet = v.table("[paquet]", donnees["paquet"])
        v.cles("[paquet]", paquet, ("elements",))
        v.chaine("[paquet] elements", paquet["elements"])
        fichier = dossier_paquet(chemin) / paquet["elements"]
        try:
            elements = json.loads(fichier.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise v.erreur(f"paquet de la zone absent ({fichier}) : il est livré avec la zone par le projet Monde") from None
        except (OSError, ValueError) as panne:
            raise v.erreur(f"paquet de la zone illisible ({fichier}) : {panne}") from panne
        if not isinstance(elements, dict):
            raise v.erreur(f"{fichier} : objet JSON attendu")
        for section in SECTIONS_ELEMENTS:
            ajout = elements.get(section, [])
            if not isinstance(ajout, list):
                raise v.erreur(f"{fichier} : {section} doit être une liste")
            donnees[section] = list(donnees.get(section, [])) + ajout
        donnees["ouvrages"] = _sans_ouvrages_absents(chemin, donnees["ouvrages"], v)
        donnees["carte"] = elements.get("carte", {}) if isinstance(elements.get("carte", {}), dict) else {}
        if "bathymetrie" in paquet:
            v.chaine("[paquet] bathymetrie", paquet["bathymetrie"])
        paquet["pas_grille_message"] = v.nombre("[paquet] pas_grille_message", paquet.get("pas_grille_message", 300.0),
                                                0.0, bas_exclu=True)
        isobathes = paquet.get("isobathes", [])
        if not isinstance(isobathes, list) or any(not isinstance(x, (int, float)) or x <= 0 for x in isobathes) \
                or any(b <= a for a, b in zip(isobathes, isobathes[1:])):
            raise v.erreur("[paquet] isobathes : cotes > 0 strictement croissantes attendues")
        paquet["isobathes"] = isobathes
        donnees["paquet"] = paquet
    if eau["profondeur"] == PROFONDEUR_GRILLE and "bathymetrie" not in donnees.get("paquet", {}):
        raise v.erreur(f"[eau] profondeur = \"{PROFONDEUR_GRILLE}\" sans [paquet] bathymetrie")

    donnees["terres"] = v.liste_tables("[[terres]]", donnees.get("terres", []))
    for numero, terre in enumerate(donnees["terres"], start=1):
        _verifier_terre(v, f"[[terres]] n° {numero}", terre)

    donnees["balises"] = v.liste_tables("[[balises]]", donnees.get("balises", []))
    noms: set[str] = set()
    for numero, balise in enumerate(donnees["balises"], start=1):
        lieu = f"[[balises]] n° {numero}"
        v.cles(lieu, balise, ("nom", "genre", "lat", "lon"))
        nom = v.chaine(f"{lieu} nom", balise["nom"])
        if nom in noms:
            raise v.erreur(f"{lieu} : balise « {nom} » déjà déclarée")
        noms.add(nom)
        if balise["genre"] not in GENRES_BALISES:
            raise v.erreur(f"{lieu} ({nom}) : genre {balise['genre']!r} inconnu (genres : {list(GENRES_BALISES)})")
        v.latitude(f"{lieu} ({nom}) lat", balise["lat"])
        v.longitude(f"{lieu} ({nom}) lon", balise["lon"])
        if "feu" in balise:
            _verifier_feu(v, f"{lieu} ({nom}) feu", balise["feu"])
        balise["forme"] = v.chaine(f"{lieu} ({nom}) forme", balise.get("forme", ""), vide_permise=True)
        balise["couleurs"] = v.chaine(f"{lieu} ({nom}) couleurs", balise.get("couleurs", ""), vide_permise=True)
    _verifier_decor(v, donnees, noms)
    return donnees


def _verifier_feu(v: _Verification, lieu: str, feu: Any) -> dict:
    """Table de feu (J12a) vérifiée et complétée : caractere "", phases [], secteurs []."""
    feu = v.table(lieu, feu)
    v.cles(lieu, feu, ("hauteur", "couleur", "portee_milles"))
    v.nombre(f"{lieu} hauteur", feu["hauteur"], 0.0)
    v.nombre(f"{lieu} portee_milles", feu["portee_milles"], 0.0, bas_exclu=True)
    feu["caractere"] = v.chaine(f"{lieu} caractere", feu.get("caractere", ""), vide_permise=True)
    for lieu_couleur, couleur in [(f"{lieu} couleur", feu["couleur"])] + [
            (f"{lieu} secteurs[{i}] couleur", s.get("couleur") if isinstance(s, dict) else None)
            for i, s in enumerate(feu.get("secteurs", []) if isinstance(feu.get("secteurs", []), list) else [])]:
        if couleur not in COULEURS_FEUX:
            raise v.erreur(f"{lieu_couleur} = {couleur!r} : une de {list(COULEURS_FEUX)} attendue")
    phases = feu.get("phases", [])
    if not isinstance(phases, list) or len(phases) % 2:
        raise v.erreur(f"{lieu} phases : liste d'un nombre pair de durées (s) attendue (lumière, obscurité, …)")
    for i, duree in enumerate(phases):
        v.nombre(f"{lieu} phases[{i}]", duree, 0.0, bas_exclu=True)
    feu["phases"] = phases
    secteurs = v.liste_tables(f"{lieu} secteurs", feu.get("secteurs", []))
    for i, secteur in enumerate(secteurs):
        v.cles(f"{lieu} secteurs[{i}]", secteur, ("debut_deg", "fin_deg", "couleur"))
        v.inconnues(f"{lieu} secteurs[{i}]", secteur, ("debut_deg", "fin_deg", "couleur"))
        for cle in ("debut_deg", "fin_deg"):
            v.nombre(f"{lieu} secteurs[{i}] {cle}", secteur[cle], 0.0, 360.0, haut_exclu=True)
    feu["secteurs"] = secteurs
    return feu


def _verifier_points(v: _Verification, lieu: str, points: Any, minimum: int) -> None:
    if not isinstance(points, list) or len(points) < minimum:
        raise v.erreur(f"{lieu} points : au moins {minimum} points [lat, lon] attendus")
    for indice, point in enumerate(points):
        if not isinstance(point, list) or len(point) != 2:
            raise v.erreur(f"{lieu} point {indice} : paire [lat, lon] attendue (lu : {point!r})")
        v.latitude(f"{lieu} point {indice}", point[0])
        v.longitude(f"{lieu} point {indice}", point[1])


def _verifier_decor(v: _Verification, donnees: dict, noms_balises: set[str]) -> None:
    """Sections du décor (J12a) : [[feux]], [[amers]], [[batiments]], [[ouvrages]], [[alignements]]."""
    noms_feux: set[str] = set()
    donnees["feux"] = v.liste_tables("[[feux]]", donnees.get("feux", []))
    for numero, feu in enumerate(donnees["feux"], start=1):
        lieu = f"[[feux]] n° {numero}"
        v.cles(lieu, feu, ("nom", "lat", "lon"))
        nom = v.chaine(f"{lieu} nom", feu["nom"])
        if nom in noms_feux or nom in noms_balises:
            raise v.erreur(f"{lieu} : nom « {nom} » déjà employé (feux et balises)")
        noms_feux.add(nom)
        v.latitude(f"{lieu} ({nom}) lat", feu["lat"])
        v.longitude(f"{lieu} ({nom}) lon", feu["lon"])
        feu["support"] = v.chaine(f"{lieu} ({nom}) support", feu.get("support", "mat"))
        _verifier_feu(v, f"{lieu} ({nom})", feu)
        v.inconnues(lieu, feu, ("nom", "lat", "lon", "support") + _CLES_FEU)
    donnees["amers"] = v.liste_tables("[[amers]]", donnees.get("amers", []))
    for numero, amer in enumerate(donnees["amers"], start=1):
        lieu = f"[[amers]] n° {numero}"
        v.cles(lieu, amer, ("nom", "genre", "lat", "lon", "hauteur"))
        v.inconnues(lieu, amer, ("nom", "genre", "lat", "lon", "base", "hauteur"))
        v.chaine(f"{lieu} nom", amer["nom"])
        v.chaine(f"{lieu} genre", amer["genre"])
        v.latitude(f"{lieu} lat", amer["lat"])
        v.longitude(f"{lieu} lon", amer["lon"])
        amer["base"] = v.nombre(f"{lieu} base", amer.get("base", 0.0), 0.0)
        v.nombre(f"{lieu} hauteur", amer["hauteur"], 0.0, bas_exclu=True)
    for section, minimum, cles in (("batiments", 3, ("nom", "genre", "base", "hauteur", "points")),
                                   ("ouvrages", 2, ("nom", "genre", "base", "hauteur", "largeur", "points")
                                    + _CLES_DEFENSE_PHYSIQUE)):
        donnees[section] = v.liste_tables(f"[[{section}]]", donnees.get(section, []))
        for numero, objet in enumerate(donnees[section], start=1):
            lieu = f"[[{section}]] n° {numero}"
            v.cles(lieu, objet, ("nom", "hauteur", "points") + (("genre", "largeur") if section == "ouvrages" else ()))
            v.inconnues(lieu, objet, cles)
            v.chaine(f"{lieu} nom", objet["nom"], vide_permise=True)
            objet["genre"] = v.chaine(f"{lieu} genre", objet.get("genre", ""), vide_permise=section == "batiments")
            objet["base"] = v.nombre(f"{lieu} base", objet.get("base", 0.0), 0.0)
            v.nombre(f"{lieu} hauteur", objet["hauteur"], 0.0, bas_exclu=True)
            if section == "ouvrages":
                v.nombre(f"{lieu} largeur", objet["largeur"], 0.0, bas_exclu=True)
                # J6a : fiche physique d'une défense (facultative ; défauts ESTIME de physique/contact.py).
                for cle in _CLES_DEFENSE_PHYSIQUE:
                    if cle in objet:
                        if objet["genre"] != "defense":
                            raise v.erreur(f"{lieu} {cle} : réservé aux défenses (genre = \"defense\")")
                        v.nombre(f"{lieu} {cle}", objet[cle], 0.0, bas_exclu=cle != "frottement")
                if "ecrasement_m" in objet and objet["ecrasement_m"] > objet["largeur"]:
                    raise v.erreur(f"{lieu} ecrasement_m = {objet['ecrasement_m']!r} : au plus la largeur "
                                   f"({objet['largeur']!r} m) de la défense")
            _verifier_points(v, lieu, objet["points"], minimum)
    donnees["alignements"] = v.liste_tables("[[alignements]]", donnees.get("alignements", []))
    for numero, alignement in enumerate(donnees["alignements"], start=1):
        lieu = f"[[alignements]] n° {numero}"
        v.cles(lieu, alignement, ("nom", "avant", "arriere"))
        v.inconnues(lieu, alignement, ("nom", "avant", "arriere"))
        v.chaine(f"{lieu} nom", alignement["nom"])
        for cle in ("avant", "arriere"):
            if alignement[cle] not in noms_feux:
                raise v.erreur(f"{lieu} {cle} = {alignement[cle]!r} : nom d'un [[feux]] attendu")
        if alignement["avant"] == alignement["arriere"]:
            raise v.erreur(f"{lieu} : feux avant et arrière confondus")


def _verifier_bathymetrie(v: _Verification, section: Any) -> dict:
    """Section [bathymetrie] (J5) vérifiée et complétée de ses valeurs par défaut."""
    section = v.table("[bathymetrie]", section)
    v.cles("[bathymetrie]", section, ("fond",))
    v.inconnues("[bathymetrie]", section, _CLES_BATHYMETRIE)
    v.nombre("[bathymetrie] fond", section["fond"], 0.0, bas_exclu=True)
    section["pente_cotiere"] = v.nombre("[bathymetrie] pente_cotiere", section.get("pente_cotiere", 0.0), 0.0)
    section["pas_grille_message"] = v.nombre("[bathymetrie] pas_grille_message",
                                             section.get("pas_grille_message", 300.0), 0.0, bas_exclu=True)
    isobathes = section.get("isobathes", [])
    if not isinstance(isobathes, list):
        raise v.erreur("[bathymetrie] isobathes doit être une liste de cotes")
    for indice, cote in enumerate(isobathes):
        v.nombre(f"[bathymetrie] isobathes[{indice}]", cote, 0.0, bas_exclu=True)
    if any(b <= a for a, b in zip(isobathes, isobathes[1:])):
        raise v.erreur("[bathymetrie] isobathes : cotes strictement croissantes attendues")
    section["isobathes"] = isobathes
    noms: set[str] = set()
    section["plateaux"] = v.liste_tables("[[bathymetrie.plateaux]]", section.get("plateaux", []))
    for numero, plateau in enumerate(section["plateaux"], start=1):
        lieu = f"[[bathymetrie.plateaux]] n° {numero}"
        v.cles(lieu, plateau, _CLES_PLATEAU)
        v.inconnues(lieu, plateau, _CLES_PLATEAU)
        nom = v.chaine(f"{lieu} nom", plateau["nom"])
        if nom in noms:
            raise v.erreur(f"{lieu} : nom « {nom} » déjà employé dans [bathymetrie]")
        noms.add(nom)
        v.latitude(f"{lieu} lat", plateau["lat"])
        v.longitude(f"{lieu} lon", plateau["lon"])
        for cle in ("demi_axe", "demi_largeur", "talus"):
            v.nombre(f"{lieu} {cle}", plateau[cle], 0.0, bas_exclu=True)
        v.nombre(f"{lieu} orientation_deg", plateau["orientation_deg"], 0.0, 360.0, haut_exclu=True)
        v.nombre(f"{lieu} cote", plateau["cote"], 0.0, section["fond"])
    section["chenaux"] = v.liste_tables("[[bathymetrie.chenaux]]", section.get("chenaux", []))
    for numero, chenal in enumerate(section["chenaux"], start=1):
        lieu = f"[[bathymetrie.chenaux]] n° {numero}"
        v.cles(lieu, chenal, _CLES_CHENAL)
        v.inconnues(lieu, chenal, _CLES_CHENAL)
        nom = v.chaine(f"{lieu} nom", chenal["nom"])
        if nom in noms:
            raise v.erreur(f"{lieu} : nom « {nom} » déjà employé dans [bathymetrie]")
        noms.add(nom)
        for bout in ("debut", "fin"):
            point = chenal[bout]
            if not isinstance(point, list) or len(point) != 2:
                raise v.erreur(f"{lieu} {bout} : paire [lat, lon] attendue (lu : {point!r})")
            v.latitude(f"{lieu} {bout}", point[0])
            v.longitude(f"{lieu} {bout}", point[1])
        if chenal["debut"] == chenal["fin"]:
            raise v.erreur(f"{lieu} : debut et fin confondus")
        for cle in ("largeur", "cote", "pente_talus"):
            v.nombre(f"{lieu} {cle}", chenal[cle], 0.0, bas_exclu=True)
    return section


def _verifier_terre(v: _Verification, lieu: str, terre: dict) -> None:
    """Polygone de terre : au moins 3 points [lat, lon], sans point répété, d'aire non nulle, simple ; genre et
    altitude (J12a) complétés de leur défaut."""
    v.cles(lieu, terre, ("nom", "points"))
    nom = v.chaine(f"{lieu} nom", terre["nom"])
    lieu = f"{lieu} ({nom})"
    terre["genre"] = v.chaine(f"{lieu} genre", terre.get("genre", ""), vide_permise=True)
    terre["altitude"] = v.nombre(f"{lieu} altitude", terre.get("altitude", ALTITUDE_TERRE_DEFAUT), 0.0)
    points = terre["points"]
    if not isinstance(points, list) or len(points) < 3:
        raise v.erreur(f"{lieu} points : polygone d'au moins 3 points [lat, lon] attendu")
    for indice, point in enumerate(points):
        if not isinstance(point, list) or len(point) != 2:
            raise v.erreur(f"{lieu} point {indice} : paire [lat, lon] attendue (lu : {point!r})")
        v.latitude(f"{lieu} point {indice}", point[0])
        v.longitude(f"{lieu} point {indice}", point[1])
    sommets = np.array(points, dtype=float)
    suivants = np.roll(sommets, -1, axis=0)
    confondus = np.flatnonzero(np.all(sommets == suivants, axis=1))
    if confondus.size:
        indice = int(confondus[0])
        if indice == len(points) - 1:
            raise v.erreur(f"{lieu} : le dernier point répète le premier ; le polygone est fermé implicitement")
        raise v.erreur(f"{lieu} : points {indice} et {indice + 1} confondus")
    etendue = float(np.max(np.ptp(sommets, axis=0)))
    if abs(_aire(sommets)) <= 1e-12 * etendue * etendue:
        raise v.erreur(f"{lieu} : polygone d'aire nulle (points alignés)")
    croisement = _premier_croisement(sommets)
    if croisement is not None:
        raise v.erreur(f"{lieu} : polygone non simple, les côtés {croisement[0]} et {croisement[1]} se coupent")
    # J11 : bassins enclos (anneaux d'au moins 3 points, dans la terre ; contrôlés par le projet Monde, qui les produit).
    trous = terre.get("trous", [])
    if not isinstance(trous, list):
        raise v.erreur(f"{lieu} trous : liste d'anneaux [[lat, lon], ...] attendue")
    for rang, trou in enumerate(trous):
        if not isinstance(trou, list) or len(trou) < 3:
            raise v.erreur(f"{lieu} trou {rang} : au moins 3 points [lat, lon] attendus")
        for indice, point in enumerate(trou):
            if not isinstance(point, list) or len(point) != 2:
                raise v.erreur(f"{lieu} trou {rang} point {indice} : paire [lat, lon] attendue (lu : {point!r})")
            v.latitude(f"{lieu} trou {rang} point {indice}", point[0])
            v.longitude(f"{lieu} trou {rang} point {indice}", point[1])
    terre["trous"] = trous


def _aire(sommets: np.ndarray) -> float:
    """Aire algébrique (formule du lacet), dans les unités des coordonnées.

    Coordonnées rapportées au premier sommet : en degrés, les produits de grandes valeurs voisines (46 × 6)
    noieraient l'aire d'un petit polygone dans les erreurs d'arrondi.
    """
    relatifs = sommets - sommets[0]
    x, y = relatifs[:, 0], relatifs[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def _orientation(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Produit vectoriel (b − a) × (c − a) : > 0 si c est à gauche de a→b, 0 si les trois points sont alignés."""
    return (b[..., 0] - a[..., 0]) * (c[..., 1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (c[..., 0] - a[..., 0])


def _premier_croisement(sommets: np.ndarray) -> tuple[int, int] | None:
    """Premier couple de côtés non adjacents qui se coupent ou se touchent ; None si le polygone est simple.

    Côté i : du sommet i au sommet i + 1 (le dernier rejoint le premier). Test d'orientation exact, contacts et
    recouvrements de côtés alignés compris ; un côté contre tous les suivants à la fois (numpy).
    Les croisements ne dépendent pas de la projection à l'échelle d'une zone : le test se fait en (lat, lon).
    """
    debuts = sommets
    fins = np.roll(sommets, -1, axis=0)
    nombre = len(sommets)
    for i in range(nombre - 2):
        # Côtés non adjacents au côté i : i + 2 … nombre − 1, sauf le dernier quand i = 0 (il rejoint le sommet 0).
        j = np.arange(i + 2, nombre if i > 0 else nombre - 1)
        if j.size == 0:
            continue
        p, q, r, s = debuts[i], fins[i], debuts[j], fins[j]
        o1, o2 = _orientation(p, q, r), _orientation(p, q, s)
        o3, o4 = _orientation(r, s, p), _orientation(r, s, q)
        coupent = (o1 * o2 <= 0.0) & (o3 * o4 <= 0.0)
        alignes = (o1 == 0.0) & (o2 == 0.0)
        recouvrent = np.ones(j.size, dtype=bool)
        for axe in (0, 1):
            recouvrent &= (np.maximum(min(p[axe], q[axe]), np.minimum(r[:, axe], s[:, axe]))
                           <= np.minimum(max(p[axe], q[axe]), np.maximum(r[:, axe], s[:, axe])))
        coupent = np.where(alignes, recouvrent, coupent)
        if np.any(coupent):
            return i, int(j[np.argmax(coupent)])
    return None


# --- Scénarios --------------------------------------------------------------------------------------
def _verifier_zone_environnement(v: _Verification, zone: dict) -> dict:
    """J12 : une zone d'environnement du scénario ([[environnement.zones]], ZONE_ENVIRONNEMENT_CLES) : nom, points
    (polygone simple d'au moins 3 sommets (lat, lon) WGS84) et au moins un réglage."""
    lieu = f"[[environnement.zones]] {zone.get('nom', '?')!r}"
    v.inconnues(lieu, zone, ZONE_ENVIRONNEMENT_CLES)
    v.cles(lieu, zone, ("nom", "points"))
    v.chaine(f"{lieu} nom", zone["nom"])
    points = zone["points"]
    if (not isinstance(points, list) or len(points) < 3 or len(points) > ZONE_POINTS_MAX
            or not all(isinstance(p, list) and len(p) == 2 for p in points)):
        raise v.erreur(f"{lieu} points : de 3 à {ZONE_POINTS_MAX} sommets [lat, lon] attendus")
    for lat, lon in points:
        v.nombre(f"{lieu} lat", lat, -90.0, 90.0)
        v.nombre(f"{lieu} lon", lon, -180.0, 180.0)
    if _premier_croisement(np.array(points, dtype=float)) is not None:
        raise v.erreur(f"{lieu} : polygone non simple (côtés qui se coupent)")
    reglages = [cle for cle in ZONE_ENVIRONNEMENT_CLES if cle not in ("nom", "points", "bordure_m")]
    if not any(cle in zone for cle in reglages):
        raise v.erreur(f"{lieu} : au moins un réglage attendu parmi {reglages}")
    for cle, (bas, haut) in (("vent_noeuds", (0.0, VENT_MAX / NOEUD)), ("courant_noeuds", (0.0, COURANT_MAX / NOEUD)),
                             ("vent_direction_deg", (0.0, 360.0)), ("courant_direction_deg", (0.0, 360.0)),
                             ("visibilite_milles", (VISIBILITE_MIN / 1852.0, VISIBILITE_MAX / 1852.0)),
                             ("rafales", (RAFALES_MIN, RAFALES_MAX)), ("bordure_m", (0.0, 20000.0))):
        if cle in zone:
            zone[cle] = v.nombre(f"{lieu} {cle}", zone[cle], bas, haut)
    for vitesse, direction in (("vent_noeuds", "vent_direction_deg"), ("courant_noeuds", "courant_direction_deg")):
        if (vitesse in zone) != (direction in zone):
            raise v.erreur(f"{lieu} : {vitesse} et {direction} vont ensemble")
    return zone


def lire_scenario(nom_ou_chemin: str | Path) -> dict:
    """Données d'un scénario, par son nom (fichier de `scenarios/` sans extension) ou par son chemin.

    Rend les données complétées : [identite] description (""), [simulation] acceleration (1.0) et pause (false),
    [environnement] (chaque clé à 0.0, section absente comprise), barre_deg (0.0) de chaque navire ; J6a : cabine de
    chaque navire (« Cabine <rang parmi les joués> » pour un navire joué sans cabine, "" pour un navire non joué).
    Nombre de navires joués : zéro ou plus (J6a ; un seul avant). Un navire retiré ou renommé est lu comme son remplaçant
    (`NAVIRES_REMPLACES`) ; `remplacements` porte alors un message par navire, à écrire au journal.
    """
    chemin = _resoudre(nom_ou_chemin, chemin_scenario)
    donnees = _lire_toml(chemin, "scénario")
    v = _Verification(chemin)
    v.inconnues("racine", donnees, ("identite", "simulation", "environnement", "navires"))   # § 10.1 : aucune mission
    v.obligatoires(donnees, _OBLIGATOIRES_SCENARIO)

    identite = donnees["identite"]
    v.format(identite, FORMAT_SCENARIO)
    v.chaine("[identite] nom", identite["nom"])
    identite["description"] = v.chaine("[identite] description", identite.get("description", ""), vide_permise=True)

    simulation = donnees["simulation"]
    v.inconnues("[simulation]", simulation, _CLES_SIMULATION)
    v.chaine("[simulation] zone", simulation["zone"])
    v.entier("[simulation] graine", simulation["graine"], 0)
    simulation["acceleration"] = v.nombre("[simulation] acceleration", simulation.get("acceleration", 1.0),
                                          0.0, bas_exclu=True)
    simulation["pause"] = v.booleen("[simulation] pause", simulation.get("pause", False))
    debut = simulation.get("debut", DEBUT_DEFAUT)
    try:
        lire_date(debut)
    except ValueError as erreur:
        raise v.erreur(f"[simulation] debut = {debut!r} : date ISO 8601 avec fuseau attendue, ex. "
                       f"\"{DEBUT_DEFAUT}\" ({erreur})") from erreur
    simulation["debut"] = debut

    environnement = v.table("[environnement]", donnees.get("environnement", {}))
    v.inconnues("[environnement]", environnement, tuple(_CLES_ENVIRONNEMENT) + ("visibilite_milles", "nuages", "pluie",
                                                                                "maree_m", "rafales", "zones",
                                                                                "portes_forcees", *CLES_MAREE_MONDE))
    if "rafales" in environnement:             # J12 (0.22.0) : facteur de rafale (rafale de 3 s / vent de 10 min)
        environnement["rafales"] = v.nombre("[environnement] rafales", environnement["rafales"], RAFALES_MIN,
                                            RAFALES_MAX)
    zones = []
    for zone in v.liste_tables("[[environnement.zones]]", environnement.get("zones", [])):
        zones.append(_verifier_zone_environnement(v, zone))
    if len({z["nom"] for z in zones}) != len(zones):
        raise v.erreur("[[environnement.zones]] : noms en double")
    environnement.pop("zones", None)
    if zones:
        environnement["zones"] = zones
    for cle, maximum in _CLES_ENVIRONNEMENT.items():
        lieu = f"[environnement] {cle}"
        if maximum is None:
            environnement[cle] = v.nombre(lieu, environnement.get(cle, 0.0), 0.0, 360.0, haut_exclu=True)
        else:
            environnement[cle] = v.nombre(lieu, environnement.get(cle, 0.0), 0.0, maximum)
    environnement["visibilite_milles"] = v.nombre(
        "[environnement] visibilite_milles", environnement.get("visibilite_milles", VISIBILITE_DEFAUT / 1852.0),
        VISIBILITE_MIN / 1852.0, VISIBILITE_MAX / 1852.0)
    for cle in ("nuages", "pluie"):            # 0.15.1 : météo visuelle, gardée seulement si elle est écrite
        if cle in environnement:
            environnement[cle] = v.nombre(f"[environnement] {cle}", environnement[cle], 0.0, 1.0)
    if "maree_m" in environnement:             # 0.19.0 (J11) : marée fixe de l'exercice, gardée si elle est écrite
        environnement["maree_m"] = v.nombre("[environnement] maree_m", environnement["maree_m"], MAREE_MIN, MAREE_MAX)
    if "maree_coefficient" in environnement:   # 0.29.0 : marée d'un monde (port vérifié avec ports.json du monde)
        environnement["maree_coefficient"] = v.nombre("[environnement] maree_coefficient",
                                                      environnement["maree_coefficient"], COEFFICIENT_MIN, COEFFICIENT_MAX)
    if "maree_port" in environnement:
        environnement["maree_port"] = v.chaine("[environnement] maree_port", environnement["maree_port"])
    if "maree_pm_h" in environnement:
        environnement["maree_pm_h"] = v.nombre("[environnement] maree_pm_h", environnement["maree_pm_h"],
                                               -MAREE_PM_MAX_H, MAREE_PM_MAX_H)
    if "maree_pm" in environnement:           # instant de la PM (ETDEL, 16/12/2026) : date et heure
        environnement["maree_pm"] = v.chaine("[environnement] maree_pm", environnement["maree_pm"])
        try:
            lire_date(environnement["maree_pm"])
        except ValueError as panne:
            raise v.erreur(f"[environnement] maree_pm : {panne}") from panne
        if "maree_pm_h" in environnement:
            raise v.erreur("[environnement] : maree_pm ou maree_pm_h, pas les deux")
    if "portes_forcees" in environnement:     # 0.29.0 : portes d'écluse forcées fermées (ids vérifiés au lancement)
        brut = environnement["portes_forcees"]
        if not isinstance(brut, list):
            raise v.erreur("[environnement] portes_forcees : tableau de chaînes attendu")
        environnement["portes_forcees"] = [v.chaine("[environnement] portes_forcees", i) for i in brut]
    donnees["environnement"] = environnement

    if "navires" not in donnees:
        raise v.erreur("aucun navire : section [[navires]] absente")
    navires = v.liste_tables("[[navires]]", donnees["navires"])
    if not navires:
        raise v.erreur("aucun navire : section [[navires]] vide")
    noms: set[str] = set()
    joues: list[str] = []
    for numero, navire in enumerate(navires, start=1):
        lieu = f"[[navires]] n° {numero}"
        v.inconnues(lieu, navire, _CLES_NAVIRE_SCENARIO + _CLES_NAVIRE_SCENARIO_FACULTATIVES)
        v.cles(lieu, navire, _CLES_NAVIRE_SCENARIO)
        nom = v.chaine(f"{lieu} nom", navire["nom"])
        if nom in noms:
            raise v.erreur(f"{lieu} : navire « {nom} » déjà déclaré")
        noms.add(nom)
        lieu = f"{lieu} ({nom})"
        v.chaine(f"{lieu} modele", navire["modele"])
        if navire["modele"] in NAVIRES_REMPLACES:
            ancien, navire["modele"] = navire["modele"], NAVIRES_REMPLACES[navire["modele"]]
            livrees = lire_navire(navire["modele"]).get("apparence", {}).get("livrees", {})
            if navire.get("livree", "") not in ("", LIVREE_HASARD, *livrees):
                navire["livree"] = ""          # livrée nommée partie avec le navire retiré
            donnees.setdefault("remplacements", []).append(
                f"navire « {nom} » : modèle « {ancien} » remplacé par « {navire['modele']} »")
        if v.booleen(f"{lieu} joue", navire["joue"]):
            joues.append(nom)
            # J6a : cabine du navire joué (« Cabine <rang> » par défaut).
            navire["cabine"] = v.chaine(f"{lieu} cabine", navire.get("cabine", f"{PREFIXE_CABINE} {len(joues)}"))
        elif navire.get("cabine", "") != "":
            raise v.erreur(f"{lieu} cabine = {navire['cabine']!r} : seul un navire joué (joue = true) a une cabine")
        else:
            navire["cabine"] = ""
        v.latitude(f"{lieu} lat", navire["lat"])
        v.longitude(f"{lieu} lon", navire["lon"])
        v.nombre(f"{lieu} cap_vrai_deg", navire["cap_vrai_deg"], 0.0, 360.0, haut_exclu=True)
        v.nombre(f"{lieu} vitesse_noeuds", navire["vitesse_noeuds"], 0.0)
        navire["barre_deg"] = v.nombre(f"{lieu} barre_deg", navire.get("barre_deg", 0.0))
        if sum(cle in navire for cle in _CLES_REGIME_SCENARIO) != 1:
            raise v.erreur(f"{lieu} : exactement l'un de regime = \"{REGIME_AUTOPROPULSION}\", regime_tr_min, "
                           "regimes_tr_min ou pas est attendu")
        if "regime" in navire and navire["regime"] != REGIME_AUTOPROPULSION:
            raise v.erreur(f"{lieu} regime = {navire['regime']!r} : seule la valeur \"{REGIME_AUTOPROPULSION}\" "
                           "est permise (sinon regime_tr_min, regimes_tr_min ou pas)")
        if "regime_tr_min" in navire:
            v.nombre(f"{lieu} regime_tr_min", navire["regime_tr_min"])
        if "regimes_tr_min" in navire:
            _verifier_table_de_noms(v, f"{lieu} regimes_tr_min", navire["regimes_tr_min"], None, None)
        if "pas" in navire:
            _verifier_table_de_noms(v, f"{lieu} pas", navire["pas"], ORDRE_PAS_MIN, ORDRE_PAS_MAX)
        if "mode" in navire and navire["mode"] not in MODES_PAS_VARIABLE:
            raise v.erreur(f"{lieu} mode = {navire['mode']!r} : "
                           f"{' ou '.join(f'{chr(34)}{mode}{chr(34)}' for mode in MODES_PAS_VARIABLE)} attendu")

        if "drapeaux" in navire:
            _verifier_drapeaux(v, f"{lieu} drapeaux", navire["drapeaux"])
        if "instruments" in navire:          # 0.16.0 : instruments en service (noms de protocole.INSTRUMENTS)
            instruments = navire["instruments"]
            # 0.31.0 : anciens noms gps, gyro d'un scénario enregistré lus GPS 1 et 2, GYRO 1 et 2.
            if not isinstance(instruments, list) or any(nom not in INSTRUMENTS
                                                        for nom in lire_instruments(instruments)):
                raise v.erreur(f"{lieu} instruments = {instruments!r} : liste de noms parmi "
                               f"{', '.join(INSTRUMENTS)} attendue")
            navire["instruments"] = lire_instruments(instruments)
        if "propulseurs" in navire:
            _verifier_table_de_noms(v, f"{lieu} propulseurs", navire["propulseurs"], -ORDRE_PROPULSEUR_MAX,
                                    ORDRE_PROPULSEUR_MAX, vide_permise=True)
        navire["nom_ais"] = v.chaine(f"{lieu} nom_ais", navire.get("nom_ais", ""), vide_permise=True)
        navire["livree"] = v.chaine(f"{lieu} livree", navire.get("livree", ""), vide_permise=True)       # 0.18.0
        navire["statut"] = v.chaine(f"{lieu} statut", navire.get("statut", ""), vide_permise=True)       # 0.26.0
        if navire["statut"] and (navire["joue"] or navire["statut"] not in STATUTS_TRAFIC):
            raise v.erreur(f"{lieu} statut = {navire['statut']!r} : l'un de {', '.join(STATUTS_TRAFIC)}, pour un "
                           "navire non joué (joue = false), attendu")
        if "route" in navire:
            if navire["joue"]:
                raise v.erreur(f"{lieu} route : seul un navire non joué (joue = false) suit une route")
            _verifier_route(v, f"{lieu} route", navire["route"])
    # J6a : plusieurs navires joués (une cabine chacun), ou aucun ; deux navires ne partagent pas une cabine.
    cabines = [navire["cabine"] for navire in navires if navire["joue"]]
    doubles = sorted({cabine for cabine in cabines if cabines.count(cabine) > 1})
    if doubles:
        raise v.erreur(f"cabine attribuée à plusieurs navires : {', '.join(doubles)}")
    return donnees


def _verifier_route(v: _Verification, lieu: str, route: Any) -> None:
    """0.18.0 : [navires.route] d'un navire non joué : vitesse_noeuds (premier segment), depart_s (facultatif, s
    d'exercice), fin (facultative, FINS_ROUTE), [[navires.route.points]] (1 à ROUTE_POINTS_MAX : lat, lon ;
    vitesse_noeuds, attente_s, rayon_m, barre_deg, statut facultatifs, rayon_m et barre_deg exclusifs). Défauts
    complétés."""
    v.table(lieu, route)
    v.inconnues(lieu, route, _CLES_ROUTE)
    v.cles(lieu, route, ("points", "vitesse_noeuds"))
    v.nombre(f"{lieu} vitesse_noeuds", route["vitesse_noeuds"], 0.0, VITESSE_DEPLACEMENT_MAX / NOEUD)
    if "depart_s" in route:
        v.nombre(f"{lieu} depart_s", route["depart_s"], 0.0)
    route["fin"] = v.chaine(f"{lieu} fin", route.get("fin", FIN_ROUTE_DEFAUT))
    if route["fin"] not in FINS_ROUTE:
        raise v.erreur(f"{lieu} fin = {route['fin']!r} : l'une de {', '.join(FINS_ROUTE)} attendue")
    points = v.liste_tables(f"{lieu} points", route["points"])
    if not 1 <= len(points) <= ROUTE_POINTS_MAX:
        raise v.erreur(f"{lieu} points : de 1 à {ROUTE_POINTS_MAX} points attendus")
    for indice, point in enumerate(points, start=1):
        ici = f"{lieu} point n° {indice}"
        v.inconnues(ici, point, _CLES_POINT_ROUTE)
        v.cles(ici, point, ("lat", "lon"))
        v.latitude(f"{ici} lat", point["lat"])
        v.longitude(f"{ici} lon", point["lon"])
        if "vitesse_noeuds" in point:
            v.nombre(f"{ici} vitesse_noeuds", point["vitesse_noeuds"], 0.0, VITESSE_DEPLACEMENT_MAX / NOEUD)
        if "attente_s" in point:
            v.nombre(f"{ici} attente_s", point["attente_s"], 0.0, ROUTE_ATTENTE_MAX)
        if "rayon_m" in point and "barre_deg" in point:
            raise v.erreur(f"{ici} : rayon_m ou barre_deg, pas les deux")
        if "rayon_m" in point and not v.nombre(f"{ici} rayon_m", point["rayon_m"], 0.0) > 0.0:
            raise v.erreur(f"{ici} rayon_m : nombre > 0 attendu")
        if "barre_deg" in point and not 0.0 < v.nombre(f"{ici} barre_deg", point["barre_deg"], 0.0, 90.0):
            raise v.erreur(f"{ici} barre_deg : nombre > 0 attendu")
        if "statut" in point and point["statut"] not in STATUTS_POINT_ROUTE:          # 0.31.0 : pas « a_quai »
            raise v.erreur(f"{ici} statut = {point['statut']!r} : l'un de {', '.join(STATUTS_POINT_ROUTE)} attendu")


def _verifier_table_de_noms(v: _Verification, lieu: str, table: Any, bas: float | None, haut: float | None,
                            vide_permise: bool = False) -> None:
    """Table { <nom d'hélice ou de propulseur> = nombre } d'un navire du scénario, nombres dans [bas, haut]."""
    v.table(lieu, table)
    if not table and not vide_permise:
        raise v.erreur(f"{lieu} : table vide ; au moins une entrée attendue")
    for nom, valeur in table.items():
        v.nom_equipement(f"{lieu} : clé", nom)
        v.nombre(f"{lieu}.{nom}", valeur, bas, haut)


def _verifier_drapeaux(v: _Verification, lieu: str, table: Any) -> None:
    """drapeaux = { <nom de ligne d'arbres> = true, false, 1 ou 0 } d'un navire du scénario (0.6.0), table vide
    permise."""
    v.table(lieu, table)
    for nom, valeur in table.items():
        v.nom_equipement(f"{lieu} : clé", nom)
        if not (isinstance(valeur, bool) or (isinstance(valeur, (int, float)) and valeur in (0, 1))):
            raise v.erreur(f"{lieu}.{nom} = {valeur!r} : true ou 1 (ligne débrayée, hélice en drapeau), false ou 0 "
                           "(embrayée) attendu")
