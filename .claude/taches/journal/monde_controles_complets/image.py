# ETDEL © 2026 — carte des defauts possibles (ouvrages a pied change sans cause locale, bati a cote changee) sur la surface ajoutee
r"""Relance : ...\Monde\.venv\Scripts\python.exe -W ignore -I ...\monde_controles_complets\image.py
Sortie : D:\CLAUDE_CODE\_SIMU\captures\monde_controles\defauts_possibles.png"""
import sys, pickle, tomllib, numpy as np, shapely
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen, grilles
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets"
ZONES = ("le_havre", "port_2000")
cib = {"LHV-LNDARE-0020", "LHV-LNDARE-0022", "LHV-SLCONS-0020", "PDM-LNDARE-0022", "PDM-LNDARE-0031", "PDM-LNDARE-0040",
       "PDM-LNDARE-0061", "PDM-LNDARE-0063", "PDM-SLCONS-0013", "PDM-SLCONS-0031"}
nc = shapely.union_all([shapely.Polygon(grilles._fiche(z)["emprise"]["contour"]) for z in ZONES])
vc = shapely.union_all([shapely.Polygon(tomllib.load(open(f"{V}/avant/{z}.toml", "rb"))["emprise"]["contour"]) for z in ZONES])
aj = nc.difference(vc)
objs = {o["id_monde"]: o["geometry"] for z in ZONES for c in gen.lire_maitre(rf"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres\{z}\maitre.gpkg").values() for o in c if o["id_monde"] in cib}
b = pickle.load(open(V + "/bati_autres.pkl", "rb"))
pts = np.array(b["inc_a"] + [p for _, p in b["inc_n"]])
fig, ax = plt.subplots(figsize=(15, 8), dpi=110)
for g in getattr(aj, "geoms", [aj]):
    ax.fill(*g.exterior.xy, color="#ffd9a8", lw=0)
ax.fill([], [], color="#ffd9a8", label="surface ajoutee aux contours (edition 4)")
for k, (i, g) in enumerate(sorted(objs.items())):
    for q in getattr(g, "geoms", [g]):
        lab = "ouvrages au pied change, sans cause locale (10)" if k == 0 else None
        if hasattr(q, "exterior"):
            ax.fill(*q.exterior.xy, color="#d62728", alpha=.6, lw=0, label=lab)
        else:
            ax.plot(*q.xy, color="#d62728", lw=2, label=lab)
    c = g.representative_point(); ax.annotate(i[4:], (c.x, c.y), fontsize=6, color="#600")
ax.scatter(pts[:, 0], pts[:, 1], s=3, c="#1f77b4", label="bati : sommets a cote changee sans cause trouvee (272 neufs, 266 anciens)")
ax.set_aspect("equal"); ax.legend(loc="upper left", fontsize=8); ax.set_title("Monde edition 4 - ecarts non rattaches (carte de controle, ne pas utiliser pour la navigation)")
fig.savefig(r"D:\CLAUDE_CODE\_SIMU\captures\monde_controles\defauts_possibles.png"); print("ok")
