# ETDEL © 2026 — adresses du serveur pour les cabines : adresses IPv4 de réseau local, écoute locale ou générale
"""Adresses où les cabines (Phileas sur d'autres PC) trouvent le serveur (0.15.1, demande d'ETDEL : « le poste
instructeur devrait indiquer sa véritable IP (plutôt que 127.0.0.1) »).

Bibliothèque standard seulement (`socket`, `ipaddress`) :
- adresse principale : celle que le système choisirait pour joindre un hôte hors du PC (socket UDP « connectée » à
  ADRESSE_SONDE, sans rien envoyer : `connect` sur une socket UDP ne fait que choisir la route et l'adresse source) ;
- les autres : adresses IPv4 du nom du PC (`getaddrinfo(gethostname())`) ;
- gardées : IPv4 hors boucle locale (127.0.0.0/8), hors liaison locale (169.254.0.0/16, adresse que Windows se donne
  sans serveur DHCP : aucune cabine ne la joint), hors 0.0.0.0 ; la principale d'abord, sans doublon.

Écoute (option --ecoute du serveur et du lanceur) : « 0.0.0.0 » (ou « :: », ou vide) écoute sur toutes les interfaces ;
une adresse de boucle locale (127.x, « localhost », ::1) n'accepte que les postes du même PC (« local seulement ») ;
une autre adresse n'écoute que sur elle.
"""

from __future__ import annotations

import ipaddress
import socket
from typing import Callable, Iterable

# Adresse de documentation (RFC 5737, TEST-NET-3) : jamais jointe, sert seulement à choisir la route par défaut.
ADRESSE_SONDE = "203.0.113.1"
ECOUTE_TOUTES = ("0.0.0.0", "::", "")
ADRESSE_BOUCLE = "127.0.0.1"


def ecoute_generale(ecoute: str) -> bool:
    """Vrai si `ecoute` désigne toutes les interfaces (0.0.0.0, ::, vide)."""
    return ecoute.strip() in ECOUTE_TOUTES


def ecoute_locale(ecoute: str) -> bool:
    """Vrai si `ecoute` est une adresse (ou le nom « localhost ») de la boucle locale : cabines du même PC seulement."""
    texte = ecoute.strip().lower()
    if texte == "localhost":
        return True
    try:
        return ipaddress.ip_address(texte).is_loopback
    except ValueError:
        return False


def adresse_utilisable(adresse: str) -> bool:
    """IPv4 joignable d'un autre PC du réseau local : ni boucle locale, ni liaison locale, ni 0.0.0.0, ni multidiffusion."""
    try:
        ip = ipaddress.ip_address(adresse)
    except ValueError:
        return False
    return (ip.version == 4 and not ip.is_loopback and not ip.is_link_local and not ip.is_unspecified
            and not ip.is_multicast)


def filtrer(adresses: Iterable[str]) -> list[str]:
    """Adresses utilisables (`adresse_utilisable`), dans l'ordre, sans doublon."""
    gardees: list[str] = []
    for adresse in adresses:
        if adresse_utilisable(adresse) and adresse not in gardees:
            gardees.append(adresse)
    return gardees


def adresse_principale() -> str | None:
    """Adresse source que le système prendrait pour joindre ADRESSE_SONDE (aucun paquet envoyé) ; None sans route."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sonde:
            sonde.connect((ADRESSE_SONDE, 9))
            return str(sonde.getsockname()[0])
    except OSError:
        return None


def adresses_du_nom() -> list[str]:
    """Adresses IPv4 du nom du PC ; [] si le nom ne se résout pas."""
    try:
        infos = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_DGRAM)
    except (OSError, UnicodeError):
        return []
    return [str(info[4][0]) for info in infos]


def adresses_reseau_local(principale: Callable[[], str | None] = adresse_principale,
                          du_nom: Callable[[], list[str]] = adresses_du_nom) -> list[str]:
    """Adresses IPv4 de réseau local de ce PC, la principale d'abord ; [] si le PC n'en a aucune."""
    premiere = principale()
    return filtrer(([premiere] if premiere else []) + du_nom())


def acces_cabines(ecoute: str, adresse_ecoute: str, port_tcp: int,
                  locales: Callable[[], list[str]] = adresses_reseau_local) -> dict:
    """Accès des cabines au serveur (bienvenue.reseau du poste instructeur) : `{adresses, port_tcp, local}`.

    `ecoute` : adresse d'écoute demandée ; `adresse_ecoute` : adresse numérique réellement ouverte. Écoute locale :
    aucune adresse, `local` vrai ; écoute sur toutes les interfaces : adresses de réseau local du PC ; sur une seule
    adresse : celle-ci (si elle est utilisable par un autre PC)."""
    if ecoute_locale(ecoute) or ecoute_locale(adresse_ecoute):
        return {"adresses": [], "port_tcp": int(port_tcp), "local": True}
    if ecoute_generale(ecoute) or ecoute_generale(adresse_ecoute):
        return {"adresses": locales(), "port_tcp": int(port_tcp), "local": False}
    return {"adresses": filtrer([adresse_ecoute]), "port_tcp": int(port_tcp), "local": False}


def texte_cabines(acces: dict) -> str:
    """« Cabines : 192.168.1.10 — port 47300 » (texte du bandeau du poste instructeur et des consoles)."""
    port = int(acces["port_tcp"])
    if acces.get("local"):
        return f"Cabines : local seulement — port {port}"
    adresses = acces.get("adresses") or []
    return f"Cabines : {', '.join(adresses) if adresses else 'aucune adresse réseau'} — port {port}"


def adresse_de_connexion(ecoute: str) -> str:
    """Adresse où un poste du même PC se connecte au serveur qui écoute sur `ecoute` (127.0.0.1 pour toutes les
    interfaces : un poste ne se connecte pas à 0.0.0.0)."""
    return ADRESSE_BOUCLE if ecoute_generale(ecoute) else ecoute.strip()
