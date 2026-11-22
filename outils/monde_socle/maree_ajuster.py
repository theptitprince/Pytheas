# ETDEL © 2026 — ajustement des scénarios de marée VE et ME sur les journées Copernicus Marine, zéro hydrographique et PM du coefficient 95
"""Journées NetCDF → amplitudes complexes par nœud de grille, au format lu par maree/evaluation.py (docs/30_monde.md, § 7.7).

    python -m outils.monde_socle.maree_ajuster

Entrée : sources\\telechargements\\copernicus_maree\\ (python -m outils.monde_socle.maree_telecharger), maree/journees.toml.
Sortie, dans maree/ : VE et ME (amplitudes), ZH et PM95 (surfaces du § 7.7.4), chacun en .json (en-tête) et .f32 ; la PM95
de la Seine est refaite ensuite par maree_fleuve.py, appelé en fin de course.

Par journée : 1. moindres carrés en chaque point de la grille du produit, sur deux cycles : constante, pente, onde
diurne et les termes K de 12 h 25 ; constante, pente et onde diurne (niveau moyen du jour, surcote lente, dérive
non tidale, inégalité diurne) sont ajustées pour ne pas fausser les harmoniques, puis écartées ; 2. prolongement vers
la terre, de proche en proche ; 3. passage aux nœuds du Lambert Manche, courant tourné dans les axes de la grille ;
4. origine des temps à la PM du port de référence. Les deux journées sont ensuite ramenées aux coefficients 95 et 45
par l'interpolation linéaire du § 7.7.2.
"""

import json
import tomllib
from datetime import timedelta
from pathlib import Path

import numpy as np
import rasterio
from pytheas.commun import geo

from maree import evaluation
from outils.chemins import CONFIG, RACINE
from outils.monde_socle.maree_telecharger import DOSSIER, DUREE, FICHE, JEUX, PAS_TEMPS, PERIODE, PRODUIT

PAS = 1500.0                             # m : résolution en latitude du produit (manuel du produit, issue 3.0, § 2.a)
COEFFICIENTS = {"ME": 45.0, "VE": 95.0}  # § 7.7.1
COEFFICIENT_ZH = 120.0                   # § 7.3.4 : zéro hydrographique = BM du coefficient 120
K = np.arange(1, 7)                      # fondamentale et cinq premières harmoniques (§ 7.7.1) ; seul endroit où ce nombre est écrit
OMEGA = 2 * np.pi / PERIODE
GRANDEURS = ["hauteur (m au-dessus du niveau moyen)", "courant vers l'Est grille (m/s)", "courant vers le Nord grille (m/s)"]


def grille(region: dict) -> dict:
    """Nœuds du Lambert Manche couvrant l'emprise de la région, alignés sur les multiples du pas."""
    e = region["emprise"]
    lon, lat = np.meshgrid(np.linspace(e["ouest"], e["est"], 50), np.linspace(e["sud"], e["nord"], 50))
    x, y = geo.geo_vers_monde(lat, lon)
    i0, j0 = int(np.floor(x.min() / PAS)), int(np.floor(y.min() / PAS))
    return {"projection": region["projection"]["proj"], "x0": i0 * PAS, "y0": j0 * PAS, "pas": PAS,
            "nx": int(np.ceil(x.max() / PAS)) - i0 + 1, "ny": int(np.ceil(y.max() / PAS)) - j0 + 1}


def noeuds(g: dict):
    return np.meshgrid(g["x0"] + g["pas"] * np.arange(g["nx"]), g["y0"] + g["pas"] * np.arange(g["ny"]))


