# ETDEL © 2026 — étude du raccord : une carte de la base refaite (dérivés + cellule) face au monde et face à la carte d'aujourd'hui
#   carte_diff.py <nom> [<nom>...]   (sorties/<nom>/ de produire.py)
import re
import sys

from commun import *

livre = mosaiques_livrees()
DANS_CONTOURS = graver([(autres, 1)], dtype="uint8") == 1


def drval(chemin):
    zones = sorted([(o["geom"], o["DRVAL1"]) for o in R.lire_couche(chemin, "DEPARE_A")], key=lambda z: z[1])
    return graver(zones, fill=np.nan, dtype="float64"), zones


def isoles(masque, terre):
    """Taches (4-connexité) d'un masque qui ne touchent ni la terre ni le hors-carte : bancs et hauts-fonds isolés."""
    out = []
    for g, v in rasterio.features.shapes(masque[::-1].astype("uint8"), mask=masque[::-1], transform=TRANSFORM, connectivity=4):
        if v == 1:
            p = shapely.geometry.shape(g)
            if not p.buffer(26).intersects(terre):
                out.append(p)
    return out


def apparus(avant, apres):
    a, b = shapely.STRtree(avant), shapely.STRtree(apres)
    return (sum(len(a.query(p, predicate="intersects")) == 0 for p in apres),
            sum(len(b.query(p, predicate="intersects")) == 0 for p in avant))


avant, zones_avant = drval(DERIVES)
hors = ~np.isfinite(avant)
terre = shapely.union_all([shapely.geometry.shape(g) for g, v in rasterio.features.shapes(
    hors[::-1].astype("uint8"), mask=hors[::-1], transform=TRANSFORM, connectivity=4) if v == 1])
shapely.prepare(terre)
for nom in sys.argv[1:]:
    rac = ICI / "sorties" / nom
    der = rac / "build" / "derives" / "base" / "derives_u3.gpkg"
    cel = rac / "enc" / "XX3SEINE.000"
    log = (rac / "production.log").read_text(encoding="utf-8")
    print(f"=== {nom}")
    print("  contrôles de derives et de l'exporteur :", log.count("  ok :"), "ok ;", "; ".join(
        l.strip() for l in log.splitlines() if l.startswith(("  DEPARE", "  vecteurs", "Cellule"))))
    m = re.search(r"vecteurs : (\d+) nœuds isolés, (\d+) nœuds connectés, (\d+) arêtes", log)
    objets = sum(int(n) for n in re.findall(r" (\d+)(?:,|$)", re.search(r"  objets : (.*)", log).group(1)))
    print(f"  enregistrements : {3 + sum(map(int, m.groups())) + objets} (limite 65 535) ; objets {objets}")
    jeux = [preparer_jeu(jeu_derives(der)), preparer_jeu(jeu_cellule(cel))]
    mos = livre
    for lecture in ("maille", "moteur"):
        alt, niv = lire(mos, lecture)
        for j in jeux:
            print(f"  {lecture}/{j['nom']} : {resume(controle(j, alt, niv))}")
    apres, zones_apres = drval(der)
    ok = np.isfinite(avant) & np.isfinite(apres)
    assert (np.isfinite(avant) == np.isfinite(apres)).all(), "zone à données différente"
    # l'estran compté comme une seule classe : sa borne DRVAL1 (−H, la plus grande sur l'eau de la zone) est à part
    ca, cb = np.where(avant < 0, -1.0, avant), np.where(apres < 0, -1.0, apres)
    for lieu, d in (("hors contours", ok & ~DANS_CONTOURS), ("dans les contours", ok & DANS_CONTOURS)):
        print(f"  DRVAL1 {lieu} (estran = une classe) : moins profond {(d & (cb < ca)).sum() * HA:.0f} ha, plus profond "
              f"{(d & (cb > ca)).sum() * HA:.0f} ha ; écart max {np.abs(cb - ca)[d].max(initial=0):.1f} m")
    print(f"  DRVAL1 de l'estran : {min(z[1] for z in zones_avant)} → {min(z[1] for z in zones_apres)} m ; "
          f"DEPARE {len(zones_avant)} → {len(zones_apres)}")
    for lieu, d in (("hors contours", ok & ~DANS_CONTOURS), ("dans les contours", ok & DANS_CONTOURS)):
        ea, eb = d & (avant < 0), d & (apres < 0)
        print(f"  estran {lieu} : {ea.sum() * HA:.0f} → {eb.sum() * HA:.0f} ha (gagné {(eb & ~ea).sum() * HA:.0f}, "
              f"perdu {(ea & ~eb).sum() * HA:.0f})")
    ea, eb = ok & (avant < 0), ok & (apres < 0)
    bord = shapely.union_all([shapely.geometry.shape(g) for g, v in rasterio.features.shapes(
        ea[::-1].astype("uint8"), mask=ea[::-1], transform=TRANSFORM, connectivity=4) if v == 1]).boundary
    ch = ea != eb
    print(f"  limite de l'estran (isobathe 0) déplacée : {ch.sum() * HA:.0f} ha, de "
          f"{shapely.distance(shapely.points(X[ch], Y[ch]), bord).max(initial=0):.0f} m au plus")
    for seuil, libelle in ((0, "bancs découvrants isolés"), (2, "hauts-fonds isolés < 2 m"), (5, "hauts-fonds isolés < 5 m"),
                           (10, "hauts-fonds isolés < 10 m")):
        a_, b_ = isoles(ok & (avant < seuil), terre), isoles(ok & (apres < seuil), terre)
        ap, di = apparus(a_, b_)
        print(f"  {libelle} : {len(a_)} → {len(b_)} (apparus {ap}, disparus {di})")
t("fin")
