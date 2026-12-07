# ETDEL © 2026 — exporteur S-57 : cellules d'une zone, du maître et de ses dérivés à l'exchange set
"""Export S-57 (docs/30_monde.md, § 7.8.3 ; paramètres du § 7.3.5), après les dérivés cartographiques :

    python -m outils.monde_s57.derives --zone essai
    python -m outils.monde_s57.exporteur --zone essai

Sortie : build/enc/ENC_ROOT/<producteur><bande><nom>.000, une cellule par bande d'usage de la fiche ([echelles] :
port, bande 5 ; approche, bande 4, § 7.8.1, étape 11), et CATALOG.031, catalogue de toutes les cellules du dossier.
Une zone sans table [s57] (zone d'essai, hors du monde) a son dossier, build/enc/<zone>/ENC_ROOT. Nom, édition et
date d'édition : table [s57] de la fiche (cellule, cellule_u4, edition, date ; § 7.11.3) ; titre (COMT du DSID),
facultatif : titre, titre_u4, suivis de l'échelle puis de COMMENTAIRE, sinon COMMENTAIRE seul ; à contenu égal, deux
éditions ne diffèrent que par EDTN, UADT et ISDT de l'en-tête (DSID). On ne retouche pas une cellule : on corrige le
maître et on relance les deux commandes.
Approche : même zone à données que le port (la bande 4 couvre les patchs, § 7.3.5 ; la base, qui portera le reste,
n'existe pas encore), par généralisation : RETIRES pour le maître, derives.py pour les fonds et les zones bâties.
Raccords de couverture du dossier : raccords().

Contenu : les objets du maître (attributs S-57 seuls), les dérivés (DEPARE, DEPCNT, SOUNDG) et les méta-objets
M_COVR, M_NSYS et M_QUAL sur la zone à données ; la cellule est le rectangle de méridiens et de parallèles qui
entoure cette zone, sans données hors d'elle (M_COVR, CATCOV 2). Hors champ pour l'instant : MAGVAR, TS_PAD, TS_FEB.
Navigation : un équipement (voyant, feu, signal de brume) est l'esclave de la structure qui le porte (id_support) ;
un réflecteur radar porté par une aide n'est pas un objet mais CONRAD 3 sur sa structure ; un alignement (NAVLNE, les
RECTRC qui la touchent, les structures des feux d'alignement posées sur son tracé) est agrégé par un C_AGGR. Un
attribut obligatoire absent du maître arrête l'export : le maître est à compléter. Un objet du maître hors de la zone
à données (aide admise hors du patch par la fiche de zone) reste dans la cellule, qui s'étend jusqu'à lui ; le bâti
en surface, lui, couvre tout le rectangle d'une zone réelle : seul celui de la zone à données est dans la cellule.
Normes citées : S-57 éd. 3.1 (parties 2 et 3), sa spécification de produit ENC éd. 2.0 (« App. B.1 ») et l'UOC
éd. 4.4.0 (App. B.1, annexe A), lues sur iho.int.
Topologie chaîne-nœud (S-57, partie 2, § 2.2.1.2) construite ici : limites ramenées au millimètre, sommet posé
sur la limite d'un autre objet inséré dans cette limite, puis une arête par tronçon que les mêmes objets empruntent,
entre deux nœuds connectés ; une arête commune n'est écrite qu'une fois. Un objet ponctuel pointe un nœud isolé, ou
le nœud connecté de même position ; les objets d'une même aide à la navigation pointent le même nœud.
Sérialisation : encapsulation ISO/IEC 8211 de Pytheas (pytheas.outils.iso8211), par import. Le pilote S-57 de GDAL
n'écrit que par l'API OGR (pas de liaisons osgeo pour ce Python, CreateLayer refusé par pyogrio) : il sert à relire.
La commande se termine par ses contrôles (§ 7.10.1) et s'arrête à la première anomalie.
"""

import argparse
import collections
import datetime
import itertools
import tomllib
import warnings
import zlib
from pathlib import Path

import numpy as np
import pyogrio
import pyogrio.raw
import rasterio
import shapely
from pytheas.commun.geo import geo_vers_monde, monde_vers_geo
from pytheas.outils import iso8211, lecteur_s57
from pytheas.outils.catalogue_s57 import CODES_ATTRIBUTS, CODES_CLASSES

from maree.evaluation import surface
from outils.chemins import BUILD, CONFIG, MAITRES
from outils.monde_s57 import gabarit
from outils.monde_s57.derives import (BANDE_PORT, GRILLE, GROUPE_1, PRECISION_MNT, TOLERANCE_POSITION, bandes,
                                      couverture, groupe_1_maitre, lire, sortie_derives)

# Producteur fictif (§ 7.3.5, question ouverte 1), hors liste S-62, jamais FR. Vérifié le 10/11/2026 : « XX » et 65000
# sont absents de la liste S-62 du 31/10/2021 (copie lue sur readkong.com, le registre registry.iho.int étant en
# maintenance : XA à XW attribués, plus grand code numérique 44446) et de la table s57agencies.csv de GDAL 3.12
# (65534 : producteur inconnu) ; la liste cumulative des changements de S-62 (iho.int, jusqu'au 09/10/2026) n'ajoute
# aucun code en X ni en Z, mais ne donne pas les codes numériques des entrées nouvelles.
PRODUCTEUR, AGENCE = "XX", 65000
BANDE = BANDE_PORT                          # port (§ 7.3.5)
# Généralisation d'une bande plus petite que le port (§ 7.8.1, étape 11 ; § 7.8.2) : ce que sa cellule ne garde pas
# du maître. Aucune géométrie n'est simplifiée : un objet gardé est à la même position à toutes les bandes (§ 7.10).
# Gardés : groupe 1, trait de côte et ouvrages qui le forment, balisage, feux, brume, alignement, amers et leurs
# stations, épaves et obstructions, ponts. Retirés (ESTIME, choix de généralisation : détail que porte la cellule de
# port) : pontons, ducs-d'Albe et pieux, postes, grues ; le bâti en surface, que remplacent les zones bâties des
# dérivés (BUAARE) ; un ouvrage en eau (épi, passerelle, cale : plus de sa moitié hors des terres) de moins de
# PETIT_OUVRAGE mm de carte dans sa plus grande dimension (ESTIME : 45 m au 1:45 000). Un objet remarquable
# (CONVIS 1) reste. Le SCAMIN est celui du tableau 2.5 de l'UOC à l'échelle de la bande.
RETIRES = ("PONTON_L", "MORFAC_P", "BERTHS_P", "CRANES_P", *gabarit.BATI)
PETIT_OUVRAGE = 1.0
# Aides à la navigation et amers : aucune bande n'en retire (controler).
AIDES = ("BCNCAR", "BCNLAT", "BCNSPP", "BOYCAR", "BOYISD", "BOYLAT", "BOYSAW", "BOYSPP", "FOGSIG", "LIGHTS", "LITFLT",
         "LITVES", "LNDMRK", "NAVLNE", "RADRFL", "RADSTA", "RECTRC", "RTPBCN", "SISTAT", "TOPMAR")
COMF, SOMF = 10_000_000, 10                 # § 7.3.5 ; App. B.1, § 4.4 : 1e-7 degré (1 cm), sondes au décimètre
# § 7.3.5, valeurs confirmées par l'UOC (§ 2.1.1 ; § 2.1.2, tableau 2.1 ; § 2.1.3, tableau 2.2) : WGS 84 ; pleine mer
# moyenne de vive-eau (PM du coefficient 95) ; plus basse mer astronomique (ZH, BM du coefficient 120).
HDAT, VDAT, SDAT = 2, 17, 23
# « NOT FOR NAVIGATION — simulation » (§ 7.3.5) ; le tiret long n'existe pas au niveau lexical 0 (ASCII) de DSID.
COMMENTAIRE = "NOT FOR NAVIGATION - simulation"
# m. ESTIME : un sommet posé par les dérivés sur une limite du maître s'en écarte de deux arrondis au millimètre
# au plus (0,7 mm chacun) ; deux limites distinctes à moins de 2 mm l'une de l'autre sont une erreur de dessin.
ACCROCHAGE = 0.002
# m. ESTIME : entre deux sommets, une droite du Lambert Manche s'écarte de la loxodromie d'une flèche L²/(8ρ), ρ
# rayon du parallèle sur le cône (5 409 km à 49°45' N, _LM_RHO0 de pytheas.commun.geo) : 0,9 mm pour 200 m,
# 0,37 m pour 4 km ; retrouvé par monde_vers_geo au milieu d'un segment Est-Ouest.
PAS_DENSIFICATION = 200.0
# Unités de 1e-7°. ESTIME : en deçà (1,1 m), un pas d'une unité sur chaque axe est un côté court en diagonale, pas
# la bascule d'un arrondi le long d'un côté qui suit un méridien ou un parallèle (_marches).
PAS_MARCHE = 100
# Sommets d'une arête au plus (topologie), au-delà coupée par un nœud connecté : un enregistrement ISO 8211 ne dépasse
# pas 99 999 octets (longueur sur 5 chiffres du guide d'enregistrement, ISO/IEC 8211 ; refusé par iso8211), soit
# 12 499 points SG2D de 8 octets (2 × b24). ESTIME : 2 499 points de marge pour les autres champs de l'enregistrement
# (une centaine d'octets) et les points de densification (un tous les PAS_DENSIFICATION, 500 km d'arête pour 2 500).
POINTS_ARETE = 10_000
# m. ESTIME : un objet du maître hors de la zone à données n'est pas posé sur le bord de la cellule (8 mm de carte).
MARGE_CADRE = 100.0
# Équipements, esclaves de la structure qui les porte (UOC, § 12.1.1 et 12.1.2).
EQUIPEMENTS = ("DAYMAR", "FOGSIG", "LIGHTS", "RADSTA", "RDOSTA", "RETRFL", "RTPBCN", "SISTAT", "SISTAW", "TOPMAR")
# Classes dont les lignes croisent librement les autres limites : en chaîne-nœud deux arêtes peuvent se croiser hors
# d'un nœud, seul le graphe planaire l'interdit (S-57, partie 2, § 2.2.1.2 et 2.2.1.3). Le bâti d'une zone réelle en
# est : ses emprises, d'une autre source que le squelette, croisent les limites des terres et se recouvrent entre
# voisines de quelques décimètres carrés.
LIBRES = ("NAVLNE", "PONTON", "RECTRC", "BUISGL", "SILTNK", "BRIDGE",   # un pont franchit rives et limites
          "BUAARE")                                                     # une zone bâtie s'étend sur plusieurs terres
