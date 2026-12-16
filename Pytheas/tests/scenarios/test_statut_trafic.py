# ETDEL © 2026 — tests du statut de navigation du trafic (feux, marques, AIS, point de route) et de la livrée en place
"""docs/50_postes.md, À faire 0.26.0 : statut de navigation du trafic défini à sa création (scénario, ajout en direct),
modifiable à un point de route, journalisé et rejoué au bit près ; feux et marques du RIPAM qui en découlent, jour et
nuit (§ 9.3) ; état de navigation AIS accordé (docs/20_instruments.md § 6.6) ; livrée modifiable en place (§ 9.4)."""

from __future__ import annotations

import pytest

from pytheas.commun.bibliotheque import ErreurBibliotheque
from pytheas.commun.protocole import STATUTS_TRAFIC
from pytheas.serveur.commandes import message_navires
from pytheas.serveur.feux_navire import NOMS_FEUX, feux_pnj, marques_pnj, situation_pnj, statut_ais
from pytheas.serveur.flux import Flux, instantane_mesure
from pytheas.serveur.publication import Instantane, navires_publies, prendre_instantane
from pytheas.serveur.salle import preparation_depuis_scenario, scenario_toml
from pytheas.serveur.scenario.exercice import changer_livree, charger_exercice, pnj_depuis_journal, preparer_pnj

from .conftest import E0, N0
from .test_feux_trafic import MILLE, NUIT, ROUTE, allumes, feux_du_monde

COTES_POUPE = {"cote_babord", "cote_tribord", "poupe"}
# Statut → (feux la nuit sans erre, feux de plus en erre, marques de haut en bas, état de navigation AIS) : RIPAM règles
# 23 a, 27 a et b, 28, 30 a à d ; ITU-R M.1371-5, message 1.
ATTENDUS = {
    "route": (ROUTE, set(), "", 0),
    "mouillage": ({"mouillage_avant", "mouillage_arriere", "ponts"}, set(), "B", 1),
    "non_maitre": ({"rouge_1", "rouge_3"}, COTES_POUPE, "BB", 2),
    "manoeuvre_restreinte": ({"rouge_1", "blanc_2", "rouge_3"}, ROUTE, "BLB", 3),
    "tirant_eau": (ROUTE | {"rouge_1", "rouge_3", "rouge_4"}, set(), "C", 4),
    "echoue": ({"rouge_1", "rouge_3", "mouillage_avant", "mouillage_arriere"}, set(), "BBB", 6),
    "a_quai": ({"ponts"}, set(), "", 5),           # 0.31.0, décision d'ETDEL du 17/11/2026 ; AIS 5 « moored »
}


def route_wgs(scenario, points, vitesse_noeuds=4.0):
    """Table [navires.route] du scénario : points (n, e, statut ou None) du plan de calcul écrits en WGS84."""
    texte = f"[navires.route]\nvitesse_noeuds = {vitesse_noeuds!r}\n"
    for n, e, statut in points:
        lat, lon = scenario.wgs(n, e)
        texte += f"[[navires.route.points]]\nlat = {lat!r}\nlon = {lon!r}\n"
        texte += f'statut = "{statut}"\n' if statut else ""
    return texte


def avancer_jusqu_au_statut(monde, nom, statut, pas_max=4000):
    for _ in range(pas_max):
        monde.avancer()
        if monde.etats[nom].discrets.get("statut") == statut:
            return
    raise AssertionError(f"« {nom} » n'a pas pris le statut « {statut} » en {pas_max} pas")


def etats_ais(exercice) -> dict[str, int]:
    """État de navigation (bits 38 à 41) du message AIS 1 de chaque navire émis à la prochaine échéance."""
    instantane = instantane_mesure(exercice, prendre_instantane(exercice.monde))
    publication = Flux().publication(exercice, instantane, False, 1.0, 0.0, 0, True)
    etats = {}
    for nom, _, vdm in publication._messages_ais():
        bits = "".join(format((v - 8 if (v := ord(c) - 48) > 40 else v), "06b") for c in vdm[0].split(",")[5])
        if int(bits[:6], 2) == 1:
            etats[nom] = int(bits[38:42], 2)
    return etats


# --- Feux, marques et AIS de chaque statut (§ 9.3) -------------------------------------------------------------------
def test_9_3_tous_les_statuts_ont_leurs_feux():
    assert set(ATTENDUS) | {"peche"} == set(STATUTS_TRAFIC)


