# ETDEL © 2026 — aperçu d'une cellule S-57 relue par GDAL : teintes de profondeur, isobathes, sondes, ouvrages
"""Aperçu de la cellule de port d'une zone, pour la relire sans ouvrir de lecteur de cartes :

    python -m outils.monde_s57.apercu --zone le_havre

Sorties : build/apercus/<zone>/cellule.png (toute la cellule) et cellule_<vue>.png pour chaque vue de la table
[apercus] de la fiche (x_min, y_min, x_max, y_max en mètres Lambert Manche) ; pour une autre bande que le port
(approche, bande 4), cellule_u4.png et cellule_u4_<vue>.png aux mêmes cadrages : le raccord se lit d'une image à
l'autre. Tout vient de la cellule écrite, relue par le pilote S-57 de GDAL et ramenée au Lambert Manche ; rien du
maître ni des dérivés.
Teintes : ESTIME, proches de celles d'un ECDIS de jour (estran vert, bleus du moins profond au plus profond, terre
chamois), sans valeur de norme ; fonds dragués en tireté avec leur DRVAL1.
Navigation et amers : symboles de relecture de outils/monde_s57/navigation.py, sans valeur de norme (une forme par
classe, à la première couleur de la marque), nom ou brassiage, caractère des feux, limites des secteurs, alignement,
pontons, sigle des stations de signaux (SS) et de radar (Ra).
"""

import argparse
import tomllib

import matplotlib

matplotlib.use("Agg")   # aucune fenêtre
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np   # noqa: E402
import pyogrio   # noqa: E402
import pyogrio.raw   # noqa: E402
import shapely   # noqa: E402
from matplotlib.collections import LineCollection, PatchCollection   # noqa: E402
from matplotlib.patches import PathPatch   # noqa: E402
from matplotlib.path import Path as Trace   # noqa: E402
from pytheas.commun.geo import convergence, geo_vers_monde   # noqa: E402

from outils.chemins import BUILD, CONFIG   # noqa: E402
from outils.monde_s57.derives import bandes   # noqa: E402
from outils.monde_s57.exporteur import BANDE, dossier, nom_cellule   # noqa: E402
from outils.monde_s57.navigation import TEINTES as COULEURS, caractere   # noqa: E402

# (profondeur minimale de la tranche, teinte) : la teinte d'une surface est celle de la dernière borne ≤ son DRVAL1.
TEINTES = ((-99.0, "#8fbf8f"), (0.0, "#7fb6e6"), (2.0, "#9fcbee"), (5.0, "#bfdcf4"), (10.0, "#d9eafa"),
           (20.0, "#eef6fd"))
TERRE, OUVRAGE, BATIMENT = "#e8d9a0", "#b9a56a", "#a0703c"
# Forme et taille du symbole de chaque classe ponctuelle : celles de navigation.tracer.
MARQUES = {"BOYLAT": ("o", 7), "BOYCAR": ("D", 7), "BOYSPP": ("X", 7), "BCNLAT": ("^", 6), "BCNCAR": ("^", 6),
           "BCNSPP": ("^", 6), "MORFAC": ("s", 4), "LNDMRK": ("*", 9), "WRECKS": ("+", 9), "OBSTRN": ("x", 7),
           "UWTROC": ("+", 7), "BERTHS": ("$B$", 7), "BUISGL": ("p", 8), "SILTNK": ("h", 8), "CRANES": ("P", 7)}


def relire(chemin) -> dict[str, tuple[np.ndarray, dict]]:
    """{classe: (géométries en Lambert Manche, {attribut: valeurs})} de la cellule, par GDAL."""
    couches = {}
    for classe, _ in pyogrio.list_layers(chemin):
        if classe != "DSID":
            meta, _, wkb, valeurs = pyogrio.raw.read(chemin, layer=classe)
            en_plan = shapely.transform(shapely.from_wkb(wkb), lambda p: np.column_stack(
                [*geo_vers_monde(p[:, 1], p[:, 0]), *p.T[2:]]), include_z=True)
            couches[classe] = (en_plan, dict(zip(meta["fields"], valeurs)))
    return couches


def _surfaces(axe, geometries, couleurs, **style) -> None:
    traces = [Trace.make_compound_path(*(Trace(np.asarray(a.coords)) for a in (g.exterior, *g.interiors)))
              for g in geometries]
    axe.add_collection(PatchCollection([PathPatch(t) for t in traces], facecolors=couleurs, **style))


