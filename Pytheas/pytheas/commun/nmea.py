# ETDEL © 2026 — NMEA 0183, datagrammes IEC 61162-450 et AIS (ITU-R M.1371) : écriture et lecture des mesures
"""Phrases NMEA 0183 des instruments, datagrammes IEC 61162-450, messages AIS 1 et 5, et lecteur (J9a).

Écriture : dictionnaire des mesures (`pytheas.serveur.capteurs.mesurer`, SI) → phrases NMEA 0183 v4.11
(unités marines : nœuds, degrés, mètres) → datagrammes UDP IEC 61162-450 (en-tête « UdPbC\\0 », bloc d'étiquette
`\\s:<source>,n:<ligne>*hh\\`) ou forme 0183 brute (phrases seules, CR LF).
Lecture : datagramme (450 ou brut) → phrases dont les sommes de contrôle sont justes → dictionnaire des mesures (SI,
None : sans objet), cibles AIS. Le lecteur du poste (Phileas/reseau/nmea.gd) lit de la même façon ; les trames
d'exemple communes sont dans pytheas/commun/exemples_nmea/.

Phrases, émetteurs (talker) et sources du bloc d'étiquette (0.31.0 : GPS 1 et 2, GYRO 1 et 2, § 6.5) :
    GP0001 / GP0002 : GGA, RMC, VTG, ZDA (GPS 1 / GPS 2)  HE0001 / HE0002 : HDT, ROT (GYRO 1 / GYRO 2)
    HC0001 : HDG (compas magnétique transmetteur)          VD0001 : VBW (loch Doppler)
    SD0001 : DPT, DBT transducteur avant                   SD0002 : DPT, DBT transducteur arrière
    WI0001 : MWV (R et T), MWD (anémomètre)                II0001 : RSA (angles de barre), XDR (tangage, roulis)
    AI0001 : !AIVDO (navire propre), !AIVDM (autres navires)
Clés des mesures : noms des instruments du protocole (gps1, gps2, gyro1, gyro2, magnetique…) ; la forme 0183 brute,
sans source, ne porte que GPS 1, GYRO 1 et le transducteur avant du sondeur (et se lit comme telle).
Conventions de signe (NMEA 0183 v4.11 et notes) : ROT négatif = l'avant vient sur bâbord ; RSA négatif = barre à
bâbord ; HDG : cap capteur (cap compas), déviation et déclinaison avec E/W (cap magnétique = cap compas + déviation
Est ; cap vrai = magnétique + déclinaison Est) ; VBW transversale négative = vers bâbord, longitudinale négative =
en arrière ; DPT : profondeur sous le transducteur et décalage positif = distance du transducteur à la flottaison
(= tirant d'eau : profondeur sous la surface = profondeur + décalage) ; XDR (convention choisie, voir la note
docs : type A, degrés) : PTCH > 0 l'avant se lève, ROLL > 0 gîte sur tribord (bâbord qui se lève).
"""

from __future__ import annotations

import hashlib
import math
import unicodedata
from calendar import timegm
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime, timedelta, timezone
from functools import reduce
from typing import Any

# --- Unités (définitions exactes) ---
NOEUD = 1852.0 / 3600.0     # m/s (mille marin international de 1 852 m, BIPM)
PIED = 0.3048               # m (pied international, 1959)
BRASSE = 1.8288             # m (6 pieds)

# --- Décimales des champs (précision utile ; formats « x.x » de la NMEA 0183 v4.11, nombre de décimales libre) ---
DECIMALES_MINUTES = 5        # position : 1/100 000 de minute (≈ 1,9 cm en latitude)
DECIMALES_HEURE = 2          # heure UTC au centième de seconde
DECIMALES_VITESSE = 2        # nœuds au centième
DECIMALES_CAP = 2            # caps, routes, déviation, déclinaison : centième de degré
DECIMALES_ROT = 2            # °/min au centième
DECIMALES_VENT = 1           # angles et direction du vent : dixième de degré (résolution courante des anémomètres)
DECIMALES_PROFONDEUR = 2     # mètres au centimètre (pieds et brasses : 2 décimales aussi)
DECIMALES_BARRE = 1          # angle de barre au dixième de degré
DECIMALES_INCLINAISON = 2    # tangage et roulis au centième de degré

# Tolérances de relecture (demi-résolution du champ, en SI, avec une petite marge d'arrondi) : servent aux essais et
# sont écrites dans les JSON des trames d'exemple.
_TOLERANCES_GPS = {"lat": 1e-7, "lon": 1e-7, "sog": 0.0026, "cog": 9e-5, "utc": 0.0051, "qualite": 0.0}
_TOLERANCES_GYRO = {"cap": 9e-5, "rot": 1.5e-6}
TOLERANCES = {
    "gps1": _TOLERANCES_GPS, "gps2": _TOLERANCES_GPS, "gyro1": _TOLERANCES_GYRO, "gyro2": _TOLERANCES_GYRO,
    "magnetique": {"cap": 9e-5, "deviation": 9e-5, "declinaison": 9e-5},
    "loch": {"u_eau": 0.0026, "v_eau_avant": 0.0026, "v_eau_arriere": 0.0026, "u_fond": 0.0026,
             "v_fond_avant": 0.0026, "v_fond_arriere": 0.0026},
    "sondeur": {"avant": 0.0051, "arriere": 0.0051, "tirant_avant": 0.0051, "tirant_arriere": 0.0051},
    "anemometre": {"apparent_angle": 8.8e-4, "apparent_vitesse": 0.0026, "vrai_angle": 8.8e-4,
                   "vrai_vitesse": 0.0026, "vrai_direction": 8.8e-4},
    "clinometre": {"gite": 9e-5, "assiette": 9e-5},
    "barre": {"barres": 8.8e-4},
}
CLES = {instrument: tuple(cles) for instrument, cles in TOLERANCES.items()}

# --- Sources (IEC 61162-450 : talker de l'émetteur + numéro d'instance sur 4 chiffres) ---
SOURCE_GPS1 = "GP0001"
SOURCE_GPS2 = "GP0002"
SOURCE_GYRO1 = "HE0001"
SOURCE_GYRO2 = "HE0002"
SOURCE_MAGNETIQUE = "HC0001"
SOURCE_LOCH = "VD0001"
SOURCE_SONDEUR_AVANT = "SD0001"
SOURCE_SONDEUR_ARRIERE = "SD0002"
SOURCE_ANEMOMETRE = "WI0001"
SOURCE_INTEGRE = "II0001"
SOURCE_AIS = "AI0001"
SOURCES_CAPTEURS = {"gps1": SOURCE_GPS1, "gps2": SOURCE_GPS2, "gyro1": SOURCE_GYRO1, "gyro2": SOURCE_GYRO2}

