# ETDEL © 2026 — efforts de coque du modèle MMG standard (Yasukawa & Yoshimura 2015), plan horizontal 3DDL (§ 5.3)
"""Efforts hydrodynamiques de coque X_H, Y_H, N_H du MMG standard.

Source : Yasukawa H., Yoshimura Y. (2015), *Introduction of MMG standard method for ship maneuvering
predictions*, J Mar Sci Technol 20:37–52, § 2.3 « Hydrodynamic forces acting on ship hull » : efforts de
coque éq. (6) (forme dimensionnelle ci-dessous) et éq. (7) (polynômes X′_H, Y′_H, N′_H) ; repères, U, β, v′_m
et r′ définis avec la fig. 1, vitesse latérale au centre de gravité v = v_m + x_G·r à l'éq. (1) ; coefficients
du KVLCC2 au tableau 3, sauf R′₀ pris au tableau 2 (annexe A du cahier).

    X_H = ½ρ·Lpp·d·U²·X′_H(v′_m, r′)
    Y_H = ½ρ·Lpp·d·U²·Y′_H(v′_m, r′)
    N_H = ½ρ·Lpp²·d·U²·N′_H(v′_m, r′)

    X′_H = −R′₀ + X′_vv·v′² + X′_vr·v′·r′ + X′_rr·r′² + X′_vvvv·v′⁴
    Y′_H = Y′_v·v′ + Y′_R·r′ + Y′_vvv·v′³ + Y′_vvr·v′²·r′ + Y′_vrr·v′·r′² + Y′_rrr·r′³
    N′_H = N′_v·v′ + N′_R·r′ + N′_vvv·v′³ + N′_vvr·v′²·r′ + N′_vrr·v′·r′² + N′_rrr·r′³

    U = √(u² + v_m²) ; v′_m = v_m/U ; r′ = r·Lpp/U ; β = atan(−v_m/u)

Vitesses : relatives à l'eau, au milieu de Lpp (origine O = point « m » de l'article), ctx["nu_r"] (§ 5.2).
Les termes de masse ajoutée (m_x, m_y, J_z et C_A*) sont dans l'intégrateur, pas ici. Pas de moment de Munk
explicite : il est contenu dans N′_v (§ 5.2).

Convention de signe : celle de l'article (fig. 1 : x avant, y tribord, z bas ; r > 0 abattée sur tribord ;
β = atan(−v_m/u), positif quand l'eau arrive par bâbord, ce qui est le cas en giration sur tribord) est
identique à celle de Pytheas (§ 4.7). Les coefficients des tableaux 2 (R′₀) et 3 s'emploient donc sans
changement de signe.

Domaine : le MMG standard vaut pour la marche avant à vitesse de manœuvre. Deux limites, provisoires
jusqu'au modèle unifié basse vitesse et 360° (J4, § 5.3) :
- **U → 0** : v′ et r′ divergent. Sous la vitesse de seuil U_s = Fn_s·√(g·Lpp), v′ et r′ sont calculés
  avec U_s au lieu de U, l'adimensionnement restant en U² : les efforts restent finis, tendent vers zéro
  avec U, sont continus au seuil (identiques au MMG au-dessus) et ne produisent jamais de NaN.
  Défaut connu : à U = 0 en giration pure (u = v = 0, r ≠ 0), aucun amortissement de lacet.
- **u_r < 0** (marche arrière dans l'eau) : hors domaine de l'article ; la formule est appliquée telle quelle
  et le terme −R′₀ y devient moteur. Les essais J1 et J2 ne sortent pas de la marche avant.

Résistance (clé [coque] resistance = "extrapolation_schoenherr") : R′₀ = 0,022 figure au tableau 2 de
l'article (« Resistance coefficient and hydrodynamic derivatives on maneuvering », analyse des essais captifs
sur la maquette L3, § 3.2.1 ; maquette décrite au tableau 1) et non au tableau 3, qui ne le contient pas. Il est
donc mesuré sur la maquette L3 (Lpp = 2,902 m). L'article calcule la résistance de la maquette
L7 et du navire par « a 3-dimensional extrapolation method based on Schoenherr's frictional resistance
coefficient formula » (§ 5.1 ; § 5.3 pour l'échelle réelle), sans publier surface mouillée, coefficient de forme
ni R′₀ extrapolé. Méthode retenue (fixée par l'agent principal, a priori) : C_T = (1 + k)·C_F + C_W avec C_W
négligé à Fn = 0,142 (ESTIME), (1 + k) déduit de la maquette L3 ; la surface mouillée s'élimine et
R′₀ = R′₀,L3 · C_F(Re)/C_F(Re_L3), avec Re = U_essai·Lpp/ν calculé une fois à la création du module, à la
vitesse d'essai de [essais]. Pas d'allocation de rugosité (l'article n'en parle pas). Sans clé resistance,
R′₀ est pris tel quel.

Courbe de résistance R′(U), facultative (0.6.0) : [coque] resistance = { U_noeuds = [...], R_prime = [...] }, ou
la table [coque.resistance] qui lui est identique. Elle sert aux navires dont la résistance de vagues fait varier R′
avec la vitesse (Fn de 0,2 à 0,3 : ferry classe E-Flexer) ; elle est calculée hors exécution, par exemple par la
méthode de Holtrop & Mennen (`pytheas.outils.holtrop`). Définition : R′ = R/(½ρ·Lpp·d·U²), résistance en route
droite à la vitesse U adimensionnée comme X_H (sans dimension, indépendante de ρ). Dans X′_H, −R′₀ est remplacé par
−R′(U), U étant la vitesse relative à l'eau de l'adimensionnement (√(u² + v_m²)) ; le reste du polynôme est
inchangé. Interpolation (ESTIME, méthode) : linéaire en U entre les points de la table (U_noeuds strictement
croissants, convertis en m/s au nœud international ; R′ > 0) ; hors de la table, R′ est tenu à la valeur du premier
ou du dernier point (aucune extrapolation). R′(U) est continue en U et en β : les efforts restent continus, y compris
au seuil basse vitesse. Avec une courbe, la clé R_0_prime est refusée (deux résistances contradictoires) et
ctx["coque"]["R_0_prime"] publie la valeur R′(U) du moment. Sans courbe, le calcul est celui de la 0.5.0, opération
pour opération (KVLCC2 et ferry d'Hiroshima identiques au bit près).
"""

