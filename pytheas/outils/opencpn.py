# ETDEL © 2026 — configuration d'OpenCPN 5.14 pour une cabine : connexion NMEA en UDP et dossier de la carte S-57
"""Fragment de configuration OpenCPN 5.14.2 (ECDIS provisoire) pour la cabine n d'un exercice Pytheas.

    python -m pytheas.outils.opencpn --zone essai [--cabine 1] [--port 10110] [--adresse 0.0.0.0 | --multidiffusion]
                                    [--sortie FICHIER]

écrit un fragment au format du fichier de configuration d'OpenCPN (wxFileConfig, comme opencpn.ini) avec :
- [Settings/NMEADataSource] DataConnections : une connexion réseau UDP en entrée, NMEA 0183, sur le port de la cabine ;
- [ChartDirectories] ChartDir1 : le dossier ENC_ROOT des cellules S-57 de la zone (`pytheas.outils.carte_s57`) ;
  J11c : une zone peut en avoir plusieurs ([[carte.cellules]] de zone.toml : approche, port…), toutes dans ce dossier,
  qu'OpenCPN parcourt en entier (il choisit lui-même la cellule selon l'échelle d'affichage).
Par défaut, le fragment va dans le paquet local de la zone (bibliotheque/zones/<zone>/paquet/ecdis/
opencpn_cabine<n>.ini, hors git) ; l'outil n'écrit jamais dans une configuration d'OpenCPN existante (opencpn.ini,
opencpn.conf) : on recopie le fragment, OpenCPN fermé, ou on règle la connexion dans OpenCPN (notice
installation/NOTICE_OPENCPN.md).

Format vérifié sur OpenCPN 5.14.2 (Windows, 30/10/2026, dossier de configuration jetable ouvert par
`opencpn.exe -c <dossier>`, qui lit alors <dossier>\\opencpn.conf) : la chaîne de format de la sérialisation, lue dans
opencpn.exe, a 24 champs séparés par « ; »
(« %d;%d;%s;%d;%d;%s;%d;%d;%d;%d;%s;%d;%s;%d;%d;%d;%d;%d;%s;%d;%s;%d;%d;%s ») ; plusieurs connexions se séparent par
« | ». Type 1 (réseau) et protocole réseau 1 (UDP) ouvrent bien l'écoute UDP sur
le port (journal « MakeCommDriver: UDP:0.0.0.0:10110 ») ; le type 2 n'ouvre rien (ce n'est pas le réseau en 5.14).
OpenCPN réécrit la chaîne ci-dessous à l'identique en quittant. Les trames reçues : 0183 brut (une ou plusieurs
phrases par datagramme) et IEC 61162-450 (« UdPbC\\0 », bloc d'étiquette, phrases) sont toutes deux acceptées.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from pytheas.outils.carte_s57 import dossier_par_defaut

PORT_BASE = 10110                  # port UDP de la cabine 1 ; cabine n : PORT_BASE + n − 1 (schéma proposé)
ADRESSE_ECOUTE = "0.0.0.0"         # écoute sur toutes les interfaces du PC de la cabine
PREFIXE_MULTIDIFFUSION = "239.192.0."   # groupe de la cabine n : 239.192.0.n (portée locale d'organisation, RFC 2365)
VERSION_OPENCPN = "5.14.2"

# Champs de DataConnections, dans l'ordre de la sérialisation d'OpenCPN 5.14 (noms d'après les paramètres de connexion
# d'OpenCPN ; valeurs : celles vérifiées, ou les défauts qu'OpenCPN réécrit). Type 1 réseau, protocole réseau 1 UDP,
# protocole de données 0 NMEA 0183, sens 1 entrée, contrôle de la somme des phrases 1, connexion active 1.
CHAMPS = (
    "type", "protocole_reseau", "adresse", "port", "protocole_donnees", "port_serie", "debit", "controle_somme",
    "sens", "filtre_entree_type", "filtre_entree", "filtre_sortie_type", "filtre_sortie", "priorite", "garmin",
    "garmin_envoi", "furuno_gp3x", "active", "commentaire", "signalk_decouverte", "port_socketcan",
    "reconnexion_sans_donnees", "reserve_22", "reserve_23",
)
DEFAUTS = {
    "type": 1, "protocole_reseau": 1, "protocole_donnees": 0, "port_serie": "", "debit": 4800, "controle_somme": 1,
    "sens": 1, "filtre_entree_type": 0, "filtre_entree": "", "filtre_sortie_type": 0, "filtre_sortie": "",
    "priorite": 0, "garmin": 0, "garmin_envoi": 0, "furuno_gp3x": 0, "active": 1, "signalk_decouverte": 0,
    "port_socketcan": "", "reconnexion_sans_donnees": 0, "reserve_22": 0, "reserve_23": "",
}
FICHIERS_CONFIGURATION = ("opencpn.ini", "opencpn.conf")


class ErreurConfiguration(ValueError):
    """Réglage impossible ou écriture refusée."""


def port_cabine(numero: int) -> int:
    """Port UDP de la cabine n (n ≥ 1) : 10110 + (n − 1)."""
    if numero < 1:
        raise ErreurConfiguration(f"numéro de cabine ≥ 1 attendu : {numero}")
    return PORT_BASE + numero - 1


def groupe_multidiffusion(numero: int) -> str:
    if not 1 <= numero <= 254:
        raise ErreurConfiguration(f"numéro de cabine de 1 à 254 attendu : {numero}")
    return f"{PREFIXE_MULTIDIFFUSION}{numero}"


def connexion(port: int, adresse: str = ADRESSE_ECOUTE, commentaire: str = "Pytheas") -> str:
    """Une connexion de DataConnections (24 champs) : UDP en entrée, NMEA 0183."""
    if not 1 <= port <= 65535:
        raise ErreurConfiguration(f"port UDP hors bornes : {port}")
    for texte in (adresse, commentaire):
        if any(c in texte for c in ";|\n\r"):
            raise ErreurConfiguration(f"caractère interdit dans {texte!r}")
    valeurs = dict(DEFAUTS, adresse=adresse, port=port, commentaire=commentaire)
    return ";".join(str(valeurs[champ]) for champ in CHAMPS)


def lire_connexion(texte: str) -> dict:
    """Connexion de DataConnections → {champ: texte} (contrôle des essais)."""
    morceaux = texte.split(";")
    if len(morceaux) != len(CHAMPS):
        raise ErreurConfiguration(f"{len(morceaux)} champs au lieu de {len(CHAMPS)}")
    return dict(zip(CHAMPS, morceaux))


def dossier_cartes(nom_zone: str) -> Path:
    """Dossier ENC_ROOT des cellules S-57 de la zone (paquet local, `pytheas.outils.carte_s57`)."""
    return dossier_par_defaut(nom_zone) / "ENC_ROOT"


def _valeur_chemin(chemin: Path) -> str:
    """Chemin Windows tel qu'OpenCPN l'écrit dans sa configuration : barres obliques inverses doublées."""
    return str(chemin).replace("/", "\\").replace("\\", "\\\\")


def fragment(nom_zone: str, cabine: int, port: int, adresse: str, cartes: Path) -> str:
    """Texte du fragment de configuration (sections [Settings/NMEADataSource] et [ChartDirectories])."""
    return "\n".join([
        f"# ETDEL (c) 2026 - Pytheas, cabine {cabine}, zone {nom_zone} : fragment de configuration OpenCPN "
        f"{VERSION_OPENCPN}",
        "# A recopier OpenCPN ferme, dans opencpn.ini (ou opencpn.conf d'un dossier ouvert par opencpn.exe -c) ;",
        "# une connexion deja presente se garde en ajoutant celle-ci apres un '|'.",
        "[Settings/NMEADataSource]",
        f"DataConnections={connexion(port, adresse, f'Pytheas cabine {cabine}')}",
        "[ChartDirectories]",
        f"ChartDir1={_valeur_chemin(cartes)}",
        "",
    ])


def _dossiers_opencpn() -> list[Path]:
    """Dossiers de configuration d'OpenCPN connus sous Windows (lecture seule pour cet outil)."""
    dossiers = []
    for variable in ("ProgramData", "LOCALAPPDATA", "APPDATA"):
        valeur = os.environ.get(variable)
        if valeur:
            dossiers.append(Path(valeur) / "opencpn")
    return dossiers


