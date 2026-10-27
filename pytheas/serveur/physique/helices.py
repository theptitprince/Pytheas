# ETDEL © 2026 — module hélices : hélices à pas fixe (FPP), sillage en giration, poussée, effort X_P (MMG)
"""Hélices à pas fixe, modèle MMG (§ 5.4), une ou plusieurs lignes d'arbres.

Source : Yasukawa H., Yoshimura Y. (2015). Introduction of MMG standard method for ship maneuvering
predictions. J Mar Sci Technol 20:37–52, § 2.4, éq. (8) à (11), (15) et (16) ; paramètres KVLCC2 en
section 5.1 et tableau 3 (annexe A du cahier des charges).

Notations de l'article (origine au milieu du navire, x avant, y tribord, z bas, comme au § 4.7) :
    β    = tan⁻¹(−v_m/u)                 angle de dérive au milieu ; U = √(u² + v_m²) ; r′ = r·Lpp/U
    β_P  = β − x′_P·r′                   (15) angle d'incidence géométrique à l'hélice
    (1 − w_P)/(1 − w_P0) = 1 + [1 − exp(−C_1·|β_P|)]·(C_2 − 1)      (16), C_2 selon le signe de β_P
    J_P  = u·(1 − w_P)/(n_P·D_P)         (11)
    K_T  = k_0 + k_1·J_P + k_2·J_P²      (10)
    T    = ρ·n_P²·D_P⁴·K_T(J_P)          (9)
    X_P  = (1 − t_P)·T                   (8)
Les vitesses sont relatives à l'eau (ctx["nu_r"], § 5.2). Une hélice hors de l'axe (y_P ≠ 0, lignes d'arbres
multiples, § 5.4) donne en plus N_P = −y_P·X_P (moment de la poussée en O) ; nul pour le KVLCC2 (y_P = 0). Pour deux
hélices symétriques (y_P = ±y, indice 1 à tribord, 2 à bâbord), la somme redonne N_P = (1 − t_P)·(T_2 − T_1)·y_P,
éq. (11) d'Okuda et al. (2021) ci-dessous.

Lignes d'arbres multiples (0.5.0, navire bi-hélice) : chaque [[helices]] de navire.toml est une hélice
indépendante, avec ses propres K_T, t_P, sillage, position et régime (ctx["n_P"][i], module machine). Clés propres
au modèle de sillage, au choix de chaque [[helices]] :

- `sillage = "mmg_standard"` (défaut ; KVLCC2) : éq. (16) ci-dessus, clés w_P0, C_1, C_2_beta_P_positif,
  C_2_beta_P_negatif.
- `sillage = "gaussien"` (ferry bi-hélice d'Hiroshima, jeu de coefficients B) : Okuda R., Yasukawa H., Sano M.,
  Hirata N., Furukawa Y., Matsuda A. (2021). Shallow Water Maneuvering Simulation of a Twin-Screw Ship by the
  MMG-Based Equivalent Single Rudder Model. Conf. Proc. JASNAOE 32:479–484, doi:10.14856/conf.32.0_479, éq. (15) :
      w_P = w_Pmin + (w_Pmax − w_Pmin)·exp{C_0·(β_P − β_Pmax)²}
  clés w_P_max, beta_P_max (rad, signé : l'angle β_P où le sillage de CETTE hélice est maximal), C_0 (< 0),
  w_P_min (facultative, 0 par défaut). L'éq. (15) de 2021 n'a pas de w_Pmin (jeu B) ; la forme avec w_Pmin est
  celle d'Okuda et al. (2019, Conf. Proc. JASNAOE 29:477–482, doi:10.14856/conf.29.0_477, éq. 15, jeu A). L'article
  de 2021 imprime la même expression (β_P − β_Pmax)² pour les deux bords : celle de l'hélice tribord (indice 1) ; le
  bord bâbord est déclaré dans navire.toml avec β_Pmax de signe opposé (complété par symétrie, ESTIME, voir le
  navire.toml du ferry). À U = 0 avec r ≠ 0, |β_P| → ∞ et w_P → w_Pmin, limite prise sans division par zéro.

Vitesse axiale locale (clé `vitesse_axiale_locale = true`, défaut false) : Okuda et al. (2021), éq. (14),
J_Pi = (u − y_Pi·r)·(1 − w_Pi)/(n_P·D_P) : la vitesse d'avance de chaque hélice tient compte du lacet (l'hélice
extérieure avance plus vite en giration). u_P = (u − y_P·r)·(1 − w_P) est alors la vitesse publiée et lue par le
safran. Sans la clé (KVLCC2, y_P = 0 de toute façon), u_P = u·(1 − w_P) comme dans l'article de 2015.

Nom (clé `nom`, chaîne de lettres minuscules et « _ ») : obligatoire sur toutes les hélices dès qu'il y en a plus
d'une, unique ; il donne l'ordre regime_<nom> (module machine). Le KVLCC2 n'en a pas.

Domaine : premier quadrant seulement (n_P > 0, marche avant ; u_P ≥ 0, hélice avançant).
La poussée est écrite sous la forme développée T = ρ·D_P²·[k_0·(n_P·D_P)² + k_1·(n_P·D_P)·u_P + k_2·u_P²],
identique à (9)–(11) pour n_P > 0 et définie aussi en n_P = 0 (pas de division par n_P).
Hors domaine (en attendant les 4 quadrants de J4), la même loi est évaluée sur n_P⁺ = max(n_P, 0) et
u_P⁺ = max(u_P, 0) : effort continu en (n_P, u), borné, jamais NaN, mais NON REPRÉSENTATIF de la physique
(en n_P ≤ 0 à l'avant, il reste la traînée −ρ·|k_2|·D_P²·u_P² extrapolée du polynôme ; en marche arrière
du navire, la poussée au point fixe). Le drapeau ctx["helices"][i]["hors_domaine"] le signale.

Publie ctx["helices"] : une entrée par hélice (indexée comme [[helices]]) avec n_P, J_P, K_T, w_P, T, u_P,
X_P, beta_P, hors_domaine. Lorsque n_P⁺ = 0, J_P et K_T n'ont pas de valeur finie : J_P = +∞ et K_T est sa
limite (signe de k_2 × ∞) si u_P⁺ > 0, sinon J_P = 0 et K_T = k_0. Le safran ne s'en sert donc pas
directement : il utilise T, identiquement égal à ρ·n_P²·D_P⁴·K_T.

Hélices à pas variable (`type = "CPP"`, 0.6.0, contrat de l'étape « ferry E-Flexer » § 2.1) — classe HelicesCPP ;
toutes les hélices d'un navire sont du même type. La ligne d'arbres tourne à régime constant (module machine,
`regime_constant_pas_variable`) et le pas est commandé. Clés propres : D_P, Z, AE_A0 (A_E/A_0), P_D_max (pas maximal
en avant, rapport pas/diamètre), regime_tr_min (régime constant de la ligne embrayée), vitesse_pas_P_D_s (vitesse de
variation du pas, P/D par seconde) et zone_lineaire_pas (facultative), lues par le module machine ; eta_R
(facultative, rendement relatif d'adaptation, 1 par défaut) ; sillage, succion et position comme une hélice FPP (pas de
k_0, k_1, k_2). Le pas réel (fraction de P_D_max) est l'actionneur « pas_<nom> » du module machine, publié dans
ctx["pas"] ; la ligne débrayée en drapeau (ctx["drapeaux"]) ne tourne pas (ctx["n_P"] = 0).

    T = ρ·n²·D⁴·K_T(J, P/D) ;  Q = ρ·n²·D⁵·K_Q(J, P/D)/η_R ;  puissance = 2π·n·Q ;  X_P = (1 − t_P)·T
    J = u_P⁺/(n·D),  u_P comme pour une hélice FPP (sillage, vitesse axiale locale)

K_T et K_Q (CourbesCPP) :
- P/D de 0,6 à P_D_max (≤ 1,4) : série B de Wageningen (`wageningen_b`, Oosterveld & van Oossanen 1975), en eau
  libre ; une hélice à pas variable réglée hors de son pas de projet n'est pas exactement une hélice de la série au
  même pas (Smogeli 2006, remarque 2.3) : ESTIME, faute de série à pas variable ouverte (fiche § 4.2).
- Petits pas, de 0 à 0,6 (ESTIME, méthode) : interpolation linéaire en P/D entre la série B à P/D = 0,6 et la courbe
  à pas nul, définie par
      K_T(J, 0) = K_T,B(J, 0,6) − K_T,B(0, 0,6)
      K_Q(J, 0) = K_Q,B(J, 0,6) − K_Q,B(0, 0,6) + K_Q0
  soit K_T(J, P/D) = K_T,B(J, 0,6) − (1 − P/D/0,6)·K_T,B(0, 0,6), et de même pour K_Q avec K_Q,B(0, 0,6) − K_Q0.
  Au point fixe (J = 0), le pas nul ne donne aucune poussée (c'est la définition du « pas nul » du transmetteur :
  Stop = poussée nulle) et seule la traînée des pales, tangentielle, demande un couple K_Q0 ; K_Q0 = 10 % de
  K_Q,B(0, 1,2), hypothèse de Smogeli (2006, § 8.1.2) pour une B4-70 (« a propeller power consumption of 10 % of the
  value at about P/D = 1.2 »). En route (J > 0), la courbe à pas nul garde la pente en J de la série à P/D = 0,6 :
  la pale à incidence négative freine (K_T < 0) et l'eau entraîne l'hélice (K_Q diminue, jusqu'à devenir négatif),
  comme une hélice réglée au pas nul en route. K_T et K_Q croissent avec le pas à J fixé et sont continus en
  P/D = 0,6. Écart au contrat : une courbe à pas nul « traînée seulement » à J > 0 (sans la portance négative)
  donnerait une poussée qui DIMINUE quand le pas augmente de 0 à 0,6 en route (la série B est déjà en poussée
  négative à P/D = 0,6 au-delà de J = 0,66) : rejetée.
- J : premier quadrant ; J borné à J_MAX_SERIE (1,00 : K_T et K_Q de la série croissent avec le pas jusqu'à
  J = 1,05 pour l'hélice du ferry E-Flexer, contrôle de wageningen_b), drapeau hors_domaine au-delà (J = 1 : 29 nœuds
  pour cette hélice à son régime constant) ; u_P < 0 (navire culant) : u_P⁺ = 0, drapeau hors_domaine. Pas inversé,
  quatre quadrants : J4.
- Hélice en drapeau (ligne débrayée) : K_T = K_Q = 0, n = 0, traînée négligée (fiche § 4.2, ESTIME : cela
  avantage un peu la vitesse sur une seule ligne).

Limiteur de charge (`machine.pas_limite_charge`, ESTIME, méthode) : le pas effectif est réduit pour que la
puissance absorbée 2π·n·Q ne dépasse pas la puissance maximale de la ligne (ctx["puissance_max"], [machine]
puissance_max_kW). Au coefficient d'avance J du moment, K_Q croît avec le pas : le plus grand pas admissible
`pas_limite` (fraction) est la racine de K_Q(J, pas) = K_Q,max, avec K_Q,max = P_max·η_R/(2π·ρ·n³·D⁵), cherchée
par dichotomie sur [0, max(pas réel, pas ordonné)] seulement quand ce pas surcharge la machine. Pas effectif =
min(pas réel, pas_limite) : la puissance n'excède jamais P_max ; le module machine ramène aussi le pas réel vers
min(ordre, pas_limite) (servomoteur de pas), de sorte que pas réel et pas effectif ne diffèrent que le temps de ce
retour. Publié : limite_charge = vrai quand le pas effectif ou l'ordre sont rognés.

Publie ctx["helices"] pour un navire CPP : n_P, J_P, K_T, K_Q, w_P, T, Q (N·m, sur l'arbre : K_Q/η_R),
puissance (W), u_P, X_P, beta_P, P_D (pas effectif, rapport pas/diamètre), pas (pas effectif, fraction de
P_D_max), pas_limite (fraction), limite_charge, drapeau, hors_domaine.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase
from pytheas.serveur.physique import wageningen_b
from pytheas.serveur.physique.machine import ordre_pas, pas_limite_charge

TYPES_PRIS_EN_CHARGE = ("FPP",)
TYPE_CPP = "CPP"
# Petits pas (ESTIME, voir l'en-tête) : couple à pas nul au point fixe, fraction du couple au point fixe à P/D = 1,2
# (Smogeli 2006, § 8.1.2).
FRACTION_COUPLE_PAS_NUL = 0.10
P_D_REFERENCE_COUPLE_PAS_NUL = 1.2
# Borne du coefficient d'avance pour la série B (voir l'en-tête).
J_MAX_SERIE = 1.00
SILLAGE_MMG = "mmg_standard"
SILLAGE_GAUSSIEN = "gaussien"
SILLAGES = (SILLAGE_MMG, SILLAGE_GAUSSIEN)
CLES_SILLAGE = {
    SILLAGE_MMG: ("w_P0", "C_1", "C_2_beta_P_positif", "C_2_beta_P_negatif"),
    SILLAGE_GAUSSIEN: ("w_P_max", "beta_P_max", "C_0"),
}
# Nom d'une ligne d'arbres (ou d'un safran) : il entre dans le nom des ordres regime_<nom>, pas_<nom>, barre_<nom>…
# (contrat 0.5.0, § 2.1 ; chiffres admis hors de la tête en 0.6.0, comme pytheas.commun.bibliotheque).
MOTIF_NOM = re.compile(r"[a-z_][a-z0-9_]*")


@dataclass(frozen=True)
class ParametresHelice:
    """Paramètres d'une hélice FPP, en SI (positions en m dans le repère O)."""

    D_P: float          # diamètre (m)
    x_P: float          # position longitudinale (m) = x′_P·Lpp
    x_P_prime: float    # position longitudinale sans dimension (β_P, éq. 15)
    y_P: float          # position transversale (m), > 0 à tribord
    t_P: float          # coefficient de succion
    w_P0: float         # sillage effectif en route droite (modèle gaussien : w_P(β_P = 0), pour information)
    k_0: float          # K_T(J) = k_0 + k_1·J + k_2·J²
    k_1: float
    k_2: float
    C_1: float = math.nan          # correction de sillage en giration (éq. 16, modèle MMG standard)
    C_2_positif: float = math.nan  # C_2 pour β_P > 0
    C_2_negatif: float = math.nan  # C_2 pour β_P < 0
    nom: str | None = None         # ligne d'arbres (ordre regime_<nom>), None pour une hélice sans nom
    sillage: str = SILLAGE_MMG
    w_P_max: float = math.nan      # modèle gaussien (Okuda et al. 2021, éq. 15)
    w_P_min: float = 0.0
    beta_P_max: float = math.nan   # rad, signé
    C_0: float = math.nan
    vitesse_axiale_locale: bool = False   # u_P = (u − y_P·r)·(1 − w_P) (Okuda et al. 2021, éq. 14)

    @classmethod
    def depuis_toml(cls, section: dict, Lpp: float) -> ParametresHelice:
        type_helice = section.get("type")
        if type_helice not in TYPES_PRIS_EN_CHARGE:
            raise ValueError(f"[[helices]] type « {type_helice} » non pris en charge en J1 "
                             f"(attendu : {TYPES_PRIS_EN_CHARGE})")
        return cls(k_0=float(section["k_0"]), k_1=float(section["k_1"]), k_2=float(section["k_2"]),
                   **_geometrie_et_sillage(section, Lpp))

    def K_T(self, J_P: float) -> float:
        """K_T(J_P) = k_0 + k_1·J_P + k_2·J_P² (éq. 10)."""
        return self.k_0 + (self.k_1 + self.k_2 * J_P) * J_P


