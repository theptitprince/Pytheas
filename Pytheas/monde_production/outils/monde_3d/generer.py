# ETDEL © 2026 — générateur 3D : pièces communes à monde.py, et référence par zone de ses contrôles : découpe du maître par tuile, construction par Blender, contrôle des sorties
"""Génération 3D d'une zone depuis son maître (docs/30_monde.md, § 7.8.4, § 7.5.2, § 7.3.3, § 7.12.1) :

    python -m outils.monde_3d.generer --zone <zone>

Le monde se produit par monde.py, qui importe d'ici la découpe et les règles communes. Lancé seul, cet outil ne sert
qu'à refaire la référence de `monde --controle` : une zone en tuiles de 1 km, à copier de build/godot/ dans
build/ancien_decoupage/<zone>/. Rien de ce qu'il écrit n'est livré à Pytheas.

1. Découpe (ici) : le maître est coupé par tuile de 1 km. Chaque tuile reçoit sa grille d'altitude (le MNT maître tel
   quel), ses placements de mobilier, et les entrées de Blender dans build/monde_3d/<zone>/<i>_<j>/ : `maitre.geojson`
   (pièces d'ouvrages en coordonnées locales à la tuile, coin sud-ouest) et `sol.bin` (nœuds du terrain, avec un
   rang de nœuds des tuiles voisines).
2. Construction (construire_blender.py, Blender en arrière-plan) : terrain.glb, ouvrages.glb, deux vues de contrôle.
3. Contrôle (ici) : les fichiers produits sont relus et comparés au maître ; arrêt à la première anomalie.

Sortie dans build/godot/ : monde.json, tuiles/index.json, tuiles/1000/<i>_<j>/ ; vues dans build/apercus/<zone>/.
Rien n'est retouché à la main : on corrige le maître ou ce script, puis on régénère (§ 7.2).

Terrain et ouvrages : une plate-forme est une surface du maître qui porte une cote de dessus (`x3d_hauteur` d'une
LNDARE_A ou d'un SLCONS_A). Le MNT maître la porte à plat à cette cote ; le terrain 3D, lui, passe dessous : sous une
plate-forme il prend la cote du sol libre le plus proche, plafonnée sous la dalle. Le fond d'un bassin arrive ainsi
à sa cote au pied du quai, et la dalle et les parements de l'ouvrage, aux arêtes exactes du maître, ferment le reste.
Une cale (SLCONS_A de CATSLC 12 ou 13) est un ouvrage en plan incliné, de sa tête à `x3d_hauteur` à son pied, flancs
fermés par des parements : le même plan que dans le MNT maître (fonds.pente), aux arêtes exactes du maître ; le terrain
passe dessous. Aucun jour : une dalle a un parement sur tout bord où son voisin est plus bas (contrôle `jours`).
Navigation (étape 6) : chaque duc-d'Albe (MORFAC_P) est un pieu à la cote de sa tête ; un amer sans modèle de la banque
(LNDMRK_P) un fût du sol à son sommet (HEIGHT), dans `ouvrages.glb`. Un ponton (PONTON_L) flotte
(§ 7.6.6) : il sort à part dans `flottants.glb`, coté depuis sa flottaison (0 = niveau de l'eau, que le poste donne).
Bouées, balises, voyants et feux ne sont pas du mobilier : ils sont dans balisage.json (donnees_moteur.py).
Remarquables (étape 7, § 7.9.1) : un objet ponctuel qui nomme un modèle hors de la banque de balisage (`x3d_modele` :
amer, bâtiment, tour d'un feu) n'est ni un fût ni une tourelle. Son modèle, à la charte dans la banque
(banque_remarquables.py, à lancer avant), est livré tel quel dans build/godot/remarquables/<modèle>.glb, et sa pose
dans `mobilier.json` de la tuile de son point, {"format": 1, "placements": [pose]} :
    id_monde, modele   identifiant du maître ; modèle de la banque : celui du maître, ou sa variante à l'échelle quand
                       sa hauteur s'écarte de plus de ECART_ECHELLE de celle de l'amer (`variante`)
    fichier            chemin du .glb depuis la racine du monde : « remarquables/<modèle>.glb »
    position           [x, y] du point du maître, en mètres depuis le coin sud-ouest de la tuile
    rotation_deg       cap grille vers lequel regarde la façade du modèle (son −Z) : `x3d_cap` du maître (0 s'il est
                       nul) − convergence au point ; dans Godot, rotation.y = −rotation_deg (§ 7.3.3)
    cote               cote de l'origine du modèle, son pied, en mètres au-dessus du niveau moyen, calculée ici
    reference_cote     d'où vient la cote (décision d'ETDEL du 12/11/2026) : « sol », le sol du monde au point du
                       maître (dessus d'une plate-forme, sinon terrain 3D) : la jupe du modèle, gardée, comble la
                       pente sous son pied ; « absolue », la cote que la fiche du modèle donne à son origine quand
                       elle n'est pas au sol (musoirs : au niveau de la mer), ramenée au niveau moyen
    collision, radar, epouse_terrain   drapeaux du § 7.8.4
Un objet qui en désigne un autre (`x3d_dans`) est déjà dans le modèle de celui-ci : rien n'est construit pour lui.
Bâti (étape 7, § 7.9.3) : bâtiments (BUISGL_A) et réservoirs (SILTNK_A) ne sont plus dans `ouvrages.glb`. Ceux d'une
tuile (celle de leur centre) sont collés par outils/monde_3d/bati.py dans build/godot/remarquables/bati_<i>_<j>.glb, que
pose un placement de plus dans `mobilier.json` : `id_monde` « bati_<i>_<j> », `modele` « bati », position [0, 0] (coin
sud-ouest de la tuile), cap 0, cote 0 (« absolue » : les sommets sont cotés sur le niveau moyen), sans collision. Un
.glb de tuile perdrait ses images dans Phileas, un placement les garde (§ 7.8.4). Un bâtiment couvert pour plus de la
moitié par l'emprise au sol d'un remarquable posé n'est pas construit : le modèle le porte déjà.
Port (étapes 7 et 8). Grue (CRANES_P) : modèle de la banque portuaire choisi d'après sa classe S-57 (banque_choisir,
comme le balisage), livré dans remarquables/<modèle>_<hauteur en cm>cm.glb à l'échelle uniforme qui met son sommet à
HEIGHT, son pied au sol du monde, et posé par un placement sans collision. Passerelle (ligne SLCONS de CATSLC 4 qui ne
borde aucune terre) et pont (BRIDGE_A) : catégorie « tablier », une dalle en l'air, à sa cote, avec son dessous et ses
rives, sans rien dessous. Un pont de port est mobile et se dessine ouvert, immobile, sans hauteur libre (décision
d'ETDEL du 13/11/2026, § 7.9.2) : le tablier d'un pont tournant (CATBRG 3) est son emprise du maître tournée autour de
son pivot (OUVERTURES) ; tout autre pont n'est pas construit, et l'outil le liste avec son motif.
Manifeste (§ 7.12.5) : manifeste.json à la racine du monde, écrit par `sceller` après toute écriture dans build/godot/
(ici) et dans build/monde/ (donnees_moteur.py, paquet.py) : {"format": 1, "zone", "version", "fichiers": {chemin depuis la racine : {"taille"
en octets, "sha256"}}}, tous les fichiers livrés sauf lui-même. `version`, celle de monde.json, couvre tout le monde :
douze premiers chiffres du SHA-256 de la liste [chemin, sha256] des fichiers, triée, hors monde.json qui la porte.
Habillage (étape 10, § 7.8.1), quand la fiche porte la table [habillage] ; il ne déplace rien. Sol dessiné
(outils/monde_3d/sol.py) : chaque tuile a une image de son sol par classes, aux couleurs mesurées sur la BD ORTHO, que
porte le matériau « terrain_emerge » de terrain.glb et de ouvrages.glb (terrain émergé, dessus des ouvrages ;
coordonnées de 0 à 1 d'après la position, sans répétition) ; flancs des ouvrages, tabliers, pontons et ducs-d'Albe à
la couleur unie mesurée de leur classe. Phileas ne lit que les images du premier .glb d'une tuile et les donne aux
matériaux de même nom de toute la tuile : l'index liste donc terrain.glb en premier. Décor non cartographié et
mobilier des quais (outils/monde_3d/decor.py) : placements de plus dans mobilier.json, sans collision, modèle « decor »
(remarquables/decor_<nom>.glb, posé à son origine) ou « mobilier » (remarquables/mobilier_<i>_<j>.glb, collé par tuile
et posé à son coin), cap 0 et cote 0 comme le bâti collé ; aucun n'est un objet du maître. Portiques à conteneurs
([[habillage.portiques]] de la fiche) : un placement par portique, modèle générique de la banque (catégorie
« mobilier », remarquables/<modèle>.glb livré tel quel), à sa position et à son cap grille, pied au sol du monde.
Vues de contrôle en plus du dessus et de l'oblique : table [vues_3d] de la fiche, nom = [œil x, y, cote, cible x, y,
cote] en mètres Lambert Manche et au-dessus du niveau moyen.
"""

import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tomllib
from collections import Counter
from pathlib import Path

import numpy as np
import pyogrio.raw
import pyproj
import rasterio
import shapely
from pytheas.commun import geo

from outils.chemins import BANQUE, BUILD, CONFIG, MAITRES, PRINCIPAL, RACINE, SOURCES
from outils.monde_3d import banque_balisage, banque_choisir, banque_portuaire, bati, decor, sol as habillage
from outils.monde_3d.inventaire_bibliotheque import lire_gltf, taille_image
from outils.monde_s57 import gabarit
from outils.monde_s57.fonds import pente   # tête, pied et cote du pied d'une cale : le plan du MNT maître
from outils.monde_s57.squelette import PENTES   # CATSLC d'une cale

REGION = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
COTE = REGION["tuiles"]["pas_m"]   # m : côté d'une tuile (§ 7.5.2)
# Blender à la version figée de la machine de référence (§ 7.11.2), dans _SIMU\outils\blender.
BLENDER = (PRINCIPAL / "outils" / "blender"
           / "blender-{}-windows-x64".format(tomllib.loads(
               (CONFIG / "machine_reference.toml").read_text(encoding="utf-8"))["outils"]["blender"]) / "blender.exe")

FORMAT = 1   # format des fichiers livrés (contrat du § 7.12.1), écrit dans chaque fichier JSON
ECART_MAX = 0.05   # m : concordance de position maître ↔ 3D (§ 7.10.1)
# ESTIME (choix de construction, sans effet sur ce qui est cartographié) :
RETRAIT_SOUS_DALLE = 0.5   # m : sous une plate-forme, le terrain reste au moins à cette distance sous la dalle, pour
                           # que deux surfaces ne se disputent pas le même plan ; toute valeur positive convient
ENFOUISSEMENT = 1.0        # m : un parement descend d'autant sous le sol le plus bas à son pied, pour qu'aucun jour
                           # n'apparaisse sous lui après simplification du terrain (dix fois sa tolérance de 0,1 m)
PAS_JOUR = 1.0             # m : pas du contrôle des jours le long du bord d'une dalle ; le plus court tronçon de
                           # quai du maître du Havre fait 20 m
# m : rayon du pieu d'un objet ponctuel, par classe ; le maître ne porte que sa position et sa cote. Duc-d'Albe : ordre
# de grandeur d'un monopieu tubulaire (2 à 4 m de diamètre). Amer support de feu : sans source, le rayon du sommet de
# la tourelle de la banque (banque_balisage.D_TOURELLE).
RAYONS = {"MORFAC": 1.5, "LNDMRK": 1.2}
# Rayon d'un MORFAC par CATMOR (S-57 : 1 duc-d'Albe, 2 duc-d'Albe de déviation, 3 bollard, 4 quai d'amarrage, 5 pieu,
# 6 chaîne ou câble, 7 coffre) : le duc-d'Albe garde RAYONS["MORFAC"] ; bollard, pieu et le reste, le pieu tubulaire de
# la banque de balisage (D_PIEU, ESTIME) ; le coffre, la bouée de chenal de la banque (D_CHENAL, [ATLANTIC]).
RAYON_PIEU = banque_balisage.D_PIEU / 2
RAYONS_CATMOR = {"1": RAYONS["MORFAC"], "2": RAYONS["MORFAC"], "7": banque_balisage.D_CHENAL / 2}
# Coffre d'amarrage (CATMOR 7) : cylindre flottant, du tirant d'eau des flottants au franc-bord de la bouée de chenal.
FRANC_BORD_COFFRE = banque_balisage.FRANC_BORD_CHENAL
# Tablier en l'air (passerelle, pont). ESTIME, sans source : ordres de grandeur d'une passerelle de service et de la
# hauteur des poutres d'un tablier court ; la cote du dessus, elle, est celle du maître.
LARGEUR_PASSERELLE = 2.0   # m : une passerelle est tracée au maître par son axe
EPAISSEUR_TABLIER = 1.0    # m, du dessus au dessous
# Pont tournant, dessiné ouvert : {id_monde: (x, y du pivot, rotation en degrés, sens des aiguilles d'une montre)}.
# Pont Docteur Paul Denis. Pivot à l'Est, lu sur la BD ORTHO à 20 cm : le joint Est du tablier y est un arc (culasse),
# que suit l'emprise du maître ; pivot = centre du cercle ajusté aux neuf sommets de cet arc (rayon 12,4 m, résidus sous
# 0,11 m), au bord Est du passage. ESTIME : le sens (la volée de 28 m vers le Nord : au Sud de la culasse, un
# terre-plein bas et libre où elle tourne ; au Nord, un quai au niveau de la chaussée) et l'angle (70° : volée le long
# du quai Est de l'anse, relevé à 324° sur la BD ORTHO, l'axe du tablier fermé étant à 254° ; à 90° elle mordrait sur
# ce quai). À porter au maître quand il aura de quoi les dire.
OUVERTURES = {"LHV-BRIDGE-0001": (604732.71, 471717.08, 70.0)}
JUPE = "jupe_beton"        # matériau de la jupe sous le pied des modèles de la bibliothèque d'ETDEL, gardée à la charte
                           # (décision d'ETDEL du 12/11/2026) : elle comble la pente sous le pied
PAS_PIED = 1.0             # m : pas des points où le sol est lu le long du bas d'un remarquable (comme PAS_JOUR)
ECART_SOMMET = 1.0         # m : écart admis du sommet d'un remarquable posé à la cote du maître, et du sol du monde
                           # à l'altitude de sol de la fiche du modèle ; au-delà il est listé, le modèle n'étant pas
                           # retouché (consigne de l'étape 7)
