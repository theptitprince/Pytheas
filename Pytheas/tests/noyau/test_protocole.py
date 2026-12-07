# ETDEL © 2026 — tests du noyau : trames d'exemple, forme canonique, constantes Python et GDScript, version (§ 4.4)
"""§ 4.4 : les trames d'exemple versionnées sont lues à l'identique (forme canonique) ; toute trame invalide est
refusée ; les deux mises en œuvre (`protocole.py`, `Phileas/reseau/protocole.gd`) suivent la même spécification ; la
version du protocole est vérifiée à la connexion."""

from __future__ import annotations

import json
import math
import re
import struct

import pytest

from pytheas.commun import protocole
from pytheas.commun.protocole import PORT_TCP_DEFAUT, PORT_UDP_DEFAUT, PROTOCOLE, ErreurProtocole, lire_message

from .conftest import PHILEAS, RACINE

EXEMPLES = RACINE / "pytheas" / "commun" / "exemples_protocole"
VALIDES = sorted(EXEMPLES.glob("*.json"))
INVALIDES = sorted((EXEMPLES / "invalides").glob("*.json"))


def _lire(fichier) -> dict:
    return json.loads(fichier.read_text(encoding="utf-8"))


def _identiques(a, b) -> bool:
    """Égalité de deux formes canoniques (spécification § 4.3) : mêmes types (un booléen n'est pas un nombre, un
    entier n'est pas un flottant), flottants comparés par leur motif binaire (−0.0 ≠ +0.0)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_identiques(a[cle], b[cle]) for cle in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_identiques(x, y) for x, y in zip(a, b))
    if isinstance(a, float):
        return struct.pack("<d", a) == struct.pack("<d", b)
    return a == b


def _formes(trame: str) -> list:
    """La trame telle que le réseau la donne (octets UTF-8) et en texte ; texte seul si elle n'a pas de forme UTF-8."""
    try:
        return [trame.encode("utf-8"), trame]
    except UnicodeEncodeError:
        return [trame]


def test_le_jeu_d_exemples_est_la():
    assert len(VALIDES) > 100 and len(INVALIDES) > 100


@pytest.mark.parametrize("fichier", VALIDES, ids=lambda f: f.stem)
def test_trame_valide_lue_a_sa_forme_canonique(fichier):
    exemple = _lire(fichier)
    assert set(exemple) == {"description", "trame", "lu"}
    for trame in _formes(exemple["trame"]):
        lu = lire_message(trame)
        assert _identiques(lu, exemple["lu"]), f"lu : {json.dumps(lu, ensure_ascii=False, sort_keys=True)}"


@pytest.mark.parametrize("fichier", INVALIDES, ids=lambda f: f.stem)
def test_trame_invalide_refusee(fichier):
    exemple = _lire(fichier)
    assert set(exemple) == {"description", "trame", "motif"}
    for trame in _formes(exemple["trame"]):
        with pytest.raises(ErreurProtocole):
            lire_message(trame)


# --- Version du protocole --------------------------------------------------------------------------------------------
def _avec_protocole(nom: str, version) -> str:
    message = json.loads(_lire(EXEMPLES / f"{nom}.json")["trame"])
    assert message["protocole"] == PROTOCOLE
    message["protocole"] = version
    return json.dumps(message)


@pytest.mark.parametrize("message", ("bonjour", "bienvenue"))
def test_version_du_protocole_refusee_si_elle_differe(message):
    """« Version du protocole (PROTOCOLE, 1) vérifiée à la connexion » : la version en vigueur est lue, toute autre
    est refusée, du client comme du serveur."""
    assert PROTOCOLE == 1
    assert lire_message(_avec_protocole(message, PROTOCOLE))["protocole"] == PROTOCOLE
    for autre in (PROTOCOLE + 1, PROTOCOLE - 1, 0, -PROTOCOLE, PROTOCOLE + 0.5, str(PROTOCOLE), None, True):
        with pytest.raises(ErreurProtocole):
            lire_message(_avec_protocole(message, autre))


def test_ports_par_defaut():
    assert (PORT_TCP_DEFAUT, PORT_UDP_DEFAUT) == (47300, 47301)


# --- Constantes Python et GDScript -----------------------------------------------------------------------------------
_CONST = re.compile(r"^const\s+([A-Z][A-Z0-9_]*)\s*(?::\s*[^=]*?)?=\s*(.*)$")
_FONCTIONS_GD = {"true": True, "false": False, "null": None, "PI": math.pi, "TAU": math.tau, "INF": math.inf,
                 "deg_to_rad": math.radians, "pow": pow, "PackedStringArray": list, "PackedFloat64Array": list,
                 "PackedInt32Array": list, "sqrt": math.sqrt}


