# ETDEL © 2026 — étude du raccord : part des écarts que règle la seule borne de l'estran (DRVAL1 = −H, la plus grande sur
# l'eau de la zone) quand la carte est refaite : contrôle refait avec l'estran remis à sa borne d'aujourd'hui (−8,2 m)
#   borne_estran.py <nom> [<nom>...]
import sys

from commun import *

livre = mosaiques_livrees()
base_jeu = preparer_jeu(jeu_derives())
borne_auj = float(np.nanmin(base_jeu["carte"]))
for lecture in ("maille", "moteur"):
    alt, niv = lire(livre, lecture)
    f = controle(base_jeu, alt, niv)["faux"]
    print(f"aujourd'hui {lecture} : {f.sum()} mailles, dont estran de la carte {(f & (base_jeu['carte'] < 0)).sum()}, "
          f"dont monde émergé {(f & (alt > PM)).sum()} ; amas (km) {Counter((round(x / 1000), round(y / 1000)) for x, y in zip(X[f], Y[f])).most_common(4)}")
for nom in sys.argv[1:]:
    j = preparer_jeu(jeu_derives(ICI / "sorties" / nom / "build" / "derives" / "base" / "derives_u3.gpkg"))
    j["carte"] = np.where(j["carte"] < 0, borne_auj, j["carte"])
    for lecture in ("maille", "moteur"):
        alt, niv = lire(livre, lecture)
        c = controle(j, alt, niv)
        f = c["faux"]
        print(f"{nom}, estran remis à {borne_auj} m, {lecture} : {resume(c)} ; amas (km) "
              f"{Counter((round(x / 1000), round(y / 1000)) for x, y in zip(X[f], Y[f])).most_common(4)}")
