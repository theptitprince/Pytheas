# ETDEL © 2026 — bâti enrichi : toits tirés du LiDAR HD, rez-de-chaussée, corniches et débords du bâti vu de l'eau
"""Enrichissement du bâti collé vu de l'eau (docs/30_monde.md, § 7.9.3 « Bâti ressemblant », question 36 ; ETDEL,
18/11/2026 : bâti vu à moins de 300 m enrichi, bande de 300 m à 1 km au toit du LiDAR seulement). Étape de
outils/monde_3d/bati.py (`construire(..., enrichir=Enrichir(fiches, vus))`), par défaut dans outils/monde_3d/monde.py ;
sans elle (generer.py, banque_bati.py), le bâti est celui d'avant au bit (contrôle : `--identite`). Nœuds du .glb et
distances de vue : en tête de bati.py.

Bâtiments touchés, d'après la distance `vus` de outils/monde_3d/visibilite.py (plus proche observateur sur l'eau
navigable d'où sa façade se voit) : jusqu'à LIDAR, toit tiré du LiDAR HD (nœud « corps ») ; jusqu'à DETAIL, en plus,
rez-de-chaussée dessiné (corps), corniche et débord (nœud « detail »). Les autres restent ceux de bati.py.

La carte commande : emprise (simplifiée comme bati.py), égout (`x3d_hauteur`) et faîtage (`HEIGHT` + PM du coefficient
95) restent ceux du maître. Aucun pan plus raide que bati.PENTE_MAX (travées et cône écartés au-delà ; pans : faîtage
construit abaissé par bati.volume). Le LiDAR HD ne dit que la forme du toit, choisie parmi celles qui passent par ces cotes :
    plat        murs au faîtage ;     pans    quatre pans par retrait (bati.py) ;    etage    volume haut (bati.py) ;
    travees     k travées à deux pans, faîtages droits suivant le grand ou le petit axe de l'emprise (k = 1 : deux
                pans ; hangars à travées), pignons ; jamais sur un toit-terrasse (classe « terrasse » du maître) ;
    paliers     terrasses à plusieurs niveaux lus au MNS (le plus bas à l'égout, le plus haut au faîtage) ; une bande du
                niveau inférieur plus étroite que 2 × BORD_PALIER entre un palier et le mur passe au palier ;
    cone        réservoir à toit conique, de l'égout au faîtage au centre ; toit fixe lu au MNS (`cuve`) : égout au
                faîtage moins la flèche mesurée ;
    flottant    réservoir à toit flottant lu au MNS (`cuve`) : robe ouverte jusqu'au faîtage du maître (le haut de la
                robe), face intérieure, pont à plat à la cote du dedans au MNS (remplissage du
                jour du relevé, ESTIME), sans couvercle. Une cuve ni fixe ni flottante au MNS garde le choix ci-dessous.
Choix : l'écart quadratique moyen (EQM) au MNS des mailles à plus de DEDANS des murs ; une forme autre que celle de
bati.py doit le réduire de GAIN au moins, sinon celle de bati.py reste (comptée). Sans assez de mailles de MNS, aucun
enrichissement du toit. Toit lourd (pans voulus de bati.py, hauteur d'au moins LOURD fois les murs au-dessus du sol le
plus bas) que le MNS ne montre pas (part du cœur à mi-pente sous PENTE_VUE fois celle des pans) : pas de pans, la forme
à dessus plats (plat, etage, paliers) d'EQM la plus faible, sans GAIN ; motif « pans absents du MNS ». Seulement si le
MNS atteint la mi-hauteur des pans sur un quart du cœur au moins (centile 75) : sinon le faîtage du maître n'est pas vu
(LHV-BUISGL-15733, garages : faîtage pris sur l'immeuble voisin), aucune forme ne passe par les cotes, le toit reste
celui de bati.py et la correction est au maître.
Rez-de-chaussée (corps, moins de DETAIL) : une découpe du mur lui-même (image dessinée par style, RDC ; étages comptés
au-dessus), sur le plan du mur : il ne peut être dans un autre nœud. Vitrine seulement sous deux étages au moins
(VITRINE_ETAGES). Détail (moins de DETAIL), hors de l'emprise seulement, rien sur un plan du corps : corniche en saillie
au haut des murs des styles maçonnés à toit plat (CORNICHE), débord des toits à deux pans (DEBORD : toit sur la
couronne, sous-face, chant). Parties nues (pignons, corniches) : colonne de mur nu des images de la palette
(bati.AVEUGLE) ; seul matériau ajouté par tuile : « rdc_<style> ». L'acrotère du prototype est retiré : invisible de
l'eau (planches du 18/11/2026) et non additif (il abaisse la dalle).

Contrôles et planches (rien n'est écrit dans build/ ni dans banque/) :
    python -m outils.monde_3d.bati_enrichi --identite                   # sans l'étape : mêmes octets qu'au commit
    python -m outils.monde_3d.bati_enrichi --planches 3                 # 3 bâtiments de la bande de 300 m à 1 km
    python -m outils.monde_3d.bati_enrichi --mesurer <remarquables>...  # bâti de .glb produits : coûts par nœud
"""

import argparse
import hashlib
import importlib.util
import io
import json
import math
import re
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

import numpy as np
import rasterio.features
import shapely
from PIL import Image, ImageDraw, ImageFont

from outils.chemins import CONFIG, MAITRES, RACINE, SOURCES
from outils.monde_3d import bati, visibilite
from outils.monde_3d.banque_bati import PIXELS, STYLES, VITRAGE
from outils.monde_s57 import gabarit, squelette

MAITRES_ENRICHIS = ("le_havre", "port_2000")   # --identite, --planches
DETAIL = 300.0     # m : vu de l'eau à moins de : rez-de-chaussée, corniche, débord (ETDEL, 18/11/2026, étude du front de mer)
LIDAR = 1000.0     # m : vu de l'eau à moins de : toit tiré du LiDAR HD (ETDEL, 18/11/2026 : bande de 300 m à 1 km)
assert LIDAR == max(p for _, p in visibilite.PASSES)
SOUS_ZH = visibilite.SOUS_ZH   # eau navigable des planches, comme la visibilité
# ESTIME (choix de mesure, à juger sur les planches ; aucune source ne donne la forme d'un toit) :
DEDANS = 1.0       # m : une maille de 1 m dont le centre est plus près d'un mur mêle toit et sol : écartée
MAILLES_MIN = 12   # mailles de MNS au moins pour juger un toit (un toit de 4 × 3 m)
GAIN = 0.25        # baisse relative de l'EQM qu'une autre forme doit apporter face à celle de bati.py
# Toit lourd que le MNS ne montre pas (toits pyramidaux sur base basse des panoramas du 20/11/2026 : PDM-BUISGL-10412 et
# 10472, postes des ponts de l'écluse, toits plats à deux niveaux à Google Earth). Mi-pente : du quart aux trois quarts de
# la hauteur des pans au-dessus de l'égout ; part du cœur qui y tombe, mesurée, rapportée à celle des pans de bati.py.
LOURD = 0.5        # hauteur du toit sur hauteur des murs, au moins : 10412 1,10 et 10472 0,80 ; un toit bas sur un
                   # immeuble (Reconstruction : 2 à 3 m sur 20 m de murs) n'est pas jugé, il ne domine pas la silhouette
