# ETDEL © 2026 — tests du pilote automatique : modes, réglages et bornes, loi de barre, consigne, source du cap, alarme
"""Pilote automatique (docs/20_instruments.md § 6.9) : chaque essai se déduit de la consigne, ses valeurs écrites en
clair. Le banc du pilote sur les navires joués (critères du § 6.9) relève de l'agent validation."""

from __future__ import annotations

import copy
import json
import math
import tomllib
from pathlib import Path

import pytest

from pytheas.commun.protocole import MODES_PILOTE, ErreurProtocole
from pytheas.serveur import pilote
from pytheas.serveur.pilote import Mesures, ParametresPilote

DT = 0.02                                      # pas fixe de 20 ms (§ 4.8)
DEGRE = math.pi / 180.0
DEG_MIN = DEGRE / 60.0                         # °/min en rad/s
MILLE = 1852.0
G = 9.80665
NAVIRES = Path(__file__).resolve().parents[2] / "navires"

# Navire d'essai : 200 m, barre maximale 35° ; à 10 m/s, T = L/|u| = 20 s, taux limite 30°/min = 0,5°/s,
# accélération de la consigne a = w/(2·T) = 0,0125°/s².
P200 = ParametresPilote(200.0, 35.0 * DEGRE)
U = 10.0
T = 20.0
W = 30.0 * DEG_MIN
A = W / (2.0 * T)
CAP = 1.0                                      # cap du navire à l'engagement (rad)


def longueur(navire) -> float:
    """Longueur en m, ou Lpp de la fiche d'un navire de la bibliothèque."""
    if isinstance(navire, str):
        with open(NAVIRES / navire / "navire.toml", "rb") as fiche:
            return float(tomllib.load(fiche)["dimensions"]["Lpp"])
    return float(navire)


def regler(etat, mesures: Mesures, parametres: ParametresPilote = P200, **reglage):
    """Réglage d'une cabine tel que le monde l'applique : borné, puis retenu."""
    return pilote.regler(etat, pilote.borner_reglage(reglage, parametres), mesures)


def engager(cap_navire: float = CAP, r: float = 0.0, u: float = U, parametres: ParametresPilote = P200, **reglage):
    """Pilote neuf passé en mode cap sur un navire au cap `cap_navire` (réglage `cap=` : cap à suivre)."""
    return regler(pilote.pilote_initial(parametres), Mesures(cap_navire, r, u, 0.0), parametres, mode="cap", **reglage)


def pas(etat, cap: float, r: float = 0.0, u: float = U, parametres: ParametresPilote = P200):
    return pilote.pas_pilote(etat, parametres, Mesures(cap, r, u, 0.0), DT)


def tenir(etat, n: int, ecart: float, r: float = 0.0, **options):
    """n pas en tenue de cap, navire à `ecart` du cap CAP (> 0 : à droite) ; rend (dernière barre, état)."""
    barre = None
    for _ in range(n):
        barre, etat = pas(etat, CAP + ecart, r, **options)
    return barre, etat


def trim(etat, **options) -> float:
    """Intégrale du pilote en tenue de cap : la barre qu'il donne navire exactement au cap, sans giration."""
    return pas(etat, CAP, 0.0, **options)[0]


def consigne(etat) -> tuple[float, float]:
    """(ψ_r, r_r) du générateur de consigne, lus dans l'état du pilote."""
    return etat["ref"], etat["r_ref"]


def suivre(etat, n: int, u: float = U, parametres: ParametresPilote = P200, retard: float = 0.0):
    """n pas d'un navire qui suit la consigne (à `retard` près, rad) ; rend la liste des (barre, état), arrêtée à la
    fin du virage."""
    suite = []
    for _ in range(n):
        ref, r_ref = consigne(etat)
        barre, etat = pas(etat, ref - retard, r_ref, u, parametres)
        suite.append((barre, etat))
        if not etat["virage"]:
            break
    return suite


# --- Modes, pilote neuf, fonctions pures -----------------------------------------------------------------------------
def test_deux_modes_seulement():
    """§ 6.9 : deux modes, manuel et cap ; ni suivi de route, ni barre par impulsions."""
    assert sorted(MODES_PILOTE) == ["cap", "manuel"]
    for mode in ("route", "suivi_route", "nfu", "impulsions"):
        with pytest.raises(ErreurProtocole):
            pilote.borner_reglage({"mode": mode}, P200)


