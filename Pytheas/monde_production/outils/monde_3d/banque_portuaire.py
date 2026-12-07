# ETDEL © 2026 — banque 3D, portuaire : modèles modélisés de zéro par script (grue, bollard, défense), catalogue, contrôle
"""Banque 3D, catégorie portuaire (docs/30_monde.md, § 7.9.1, § 7.9.4, § 7.9.6) :

    python -m outils.monde_3d.banque_portuaire

écrit banque/portuaire/<modèle>.glb et son entrée de banque/catalogue.json (les autres catégories sont gardées), puis
relit le fichier et le compare à la table. Un modèle est fait de boîtes, en peu de polygones et sans image, écrites sans
Blender (bati.glb) : un nœud « corps », origine au pied, grand axe sur X, Y vers le haut (§ 7.9.3).
outils/monde_3d/generer.py choisit le modèle d'un objet du maître d'après sa classe S-57 (banque_choisir), comme pour
le balisage, et le livre à l'échelle uniforme de la hauteur du maître : glb(modele, echelle). Bollard et défense, sans
classe S-57, ne sont jamais choisis ainsi : c'est du mobilier d'habillage, posé et collé par tuile par
outils/monde_3d/decor.py, qui lit leurs boîtes ici.
shortcut: pas de nœud de collision (§ 7.9.3) : personne ne le lit et le placement est livré sans collision ; à ajouter
quand le moteur lira les collisions des modèles.
"""

import json

import numpy as np

from outils.chemins import BANQUE
from outils.monde_3d import bati

CATALOGUE = BANQUE / "catalogue.json"
# Boîtes d'un modèle : (x0, x1, y0, y1, z0, z1) en mètres, X le long du grand axe, Y en travers, Z vers le haut.
# Grue à flèche d'un port de plaisance (CRANES sans CATCRN : fût et flèche horizontale). Mesures de la grue du port de
# plaisance du Havre (LHV-CRANES-0001), la seule connue. Hauteur : VERLEN du maître (IGN LiDAR HD, MNS à 1 m). Le reste
# est lu sur son ombre portée de la BD ORTHO à 20 cm (IGN, Licence Ouverte 2.0), l'ombre d'une pièce horizontale ayant
# sa longueur : flèche de 6,15 m depuis l'axe du fût, contre-flèche de 1,5 m, fût large de 0,4 m, flèche de 0,3 m, masse
# de 0,9 m au bout de la contre-flèche. ESTIME, l'ombre ne les donnant pas : hauteur de la flèche (0,4 m) et de la masse
# (0,6 m), couleur (gris d'acier peint).
MODELES = {"grue_a_fleche": {
    "famille": "grue", "classe": "CRANES", "radar": "metal", "couleur": (150, 155, 160),
    "boites": [(-0.2, 0.2, -0.2, 0.2, 0.0, 11.68),          # fût, de l'origine au sommet
               (-1.5, 6.15, -0.15, 0.15, 11.28, 11.68),     # flèche (+X) et contre-flèche, dessus au sommet
               (-1.5, -0.6, -0.45, 0.45, 10.68, 11.28)],    # masse, sous le bout de la contre-flèche
    "source": "IGN LiDAR HD (MNS à 1 m) : hauteur ; IGN BD ORTHO à 20 cm : ombre portée du fût et de la flèche ; "
              "Licence Ouverte 2.0"},
    # Bollard de quai : fût et tête plus large. ESTIME, sans mesure : ordre de grandeur d'un bollard de quai de
    # commerce (fût de 0,5 m, tête de 0,7 m, 0,8 m de haut), fonte peinte en sombre.
    "bollard": {
        "famille": "bollard", "classe": None, "radar": "metal", "couleur": (60, 60, 62),
        "boites": [(-0.25, 0.25, -0.25, 0.25, 0.0, 0.6), (-0.35, 0.35, -0.35, 0.35, 0.6, 0.8)],
        "placement": "mobilier d'habillage : le long des quais d'accostage, en retrait de l'arête, pied au sol du monde",
        "source": "aucune mesure : dimensions et couleur estimées"},
    # Défense de poste de ferry : panneau vertical plaqué au parement, origine au pied de sa face arrière, façade (+Y)
    # vers le navire. ESTIME, sans mesure : panneau de 2 m sur 3 m, épais de 0,4 m, caoutchouc noir.
    "defense": {
        "famille": "defense", "classe": None, "radar": "beton", "couleur": (35, 35, 35),
        "boites": [(-1.0, 1.0, 0.0, 0.4, 0.0, 3.0)],
        "placement": "mobilier d'habillage : aux postes de ferry, plaquée au parement ou à un duc-d'Albe, dessus à la "
                     "cote du quai ou de la tête",
        "source": "aucune mesure : dimensions et couleur estimées"}}