def _lignes(axe, geometries, **style) -> None:
    axe.add_collection(LineCollection([np.asarray(g.coords)[:, :2] for g in shapely.get_parts(geometries)], **style))


def _balisage(axe, couches: dict, visible) -> None:
    """Navigation de la cellule relue ; rien n'est écrit hors de la vue."""
    def objets(classe: str) -> list[tuple]:
        geometries, a = couches.get(classe, ((), {}))
        return [(g, {c: v[i] for c, v in a.items()}) for i, g in enumerate(geometries)]

    def ecrire(texte: str, g, decalage, **style) -> None:
        if texte and visible.contains(g):
            axe.annotate(texte, (g.x, g.y), xytext=decalage, textcoords="offset points", fontsize=6, zorder=9,
                         bbox={"fc": "white", "ec": "none", "alpha": 0.6, "pad": 0.5}, **style)

    def couleur(a: dict, defaut: str) -> str:    # COLOUR : liste de codes, ou rien
        return defaut if a.get("COLOUR") is None else COULEURS.get(a["COLOUR"][0], defaut)

    for classe, style in (("PONTON", {"colors": "#c06000", "linewidths": 1.5}),
                          ("RECTRC", {"colors": "black", "linewidths": 1.0}),
                          ("NAVLNE", {"colors": "black", "linewidths": 1.0, "linestyles": "--"})):
        for g, a in objets(classe):
            _lignes(axe, g, zorder=6, **style)
            vu = shapely.intersection(g, visible)
            if classe != "PONTON" and not vu.is_empty:    # orientation de l'alignement, au milieu de sa part visible
                ecrire(f"{a['ORIENT']:g}°".replace(".", ","), vu.interpolate(0.5, normalized=True), (0, 3), ha="center")
    for classe, (forme, taille) in MARQUES.items():
        for g, a in objets(classe):
            if g.geom_type != "Point":    # bâtiment ou silo en surface : pas de symbole
                continue
            axe.plot(g.x, g.y, marker=forme, ls="none", mfc=couleur(a, "white"), mec="black", mew=0.6, ms=taille,
                     zorder=7)
            brassiage = a.get("VALSOU")
            ecrire(" ".join(([a["OBJNAM"]] if a.get("OBJNAM") else [])
                            + ([f"{brassiage:g}".replace(".", ",")] if brassiage is not None and brassiage == brassiage
                               else [])), g, (4, -9))
    for g, a in objets("TOPMAR"):
        ecrire("T", g, (-3, 5), color=couleur(a, "black"), fontweight="bold")
    for classe, sigle in (("SISTAT", "SS"), ("RADSTA", "Ra")):    # sigles de la carte : station de signaux, radar
        for g, a in objets(classe):
            ecrire(sigle, g, (-14, 5), color="darkmagenta", fontweight="bold")
    for g, a in objets("FOGSIG"):
        ecrire(f"brume {a['SIGPER']:g} s".replace(".", ","), g, (4, -17), color="darkmagenta")
    feux = {}
    for g, a in objets("LIGHTS"):
        teinte = couleur(a, "magenta")
        a["COLOUR"] = ",".join(a["COLOUR"] if a["COLOUR"] is not None else ())    # écriture du maître, pour caractere()
        feux.setdefault((g.x, g.y), []).append(caractere(a))
        if a["SECTR1"] == a["SECTR1"]:    # relèvements vrais pris du large : limites tracées du feu vers le large, en
            portee = 1852.0 * min(a["VALNMR"] if a["VALNMR"] == a["VALNMR"] else 1.0, 1.0)    # grille, sur 1 M au plus
            for limite in (a["SECTR1"], a["SECTR2"]):
                cap = np.radians(limite + 180.0 - convergence(g.x, g.y))
                axe.plot([g.x, g.x + portee * np.sin(cap)], [g.y, g.y + portee * np.cos(cap)], color=teinte, lw=0.8,
                         ls=":", zorder=6)
    for (x, y), caracteres in feux.items():
        axe.plot(x, y, marker=(3, 0, 200), ms=11, mfc="none", mec="magenta", mew=1.2, zorder=8)
        ecrire(" ; ".join(dict.fromkeys(caracteres)), shapely.Point(x, y), (4, 4), color="darkmagenta")