def test_pilote_neuf_en_manuel_reglages_par_defaut():
    """§ 6.9 : pilote neuf à la loi LOI_0160, source GYRO 1, méthode au taux, rayon 0,5 mille ; gain 3,0, contre-barre
    3,0, limite de barre 20°, taux limite 30°/min (jusqu'à 200 m), écart d'alarme 10°."""
    neuf = pilote.pilote_initial(P200)
    public = pilote.etat_public(neuf)
    assert neuf["loi"] == pilote.LOI_0160
    assert (public["mode"], public["source"], public["methode"]) == ("manuel", "gyro1", "taux")
    assert (public["gain"], public["contre_barre"]) == (3.0, 3.0)
    assert public["limite"] == pytest.approx(20.0 * DEGRE)
    assert public["taux_max"] == pytest.approx(30.0 * DEG_MIN)
    assert public["ecart_alarme"] == pytest.approx(10.0 * DEGRE)
    assert public["rayon"] == pytest.approx(0.5 * MILLE)
    assert public["alarme"] is False and public["virage"] is False


def test_reglages_de_depart_lus_dans_la_fiche():
    """§ 6.9 : gain et contre-barre de la section [pilote] de la fiche, bornés ; défauts sans section ; le pilote neuf
    les prend (loi 2), la loi 1 garde ceux de la 0.15.x."""
    fiche = {"dimensions": {"Lpp": 200.0}, "pilote": {"gain": 1.41, "contre_barre": 0.5}}
    parametres = pilote.parametres_fiche(fiche, 35.0 * DEGRE)
    assert parametres == ParametresPilote(200.0, 35.0 * DEGRE, 1.41, 0.5)
    assert (pilote.pilote_initial(parametres)["gain"], pilote.pilote_initial(parametres)["contre_barre"]) == (1.41, 0.5)
    assert pilote.pilote_initial(parametres, pilote.LOI_0151)["gain"] == pilote.GAIN_DEFAUT_0151
    assert pilote.parametres_fiche({"dimensions": {"Lpp": 200.0}}, 35.0 * DEGRE) == P200
    assert P200.gain == pilote.GAIN_DEFAUT and P200.contre_barre == pilote.CONTRE_BARRE_DEFAUT
    hors = pilote.parametres_fiche({"dimensions": {"Lpp": 200.0}, "pilote": {"gain": 50, "contre_barre": -1}}, 0.5)
    assert (hors.gain, hors.contre_barre) == (pilote.GAIN_BORNES[1], pilote.CONTRE_BARRE_BORNES[0])
    with pytest.raises(ValueError):
        pilote.parametres_fiche({"dimensions": {"Lpp": 200.0}, "pilote": {"gain": "fort"}}, 0.5)


def test_en_manuel_le_pilote_ne_donne_aucun_ordre():
    """§ 6.9 : en manuel, pas de barre du pilote, même loin du cap retenu."""
    neuf = pilote.pilote_initial(P200)
    barre, apres = pas(neuf, CAP + 0.5, 0.01)
    assert barre is None and apres == neuf


def test_reprise_en_manuel_reglages_gardes():
    """§ 6.9 : reprise en manuel (premier ordre de barre) : plus d'ordre du pilote, réglages gardés."""
    etat = engager(gain=5.0, limite=10.0 * DEGRE, taux_max=20.0 * DEG_MIN, cap=2.0)
    repris = pilote.reprendre_manuel(etat)
    public = pilote.etat_public(repris)
    assert public["mode"] == "manuel" and public["virage"] is False and public["alarme"] is False
    assert (public["gain"], public["limite"], public["taux_max"]) == (5.0, pytest.approx(10.0 * DEGRE),
                                                                      pytest.approx(20.0 * DEG_MIN))
    assert pas(repris, CAP + 0.2)[0] is None


def test_fonctions_pures_etat_dans_un_dictionnaire_simple():
    """§ 6.9, § 4.5 : fonctions pures, tout ce qui évolue est dans l'état (nombres, chaînes, booléens) ; § 4.8 : même
    suite d'entrées, même suite de barres, au bit près."""
    etat = engager(cap=CAP + 40.0 * DEGRE)
    avant = copy.deepcopy(etat)
    mesures = Mesures(CAP + 0.01, 0.001, U, 0.0)
    premier = pilote.pas_pilote(etat, P200, mesures, DT)
    assert etat == avant
    assert pilote.pas_pilote(etat, P200, mesures, DT) == premier
    regle = regler(etat, mesures, cap=2.0, source="magnetique")
    assert etat == avant and regle == regler(etat, mesures, cap=2.0, source="magnetique")
    assert all(isinstance(valeur, (bool, int, float, str)) for valeur in premier[1].values())
    assert json.loads(json.dumps(premier[1])) == premier[1]
    assert [b for b, _ in suivre(etat, 2000)] == [b for b, _ in suivre(etat, 2000)]


