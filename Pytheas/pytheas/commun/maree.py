# ETDEL © 2026 — marée d'un monde : scénarios VE et ME, ports de marée, cours d'eau (§ 7.7, § 5.8)
"""Évaluation de la marée d'un monde (docs/30_monde.md, § 7.7 et § 7.12.1 ; docs/10_physique.md, § 5.8), reprise de
`maree/evaluation.py` du projet Monde, mêmes noms et mêmes calculs : scénarios VE et ME, surfaces de marée, décalages
de PM des ports de marée, cours d'eau. Numpy pur, aucune autre dépendance (serveur, radar)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


class ErreurMaree(ValueError):
    pass


# Un scénario = un en-tête JSON (`VE.json`) et un fichier float32 petit-boutiste brut (`VE.f32`) des amplitudes
# complexes A[g, k, j, i], partie réelle puis partie imaginaire :
#   g : hauteur (m au-dessus du NM), courant vers l'Est grille (m/s), courant vers le Nord grille (m/s), « vers où va
#       l'eau » ;
#   k : fondamentale de 12 h 25 et ses premières harmoniques, rangs donnés par `harmoniques` dans l'en-tête ;
#   j, i : nœuds du Lambert Manche, du Sud au Nord puis d'Ouest en Est, x = x0 + i·pas, y = y0 + j·pas.
#
#     valeur(τ) = Σ_k Re(A_k · exp(i · k · 2π · τ / période)),   τ = heure-marée, en secondes depuis la PM de Brest
#
# Pas de terme moyen en mer : la hauteur est comptée depuis le niveau moyen, zéro du monde (§ 7.3.4), et le courant de
# marée est une oscillation pure. Coefficient : interpolation linéaire des amplitudes complexes entre les deux
# scénarios, extrapolée de 20 à 120 (§ 7.7.2).

COEFFICIENT_MIN, COEFFICIENT_MAX = 20.0, 120.0  # § 7.7.2
_GRILLE = ("x0", "y0", "pas", "nx", "ny", "periode_s", "harmoniques")


def charger(dossier) -> dict:
    """Lit les scénarios ME et VE d'un dossier `maree/` ; renvoie ce qu'attend `maree`."""
    import json
    from pathlib import Path

    dossier = Path(dossier)
    entetes = [json.loads((dossier / f"{regime}.json").read_text(encoding="utf-8")) for regime in ("ME", "VE")]
    e = entetes[0]
    if any(e[c] != entetes[1][c] for c in _GRILLE):
        raise ErreurMaree(f"{dossier} : grille, période ou harmoniques différentes entre ME et VE")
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


def surface(nom: str, x: np.ndarray, y: np.ndarray, dossier) -> np.ndarray:
    """Surface de marée `<dossier>/<nom>.f32` (ZH, PM95 : m NM) aux points du Lambert Manche, en bilinéaire, float32."""
    import json
    from pathlib import Path

    dossier = Path(dossier)
    entete = json.loads((dossier / f"{nom}.json").read_text(encoding="utf-8"))
    valeurs = np.fromfile(dossier / entete["donnees"], entete["type"]).reshape(entete["forme"])
    return bilineaire(valeurs, (x - entete["x0"]) / entete["pas"], (y - entete["y0"]) / entete["pas"]).astype("float32")


def verifier_coefficient(coefficient: float) -> float:
    if not COEFFICIENT_MIN <= coefficient <= COEFFICIENT_MAX:
        raise ErreurMaree(f"coefficient {coefficient} hors de {COEFFICIENT_MIN:g} à {COEFFICIENT_MAX:g}")
    return float(coefficient)


def amplitudes(scenarios: dict, x, y, coefficient: float) -> np.ndarray:
    """Amplitudes complexes [grandeur, harmonique, ...] aux points (x, y) du Lambert Manche (m), pour un coefficient."""
    verifier_coefficient(coefficient)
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


def decalage_pm(ports: dict, nom: str, coefficient: float) -> float:
    """Heure de la PM du port `nom` moins celle de la PM de Brest (s), au coefficient (`maree/ports.json`, format
    « maree_ports » : décalages aux coefficients 45 et 95, interpolés linéairement comme les amplitudes, § 7.7.2)."""
    if nom == ports.get("reference"):
        return 0.0
    for port in ports.get("ports", ()):
        if port.get("nom") == nom:
            me, ve = float(port["decalage_pm_me_s"]), float(port["decalage_pm_ve_s"])
            periode = float(ports["periode_s"])
            ve = me + (ve - me + 0.5 * periode) % periode - 0.5 * periode     # Antifer : 21 040 et −21 980 s
            return me + (coefficient - 45.0) / (95.0 - 45.0) * (ve - me)
    raise ErreurMaree(f"port de marée inconnu : {nom!r} (maree/ports.json)")


# Cours d'eau (`maree/fleuves.json`, format « maree_fleuves ») : par cours d'eau, des nœuds sur l'axe de la partie
# simulée, de l'aval (le premier, en mer) vers l'amont ; chaque nœud : x, y (m Lambert Manche), demi_largeur_m (couloir
# où vaut la loi du cours d'eau, toute l'eau comprise), et pour ME et VE `hauteur` et `courant`, amplitudes complexes
# [re, im] des rangs `harmoniques` de l'en-tête (0 à 6) : rang 0 = niveau moyen propre (m NM) et courant moyen ;
# courant le long de l'axe, positif vers l'amont (vers le nœud suivant), m/s.
# Entre deux nœuds : rang 0 linéaire, rangs suivants en amplitude et en phase à part (phase sur le plus court chemin) ;
# supposition de l'interpolation, vérifiée au chargement : écart de phase d'un même terme entre nœuds voisins au plus
# ECART_PHASE_MAX (marge d'un facteur 2 sur l'ambiguïté de ±π), là où les deux amplitudes dépassent AMPLITUDE_PHASE
# (en deçà, la phase d'un terme presque nul n'a pas de sens et ne pèse rien).
ECART_PHASE_MAX = math.pi / 2.0
AMPLITUDE_PHASE = 0.01      # m, m/s : ESTIME, ordre du centimètre des résidus de l'ajustement (§ 7.7.1 : 4,7 cm)


@dataclass(frozen=True, eq=False)
class Fleuve:
    """Loi d'un cours d'eau au coefficient de l'exercice (voir plus haut) : nœuds, tangentes, termes par nœud."""

    nom: str
    x: np.ndarray                 # (nœuds,)
    y: np.ndarray
    demi_largeur: np.ndarray
    rangs: np.ndarray             # (termes,) entiers, 0 compris
    hauteur: np.ndarray           # (nœuds, termes) complexes
    courant: np.ndarray
    tangente: np.ndarray          # (nœuds, 2) : unitaire, (x, y), moyenne des deux segments voisins

    @staticmethod
    def depuis_dict(d: dict, rangs, coefficients: tuple[float, float], coefficient: float) -> "Fleuve":
        noeuds = d["noeuds"]
        if len(noeuds) < 2:
            raise ErreurMaree(f"cours d'eau {d.get('nom')!r} : deux nœuds au moins")
        c_me, c_ve = coefficients
        w = (coefficient - c_me) / (c_ve - c_me)

        def termes(grandeur):
            a = np.array([[[complex(*z) for z in noeud[r][grandeur]] for r in ("ME", "VE")] for noeud in noeuds])
            if a.shape[2] != len(rangs):
                raise ErreurMaree(f"cours d'eau {d.get('nom')!r} : {len(rangs)} termes attendus par grandeur")
            return a[:, 0] + w * (a[:, 1] - a[:, 0])          # coefficient : linéaire sur les complexes, § 7.7.2

        x = np.array([float(n["x"]) for n in noeuds])
        y = np.array([float(n["y"]) for n in noeuds])
        seg = np.column_stack((np.diff(x), np.diff(y)))
        longueurs = np.hypot(seg[:, 0], seg[:, 1])
        if np.any(longueurs <= 0.0):
            raise ErreurMaree(f"cours d'eau {d.get('nom')!r} : deux nœuds confondus")
        seg = seg / longueurs[:, None]
        tangente = np.vstack((seg[:1], seg[:-1] + seg[1:], seg[-1:]))
        tangente /= np.hypot(tangente[:, 0], tangente[:, 1])[:, None]
        fleuve = Fleuve(str(d["nom"]), x, y, np.array([float(n["demi_largeur_m"]) for n in noeuds]),
                        np.asarray(rangs, dtype=int), termes("hauteur"), termes("courant"), tangente)
        for nom, a in (("hauteur", fleuve.hauteur), ("courant", fleuve.courant)):
            ecart = np.abs(np.angle(a[1:] / np.where(a[:-1] == 0, 1, a[:-1])))
            pese = (np.minimum(np.abs(a[1:]), np.abs(a[:-1])) > AMPLITUDE_PHASE) & (fleuve.rangs > 0)
            if np.any(ecart[pese] > ECART_PHASE_MAX):
                i, k = np.argwhere(pese & (ecart > ECART_PHASE_MAX))[0]
                raise ErreurMaree(f"cours d'eau {fleuve.nom!r}, {nom}, rang {fleuve.rangs[k]} : "
                                  f"{math.degrees(ecart[i, k]):.0f}° de phase entre les nœuds {i} et {i + 1}, "
                                  f"au plus {math.degrees(ECART_PHASE_MAX):.0f}° : nœuds trop espacés")
        return fleuve

    def reperer(self, x, y) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """(dedans, segment, fraction sur le segment, poids du cours d'eau) des points (x, y) : segment le plus proche,
        dans le couloir et entre le premier et le dernier nœud ; poids 0 au premier nœud, 1 au deuxième et au-delà
        (raccord continu avec la mer sur le premier segment)."""
        x, y = np.asarray(x, float)[:, None], np.asarray(y, float)[:, None]
        x0, y0, dx, dy = self.x[:-1], self.y[:-1], np.diff(self.x), np.diff(self.y)
        brut = ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)
        f = np.clip(brut, 0.0, 1.0)
        d = np.hypot(x - (x0 + f * dx), y - (y0 + f * dy))
        s = np.argmin(d, axis=1)
        rang = np.arange(s.size)
        f, d, brut = f[rang, s], d[rang, s], brut[rang, s]
        demi = self.demi_largeur[s] + f * (self.demi_largeur[s + 1] - self.demi_largeur[s])
        dedans = (d <= demi) & ~((s == 0) & (brut < 0.0)) & ~((s == self.x.size - 2) & (brut > 1.0))
        return dedans, s, f, np.where(s == 0, f, 1.0)

    def valeurs(self, s: np.ndarray, f: np.ndarray, phase: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Hauteur (m NM), courant vers l'Est et vers le Nord grille (m/s) aux points repérés (segment s, fraction f) ;
        phase : exp(i·k·ω·τ) des rangs du cours d'eau."""
        fc = f[:, None]
        resultats = []
        for a in (self.hauteur, self.courant):
            a0, a1 = a[s], a[s + 1]
            module = (1.0 - fc) * np.abs(a0) + fc * np.abs(a1)
            angle = np.angle(a0) + fc * np.angle(a1 / np.where(a0 == 0, 1, a0))
            termes = np.where(self.rangs == 0, (1.0 - fc) * a0 + fc * a1, module * np.exp(1j * angle))
            resultats.append((termes * phase).real.sum(axis=1))
        t = (1.0 - fc) * self.tangente[s] + fc * self.tangente[s + 1]
        t /= np.hypot(t[:, 0], t[:, 1])[:, None]
        return resultats[0], resultats[1] * t[:, 0], resultats[1] * t[:, 1]