# --- Périodes d'émission (s) — ESTIME, d'après l'usage courant des équipements (note docs/recherches/
# j9a_capteurs_nmea.md, § 4) ; multiples du pas de 20 ms. ---
PERIODES = {
    "GGA": 1.0, "RMC": 1.0, "VTG": 1.0, "ZDA": 1.0,    # ESTIME : récepteurs GNSS marins, 1 Hz par défaut
    "HDT": 0.1, "ROT": 0.1,                            # ESTIME : sortie cap des gyros vers radar et ECDIS, 10 Hz
    "HDG": 0.1,                                        # ESTIME : compas transmetteur, source de cap de secours
                                                       # (pilote, radar) : même cadence que le gyro
    "VBW": 0.5,                                        # ESTIME : lochs Doppler, 1 à 2 Hz ; 2 Hz retenu
    "DPT": 1.0, "DBT": 1.0,                            # ESTIME : sondeurs, cadence d'impulsion ~1 Hz en petits fonds
    "MWV": 0.5,                                        # ESTIME : anémomètres, 1 à 2 Hz ; 2 Hz retenu
    "MWD": 1.0,                                        # ESTIME : vent vrai calculé, 1 Hz
    "RSA": 0.1,                                        # ESTIME : indicateur d'angle de barre, 10 Hz (suivi à l'œil)
    "XDR": 0.2,                                        # ESTIME : clinomètre, 5 Hz (≥ 25 points par roulis de 5 s)
}
PHRASES_INSTRUMENT = {
    "gps1": ("GGA", "RMC", "VTG", "ZDA"),
    "gps2": ("GGA", "RMC", "VTG", "ZDA"),
    "gyro1": ("HDT", "ROT"),
    "gyro2": ("HDT", "ROT"),
    "magnetique": ("HDG",),
    "loch": ("VBW",),
    "sondeur": ("DPT", "DBT"),
    "anemometre": ("MWV", "MWD"),
    "clinometre": ("XDR",),
    "barre": ("RSA",),
}

# --- IEC 61162-450 ---
ENTETE_450 = b"UdPbC\x00"    # en-tête des datagrammes de phrases (IEC 61162-450 éd. 2, 2018)
LIGNE_MAX = 999              # compteur de lignes n: de 1 à 999, cyclique
GROUPE_MAX = 99              # identifiant de groupe g: cyclique (choix)
LONGUEUR_PHRASE_MAX = 82     # caractères, « $ » ou « ! » et CR LF compris (NMEA 0183 v4.11)

TYPES_VENT = {"R": "apparent", "T": "vrai"}


# =====================================================================================================================
# Champs et phrases
# =====================================================================================================================

def somme_controle(corps: str) -> str:
    """Somme de contrôle NMEA : OU exclusif des octets entre « $ » ou « ! » (exclus) et « * » (exclu), deux chiffres
    hexadécimaux majuscules."""
    return f"{reduce(lambda a, b: a ^ b, corps.encode('ascii'), 0):02X}"


def phrase(corps: str, debut: str = "$") -> str:
    """Phrase complète sans CR LF : début, corps, « * », somme de contrôle."""
    return f"{debut}{corps}*{somme_controle(corps)}"


def _fini(x: Any) -> bool:
    return x is not None and math.isfinite(float(x))


def _nombre(x: float | None, decimales: int) -> str:
    """Champ numérique à `decimales` décimales ; vide si sans objet ; pas de « -0.00 »."""
    if not _fini(x):
        return ""
    texte = f"{float(x):.{decimales}f}"
    if texte.startswith("-") and float(texte) == 0.0:
        texte = texte[1:]
    return texte


def _degres_0_360(angle: float | None, decimales: int) -> str:
    """Angle (rad) en degrés dans [0, 360[, arrondi d'abord (359,996 → 0.00)."""
    if not _fini(angle):
        return ""
    return _nombre(round(math.degrees(float(angle)), decimales) % 360.0, decimales)


def _position(valeur: float | None, largeur: int, positif: str, negatif: str) -> tuple[str, str]:
    """Latitude (largeur 2) ou longitude (3) en ddmm.mmmmm / dddmm.mmmmm et hémisphère."""
    if not _fini(valeur):
        return "", ""
    absolue = abs(float(valeur))
    degres = int(absolue)
    minutes = round((absolue - degres) * 60.0, DECIMALES_MINUTES)
    if minutes >= 60.0:
        degres += 1
        minutes = 0.0
    return f"{degres:0{largeur}d}{minutes:0{3 + DECIMALES_MINUTES}.{DECIMALES_MINUTES}f}", \
        (positif if valeur >= 0 else negatif)


def _date_heure(utc: float | None) -> tuple[datetime, int] | None:
    """(date UTC à la seconde, centièmes) de l'heure arrondie au centième."""
    if not _fini(utc):
        return None
    centiemes = round(float(utc) * 100.0)
    secondes, cs = divmod(centiemes, 100)
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=secondes), cs


def _heure(utc: float | None) -> str:
    dh = _date_heure(utc)
    if dh is None:
        return ""
    d, cs = dh
    return f"{d.hour:02d}{d.minute:02d}{d.second:02d}.{cs:02d}"


def _noeuds(vitesse: float | None) -> str:
    return _nombre(None if not _fini(vitesse) else float(vitesse) / NOEUD, DECIMALES_VITESSE)


def _est_ouest(angle: float | None) -> tuple[str, str]:
    if not _fini(angle):
        return "", ""
    return _nombre(abs(math.degrees(float(angle))), DECIMALES_CAP), ("E" if angle >= 0 else "W")


def phrase_gga(gps: Mapping[str, Any]) -> str:
    """GGA : heure, position, qualité ; satellites, HDOP, altitude et séparation du géoïde laissés vides (non
    simulés en J9a, rien d'inventé)."""
    lat, ns = _position(gps.get("lat"), 2, "N", "S")
    lon, ew = _position(gps.get("lon"), 3, "E", "W")
    qualite = str(int(gps.get("qualite") or 0)) if lat else "0"
    return phrase(f"GPGGA,{_heure(gps.get('utc'))},{lat},{ns},{lon},{ew},{qualite},,,,,,,,")


def phrase_rmc(gps: Mapping[str, Any]) -> str:
    """RMC (v4.11) : heure, état, position, SOG (nœuds), COG (vraie), date, variation (vide), mode A (autonome),
    état de navigation V (le récepteur ne fournit pas d'indication d'intégrité)."""
    lat, ns = _position(gps.get("lat"), 2, "N", "S")
    lon, ew = _position(gps.get("lon"), 3, "E", "W")
    etat = "A" if lat and lon else "V"
    dh = _date_heure(gps.get("utc"))
    date = f"{dh[0].day:02d}{dh[0].month:02d}{dh[0].year % 100:02d}" if dh else ""
    return phrase(f"GPRMC,{_heure(gps.get('utc'))},{etat},{lat},{ns},{lon},{ew},{_noeuds(gps.get('sog'))},"
                  f"{_degres_0_360(gps.get('cog'), DECIMALES_CAP)},{date},,,{'A' if etat == 'A' else 'N'},V")