# --- Réglages : défauts selon le navire, bornes ----------------------------------------------------------------------
@pytest.mark.parametrize("navire, taux_deg_min", [(100.0, 30.0), (200.0, 30.0), (400.0, 15.0),
                                                  ("ferry_cote_d_opale", 30.0 * 200.0 / 202.5), ("kvlcc2", 18.75)])
def test_taux_limite_par_defaut_selon_la_longueur(navire, taux_deg_min):
    """§ 6.9 : taux limite 30°/min jusqu'à 200 m, 30·200/L au-delà (Côte d'Opale 202,5 m ; KVLCC2 320 m : 18,75°/min)."""
    neuf = pilote.pilote_initial(ParametresPilote(longueur(navire), 35.0 * DEGRE))
    assert pilote.etat_public(neuf)["taux_max"] == pytest.approx(taux_deg_min * DEG_MIN)


def test_limite_par_defaut_au_plus_la_barre_maximale():
    """§ 6.9 : limite de barre 20°, de 1° à la barre maximale : 15° pour un navire à 15° de barre."""
    neuf = pilote.pilote_initial(ParametresPilote(200.0, 15.0 * DEGRE))
    assert pilote.etat_public(neuf)["limite"] == pytest.approx(15.0 * DEGRE)


@pytest.mark.parametrize("reglage, trop_bas, trop_haut, bas, haut", [
    ("gain", 0.0, 1.0e3, 0.1, 10.0),
    ("contre_barre", -5.0, 1.0e3, 0.0, 10.0),
    ("limite", 0.0, math.pi, 1.0 * DEGRE, 35.0 * DEGRE),             # jusqu'à la barre maximale du navire
    ("taux_max", 0.0, 1.0, 1.0 * DEG_MIN, 300.0 * DEG_MIN),
    ("ecart_alarme", 0.0, math.pi, 1.0 * DEGRE, 90.0 * DEGRE),
    ("rayon", 1.0, 1.0e6, 0.05 * MILLE, 10.0 * MILLE)])
def test_bornes_des_reglages(reglage, trop_bas, trop_haut, bas, haut):
    """§ 6.9 : gain 0,1 à 10 ; contre-barre 0 à 10 ; limite 1° à la barre maximale ; taux limite 1 à 300°/min ; écart
    d'alarme 1° à 90° ; rayon 0,05 à 10 milles. Hors bornes : ramené à la borne ; dedans : gardé tel quel."""
    assert pilote.borner_reglage({reglage: trop_bas}, P200)[reglage] == pytest.approx(bas)
    assert pilote.borner_reglage({reglage: trop_haut}, P200)[reglage] == pytest.approx(haut)
    milieu = 0.5 * (bas + haut)
    assert pilote.borner_reglage({reglage: milieu}, P200)[reglage] == milieu


def test_source_et_methode_inconnues_refusees():
    """§ 6.9 : source du cap gyro1, gyro2 ou magnetique (0.31.0 : « gyro » n'en est plus une) ; méthode de virage
    taux ou rayon."""
    for reglage in ({"source": "gps"}, {"source": "route_fond"}, {"source": "gyro"}, {"source": "gyro3"},
                    {"methode": "arc"}):
        with pytest.raises(ErreurProtocole):
            pilote.borner_reglage(reglage, P200)
    assert pilote.borner_reglage({"source": "magnetique", "methode": "rayon"}, P200) == {"source": "magnetique",
                                                                                         "methode": "rayon"}
    assert [pilote.borner_reglage({"source": s}, P200)["source"] for s in ("gyro1", "gyro2")] == ["gyro1", "gyro2"]


@pytest.mark.parametrize("cap_deg", [0.1, 123.4, 359.9])
def test_cap_a_suivre_au_dixieme_jamais_arrondi(cap_deg):
    """§ 6.9 : cap à suivre au dixième de degré, jamais arrondi : retenu et publié tel quel."""
    cap = math.radians(cap_deg)
    assert pilote.borner_reglage({"cap": cap}, P200)["cap"] == cap
    assert pilote.etat_public(engager(cap=cap))["cap"] == cap
    assert pilote.etat_public(regler(pilote.pilote_initial(P200), Mesures(CAP, 0.0, U, 0.0), cap=cap))["cap"] == cap