PENTE_VUE = 0.25   # rapport de mi-pente sous lequel le MNS ne montre pas de pans : 10412 0,22 et 10472 0,16 ; toits à
                   # travées choisis au MNS (pans vus) : 3 sur 35 en dessous, médiane 0,84 (bâti vu à moins de 1 km)
# Toit d'une cuve lu au MNS (`cuve`) : centre (médiane du cœur à moins de max(0,15 r ; 1,5 m) du centre), bord (médiane du
# cœur de 0,75 à 0,9 r), robe (p98 des mailles à moins de DEDANS du mur), pont (médiane du cœur à moins de 0,9 r).
# Seuils tirés du classement des 36 cuves de Port 2000 bâties en cône avant le 20/11/2026 (Google Earth et profils du
# LiDAR HD, journal monde_cuves_toits) : toits fixes, centre − bord de +1,35 à +3,33 m et robe − bord de −0,72 à
# +0,08 m ; toits flottants, centre − bord ≤ +0,21 m (hors un pic au centre) et robe − bord de +3,6 à +19,6 m.
FLECHE_FIXE = 0.5  # m : centre − bord au moins, et robe − bord au plus JANTE_FIXE : toit fixe (cône)
JANTE_FIXE = 1.0   # m : robe − pont au-delà : toit flottant (robe ouverte, pont enfoncé)
DIAMETRE_FLOTTANT = 25.0   # m au moins pour un toit flottant : ceux vus sur Google Earth (CIM, 0151, 0153, 0155) et
                   # classés au MNS font 32 à 89 m ; les cuves de 12 à 20 m que la robe du MNS classait flottantes sont
                   # des silos à toit fixe (PDM-SILTNK-0173 et 0174, centrale, Google Earth du 20/11/2026) ou pleines
                   # (0205 : pont au faîtage, robe du MNS prise sur un voisin)
PENTE_FIXE = 0.2   # mi-pente (médiane du cœur de 0,4 à 0,55 r) − bord, en part de centre − bord, au moins : un cône
                   # en a 0,42 ; un pic au seul centre (PDM-SILTNK-0150, toit flottant plein) n'en a pas
PAS_PALIER = 0.5   # m : classes de l'histogramme des cotes du toit
SAUT = 2.0         # m : deux paliers plus proches n'en font qu'un (moins qu'un étage)
PART_PALIER = 0.10   # part des mailles du toit qu'un palier doit porter ; et au moins
AIRE_PALIER = 25.0   # m² (un édicule de 5 × 5 m)
SIMPLE_PALIER = 2.0   # m : simplification du contour d'un palier tiré des mailles (marches de 1 m sinon)
OUVERTURE = 1.0    # m : un palier plus étroit que deux fois cette largeur est du bruit (ouverture morphologique)
BORD_PALIER = 2.0  # m : bande du niveau inférieur entre un palier et le mur, plus étroite que le double, rendue au palier
                   # (petits triangles au contour, planche 15 du prototype) ; c'est la simplification du palier
DEBORD = 0.4       # m : débord d'un toit à deux pans, usuel ; le MNS à 1 m ne le mesure pas
EPAISSEUR = 0.2    # m : chant du débord
TRAVEE_MIN = 6.0   # m : largeur d'une travée de toit à deux pans essayée au moins (hangars à sheds et à travées)
CORNICHE = {"reconstruction": (0.3, 0.4), "beton": (0.2, 0.3), "pierre": (0.3, 0.4)}   # m : saillie et hauteur,
# corniche usuelle des immeubles maçonnés à toit-terrasse (Perret : corniche continue au couronnement)
SAILLIE = max(DEBORD, *(s for s, _ in CORNICHE.values()))   # m : le plus loin que le détail sorte de l'emprise
# Rez-de-chaussée par style de murs : hauteur (m) et image dessinée comme celles de banque_bati.py (une travée de la
# largeur du style, mêmes couleurs) ; « vitrine » : (gauche, haut, droite, bas) du vitrage en fractions de l'image ;
# « porte » : de même, porte pleine de la couleur dite. Toutes ESTIME : rez-de-chaussée commercial de la reconstruction
# et des immeubles de béton, porte d'entrée des immeubles de brique, de pierre et d'agglomérés, porte de quai des
# hangars bardés ; aucune source ouverte ne donne la hauteur ni le dessin d'un rez-de-chaussée.
RDC = {"reconstruction": {"hauteur_m": 4.0, "vitrine": (0.25, 0.10, 0.97, 1.0)},
       "beton": {"hauteur_m": 3.5, "vitrine": (0.25, 0.15, 0.95, 1.0)},
       "brique": {"hauteur_m": 3.2, "porte": ((92, 64, 48), (0.40, 0.25, 0.75, 1.0))},
       "pierre": {"hauteur_m": 3.6, "porte": ((92, 64, 48), (0.40, 0.20, 0.75, 1.0))},
       "agglomere": {"hauteur_m": 3.0, "porte": ((120, 112, 100), (0.40, 0.25, 0.72, 1.0))},
       "bardage": {"hauteur_m": 5.0, "porte": ((112, 118, 122), (0.30, 0.10, 0.90, 1.0))}}
VITRINE_ETAGES = 1.5   # étages au-dessus du rez-de-chaussée pour une vitrine : deux au moins, à un demi près. ESTIME : un
                       # commerce en pied d'immeuble ; une maison (R+1, PDM-BUISGL-10426 du prototype) n'en a pas
NU = (bati.AVEUGLE, 0.5)   # (u, v) d'une partie nue : colonne de mur nu, au milieu de l'étage (hors bandeau)


def dessiner_rdc(nom: str) -> bytes:
    """Image PNG du rez-de-chaussée d'un style : mur nu de son style, vitrine ou porte ; colonne AVEUGLE laissée nue."""
    style, r = STYLES[nom], RDC[nom]
    image = Image.new("RGB", (PIXELS, PIXELS), style["mur"])
    trait = ImageDraw.Draw(image)
    if "vitrine" in r:
        x0, y0, x1, y1 = (round(v * PIXELS) for v in r["vitrine"])
        trait.rectangle((x0, y0, x1 - 1, y1 - 1), fill=style.get("cadre", style["mur"]))
        trait.rectangle((x0 + 2, y0 + 2, x1 - 3, y1 - 1), fill=VITRAGE)
    if "porte" in r:
        couleur, boite = r["porte"]
        x0, y0, x1, y1 = (round(v * PIXELS) for v in boite)
        trait.rectangle((x0, y0, x1 - 1, y1 - 1), fill=couleur)
    assert {image.getpixel((round(bati.AVEUGLE * PIXELS), y)) for y in range(PIXELS)} == {style["mur"]}
    octets = io.BytesIO()
    image.save(octets, "PNG", optimize=True)
    return octets.getvalue()


# --- géométrie --------------------------------------------------------------------------------------------------------

def anneaux(surface) -> list[np.ndarray]:
    """Anneaux d'une surface, orientés comme bati.murs (dehors à droite du parcours), fermés."""
    return [shapely.get_coordinates(a) for p in shapely.get_parts(shapely.orient_polygons(surface))
            for a in (p.exterior, *p.interiors)]