def phrase_vtg(gps: Mapping[str, Any]) -> str:
    """VTG : COG vraie, COG magnétique (vide), SOG en nœuds et en km/h, mode A."""
    sog = gps.get("sog")
    kmh = _nombre(None if not _fini(sog) else float(sog) * 3.6, DECIMALES_VITESSE)
    return phrase(f"GPVTG,{_degres_0_360(gps.get('cog'), DECIMALES_CAP)},T,,M,{_noeuds(sog)},N,{kmh},K,A")


def phrase_zda(gps: Mapping[str, Any]) -> str:
    """ZDA : heure, jour, mois, année, fuseau local 00 00 (UTC)."""
    dh = _date_heure(gps.get("utc"))
    if dh is None:
        return phrase("GPZDA,,,,,,")
    d = dh[0]
    return phrase(f"GPZDA,{_heure(gps.get('utc'))},{d.day:02d},{d.month:02d},{d.year:04d},00,00")


def phrase_hdt(gyro: Mapping[str, Any]) -> str:
    return phrase(f"HEHDT,{_degres_0_360(gyro.get('cap'), DECIMALES_CAP)},T")


def phrase_rot(gyro: Mapping[str, Any]) -> str:
    """ROT en °/min (négatif : l'avant vient sur bâbord), état A."""
    rot = gyro.get("rot")
    valeur = _nombre(None if not _fini(rot) else math.degrees(float(rot)) * 60.0, DECIMALES_ROT)
    return phrase(f"HEROT,{valeur},{'A' if valeur else 'V'}")


def phrase_hdg(magnetique: Mapping[str, Any]) -> str:
    """HDG : cap capteur (cap compas), déviation E/W, déclinaison (variation) E/W."""
    dev, dev_ew = _est_ouest(magnetique.get("deviation"))
    var, var_ew = _est_ouest(magnetique.get("declinaison"))
    return phrase(f"HCHDG,{_degres_0_360(magnetique.get('cap'), DECIMALES_CAP)},{dev},{dev_ew},{var},{var_ew}")


def phrase_vbw(loch: Mapping[str, Any]) -> str:
    """VBW (v3.0 et suivantes) : vitesses longitudinale et transversale sur l'eau (transducteur avant), état ;
    sur le fond, état ; transversale arrière sur l'eau, état ; transversale arrière sur le fond, état."""
    def paire(*valeurs):
        champs = [_noeuds(v) for v in valeurs]
        return champs, ("A" if all(champs) else "V")
    (ue, ve), etat_eau = paire(loch.get("u_eau"), loch.get("v_eau_avant"))
    (uf, vf), etat_fond = paire(loch.get("u_fond"), loch.get("v_fond_avant"))
    (ve_ar,), etat_eau_ar = paire(loch.get("v_eau_arriere"))
    (vf_ar,), etat_fond_ar = paire(loch.get("v_fond_arriere"))
    return phrase(f"VDVBW,{ue},{ve},{etat_eau},{uf},{vf},{etat_fond},{ve_ar},{etat_eau_ar},{vf_ar},{etat_fond_ar}")


def phrase_dpt(profondeur: float | None, tirant: float | None) -> str:
    """DPT : profondeur sous le transducteur (m ; vide : pas d'écho), décalage (+ tirant d'eau), échelle (vide)."""
    return phrase(f"SDDPT,{_nombre(profondeur, DECIMALES_PROFONDEUR)},{_nombre(tirant, DECIMALES_PROFONDEUR)},")


def phrase_dbt(profondeur: float | None) -> str:
    """DBT : profondeur sous le transducteur en pieds, mètres, brasses."""
    if not _fini(profondeur):
        return phrase("SDDBT,,f,,M,,F")
    p = float(profondeur)
    return phrase(f"SDDBT,{_nombre(p / PIED, DECIMALES_PROFONDEUR)},f,{_nombre(p, DECIMALES_PROFONDEUR)},M,"
                  f"{_nombre(p / BRASSE, DECIMALES_PROFONDEUR)},F")


def phrase_mwv(angle: float | None, vitesse: float | None, reference: str) -> str:
    """MWV : angle relatif à l'avant (0 à 359,9°), référence R (apparent) ou T (vrai, calculé), vitesse en nœuds,
    état A (V si la vitesse manque)."""
    v = _noeuds(vitesse)
    return phrase(f"WIMWV,{_degres_0_360(angle, DECIMALES_VENT)},{reference},{v},N,{'A' if v else 'V'}")


def phrase_mwd(direction: float | None, vitesse: float | None) -> str:
    """MWD : direction vraie d'où vient le vent, magnétique (vide), vitesse en nœuds et en m/s."""
    return phrase(f"WIMWD,{_degres_0_360(direction, DECIMALES_VENT)},T,,M,{_noeuds(vitesse)},N,"
                  f"{_nombre(vitesse, DECIMALES_VITESSE)},M")


def cotes_par_defaut(nombre: int) -> tuple[str, ...]:
    """Côté de chaque safran dans l'ordre de [[safrans]] quand il n'est pas donné : un safran « axe » ; deux safrans
    (bâbord, tribord), ordre des navires bi-safrans de la bibliothèque (ferry_eflexer, ferry_hiroshima)."""
    return ("axe",) if nombre <= 1 else ("babord", "tribord")


def phrase_rsa(barres: Sequence[float], cotes: Sequence[str] | None = None) -> str:
    """RSA : safran tribord (ou unique), état, safran bâbord, état ; degrés, négatif = barre à bâbord (l'avant
    vient sur bâbord). `cotes` : côté de chaque safran (« tribord », « babord », « axe ») dans l'ordre de `barres`."""
    barres = list(barres)
    cotes = tuple(cotes) if cotes else cotes_par_defaut(len(barres))
    tribord = babord = None
    if len(barres) == 1 or "tribord" not in cotes or "babord" not in cotes:
        tribord = barres[0] if barres else None
    else:
        tribord = barres[cotes.index("tribord")]
        babord = barres[cotes.index("babord")]
    t = _nombre(None if tribord is None else math.degrees(tribord), DECIMALES_BARRE)
    b = _nombre(None if babord is None else math.degrees(babord), DECIMALES_BARRE)
    return phrase(f"IIRSA,{t},{'A' if t else 'V'},{b},{'A' if b else 'V'}")


def phrase_xdr(clinometre: Mapping[str, Any]) -> str:
    """XDR : deux transducteurs angulaires (type A, unité D) : PTCH (> 0 l'avant se lève), ROLL (> 0 sur tribord)."""
    def deg(x):
        return _nombre(None if not _fini(x) else math.degrees(float(x)), DECIMALES_INCLINAISON)
    return phrase(f"IIXDR,A,{deg(clinometre.get('assiette'))},D,PTCH,A,{deg(clinometre.get('gite'))},D,ROLL")