# --- Loi : temps caractéristique -------------------------------------------------------------------------------------
@pytest.mark.parametrize("navire, T_cite", [("ferry_cote_d_opale", 45), (100.0, 32), ("kvlcc2", 57)])
def test_temps_caracteristique_borne_par_navire(navire, T_cite):
    """§ 6.9 : T = L / max(|u|, 0,1·√(g·L)), borné : Côte d'Opale 45 s, ferry de 100 m 32 s, KVLCC2 57 s."""
    L = longueur(navire)
    parametres = ParametresPilote(L, 35.0 * DEGRE)
    assert round(pilote.temps_caracteristique(parametres, 0.0)) == T_cite
    assert pilote.temps_caracteristique(parametres, 0.0) == pytest.approx(L / (0.1 * math.sqrt(G * L)))
    for u in (0.5, -0.5, 0.1 * math.sqrt(G * L)):                           # sous la borne : T ne s'allonge plus
        assert pilote.temps_caracteristique(parametres, u) == pytest.approx(L / (0.1 * math.sqrt(G * L)))
    for u in (10.0, -10.0, 15.0):                                           # au-dessus : T = L/|u|
        assert pilote.temps_caracteristique(parametres, u) == pytest.approx(L / abs(u))


# --- Loi : barre δ = −K_p·(e + T_d·ė) + I ----------------------------------------------------------------------------
@pytest.mark.parametrize("gain", [3.0, 1.0])
def test_barre_proportionnelle_a_l_ecart_et_de_signe_oppose(gain):
    """§ 6.9 : δ = −K_p·e : navire 1° à droite du cap, barre de K_p degrés à bâbord ; symétrique à gauche."""
    etat = engager(gain=gain)
    tribord, _ = pas(etat, CAP + 1.0 * DEGRE)
    babord, _ = pas(etat, CAP - 1.0 * DEGRE)
    assert tribord == pytest.approx(-gain * DEGRE, abs=0.001 * DEGRE)      # à l'incrément d'intégrale d'un pas près
    assert babord == pytest.approx(-tribord, abs=1e-12)


@pytest.mark.parametrize("contre_barre", [3.0, 1.0, 0.0])
def test_contre_barre_s_oppose_a_la_giration(contre_barre):
    """§ 6.9 : T_d = contre-barre·T ; au cap, en giration sur tribord de 0,05°/s : δ = −K_p·T_d·ė, à bâbord."""
    etat = engager(contre_barre=contre_barre)
    tribord, _ = pas(etat, CAP, 0.05 * DEGRE)
    babord, _ = pas(etat, CAP, -0.05 * DEGRE)
    assert tribord == pytest.approx(-3.0 * contre_barre * T * 0.05 * DEGRE, abs=1e-12)
    assert babord == pytest.approx(-tribord, abs=1e-12)


def test_contre_barre_avec_le_temps_borne_a_basse_vitesse():
    """§ 6.9 : T borné (Côte d'Opale 45 s) : à 2 m/s, la contre-barre se compte sur 45 s, non sur L/|u| = 101 s."""
    L = longueur("ferry_cote_d_opale")
    cote_d_opale = ParametresPilote(L, 45.0 * DEGRE)
    etat = engager(u=2.0, parametres=cote_d_opale)
    barre, _ = pas(etat, CAP, 0.01 * DEGRE, u=2.0, parametres=cote_d_opale)
    assert barre == pytest.approx(-3.0 * 3.0 * (L / (0.1 * math.sqrt(G * L))) * 0.01 * DEGRE, abs=1e-12)


@pytest.mark.parametrize("limite_deg", [20.0, 5.0])
def test_barre_bornee_a_la_limite(limite_deg):
    """§ 6.9 : barre bornée à ±limite."""
    etat = engager(limite=limite_deg * DEGRE)
    assert pas(etat, CAP + 30.0 * DEGRE)[0] == pytest.approx(-limite_deg * DEGRE)
    assert pas(etat, CAP - 30.0 * DEGRE)[0] == pytest.approx(limite_deg * DEGRE)
    assert pas(etat, CAP, 1.0 * DEGRE)[0] == pytest.approx(-limite_deg * DEGRE)        # contre-barre en butée aussi


