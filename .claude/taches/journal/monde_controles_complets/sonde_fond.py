# ETDEL © 2026 — sonde : cause du changement de cote de pied d'un ouvrage (maitre ou MNT), 4 combinaisons avant/apres
r"""Relance (depuis chantiers\3D) : ...\Monde\.venv\Scripts\python.exe -I ...\monde_controles_complets\sonde_fond.py
Calcule generer.pieces_cotees avec (maitre, MNT) d'avant ou d'apres ; separe l'effet du maitre (dalles) de celui du MNT."""
import sys, tomllib, numpy as np, rasterio, shapely
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen, grilles
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\avant"
N = r"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres"
def charge(z, avant):
    d = (V if avant else N) + "\\" + z
    with rasterio.open(d + "\mnt_maitre.tif") as r:
        a = r.read(1)[::-1].copy(); x0, y0 = r.bounds[:2]
    m = gen.lire_maitre(d + "\maitre.gpkg")
    f = tomllib.load(open(V + "\\" + z + ".toml", "rb")) if avant else grilles._fiche(z)
    return a, x0, y0, m, f
CAS = {"LHV": ("le_havre", ["LHV-LNDARE-0020", "LHV-LNDARE-0022", "LHV-SLCONS-0020"]),
       "PDM": ("port_2000", ["PDM-LNDARE-0022", "PDM-LNDARE-0031", "PDM-LNDARE-0040", "PDM-LNDARE-0061", "PDM-LNDARE-0063", "PDM-SLCONS-0013", "PDM-SLCONS-0031"])}
for z, ids in CAS.values():
    o, n = charge(z, True), charge(z, False)
    x0, y0 = o[1], o[2]
    pieds = {}
    for nom, (mnt, m, f) in {"ancien": (o[0], o[3], o[4]), "maitre neuf, MNT ancien": (o[0], n[3], n[4]), "maitre ancien, MNT neuf": (n[0], o[3], o[4]), "neuf": (n[0], n[3], n[4])}.items():
        _, pieces = gen.pieces_cotees(m, f, mnt, 5, x0, y0)
        pieds[nom] = {p[0]: p[5] for p in pieces}
    for i in ids:
        print(z, i, {k: round(v.get(i, float("nan")), 3) for k, v in pieds.items()})
