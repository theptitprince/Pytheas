# ETDEL © 2026 — preuve que la recette croisée sait échouer : défauts injectés dans une copie temporaire du monde livré
"""Chaque défaut est injecté seul dans une copie temporaire de build/godot/, jamais dans le monde livré ; la recette
doit le relever sur le bon contrôle, en nommant l'objet touché (docs/30_monde.md, § 7.10.1) :

    python -m outils.monde_recette.preuve --zone essai         # code de sortie 0 (tous détectés) ou 1

Le maître, la cellule et les dérivés ne sont pas copiés : aucun défaut n'y est injecté.
"""

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

import pyogrio

from outils.chemins import BUILD, MAITRES
from outils.monde_recette import recette

DECALAGE = 0.10   # m : le double de la tolérance de 5 cm (§ 7.10.1)


def retoucher(chemin: Path, retouche) -> None:
    contenu = json.loads(chemin.read_text(encoding="utf-8"))
    retouche(contenu)
    chemin.write_text(json.dumps(contenu), encoding="utf-8")


def defauts(zone: str):
    """(défaut, contrôle qui doit échouer, objet qu'il doit nommer, injection dans la copie)."""
    godot = BUILD / "godot"
    balisage = json.loads((godot / "balisage.json").read_text(encoding="utf-8"))["objets"]
    bouee = next(i for i, b in balisage.items() if b["classe"].startswith("BOY"))
    obstacle = next(iter(json.loads((godot / "obstacles.json").read_text(encoding="utf-8"))["objets"]))
    index = json.loads((godot / "tuiles" / "index.json").read_text(encoding="utf-8"))["niveaux"][str(recette.COTE)]
    ouvrages = next(f"tuiles/{t['dossier']}/ouvrages.glb" for t in index if "ouvrages.glb" in t["fichiers"])
    ouvrage = next(iter(recette.lire_glb((godot / ouvrages).read_bytes())))
    mobilier = next(f"tuiles/{t['dossier']}/mobilier.json" for t in index if "mobilier.json" in t["fichiers"])
    pose = json.loads((godot / mobilier).read_text(encoding="utf-8"))["placements"][0]["id_monde"]
    chemin = MAITRES / zone / "maitre.gpkg"
    quai = next(o["geom"].representative_point() for couche, _ in pyogrio.list_layers(chemin) if couche == "LNDARE_A"
                for o in recette.lire_couche(chemin, couche) if o["x3d_hauteur"] is not None)

    def deplacer_ouvrage(copie):
        octets = bytearray((copie / ouvrages).read_bytes())
        recette.lire_glb(octets)[ouvrage][:, 0] += DECALAGE
        (copie / ouvrages).write_bytes(octets)

    def creuser(copie):   # première maille de la grille physique 10 cm plus bas que le MNT maître
        octets = bytearray((copie / "bathy" / f"{zone}.bin").read_bytes())
        memoryview(octets).cast("f")[0] -= DECALAGE
        (copie / "bathy" / f"{zone}.bin").write_bytes(octets)

    return (
        ("bouée déplacée de 10 cm dans balisage.json", "Concordance maître ↔ balisage.json", bouee,
         lambda c: retoucher(c / "balisage.json", lambda b: b["objets"][bouee].update(x=balisage[bouee]["x"] + DECALAGE))),
        ("ouvrage déplacé de 10 cm dans ouvrages.glb", "Concordance maître ↔ ouvrages.glb", ouvrage, deplacer_ouvrage),
        ("placement déplacé de 10 cm dans mobilier.json", "Concordance maître ↔ mobilier.json", pose,
         lambda c: retoucher(c / mobilier, lambda m: m["placements"][0]["position"].__setitem__(
             0, m["placements"][0]["position"][0] + DECALAGE))),
        ("bouée posée sur un terre-plein", "Bouées en eau", bouee,
         lambda c: retoucher(c / "balisage.json", lambda b: b["objets"][bouee].update(x=quai.x, y=quai.y))),
        ("obstacle retiré d'obstacles.json", "Obstacles du maître dans obstacles.json", obstacle,
         lambda c: retoucher(c / "obstacles.json", lambda o: o["objets"].pop(obstacle))),
        ("cote d'un obstacle relevée de 10 cm", "Cotes", obstacle,
         lambda c: retoucher(c / "obstacles.json", lambda o: o["objets"][obstacle].update(
             cote=o["objets"][obstacle]["cote"] + DECALAGE))),
        ("grille physique creusée de 10 cm sur une maille", "Fonds : grilles égales au MNT maître", "bathy", creuser),
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = argparse.ArgumentParser(description="Preuve que la recette croisée détecte des défauts injectés")
    arguments.add_argument("--zone", required=True)
    zone = arguments.parse_args().zone
    manques = 0
    for defaut, attendu, objet, injecter in defauts(zone):
        with tempfile.TemporaryDirectory() as dossier:
            copie = Path(shutil.copytree(BUILD / "godot", Path(dossier) / "godot"))
            injecter(copie)
            anomalies = {nom: a for nom, etat, _, a in recette.controler(zone, copie) if etat == "ECHEC"}
        releve = next((a for a in anomalies.get(attendu, ()) if objet in a), None)
        manques += releve is None
        print(f"[{'DETECTE' if releve else 'MANQUE'}] {defaut} → {attendu} : {releve}")
        for nom in sorted(set(anomalies) - {attendu}):
            print(f"    relevé aussi par : {nom}")
    print(f"Preuve {'INCOMPLETE' if manques else 'FAITE'} : {manques} défaut(s) non détecté(s)")
    sys.exit(1 if manques else 0)
