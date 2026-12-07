# ETDEL © 2026 — tests des capteurs : vérité d'un navire telle que les capteurs la reçoivent (fixture locale)
"""Fixtures des tests de `pytheas/serveur/capteurs/` (docs/20_instruments.md § 6.2)."""

from __future__ import annotations

import math
from datetime import datetime, timezone

import pytest


@pytest.fixture
def verite():
    """Fabrique de la vérité d'un navire donnée aux capteurs (SI, radians) ; chaque champ se remplace. Vitesses sur
    l'eau, vitesse et route fond suivent cap_vrai, u et v quand elles ne sont pas données (ni courant, ni dérive)."""
    def fabrique(**champs):
        v = {"lat": 49.4567891, "lon": 0.1234567, "cap_vrai": math.radians(57.0), "r": 0.0, "u": 5.0, "v": 0.0,
             "gite": 0.0, "assiette": 0.0, "sondes": [12.34, 5.6], "tirants": [6.4, 6.4],
             "vent_vitesse": 0.0, "vent_direction": 0.0, "x_loch_avant": 100.0, "x_loch_arriere": -100.0,
             "barres": [0.0], "utc": datetime(2026, 11, 10, 12, 0, 0, tzinfo=timezone.utc)}
        v.update(champs)
        v.setdefault("u_r", v["u"])
        v.setdefault("v_r", v["v"])
        v.setdefault("vitesse_fond", math.hypot(v["u"], v["v"]))
        v.setdefault("route_fond", v["cap_vrai"] + math.atan2(v["v"], v["u"]))
        return v
    return fabrique