@pytest.mark.parametrize("erre", [False, True])
@pytest.mark.parametrize("statut", sorted(ATTENDUS))
def test_9_3_feux_et_marques_de_chaque_statut_jour_et_nuit(statut, erre):
    """§ 9.3 : feux et marques du RIPAM qui découlent du statut, la nuit (feux de plus en erre : r. 27 a iii, b iii) ;
    de jour, feux éteints et marques hissées ; état de navigation AIS accordé."""
    feux, en_erre, marques, ais = ATTENDUS[statut]
    situation = situation_pnj(None, statut, NOMS_FEUX)
    assert allumes(feux_pnj(NOMS_FEUX, situation, erre, True, 10.0 * MILLE)) == feux | (en_erre if erre else set())
    assert feux_pnj(NOMS_FEUX, situation, erre, False, 10.0 * MILLE) == 0
    assert marques_pnj(situation) == marques and statut_ais(situation) == ais


def test_9_3_navire_fige_prend_le_statut_de_sa_situation():
    """§ 9.3 : figé par un contact, le statut donné cède à celui de la situation."""
    assert situation_pnj({"cause": "echouage"}, "mouillage", NOMS_FEUX) == "echoue"
    assert situation_pnj({"cause": "abordage"}, "peche", NOMS_FEUX) == "non_maitre"


def test_9_3_statut_par_defaut_peche_pour_un_navire_de_peche(scenario):
    """§ 9.3 : sans statut donné : en pêche pour un navire de pêche, en route sinon ; chalutier en pêche sans erre :
    feux de pêche et feu de mât (r. 26 b), ni feux de côté ni de poupe (r. 26 b iii)."""
    fiche = scenario(scenario.navire("chalut", modele="chalutier_16", vitesse=0.0),
                     scenario.navire("ferry", e=E0 + 2000.0, vitesse=0.0), simulation=NUIT)
    monde = charger_exercice(fiche).monde
    monde.avancer()
    assert "statut" not in monde.etats["chalut"].discrets
    assert monde.statut_pnj("chalut", monde.etats["chalut"]) == "peche"
    assert monde.statut_pnj("ferry", monde.etats["ferry"]) == "route"
    assert feux_du_monde(monde, "chalut") == {"mat_avant", "peche_vert", "peche_blanc"}
    assert monde.marques("chalut") == "VH" and feux_du_monde(monde, "ferry") == ROUTE


# --- Statut défini à la création ------------------------------------------------------------------------------------
def test_9_3_statut_donne_par_le_scenario(scenario):
    """§ 9.3 : statut défini à la création (scénario) : feux et marques, statut publié (vérité), AIS accordé."""
    fiche = scenario(scenario.navire("ancre", vitesse=0.0, suite='statut = "mouillage"'),
                     scenario.navire("chalut", modele="chalutier_16", e=E0 + 2000.0, vitesse=3.0),
                     scenario.navire("ferry", e=E0 + 4000.0), simulation=NUIT)
    exercice = charger_exercice(fiche)
    monde = exercice.monde
    monde.avancer()
    assert monde.etats["ancre"].discrets["statut"] == "mouillage"
    assert feux_du_monde(monde, "ancre") == {"mouillage_avant", "mouillage_arriere", "ponts"}
    assert monde.marques("ancre") == "B"
    publies = navires_publies(exercice, prendre_instantane(monde))
    assert {nom: publie["statut"] for nom, publie in publies.items()} == {
        "ancre": "mouillage", "chalut": "peche", "ferry": "route"}
    assert etats_ais(exercice) == {"ancre": 1, "chalut": 7, "ferry": 0}


