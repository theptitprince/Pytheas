# ETDEL © 2026 — sonde : les 10 ouvrages a pied change sans cause locale touchent-ils une maille de terrain 3D qui change ?
import sys, pickle, numpy as np, shapely
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets"
ZONES = ("le_havre", "port_2000")
D = {z: pickle.load(open(V + f"/sol_diff_{z}.pkl", "rb")) for z in ZONES}
cib = {"le_havre": ["LHV-LNDARE-0020", "LHV-LNDARE-0022", "LHV-SLCONS-0020"], "port_2000": ["PDM-LNDARE-0022", "PDM-LNDARE-0031", "PDM-LNDARE-0040", "PDM-LNDARE-0061", "PDM-LNDARE-0063", "PDM-SLCONS-0013", "PDM-SLCONS-0031"]}
for z in ZONES:
    arbre = shapely.STRtree(shapely.box(D[z]["cx"] - 2.5, D[z]["cy"] - 2.5, D[z]["cx"] + 2.5, D[z]["cy"] + 2.5))
    g = {o["id_monde"]: o["geometry"] for c in gen.lire_maitre(rf"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres\{z}\maitre.gpkg").values() for o in c}
    for i in cib[z]:
        print(z, i, "mailles de terrain 3D changees a 10 m :", len(arbre.query(g[i].buffer(10.0), predicate="intersects")))