def phrases_instrument(instrument: str, mesure: Mapping[str, Any], type_phrase: str,
                       cotes_safrans: Sequence[str] | None = None) -> list[tuple[str, str]]:
    """Phrases (source, phrase) d'un type pour un instrument (DPT, DBT : deux transducteurs ; MWV : apparent, puis
    vrai s'il est calculé ; MWD : seulement si le vent vrai est calculé)."""
    m = mesure
    if instrument in ("gps1", "gps2"):
        fonction = {"GGA": phrase_gga, "RMC": phrase_rmc, "VTG": phrase_vtg, "ZDA": phrase_zda}[type_phrase]
        return [(SOURCES_CAPTEURS[instrument], fonction(m))]
    if instrument in ("gyro1", "gyro2"):
        return [(SOURCES_CAPTEURS[instrument], phrase_hdt(m) if type_phrase == "HDT" else phrase_rot(m))]
    if instrument == "magnetique":
        return [(SOURCE_MAGNETIQUE, phrase_hdg(m))]
    if instrument == "loch":
        return [(SOURCE_LOCH, phrase_vbw(m))]
    if instrument == "sondeur":
        if type_phrase == "DPT":
            return [(SOURCE_SONDEUR_AVANT, phrase_dpt(m.get("avant"), m.get("tirant_avant"))),
                    (SOURCE_SONDEUR_ARRIERE, phrase_dpt(m.get("arriere"), m.get("tirant_arriere")))]
        return [(SOURCE_SONDEUR_AVANT, phrase_dbt(m.get("avant"))),
                (SOURCE_SONDEUR_ARRIERE, phrase_dbt(m.get("arriere")))]
    if instrument == "anemometre":
        if type_phrase == "MWV":
            resultat = [(SOURCE_ANEMOMETRE, phrase_mwv(m.get("apparent_angle"), m.get("apparent_vitesse"), "R"))]
            if _fini(m.get("vrai_vitesse")):
                resultat.append((SOURCE_ANEMOMETRE, phrase_mwv(m.get("vrai_angle"), m.get("vrai_vitesse"), "T")))
            return resultat
        if _fini(m.get("vrai_vitesse")):
            return [(SOURCE_ANEMOMETRE, phrase_mwd(m.get("vrai_direction"), m.get("vrai_vitesse")))]
        return []
    if instrument == "clinometre":
        return [(SOURCE_INTEGRE, phrase_xdr(m))]
    if instrument == "barre":
        return [(SOURCE_INTEGRE, phrase_rsa(m.get("barres") or [], cotes_safrans))]
    raise ValueError(f"instrument sans phrase NMEA : {instrument}")


def toutes_les_phrases(mesures: Mapping[str, Mapping[str, Any]],
                       cotes_safrans: Sequence[str] | None = None) -> list[tuple[str, str]]:
    """Toutes les phrases des instruments présents dans `mesures`, dans l'ordre de PHRASES_INSTRUMENT."""
    resultat: list[tuple[str, str]] = []
    for instrument, types in PHRASES_INSTRUMENT.items():
        if instrument in mesures:
            for type_phrase in types:
                resultat += phrases_instrument(instrument, mesures[instrument], type_phrase, cotes_safrans)
    return resultat


def pas_par_periode(periode: float, dt: float) -> int:
    """Nombre de pas entre deux émissions (au moins 1)."""
    return max(1, round(periode / dt))


def phrases_a_emettre(mesures: Mapping[str, Mapping[str, Any]], debut: int, fin: int, dt: float,
                      cotes_safrans: Sequence[str] | None = None,
                      periodes: Mapping[str, float] = PERIODES) -> list[tuple[str, str]]:
    """Phrases (source, phrase) dues entre les pas `debut` exclu et `fin` inclus (pas de durée `dt`) : un type de
    phrase de période P est dû si un multiple de round(P / dt) tombe dans l'intervalle (debut = −1 : toutes les
    phrases) ; il part une fois, avec la mesure du pas `fin`."""
    resultat: list[tuple[str, str]] = []
    for instrument, types in PHRASES_INSTRUMENT.items():
        if instrument not in mesures:
            continue
        for type_phrase in types:
            k = pas_par_periode(periodes[type_phrase], dt)
            if fin // k > debut // k:
                resultat += phrases_instrument(instrument, mesures[instrument], type_phrase, cotes_safrans)
    return resultat


# =====================================================================================================================
# Datagrammes IEC 61162-450 et forme brute
# =====================================================================================================================

def bloc_etiquette(source: str, ligne: int, groupe: tuple[int, int, int] | None = None) -> str:
    """Bloc d'étiquette `\\s:<source>,n:<ligne>[,g:<rang>-<total>-<id>]*hh\\` (NMEA 0183 v4.11, « TAG blocks » ;
    IEC 61162-450, s: et n: obligatoires)."""
    corps = f"s:{source},n:{ligne}"
    if groupe is not None:
        corps += f",g:{groupe[0]}-{groupe[1]}-{groupe[2]}"
    return f"\\{corps}*{somme_controle(corps)}\\"


class Emetteur450:
    """Fabrique des datagrammes IEC 61162-450 : un compteur de lignes n: (1 à 999, cyclique) par source, un
    identifiant de groupe g: pour les phrases groupées (messages AIS en plusieurs phrases), un identifiant de
    séquence AIS (0 à 9)."""

    def __init__(self) -> None:
        self._lignes: dict[str, int] = {}
        self._groupe = 0
        self._sequence_ais = 0

    def _ligne(self, source: str) -> int:
        n = self._lignes.get(source, 0) % LIGNE_MAX + 1
        self._lignes[source] = n
        return n

    def datagramme(self, source: str, phrases: Sequence[str], grouper: bool = False) -> bytes:
        """Un datagramme : en-tête, puis chaque phrase précédée de son bloc d'étiquette et suivie de CR LF.
        grouper : les phrases forment un seul message (g:)."""
        groupe = None
        if grouper and len(phrases) > 1:
            self._groupe = self._groupe % GROUPE_MAX + 1
            groupe = self._groupe
        lignes = []
        for rang, texte in enumerate(phrases, 1):
            g = (rang, len(phrases), groupe) if groupe is not None else None
            lignes.append(f"{bloc_etiquette(source, self._ligne(source), g)}{texte}\r\n")
        return ENTETE_450 + "".join(lignes).encode("ascii")

    def datagrammes(self, phrases: Iterable[tuple[str, str]]) -> list[bytes]:
        """Un datagramme par source (ordre de première apparition), ses phrases dans l'ordre reçu."""
        par_source: dict[str, list[str]] = {}
        for source, texte in phrases:
            par_source.setdefault(source, []).append(texte)
        return [self.datagramme(source, liste) for source, liste in par_source.items()]

    def sequence_ais(self) -> int:
        """Identifiant de séquence des messages AIS en plusieurs phrases (0 à 9, cyclique)."""
        valeur = self._sequence_ais
        self._sequence_ais = (self._sequence_ais + 1) % 10
        return valeur


