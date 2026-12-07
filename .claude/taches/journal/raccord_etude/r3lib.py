# ETDEL © 2026 — étude du raccord : MNT de la base refait avec les MNT des maîtres (R3), dérivés et cellule refaits
# hors du dépôt (chemins des outils redirigés vers le scratchpad ; maître de la base copié, jamais modifié)
import io
import contextlib
import shutil
import time as _time

from commun import *
from outils.monde_s57 import derives as DV, exporteur as EX

SCRATCH = ICI / "sorties"
X0, Y0 = S["boite"]
C0, L0 = round((X0 - bx0) / 25), round((Y0 - by0) / 25)   # maille de 25 m de la base au coin de la boîte de F5


def composite(f5, regle, mos=None, hc=False):
    """MNT de la base (lignes du Sud au Nord, float32) où F5 remplace la base sur chaque maille de 25 m qu'il touche.
    moy : moyenne des 25 sous-mailles de 5 m, la base pour les absentes ; max : la plus haute d'entre elles (la base
    comptée si une manque) ; monde : la plus haute des valeurs des niveaux 15 et 13 de `mos` dont le centre est dans
    la maille (le fond le plus fin que présente le monde), la base où ni l'un ni l'autre. hc : rien de ce qui est dans
    le contour d'un maître (la carte de la base n'y est pas jugée, les cellules du maître y sont) ; la base y reste."""
    z = zb.astype(np.float64).copy()
    if hc:
        jj, ii = np.mgrid[0:f5.shape[0], 0:f5.shape[1]]
        f5 = np.where(shapely.contains_xy(autres, X0 + 5 * (ii + 0.5), Y0 + 5 * (jj + 0.5)), np.nan, f5)
    b = grilles._blocs(f5.astype(np.float64), 5)          # (lignes, colonnes, 25) sur la boîte de F5
    n = np.isfinite(b).sum(axis=2)
    fen = (slice(L0, L0 + b.shape[0]), slice(C0, C0 + b.shape[1]))
    base = z[fen]
    touche = n > 0
    if regle == "moy":
        v = (np.nansum(b, axis=2) + (25 - n) * base) / 25
    elif regle == "max":
        v = np.where(n < 25, np.fmax(np.nanmax(np.where(touche[..., None], b, 0), axis=2), base),
                     np.nanmax(np.where(touche[..., None], b, 0), axis=2))
    if regle in ("moy", "max"):
        base[touche] = v[touche]
        return z.astype(np.float32)
    # monde : max des nœuds de 15 et de 13 dont le centre est dans la maille de 25 m
    haut = np.full(z.shape, -np.inf)
    for niveau in (15, 13):
        I0, J0, a = mos[niveau][:3]
        p = PAS[niveau]
        jj, ii = np.nonzero(np.isfinite(a))
        xc, yc = (ii + I0 + 0.5) * p, (jj + J0 + 0.5) * p
        l, c = ((yc - by0) // 25).astype(int), ((xc - bx0) // 25).astype(int)
        ok = (l >= 0) & (l < NL) & (c >= 0) & (c < NC)
        if hc == "maille":   # la maille de 25 m dont le centre est hors des contours prend tous ses nœuds
            ok &= ~EXCLUS[np.clip(l, 0, NL - 1), np.clip(c, 0, NC - 1)]
        elif hc:
            ok &= ~shapely.contains_xy(autres, xc, yc)
        np.maximum.at(haut, (l[ok], c[ok]), a[jj[ok], ii[ok]].astype(np.float64))
    return np.where(np.isfinite(haut), haut, z).astype(np.float32)


def produire(nom, mnt, edition=2):
    """Dérivés de bande 3 et cellule XX3SEINE (rang 1 du monde) tirés du MNT `mnt`, dans sorties/<nom>/ ; durées."""
    racine = SCRATCH / nom
    shutil.rmtree(racine, ignore_errors=True)
    (racine / "maitres" / "base").mkdir(parents=True)
    shutil.copy(MAITRES / "base" / "maitre.gpkg", racine / "maitres" / "base" / "maitre.gpkg")
    with rasterio.open(MAITRES / "base" / "mnt_maitre.tif") as f:
        profil = f.profile
    with rasterio.open(racine / "maitres" / "base" / "mnt_maitre.tif", "w", **profil) as f:
        f.write(mnt[::-1], 1)
    shutil.copytree(MAITRES.parent / "config", racine / "config")
    fiche = racine / "config" / "zones" / "base.toml"
    texte = fiche.read_text(encoding="utf-8")
    assert "edition = 1\ndate = 2026-11-15" in texte
    fiche.write_text(texte.replace("edition = 1\ndate = 2026-11-15", f"edition = {edition}\ndate = 2026-11-18"),
                     encoding="utf-8")
    for module in (DV, EX):
        module.MAITRES, module.CONFIG = racine / "maitres", racine / "config"
    DV.BUILD = racine / "build"
    journal = io.StringIO()
    t0 = _time.perf_counter()
    with contextlib.redirect_stdout(journal):
        DV.deriver("base", 3)
        t1 = _time.perf_counter()
        (racine / "enc").mkdir()
        EX.exporter("base", 1, racine / "enc")
    t2 = _time.perf_counter()
    (racine / "production.log").write_text(journal.getvalue(), encoding="utf-8")
    return {"derives": DV.sortie_derives("base", 3), "cellule": racine / "enc" / "XX3SEINE.000",
            "duree_derives": round(t1 - t0), "duree_export": round(t2 - t1), "journal": journal.getvalue()}