ECART_ECHELLE = 0.25       # ESTIME : écart de hauteur, rapporté à celle de l'amer, au-delà duquel un modèle n'est plus
                           # celui de cet amer et reçoit une variante à l'échelle (décision d'ETDEL du 12/11/2026). Au
                           # Havre : 0,83 pour le mât de 19 m au modèle de 35 m, 0,13 au plus pour les autres (musoir Sud)
ACCROCHAGE = 20.0          # m : tolérance d'accrochage d'une marque à son support (§ 7.6.3), reprise pour dire quelle
                           # partie d'un modèle qui représente plusieurs objets est celle d'un objet
# Ponton flottant, tracé au maître par son axe. Sans source : ordres de grandeur d'un ponton de plaisance.
LARGEUR_PONTON = 2.5       # m
FRANC_BORD_PONTON = 0.5    # m au-dessus de l'eau
TIRANT_PONTON = 0.5        # m sous l'eau : avec le franc-bord, 1 m d'épaisseur
# Drapeaux d'un placement de mobilier, en attendant ceux du catalogue de la banque (§ 7.9.4) : objet plein, qui
# renvoie un écho, posé d'aplomb.
DRAPEAUX = {"collision": True, "radar": True, "epouse_terrain": False}
# Classes du maître sans objet 3D à elles, et pourquoi (bilan du contrôle).
SANS_VOLUME = {"LNDARE": "terrain : terre sans cote de dessus, ou terre d'un ouvrage construit",
               "COALNE": "terrain : trait de côte", "DRGARE": "terrain : fond dragué",
               "SBDARE": "objet de la carte, sans volume : nature du fond",
               "TSSLPT": "objet de la carte, sans volume : dispositif de séparation",
               "BERTHS": "objet de la carte, sans volume : poste", "NAVLNE": "objet de la carte, sans volume : alignement",
               "RECTRC": "objet de la carte, sans volume : route recommandée",
               "SISTAT": "sans volume : station de signaux, dans le modèle de son amer",
               "RADSTA": "sans volume : station radar, dans le modèle de son amer",
               "FOGSIG": "pas encore porté (§ 7.12.1) : signal de brume",
               "RADRFL": "pas encore porté (§ 7.12.1) : réflecteur radar",
               "RTPBCN": "pas encore porté (§ 7.12.1) : RACON, au maître et à la cellule seulement"}


def texte(contenu) -> bytes:
    return json.dumps(contenu, ensure_ascii=False, indent=1).encode("utf-8")


def flottante(classe: str) -> bool:
    """Vrai pour une aide qui flotte : bouée, feu flottant (LITFLT) et bateau-feu (LITVES) ; cible radar ponctuelle."""
    return classe[:3] == "BOY" or classe in ("LITFLT", "LITVES")


def balise(classe: str) -> bool:
    """Vrai pour une classe que porte balisage.json : bouée, balise, feu flottant, bateau-feu, voyant, feu."""
    return flottante(classe) or classe[:3] == "BCN" or classe in ("LIGHTS", "TOPMAR")


def coffre(o: dict) -> bool:
    """Vrai pour un MORFAC de CATMOR 7 (coffre d'amarrage) : il flotte, il n'a ni tête ni pieu."""
    return "7" in str(o["CATMOR"]).split(",")


def rayons(maitre) -> dict[str, float]:
    """{id_monde: rayon du pieu ou du coffre} des objets ponctuels : MORFAC par CATMOR, LNDMRK."""
    return {o["id_monde"]: RAYONS_CATMOR["7"] if coffre(o) else RAYONS_CATMOR.get(str(o["CATMOR"]).split(",")[0],
                                                                                   RAYON_PIEU)
            for o in maitre["MORFAC_P"]} | {o["id_monde"]: RAYONS["LNDMRK"] for o in maitre["LNDMRK_P"]}


def tetes_ducs(ducs: list[tuple]) -> dict[str, float]:
    """{id_monde: cote de la tête} des ducs-d'Albe donnés par (id_monde, x, y, CATMOR, x3d_hauteur ou None) : celle
    du maître. ESTIME quand il n'en a pas : celle du duc-d'Albe coté le plus proche, de même CATMOR d'abord (les
    ducs-d'Albe d'un même poste sont de même facture) ; aucun n'est coté : pas de cote, le pieu n'est pas construit."""
    cotes = [duc for duc in ducs if duc[4] is not None and str(duc[3]) != "7"]
    return {i: h if h is not None else min(cotes, key=lambda c: (c[3] != categorie, np.hypot(c[1] - x, c[2] - y)))[4]
            for i, x, y, categorie, h in ducs if str(categorie) != "7" and (h is not None or cotes)}


def couches(chemin: Path) -> list[str]:
    """Couches du gabarit présentes dans un maître : un maître gelé, plus ancien que le gabarit, n'a pas les dernières
    (comme outils/monde_s57/exporteur.couches_maitre)."""
    presentes = set(pyogrio.list_layers(chemin)[:, 0])
    return [couche for couche in gabarit.COUCHES if couche in presentes]


def lire_maitre(chemin: Path) -> dict[str, list[dict]]:
    """{couche: [objet]} : champs du gabarit et géométrie shapely de chaque objet ; un champ nul vaut None. Une couche
    du gabarit absente du maître y est vide."""
    maitre = {couche: [] for couche in gabarit.COUCHES}
    for couche in couches(chemin):
        meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=couche)
        # pyogrio rend en flottant une colonne qui contient des nuls : le nul y est NaN
        maitre[couche] = [dict(zip(meta["fields"], (None if isinstance(v, float) and v != v else v for v in ligne)),
                               geometry=g) for *ligne, g in zip(*valeurs, shapely.from_wkb(wkb))]
    return maitre


def cotes(maitre, couche: str) -> list[tuple]:
    """(objet, cote du dessus) des objets à dessus plat d'une couche : ceux qui ont x3d_hauteur, cales exclues."""
    return [(o, o["x3d_hauteur"]) for o in maitre[couche]
            if o["x3d_hauteur"] is not None and o.get("CATSLC") not in PENTES]


def pentes(maitre) -> dict:
    """{id_monde: (tête, pied, cote du pied)} des cales du maître."""
    terres = shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]])
    return {o["id_monde"]: pente(o, terres) for o in maitre["SLCONS_A"] if o["CATSLC"] in PENTES}


def plateformes(maitre) -> list[tuple]:
    """(surface, cote sous laquelle passe le terrain) des plates-formes du maître : leur dessus, le pied d'une cale."""
    cales = pentes(maitre)
    return ([(o["geometry"], haut) for couche in ("LNDARE_A", "SLCONS_A") for o, haut in cotes(maitre, couche)]
            + [(o["geometry"], cales[o["id_monde"]][2]) for o in maitre["SLCONS_A"] if o["id_monde"] in cales])


def passerelles(maitre) -> set[str]:
    """Identifiants des passerelles : lignes SLCONS de CATSLC 4 (jetée, appontement) qui ne bordent aucune terre."""
    bord = shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]]).boundary
    return {o["id_monde"] for o in maitre["SLCONS_L"]
            if o["CATSLC"] == 4 and o["geometry"].intersection(bord.buffer(0.01)).length < 0.5 * o["geometry"].length}


def tourner(geometrie, x: float, y: float, angle: float):
    """Géométrie tournée de `angle` degrés autour du point (x, y), dans le sens des aiguilles d'une montre."""
    return poser(shapely.transform(geometrie, lambda p: p - (x, y)), x, y, angle)


def non_construits(maitre, pm95: float) -> dict[str, str]:
    """{id_monde: motif} des ouvrages, amers et grues du maître que rien ne construit."""
    faits = {piece[0] for piece in ouvrages(maitre, pm95)}
    motifs = {"SLCONS": "sans cote au maître (x3d_hauteur)", "MORFAC": "aucun duc-d'Albe coté dans la zone",
              "LNDMRK": "ni modèle ni sommet au maître (HEIGHT)", "CRANES": "sans sommet au maître (HEIGHT)",
              "BRIDGE": "pont sans cote (x3d_hauteur), d'un type que l'outil ne sait pas dessiner ouvert (seul le "
                        "tournant, CATBRG 3), ou sans pivot relevé (generer.OUVERTURES)"}
    return {o["id_monde"]: motifs[couche[:6]] + "".join(   # état d'un pont que le maître dit (« pont fermé (ETDEL…) »)
                f" ; {etat}" for etat in re.findall(r"pont (?:fermé|ouvert) \([^)]*\)", o.get("SORIND") or "")[:1])
            for couche in ("SLCONS_L", "SLCONS_A", "MORFAC_P", "LNDMRK_P", "CRANES_P", "BRIDGE_A") for o in maitre[couche]
            if o["id_monde"] not in faits and o.get("x3d_modele") is None and o.get("x3d_dans") is None
            and (couche != "CRANES_P" or o["HEIGHT"] is None)}


def ouvrages(maitre, pm95: float) -> list[tuple]:
    """Pièces à construire : (id_monde, catégorie, cote du dessus, géométrie, matière). Une surface donne une dalle à
    plat à cette cote (en plan incliné depuis cette cote pour une cale), une ligne un parement vertical de cette cote
    jusqu'au fond, un point un pieu (§ 7.8.4). La matière d'un parement est la surface qu'il retient : sa face
    regarde de l'autre côté. Catégorie « flottant » : cotes comptées depuis la flottaison ; « tablier » : dalle en
    l'air, épaisse de EPAISSEUR_TABLIER."""
    pieces = []

    def massif(o, categorie, haut, contour=None):
        contour = o["geometry"].boundary if contour is None else contour
        pieces.append((o["id_monde"], categorie, haut, o["geometry"], None))
        if not contour.is_empty:   # vide : terre-plein bordé partout de quais et de digues
            pieces.append((o["id_monde"], categorie, haut, contour, o["geometry"]))

    digues = [o["geometry"] for o, _ in cotes(maitre, "SLCONS_A")]
    bords = [(o["geometry"], h) for o, h in cotes(maitre, "SLCONS_L")] + [
        (o["geometry"].boundary, h) for o, h in cotes(maitre, "SLCONS_A")]
    terres = shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]])
    for o, haut in cotes(maitre, "SLCONS_A"):   # jetée, digue : dessus et parements tout autour
        massif(o, "ouvrage", haut)
    for o in maitre["SLCONS_A"]:        # cale : plan incliné et flancs tout autour
        if o["CATSLC"] in PENTES:
            massif(o, "ouvrage", o["x3d_hauteur"])
    en_l_air = passerelles(maitre)
    for o, haut in cotes(maitre, "SLCONS_L"):
        if o["id_monde"] in en_l_air:   # passerelle : son axe élargi, en l'air
            massif(o | {"geometry": o["geometry"].buffer(LARGEUR_PASSERELLE / 2, cap_style="flat", join_style="bevel")},
                   "tablier", haut)
        else:                                      # quai : parement de la terre qu'il borde
            pieces.append((o["id_monde"], "ouvrage", haut, o["geometry"], terres))
    for o, haut in cotes(maitre, "BRIDGE_A"):   # pont tournant : son tablier, ouvert
        if "3" in (o["CATBRG"] or "").split(",") and o["id_monde"] in OUVERTURES:
            massif(o | {"geometry": tourner(o["geometry"], *OUVERTURES[o["id_monde"]])}, "tablier", haut)
    # terre-plein : dalle, et parement là où ni quai ni digue ne le borde déjà à sa cote ou plus haut ; sous un quai
    # ou une digue plus bas que lui, son propre parement ferme le jour entre les deux cotes
    for o, haut in cotes(maitre, "LNDARE_A"):
        if not o["geometry"].covered_by(shapely.union_all(digues)):   # la terre d'une digue : déjà construite
            massif(o, "ouvrage", haut, o["geometry"].boundary.difference(
                shapely.union_all([g for g, h in bords if h >= haut])))
    ducs = tetes_ducs([(o["id_monde"], o["geometry"].x, o["geometry"].y, o["CATMOR"], o["x3d_hauteur"])
                       for o in maitre["MORFAC_P"]])
    for o in maitre["MORFAC_P"]:        # duc-d'Albe, sauf s'il vient de la banque
        if o["x3d_modele"] is None and o["id_monde"] in ducs:
            pieces.append((o["id_monde"], "ouvrage", ducs[o["id_monde"]], o["geometry"], None))
        elif o["x3d_modele"] is None and coffre(o):   # coffre : flotte, coté depuis l'eau comme un ponton
            pieces.append((o["id_monde"], "flottant", FRANC_BORD_COFFRE, o["geometry"], None))
    # amer sans modèle, ni dans celui d'un autre objet : fût du sol à son sommet (HEIGHT : au-dessus de la PM du
    # coefficient 95). Le bâti en surface n'est pas ici (bati.py le colle par tuile), ni les grues (placements).
    for o in maitre["LNDMRK_P"]:
        if o["x3d_modele"] is None and o.get("x3d_dans") is None and o["HEIGHT"] is not None:
            pieces.append((o["id_monde"], "bati", o["HEIGHT"] + pm95, o["geometry"], None))
    for o in maitre["PONTON_L"]:        # ponton : son axe élargi, bouts droits et angles coupés
        massif(o | {"geometry": o["geometry"].buffer(LARGEUR_PONTON / 2, cap_style="flat", join_style="bevel")},
               "flottant", FRANC_BORD_PONTON)
    return pieces