def datagramme_brut(phrases: Iterable[tuple[str, str] | str],
                    sources_exclues: Iterable[str] = (SOURCE_SONDEUR_ARRIERE, SOURCE_GPS2, SOURCE_GYRO2)) -> bytes:
    """Forme NMEA 0183 brute (sans en-tête ni bloc d'étiquette) : phrases suivies de CR LF. Sans source, deux
    transducteurs du même sondeur ne se distinguent plus : le transducteur arrière est écarté par défaut (un
    logiciel de carte comme OpenCPN affiche alors la sonde avant seule) ; de même GPS 2 et GYRO 2 (0.31.0)."""
    exclues = set(sources_exclues)
    lignes = []
    for element in phrases:
        if isinstance(element, tuple):
            source, texte = element
            if source in exclues:
                continue
        else:
            texte = element
        lignes.append(texte + "\r\n")
    return "".join(lignes).encode("ascii")


# =====================================================================================================================
# AIS (ITU-R M.1371-5) : messages 1 et 5, phrases VDM / VDO
# =====================================================================================================================

# MMSI fictifs : MID 227 (France, table des MID de l'UIT) + 6 chiffres tirés du nom du navire (SHA-256) — ESTIME :
# aucun MMSI réel attribué aux navires joués ; déterministe d'une session à l'autre.
MID_FICTIF = 227
# Charge utile par phrase : 82 caractères au plus, moins « !AIVDM,n,k,s,A, » (15) et « ,f*hh » + CR LF (7) = 60.
CHARGE_MAX_PAR_PHRASE = 60
PERIODE_AIS_STATIQUE = 360.0  # s, message 5 de la classe A : toutes les 6 min (ITU-R M.1371-5, annexe 1)
# Navire « qui change de route » (périodes réduites du tableau 1) : ESTIME, |ROT| ≥ 10°/min (5° en 30 s, seuil
# de l'indicateur de giration du message 1) ; la règle exacte est dans l'IEC 61993-2.
ROT_CHANGEMENT_ROUTE = math.radians(10.0) / 60.0   # rad/s
STATUTS_MOUILLE_AMARRE = (1, 5)   # statuts de navigation « au mouillage », « amarré »

_TABLE_6BITS = "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ !\"#$%&'()*+,-./0123456789:;<=>?"


def mmsi_fictif(nom: str) -> int:
    """MMSI fictif déterministe (MID_FICTIF suivi de 6 chiffres tirés du nom)."""
    empreinte = int(hashlib.sha256(nom.encode("utf-8")).hexdigest(), 16)
    return MID_FICTIF * 1_000_000 + empreinte % 1_000_000


def periode_ais_classe_a(sog: float | None, rot: float | None, statut: int) -> float:
    """Période (s) du message de position d'une station de classe A (ITU-R M.1371-5, annexe 1, tableau 1) :
    mouillé ou amarré à 3 nœuds au plus : 3 min ; 0–14 nœuds : 10 s (3 1/3 s en changeant de route) ; 14–23 nœuds :
    6 s (2 s) ; au-delà de 23 nœuds : 2 s."""
    noeuds = (float(sog) / NOEUD) if _fini(sog) else 0.0
    if statut in STATUTS_MOUILLE_AMARRE:
        return 180.0 if noeuds <= 3.0 else 10.0
    change = _fini(rot) and abs(float(rot)) >= ROT_CHANGEMENT_ROUTE
    if noeuds <= 14.0:
        return 10.0 / 3.0 if change else 10.0
    if noeuds <= 23.0:
        return 2.0 if change else 6.0
    return 2.0


def _bits(valeur: int, nombre: int) -> str:
    return format(valeur & ((1 << nombre) - 1), f"0{nombre}b")


def sans_accents(texte: str) -> str:
    """Lettres sans leurs accents (« É » → « E », « œ » → « oe ») : la table AIS à 6 bits n'en a pas."""
    for ligature, lettres in (("œ", "oe"), ("Œ", "OE"), ("æ", "ae"), ("Æ", "AE")):
        texte = texte.replace(ligature, lettres)
    return "".join(c for c in unicodedata.normalize("NFD", texte) if not unicodedata.combining(c))


def _texte_6bits(texte: str, longueur: int) -> str:
    """Texte en caractères AIS 6 bits (majuscules sans accent ; caractère hors table : espace), complété par « @ »."""
    bits = []
    for caractere in sans_accents(texte).upper()[:longueur].ljust(longueur, "@"):
        indice = _TABLE_6BITS.find(caractere)
        bits.append(_bits(indice if indice >= 0 else 32, 6))
    return "".join(bits)


def texte_ais(texte: str, longueur: int = 20) -> str:
    """Texte tel qu'un récepteur AIS le lit : majuscules sans accent, `longueur` caractères, espace hors de la table."""
    return "".join(c if c in _TABLE_6BITS[1:] else " " for c in sans_accents(texte).upper()[:longueur]).rstrip()


def armurer(bits: str) -> tuple[str, int]:
    """Bits → charge utile « armurée » (6 bits par caractère, ITU-R M.1371 / IEC 61162-1 : valeur + 48, + 8 de
    plus au-delà de 39) et nombre de bits de remplissage."""
    remplissage = (-len(bits)) % 6
    bits += "0" * remplissage
    caracteres = []
    for i in range(0, len(bits), 6):
        v = int(bits[i:i + 6], 2)
        caracteres.append(chr(v + 48 if v < 40 else v + 56))
    return "".join(caracteres), remplissage


def desarmurer(charge: str, remplissage: int) -> str:
    """Charge utile armurée → bits (sans les bits de remplissage). ValueError sur un caractère hors table."""
    bits = []
    for caractere in charge:
        c = ord(caractere)
        if not (48 <= c <= 87 or 96 <= c <= 119):
            raise ValueError(f"caractère AIS invalide : {caractere!r}")
        v = c - 48
        if v > 40:
            v -= 8
        bits.append(format(v, "06b"))
    texte = "".join(bits)
    return texte[:len(texte) - remplissage] if remplissage else texte


def rot_ais(rot: float | None) -> int:
    """Champ ROT du message 1 : ROT_AIS = 4,733 √(ROT °/min), signé, borné à ±126 (indicateur de giration
    disponible) ; −128 : pas d'information (ITU-R M.1371-5, annexe 8, message 1)."""
    if not _fini(rot):
        return -128
    par_minute = math.degrees(float(rot)) * 60.0
    valeur = round(4.733 * math.sqrt(abs(par_minute)))
    return int(math.copysign(min(valeur, 126), par_minute)) if valeur else 0