def bande(surface, bas, haut, couper=None) -> tuple:
    """Bande verticale le long des anneaux d'une surface, de bas(xy) à haut(xy) (fonctions ou cotes), nue, normales
    vers le dehors ; `couper` : fonction xy → valeur signée, l'anneau reçoit un sommet là où elle change de signe
    (faîtage d'un pignon). Rend (positions, normales, uv, triangles) ; triangles dégénérés retirés."""
    f = lambda v: (lambda xy: np.full(len(xy), float(v))) if not callable(v) else v
    bas, haut = f(bas), f(haut)
    p, n, t = [], [], []
    for c in anneaux(surface):
        if couper is not None:   # sommets ajoutés où un faîtage ou une noue coupe le mur
            f, points = couper(c), [c[:1]]
            for k in range(len(c) - 1):
                entiers = np.arange(np.floor(min(f[k], f[k + 1])) + 1, np.ceil(max(f[k], f[k + 1])))
                t = np.sort((entiers - f[k]) / (f[k + 1] - f[k])) if f[k + 1] != f[k] else []
                points += [(c[k] + (c[k + 1] - c[k]) * v)[None] for v in t] + [c[k + 1:k + 2]]
            c = np.concatenate(points)
        a, b = c[:-1], c[1:]
        d = b - a
        l = np.hypot(*d.T)
        garde = l > 1e-3
        a, b, d, l = a[garde], b[garde], d[garde], l[garde]
        za, zb, ha, hb = bas(a), bas(b), haut(a), haut(b)
        q = np.stack([np.column_stack([a, za]), np.column_stack([b, zb]), np.column_stack([b, hb]),
                      np.column_stack([a, ha])], axis=1)
        tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        nor = np.tile(np.column_stack([d[:, 1] / l, -d[:, 0] / l, np.zeros(len(l))]), (2, 1))
        aire = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
        p.append(tri[aire > 1e-6].reshape(-1, 3))
        n.append(np.repeat(nor[aire > 1e-6], 3, axis=0))
    p, n = np.concatenate(p), np.concatenate(n)
    return p, n, np.tile(NU, (len(p), 1)), np.arange(len(p)).reshape(-1, 3)


def retourner(partie: tuple) -> tuple:
    """La même partie vue de l'autre côté."""
    p, n, uv, t = partie
    return p, -n, uv, t[:, ::-1]


def nue(partie: tuple) -> tuple:
    """Partie peinte du mur nu (toit d'une corniche)."""
    p, n, _, t = partie
    return p, n, np.tile(NU, (len(p), 1)), t


def faces_sures(surface, cote) -> tuple:
    """bati.faces, ou ValueError (l'appelant retombe sur bati.py)."""
    surface = shapely.union_all([g for g in shapely.get_parts(surface) if g.geom_type == "Polygon"
                                 and g.area > 1e-6])
    r = bati.faces(surface, cote) if not surface.is_empty else None
    if r is None:
        raise ValueError("triangulation")
    return r


def facades(surface, bas, sol, haut, nom, mur, rdc: bool) -> dict:
    """Murs d'une surface de `bas` à `haut` (corps) : avec `rdc`, rez-de-chaussée à part (RDC) et étages au-dessus,
    sinon ceux de bati.murs."""
    travee, etage = mur.get("travee_m", 1.0), mur.get("etage_m", 1.0)
    r = RDC.get(nom) if rdc else None
    if r is None or haut - sol < r["hauteur_m"] + (VITRINE_ETAGES if "vitrine" in r else 0.5) * etage:
        return {f"mur_{nom}": [bati.murs(surface, bas, sol, haut, travee, etage)]}
    h = r["hauteur_m"]
    return {f"rdc_{nom}": [bati.murs(surface, bas, sol, sol + h, travee, h)],
            f"mur_{nom}": [bati.murs(surface, sol + h, sol + h, haut, travee, etage)]}


def ajouter(morceaux: dict, autres: dict) -> dict:
    for nom, liste in autres.items():
        morceaux.setdefault(nom, []).extend(liste)
    return morceaux


def corniche(surface, haut, nom) -> dict:
    """Détail : corniche du style au couronnement d'un toit plat, hors de l'emprise (bande et ses deux couronnes)."""
    if nom not in CORNICHE:
        return {}
    saillie, hauteur = CORNICHE[nom]
    large = shapely.buffer(surface, saillie, join_style="mitre")
    couronne = shapely.difference(large, surface)
    return {f"mur_{nom}": [bande(large, haut - hauteur, haut), nue(faces_sures(couronne, haut)),
                           nue(retourner(faces_sures(couronne, haut - hauteur)))]}


def prisme(surface, bas, sol, haut, nom, mur, toit, rdc: bool, orne: bool, dalle=None) -> tuple:
    """Volume à toit plat : (corps : murs jusqu'à `haut`, rez-de-chaussée si `rdc`, dalle sur `dalle` (par défaut la
    surface ; vide : aucune) ; détail : corniche si `orne`)."""
    dalle = surface if dalle is None else dalle
    corps = ajouter(facades(surface, bas, sol, haut, nom, mur, rdc),
                    {toit: [faces_sures(dalle, haut)] if dalle.area > 1e-3 else []})
    return corps, corniche(surface, haut, nom) if orne else {}


def axes(emprise) -> list[float]:
    """Directions (radians, depuis l'Est) du grand puis du petit côté de la boîte orientée de l'emprise."""
    c = shapely.get_coordinates(shapely.oriented_envelope(emprise))[:3]
    d = np.diff(c, axis=0)
    a = sorted(d, key=lambda v: -np.hypot(*v))
    return [math.atan2(v[1], v[0]) for v in a]


def travees_cote(emprise, angle, k, egout, faitage):
    """(fonction xy → cote, phase) d'un toit de k travées à deux pans, faîtages droits suivant `angle` : égout aux
    sommets les plus écartés de part et d'autre, faîtage au milieu de chaque travée, noue à l'égout entre deux ;
    phase = position en demi-travées depuis le bord (faîtage aux impairs, noue aux pairs), prolongée au-delà."""
    n = np.array([-math.sin(angle), math.cos(angle)])
    s = shapely.get_coordinates(emprise) @ n
    debut, demi = s.min(), (s.max() - s.min()) / (2 * k)
    phase = lambda xy: (np.asarray(xy) @ n - debut) / demi

    def cote(xy):
        f = phase(xy)
        dedans = 1 - np.abs(np.mod(np.clip(f, 0, 2 * k), 2) - 1)
        return egout + (faitage - egout) * np.where(f < 0, f, np.where(f > 2 * k, 2 * k - f, dedans))
    return cote, phase, n, debut, demi


