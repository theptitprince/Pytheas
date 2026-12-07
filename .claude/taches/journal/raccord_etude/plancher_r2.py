# ETDEL © 2026 — étude du raccord : écarts qui restent après une carte refaite, où ils sont, et le plancher de cette carte
# (R2 : grilles des niveaux 15 et 13 bornées hors contours) qui les règle
#   plancher_r2.py <nom>
import sys

from commun import *

nom = sys.argv[1]
rac = ICI / "sorties" / nom
livre = mosaiques_livrees()
mos = livre
jeux = [preparer_jeu(jeu_derives(rac / "build" / "derives" / "base" / "derives_u3.gpkg")),
        preparer_jeu(jeu_cellule(rac / "enc" / "XX3SEINE.000"))]
for lecture in ("maille", "moteur"):
    alt, niv = lire(mos, lecture)
    f = controle(jeux[0], alt, niv)["faux"]
    amas = Counter((round(x / 1000), round(y / 1000)) for x, y in zip(X[f], Y[f]))
    print(f"{nom} {lecture} : {f.sum()} mailles, amas (km) {amas.most_common(5)}")
borne = plancher(jeux[0]["carte"])
b = borner(mos, borne, (15, 13), bilineaire=False, hors_autres=True)
for z in (15, 13):
    d = (mos[z][2].astype(float) - b[z][2].astype(float))
    d = d[np.isfinite(d) & (d > 0)]
    print(f"R2 au niveau {z} : {d.size} mailles abaissées, de {d.max(initial=0):.2f} m au plus")
for lecture in ("maille", "moteur"):
    alt, niv = lire(b, lecture)
    for j in jeux:
        print(f"{nom}+R2 {lecture}/{j['nom']} : {resume(controle(j, alt, niv))}")