# --- Loi : intégrale (« trim ») --------------------------------------------------------------------------------------
def test_integrale_d_un_ecart_etabli():
    """§ 6.9 : İ = −(K_p/T_i)·e, T_i = 4·T : 0,5° d'écart à droite pendant 2 s, trim de 3/80·0,5·2 = 0,0375° à bâbord."""
    _, etat = tenir(engager(), 100, 0.5 * DEGRE)
    assert trim(etat) == pytest.approx(-3.0 / (4.0 * T) * 0.5 * DEGRE * 2.0, rel=1e-9)
    _, etat = tenir(engager(), 100, -0.5 * DEGRE)
    assert trim(etat) == pytest.approx(3.0 / (4.0 * T) * 0.5 * DEGRE * 2.0, rel=1e-9)


def test_integrale_ecart_sature_a_1_degre():
    """§ 6.9 : İ = −(K_p/T_i)·sat(e, ±1°) : 5° d'écart ne s'intègrent que comme 1°."""
    _, etat = tenir(engager(), 100, 5.0 * DEGRE)
    assert trim(etat) == pytest.approx(-3.0 / (4.0 * T) * 1.0 * DEGRE * 2.0, rel=1e-9)


def test_integrale_bornee_a_la_moitie_de_la_limite():
    """§ 6.9 : intégrale bornée à ±limite/2 (limite 2°, écart établi de 0,05° pendant 200 s : trim de 1° au plus)."""
    _, etat = tenir(engager(gain=10.0, limite=2.0 * DEGRE), 10000, 0.05 * DEGRE)
    assert trim(etat) == pytest.approx(-1.0 * DEGRE, rel=1e-9)
    _, etat = tenir(etat, 1000, 0.05 * DEGRE)
    assert trim(etat) == pytest.approx(-1.0 * DEGRE, rel=1e-9)


def test_integrale_suspendue_en_butee():
    """§ 6.9 : intégrale suspendue quand la barre est en butée (30° d'écart : barre à la limite)."""
    barre, etat = tenir(engager(), 100, 30.0 * DEGRE)
    assert barre == pytest.approx(-20.0 * DEGRE)
    assert trim(etat) == 0.0


def test_integrale_suspendue_tant_que_l_ecart_se_resorbe():
    """§ 6.9 : suspendue tant que −e·ė·3·T ≥ e² (retour au cap en moins de 3·T = 60 s) : 1° d'écart revenant à
    0,02°/s (50 s) n'est pas intégré ; revenant à 0,015°/s (67 s), il l'est ; s'écartant, il l'est."""
    assert trim(tenir(engager(), 100, 1.0 * DEGRE, -0.02 * DEGRE)[1]) == 0.0
    assert trim(tenir(engager(), 100, -1.0 * DEGRE, 0.02 * DEGRE)[1]) == 0.0
    assert trim(tenir(engager(), 100, 1.0 * DEGRE, -0.015 * DEGRE)[1]) < 0.0
    assert trim(tenir(engager(), 100, -1.0 * DEGRE, 0.015 * DEGRE)[1]) > 0.0
    assert trim(tenir(engager(), 100, 1.0 * DEGRE, 0.02 * DEGRE)[1]) < 0.0


def test_integrale_suspendue_pendant_un_virage():
    """§ 6.9 : intégrale suspendue pendant un virage : dix secondes à 0,5° en retard sur la consigne ne laissent
    aucun trim (même barre ensuite qu'un navire resté sur la consigne)."""
    depart = engager(cap=CAP + 90.0 * DEGRE)
    en_retard = suivre(depart, 500, retard=0.5 * DEGRE)[-1][1]
    sur_la_consigne = suivre(depart, 500)[-1][1]
    assert en_retard["virage"] and sur_la_consigne["virage"]
    assert consigne(en_retard) == consigne(sur_la_consigne)
    assert suivre(en_retard, 1)[0][0] == suivre(sur_la_consigne, 1)[0][0]


# --- Générateur de consigne ------------------------------------------------------------------------------------------
@pytest.mark.parametrize("r_mesure, r_attendu", [(0.0, 0.0), (0.2 * DEGRE, 0.2 * DEGRE), (-0.2 * DEGRE, -0.2 * DEGRE),
                                                 (5.0 * DEGRE, W), (-5.0 * DEGRE, -W)])