def _geometrie_et_sillage(section: dict, Lpp: float) -> dict:
    """Clés communes aux hélices FPP et CPP : nom, diamètre, position, succion, modèle de sillage (champs de
    ParametresHelice hors k_0, k_1, k_2), sous forme d'arguments nommés."""
    nom = section.get("nom")
    if nom is not None and not (isinstance(nom, str) and MOTIF_NOM.fullmatch(nom)):
        raise ValueError(f"[[helices]] nom = {nom!r} : minuscules sans accent, chiffres et « _ » "
                         "attendus (pas de chiffre en tête)")
    sillage = section.get("sillage", SILLAGE_MMG)
    if sillage not in SILLAGES:
        raise ValueError(f"[[helices]] sillage = « {sillage} » inconnu (attendu : {SILLAGES})")
    interdites = (CLES_SILLAGE[SILLAGE_GAUSSIEN] + ("w_P_min",) if sillage == SILLAGE_MMG
                  else CLES_SILLAGE[SILLAGE_MMG])
    melangees = [cle for cle in interdites if cle in section]
    if melangees:
        raise ValueError(f"[[helices]] sillage « {sillage} » : clés d'un autre modèle de sillage {melangees}")
    manquantes = [cle for cle in CLES_SILLAGE[sillage] if cle not in section]
    if manquantes:
        raise ValueError(f"[[helices]] sillage « {sillage} » : il manque {manquantes}")
    locale = section.get("vitesse_axiale_locale", False)
    if not isinstance(locale, bool):
        raise ValueError(f"[[helices]] vitesse_axiale_locale = {locale!r} : true ou false attendu")
    communs = dict(
        D_P=float(section["D_P"]),
        x_P=float(section["x_P_prime"]) * Lpp,
        x_P_prime=float(section["x_P_prime"]),
        y_P=float(section["y_P"]),
        t_P=float(section["t_P"]),
        nom=nom,
        sillage=sillage,
        vitesse_axiale_locale=locale,
    )
    if sillage == SILLAGE_MMG:
        return dict(
            w_P0=float(section["w_P0"]),
            C_1=float(section["C_1"]),
            C_2_positif=float(section["C_2_beta_P_positif"]),
            C_2_negatif=float(section["C_2_beta_P_negatif"]),
            **communs,
        )
    w_P_max, w_P_min = float(section["w_P_max"]), float(section.get("w_P_min", 0.0))
    beta_P_max, C_0 = float(section["beta_P_max"]), float(section["C_0"])
    if not (0.0 <= w_P_min <= w_P_max < 1.0):
        raise ValueError(f"[[helices]] sillage gaussien : 0 ≤ w_P_min ≤ w_P_max < 1 attendu "
                         f"(lus {w_P_min}, {w_P_max})")
    if not (C_0 < 0.0 and math.isfinite(beta_P_max)):
        raise ValueError(f"[[helices]] sillage gaussien : C_0 < 0 et beta_P_max fini attendus (lus {C_0}, "
                         f"{beta_P_max})")
    return dict(
        w_P0=w_P_min + (w_P_max - w_P_min) * math.exp(C_0 * beta_P_max * beta_P_max),
        w_P_max=w_P_max, w_P_min=w_P_min, beta_P_max=beta_P_max, C_0=C_0,
        **communs,
    )