def charge_ais_1(mmsi: int, statut: int, lat: float | None, lon: float | None, sog: float | None,
                 cog: float | None, cap: float | None, rot: float | None, seconde: int | None,
                 precision: int = 0, manoeuvre: int = 0, raim: int = 0, radio: int = 0) -> tuple[str, int]:
    """Message 1 (rapport de position de classe A), 168 bits : (charge armurée, bits de remplissage).
    lat, lon en degrés ; sog m/s ; cog, cap rad vrais ; rot rad/s ; None : « non disponible »."""
    sog_champ = 1023 if not _fini(sog) else min(round(float(sog) / NOEUD * 10.0), 1022)
    lon_champ = 108_600_000 if not _fini(lon) else round(float(lon) * 600_000.0)
    lat_champ = 54_600_000 if not _fini(lat) else round(float(lat) * 600_000.0)
    cog_champ = 3600 if not _fini(cog) else round(math.degrees(float(cog)) * 10.0) % 3600
    cap_champ = 511 if not _fini(cap) else round(math.degrees(float(cap))) % 360
    seconde_champ = 60 if seconde is None else int(seconde)
    bits = (_bits(1, 6) + _bits(0, 2) + _bits(mmsi, 30) + _bits(statut, 4) + _bits(rot_ais(rot), 8)
            + _bits(sog_champ, 10) + _bits(precision, 1) + _bits(lon_champ, 28) + _bits(lat_champ, 27)
            + _bits(cog_champ, 12) + _bits(cap_champ, 9) + _bits(seconde_champ, 6) + _bits(manoeuvre, 2)
            + _bits(0, 3) + _bits(raim, 1) + _bits(radio, 19))
    return armurer(bits)


def charge_ais_position(mmsi: int, statut: int, mesures: Mapping[str, Mapping[str, Any]]) -> tuple[str, int]:
    """Message 1 du navire propre à partir du dictionnaire des mesures : position, SOG, COG et seconde UTC du GPS,
    cap et ROT du gyro (0.31.0 : le premier en service, GPS 1 sinon GPS 2, GYRO 1 sinon GYRO 2) ; aucun en service :
    champs « non disponible »."""
    gps = mesures.get("gps1") or mesures.get("gps2") or {}
    gyro = mesures.get("gyro1") or mesures.get("gyro2") or {}
    utc = gps.get("utc")
    seconde = int(math.floor(float(utc))) % 60 if _fini(utc) else None
    return charge_ais_1(mmsi, statut, gps.get("lat"), gps.get("lon"), gps.get("sog"), gps.get("cog"),
                        gyro.get("cap"), gyro.get("rot"), seconde)


def charge_ais_5(mmsi: int, nom: str, indicatif: str, type_navire: int, a: float, b: float, c: float, d: float,
                 tirant: float | None, destination: str, imo: int = 0, epfd: int = 1,
                 eta: tuple[int, int, int, int] = (0, 0, 24, 60), version: int = 2) -> tuple[str, int]:
    """Message 5 (données statiques et de voyage de classe A), 424 bits. Dimensions A (étrave), B (poupe), C
    (bâbord), D (tribord) en m depuis l'antenne ; tirant d'eau en m (dixième, 0 : non disponible) ; ETA (mois, jour,
    heure, minute), non disponible par défaut ; EPFD 1 (GPS) ; version AIS 2 (conforme à M.1371-5)."""
    def borne(x, maximum):
        return max(0, min(round(float(x)), maximum))
    tirant_champ = 0 if not _fini(tirant) else max(0, min(round(float(tirant) * 10.0), 255))
    bits = (_bits(5, 6) + _bits(0, 2) + _bits(mmsi, 30) + _bits(version, 2) + _bits(imo, 30)
            + _texte_6bits(indicatif, 7) + _texte_6bits(nom, 20) + _bits(type_navire, 8)
            + _bits(borne(a, 511), 9) + _bits(borne(b, 511), 9) + _bits(borne(c, 63), 6) + _bits(borne(d, 63), 6)
            + _bits(epfd, 4) + _bits(eta[0], 4) + _bits(eta[1], 5) + _bits(eta[2], 5) + _bits(eta[3], 6)
            + _bits(tirant_champ, 8) + _texte_6bits(destination, 20) + _bits(0, 1) + _bits(0, 1))
    return armurer(bits)


def phrases_ais(charge: str, remplissage: int, propre: bool = False, canal: str = "A",
                sequence: int | None = None) -> list[str]:
    """Phrases !AIVDO (navire propre) ou !AIVDM, découpées par CHARGE_MAX_PAR_PHRASE caractères ; identifiant de
    séquence (0 à 9) pour un message en plusieurs phrases ; bits de remplissage sur la dernière seulement."""
    morceaux = [charge[i:i + CHARGE_MAX_PAR_PHRASE] for i in range(0, len(charge), CHARGE_MAX_PAR_PHRASE)] or [""]
    total = len(morceaux)
    seq = "" if total == 1 else str(0 if sequence is None else sequence % 10)
    type_phrase = "AIVDO" if propre else "AIVDM"
    return [phrase(f"{type_phrase},{total},{rang},{seq},{canal},{morceau},{remplissage if rang == total else 0}",
                   "!") for rang, morceau in enumerate(morceaux, 1)]


def _entier(bits: str, debut: int, longueur: int, signe: bool = False) -> int:
    valeur = int(bits[debut:debut + longueur], 2)
    if signe and valeur >= 1 << (longueur - 1):
        valeur -= 1 << longueur
    return valeur


def _texte(bits: str, debut: int, longueur: int) -> str:
    texte = "".join(_TABLE_6BITS[int(bits[i:i + 6], 2)] for i in range(debut, debut + 6 * longueur, 6))
    return texte.split("@", 1)[0].rstrip()


def lire_charge_ais(charge: str, remplissage: int) -> dict[str, Any] | None:
    """Messages 1, 2, 3 (position) et 5 (statique) décodés en SI (None : non disponible) ; None pour un autre
    type ou une charge trop courte."""
    try:
        bits = desarmurer(charge, remplissage)
    except ValueError:
        return None
    if len(bits) < 38:
        return None
    type_message = _entier(bits, 0, 6)
    mmsi = _entier(bits, 8, 30)
    if type_message in (1, 2, 3) and len(bits) >= 168:
        rot = _entier(bits, 42, 8, True)
        sog = _entier(bits, 50, 10)
        lon = _entier(bits, 61, 28, True)
        lat = _entier(bits, 89, 27, True)
        cog = _entier(bits, 116, 12)
        cap = _entier(bits, 128, 9)
        seconde = _entier(bits, 137, 6)
        if rot in (-128, 127, -127):
            rot_si = None
        else:
            rot_si = math.copysign(math.radians((rot / 4.733) ** 2) / 60.0, rot) if rot else 0.0
        return {"type": type_message, "mmsi": mmsi, "statut": _entier(bits, 38, 4), "rot": rot_si,
                "sog": None if sog == 1023 else sog / 10.0 * NOEUD,
                "lon": None if lon == 108_600_000 else lon / 600_000.0,
                "lat": None if lat == 54_600_000 else lat / 600_000.0,
                "cog": None if cog >= 3600 else math.radians(cog / 10.0),
                "cap": None if cap == 511 else math.radians(cap),
                "seconde": None if seconde >= 60 else seconde}
    if type_message == 5 and len(bits) >= 420:
        tirant = _entier(bits, 294, 8)
        return {"type": 5, "mmsi": mmsi, "imo": _entier(bits, 40, 30), "indicatif": _texte(bits, 70, 7),
                "nom": _texte(bits, 112, 20), "type_navire": _entier(bits, 232, 8), "a": _entier(bits, 240, 9),
                "b": _entier(bits, 249, 9), "c": _entier(bits, 258, 6), "d": _entier(bits, 264, 6),
                "tirant": None if tirant == 0 else tirant / 10.0, "destination": _texte(bits, 302, 20),
                "version": _entier(bits, 38, 2), "epfd": _entier(bits, 270, 4),
                "eta": [_entier(bits, 274, 4), _entier(bits, 278, 5), _entier(bits, 283, 5), _entier(bits, 288, 6)]}
    return None