# Attributs obligatoires des classes du gabarit et des dérivés (App. B.1, § 3.5.2, tableau 3.2) ; « A|B » : au moins
# un des deux. LIGHTS et COLPAT : manquants(). BOYISD, BOYSAW, LITFLT, LITVES et RTPBCN : tableau du § 3.5.2 de
# l'App. B.1 éd. 2.0 (novembre 2000, p. 5 à 7), lu le 26/11/2026 sur la copie de la NOAA
# (https://www.ocsdev.noaa.gov/RNC2.0/S57AppB%20Product%20Spec.pdf), le lien d'iho.int ne servant pas le fichier. TSSLPT (ORIENT, sauf jonction) n'est pas contrôlé. BRIDGE, sur eau
# navigable (UOC, § 4.8.10) : CATBRG ; la hauteur libre (VERCLR d'un pont fixe, VERCCL d'un pont ouvrant), obligatoire
# elle aussi, n'est pas exigée ici : les ponts des ports sont mobiles et se dessinent ouverts, sans hauteur libre
# calculée ni estimée (ordre d'ETDEL du 13/11/2026) ; celle d'un pont fixe n'est dans aucune source ouverte (terre.py
# liste le pont qui n'en a pas).
OBLIGATOIRES = {
    "BCNCAR": ("BCNSHP", "CATCAM", "COLOUR"), "BCNLAT": ("BCNSHP", "CATLAM", "COLOUR"),
    "BCNSPP": ("BCNSHP", "CATSPM", "COLOUR"), "BERTHS": ("OBJNAM",), "BOYCAR": ("BOYSHP", "CATCAM", "COLOUR"),
    "BOYISD": ("BOYSHP", "COLOUR"), "BOYSAW": ("BOYSHP", "COLOUR"), "BRIDGE": ("CATBRG",),
    "BOYLAT": ("BOYSHP", "CATLAM", "COLOUR"), "BOYSPP": ("BOYSHP", "CATSPM", "COLOUR"), "DEPARE": ("DRVAL1", "DRVAL2"),
    "DEPCNT": ("VALDCO",), "DRGARE": ("DRVAL1",), "FOGSIG": ("CATFOG",), "LITFLT": ("COLOUR",), "LITVES": ("COLOUR",), "LNDMRK": ("CATLMK", "CONVIS"),
    "M_COVR": ("CATCOV",), "M_NSYS": ("MARSYS",), "M_QUAL": ("CATZOC",), "MORFAC": ("CATMOR",),
    "NAVLNE": ("CATNAV", "ORIENT"), "OBSTRN": ("VALSOU", "WATLEV"), "RECTRC": ("ORIENT", "TRAFIC", "CATTRK"), "RTPBCN": ("CATRTB",),
    "SBDARE": ("NATSUR|NATQUA",), "SISTAT": ("CATSIT",), "TOPMAR": ("TOPSHP",), "UWTROC": ("VALSOU", "WATLEV"),
    "WRECKS": ("WATLEV", "CATWRK|VALSOU")}
# Valeurs de SCAMIN (UOC, § 2.2.7.1, tableau 2.4) : un pas = la valeur suivante vers les petites échelles.
VALEURS_SCAMIN = (19999999, 9999999, 4999999, 2999999, 1499999, 999999, 699999, 499999, 349999, 259999, 179999,
                  119999, 89999, 59999, 44999, 29999, 21999, 17999, 11999, 7999, 3999, 1999, 999)


def _champ(etiquette: str, nom: str, sous_champs: str, formats: str, tableau: bool = False, type_: str = "mixte"):
    return iso8211.DefinitionChamp(etiquette, nom, tuple(sous_champs.split("!")), formats, repetitif=tableau,
                                   structure="tableau" if tableau else "vecteur", type_donnees=type_)


# Champs d'une cellule (S-57, partie 3, § 7 et annexe A) : mêmes champs, même ordre et mêmes contrôles que le DDR
# du pilote S-57 de GDAL (s57writer.cpp, CreateS57File), champs de contrôle des mises à jour compris.
IDENTIFIANT = "ISO/IEC 8211 Record Identifier"
CONTROLE = "(b11,2b12)"
CHAMPS = [
    iso8211.DefinitionChamp("0001", IDENTIFIANT, (), "(b12)", structure="elementaire", type_donnees="binaire"),
    _champ("DSID", "Data set identification field",
           "RCNM!RCID!EXPP!INTU!DSNM!EDTN!UPDN!UADT!ISDT!STED!PRSP!PSDN!PRED!PROF!AGEN!COMT",
           "(b11,b14,2b11,3A,2A(8),R(4),b11,2A,b11,b12,A)"),
    _champ("DSSI", "Data set structure information field",
           "DSTR!AALL!NALL!NOMR!NOCR!NOGR!NOLR!NOIN!NOCN!NOED!NOFA", "(3b11,8b14)"),
    _champ("DSPM", "Data set parameter field",
           "RCNM!RCID!HDAT!VDAT!SDAT!CSCL!DUNI!HUNI!PUNI!COUN!COMF!SOMF!COMT", "(b11,b14,3b11,b14,4b11,2b14,A)"),
    _champ("VRID", "Vector record identifier field", "RCNM!RCID!RVER!RUIN", "(b11,b14,b12,b11)"),
    _champ("VRPC", "Vector record pointer control field", "VPUI!VPIX!NVPT", CONTROLE),
    _champ("VRPT", "Vector record pointer field", "NAME!ORNT!USAG!TOPI!MASK", "(B(40),4b11)", tableau=True),
    _champ("ATTV", "Vector record attribute field", "ATTL!ATVL", "(b12,A)", tableau=True),
    _champ("SGCC", "Coordinate control field", "CCUI!CCIX!CCNC", CONTROLE),
    _champ("SG2D", "2-D coordinate field", "YCOO!XCOO", "(2b24)", tableau=True, type_="binaire"),
    _champ("SG3D", "3-D coordinate (sounding array) field", "YCOO!XCOO!VE3D", "(3b24)", tableau=True,
           type_="binaire"),
    _champ("FRID", "Feature record identifier field", "RCNM!RCID!PRIM!GRUP!OBJL!RVER!RUIN",
           "(b11,b14,2b11,2b12,b11)"),
    _champ("FOID", "Feature object identifier field", "AGEN!FIDN!FIDS", "(b12,b14,b12)"),
    _champ("ATTF", "Feature record attribute field", "ATTL!ATVL", "(b12,A)", tableau=True),
    _champ("NATF", "Feature record national attribute field", "ATTL!ATVL", "(b12,A)", tableau=True),
    _champ("FFPC", "Feature record to feature object pointer control field", "FFUI!FFIX!NFPT", CONTROLE),
    _champ("FFPT", "Feature record to feature object pointer field", "LNAM!RIND!COMT", "(B(64),b11,A)",
           tableau=True),
    _champ("FSPC", "Feature record to spatial record pointer control field", "FSUI!FSIX!NSPT", CONTROLE),
    _champ("FSPT", "Feature record to spatial record pointer field", "NAME!ORNT!USAG!MASK", "(B(40),3b11)",
           tableau=True),
]
ARBRE = [("0001", "DSID"), ("DSID", "DSSI"), ("0001", "DSPM"), ("0001", "VRID"), ("VRID", "ATTV"), ("VRID", "VRPC"),
         ("VRID", "VRPT"), ("VRID", "SGCC"), ("VRID", "SG2D"), ("VRID", "SG3D"), ("0001", "FRID"), ("FRID", "FOID"),
         ("FRID", "ATTF"), ("FRID", "NATF"), ("FRID", "FFPC"), ("FRID", "FFPT"), ("FRID", "FSPC"), ("FRID", "FSPT")]
# Catalogue de l'exchange set, tout en ASCII (App. B.1, § 6.2).
CHAMPS_CATALOGUE = [
    iso8211.DefinitionChamp("0001", IDENTIFIANT, (), "(I(5))", structure="elementaire", type_donnees="entier"),
    _champ("CATD", "Catalog directory field", "RCNM!RCID!FILE!LFIL!VOLM!IMPL!SLAT!WLON!NLAT!ELON!CRCS!COMT",
           "(A(2),I(10),3A,A(3),4R,2A)"),
]


def _dr(champs_ddr: list, rang, *champs) -> bytes:
    return iso8211.ecrire_dr({c.etiquette: c for c in champs_ddr}, [("0001", next(rang)), *champs])


def _nom(rcnm: int, rcid: int) -> bytes:
    """NAME d'un enregistrement vecteur : RCNM (110 nœud isolé, 120 nœud connecté, 130 arête) et RCID."""
    return bytes([rcnm]) + rcid.to_bytes(4, "little")


def _texte(valeur, type_: str) -> str:
    """Valeur d'attribut S-57, en texte ; un entier à valeurs nulles revient du GeoPackage en réel, et un réel peut y
    être entré en simple précision (15,1 devenu 15,100000381) : sept chiffres significatifs."""
    return str(int(valeur)) if type_ == "int32" else f"{float(valeur):.7g}" if type_ == "float64" else str(valeur)