from __future__ import annotations

import bisect
import math

from pytheas.commun.types import (
    Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase,
)

# Accélération de la pesanteur normale (CGPM 1901), pour le nombre de Froude du seuil basse vitesse.
G_PESANTEUR = 9.80665  # m/s²

# ESTIME : seuil de validité basse vitesse, en nombre de Froude, choisi pour rester très en dessous des
# vitesses des essais J1–J2 (Fn = 0,142 ; perte de vitesse en giration jusqu'à environ 0,4·U₀) et borner v′ et r′.
# KVLCC2 : U_s = 0,56 m/s (1,1 nœud) ; maquette L7 : 0,083 m/s. Provisoire jusqu'au modèle unifié (J4).
FN_SEUIL_DEFAUT = 0.01

# Coefficients sans dimension lus dans [coque] (clés de navire.toml → notations de l'article : tableau 3,
# sauf R_0_prime → R′₀ du tableau 2).
COEFFICIENTS = (
    "R_0_prime", "X_vv_prime", "X_vr_prime", "X_rr_prime", "X_vvvv_prime",
    "Y_v_prime", "Y_r_prime", "Y_vvv_prime", "Y_vvr_prime", "Y_vrr_prime", "Y_rrr_prime",
    "N_v_prime", "N_r_prime", "N_vvv_prime", "N_vvr_prime", "N_vrr_prime", "N_rrr_prime",
)


