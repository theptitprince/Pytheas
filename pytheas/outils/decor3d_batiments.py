# ETDEL © 2026 — décor 3D (J11c) : bâtiments extrudés (BD TOPO, OpenStreetMap) et tabliers des ponts (BD TOPO)
"""Bâtiments et ouvrages d'art du décor 3D.

- **Bâtiments de la BD TOPO** (IGN, Licence Ouverte 2.0) : emprise extrudée du sol (`altitude_minimale_sol`) au toit
  (moyenne de `altitude_minimale_toit` et `altitude_maximale_toit` quand les deux sont publiées : volume d'un toit à
  deux pans ; sinon `altitude_maximale_toit`, sinon sol + `hauteur`, sinon sol + étages × hauteur_etage, sinon sol +
  hauteur_batiment, ESTIME comptée) ; toit plat ; fondations de 2 m sous le sol (terrain en pente). Murs d'une couleur
  sobre selon la nature et l'usage (choix de rendu), toit texturé par l'orthophoto (sa vraie couleur vue d'avion).
- **Bâtiments d'OpenStreetMap** (Angleterre, ODbL) : emprise des chemins `building=*` de l'extrait figé de la zone ;
  hauteur = `height`, sinon `building:levels` × hauteur_etage, sinon médiane (MNS − MNT) de l'Environment Agency dans
  l'emprise, sinon hauteur_batiment (ESTIME).
- **Ponts et viaducs** : tronçons de route et de voie ferrée de la BD TOPO hors sol (`position_par_rapport_au_sol` ≠ 0),
  géométrie 3D (altitude de la chaussée à chaque sommet) : tablier de la largeur publiée (`largeur_de_chaussee` + 2 m
  de trottoirs et dispositifs, ESTIME ; 10 m par défaut pour une voie ferrée double, ESTIME) et 2,5 m d'épaisseur
  (ESTIME), parapets.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from pytheas.outils.decor3d_raster import aire_signee, simplifier_anneau

# Couleurs des murs (linéaires, choix de rendu) : nom du matériau → couleur.
COULEURS_MURS = {
    "murs_residentiel": (0.62, 0.56, 0.47),
    "murs_industriel": (0.42, 0.44, 0.45),
    "murs_religieux": (0.55, 0.50, 0.41),
    "murs_defaut": (0.55, 0.52, 0.47),
}


def sorte_batiment(proprietes: dict) -> str:
    nature = str(proprietes.get("nature") or "")
    usage = str(proprietes.get("usage_1") or "")
    if nature in ("Eglise", "Chapelle", "Tour, donjon", "Monument", "Château", "Fort, blockhaus, casemate") \
            or usage == "Religieux":
        return "murs_religieux"
    if nature.startswith("Industriel") or nature in ("Serre", "Silo") or usage in ("Industriel", "Agricole"):
        return "murs_industriel"
    if usage == "Résidentiel":
        return "murs_residentiel"
    return "murs_defaut"


@dataclass
class Batiment:
    anneaux: list[np.ndarray]      # (k, 2) en (X, Z) de la tuile ; le premier : extérieur
    sol: float                     # m au-dessus du ZH
    toit: float
    sorte: str
    estime: bool = False
    aire: float = 0.0
    nature: str = ""


@dataclass
class Compteur:
    batiments: int = 0
    hauteurs_estimees: int = 0
    sols_estimes: int = 0
    remarques: list[str] = field(default_factory=list)


def batiments_bdtopo(objets: list[dict], vers_tuile, p: dict, sol_de, compteur: Compteur) -> list[Batiment]:
    """Bâtiments de la BD TOPO. `vers_tuile(lat, lon)` → (X, Z) de la tuile ; `sol_de(X, Z)` → hauteur du terrain au
    ZH (repli sans altitude publiée)."""
    from pytheas.outils.decor3d_zone import anneaux_geojson
    resultat = []
    zh = p["zh_ign69"]
    for objet in objets:
        pr = objet.get("properties") or {}
        if pr.get("etat_de_l_objet") not in (None, "En service"):
            continue
        for poly in anneaux_geojson(objet.get("geometry") or {}):
            anneaux = [np.column_stack(vers_tuile(a[:, 1], a[:, 0])) for a in poly]
            aire = abs(aire_signee(anneaux[0]))
            if aire < 4.0:
                continue
            centre = anneaux[0].mean(axis=0)
            sol = pr.get("altitude_minimale_sol")
            estime = False
            if sol is None or sol < -100:
                sol = float(sol_de(np.array([centre[0]]), np.array([centre[1]]))[0])
                compteur.sols_estimes += 1
                if not np.isfinite(sol):
                    continue
            else:
                sol = float(sol) - zh
            toit_min = pr.get("altitude_minimale_toit")
            toit_max = pr.get("altitude_maximale_toit")
            if toit_max is not None and toit_max > -100:
                toit = float(toit_max) - zh
                if toit_min is not None and toit_min > -100:
                    toit = 0.5 * (float(toit_min) + float(toit_max)) - zh
            elif pr.get("hauteur"):
                toit = sol + float(pr["hauteur"])
            elif pr.get("nombre_d_etages"):
                toit = sol + float(pr["nombre_d_etages"]) * p["hauteur_etage"]
                estime = True
            else:
                toit = sol + p["hauteur_batiment"]
                estime = True
            if estime:
                compteur.hauteurs_estimees += 1
            toit = max(toit, sol + 2.5)
            resultat.append(Batiment(anneaux, sol, toit, sorte_batiment(pr), estime, aire, str(pr.get("nature") or "")))
            compteur.batiments += 1
    return resultat


def batiments_osm(chemins: list[tuple[np.ndarray, dict]], vers_tuile, p: dict, sol_de, hauteur_mns,
                  compteur: Compteur) -> list[Batiment]:
    """Bâtiments OpenStreetMap : chemins fermés (lat, lon) et étiquettes ; `hauteur_mns(anneau (X, Z))` → hauteur
    médiane MNS − MNT dans l'emprise (NaN si inconnue)."""
    resultat = []
    for latlon, tags in chemins:
        a = np.column_stack(vers_tuile(latlon[:, 0], latlon[:, 1]))
        aire = abs(aire_signee(a))
        if aire < 4.0:
            continue
        centre = a.mean(axis=0)
        sol = float(sol_de(np.array([centre[0]]), np.array([centre[1]]))[0])
        if not np.isfinite(sol):
            continue
        hauteur = None
        try:
            if "height" in tags:
                hauteur = float(str(tags["height"]).replace("m", "").strip())
            elif "building:levels" in tags:
                hauteur = float(tags["building:levels"]) * p["hauteur_etage"]
        except ValueError:
            hauteur = None
        estime = False
        if hauteur is None:
            h = hauteur_mns(a)
            if np.isfinite(h) and h > 2.0:
                hauteur = float(h)
            else:
                hauteur = p["hauteur_batiment"]
                estime = True
                compteur.hauteurs_estimees += 1
        genre = tags.get("building", "yes")
        sorte = ("murs_religieux" if genre in ("church", "cathedral", "chapel", "castle") else
                 "murs_industriel" if genre in ("industrial", "warehouse", "commercial", "retail", "hangar") else
                 "murs_residentiel" if genre in ("house", "residential", "apartments", "terrace", "detached",
                                                 "semidetached_house") else "murs_defaut")
        resultat.append(Batiment([a], sol, sol + max(hauteur, 2.5), sorte, estime, aire))
        compteur.batiments += 1
    return resultat


