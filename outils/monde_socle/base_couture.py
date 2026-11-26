# ETDEL © 2026 — base, couture : contrôle du bord commun de deux fenêtres voisines de la base
"""Couture de deux fenêtres voisines de la base (docs/30_monde.md, § 7.5.1 ; § 7.10.1) :

    python -m outils.monde_socle.base_couture <zone_a> <zone_b>

Lit les deux maîtres, les deux MNT et les deux dérivés, ne modifie rien, et dit le long du bord commun des deux
limites ([emprise].contour des fiches) :
- terres et côtes (bloquant) : chaque bout de côte posé sur le bord a son pendant de l'autre côté à SEUIL_COTE près ;
  entre ces bouts, le bord est à terre des deux côtés ou en eau des deux côtés ;
- MNT, dans le recouvrement des deux rectangles, sur les mailles des deux fenêtres à MARGE_RECTANGLE au plus du bord
  (la marge que tout rectangle garantit ; au-delà, le liseré d'une fiche peut être comblé faute de dalles), écart maille
  à maille (B − A) : en mer, jugé côté par côté (chaque fenêtre face à la marge du rectangle de l'autre), bloquant si
  aucun côté ne tient sous SEUIL_MER et l'écart du transformateur approché (DEPLACEMENT_MER) ; à terre, médiane et
  maximum seulement (niveau moyen interpolé entre des sites des RAM différents) ;
- carte, par bande commune (liste) : chaque isobathe qui arrive au bord et la distance au bout de même valeur de l'autre
  côté ; les tranches de profondeur (DRVAL1, DRVAL2) de part et d'autre, tronçon par tronçon, l'estran (DRVAL2 = 0)
  comparé comme tel, sa borne −H étant propre à chaque zone (derives.deriver) ;
- sondes (liste) : distance au bord de la plus proche, de chaque côté.
Terre et mer se lisent à DECALAGE de part et d'autre du bord, chaque côté dans sa zone.
"""

import argparse
import tomllib

import numpy as np
import rasterio
import rasterio.features
import rasterio.windows
import shapely

from outils.chemins import CONFIG, MAITRES
from outils.monde_s57.derives import TOLERANCE_POSITION, bandes, lire, sortie_derives
from outils.monde_s57.maitre_essai import TOLERANCE_LIMITE, ok
from outils.monde_socle import base_terre
from outils.monde_socle.base_terre import MARGE_RECTANGLE

SEUIL_COTE = 0.015    # m : ESTIME, chaque maître pose le même point d'OSM sur sa grille (squelette.PRECISION, 0,01 m) : un
#                       cran au plus par axe, 14,1 mm en diagonale (base/base_fecamp : 10,0 mm, un cran en x)
SEUIL_MER = 1e-5      # m : ESTIME, simple précision du MNT (derives.PRECISION_MNT) : même source, mêmes mailles
# shortcut: fonds.Grille.projeter garde la tolérance par défaut de rasterio.warp.reproject (transformateur approché,
# 0,125 pixel de la source) : chaque fenêtre lit le MNT de façade jusqu'à DEPLACEMENT_MER à côté du point juste, d'où
# en mer un écart admis de SEUIL_MER + 2 × DEPLACEMENT_MER × la plus forte pente des 3 × 3 mailles voisines (le point
# lu ne sort pas d'elles, 13,9 m < 25 m). À ramener à SEUIL_MER seul quand projeter passera à tolerance=0, MNT refaits.
DEPLACEMENT_MER = 0.125 * 0.001 * 111_320   # m : ESTIME, 0,125 pixel du MNT de façade (pas de 0,001°, en-tête de
#                                             l'ASC HOMONIM) ; 1° de latitude ≈ 111,32 km, le plus long côté du pixel
DECALAGE = 0.5        # m : ESTIME, de part et d'autre du bord ; bien plus que l'écart limite–maître (TOLERANCE_LIMITE)
PAS_BORD = 1.0        # m : ESTIME, pas de lecture des tranches le long du bord (liste)


def fiche_de(zone: str) -> dict:
    return tomllib.loads((CONFIG / "zones" / f"{zone}.toml").read_text(encoding="utf-8"))


def bord_commun(a: shapely.Polygon, b: shapely.Polygon) -> shapely.LineString:
    """Côté commun des deux limites : leurs sommets partagés y sont égaux (base_terre.fenetre_lambert). Un coin de
    l'une posé sur un côté de l'autre (jonction en T, fenêtre bornée sur une tuile) y est d'abord inséré, à
    TOLERANCE_LIMITE près (le côté droit et le coin arrondis au centimètre)."""
    a2 = shapely.snap(a.exterior, b.exterior, TOLERANCE_LIMITE)
    bord = shapely.line_merge(shapely.intersection(a2, shapely.snap(b.exterior, a2, TOLERANCE_LIMITE)))
    ok(bord.geom_type == "LineString", f"bord commun d'un seul tenant : {bord.length:.2f} m, "
       f"{shapely.get_num_coordinates(bord)} sommets")
    return bord


