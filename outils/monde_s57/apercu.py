# ETDEL © 2026 — aperçu d'une cellule S-57 relue par GDAL : teintes de profondeur, isobathes, sondes, ouvrages
"""Aperçu de la cellule de port d'une zone, pour la relire sans ouvrir de lecteur de cartes :

    python -m outils.monde_s57.apercu --zone le_havre

Sorties : build/apercus/<zone>/cellule.png (toute la cellule) et cellule_<vue>.png pour chaque vue de la table
[apercus] de la fiche (x_min, y_min, x_max, y_max en mètres Lambert Manche). Tout vient de la cellule écrite, relue
par le pilote S-57 de GDAL et ramenée au Lambert Manche ; rien du maître ni des dérivés.
Teintes : ESTIME, proches de celles d'un ECDIS de jour (estran vert, bleus du moins profond au plus profond, terre
chamois), sans valeur de norme ; fonds dragués en tireté avec leur DRVAL1.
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
from pytheas.commun.geo import geo_vers_monde   # noqa: E402

from outils.chemins import BUILD, CONFIG   # noqa: E402
from outils.monde_s57.exporteur import BANDE, PRODUCTEUR   # noqa: E402

# (profondeur minimale de la tranche, teinte) : la teinte d'une surface est celle de la dernière borne ≤ son DRVAL1.
TEINTES = ((-99.0, "#8fbf8f"), (0.0, "#7fb6e6"), (2.0, "#9fcbee"), (5.0, "#bfdcf4"), (10.0, "#d9eafa"),
           (20.0, "#eef6fd"))
TERRE, OUVRAGE = "#e8d9a0", "#b9a56a"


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
    axe.set(xlim=(x_min, x_max), ylim=(y_min, y_max), aspect="equal", title=titre,
            xlabel="x Lambert Manche (m)", ylabel="y Lambert Manche (m)")
    axe.legend(loc="lower left", fontsize=7)
    figure.savefig(chemin, dpi=130, bbox_inches="tight")
    plt.close(figure)
    print("Aperçu écrit :", chemin)


def apercevoir(zone: str) -> None:
    fiche = tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))
    nom = f"{PRODUCTEUR}{BANDE}{fiche.get('s57', {}).get('cellule', zone.upper())}.000"
    couches = relire(BUILD / "enc" / "ENC_ROOT" / nom)
    dossier = BUILD / "apercus" / zone
    dossier.mkdir(parents=True, exist_ok=True)
    e = fiche["emprise"]
    vues = {"": (e["x_min"], e["y_min"], e["x_max"], e["y_max"]),
            **{f"_{vue}": boite[:4] for vue, boite in fiche.get("apercus", {}).items()}}
    for suffixe, boite in vues.items():
        dessiner(couches, boite, dossier / f"cellule{suffixe}.png",
                 f"{nom} relue par GDAL — Ne pas utiliser pour la navigation")


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description="Aperçu de la cellule de port d'une zone, relue par GDAL")
    arguments.add_argument("--zone", required=True, help="nom de la fiche de zone : config/zones/<zone>.toml")
    apercevoir(arguments.parse_args().zone)
