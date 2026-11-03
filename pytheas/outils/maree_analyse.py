# ETDEL © 2026 — atelier : analyse harmonique de la marée par moindres carrés et validation sur d'autres dates (J12)
"""Analyse harmonique d'une série de hauteurs d'eau et validation de la prédiction.

Analyse (Foreman 1977 ; Pawlowicz et al. 2002, T_TIDE ; Codiga 2011, UTide) : moindres carrés ordinaires
(`numpy.linalg.lstsq`) sur le modèle

    h(t) = Z0 + Σ_k f_k(t)·[a_k·cos(V_k(t) + u_k(t)) + b_k·sin(V_k(t) + u_k(t))],

f et u calculés à chaque instant (`pytheas.commun.maree.noeuds`, formules de Schureman) : la variation nodale sur
l'année analysée est ainsi prise en compte exactement, sans correction a posteriori. Amplitude A = √(a² + b²),
situation G = atan2(b, a) (rapportée à Greenwich et à UTC). Constituants retenus : ceux de la table de
`pytheas.commun.maree`, dans son ordre de priorité, qui satisfont le critère de Rayleigh sur la durée couverte par les
observations (Δω·T ≥ 2π·critère, critère 1 par défaut) et dont la fréquence est sous la fréquence de Nyquist de
l'échantillonnage le plus lâche. Les trous des observations ne sont pas comblés : seules les valeurs présentes entrent
dans les moindres carrés. Aucune inférence ni aucune onde déduite d'une autre.

Validation sur d'autres dates (observations non utilisées par l'analyse) : écart prédiction − observation (moyenne,
écart type, RMS, maximum) ; pleines et basses mers : extrêmes prédits (`pytheas.commun.maree.extremes`) appariés aux
extrêmes observés (étales principales seulement : dans une tenue du plein ou une double PM, la plus haute ; même
règle pour les BM), eux-mêmes situés par une parabole des moindres carrés sur les observations à ±45 min du maximum (ou
du minimum) observé dans une fenêtre de ±2 h autour de l'instant prédit ; écarts en heure (min) et en hauteur (m).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from pytheas.commun.maree import (
    NOMS_CONSTITUANTS, ConstantesPort, arguments_v, constituant, etales_principales, extremes, hauteurs_serie,
    noeuds, selection_rayleigh,
)

FENETRE_EXTREME_S = 2.0 * 3600.0      # ESTIME : fenêtre de recherche d'un extrême observé autour de l'extrême prédit
DEMI_PARABOLE_S = 45.0 * 60.0         # ESTIME : demi-largeur de la parabole d'ajustement d'un extrême observé
MIN_POINTS_PARABOLE = 5
BLOC_LIGNES = 20000                   # lignes de la matrice des moindres carrés construites à la fois


class ErreurAnalyse(ValueError):
    pass


@dataclass
class ResultatAnalyse:
    constantes: ConstantesPort
    n_observations: int
    debut: float
    fin: float
    duree_jours: float
    pas_median_s: float
    ecartes_rayleigh: tuple[str, ...]
    ecartes_nyquist: tuple[str, ...]
    rang: int
    residu_rms: float


def _colonnes(noms: tuple[str, ...], t: np.ndarray) -> np.ndarray:
    v = arguments_v(noms, t)
    f, u = noeuds(noms, t)
    x = v + u
    a = np.empty((t.size, 1 + 2 * len(noms)))
    a[:, 0] = 1.0
    a[:, 1::2] = (f * np.cos(x)).T
    a[:, 2::2] = (f * np.sin(x)).T
    return a


def analyser(t_unix: np.ndarray, hauteur: np.ndarray, nom: str, lat: float, lon: float,
             zh_ign69: float | None, source: str = "", candidats: tuple[str, ...] = NOMS_CONSTITUANTS,
             critere_rayleigh: float = 1.0) -> ResultatAnalyse:
    """Analyse harmonique d'observations (t en s Unix UTC, hauteur en m au-dessus du ZH du port)."""
    t = np.asarray(t_unix, dtype=np.float64)
    h = np.asarray(hauteur, dtype=np.float64)
    garde = np.isfinite(t) & np.isfinite(h)
    t, h = t[garde], h[garde]
    if t.size < 48:
        raise ErreurAnalyse(f"{nom} : {t.size} observations, trop peu pour une analyse")
    ordre = np.argsort(t)
    t, h = t[ordre], h[ordre]
    duree = float(t[-1] - t[0])
    pas = float(np.median(np.diff(t)))
    nyquist = math.pi / pas
    sous_nyquist = tuple(n for n in candidats if constituant(n).omega < 0.95 * nyquist)
    ecartes_nyquist = tuple(n for n in candidats if n not in sous_nyquist)
    noms = selection_rayleigh(sous_nyquist, duree, critere_rayleigh)
    ecartes_rayleigh = tuple(n for n in sous_nyquist if n not in noms)
    # Équations normales AᵀA·x = Aᵀh cumulées par blocs de lignes (mémoire bornée pour une année au pas de 10 ou
    # 15 min), résolues par lstsq (décomposition en valeurs singulières). En float64 elles restent bien conditionnées
    # ici : colonnes de norme comparable, constituants séparés au sens de Rayleigh.
    k = 1 + 2 * len(noms)
    ata = np.zeros((k, k))
    atb = np.zeros(k)
    for i in range(0, t.size, BLOC_LIGNES):
        a = _colonnes(noms, t[i:i + BLOC_LIGNES])
        ata += a.T @ a
        atb += a.T @ h[i:i + BLOC_LIGNES]
    x, _, rang, _ = np.linalg.lstsq(ata, atb, rcond=None)
    residu2 = 0.0
    for i in range(0, t.size, BLOC_LIGNES):
        a = _colonnes(noms, t[i:i + BLOC_LIGNES])
        r = h[i:i + BLOC_LIGNES] - a @ x
        residu2 += float(r @ r)
    ecart = math.sqrt(residu2 / max(t.size - k, 1))
    ac, as_ = x[1::2], x[2::2]
    amplitudes = np.hypot(ac, as_)
    phases = np.mod(np.arctan2(as_, ac), 2.0 * math.pi)
    constantes = ConstantesPort(
        nom=nom, lat=float(lat), lon=float(lon), z0=float(x[0]), zh_ign69=zh_ign69, noms=noms,
        amplitudes=amplitudes, phases=phases,
        source=source, ecart_type_residu=ecart)
    return ResultatAnalyse(constantes=constantes, n_observations=int(t.size), debut=float(t[0]), fin=float(t[-1]),
                           duree_jours=duree / 86400.0, pas_median_s=pas, ecartes_rayleigh=ecartes_rayleigh,
                           ecartes_nyquist=ecartes_nyquist, rang=int(rang), residu_rms=ecart)


