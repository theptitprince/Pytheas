# ETDEL © 2026 — tests du banc d'essais : critères du banc (§ 5.13), écarts consignés en échec attendu strict
"""§ 5.13 : chaque essai du banc de la physique passe ses critères (valeurs calculées publiées, critères OMI, critères
chiffrés des essais), sur chaque navire de la bibliothèque, comme le rapport complet : campagnes J1, essais J3 (roulis),
J4 (arrêts, marche arrière, machine, modes, évitage, basse vitesse, crabe, continuité, non-régression E4-2), J5 (petits
fonds) et spirales. Le banc du pilote (§ 6.9) n'est pas de la physique. Verdicts du banc (`references.statut`) :
« conforme », « écart consigné » (à sa valeur consignée, dans sa bande), « NON CONFORME », « relevé » (sans critère, non
testé).

Un essai qui porte un écart consigné du § 5.13 est un échec attendu strict : il échoue par EcartConsigne tant que
l'écart reste dans sa bande. Une autre non-conformité du même essai, un écart sorti de sa bande ou un essai non obtenu
le font échouer pour de bon ; un écart résorbé le fait passer, donc échouer (strict) : le § 5.13 est à mettre à jour.
Tout est `lent`, sauf les campagnes J1 des maquettes (partagées avec test_empreintes).
"""

from __future__ import annotations

import pytest

from pytheas.banc_essais import essais_j3, essais_j4, essais_j5, spirale
from pytheas.banc_essais.essais_j4 import Mesure

from .conftest import CAMPAGNES, MAQUETTES, NAVIRES, cle, j1

GROUPES = tuple(dict.fromkeys(essais_j4.GROUPES + essais_j3.GROUPES + essais_j5.GROUPES + spirale.GROUPES))
# § 5.13, « Écarts consignés » : (navire, essai) → écart.
ECARTS_CONSIGNES = {
    ("kvlcc2", "J1"): "KVLCC2, giration sur tribord à l'échelle réelle (annexe A)",
    ("ferry_hiroshima_maquette", "E4-4"): "E4-4, arrêt du ferry d'Hiroshima : t_s +15 % ; y_s/L 0,00",
    ("kvlcc2", "E4-5"): "E4-5, arrêt d'urgence du KVLCC2 : 18,4 L",
    ("kvlcc2_l7", "E4-6"): "E4-6, maquette L7 : X/L 4,67 et Y/L 0,99",
    ("kvlcc2", "E4-8"): ("E4-8, machine du KVLCC2 : chute au moulinet en 13,7 s ; 5 lancements sur 12 en inversant une "
                         "machine qui tourne, 5,1 possibles de 30 à 10 bar ; montée en charge plafonnée à 72,1 tr/min"),
    ("ferry_hiroshima_maquette", "E5-5"): "E5-5, ferry d'Hiroshima en petits fonds : vitesse à 9,9 tr/s trop basse",
}


class EcartConsigne(AssertionError):
    """Écart consigné au § 5.13 retrouvé dans sa bande : l'échec attendu."""


def verifier(mesures: list[Mesure], erreur: str | None = None) -> None:
    assert erreur is None, f"essai non obtenu : {erreur}"

    def ligne(m: Mesure, statut: str) -> str:
        return f"{m.essai} — {m.grandeur} : {m.valeur} (référence {m.reference}, {m.tolerance}) : {statut}"

    statuts = [(m, m.statut) for m in mesures]
    hors = [ligne(m, s) for m, s in statuts if s == "NON CONFORME" or "résorbé" in s]
    assert not hors, "\n".join(hors)
    consignes = [ligne(m, s) for m, s in statuts if s == "écart consigné"]
    if consignes:
        raise EcartConsigne("\n".join(consignes))


def marques(navire: str, essai: str, rapide: bool) -> list:
    sortie = [] if rapide else [pytest.mark.lent]
    if (navire, essai) in ECARTS_CONSIGNES:
        sortie.append(pytest.mark.xfail(strict=True, raises=EcartConsigne, reason=ECARTS_CONSIGNES[(navire, essai)]))
    return sortie


@pytest.mark.parametrize(("navire", "variante"), [
    pytest.param(n, v, marks=marques(n, "J1", n in MAQUETTES), id=cle(n, v)) for n, v in CAMPAGNES])
def test_5_13_campagne_j1(navire, variante):
    verifier(j1(navire, variante).mesures)


def _essais():
    for navire in NAVIRES:
        definitions = [d for m in (essais_j4, essais_j3, essais_j5, spirale) for d in m.definitions(navire, GROUPES)]
        for k, d in enumerate(definitions, start=1):
            yield pytest.param(d, marks=marques(navire, d.cle, False), id=f"{navire}-{d.cle}-{k}")


@pytest.mark.parametrize("definition", list(_essais()))
def test_5_13_essai(definition):
    r = essais_j4.executer(definition)
    verifier(r.mesures, r.erreur)