def travees(surface, bas, sol, egout, faitage, angle, k, nom, mur, toit, proche: bool) -> tuple:
    """Toit de k travées à deux pans sur une surface locale (k = 1 : deux pans) : corps, murs à l'égout, pignons nus
    jusqu'au toit, toit sur l'emprise ; détail (`proche`), débord de DEBORD sur la couronne (dessus dans le
    prolongement du toit, mêmes coupes, sous-face et chant)."""
    cote, phase, n, debut, demi = travees_cote(surface, angle, k, egout, faitage)
    corps = facades(surface, bas, sol, egout, nom, mur, proche)
    ajouter(corps, {f"mur_{nom}": [bande(surface, egout, lambda xy: np.maximum(cote(xy), egout), phase)]})
    detail = {}
    large = shapely.buffer(surface, DEBORD, join_style="mitre")
    couronne = shapely.difference(large, surface)
    dessous = lambda xy: cote(xy) - EPAISSEUR
    u, c0 = np.array([n[1], -n[0]]), shapely.get_coordinates(large.centroid)[0]
    loin = 4 * shapely.length(large.exterior) + 10.0
    # bornes autour de l'emprise : en coordonnées de la tuile, `debut` peut valoir des kilomètres
    coupes = [debut - loin, *(debut + j * demi for j in range(1, 2 * k)), debut + 2 * k * demi + loin]
    for a, b in zip(coupes[:-1], coupes[1:]):   # une bande par pan, entre deux faîtages ou noues
        base = c0 - (c0 @ n) * n
        bandeau = shapely.Polygon([base + a * n - loin * u, base + b * n - loin * u, base + b * n + loin * u,
                                   base + a * n + loin * u])
        ajouter(corps, {toit: [faces_sures(shapely.intersection(surface, bandeau), cote)]})
        bord = shapely.intersection(couronne, bandeau)
        if proche and bord.area > 1e-3:
            ajouter(detail, {toit: [faces_sures(bord, cote), retourner(faces_sures(bord, dessous))]})
    if proche:
        ajouter(detail, {toit: [bande(large, dessous, cote, phase)]})
    return corps, detail


def cone(surface, bas, sol, egout, faitage, nom) -> dict:
    """Réservoir : murs à l'égout, toit conique jusqu'au faîtage au centre de l'emprise ; couleur unie du réservoir."""
    murs = bati.murs(surface, bas, sol, egout, 1.0, 1.0)
    c = shapely.get_coordinates(shapely.orient_polygons(surface).exterior)
    centre = shapely.get_coordinates(surface.centroid)[0]
    a, b = c[:-1], c[1:]
    k = len(a)
    p = np.stack([np.column_stack([a, np.full(k, egout)]), np.column_stack([b, np.full(k, egout)]),
                  np.tile([*centre, faitage], (k, 1))], axis=1)
    nn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    nn = np.repeat(nn / np.linalg.norm(nn, axis=1, keepdims=True), 3, axis=0)
    p = p.reshape(-1, 3)
    return {f"mur_{nom}": [murs, (p, nn, np.zeros((len(p), 2)), np.arange(len(p)).reshape(-1, 3))]}


def flottant(surface, bas, sol, robe, pont, nom, toit) -> dict:
    """Cuve à toit flottant : robe ouverte du bas des murs à `robe`, sa face intérieure du pont à `robe`, pont à plat
    à la cote `pont` (matériau du toit-terrasse) ; pas de couvercle."""
    dehors = bati.murs(surface, bas, sol, robe, 1.0, 1.0)
    p, n, uv, t = bati.murs(surface, pont, sol, robe, 1.0, 1.0)
    dessus = bati.faces(surface, pont)
    if dessus is None:
        raise ValueError("pont que sa triangulation ne couvre pas")
    return {f"mur_{nom}": [dehors, (p, -n, uv, t[:, ::-1])], f"toit_{toit}": [dessus]}


# --- toits tirés du LiDAR HD ------------------------------------------------------------------------------------------

