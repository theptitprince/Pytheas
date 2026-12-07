# ETDEL © 2026 — module roulis (J3, 4DDL) : rappel hydrostatique, amortissement, moments de gîte des efforts latéraux
"""Moment de roulis K du navire en 4DDL (§ 5.1, étape 2 ; note `docs/recherches/j3_roulis.md`).

Source du modèle : Okuda R., Yasukawa H., Sano M., Hirata N., Matsuda A. (2019), *Maneuvering simulations of a
twin-propeller and twin-rudder ship by an equivalent single-rudder model*, Conf. Proc. JASNAOE 29:477-482,
doi:10.14856/conf.29.0_477 (cité « 2019A »), éq. (5), (7) et (8), qui reprend le modèle MMG à 4DDL de Yasukawa H.,
Sakuno R., Yoshimura Y. (2019), *Practical maneuvering simulation method of ships considering the roll-coupling
effect*, J Mar Sci Technol 24:1280-1296 :

    K = −z_H·Y_H − z_R·Y_R − m·g·GM·φ + K_ṗ·p + K_ṗṗ·p·|p|                              (2019A, éq. 7)
    K_ṗ = −(2/π)·a·√(m·g·GM·(I_xx + J_xx)) ;  K_ṗṗ = −0,75·b·(180/π)·(I_xx + J_xx)     (2019A, éq. 8)

a, b : coefficients d'extinction de Froude d'un essai d'extinction de roulis, Δφ = a·φ_m + b·φ_m² (φ en degrés, Δφ
décrément d'une demi-oscillation, φ_m amplitude moyenne ; b en 1/°) ; ces formules sont celles de l'amortissement
linéaire équivalent (DÉDUIT : a = π·ζ pour un amortissement linéaire de taux ζ, et une perte d'énergie égale sur une
demi-oscillation pour le terme quadratique). Ce module rend tout K sauf :
- le terme centrifuge m·z_G·u·r, le couplage d'inertie −m·z_G·(v̇ + x_G·ṙ) et I_xx + m·z_G² : corps rigide, dans
  l'intégrateur (`MassesNavire`, `_efforts_corps_rigide`, réduits à O, qui redonnent l'éq. 5 de 2019A) ;
- J_xx et le couplage de masse ajoutée embardée-roulis −m_y·α_z (2019A, éq. 5) : dans M_A (`navire.masses_ajoutees`) ;
- le moment du vent K_W (Fujiwara et al. 2005, éq. 26) : module vent (§ 5.7), déjà rendu dans ses efforts.

Écarts au modèle de 2019A (ESTIME ou choix, note § 3) :
- rappel −m·g·GM·sin φ (GZ = GM·sin φ, formule du métacentre initial) au lieu de −m·g·GM·φ : identique aux petits
  angles, borné aux grands ; aucune courbe GZ publiée pour ces navires ;
- en plus des termes de 2019A : moment des propulseurs latéraux −z_T·Y_T (tunnel à la profondeur z_T) ;
- non modélisés : moment de roulis de l'effort latéral des hélices (Y_P = 0 dans le MMG bi-hélice et mono-hélice de
  route) ; vitesse latérale due au roulis aux safrans et aux hélices (z_R·p et z_P·p dans β_R et β_P de 2019A) ;
  variation de l'amortissement avec la vitesse d'avance (a et b d'essais d'extinction).

Signes (§ 4.7) : φ > 0 et K > 0 gîte sur tribord ; z vers le bas, z_H et z_R > 0 sous la flottaison. Un effort
latéral vers tribord appliqué sous la flottaison (Y > 0, z > 0) gîte sur bâbord : K = −z·Y.

Paramètres (navire.toml, section [roulis], vérifiée par `pytheas.commun.bibliotheque`) : ddl (3 ou 4 : degrés de
liberté du navire joué), GM (m), z_H_sur_d, z_R_sur_d, z_T_sur_d (bras des efforts latéraux de coque, de safran et des
propulseurs, rapportés au tirant d'eau), alpha_z_sur_d (cote du centre de la masse ajoutée latérale m_y, lue par
`navire.masses_ajoutees`), a, b_par_deg, J_xx_sur_I_xx (masse ajoutée en roulis rapportée à I_xx ; 0 quand k_xx de
[masse] est le rayon apparent d'un essai d'extinction, masse ajoutée comprise). I_xx = m·(k_xx·B)², m = ρ·∇ de
[masse] et [dimensions]. Le module n'existe qu'en 4DDL (`navire.modele_depuis_navire` le désactive en 3DDL).

Publie ctx["roulis"] : phi, p (rad, rad/s), K_GZ (rappel), K_amortissement, K_H, K_R, K_T (N·m), K (somme rendue).
"""

