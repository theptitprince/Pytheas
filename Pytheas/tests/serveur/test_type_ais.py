# ETDEL © 2026 — test du type AIS du message 5 selon le genre du navire (accents compris)
from types import SimpleNamespace

import pytest

from pytheas.serveur.flux import _charge_statique


def _type_navire(charge: str) -> int:
    """Type AIS (bits 232 à 239 du message 5, ITU-R M.1371-5) d'une charge en ASCII 6 bits."""
    bits = "".join(format((v - 8 if (v := ord(c) - 48) > 40 else v), "06b") for c in charge)
    return int(bits[232:240], 2)


@pytest.mark.parametrize("genre, attendu", [
    ("Pétrolier VLCC, navire de validation du modèle MMG", 80),   # KVLCC2 : l'accent ne doit pas faire tomber à 70
    ("Ferry ro-pax", 60),
    ("Porte-conteneurs", 70),
])
def test_type_ais_selon_le_genre(genre, attendu):
    navire = SimpleNamespace(donnees={"identite": {"nom": "ESSAI", "type": genre},
                                      "dimensions": {"Lpp": 320.0, "B": 58.0, "d": 20.8}})
    charge, _ = _charge_statique(navire, "essai")
    assert _type_navire(charge) == attendu