class Releve:
    """MNS du LiDAR HD des fiches ([sources].relief, sur [relief].boite et ses extensions), en cotes NM."""

    def __init__(self, fiches: dict):
        self.cartes = []
        for f in (f for f in fiches.values() if "relief" in f and "relief" in f.get("sources", {})):   # sans LiDAR : rien
            pas = f["relief"]["pas_m"]
            for boite in (f["relief"]["boite"], *f["relief"].get("extensions", {}).values()):
                z, _ = squelette.mosaique(SOURCES / f["sources"]["relief"], "mns", boite, pas)
                self.cartes.append((z - f["niveaux"]["nm_ign69"], boite, pas))

    def mailles(self, emprise):
        """(X, Y, Z) des mailles de MNS dont le centre est dans l'emprise (Lambert), de la première carte qui la
        contient ; None hors des cartes."""
        for z, (bx0, by0, bx1, by1), pas in self.cartes:
            if not shapely.box(bx0, by0, bx1, by1).contains(emprise):
                continue
            x0, y0, x1, y1 = emprise.bounds
            c0, c1 = max(int((x0 - bx0) // pas), 0), min(int((x1 - bx0) // pas) + 1, z.shape[1])
            r0, r1 = max(int((by1 - y1) // pas), 0), min(int((by1 - y0) // pas) + 1, z.shape[0])
            X, Y = np.meshgrid(bx0 + (np.arange(c0, c1) + 0.5) * pas, by1 - (np.arange(r0, r1) + 0.5) * pas)
            dans = shapely.contains_xy(emprise, X, Y)
            return X[dans], Y[dans], z[r0:r1, c0:c1][dans], pas
        return None


def ouvrir(g, r):
    """Ouverture morphologique (angles vifs) : ce qui est plus étroit que 2 r disparaît."""
    return shapely.buffer(shapely.buffer(g, -r, join_style="mitre"), r, join_style="mitre")


def paliers(emprise, X, Y, Z, coeur, pas, egout, faitage) -> list | None:
    """Terrasses : [(surface, cote)] du plus bas (l'emprise entière, à l'égout) au plus haut (au faîtage), d'après les
    pics de l'histogramme des cotes du cœur ; None s'il n'y en a pas deux."""
    z = Z[coeur]
    bornes = np.arange(egout - 1.0, faitage + 1.0 + PAS_PALIER, PAS_PALIER)
    compte, _ = np.histogram(z, bornes)
    lisse = np.convolve(compte, (1, 2, 1), "same")
    milieux = (bornes[:-1] + bornes[1:]) / 2
    pics = [k for k in range(len(lisse)) if lisse[k] > 0 and lisse[k] >= lisse[max(k - 1, 0)]
            and lisse[k] >= lisse[min(k + 1, len(lisse) - 1)]]
    poids = {k: int((np.abs(z - milieux[k]) <= SAUT / 2).sum()) for k in pics}
    seuil = max(PART_PALIER * len(z), AIRE_PALIER / pas ** 2)
    retenus = []
    for k in sorted(pics, key=lambda k: -poids[k]):
        if poids[k] >= seuil and all(abs(milieux[k] - milieux[j]) >= SAUT for j in retenus):
            retenus.append(k)
    if len(retenus) < 2:
        return None
    niveaux = sorted(float(np.median(z[np.abs(z - milieux[k]) <= SAUT / 2])) for k in retenus)
    rang = np.abs(Z[:, None] - np.array(niveaux)[None]).argmin(axis=1)   # toutes les mailles de l'emprise
    surfaces = [(emprise, egout)]
    for k in range(1, len(niveaux)):
        carres = shapely.box(X[rang >= k] - pas / 2, Y[rang >= k] - pas / 2, X[rang >= k] + pas / 2,
                             Y[rang >= k] + pas / 2)
        s = ouvrir(shapely.union_all(carres), OUVERTURE)
        s = shapely.simplify(shapely.intersection(s, emprise), SIMPLE_PALIER, preserve_topology=True)
        reste = shapely.difference(emprise, s)   # bandes minces entre le palier et le mur : au palier
        s = shapely.intersection(shapely.union(s, shapely.difference(reste, ouvrir(reste, BORD_PALIER))), emprise)
        s = shapely.union_all([g for g in shapely.get_parts(s) if g.geom_type == "Polygon" and g.area >= AIRE_PALIER])
        if not s.is_empty:
            surfaces.append((s, faitage if k == len(niveaux) - 1 else niveaux[k]))
    return surfaces if len(surfaces) > 1 else None


def cuve(emprise, X, Y, Z, coeur, faitage) -> dict | None:
    """Toit d'une cuve d'après le MNS (seuils en tête du fichier) : fixe, {forme « cone », egout = faîtage − flèche
    mesurée} ; flottant, {forme « flottant », pont : cote du dedans au MNS}, robe au faîtage du maître (le maître le
    porte au haut de la robe) ; None ni l'un ni l'autre (dessin d'avant : choisir). `cuve` : l'inscription de bati.py
    (`extras.cuves`, en tête de bati.py), sans le sommet construit."""
    centre = shapely.get_coordinates(emprise.centroid)[0]
    r = np.hypot(*(shapely.get_coordinates(emprise.exterior) - centre).T).max()
    d = np.hypot(X - centre[0], Y - centre[1])
    milieu, anneau, dedans = coeur & (d < max(0.15 * r, 1.5)), coeur & (d >= 0.75 * r) & (d < 0.9 * r), coeur & (d < 0.9 * r)
    flanc = coeur & (d >= 0.4 * r) & (d < 0.55 * r)
    if not (milieu.any() and anneau.any() and flanc.any() and (~coeur).any()):
        return None
    sommet, bord, robe = float(np.median(Z[milieu])), float(np.median(Z[anneau])), float(np.percentile(Z[~coeur], 98))
    mesure = {"centre": round(sommet, 2), "bord": round(bord, 2), "robe_mns": round(robe, 2)}
    if (sommet - bord >= FLECHE_FIXE and robe - bord <= JANTE_FIXE
            and float(np.median(Z[flanc])) - bord >= PENTE_FIXE * (sommet - bord)):
        egout = round(faitage - (sommet - bord), 2)
        return {"forme": "cone", "egout": egout, "fleche": round(sommet - bord, 2),
                "cuve": {"forme": "fixe", "robe": egout, "pont": None}} | mesure
    # ESTIME : le pont est à la cote du remplissage du jour du relevé LiDAR HD, pas un état moyen de la cuve
    pont = float(np.median(Z[dedans]))
    if robe - pont > JANTE_FIXE and faitage - pont > JANTE_FIXE and 2 * r >= DIAMETRE_FLOTTANT:
        pont = round(pont, 2)
        return {"forme": "flottant", "pont": pont, "cuve": {"forme": "flottant", "robe": round(faitage, 2), "pont": pont}} | mesure
    return None


def choisir(emprise, egout, faitage, voulue, reservoir, terrasse, releve, sol=None) -> dict:
    """Forme du toit d'une emprise (Lambert) : {forme, eqm (par forme essayée), mailles, angle | paliers}. `sol` : le
    plus bas le long des murs (m NM), pour le toit lourd (en tête du fichier)."""
    mesure = releve.mailles(emprise)
    if mesure is None:
        return {"forme": voulue, "motif": "hors du MNS"}
    X, Y, Z, pas = mesure
    ok = np.isfinite(Z)
    X, Y, Z = X[ok], Y[ok], Z[ok]
    points = shapely.points(X, Y)
    coeur = shapely.distance(points, emprise.boundary) >= DEDANS
    if coeur.sum() < MAILLES_MIN:
        return {"forme": voulue, "motif": f"{int(coeur.sum())} mailles de MNS"}
    if reservoir and (toit := cuve(emprise, X, Y, Z, coeur, faitage)):
        return toit | {"mailles": int(coeur.sum())}
    zc = Z[coeur]
    h, tan_max = faitage - egout, math.tan(math.radians(bati.PENTE_MAX))
    eqm = lambda pred: float(np.sqrt(np.mean((zc - pred) ** 2)))
    essais = {}
    rayon = shapely.maximum_inscribed_circle(emprise).length
    dist = shapely.distance(points[coeur], emprise.boundary)
    if voulue == "plat":
        essais["plat"] = eqm(faitage)
    elif voulue == "pans":   # hauteur bornée par la pente, comme bati.volume (à peu près : il borne chaque triangle)
        hp = min(h, tan_max * bati.RETRAIT_PANS * rayon)
        pans = egout + hp * np.minimum(1.0, dist / (bati.RETRAIT_PANS * rayon))
        essais["pans"] = eqm(pans)
    else:
        essais["etage"] = eqm(np.where(dist >= bati.RETRAIT_ETAGE * rayon, faitage, egout))
    choix = {"forme": voulue}
    if h > bati.PANS_MIN:
        xy = np.column_stack([X[coeur], Y[coeur]])
        if reservoir:
            centre = shapely.get_coordinates(emprise.centroid)[0]
            c = shapely.get_coordinates(emprise.exterior)
            r = np.hypot(*(c - centre).T).max()
            d, v = c[1:] - c[:-1], centre - c[:-1]   # pente d'un pan du cône : h sur la distance du centre à son côté
            if h <= tan_max * (np.abs(d[:, 0] * v[:, 1] - d[:, 1] * v[:, 0]) / np.hypot(*d.T)).min():
                essais["cone"] = eqm(faitage - h * np.minimum(1.0, np.hypot(*(xy - centre).T) / r))
        else:
            for a, angle in enumerate(axes(emprise) if not terrasse else ()):   # un toit-terrasse n'a pas de pans
                largeur = np.ptp(shapely.get_coordinates(emprise) @ np.array([-math.sin(angle), math.cos(angle)]))
                for k in range(1, int(largeur // TRAVEE_MIN) + 1):
                    if h * 2 * k / largeur <= tan_max:   # pente des pans : h sur la demi-travée
                        essais[f"travees_{a}_{k}"] = eqm(travees_cote(emprise, angle, k, egout, faitage)[0](xy))
            p = paliers(emprise, X, Y, Z, coeur, pas, egout, faitage)
            if p:
                pred = np.full(len(zc), egout)
                for s, cote in p[1:]:
                    pred[shapely.contains_xy(s, X[coeur], Y[coeur])] = cote
                essais["paliers"] = eqm(pred)
                choix["paliers"] = p
    meilleure = min(essais, key=essais.get)
    if meilleure != voulue and essais[meilleure] <= (1 - GAIN) * essais[voulue]:
        choix["forme"] = meilleure.split("_")[0]
        if choix["forme"] == "travees":
            a, k = map(int, meilleure.split("_")[1:])
            choix |= {"angle": axes(emprise)[a], "travees": k}
    mi_pente = lambda z: float(np.mean((z > egout + hp / 4) & (z < egout + 3 * hp / 4)))
    if (choix["forme"] == "pans" and sol is not None and h >= LOURD * (egout - sol)
            and mi_pente(zc) < PENTE_VUE * mi_pente(pans) and np.percentile(zc, 75) >= egout + hp / 2):
        # toit lourd que le MNS ne montre pas, haut du toit vu (en tête du fichier) : dessus plats
        essais |= {"plat": eqm(faitage), "etage": eqm(np.where(dist >= bati.RETRAIT_ETAGE * rayon, faitage, egout))}
        choix |= {"forme": min(("plat", "etage", "paliers"), key=lambda f: essais.get(f, math.inf)),
                  "motif": "pans absents du MNS"}
    return choix | {"eqm": {k: round(v, 2) for k, v in sorted(essais.items(), key=lambda e: e[1])[:4]},
                    "mailles": int(coeur.sum())}


# --- l'étape ----------------------------------------------------------------------------------------------------------

def eau_navigable(fiches: dict):
    """Eau navigable des maîtres (Lambert) : mailles du MNT maître dans le contour, à plus de SOUS_ZH sous le ZH
    (planches : direction de l'œil, sol)."""
    parts = []
    for m, f in fiches.items():
        if not (MAITRES / m / "mnt_maitre.tif").exists() or "contour" not in f.get("emprise", {}):
            continue
        with rasterio.open(MAITRES / m / "mnt_maitre.tif") as r:
            z, tr = r.read(1), r.transform
        eau = (z < f["niveaux"]["zh"] - SOUS_ZH) & np.isfinite(z)
        formes = [shapely.geometry.shape(g) for g, v in rasterio.features.shapes(eau.astype("uint8"), eau, transform=tr)]
        parts.append(shapely.intersection(shapely.union_all(formes), shapely.Polygon(f["emprise"]["contour"])))
    return shapely.union_all(parts)


class Enrichir:
    """L'étape, appelée par bati.construire pour chaque bâtiment construit : None (bâtiment de bati.py), ou
    ([(matériau, parties)] du corps, [(matériau, parties)] du détail, forme, note). `vus` : {id_monde: distance} de
    visibilite.distances ; `notes` : {id_monde: note} des bâtiments vus à moins de LIDAR."""

    def __init__(self, fiches: dict, vus: dict):
        # maîtres à LiDAR HD, niveaux et contour (la base n'en a pas : son bâti n'existe pas, § 7.5.2)
        fiches = {m: f for m, f in fiches.items() if {"relief", "niveaux"} <= f.keys() and "contour" in f.get("emprise", {})}
        self.releve, self.vus, self.notes = Releve(fiches), vus, {}

    def preparer(self, palette: dict) -> dict:
        self.palette = palette | {"rdc": {nom: {"octets": dessiner_rdc(nom)} for nom in RDC}}
        return self.palette

    def __call__(self, o, simple, coin, bas, garde, egout, faitage, voulue):
        vu = self.vus.get(o["id_monde"], math.inf)
        if vu > LIDAR:
            return None
        proche = vu <= DETAIL
        nom, toit = o["x3d_gabarit"].split("/")
        reservoir = nom == "reservoir"
        choix = choisir(simple, egout, faitage, voulue, reservoir, toit == "terrasse", self.releve, bas + garde)
        forme = choix["forme"]
        note = {k: v for k, v in choix.items() if k != "paliers"} | {"vu_m": round(vu, 1), "detail": proche}
        self.notes[o["id_monde"]] = note
        if forme == voulue and not proche:   # toit de bati.py, rien à ajouter : le bâtiment de bati.py
            return None
        local = shapely.transform(simple, lambda p: p - coin)
        mur, sol = self.palette["murs"][nom], bas + garde
        materiau = f"mur_{nom}" if reservoir else f"toit_{toit}"
        try:
            if forme == "cone":   # toit fixe : égout du maître, ou faîtage moins la flèche mesurée (cuve)
                corps, detail = cone(local, bas, sol, choix.get("egout", egout), faitage, nom), {}
            elif forme == "flottant":
                corps, detail = flottant(local, bas, sol, faitage, choix["pont"], nom, toit), {}
            elif forme == "travees":
                corps, detail = travees(local, bas, sol, egout, faitage, choix["angle"], choix["travees"], nom, mur,
                                        materiau, proche)
            elif forme == "paliers":   # niveaux hauts depuis l'égout : rien de leurs murs dans le volume du bas
                corps, detail = {}, {}
                niveaux = [shapely.transform(s, lambda p: p - coin) for s, _ in choix["paliers"]]
                for k, (s, cote) in enumerate(choix["paliers"]):   # dalle : hors des paliers plus hauts (toit une fois)
                    c, d = prisme(niveaux[k], bas if k == 0 else egout, sol, cote, nom, mur, materiau, proche and k == 0,
                                  proche, shapely.difference(niveaux[k], shapely.union_all(niveaux[k + 1:])))
                    ajouter(corps, c)
                    ajouter(detail, d)
                note["paliers"] = [round(c, 2) for _, c in choix["paliers"]]
            elif forme == "plat" or reservoir:
                corps, detail = prisme(local, bas, sol, faitage, nom, mur, materiau, proche, proche)
            else:   # pans, etage : toit de bati.py, rez-de-chaussée
                pans, toits, forme = bati.volume(local, bas, sol, egout, faitage, forme, mur.get("travee_m", 1.0),
                                                 mur.get("etage_m", 1.0))
                if forme == "plat":
                    corps, detail = prisme(local, bas, sol, faitage, nom, mur, materiau, proche, proche)
                else:
                    corps = ajouter(facades(local, bas, sol, egout, nom, mur, proche),
                                    {f"mur_{nom}": pans[1:], materiau: toits})
                    detail = {}
        except ValueError as e:
            note["motif"] = f"retombe sur bati.py ({e})"
            return None
        note["forme"] = forme
        return sorted(corps.items()), sorted(detail.items()), forme, note


# --- contrôles : identité, planches, coûts ----------------------------------------------------------------------------

def fiche(m):
    return tomllib.loads((CONFIG / "zones" / f"{m}.toml").read_text(encoding="utf-8"))


def entrees(maitres_noms=MAITRES_ENRICHIS) -> tuple:
    """Entrées de bati.construire pour les maîtres, comme monde.placer (sans le dédoublonnage) : (couches, sols par
    id_monde, remarquables posés, fiches)."""
    from outils.monde_3d import generer as gen, monde
    couches, sols, remarquables, fiches = {c: [] for c in gabarit.BATI}, {}, [], {}
    for m in maitres_noms:
        fiches[m] = fiche(m)
        maitre = gen.lire_maitre(MAITRES / m / "maitre.gpkg")
        # sol du monde au point, comme monde.placer : lit les grilles de build/monde (grilles.py d'abord)
        sol = monde.sol_maitre(fiches[m], gen.sol_zone(m, maitre))
        grues = {o["id_monde"] for o in maitre["CRANES_P"]}
        remarquables += [(p["id_monde"], p["modele"], gen.poser(gen.emprise_sol(gen.BANQUE / p["fichier"]),
                                                                  *p["position"], p["rotation_deg"]))
                         for p in gen.placements(maitre, sol, fiches[m]["niveaux"]) if p["id_monde"] not in grues]
        for c in gabarit.BATI:
            couches[c] += maitre[c]
            sols |= {o["id_monde"]: sol for o in maitre[c]}
    # rien ne se crée deux fois (§ 7.8.1, étape 8) : une clé de la BD TOPO, celle du maître dont le contour contient
    # le centre, sinon du plus ancien (simplification de monde.dedoublonner, qui juge aussi à 5 cm)
    garde = {}
    for c in gabarit.BATI:
        for o in couches[c]:
            cle = (re.search(r"[A-Z]{8}\d{16}", o["SORIND"] or "") or [o["id_monde"]])[0]
            dans = shapely.Polygon(fiches[maitre_de(o)]["emprise"]["contour"]).contains(o["geometry"].centroid)
            if cle not in garde or (dans and not garde[cle][1]):
                garde[cle] = (o["id_monde"], dans)
    gardes = {i for i, _ in garde.values()}
    return {c: [o for o in objs if o["id_monde"] in gardes] for c, objs in couches.items()}, sols, remarquables, fiches


def maitre_de(o) -> str:
    return {"LHV": "le_havre", "PDM": "port_2000"}[o["id_monde"].split("-")[0]]


def identite() -> None:
    """Bâti des maîtres par bati.py du dernier commit et par bati.py d'aujourd'hui sans l'étape : mêmes octets de
    chaque .glb, même registre (tuiles carrées de 1 km, comme generer)."""
    texte = subprocess.run(["git", "show", "HEAD:outils/monde_3d/bati.py"], cwd=RACINE, capture_output=True,
                           check=True).stdout
    spec = importlib.util.spec_from_loader("bati_avant", loader=None)
    avant = importlib.util.module_from_spec(spec)
    exec(compile(texte, "bati_avant", "exec"), avant.__dict__)
    from outils.monde_3d import generer as gen
    couches, sols, remarquables, fiches = entrees()
    pm95 = fiches[MAITRES_ENRICHIS[0]]["niveaux"]["pm95"]
    a = avant.construire(couches, pm95, sols, remarquables, 1000, gen.ENFOUISSEMENT)
    b = bati.construire(couches, pm95, sols, remarquables, 1000, gen.ENFOUISSEMENT)
    empreinte = lambda r: hashlib.sha256(b"".join(k.__repr__().encode() + v for k, v in sorted(r[0].items()))
                                         + json.dumps(r[1], sort_keys=False, default=str).encode()).hexdigest()
    assert a[0].keys() == b[0].keys() and all(a[0][k] == b[0][k] for k in a[0]), "octets différents"
    assert json.dumps(a[1], default=str) == json.dumps(b[1], default=str), "registre différent"
    print(f"identité : {len(a[0])} .glb de bâti ({sum(map(len, a[0].values()))} octets), {len(a[1])} bâtiments au "
          f"registre ; bati.py du commit {subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=RACINE, capture_output=True, text=True).stdout.strip()} "
          f"et d'aujourd'hui sans l'étape : mêmes octets, même registre (SHA-256 {empreinte(a)[:12]} = {empreinte(b)[:12]})")


CAPTURES = next(p for p in RACINE.parents if (p / "captures").is_dir()) / "captures" / "monde_bati_enrichi"
YEUX = (10.0, 25.0)            # m NM : hauteur d'œil, passerelle basse et haute (tâche du prototype)
DISTANCES = (300.0, 1000.0)    # m : de l'œil au point de la façade le plus proche de l'eau : bornes de la bande
CHAMP = 40.0                   # degrés : champ vertical de la vue normale de Phileas (socle/postes_vue.gd, CHAMP_DEFAUT)
ECRAN = (1920, 1080)           # pixels : écran de la vue. ESTIME (plein HD)
RAYON_SOL = 1200.0             # m : terrain autour du bâtiment, à la cote de son pied, hors de l'eau navigable. ESTIME
COULEUR_SOL = (118, 116, 106)  # ESTIME : gris des quais (mise en scène)
# Lecture comme l'étude du front de mer et poste/vue3d/decor_objets.gd : GLTFDocument, images écartées
LIRE_GD = """extends SceneTree
func _init() -> void:
	var chemins := OS.get_cmdline_user_args()
	for passe in 3:
		for chemin in chemins:
			var t0 := Time.get_ticks_usec()
			var document := GLTFDocument.new()
			var etat := GLTFState.new()
			etat.handle_binary_image = GLTFState.HANDLE_BINARY_DISCARD_TEXTURES
			var noeud: Node = null
			if document.append_from_file(chemin, etat) == OK:
				noeud = document.generate_scene(etat)
			if passe > 0:
				print("%s;%d;%s" % [chemin, Time.get_ticks_usec() - t0, noeud != null])
			if noeud != null:
				noeud.free()
	quit()
"""


def mesure_glb(octets: bytes) -> dict:
    """Triangles par nœud, primitives (appels de dessin), octets et octets d'images d'un .glb."""
    n = int.from_bytes(octets[12:16], "little")
    g = json.loads(octets[20:20 + n])
    par = {nd["name"]: sum(g["accessors"][q["indices"]]["count"] // 3 for q in g["meshes"][nd["mesh"]]["primitives"])
           for nd in g["nodes"] if "mesh" in nd}
    images = sum(g["bufferViews"][i["bufferView"]]["byteLength"] for i in g.get("images", []))
    return {"triangles": sum(par.values()), "noeuds": par,
            "primitives": sum(len(m["primitives"]) for m in g["meshes"]), "octets": len(octets), "images": images}


def lire_godot(chemins: list, dossier: Path) -> dict:
    """{chemin: µs} de lecture par Godot sans fenêtre (médiane de deux passes après une de chauffe)."""
    import os
    script = dossier / "lire.gd"
    script.write_text(LIRE_GD, encoding="utf-8")
    r = subprocess.run([os.environ["GODOT_PYTHEAS"], "--headless", "--script", str(script), "--", *map(str, chemins)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    temps = {}
    for ligne in r.stdout.splitlines():
        champs = ligne.rsplit(";", 2)
        if len(champs) == 3 and champs[2] == "true":
            temps.setdefault(champs[0], []).append(int(champs[1]))
    if not temps:
        raise SystemExit("Godot : aucune lecture\n" + r.stdout[-2000:] + r.stderr[-2000:])
    return {f: float(np.median(v)) for f, v in temps.items()}


def mesurer(dossiers: list) -> None:
    """Bâti de chaque dossier (remarquables/ d'un monde produit) : .glb, triangles par nœud, octets, primitives,
    lecture par Godot sans fenêtre."""
    with tempfile.TemporaryDirectory() as tmp:
        for d in map(Path, dossiers):
            fichiers = sorted(d.glob("bati_*.glb"))
            m = [mesure_glb(f.read_bytes()) for f in fichiers]
            temps = lire_godot([f.as_posix() for f in fichiers], Path(tmp))
            noeuds = {}
            for x in m:
                for k, v in x["noeuds"].items():
                    noeuds[k] = noeuds.get(k, 0) + v
            print(f"{d} : {len(fichiers)} .glb, {sum(x['triangles'] for x in m)} triangles {noeuds}, "
                  f"{sum(x['octets'] for x in m)} octets (images {sum(x['images'] for x in m)}), "
                  f"{sum(x['primitives'] for x in m)} primitives, lecture Godot {sum(temps.values()) / 1000:.0f} ms")


def sol_glb(centre, eau, cote: float, coin) -> bytes:
    """Terrain plat à la cote du pied du bâtiment, sur RAYON_SOL autour de lui, hors de l'eau navigable."""
    terre = shapely.difference(shapely.buffer(centre, RAYON_SOL, quad_segs=16), eau)
    terre = shapely.transform(shapely.simplify(terre, 5.0), lambda p: p - coin)   # marches du MNT de 5 m
    dessus, flancs = faces_sures(terre, cote), bande(terre, -2.0, cote)
    return bati.glb([{"nom": "sol", "couleur": COULEUR_SOL, "image": None,
                      "positions": np.concatenate([dessus[0], flancs[0]]),
                      "normales": np.concatenate([dessus[1], flancs[1]]),
                      "uv": np.zeros((len(dessus[0]) + len(flancs[0]), 2)),
                      "triangles": np.concatenate([dessus[3], flancs[3] + len(dessus[0])])}], "ETDEL, bati_enrichi.py")


def planches(nombre: int) -> None:
    """Planches de `nombre` bâtiments de la bande de DETAIL à LIDAR dont le toit change, de formes différentes
    d'abord (premiers par id_monde) : bâti de bati.py au-dessus, enrichi dessous."""
    from outils.monde_3d import generer as gen
    t0 = time.perf_counter()
    couches, sols, remarquables, fiches = entrees()
    pm95, garde = fiches[MAITRES_ENRICHIS[0]]["niveaux"]["pm95"], gen.ENFOUISSEMENT
    vus = visibilite.distances(couches, fiches, pm95)
    enrichir = Enrichir(fiches, vus)
    eau = eau_navigable(fiches)
    print(f"sources et visibilité : {time.perf_counter() - t0:.0f} s")
    objets = {o["id_monde"]: (c, o) for c in gabarit.BATI for o in couches[c]}
    seul = lambda i: {c: [objets[i][1]] if objets[i][0] == c else [] for c in gabarit.BATI}
    choisis, formes = [], set()
    for i in sorted(i for i, d in vus.items() if DETAIL < d <= LIDAR and i in objets):
        if len(choisis) == nombre:
            break
        c, o = objets[i]
        simple = shapely.simplify(o["geometry"], bati.TOLERANCE, preserve_topology=True)
        coin = (round(simple.centroid.x), round(simple.centroid.y))
        glbs, reg = bati.construire(seul(i), pm95, sols, remarquables, lambda x, y: (("b",), coin), garde, enrichir)
        forme = reg[i].get("enrichi", {}).get("forme")
        if forme and forme not in formes:
            formes.add(forme)
            choisis.append((i, simple, coin))
    CAPTURES.mkdir(parents=True, exist_ok=True)
    lignes, travail = [], {"champ_deg": CHAMP, "largeur": ECRAN[0], "hauteur": ECRAN[1], "marge": 12, "batiments": []}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for k, (i, simple, coin) in enumerate(choisis, 1):
            o, centre = objets[i][1], simple.centroid
            versions = {}
            for v, e in (("avant", None), ("apres", enrichir)):
                glbs, reg = bati.construire(seul(i), pm95, sols, [], lambda x, y: (("b",), coin), garde, e)
                (tmp / f"{i}_{v}.glb").write_bytes(glbs[("b",)])
                versions[v] = (mesure_glb(glbs[("b",)]), reg[i])
            reg = versions["avant"][1]
            (tmp / f"{i}_sol.glb").write_bytes(sol_glb(centre, eau, reg["sol"], coin))
            faitage = o["HEIGHT"] + pm95
            proche, bord = shapely.get_coordinates(shapely.shortest_line(simple, eau))
            u = bord - proche
            if np.hypot(*u) < 1.0:   # bâtiment au bord de l'eau : depuis son centre
                u = bord - (centre.x, centre.y)
            u = u / np.hypot(*u)
            cible = [centre.x - coin[0], centre.y - coin[1], (reg["sol"] + faitage) / 2]
            vues = [{"nom": f"{int(y)}m_{int(d)}m", "oeil": [*(proche + u * d - coin), y], "cible": cible}
                    for y in YEUX for d in DISTANCES]
            travail["batiments"].append({"nom": f"{k:02d}", "sortie": str(tmp), "sol": str(tmp / f"{i}_sol.glb"),
                                         "versions": {v: str(tmp / f"{i}_{v}.glb") for v in versions}, "vues": vues})
            lignes.append((k, i, o, versions, versions["apres"][1].get("enrichi", {}), vus[i]))
        (tmp / "vues.json").write_text(json.dumps(travail, ensure_ascii=False), encoding="utf-8")
        t1 = time.perf_counter()
        r = subprocess.run([str(gen.BLENDER), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
                            str(Path(__file__).with_name("bati_enrichi_blender.py")), "--", str(tmp / "vues.json")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:] + "\nBlender a échoué")
        print(f"Blender : {time.perf_counter() - t1:.0f} s")
        composer(lignes, tmp)
    for k, i, o, versions, note, d in lignes:
        a, b = versions["avant"][0], versions["apres"][0]
        print(f"{k:02d} {i} {o['x3d_gabarit']} vu à {d:.0f} m : {versions['avant'][1]['forme']} -> "
              f"{note.get('forme', '-')} ; triangles {a['triangles']} -> {b['triangles']} ; "
              f"{json.dumps(note, ensure_ascii=False)}")


def composer(lignes, tmp: Path) -> None:
    """Une planche par bâtiment : avant au-dessus, après dessous ; colonnes : œil à 10 puis 25 m, aux deux distances,
    chaque vue aux pixels de l'écran (ECRAN, CHAMP)."""
    police = lambda t: ImageFont.truetype("arial.ttf", t)
    vues = [f"{int(y)}m_{int(d)}m" for y in YEUX for d in DISTANCES]
    for k, i, o, versions, note, d in lignes:
        images = {(v, w): Image.open(tmp / f"{k:02d}_{w}_{v}.png").convert("RGB")
                  for v in ("avant", "apres") for w in vues}
        larg = [max(images[(v, w)].width for v in ("avant", "apres")) for w in vues]
        haut = [max(images[(v, w)].height for w in vues) for v in ("avant", "apres")]
        marge, titre, etiquette, gauche = 16, 70, 26, 70
        planche = Image.new("RGB", (max(sum(larg) + marge * (len(vues) + 1) + gauche, 1100),
                                    titre + sum(haut) + 2 * etiquette + marge * 3), (245, 245, 242))
        dessin = ImageDraw.Draw(planche)
        a, b = versions["avant"][0], versions["apres"][0]
        dessin.text((marge, 8), f"{i} — {o['x3d_gabarit']} — vu de l'eau navigable à {d:.0f} m (bande de 300 m à 1 km)",
                    fill=(0, 0, 0), font=police(20))
        dessin.text((marge, 38), f"avant : bâti collé, toit {versions['avant'][1]['forme']}, {a['triangles']} triangles"
                                 f" — après : toit {note.get('forme', '-')} tiré du LiDAR HD, {b['triangles']} triangles"
                                 f" — écart au MNS (m) {note.get('eqm', '-')}",
                    fill=(60, 60, 60), font=police(14))
        y = titre
        for r, v in enumerate(("avant", "apres")):
            x = marge + gauche
            dessin.text((marge, y + etiquette + haut[r] // 2 - 10), "avant" if v == "avant" else "après",
                        fill=(0, 0, 0), font=police(18))
            for c, w in enumerate(vues):
                if r == 0:
                    oeil, dist = w.split("_")
                    dessin.text((x, y), f"œil {oeil[:-1]} m, à {dist[:-1]} m", fill=(0, 0, 0), font=police(15))
                planche.paste(images[(v, w)], (x, y + etiquette))
                x += larg[c] + marge
            y += haut[r] + etiquette + marge
        planche.save(CAPTURES / f"bande_{k:02d}_{i}.png", optimize=True)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--identite", action="store_true", help="bâti sans l'étape : mêmes octets qu'au dernier commit")
    ap.add_argument("--planches", type=int, metavar="N", help="N bâtiments de la bande de 300 m à 1 km : planches")
    ap.add_argument("--mesurer", nargs="+", metavar="DOSSIER", help="bati_*.glb de ces dossiers : coûts par nœud")
    a = ap.parse_args()
    if a.identite:
        identite()
    if a.mesurer:
        mesurer(a.mesurer)
    if a.planches:
        planches(a.planches)


if __name__ == "__main__":
    main()
