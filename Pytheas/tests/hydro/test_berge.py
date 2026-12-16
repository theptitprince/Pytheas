# ETDEL © 2026 — tests de l'effet de berge (§ 5.9) : Norrbin, signes, deux berges, largeur d'influence, eau libre, fond sec
"""Module berge (`physique/berge.py`) contre docs/10_physique.md § 5.9, « Effet de berge » :
Y = ρ·C_B·B·T·u²·η·[0,0926 + 0,372·(T/h)²], N = −ρ·C_B·L·B·T·u²·η·[0,0025 + 0,0755·(T/h)²] ; succion vers la berge,
avant écarté (§ 4.7 : Y > 0 vers tribord, N > 0 abattée sur tribord)."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pytheas.commun.types import EFFORTS_NULS, EnvironnementLocal
from pytheas.serveur.physique import berge

from .conftest import G, contexte, fiche

NOM = "ferry_cote_d_opale"
DIM = fiche(NOM)["dimensions"]
L, B, T, C_B = DIM["Lpp"], DIM["B"], DIM["d"], DIM["C_b"]
RHO = 1025.0
H = 10.0                                    # m d'eau dans le chenal (h/T = 1,56)
_, Y_PROFIL = berge.points_profil(L, B, T)  # ordonnées des 77 points, tribord > 0


def profil(tribord=None, babord=None, eau=H) -> np.ndarray:
    """Hauteurs d'eau aux 77 points : `eau` partout, sauf de chaque bord la fonction donnée de la distance à l'axe."""
    hauteurs = np.full(len(Y_PROFIL), float(eau))
    for k, y in enumerate(Y_PROFIL):
        fonction = tribord if y > 0.5 * B else babord if y < -0.5 * B else None
        if fonction is not None:
            hauteurs[k] = fonction(abs(float(y)))
    return hauteurs


def mur(distance: float):
    """Berge verticale émergée à `distance` de l'axe."""
    return lambda y: 0.0 if y >= distance else H


def appel(hauteurs, u: float) -> tuple:
    """(efforts, ctx["berge"] ou None) du module du Côte d'Opale à la vitesse d'avance u sur l'eau."""
    ctx = contexte(u)
    efforts = berge.creer(fiche(NOM)).efforts(None, EnvironnementLocal(profil_berge=hauteurs), None, ctx)
    return efforts, ctx.get("berge")


def test_5_9_profil_de_77_points_en_travers_du_maitre_couple():
    x, y = berge.points_profil(L, B, T)
    assert len(x) == len(y) == 77 and not np.any(x)
    assert sorted(y[:5]) == pytest.approx([-0.5 * B, -0.25 * B, 0.0, 0.25 * B, 0.5 * B])
    assert max(y) == pytest.approx(10.0 * B) and min(y) == pytest.approx(-10.0 * B)      # y_infl à Fr_h = 1


# --- Eau libre et fond sec -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("hauteurs, u", ((None, 6.0), (profil(), 6.0), (profil(tribord=mur(2.0 * B)), 0.0),
                                         (profil(tribord=mur(9.5 * B)), 1.0)),
                         ids=("profil absent", "aucune berge", "u nul", "berge hors de portee"))
def test_5_9_eau_libre_nul_au_bit_pres(hauteurs, u):
    efforts, publie = appel(hauteurs, u)
    assert efforts is EFFORTS_NULS and publie is None
    assert all(x == 0.0 and math.copysign(1.0, x) == 1.0 for x in efforts)


@pytest.mark.parametrize("u", (0.5, -0.5, 6.0))
def test_5_9_fond_sec_sans_plantage(u):
    """Navire échoué puis libéré qui avance : tout le travers à terre, aucune hauteur d'eau, efforts nuls."""
    efforts, publie = appel(np.zeros(77), u)
    assert tuple(efforts) == (0.0,) * 6 and publie is None


def test_5_9_un_seul_bord_a_sec_efforts_finis():
    efforts, publie = appel(profil(tribord=lambda y: 0.0, eau=0.3), 0.5)
    assert all(math.isfinite(x) for x in efforts) and publie["hors_domaine"]


# --- Formule de Norrbin et signes -----------------------------------------------------------------------------------------
def test_5_9_succion_vers_la_berge_et_avant_ecarte_des_deux_bords():
    a_tribord, _ = appel(profil(tribord=mur(1.5 * B)), 5.0)
    a_babord, _ = appel(profil(babord=mur(1.5 * B)), 5.0)
    assert a_tribord.Y > 0.0 and a_tribord.N < 0.0                 # attiré sur tribord, l'avant abat sur bâbord
    assert (a_babord.Y, a_babord.N) == (-a_tribord.Y, -a_tribord.N)
    assert (a_tribord.X, a_tribord.Z, a_tribord.K, a_tribord.M) == (0.0, 0.0, 0.0, 0.0)