def extruder(batiments: list[Batiment], simplification: float, avec_trous: bool, fondation: float = 2.0):
    """Murs (par sorte) et toits d'une liste de bâtiments : rend (murs {sorte: (pos, nor, tri)}, toits (pos, nor, tri))."""
    from pytheas.outils.triangulation import trianguler
    murs: dict[str, list] = {}
    toits_p, toits_t = [], []
    nb_toit = 0
    for b in batiments:
        anneaux = [simplifier_anneau(a, simplification) for a in (b.anneaux if avec_trous else b.anneaux[:1])]
        anneaux = [a for a in anneaux if len(a) >= 3]
        if not anneaux:
            continue
        # Extérieur dans le sens trigonométrique du plan (e, n) = (X, −Z) ; trous dans l'autre sens.
        orientes = []
        for k, a in enumerate(anneaux):
            plan = np.column_stack([a[:, 0], -a[:, 1]])
            ccw = aire_signee(plan) > 0
            if (k == 0) != ccw:
                a = a[::-1]
            orientes.append(a)
        sommets, tri = trianguler([[(float(x), float(z)) for x, z in a] for a in orientes])
        if not tri:
            continue
        s = np.array(sommets)
        t = np.array(tri, dtype=np.int64).reshape(-1, 3)
        pos = np.column_stack([s[:, 0], np.full(len(s), b.toit), s[:, 1]])
        a0, a1, a2 = pos[t[:, 0]], pos[t[:, 1]], pos[t[:, 2]]
        retourner = np.cross(a1 - a0, a2 - a0)[:, 1] < 0
        t[retourner] = t[retourner][:, [0, 2, 1]]
        toits_p.append(pos)
        toits_t.append(t + nb_toit)
        nb_toit += len(pos)
        liste = murs.setdefault(b.sorte, [])
        for a in orientes:
            liste.append((a, b.sol - fondation, b.toit))
    resultat_murs = {}
    for sorte, anneaux in murs.items():
        resultat_murs[sorte] = parois(anneaux)
    toits = None
    if toits_p:
        P = np.concatenate(toits_p)
        toits = (P, np.tile([0.0, 1.0, 0.0], (len(P), 1)), np.concatenate(toits_t))
    return resultat_murs, toits