def verifier_sortie(chemin: Path) -> None:
    """Refuse d'écrire dans une configuration d'OpenCPN (fichier opencpn.ini/.conf, dossier de configuration)."""
    chemin = Path(chemin).resolve()
    if chemin.name.lower() in FICHIERS_CONFIGURATION:
        raise ErreurConfiguration(f"{chemin} : l'outil n'écrit pas dans une configuration d'OpenCPN")
    for dossier in _dossiers_opencpn():
        try:
            chemin.relative_to(dossier.resolve())
        except ValueError:
            continue
        raise ErreurConfiguration(f"{chemin} : dossier de configuration d'OpenCPN, écriture refusée")


def ecrire(chemin: Path, texte: str) -> Path:
    verifier_sortie(chemin)
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8", newline="\n") as fichier:
        fichier.write(texte)
    return chemin


def main(arguments: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m pytheas.outils.opencpn",
                                        description="Fragment de configuration OpenCPN 5.14 d'une cabine Pytheas.")
    analyseur.add_argument("--zone", default="essai", help="zone de la bibliothèque (défaut : essai)")
    analyseur.add_argument("--cabine", type=int, default=1, help="numéro de la cabine (défaut : 1)")
    analyseur.add_argument("--port", type=int, default=None,
                           help="port UDP (défaut : 10110 + numéro de cabine − 1)")
    choix = analyseur.add_mutually_exclusive_group()
    choix.add_argument("--adresse", default=None, help="adresse d'écoute (défaut : 0.0.0.0, toutes les interfaces)")
    choix.add_argument("--multidiffusion", action="store_true",
                       help="écouter le groupe 239.192.0.<cabine> au lieu de l'envoi direct")
    analyseur.add_argument("--sortie", type=Path, default=None,
                           help="fichier à écrire (défaut : bibliotheque/zones/<zone>/paquet/ecdis/"
                                "opencpn_cabine<n>.ini)")
    args = analyseur.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # console Windows (cp1252)
    try:
        port = args.port if args.port is not None else port_cabine(args.cabine)
        adresse = groupe_multidiffusion(args.cabine) if args.multidiffusion else (args.adresse or ADRESSE_ECOUTE)
        cartes = dossier_cartes(args.zone)
        texte = fragment(args.zone, args.cabine, port, adresse, cartes)
        sortie = args.sortie or cartes.parent / f"opencpn_cabine{args.cabine}.ini"
        chemin = ecrire(sortie, texte)
    except ErreurConfiguration as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 2
    print(texte, end="")
    print(f"Fragment écrit : {chemin}")
    cellules = sorted(c.name for c in cartes.glob("*.000"))
    if not cellules:
        print(f"Attention : aucune cellule dans {cartes} ; la produire par "
              f"python -m pytheas.outils.carte_s57 --zone {args.zone}")
    else:
        print(f"Cellules S-57 du dossier : {', '.join(cellules)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
