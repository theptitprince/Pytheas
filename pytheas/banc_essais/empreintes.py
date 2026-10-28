# ETDEL © 2026 — banc d'essais : empreintes au bit près des campagnes (non-régression des navires validés)
"""Empreinte au bit près d'une campagne du banc : nombres en hexadécimal (`float.hex`) et séries condensées par
SHA-256 de leurs octets (float64, ordre C).

Sert au contrôle « inchangé au bit près » d'un navire validé quand le code évolue (§ 4.8 : même machine, mêmes versions
de Python et de numpy) : l'empreinte relevée sur la version de base est écrite dans l'essai, puis comparée à celle
du code courant. Aucune tolérance : un bit de différence sur une trajectoire, un régime ou une grandeur est un écart.

Contenu : point d'autopropulsion (régime, u̇ résiduel, état établi) ; pour chaque giration, zig-zag, essai d'une seule
ligne d'arbres et essai de propulseur latéral, les séries t, η, ν, barre ordonnée et réelle, actionneurs ; grandeurs du
tableau de conformité ; contrôles du moment des hélices et efforts du propulseur. Le coût d'un pas (mesure d'horloge)
n'en fait pas partie.
"""

from __future__ import annotations

import hashlib
import json
import math

import numpy as np


def condenser(serie) -> str:
    """SHA-256 (16 premiers chiffres hexadécimaux) des octets d'une série convertie en float64 contigu."""
    tableau = np.ascontiguousarray(np.asarray(serie, dtype=np.float64))
    return hashlib.sha256(tableau.tobytes()).hexdigest()[:16]


def _hex(x) -> str | None:
    if x is None:
        return None
    x = float(x)
    return "nan" if math.isnan(x) else x.hex()


def empreinte_enregistrement(rec) -> list[str]:
    """Séries d'un enregistrement du banc (manoeuvres.Enregistrement)."""
    actionneurs = np.zeros((len(rec.t), 0)) if rec.actionneurs is None else rec.actionneurs
    return [condenser(rec.t), condenser(rec.eta), condenser(rec.nu), condenser(rec.barre_ordonnee),
            condenser(rec.barre_reelle), condenser(actionneurs)]


def empreinte_campagne(c) -> dict:
    """Empreinte d'une campagne (campagne.Campagne), sans le coût d'un pas."""
    d: dict = {"Lpp": _hex(c.Lpp), "U0": _hex(c.U0)}
    if c.point is not None:
        p = c.point
        d["point"] = [_hex(p.regime), _hex(p.u_point), _hex(p.v_point), _hex(p.r_point), p.iterations,
                      condenser(np.concatenate((p.etat.eta, p.etat.nu, p.etat.actionneurs)))]
    for sens, rec in sorted(c.girations.items()):
        d[f"giration{sens:+d}"] = empreinte_enregistrement(rec)
    for (barre, sens), rec in sorted(c.zigzags.items()):
        d[f"zigzag{barre}{sens:+d}"] = empreinte_enregistrement(rec) + [
            _hex(x) for x in rec.info.get("instants_ordres", ())]
    d["lignes"] = [[l.grandeur, l.sens, _hex(l.valeur)] for l in c.lignes]
    for nom, essai in sorted(c.lignes_seules.items()):
        d[f"ligne_seule_{nom}"] = empreinte_enregistrement(essai.rec)
    d["controles_NP"] = [[_hex(k.X_P), _hex(k.Y_P), _hex(k.N_P)] + [_hex(k.poussees[n]) for n in sorted(k.poussees)]
                         for k in c.controles_NP]
    for e in c.propulseurs:
        d[f"propulseur_{e.nom}"] = empreinte_enregistrement(e.rotation) + [
            _hex(x) for x in (e.temps_montee, e.X0, e.Y0, e.N0, e.Y_moitie, e.Y_oppose, e.N_oppose, e.v_point0,
                              e.r_point0)] + [[_hex(p.Fn), _hex(p.X), _hex(p.Y), _hex(p.N), _hex(p.X_ordre_negatif)]
                                              for p in e.reduction]
    return d


def differences(obtenue: dict, reference: dict) -> list[str]:
    """Clés dont la valeur diffère (ou manque d'un côté), avec les deux valeurs."""
    ecarts = []
    for cle in sorted(set(obtenue) | set(reference)):
        a, b = obtenue.get(cle, "absent"), reference.get(cle, "absent")
        if a != b:
            ecarts.append(f"{cle} : obtenu {a!r}, référence {b!r}")
    return ecarts


def empreinte_condensee(c) -> dict[str, str]:
    """Empreinte d'une campagne, chaque rubrique condensée en 16 chiffres hexadécimaux (SHA-256 de son JSON canonique) :
    assez court pour être écrit dans un essai, assez fin pour dire quelle rubrique a changé."""
    return {cle: hashlib.sha256(json.dumps(valeur, sort_keys=True, ensure_ascii=True).encode("ascii")).hexdigest()[:16]
            for cle, valeur in empreinte_campagne(c).items()}


def empreinte_trajectoires(c) -> dict[str, str]:
    """Empreinte condensée d'une campagne J1 sans les séries d'actionneurs ni l'état établi des actionneurs (J4) : point
    d'autopropulsion (régime, résidus, itérations, η et ν), séries t, η, ν, barre ordonnée et réelle de chaque giration
    et zig-zag, instants des ordres du zig-zag, grandeurs du tableau de conformité. Sert à la non-régression du banc J1
    quand la machine ou les hélices déclarent de nouveaux actionneurs sans changer les manœuvres (essai E4-2)."""
    d: dict = {"Lpp": _hex(c.Lpp), "U0": _hex(c.U0)}
    if c.point is not None:
        p = c.point
        d["point"] = [_hex(p.regime), _hex(p.u_point), _hex(p.v_point), _hex(p.r_point), p.iterations,
                      condenser(np.concatenate((p.etat.eta, p.etat.nu)))]

    def series(rec) -> list[str]:
        return [condenser(rec.t), condenser(rec.eta), condenser(rec.nu), condenser(rec.barre_ordonnee),
                condenser(rec.barre_reelle)]

    for sens, rec in sorted(c.girations.items()):
        d[f"giration{sens:+d}"] = series(rec)
    for (barre, sens), rec in sorted(c.zigzags.items()):
        d[f"zigzag{barre}{sens:+d}"] = series(rec) + [_hex(x) for x in rec.info.get("instants_ordres", ())]
    d["lignes"] = [[l.grandeur, l.sens, _hex(l.valeur)] for l in c.lignes]
    return {cle: hashlib.sha256(json.dumps(valeur, sort_keys=True, ensure_ascii=True).encode("ascii")).hexdigest()[:16]
            for cle, valeur in d.items()}
