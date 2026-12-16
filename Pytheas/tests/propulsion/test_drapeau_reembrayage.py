# ETDEL © 2026 — tests de la ligne à pas variable arrêtée : régime infime, drapeau long puis réembrayage sans plantage
"""Ligne d'arbres à pas variable arrêtée ou presque : docs/10_physique.md § 5.4 (drapeau, limiteur de charge, machine
`pas_variable_dynamique`). Cas qui a déjà planté : après un long drapeau, le régime de l'arbre débrayé, qui décroît sans
jamais s'annuler, a un cube nul, et le limiteur de charge divisait par lui au réembrayage."""

from __future__ import annotations

import pytest

from .conftest import PAS, TR_MIN, contexte, donnees, fini, lire, machine_en_service, modele, ordres, poser, simuler

NAVIRE = "ferry_cote_d_opale"


def regime_nominal() -> float:
    return donnees(NAVIRE)["machine"]["dynamique"]["regime_nominal_tr_min"] * TR_MIN


@pytest.mark.parametrize("regime", [0.0, 5e-324, 1e-200, 1e-120, 1.7e-108, 1e-100, 1e-60, 1e-6])
@pytest.mark.parametrize("u, levier", [(0.0, 0.4), (6.0, 0.4), (6.0, -0.5), (-2.0, 0.4), (-2.0, -0.5)])
def test_regime_infime_ligne_embrayee_sans_plantage(regime, u, levier):
    """§ 5.4 : ligne embrayée dont le régime est nul ou infime (cube nul ou dénormalisé) : poussée, couple et efforts
    finis, quels que soient le pas et le sens de marche."""
    m = modele(NAVIRE, jeu=True)
    c = ordres(m, pas=levier)
    e = poser(m, machine_en_service(m, c, u), regime_reel_0=regime, consigne_0=regime, pas_babord=levier)
    x = contexte(m, e, c)
    babord = x["helices"][0]
    assert not babord["drapeau"]
    assert fini(babord["T"], babord["Q"], babord["X_P"], babord["puissance"], *x["tau"])


@pytest.mark.parametrize("u, levier", [(0.0, 0.4), (6.0, 0.4), (6.0, -0.5), (-2.0, 0.4), (-2.0, -0.5)])
def test_reembrayage_apres_un_long_drapeau_par_etat_pose(u, levier):
    """§ 5.4 : sortie d'un long drapeau (état posé : ligne bâbord réembrayée, régime 1e-120 tr/s dont le cube est nul) :
    la simulation continue et la ligne reprend son régime."""
    m = modele(NAVIRE, jeu=True)
    c = ordres(m, pas=levier)
    e = poser(m, machine_en_service(m, c, u), regime_reel_0=1e-120, consigne_0=1e-120, pas_babord=0.0)
    assert lire(m, e, "regime_reel_0") ** 3 == 0.0
    apres = simuler(m, e, c, 20.0)
    assert fini(*apres.eta, *apres.nu, *apres.actionneurs)
    assert lire(m, apres, "regime_reel_0") > 0.2 * regime_nominal()
    if u == 0.0:
        assert contexte(m, apres, c)["helices"][0]["T"] > 0.0           # au repos, la ligne pousse de nouveau en avant


@pytest.mark.lent
def test_drapeau_de_45_minutes_puis_reembrayage():
    """§ 5.4 : simulation complète : ligne bâbord en drapeau 45 min, navire stoppé, puis réembrayée en avant : aucune
    erreur, la ligne reprend son régime et le navire prend de l'erre."""
    m = modele(NAVIRE, jeu=True)
    c = ordres(m, pas_babord=0.0, pas_tribord=0.0)
    e = simuler(m, machine_en_service(m, c), ordres(m, pas_babord=0.0, pas_tribord=0.0, drapeau_babord=1.0), 45 * 60.0)
    assert e.discrets["machine"]["lignes"][0]["embrayage"] == "drapeau"
    assert lire(m, e, "regime_reel_0") ** 3 == 0.0, "le cas visé (cube du régime nul) n'est plus atteint en 45 min"
    reprise = ordres(m, pas_babord=0.4, pas_tribord=0.0, drapeau_babord=0.0)
    apres = simuler(m, e, reprise, 300.0)
    assert fini(*apres.eta, *apres.nu, *apres.actionneurs)
    assert apres.discrets["machine"]["lignes"][0]["embrayage"] == "embraye"
    assert lire(m, apres, "regime_reel_0") == pytest.approx(regime_nominal(), rel=0.02)
    assert apres.nu[0] > 1.0             # m/s
    assert PAS == 0.02
