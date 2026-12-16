# ETDEL © 2026 — tests du trafic en direct sur un monde en mémoire : ajouter, déplacer, retirer (§ 9.1, § 9, § 8)
"""§ 9.1 « En direct » et « Objet du monde » (docs/50_postes.md) : trafic ajouté, déplacé, retiré sur le monde de
`charger_exercice(...).monde` ; tout navire de la bibliothèque peut être de trafic (§ 9, § 8)."""

from __future__ import annotations

import math

import pytest

from pytheas.commun.bibliotheque import ErreurBibliotheque, lister_navires
from pytheas.commun.protocole import lire_route
from pytheas.serveur.scenario.exercice import charger_exercice, preparer_pnj

from .conftest import BASSE_E, BASSE_N, DT, E0, N0, NOEUD, route


def demande(nom, modele="ferry_cote_d_opale", n=N0 + 3000.0, e=E0, cap=0.0, vitesse=5.0, une_route=None):
    """Navire du message pnj « ajouter », forme canonique."""
    return {"nom": nom, "modele": modele, "titre": nom, "n": n, "e": e, "cap": cap, "vitesse": vitesse, "livree": "",
            "route": une_route}


@pytest.fixture
def exercice(scenario):
    return charger_exercice(scenario())


def ajouter(exercice, **arguments):
    depot, navire = preparer_pnj(exercice, demande(**arguments))
    exercice.monde.ajouter_en_direct(depot)
    exercice.navires[depot.nom] = navire
    return depot


def position(monde, nom):
    etat = monde.etats[nom]
    return float(etat.eta[0]), float(etat.eta[1])


# --- Ajouter -------------------------------------------------------------------------------------------------------------
def test_9_1_trafic_ajoute_entre_au_monde_au_debut_du_pas_suivant(exercice):
    """§ 9.1 : ajouté en direct, il entre au monde au début du pas suivant, son état de départ complet écrit au
    journal avec le numéro du pas (rejeu au bit près, § 4.8)."""
    monde = exercice.monde
    for _ in range(7):
        monde.avancer()
    depot = ajouter(exercice, nom="nouveau", vitesse=5.0)
    assert "nouveau" not in monde.etats
    monde.avancer()
    assert "nouveau" in monde.etats and monde.est_cinematique("nouveau") and "nouveau" in monde.pnj
    pas, action, ecrit = monde.journal_pnj[-1]
    assert (pas, action) == (7, "ajouter")
    assert ecrit["etat"]["eta"] == [float(x) for x in depot.etat.eta]
    assert ecrit["etat"]["nu"] == [float(x) for x in depot.etat.nu]
    assert ecrit["etat"]["discrets"] == depot.etat.discrets and ecrit["navire"]["modele"] == "ferry_cote_d_opale"
    # Il a vécu le pas 7 : 5 m/s sur son cap pendant 20 ms.
    n, e = position(monde, "nouveau")
    assert math.hypot(n - (N0 + 3000.0), e - E0) == pytest.approx(5.0 * DT, abs=1e-9)


def test_9_1_nom_deja_pris_refuse(exercice):
    with pytest.raises(ValueError):
        ajouter(exercice, nom="cible")
    ajouter(exercice, nom="nouveau")
    with pytest.raises(ValueError):                                    # déjà déposé, pas encore au monde
        ajouter(exercice, nom="nouveau")


@pytest.mark.parametrize("arguments, motif", [
    (dict(modele="navire_qui_n_existe_pas"), "navire_qui_n_existe_pas"),
    (dict(n=N0 + 28000.0), "hors de l'emprise"),
    (dict(modele="kvlcc2", n=BASSE_N, e=BASSE_E), "échoué"),
])
def test_9_1_ajout_impossible_refuse_en_clair_sans_toucher_au_monde(exercice, arguments, motif):
    """§ 10.2 : un navire invalide ne bloque pas le reste : refus en clair, le monde continue."""
    with pytest.raises(ErreurBibliotheque, match=motif):
        preparer_pnj(exercice, demande(nom="nouveau", **arguments))
    exercice.monde.avancer()
    assert set(exercice.monde.etats) == {"cible"}


