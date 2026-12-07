# ETDEL © 2026 — étude du raccord : où sont les écarts du constat face au bord des données fines (limite des MNT) et aux contours
from commun import *

livre = mosaiques_livrees()
jeu = preparer_jeu(jeu_derives())
boites = shapely.union_all([shapely.box(*fiches_b) for fiches_b in
                            [(b[0], b[1], b[2], b[3]) for _, b in S["mnt"].values()]])
E = boites.boundary
marge = shapely.difference(boites, autres)
print(f"limite des MNT fins : {E.length / 1000:.1f} km, dont {shapely.intersection(E, autres.buffer(1).boundary.buffer(0.5)).length / 1000:.1f} km confondus avec un contour ;"
      f" MNT hors contour {marge.area / 1e4:.0f} ha")
for lecture in ("maille", "moteur"):
    alt, niv = lire(livre, lecture)
    f = controle(jeu, alt, niv)["faux"]
    p = shapely.points(X[f], Y[f])
    dE, dC = shapely.distance(p, E), shapely.distance(p, autres.boundary)
    dans_f = shapely.contains_xy(boites, X[f], Y[f])
    print(f"{lecture} : {f.sum()} mailles ; dans un MNT fin {dans_f.sum()} ; distance à la limite des MNT "
          f"p50 {np.median(dE):.0f} max {dE.max():.0f} m (dans) ; au contour p50 {np.median(dC):.0f} max {dC.max():.0f} m")
    for seuil in (100, 200, 400, 800):
        print(f"   à moins de {seuil} m de la limite des MNT : {(dE < seuil).sum()}")