def angle_derive(u: float, v_m: float) -> float:
    """β = tan⁻¹(−v_m/u) (article, § 2.1), étendu par atan2 sur u⁺ = max(u, 0) : borné à ±π/2, nul à l'arrêt."""
    return math.atan2(-v_m, max(u, 0.0))


def angle_helice(p: ParametresHelice, beta: float, U: float, r: float, Lpp: float) -> float:
    """β_P = β − x′_P·r′ (éq. 15), r′ = r·Lpp/U ; ±∞ à U = 0 avec r ≠ 0 (giration sur place), 0 à l'arrêt."""
    numerateur = beta * U - p.x_P_prime * r * Lpp      # β_P·U
    if U > 0.0:
        return numerateur / U
    return math.copysign(math.inf, numerateur) if numerateur != 0.0 else 0.0


def rapport_sillage(p: ParametresHelice, beta: float, U: float, r: float, Lpp: float) -> tuple[float, float]:
    """(1 − w_P)/(1 − w_P0) (éq. 16) et β_P = β − x′_P·r′ (éq. 15), avec r′ = r·Lpp/U.

    À U = 0 avec r ≠ 0, |β_P| → ∞ et le rapport tend vers C_2 (éq. 17) : limite prise sans division par zéro.
    """
    beta_P = angle_helice(p, beta, U, r, Lpp)
    C_2 = p.C_2_positif if beta_P > 0.0 else p.C_2_negatif
    return 1.0 + (1.0 - math.exp(-p.C_1 * abs(beta_P))) * (C_2 - 1.0), beta_P