# ---------------------------------------------------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------------------------------------------------

@dataclass
class StatEcarts:
    n: int = 0
    moyenne: float = float("nan")
    ecart_type: float = float("nan")
    rms: float = float("nan")
    maximum: float = float("nan")

    @staticmethod
    def de(x: np.ndarray) -> "StatEcarts":
        x = np.asarray(x, dtype=np.float64)
        x = x[np.isfinite(x)]
        if x.size == 0:
            return StatEcarts()
        return StatEcarts(n=int(x.size), moyenne=float(x.mean()), ecart_type=float(x.std()),
                          rms=float(math.sqrt(float(np.mean(x * x)))), maximum=float(np.max(np.abs(x))))

    def vers_dict(self) -> dict:
        return {"n": self.n, "moyenne": self.moyenne, "ecart_type": self.ecart_type, "rms": self.rms,
                "maximum": self.maximum}


@dataclass
class Validation:
    debut: float
    fin: float
    n_observations: int
    hauteur: StatEcarts                 # prédiction − observation (m)
    pm_heure: StatEcarts = field(default_factory=StatEcarts)   # min (prédit − observé)
    pm_hauteur: StatEcarts = field(default_factory=StatEcarts)  # m
    bm_heure: StatEcarts = field(default_factory=StatEcarts)
    bm_hauteur: StatEcarts = field(default_factory=StatEcarts)
    pm_manquees: int = 0
    bm_manquees: int = 0

    def vers_dict(self) -> dict:
        return {
            "debut": self.debut, "fin": self.fin, "n_observations": self.n_observations,
            "hauteur_m": self.hauteur.vers_dict(),
            "pm_heure_min": self.pm_heure.vers_dict(), "pm_hauteur_m": self.pm_hauteur.vers_dict(),
            "bm_heure_min": self.bm_heure.vers_dict(), "bm_hauteur_m": self.bm_hauteur.vers_dict(),
            "pm_non_appariees": self.pm_manquees, "bm_non_appariees": self.bm_manquees,
        }


def extreme_observe(t: np.ndarray, h: np.ndarray, t_pred: float, pleine: bool) -> tuple[float, float] | None:
    """Extrême observé apparié à un extrême prédit : maximum (ou minimum) des observations à ±2 h, puis parabole des
    moindres carrés à ±45 min de ce point ; None si les observations manquent ou si le sommet sort de la fenêtre."""
    i0 = np.searchsorted(t, t_pred - FENETRE_EXTREME_S)
    i1 = np.searchsorted(t, t_pred + FENETRE_EXTREME_S)
    if i1 - i0 < MIN_POINTS_PARABOLE:
        return None
    tt, hh = t[i0:i1], h[i0:i1]
    if np.max(np.diff(tt)) > 0.5 * FENETRE_EXTREME_S:
        return None
    j = int(np.argmax(hh) if pleine else np.argmin(hh))
    if j == 0 or j == tt.size - 1:
        return None
    sel = np.abs(tt - tt[j]) <= DEMI_PARABOLE_S
    if np.count_nonzero(sel) < MIN_POINTS_PARABOLE:
        return None
    x = (tt[sel] - tt[j]) / 3600.0
    c2, c1, c0 = np.polyfit(x, hh[sel], 2)
    if (pleine and c2 >= 0.0) or (not pleine and c2 <= 0.0):
        return float(tt[j]), float(hh[j])
    xs = -c1 / (2.0 * c2)
    if abs(xs) * 3600.0 > DEMI_PARABOLE_S:
        return float(tt[j]), float(hh[j])
    return float(tt[j] + xs * 3600.0), float(c0 + c1 * xs + c2 * xs * xs)


