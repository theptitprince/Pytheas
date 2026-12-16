# ETDEL © 2026 — test de non-régression : départ de l'enveloppe de charge du mode combiné à la charge réelle
"""§ 5.4, question 9 : au Stop établi en mode combiné, l'enveloppe de charge repose sur la charge réelle (elle se
posait à charge + marge + pente·tau_charge, 0,18 au-dessus) ; à l'ordre, elle en part et monte à la pente du programme
MaK (0,40 en 50 s), sans avance."""

from __future__ import annotations

import pytest

from .conftest import PAS, contexte, en_service, lire, modele, ordres, simuler, vitesse_tenue


@pytest.mark.parametrize("nom", ("ferry_cote_d_opale", "ferry_pride_of_kent"))
def test_enveloppe_part_de_la_charge_reelle(nom):
    m = modele(nom, jeu=True)
    p = next(x for x in m.modules if x.nom == "machine").p
    mt, c = vitesse_tenue(m), ordres(m, pas=1.0, mode=0.0)
    e = en_service(m, ordres(m, pas=0.0, mode=0.0))
    charge0 = abs(contexte(mt, e, c)["helices"][0]["puissance"]) / p.puissance_max
    assert lire(mt, e, "charge_admise_0") == pytest.approx(charge0, abs=1e-3)
    pente = p.pente_charge(0.3, False)
    t50 = []

    def suivi(t, e):
        assert lire(mt, e, "charge_admise_0") <= charge0 + pente * t + 1e-3
        if not t50 and abs(contexte(mt, e, c)["helices"][0]["puissance"]) / p.puissance_max >= 0.5:
            t50.append(t)

    simuler(mt, e, c, 60.0, suivi)
    assert t50 and t50[0] >= (0.5 - charge0) / pente - PAS