def sillage_gaussien(p: ParametresHelice, beta_P: float) -> float:
    """w_P = w_Pmin + (w_Pmax − w_Pmin)·exp{C_0·(β_P − β_Pmax)²} (Okuda et al. 2021, éq. 15 ; 2019, éq. 15)."""
    ecart = beta_P - p.beta_P_max
    return p.w_P_min + (p.w_P_max - p.w_P_min) * math.exp(p.C_0 * ecart * ecart)


class HelicesFPP(ModuleBase):
    """Hélices FPP du MMG ; lit ctx["n_P"] (machine), publie ctx["helices"]."""

    nom = "helices"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, helices: tuple[ParametresHelice, ...], Lpp: float) -> None:
        noms = [p.nom for p in helices]
        if len(helices) > 1 and any(nom is None for nom in noms):
            raise ValueError("[[helices]] : chaque ligne d'arbres doit avoir un nom dès qu'il y en a plus d'une")
        if any(nom is not None for nom in noms) and len(set(noms)) != len(noms):
            raise ValueError(f"[[helices]] : noms en double {noms}")
        self.helices = helices
        self.Lpp = Lpp

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        if "n_P" not in ctx:
            raise KeyError("ctx['n_P'] absent : le module machine doit précéder les hélices (registre)")
        regimes = ctx["n_P"]
        nu_r = ctx["nu_r"]
        u, v_m, r = float(nu_r[0]), float(nu_r[1]), float(nu_r[5])
        U = math.hypot(u, v_m)
        beta = angle_derive(u, v_m)
        rho = env.masse_volumique_eau

        publication = []
        X = N = 0.0
        for p, n_P in zip(self.helices, regimes):
            if p.sillage == SILLAGE_MMG:
                rapport, beta_P = rapport_sillage(p, beta, U, r, self.Lpp)
                w_P = 1.0 - (1.0 - p.w_P0) * rapport
            else:
                beta_P = angle_helice(p, beta, U, r, self.Lpp)
                w_P = sillage_gaussien(p, beta_P)
            if p.vitesse_axiale_locale:
                u_P = (u - p.y_P * r) * (1.0 - w_P)                       # Okuda et al. (2021), éq. (14)
            else:
                u_P = u * (1.0 - w_P)
            n_plus, u_plus = max(n_P, 0.0), max(u_P, 0.0)
            nD = n_plus * p.D_P
            # Forme développée de (9)–(11), définie aussi en n_P = 0.
            T = rho * p.D_P**2 * (p.k_0 * nD * nD + p.k_1 * nD * u_plus + p.k_2 * u_plus * u_plus)
            if nD > 0.0:
                J_P = u_plus / nD
                K_T = p.K_T(J_P)
            elif u_plus > 0.0:
                J_P, K_T = math.inf, math.copysign(math.inf, p.k_2)
            else:
                J_P, K_T = 0.0, p.k_0
            X_P = (1.0 - p.t_P) * T
            X += X_P
            N += -p.y_P * X_P
            publication.append({
                "n_P": n_P, "J_P": J_P, "K_T": K_T, "w_P": w_P, "T": T, "u_P": u_P, "X_P": X_P,
                "beta_P": beta_P, "hors_domaine": n_P <= 0.0 or u_P < 0.0,
            })
        ctx["helices"] = publication
        return Efforts(X=X, N=N)