def tableau(gltf: dict, binaire: bytes, i: int) -> np.ndarray:
    """Valeurs de l'accesseur i d'un glTF, une ligne par élément."""
    acces = gltf["accessors"][i]
    vue = gltf["bufferViews"][acces["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[acces["type"]]
    assert "byteStride" not in vue and "sparse" not in acces, "accesseur entrelacé ou creux"
    return np.frombuffer(binaire, {5123: "<u2", 5125: "<u4", 5126: "<f4"}[acces["componentType"]], acces["count"] * n,
                         vue.get("byteOffset", 0) + acces.get("byteOffset", 0)).reshape(acces["count"], n)


def a_modele(maitre: dict, catalogue: dict) -> list[tuple]:
    """(classe, objet) des objets ponctuels qui nomment un remarquable : un modèle (`x3d_modele`) qui n'est pas celui
    d'une marque dans la banque de balisage."""
    return [(couche[:6], o) for couche, objets in maitre.items() if couche.endswith("_P") for o in objets
            if o["x3d_modele"] is not None and not (
                balise(couche[:6]) and catalogue.get(o["x3d_modele"], {}).get("categorie") == "balisage")]


def hauteur_amer(o: dict, maitre: dict, pm95: float, cote: float) -> float | None:
    """Hauteur, au-dessus du pied posé à `cote`, du plus haut sommet que représente le modèle de l'objet : le sien
    et ceux des objets qui le désignent (`x3d_dans`) ; None sans sommet au maître (HEIGHT)."""
    hauts = [p["HEIGHT"] for objets in maitre.values() for p in objets
             if (p is o or p.get("x3d_dans") == o["id_monde"]) and p.get("HEIGHT") is not None]
    return max(hauts) + pm95 - cote if hauts else None


def variante(modele: str, hauteur: float, amer: float | None) -> tuple[str, float]:
    """Modèle à poser, et son échelle, pour un amer haut de `amer` (hauteur_amer) quand le modèle est haut de
    `hauteur` : lui-même, ou au-delà de ECART_ECHELLE sa variante à l'échelle uniforme, nommée de sa hauteur au mètre."""
    if amer is None or abs(hauteur - amer) <= ECART_ECHELLE * amer:
        return modele, 1.0
    return f"{modele}_{round(amer)}m", round(amer) / hauteur


def bas(chemin: Path) -> tuple[np.ndarray, np.ndarray]:
    """Bas d'un modèle de la banque : points (Est, Nord à cap nul, haut, depuis son origine) pris tous les PAS_PIED le
    long des arêtes de ses triangles dont chaque bout est le plus bas sommet de son aplomb (au centimètre), et vrai
    pour ceux de la jupe. C'est le bas de la jupe là où le modèle en a une, le pied des murs ailleurs, et la base de
    ce qui est posé sur une autre partie du modèle."""
    g, (binaire,) = lire_gltf(chemin)
    primitives = g["meshes"][next(n["mesh"] for n in g["nodes"] if n["name"] == "corps")]["primitives"]
    sommets = [tableau(g, binaire, q["attributes"]["POSITION"]).astype(float) for q in primitives]
    rangs = np.cumsum([0, *map(len, sommets)])
    t = np.concatenate([tableau(g, binaire, q["indices"]).astype(int).reshape(-1, 3) + r
                        for q, r in zip(primitives, rangs)])
    jupe = np.concatenate([np.full(len(s), g["materials"][q["material"]]["name"] == JUPE)
                           for q, s in zip(primitives, sommets)])
    p = np.concatenate(sommets)
    aplomb = np.unique(np.round(p[:, [0, 2]], 2), axis=0, return_inverse=True)[1].ravel()
    plancher = np.full(aplomb.max() + 1, np.inf)
    np.minimum.at(plancher, aplomb, p[:, 1])
    aretes = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    aretes = aretes[(p[aretes, 1] < plancher[aplomb[aretes]] + 1e-3).all(axis=1)]
    nombres = [int(np.hypot(*(b - a)[[0, 2]]) // PAS_PIED) + 2 for a, b in p[aretes]]
    points = np.concatenate([a + np.linspace(0.0, 1.0, n)[:, None] * (b - a) for (a, b), n in zip(p[aretes], nombres)])
    return points[:, [0, 2, 1]] * (1, -1, 1), np.repeat(jupe[aretes[:, 0]], nombres)


def emprise_sol(chemin: Path):
    """Emprise au sol d'un modèle de la banque (Est, Nord à cap nul, depuis son origine) : ses triangles vus de
    dessus, réunis."""
    g, (binaire,) = lire_gltf(chemin)
    primitives = g["meshes"][next(n["mesh"] for n in g["nodes"] if n["name"] == "corps")]["primitives"]
    triangles = shapely.polygons(np.concatenate([
        tableau(g, binaire, q["attributes"]["POSITION"]).astype(float)[
            tableau(g, binaire, q["indices"]).astype(int).reshape(-1, 3)][:, :, [0, 2]] * (1, -1) for q in primitives]))
    return shapely.union_all(triangles[shapely.area(triangles) > 1e-4])   # un mur vertical n'a pas d'emprise


def poser(geometrie, x: float, y: float, cap: float):
    """Géométrie du repère d'un modèle (Est, Nord à cap nul) posée au point (x, y), façade au cap grille `cap`."""
    c, s = np.cos(np.radians(cap)), np.sin(np.radians(cap))
    return shapely.transform(geometrie, lambda p: np.column_stack([x + p[:, 0] * c + p[:, 1] * s,
                                                                   y - p[:, 0] * s + p[:, 1] * c]))


def sol_visible(maitre, noeuds: np.ndarray, pas: float, x0: float, y0: float):
    """Fonction (x, y) → cote de ce qu'on voit au sol : le dessus de la plus haute plate-forme à plat qui couvre le
    point, sinon le terrain 3D, interpolé entre ses nœuds."""
    dalles = [(o["geometry"], haut) for couche in ("LNDARE_A", "SLCONS_A") for o, haut in cotes(maitre, couche)]
    arbre = shapely.STRtree([g for g, _ in dalles])

    def lire(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        c, l = (x - x0) / pas, (y - y0) / pas
        k, m = np.clip(c.astype(int), 0, noeuds.shape[1] - 2), np.clip(l.astype(int), 0, noeuds.shape[0] - 2)
        u, v = c - k, l - m
        cote = (noeuds[m, k] * (1 - u) * (1 - v) + noeuds[m, k + 1] * u * (1 - v)
                + noeuds[m + 1, k] * (1 - u) * v + noeuds[m + 1, k + 1] * u * v)
        for point, dalle in zip(*arbre.query(shapely.points(x, y), predicate="intersects")):
            cote[point] = max(cote[point], dalles[dalle][1])
        return cote
    return lire


def placements(maitre, sol, niveaux: dict, boite=None) -> list[dict]:
    """Poses des objets ponctuels qui nomment un remarquable (format : en tête du fichier). L'origine du modèle va au
    sol du monde au point du maître (`sol` : sol_visible) ; celle d'un modèle dont la fiche la met ailleurs qu'au sol
    (`charte.origine_ign69_m` du catalogue), à cette altitude ramenée au niveau moyen. Arrêt si le modèle, ou sa
    variante à l'échelle, n'est pas un remarquable de la banque : rien ne le livrerait. `boite` (x0, y0, x1, y1) :
    objets hors d'elle ignorés (generer --zone : hors du MNT, dans aucune de ses tuiles ; amers de l'urbanisme)."""
    catalogue = json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))

    def en_banque(o: dict, modele: str) -> dict:
        if catalogue.get(modele, {}).get("categorie") != "remarquables":
            raise SystemExit(f"{o['id_monde']} : modèle {modele} absent des remarquables de la banque "
                             "(python -m outils.monde_3d.banque_remarquables d'abord)")
        return catalogue[modele]

    poses = []
    for _, o in a_modele(maitre, catalogue):
        if boite is not None and not shapely.box(*boite).contains(o["geometry"]):
            print(f"  non posé, hors du MNT de la zone : {o['id_monde']} ({o['x3d_modele']})")
            continue
        x, y, entree = o["geometry"].x, o["geometry"].y, en_banque(o, o["x3d_modele"])
        absolue = entree["charte"].get("origine_ign69_m")
        cote = float(sol(np.array([x]), np.array([y]))[0]) if absolue is None else absolue - niveaux["nm_ign69"]
        modele = variante(o["x3d_modele"], entree["dimensions"]["hauteur"],
                          hauteur_amer(o, maitre, niveaux["pm95"], cote))[0]
        en_banque(o, modele)   # la variante à l'échelle, elle aussi
        poses.append({"id_monde": o["id_monde"], "modele": modele, "fichier": f"remarquables/{modele}.glb",
                      "position": [x, y],   # cap grille = cap vrai − convergence (§ 4.7)
                      "rotation_deg": ((o["x3d_cap"] or 0.0) - float(geo.convergence(x, y))) % 360.0,
                      "reference_cote": "sol" if absolue is None else "absolue", "cote": cote, **DRAPEAUX})
    # Grue : modèle de la banque choisi par sa classe S-57, pied au sol du monde, flèche (+X du modèle) à l'Est à cap
    # nul ; le fichier livré est ce modèle à l'échelle de sa hauteur (decouper), nommé de cette hauteur.
    for o in maitre["CRANES_P"]:
        if o["x3d_modele"] is None and o["HEIGHT"] is not None:
            x, y, modele = o["geometry"].x, o["geometry"].y, banque_choisir.choisir("CRANES", o)
            cote = float(sol(np.array([x]), np.array([y]))[0])
            hauteur = o["HEIGHT"] + niveaux["pm95"] - cote
            poses.append({"id_monde": o["id_monde"], "modele": modele,
                          "fichier": f"remarquables/{modele}_{round(100 * hauteur)}cm.glb", "position": [x, y],
                          "rotation_deg": ((o["x3d_cap"] or 0.0) - float(geo.convergence(x, y))) % 360.0,
                          "reference_cote": "sol", "cote": cote, **DRAPEAUX, "collision": False})
    return poses


def sol_zone(zone: str, maitre: dict):
    """Fonction (x, y) → cote du sol du monde d'une zone (sol_visible), depuis son MNT maître."""
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as mnt:
        z, pas, (x0, y0, _, _) = mnt.read(1)[::-1], mnt.res[0], mnt.bounds   # ligne 0 au Sud
    return sol_visible(maitre, aux_noeuds(sol(z, pas, x0, y0, plateformes(maitre))), pas, x0, y0)


def sol(z: np.ndarray, pas: float, x0: float, y0: float, surfaces: list[tuple]) -> np.ndarray:
    """Mailles du terrain 3D (ligne 0 au Sud) : celles du MNT, sauf sous une plate-forme, où elles prennent la cote
    de la maille libre la plus proche, plafonnée sous la dalle."""
    X, Y = np.meshgrid(x0 + pas * (np.arange(z.shape[1]) + 0.5), y0 + pas * (np.arange(z.shape[0]) + 0.5))
    libre = ~shapely.contains_xy(shapely.union_all([g for g, _ in surfaces]), X, Y)
    arbre, mailles = shapely.STRtree(shapely.points(X[libre], Y[libre])), z.copy()
    for surface, haut in surfaces:
        ici = shapely.contains_xy(surface, X, Y)
        # À égalité de distance, la plus basse des mailles libres : l'arbre seul ne tranche pas de façon stable (son
        # choix dépend de l'ensemble de ses points), et le terrain qui passe sous une dalle ne doit jamais la percer.
        # ESTIME : la plus basse plutôt que la plus haute, car la dalle (jetée, quai) est équidistante de l'eau et de la
        # terre ; creuser sous elle ne se voit pas (cachée par le dessus), alors que remonter laisserait le pied des
        # parements au-dessus du fond. Vérifié sur les maîtres d'avant et d'après l'édition 4 : pieds des dix ouvrages
        # identiques.
        entrees, proches = arbre.query_nearest(shapely.points(X[ici], Y[ici]), all_matches=True)
        bas = np.full(int(ici.sum()), np.inf, z.dtype)
        np.minimum.at(bas, entrees, z[libre][proches])
        mailles[ici] = np.minimum(bas, haut - RETRAIT_SOUS_DALLE)
    return mailles


def controler_localite_sol(z: np.ndarray, pas: float, x0: float, y0: float, surfaces: list[tuple]) -> int:
    """Le terrain sous une dalle ne dépend que de son voisinage : couvert d'une dalle fictive tout ce qui est à plus de
    300 m d'une vraie dalle (ces mailles quittent l'arbre), le terrain sous les vraies dalles doit rester le même.
    Échoue avec le départage de l'arbre seul (2 245 mailles de port_2000). Retourne les mailles sous dalle comparées."""
    X, Y = np.meshgrid(x0 + pas * (np.arange(z.shape[1]) + 0.5), y0 + pas * (np.arange(z.shape[0]) + 0.5))
    dalles = shapely.union_all([g for g, _ in surfaces])
    fictive = shapely.box(x0, y0, x0 + pas * z.shape[1], y0 + pas * z.shape[0]).difference(dalles.buffer(300.0))
    sous = shapely.contains_xy(dalles, X, Y)
    assert np.array_equal(sol(z, pas, x0, y0, surfaces + [(fictive, 1e6)])[sous], sol(z, pas, x0, y0, surfaces)[sous]),         "sol : le terrain sous une dalle dépend de mailles lointaines"
    return int(sous.sum())


def aux_noeuds(mailles: np.ndarray) -> np.ndarray:
    """Cotes aux coins des mailles : moyenne des quatre mailles voisines. Calculées sur toute la zone, donc
    identiques au bord commun de deux tuiles ; au bord de la zone, la maille du bord se prolonge."""
    bord = np.pad(mailles, 1, mode="edge")
    return (bord[:-1, :-1] + bord[1:, :-1] + bord[:-1, 1:] + bord[1:, 1:]) / 4


def fond(noeuds: np.ndarray, pas: float, x0: float, y0: float, geometrie) -> float:
    """Cote où s'arrête un parement : le sol le plus bas à moins d'une maille et demie, moins l'enfouissement."""
    x_min, y_min, x_max, y_max = geometrie.bounds
    c = slice(max(int((x_min - x0) / pas) - 1, 0), int((x_max - x0) / pas) + 3)
    l = slice(max(int((y_min - y0) / pas) - 1, 0), int((y_max - y0) / pas) + 3)
    X, Y = np.meshgrid(x0 + pas * np.arange(noeuds.shape[1])[c], y0 + pas * np.arange(noeuds.shape[0])[l])
    return float(noeuds[l, c][shapely.dwithin(shapely.points(X, Y), geometrie, 1.5 * pas)].min()) - ENFOUISSEMENT


def cote_dessus(haut: float, pente, x, y):
    """Cote du dessus d'une pièce en (x, y) : `haut`, ou pour une cale le plan incliné de sa tête, à `haut`, à son
    pied (pente = tête, pied, cote du pied : celle du MNT maître, outils/monde_s57/fonds.py)."""
    if pente is None:
        return haut + 0 * x
    tete, pied, bas = pente
    t = ((x - tete[0]) * (pied - tete)[0] + (y - tete[1]) * (pied - tete)[1]) / ((pied - tete) ** 2).sum()
    return haut + np.clip(t, 0.0, 1.0) * (bas - haut)


def pieces_cotees(maitre, fiche: dict, z: np.ndarray, pas: float, x0: float, y0: float) -> tuple:
    """Nœuds du terrain 3D et pièces à construire, chacune suivie de la cote où elle s'arrête : un ouvrage descend
    jusqu'au terrain 3D ; le bâti, posé sur les plates-formes, jusqu'au sol du MNT maître ; un flottant, jusqu'à
    son tirant d'eau ; un tablier, jusqu'à son dessous."""
    noeuds, sol_maitre = aux_noeuds(sol(z, pas, x0, y0, plateformes(maitre))), aux_noeuds(z)
    return noeuds, [(*piece, -TIRANT_PONTON if piece[1] == "flottant" else
                     piece[2] - EPAISSEUR_TABLIER if piece[1] == "tablier" else
                     fond(sol_maitre if piece[1] == "bati" else noeuds, pas, x0, y0, piece[3]))
                    for piece in ouvrages(maitre, fiche["niveaux"]["pm95"])]


def jours(pieces: list[tuple], pentes: dict, noeuds: np.ndarray, pas: float, x0: float, y0: float) -> list[str]:
    """Jours au bord des dalles, un texte par dalle et par cause. Tous les PAS_JOUR le long du bord de chaque dalle :
    ce qui la jouxte au-dehors (une autre dalle, sinon le terrain 3D, au plus bas des quatre nœuds de la maille) est
    aussi haut qu'elle, ou bien un parement posé sur ce bord va du dessus de la dalle jusqu'à ce plancher. Les
    flottants, cotés depuis l'eau, et les tabliers, en l'air, n'y entrent pas."""
    pieces = [piece for piece in pieces if piece[1] not in ("flottant", "tablier")]
    dalles = [(i, h, g) for i, _, h, g, matiere, _ in pieces if matiere is None and g.geom_type == "Polygon"]
    murs = [(i, h, bas, g) for i, _, h, g, matiere, bas in pieces if matiere is not None]
    arbre_dalles, arbre_murs = shapely.STRtree([d[2] for d in dalles]), shapely.STRtree([m[3] for m in murs])
    trouves = {}
    for id_monde, haut, surface in dalles:
        c = shapely.get_coordinates(shapely.get_parts(shapely.segmentize(surface.boundary, PAS_JOUR)))
        a, b = c[:-1], c[1:]
        garde = np.hypot(*(b - a).T) > 1e-6   # d'un anneau au suivant, et sommets doubles
        p, n = (a + b)[garde] / 2, (0.05 * (b - a)[:, ::-1] * (1, -1) / np.hypot(*(b - a).T)[:, None])[garde]
        dehors = np.where(shapely.contains_xy(surface, *(p + n).T)[:, None], p - n, p + n)   # à 5 cm du bord
        for (x, y), (xd, yd) in zip(p, dehors):
            dessus = float(cote_dessus(haut, pentes.get(id_monde), x, y))
            voisines = [dalles[k] for k in arbre_dalles.query(shapely.Point(xd, yd), predicate="intersects")]
            l, k = int((yd - y0) / pas), int((xd - x0) / pas)
            plancher = max((float(cote_dessus(h, pentes.get(i), xd, yd)) for i, h, _ in voisines),
                           default=float(noeuds[l:l + 2, k:k + 2].min()))
            if plancher >= dessus - 1e-3:
                continue
            ici = [murs[k] for k in arbre_murs.query(shapely.Point(x, y), predicate="dwithin", distance=0.01)]
            hauts = {i: float(cote_dessus(h, pentes.get(i), x, y)) for i, h, bas, _ in ici if bas <= plancher}
            if max(hauts.values(), default=plancher) < dessus - 1e-3:
                cause = max(hauts, key=hauts.get, default="aucun parement")
                trouves.setdefault((id_monde, cause), []).append((dessus - hauts.get(cause, plancher), x, y))
    return [f"{id_monde} sur {len(cas) * PAS_JOUR:.0f} m, jour de {max(cas)[0]:.2f} m au plus vers "
            f"({max(cas)[1]:.0f} ; {max(cas)[2]:.0f}), {cause}" for (id_monde, cause), cas in sorted(trouves.items())]


def morceaux(geometrie, matiere, i: int, j: int) -> list:
    """Parties simples de la géométrie dans la tuile (i, j), en coordonnées locales à son coin sud-ouest. Un point
    appartient à la tuile de ses indices ; un simple contact d'une ligne ou d'une surface avec le bord ne compte pas.
    Une ligne est parcourue matière à droite : Blender tourne la face du parement vers la gauche.
    shortcut: une ligne posée exactement sur un bord de tuile sort dans les deux tuiles ; à traiter si un maître en a.
    """
    origine, dimension = np.array([i * COTE, j * COTE]), shapely.get_dimensions(geometrie)
    if dimension == 0:
        parties = [geometrie] if (geometrie.x // COTE, geometrie.y // COTE) == (i, j) else []
    else:
        coupe = shapely.intersection(geometrie, shapely.box(*origine, *(origine + COTE)))
        parties = [p for p in shapely.get_parts(shapely.get_parts(coupe))
                   if shapely.get_dimensions(p) == dimension and not p.is_empty]
    for k, partie in enumerate(parties if dimension == 1 else ()):
        a, b = shapely.get_coordinates(partie)[:2]
        droite = (a + b) / 2 + 0.01 * np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a))   # à 1 cm de la ligne
        if not shapely.contains_xy(matiere, *droite):
            parties[k] = partie.reverse()
    return [shapely.transform(p, lambda xy: xy - origine) for p in parties]


def decouper(zone: str, fiche: dict, maitre: dict, z: np.ndarray, pas: float, x0: float, y0: float) -> dict:
    """Premier temps : écrit pour chaque tuile qui a une 3D sa grille d'altitude, ses placements et les entrées de
    Blender ; rend la description de la zone passée à Blender, dont les tuiles telles que les liste l'index."""
    intermediaire, sortie, modeles = BUILD / "monde_3d" / zone, BUILD / "godot" / "tuiles", BUILD / "godot" / "remarquables"
    for dossier in (intermediaire, sortie, modeles):
        shutil.rmtree(dossier, ignore_errors=True)
    zh, n = fiche["niveaux"]["zh"], round(COTE / pas)
    noeuds, pieces = pieces_cotees(maitre, fiche, z, pas, x0, y0)
    marges = np.pad(noeuds, 1, mode="edge")   # un rang de nœuds de plus autour de chaque tuile, pour ses normales
    palette, image_sol, flancs = {}, None, {}
    if "habillage" in fiche:   # sol dessiné : tabliers mesurés là où la BD ORTHO les montre (pont fermé)
        palette, image_sol = habillage.preparer(
            fiche, maitre, [g for i, c, _, g, m, _ in pieces if c == "tablier" and m is None and i not in OUVERTURES]
            + [o["geometry"] for o in maitre["BRIDGE_A"]], noeuds, pas, x0, y0)
        flancs = habillage.materiaux(maitre)
    sol_monde, tuiles, cales = sol_visible(maitre, noeuds, pas, x0, y0), [], pentes(maitre)
    poses = placements(maitre, sol_monde, fiche["niveaux"], (x0, y0, x0 + pas * z.shape[1], y0 + pas * z.shape[0]))
    catalogue, grues = banque_choisir.catalogue(), {o["id_monde"]: o for o in maitre["CRANES_P"]}
    modeles.mkdir(parents=True)
    for p in poses:
        if p["id_monde"] in grues:   # modèle de la banque portuaire, à l'échelle de la hauteur de la grue
            echelle = ((grues[p["id_monde"]]["HEIGHT"] + fiche["niveaux"]["pm95"] - p["cote"])
                       / catalogue[p["modele"]]["dimensions"]["hauteur"])
            (BUILD / "godot" / p["fichier"]).write_bytes(banque_portuaire.glb(p["modele"], echelle))
        else:
            shutil.copyfile(BANQUE / p["fichier"], BUILD / "godot" / p["fichier"])
    # Bâti collé : un .glb par tuile, livré comme un remarquable et posé au coin de sa tuile (en tête du fichier).
    # Hors de l'emprise du MNT (maître plus étendu que la zone, pyramide) le sol du monde n'est pas connu : le bâtiment
    # n'est pas construit ici (motif « hors des tuiles écrites »), monde.py le construit.
    x1, y1 = x0 + pas * z.shape[1], y0 + pas * z.shape[0]

    def tuile_de(x, y):
        i, j = int(x // COTE), int(y // COTE)
        return ((i, j), (i * COTE, j * COTE)) if x0 <= i * COTE < x1 and y0 <= j * COTE < y1 else (None, None)

    batis, registre = bati.construire(
        maitre, fiche["niveaux"]["pm95"], sol_monde,
        [(p["id_monde"], p["modele"], poser(emprise_sol(BANQUE / p["fichier"]), *p["position"], p["rotation_deg"]))
         for p in poses if p["id_monde"] not in grues], tuile_de, ENFOUISSEMENT)
    for (i, j), octets in batis.items():
        (modeles / f"bati_{i}_{j}.glb").write_bytes(octets)
    rayon = rayons(maitre)
    ajouts, registre_decor = {}, {}   # habillage : placements du décor et du mobilier, par tuile
    if "habillage" in fiche:
        tetes = tetes_ducs([(o["id_monde"], o["geometry"].x, o["geometry"].y, o["CATMOR"], o["x3d_hauteur"])
                            for o in maitre["MORFAC_P"]])
        sorties, registre_decor = decor.construire(
            fiche, maitre, sol_monde, palette, {o["id_monde"]: (o["geometry"].x, o["geometry"].y, tetes[o["id_monde"]])
                                                for o in maitre["MORFAC_P"] if o["id_monde"] in tetes},
            RAYONS["MORFAC"], COTE)
        for i, j, pose, octets in sorties:
            (BUILD / "godot" / pose["fichier"]).write_bytes(octets)
            ajouts.setdefault((i, j), []).append(pose)
        for i, j, pose in decor.portiques(fiche, sol_monde, COTE):   # modèle de la banque, livré tel quel
            shutil.copyfile(BANQUE / pose["fichier"], BUILD / "godot" / pose["fichier"])
            ajouts.setdefault((i, j), []).append(pose)

    def en_pente(morceau, id_monde, haut, i, j):
        """Morceau d'une cale : chaque sommet reçoit sa cote sur le plan incliné (coordonnées à trois composantes)."""
        if id_monde not in cales:
            return morceau
        return shapely.transform(shapely.force_3d(morceau), lambda p: np.column_stack([p[:, :2], cote_dessus(
            haut, cales[id_monde], p[:, 0] + i * COTE, p[:, 1] + j * COTE)]), include_z=True)

    for i in range(int(x0 // COTE), int(x0 // COTE) + z.shape[1] // n):
        for j in range(int(y0 // COTE), int(y0 // COTE) + z.shape[0] // n):
            l, c = round((j * COTE - y0) / pas), round((i * COTE - x0) / pas)
            terrain = marges[l:l + n + 3, c:c + n + 3]
            entites = [{"type": "Feature",
                        "geometry": json.loads(shapely.to_geojson(en_pente(morceau, id_monde, haut, i, j))),
                        "properties": {"id_monde": id_monde, "categorie": categorie, "haut": haut, "bas": bas,
                                       "materiau": flancs.get(id_monde, categorie) if categorie == "ouvrage"
                                       else categorie,
                                       **({"rayon": rayon[id_monde]}
                                          if morceau.geom_type == "Point" else {})}}
                       for id_monde, categorie, haut, geometrie, matiere, bas in pieces
                       for morceau in morceaux(geometrie, matiere, i, j)]
            mobilier = [{**p, "position": [p["position"][0] - i * COTE, p["position"][1] - j * COTE]}
                        for p in poses if (p["position"][0] // COTE, p["position"][1] // COTE) == (i, j)]
            if (i, j) in batis:
                mobilier.append({"id_monde": f"bati_{i}_{j}", "modele": "bati",
                                 "fichier": f"remarquables/bati_{i}_{j}.glb", "position": [0.0, 0.0],
                                 "rotation_deg": 0.0, "reference_cote": "absolue", "cote": 0.0,
                                 **DRAPEAUX, "collision": False})
            mobilier += ajouts.get((i, j), [])
            if terrain[1:-1, 1:-1].max() < zh and not entites and not mobilier:
                continue   # entièrement sous le zéro hydrographique et sans ouvrage : pas de 3D (§ 7.5.2)
            entrees = {"sol.bin": terrain.astype("<f4").tobytes(),
                       "maitre.geojson": texte({"type": "FeatureCollection", "features": entites})}
            if image_sol:
                entrees["sol.png"] = image_sol((i * COTE, j * COTE, (i + 1) * COTE, (j + 1) * COTE))
            fichiers = {"altitude.bin": z[l:l + n, c:c + n].astype("<f4").tobytes(),
                        "altitude.json": texte({
                            "format": FORMAT, "fichier": "altitude.bin", "type": "float32", "boutisme": "petit",
                            "colonnes": n, "lignes": n, "pas_m": pas, "origine": {"x": i * COTE, "y": j * COTE},
                            "calage": "centre_de_maille", "ordre_lignes": "sud_vers_nord", "unite": "m",
                            "reference": "niveau moyen"})}
            if mobilier:
                fichiers["mobilier.json"] = texte({"format": FORMAT, "placements": mobilier})
            nom = f"{i}_{j}"
            for dossier, contenus in ((intermediaire / nom, entrees), (sortie / str(COTE) / nom, fichiers)):
                dossier.mkdir(parents=True)
                for fichier, contenu in contenus.items():
                    (dossier / fichier).write_bytes(contenu)
            tuiles.append({"i": i, "j": j, "dossier": f"{COTE}/{nom}", "source": "base" if zone == "base" else "patch",
                           # terrain.glb en premier : Phileas ne lit que les images du premier .glb (en tête)
                           "fichiers": ["terrain.glb", *sorted({*fichiers, *(
                               "flottants.glb" if e["properties"]["categorie"] == "flottant" else "ouvrages.glb"
                               for e in entites)})]})

    # Vue oblique de contrôle : vers le centre des ouvrages, depuis le large (côté du barycentre des mailles sous le
    # zéro hydrographique), à 1,2 fois la diagonale de leur emprise ; sans ouvrage, toute la zone. ESTIME (cadrage).
    emprise = [x0, y0, x0 + pas * z.shape[1], y0 + pas * z.shape[0]]
    x_min, y_min, x_max, y_max = shapely.total_bounds([piece[3] for piece in pieces if piece[1] == "ouvrage"]
                                                      or [shapely.box(*emprise)])
    cible = np.array([(x_min + x_max) / 2, (y_min + y_max) / 2])
    l, c = np.nonzero(z < zh)
    large = np.array([x0 + pas * (c.mean() + 0.5), y0 + pas * (l.mean() + 0.5)]) - cible
    description = {"sortie": str(sortie / str(COTE)), "apercus": str(BUILD / "apercus" / zone), "cote_m": COTE,
                   "pas_m": pas, "zh": zh, "emprise": emprise,
                   "tuiles": tuiles, "vues": fiche.get("vues_3d", {}), "palette": palette,
                   # couleurs unies de l'habillage, en facteurs linéaires : flancs par classe, tabliers, pontons, pieux
                   "couleurs": {materiau: [*bati.lineaire(palette[classe]["couleur"]), 1.0] for materiau, classe in (
                       *((f"parement_{c}", c) for c in ("quai", "digue", "cale", "appontement")),
                       ("tablier", "tablier"), ("flottant", "ponton"), ("pieu", "pieu")) if classe in palette},
                   "vue": {"cible": cible.tolist(), "large": (large / np.hypot(*large)).tolist(),
                           "recul": 1.2 * float(np.hypot(x_max - x_min, y_max - y_min))}}
    (intermediaire / "zone.json").write_bytes(texte(description))
    (intermediaire / "bati.json").write_bytes(texte(registre))   # pour le contrôle : où est chaque bâtiment
    (intermediaire / "decor.json").write_bytes(texte(registre_decor))   # pour le contrôle : décor et mobilier posés
    return description


def lire_glb(chemin: Path) -> tuple[dict[str, np.ndarray], int]:
    """Relit un .glb : positions (Est, Nord, haut) des sommets de chaque nœud à maillage, dans le repère de la tuile,
    et nombre de triangles. glTF est « +Y up » : X = Est, Y = haut, −Z = Nord (§ 7.3.3)."""
    octets = chemin.read_bytes()
    magie, _, longueur, taille_json = struct.unpack_from("<4sIII", octets)
    assert magie == b"glTF" and longueur == len(octets), f"{chemin} : pas un .glb entier"
    gltf, binaire = json.loads(octets[20:20 + taille_json]), octets[20 + taille_json + 8:]
    noeuds = {}
    for noeud in gltf["nodes"]:
        assert not {"translation", "rotation", "scale", "matrix"} & set(noeud), f"{chemin} : {noeud['name']} déplacé"
        if "mesh" in noeud:
            p = np.concatenate([tableau(gltf, binaire, primitive["attributes"]["POSITION"])
                                for primitive in gltf["meshes"][noeud["mesh"]]["primitives"]])
            noeuds[noeud["name"]] = np.column_stack([p[:, 0], -p[:, 2], p[:, 1]]).astype(float)
    triangles = sum(gltf["accessors"][primitive["indices"]]["count"] // 3
                    for maillage in gltf["meshes"] for primitive in maillage["primitives"])
    return noeuds, triangles


def controler(zone: str, fiche: dict, maitre: dict) -> None:
    """Relit les fichiers produits et arrête à la première anomalie (§ 7.10.1 pour ce qui touche la 3D)."""
    def ok(condition, libelle: str) -> None:
        if not condition:
            raise AssertionError(libelle)
        print("  ok :", libelle)

    racine = BUILD / "godot"
    monde = json.loads((racine / "monde.json").read_text(encoding="utf-8"))
    tuiles = {(t["i"], t["j"]): t for t in json.loads(
        (racine / "tuiles" / "index.json").read_text(encoding="utf-8"))["niveaux"][str(COTE)]}
    dossiers = {cle: racine / "tuiles" / t["dossier"] for cle, t in tuiles.items()}
    ok({p.name for p in (racine / "tuiles" / str(COTE)).iterdir()} == {f"{i}_{j}" for i, j in tuiles}
       and all({p.name for p in dossiers[cle].iterdir()} == set(t["fichiers"]) for cle, t in tuiles.items())
       and monde["emprise"] == fiche["emprise"] and monde["niveaux"]["zh"] == fiche["niveaux"]["zh"],
       f"index cohérent avec les fichiers : {len(tuiles)} tuiles de {COTE} m, monde.json à l'emprise de la fiche")

    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as mnt:
        z, egales = mnt.read(1), True
        for cle, dossier in dossiers.items():
            e = json.loads((dossier / "altitude.json").read_text(encoding="utf-8"))
            grille = np.fromfile(dossier / e["fichier"], "<f4").reshape(e["lignes"], e["colonnes"])
            l, c = mnt.index(e["origine"]["x"], e["origine"]["y"] + e["lignes"] * e["pas_m"])   # coin nord-ouest
            egales &= ((e["origine"]["x"], e["origine"]["y"]) == (cle[0] * COTE, cle[1] * COTE)
                       and e["ordre_lignes"] == "sud_vers_nord"
                       and np.array_equal(grille[::-1], z[l:l + e["lignes"], c:c + e["colonnes"]]))
    ok(egales, "grille d'altitude de chaque tuile égale au MNT maître, à sa place")

    def bord(sommets, axe, valeur):
        """Sommets du bord d'une tuile (coordonnée le long du bord, cote), uniques au millimètre et triés."""
        return np.unique(np.round(sommets[np.abs(sommets[:, axe] - valeur) < 1e-3][:, [1 - axe, 2]], 3), axis=0)

    def memes(a, b):
        return a.shape == b.shape and np.abs(a - b).max() < 2e-3

    terrains, poids = {}, {}
    for cle, dossier in dossiers.items():
        noeuds, triangles = lire_glb(dossier / "terrain.glb")
        (terrains[cle],), poids[cle] = noeuds.values(), [triangles, 0]
    ok(all((s[:, :2] >= -1e-3).all() and (s[:, :2] <= COTE + 1e-3).all() for s in terrains.values()),
       "terrain de chaque tuile dans son carré")
    voisines = [(a, b, axe) for a in terrains for axe, b in enumerate(((a[0] + 1, a[1]), (a[0], a[1] + 1)))
                if b in terrains]
    ok(voisines and all(memes(bord(terrains[a], axe, COTE), bord(terrains[b], axe, 0.0)) for a, b, axe in voisines),
       f"sommets de bord du terrain identiques entre tuiles voisines ({len(voisines)} bords communs)")

    # Ouvrages : chaque sommet sur un sommet du maître, ou sur la coupe d'une tuile et alors sur l'objet ; chaque
    # sommet du maître retrouvé ; dessus à sa cote. Un pieu se juge à son axe.
    # Un ponton ou une passerelle se juge à son bord, à une demi-largeur de son axe (en deçà sur une coupe) ; un pont
    # ouvert, ramené fermé autour de son pivot.
    larges = ({o["id_monde"]: LARGEUR_PONTON / 2 for o in maitre["PONTON_L"]}
              | {i: LARGEUR_PASSERELLE / 2 for i in passerelles(maitre)})
    ouverts = {}   # {id_monde: sommets du tablier d'un pont, là où il est construit}
    par_id = {o["id_monde"]: o["geometry"] for objets in maitre.values() for o in objets}
    attendus = {id_monde: haut for id_monde, _, haut, _, _ in ouvrages(maitre, fiche["niveaux"]["pm95"])}
    vus, dans_carre, ecart, ecart_cote, fichiers = {}, True, 0.0, 0.0, {}
    for (i, j), dossier in dossiers.items():
        for fichier in ("ouvrages.glb", "flottants.glb"):
            if not (dossier / fichier).exists():
                continue
            noeuds, triangles = lire_glb(dossier / fichier)
            poids[i, j][1] += triangles
            for nom, sommets in noeuds.items():
                id_monde, local = nom.removesuffix("-colonly"), sommets[:, :2]
                geometrie, monde_xy = par_id[id_monde], sommets[:, :2] + (i * COTE, j * COTE)
                marge = 1e-3 + (rayons(maitre)[id_monde] if geometrie.geom_type == "Point" else 0.0)
                dans_carre &= (local >= -marge).all() and (local <= COTE + marge).all()
                if id_monde in OUVERTURES:
                    x, y, angle = OUVERTURES[id_monde]
                    ouverts.setdefault(id_monde, []).append(sommets + (i * COTE, j * COTE, 0.0))
                    monde_xy = shapely.get_coordinates(tourner(shapely.multipoints(monde_xy), x, y, -angle))
                ecart_cote = max(ecart_cote, abs(sommets[:, 2].max() - attendus[id_monde]))
                vus.setdefault(id_monde, []).append(monde_xy)
                fichiers.setdefault(id_monde, set()).add(fichier)
                if geometrie.geom_type == "Point":
                    axe = np.unique(np.round(monde_xy, 4), axis=0).mean(axis=0)
                    ecart = max(ecart, float(np.hypot(*(axe - (geometrie.x, geometrie.y)))))
                    continue
                points = shapely.points(monde_xy)
                coupe = (np.abs(local) < 1e-3).any(axis=1) | (np.abs(local - COTE) < 1e-3).any(axis=1)
                if id_monde in larges:
                    au_bord = shapely.distance(points, geometrie) - larges[id_monde]
                    ecart = max(ecart, np.where(coupe, np.maximum(au_bord, 0.0), np.abs(au_bord)).max())
                else:
                    ecart = max(ecart, np.where(coupe, shapely.distance(points, geometrie), shapely.distance(
                        points, shapely.multipoints(shapely.get_coordinates(geometrie)))).max())
    for id_monde, paquets in vus.items():
        if par_id[id_monde].geom_type != "Point":
            ecart = max(ecart, shapely.distance(shapely.points(shapely.get_coordinates(par_id[id_monde])),
                                                shapely.multipoints(np.concatenate(paquets))).max()
                        - larges.get(id_monde, 0.0))
    flottants = {id_monde for id_monde, categorie, *_ in ouvrages(maitre, fiche["niveaux"]["pm95"])
                 if categorie == "flottant"}
    ok(dans_carre, "ouvrages de chaque tuile dans son carré")
    ok(set(attendus) == set(vus) and ecart < ECART_MAX
       and all((fichiers[i] == {"flottants.glb"}) == (i in flottants) for i in vus),
       f"{len(attendus)} ouvrages, nommés par leur id_monde, à leur position du maître : écart max "
       f"{ecart * 1000:.2f} mm ; {len(flottants)} flottants à part, bord à {LARGEUR_PONTON / 2:g} m de leur axe ; "
       f"{len(passerelles(maitre))} passerelles, bord à {LARGEUR_PASSERELLE / 2:g} m ; {len(ouverts)} pont(s) "
       "ouvert(s), sur son emprise du maître une fois ramené fermé autour de son pivot")
    ok(ecart_cote < 1e-3, f"dessus de chaque ouvrage à sa cote (x3d_hauteur, HEIGHT des amers sans modèle, tête "
                          f"ESTIME d'un duc-d'Albe non coté, franc-bord d'un ponton) : écart max "
                          f"{ecart_cote * 1000:.3f} mm")
    for id_monde, paquets in sorted(ouverts.items()):   # ce qui reste du pont au-dessus de son passage, lu au maillage
        (x, y, angle), tablier = OUVERTURES[id_monde], np.concatenate(paquets)
        reste = par_id[id_monde].intersection(shapely.MultiPoint(tablier[:, :2]).convex_hull)
        print(f"  {id_monde}, pont ouvert, tourné de {angle:g}° autour de ({x:.2f} ; {y:.2f}) : tablier de "
              f"{tablier[:, 2].min():.2f} à {tablier[:, 2].max():.2f} m ; il ne couvre plus que {reste.area:.0f} m² des "
              f"{par_id[id_monde].area:.0f} m² de son emprise fermée, tous à moins de "
              f"{np.hypot(*(shapely.get_coordinates(reste) - (x, y)).T).max():.1f} m du pivot (son bout est à "
              f"{np.hypot(*(shapely.get_coordinates(par_id[id_monde]) - (x, y)).T).max():.1f} m) ; aucune hauteur "
              "libre : le passage est ouvert (§ 7.9.2)")
    # Jours : sur les pièces passées à Blender (leurs positions et leurs dessus viennent d'être relus dans les .glb).
    noeuds, pieces = pieces_cotees(maitre, fiche, z[::-1], mnt.res[0], *mnt.bounds[:2])
    ouverts = jours(pieces, pentes(maitre), noeuds, mnt.res[0], *mnt.bounds[:2])
    ok(not ouverts, "aucun jour au bord d'une dalle (voisin aussi haut, ou parement jusqu'à lui)"
       + "".join("\n    " + cas for cas in ouverts))

    # Remarquables : relus dans mobilier.json et remarquables/, posés comme le dit le contrat, puis comparés au maître
    # et à la bibliothèque, placée comme elle se plaçait (X à l'Est vrai, Z au Sud vrai, origine à la position de sa
    # fiche) par PROJ, et non par le module géo qui a posé.
    proj, sol = pyproj.Proj(REGION["projection"]["proj"]), sol_visible(maitre, noeuds, mnt.res[0], *mnt.bounds[:2])
    niveaux, objets = fiche["niveaux"], {o["id_monde"]: o for couche in maitre.values() for o in couche}
    pm95, catalogue = niveaux["pm95"], json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))
    poses = {p["id_monde"]: (p, np.array([i * COTE, j * COTE]) + p["position"])
             for (i, j), dossier in dossiers.items() if (dossier / "mobilier.json").exists()
             for p in json.loads((dossier / "mobilier.json").read_text(encoding="utf-8"))["placements"]}
    colles = {i: p for i, (p, _) in poses.items() if p["modele"] == "bati"}   # bâti collé : contrôlé à part
    grues = {i: pose for i, pose in poses.items()   # modèles de la banque portuaire : contrôlés à part
             if catalogue.get(pose[0]["modele"], {}).get("categorie") == "portuaire"}
    habilles = {i: p for i, (p, _) in poses.items() if p["modele"] in ("decor", "mobilier")}   # contrôlés à part
    portiques = {i: pose for i, pose in poses.items()   # décor de l'habillage tiré de la banque : contrôlé à part
                 if catalogue.get(pose[0]["modele"], {}).get("categorie") == "mobilier"}
    poses = {i: pose for i, pose in poses.items()
             if i not in colles and i not in grues and i not in habilles and i not in portiques}
    nombre = Counter(p["modele"] for p, _ in poses.values())
    sources = Counter(catalogue[p["modele"]].get("variante_de", p["modele"]) for p, _ in poses.values())
    contenus = {o["id_monde"]: o["x3d_dans"] for o in objets.values() if o.get("x3d_dans") is not None}
    posees = {}   # {id_monde: sommets du modèle posé (x, y, cote)}

    def cime(id_monde: str, point) -> tuple[float, float]:
        """Cote du plus haut sommet du modèle posé pour un objet, et distance du point à son aplomb ; d'un modèle
        qui représente plusieurs objets, sa partie à moins de ACCROCHAGE du point."""
        pose = posees[id_monde]
        if id_monde in contenus.values():
            pose = pose[np.hypot(*(pose[:, :2] - point).T) < ACCROCHAGE]
        haut = pose[pose[:, 2] > pose[:, 2].max() - 1e-3]
        return float(haut[:, 2].max()), float(np.hypot(*(haut[:, :2].mean(axis=0) - point)))

    ecart, ecart_cap, ecart_place, lignes, mal, foyers, sans_fiche = 0.0, 0.0, 0.0, [], [], [], []
    listes = {titre: [] for titre in (
        f"sommets à plus de {ECART_SOMMET:g} m de la cote du maître (HEIGHT + PM du coefficient 95), modèles non retouchés",
        f"sol du monde au point à plus de {ECART_SOMMET:g} m de l'altitude de sol de la fiche du modèle (poses que la "
        "fiche place)",
        "caps corrigés par la fiche de zone : place de la bibliothèque tournée d'autant autour du point",
        "pied des immeubles sans jupe d'un groupe, face au sol du monde (ils ne comptent pas parmi les remarquables en "
        "l'air)",
        "dessus de la plate-forme du modèle (fiche du modèle) face au dessus de l'ouvrage du maître qui le porte",
        "objets dans le modèle d'un autre (x3d_dans) : sommet du modèle près de leur point, face à leur sommet au maître")}
    sommets_hors, sols_hors, corriges, immeubles, dessus, dans_autre = listes.values()
    for id_monde, (p, xy) in sorted(poses.items()):
        o, modele, entree = objets[id_monde], p["modele"], catalogue[p["modele"]]
        corps = lire_glb(racine / p["fichier"])[0]["corps"]   # (Est, Nord, haut) à cap nul, depuis l'origine
        pose = posees[id_monde] = np.column_stack([shapely.get_coordinates(poser(
            shapely.multipoints(corps[:, :2]), *xy, p["rotation_deg"])), p["cote"] + corps[:, 2]])
        lon, lat = proj(*xy, inverse=True)
        ecart = max(ecart, float(np.hypot(*(xy - (o["geometry"].x, o["geometry"].y)))))
        vrai = (p["rotation_deg"] + proj.get_factors(lon, lat).meridian_convergence) % 360.0
        ecart_cap = max(ecart_cap, abs((vrai - (o["x3d_cap"] or 0.0) + 180.0) % 360.0 - 180.0))
        ici, de_fiche = float(sol(np.array([xy[0]]), np.array([xy[1]]))[0]), ""
        nom = entree.get("variante_de", modele)
        # zone sans bibliothèque, modèle fait de zéro (banque_remarquables_neufs) : rien à quoi comparer
        if "bibliotheque" in fiche.get("sources", {}) and not catalogue[nom]["provenance"].startswith("modélisé de zéro"):
            source = SOURCES / fiche["sources"]["bibliotheque"] / nom / nom
            lieu = json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))["position"]
            g, (binaire,) = lire_gltf(source.with_suffix(".glb"))
            v = np.concatenate([tableau(g, binaire, q["attributes"]["POSITION"]) for q in g["meshes"][0]["primitives"]
                                ]).astype(float) * entree["charte"].get("echelle", 1.0)
            origine = np.array(proj(lieu["lon"], lieu["lat"]))
            if (sources[nom] > 1 or nom != modele) and np.hypot(*(origine - xy)) > ECART_MAX:
                origine = xy   # autre pose d'un modèle posé plusieurs fois, ou variante : la fiche ne la place pas
                sans_fiche.append(id_monde)
            else:
                sol_fiche = lieu["altitude_sol_ign69_m"] - niveaux["nm_ign69"]
                de_fiche = f", fiche {sol_fiche:.2f} m ({ici - sol_fiche:+.2f})"
                if abs(ici - sol_fiche) > ECART_SOMMET:
                    sols_hors.append(f"{id_monde} {modele} : sol du monde {ici:.2f} m, fiche {sol_fiche:.2f} m, écart "
                                     f"{ici - sol_fiche:+.2f} m ; origine posée à {p['cote']:.2f} m "
                                     f"({p['reference_cote']})")
            g_ = np.radians(proj.get_factors(lieu["lon"], lieu["lat"]).meridian_convergence)
            place = np.column_stack([origine[0] + v[:, 0] * np.cos(g_) + v[:, 2] * np.sin(g_),   # Nord vrai = −Z
                                     origine[1] + v[:, 0] * np.sin(g_) - v[:, 2] * np.cos(g_), p["cote"] + v[:, 1]])
            tourne = ((o["x3d_cap"] or 0.0) - entree["charte"]["cap_deg"]) % 360.0
            if tourne:
                place[:, :2] = shapely.get_coordinates(poser(shapely.multipoints(place[:, :2] - xy), *xy, tourne))
                corriges.append(f"{id_monde} {modele} : {o['x3d_cap']:g}° au maître pour "
                                f"{entree['charte']['cap_deg']:g}° d'après la fiche du modèle")
            ecart_place = max(ecart_place, float(np.linalg.norm(pose - place, axis=1).max())
                              if len(pose) == len(place) else np.inf)
            plateforme = re.search(r"plateforme à ([\d,]+) m", lieu.get("note", ""))
            porteur = objets.get(o["id_support"], {}).get("x3d_hauteur")
            if plateforme and porteur is not None:
                haut = p["cote"] + float(plateforme[1].replace(",", "."))
                dessus.append(f"{id_monde} {modele} : plate-forme à {haut:.2f} m ({plateforme[1]} m sur l'origine), "
                              f"{o['id_support']} à {porteur:.2f} m, sol du monde au point {ici:.2f} m : "
                              f"{haut - porteur:+.2f} m")
        sommet, au_maitre = cime(id_monde, xy)[0], "sans sommet au maître"
        if o["HEIGHT"] is not None:
            au_maitre = f"maître {o['HEIGHT'] + pm95:.2f} m ({sommet - o['HEIGHT'] - pm95:+.2f})"
            if abs(sommet - o["HEIGHT"] - pm95) > ECART_SOMMET:
                sommets_hors.append(f"{id_monde} {modele} : sommet à {sommet:.2f} m, {au_maitre}")
        # Bas du modèle posé : `sous`, ce dont il passe sous le sol du monde (négatif : au-dessus) ; `cache`, le même
        # face aux plus basses mers là où le sol est plus bas qu'elles : ce qui reste sous l'eau ne se voit jamais.
        points, de_jupe = bas(racine / p["fichier"])
        au_sol = shapely.get_coordinates(poser(shapely.multipoints(points[:, :2]), *xy, p["rotation_deg"]))
        sous = sol(au_sol[:, 0], au_sol[:, 1]) - p["cote"] - points[:, 2]
        cache = np.maximum(sous, niveaux["zh"] - p["cote"] - points[:, 2])
        if de_jupe.any():
            jupe = f"bas de la jupe {cache[de_jupe].min():.2f} m sous le sol au moins"
            if cache[de_jupe].min() < 0.0:
                mal.append(f"{id_monde} {modele} : bas de la jupe {-cache[de_jupe].min():.2f} m au-dessus du sol")
            elif sous[de_jupe].min() < 0.0:
                jupe += f" (sous le zéro hydrographique, {-sous[de_jupe].min():.2f} m au-dessus du fond au plus)"
        else:
            plus_bas = cache[points[:, 2].argmin()]
            jupe = f"sans jupe, plus bas point {abs(plus_bas):.2f} m {'sous le' if plus_bas >= 0.0 else 'au-dessus du'} sol"
            if plus_bas < 0.0 and "immeubles" not in entree["dimensions"]:
                mal.append(f"{id_monde} {modele} : {jupe}")
        if "immeubles" in entree["dimensions"]:
            pieds = sous[~de_jupe]
            immeubles.append(f"{id_monde} {modele} : en l'air sur {(pieds < -ECART_MAX).mean():.0%} du pied, de plus de "
                             f"{ECART_SOMMET:g} m sur {(pieds < -ECART_SOMMET).mean():.0%} (jusqu'à "
                             f"{max(-pieds.min(), 0.0):.2f} m) ; enterré de plus de {ECART_SOMMET:g} m sur "
                             f"{(pieds > ECART_SOMMET).mean():.0%} (jusqu'à {max(pieds.max(), 0.0):.2f} m)")
        if p["reference_cote"] == "sol" and ici < pm95:
            mal.append(f"{id_monde} : sol du monde au point à {ici:.2f} m, sous la PM du coefficient 95")
        for feu in maitre["LIGHTS_P"]:
            if feu["id_support"] == id_monde and feu["HEIGHT"] is not None:
                foyer, point = feu["HEIGHT"] + pm95, feu["geometry"]
                dans = all(len(part) and shapely.MultiPoint(part[:, :2]).convex_hull.covers(point)
                           for part in (pose[pose[:, 2] >= foyer], pose[pose[:, 2] <= foyer]))
                foyers.append((dans and foyer < sommet, f"{feu['id_monde']} à {foyer:.2f} m, {sommet - foyer:.2f} m "
                                                        f"sous le sommet de {id_monde}"))
        lignes.append(f"{id_monde} {modele} : cap {o['x3d_cap'] or 0.0:g}° vrai, {p['rotation_deg']:.2f}° grille ; "
                      f"origine à {p['cote']:.2f} m ({p['reference_cote']}), sol du monde au point {ici:.2f} m{de_fiche}"
                      f" ; {jupe} ; sommet à {sommet:.2f} m, {au_maitre}")
    for id_monde, hote in sorted(contenus.items()):
        o = objets[id_monde]
        sommet, distance = cime(hote, np.array([o["geometry"].x, o["geometry"].y]))
        dans_autre.append(f"{id_monde} dans {poses[hote][0]['modele']} ({hote}) : sommet du modèle à {sommet:.2f} m, à "
                          f"{distance:.2f} m du point du maître ; maître {o['HEIGHT'] + pm95:.2f} m "
                          f"({sommet - o['HEIGHT'] - pm95:+.2f})")
    boite = shapely.box(*(fiche["emprise"][k] for k in ("x_min", "y_min", "x_max", "y_max")))   # le MNT (decouper)
    ok(set(poses) == {o["id_monde"] for _, o in a_modele(maitre, catalogue) if boite.contains(o["geometry"])}
       and ecart < ECART_MAX and all(
        (racine / p["fichier"]).read_bytes() == (BANQUE / p["fichier"]).read_bytes() for p, _ in poses.values()),
       f"{len(poses)} remarquables posés, ceux du maître, chacun à son point : écart max {ecart * 1000:.2f} mm ; "
       f"{len(nombre)} modèles livrés, identiques à ceux de la banque" + "".join("\n    " + l for l in lignes))
    ok(ecart_cap < 1e-6, "cap de chaque remarquable : cap grille + convergence de PROJ = x3d_cap du maître (0 s'il "
                         f"est nul), écart max {ecart_cap:.1e}°")
    ok(ecart_place < ECART_MAX, "chaque modèle posé occupe la place que la bibliothèque lui donnait (origine à la "
       f"position de sa fiche, X à l'Est vrai, Z au Sud vrai), jupe comprise : écart max {ecart_place * 1000:.1f} mm "
       "sur tous les sommets ; poses que la fiche ne place pas (autre pose, variante à l'échelle), comparées à leur "
       f"point : {', '.join(sans_fiche) or 'aucune'}")
    ok(not mal, "aucun remarquable en l'air (bas de la jupe, ou plus bas point d'un modèle sans jupe, sous le sol du "
                "monde ou sous les plus basses mers, partout le long du pied) ni sous l'eau (sol au point du maître "
                "au-dessus de la PM du coefficient 95)" + "".join("\n    " + l for l in mal))
    ok(all(bon for bon, _ in foyers), f"{len(foyers)} feux portés par un remarquable, foyer sous son sommet et dans "
                                      "le modèle : " + " ; ".join(l for _, l in foyers))
    for titre, cas in listes.items():
        print(f"  {titre} : {len(cas)}" + "".join("\n    " + l for l in cas))

    print(f"  monde {monde['version']} ; tuile : version, triangles du terrain et des ouvrages, octets par fichier")
    for cle, t in sorted(tuiles.items()):
        tailles = ", ".join(f"{f} {(dossiers[cle] / f).stat().st_size}" for f in t["fichiers"])
        print(f"    {cle[0]}_{cle[1]} : {t['version']}, {poids[cle][0]} + {poids[cle][1]} triangles ; {tailles}")
    total = sum(f.stat().st_size for f in (racine / "tuiles").rglob("*") if f.is_file())
    print(f"  tuiles : {sum(a for a, _ in poids.values())} + {sum(b for _, b in poids.values())} triangles, "
          f"{total} octets")
    print("  remarquables : modèle, poses, triangles (dont 12 de collision), octets")
    triangles = {m: lire_glb(racine / "remarquables" / f"{m}.glb")[1] for m in sorted(nombre)}
    for m, n in triangles.items():
        print(f"    {m} : {nombre[m]} pose(s), {n} triangles, {(racine / 'remarquables' / f'{m}.glb').stat().st_size} "
              "octets")
    octets = sum((racine / "remarquables" / f"{m}.glb").stat().st_size for m in triangles)
    print(f"  remarquables : {sum(triangles.values())} triangles pour {len(triangles)} modèles, "
          f"{sum(nombre[m] * n for m, n in triangles.items())} une fois posés, {octets} octets ; zone, hors bâti : "
          f"{total + octets} octets")
    # Grues : le fichier livré est le modèle de la banque à l'échelle ; point, pied et sommet face au maître.
    juste, lignes = set(grues) == {o["id_monde"] for o in maitre["CRANES_P"] if o["HEIGHT"] is not None}, []
    for id_monde, (p, xy) in sorted(grues.items()):
        o, entree = objets[id_monde], catalogue[p["modele"]]
        livre, banque = (lire_glb(chemin)[0]["corps"] for chemin in (racine / p["fichier"], BANQUE / entree["chemin"]))
        echelle = (o["HEIGHT"] + pm95 - p["cote"]) / entree["dimensions"]["hauteur"]
        ici, sommet = float(sol(np.array([xy[0]]), np.array([xy[1]]))[0]), p["cote"] + livre[:, 2].max()
        juste &= (p["modele"] == banque_choisir.choisir("CRANES", o) and not p["collision"]
                  and np.hypot(*(xy - (o["geometry"].x, o["geometry"].y))) < ECART_MAX
                  and livre.shape == banque.shape and np.abs(livre - echelle * banque).max() < 1e-3
                  and abs(sommet - o["HEIGHT"] - pm95) < 1e-3 and abs(p["cote"] - ici) < 1e-3
                  and abs(livre[:, 2].min()) < 1e-6)
        lignes.append(f"{id_monde} {p['modele']} ({p['fichier']}, {lire_glb(racine / p['fichier'])[1]} triangles, "
                      f"{(racine / p['fichier']).stat().st_size} octets) : échelle {echelle:.4f}, pied à "
                      f"{p['cote']:.2f} m, sol du monde au point {ici:.2f} m, sommet à {sommet:.2f} m, maître "
                      f"{o['HEIGHT'] + pm95:.2f} m ; grand axe (flèche) au {(90.0 + (o['x3d_cap'] or 0.0)) % 360.0:g}° vrai")
    ok(juste, f"{len(grues)} grue(s), celles du maître, chacune à son point, au modèle de la banque choisi par sa "
              "classe S-57, à l'échelle uniforme de sa hauteur (sommets livrés = sommets de la banque × échelle, au "
              "millimètre), pied au sol du monde, sommet à sa cote (HEIGHT + PM du coefficient 95), sans collision"
       + "".join("\n    " + l for l in lignes))
    if "habillage" in fiche:
        controler_sol(zone, dossiers, ok)
        controler_decor(zone, fiche, maitre, habilles, sol, ok)
        controler_portiques(fiche, maitre, portiques, sol, catalogue, ok)
    controler_bati(zone, fiche, maitre, sol, colles, ok)

    # Bilan : chaque objet du maître est construit, livré par donnees_moteur.py, ou listé avec son motif.
    ecartes, devenir = non_construits(maitre, pm95), {}
    reservoirs, boite = shapely.union_all([o["geometry"] for o in maitre["SILTNK_A"]]), shapely.box(*mnt.bounds)
    for couche, liste in maitre.items():
        for o in liste:
            i, classe = o["id_monde"], couche[:6]
            sort = ("construit : ouvrages.glb ou flottants.glb" if i in vus else
                    "construit : placement d'un modèle (mobilier.json)" if i in poses or i in grues else
                    "bâti collé : construit, ou listé avec son motif (plus haut)" if couche in gabarit.BATI else
                    "livré par donnees_moteur.py : balisage.json" if balise(classe) else
                    "livré par donnees_moteur.py : obstacles.json" if classe in ("WRECKS", "UWTROC", "OBSTRN") else
                    "non posé : modèle hors du MNT de la zone (placements), monde.py le pose"
                    if o.get("x3d_modele") is not None and not boite.contains(o["geometry"]) else
                    "dans le modèle d'un autre objet (x3d_dans)" if o.get("x3d_dans") is not None else
                    # amer ponctuel d'un réservoir sans modèle (bacs d'Antifer) : son volume est le SILTNK_A qui le contient
                    "dans le réservoir du bâti collé (SILTNK_A) qui contient son point" if couche == "SILTNK_P"
                    and shapely.contains_xy(reservoirs, o["geometry"].x, o["geometry"].y) else
                    "non construit : " + ecartes[i] if i in ecartes else SANS_VOLUME.get(classe))
            devenir.setdefault(sort, Counter())[couche] += 1
    ok(None not in devenir, f"{sum(sum(n.values()) for n in devenir.values())} objets du maître, chacun construit, "
       "livré, ou listé avec son motif" + "".join(
           f"\n    {sort} : " + ", ".join(f"{couche} {n}" for couche, n in comptes.items())
           for sort, comptes in sorted(devenir.items(), key=str))
       + "".join(f"\n    {i} : non construit, {motif}" for i, motif in sorted(ecartes.items())))
    controler_manifeste(racine, ok)


def controler_sol(zone: str, dossiers: dict, ok) -> None:
    """Sol dessiné (sol.py), relu dans les .glb de chaque tuile : l'image tracée, octet pour octet, portée par le seul
    matériau « terrain_emerge », et posée d'après la position ; puis son poids. `ok` : celui de controler."""
    juste, ecart, lignes, total = True, 0.0, [], 0
    for (i, j), dossier in sorted(dossiers.items()):
        image = (BUILD / "monde_3d" / zone / f"{i}_{j}" / "sol.png").read_bytes()
        for fichier in ("terrain.glb", "ouvrages.glb"):
            if (dossier / fichier).exists():
                g, (binaire,) = lire_gltf(dossier / fichier)
                dessines = [m["name"] for m in g["materials"] if "baseColorTexture" in m["pbrMetallicRoughness"]]
                relues = [binaire[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
                          for v in (g["bufferViews"][e["bufferView"]] for e in g.get("images", []))]
                # terrain tout sous le ZH (tuile d'eau d'Antifer, 605_491) : l'image n'est que dans ouvrages.glb
                emerge = any(m["name"] == "terrain_emerge" for m in g["materials"])
                juste &= (dessines == ["terrain_emerge"] and relues == [image]
                          if dessines or (fichier == "terrain.glb" and emerge) else not relues)
                for q in (q for m in g["meshes"] for q in m["primitives"]):
                    if g["materials"][q["material"]]["name"] == "terrain_emerge":
                        p = tableau(g, binaire, q["attributes"]["POSITION"])   # X = Est, Z = −Nord ; image Nord en haut
                        ecart = max(ecart, float(np.abs(tableau(g, binaire, q["attributes"]["TEXCOORD_0"])
                                                        - np.column_stack([p[:, 0], COTE + p[:, 2]]) / COTE).max()))
        largeur, hauteur = taille_image(image)
        total += largeur * hauteur * 4 * 4 // 3
        lignes.append(f"{i}_{j} : {largeur} × {hauteur} pixels, {len(image)} octets dans chaque .glb qui la porte, "
                      f"{largeur * hauteur * 4 * 4 // 3} octets en mémoire vidéo")
    ok(juste and ecart < 1e-4,
       f"sol dessiné : l'image de chaque tuile est dans terrain.glb, et dans ouvrages.glb quand un dessus la porte, "
       f"octet pour octet, sur le seul matériau « terrain_emerge » ; ses coordonnées sont la position dans la tuile, "
       f"de 0 à 1 (écart max {ecart:.1e}) ; mémoire vidéo (RVBA 8 bits et ses niveaux de réduction, une image par "
       f"tuile, celle de terrain.glb) : {total} octets pour {len(lignes)} tuiles" + "".join("\n    " + l for l in lignes))


def controler_decor(zone: str, fiche: dict, maitre: dict, poses: dict, sol, ok) -> None:
    """Décor et mobilier (decor.py), relus dans leurs .glb et comparés à la fiche, au registre de leur construction
    (build/monde_3d/<zone>/decor.json) et au sol du monde. `poses` : leurs placements lus dans les mobilier.json."""
    racine, catalogue = BUILD / "godot", json.loads((BANQUE / "catalogue.json").read_text(encoding="utf-8"))
    registre = json.loads((BUILD / "monde_3d" / zone / "decor.json").read_text(encoding="utf-8"))
    terres = shapely.union_all([o["geometry"] for couche in ("LNDARE_A", "SLCONS_A") for o in maitre[couche]])
    ok(set(poses) == set(registre) and all(
        p["fichier"] == f"remarquables/{i}.glb" and (racine / p["fichier"]).is_file() and not p["collision"]
        and (p["rotation_deg"], p["cote"], p["reference_cote"]) == (0.0, 0.0, "absolue") for i, p in poses.items()),
       f"habillage : {len(poses)} placements de décor et de mobilier, ceux du registre, chacun avec son fichier, cap 0, "
       "cote 0, sans collision ; aucun n'est un objet du maître")
    juste, lignes = True, []
    for d in fiche["habillage"].get("decor", []):
        nom, coins = "decor_" + d["nom"], []
        for q in d["paves"]:   # boîte des pavés de la fiche, recalculée ici
            a, b = np.array(q["axe"][:2]), np.array(q["axe"][2:])
            n = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a)) * q["largeur"] / 2
            coins += [[*(e + k * n), z] for e in (a, b) for k in (-1, 1) for z in (min(q["dessous"]), max(q["dessus"]))]
        noeuds, triangles = lire_glb(racine / poses[nom]["fichier"])
        corps = noeuds["corps"] + (*d["origine"], 0.0)
        juste &= (triangles == 12 * len(d["paves"]) == registre[nom]["triangles"]
                  and np.abs(corps.min(0) - np.min(coins, axis=0)).max() < 1e-3
                  and np.abs(corps.max(0) - np.max(coins, axis=0)).max() < 1e-3)
        lignes.append(f"{nom} : {len(d['paves'])} pavés, {triangles} triangles, "
                      f"{(racine / poses[nom]['fichier']).stat().st_size} octets, de {np.round(corps.min(0), 2).tolist()} à "
                      f"{np.round(corps.max(0), 2).tolist()} (x, y, cote)")
    ok(juste, "décor : chaque modèle a les pavés de la fiche (douze triangles chacun) et occupe leur boîte, au "
              "millimètre" + "".join("\n    " + l for l in lignes))
    juste, ecart, nombre, lignes = True, 0.0, Counter(), []
    for nom, e in sorted(registre.items()):
        if "poses" in e:
            triangles = lire_glb(racine / poses[nom]["fichier"])[1]
            juste &= triangles == sum(catalogue[m]["triangles"] for m, *_ in e["poses"])
            nombre.update(m for m, *_ in e["poses"])
            for m, x, y, cote, cap in e["poses"]:
                if m == "bollard":   # pied au sol du monde, à terre
                    ici = float(sol(np.array([x]), np.array([y]))[0])
                    ecart, juste = max(ecart, abs(ici - cote)), juste and ici >= fiche["niveaux"]["pm95"]
                else:                # défense : sa face avant devant le parement, hors du dessus de l'ouvrage
                    avant = catalogue[m]["dimensions"]["longueur"] * np.array([np.sin(np.radians(cap)), np.cos(np.radians(cap))])
                    juste &= float(sol(*((x, y) + avant)[:, None])[0]) < cote + catalogue[m]["dimensions"]["hauteur"] - 1e-3
                    juste &= not shapely.contains_xy(terres, *((x, y) + avant / 2))   # son milieu hors des terres
            lignes.append(f"{nom} : {dict(Counter(m for m, *_ in e['poses']))}, {triangles} triangles, "
                          f"{(racine / poses[nom]['fichier']).stat().st_size} octets")
    ok(juste and ecart < 1e-3,
       f"mobilier des quais : {dict(nombre)}, collés par tuile ; triangles de chaque fichier = ceux des modèles de la "
       f"banque portuaire ; pied de chaque bollard au sol du monde (écart max {ecart * 1000:.2f} mm), à terre ; chaque "
       "défense devant son parement, son milieu hors des terres du maître" + "".join("\n    " + l for l in lignes))


def controler_portiques(fiche: dict, maitre: dict, poses: dict, sol, catalogue: dict, ok) -> None:
    """Portiques de [[habillage.portiques]] (decor.py), relus dans les mobilier.json : chacun à la position et au cap
    de la fiche, pied au sol du monde, sans collision, modèle livré identique à la banque, pieds à terre. `poses` :
    {id_monde: (placement, position Lambert Manche)} ; `ok` : celui de controler."""
    racine, terres = BUILD / "godot", shapely.union_all([o["geometry"] for o in maitre["LNDARE_A"]])
    fiche_poses = {f"portique_{p['nom']}": p for p in fiche["habillage"].get("portiques", [])}
    juste, ecart, mouilles, triangles = set(poses) == set(fiche_poses), 0.0, [], Counter()
    for i, (p, xy) in sorted(poses.items()):
        f = fiche_poses.get(i)
        if f is None:
            continue
        ecart = max(ecart, float(np.hypot(*(xy - f["position"]))))
        noeuds, n = lire_glb(racine / p["fichier"])
        triangles[p["modele"]] += n
        a = np.radians(p["rotation_deg"])   # façade (−Nord à cap nul) tournée au cap grille
        corps = noeuds["corps"]
        pieds = corps[corps[:, 2] < 1.0]
        x = xy[0] + pieds[:, 0] * np.cos(a) + pieds[:, 1] * np.sin(a)
        y = xy[1] - pieds[:, 0] * np.sin(a) + pieds[:, 1] * np.cos(a)
        mouilles += [i] if not shapely.contains_xy(terres, x, y).all() else []
        juste &= (p["modele"] == f["modele"] and abs(p["rotation_deg"] - f["cap"]) < 1e-9 and not p["collision"]
                  and abs(p["cote"] - float(sol(xy[:1], xy[1:])[0])) < 1e-3 and p["reference_cote"] == "sol"
                  and (racine / p["fichier"]).read_bytes() == (BANQUE / catalogue[p["modele"]]["chemin"]).read_bytes())
    ok(juste and ecart < 1e-6 and not mouilles,
       f"portiques : {len(poses)} placements, ceux de la fiche, chacun à sa position (écart max {ecart * 1000:.3f} mm), "
       f"à son cap, pied au sol du monde, sans collision, modèle identique à la banque ; pieds à terre"
       + (f" (dans l'eau : {mouilles})" if mouilles else "") + " ; triangles : "
       + ", ".join(f"{m} {n} ({n // catalogue[m]['triangles']} poses)" for m, n in sorted(triangles.items())))


def controler_bati(zone: str, fiche: dict, maitre: dict, sol, colles: dict, ok) -> None:
    """Bâti collé (bati.py), relu dans ses .glb et comparé au maître à l'aide du registre de sa construction
    (build/monde_3d/<zone>/bati.json : où est chaque bâtiment dans les fichiers) ; puis ses comptes. `sol` : fonction
    (x, y) → cote du sol du monde ; `colles` : placements du bâti lus dans les mobilier.json ; `ok` : celui de
    controler."""
    racine, pm95 = BUILD / "godot", fiche["niveaux"]["pm95"]
    registre = json.loads((BUILD / "monde_3d" / zone / "bati.json").read_text(encoding="utf-8"))
    palette = json.loads(bati.PALETTE.read_text(encoding="utf-8"))
    objets = {o["id_monde"]: o for couche in gabarit.BATI for o in maitre[couche]}
    construits = {i: e for i, e in registre.items() if "plages" in e}
    motifs = {}
    for id_monde, e in registre.items():
        if "motif" in e:
            motifs.setdefault(e["motif"], []).append(id_monde)
    ok(set(registre) == set(objets) and len(construits) + sum(map(len, motifs.values())) == len(objets),
       f"{len(objets)} bâtiments et réservoirs du maître : {len(construits)} construits, "
       f"{len(objets) - len(construits)} non construits, chacun avec son motif (tous dans build/monde_3d/{zone}/bati.json)"
       + "".join(f"\n    {motif} : {len(ids)}" + ("" if motif.startswith(("emprise", "hors")) else " — " + ", ".join(
           i + (f" ({registre[i]['part']:.0%})" if "part" in registre[i] else
                f" (faîtage {registre[i]['faitage']:.2f} m, sol {registre[i]['sol']:.2f} m)") for i in ids))
                 for motif, ids in sorted(motifs.items())))
    tuiles = sorted({tuple(e["tuile"]) for e in construits.values()})
    fichiers = {t: racine / "remarquables" / f"bati_{t[0]}_{t[1]}.glb" for t in tuiles}
    ok({f.stem for f in (racine / "remarquables").glob("bati_*.glb")} == set(colles) == {f.stem for f in fichiers.values()}
       and all(p == {"id_monde": i, "modele": "bati", "fichier": f"remarquables/{i}.glb", "position": [0.0, 0.0],
                     "rotation_deg": 0.0, "reference_cote": "absolue", "cote": 0.0, **DRAPEAUX, "collision": False}
               for i, p in colles.items()),
       f"bâti collé : {len(fichiers)} fichiers remarquables/bati_<i>_<j>.glb, un par tuile qui porte un bâtiment, chacun "
       "posé par un placement au coin de sa tuile, cap 0, cote 0, sans collision")

    # Maillages : un nœud « corps », une primitive par matériau ; positions ramenées à (Est, Nord, cote).
    lus, valides, images, video, dessus = {}, True, True, {}, lambda v: np.column_stack([v[:, 0], -v[:, 2], v[:, 1]])
    inscrits = {"abaisse": {}, "pose_sol": {}}   # extras du nœud « corps » (contrat de bati.py), lus comme la recette
    for tuile, chemin in fichiers.items():
        g, (binaire,) = lire_gltf(chemin)
        valides &= ([{k: v for k, v in n.items() if k != "extras"} for n in g["nodes"]] == [{"name": "corps", "mesh": 0}]
                    and len(g["meshes"]) == 1)
        for k, v in inscrits.items():
            v |= g["nodes"][0].get("extras", {}).get(k, {})
        for q in g["meshes"][0]["primitives"]:
            nom = g["materials"][q["material"]]["name"]
            p, n = (dessus(tableau(g, binaire, q["attributes"][a]).astype(float)) for a in ("POSITION", "NORMAL"))
            t = tableau(g, binaire, q["indices"]).reshape(-1, 3)
            uv = tableau(g, binaire, q["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in q["attributes"] else np.zeros(1)
            lus[*tuile, nom] = p, n, t
            a, b, c = (p[t[:, k]] for k in range(3))
            geometrique = np.cross(b - a, c - a)
            valides &= (t.max() < len(p) and all(np.isfinite(v).all() for v in (p, n, uv))
                        and (np.linalg.norm(geometrique, axis=1) > 0.0).all()   # aucun triangle sans aire
                        and np.allclose(np.linalg.norm(n, axis=1), 1.0, atol=1e-3)
                        and ((geometrique * n[t[:, 0]]).sum(axis=1) > 0.0).all()   # sens des triangles : celui des normales
                        and (n[:, 2] > 0.0 if nom.startswith("toit_") else np.abs(n[:, 2]) < 1e-6 if nom != "mur_reservoir"
                             else n[:, 2] >= 0.0).all())   # toits vers le haut, murs d'aplomb
        attendues = [(bati.PALETTE.parent / palette["murs"][m["name"][4:]]["image"]).read_bytes()
                     for m in g["materials"] if "baseColorTexture" in m["pbrMetallicRoughness"]]
        relues = [binaire[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
                  for v in (g["bufferViews"][i["bufferView"]] for i in g.get("images", []))]
        images &= relues == attendues
        video[tuile] = sum(taille_image(o)[0] * taille_image(o)[1] * 4 * 4 // 3 for o in relues)
    ok(valides, "maillages du bâti valides : un nœud « corps » par fichier, indices dans les sommets, valeurs finies, "
                "aucun triangle sans aire, normales unitaires, sens des triangles conforme aux normales, toits tournés "
                "vers le haut et murs d'aplomb")
    ok(images, "images de chaque fichier : celles de la palette de la banque, octet pour octet, une par style de murs "
               "de la tuile, toutes employées")

    ecart_faite, ecart_place, ecart_aire, marge, triangles, par_tuile = 0.0, 0.0, 0.0, np.inf, {}, Counter()
    for id_monde, e in construits.items():
        o, (i, j) = objets[id_monde], e["tuile"]
        mur = "mur_" + o["x3d_gabarit"].split("/")[0]
        sommets = np.concatenate([lus[i, j, nom][0][v:v + nv] for nom, (v, nv, _, _) in e["plages"].items()])
        sommets[:, :2] += (i * COTE, j * COTE)
        pose = inscrits["pose_sol"].get(id_monde)   # posé sur le sol 3D : faîtage = base + hauteur ; sinon HEIGHT + PM95
        voulu = pose["base"] + pose["hauteur"] if pose else o["HEIGHT"] + pm95
        voulu -= inscrits["abaisse"].get(id_monde, {}).get("m", 0.0)   # pente bornée : faîtage abaissé de a
        ecart_faite = max(ecart_faite, abs(sommets[:, 2].max() - voulu))
        ecart_place = max(ecart_place, float(shapely.distance(shapely.points(sommets[:, :2]), o["geometry"]).max()))
        # murs du bas : pans (quatre sommets à normale horizontale) qui partent du pied ; leur tour donne l'aire de
        # l'emprise construite (matière à gauche du parcours), et le sol est lu tous les PAS_PIED le long d'eux
        v, nv = e["plages"][mur][:2]
        pans = (lus[i, j, mur][0][v:v + nv] + (i * COTE, j * COTE, 0.0))[np.abs(lus[i, j, mur][1][v:v + nv, 2]) < 1e-6]
        pans = pans.reshape(-1, 4, 3)
        pans = pans[np.abs(pans[:, 0, 2] - e["bas"]) < 1e-3]
        a, b = pans[:, 0, :2], pans[:, 1, :2]
        aire = float((a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]).sum()) / 2
        ecart_aire = max(ecart_aire, abs(aire - o["geometry"].area) / (o["geometry"].length * bati.TOLERANCE))
        pied = np.concatenate([p + np.linspace(0.0, 1.0, int(np.hypot(*(q - p)) // PAS_PIED) + 2)[:, None] * (q - p)
                               for p, q in zip(a, b)])
        marge = min(marge, float((sol(pied[:, 0], pied[:, 1]) - sommets[:, 2].min()).min()))
        triangles[id_monde] = sum(nt for _, _, _, nt in e["plages"].values())
        par_tuile[i, j] += triangles[id_monde]
    ok(ecart_faite < 0.01, f"faîtage de chaque bâtiment construit à sa cote (HEIGHT + PM du coefficient 95) : écart max "
                           f"{ecart_faite * 1000:.2f} mm")
    ok(ecart_place < 0.01 and ecart_aire < 1.0,
       f"chaque bâtiment à sa place : tous ses sommets dans l'emprise du maître, écart max {ecart_place * 1000:.2f} mm ; "
       f"tour de ses murs fermé, tourné vers le dehors, d'une aire à moins de (périmètre × {bati.TOLERANCE:g} m) de "
       f"celle du maître : {ecart_aire:.0%} de cette borne au plus")
    ok(marge > 0.0, f"pied des murs de chaque bâtiment sous le sol du monde, partout le long d'eux : {marge:.2f} m au moins")

    formes = Counter(e["forme"] for e in construits.values())
    retombes = sorted(i for i, e in construits.items() if "retombe" in e)
    print("  toits : " + ", ".join(f"{n} {f}" for f, n in sorted(formes.items()))
          + f" ; retombés en toit plat, le retrait ayant échoué : {len(retombes)}"
          + (" — " + ", ".join(f"{i} ({registre[i]['retombe']})" for i in retombes) if retombes else ""))
    mordent = sorted((e["mord"][1], f"{i} ({e['mord'][0]:.0%})") for i, e in construits.items() if "mord" in e)
    print(f"  construits bien qu'un remarquable couvre de 10 à 50 % de leur emprise (à voir sur les vues) : {len(mordent)}"
          + "".join(f"\n    {r} : " + ", ".join(b for s, b in mordent if s == r) for r in sorted({s for s, _ in mordent})))
    if not triangles:   # zone sans bâti au maître (maquette grise, avant l'étape 7) : pas de bilan
        return
    nombres = np.array(list(triangles.values()))
    plus_lourd = max(triangles, key=triangles.get)
    print(f"  triangles par bâtiment : {nombres.mean():.1f} en moyenne, {int(np.median(nombres))} en médiane, "
          f"{nombres.max()} au plus ({plus_lourd}, {objets[plus_lourd]['geometry'].area:.0f} m²)")
    print("  bâti collé : tuile, bâtiments, triangles, primitives, octets du fichier, mémoire vidéo de ses images")
    for (i, j), chemin in fichiers.items():
        print(f"    {i}_{j} : {sum(tuple(e['tuile']) == (i, j) for e in construits.values())} bâtiments, "
              f"{par_tuile[i, j]} triangles, {sum(k[:2] == (i, j) for k in lus)} primitives, {chemin.stat().st_size} octets, "
              f"{video[i, j]} octets d'images")
    unique = sum(m.get("octets_video", 0) for m in palette["murs"].values())
    print(f"  bâti de la zone : {sum(par_tuile.values())} triangles, {sum(f.stat().st_size for f in fichiers.values())} "
          f"octets ; palette : {unique} octets en mémoire vidéo pour ses {sum('image' in m for m in palette['murs'].values())} "
          f"images, {sum(video.values())} si chaque fichier charge les siennes")


def version_monde(fichiers: dict) -> str:
    """Version d'un monde d'après les fichiers de son manifeste (en tête du fichier)."""
    return hashlib.sha256(texte(sorted([chemin, e["sha256"]] for chemin, e in fichiers.items()
                                       if chemin != "monde.json"))).hexdigest()[:12]


def sceller(racine: Path) -> None:
    """Écrit le manifeste du monde livré dans `racine`, et sa version dans monde.json (en tête du fichier). À
    rappeler après toute écriture dans `racine`."""
    def empreinte(chemin: str) -> dict:
        octets = (racine / chemin).read_bytes()
        return {"taille": len(octets), "sha256": hashlib.sha256(octets).hexdigest()}

    chemins = {f.relative_to(racine).as_posix() for f in racine.rglob("*") if f.is_file()}
    fichiers = {chemin: empreinte(chemin) for chemin in sorted(chemins - {"manifeste.json", "monde.json", "paquet.json"})}
    monde = json.loads((racine / "monde.json").read_text(encoding="utf-8")) | {"version": version_monde(fichiers)}
    (racine / "monde.json").write_bytes(texte(monde))
    fichiers = dict(sorted((fichiers | {"monde.json": empreinte("monde.json")}).items()))
    (racine / "manifeste.json").write_bytes(texte({"format": FORMAT, "zone": monde["zone"],
                                                   "version": monde["version"], "fichiers": fichiers}))


def controler_manifeste(racine: Path, ok) -> None:
    """Manifeste relu et comparé aux fichiers de `racine`, relus eux aussi ; `ok` : celui d'un contrôle."""
    manifeste = json.loads((racine / "manifeste.json").read_text(encoding="utf-8"))
    presents = {f.relative_to(racine).as_posix(): f.read_bytes() for f in racine.rglob("*")
                if f.is_file() and f not in (racine / "manifeste.json", racine / "paquet.json")}
    fichiers = manifeste["fichiers"]
    ok(set(fichiers) == set(presents) and list(fichiers) == sorted(fichiers)
       and all(e == {"taille": len(presents[c]), "sha256": hashlib.sha256(presents[c]).hexdigest()}
               for c, e in fichiers.items())
       and manifeste["version"] == version_monde(fichiers) == json.loads(presents["monde.json"])["version"],
       f"manifeste.json complet et exact : les {len(fichiers)} fichiers livrés et eux seuls, taille et SHA-256 de "
       f"chacun recalculés ({sum(map(len, presents.values()))} octets) ; version {manifeste['version']}, celle de "
       "monde.json : empreinte de la liste (chemin, SHA-256) de tous les fichiers hors monde.json")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Génère la 3D d'une zone depuis son maître.")
    arguments.add_argument("--zone", required=True, help="nom de la zone : config/zones/<zone>.toml, maitres/<zone>/")
    arguments.add_argument("--localite", action="store_true", help="contrôle seul : le sol sous les dalles est local")
    demande = arguments.parse_args()
    zone = demande.zone
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    maitre = lire_maitre(MAITRES / zone / "maitre.gpkg")
    with rasterio.open(MAITRES / zone / "mnt_maitre.tif") as mnt:
        z, pas, (x0, y0, x1, y1) = mnt.read(1)[::-1], mnt.res[0], mnt.bounds   # ligne 0 au Sud
    # shortcut: sans base pour compléter une tuile entamée, le MNT d'une zone doit couvrir des tuiles entières ;
    # à lever quand le patch remplacera la base dans les données (§ 7.5.1)
    if COTE % pas or any(b % COTE for b in (x0, y0, x1, y1)):
        raise SystemExit(f"MNT de {zone} : emprise et pas à caler sur la grille de tuiles de {COTE} m")
    if demande.localite:
        print(f"{zone} : sol local, {controler_localite_sol(z, pas, x0, y0, plateformes(maitre))} mailles sous dalle")
        return

    description = decouper(zone, fiche, maitre, z, pas, x0, y0)
    tuiles = description["tuiles"]
    print(f"Découpe de {zone} : {len(tuiles)} tuiles à construire")
    if description["palette"]:
        print(f"  sol dessiné, {len(description['palette'])} classes ; couleur (sRGB sur 255) : médiane des pixels de la "
              f"BD ORTHO ({fiche['sources']['ortho']}) au pas de {habillage.PAS_ORTHO:g} m, là où la classe est visible")
        for classe, m in description["palette"].items():
            print(f"    {classe} : {m['couleur']}, {m['pixels_mesures']} pixels"
                  + ("" if classe in habillage.CLASSES else " (hors image : couleur unie d'objets)"))
    for id_monde, motif in sorted(non_construits(maitre, fiche["niveaux"]["pm95"]).items()):
        print(f"  non construit : {id_monde}, {motif}")
    estimes = sorted(o["id_monde"] for o in maitre["MORFAC_P"] if o["x3d_hauteur"] is None and not coffre(o))
    if estimes:
        print(f"  ducs-d'Albe sans cote au maître, tête ESTIME à celle du plus proche coté : {', '.join(estimes)}")

    blender = subprocess.run(
        [str(BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
         "--python", str(Path(__file__).with_name("construire_blender.py")), "--",
         str(BUILD / "monde_3d" / zone / "zone.json")], capture_output=True, text=True, encoding="utf-8")
    if blender.returncode:
        raise SystemExit(blender.stdout + blender.stderr + "\nBlender a échoué")
    print("Construction par Blender :")
    print("\n".join("  " + ligne[3:] for ligne in blender.stdout.splitlines() if ligne.startswith(">> ")))

    # Version d'une tuile : empreinte de ses fichiers ; version du monde : celle du manifeste (sceller). Deux
    # générations du même maître par le même outillage donnent les mêmes octets, donc les mêmes versions.
    racine = BUILD / "godot"
    for tuile in tuiles:
        contenu = b"".join((racine / "tuiles" / tuile["dossier"] / f).read_bytes() for f in tuile["fichiers"])
        tuile["version"] = hashlib.sha256(contenu).hexdigest()[:12]
    index = texte({"format": FORMAT, "niveaux": {str(COTE): tuiles}})
    (racine / "tuiles" / "index.json").write_bytes(index)
    (racine / "monde.json").write_bytes(texte({
        "format": FORMAT, "zone": fiche["zone"]["code"], "nom": fiche["zone"]["nom"],
        "version": "", "projection": REGION["projection"],
        "emprise": fiche["emprise"], "niveaux": {"reference": "niveau moyen", **fiche["niveaux"]},
        "tuiles": {"index": "tuiles/index.json", "niveaux_m": [COTE]}}))
    sceller(racine)
    print(f"Contrôle des fichiers de {BUILD / 'godot'} :")
    controler(zone, fiche, maitre)


if __name__ == "__main__":
    main()