def test_9_1_trafic_ajoute_avec_sa_route(exercice):
    """§ 9.1 : routé en direct dès l'ajout : la route est suivie depuis le point 0."""
    une_route = lire_route(route([(N0 + 3000.0, E0 + 4000.0)], 5.0, fin="stopper"))
    ajouter(exercice, nom="nouveau", une_route=une_route)
    for _ in range(8000):                                              # 160 s : l'arc de reprise est fini
        exercice.monde.avancer()
    etat = exercice.monde.etats["nouveau"]
    assert exercice.monde.route("nouveau") == une_route
    releve = math.atan2(E0 + 4000.0 - float(etat.eta[1]), N0 + 3000.0 - float(etat.eta[0]))
    assert abs(math.remainder(float(etat.eta[5]) - releve, 2 * math.pi)) < 1e-6           # fait route sur son point


# --- Déplacer, retirer ---------------------------------------------------------------------------------------------------
def test_9_1_trafic_deplace_au_debut_du_pas_suivant(exercice):
    """§ 9.1, § 10.2 : déplacé en direct (cap et vitesse réglés), au début du pas suivant, journalisé."""
    monde = exercice.monde
    monde.avancer()
    cap = math.radians(90.0)
    monde.deplacer("cible", N0 + 5000.0, E0 + 1000.0, cap, 3.0)
    assert position(monde, "cible")[0] < N0 + 10.0
    monde.avancer()
    assert position(monde, "cible") == pytest.approx((N0 + 5000.0, E0 + 1000.0 + 3.0 * DT), abs=1e-9)
    assert float(monde.etats["cible"].eta[5]) == cap and float(monde.etats["cible"].nu[0]) == 3.0
    assert monde.journal_deplacements[-1] == (1, "cible", N0 + 5000.0, E0 + 1000.0, cap, 3.0)


def test_9_1_trafic_retire_au_debut_du_pas_suivant(exercice):
    """§ 9.1 : retiré en direct : il quitte le monde au début du pas suivant, journalisé ; le monde continue."""
    monde = exercice.monde
    ajouter(exercice, nom="nouveau")
    monde.avancer()
    monde.retirer_en_direct("cible")
    assert "cible" in monde.etats
    monde.avancer()
    assert "cible" not in monde.etats and "cible" not in monde.pnj and "cible" not in monde.modeles
    assert monde.journal_pnj[-1] == (1, "retirer", {"nom": "cible"})
    for _ in range(10):
        monde.avancer()
    assert set(monde.etats) == {"nouveau"} and monde.numero_pas == 12


def test_9_1_deplace_puis_retire_avant_le_pas_suivant_n_arrete_pas_le_monde(exercice):
    """Cas qui a planté : navire déplacé puis retiré avant le pas suivant ; le monde doit continuer."""
    monde = exercice.monde
    ajouter(exercice, nom="nouveau")
    monde.avancer()
    monde.deplacer("cible", N0 + 5000.0, E0, 0.0, 2.0)
    monde.retirer_en_direct("cible")
    monde.avancer()
    monde.avancer()
    assert set(monde.etats) == {"nouveau"} and monde.numero_pas == 3


def test_9_1_ordres_en_attente_d_un_navire_retire_n_arretent_pas_le_monde(exercice):
    """Même famille : route, libération, éclairage et déplacement déposés pour un navire retiré au même pas."""
    monde = exercice.monde
    ajouter(exercice, nom="nouveau")
    monde.avancer()
    monde.regler_route("cible", lire_route(route([(N0 + 3000.0, E0)], 5.0, fin="stopper")))
    monde.liberer("cible")
    monde.deplacer("cible", N0 + 5000.0, E0, 0.0, 2.0)
    monde.retirer_en_direct("cible")
    monde.avancer()
    assert set(monde.etats) == {"nouveau"}
    with pytest.raises(KeyError):                                      # il n'existe plus : refus net, pas de dépôt
        monde.deplacer("cible", N0, E0, 0.0, 0.0)


def test_9_1_ajoute_puis_retire_puis_rajoute(exercice):
    """Un nom libéré par un retrait se reprend ; le dernier navire de trafic peut partir (monde vide)."""
    monde = exercice.monde
    monde.retirer_en_direct("cible")
    monde.avancer()
    assert not monde.etats and not monde.pnj
    monde.avancer()                                                    # monde sans navire : il tourne
    ajouter(exercice, nom="cible", vitesse=2.0)
    monde.avancer()
    assert float(monde.etats["cible"].nu[0]) == 2.0


