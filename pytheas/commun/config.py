# ETDEL © 2026 — configuration locale d'un poste : config_locale.toml (adresse du serveur, ports, chemins locaux)
"""Lecture de la configuration propre à chaque PC : `config_locale.toml`, à la racine, jamais versionné.

Le modèle commenté est `config_locale.exemple.toml`. Fichier en UTF-8 (un BOM éventuel est ignoré) ; absent :
valeurs par défaut. Toutes les clés sont facultatives ; une section ou une clé inconnue est refusée (faute de
frappe), comme une valeur du mauvais type ou un fichier qui n'est pas en UTF-8 :

    [serveur]  adresse          adresse du serveur vue par ce poste (défaut "127.0.0.1")
               ecoute           (0.15.1) adresse d'écoute du serveur démarré par le lanceur de ce PC : "0.0.0.0"
                                (défaut, toutes les interfaces : cabines des autres PC), "127.0.0.1" (ce PC seulement)
               port_tcp         0 ou absent : PORT_TCP_DEFAUT du protocole (47300) ; sinon 1 à 65535
               port_udp         0 ou absent : PORT_UDP_DEFAUT du protocole (47301) ; sinon 1 à 65535
    [chemins]  paquets_zones    dossier des paquets de zone (défaut "bibliotheque/zones")
               enregistrements  dossier des enregistrements (défaut "enregistrements")
               godot            "" (défaut) : variable GODOT_PYTHEAS, puis « godot » du PATH (résolu par le lanceur)

Un chemin relatif se résout depuis la racine de l'installation (`pytheas.commun.chemins.RACINE` : le dépôt en
développement, le dossier de l'exécutable une fois construit).
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pytheas.commun.chemins import RACINE
from pytheas.commun.protocole import PORT_TCP_DEFAUT, PORT_UDP_DEFAUT

FICHIER_CONFIG_LOCALE = "config_locale.toml"
ADRESSE_DEFAUT = "127.0.0.1"
ECOUTE_DEFAUT = "0.0.0.0"        # 0.15.1 : le serveur du lanceur écoute sur toutes les interfaces
PAQUETS_ZONES_DEFAUT = "bibliotheque/zones"
ENREGISTREMENTS_DEFAUT = "enregistrements"
PORT_MAX = 65535

# Clés reconnues, par section.
_CLES: dict[str, tuple[str, ...]] = {
    "serveur": ("adresse", "ecoute", "port_tcp", "port_udp"),
    "chemins": ("paquets_zones", "enregistrements", "godot"),
    # 0.16.0 : sortie NMEA des cabines (pytheas.serveur.flux.lire_config_nmea : active, format, adresse, port_base,
    # multidiffusion, adresses par cabine), lue par le serveur.
    "nmea": ("active", "format", "adresse", "port_base", "multidiffusion", "adresses"),
}


class ErreurConfig(ValueError):
    """config_locale.toml mal formé : TOML invalide, section ou clé inconnue, valeur du mauvais type."""


@dataclass(frozen=True)
class ConfigLocale:
    """Configuration locale d'un poste, valeurs par défaut appliquées et chemins résolus."""

    adresse: str = ADRESSE_DEFAUT                              # adresse du serveur vue par ce poste
    ecoute: str = ECOUTE_DEFAUT                                # 0.15.1 : adresse d'écoute du serveur du lanceur
    port_tcp: int = PORT_TCP_DEFAUT                            # port TCP du serveur
    port_udp: int = PORT_UDP_DEFAUT                            # port UDP du serveur
    paquets_zones: Path = RACINE / PAQUETS_ZONES_DEFAUT        # absolu
    enregistrements: Path = RACINE / ENREGISTREMENTS_DEFAUT    # absolu
    godot: str = ""                                            # "" : GODOT_PYTHEAS, puis « godot » du PATH
    nmea: dict = field(default_factory=dict, hash=False, compare=False)   # 0.16.0 : [nmea] telle quelle
    chemin: Path | None = None                                 # fichier lu ; None : absent, valeurs par défaut