def test_5_9_formule_de_norrbin():
    """Mur à tribord, proche (φ = 1) : η = B/y, Y et N de la formule avec T/h du chenal."""
    efforts, publie = appel(profil(tribord=mur(1.5 * B)), 5.0)
    eta = B / publie["y_tribord"]
    assert publie["eta"] == pytest.approx(eta, rel=1e-12)
    assert efforts.Y == pytest.approx(RHO * C_B * B * T * 25.0 * eta * (0.0926 + 0.372 * (T / H) ** 2), rel=1e-12)
    assert efforts.N == pytest.approx(-RHO * C_B * L * B * T * 25.0 * eta * (0.0025 + 0.0755 * (T / H) ** 2), rel=1e-12)


def test_5_9_distance_a_la_berge_prise_a_mi_tirant_d_eau():
    """Talus en pente régulière du bord du navire (10 m d'eau) à 4·B plus loin (0 m) : berge là où il reste T/2."""
    largeur = 4.0 * B
    _, publie = appel(profil(tribord=lambda y: max(0.0, H * (1.0 - (y - 0.5 * B) / largeur))), 4.0)
    assert publie["y_tribord"] == pytest.approx(0.5 * B + largeur * (1.0 - 0.5 * T / H), rel=1e-9)
    assert publie["y_babord"] == math.inf and publie["cote"] == "tribord"


def test_5_9_deux_berges_se_superposent_nul_au_milieu_d_un_chenal_symetrique():
    efforts, _ = appel(profil(tribord=mur(1.5 * B), babord=mur(1.5 * B)), 5.0)
    assert (efforts.Y, efforts.N) == (0.0, 0.0)
    plus_pres_de_tribord, publie = appel(profil(tribord=mur(1.5 * B), babord=mur(3.0 * B)), 5.0)
    assert publie["eta"] == pytest.approx(B / publie["y_tribord"] - B / publie["y_babord"], rel=1e-12)
    assert plus_pres_de_tribord.Y > 0.0 and plus_pres_de_tribord.N < 0.0


def test_5_9_largeur_d_influence_et_raccord_continu():
    """y_infl = B·(5·Fr_h + 5) ; η = B/y jusqu'à 0,8·y_infl, puis décroît continûment jusqu'à 0 à y_infl."""
    hauteurs = profil(tribord=mur(6.5 * B))
    _, proche = appel(hauteurs, 0.9 * math.sqrt(G * H))                  # Fr_h = 0,9 : y_infl = 9,5·B
    y = proche["y_tribord"]
    assert proche["y_infl"] == pytest.approx(B * (5.0 * 0.9 + 5.0), rel=1e-12)
    assert proche["Fr_h"] == pytest.approx(0.9) and proche["eta"] == pytest.approx(B / y, rel=1e-12)

    def eta_pour(y_infl: float):
        return appel(hauteurs, (y_infl / B - 5.0) / 5.0 * math.sqrt(G * H))[1]

    etas = [eta_pour(facteur * y)["eta"] for facteur in (1.2, 1.1, 1.01, 1.0001)]
    assert B / y > etas[0] > etas[1] > etas[2] > etas[3] > 0.0
    assert etas[3] < 1e-5 * B / y                                        # continu : presque nul juste avant y_infl
    assert eta_pour(0.99 * y) is None                                    # berge au-delà de la largeur d'influence


def test_5_9_hauteur_d_eau_moyenne_en_travers_chaque_hauteur_bornee_a_3T():
    hauteurs = profil(tribord=mur(1.5 * B))
    hauteurs[:5] = (T * 1.2, 2.0 * T, 100.0, 2.0 * T, math.inf)
    _, publie = appel(hauteurs, 3.0)
    assert publie["h"] == pytest.approx((1.2 + 2.0 + 3.0 + 2.0 + 3.0) * T / 5.0, rel=1e-12)
    assert publie["h_T"] == pytest.approx(publie["h"] / T)


@pytest.mark.parametrize("cas, hauteurs, u, signale", (
    ("chenal de 10 m en avant", profil(tribord=mur(1.5 * B)), 5.0, False),
    ("h/T sous 1,1", profil(tribord=mur(1.5 * B), eau=1.05 * T), 3.0, True),
    ("Fr_h au-dessus de 0,84", profil(tribord=mur(1.5 * B)), 0.9 * math.sqrt(G * H), True),
    ("marche arriere", profil(tribord=mur(1.5 * B)), -2.0, True),
    ("berge sous la coque", np.where(Y_PROFIL >= 0.5 * B, 0.0, H), 3.0, True),
), ids=lambda valeur: valeur if isinstance(valeur, str) else None)
def test_5_9_domaine_signale(cas, hauteurs, u, signale):
    _, publie = appel(hauteurs, u)
    assert publie["hors_domaine"] is signale
