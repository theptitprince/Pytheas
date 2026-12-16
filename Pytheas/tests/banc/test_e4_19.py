# ETDEL © 2026 — tests du banc d'essais : limiteur de charge à grand J du Côte d'Opale (E4-19, § 5.4 et § 5.13)
"""E4-19 : En avant toute, Demi en avant, Stop en mode combiné, navire libre ; chaque critère conforme."""

from __future__ import annotations

import pytest

from pytheas.banc_essais import essais_j4 as j4
from pytheas.banc_essais import quatre_temps as q


def test_e4_19_reserve_a_l_cote_d_opale():
    cles = {navire: [d.cle for d in q.definitions(navire)] for navire in (j4.COTE_D_OPALE, "ferry_barfleur")}
    assert "E4-19" in cles[j4.COTE_D_OPALE]
    assert "E4-19" not in cles["ferry_barfleur"]


@pytest.mark.lent
def test_e4_19_conforme():
    mesures, _ = q.essai_E4_19(j4.COTE_D_OPALE)
    jugees = [m for m in mesures if m.verdict is not None]
    assert len(jugees) == 4
    assert all(m.verdict for m in jugees), [(m.grandeur, m.valeur) for m in jugees if not m.verdict]
