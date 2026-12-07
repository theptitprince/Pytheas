# ETDEL © 2026 — sonde : palette mesuree du sol dessine (sol.preparer), maitre d'avant contre neuf, meme chemin que monde.preparer
r"""La palette est la mediane des pixels BD ORTHO de chaque classe sur toute l'emprise du maitre : elle bouge quand le
contour ou les classes du maitre changent. Relance : ...\Monde\.venv\Scripts\python.exe -W ignore -I ...\sonde_palette.py"""
import sys, tomllib, numpy as np, rasterio
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen, grilles, sol as habillage
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\avant"
N = r"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres"
for z in ("le_havre", "port_2000"):
    pal = {}
    for avant in (True, False):
        d = (V if avant else N) + "\\" + z
        with rasterio.open(d + "\mnt_maitre.tif") as r:
            a = r.read(1)[::-1].copy(); x0, y0 = r.bounds[:2]
        m = gen.lire_maitre(d + "\maitre.gpkg")
        f = tomllib.load(open(V + "\\" + z + ".toml", "rb")) if avant else grilles._fiche(z)
        noeuds, pieces = gen.pieces_cotees(m, f, a, 5, x0, y0)
        tab = [g for i, c, _, g, mat, _ in pieces if c == "tablier" and mat is None and i not in gen.OUVERTURES] + [o["geometry"] for o in m["BRIDGE_A"]]
        pal[avant] = habillage.preparer(f, m, tab, noeuds, 5.0, x0, y0)[0]
    for k in sorted(set(pal[True]) | set(pal[False])):
        o, n = pal[True].get(k), pal[False].get(k)
        print(z, f"{k:12s}", "avant", o and (o["couleur"], o["pixels_mesures"]), "apres", n and (n["couleur"], n["pixels_mesures"]), "" if o and n and o["couleur"] == n["couleur"] else "<- couleur changee")
