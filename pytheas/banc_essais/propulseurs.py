# ETDEL © 2026 — banc d'essais : plusieurs propulseurs latéraux (évitage sur place, efficacité en route)
"""Essais d'un navire à plusieurs propulseurs latéraux (contrat de l'étape « ferry classe E-Flexer », 0.6.0, § 2.1 et
2.2), le navire restant une boîte noire.

Interfaces : ordre `propulseur_<nom>` de chaque [[propulseurs]] (fraction de −1 à +1 ; > 0 pousse l'étrave sur tribord,
Y > 0 et N > 0 pour un propulseur sur l'avant), actionneur `propulseur_<nom>` (ordre réel), contexte
`ctx["propulseurs"][i]` (ordre, reel, T, X, Y, N, Fn, f_X, f_Y, f_N), efforts du module « propulseurs_lateraux »
(`manoeuvres.efforts_par_module`). Données déclarées lues dans navire.toml (clés d'interface du format 0.5.0) :
`x_prime` et `poussee_max_N` de chaque propulseur.

- **Efforts au repos** (`efforts_au_repos`) : tous les propulseurs à l'ordre +1 établi, navire stoppé, lignes
  embrayées au pas nul : X, Y, N de chacun et de l'ensemble, comparés à la sommation simple de la fiche (§ 4.4 :
  Y = Σ T_B0,i, N = Σ x_B,i·T_B0,i, X = 0 à l'arrêt ; aucune interaction entre propulseurs voisins, ESTIME).
- **Efficacité en route** (`reduction_en_route`) : mêmes ordres en route droite établie à U (lignes au pas
  d'autopropulsion) ; Y/Y₀ et N/N₀ à comparer aux points publiés de Yasukawa et al. 2011 (f_Y = 0,25, f_N = 0,55 à
  Fn = 0,1).
- **Évitage sur place** (`evitage_sur_place`) : depuis l'arrêt, les trois propulseurs à +1, lignes embrayées au pas
  nul, barre 0 ; vitesse de rotation établie, temps pour 90° et 180° de cap, point de pivot (x où la vitesse latérale
  est nulle : x_pivot = −v/r).
"""

from __future__ import annotations

import math
import time
from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from pytheas.banc_essais.manoeuvres import (
    G_NORMALE, NOEUD, NOM_NAVIRE, PAS_ETABLISSEMENT, Enregistrement, _Enregistreur, _monde, efforts_par_module,
    etablir_actionneurs, ordres_barre, ordres_pas, point_autopropulsion_pas,
)
from pytheas.commun.types import Commandes, EnvironnementLocal
from pytheas.serveur.integrateur import ModeleNavire
from pytheas.serveur.monde import PAS_NOMINAL

MODULE_PROPULSEURS = "propulseurs_lateraux"


def ordres_propulseurs(propulseurs: Sequence[str], ordre: float) -> dict[str, float]:
    """« propulseur_<nom> » de chaque propulseur, du même ordre (développement de « propulseur », contrat 0.6.0 § 2.2)."""
    return {f"propulseur_{nom}": ordre for nom in propulseurs}


@dataclass
class EffortsPropulseurs:
    """Efforts du module propulseurs_lateraux (N, N·m) : ensemble et par propulseur (ctx["propulseurs"])."""

    X: float
    Y: float
    N: float
    par_propulseur: dict[str, dict[str, float]]
    Fn: float = 0.0
    U: float = 0.0


def _efforts(modele, etat, cmd, env, propulseurs, U=0.0, Fn=0.0) -> EffortsPropulseurs:
    efforts, ctx = efforts_par_module(modele, etat, cmd, env)
    e = efforts[MODULE_PROPULSEURS]
    par = {nom: {k: float(v) for k, v in ctx["propulseurs"][i].items() if isinstance(v, (int, float, bool))}
           for i, nom in enumerate(propulseurs)}
    return EffortsPropulseurs(float(e.X), float(e.Y), float(e.N), par, Fn, U)


def efforts_au_repos(modele: ModeleNavire, helices: Sequence[str], safrans: Sequence[str],
                     propulseurs: Sequence[str], ordre: float = 1.0, env: EnvironnementLocal | None = None,
                     dt: float = PAS_ETABLISSEMENT) -> EffortsPropulseurs:
    """Navire stoppé (u = v = r = 0), lignes embrayées au pas nul, barre 0, tous les propulseurs à `ordre`, établi."""
    env = env or EnvironnementLocal()
    cmd = Commandes({**ordres_barre(safrans, 0.0), **ordres_pas(helices, 0.0),
                     **ordres_propulseurs(propulseurs, ordre)})
    etat = etablir_actionneurs(modele, modele.etat_initial(), cmd, env, dt)
    return _efforts(modele, etat, cmd, env, propulseurs)