def pas_scamin(classe: str, a: dict[str, str]) -> int | None:
    """Nombre de pas de SCAMIN d'un objet, None pour un objet toujours affiché : UOC, § 2.2.7.1, tableau 2.5, lignes
    des classes du gabarit et des dérivés. Une classe qui n'y est pas relevée arrête l'export."""
    remarquable = a.get("CONVIS") == "1" or a.get("CONRAD") == "1"
    fonctions = a.get("FUNCTN", "").split(",")
    profond = float(a.get("VALSOU", 0.0)) > 30.0 and a.get("EXPSOU") != "2"
    match classe:
        case ("BCNCAR" | "BCNLAT" | "BCNSPP" | "BOYCAR" | "BOYLAT" | "BOYSAW" | "BOYSPP" | "FOGSIG" | "NAVLNE"
              | "RADRFL" | "RECTRC" | "RTPBCN" | "TOPMAR"):
            return 3
        case "BOYISD" | "LITFLT" | "LITVES":   # UOC 4.4.0, tableau 2.5, p. A.14 et A.17, lu le 26/11/2026
            return 4
        case "PONTON":      # en ligne ; en surface (groupe 1, « NOT SET ») il n'a pas de couche au gabarit
            return None if remarquable else 2
        case "LIGHTS":
            return 4
        case "BERTHS" | "SBDARE" | "SISTAT" | "SOUNDG":
            return 1
        case "RADSTA":
            return 2
        case "BUISGL":
            secondaire = "2" in fonctions or "3" in fonctions or a.get("CONVIS") == "2"
            return 3 if remarquable or "33" in fonctions else 2 if secondaire else 1
        case "DEPCNT":      # laisse de basse mer et isobathe de sécurité par défaut de S-52 : 4 pas
            return 4 if float(a["VALDCO"]) in (0.0, 30.0) else 2
        case "LNDMRK":
            return None if remarquable or "33" in fonctions else 1
        case "MORFAC":
            return None if remarquable else 2
        case "SILTNK" | "CRANES":
            return None if remarquable else 1
        case "BRIDGE":      # sur DEPARE ou DRGARE : seul cas du maître, qui ne porte que les ponts sur l'eau navigable
            return None if remarquable else 4
        case "OBSTRN" | "UWTROC":    # ligne « covered by an area OBSTRN » non reprise : pas d'OBSTRN en surface
            return 4 if profond else None
        case "WRECKS":
            return 3 if (a.get("CATWRK") == "1" or profond) and not remarquable else None
        case ("COALNE" | "SLCONS" | "TSSLPT" | "DEPARE" | "DRGARE" | "LNDARE" | "M_COVR" | "M_NSYS" | "M_QUAL"
              | "C_AGGR"):
            return None     # « NOT SET » au tableau ; jamais de SCAMIN sur le groupe 1 et les méta-objets (§ 2.2.7)
        case "BUAARE":      # ligne du tableau non relevée (étape 11, sans consultation en ligne) : À RELEVER ; d'ici
            return None     # là sans SCAMIN, la zone bâtie est toujours affichée
    raise ValueError(f"{classe} : pas de SCAMIN à relever au tableau 2.5 de l'UOC")


def manquants(classe: str, a: dict[str, str]) -> list[str]:
    """Attributs obligatoires absents d'un objet : OBLIGATOIRES ; feux (même tableau), feux d'obstacle aérien compris :
    terre.py leur donne couleur, caractère et période (arrêté du 23/04/2018), hors détecteurs de brume, que les maîtres n'ont pas ;
    COLPAT dès qu'il y a plusieurs couleurs, sauf pour un feu
    (UOC, § 2.4). ORIENT d'un feu directionnel est présent même vide (UOC, § 12.8.6.5). Un attribut présent et vide
    est une valeur inconnue (S-57, partie 3, § 2.1 ; App. B.1, § 3.5.1) : il est présent (base_balisage, CATSPM)."""
    voulus = list(OBLIGATOIRES.get(classe, ()))
    if classe == "LIGHTS":
        voulus = ["COLOUR", "LITCHR"] + ["SIGPER", "SIGGRP"] * (a.get("LITCHR") != "1")    # 1 : feu fixe
        voulus += ["SECTR1", "SECTR2"] * ("SECTR1" in a or "SECTR2" in a)
        voulus += ["ORIENT"] * bool({"1", "16"} & set(a.get("CATLIT", "").split(",")))
    elif "," in a.get("COLOUR", ""):
        voulus.append("COLPAT")
    return [v for v in voulus if not any(x in a for x in v.split("|"))]


def couches_maitre(maitre: Path) -> list[str]:
    """Couches de classe présentes dans un maître : un maître plus ancien que le gabarit n'a pas les dernières."""
    presentes = set(pyogrio.list_layers(maitre)[:, 0])
    return [couche for couche in gabarit.COUCHES if couche in presentes]


def objets_maitre(maitre: Path, donnees, echelle: int = 0) -> tuple[list[tuple[str, dict]], int]:
    """Objets du maître qui entrent dans la cellule, (couche, objet), et nombre de ceux qui n'y entrent pas : le bâti
    en surface qui sort de la zone à données (gabarit.BATI : il couvre tout le rectangle de la zone, la cellule n'en
    porte que la part du patch). `echelle` : celle d'une bande plus petite que le port, qui ne garde pas RETIRES."""
    tous = [(couche, o) for couche in couches_maitre(maitre) for o in lire(maitre, couche)]
    dedans = donnees.buffer(TOLERANCE_POSITION)
    gardes = [(couche, o) for couche, o in tous if couche not in gabarit.BATI or o["geometry"].covered_by(dedans)]
    laisses = len(tous) - len(gardes)
    if echelle:
        terres = shapely.union_all([o["geometry"] for couche, o in tous if couche == "LNDARE_A"]).buffer(ACCROCHAGE)

        def petit(g) -> bool:
            mesure = shapely.area if g.geom_type == "Polygon" else shapely.length
            return (max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) < PETIT_OUVRAGE * echelle / 1000.0
                    and mesure(shapely.difference(g, terres)) > mesure(g) / 2)

        # Un objet de RETIRES qui porte un équipement reste : aucune bande ne retire l'équipement (AIDES), et il est son
        # esclave (deux ducs-d'Albe à feu à Port 2000, aucun au pilote). Le support d'une balise n'est pas une relation.
        supports = {o.get("id_support") for couche, o in gardes if couche[:6] in (*EQUIPEMENTS, "RADRFL")}
        gardes = [(couche, o) for couche, o in gardes if o.get("CONVIS") == 1 or o["id_monde"] in supports
                  or not (couche in RETIRES or couche[:6] == "SLCONS" and petit(o["geometry"]))]
    return gardes, laisses


def baties_derivees(derives: Path) -> list[dict]:
    """Zones bâties des dérivés d'une bande plus petite que le port ; le port n'en a pas."""
    return lire(derives, "BUAARE_A") if "BUAARE_A" in pyogrio.list_layers(derives)[:, 0] else []


FIDN_RANG = 10_000_000    # § 7.3.7 : FIDN d'une cellule du monde = rang du maître × FIDN_RANG + FIDN de sa table ids


def fidn_maitre(zone: str) -> dict[str, int]:
    """{id_monde: FIDN} de la table ids du maître."""
    return {ligne["id_monde"]: int(ligne["fidn"]) for ligne in lire(MAITRES / zone / "maitre.gpkg", "ids")}


