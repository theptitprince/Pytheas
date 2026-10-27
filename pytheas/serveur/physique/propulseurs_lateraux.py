# ETDEL © 2026 — module propulseurs latéraux : propulseurs tunnel (étrave), montée du régime, efforts X, Y, N
"""Propulseurs latéraux (§ 5.6) : poussée nominale, position, montée en régime, chute d'efficacité avec la vitesse.

Modèle des efforts : Yasukawa H., Hirata N., Tanaka S., Ito S. (2011). バウスラスタを有する2軸2舵船の操縦流体力特性
(caractéristiques hydrodynamiques de manœuvre d'un navire bi-hélice bi-safran avec propulseur d'étrave). J. Japan
Inst. Navig. 125:209–219, doi:10.9749/jin.125.209, annexe A.5, éq. (19) ; même forme dans Okuda R., Yasukawa H.,
Hirata N. et al. (2024), J Mar Sci Technol 29:53–74, doi:10.1007/s00773-023-00968-z, éq. (2) :

    X_B = T·f_X(Fn) ;  Y_B = T·f_Y(Fn) ;  N_B = x_B·T·f_N(Fn)      (forme de l'article ; X_B : voir plus bas)

T : effort latéral du propulseur navire stoppé (T_S0 de 2011 ; Y_B0 de 2024), > 0 vers tribord ; x_B = x′_B·Lpp,
abscisse du propulseur ; Fn = U/√(g·Lpp), nombre de Froude de la vitesse du navire rapportée à Lpp (2024 : U ;
2011 : u, en route droite). En Fn = 0 : f_X = 0, f_Y = f_N = 1. f_X, f_Y, f_N sont donnés dans navire.toml par
points (Fn, f_X, f_Y, f_N), interpolés linéairement par morceaux et prolongés par leur dernière valeur au-delà du
dernier point (drapeau hors_domaine). Signes de Pytheas (§ 4.7), ceux des articles (2011, § 3.4 : +31,2 tr/s
donne un effort vers tribord ; Okuda et al. 2019, Conf. Proc. JASNAOE 28:511–516, § 2.1 : Y_BT > 0 vers tribord) :
une poussée vers tribord (T > 0) d'un propulseur sur l'avant (x_B > 0) donne Y_B > 0 et N_B > 0 (l'avant abat sur
tribord).

Effort longitudinal : f_X < 0 est un surcroît de résistance, quel que soit le sens de la poussée (2011, fig. 10 :
−f_x > 0 pour les régimes de roue +31,2 et −31,2 tr/s ; la traînée vient du jet de la roue qui longe la carène,
§ 3.4). D'où X_B = |T|·f_X(Fn)·u/U, égal à |T|·f_X en route droite avant (u = U) ; le facteur u/U (ESTIME) oriente
cette traînée contre le mouvement longitudinal quand le navire cule ou dérive, domaine hors des essais publiés (route
droite en avant) ; X_B = 0 à U = 0, où f_X = 0.

Ordre et montée en régime (contrat 0.5.0, § 2.2) : ordre « propulseur_<nom> » sans dimension, de −1 à +1, fraction
du régime maximal de la roue (> 0 pousse l'étrave sur tribord) ; à défaut, l'ordre commun « propulseur » (0.6.0 :
plusieurs propulseurs, ordre de tous à la fois, développé par le serveur), sinon 0. Actionneur « propulseur_<nom> »
(même nom) : la fraction réelle ν du régime, intégrée par le RK4 (§ 4.5), qui rejoint l'ordre borné à [−1, 1] :
    ν̇ = sat_{1/t_m}((ν_c − ν)/τ),  τ = Δ·t_m
t_m (temps_montee_s) : durée de la rampe de 0 à 100 % du régime à vitesse constante, au sens de la rampe
d'accélération d'un variateur de fréquence, c'est-à-dire l'inverse de la pente : vitesse constante 1/t_m tant que
|ν_c − ν| > Δ, puis zone linéaire étroite de largeur Δ (zone_lineaire, fraction du régime) où le régime rejoint
l'ordre exponentiellement avec la constante de temps τ : loi continue et lipschitzienne, sans dépassement, comme
l'appareil à gouverner (`safrans.py`). Ce raccord arrondit la fin de la rampe : de l'arrêt à l'ordre +1, avec
Δ = 5 %, 95 % du régime à 0,95·t_m, 98,2 % à t_m (1 − Δ/e) et 99,9 % à 1,15·t_m (0,95 + Δ·ln(Δ/0,001)).
Poussée : T = T_max·ν·|ν| (poussée d'une hélice à point fixe ∝ n², K_T constant à J = 0) ; T_max = poussee_max_N,
effort latéral navire stoppé à plein régime.

Interaction avec la coque (§ 5.6) : contenue dans f_X, f_Y, f_N, mesurés sur la maquette avec coque (2011). Vitesses
relatives à l'eau (ctx["nu_r"], § 5.2) : le courant agit par Fn. Ni gîte, ni petits fonds (Okuda et al. 2024,
tableau 6, pour plus tard), ni interaction entre propulseurs.

Clés de chaque [[propulseurs]] de navire.toml (vérifiées aussi par `pytheas.commun.bibliotheque`) : nom, x_prime,
D_B (m, pour mémoire : non utilisé par ce modèle), poussee_max_N, temps_montee_s, Fn, f_X, f_Y, f_N (tableaux de
même longueur, Fn ≥ 0 strictement croissant) ; zone_lineaire (facultative, ZONE_LINEAIRE par défaut).

Publie ctx["propulseurs"] : liste indexée comme [[propulseurs]], avec ordre (borné), reel (ν), T (N), X, Y, N
(N, N·m), Fn, f_X, f_Y, f_N, hors_domaine (Fn au-delà du dernier point des courbes, ou navire culant).
"""

