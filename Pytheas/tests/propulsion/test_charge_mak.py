# ETDEL © 2026 — tests du programme de charge MaK du mode combiné et de la retenue du levier (pas variable dynamique)
"""§ 5.4 : programme de charge du mode combiné d'après MaK VM 43 C Propulsion 08.2012 § 2.4 (combinateur : 1 → 2 en
50 s, 2 → 5 en 180 s, urgence 1 → 5 en 50 s, descente 30 s) ; le load control retient la montée du levier : sur un
coup de fouet Stop → En avant toute, le pas ne recule pas."""

from __future__ import annotations

import pytest

from .conftest import PAS, TR_MIN, contexte, donnees, en_service, lire, modele, ordres, simuler, vitesse_tenue

PAS_VARIABLE = ("ferry_cote_d_opale", "ferry_barfleur", "ferry_cote_d_opale", "ferry_pride_of_kent", "roulier_coraggio")


@pytest.mark.parametrize("nom", PAS_VARIABLE)
def test_programme_de_charge_mak(nom):
    """Loi MaK lue par le module : 0,10 → 0,50 en 50 s, 0,50 → 1 en 180 s ; urgence 0,018/s ; décharge en 30 s."""
    p = next(x for x in modele(nom, jeu=True).modules if x.nom == "machine").p
    assert [x for paire in p.programme_charge for x in paire] == pytest.approx([0.50, 0.40 / 50.0, 1.0, 0.50 / 180.0])
    assert p.pente_charge(0.30, False) == pytest.approx(0.008) and p.pente_charge(0.70, False) == pytest.approx(0.5 / 180)
    assert p.pente_charge(0.30, True) == p.pente_charge_urgence == 0.018 and p.pente_charge(1.0, True) == 0.0
    assert p.duree_decharge == 30.0


def coup_de_fouet(levier: float, duree: float):
    """Côte d'Opale, mode combiné, point fixe (vitesse tenue), Stop établi puis levier `levier` : séries (pas bâbord,
    poussée totale en N, régime réel en fraction du nominal)."""
    m = modele("ferry_cote_d_opale", jeu=True)
    n_nominal = donnees("ferry_cote_d_opale")["machine"]["dynamique"]["regime_nominal_tr_min"] * TR_MIN
    c = ordres(m, pas=levier, mode=0.0)
    serie = []

    def suivi(t, e):
        serie.append((lire(m, e, "pas_babord"), sum(h["T"] for h in contexte(m, e, c)["helices"]),
                      lire(m, e, "regime_reel_0") / n_nominal))

    simuler(vitesse_tenue(m), en_service(m, ordres(m, pas=0.0, mode=0.0)), c, duree, suivi)
    return serie


def test_coup_de_fouet_sans_recul_du_pas():
    """Stop → En avant toute : pendant 20 s, le pas ne recule pas (somme des baisses ≤ 0,005, bande de la retenue) et
    la poussée vaut au moins celle de Stop → Demi au même instant (avant correction : pas de 0,40 à 10 s à 0,28 à
    15 s, poussée sous celle de Demi)."""
    toute, demi = coup_de_fouet(0.942, 20.0), coup_de_fouet(0.381, 20.0)
    pas = [x[0] for x in toute]
    assert sum(max(a - b, 0.0) for a, b in zip(pas, pas[1:])) <= 0.005
    # Attendu à 15 s : l'enveloppe part de la charge réelle (0,0854) et monte de 0,008/s (MaK, point 1 → 2 : 0,40 en 50 s),
    # soit 0,2054 de la puissance (mesuré 0,2054) ; au régime de 15 s (0,698) le pas qui absorbe cette puissance est 0,478
    # (mesuré 0,455, la ligne et le servo en retard de 5 %). Seuil : 90 % de l'attendu, la proportion de l'ancien seuil
    # 0,6 à l'ancien pas de 0,6655 (enveloppe partant de 0,2654 : mesuré sur 176a7cc, identique à l'état de départ
    # forcé à 0,2654 sur 3b25004, donc ce départ explique tout l'écart).
    assert pas[int(round(15.0 / PAS)) - 1] > 0.43
    assert all(t[1] >= d[1] * (1.0 - 1e-6) for t, d in zip(toute, demi))


@pytest.mark.lent
def test_pleine_charge_au_point_fixe_sans_verrouillage():
    """Stop → En avant toute au point fixe : la retenue lâche quand la régulation de charge borne la puissance ; la
    ligne atteint son régime nominal et le pas établi du limiteur (0,656) en moins de 240 s (50 + 180 s du programme
    MaK, départ de l'enveloppe au-dessus de 0,10)."""
    pas, poussee, regime = coup_de_fouet(0.942, 240.0)[-1]
    assert regime == pytest.approx(1.0, abs=2e-3) and pas == pytest.approx(0.656, abs=2e-3)