def rassembler(zone: str, donnees, echelle: int, bande: int = BANDE_PORT, rang: int = 0) -> list[dict]:
    """Objets de la cellule sur la zone à données `donnees`, dans l'ordre d'écriture (méta-objets, puis les esclaves
    avant leurs maîtres, puis les collections : App. B.1, § 6.1.1) : classe, prim (1 point, 2 ligne, 3 surface, 255
    sans géométrie), geometrie, attributs {acronyme: texte}, foid, id_monde, id_support (d'un équipement), esclaves,
    pairs (objets qu'agrège une collection). `rang` : rang du maître dans le monde (config/monde.toml), 0 hors du monde ;
    les FIDN de la cellule sont décalés de rang × FIDN_RANG (§ 7.3.7)."""
    maitre, derives = MAITRES / zone / "maitre.gpkg", sortie_derives(zone, bande)
    fidn = {i: rang * FIDN_RANG + n for i, n in fidn_maitre(zone).items()}
    objets = []

    def objet(classe: str, geometrie, attributs: dict, id_monde: str | None = None, **autres) -> None:
        # FOID : FIDN de la table ids et FIDS 1 pour un objet du maître (§ 7.3.7) ; les dérivés et les méta-objets,
        # refaits à chaque export, sont numérotés à part sous FIDS 2.
        foid = (AGENCE, fidn[id_monde], 1) if id_monde else (
            AGENCE, rang * FIDN_RANG + 1 + sum(o["foid"][2] == 2 for o in objets), 2)
        prim = 255 if geometrie is None else {"Point": 1, "MultiPoint": 1, "LineString": 2,
                                              "Polygon": 3}[geometrie.geom_type]
        objets.append({"classe": classe, "prim": prim, "geometrie": geometrie, "attributs": attributs, "foid": foid,
                       "id_monde": id_monde, "id_support": None, "esclaves": [], "pairs": [], **autres})

    # CATCOV 1 : couverte ; MARSYS 1 : AISM région A ; CATZOC 1 : A1, la carte est exacte par construction (§ 7.3.5).
    for classe, attribut in (("M_COVR", "CATCOV"), ("M_NSYS", "MARSYS"), ("M_QUAL", "CATZOC")):
        objet(classe, donnees, {attribut: "1"})
    # Une cellule est un rectangle de méridiens et de parallèles, et M_COVR y dit aussi où il n'y a pas de données
    # (CATCOV 2 ; App. B.1, § 2.2) : entre la zone à données, tracée en Lambert Manche, et le rectangle qui
    # l'entoure. Ce rectangle passe par les sommets extrêmes de la zone, au Sud, à l'Est, au Nord et à l'Ouest, et
    # ses côtés sont densifiés en latitude et longitude (1 minute de latitude = 1 mille = 1 852 m).
    sommets = shapely.get_coordinates(donnees)[:-1]
    lat, lon = monde_vers_geo(*sommets.T)
    sud, est, nord, ouest = lat.argmin(), lon.argmax(), lat.argmax(), lon.argmin()
    # Objets du maître hors de la zone à données (aides que la fiche d'une zone admet hors de son patch) : le
    # rectangle s'étend jusqu'à eux, à MARGE_CADRE près, et ils sont dans une zone sans données. Écart, provisoire,
    # à l'App. B.1 (§ 2.2 : zone « ne contenant pas de données ») et à l'UOC (§ 2.8.1 : rectangle borné aux données).
    gardes, laisses = objets_maitre(maitre, donnees, echelle * (bande != BANDE_PORT))
    if laisses:
        print(f"  bâti hors de la zone à données, laissé hors de la cellule : {laisses} bâtiments et réservoirs")
    dehors = [o for _, o in gardes if not o["geometry"].covered_by(donnees.buffer(TOLERANCE_POSITION))]
    bas, haut, gauche, droite = lat[sud], lat[nord], lon[ouest], lon[est]
    if dehors:
        print("  hors de la zone à données, cellule étendue jusqu'à eux (M_COVR, CATCOV 2) : "
              + ", ".join(o["id_monde"] for o in dehors))
        autour = shapely.buffer([o["geometry"] for o in dehors], MARGE_CADRE)
        lat_d, lon_d = monde_vers_geo(*shapely.get_coordinates(autour).T)
        bas, haut = min(bas, lat_d.min()), max(haut, lat_d.max())
        gauche, droite = min(gauche, lon_d.min()), max(droite, lon_d.max())
    cadre = shapely.get_coordinates(shapely.segmentize(shapely.LinearRing(
        [(gauche, bas), (lon[sud], bas), (droite, bas), (droite, lat[est]),
         (droite, haut), (lon[nord], haut), (gauche, haut), (gauche, lat[ouest])]),
        PAS_DENSIFICATION / (60 * 1852.0)))
    en_plan = np.column_stack(geo_vers_monde(cadre[:, 1], cadre[:, 0]))
    # Un côté qui touche encore la zone passe par son sommet extrême, ce sommet même ; un côté étendu n'en porte
    # aucun (ses deux coordonnées ne sont celles d'aucun sommet de la zone) : le cadre reste un rectangle.
    for k in (sud, est, nord, ouest):
        en_plan[(cadre == (lon[k], lat[k])).all(axis=1)] = sommets[k]
    # Un éclat plus étroit que la tolérance de position n'est pas une zone sans données : côté de la zone qui suit déjà un
    # méridien ou un parallèle (base, § 7.5.1), à quelques millimètres du cadre densifié.
    for vide in shapely.get_parts(shapely.difference(shapely.Polygon(en_plan), donnees, grid_size=GRILLE)):
        if not shapely.is_empty(vide.buffer(-TOLERANCE_POSITION)):
            objet("M_COVR", vide, {"CATCOV": "2"})
    for o in lire(derives, "DEPARE_A"):
        objet("DEPARE", o["geometry"], {a: _texte(o[a], "float64") for a in ("DRVAL1", "DRVAL2")})
    for o in lire(derives, "DEPCNT_L"):
        objet("DEPCNT", o["geometry"], {"VALDCO": _texte(o["VALDCO"], "float64")})
    sondes = lire(derives, "SOUNDG_P")
    if sondes:   # une bande sans sonde (aucun carré de sondes en eau) n'a pas d'objet SOUNDG
        objet("SOUNDG", shapely.MultiPoint([o["geometry"] for o in sondes]), {}, sondes=[o["sonde"] for o in sondes])
    for o in baties_derivees(derives):
        objet("BUAARE", o["geometry"], {})
    for couche, o in gardes:
        types = {c: t for c, t in gabarit.SCHEMA[couche][1].items()
                 if c != "id_monde" and c not in gabarit.CHAMPS_3D and c not in gabarit.CHAMPS_GESTION}
        # id_support d'une marque fixe (l'ouvrage où elle est posée) n'est pas une relation de la cellule.
        objet(couche[:6], o["geometry"], {a: _texte(o[a], t) for a, t in types.items() if o[a] is not None},
              o["id_monde"], id_support=o["id_support"] if couche[:6] in (*EQUIPEMENTS, "RADRFL") else None)

    par_id = {o["id_monde"]: o for o in objets if o["id_monde"]}
    # Réflecteur radar d'une aide à la navigation : pas d'objet, CONRAD 3 sur sa structure (UOC, § 12.1.1 et 12.12).
    for o in [o for o in objets if o["classe"] == "RADRFL" and o["id_support"]]:
        support = par_id[o["id_support"]]
        assert "CONRAD" in gabarit.SCHEMA[f"{support['classe']}_P"][1], f"{o['id_support']} : classe sans CONRAD"
        support["attributs"]["CONRAD"] = "3"
        objets.remove(o)
    # Feu directionnel ou à effet moiré (CATLIT 1, 16) à secteur : ORIENT présent et vide (UOC, § 12.8.6.5, 12.8.6.6).
    for o in objets:
        a = o["attributs"]
        if o["classe"] == "LIGHTS" and {"1", "16"} & set(a.get("CATLIT", "").split(",")) and "SECTR1" in a:
            a.setdefault("ORIENT", "")
    # Aides à la navigation : l'équipement est l'esclave de son support (§ 7.8.3 ; relation portée par le maître :
    # App. B.1, § 3.9).
    for o in objets:
        if o["id_support"]:
            support = par_id[o["id_support"]]
            assert not support["id_support"], f"{o['id_support']} : à la fois maître et esclave (UOC, § 12.1.2)"
            support["esclaves"].append(o)
    # Alignement (UOC, § 10.1.2 et 15) : la NAVLNE, les structures des feux d'alignement ou directionnels (CATLIT 4,
    # 1, 16 : § 12.8.6.4 à 12.8.6.6) posées sur son tracé et les RECTRC qui la touchent, agrégées par un C_AGGR. Le
    # gabarit du maître n'a pas de champ pour cette relation : elle se lit à la géométrie.
    for ligne in [o for o in objets if o["classe"] == "NAVLNE"]:
        aides = [o for o in objets if any(
            e["classe"] == "LIGHTS" and {"1", "4", "16"} & set(e["attributs"].get("CATLIT", "").split(","))
            for e in o["esclaves"]) and o["geometrie"].distance(ligne["geometrie"]) < TOLERANCE_POSITION]
        assert aides, f"{ligne['id_monde']} : aucun feu d'alignement sur son tracé (UOC, § 10.1.1, tableau 10.1)"
        objet("C_AGGR", None, {}, pairs=[ligne, *aides, *(o for o in objets if o["classe"] == "RECTRC" and o[
            "geometrie"].distance(ligne["geometrie"]) < ACCROCHAGE)])

    # SCAMIN : le même pour une structure et ses équipements, puis pour tout un alignement, celui du plus grand
    # nombre de pas, ou aucun dès qu'un des objets n'en a pas (UOC, § 2.2.7.1, notes 3 et 4).
    pas = {id(o): pas_scamin(o["classe"], o["attributs"]) for o in objets}
    for groupe in ([[o, *o["esclaves"]] for o in objets]
                   + [[m for p in o["pairs"] for m in (p, *p["esclaves"])] for o in objets if o["pairs"]]):
        commun = None if None in [pas[id(g)] for g in groupe] else max(pas[id(g)] for g in groupe)
        for g in groupe:
            pas[id(g)] = commun
    for o in objets:
        if pas[id(o)] is not None:
            o["attributs"]["SCAMIN"] = str(VALEURS_SCAMIN[VALEURS_SCAMIN.index(echelle - 1) - pas[id(o)]])
    return sorted(objets, key=lambda o: 0 if o["classe"].startswith("M_") else 3 if o["classe"].startswith("C_")
                  else 1 if o["id_support"] else 2)


def _groupe_1(o: dict) -> bool:
    """Surfaces du groupe 1, qui couvrent sans se chevaucher toute la zone à données (App. B.1, § 3.10.1)."""
    return o["classe"] in GROUPE_1 and o["prim"] == 3


def _millimetres(coordonnees) -> np.ndarray:
    return np.rint(np.asarray(coordonnees, dtype="float64") * 1000.0).astype(np.int64)


def _positions(metres: np.ndarray) -> np.ndarray:
    """(x, y) Lambert Manche → (YCOO, XCOO) : latitude et longitude WGS84 en entiers, multipliées par COMF."""
    lat, lon = monde_vers_geo(metres[:, 0], metres[:, 1])
    return np.rint(np.stack([lat, lon], axis=1) * COMF).astype(np.int64)


def _sur_grille(metres: np.ndarray) -> np.ndarray:
    """Positions (x, y) Lambert Manche arrondies au 1e-7° (la grille des coordonnées S-57), de nouveau en mètres."""
    return np.column_stack(geo_vers_monde(*(_positions(metres).T / COMF)))


def _poser_cotes_sur_grille(metres: np.ndarray, ids: list[int], chaine: list[int], voisines) -> set[frozenset]:
    """Côtés de la limite des données (M_COVR) que la cellule partage avec une cellule voisine (sur plus d'un mètre) et
    que les deux arrondissent aujourd'hui sur des lignes différentes (`voisines` : limites_voisines) : leurs bouts sont
    portés sur la grille S-57 et les sommets que d'autres objets y ont posés (`chaine`, sans les bouts de `ids`) sont
    ramenés sur la droite entre ces bouts, à 2 mm près au plus (ACCROCHAGE). Le bord commun de deux cellules ne dépend
    plus alors que de ses bouts arrondis, et non de millimètres de maître que chaque cellule arrondit pour elle seule.
    Un côté dont les deux arrondis s'accordent déjà garde ses octets. Rend les paires de sommets consécutifs de la
    chaîne sur les côtés posés."""
    rangs, k = [], 0
    for v in ids:    # rang de chaque bout dans la chaîne (le dernier, qui ferme l'anneau, est aussi le premier)
        k = chaine.index(v, k)
        rangs.append(k)
    partagees = set()
    for (a, b), (i, j) in zip(itertools.pairwise(ids), itertools.pairwise(rangs)):
        if voisines is None:
            break
        tampon, arrondi = voisines
        points = shapely.get_coordinates(shapely.segmentize(shapely.linestrings(metres[[a, b]]), PAS_DENSIFICATION))
        dedans = shapely.contains_xy(tampon, points[:, 0], points[:, 1])
        if dedans.sum() < 2 or shapely.distance(shapely.points(_positions(points[dedans])), arrondi).max() < 0.5:
            continue
        metres[[a, b]] = _sur_grille(metres[[a, b]])
        entre = chaine[i + 1:j]
        if entre:
            d = metres[b] - metres[a]
            t = ((metres[entre] - metres[a]) @ d) / (d @ d)
            metres[entre] = metres[a] + t[:, None] * d
        partagees.update(frozenset(c) for c in itertools.pairwise(chaine[i:j + 1]))
    return partagees


