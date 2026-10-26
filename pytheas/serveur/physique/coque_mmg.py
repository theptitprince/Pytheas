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
"""

from __future__ import annotations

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


def coefficients_sans_dimension(c: dict[str, float], v_p: float, r_p: float) -> tuple[float, float, float]:
    """X′_H, Y′_H, N′_H du polynôme de l'article, pour v′_m = v_p et r′ = r_p."""
    v2, r2 = v_p * v_p, r_p * r_p
    X = (-c["R_0_prime"] + c["X_vv_prime"] * v2 + c["X_vr_prime"] * v_p * r_p + c["X_rr_prime"] * r2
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
                 Fn_seuil: float = FN_SEUIL_DEFAUT, R_0_prime: float | None = None) -> None:
        """R_0_prime, s'il est donné, remplace celui de `coefficients` (R′₀ extrapolé au navire)."""
        if Lpp <= 0.0 or d <= 0.0 or Fn_seuil <= 0.0:
            raise ValueError("coque MMG : Lpp, d et Fn_seuil doivent être strictement positifs")
        self.Lpp = float(Lpp)
        self.d = float(d)
        self.coefficients = {cle: float(coefficients[cle]) for cle in COEFFICIENTS}
        if R_0_prime is not None:
            self.coefficients["R_0_prime"] = float(R_0_prime)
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
        Xp, Yp, Np = coefficients_sans_dimension(self.coefficients, v_p, r_p)
        q = env.masse_volumique_eau * self._demi_L_d * U2
        X_H, Y_H, N_H = q * Xp, q * Yp, q * self.Lpp * Np
        ctx["coque"] = {
            "X_H": X_H, "Y_H": Y_H, "N_H": N_H,
            "beta": math.atan2(-v_r, u_r),               # β = atan(−v_m/u), étendu à 360° par atan2
            "r_prime": r_p,
            "R_0_prime": self.coefficients["R_0_prime"],  # R′₀ effectif du navire (après extrapolation)
        }
        return Efforts(X=X_H, Y=Y_H, N=N_H)


def creer(donnees: dict) -> CoqueMMG | None:
    """Module coque à partir d'un navire.toml lu ; None si [coque] est absente ou d'un autre modèle que le MMG.

    [coque] doit contenir les 17 coefficients de COEFFICIENTS (un coefficient non publié s'écrit
    explicitement, avec sa source ou la mention ESTIME). Clés facultatives : Fn_seuil_basse_vitesse ;
    resistance = "extrapolation_schoenherr" avec Lpp_essais_resistance, vitesse_essais_resistance,
    viscosite_essais_resistance et viscosite_eau (R′₀ alors extrapolé, voir l'en-tête du module).
    """
    coque = donnees.get("coque")
    if not coque or coque.get("modele") != "MMG":
        return None
    manquants = [cle for cle in COEFFICIENTS if cle not in coque]
    if manquants:
        raise ValueError(f"[coque] MMG incomplète, il manque {manquants}")
    return CoqueMMG(
        Lpp=donnees["dimensions"]["Lpp"],
        d=donnees["dimensions"]["d"],
        coefficients=coque,
        Fn_seuil=coque.get("Fn_seuil_basse_vitesse", FN_SEUIL_DEFAUT),
        R_0_prime=R_0_prime_effectif(donnees),
    )