def test_9_3_trafic_ajoute_avant_le_declenchement_publie_avec_son_statut(scenario):
    """§ 9.3, § 10.2 : trafic ajouté après le lancement, avant le déclenchement du temps (déposé, pas encore au monde) :
    l'aperçu publié le montre en navire de trafic avec son statut, par défaut compris (chalutier : en pêche), le même
    qu'au premier pas."""
    exercice = charger_exercice(scenario())
    monde = exercice.monde
    for nom, statut, e in (("chalut", "", E0), ("ancre", "mouillage", E0 + 500.0)):
        depot, navire = preparer_pnj(exercice, {"nom": nom, "modele": "chalutier_16", "titre": nom,
                                                "n": N0 + 3000.0, "e": e, "cap": 0.0, "vitesse": 0.0, "livree": "",
                                                "route": None, "statut": statut})
        monde.ajouter_en_direct(depot)
        exercice.navires[nom] = navire
    etats, commandes = monde.apercu_en_attente(monde.etats, monde.commandes)
    attendus = {"cible": "route", "chalut": "peche", "ancre": "mouillage"}
    apercu = navires_publies(exercice, Instantane(monde.numero_pas, monde.heure, etats, commandes))
    assert {nom: publie["statut"] for nom, publie in apercu.items()} == attendus
    assert apercu["chalut"]["barres"] == [] and apercu["chalut"]["regimes"] == []       # publié en navire de trafic
    monde.avancer()
    publies = navires_publies(exercice, prendre_instantane(monde))
    assert {nom: publie["statut"] for nom, publie in publies.items()} == attendus


@pytest.mark.parametrize("navire, motif", [
    (dict(suite='statut = "ancre"'), "statut"),
    (dict(suite='statut = "peche"'), "feux de pêche"),                  # ferry : pas de feux de pêche
    (dict(joue=True, suite='statut = "mouillage"\ncabine = "Cabine 1"'), "non joué"),
])
def test_9_3_statut_refuse_au_scenario(scenario, navire, motif):
    with pytest.raises(ErreurBibliotheque, match=motif):
        charger_exercice(scenario(scenario.navire(**navire)))


def test_9_3_a_quai_refuse_a_un_point_de_route(scenario):
    """0.31.0 : « a_quai » à la création seulement ; à un point de route, refusé (jalon Amarrage)."""
    route = route_wgs(scenario, [(N0 + 500.0, E0, "a_quai")])
    with pytest.raises(ErreurBibliotheque, match="statut"):
        charger_exercice(scenario(scenario.navire(suite=route)))


def test_9_3_statut_ecrit_et_relu_avec_la_preparation(scenario):
    """§ 10.1 : le statut au départ et ceux des points de route passent de la préparation au scénario enregistré."""
    route = route_wgs(scenario, [(N0 + 500.0, E0, "peche"), (N0 + 3000.0, E0, None)])
    fiche = scenario(scenario.navire("chalut", modele="chalutier_16", suite='statut = "route"\n' + route))
    preparation = preparation_depuis_scenario(fiche)
    (navire,) = preparation["navires"]
    assert navire["statut"] == "route" and [p.get("statut") for p in navire["route"]["points"]] == ["peche", None]
    (ecrit,) = scenario_toml(preparation)["navires"]
    assert ecrit["statut"] == "route" and [p.get("statut") for p in ecrit["route"]["points"]] == ["peche", None]


# --- Statut changé à un point de route -----------------------------------------------------------------------------
def test_9_3_statut_change_au_passage_d_un_point_de_route(scenario):
    """§ 9.3 : chalutier en transit (statut « route ») qui se met en pêche au point 0, 40 m devant lui : il prend le
    statut en passant le point (événement journalisé), ses feux et ses marques suivent dans le même état (l'état
    publié après ce pas montre statut, feux et marques accordés)."""
    route = route_wgs(scenario, [(N0 + 40.0, E0, "peche"), (N0 + 4000.0, E0, None)])
    fiche = scenario(scenario.navire("chalut", modele="chalutier_16", vitesse=4.0,
                                     suite='statut = "route"\n' + route), simulation=NUIT)
    monde = charger_exercice(fiche).monde
    monde.avancer()
    assert feux_du_monde(monde, "chalut") == {"mat_avant", "cote_babord", "cote_tribord", "poupe"}
    assert monde.marques("chalut") == ""
    avancer_jusqu_au_statut(monde, "chalut", "peche")
    (evenement,) = [e for e in monde.evenements if e.get("quoi") == "statut"]
    assert evenement == {"genre": "route", "quoi": "statut", "point": 0, "statut": "peche", "pas": evenement["pas"],
                         "navire": "chalut"}
    assert abs(float(monde.etats["chalut"].eta[0]) - (N0 + 40.0)) < 1.0
    assert feux_du_monde(monde, "chalut") == {"mat_avant", "peche_vert", "peche_blanc"} | COTES_POUPE
    assert monde.marques("chalut") == "VH"