def lire(chemin: Path, variable: str):
    """Temps (s depuis le premier pas), série (nt, nlat, nlon) en unités physiques, NaN à terre, et transformation affine."""
    with rasterio.open(f'NETCDF:"{chemin}":{variable}') as ds:
        echelle, decalage = np.array(ds.scales)[:, None, None], np.array(ds.offsets)[:, None, None]
        serie = (ds.read(masked=True) * echelle + decalage).filled(np.nan)
        rang = np.array([float(ds.tags(b)["NETCDF_DIM_time"]) for b in ds.indexes])
        transformation = ds.transform
    t = (rang - rang[0]) / (rang[1] - rang[0]) * PAS_TEMPS  # l'unité de temps du fichier n'importe pas : le pas est connu
    if not np.allclose(np.diff(t), PAS_TEMPS) or t[-1] < DUREE - PAS_TEMPS or transformation.is_identity:
        raise ValueError(f"{chemin} : il faut une grille régulière en longitude et latitude et {DUREE / 3600:.2f} h au pas de {PAS_TEMPS:g} s")
    return t, serie, transformation


def ajuster(t: np.ndarray, serie: np.ndarray):
    """Moindres carrés par point : serie(t) ≈ c0 + c1·t + onde diurne (période de deux cycles) + Σ_k Re(A_k·exp(i·k·ω·t)).

    Renvoie A (len(K), ...), origine des temps au premier pas, la pente c1 (par jour) et l'écart-type du résidu.
    Constante, pente et onde diurne ne sont là que pour ne pas fausser A : sans le terme diurne, la pente prend une
    onde diurne pour une dérive et en reporte plus du tiers sur les harmoniques (mesuré : 37 mm pour 100 mm ; 3 mm avec).
    """
    phase = OMEGA * np.outer(t, K)
    m = np.column_stack([np.ones_like(t), t / 86400.0, np.cos(OMEGA * t / 2), np.sin(OMEGA * t / 2), np.cos(phase), np.sin(phase)])
    s = serie.reshape(len(t), -1)
    c = np.linalg.pinv(m) @ s  # un point à terre (NaN) reste NaN sans toucher ses voisins
    forme = serie.shape[1:]
    n = len(K)
    return (c[4:4 + n] - 1j * c[4 + n:]).reshape(n, *forme), c[1].reshape(forme), (s - m @ c).std(axis=0).reshape(forme)


def prolonger(a: np.ndarray) -> np.ndarray:
    """Étend les valeurs de mer aux points de terre, de proche en proche (moyenne des voisins connus) : plus de NaN."""
    if np.isnan(a).all(axis=(-2, -1)).any():
        raise ValueError("champ sans aucun point de mer")
    while np.isnan(a).any():
        p = np.pad(a, [(0, 0)] * (a.ndim - 2) + [(1, 1), (1, 1)], constant_values=np.nan)
        voisins = np.stack([p[..., 1:-1, :-2], p[..., 1:-1, 2:], p[..., :-2, 1:-1], p[..., 2:, 1:-1]])
        connus = ~np.isnan(voisins)
        n = connus.sum(axis=0)
        moyenne = np.where(connus, voisins, 0).sum(axis=0) / np.maximum(n, 1)
        a = np.where(np.isnan(a) & (n > 0), moyenne, a)
    return a


def vers_grille(a: np.ndarray, transformation, g: dict) -> np.ndarray:
    """Amplitudes [grandeur, harmonique, lat, lon] du produit → nœuds du monde ; courant (Est, Nord) vrais → axes de la grille."""
    x, y = noeuds(g)
    lat, lon = geo.monde_vers_geo(x, y)
    colonne, ligne = ~transformation * (lon, lat)
    b = evaluation.bilineaire(a, colonne - 0.5, ligne - 0.5)  # le centre de la maille (i, j) est en (i + 0,5 ; j + 0,5)
    # Cap grille = cap vrai − γ (docs/00_cadre.md, § 4.7) : le vecteur tourne de γ, sens trigonométrique vu de dessus.
    gamma = np.radians(geo.convergence(x, y))
    b[1], b[2] = b[1] * np.cos(gamma) - b[2] * np.sin(gamma), b[1] * np.sin(gamma) + b[2] * np.cos(gamma)
    return b


