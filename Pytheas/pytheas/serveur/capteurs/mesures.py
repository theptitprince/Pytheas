# ETDEL © 2026 — capteurs : vérité du serveur → dictionnaire des mesures des instruments en service (J9a)
"""Mesures des instruments de navigation (J9a ; cahier des charges § 6.2).

`mesurer(verite, instruments, declinaison, deviation)` rend, pour chaque instrument en service, le dictionnaire de
ses mesures (unités SI, angles en rad dans [0, 2π[ sauf mention, None : sans objet), plus « barre » toujours
(indicateur d'angle de barre, RSA). Valeurs publiées sans bruit, biais, latence ni panne : ils viennent en J16.

Vérité attendue (construite par publication.py) : lat, lon (deg), cap_vrai (rad), r (rad/s), u, v (m/s, fond,
repère navire horizontal), u_r, v_r (relatives à l'eau), vitesse_fond (m/s), route_fond (rad ou None), gite,
assiette (rad), sondes [avant, arriere] (m sous la quille ou None), tirants [avant, arriere] (m), vent_vitesse (m/s),
vent_direction (rad vraie d'où il vient), x_loch_avant, x_loch_arriere (m, repère navire), barres [rad], utc
(datetime UTC ou None).

Conventions (cahier des charges, § 4.7) : x avant, y tribord, z bas ; r > 0 abattée sur tribord ; gîte > 0 sur tribord ;
assiette > 0 l'avant se lève ; barre > 0 à tribord.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from typing import Any

from pytheas.commun.protocole import INSTRUMENTS
from pytheas.serveur.capteurs.anemometre import vent_apparent, vent_vrai_a_bord
from pytheas.serveur.capteurs.compas import angle_0_2pi, angle_signe, cap_compas

# Route fond sans objet sous cette vitesse fond (Protocole.VITESSE_ROUTE_MIN, protocole du serveur).
VITESSE_ROUTE_MIN = 0.01  # m/s
# Qualité du point GPS publiée (champ 6 de GGA, NMEA 0183 : 1 = point GPS autonome). Pas de DGPS simulé en J9a.
QUALITE_GPS = 1


def secondes_utc(date: datetime | None) -> float | None:
    """Secondes depuis 1970-01-01T00:00Z (float) ; une date naïve est lue en UTC ; None → None."""
    if date is None:
        return None
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    return date.timestamp()


def mesure_gps(verite: Mapping[str, Any]) -> dict[str, Any]:
    """Récepteur GNSS : position au bit près de la vérité (antenne au point de référence en J9a), vitesse et route
    fond, heure UTC."""
    sog = float(verite["vitesse_fond"])
    route = verite.get("route_fond")
    cog = None if (route is None or sog < VITESSE_ROUTE_MIN) else angle_0_2pi(float(route))
    return {"lat": verite["lat"], "lon": verite["lon"], "sog": sog, "cog": cog, "utc": secondes_utc(verite.get("utc")),
            "qualite": QUALITE_GPS}


def mesure_gyro(verite: Mapping[str, Any]) -> dict[str, Any]:
    """Gyrocompas et indicateur de taux de giration : cap vrai, r (> 0 abattée sur tribord)."""
    return {"cap": angle_0_2pi(float(verite["cap_vrai"])), "rot": float(verite["r"])}


def mesure_magnetique(verite: Mapping[str, Any], declinaison: float,
                      deviation: tuple[float, float, float, float, float]) -> dict[str, Any]:
    """Compas magnétique (transmetteur) : cap compas lu sur la rose, déviation à ce cap, déclinaison de la zone."""
    zeta, delta = cap_compas(float(verite["cap_vrai"]) - declinaison, deviation)
    return {"cap": zeta, "deviation": angle_signe(delta), "declinaison": float(declinaison)}


def mesure_loch(verite: Mapping[str, Any]) -> dict[str, Any]:
    """Loch Doppler bi-axe à deux transducteurs dans le plan diamétral, d'abscisses x_loch_avant et x_loch_arriere :
    vitesse d'un point P de l'axe = (u, v + r·x_P) (z bas : ω × OP = r·x_P vers tribord). Eau : u_r, v_r ;
    fond : u, v."""
    r = float(verite["r"])
    x_av = float(verite["x_loch_avant"])
    x_ar = float(verite["x_loch_arriere"])
    u_r, v_r = float(verite["u_r"]), float(verite["v_r"])
    u, v = float(verite["u"]), float(verite["v"])
    return {"u_eau": u_r, "v_eau_avant": v_r + r * x_av, "v_eau_arriere": v_r + r * x_ar,
            "u_fond": u, "v_fond_avant": v + r * x_av, "v_fond_arriere": v + r * x_ar}


def _element(liste: Any, indice: int) -> float | None:
    if liste is None or len(liste) <= indice or liste[indice] is None:
        return None
    return float(liste[indice])


def mesure_sondeur(verite: Mapping[str, Any]) -> dict[str, Any]:
    """Sondeur à deux transducteurs au ras de la quille : distance au fond sous chacun (None : pas d'écho)."""
    sondes = verite.get("sondes")
    tirants = verite.get("tirants")
    # Fond plus haut que la quille : le sondeur lit 0,0, jamais une distance négative (§ 6.8) ; −0,0 compris.
    avant, arriere = (0.0 if s is not None and s <= 0.0 else s for s in (_element(sondes, 0), _element(sondes, 1)))
    return {"avant": avant, "arriere": arriere,
            "tirant_avant": _element(tirants, 0), "tirant_arriere": _element(tirants, 1)}


def mesure_clinometre(verite: Mapping[str, Any]) -> dict[str, Any]:
    """Clinomètre : gîte (> 0 sur tribord), assiette (> 0 l'avant se lève)."""
    return {"gite": float(verite["gite"]), "assiette": float(verite["assiette"])}


def mesure_anemometre(verite: Mapping[str, Any], gps: Mapping[str, Any] | None, gyro: Mapping[str, Any] | None,
                      loch: Mapping[str, Any] | None) -> dict[str, Any]:
    """Anémomètre : vent apparent mesuré ; vent vrai calculé à partir des mesures (gyro + GPS, à défaut loch)."""
    angle, vitesse = vent_apparent(float(verite["vent_vitesse"]), float(verite["vent_direction"]),
                                   float(verite["cap_vrai"]), float(verite["u"]), float(verite["v"]))
    resultat: dict[str, Any] = {"apparent_angle": angle, "apparent_vitesse": vitesse,
                                "vrai_angle": None, "vrai_vitesse": None, "vrai_direction": None}
    vitesse_ne = _vitesse_navire_nord_est(verite, gps, gyro, loch)
    if gyro is not None and vitesse_ne is not None:
        vrai_angle, vrai_vitesse, direction = vent_vrai_a_bord(angle, vitesse, gyro["cap"], *vitesse_ne)
        resultat.update(vrai_angle=vrai_angle, vrai_vitesse=vrai_vitesse, vrai_direction=direction)
    return resultat


def _vitesse_navire_nord_est(verite: Mapping[str, Any], gps: Mapping[str, Any] | None,
                             gyro: Mapping[str, Any] | None, loch: Mapping[str, Any] | None
                             ) -> tuple[float, float] | None:
    """Vitesse du navire (Nord, Est) telle que le calculateur de vent la connaît : GPS (SOG, COG) ; sinon loch
    (vitesse surface ramenée au milieu du navire, x = 0, par interpolation linéaire entre les deux transducteurs,
    orientée par le cap gyro) ; None sans l'un ni l'autre."""
    if gps is not None:
        if gps["cog"] is None:
            return 0.0, 0.0           # sous 0,01 m/s, route sans objet : navire tenu pour stoppé
        return gps["sog"] * math.cos(gps["cog"]), gps["sog"] * math.sin(gps["cog"])
    if loch is not None and gyro is not None:
        x_av = float(verite["x_loch_avant"])
        x_ar = float(verite["x_loch_arriere"])
        if x_av != x_ar:
            v_milieu = loch["v_eau_avant"] + (loch["v_eau_arriere"] - loch["v_eau_avant"]) * (0.0 - x_av) / (x_ar - x_av)
        else:
            v_milieu = loch["v_eau_avant"]
        u_m = loch["u_eau"]
        cap = gyro["cap"]
        return (u_m * math.cos(cap) - v_milieu * math.sin(cap), u_m * math.sin(cap) + v_milieu * math.cos(cap))
    return None


def mesurer(verite: Mapping[str, Any], instruments: Iterable[str], declinaison: float,
            deviation: tuple[float, float, float, float, float]) -> dict[str, dict[str, Any]]:
    """Dictionnaire des mesures : une clé par instrument en service (sauf « ais », qui n'a pas de mesure propre ici :
    ses messages se construisent par pytheas.commun.nmea), plus « barre » toujours.

    declinaison : rad (> 0 Est) ; deviation : coefficients (A, B, C, D, E) en rad de la courbe de déviation.
    ValueError pour un nom d'instrument inconnu."""
    en_service = set(instruments)
    inconnus = en_service.difference(INSTRUMENTS)
    if inconnus:
        raise ValueError(f"instruments inconnus : {sorted(inconnus)}")
    mesures: dict[str, dict[str, Any]] = {}
    # shortcut: GPS 1 et GPS 2 (GYRO 1 et GYRO 2) donnent la même mesure tant que les capteurs sont parfaits ; une
    # mesure par capteur, avec son générateur et ses pannes (et son antenne pour le GPS), à J16 (0.36.0).
    for nom in ("gps1", "gps2"):
        if nom in en_service:
            mesures[nom] = mesure_gps(verite)
    for nom in ("gyro1", "gyro2"):
        if nom in en_service:
            mesures[nom] = mesure_gyro(verite)
    if "magnetique" in en_service:
        mesures["magnetique"] = mesure_magnetique(verite, declinaison, deviation)
    if "loch" in en_service:
        mesures["loch"] = mesure_loch(verite)
    if "sondeur" in en_service:
        mesures["sondeur"] = mesure_sondeur(verite)
    if "anemometre" in en_service:
        # 0.31.0 : le calculateur de vent prend le premier GPS et le premier gyro en service.
        mesures["anemometre"] = mesure_anemometre(verite, mesures.get("gps1") or mesures.get("gps2"),
                                                  mesures.get("gyro1") or mesures.get("gyro2"), mesures.get("loch"))
    if "clinometre" in en_service:
        mesures["clinometre"] = mesure_clinometre(verite)
    mesures["barre"] = {"barres": [float(b) for b in verite.get("barres") or []]}
    return mesures