def _marches(trace: np.ndarray, metres: np.ndarray, actif: np.ndarray) -> np.ndarray:
    """Trace S-57 (entiers) d'un chemin de la limite, de points `metres` sur sa droite, sur ses côtés `actif` (partagés) :
    un pas d'une unité sur un axe, le long d'un côté long, est posé au croisement exact de la droite avec le
    demi-entier, et non à l'échantillon (tous les PAS_DENSIFICATION) où l'arrondi bascule. Les deux cellules d'un bord
    commun, aux échantillons différents, y posent la même marche (une droite à 0,4 mm d'un méridien bascule d'une
    unité sur des kilomètres)."""
    flottants = np.stack(monde_vers_geo(metres[:, 0], metres[:, 1]), axis=1) * COMF
    sortie = [trace[:1]]
    for k in range(len(trace) - 1):
        r1, r2 = trace[k], trace[k + 1]
        for axe in (0, 1):
            autre = 1 - axe
            if actif[k] and abs(r2[axe] - r1[axe]) == 1 and abs(r2[autre] - r1[autre]) >= PAS_MARCHE:
                f1, f2 = flottants[k], flottants[k + 1]
                t = ((r1[axe] + r2[axe]) / 2 - f1[axe]) / (f2[axe] - f1[axe])
                croisement = int(np.rint(f1[autre] + t * (f2[autre] - f1[autre])))
                marche = np.empty(2, dtype=np.int64)
                marche[autre] = croisement
                marche[axe] = r1[axe]
                sortie.append(marche[None])
                marche = marche.copy()
                marche[axe] = r2[axe]
                sortie.append(marche[None])
        sortie.append(r2[None])
    return np.concatenate(sortie)


def topologie(objets: list[dict], voisines=None) -> tuple[list[np.ndarray], np.ndarray, list[tuple[int, int, np.ndarray]]]:
    """Construit les nœuds et les arêtes, pose dans chaque objet « fspt », ses pointeurs (RCNM, RCID, ORNT, USAG,
    MASK), et rend (nœuds isolés, nœuds connectés, arêtes : nœud de début, nœud de fin, points intermédiaires)."""
    # --- Limites : anneaux des surfaces (extérieur en sens horaire puis intérieurs en sens inverse, la surface à
    # droite : S-57, partie 3, § 4.7.3.1 et 4.7.3.2) et lignes, sommets en millimètres entiers.
    lignes, proprietaires = [], []
    for n, o in enumerate(objets):
        if o["prim"] not in (2, 3):
            continue
        g = shapely.orient_polygons(o["geometrie"], exterior_cw=True) if o["prim"] == 3 else o["geometrie"]
        for ligne in ([g.exterior, *g.interiors] if o["prim"] == 3 else [g]):
            sommets = _millimetres(ligne.coords)
            lignes.append(sommets[np.r_[True, (np.diff(sommets, axis=0) != 0).any(axis=1)]])
            proprietaires.append(n)
            assert len(lignes[-1]) >= (4 if o["prim"] == 3 else 2), f"{o['classe']} {o['foid']} : moins d'un millimètre"
    sommets, inverse = np.unique(np.concatenate(lignes), axis=0, return_inverse=True)
    inverse, metres = inverse.ravel(), sommets / 1000.0

    # --- Tout sommet posé sur le côté d'une autre limite y est inséré.
    arbre, chaines, debut = shapely.STRtree(shapely.points(metres)), [], 0
    for ligne in lignes:
        ids = inverse[debut:debut + len(ligne)]
        debut += len(ligne)
        p = metres[ids]
        cotes = shapely.linestrings(np.stack([p[:-1], p[1:]], axis=1))
        k, s = arbre.query(cotes, predicate="dwithin", distance=ACCROCHAGE)
        d = p[1:] - p[:-1]
        t = ((metres[s] - p[k]) * d[k]).sum(axis=1) / (d[k] ** 2).sum(axis=1)    # abscisse sur le côté, de 0 à 1
        garde = (t > 0.0) & (t < 1.0) & (s != ids[k]) & (s != ids[k + 1])
        k, s, t = k[garde], s[garde], t[garde]
        ordre = np.lexsort((t, k))
        chaines.append(np.insert(ids, k[ordre] + 1, s[ordre]).tolist())

    # --- Limite des données partagée avec une cellule voisine : côtés posés sur la grille S-57 (après la recherche des
    # sommets, faite au millimètre). `origine` : les autres côtés gardent leurs coordonnées.
    origine, partagees, debut = metres.copy(), set(), 0
    for n, ligne, chaine in zip(proprietaires, lignes, chaines):
        if objets[n]["classe"] == "M_COVR" and objets[n]["attributs"].get("CATCOV") == "1":
            partagees |= _poser_cotes_sur_grille(metres, inverse[debut:debut + len(ligne)], chaine, voisines)
        debut += len(ligne)

    # --- Côtés (paires de sommets) : objets qui les empruntent, voisins de chaque sommet.
    usages, voisins = {}, {}
    for n, chaine in zip(proprietaires, chaines):
        for a, b in itertools.pairwise(chaine):
            usages.setdefault((min(a, b), max(a, b)), set()).add(n)
            voisins.setdefault(a, set()).add(b)
            voisins.setdefault(b, set()).add(a)
    cotes = np.array([cote for cote, qui in usages.items() if not all(objets[n]["classe"] in LIBRES for n in qui)])
    assert shapely.is_simple(shapely.multilinestrings(metres[cotes])), "limites qui se croisent hors d'un sommet"

    # --- Nœuds connectés : sommets où les limites se rejoignent ou changent d'objets, et positions d'objets
    # ponctuels. Arêtes : suites de côtés d'un nœud au suivant ; une boucle isolée prend pour nœud un de ses sommets.
    indice = {tuple(s): n for n, s in enumerate(sommets.tolist())}
    points = {id(o): tuple(_millimetres(o["geometrie"].coords[0]).tolist())
              for o in objets if o["prim"] == 1 and "sondes" not in o}
    noeuds = {indice[p] for p in points.values() if p in indice}
    for v, autour in voisins.items():
        if len(autour) != 2 or len({frozenset(usages[min(v, w), max(v, w)]) for w in autour}) != 1:
            noeuds.add(v)
    chemins, de_cote = [], {}

    def suivre(a: int, b: int) -> None:
        chemin = [a, b]
        while b not in noeuds and len(chemin) < POINTS_ARETE:
            a, b = b, next(v for v in voisins[b] if v != a)
            chemin.append(b)
        for a, b in itertools.pairwise(chemin):
            de_cote[a, b], de_cote[b, a] = (len(chemins), 1), (len(chemins), 2)    # (arête, ORNT)
        chemins.append(chemin)
        if chemin[-1] not in noeuds:    # arête trop longue : coupée par un nœud connecté, le reste repart de lui
            noeuds.add(chemin[-1])
            suivre(chemin[-1], next(v for v in voisins[chemin[-1]] if v != chemin[-2]))

    for a in sorted(noeuds):
        for b in sorted(voisins[a]):
            if (a, b) not in de_cote:
                suivre(a, b)
    for a, b in sorted(usages):
        if (a, b) not in de_cote:
            noeuds.add(a)
            suivre(a, b)

    # --- Pointeurs des lignes et des surfaces : arêtes dans l'ordre du parcours (S-57, partie 3, § 4.7.2 et 4.7.3).
    # Surface : USAG 1 contour extérieur, 2 intérieur, MASK 2 tracé ; sur la limite des données (arêtes de M_COVR,
    # CATCOV 1), le monde continue au-delà : USAG 3, tronqué, et MASK 255 (App. B.1, § 3.8). Ligne : sans objet.
    parcours = []
    for chaine in chaines:
        aretes = [de_cote[cote] for cote in itertools.pairwise(chaine)]
        aretes = [a for a, precedente in zip(aretes, [None, *aretes]) if a != precedente]
        parcours.append(aretes[:-1] if len(aretes) > 1 and aretes[0] == aretes[-1] else aretes)
    limite = {arete for n, p in zip(proprietaires, parcours) if objets[n]["attributs"].get("CATCOV") == "1"
              for arete, _ in p}
    for o in objets:
        o["fspt"] = []
    for rang, (n, p) in enumerate(zip(proprietaires, parcours)):
        o = objets[n]
        interieur = o["prim"] == 3 and rang > 0 and proprietaires[rang - 1] == n
        for arete, sens in p:
            tronque = o["prim"] == 3 and arete in limite and o["classe"] != "M_COVR"
            usag, mask = (255, 255) if o["prim"] == 2 else (3, 255) if tronque else (2 if interieur else 1, 2)
            o["fspt"].append((130, arete + 1, sens, usag, mask))

    # --- Groupe 1 sans trou ni chevauchement (§ 7.8.2 ; App. B.1, § 3.10.1) : chaque arête d'une de ses surfaces
    # en borde deux, une de chaque côté, ou une seule sur la limite des données.
    bords = {}
    for o in objets:
        if _groupe_1(o):
            for _, rcid, sens, _, _ in o["fspt"]:
                bords.setdefault(rcid - 1, []).append(sens)
    fautes = [arete for arete, sens in bords.items()
              if not (sens == [1] or sens == [2] if arete in limite else sorted(sens) == [1, 2])]
    assert not fautes and limite <= set(bords), "groupe 1 : trou ou chevauchement" + "".join(
        f" ; arête {a} ({metres[chemins[a][0]][0]:.1f}, {metres[chemins[a][0]][1]:.1f}) côtés {bords[a]} : "
        + ", ".join(f"{o['classe']} {o['attributs'].get('DRVAL1', '')}" for o in objets if _groupe_1(o)
                    and any(rcid - 1 == a for _, rcid, *_ in o["fspt"])) for a in fautes[:6])

    # --- Coordonnées : nœuds, puis arêtes densifiées sur la droite du Lambert Manche avant conversion.
    rcid_noeud = {v: rcid for rcid, v in enumerate(sorted(noeuds), 1)}
    connectes = _positions(metres[sorted(noeuds)])
    assert len(np.unique(connectes, axis=0)) == len(connectes), "deux nœuds connectés à la même position S-57"
    aretes = []
    for chemin in chemins:
        morceaux, actif = [], []
        for u, v in itertools.pairwise(chemin):
            partage = frozenset((u, v)) in partagees
            cote = shapely.get_coordinates(shapely.segmentize(
                shapely.linestrings((metres if partage else origine)[[u, v]]), PAS_DENSIFICATION))
            morceaux.append(cote if not morceaux else cote[1:])
            actif += [partage] * (len(cote) - 1)
        echantillons = np.concatenate(morceaux)
        trace = _positions(echantillons)
        if any(actif):
            trace = _marches(trace, echantillons, np.array(actif))
        trace = trace[np.r_[True, (np.diff(trace, axis=0) != 0).any(axis=1)]]
        assert len(trace) >= (4 if chemin[0] == chemin[-1] else 2), "arête réduite à un point à la précision S-57"
        aretes.append((rcid_noeud[chemin[0]], rcid_noeud[chemin[-1]], trace[1:-1]))

    # --- Objets ponctuels (S-57, partie 3, § 4.7.1) : nœud connecté de même position, sinon nœud isolé, commun
    # aux objets de même position (UOC, § 12.1.2). Les sondes forment le premier nœud isolé, à trois coordonnées.
    isoles, rcid_isole = [], {}
    for o in objets:
        if "sondes" in o:
            xy = shapely.get_coordinates(o["geometrie"])
            isoles.append(np.column_stack([_positions(xy), np.rint(np.array(o["sondes"]) * SOMF).astype(np.int64)]))
            o["fspt"] = [(110, len(isoles), 255, 255, 255)]
    for o in objets:
        if id(o) in points:
            p = points[id(o)]
            if p in indice:
                o["fspt"] = [(120, rcid_noeud[indice[p]], 255, 255, 255)]
            else:
                if p not in rcid_isole:
                    isoles.append(_positions(np.array([p]) / 1000.0))
                    rcid_isole[p] = len(isoles)
                o["fspt"] = [(110, rcid_isole[p], 255, 255, 255)]
    return isoles, connectes, aretes