def test_engagement_consigne_partie_du_cap_et_du_taux_mesures(r_mesure, r_attendu):
    """§ 6.9 : à l'engagement, (ψ_r, r_r) part du cap et du taux mesurés, r_r borné à ±w (taux limite : 0,5°/s)."""
    etat = engager(r=r_mesure, cap=CAP + 60.0 * DEGRE)
    assert consigne(etat) == (CAP, pytest.approx(r_attendu, abs=1e-15))
    assert pilote.etat_public(etat)["virage"] is True


def test_nouveau_cap_consigne_repartie_du_navire():
    """§ 6.9 : à chaque nouveau cap, la consigne repart du cap et du taux mesurés."""
    etat = regler(engager(), Mesures(CAP + 0.3, 0.2 * DEGRE, U, 0.0), cap=2.0)
    assert consigne(etat) == (CAP + 0.3, pytest.approx(0.2 * DEGRE))
    assert pilote.etat_public(etat)["cap"] == 2.0 and pilote.etat_public(etat)["virage"] is True


@pytest.mark.parametrize("cap_navire_deg, cap_a_suivre, sens", [
    (0.0, math.radians(170.0), 1.0), (0.0, math.radians(190.0), -1.0), (0.0, math.pi, 1.0),      # 180° pile : tribord
    (10.0, math.radians(350.0), -1.0), (350.0, math.radians(10.0), 1.0), (90.0, math.radians(30.0), -1.0)])
def test_changement_de_cap_au_plus_court(cap_navire_deg, cap_a_suivre, sens):
    """§ 6.9 : changement de cap toujours au plus court ; à 180° pile, par tribord."""
    cap_navire = math.radians(cap_navire_deg)
    etat = engager(cap_navire=cap_navire, cap=cap_a_suivre)
    barre, etat = pas(etat, cap_navire)
    assert etat["virage"] and math.copysign(1.0, consigne(etat)[1]) == sens
    assert consigne(etat)[1] != 0.0 and math.copysign(1.0, barre) == sens          # la barre part du bon bord


@pytest.mark.parametrize("reglage, u, w", [({}, U, W), ({"methode": "rayon"}, 9.26, 9.26 / (0.5 * MILLE))])
def test_virage_profil_de_la_consigne(reglage, u, w):
    """§ 6.9 : accélération a = w/(2·T), d'au plus a·dt par pas, taux visé w (taux limite, ou |u|/rayon au rayon par
    défaut de 0,5 mille), jamais dépassé ; fin de virage au cap à suivre, taux nul, arrivé à moins de 4·a·dt ; durée
    ≈ angle/w + 2·T ; si la consigne dépasse le cap à suivre, c'est de moins que le dixième de degré du cap affiché."""
    Tu = 200.0 / u
    a = w / (2.0 * Tu)
    cible = CAP + 90.0 * DEGRE
    suite = suivre(engager(u=u, cap=cible, **reglage), 30000, u=u)
    taux = [0.0] + [consigne(etat)[1] for _, etat in suite]
    assert taux[1] == pytest.approx(a * DT)
    assert max(abs(t2 - t1) for t1, t2 in zip(taux, taux[1:-1])) <= a * DT * (1.0 + 1e-9)
    assert max(taux) == pytest.approx(w) and max(abs(t) for t in taux) <= w * (1.0 + 1e-12)
    fin = suite[-1][1]
    assert fin["virage"] is False and consigne(fin) == (pytest.approx(cible), 0.0)
    assert consigne(fin)[0] == pilote.etat_public(fin)["cap"]
    assert abs(taux[-2]) <= 5.0 * a * DT                         # taux du pas d'avant : 4·a·dt à un incrément a·dt près
    assert len(suite) * DT == pytest.approx(90.0 * DEGRE / w + 2.0 * Tu, rel=0.05)
    assert max(pilote.ecart_angle(consigne(etat)[0], cible) for _, etat in suite) < 0.1 * DEGRE


def test_virage_symetrie_babord_tribord():
    """Symétrie : le même changement de cap sur l'autre bord donne la consigne et la barre opposées (navire resté au
    cap de départ)."""
    tribord, babord = engager(cap=CAP + 60.0 * DEGRE), engager(cap=CAP - 60.0 * DEGRE)
    for _ in range(500):
        barre_t, tribord = pas(tribord, CAP)
        barre_b, babord = pas(babord, CAP)
        assert consigne(babord)[1] == -consigne(tribord)[1]
        assert barre_b == pytest.approx(-barre_t, abs=1e-12)
    assert barre_t > 0.0 and consigne(tribord)[1] > 0.0                             # cap à droite : barre à tribord