def test_9_2_fin_disparaitre_retire_le_navire_du_monde(exercice):
    """§ 9.2 : disparaître : le navire quitte le monde de lui-même après son dernier point."""
    monde = exercice.monde
    monde.regler_route("cible", lire_route(route([(N0 + 30.0, E0)], 10.0 * NOEUD, fin="disparaitre")))
    for _ in range(600):
        monde.avancer()
    assert "cible" not in monde.etats
    assert any(e.get("quoi") == "disparaitre" and e.get("navire") == "cible" for e in monde.evenements)


# --- Cinématique pure dans le monde ----------------------------------------------------------------------------------------
def test_9_1_ni_le_vent_ni_le_courant_ne_deportent_le_trafic(scenario):
    """§ 9.1 : la vitesse donnée est la vitesse fond ; ni le vent ni le courant ne déportent le navire : sous
    3 nœuds de courant et 40 nœuds de vent de travers, il suit son cap à sa vitesse, comme par calme."""
    def trajectoire(environnement):
        monde = charger_exercice(scenario(environnement=environnement)).monde
        for _ in range(1000):
            monde.avancer()
        etat = monde.etats["cible"]
        return float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5]), float(etat.nu[0]), float(etat.nu[1])
    calme = trajectoire("")
    travers = trajectoire("vent_noeuds = 40.0\nvent_direction_deg = 90.0\ncourant_noeuds = 3.0\n"
                          "courant_direction_deg = 270.0")
    assert travers == calme
    assert calme[3] == pytest.approx(10.0 * NOEUD) and calme[4] == 0.0
    assert math.hypot(calme[0] - N0, calme[1] - E0) == pytest.approx(10.0 * NOEUD * 20.0, rel=1e-9)


# --- Tout navire de la bibliothèque --------------------------------------------------------------------------------------
@pytest.mark.parametrize("modele", lister_navires())
def test_9_tout_navire_de_la_bibliotheque_peut_etre_de_trafic(scenario, modele):
    """§ 9, § 8 : tout navire de la bibliothèque peut être de trafic : au scénario comme ajouté en direct, il avance
    à sa vitesse fond sur son cap, sans barre ni machine."""
    exercice = charger_exercice(scenario(scenario.navire("au_depart", modele=modele, cap=90.0, vitesse=2.0)))
    monde = exercice.monde
    ajouter(exercice, nom="en_direct", modele=modele, vitesse=2.0 * NOEUD)
    for _ in range(101):
        monde.avancer()
    for nom, (n0, e0) in (("au_depart", (N0, E0)), ("en_direct", (N0 + 3000.0, E0))):
        assert monde.est_cinematique(nom)
        etat = monde.etats[nom]
        assert float(etat.nu[0]) == pytest.approx(2.0 * NOEUD) and float(etat.nu[5]) == 0.0
        n, e = position(monde, nom)                                    # 101 pas vécus par l'un comme par l'autre
        assert math.hypot(n - n0, e - e0) == pytest.approx(2.0 * NOEUD * 101 * DT, rel=1e-9)
    assert position(monde, "au_depart")[1] - E0 > 2.0 and position(monde, "en_direct")[0] - (N0 + 3000.0) > 2.0


# --- Navire de cabine indifférent au trafic ----------------------------------------------------------------------------------
def test_9_1_navire_de_cabine_calcule_au_bit_pres_avec_ou_sans_trafic(scenario):
    """§ 9.1 : un navire de cabine se calcule au bit près de la même façon avec ou sans trafic (ajouté au scénario,
    puis en direct)."""
    propre = scenario.navire("propre", modele="kvlcc2", joue=True, n=N0, e=E0 + 6000.0, vitesse=10.0, suite="barre_deg = 10.0")

    def essai(avec_trafic):
        navires = (propre, scenario.navire("cible", cap=90.0)) if avec_trafic else (propre,)
        exercice = charger_exercice(scenario(*navires, environnement="vent_noeuds = 25.0\nvent_direction_deg = 300.0"))
        for k in range(300):
            if avec_trafic and k == 100:
                ajouter(exercice, nom="nouveau")
            if avec_trafic and k == 200:
                exercice.monde.retirer_en_direct("cible")
            exercice.monde.avancer()
        return exercice.monde.etats["propre"]
    seul, accompagne = essai(False), essai(True)
    assert seul.eta.tobytes() == accompagne.eta.tobytes() and seul.nu.tobytes() == accompagne.nu.tobytes()
    assert seul.actionneurs.tobytes() == accompagne.actionneurs.tobytes()
    assert abs(float(seul.nu[5])) > 1e-4                               # il a bien manœuvré (barre 10°)
