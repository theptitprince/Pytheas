# ETDEL © 2026 — sonde : objets du maitre neufs ou au trace change (edition 4) les plus proches de chaque ouvrage a pied change
import sys, shapely
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import generer as gen
V = r"D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\avant"
N = r"D:\CLAUDE_CODE\_SIMU\chantiers\3D\maitres"
ZONES = ("le_havre", "port_2000")
old = {z: gen.lire_maitre(f"{V}\{z}\maitre.gpkg") for z in ZONES}
new = {z: gen.lire_maitre(f"{N}\{z}\maitre.gpkg") for z in ZONES}
oldg = {o["id_monde"]: o["geometry"] for z in ZONES for c in old[z].values() for o in c}
changes = {}
for z in ZONES:
    for c, objs in new[z].items():
        for o in objs:
            i, g = o["id_monde"], o["geometry"]
            if i not in oldg:
                changes[i] = (c, g, "neuf")
            else:
                b = oldg[i]
                if shapely.get_dimensions(g) == 2 and g.symmetric_difference(b).area > 0.05 or shapely.get_dimensions(g) < 2 and not shapely.equals_exact(g, b, 1e-3):
                    changes[i] = (c, g, "trace change")
print(len(changes), "objets neufs ou au trace change")
cibles = ["LHV-LNDARE-0020", "LHV-LNDARE-0022", "LHV-SLCONS-0020", "PDM-LNDARE-0022", "PDM-LNDARE-0031", "PDM-LNDARE-0040", "PDM-LNDARE-0061", "PDM-LNDARE-0063", "PDM-SLCONS-0013", "PDM-SLCONS-0031"]
newg = {o["id_monde"]: o["geometry"] for z in ZONES for c in new[z].values() for o in c}
for t in cibles:
    g = newg[t]
    d = sorted((g.distance(v[1]), k, v[2]) for k, v in changes.items() if k != t)[:3]
    print(t, [(round(a, 1), k, w) for a, k, w in d])
print("--- attributs (hors geometrie) changes sur des ids presents des deux cotes")
olda = {o["id_monde"]: o for z in ZONES for c in old[z].values() for o in c}
diff = {}
for z in ZONES:
    for c, objs in new[z].items():
        for o in objs:
            b = olda.get(o["id_monde"])
            if b is None:
                continue
            d = {k: (b.get(k), o[k]) for k in o if k != "geometry" and str(o[k]) != str(b.get(k))}
            if d:
                diff[o["id_monde"]] = d
print(len(diff), "objets a attributs changes")
for k, d in sorted(diff.items())[:40]:
    print(" ", k, d)
for t in cibles:
    g = newg[t]
    pr = sorted((g.distance(newg[k]), k) for k in diff if k in newg)[:3]
    print(t, "attributs changes les plus proches :", [(round(a, 1), k) for a, k in pr])
