# ETDEL © 2026 — marée du monde : hauteur et courant en un point, d'après les scénarios VE et ME (docs/30_monde.md, § 7.7)
"""Évaluation des scénarios de marée livrés par Monde (`maree/VE`, `maree/ME`, § 7.12.1) ; numpy pur, sans état.

Un scénario = un en-tête JSON (`VE.json`) et un fichier float32 petit-boutiste brut (`VE.f32`) des amplitudes
complexes A[g, k, j, i], partie réelle puis partie imaginaire :
  g : hauteur (m), courant vers l'Est grille (m/s), courant vers le Nord grille (m/s), sens « vers où va l'eau » ;
  k : fondamentale de 12 h 25 et ses premières harmoniques, rangs donnés par `harmoniques` dans l'en-tête ;
  j, i : nœuds du Lambert Manche, du Sud au Nord puis d'Ouest en Est, x = x0 + i·pas, y = y0 + j·pas.

    valeur(τ) = Σ_k Re(A_k · exp(i · k · 2π · τ / période)),   τ = heure-marée, en secondes depuis la PM de Brest

Pas de terme moyen : la hauteur est comptée depuis le niveau moyen, zéro du monde (§ 7.3.4), et le courant de marée
est une oscillation pure. La boucle de 12 h 25 se raccorde par construction (§ 7.7.1). Le coefficient s'obtient par
interpolation linéaire des amplitudes complexes entre les deux scénarios, extrapolée de 20 à 120 (§ 7.7.2).
"""

import json
from pathlib import Path

import numpy as np

COEFFICIENT_MIN, COEFFICIENT_MAX = 20.0, 120.0  # § 7.7.2
_GRILLE = ("x0", "y0", "pas", "nx", "ny", "periode_s", "harmoniques")


def charger(dossier) -> dict:
    """Lit les scénarios ME et VE d'un dossier `maree/` ; renvoie ce qu'attend `maree`."""
    dossier = Path(dossier)
    entetes = [json.loads((dossier / f"{regime}.json").read_text(encoding="utf-8")) for regime in ("ME", "VE")]
    e = entetes[0]
    if any(e[c] != entetes[1][c] for c in _GRILLE):
        raise ValueError(f"{dossier} : grille, période ou harmoniques différentes entre ME et VE")
    forme = (3, len(e["harmoniques"]), e["ny"], e["nx"])
    return {
        **{c: e[c] for c in _GRILLE},
        "coefficients": tuple(h["coefficient"] for h in entetes),  # (ME, VE)
        "amplitudes": np.stack([np.fromfile(dossier / h["donnees"], dtype="<c8").reshape(forme) for h in entetes]),
    }


def bilineaire(a: np.ndarray, fi, fj) -> np.ndarray:
    """Interpolation bilinéaire de a[..., j, i] aux indices fractionnaires (fi, fj) ; hors grille, valeur du bord."""
    ny, nx = a.shape[-2:]
    fi, fj = np.clip(fi, 0, nx - 1), np.clip(fj, 0, ny - 1)
    i, j = np.minimum(fi.astype(int), nx - 2), np.minimum(fj.astype(int), ny - 2)
    p, q = fi - i, fj - j
    return (a[..., j, i] * (1 - p) * (1 - q) + a[..., j, i + 1] * p * (1 - q)
            + a[..., j + 1, i] * (1 - p) * q + a[..., j + 1, i + 1] * p * q)


def surface(nom: str, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Surface de marée maree/<nom>.f32 (m NM) aux points du Lambert Manche, en bilinéaire, float32."""
    dossier = Path(__file__).resolve().parent    # maree/ du dépôt Monde, à côté de ce module
    entete = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
    valeurs = np.fromfile(dossier / entete["donnees"], entete["type"]).reshape(entete["forme"])
    return bilineaire(valeurs, (x - entete["x0"]) / entete["pas"], (y - entete["y0"]) / entete["pas"]).astype("float32")


def amplitudes(scenarios: dict, x, y, coefficient: float) -> np.ndarray:
    """Amplitudes complexes [grandeur, harmonique, ...] aux points (x, y) du Lambert Manche (m), pour un coefficient."""
    if not COEFFICIENT_MIN <= coefficient <= COEFFICIENT_MAX:
        raise ValueError(f"coefficient {coefficient} hors de {COEFFICIENT_MIN:g} à {COEFFICIENT_MAX:g}")
    pas = scenarios["pas"]
    a = bilineaire(scenarios["amplitudes"], (np.asarray(x, float) - scenarios["x0"]) / pas,
                   (np.asarray(y, float) - scenarios["y0"]) / pas)
    c_me, c_ve = scenarios["coefficients"]
    return a[0] + (coefficient - c_me) / (c_ve - c_me) * (a[1] - a[0])


def maree(scenarios: dict, x, y, heure_maree_s: float, coefficient: float):
    """Hauteur d'eau au-dessus du niveau moyen (m) et courant (u vers l'Est grille, v vers le Nord grille, m/s).

    x, y : scalaires ou tableaux de même forme ; heure_maree_s : secondes depuis la PM de Brest, sans borne.
    """
    k = np.asarray(scenarios["harmoniques"])
    phase = np.exp(2j * np.pi * k * heure_maree_s / scenarios["periode_s"])
    h, u, v = np.einsum("gk...,k->g...", amplitudes(scenarios, x, y, coefficient), phase).real
    return h, u, v