from __future__ import annotations

import bisect
import math
import re
from dataclasses import dataclass

import numpy as np

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

# Accélération de la pesanteur normale (CGPM 1901), pour le nombre de Froude.
G_PESANTEUR = 9.80665  # m/s²

PREFIXE = "propulseur_"
COMMANDE_COMMUNE = "propulseur"   # 0.6.0 : ordre de tous les propulseurs, développé par le serveur
ORDRE_MAX = 1.0          # ordre et régime réel bornés à ±100 % du régime maximal (contrat 0.5.0, § 2.2)
MOTIF_NOM = re.compile(r"[a-z_][a-z0-9_]*")

# ESTIME : largeur de la zone linéaire de la montée en régime, en fraction du régime maximal. Aucune valeur publiée
# (seul le temps de montée l'est sur un navire réel). Assez étroite pour que le régime monte à vitesse constante sur
# 95 % de la course ; τ = Δ·t_m = 0,25 s pour le ferry réel (t_m = 5 s). Le prédicteur de manœuvre intègre au pas
# de 0,5 s (`pytheas.serveur.predicteur`) : le RK4 n'y suit la zone linéaire que si h/τ ≤ 2,5 (2,0 ici), soit
# τ ≥ 0,2 s et, avec ce Δ, t_m ≥ 4 s. Un navire joué au temps de montée plus court doit élargir zone_lineaire
# (Δ ≥ 0,2 s / t_m) : sinon le serveur le refuse au démarrage (`predicteur.verifier_stabilite`). Les maquettes,
# jamais jouées, ne sont intégrées qu'au pas de 20 ms (ferry au 1/33,333 : t_m = 0,866 s, τ = 0,043 s).
ZONE_LINEAIRE = 0.05


@dataclass(frozen=True)
class ParametresPropulseur:
    """Un propulseur latéral, en SI (position en m dans le repère O)."""

    nom: str
    x_prime: float           # x_B/Lpp, > 0 vers l'avant
    x_B: float               # m
    D_B: float               # m (pour mémoire)
    poussee_max: float       # T_max (N)
    temps_montee: float      # t_m (s), rampe de 0 à 100 % du régime (pente 1/t_m ; voir l'en-tête)
    tau: float               # constante de temps de la zone linéaire (s)
    Fn: tuple[float, ...]
    f_X: tuple[float, ...]
    f_Y: tuple[float, ...]
    f_N: tuple[float, ...]

    @classmethod
    def depuis_toml(cls, section: dict, Lpp: float) -> ParametresPropulseur:
        nom = section.get("nom")
        if not (isinstance(nom, str) and MOTIF_NOM.fullmatch(nom)):
            raise ValueError(f"[[propulseurs]] nom = {nom!r} : minuscules sans accent, chiffres et « _ » "
                             "attendus (pas de chiffre en tête)")
        manquantes = [cle for cle in ("x_prime", "D_B", "poussee_max_N", "temps_montee_s", "Fn", "f_X", "f_Y",
                                      "f_N") if cle not in section]
        if manquantes:
            raise ValueError(f"[[propulseurs]] {nom} : il manque {manquantes}")
        courbes = {cle: tuple(float(v) for v in section[cle]) for cle in ("Fn", "f_X", "f_Y", "f_N")}
        longueurs = {len(v) for v in courbes.values()}
        Fn = courbes["Fn"]
        if len(longueurs) != 1 or len(Fn) < 2:
            raise ValueError(f"[[propulseurs]] {nom} : courbes Fn, f_X, f_Y, f_N de même longueur (≥ 2) attendues")
        if not all(math.isfinite(v) for valeurs in courbes.values() for v in valeurs):
            raise ValueError(f"[[propulseurs]] {nom} : valeurs non finies dans les courbes")
        if Fn[0] < 0.0 or any(b <= a for a, b in zip(Fn, Fn[1:])):
            raise ValueError(f"[[propulseurs]] {nom} : Fn ≥ 0 strictement croissant attendu ({Fn})")
        x_prime, D_B = float(section["x_prime"]), float(section["D_B"])
        poussee, montee = float(section["poussee_max_N"]), float(section["temps_montee_s"])
        zone = float(section.get("zone_lineaire", ZONE_LINEAIRE))
        if not (poussee > 0.0 and montee > 0.0 and D_B > 0.0 and 0.0 < zone <= 1.0 and -1.0 <= x_prime <= 1.0):
            raise ValueError(f"[[propulseurs]] {nom} : poussee_max_N, temps_montee_s, D_B > 0, zone_lineaire dans "
                             "]0, 1] et x_prime dans [−1, 1] attendus")
        return cls(nom=nom, x_prime=x_prime, x_B=x_prime * Lpp, D_B=D_B, poussee_max=poussee,
                   temps_montee=montee, tau=zone * montee, **courbes)

    @property
    def variable(self) -> str:
        """Nom de l'ordre et de l'actionneur : « propulseur_<nom> »."""
        return PREFIXE + self.nom