# --- Hélices à pas variable (0.6.0) ----------------------------------------------------------------------
@dataclass(frozen=True)
class CourbesCPP:
    """K_T(J, P/D) et K_Q(J, P/D) d'une hélice à pas variable : série B au-dessus de P/D = 0,6, petits pas ESTIME
    au-dessous (voir l'en-tête du module)."""

    serie: wageningen_b.PolynomesSerieB
    K_T_serie_0: float      # K_T,B(0, 0,6) : poussée au point fixe au plus petit pas de la série
    K_Q_serie_0: float      # K_Q,B(0, 0,6)
    K_Q_pas_nul: float      # K_Q0 = K_Q(0, 0), ESTIME (Smogeli 2006, § 8.1.2)

    @classmethod
    def creer(cls, AE_A0: float, Z: int) -> CourbesCPP:
        serie = wageningen_b.PolynomesSerieB.creer(AE_A0, Z)
        return cls(serie=serie, K_T_serie_0=serie.K_T(0.0, wageningen_b.P_D_MIN),
                   K_Q_serie_0=serie.K_Q(0.0, wageningen_b.P_D_MIN),
                   K_Q_pas_nul=FRACTION_COUPLE_PAS_NUL * serie.K_Q(0.0, P_D_REFERENCE_COUPLE_PAS_NUL))

    def en_pas(self, J: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
        """Polynômes en P/D de la série B au coefficient d'avance J (à passer à K_T et K_Q)."""
        return self.serie.coefficients_en_pas(J)

    def K_T(self, c_T: tuple[float, ...], P_D: float) -> float:
        if P_D >= wageningen_b.P_D_MIN:
            return self.serie.valeur_en_pas(c_T, P_D)
        manque = 1.0 - P_D / wageningen_b.P_D_MIN
        return self.serie.valeur_en_pas(c_T, wageningen_b.P_D_MIN) - manque * self.K_T_serie_0

    def K_Q(self, c_Q: tuple[float, ...], P_D: float) -> float:
        if P_D >= wageningen_b.P_D_MIN:
            return self.serie.valeur_en_pas(c_Q, P_D)
        manque = 1.0 - P_D / wageningen_b.P_D_MIN
        return self.serie.valeur_en_pas(c_Q, wageningen_b.P_D_MIN) - manque * (self.K_Q_serie_0 - self.K_Q_pas_nul)


@dataclass(frozen=True)
class ParametresHeliceCPP:
    """Hélice à pas variable : géométrie, sillage et succion comme ParametresHelice, plus la série B (SI)."""

    D_P: float
    x_P: float
    x_P_prime: float
    y_P: float
    t_P: float
    w_P0: float
    nom: str
    Z: int
    AE_A0: float
    P_D_max: float           # pas maximal en avant (rapport pas/diamètre)
    eta_R: float             # rendement relatif d'adaptation (couple sur l'arbre = couple en eau libre / η_R)
    courbes: CourbesCPP
    C_1: float = math.nan
    C_2_positif: float = math.nan
    C_2_negatif: float = math.nan
    sillage: str = SILLAGE_MMG
    w_P_max: float = math.nan
    w_P_min: float = 0.0
    beta_P_max: float = math.nan
    C_0: float = math.nan
    vitesse_axiale_locale: bool = False

    @classmethod
    def depuis_toml(cls, section: dict, Lpp: float) -> ParametresHeliceCPP:
        if section.get("type") != TYPE_CPP:
            raise ValueError(f"[[helices]] type « {section.get('type')} » : « {TYPE_CPP} » attendu")
        interdites = [cle for cle in ("k_0", "k_1", "k_2") if cle in section]
        if interdites:
            raise ValueError(f"[[helices]] type « {TYPE_CPP} » : {interdites} sans objet (K_T et K_Q de la série B)")
        manquantes = [cle for cle in ("nom", "Z", "AE_A0", "P_D_max") if cle not in section]
        if manquantes:
            raise ValueError(f"[[helices]] type « {TYPE_CPP} » : il manque {manquantes}")
        Z, AE_A0, P_D_max = section["Z"], float(section["AE_A0"]), float(section["P_D_max"])
        if not (isinstance(Z, int) and not isinstance(Z, bool)):
            raise ValueError(f"[[helices]] Z = {Z!r} : nombre entier de pales attendu")
        if not wageningen_b.dans_le_domaine(P_D_max, AE_A0, Z):
            raise ValueError(f"[[helices]] {section['nom']} : P_D_max = {P_D_max}, AE_A0 = {AE_A0}, Z = {Z} hors du "
                             f"domaine de la série B (P/D {wageningen_b.P_D_MIN}–{wageningen_b.P_D_MAX}, A_E/A_0 "
                             f"{wageningen_b.AE_A0_MIN}–{wageningen_b.AE_A0_MAX}, Z {wageningen_b.Z_MIN}–"
                             f"{wageningen_b.Z_MAX})")
        eta_R = float(section.get("eta_R", 1.0))
        if not 0.0 < eta_R <= 1.5:
            raise ValueError(f"[[helices]] eta_R = {eta_R} : rendement relatif d'adaptation attendu dans ]0 ; 1,5]")
        return cls(Z=Z, AE_A0=AE_A0, P_D_max=P_D_max, eta_R=eta_R, courbes=CourbesCPP.creer(AE_A0, Z),
                   **_geometrie_et_sillage(section, Lpp))


def vitesse_axiale_helice(p, u: float, beta: float, U: float, r: float, Lpp: float) -> tuple[float, float, float]:
    """(w_P, β_P, u_P) d'une hélice, comme dans HelicesFPP.efforts (même modèle de sillage, même vitesse axiale)."""
    if p.sillage == SILLAGE_MMG:
        rapport, beta_P = rapport_sillage(p, beta, U, r, Lpp)
        w_P = 1.0 - (1.0 - p.w_P0) * rapport
    else:
        beta_P = angle_helice(p, beta, U, r, Lpp)
        w_P = sillage_gaussien(p, beta_P)
    if p.vitesse_axiale_locale:
        u_P = (u - p.y_P * r) * (1.0 - w_P)                       # Okuda et al. (2021), éq. (14)
    else:
        u_P = u * (1.0 - w_P)
    return w_P, beta_P, u_P


class HelicesCPP(ModuleBase):
    """Hélices à pas variable ; lit ctx["n_P"], ctx["pas"], ctx["drapeaux"] et ctx["puissance_max"] (machine),
    publie ctx["helices"] (voir l'en-tête)."""

    nom = "helices"
    variables: tuple[str, ...] = ()
    a_des_discrets = False

    def __init__(self, helices: tuple[ParametresHeliceCPP, ...], Lpp: float) -> None:
        noms = [p.nom for p in helices]
        if len(set(noms)) != len(noms):
            raise ValueError(f"[[helices]] : noms en double {noms}")
        self.helices = helices
        self.Lpp = Lpp

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        for cle in ("n_P", "pas", "drapeaux", "puissance_max"):
            if cle not in ctx:
                raise KeyError(f"ctx['{cle}'] absent : le module machine à pas variable doit précéder les hélices")
        nu_r = ctx["nu_r"]
        u, v_m, r = float(nu_r[0]), float(nu_r[1]), float(nu_r[5])
        U = math.hypot(u, v_m)
        beta = angle_derive(u, v_m)
        rho = env.masse_volumique_eau

        publication = []
        X = N = 0.0
        for p, n_P, pas_reel, drapeau, P_max in zip(self.helices, ctx["n_P"], ctx["pas"], ctx["drapeaux"],
                                                    ctx["puissance_max"]):
            w_P, beta_P, u_P = vitesse_axiale_helice(p, u, beta, U, r, self.Lpp)
            pas_reel = min(max(pas_reel, 0.0), 1.0)
            if drapeau or n_P <= 0.0:
                # Ligne débrayée, hélice en drapeau : ni poussée ni couple (ESTIME, voir l'en-tête).
                J_P, K_T, K_Q, T, Q, pas, pas_limite, limite = 0.0, 0.0, 0.0, 0.0, 0.0, pas_reel, 1.0, False
                hors_domaine = (not drapeau) or u_P < 0.0
            else:
                u_plus = max(u_P, 0.0)
                J_P = u_plus / (n_P * p.D_P)
                J_serie = min(J_P, J_MAX_SERIE)
                c_T, c_Q = p.courbes.en_pas(J_serie)
                # Limiteur de charge : plus grand pas où 2π·n·Q ≤ P_max (machine.pas_limite_charge).
                K_Q_max = P_max * p.eta_R / (2.0 * math.pi * rho * n_P**3 * p.D_P**5)
                haut = max(pas_reel, min(max(ordre_pas(cmd, p.nom), 0.0), 1.0))
                pas_limite = pas_limite_charge(lambda x: p.courbes.K_Q(c_Q, x * p.P_D_max), K_Q_max, haut)
                pas = min(pas_reel, pas_limite)
                limite = pas_limite < haut
                K_T = p.courbes.K_T(c_T, pas * p.P_D_max)
                K_Q = p.courbes.K_Q(c_Q, pas * p.P_D_max)
                T = rho * n_P * n_P * p.D_P**4 * K_T
                Q = rho * n_P * n_P * p.D_P**5 * K_Q / p.eta_R
                hors_domaine = u_P < 0.0 or J_P > J_MAX_SERIE
            X_P = (1.0 - p.t_P) * T
            X += X_P
            N += -p.y_P * X_P
            publication.append({
                "n_P": n_P, "J_P": J_P, "K_T": K_T, "K_Q": K_Q, "w_P": w_P, "T": T, "Q": Q,
                "puissance": 2.0 * math.pi * n_P * Q, "u_P": u_P, "X_P": X_P, "beta_P": beta_P,
                "P_D": pas * p.P_D_max, "pas": pas, "pas_limite": pas_limite, "limite_charge": limite,
                "drapeau": bool(drapeau), "hors_domaine": hors_domaine,
            })
        ctx["helices"] = publication
        return Efforts(X=X, N=N)


def creer(donnees: dict) -> HelicesFPP | HelicesCPP | None:
    """Module hélices du navire, ou None si navire.toml n'a pas de [[helices]] : HelicesFPP si toutes les hélices
    sont à pas fixe (type « FPP »), HelicesCPP si toutes sont à pas variable (type « CPP ») ; pas de navire mixte."""
    sections = donnees.get("helices")
    if not sections:
        return None
    Lpp = float(donnees["dimensions"]["Lpp"])
    types = {s.get("type") for s in sections}
    if types == {TYPE_CPP}:
        return HelicesCPP(tuple(ParametresHeliceCPP.depuis_toml(s, Lpp) for s in sections), Lpp)
    if TYPE_CPP in types:
        raise ValueError(f"[[helices]] : types {sorted(map(str, types))} mêlés ; toutes FPP ou toutes CPP")
    return HelicesFPP(tuple(ParametresHelice.depuis_toml(s, Lpp) for s in sections), Lpp)