def ecrire(dsnm: str, edition: int, jour: str, bande: int, echelle: int, objets: list[dict], isoles, connectes,
           aretes, commentaire: str = COMMENTAIRE) -> bytes:
    """Cellule de base : DDR, DSID et DSSI, DSPM, nœuds isolés (sondes d'abord), nœuds connectés, arêtes, objets
    (App. B.1, § 6.1.1 ; valeurs des champs : § 6.3.2). `jour` : date d'édition, AAAAMMJJ.
    Un enregistrement s'arrête à 99 999 octets : topologie coupe les arêtes à POINTS_ARETE sommets.
    shortcut: l'identifiant 0001 (b12) s'arrête à 65 535 enregistrements, iso8211 le refuse au-delà ; à reprendre si une
    cellule de la base y arrive (XX3SEINE, la fenêtre de la baie de Seine, en a environ 1 400)."""
    rang = itertools.count(1)
    meta, collections_ = (sum(o["classe"].startswith(p) for o in objets) for p in ("M_", "C_"))
    # EXPP 1 : nouvelle cellule ; UPDN 0 et UADT = ISDT : aucune mise à jour (§ 7.11.3) ; STED 03.1 ; PRSP 1 et
    # PRED 2.0 : spécification de produit ENC éd. 2.0 ; PROF 1 : profil EN.
    # DSTR 2 : chaîne-nœud ; AALL 1 : attributs en ISO 8859-1 ; NALL 0 : pas d'attributs nationaux.
    # DUNI, HUNI et PUNI 1 : mètres ; COUN 1 : latitude et longitude.
    sortie = [iso8211.ecrire_ddr(CHAMPS, ARBRE),
              _dr(CHAMPS, rang, ("DSID", [10, 1, 1, bande, dsnm, str(edition), "0", jour, jour, "03.1", 1, "", "2.0",
                                          1, AGENCE, commentaire]),
                  ("DSSI", [2, 1, 0, meta, 0, len(objets) - meta - collections_, collections_, len(isoles),
                            len(connectes), len(aretes), 0])),
              _dr(CHAMPS, rang, ("DSPM", [20, 1, HDAT, VDAT, SDAT, echelle, 1, 1, 1, 1, COMF, SOMF, ""]))]
    for rcid, points in enumerate(isoles, 1):
        sortie.append(_dr(CHAMPS, rang, ("VRID", [110, rcid, 1, 1]),
                          ("SG3D" if points.shape[1] == 3 else "SG2D", points.tolist())))
    for rcid, point in enumerate(connectes.tolist(), 1):
        sortie.append(_dr(CHAMPS, rang, ("VRID", [120, rcid, 1, 1]), ("SG2D", [point])))
    for rcid, (debut, fin, points) in enumerate(aretes, 1):    # TOPI 1 : nœud de début, 2 : nœud de fin
        bouts = ("VRPT", [[_nom(120, debut), 255, 255, 1, 255], [_nom(120, fin), 255, 255, 2, 255]])
        sortie.append(_dr(CHAMPS, rang, ("VRID", [130, rcid, 1, 1]), bouts,
                          *([("SG2D", points.tolist())] if len(points) else [])))
    for rcid, o in enumerate(objets, 1):
        champs = [("FRID", [100, rcid, o["prim"], 1 if _groupe_1(o) else 2, CODES_CLASSES[o["classe"]], 1, 1]),
                  ("FOID", list(o["foid"]))]
        if o["attributs"]:
            champs.append(("ATTF", [[CODES_ATTRIBUTS[a], v] for a, v in o["attributs"].items()]))
        if o["esclaves"] or o["pairs"]:    # RIND 2 : l'objet pointé est l'esclave ; 3 : un pair (App. B.1, § 3.9)
            champs.append(("FFPT", [[_lnam(e["foid"]), rind, ""] for rind, lies in ((2, o["esclaves"]), (3, o["pairs"]))
                                    for e in lies]))
        if o["fspt"]:    # une collection n'a pas de géométrie
            champs.append(("FSPT", [[_nom(rcnm, cible), ornt, usag, mask]
                                    for rcnm, cible, ornt, usag, mask in o["fspt"]]))
        sortie.append(_dr(CHAMPS, rang, *champs))
    return b"".join(sortie)


def _lnam(foid: tuple[int, int, int]) -> bytes:
    return foid[0].to_bytes(2, "little") + foid[1].to_bytes(4, "little") + foid[2].to_bytes(2, "little")


def catalogue(racine: Path) -> bytes:
    """CATALOG.031 : le catalogue lui-même, puis chaque cellule de l'exchange set, ses limites et son CRC-32
    (App. B.1, § 5.6.2, 5.9 et 6.2.2 ; le CRC est écrit comme le nombre hexadécimal habituel, à contrôler sur un
    exchange set réel)."""
    rang = itertools.count(1)
    sortie = [iso8211.ecrire_ddr(CHAMPS_CATALOGUE, [("0001", "CATD")]),
              _dr(CHAMPS_CATALOGUE, rang, ("CATD", ["CD", 1, "CATALOG.031", "", "V01X01", "ASC", "", "", "", "", "",
                                                    "Exchange Set Catalog file"]))]
    for rcid, chemin in enumerate(sorted(racine.glob("*.000")), 2):
        sud, ouest, nord, est = lecteur_s57.lire(chemin).emprise()
        sortie.append(_dr(CHAMPS_CATALOGUE, rang, ("CATD", [
            "CD", rcid, chemin.name, "", "V01X01", "BIN", f"{sud:.7f}", f"{ouest:.7f}", f"{nord:.7f}", f"{est:.7f}",
            f"{zlib.crc32(chemin.read_bytes()):08X}", COMMENTAIRE])))
    return b"".join(sortie)