@pytest.mark.parametrize("u, rayon, w", [(9.26, None, 0.01), (-9.26, None, 0.01),           # 0,5 mille par défaut
                                         (9.26, 1852.0, 0.005),
                                         (0.001, None, 1.0 * DEG_MIN), (30.0, 0.05 * MILLE, 300.0 * DEG_MIN)])
def test_methode_au_rayon_taux_vise(u, rayon, w):
    """§ 6.9 : méthode au rayon : taux visé |u|/rayon, borné de 1 à 300°/min ; rayon par défaut 0,5 mille. Le taux
    visé se lit à l'engagement d'un navire en giration rapide (r_r borné à ±w)."""
    reglage = {"methode": "rayon"} if rayon is None else {"methode": "rayon", "rayon": rayon}
    assert consigne(engager(r=1.0, u=u, cap=CAP + 60.0 * DEGRE, **reglage))[1] == pytest.approx(w)
    assert consigne(engager(r=-1.0, u=u, cap=CAP - 60.0 * DEGRE, **reglage))[1] == pytest.approx(-w)


def test_methode_au_taux_par_defaut_taux_limite():
    """§ 6.9 : méthode au taux (défaut) : taux visé = taux limite, quelle que soit la vitesse."""
    for u in (2.0, 9.26, 20.0):
        assert consigne(engager(r=1.0, u=u, cap=CAP + 60.0 * DEGRE, taux_max=12.0 * DEG_MIN))[1] == pytest.approx(
            12.0 * DEG_MIN)


def test_navire_en_avance_la_consigne_repart_du_navire():
    """§ 6.9 : navire en avance sur la consigne : ψ_r repart du navire et r_r redescend sous la courbe de freinage
    √(2·a·|reste|)."""
    cible = CAP + 90.0 * DEGRE
    etat = suivre(engager(cap=cible), 3000)[-1][1]                  # 60 s : consigne au taux limite
    assert consigne(etat)[1] == pytest.approx(W)
    cap_navire = cible - 0.05 * DEGRE                               # le navire est presque arrivé, loin devant ψ_r
    assert pilote.ecart_angle(cap_navire, consigne(etat)[0]) > 10.0 * DEGRE
    _, etat = pas(etat, cap_navire, W)
    avance = pilote.ecart_angle(consigne(etat)[0], cap_navire)
    assert 0.0 <= avance <= W * DT
    assert 0.0 < consigne(etat)[1] <= math.sqrt(2.0 * A * 0.05 * DEGRE) * (1.0 + 1e-9)


def test_consigne_trop_rapide_depasse_puis_revient():
    """§ 6.9 : fin de virage quand ψ_r atteint le cap à suivre à moins de 4·a·dt de taux, sinon la consigne dépasse et
    revient : engagé en giration au taux limite à 0,5° du cap à suivre (il faut w·T = 10° pour s'arrêter)."""
    cible = CAP + 0.5 * DEGRE
    suite = suivre(engager(r=W, cap=cible), 30000)
    depassement = max(pilote.ecart_angle(consigne(etat)[0], cible) for _, etat in suite)
    assert 1.0 * DEGRE < depassement < W * T
    fin = suite[-1][1]
    assert fin["virage"] is False and consigne(fin) == (pytest.approx(cible), 0.0)
    assert abs(consigne(suite[-2][1])[1]) <= 5.0 * A * DT      # taux du pas d'avant : 4·a·dt à un incrément a·dt près


# --- Source du cap ---------------------------------------------------------------------------------------------------
def test_changement_de_source_sans_a_coup():
    """§ 6.9 : changement de source : cap à suivre et cap de référence repris au cap mesuré par la nouvelle source,
    taux de référence nul, intégrale remise à zéro, virage en cours annulé ; le pilote reste en mode cap."""
    _, etat = tenir(engager(), 500, 0.5 * DEGRE)                                    # du trim accumulé
    assert trim(etat) != 0.0
    etat = regler(etat, Mesures(CAP, 0.2 * DEGRE, U, 0.0), cap=CAP + 60.0 * DEGRE)   # virage en cours
    etat = suivre(etat, 500)[-1][1]
    assert etat["virage"] and consigne(etat)[1] != 0.0
    cap_compas = 0.987654321                                                        # cap lu au compas magnétique
    etat = regler(etat, Mesures(cap_compas, 0.2 * DEGRE, U, 0.0), source="magnetique")
    public = pilote.etat_public(etat)
    assert (public["source"], public["mode"], public["virage"]) == ("magnetique", "cap", False)
    assert public["cap"] == cap_compas
    assert consigne(etat) == (cap_compas, 0.0)
    barre, etat = pas(etat, cap_compas)
    assert barre == 0.0 and etat["virage"] is False                                 # ni écart, ni trim : barre nulle