def boite(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> tuple:
    """Boîte : positions (X, Y, Z), normales et triangles, quatre sommets par face, faces tournées vers le dehors."""
    coins = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    positions, normales = [], []
    for axe in range(3):
        for bout, signe in ((0, -1.0), (1, 1.0)):
            face = coins[(np.arange(8) >> (2 - axe)) & 1 == bout][[0, 1, 3, 2]]   # les quatre coins, en tour
            normale = signe * np.eye(3)[axe]
            positions.append(face if np.cross(face[1] - face[0], face[2] - face[0]) @ normale > 0 else face[::-1])
            normales.append(np.tile(normale, (4, 1)))
    return (np.concatenate(positions), np.concatenate(normales),
            (4 * np.arange(6)[:, None] + (0, 1, 2, 0, 2, 3)).reshape(-1, 3))


def glb(modele: str, echelle: float = 1.0) -> bytes:
    """Octets du .glb d'un modèle de la table, à l'échelle uniforme `echelle`."""
    m = MODELES[modele]
    boites = [boite(*b) for b in m["boites"]]
    return bati.glb([{"nom": f"portuaire_{m['famille']}", "couleur": m["couleur"], "image": None,
                      "positions": np.concatenate([p for p, _, _ in boites]) * echelle,
                      "normales": np.concatenate([n for _, n, _ in boites]),
                      "triangles": np.concatenate([t + 24 * k for k, (_, _, t) in enumerate(boites)])}],
                    "ETDEL, outils/monde_3d/banque_portuaire.py")


def main() -> None:
    from outils.monde_3d.generer import lire_glb   # ici seulement : generer importe ce module

    catalogue = {i: e for i, e in json.loads(CATALOGUE.read_text(encoding="utf-8")).items()
                 if e["categorie"] != "portuaire"}
    for modele, m in MODELES.items():
        b = np.array(m["boites"])
        mini, maxi = b[:, 0::2].min(0), b[:, 1::2].max(0)   # (X, Y, Z)
        chemin = BANQUE / "portuaire" / f"{modele}.glb"
        chemin.parent.mkdir(exist_ok=True)
        chemin.write_bytes(glb(modele))
        catalogue[modele] = {
            "famille": m["famille"], "categorie": "portuaire",
            "dimensions": {"largeur": float(maxi[0] - mini[0]), "longueur": float(maxi[1] - mini[1]),
                           "hauteur": float(maxi[2]), "enfoncement": 0.0},
            "variantes": [], "collision": None, "noeuds": {}, "classe_radar": m["radar"],
            "s57": {"classe": m["classe"], "attributs": {}},
            "placement": m.get("placement", "au point du maître, grand axe (+X) à l'Est à cap nul ; à l'échelle "
                                            "uniforme qui met son sommet à la cote du maître (HEIGHT), pied au sol du monde"),
            "provenance": "modélisé de zéro par outils/monde_3d/banque_portuaire.py", "source": m["source"],
            "licence": "production ETDEL, aucun élément tiers", "chemin": f"portuaire/{modele}.glb",
            "triangles": 12 * len(b)}
        # Contrôle : le fichier relu a un seul nœud, la boîte et les triangles de la table, le pied à l'origine.
        noeuds, triangles = lire_glb(chemin)
        (corps,) = noeuds.values()   # (X, Y, Z) : lire_glb rend (Est, Nord, haut)
        assert list(noeuds) == ["corps"] and triangles == 12 * len(b) and mini[2] == 0.0 and mini[0] < 0.0 < maxi[0] \
            and np.allclose(corps.min(0), mini, atol=1e-5) and np.allclose(corps.max(0), maxi, atol=1e-5), modele
        print(f"  ok : {modele}, {triangles} triangles, {chemin.stat().st_size} octets, de {mini.tolist()} à "
              f"{maxi.tolist()} m, pied à l'origine")
    CATALOGUE.write_text(json.dumps(dict(sorted(catalogue.items())), ensure_ascii=False, indent=1) + "\n",
                         encoding="utf-8")
    print(f"Banque, portuaire : {len(MODELES)} modèle(s) dans {BANQUE / 'portuaire'}, catalogue {CATALOGUE}")


if __name__ == "__main__":
    main()
