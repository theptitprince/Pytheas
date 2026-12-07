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

Ordre et montée en régime (§ 5.6) : ordre « propulseur_<nom> » sans dimension, de −1 à +1, fraction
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
D_B (m, pour mémoire : non utilisé par ce modèle), poussee_max_N, temps_montee_s ; Fn, f_X, f_Y, f_N (tableaux de
même longueur, Fn ≥ 0 strictement croissant ; facultatifs, tous les quatre ou aucun : à défaut, COURBES_DEFAUT, les
courbes du ferry de 155 m, § 5.6) ; zone_lineaire (facultative, ZONE_LINEAIRE par défaut).

Alimentation (0.15.1, observation ETDEL : « les propulseurs ne peuvent pas fonctionner si on n'est pas en mode
manœuvre (production d'électricité en mode manœuvre) ») : avec [machine] propulseurs_mode_requis (navire.toml,
section de la machine du jeu, [machine.dynamique] ; l'un des modes de la machine, « manoeuvre » ou « combine »), les
propulseurs n'ont de puissance que si une ligne au moins d'une machine à modes est dans ce mode (mode publié par le
module machine, qui le précède dans le registre : ctx["machine"]["lignes"][i]["mode"]) ; sinon leur ordre effectif
est nul : le régime réel ν redescend vers 0 avec sa montée habituelle (temps_montee_s), l'ordre reste enregistré
(publié tel quel) et reprend son effet au retour dans le mode requis. Fonction pure des ordres en cours (le mode est
un ordre, comme pour la machine) : aucun état de plus, rien de changé pour un navire sans cette clé, pour une machine
sans modes (machine à régime imposé du banc J1 : rien n'est publié), ni au mode requis. Le rejeu d'une session
antérieure à la 0.15.1 lève la règle (`ignorer_mode_requis`), absente quand elle a été jouée.

Publie ctx["propulseurs"] : liste indexée comme [[propulseurs]], avec ordre (borné, l'ordre en cours même sans
puissance), reel (ν), T (N), X, Y, N (N, N·m), Fn, f_X, f_Y, f_N, hors_domaine (Fn au-delà du dernier point des
courbes, ou navire culant), alimente (0.15.1 : faux quand le mode requis n'est pas en vigueur).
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
ORDRE_MAX = 1.0          # ordre et régime réel bornés à ±100 % du régime maximal (§ 5.6)
MOTIF_NOM = re.compile(r"[a-z_][a-z0-9_]*")

# ESTIME : largeur de la zone linéaire de la montée en régime, en fraction du régime maximal. Aucune valeur publiée
# (seul le temps de montée l'est sur un navire réel). Assez étroite pour que le régime monte à vitesse constante sur
# 95 % de la course ; τ = Δ·t_m = 0,25 s pour le ferry réel (t_m = 5 s), 0,043 s pour sa maquette au 1/33,333
# (t_m = 0,866 s), au pas d'intégration de 20 ms.
ZONE_LINEAIRE = 0.05
# Réduction des efforts avec la vitesse d'un propulseur dont la fiche ne donne pas ses courbes (§ 5.6) : ferry de 155 m
# de Yasukawa et al. (2011, en-tête), Fig. 10 et texte § 3.4, transposé à Fn égal (ESTIME). Écrit dans le texte :
# f_y = 0,25 et f_n = 0,55 à Fn = 0,1 ; −f_x ≈ 1,0 à Fn = 0,2 ; en Fn = 0, f_X = 0 et f_Y = f_N = 1 (éq. 19). ESTIME :
# f_X(0,1) = −0,5, interpolé entre Fn = 0 et 0,2 (la Fig. 10 montre −f_x ≈ 0,5) ; f_Y et f_N tenus de Fn = 0,1 à 0,2
# (texte : « f_n reste à 0,5 ou plus » ; Fig. 10 : f_y entre 0,1 et 0,3). Lecture détaillée : fiche ferry_hiroshima.
CLES_COURBES = ("Fn", "f_X", "f_Y", "f_N")
COURBES_DEFAUT = {"Fn": (0.0, 0.1, 0.2), "f_X": (0.0, -0.5, -1.0), "f_Y": (1.0, 0.25, 0.25), "f_N": (1.0, 0.55, 0.55)}
# 0.15.1 : clé de la section [machine] du jeu ([machine.dynamique] de navire.toml) : mode sans lequel les propulseurs
# n'ont pas de puissance (voir l'en-tête) ; modes de la machine à pas variable (`machine.MODE_COMBINE`, MODE_MANOEUVRE).
CLE_MODE_REQUIS = "propulseurs_mode_requis"
MODES_REQUIS = ("combine", "manoeuvre")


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
        # Courbes : les quatre ou aucune (une courbe de la fiche ne se mêle pas à celles d'un autre navire).
        attendues = ("x_prime", "D_B", "poussee_max_N", "temps_montee_s") + (
            CLES_COURBES if any(cle in section for cle in CLES_COURBES) else ())
        manquantes = [cle for cle in attendues if cle not in section]
        if manquantes:
            raise ValueError(f"[[propulseurs]] {nom} : il manque {manquantes}")
        courbes = {cle: tuple(float(v) for v in section.get(cle, COURBES_DEFAUT[cle])) for cle in CLES_COURBES}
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

    def __init__(self, propulseurs: tuple[ParametresPropulseur, ...], Lpp: float,
                 mode_requis: str | None = None) -> None:
        noms = [p.nom for p in propulseurs]
        if len(set(noms)) != len(noms):
            raise ValueError(f"[[propulseurs]] : noms en double {noms}")
        if mode_requis is not None and mode_requis not in MODES_REQUIS:
            raise ValueError(f"[machine] {CLE_MODE_REQUIS} = {mode_requis!r} : l'un de {MODES_REQUIS} attendu")
        self.propulseurs = propulseurs
        self.Lpp = Lpp
        self.racine_gL = math.sqrt(G_PESANTEUR * Lpp)
        self.variables = tuple(p.variable for p in propulseurs)
        # 0.15.1 : mode de la machine sans lequel les propulseurs n'ont pas de puissance (None : toujours alimentés).
        self.mode_requis = mode_requis

    def alimentes(self, ctx: Contexte) -> bool:
        """Vrai si les propulseurs ont leur puissance (0.15.1, voir l'en-tête) : pas de mode requis, machine sans modes
        publiés, ou une ligne au moins dans le mode requis (§ 5.6)."""
        if self.mode_requis is None:
            return True
        machine = ctx.get("machine")
        lignes = machine.get("lignes") if isinstance(machine, dict) else None
        modes = [ligne["mode"] for ligne in lignes or () if isinstance(ligne, dict) and "mode" in ligne]
        return not modes or self.mode_requis in modes

    def derivees(self, etat: EtatNavire, cmd: Commandes, ctx: Contexte) -> np.ndarray:
        actionneurs = ctx["actionneurs"]
        alimentes = self.alimentes(ctx)
        return np.array([vitesse_regime(p, ordre_propulseur(cmd, p) if alimentes else 0.0, actionneurs[p.variable])
                         for p in self.propulseurs])

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        actionneurs = ctx["actionneurs"]
        nu_r = ctx["nu_r"]
        u, v = float(nu_r[0]), float(nu_r[1])
        U = math.hypot(u, v)
        Fn = U / self.racine_gL
        cos_derive = u / U if U > 0.0 else 0.0
        alimentes = self.alimentes(ctx)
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
                "alimente": alimentes,
            })
        ctx["propulseurs"] = publication
        return Efforts(X=X, Y=Y, N=N)


def creer(donnees: dict) -> PropulseursLateraux | None:
    """Module des propulseurs latéraux, ou None si navire.toml n'a pas de [[propulseurs]] ; 0.15.1 : mode requis lu
    dans la section [machine] des données (celle du jeu, [machine.dynamique], après `machine.avec_machine_dynamique` ;
    la machine à régime imposé du banc J1 n'en a pas)."""
    sections = donnees.get("propulseurs")
    if not sections:
        return None
    Lpp = float(donnees["dimensions"]["Lpp"])
    machine = donnees.get("machine")
    mode_requis = machine.get(CLE_MODE_REQUIS) if isinstance(machine, dict) else None
    return PropulseursLateraux(tuple(ParametresPropulseur.depuis_toml(s, Lpp) for s in sections), Lpp, mode_requis)


def ignorer_mode_requis(modele) -> None:
    """Rejeu d'une session enregistrée avant la 0.15.1 (`pytheas.outils.rejouer`) : propulseurs du modèle alimentés en
    tout mode, comme quand elle a été jouée. Réglage de configuration du module, posé avant le premier pas."""
    for module in getattr(modele, "modules", ()):
        if isinstance(module, PropulseursLateraux):
            module.mode_requis = None