def test_meme_source_rien_ne_change():
    """§ 6.9 : seul un changement de source reprend le cap ; redonner la source en vigueur ne touche pas au cap."""
    etat = engager(cap=CAP + 60.0 * DEGRE)
    assert regler(etat, Mesures(0.5, 0.0, U, 0.0), source="gyro1") == etat


# --- Source du cap absente (docs/20_instruments.md § 6.10 : instrument hors service, ou panne à venir) ----------------
def test_source_absente_mode_cap_refuse_et_alarme():
    """Gyrocompas absent : passage en mode cap refusé (le reste du réglage s'applique), alarme « source manquante »."""
    neuf = pilote.pilote_initial(P200)
    etat = pilote.regler(neuf, pilote.borner_reglage({"mode": "cap", "gain": 2.0}, P200),
                         Mesures(CAP, 0.0, U, 0.0), ("gyro1",))
    public = pilote.etat_public(etat)
    assert (public["mode"], public["gain"], public["source_absente"]) == ("manuel", 2.0, True)
    sans_absente = pilote.regler(neuf, {"mode": "cap"}, Mesures(CAP, 0.0, U, 0.0))
    assert pilote.etat_public(sans_absente)["source_absente"] is False


def test_passage_a_une_source_absente_refuse():
    """Source demandée absente : refusée, le pilote garde la sienne, présente (pas d'alarme)."""
    etat = engager()
    regle = pilote.regler(etat, {"source": "magnetique"}, Mesures(CAP, 0.0, U, 0.0), ("magnetique",))
    assert (regle["source"], regle["mode"], "source_absente" in regle) == ("gyro1", "cap", False)
    assert pilote.source_retenue(etat, {"source": "magnetique"}, ("magnetique",)) == "gyro1"


def test_source_disparue_en_mode_cap_retour_en_manuel_puis_alarme_tombee():
    """Source perdue en cours d'exercice (panne, J22) : retour en manuel et alarme ; tombée quand elle revient."""
    etat = pilote.surveiller_source(engager(), ("gyro1",))
    assert (etat["mode"], etat["source_absente"]) == ("manuel", True) and pas(etat, CAP)[0] is None
    assert "source_absente" not in pilote.surveiller_source(etat, ())
    # Une source présente choisie fait tomber l'alarme.
    autre = pilote.regler(etat, {"source": "magnetique"}, Mesures(CAP, 0.0, U, 0.0), ("gyro1",))
    assert (autre["source"], "source_absente" in autre) == ("magnetique", False)


def test_sources_presentes_etat_inchange_au_bit_pres():
    etat = engager()
    assert pilote.surveiller_source(etat, ()) == etat and "source_absente" not in etat


# --- Alarme d'écart de cap -------------------------------------------------------------------------------------------
def test_alarme_d_ecart_de_cap_et_hysteresis():
    """§ 6.9 : alarme si |e| > écart d'alarme (10°) ; hystérésis à 80 % : elle cesse sous 8°."""
    etat = engager()
    for ecart_deg, alarme in ((9.9, False), (10.1, True), (9.0, True), (8.1, True), (7.9, False), (9.9, False),
                              (-10.1, True), (-8.1, True), (-7.9, False)):
        _, etat = pas(etat, CAP + ecart_deg * DEGRE)
        assert pilote.etat_public(etat)["alarme"] is alarme, ecart_deg


def test_alarme_prise_au_cap_de_reference_pas_au_cap_a_suivre():
    """§ 6.9 : l'écart est pris au cap de référence : un changement de cap commandé de 90° ne déclenche pas l'alarme
    tant que le navire suit la consigne ; un navire resté à plus de 10° derrière elle la déclenche."""
    depart = engager(cap=CAP + 90.0 * DEGRE)
    assert not any(etat["alarme"] for _, etat in suivre(depart, 30000))
    etat = suivre(depart, 3000)[-1][1]
    _, etat = pas(etat, consigne(etat)[0] - 10.5 * DEGRE)
    assert pilote.etat_public(etat)["alarme"] is True