def valider(constantes: ConstantesPort, t_unix: np.ndarray, hauteur: np.ndarray) -> Validation:
    """Écarts de la prédiction aux observations (non utilisées par l'analyse)."""
    t = np.asarray(t_unix, dtype=np.float64)
    h = np.asarray(hauteur, dtype=np.float64)
    garde = np.isfinite(t) & np.isfinite(h)
    t, h = t[garde], h[garde]
    if t.size == 0:
        raise ErreurAnalyse(f"{constantes.nom} : aucune observation de validation")
    pred = hauteurs_serie(constantes, t)
    val = Validation(debut=float(t[0]), fin=float(t[-1]), n_observations=int(t.size),
                     hauteur=StatEcarts.de(pred - h))
    ext = extremes(constantes, float(t[0]) + FENETRE_EXTREME_S, float(t[-1]) - FENETRE_EXTREME_S, pas=600.0)
    for pleine in (True, False):
        dt_min, dh = [], []
        manquees = 0
        # Étales principales seulement : dans une tenue du plein ou une double PM (Le Havre, Seine), la plus haute.
        tps = etales_principales(ext, pleine)
        hps = hauteurs_serie(constantes, tps) if tps.size else np.zeros(0)
        for tp, hp in zip(tps, hps):
            obs = extreme_observe(t, h, float(tp), pleine)
            if obs is None:
                manquees += 1
                continue
            dt_min.append((tp - obs[0]) / 60.0)
            dh.append(hp - obs[1])
        if pleine:
            val.pm_heure, val.pm_hauteur, val.pm_manquees = StatEcarts.de(dt_min), StatEcarts.de(dh), manquees
        else:
            val.bm_heure, val.bm_hauteur, val.bm_manquees = StatEcarts.de(dt_min), StatEcarts.de(dh), manquees
    return val


# ---------------------------------------------------------------------------------------------------------------------
# Sortie lisible
# ---------------------------------------------------------------------------------------------------------------------

def _date(t: float) -> str:
    import datetime as dt
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d %H:%M")


def texte_analyse(res: ResultatAnalyse, n_principaux: int = 12) -> str:
    c = res.constantes
    lignes = [
        f"{c.nom} ({c.lat:.5f} N, {c.lon:.5f} E) : {res.n_observations} observations du {_date(res.debut)} au "
        f"{_date(res.fin)} UTC ({res.duree_jours:.1f} j, pas médian {res.pas_median_s / 60:.0f} min)",
        f"  Z0 = {c.z0:.3f} m au-dessus du ZH"
        + (f" ({c.z0 + c.zh_ign69:+.3f} m IGN69)" if c.zh_ign69 is not None else "")
        + f" ; {len(c.noms)} constituants ; écart type du résidu {c.ecart_type_residu:.3f} m",
    ]
    if res.ecartes_rayleigh:
        lignes.append(f"  écartés (Rayleigh) : {', '.join(res.ecartes_rayleigh)}")
    if res.ecartes_nyquist:
        lignes.append(f"  écartés (Nyquist) : {', '.join(res.ecartes_nyquist)}")
    ordre = np.argsort(-c.amplitudes)[:n_principaux]
    lignes.append("  " + "  ".join(f"{c.noms[i]} {c.amplitudes[i]:.3f} m {math.degrees(c.phases[i]):5.1f}°"
                                    for i in ordre))
    return "\n".join(lignes)


def texte_validation(nom: str, v: Validation) -> str:
    def s(x: StatEcarts, unite: str, fmt: str) -> str:
        if x.n == 0:
            return "aucune"
        return (f"n {x.n}, moyenne {x.moyenne:{fmt}} {unite}, écart type {x.ecart_type:{fmt}}, "
                f"max |écart| {x.maximum:{fmt}}")
    return "\n".join([
        f"{nom} : validation du {_date(v.debut)} au {_date(v.fin)} UTC ({v.n_observations} observations)",
        f"  hauteur (prédit − observé) : RMS {v.hauteur.rms:.3f} m, moyenne {v.hauteur.moyenne:+.3f} m, "
        f"max |écart| {v.hauteur.maximum:.3f} m",
        f"  PM heure : {s(v.pm_heure, 'min', '+.1f')} ; non appariées {v.pm_manquees}",
        f"  PM hauteur : {s(v.pm_hauteur, 'm', '+.3f')}",
        f"  BM heure : {s(v.bm_heure, 'min', '+.1f')} ; non appariées {v.bm_manquees}",
        f"  BM hauteur : {s(v.bm_hauteur, 'm', '+.3f')}",
    ])