def de_part_et_d_autre(bord, a, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Points du côté de a et du côté de b, à DECALAGE du bord, aux abscisses s le long du bord."""
    p, q = (shapely.get_coordinates(shapely.line_interpolate_point(bord, s + d)) for d in (-0.01, 0.01))
    n = (q - p)[:, ::-1] * (-1.0, 1.0) / np.hypot(*(q - p).T)[:, None]
    m = (p + q) / 2
    signe = 1.0 if a.contains(shapely.Point(m[0] + DECALAGE * n[0])) else -1.0
    return shapely.points(m + signe * DECALAGE * n), shapely.points(m - signe * DECALAGE * n)


def terres_cotes(bord, zones: dict, limites: dict) -> None:
    (za, a), (zb, _) = limites.items()
    bouts = {}
    for z in zones:
        cotes = [o["geometry"] for o in lire(MAITRES / z / "maitre.gpkg", "COALNE_L")]
        p = shapely.points(np.concatenate([np.empty((0, 2)), *(shapely.get_coordinates(c)[[0, -1]] for c in cotes)]))
        bouts[z] = p[shapely.dwithin(p, bord, TOLERANCE_LIMITE)]
    (pa, pb) = bouts.values()
    ecart = shapely.distance(pa[:, None], pb[None, :]) if len(pa) and len(pb) else np.zeros((len(pa), len(pb)))
    apparies = len(pa) == len(pb) and (not len(pa) or (ecart.min(axis=1) <= SEUIL_COTE).all()
                                       and (ecart.min(axis=0) <= SEUIL_COTE).all())
    print(f"  bouts de côte sur le bord : {za} {len(pa)}, {zb} {len(pb)} ; écart au pendant "
          + (", ".join(f"{1000 * e:.1f} mm" for e in ecart.min(axis=1)) if len(pa) and len(pb) else "—"))
    ok(apparies, f"chaque bout de côte posé sur le bord a son pendant de l'autre côté à {SEUIL_COTE * 1000:.0f} mm près")
    s = np.unique(np.r_[0.0, shapely.line_locate_point(bord, pa), bord.length])   # pb : leurs pendants, appariés
    milieux = (s[:-1] + s[1:]) / 2
    cote_a, cote_b = de_part_et_d_autre(bord, a, milieux)
    terre = [shapely.union_all([o["geometry"] for o in lire(MAITRES / z / "maitre.gpkg", "LNDARE_A")]) for z in zones]
    ta, tb = shapely.contains(terre[0], cote_a), shapely.contains(terre[1], cote_b)
    for k in np.flatnonzero(ta != tb):
        print(f"    discordance de {s[k]:.1f} à {s[k + 1]:.1f} m le long du bord : {za} {'terre' if ta[k] else 'eau'}, "
              f"{zb} {'terre' if tb[k] else 'eau'}")
    ok((ta == tb).all(), f"{len(milieux)} tronçons du bord entre bouts de côte : terre des deux côtés ({ta.sum()}) ou eau "
       f"des deux côtés ({(~ta).sum()}), aucune terre face à de l'eau ; terre sur {np.diff(s)[ta].sum():.0f} m du bord")


def mnt(bord, zones: dict, limites: dict) -> None:
    za, zb = zones
    fichiers = [rasterio.open(MAITRES / z / "mnt_maitre.tif") for z in zones]
    fa, fb = fichiers
    boite = (max(fa.bounds.left, fb.bounds.left), max(fa.bounds.bottom, fb.bounds.bottom),
             min(fa.bounds.right, fb.bounds.right), min(fa.bounds.top, fb.bounds.top))
    ok(fa.res == fb.res and boite[0] < boite[2] and boite[1] < boite[3],
       f"recouvrement des rectangles : x {boite[0]:.0f} à {boite[2]:.0f}, y {boite[1]:.0f} à {boite[3]:.0f}, mailles de "
       f"{fa.res[0]:g} m")
    fenetres = [rasterio.windows.from_bounds(*boite, f.transform) for f in fichiers]
    ok(all(float(v).is_integer() for w in fenetres for v in (w.col_off, w.row_off, w.width, w.height)),
       "mailles des deux MNT confondues dans le recouvrement")
    za_, zb_ = (f.read(1, window=w.round_offsets().round_lengths()) for f, w in zip(fichiers, fenetres))
    transformation = rasterio.windows.transform(fenetres[0], fa.transform)
    terres = [o["geometry"] for z in zones for o in lire(MAITRES / z / "maitre.gpkg", "LNDARE_A")]
    terre = rasterio.features.rasterize(terres, za_.shape, transform=transformation).astype(bool)
    x, y = transformation * np.meshgrid(np.arange(za_.shape[1]) + 0.5, np.arange(za_.shape[0]) + 0.5)
    pres = shapely.dwithin(shapely.points(x, y), bord, MARGE_RECTANGLE) & np.logical_or.reduce(
        [shapely.contains_xy(l, x, y) for l in limites.values()])
    print(f"  MNT comparé sur {pres.sum()} mailles des deux fenêtres à {MARGE_RECTANGLE:.0f} m au plus du bord")
    for f in fichiers:
        f.close()
    ecart = zb_ - za_
    # Rivières à marée et biefs des fiches ([eau].rivieres, [eau].biefs) : leurs fonds (Litto3D, carte, bief) sont ramenés
    # au niveau moyen interpolé par fenêtre entre des sites des RAM différents, comme la terre : comparés à part, sans seuil.
    rivieres = [g for z, f in zones.items() for k, g in base_terre.eau_de(f, shapely.box(*boite)).items()
                if k in f.get("eau", {}).get("rivieres", []) or k in f.get("eau", {}).get("biefs", {})]
    riviere = rasterio.features.rasterize(rivieres, za_.shape, transform=transformation).astype(bool) if rivieres         else np.zeros(za_.shape, bool)
    terre &= ~riviere
    for nom, m in (("mer", ~terre & ~riviere & pres), ("rivières et biefs", riviere & pres), ("terre", terre & pres)):
        e = np.abs(ecart[m])
        print(f"  MNT {zb} − {za}, {nom} (terre : celle des deux maîtres) : {m.sum()} mailles, |écart| médiane "
              + (f"{np.median(e):.4f} m, maximum {e.max():.4f} m ; mailles à plus de 1 mm : {(e > 1e-3).sum()}"
                 if m.any() else "—"))
    pente = np.maximum(*(np.hypot(*np.gradient(z.astype("float64"), fa.res[0])) for z in (za_, zb_)))
    pente = np.lib.stride_tricks.sliding_window_view(np.pad(pente, 1, mode="edge"), (3, 3)).max(axis=(2, 3))
    admis = SEUIL_MER + 2 * DEPLACEMENT_MER * pente
    # Couture jugée sur les fenêtres (orchestrateur général, 26/11/2026) : de chaque côté, la fenêtre face à la marge du
    # rectangle de l'autre ; il suffit qu'une marge redonne la fenêtre voisine. Une marge faite sans les sources de la
    # voisine (Kingsdown : base_opale n'a pas de côte anglaise) n'est pas un défaut.
    cotes = {}
    for z, l in limites.items():
        m = ~terre & ~riviere & pres & shapely.contains_xy(l, x, y)
        e, a = np.abs(ecart[m]), admis[m]
        cotes[z] = bool(e.size) and bool((e <= a).all())
        print(f"  MNT en mer, côté {z} ({z} face à la marge de l'autre) : {m.sum()} mailles"
              + (f", |écart| maximum {e.max():.4f} m, au plus {(e / a).max():.0%} de l'admis" if e.size else ""))
    vides = not any(np.any(~terre & ~riviere & pres & shapely.contains_xy(l, x, y)) for l in limites.values())
    ok(vides or any(cotes.values()),
       f"MNT en mer : écart maille à maille au plus {SEUIL_MER:g} m + 2 × {DEPLACEMENT_MER:.1f} m × la pente voisine, "
       f"d'un côté au moins : " + ", ".join(f"{z} {'oui' if v else 'non'}" for z, v in cotes.items()))


def carte(bord, zones: dict, limites: dict) -> None:
    (za, a), (zb, _) = limites.items()
    sans = [z for z, f in zones.items() if "s57" not in f]
    if sans:   # fenêtre sans cellule (pas de table [s57], donc pas de dérivés) : rien à comparer sur la carte
        print(f"  carte : aucune, pas de table [s57] dans la fiche de {', '.join(sans)}")
        return
    for bande in sorted(set(bandes(zones[za])) & set(bandes(zones[zb])), reverse=True):
        derives = {z: {t: lire(sortie_derives(z, bande), t) for t in ("DEPARE_A", "DEPCNT_L", "SOUNDG_P")}
                   for z in zones}
        print(f"  carte, bande {bande} :")
        # Isobathes : bouts posés sur le bord (à la tolérance de position, la zone à données suivant la limite à
        # moins qu'elle), et distance au bout de même valeur de l'autre côté.
        bouts = {}
        for z in zones:
            l = derives[z]["DEPCNT_L"]
            p = shapely.points(np.concatenate([np.empty((0, 2)), *(shapely.get_coordinates(o["geometry"])[[0, -1]]
                                                                    for o in l)]))
            v = np.repeat([o["VALDCO"] for o in l], 2)
            pres = shapely.dwithin(p, bord, TOLERANCE_POSITION)
            bouts[z] = (p[pres], v[pres])
        for z, autre in ((za, zb), (zb, za)):
            p, v = bouts[z]
            q, w = bouts[autre]
            for k in np.argsort(shapely.line_locate_point(bord, p)):
                d = shapely.distance(p[k], q[w == v[k]])
                print(f"    isobathe {v[k]:g} m de {z} au bord à {shapely.line_locate_point(bord, p[k]):.0f} m : "
                      + (f"pendant de {autre} à {d.min():.2f} m" if d.size else f"aucune isobathe {v[k]:g} m de {autre}"))
        # Tranches de part et d'autre, tous les PAS_BORD mètres ; tronçons discordants listés.
        s = np.arange(PAS_BORD / 2, bord.length, PAS_BORD)
        etiquettes = []
        for z, points in zip(zones, de_part_et_d_autre(bord, a, s)):
            surfaces = [o["geometry"] for o in derives[z]["DEPARE_A"]]
            tranches = ["estran" if o["DRVAL2"] == 0 else f"{o['DRVAL1']:g}–{o['DRVAL2']:g} m"
                        for o in derives[z]["DEPARE_A"]]
            terre = shapely.union_all([o["geometry"] for o in lire(MAITRES / z / "maitre.gpkg", "LNDARE_A")])
            i, j = shapely.STRtree(surfaces).query(points, predicate="within")
            e = np.where(shapely.contains(terre, points), "terre", "hors carte").astype(object)
            e[i] = np.array(tranches, object)[j]
            etiquettes.append(e)
            h = sorted({o["DRVAL1"] for o in derives[z]["DEPARE_A"] if o["DRVAL2"] == 0})
            print(f"    {z} : borne haute de l'estran (−H) {', '.join(f'{x:g}' for x in h) or '—'} m")
        ea, eb = etiquettes
        coupures = np.flatnonzero((ea[1:] != ea[:-1]) | (eb[1:] != eb[:-1])) + 1
        debuts, fins = np.r_[0, coupures], np.r_[coupures, len(s)]
        concordant = discordant = 0.0
        for d, f in zip(debuts, fins):
            longueur = (f - d) * PAS_BORD
            if ea[d] == eb[d]:
                concordant += longueur
            else:
                discordant += longueur
                print(f"    tronçon de {s[d] - PAS_BORD / 2:.0f} à {s[f - 1] + PAS_BORD / 2:.0f} m ({longueur:.0f} m) : "
                      f"{za} {ea[d]}, {zb} {eb[d]}")
        print(f"    tranches de part et d'autre du bord : concordantes sur {concordant:.0f} m, discordantes sur "
              f"{discordant:.0f} m ({len(debuts)} tronçons)")
        for z in zones:
            sondes = [o for o in derives[z]["SOUNDG_P"]]
            if not sondes:   # fenêtre sans eau en carré de sondes (XX3SAVAL) : rien à mesurer
                print(f"    {z} : aucune sonde")
                continue
            d = shapely.distance(shapely.points([shapely.get_coordinates(o["geometry"])[0] for o in sondes]), bord)
            print(f"    sonde de {z} la plus proche du bord : à {d.min():.0f} m ({sondes[d.argmin()]['sonde']:g} m)")


def main() -> None:
    arguments = argparse.ArgumentParser(description="Couture de deux fenêtres voisines de la base (§ 7.5.1)")
    arguments.add_argument("zones", nargs=2, help="fiches config/zones/<zone>.toml des deux fenêtres")
    zones = {z: fiche_de(z) for z in arguments.parse_args().zones}
    limites = {z: shapely.Polygon(f["emprise"]["contour"]) for z, f in zones.items()}
    print(f"Couture de {' et '.join(zones)}")
    bord = bord_commun(*limites.values())
    terres_cotes(bord, zones, limites)
    carte(bord, zones, limites)
    mnt(bord, zones, limites)   # en dernier : ses listes viennent avant son seuil


if __name__ == "__main__":
    main()