# =====================================================================================================================
# Lecture
# =====================================================================================================================

def lire_phrase(texte: str) -> tuple[str, list[str]] | None:
    """Phrase « $… » ou « !… » dont la somme de contrôle est juste → (adresse, champs) ; adresse = talker + type
    (« GPGGA », « AIVDM ») ; None sinon (phrase écartée)."""
    texte = texte.strip("\r\n")
    if len(texte) < 4 or texte[0] not in "$!" or texte[-3] != "*":
        return None
    corps = texte[1:-3]
    if texte[-2:].upper() != somme_controle(corps) or "*" in corps:
        return None
    champs = corps.split(",")
    return champs[0], champs[1:]


def lire_etiquette(texte: str) -> dict[str, str] | None:
    """Corps d'un bloc d'étiquette (entre les « \\ ») → paramètres ; None si la somme de contrôle est fausse."""
    if len(texte) < 3 or texte[-3] != "*" or texte[-2:].upper() != somme_controle(texte[:-3]):
        return None
    parametres = {}
    for element in texte[:-3].split(","):
        cle, _, valeur = element.partition(":")
        parametres[cle] = valeur
    return parametres


def lire_datagramme(octets: bytes) -> tuple[list[tuple[dict[str, str], str]], int]:
    """Datagramme IEC 61162-450 (« UdPbC\\0 ») ou brut → ([(étiquette, phrase)] valides, nombre de lignes écartées).
    Une ligne dont le bloc d'étiquette ou la phrase a une somme de contrôle fausse est écartée. Fins de ligne CR LF
    ou LF seul acceptées."""
    if octets.startswith(ENTETE_450):
        octets = octets[len(ENTETE_450):]
    elif octets[:5].isalpha() and octets[5:6] == b"\x00":
        return [], 0                    # autre en-tête IEC 61162-450 (« RaUdP », « NkPgN »…) : ignoré
    texte = octets.decode("ascii", errors="replace")
    valides, ecartees = [], 0
    for ligne in texte.split("\n"):
        ligne = ligne.strip("\r")
        if not ligne:
            continue
        etiquette: dict[str, str] = {}
        if ligne.startswith("\\"):
            fin = ligne.find("\\", 1)
            lue = lire_etiquette(ligne[1:fin]) if fin > 0 else None
            if lue is None:
                ecartees += 1
                continue
            etiquette = lue
            ligne = ligne[fin + 1:]
        if lire_phrase(ligne) is None:
            ecartees += 1
            continue
        valides.append((etiquette, ligne))
    return valides, ecartees


def _flottant(champ: str) -> float | None:
    try:
        valeur = float(champ)
    except ValueError:
        return None
    return valeur if math.isfinite(valeur) else None


def _rad(champ: str) -> float | None:
    x = _flottant(champ)
    return None if x is None else math.radians(x) % (2.0 * math.pi)


def _rad_signe(champ: str, sens: str, negatif: str) -> float | None:
    x = _flottant(champ)
    return None if x is None else math.radians(-x if sens == negatif else x)


def _ms(champ: str) -> float | None:
    x = _flottant(champ)
    return None if x is None else x * NOEUD


def _coordonnee(champ: str, hemisphere: str, negatif: str) -> float | None:
    point = champ.find(".")
    point = len(champ) if point < 0 else point
    if point < 3:
        return None
    degres, minutes = _flottant(champ[:point - 2]), _flottant(champ[point - 2:])
    if degres is None or minutes is None:
        return None
    valeur = degres + minutes / 60.0
    return -valeur if hemisphere == negatif else valeur


def _secondes_du_jour(champ: str) -> float | None:
    if len(champ) < 6:
        return None
    h, m, s = _flottant(champ[0:2]), _flottant(champ[2:4]), _flottant(champ[4:])
    if h is None or m is None or s is None:
        return None
    return h * 3600.0 + m * 60.0 + s


def _utc(date: tuple[int, int, int] | None, heure: str) -> float | None:
    secondes = _secondes_du_jour(heure)
    if date is None or secondes is None:
        return None
    return timegm((date[0], date[1], date[2], 0, 0, 0)) + secondes