def coefficient_frottement_schoenherr(Re: float) -> float:
    """C_F de Schoenherr (1932) : 0,242/√C_F = log₁₀(Re·C_F), résolu par la méthode de Newton.

    Inconnue x = 1/√C_F : f(x) = 0,242·x + 2·log₁₀(x) − log₁₀(Re) = 0, f croissante et concave pour x > 0 ;
    départ x = 10 (C_F = 0,01), au-dessous de la racine pour Re > 10⁴ : la suite de Newton croît vers la racine.
    """
    if not Re > 1.0e4:
        raise ValueError(f"Schoenherr : nombre de Reynolds hors domaine turbulent ({Re})")
    log_Re = math.log10(Re)
    x = 10.0
    for _ in range(50):
        f = 0.242 * x + 2.0 * math.log10(x) - log_Re
        dx = f / (0.242 + 2.0 / (x * math.log(10.0)))
        x -= dx
        if abs(dx) <= 1.0e-15 * x:
            break
    return 1.0 / (x * x)


def vitesse_essai(donnees: dict) -> float:
    """Vitesse d'essai du navire (m/s), lue dans [essais] : vitesse_essai_noeuds, sinon nombre_de_Froude."""
    essais = donnees.get("essais", {})
    if "vitesse_essai_noeuds" in essais:
        return essais["vitesse_essai_noeuds"] * 1852.0 / 3600.0       # nœud international : 1852 m/h
    if "nombre_de_Froude" in essais:
        return essais["nombre_de_Froude"] * math.sqrt(G_PESANTEUR * donnees["dimensions"]["Lpp"])
    raise ValueError("[essais] : vitesse_essai_noeuds ou nombre_de_Froude exigé par l'extrapolation de la résistance")


def R_0_prime_effectif(donnees: dict) -> float:
    """R′₀ du navire selon la méthode déclarée dans [coque] (voir l'en-tête du module)."""
    coque = donnees["coque"]
    methode = coque.get("resistance")
    if methode is None:
        return float(coque["R_0_prime"])
    if isinstance(methode, dict):
        raise ValueError("[coque] resistance : courbe R′(U), pas de R′₀ unique (voir courbe_resistance)")
    if methode != "extrapolation_schoenherr":
        raise ValueError(f"[coque] resistance = « {methode} » inconnue")
    manquantes = [cle for cle in ("Lpp_essais_resistance", "vitesse_essais_resistance",
                                  "viscosite_essais_resistance", "viscosite_eau") if cle not in coque]
    if manquantes:
        raise ValueError(f"[coque] extrapolation de Schoenherr : il manque {manquantes}")
    Re_essais = (coque["vitesse_essais_resistance"] * coque["Lpp_essais_resistance"]
                 / coque["viscosite_essais_resistance"])
    Re = vitesse_essai(donnees) * donnees["dimensions"]["Lpp"] / coque["viscosite_eau"]
    return float(coque["R_0_prime"]) * coefficient_frottement_schoenherr(Re) / coefficient_frottement_schoenherr(Re_essais)


def courbe_resistance(donnees: dict) -> tuple[tuple[float, ...], tuple[float, ...]] | None:
    """Courbe R′(U) de [coque] resistance (voir l'en-tête du module) : (U en m/s, R′), vérifiée ; None sans courbe."""
    coque = donnees["coque"]
    courbe = coque.get("resistance")
    if not isinstance(courbe, dict):
        return None
    if set(courbe) != {"U_noeuds", "R_prime"}:
        raise ValueError(f"[coque] resistance : clés attendues U_noeuds et R_prime, lues {sorted(courbe)}")
    if "R_0_prime" in coque:
        raise ValueError("[coque] : R_0_prime et une courbe resistance ensemble ; garder la seule courbe R′(U)")
    U_noeuds, R_p = courbe["U_noeuds"], courbe["R_prime"]
    if not isinstance(U_noeuds, list) or not isinstance(R_p, list) or len(U_noeuds) != len(R_p) or len(R_p) < 2:
        raise ValueError("[coque] resistance : U_noeuds et R_prime, deux listes de même longueur, deux points au moins")
    U = tuple(float(x) * 1852.0 / 3600.0 for x in U_noeuds)       # nœud international : 1852 m/h
    R = tuple(float(x) for x in R_p)
    if not all(math.isfinite(x) for x in U + R) or not U[0] >= 0.0:
        raise ValueError("[coque] resistance : valeurs finies, vitesses positives ou nulles")
    if any(b <= a for a, b in zip(U, U[1:])):
        raise ValueError("[coque] resistance : U_noeuds doit être strictement croissant")
    if not all(x > 0.0 for x in R):
        raise ValueError("[coque] resistance : R_prime doit être strictement positif")
    return U, R