def parois(anneaux: list[tuple[np.ndarray, float, float]]):
    """Parois verticales d'anneaux (X, Z) orientés (extérieur trigonométrique dans le plan (e, n)) : faces vers
    l'extérieur ; normales plates."""
    p_list, n_list = [], []
    for a, bas, haut in anneaux:
        b = np.roll(a, -1, axis=0)
        d = b - a
        longueur = np.hypot(d[:, 0], d[:, 1])
        ok = longueur > 1e-3
        a, b, d, longueur = a[ok], b[ok], d[ok], longueur[ok]
        if len(a) == 0:
            continue
        # Extérieur à droite du sens trigonométrique (e, n) : droite = (dn, −de) ; X = e, Z = −n.
        de, dn = d[:, 0], -d[:, 1]
        nx, nz = dn / longueur, de / longueur        # (e, n) normal = (dn, −de) → X = dn, Z = −(−de) = de
        k = len(a)
        quad = np.empty((k, 4, 3))
        quad[:, 0] = np.column_stack([a[:, 0], np.full(k, haut), a[:, 1]])
        quad[:, 1] = np.column_stack([a[:, 0], np.full(k, bas), a[:, 1]])
        quad[:, 2] = np.column_stack([b[:, 0], np.full(k, bas), b[:, 1]])
        quad[:, 3] = np.column_stack([b[:, 0], np.full(k, haut), b[:, 1]])
        p_list.append(quad.reshape(-1, 3))
        n_list.append(np.repeat(np.column_stack([nx, np.zeros(k), nz]), 4, axis=0))
    if not p_list:
        return None
    P = np.concatenate(p_list)
    N = np.concatenate(n_list)
    q = np.arange(len(P) // 4) * 4
    tri = np.concatenate([np.column_stack([q, q + 1, q + 2]), np.column_stack([q, q + 2, q + 3])])
    a0, a1, a2 = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    inverser = np.einsum("ij,ij->i", np.cross(a1 - a0, a2 - a0), N[tri[:, 0]]) < 0
    tri[inverser] = tri[inverser][:, [0, 2, 1]]
    return P, N, tri


# --- Ponts ----------------------------------------------------------------------------------------------------------
LARGEUR_VOIE_FERREE = 10.0       # m, tablier d'une voie ferrée double (ESTIME)
EPAISSEUR_TABLIER = 2.5          # m (ESTIME)
ACCOTEMENTS = 2.0                # m ajoutés à la chaussée publiée (ESTIME)
HAUTEUR_PARAPET = 1.2            # m (ESTIME)


@dataclass
class Tablier:
    points: np.ndarray             # (k, 3) X, Y (chaussée au ZH), Z
    largeur: float
    nom: str = ""
    ident: str = ""                # identifiant BD TOPO et rang de la partie (dédoublonnage entre tuiles)


def tabliers_bdtopo(objets: list[dict], vers_tuile, p: dict, ferroviaire: bool) -> list[Tablier]:
    resultat = []
    for objet in objets:
        pr = objet.get("properties") or {}
        g = objet.get("geometry") or {}
        lignes = g.get("coordinates") or []
        if g.get("type") == "LineString":
            lignes = [lignes]
        elif g.get("type") != "MultiLineString":
            continue
        position = str(pr.get("position_par_rapport_au_sol", "0"))
        if position in ("0", "None") or position.startswith("-"):
            continue
        largeur = pr.get("largeur_de_chaussee")
        if ferroviaire:
            largeur = LARGEUR_VOIE_FERREE if int(pr.get("nombre_de_voies") or 2) > 1 else 6.0
        else:
            largeur = float(largeur) + ACCOTEMENTS if largeur else 7.0 + ACCOTEMENTS
        for rang, ligne in enumerate(lignes):
            a = np.asarray(ligne, dtype=np.float64)
            if a.shape[1] < 3 or len(a) < 2 or np.any(a[:, 2] < -100):
                continue
            x, z = vers_tuile(a[:, 1], a[:, 0])
            resultat.append(Tablier(np.column_stack([x, a[:, 2] - p["zh_ign69"], z]), float(largeur),
                                    str(pr.get("cpx_toponyme_route_nommee") or pr.get("cpx_numero") or ""),
                                    f"{objet.get('id', '')}#{rang}"))
    return resultat


def mailler_tabliers(tabliers: list[Tablier]):
    """Tabliers : dessus, dessous, rives et parapets (boîtes le long de chaque segment). Rend (pos, nor, tri)."""
    from pytheas.outils.amers_3d import Assemblage
    asm = Assemblage()
    for t in tabliers:
        pts = t.points
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]
            longueur = math.hypot(b[0] - a[0], b[2] - a[2])
            if longueur < 0.5:
                continue
            asm.poutre(a - np.array([0, EPAISSEUR_TABLIER * 0.5, 0]), b - np.array([0, EPAISSEUR_TABLIER * 0.5, 0]),
                       t.largeur, EPAISSEUR_TABLIER, "amer_beton", recouvrement=0.3)
            for cote in (-1.0, 1.0):
                d = np.array([b[0] - a[0], 0.0, b[2] - a[2]]) / longueur
                lateral = np.array([-d[2], 0.0, d[0]]) * cote * (0.5 * t.largeur - 0.2)
                h = np.array([0.0, 0.5 * HAUTEUR_PARAPET, 0.0])
                asm.poutre(a + lateral + h, b + lateral + h, 0.3, HAUTEUR_PARAPET, "amer_beton", recouvrement=0.1)
    return asm
