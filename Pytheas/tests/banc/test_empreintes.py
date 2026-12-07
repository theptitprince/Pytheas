# ETDEL © 2026 — tests du banc d'essais : non-régression au bit près par les empreintes du banc (§ 5, § 5.9)
"""§ 5 : « Un ajout de modèle qui ne concerne pas un navire validé laisse son calcul identique au bit près. Contrôle :
empreintes du banc (`banc_essais/empreintes.py`) ».

Les empreintes de référence des campagnes J1 de chaque navire de la bibliothèque (point d'autopropulsion, girations,
zig-zag, lignes d'arbres, propulseurs, tableau de conformité, actionneurs compris) sont relevées sur la physique jugée
bonne par ETDEL et écrites dans `empreintes_reference.json`. Elles ne valent que sur la même machine, avec les mêmes
versions de Python et de numpy (§ 4.8). Un changement de physique voulu, chiffré au banc et signalé (règle 1), se
relève ensuite, depuis le dossier tests et le dépôt Pytheas importable :

    python -m banc.test_empreintes

Ailleurs : § 5.3 (coque de basse vitesse et quatre quadrants sans effet sur J1) : essai E4-2 du banc (test_criteres)
et tests/hydro/test_coque.py ; § 5.9 sur la dérivée de l'état : tests/hydro/test_petits_fonds.py.
"""

from __future__ import annotations

import functools
import json
import math
import platform
from pathlib import Path

import numpy as np
import pytest

from pytheas.banc_essais import arriere as ar
from pytheas.banc_essais import empreintes
from pytheas.banc_essais import essais_j4 as j4
from pytheas.banc_essais.campagne import BARRE_GIRATION, MODULES_HORS_REFERENCE
from pytheas.banc_essais.essais_j5 import environnement_fond
from pytheas.banc_essais.manoeuvres import point_autopropulsion, simuler_giration, vitesse_essai

from .conftest import CAMPAGNES, cle, j1, lent_sauf_maquettes

REFERENCE = Path(__file__).with_name("empreintes_reference.json")


def plateforme() -> dict[str, str]:
    return {"python": platform.python_version(), "numpy": np.__version__}


@functools.cache
def reference() -> dict:
    return json.loads(REFERENCE.read_text(encoding="utf-8"))


@pytest.mark.parametrize(("navire", "variante"), [
    pytest.param(n, v, marks=lent_sauf_maquettes(n), id=cle(n, v)) for n, v in CAMPAGNES])
def test_5_campagne_j1_identique_au_bit_pres(navire, variante):
    attendue = reference()["campagnes"].get(cle(navire, variante))
    assert attendue is not None, f"aucune empreinte de référence pour {cle(navire, variante)} : la relever"
    ecarts = empreintes.differences(j1(navire, variante).empreinte, attendue)
    assert not ecarts, (f"rubriques changées : {', '.join(e.split(' : ')[0] for e in ecarts)} ; référence relevée "
                        f"sous Python {reference()['python']}, numpy {reference()['numpy']}, essai sous {plateforme()}")


# --- § 5.9 : en eau profonde, calcul identique au bit près au calcul sans le module (J1 et J4) -------------------------
L7 = "kvlcc2_l7"


def manoeuvres_l7(h_T: float, avec_module: bool) -> list[str]:
    """Maquette L7 du KVLCC2, régime imposé : point d'autopropulsion, giration 35° sur tribord jusqu'à 180° de cap (J1),
    puis depuis le même point hélice renversée au régime opposé jusqu'à l'arrêt (J4, comme l'E4-6), fond uniforme à
    h/T. Rend l'empreinte du régime et des deux séries."""
    m = j4.modele(L7, True, MODULES_HORS_REFERENCE + (() if avec_module else ("petits_fonds",)))
    assert ("petits_fonds" in {module.nom for module in m.modules}) == avec_module
    env = environnement_fond(L7, h_T)
    Lpp, _ = j4.dimensions(L7)
    U0 = vitesse_essai(j4.donnees(L7))
    p = point_autopropulsion(m, U0, regime_depart=U0 / float(j4.donnees(L7)["helices"][0]["D_P"]), env=env,
                             helices=j4.helices(L7), safrans=j4.safrans(L7))
    giration = simuler_giration(m, p, U0, Lpp, BARRE_GIRATION, cap_arret=math.pi, env=env)
    arret = ar.simuler(m, p.etat, [(0.0, j4.ordres_fpp(L7, -p.regime))], 120.0, env, arret=j4.arret_u_nul)
    assert arret.rec.nu[-1, 0] <= 0.0                                     # l'arrêt est atteint
    return [p.regime.hex(), *empreintes.empreinte_enregistrement(giration),
            *empreintes.empreinte_enregistrement(arret.rec)]


def test_5_9_eau_profonde_j1_et_j4_identiques_au_bit_pres_au_calcul_sans_module():
    """« En eau profonde (hauteurs infinies ou h/T ≥ 4), le calcul est identique au bit près au calcul sans module
    (empreintes J1 et J4) » ; garde : à h/T = 1,5, le module change la trajectoire."""
    sans_module = manoeuvres_l7(math.inf, False)
    assert manoeuvres_l7(math.inf, True) == sans_module
    assert manoeuvres_l7(4.0, True) == sans_module
    assert manoeuvres_l7(1.5, True) != sans_module


def relever() -> None:
    """Écrit les empreintes de référence de toutes les campagnes J1 de la bibliothèque."""
    campagnes = {}
    for navire, variante in CAMPAGNES:
        print(f"{cle(navire, variante)}…", flush=True)
        campagnes[cle(navire, variante)] = j1(navire, variante).empreinte
    REFERENCE.write_text(json.dumps({**plateforme(), "campagnes": campagnes}, indent=1, sort_keys=True,
                                    ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"{REFERENCE} : {len(campagnes)} campagnes")


if __name__ == "__main__":
    relever()