def scenario(t, zos, uo, vo, transformation, g: dict, reference: dict):
    """Chaîne d'une journée : séries du produit → amplitudes [3, len(K), ny, nx] aux nœuds du monde, heure-marée 0 à la PM du port de référence.

    Renvoie aussi l'instant de cette PM (s depuis le premier pas), les pentes et les résidus de l'ajustement.
    """
    a, pentes, residus = zip(*(ajuster(t, s) for s in (zos, uo, vo)))
    a = vers_grille(prolonger(np.stack(a)), transformation, g)
    x, y = geo.geo_vers_monde(reference["latitude"], reference["longitude"])
    h = evaluation.bilineaire(a[0], (x - g["x0"]) / g["pas"], (y - g["y0"]) / g["pas"])
    # PM : maximum repéré à la seconde, puis dérivée annulée (Newton). Les deux journées ont ainsi leur PM exactement à
    # l'heure-marée 0, et toute combinaison linéaire des deux aussi : la PM de référence ne glisse pas avec le coefficient.
    tau = np.arange(0.0, PERIODE)
    t_pm = tau[np.argmax((h[:, None] * np.exp(1j * OMEGA * np.outer(K, tau))).real.sum(axis=0))]
    for _ in range(3):
        derivee = 1j * OMEGA * K * h * np.exp(1j * OMEGA * K * t_pm)
        t_pm -= derivee.sum().real / (1j * OMEGA * K * derivee).sum().real
    return a * np.exp(1j * OMEGA * K * t_pm)[:, None, None], t_pm, pentes, residus


def extremes(a_h: np.ndarray):
    """Basse mer et pleine mer (m) en chaque nœud : extremums de la hauteur sur un cycle, au pas de 1 min."""
    bm, pm = np.full(a_h.shape[1:], np.inf), np.full(a_h.shape[1:], -np.inf)
    for tau in np.arange(0.0, PERIODE, 60.0):
        h = np.einsum("k...,k->...", a_h, np.exp(1j * OMEGA * K * tau)).real
        bm, pm = np.minimum(bm, h), np.maximum(pm, h)
    return bm, pm


