# ETDEL © 2026 — taille du message « navires » : un trafic nombreux tient dans une ligne TCP du protocole
from __future__ import annotations

from .conftest import JOUES

# Trafic en nombre (docs/20_instruments.md, essai de l'ARPA du 14/11/2026 : scénario de 60 navires).
NAVIRES_TRAFIC = 60
# Champ radars du chantier radar : environ 120 o par navire (mesure du 15/11/2026), pas encore dans main.
MARGE_RADAR = 120


def test_trafic_nombreux_tient_dans_une_ligne(publie):
    from pytheas.commun.protocole import TAILLE_MAX_LIGNE, encoder_ligne

    plus_lourd = max(JOUES, key=lambda nom: len(encoder_ligne({"type": "navires", "navires": [publie(nom, False)]})))
    message = {"type": "navires", "navires": [{**publie(plus_lourd, False), "nom": f"trafic_{i:03d}"}
                                              for i in range(NAVIRES_TRAFIC)]}
    taille = len(encoder_ligne(message)) + NAVIRES_TRAFIC * MARGE_RADAR
    assert taille <= TAILLE_MAX_LIGNE, f"{NAVIRES_TRAFIC} × {plus_lourd} : {taille} o"