def controler(zone: str, chemin: Path, zh: float | None, donnees, echelle: int = 0, bande: int = BANDE_PORT,
              rang: int = 0) -> None:
    """Relit la cellule écrite, par GDAL et par le lecteur de Pytheas, la compare au maître (ses objets de la zone à
    données `donnees` gardés à cette bande, objets_maitre) et à ses dérivés relus de leur côté, et arrête à la
    première anomalie."""
    def ok(condition, libelle: str) -> None:
        if not condition:
            raise AssertionError(libelle)
        print("  ok :", libelle)

    maitre, derives = MAITRES / zone / "maitre.gpkg", sortie_derives(zone, bande)
    du_maitre = [{**o, "classe": couche[:6]}
                 for couche, o in objets_maitre(maitre, donnees, echelle * (bande != BANDE_PORT))[0]]
    aides = [o["id_monde"] for couche, o in objets_maitre(maitre, donnees)[0]
             if couche[:6] in AIDES and not (couche[:6] == "RADRFL" and o["id_support"])]
    # Un réflecteur radar porté par une aide n'est pas un objet de la cellule (rassembler).
    reflecteurs = [o for o in du_maitre if o["classe"] == "RADRFL" and o["id_support"]]
    du_maitre = [o for o in du_maitre if not (o["classe"] == "RADRFL" and o["id_support"])]
    foid = {i: (AGENCE, rang * FIDN_RANG + n, 1) for i, n in fidn_maitre(zone).items()}
    id_monde = {f: i for i, f in foid.items()}
    attendu = collections.Counter([o["classe"] for o in du_maitre] + ["SOUNDG"] * bool(lire(derives, "SOUNDG_P")) + ["M_NSYS", "M_QUAL"]
                                  + ["DEPARE"] * len(lire(derives, "DEPARE_A"))
                                  + ["DEPCNT"] * len(lire(derives, "DEPCNT_L"))
                                  + ["BUAARE"] * len(baties_derivees(derives))
                                  + ["C_AGGR"] * sum(o["classe"] == "NAVLNE" for o in du_maitre))

    # --- GDAL : une erreur est une exception ; les avertissements (assemblage d'une surface manqué…) sont relevés.
    # lnam_gdal : objets pointés par chaque objet et leur RIND (2 esclave, 3 pair).
    par_gdal, compte_gdal, lnam_gdal = {}, {}, {}
    with warnings.catch_warnings(record=True) as avertissements:
        warnings.simplefilter("always")
        # Surface à plus de 100 parties (une zone de profondeur très trouée) : avertissement de lenteur de GDAL, pas
        # d'erreur de géométrie ; l'assemblage et la validité sont contrôlés juste après.
        warnings.filterwarnings("ignore", message="organizePolygons")
        for classe, _ in pyogrio.list_layers(chemin):
            if classe != "DSID":
                meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=classe, RETURN_LINKAGES="ON", LNAM_REFS="ON")
                colonnes = dict(zip(meta["fields"], valeurs))
                compte_gdal[classe] = len(colonnes["LNAM"])
                if wkb is not None:    # une collection n'a pas de géométrie
                    par_gdal[classe] = shapely.from_wkb(wkb)
                if classe == "M_COVR":
                    catcov = colonnes["CATCOV"]
                lnam_gdal.update(zip(colonnes["LNAM"], zip(colonnes["LNAM_REFS"], colonnes["FFPT_RIND"])))
    ok(not avertissements, "GDAL relit la cellule sans erreur ni avertissement"
       + "".join(f" ; {a.message}" for a in avertissements))
    m_covr = par_gdal.pop("M_COVR")
    del compte_gdal["M_COVR"]
    ok(compte_gdal == attendu
       and all(shapely.is_valid(g).all() and not shapely.is_empty(g).any() for g in [m_covr, *par_gdal.values()]),
       f"GDAL : {attendu.total()} objets de {len(attendu)} classes et {len(m_covr)} M_COVR, géométries assemblées "
       "et valides")
    # --- M_COVR (App. B.1, § 2.2) : la cellule est un rectangle de méridiens et de parallèles, que la zone à données
    # (CATCOV 1) et les zones sans données (CATCOV 2) couvrent sans trou ni recouvrement, à une unité de coordonnée
    # (1e-7 degré) près le long du contour : l'union remplit son rectangle englobant, la somme des surfaces est celle
    # de l'union, et tout sommet du contour est sur un des quatre côtés. À l'appui, les aires en Lambert Manche.
    cadre, vers_plan = shapely.union_all(m_covr), lambda p: np.column_stack(geo_vers_monde(p[:, 1], p[:, 0]))
    tour = cadre.envelope.length / COMF
    hors_cotes = shapely.distance(shapely.points(shapely.get_coordinates(cadre)), cadre.envelope.exterior).max()
    aires = shapely.area(shapely.transform(m_covr, vers_plan)) / 1e4
    ouest, sud, est, nord = cadre.bounds
    ok(cadre.envelope.area - cadre.area <= tour and shapely.area(m_covr).sum() - cadre.area <= tour
       and hors_cotes < 1.5 / COMF,
       f"M_COVR : la cellule est un rectangle à quatre côtés droits, de {sud:.7f}° à {nord:.7f}° de latitude et de "
       f"{ouest:.7f}° à {est:.7f}° de longitude ; la zone à données ({aires[catcov == 1].sum():.2f} ha) et "
       f"{(catcov == 2).sum()} zones sans données ({aires[catcov == 2].sum():.2f} ha) le couvrent sans trou ni "
       f"recouvrement, à une unité de coordonnée près : {aires.sum():.2f} ha pour un rectangle de "
       f"{shapely.transform(shapely.segmentize(cadre.envelope, 1e-3), vers_plan).area / 1e4:.2f} ha")

    # --- Lecteur de Pytheas.
    cellule = lecteur_s57.lire(chemin)
    relus = cellule.par_identifiant()
    compte = cellule.compter()
    ok(not cellule.avertissements and len(relus) == len(cellule.objets) and compte.pop("M_COVR") == len(m_covr)
       and compte == attendu and [o.attribut("CATCOV") for o in cellule.objets].count("1") == 1,
       f"lecteur de Pytheas : {len(relus)} objets, FOID tous distincts, une seule zone à données, aucun avertissement")

    def relu_en_lambert(o) -> shapely.Geometry:
        suites = [o.points] if o.primitive == 1 else o.lignes if o.primitive == 2 else [[*a, a[0]] for a in o.anneaux]
        en_plan = [np.column_stack(geo_vers_monde(*np.array(s)[:, :2].T)) for s in suites]
        return shapely.MultiPoint(en_plan[0]) if o.primitive == 1 else shapely.MultiLineString(en_plan)

    # --- Chaque objet du maître retrouvé par son FOID (table ids), dans sa classe et à sa position : écart de
    # Hausdorff entre la géométrie du maître (le contour d'une surface) et celle relue, ramenée au Lambert Manche.
    ok(all(foid[o["id_monde"]] in relus and relus[foid[o["id_monde"]]].classe == o["classe"] for o in du_maitre),
       f"{len(du_maitre)} objets du maître retrouvés par leur FOID, chacun dans sa classe")
    ecart = max((shapely.hausdorff_distance(o["geometry"].boundary if o["geometry"].geom_type == "Polygon"
                                            else o["geometry"], relu_en_lambert(relus[foid[o["id_monde"]]]))
                 for o in du_maitre), default=0.0)    # maître sans objet (fenêtre du large) : aucun écart
    ok(ecart < TOLERANCE_POSITION, f"écart de position maître ↔ cellule : {ecart * 1000:.1f} mm au plus "
                                   f"(tolérance {TOLERANCE_POSITION * 100:.0f} cm)")
    ok(all(foid[i] in relus for i in aides),
       f"{len(aides)} aides à la navigation et amers du maître, tous dans la cellule ({', '.join(AIDES)})")

    # --- Attributs S-57 du maître (catégorie des ouvrages, DRVAL1 des fonds dragués…) : relus tels quels.
    types = {couche[:6]: {c: t for c, t in gabarit.SCHEMA[couche][1].items()
                          if c != "id_monde" and c not in gabarit.CHAMPS_3D and c not in gabarit.CHAMPS_GESTION}
             for couche in gabarit.COUCHES}
    attributs = [(relus[foid[o["id_monde"]]].attributs.get(a), _texte(o[a], t), o["id_monde"], a)
                 for o in du_maitre for a, t in types[o["classe"]].items() if o[a] is not None]
    faux = [f"{i} {a} : {relu} au lieu de {attendu_}" for relu, attendu_, i, a in attributs if relu != attendu_]
    ok(not faux, f"{len(attributs)} attributs du maître relus à l'identique"
                 f" ({', '.join(sorted({a for *_, a in attributs}))})" + " ; ".join(faux[:5]))

    # --- Relations maître-esclave : celles du maître (id_support d'un équipement), ni plus ni moins, RIND 2, et le
    # même SCAMIN de part et d'autre (UOC, § 2.2.7.1, note 3).
    def selon_gdal(objet, rind: int) -> bool:
        """GDAL lit de l'objet les mêmes pointeurs que le lecteur de Pytheas, tous de ce RIND."""
        refs, rinds = ([] if v is None else list(v) for v in lnam_gdal[_lnam_gdal(objet.identifiant)])
        return sorted(refs) == sorted(map(_lnam_gdal, objet.lies)) and set(rinds) <= {rind}

    liens = sorted((foid[o["id_support"]], foid[o["id_monde"]]) for o in du_maitre
                   if o["id_support"] and o["classe"] in EQUIPEMENTS)
    geo = [o for o in relus.values() if o.classe != "C_AGGR"]
    ok(liens == sorted((o.identifiant, esclave) for o in geo for esclave in o.lies)
       and all(selon_gdal(o, 2) for o in geo)
       and all(relus[a].attribut("SCAMIN") == relus[b].attribut("SCAMIN") for a, b in liens),
       f"{len(liens)} relations maître-esclave relues par GDAL et par le lecteur de Pytheas, même SCAMIN des deux "
       "côtés")
    ok(all(relus[foid[o["id_support"]]].attribut("CONRAD") == "3" and foid[o["id_monde"]] not in relus
           for o in reflecteurs),
       f"{len(reflecteurs)} réflecteurs radar du maître : CONRAD 3 sur la structure, pas d'objet")
    # --- Alignements : un C_AGGR par NAVLNE du maître, pairs (RIND 3) au même SCAMIN (UOC, § 2.2.7.1, note 4).
    for o in relus.values():
        if o.classe == "C_AGGR":
            pairs = [relus[p] for p in o.lies]
            ok([p.classe for p in pairs].count("NAVLNE") == 1 and selon_gdal(o, 3)
               and len({p.attribut("SCAMIN") for p in pairs}) == 1,
               "alignement relu par GDAL et par le lecteur de Pytheas, même SCAMIN partout : "
               + ", ".join(id_monde[p] for p in o.lies))
    # --- Attributs obligatoires et interdits : un défaut arrête l'export, le maître est à compléter.
    defauts = [f"{id_monde.get(o.identifiant, o.classe)} sans {m}" for o in relus.values()
               for m in manquants(o.classe, o.attributs)]
    defauts += [f"{id_monde[b]} avec HEIGHT, interdit à un feu flottant (UOC, § 12.8.1)" for a, b in liens
                if relus[a].classe[:3] in ("BOY", "LIT") and relus[b].classe == "LIGHTS" and relus[b].attribut("HEIGHT")]
    ok(not defauts, "aucun attribut obligatoire absent ni interdit (App. B.1, § 3.5.2 ; UOC, § 12.8.1)"
       + "".join(f" ; À CORRIGER AU MAÎTRE : {d}" for d in defauts))

    # --- Fonds : la carte relue jamais plus profonde que le MNT, en chaque centre de maille, sonde et VALSOU.
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as fichier:
        pas, gauche, haut = fichier.res[0], fichier.bounds.left, fichier.bounds.top
        x, y = np.meshgrid(gauche + pas * (np.arange(fichier.width) + 0.5),
                           haut - pas * (np.arange(fichier.height) + 0.5))
        # zh None : zone sans [niveaux] (base), ZH du lieu en chaque maille, comme derives.deriver.
        profondeur = (surface("ZH", x, y) if zh is None else zh) - fichier.read(1).astype("float64")

        def fond(latitude: float, longitude: float) -> float:
            return profondeur[fichier.index(*geo_vers_monde(latitude, longitude))]

        testes = 0
        for o in relus.values():
            if o.classe in ("DEPARE", "DRGARE"):
                # Surface relue, rentrée d'une unité de coordonnée (1e-7 degré, 11 mm en latitude), à laquelle les
                # sommets sont arrondis : un centre de maille plus près de la limite n'est d'aucun côté. Rentrée de
                # 5 cm, elle laissait hors contrôle tout centre à moins de 5 cm d'une limite.
                dedans = shapely.contains_xy(_surface(o).buffer(-60 * 1852.0 / COMF), x, y)
                testes += dedans.sum()
                if dedans.any() and profondeur[dedans].min() < o.nombre("DRVAL1") - PRECISION_MNT:
                    raise AssertionError(f"{o.classe} {o.identifiant} : DRVAL1 {o.nombre('DRVAL1')} m plus profond "
                                         f"que le MNT ({profondeur[dedans].min():.2f} m)")
            elif o.classe == "SOUNDG" or o.nombre("VALSOU") is not None:
                for p in o.points:
                    testes += 1
                    sonde = p[2] if o.classe == "SOUNDG" else o.nombre("VALSOU")
                    if sonde > fond(p[0], p[1]):
                        raise AssertionError(f"{o.classe} {o.identifiant} : {sonde} m plus profond que le MNT "
                                             f"({fond(p[0], p[1]):.2f} m)")
    ok(testes, f"carte jamais plus profonde que le MNT en {testes} points : centres de mailles sous DEPARE et "
               "DRGARE, sondes, VALSOU")