class LecteurNmea:
    """Agrégateur des phrases reçues : dernière mesure de chaque instrument (dictionnaire des mesures, SI, None : sans
    objet ou pas encore reçu), cibles AIS (VDM) et navire propre (VDO).

    cotes_safrans : côté de chaque safran dans l'ordre de [[safrans]] (voir phrase_rsa) ; par défaut, un safran ou
    (bâbord, tribord)."""

    def __init__(self, cotes_safrans: Sequence[str] | None = None) -> None:
        self.cotes_safrans = tuple(cotes_safrans) if cotes_safrans else None
        self.mesures: dict[str, dict[str, Any]] = {}
        self.cibles_ais: dict[int, dict[str, Any]] = {}
        self.ais_propre: dict[str, Any] = {}
        self.phrases_lues = 0
        self.phrases_ecartees = 0
        self._dates: dict[str, tuple[int, int, int]] = {}      # date tenue par chaque récepteur GPS (RMC, ZDA)
        self._fragments: dict[tuple[str, str, str], list[str | None]] = {}

    def recevoir(self, octets: bytes) -> int:
        """Lit un datagramme ; rend le nombre de phrases acceptées."""
        valides, ecartees = lire_datagramme(octets)
        self.phrases_ecartees += ecartees
        lues = 0
        for etiquette, texte in valides:
            if self.lire(texte, etiquette):
                lues += 1
        self.phrases_lues += lues
        return lues

    def _instrument(self, nom: str) -> dict[str, Any]:
        if nom not in self.mesures:
            self.mesures[nom] = {cle: None for cle in CLES[nom]}
            if nom == "barre":
                self.mesures[nom]["barres"] = []
        return self.mesures[nom]

    def lire(self, texte: str, etiquette: Mapping[str, str] | None = None) -> bool:
        """Lit une phrase (somme de contrôle vérifiée) ; faux si elle est écartée ou inconnue."""
        lue = lire_phrase(texte)
        if lue is None:
            return False
        adresse, f = lue
        source = (etiquette or {}).get("s", "")
        type_phrase = adresse[2:]
        try:
            return self._lire(adresse, type_phrase, f, source)
        except (IndexError, ValueError):
            return False

    def _lire(self, adresse: str, type_phrase: str, f: list[str], source: str) -> bool:
        # 0.31.0 : source GP0002 / HE0002 : GPS 2 / GYRO 2 ; toute autre (GP0001, HE0001, forme brute) : 1.
        nom_gps = "gps2" if source == SOURCE_GPS2 else "gps1"
        nom_gyro = "gyro2" if source == SOURCE_GYRO2 else "gyro1"
        if type_phrase == "GGA":
            gps = self._instrument(nom_gps)
            qualite = int(f[5]) if f[5].isdigit() else 0
            gps["qualite"] = qualite if qualite else None
            if qualite:
                gps["lat"] = _coordonnee(f[1], f[2], "S")
                gps["lon"] = _coordonnee(f[3], f[4], "W")
            utc = _utc(self._dates.get(nom_gps), f[0])
            if utc is not None:
                gps["utc"] = utc
        elif type_phrase == "RMC":
            gps = self._instrument(nom_gps)
            if len(f[8]) == 6 and f[8].isdigit():
                self._dates[nom_gps] = (2000 + int(f[8][4:6]) if int(f[8][4:6]) < 80 else 1900 + int(f[8][4:6]),
                                        int(f[8][2:4]), int(f[8][0:2]))
            gps["utc"] = _utc(self._dates.get(nom_gps), f[0])
            if f[1] == "A":
                gps["lat"] = _coordonnee(f[2], f[3], "S")
                gps["lon"] = _coordonnee(f[4], f[5], "W")
                gps["sog"] = _ms(f[6])
                gps["cog"] = _rad(f[7])
        elif type_phrase == "VTG":
            gps = self._instrument(nom_gps)
            gps["cog"] = _rad(f[0])
            gps["sog"] = _ms(f[4])
        elif type_phrase == "ZDA":
            gps = self._instrument(nom_gps)
            if f[1].isdigit() and f[2].isdigit() and f[3].isdigit():
                self._dates[nom_gps] = (int(f[3]), int(f[2]), int(f[1]))
            gps["utc"] = _utc(self._dates.get(nom_gps), f[0])
        elif type_phrase == "HDT":
            self._instrument(nom_gyro)["cap"] = _rad(f[0])
        elif type_phrase == "ROT":
            x = _flottant(f[0]) if f[1] == "A" else None
            self._instrument(nom_gyro)["rot"] = None if x is None else math.radians(x) / 60.0
        elif type_phrase == "HDG":
            m = self._instrument("magnetique")
            m["cap"] = _rad(f[0])
            m["deviation"] = _rad_signe(f[1], f[2], "W")
            m["declinaison"] = _rad_signe(f[3], f[4], "W")
        elif type_phrase == "VBW":
            lo = self._instrument("loch")
            eau, fond = f[2] == "A", f[5] == "A"
            lo["u_eau"], lo["v_eau_avant"] = (_ms(f[0]), _ms(f[1])) if eau else (None, None)
            lo["u_fond"], lo["v_fond_avant"] = (_ms(f[3]), _ms(f[4])) if fond else (None, None)
            lo["v_eau_arriere"] = _ms(f[6]) if len(f) > 7 and f[7] == "A" else None
            lo["v_fond_arriere"] = _ms(f[8]) if len(f) > 9 and f[9] == "A" else None
        elif type_phrase in ("DPT", "DBT"):
            s = self._instrument("sondeur")
            cote = "arriere" if source == SOURCE_SONDEUR_ARRIERE else "avant"
            if type_phrase == "DPT":
                s[cote] = _flottant(f[0])
                s["tirant_" + cote] = _flottant(f[1])
            else:
                s[cote] = _flottant(f[2])
        elif type_phrase == "MWV":
            a = self._instrument("anemometre")
            prefixe = TYPES_VENT.get(f[1])
            if prefixe is None or f[4] != "A":
                return False
            vitesse = _flottant(f[2])
            facteur = {"N": NOEUD, "M": 1.0, "K": 1.0 / 3.6, "S": 1609.344 / 3600.0}.get(f[3])
            a[prefixe + "_angle"] = _rad(f[0])
            a[prefixe + "_vitesse"] = None if vitesse is None or facteur is None else vitesse * facteur
        elif type_phrase == "MWD":
            self._instrument("anemometre")["vrai_direction"] = _rad(f[0])
        elif type_phrase == "RSA":
            tribord = math.radians(x) if f[1] == "A" and (x := _flottant(f[0])) is not None else None
            babord = math.radians(y) if f[3] == "A" and (y := _flottant(f[2])) is not None else None
            if babord is None:
                barres = [] if tribord is None else [tribord]
            else:
                cotes = self.cotes_safrans or cotes_par_defaut(2)
                barres = [babord if cote == "babord" else tribord for cote in cotes]
            self._instrument("barre")["barres"] = barres
        elif type_phrase == "XDR":
            c = self._instrument("clinometre")
            for i in range(0, len(f) - 3, 4):
                if f[i] == "A" and f[i + 2] == "D":
                    cle = {"PTCH": "assiette", "ROLL": "gite"}.get(f[i + 3])
                    x = _flottant(f[i + 1])
                    if cle:
                        c[cle] = None if x is None else math.radians(x)
        elif type_phrase in ("VDM", "VDO"):
            return self._lire_ais(type_phrase, f)
        else:
            return False
        return True

    def _lire_ais(self, type_phrase: str, f: list[str]) -> bool:
        total, rang = int(f[0]), int(f[1])
        if total == 1:
            charge = f[4]
        else:
            cle = (type_phrase, f[2], f[3])
            morceaux = self._fragments.setdefault(cle, [None] * total)
            if len(morceaux) != total or rang == 1:
                morceaux = self._fragments[cle] = [None] * total
            morceaux[rang - 1] = f[4]
            if any(m is None for m in morceaux):
                return True
            charge = "".join(morceaux)          # type: ignore[arg-type]
            del self._fragments[cle]
        message = lire_charge_ais(charge, int(f[5]))
        if message is None:
            return False
        cible = self.ais_propre if type_phrase == "VDO" else self.cibles_ais.setdefault(message["mmsi"], {})
        cible.update({k: v for k, v in message.items() if k != "type"})
        return True


def decoder(donnees: bytes | str | Iterable[bytes | str], cotes_safrans: Sequence[str] | None = None
            ) -> dict[str, Any]:
    """Raccourci : lit un ou plusieurs datagrammes (ou textes) → {"mesures", "cibles_ais", "ais_propre"}."""
    lecteur = LecteurNmea(cotes_safrans)
    if isinstance(donnees, (bytes, str)):
        donnees = [donnees]
    for element in donnees:
        lecteur.recevoir(element.encode("ascii") if isinstance(element, str) else element)
    return {"mesures": lecteur.mesures, "cibles_ais": lecteur.cibles_ais, "ais_propre": lecteur.ais_propre}