def reduction_en_route(modele: ModeleNavire, helices: Sequence[str], safrans: Sequence[str],
                       propulseurs: Sequence[str], Lpp: float, vitesses: Sequence[float],
                       env: EnvironnementLocal | None = None,
                       dt: float = PAS_ETABLISSEMENT) -> list[EffortsPropulseurs]:
    """Efforts des propulseurs à l'ordre +1 établi en route droite à chaque vitesse U (m/s) de `vitesses`, les lignes
    au pas d'autopropulsion de cette vitesse (sans les propulseurs), barre 0."""
    env = env or EnvironnementLocal()
    resultats = []
    point = None
    for U in sorted(vitesses):
        point = point_autopropulsion_pas(modele, U, helices, safrans, env, dt,
                                         depart=None if point is None else point.etat,
                                         pas_estime=None if point is None else point.pas)
        cmd = Commandes({**point.ordres_barre(0.0), **point.ordres_propulsion,
                         **ordres_propulseurs(propulseurs, 1.0)})
        etat = etablir_actionneurs(modele, point.etat, cmd, env, dt)
        resultats.append(_efforts(modele, etat, cmd, env, propulseurs, U, U / math.sqrt(G_NORMALE * Lpp)))
    return resultats


def vitesse_de_Froude(Fn: float, Lpp: float) -> float:
    """U = Fn·√(g·Lpp) (m/s)."""
    return Fn * math.sqrt(G_NORMALE * Lpp)


@dataclass
class Evitage:
    """Évitage sur place aux propulseurs : enregistrement et grandeurs consignées."""

    rec: Enregistrement
    temps_90: float | None              # s, cap changé de 90°
    temps_180: float | None             # s, cap changé de 180°
    r_max: float                        # rad/s
    r_fin: float                        # rad/s, au dernier échantillon
    r_point_fin: float                  # rad/s², pente de r sur les 10 dernières secondes
    x_pivot_fin: float | None           # m, −v/r au dernier échantillon (point de pivot, repère navire)
    deplacement_fin: float              # m, déplacement du milieu depuis le départ
    ordres: dict[str, float] = field(default_factory=dict)

    @property
    def r_etabli(self) -> float:
        return self.r_fin


def evitage_sur_place(modele: ModeleNavire, helices: Sequence[str], safrans: Sequence[str],
                      propulseurs: Sequence[str], ordre: float = 1.0, env: EnvironnementLocal | None = None,
                      dt: float = PAS_NOMINAL, cap_arret: float = math.radians(185.0),
                      duree_max: float = 900.0) -> Evitage:
    """Depuis l'arrêt (u = v = r = 0, actionneurs au repos), à t = 0 : tous les propulseurs à `ordre`, lignes embrayées
    au pas nul, barre 0. Arrêt quand le cap a changé de `cap_arret` ou à `duree_max` (s)."""
    env = env or EnvironnementLocal()
    ordres = {**ordres_barre(safrans, 0.0), **ordres_pas(helices, 0.0), **ordres_propulseurs(propulseurs, ordre)}
    monde = _monde(modele, modele.etat_initial(), dt, env)
    enregistreur = _Enregistreur(modele)
    enregistreur.noter(monde.heure, monde.etats[NOM_NAVIRE], 0.0)
    monde.recevoir(NOM_NAVIRE, ordres)
    psi0 = float(monde.etats[NOM_NAVIRE].eta[5])
    debut = time.perf_counter()
    for _ in range(int(math.ceil(duree_max / dt - 1e-9))):
        monde.avancer()
        etat = monde.etats[NOM_NAVIRE]
        enregistreur.noter(monde.heure, etat, 0.0)
        if abs(etat.eta[5] - psi0) >= cap_arret:
            break
    rec = enregistreur.resultat(math.nan, 0.0, 1.0, dt, time.perf_counter() - debut,
                                {"essai": "évitage sur place", "ordres": dict(ordres)})
    ecart = np.abs(rec.psi - rec.psi[0])

    def instant(angle: float) -> float | None:
        i = np.flatnonzero(ecart >= angle)
        if i.size == 0:
            return None
        i = int(i[0])
        if i == 0:
            return float(rec.t[0])
        a, b = ecart[i - 1], ecart[i]
        return float(rec.t[i - 1] + (angle - a) / (b - a) * (rec.t[i] - rec.t[i - 1]))

    r = rec.nu[:, 5]
    n10 = max(1, int(round(10.0 / dt)))
    r_point = float((r[-1] - r[-1 - n10]) / (rec.t[-1] - rec.t[-1 - n10])) if len(r) > n10 else math.nan
    x_pivot = None if r[-1] == 0.0 else float(-rec.nu[-1, 1] / r[-1])
    deplacement = float(math.hypot(rec.n[-1] - rec.n[0], rec.e[-1] - rec.e[0]))
    return Evitage(rec, instant(math.pi / 2), instant(math.pi), float(np.max(np.abs(r))), float(r[-1]), r_point,
                   x_pivot, deplacement, ordres)


def noeuds(U: float) -> float:
    return U / NOEUD