def interpoler(abscisses: tuple[float, ...], valeurs: tuple[float, ...], x: float) -> float:
    """Interpolation linéaire par morceaux, prolongée par la valeur extrême hors de [abscisses[0], abscisses[-1]]."""
    if x <= abscisses[0]:
        return valeurs[0]
    if x >= abscisses[-1]:
        return valeurs[-1]
    i = bisect.bisect_right(abscisses, x)
    x0, x1 = abscisses[i - 1], abscisses[i]
    return valeurs[i - 1] + (valeurs[i] - valeurs[i - 1]) * (x - x0) / (x1 - x0)


def borner(ordre: float) -> float:
    return min(max(ordre, -ORDRE_MAX), ORDRE_MAX)


def ordre_propulseur(cmd: Commandes, p: ParametresPropulseur) -> float:
    """Ordre du propulseur (non borné) : « propulseur_<nom> », à défaut « propulseur » (0.6.0 : ordre commun, que le
    serveur développe dès la réception ; il n'arrive ici que d'ordres donnés au modèle sans le serveur), sinon 0."""
    return float(cmd.valeur(p.variable, cmd.valeur(COMMANDE_COMMUNE)))


def vitesse_regime(p: ParametresPropulseur, ordre: float, reel: float) -> float:
    """ν̇ : saturation de vitesse 1/t_m et zone linéaire étroite (voir l'en-tête)."""
    vitesse_max = 1.0 / p.temps_montee
    return min(max((borner(ordre) - reel) / p.tau, -vitesse_max), vitesse_max)


class PropulseursLateraux(ModuleBase):
    """Propulseurs tunnel ; actionneurs « propulseur_<nom> », publie ctx["propulseurs"]."""

    nom = "propulseurs_lateraux"
    a_des_discrets = False

    def __init__(self, propulseurs: tuple[ParametresPropulseur, ...], Lpp: float) -> None:
        noms = [p.nom for p in propulseurs]
        if len(set(noms)) != len(noms):
            raise ValueError(f"[[propulseurs]] : noms en double {noms}")
        self.propulseurs = propulseurs
        self.Lpp = Lpp
        self.racine_gL = math.sqrt(G_PESANTEUR * Lpp)
        self.variables = tuple(p.variable for p in propulseurs)

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        actionneurs = ctx["actionneurs"]
        return np.array([vitesse_regime(p, ordre_propulseur(cmd, p), actionneurs[p.variable])
                         for p in self.propulseurs])

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        actionneurs = ctx["actionneurs"]
        nu_r = ctx["nu_r"]
        u, v = float(nu_r[0]), float(nu_r[1])
        U = math.hypot(u, v)
        Fn = U / self.racine_gL
        cos_derive = u / U if U > 0.0 else 0.0
        publication = []
        X = Y = N = 0.0
        for p in self.propulseurs:
            reel = actionneurs[p.variable]
            T = p.poussee_max * reel * abs(reel)
            f_X = interpoler(p.Fn, p.f_X, Fn)
            f_Y = interpoler(p.Fn, p.f_Y, Fn)
            f_N = interpoler(p.Fn, p.f_N, Fn)
            X_B = abs(T) * f_X * cos_derive
            Y_B = T * f_Y
            N_B = p.x_B * T * f_N
            X += X_B
            Y += Y_B
            N += N_B
            publication.append({
                "ordre": borner(ordre_propulseur(cmd, p)), "reel": reel, "T": T, "X": X_B, "Y": Y_B, "N": N_B,
                "Fn": Fn, "f_X": f_X, "f_Y": f_Y, "f_N": f_N, "hors_domaine": Fn > p.Fn[-1] or u < 0.0,
            })
        ctx["propulseurs"] = publication
        return Efforts(X=X, Y=Y, N=N)


def creer(donnees: dict) -> PropulseursLateraux | None:
    """Module des propulseurs latéraux, ou None si navire.toml n'a pas de [[propulseurs]]."""
    sections = donnees.get("propulseurs")
    if not sections:
        return None
    Lpp = float(donnees["dimensions"]["Lpp"])
    return PropulseursLateraux(tuple(ParametresPropulseur.depuis_toml(s, Lpp) for s in sections), Lpp)