def ecrire(dossier: Path, nom: str, tableau: np.ndarray, entete: dict) -> None:
    tableau.tofile(dossier / f"{nom}.f32")
    forme = [*tableau.shape, 2] if np.iscomplexobj(tableau) else list(tableau.shape)
    (dossier / f"{nom}.json").write_text(json.dumps({**entete, "donnees": f"{nom}.f32", "type": "<f4", "forme": forme},
                                                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def produire(dossier: Path, g: dict, journees: dict, origine: dict) -> None:
    """Écrit VE et ME aux coefficients 95 et 45, puis ZH et PM95. journees : régime → (amplitudes, coefficient du jour)."""
    (a_me, c_me), (a_ve, c_ve) = journees["ME"], journees["VE"]
    for regime, coefficient in COEFFICIENTS.items():
        a = a_me + (coefficient - c_me) / (c_ve - c_me) * (a_ve - a_me)
        ecrire(dossier, regime, a.astype("<c8"), {
            "format": "maree_harmoniques", "version": 1, "regime": regime, "coefficient": coefficient,
            "periode_s": PERIODE, "harmoniques": K.tolist(), "origine_des_temps": f"PM de {origine['port']}",
            "grandeurs": GRANDEURS, **g,
            "ordre": "grandeur, harmonique, j (Sud vers Nord), i (Ouest vers Est), partie réelle puis imaginaire",
            "formule": "valeur(tau) = somme sur k de Re(A_k * exp(i * k * 2 pi * tau / periode_s))",
            "source": origine})
    # Les surfaces sortent de l'évaluation même que fait tourner le moteur, sur les fichiers écrits : carte et monde concordent.
    sc = evaluation.charger(dossier)
    x, y = noeuds(g)
    surfaces = {"ZH": (extremes(evaluation.amplitudes(sc, x, y, COEFFICIENT_ZH)[0])[0], f"basse mer du coefficient {COEFFICIENT_ZH:g}"),
                "PM95": (extremes(evaluation.amplitudes(sc, x, y, 95.0)[0])[1], "pleine mer du coefficient 95")}
    for nom, (surface, definition) in surfaces.items():
        ecrire(dossier, nom, surface.astype("<f4"), {
            "format": "maree_surface", "version": 1, "grandeur": f"{definition}, cote en m par rapport au niveau moyen",
            **g, "ordre": "j (Sud vers Nord), i (Ouest vers Est)", "source": origine})


def main() -> None:
    region = tomllib.loads((CONFIG / "region_manche.toml").read_text(encoding="utf-8"))
    fiche = tomllib.loads(FICHE.read_text(encoding="utf-8"))
    reference, g = fiche["reference"], grille(region)
    journees, origine = {}, {"produit": PRODUIT, "jeux": [jeu for jeu, _ in JEUX.values()], "port": reference["port"],
                             "citation": "Generated using E.U. Copernicus Marine Service Information; https://doi.org/10.48670/moi-00054"}
    for regime in COEFFICIENTS:
        lus = [lire(DOSSIER / f"{regime}_{nom}.nc", v) for nom, (_, variables) in JEUX.items() for v in variables]
        t, transformation = lus[0][0], lus[0][2]
        if any(len(l[0]) != len(t) or l[2] != transformation for l in lus):
            raise ValueError(f"{regime} : hauteur et courant ne sont pas sur la même grille ou la même fenêtre")
        a, t_pm, pentes, residus = scenario(t, *(l[1] for l in lus), transformation, g, reference)
        debut, coefficient = fiche[regime]["debut"], fiche[regime]["coefficient"]
        journees[regime] = (a, coefficient)
        origine[regime] = {"debut": f"{debut:%Y-%m-%dT%H:%M:%SZ}", "coefficient_du_jour": coefficient,
                           "pm_reference": f"{debut + timedelta(seconds=float(t_pm)):%Y-%m-%dT%H:%M:%SZ}"}
        # Journée calme : pente (signal non tidal sur un jour) et résidu (ce que la forme périodique n'explique pas) petits.
        print(f"{regime} (coefficient {coefficient:g}) : PM de {reference['port']} le {origine[regime]['pm_reference']}")
        for nom, unite, pente, residu in zip(("hauteur", "courant Est", "courant Nord"), ("m", "m/s", "m/s"), pentes, residus):
            print(f"  {nom:12s} pente médiane {np.nanmedian(pente):+.3f} {unite}/jour, |pente| au 95e centile {np.nanpercentile(np.abs(pente), 95):.3f} ;"
                  f" résidu médian {np.nanmedian(residu):.3f} {unite}, 95e centile {np.nanpercentile(residu, 95):.3f}")
    dossier = RACINE / "maree"
    produire(dossier, g, journees, origine)
    # Contrôle au port de référence : PM et BM du scénario contre les Références Altimétriques Maritimes du SHOM.
    sc = evaluation.charger(dossier)
    x, y = geo.geo_vers_monde(reference["latitude"], reference["longitude"])
    for regime, coefficient in COEFFICIENTS.items():
        bm, pm = extremes(evaluation.amplitudes(sc, x, y, coefficient)[0])
        nm, suffixe = reference["niveau_moyen"], regime.lower()
        print(f"{reference['port']}, coefficient {coefficient:g} : PM {pm:+.2f} m (SHOM {reference['pm_' + suffixe] - nm:+.2f}),"
              f" BM {bm:+.2f} m (SHOM {reference['bm_' + suffixe] - nm:+.2f}), par rapport au niveau moyen")
    print(f"écrit dans {dossier} : VE, ME, ZH, PM95 ; grille {g['nx']} × {g['ny']} au pas de {g['pas']:g} m")
    from outils.monde_socle import maree_fleuve   # PM95 de la Seine ; importé ici : maree_fleuve importe ce module
    maree_fleuve.main()


if __name__ == "__main__":
    main()