def lire_config_locale(chemin: Path | None = None) -> ConfigLocale:
    """Configuration de `chemin` (défaut : RACINE / "config_locale.toml") ; fichier absent : valeurs par défaut.

    ErreurConfig si le fichier est illisible ou mal formé.
    """
    chemin = RACINE / FICHIER_CONFIG_LOCALE if chemin is None else Path(chemin)
    try:
        octets = chemin.read_bytes()
    except FileNotFoundError:
        return ConfigLocale()
    except OSError as erreur:
        raise ErreurConfig(f"{chemin} : lecture impossible ({erreur})") from erreur
    try:
        # UTF-8 ; le BOM qu'ajoutent certains éditeurs et PowerShell 5.1 (Out-File, Set-Content) est ignoré.
        donnees = tomllib.loads(octets.decode("utf-8-sig"))
    except UnicodeDecodeError as erreur:
        # Le codec décode le fichier privé de son BOM : position ramenée au début du fichier.
        position = erreur.start + len(octets) - len(erreur.object)
        octet = erreur.object[erreur.start]
        raise ErreurConfig(f"{chemin} : fichier qui n'est pas en UTF-8 (octet 0x{octet:02x} à la position "
                           f"{position}) ; l'enregistrer en UTF-8") from erreur
    except tomllib.TOMLDecodeError as erreur:
        raise ErreurConfig(f"{chemin} : {erreur}") from erreur

    inconnues = sorted(set(donnees) - set(_CLES))
    if inconnues:
        raise ErreurConfig(f"{chemin} : section(s) inconnue(s) {inconnues} (sections reconnues : {sorted(_CLES)})")
    sections: dict[str, dict[str, Any]] = {}
    for section, cles in _CLES.items():
        contenu = donnees.get(section, {})
        if not isinstance(contenu, dict):
            raise ErreurConfig(f"{chemin} : [{section}] doit être une table")
        inconnues = sorted(set(contenu) - set(cles))
        if inconnues:
            raise ErreurConfig(f"{chemin} : [{section}] clé(s) inconnue(s) {inconnues} (clés reconnues : {list(cles)})")
        sections[section] = contenu

    serveur, chemins = sections["serveur"], sections["chemins"]
    return ConfigLocale(
        adresse=_adresse(chemin, serveur.get("adresse", ADRESSE_DEFAUT)),
        ecoute=_adresse(chemin, serveur.get("ecoute", ECOUTE_DEFAUT), "[serveur] ecoute"),
        port_tcp=_port(chemin, "port_tcp", serveur.get("port_tcp", 0), PORT_TCP_DEFAUT),
        port_udp=_port(chemin, "port_udp", serveur.get("port_udp", 0), PORT_UDP_DEFAUT),
        paquets_zones=_dossier(chemin, "paquets_zones", chemins.get("paquets_zones", PAQUETS_ZONES_DEFAUT)),
        enregistrements=_dossier(chemin, "enregistrements", chemins.get("enregistrements", ENREGISTREMENTS_DEFAUT)),
        godot=_texte(chemin, "[chemins] godot", chemins.get("godot", "")),
        nmea=dict(sections["nmea"]),
        chemin=chemin,
    )


def _texte(chemin: Path, lieu: str, valeur: Any) -> str:
    if not isinstance(valeur, str):
        raise ErreurConfig(f"{chemin} : {lieu} doit être une chaîne (lu : {valeur!r})")
    return valeur


def _adresse(chemin: Path, valeur: Any, lieu: str = "[serveur] adresse") -> str:
    """Adresse sans les espaces qui l'entourent (une espace finale ferait échouer la connexion du poste)."""
    adresse = _texte(chemin, lieu, valeur).strip()
    if not adresse:
        raise ErreurConfig(f"{chemin} : {lieu} vide")
    return adresse


def _port(chemin: Path, cle: str, valeur: Any, defaut: int) -> int:
    """Port de 1 à 65535 ; 0 : port par défaut du protocole."""
    if isinstance(valeur, bool) or not isinstance(valeur, int) or not 0 <= valeur <= PORT_MAX:
        raise ErreurConfig(f"{chemin} : [serveur] {cle} doit être un entier de 0 à {PORT_MAX} "
                           f"(0 : port par défaut {defaut}) ; lu : {valeur!r}")
    return valeur or defaut


def _dossier(chemin: Path, cle: str, valeur: Any) -> Path:
    """Chemin absolu ; un chemin relatif se résout depuis la racine de l'installation."""
    texte = _texte(chemin, f"[chemins] {cle}", valeur)
    if not texte.strip():
        raise ErreurConfig(f"{chemin} : [chemins] {cle} vide")
    dossier = Path(texte)
    return dossier if dossier.is_absolute() else RACINE / dossier