def dessiner(couches: dict, boite, chemin, titre: str) -> None:
    x_min, y_min, x_max, y_max = boite
    figure, axe = plt.subplots(figsize=(16, 16 * (y_max - y_min) / (x_max - x_min)))
    visible = shapely.box(*boite)

    def teinte(drval1: float) -> str:
        return [c for borne, c in TEINTES if borne <= drval1][-1]

    for classe, bord in (("DEPARE", "none"), ("DRGARE", "#5a5a5a")):
        geometries, a = couches.get(classe, ((), {}))
        if len(geometries):
            _surfaces(axe, geometries, [teinte(v) for v in a["DRVAL1"]], edgecolors=bord, linestyles="--",
                      linewidths=0.6, zorder=1)
    for g, v in zip(*(couches["DRGARE"][0], couches["DRGARE"][1]["DRVAL1"])) if "DRGARE" in couches else ():
        p = shapely.intersection(g, visible)
        if not p.is_empty:    # mention du fond dragué, au point intérieur de sa partie visible
            p = p.representative_point()
            axe.text(p.x, p.y, f"dragué {v:g} m", ha="center", fontsize=8, style="italic", color="#303030", zorder=6)
    if "LNDARE" in couches:
        _surfaces(axe, couches["LNDARE"][0], TERRE, edgecolors="none", zorder=2)
    for classe, teinte in (("BUAARE", "#d2b48c"), ("BUISGL", BATIMENT), ("SILTNK", BATIMENT), ("BRIDGE", "#707070")):
        geometries = couches.get(classe, ((), {}))[0]    # bâti et ponts en surface ; en point, un symbole (_balisage)
        if len(geometries):
            _surfaces(axe, geometries[shapely.get_type_id(geometries) == 3], teinte, edgecolors="none", zorder=2)
    if "DEPCNT" in couches:
        geometries, a = couches["DEPCNT"]
        for valeur in np.unique(a["VALDCO"]):    # isobathe 0 en vert sombre, les autres en bleu ; cote en légende
            _lignes(axe, geometries[a["VALDCO"] == valeur], colors="#2f6f2f" if valeur == 0 else "#3f6fa8",
                    linewidths=0.9 if valeur in (0, 10) else 0.5, zorder=3, label=f"isobathe {valeur:g} m")
    for classe, couleur, epaisseur in (("COALNE", "#404040", 0.8), ("SLCONS", "black", 1.2)):
        geometries = couches.get(classe, ((), {}))[0]
        if len(geometries):
            surfaces = geometries[shapely.get_type_id(geometries) == 3]
            if len(surfaces):
                _surfaces(axe, surfaces, OUVRAGE, edgecolors=couleur, linewidths=epaisseur, zorder=4)
            _lignes(axe, geometries[shapely.get_type_id(geometries) != 3], colors=couleur, linewidths=epaisseur,
                    zorder=5)
    if "SOUNDG" in couches:
        for x, y, z in shapely.get_coordinates(couches["SOUNDG"][0], include_z=True):
            if x_min < x < x_max and y_min < y < y_max:
                axe.text(x, y, f"{z:.1f}".replace(".", ","), ha="center", va="center", fontsize=6.5,
                         color="#202020", zorder=7)
    if "M_COVR" in couches:
        geometries, a = couches["M_COVR"]
        _surfaces(axe, geometries[a["CATCOV"] == 2], "#d0d0d0", edgecolors="none", hatch="///", zorder=0)
    _balisage(axe, couches, visible)
    axe.set(xlim=(x_min, x_max), ylim=(y_min, y_max), aspect="equal", title=titre,
            xlabel="x Lambert Manche (m)", ylabel="y Lambert Manche (m)")
    axe.legend(loc="lower left", fontsize=7)
    figure.savefig(chemin, dpi=130, bbox_inches="tight")
    plt.close(figure)
    print("Aperçu écrit :", chemin)


def apercevoir(zone: str) -> None:
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    sortie = BUILD / "apercus" / zone
    sortie.mkdir(parents=True, exist_ok=True)
    e = fiche["emprise"]
    vues = {"": (e["x_min"], e["y_min"], e["x_max"], e["y_max"]),
            **{f"_{vue}": boite[:4] for vue, boite in fiche.get("apercus", {}).items()}}
    for bande in bandes(fiche):
        nom = nom_cellule(zone, fiche, bande)
        couches = relire(dossier(zone, fiche) / nom)
        for suffixe, boite in vues.items():
            dessiner(couches, boite, sortie / f"cellule{'' if bande == BANDE else f'_u{bande}'}{suffixe}.png",
                     f"{nom} relue par GDAL — Ne pas utiliser pour la navigation")


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description="Aperçu de la cellule de port d'une zone, relue par GDAL")
    arguments.add_argument("--zone", required=True, help="nom de la fiche de zone : config/zones/<zone>.toml")
    apercevoir(arguments.parse_args().zone)
