# ETDEL © 2026 — sonde : sommets de bati a cote changee sans cause trouvee (classer.py, AUTRE cote seule)
import sys, pickle, numpy as np
from collections import defaultdict
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets"
b = pickle.load(open(V + "/bati_autres.pkl", "rb"))
d = defaultdict(list)
for i, pt in b["inc_n"]:
    d[i].append(pt)
for i in ("PDM-BUISGL-8158", "PDM-BUISGL-10081", "PDM-BUISGL-8036", "LHV-BUISGL-2563"):
    a = np.array(d[i]); print(i, len(a), a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), "z", sorted(set(a[:, 2].round(2)))[:8])
for z, idv in (("port_2000", "PDM-BUISGL-8158"), ("port_2000", "PDM-BUISGL-10081"), ("le_havre", "LHV-BUISGL-2563")):
    for nom, pth in (("avant", V + f"/avant/{z}/maitre.gpkg"), ("neuf", rf"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres\{z}\maitre.gpkg")):
        m = gen.lire_maitre(pth)
        for o in m["BUISGL_A"]:
            if o["id_monde"] == idv:
                print(z, idv, nom, o.get("x3d_hauteur"), o["geometry"].bounds)
# --- par batiment : l'emprise (+10 m) touche-t-elle une maille de terrain 3D qui change (generer.sol, MNT et maitre) ?
import shapely
ZONES = ("le_havre", "port_2000")
cx = np.concatenate([pickle.load(open(V + f"/sol_diff_{z}.pkl", "rb"))["cx"] for z in ZONES])
cy = np.concatenate([pickle.load(open(V + f"/sol_diff_{z}.pkl", "rb"))["cy"] for z in ZONES])
arbre = shapely.STRtree(shapely.box(cx - 2.5, cy - 2.5, cx + 2.5, cy + 2.5))
geo = {o["id_monde"]: o["geometry"] for z in ZONES for c in ("BUISGL_A",) for o in gen.lire_maitre(rf"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres\{z}\maitre.gpkg")[c]}
oui = non = 0
inexpl = []
for i, pts in d.items():
    g = geo[i]
    n = len(arbre.query(g.buffer(10.0), predicate="intersects"))
    if n:
        oui += 1
    else:
        non += 1; inexpl.append((i, len(pts), round(g.centroid.x), round(g.centroid.y)))
print(f"batiments a sommets de cote changee sans cause trouvee : {len(d)} ; emprise+10 m touche une maille de terrain changee : {oui} ; aucune : {non}")
print(inexpl[:20])