def test_9_3_statut_en_direct_journalise_et_rejoue_au_bit_pres(scenario):
    """§ 9.3, § 4.8 : navire ajouté en direct avec son statut, puis route dont un point change le statut ; un second
    monde, rejoué des seuls journaux (ajout, route) avec leur pas, finit au bit près dans le même état."""
    fiche = scenario(simulation=NUIT)
    joue = charger_exercice(fiche)
    monde = joue.monde
    for _ in range(5):
        monde.avancer()
    depot, navire = preparer_pnj(joue, {"nom": "nuc", "modele": "ferry_108", "titre": "nuc", "n": N0 + 3000.0,
                                        "e": E0, "cap": 0.0, "vitesse": 3.0, "livree": "", "route": None,
                                        "statut": "non_maitre"})
    assert depot.description["etat"]["discrets"]["statut"] == "non_maitre"
    monde.ajouter_en_direct(depot)
    joue.navires[depot.nom] = navire
    for _ in range(3):
        monde.avancer()
    assert feux_du_monde(monde, "nuc") == {"rouge_1", "rouge_3"} | COTES_POUPE             # non maître, en erre
    route = {"points": [{"n": N0 + 3030.0, "e": E0, "vitesse": None, "attente": 0.0, "rayon": None, "barre": None,
                         "statut": "manoeuvre_restreinte"},
                        {"n": N0 + 8000.0, "e": E0, "vitesse": None, "attente": 0.0, "rayon": None, "barre": None}],
             "vitesse": 3.0, "depart": None, "fin": "continuer"}
    monde.regler_route("nuc", route)
    avancer_jusqu_au_statut(monde, "nuc", "manoeuvre_restreinte")
    for _ in range(20):
        monde.avancer()
    assert monde.marques("nuc") == "BLB"
    assert monde.journal_routes[-1][2]["points"][0]["statut"] == "manoeuvre_restreinte"

    rejeu = charger_exercice(fiche)
    autre = rejeu.monde
    while autre.numero_pas < monde.numero_pas:
        for pas, action, description in monde.journal_pnj:
            if pas == autre.numero_pas and action == "ajouter":
                depot, navire = pnj_depuis_journal(rejeu, description)
                autre.ajouter_en_direct(depot)
                rejeu.navires[depot.nom] = navire
        for pas, nom, route_journal in monde.journal_routes:
            if pas == autre.numero_pas:
                autre.regler_route(nom, route_journal)
        autre.avancer()
    assert {nom: etat.empreinte() for nom, etat in autre.etats.items()} == {
        nom: etat.empreinte() for nom, etat in monde.etats.items()}
    assert autre.etats["nuc"].discrets["statut"] == "manoeuvre_restreinte"


# --- Livrée changée en place (§ 9.4) ---------------------------------------------------------------------------------
def test_9_4_livree_changee_en_place(scenario):
    """§ 9.4 : l'instructeur change la livrée d'un navire de trafic sans le retirer ni le recréer : seul son navire de
    l'exercice change ; le monde ne bouge pas ; « hasard » en prend une autre que la sienne et celle de l'autre
    pétrolier ; livrée inconnue refusée."""
    fiche = scenario(scenario.navire("vlcc_1", modele="kvlcc2", suite='livree = "bordeaux"'),
                     scenario.navire("vlcc_2", modele="kvlcc2", e=E0 + 3000.0, suite='livree = "vert_sombre"'))
    exercice = charger_exercice(fiche)
    monde = exercice.monde
    monde.avancer()
    etat, navire = monde.etats["vlcc_1"], exercice.navires["vlcc_1"]
    assert changer_livree(exercice, "vlcc_1", "rouge_navette") == "rouge_navette"
    assert exercice.navires["vlcc_1"] is navire and monde.etats["vlcc_1"] is etat
    (decrit,) = [n for n in message_navires(exercice)["navires"] if n["nom"] == "vlcc_1"]
    assert decrit["livree"] == "rouge_navette" and list(decrit["apparence"]["livrees"]) == ["rouge_navette"]
    assert changer_livree(exercice, "vlcc_1", "hasard") not in ("rouge_navette", "vert_sombre")
    assert changer_livree(exercice, "vlcc_1", "") == "" and "livree" not in [
        n for n in message_navires(exercice)["navires"] if n["nom"] == "vlcc_1"][0]
    with pytest.raises(ErreurBibliotheque, match="livrée inconnue"):
        changer_livree(exercice, "vlcc_1", "pas_une_livree")