def _lnam_gdal(foid: tuple[int, int, int]) -> str:
    """LNAM tel que GDAL l'écrit : AGEN, FIDN et FIDS en hexadécimal."""
    return f"{foid[0]:04X}{foid[1]:08X}{foid[2]:04X}"


def _surface(o) -> shapely.Polygon:
    """Surface d'un objet relu par le lecteur de Pytheas, ramenée au Lambert Manche (le premier anneau est
    l'extérieur ; USAG 2 : intérieur)."""
    anneaux = [np.column_stack(geo_vers_monde(*np.array(a).T)) for a in o.anneaux]
    return shapely.Polygon(anneaux[0], [a for a, usage in zip(anneaux, o.usages) if usage == 2])


def dossier(zone: str, fiche: dict) -> Path:
    """Dossier des cellules d'une zone : l'exchange set du monde ; une zone sans table [s57] (zone d'essai, fictive
    et hors de la région) a le sien, pour ne pas entrer au catalogue du monde."""
    return BUILD / "enc" / ("ENC_ROOT" if "s57" in fiche else f"{zone}/ENC_ROOT")


def nom_cellule(zone: str, fiche: dict, bande: int = BANDE_PORT) -> str:
    """Nom de la cellule d'une zone à une bande (§ 7.3.5) : les 5 caractères viennent de la table [s57] de la fiche,
    `cellule_u<bande>` ou à défaut `cellule`, sinon du nom de la zone."""
    s57 = fiche.get("s57", {})
    dsnm = f"{PRODUCTEUR}{bande}{s57.get(f'cellule_u{bande}', s57.get('cellule', zone.upper()))}.000"
    assert len(dsnm) == 12 and dsnm[:8].isalnum() and dsnm.isascii() and dsnm == dsnm.upper(), (
        f"{dsnm} : 8 caractères, chiffres et majuscules (App. B.1, § 5.6.3)")
    return dsnm


def raccords(racine: Path) -> None:
    """Raccords de couverture des cellules d'un dossier (§ 7.8.1, étape 11 ; App. B.1, § 2.2 : les données de deux
    cellules de même bande ne se recouvrent pas), sur les zones à données relues (M_COVR, CATCOV 1) : aucun
    recouvrement dans une bande ; aucun trou sous une cellule, que la bande plus petite suivante couvre en entier.
    Tolérance : une unité de coordonnée (1e-7 degré, 11 mm) le long du contour, chaque cellule arrondissant à cette
    unité les sommets que ses propres objets posent sur la limite."""
    zones = collections.defaultdict(dict)    # {bande: {cellule: zone à données en Lambert Manche}}
    for chemin in sorted(racine.glob("*.000")):
        cellule = lecteur_s57.lire(chemin)
        zones[cellule.usage][chemin.name] = shapely.union_all(
            [_surface(o) for o in cellule.objets if o.classe == "M_COVR" and o.attribut("CATCOV") == "1"])
    unite = 60 * 1852.0 / COMF    # m
    for bande, cellules in sorted(zones.items(), reverse=True):
        for (a, za), (b, zb) in itertools.combinations(cellules.items(), 2):
            assert shapely.intersection(za, zb).area < za.length * unite, f"{a} et {b}, de même bande, se recouvrent"
        dessous = max((k for k in zones if k < bande), default=None)
        if dessous:
            couvert = shapely.union_all(list(zones[dessous].values()))
            for nom, zone in cellules.items():
                trou, plus = shapely.difference(zone, couvert).area, shapely.difference(couvert, zone).area
                assert trou < zone.length * unite, f"{nom} : {trou:.0f} m² hors de la bande {dessous}"
                print(f"  ok : raccord : la zone à données de {nom} ({zone.area / 1e4:.2f} ha, {zone.length:.0f} m de "
                      f"contour) est couverte par {', '.join(zones[dessous])} (bande {dessous}) : {trou:.1f} m² hors "
                      f"d'elle, pour {zone.length * unite:.0f} m² de tolérance ; {plus:.1f} m² de la bande {dessous} "
                      "au-delà")
    print("  ok : raccord : " + " ; ".join(f"bande {k} : {', '.join(c)}" for k, c in sorted(zones.items()))
          + " ; aucun recouvrement de données dans une même bande")


def limites_voisines(zone: str, bande: int):
    """(tampon de 5 cm, limites arrondies) des zones du monde (config/monde.toml) qui ont une cellule à cette bande et
    dont le contour touche celui de `zone`, ou None. Tampon (ESTIME : les contours des fiches sont au centimètre) :
    où un côté est partagé. Limites arrondies : leurs zones à données (`couverture`) densifiées et arrondies au 1e-7°
    comme `topologie` le fait aujourd'hui, en (YCOO, XCOO)."""
    fiches = {nom: tomllib.loads((CONFIG / "zones" / f"{nom}.toml").read_text(encoding="utf-8"))
              for nom in tomllib.loads((CONFIG / "monde.toml").read_text(encoding="utf-8"))["maitres"]}
    propre = shapely.LinearRing(fiches[zone]["emprise"]["contour"])
    limites = []
    for autre, fiche in fiches.items():
        if (autre != zone and "s57" in fiche and bande in bandes(fiche) and "contour" in fiche["emprise"]
                and shapely.dwithin(shapely.LinearRing(fiche["emprise"]["contour"]), propre, 0.05)):
            limites.append(shapely.segmentize(couverture(fiche, groupe_1_maitre(autre)).exterior, PAS_DENSIFICATION))
    if not limites:
        return None
    arrondies = [shapely.linestrings(_positions(shapely.get_coordinates(ligne))) for ligne in limites]
    return shapely.buffer(shapely.union_all(limites), 0.05), shapely.multilinestrings(arrondies)


def exporter(zone: str, rang: int = 0, racine: Path | None = None) -> list[Path]:
    """Cellules d'une zone. `rang` et `racine` : dans un monde (paquet --monde), FIDN décalés du rang du maître et
    dossier donné ; le catalogue et les raccords sont alors ceux du monde entier, pas écrits ici."""
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    region = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
    # Édition et date d'édition (§ 7.11.3) : table [s57] de la fiche de zone si elle existe ; sans date, le jour même.
    s57 = fiche.get("s57", {})
    jour = s57.get("date", datetime.date.today()).strftime("%Y%m%d")
    donnees = couverture(fiche, groupe_1_maitre(zone))
    monde = racine is not None
    racine = racine or dossier(zone, fiche)
    racine.mkdir(parents=True, exist_ok=True)
    cellules = []
    for bande in bandes(fiche):
        echelle = next(b["echelle"] for b in region["bandes"] if b["bande"] == bande)
        dsnm = nom_cellule(zone, fiche, bande)
        (racine / dsnm).unlink(missing_ok=True)    # un export qui s'arrête ne laisse pas la cellule d'avant
        objets = rassembler(zone, donnees, echelle, bande, rang)
        isoles, connectes, aretes = topologie(objets, limites_voisines(zone, bande))
        titre = s57.get(f"titre_u{bande}", s57.get("titre"))   # sans titre (pilote) : la mention seule
        echelle_lue = f"{echelle:_}".replace("_", " ")
        commentaire = f"{titre}, 1:{echelle_lue} - {COMMENTAIRE}" if titre else COMMENTAIRE
        assert commentaire.isascii(), f"{dsnm} : titre hors du niveau lexical 0 (ASCII) de DSID, {commentaire!r}"
        cellule = ecrire(dsnm, s57.get("edition", 1), jour, bande, echelle, objets, isoles, connectes, aretes,
                         commentaire)
        (racine / dsnm).write_bytes(cellule)
        print(f"Cellule {dsnm} de la zone {zone} écrite dans {racine} ({len(cellule)} octets, 1:{echelle}, édition "
              f"{s57.get('edition', 1)} du {jour})")
        classes = sorted({o["classe"] for o in objets})
        print("  objets :", ", ".join(f"{c} {sum(o['classe'] == c for o in objets)}" for c in classes))
        print(f"  vecteurs : {len(isoles)} nœuds isolés, {len(connectes)} nœuds connectés, {len(aretes)} arêtes")
        controler(zone, racine / dsnm, fiche.get("niveaux", {}).get("zh"), donnees, echelle, bande, rang)
        cellules.append(racine / dsnm)
    if not monde:
        (racine / "CATALOG.031").write_bytes(catalogue(racine))
        print(f"Catalogue de {racine} : {', '.join(c.name for c in sorted(racine.glob('*.000')))}")
        raccords(racine)
    return cellules


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description="Export S-57 des cellules d'une zone (§ 7.8.3)")
    arguments.add_argument("--zone", required=True, help="nom de la fiche de zone : config/zones/<zone>.toml")
    exporter(arguments.parse_args().zone)