def _sans_commentaire(ligne: str) -> str:
    """Ligne GDScript sans son commentaire (un # dans une chaîne n'en est pas un)."""
    chaine = None
    for i, c in enumerate(ligne):
        if chaine:
            if c == chaine and ligne[i - 1] != "\\":
                chaine = None
        elif c in "\"'":
            chaine = c
        elif c == "#":
            return ligne[:i]
    return ligne


def _ouverte(expression: str) -> bool:
    sans_chaines = re.sub(r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'", "", expression)
    return any(sans_chaines.count(o) > sans_chaines.count(f) for o, f in ("[]", "()", "{}"))


def constantes_gd(texte: str) -> tuple[dict, list[str]]:
    """Constantes de premier niveau d'un script GDScript (`const NOM := expression`, sur une ou plusieurs lignes),
    évaluées dans l'ordre ; noms de celles dont l'expression n'est pas un littéral ou un calcul simple."""
    constantes, non_lues = {}, []
    lignes = texte.splitlines()
    i = 0
    while i < len(lignes):
        trouve = _CONST.match(_sans_commentaire(lignes[i]).rstrip())
        i += 1
        if not trouve:
            continue
        nom, expression = trouve.group(1), trouve.group(2)
        while _ouverte(expression) or expression.rstrip().endswith(("+", ",", "\\")):
            expression = expression.rstrip().rstrip("\\") + " " + _sans_commentaire(lignes[i]).strip()
            i += 1
        try:
            constantes[nom] = eval(expression, {"__builtins__": {}}, {**_FONCTIONS_GD, **constantes})
        except Exception:
            non_lues.append(nom)
    return constantes, non_lues


def _commun(valeur):
    """Valeur d'une constante sous une forme commune aux deux langages (suites en listes, ensembles triés)."""
    if isinstance(valeur, dict):
        return {str(cle): _commun(v) for cle, v in valeur.items()}
    if isinstance(valeur, (set, frozenset)):
        return sorted(_commun(v) for v in valeur)
    if isinstance(valeur, (list, tuple)):
        return [_commun(v) for v in valeur]
    return valeur


def _constantes_python() -> dict:
    return {nom: _commun(valeur) for nom, valeur in vars(protocole).items()
            if nom.isupper() and not nom.startswith("_")
            and isinstance(valeur, (bool, int, float, str, tuple, list, dict, frozenset, set))}


@pytest.fixture(scope="module")
def gd() -> tuple[dict, list[str]]:
    fichier = PHILEAS / "reseau" / "protocole.gd"
    if not fichier.is_file():
        pytest.skip(f"{fichier} absent")
    constantes, non_lues = constantes_gd(fichier.read_text(encoding="utf-8"))
    return {nom: _commun(valeur) for nom, valeur in constantes.items()}, non_lues


def test_lecture_du_gdscript(gd):
    """Garde : le texte GDScript est bien lu (constantes de base présentes, aucune expression illisible)."""
    constantes, non_lues = gd
    assert non_lues == []
    assert len(constantes) > 150
    assert constantes["PROTOCOLE"] == 1 and constantes["TYPES_UDP"] == ["abonnement", "etat", "monde", "instruments"]


def test_constantes_communes_identiques(gd):
    """Toute constante qui porte le même nom dans `protocole.py` et dans `protocole.gd` a la même valeur ; les suites
    dans le même ordre (indices publiés : modes, instruments, postes…), sauf les listes de types de messages
    (`TYPES_…`), dont l'ordre ne porte rien."""
    constantes, _ = gd
    python = _constantes_python()
    communes = sorted(set(python) & set(constantes))
    assert len(communes) > 150

    def valeur(table, nom):
        return sorted(table[nom]) if nom.startswith("TYPES_") else table[nom]
    ecarts = {nom: (python[nom], constantes[nom]) for nom in communes
              if valeur(python, nom) != valeur(constantes, nom)}
    assert not ecarts


def test_constantes_du_poste_tenues_ailleurs_par_le_serveur(gd):
    """Constantes que `protocole.gd` déclare et que le serveur tient hors de `protocole.py` : mêmes valeurs."""
    from pytheas.commun.nmea import ENTETE_450
    from pytheas.serveur.boucle import ACCELERATION_MAX

    constantes, _ = gd
    assert constantes["ACCELERATION_MAX"] == ACCELERATION_MAX
    assert constantes["ENTETE_NMEA_450"].encode("ascii") == ENTETE_450.rstrip(bytes(1))
    assert {constantes["FENETRE_ECDIS"], constantes["FENETRE_RADAR"]} <= set(protocole.FENETRES)
