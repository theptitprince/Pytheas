# ETDEL © 2026 — enchaîneur d'une tuile de base : la chaîne des outils de la tuile 9/x/y, sans calcul neuf
"""Une tuile de base de bout en bout (docs/30_monde.md, § 7.5 ; étude monde_automatisation, § 1 et § 5, étape 2) :

    python -m outils.monde_socle.base_tuile 9/256/171 [--controle] [--a-blanc]

Fenêtres : celles de la liste `base` de config/monde.toml qui recouvrent la tuile (pyramide.bases_de). Lignes vérifiées
d'abord (verifier) : tuile dans tuiles_9, chaque fenêtre au rang à elle dans [maitres], codes et cellules uniques ;
l'écriture du squelette de fiche n'est pas de cet outil. --controle : de plus, pyramide.tuiles_11 doit redonner les tuiles
de 11 de la tuile listées dans monde.toml. Puis, dans l'ordre, arrêt au premier code non nul : relevé des octets de build/,
base_terre, base_fonds, derives (toujours avant les grilles), exporteur, pour chaque fenêtre ; base_couture avec chaque
voisine ; grilles et monde (la tuile et ses tuiles de 11 listées) ; donnees_moteur, paquet, recette, preuve ; table des
octets (monde_recette.octets) avant/après. --a-blanc : imprime la suite des commandes sans rien lancer.
Écrit où écrivent les outils (maitres/, build/) ; les relevés d'octets dans le dossier temporaire du système."""
import argparse
import os
import subprocess
import sys
import tempfile
import tomllib
from collections import Counter

import shapely

from outils.chemins import CONFIG, RACINE
from outils.monde_3d import pyramide


def _fiche(zone):
    with open(CONFIG / "zones" / f"{zone}.toml", "rb") as f:
        return tomllib.load(f)


def verifier(x, y, monde, zones):
    """Erreurs (liste vide si bon) des lignes de la tuile : présence dans tuiles_9, rangs, codes et cellules."""
    err = []
    if not any((x, y) in z["tuiles_9"] for z in monde["zones"]):
        err.append(f"9/{x}/{y} absente de tuiles_9")
    if not zones:
        err.append(f"9/{x}/{y} : aucune fenêtre de la liste base ne la recouvre")
    rangs = Counter(monde["maitres"].values())
    for z in zones:
        if z not in monde["maitres"]:
            err.append(f"{z} sans rang dans [maitres]")
        elif rangs[monde["maitres"][z]] > 1:
            err.append(f"{z} : rang {monde['maitres'][z]} déjà pris")
    fiches = {f.stem: tomllib.loads(f.read_text(encoding="utf-8")) for f in (CONFIG / "zones").glob("*.toml")}
    for cle, lire in (("code", lambda f: f.get("zone", {}).get("code")), ("cellule", lambda f: f.get("s57", {}).get("cellule"))):
        vus = Counter(v for v in map(lire, fiches.values()) if v)
        err += [f"{z} : {cle} {lire(fiches[z])} non unique" for z in zones if vus[lire(fiches[z])] > 1]
    return err


def voisines(zone, monde):
    """Fenêtres de la liste base qui ont un bord commun avec la fenêtre (plus de 100 m, à 0,5 m près : coins en T)."""
    limite = shapely.Polygon(_fiche(zone)["emprise"]["contour"])
    noms = dict.fromkeys(n for z in monde["zones"] for n in z.get("base", []) if n != zone)
    return [n for n in noms if limite.buffer(0.5).intersection(
        shapely.Polygon(_fiche(n)["emprise"]["contour"]).boundary).length > 100.0]


def listees_11(x, y, monde):
    """Tuiles de 11 de la tuile 9/x/y listées dans config/monde.toml, triées par y puis x."""
    return sorted({t for zone in monde["zones"] for t in zone["tuiles_11"] if (t[0] >> 2, t[1] >> 2) == (x, y)},
                  key=lambda t: (t[1], t[0]))


def commandes(x, y, monde, zones):
    tmp = tempfile.gettempdir()
    avant, apres = os.path.join(tmp, f"base_tuile_9_{x}_{y}_avant.sha"), os.path.join(tmp, f"base_tuile_9_{x}_{y}_apres.sha")
    m = lambda outil, *a: [f"outils.{outil}", *a]
    c = [m("monde_recette.octets", "--releve", avant)]
    for z in zones:
        c += [m("monde_socle.base_terre", "--zone", z), m("monde_socle.base_fonds", "--zone", z),
              m("monde_s57.derives", "--zone", z), m("monde_s57.exporteur", "--zone", z)]
    c += [m("monde_socle.base_couture", z, v) for z in zones for v in voisines(z, monde)]
    tuiles = [a for t in [f"9/{x}/{y}"] + [f"11/{a}/{b}" for a, b in listees_11(x, y, monde)] for a in ("--tuile", t)]
    # Voisines de couture et mères de 13 (monde.dependantes) écrites en clair : monde.py les ajoute déjà de lui-même
    # (main, « plus = dependantes(demandees, listees) ») ; ici pour qu'elles se lisent dans la suite à blanc.
    from outils.monde_3d.monde import dependantes   # import tardif : monde.py charge numpy, shapely...
    listees = {(n, a, b) for zone in monde["zones"] for n in (15, 13, 11, 9) for a, b in zone[f"tuiles_{n}"]}
    demandees = {tuple(map(int, t.split("/"))) for t in tuiles[1::2]}
    voisins = [a for t in dependantes(demandees, listees) for a in ("--tuile", "/".join(map(str, t)))]
    c += [m("monde_3d.grilles", *tuiles, "--controle"), m("monde_3d.monde", *tuiles, *voisins, "--controle"),
          m("monde_3d.donnees_moteur", "--monde"), m("monde_s57.paquet", "--monde", "--controle"),
          m("monde_recette.recette", "--monde"), m("monde_recette.preuve", "--monde"),
          m("monde_recette.octets", "--releve", apres),
          m("monde_recette.octets", "--avant", avant, "--apres", apres, "--zones", ",".join(zones))]
    return [[sys.executable, "-m", *a] for a in c]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tuile", help="9/x/y")
    ap.add_argument("--controle", action="store_true", help="tuiles_11 recalculées = liste de monde.toml")
    ap.add_argument("--a-blanc", action="store_true", help="imprime les commandes sans rien lancer")
    a = ap.parse_args()
    z, x, y = map(int, a.tuile.split("/"))
    if z != 9:
        sys.exit(f"{a.tuile} : une tuile de niveau 9 est attendue")
    monde = pyramide.lire_monde()
    zones = pyramide.bases_de(x, y, monde)
    print(f"9/{x}/{y} : fenêtres {', '.join(zones) or 'aucune'}")
    err = verifier(x, y, monde, zones)
    if a.controle and not err:
        calc = pyramide.tuiles_11(x, y, zones)
        liste = listees_11(x, y, monde)
        if calc != liste:
            err.append(f"tuiles_11 recalculées {calc} ≠ monde.toml {liste}")
    if err:
        print("ARRET, lignes :\n  " + "\n  ".join(err), file=sys.stderr)
        return 1
    env = dict(os.environ, PYTHONPATH=str(RACINE), PYTHONIOENCODING="utf-8")
    for c in commandes(x, y, monde, zones):
        print("python -m " + " ".join(c[2:]), flush=True)
        if not a.a_blanc and (r := subprocess.run(c, cwd=RACINE, env=env).returncode):
            print(f"ARRET : code {r}", file=sys.stderr)
            return r
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