from __future__ import annotations

import math

from pytheas.commun.types import Commandes, Contexte, Efforts, EnvironnementLocal, EtatNavire, ModuleBase

G_PESANTEUR = 9.80665    # m/s², pesanteur normale (CGPM 1901), la même que coque_mmg

CLES_ROULIS = ("ddl", "GM", "z_H_sur_d", "z_R_sur_d", "z_T_sur_d", "alpha_z_sur_d", "a", "b_par_deg",
               "J_xx_sur_I_xx")
CLES_FACULTATIVES = ("KM",)


def inertie_roulis(donnees: dict) -> tuple[float, float, float]:
    """(m, I_xx, J_xx) d'un navire.toml lu : m = ρ·∇, I_xx = m·(k_xx·B)², J_xx = J_xx_sur_I_xx·I_xx."""
    dim, mas, roulis = donnees["dimensions"], donnees["masse"], donnees["roulis"]
    m = float(mas["masse_volumique_eau"]) * float(dim["deplacement_volume"])
    I_xx = m * (float(mas["k_xx"]) * float(dim["B"])) ** 2
    return m, I_xx, float(roulis["J_xx_sur_I_xx"]) * I_xx


class Roulis(ModuleBase):
    """Module « roulis » : K rendu, sans actionneur ni état discret. Paramètres seulement dans `self` (§ 4.5)."""

    nom = "roulis"
    variables = ()
    a_des_discrets = False

    def __init__(self, masse: float, I_xx: float, J_xx: float, GM: float, d: float, z_H_sur_d: float,
                 z_R_sur_d: float, z_T_sur_d: float, a: float, b_par_deg: float) -> None:
        if masse <= 0.0 or I_xx <= 0.0 or J_xx < 0.0 or GM <= 0.0 or d <= 0.0 or a < 0.0 or b_par_deg < 0.0:
            raise ValueError("roulis : masse, I_xx, GM et d > 0 ; J_xx, a et b ≥ 0")
        self.masse, self.I_xx, self.J_xx, self.GM = float(masse), float(I_xx), float(J_xx), float(GM)
        self.z_H, self.z_R, self.z_T = z_H_sur_d * d, z_R_sur_d * d, z_T_sur_d * d
        self.a, self.b_par_deg = float(a), float(b_par_deg)
        self.raideur = self.masse * G_PESANTEUR * self.GM                     # m·g·GM (N·m/rad)
        inertie = self.I_xx + self.J_xx
        self.K_p = (2.0 / math.pi) * self.a * math.sqrt(self.raideur * inertie)            # N·m·s
        self.K_pp = 0.75 * self.b_par_deg * (180.0 / math.pi) * inertie                    # N·m·s²

    def efforts(self, etat: EtatNavire, env: EnvironnementLocal, cmd: Commandes, ctx: Contexte) -> Efforts:
        phi, p = float(etat.eta[3]), float(etat.nu[3])
        K_GZ = -self.raideur * math.sin(phi)
        K_amortissement = -self.K_p * p - self.K_pp * p * abs(p)
        coque = ctx.get("coque")
        K_H = -self.z_H * float(coque["Y_H"]) if coque else 0.0
        K_R = -self.z_R * sum(float(s["Y_R"]) for s in ctx.get("safrans", ()))
        K_T = -self.z_T * sum(float(t["Y"]) for t in ctx.get("propulseurs", ()))
        K = K_GZ + K_amortissement + K_H + K_R + K_T
        ctx["roulis"] = {"phi": phi, "p": p, "K_GZ": K_GZ, "K_amortissement": K_amortissement, "K_H": K_H,
                         "K_R": K_R, "K_T": K_T, "K": K}
        return Efforts(K=K)


def creer(donnees: dict) -> Roulis | None:
    """Module roulis d'un navire.toml lu ; None sans section [roulis] (navire sans données de roulis : 3DDL)."""
    roulis = donnees.get("roulis")
    if not roulis:
        return None
    manquantes = [c for c in CLES_ROULIS if c not in roulis]
    manquantes += [c for c in ("z_G", "k_xx") if c not in donnees["masse"]]
    if manquantes:
        raise ValueError(f"[roulis] incomplète, il manque {manquantes}")
    m, I_xx, J_xx = inertie_roulis(donnees)
    return Roulis(m, I_xx, J_xx, float(roulis["GM"]), float(donnees["dimensions"]["d"]),
                  float(roulis["z_H_sur_d"]), float(roulis["z_R_sur_d"]), float(roulis["z_T_sur_d"]),
                  float(roulis["a"]), float(roulis["b_par_deg"]))