def interpoler_R_prime(U: float, U_table: tuple[float, ...], R_table: tuple[float, ...]) -> float:
    """R′(U) : linéaire entre les points, tenue aux valeurs extrêmes hors de la table ; un point de la table rend
    exactement sa valeur."""
    i = bisect.bisect_right(U_table, U)
    if i == 0:
        return R_table[0]
    if i == len(U_table):
        return R_table[-1]
    U0, U1 = U_table[i - 1], U_table[i]
    R0 = R_table[i - 1]
    return R0 + (U - U0) / (U1 - U0) * (R_table[i] - R0)


def coefficients_sans_dimension(c: dict[str, float], v_p: float, r_p: float,
                                R_0_prime: float | None = None) -> tuple[float, float, float]:
    """X′_H, Y′_H, N′_H du polynôme de l'article, pour v′_m = v_p et r′ = r_p ; R_0_prime, s'il est donné, remplace
    c["R_0_prime"] (courbe R′(U))."""
    R0 = c["R_0_prime"] if R_0_prime is None else R_0_prime
    v2, r2 = v_p * v_p, r_p * r_p
    X = (-R0 + c["X_vv_prime"] * v2 + c["X_vr_prime"] * v_p * r_p + c["X_rr_prime"] * r2
         + c["X_vvvv_prime"] * v2 * v2)
    Y = (c["Y_v_prime"] * v_p + c["Y_r_prime"] * r_p + c["Y_vvv_prime"] * v2 * v_p
         + c["Y_vvr_prime"] * v2 * r_p + c["Y_vrr_prime"] * v_p * r2 + c["Y_rrr_prime"] * r2 * r_p)
    N = (c["N_v_prime"] * v_p + c["N_r_prime"] * r_p + c["N_vvv_prime"] * v2 * v_p
         + c["N_vvr_prime"] * v2 * r_p + c["N_vrr_prime"] * v_p * r2 + c["N_rrr_prime"] * r2 * r_p)
    return X, Y, N


