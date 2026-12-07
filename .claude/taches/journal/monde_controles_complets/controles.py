# ETDEL © 2026 — tous les contrôles de monde.py sur le monde produit, sans s'arrêter au premier rouge (lecture seule)
r"""Relance (depuis D:\CLAUDE_CODE\_SIMU\chantiers\3D) :
   D:\CLAUDE_CODE\_SIMU\Monde\.venv\Scripts\python.exe D:\CLAUDE_CODE\_SIMU\.claude\taches\journal\monde_controles_complets\controles.py
Ne régénère rien : ni construire, ni livrer, ni indexer ; il relit build/monde, prépare les sources (preparer) et
recalcule les placements en mémoire (placer). Sortie : sortie.txt à côté, et pickles des écarts pour classer.py."""
import contextlib, io, json, pickle, sys, traceback
from pathlib import Path
sys.path.insert(0, r"D:\CLAUDE_CODE\_SIMU\chantiers\3D")
from outils.monde_3d import monde as M, pyramide
import inspect

if __name__ == "__main__":  # monde.py lance des processus (spawn sous Windows)
    OUT = Path(__file__).parent
    STASH = {}
    monde = pyramide.lire_monde()
    listees = {(n, x, y): z["nom"] for z in monde["zones"] for n in (15, 13, 11, 9) for x, y in z[f"tuiles_{n}"]}
    M.STASH = STASH
    M.SEUIL_SOL = 1.0   # le contrôle va au bout des deux maîtres ; les écarts sont comptés ci-dessous
    # controler_sol : seuil levé et points loin d'un bord gardés (STASH) ; même code sinon
    src = inspect.getsource(M.controler_sol).replace(
        "        assert n and len(interieurs) <= SEUIL_SOL * n, (m, len(interieurs), n)",
        "        STASH.setdefault('sol', {})[m] = (n, egaux, bords, interieurs)\n        assert n and len(interieurs) <= SEUIL_SOL * n, (m, len(interieurs), n)")
    exec(src, M.__dict__)

    def lancer(nom, f, *a):
        tampon = io.StringIO()
        try:
            with contextlib.redirect_stdout(tampon):
                f(*a)
            etat = "VERT"
        except BaseException as e:
            etat = "ROUGE " + type(e).__name__ + " : " + str(e)[:600]
        print(f"== {nom} : {etat}")
        for l in tampon.getvalue().splitlines():
            print("   " + l[:1500])
        return etat

    preparees, faites, placees = {}, [], []
    for zone in monde["zones"]:
        tuiles = sorted((t for t, n in listees.items() if n == zone["nom"] and M.grille(*t) is not None), key=lambda t: (t[0], t[2], t[1]))
        S = preparees[zone["nom"]] = M.preparer(zone, monde)
        print(f"zone {zone['nom']} : {len(tuiles)} tuiles avec grille, {len(S['objets'])} pieces, doublons {S['doublons']}")
        faites.append((S, tuiles))
        placees.append(M.placer(S))
    placements = dict(sorted({k: v for r in placees for k, v in r["placements"].items()}.items()))
    index = json.loads((M.SORTIE / "index.json").read_text(encoding="utf-8"))["tuiles"]
    lancer("index", M.controler_index, index)
    for S, tuiles in faites:
        lancer("terrain " + tuiles[0][0].__str__() if False else "terrain", M.controler_terrain, S, tuiles)
        # ouvrages : on garde la liste des écarts (imprimée) ; le contrôle s'arrête à l'assert final
        lancer("ouvrages", M.controler_ouvrages, S, tuiles)
    lancer("placements", M.controler_placements, placees, [M.placer(S, True) for S, _ in faites], placements)
    lancer("habillage", M.controler_habillage, placees, placements)
    for S, tuiles in faites:
        lancer("sol", M.controler_sol, S, tuiles, index)
    for m, (n, egaux, bords, loin) in STASH.get("sol", {}).items():   # seuil reel de monde.py : 0
        print(f"== sol (seuil reel 0) {m} : {'ROUGE' if loin else 'VERT'} : {len(loin)} points differents loin d'un bord sur {n}")
    pickle.dump(STASH, open(OUT / "stash.pkl", "wb"))