class CoqueMMG(ModuleBase):
    """Module « coque » : efforts X_H, Y_H, N_H du MMG standard. Paramètres seulement dans `self` (§ 4.5)."""

    nom = "coque"
    variables = ()
    a_des_discrets = False

    def __init__(self, Lpp: float, d: float, coefficients: dict[str, float],
                 Fn_seuil: float = FN_SEUIL_DEFAUT, R_0_prime: float | None = None,
                 courbe_resistance: tuple[tuple[float, ...], tuple[float, ...]] | None = None) -> None:
        """R_0_prime, s'il est donné, remplace celui de `coefficients` (R′₀ extrapolé au navire) ;
        courbe_resistance (U en m/s, R′), si elle est donnée, remplace R′₀ (alors ni lu ni exigé)."""
        if Lpp <= 0.0 or d <= 0.0 or Fn_seuil <= 0.0:
            raise ValueError("coque MMG : Lpp, d et Fn_seuil doivent être strictement positifs")
        if courbe_resistance is not None and R_0_prime is not None:
            raise ValueError("coque MMG : R_0_prime et courbe_resistance s'excluent")
        self.Lpp = float(Lpp)
        self.d = float(d)
        cles = COEFFICIENTS if courbe_resistance is None else tuple(c for c in COEFFICIENTS if c != "R_0_prime")
        self.coefficients = {cle: float(coefficients[cle]) for cle in cles}
        if R_0_prime is not None:
            self.coefficients["R_0_prime"] = float(R_0_prime)
        self.courbe_resistance = None
        if courbe_resistance is not None:
            U_table, R_table = (tuple(float(x) for x in t) for t in courbe_resistance)
            self.courbe_resistance = (U_table, R_table)
        self.U_seuil = Fn_seuil * math.sqrt(G_PESANTEUR * self.Lpp)
        # ½·Lpp·d : facteur commun des efforts, à multiplier par ρ (le moment prend un Lpp de plus).
        self._demi_L_d = 0.5 * self.Lpp * self.d

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        # ρ : celle de l'eau où se trouve le navire (env), comme pour tous les efforts. La masse et les masses
        # ajoutées restent calculées avec la ρ de navire.toml (navire.py) ; le banc d'essais passe un env de même ρ
        # que le navire pour retrouver exactement l'article.
        u_r, v_r, r = float(ctx["nu_r"][0]), float(ctx["nu_r"][1]), float(ctx["nu_r"][5])
        U2 = u_r * u_r + v_r * v_r
        U_ref = max(math.sqrt(U2), self.U_seuil)       # = U au-dessus du seuil basse vitesse
        v_p = v_r / U_ref
        r_p = r * self.Lpp / U_ref
        if self.courbe_resistance is None:
            R_0 = self.coefficients["R_0_prime"]          # R′₀ effectif du navire (après extrapolation)
            Xp, Yp, Np = coefficients_sans_dimension(self.coefficients, v_p, r_p)
        else:
            R_0 = interpoler_R_prime(math.sqrt(U2), *self.courbe_resistance)   # R′(U) de la courbe
            Xp, Yp, Np = coefficients_sans_dimension(self.coefficients, v_p, r_p, R_0)
        q = env.masse_volumique_eau * self._demi_L_d * U2
        X_H, Y_H, N_H = q * Xp, q * Yp, q * self.Lpp * Np
        ctx["coque"] = {
            "X_H": X_H, "Y_H": Y_H, "N_H": N_H,
            "beta": math.atan2(-v_r, u_r),               # β = atan(−v_m/u), étendu à 360° par atan2
            "r_prime": r_p,
            "R_0_prime": R_0,
        }
        return Efforts(X=X_H, Y=Y_H, N=N_H)


def creer(donnees: dict) -> CoqueMMG | None:
    """Module coque à partir d'un navire.toml lu ; None si [coque] est absente ou d'un autre modèle que le MMG.

    [coque] doit contenir les 17 coefficients de COEFFICIENTS (un coefficient non publié s'écrit
    explicitement, avec sa source ou la mention ESTIME). Clés facultatives : Fn_seuil_basse_vitesse ;
    resistance = "extrapolation_schoenherr" avec Lpp_essais_resistance, vitesse_essais_resistance,
    viscosite_essais_resistance et viscosite_eau (R′₀ alors extrapolé, voir l'en-tête du module) ;
    ou resistance = { U_noeuds = [...], R_prime = [...] } (courbe R′(U), qui remplace R_0_prime : 16 coefficients).
    """
    coque = donnees.get("coque")
    if not coque or coque.get("modele") != "MMG":
        return None
    courbe = courbe_resistance(donnees)
    exigees = COEFFICIENTS if courbe is None else tuple(c for c in COEFFICIENTS if c != "R_0_prime")
    manquants = [cle for cle in exigees if cle not in coque]
    if manquants:
        raise ValueError(f"[coque] MMG incomplète, il manque {manquants}")
    return CoqueMMG(
        Lpp=donnees["dimensions"]["Lpp"],
        d=donnees["dimensions"]["d"],
        coefficients=coque,
        Fn_seuil=coque.get("Fn_seuil_basse_vitesse", FN_SEUIL_DEFAUT),
        R_0_prime=R_0_prime_effectif(donnees) if courbe is None else None,
        courbe_resistance=courbe,
    )
