# ETDEL © 2026 — tests des machines : arbre, deux-temps réversible et air de lancement, loi d'inversion, pas variable
"""Machines : docs/10_physique.md § 5.4 « Machines » ; contrat des modules § 4.5 et déterminisme § 4.8."""

from __future__ import annotations

import math

import pytest

from pytheas.commun.bibliotheque import lister_navires
from pytheas.serveur.integrateur import evaluer
from pytheas.serveur.physique import machine as machine_module

from .conftest import (
    ENV, NOEUD, PAS, TR_MIN, contexte, derivee, donnees, en_service, etat, ligne, lire, machine_en_service, modele,
    modele_de, ordres, poser, simuler, vitesse_tenue,
)

U0 = 15.5 * NOEUD
N0 = 73.71 * TR_MIN


# --- Machines à régime imposé (banc et validation) -----------------------------------------------------------------
def test_regime_impose_sans_dynamique():
    """§ 5.4 : `regime_constant` : régime imposé, sans dynamique (condition des essais publiés)."""
    m = modele("kvlcc2")
    assert contexte(m, etat(m, u=U0), ordres(m, regime=N0))["n_P"] == [N0]
    assert contexte(m, etat(m, u=U0), ordres(m, regime=-0.4))["n_P"] == [-0.4]
    assert not [nom for nom in m.variables if "regime" in nom]
    bi = modele("ferry_hiroshima")
    assert contexte(bi, etat(bi), ordres(bi, regime_babord=1.0, regime_tribord=2.5))["n_P"] == [1.0, 2.5]


# --- Deux-temps lent réversible (KVLCC2) ---------------------------------------------------------------------------
def kvlcc2():
    return modele("kvlcc2", jeu=True), donnees("kvlcc2")["machine"]["dynamique"]


def phases(m, e, c, duree):
    """Suite des (instant, phase, sens, régime en tr/min) de la ligne 0 à chaque changement de phase, et l'état
    final."""
    journal = []

    def suivi(t, x):
        d = x.discrets["machine"]["lignes"][0]
        if not journal or journal[-1][1:3] != (d["phase"], d["sens"]):
            journal.append((t, d["phase"], d["sens"], lire(m, x, "regime_reel_0") / TR_MIN))

    return journal, simuler(m, e, c, duree, suivi)


@pytest.mark.parametrize("u, regime, consigne, ordre", [(U0, 60.0, 60.0, 73.71), (U0, 60.0, 62.0, 73.71),
                                                        (3.0, 30.0, 30.0, 0.0), (0.0, -20.0, -22.0, -40.0)])
def test_equation_d_arbre(u, regime, consigne, ordre):
    """§ 5.4 : 2π·I·ṅ = Q_moteur − Q_hélice − Q_frottement ; le frottement s'oppose à la rotation."""
    m, d = kvlcc2()
    c = ordres(m, regime=ordre * TR_MIN)
    e = etat(m, u=u, regime_reel_0=regime * TR_MIN, consigne_0=consigne * TR_MIN, pression_air=30.0)
    x = contexte(m, e, c)
    Q_moteur, Q_helice = x["machine"]["lignes"][0]["couple_moteur"], x["helices"][0]["Q"]
    Q_frottement = Q_moteur - Q_helice - 2.0 * math.pi * d["inertie_kg_m2"] * derivee(m, e, c, "regime_reel_0")
    Q_MCR = d["puissance_MCR_kW"] * 1000.0 / (2.0 * math.pi * d["regime_MCR_tr_min"] * TR_MIN)
    assert 0.0 < Q_frottement * math.copysign(1.0, regime) <= d["frottement_fraction_MCR"] * Q_MCR * (1.0 + 1e-9)
    if consigne != regime and ordre != 0.0:
        assert Q_moteur * regime > 0.0          # le régulateur pousse l'arbre vers sa consigne


def test_stop_combustible_coupe_puis_moulinet():
    """§ 5.4 : Stop, combustible coupé, puis moulinet : le couple de l'hélice en quatre quadrants comprend le moulinet
    (l'eau entraîne l'arbre, qui continue de tourner en avant tant que le navire file)."""
    m, _ = kvlcc2()
    c = ordres(m, regime=N0)
    stop = ordres(m, regime=0.0)
    e = simuler(m, en_service(m, c, U0), stop, 60.0)
    x = contexte(m, e, stop)
    machine = x["machine"]["lignes"][0]
    assert machine["phase"] == "arret" and machine["couple_moteur"] == 0.0
    assert 0.25 * N0 < x["n_P"][0] < N0
    assert x["helices"][0]["Q"] < 0.0           # l'eau entraîne l'hélice : couple moteur pour l'arbre
    assert x["machine"]["air"]["pression_bar"] == 30.0


def test_inversion_a_l_arret():
    """§ 5.4 : séquence MAN : Stop (combustible coupé), air de freinage puis lancement dans l'autre sens sous le niveau
    d'air de freinage (30 % du régime nominal), combustible au-delà du niveau combustible, puis stabilisation."""
    m, d = kvlcc2()
    avant, arriere = ordres(m, regime=26.0 * TR_MIN), ordres(m, regime=-26.0 * TR_MIN)
    e = en_service(m, avant)
    assert ligne(m, e, avant)["phase"] == "marche" and lire(m, e, "regime_reel_0") == pytest.approx(26.0 * TR_MIN)
    journal, fin = phases(vitesse_tenue(m), e, arriere, 60.0)
    assert [(phase, sens) for _, phase, sens, _ in journal] == [("arret", 1), ("lancement", -1), ("marche", -1)]
    # l'air n'est admis que sous le niveau d'air de freinage
    assert journal[1][3] <= 0.30 * d["regime_nominal_tr_min"] + 0.05
    assert lire(m, fin, "pression_air") < 30.0
    # combustible : l'arbre tourne déjà en arrière ; stabilisation au régime minimal, puis le régime ordonné
    t_marche = journal[2][0]
    assert journal[2][3] < 0.0
    debut = simuler(vitesse_tenue(m), e, arriere, t_marche + 1.0)
    assert ligne(m, debut, arriere)["regime_vise"] == pytest.approx(-d["regime_min_tr_min"] * TR_MIN)
    assert ligne(m, fin, arriere)["regime_vise"] == pytest.approx(-26.0 * TR_MIN)
    assert -26.0 - 1e-9 <= lire(m, fin, "regime_reel_0") / TR_MIN <= -d["regime_min_tr_min"]   # établi à −26


@pytest.mark.parametrize("fraction, attendu", [(0.35, "attente"), (0.25, "lancement")])
def test_air_de_freinage_sous_30_pour_cent_du_regime_nominal(fraction, attendu):
    """§ 5.4 : ordre inverse, navire en route, hélice en moulinet : au-dessus de 30 % du régime nominal la machine
    attend (aucun air) ; dessous, l'air de freinage est admis dans le sens ordonné."""
    m, d = kvlcc2()
    regime = fraction * d["regime_nominal_tr_min"] * TR_MIN
    c = ordres(m, regime=-38.0 * TR_MIN)
    e = etat(m, u=U0, regime_reel_0=regime, consigne_0=regime, pression_air=30.0)
    apres = simuler(vitesse_tenue(m), e, c, 0.5)
    machine = ligne(m, apres, c)
    if attendu == "attente":
        assert machine["phase"] == "arret" and machine["attente_freinage"]
        assert lire(m, apres, "pression_air") == 30.0
    else:
        assert machine["phase"] == "lancement" and machine["sens"] == -1 and not machine["attente_freinage"]
        assert machine["couple_moteur"] < 0.0 and lire(m, apres, "pression_air") < 30.0


def test_arriere_maximal_a_90_pour_cent_du_regime_mcr():
    """§ 5.4 : arrière maximal à 90 % du régime MCR."""
    m, d = kvlcc2()
    c = ordres(m, regime=-d["regime_MCR_tr_min"] * TR_MIN)
    vise = ligne(m, machine_en_service(m, c), c)["regime_vise"]
    assert vise == pytest.approx(-0.90 * d["regime_MCR_tr_min"] * TR_MIN, rel=1e-3)


def test_manoeuvre_regrettee():
    """§ 5.4 : manœuvre regrettée : l'ordre inverse est annulé alors que l'arbre tourne encore dans le bon sens au-delà
    du niveau combustible : le combustible revient aussitôt, sans air de lancement."""
    m, _ = kvlcc2()
    avant = ordres(m, regime=N0)
    e = simuler(m, en_service(m, avant, U0), ordres(m, regime=-38.0 * TR_MIN), 5.0)
    assert e.discrets["machine"]["lignes"][0]["phase"] == "arret"
    e = simuler(m, e, avant, 0.1)
    assert ligne(m, e, avant)["phase"] == "marche" and ligne(m, e, avant)["sens"] == 1
    assert lire(m, e, "pression_air") == 30.0


def test_echec_nouvelle_tentative_puis_refus():
    """§ 5.4 : échec et nouvelle tentative, refus après le nombre maximal de tentatives, jusqu'à un nouvel ordre
    (variante de la fiche : air trop faible pour lancer)."""
    fiche = donnees("kvlcc2")
    air = fiche["machine"]["dynamique"]["air_lancement"]
    air["couple_air_fraction_MCR"] = 0.001
    m = modele_de(fiche, jeu=True)
    c = ordres(m, regime=26.0 * TR_MIN)
    duree = air["tentatives_max"] * (air["duree_max_lancement_s"] + air["pause_relance_s"]) + 5.0
    vues = []

    def suivi(t, x):
        d = x.discrets["machine"]["lignes"][0]
        if not vues or vues[-1] != d["tentatives"]:
            vues.append(d["tentatives"])

    e = simuler(m, machine_en_service(m, ordres(m, regime=0.0)), c, duree, suivi)
    machine = ligne(m, e, c)
    assert vues == list(range(air["tentatives_max"] + 1))
    assert machine["phase"] == "arret" and machine["lancement_refuse"]
    assert machine["tentatives"] == air["tentatives_max"]
    assert contexte(m, e, c)["machine"]["air"]["lancement_refuse"]
    assert abs(lire(m, e, "regime_reel_0")) < 0.10 * N0
    # un nouvel ordre lève le refus
    e = simuler(m, e, ordres(m, regime=0.0), 0.1)
    assert not ligne(m, e, ordres(m, regime=0.0))["lancement_refuse"]


def test_alarme_de_basse_pression():
    """§ 5.4 : air de lancement : alarme de basse pression."""
    m, d = kvlcc2()
    c = ordres(m, regime=0.0)
    alarme = d["air_lancement"]["alarme_bar"]
    assert contexte(m, etat(m, pression_air=alarme - 1.0), c)["machine"]["air"]["alarme_basse_pression"]
    assert not contexte(m, etat(m, pression_air=alarme + 1.0), c)["machine"]["air"]["alarme_basse_pression"]


def test_lancement_refuse_sous_la_pression_minimale_puis_recharge():
    """§ 5.4 : lancement refusé sous la pression minimale ; compresseurs et recharge."""
    m, d = kvlcc2()
    air = d["air_lancement"]
    c = ordres(m, regime=26.0 * TR_MIN)
    e = simuler(m, etat(m, pression_air=air["pression_min_bar"] - 1.0), c, 1.0)
    x = contexte(m, e, c)["machine"]
    assert x["lignes"][0]["phase"] == "arret" and x["lignes"][0]["lancement_refuse"] and x["air"]["lancement_refuse"]
    assert lire(m, e, "regime_reel_0") == 0.0
    assert x["air"]["compresseurs"] and derivee(m, e, c, "pression_air") > 0.0
    # bouteilles pleines, machine stoppée : compresseurs arrêtés, pression tenue
    plein = simuler(m, machine_en_service(m, ordres(m, regime=0.0)), ordres(m, regime=0.0), 1.0)
    assert not contexte(m, plein, ordres(m, regime=0.0))["machine"]["air"]["compresseurs"]
    assert lire(m, plein, "pression_air") == air["pression_max_bar"]


def lancements_alternes(m, nombre: int) -> int:
    """Nombre de lancements réussis sur `nombre`, alternés avant et arrière depuis l'arrêt (navire stoppé, bouteilles
    pleines au départ) ; entre deux lancements, Stop jusqu'à l'arrêt de l'arbre."""
    lent = donnees("kvlcc2")["machine"]["dynamique"]["regime_min_tr_min"] * TR_MIN
    stop = ordres(m, regime=0.0)
    e = machine_en_service(m, stop)
    reussis = 0
    for k in range(nombre):
        sens = 1 if k % 2 == 0 else -1
        c = ordres(m, regime=sens * lent)
        for _ in range(int(120.0 / PAS)):
            e = simuler(m, e, c, PAS)
            d = e.discrets["machine"]["lignes"][0]
            if d["refus"] or (d["phase"] == "marche" and d["sens"] == sens):
                break
        if not (d["phase"] == "marche" and d["sens"] == sens):
            break
        reussis += 1
        for _ in range(int(600.0 / PAS)):
            e = simuler(m, e, stop, PAS)
            if abs(lire(m, e, "regime_reel_0")) < 0.5 * TR_MIN:
                break
    return reussis


@pytest.mark.lent
def test_douze_lancements_alternes_depuis_l_arret():
    """§ 5.4 : air de lancement : au moins 12 lancements consécutifs alternés (IACS UR M61), machine du navire telle
    qu'elle est jouée (compresseurs en service)."""
    assert lancements_alternes(vitesse_tenue(modele("kvlcc2", jeu=True)), 12) == 12


@pytest.mark.lent
def test_douze_lancements_alternes_sans_recharge():
    """§ 5.4 : au moins 12 lancements consécutifs alternés (IACS UR M61 : capacité des bouteilles, sans recharge)."""
    fiche = donnees("kvlcc2")
    fiche["machine"]["dynamique"]["air_lancement"]["compresseurs_en_service"] = 0
    assert lancements_alternes(vitesse_tenue(modele_de(fiche, jeu=True)), 12) == 12


@pytest.mark.lent
def test_arret_d_urgence_sequence_complete():
    """§ 5.4 : En arrière toute à 15,5 nœuds : combustible coupé et moulinet, air de freinage seulement sous 30 % du
    régime nominal, lancement en arrière, puis marche arrière au régime maximal arrière."""
    m, d = kvlcc2()
    arriere = ordres(m, regime=-d["regime_arriere_max_tr_min"] * TR_MIN)
    journal, fin = phases(m, en_service(m, ordres(m, regime=N0), U0), arriere, 900.0)
    assert [(phase, sens) for _, phase, sens, _ in journal] == [("arret", 1), ("lancement", -1), ("marche", -1)]
    assert journal[1][0] > 60.0 and journal[1][3] <= 0.30 * d["regime_nominal_tr_min"] + 0.05
    assert lire(m, fin, "regime_reel_0") / TR_MIN == pytest.approx(-d["regime_arriere_max_tr_min"], rel=0.02)
    assert fin.nu[0] < 0.5 * U0


def marge_limiteur(nom: str) -> float:
    """Plus petit rapport, de 10 à 60 % du régime MCR, du couple du limiteur au couple de l'hélice au point fixe."""
    m = modele(nom, jeu=True)
    machine = next(module for module in m.modules if module.nom == "machine")
    n_MCR = donnees(nom)["machine"]["dynamique"]["regime_MCR_tr_min"] * TR_MIN
    rapports = []
    for fraction in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        n = fraction * n_MCR
        Q_helice = contexte(m, etat(m, regime_reel_0=n), ordres(m, regime=n))["helices"][0]["Q"]
        rapports.append(machine.p.couple_limite(n) / Q_helice)
    return min(rapports)


def test_limiteur_de_couple_du_kvlcc2():
    """§ 5.4 : contrôle de la forme du limiteur de couple : au moins 1,1 fois le couple de l'hélice au point fixe sous
    60 % du régime."""
    assert marge_limiteur("kvlcc2") >= 1.1


def test_limiteur_de_couple_des_deux_temps_de_la_bibliotheque():
    """§ 5.4 : même contrôle pour tous les deux-temps de la bibliothèque."""
    ecarts = {}
    for nom in lister_navires():
        machine = (donnees(nom).get("machine") or {}).get("dynamique") or {}
        if machine.get("type") == "deux_temps_reversible":
            marge = marge_limiteur(nom)
            if marge < 1.1:
                ecarts[nom] = round(marge, 3)
    assert not ecarts


# --- Consigne en manœuvre : temps du constructeur (WinGD, MIM RT-flex, tableau 5-2) --------------------------------
def parametres_kvlcc2():
    m, _ = kvlcc2()
    return next(x for x in m.modules if x.nom == "machine").p


def test_consigne_pente_par_plage_signes_et_descente():
    """§ 5.4 : la consigne suit l'ordre à la pente de la plage de régime où elle est (fraction du régime MCR) : sans
    attente sous 45 % (premier ordre de TAU_CONSIGNE, 0,1 s), Half (45-55 %) en 6 s, Full de manœuvre (60-70 %) en 30 s,
    sa pente valant de 55 à 60 % ; au-dessus, en avant, programme de charge (70 → 92 % en 15 min, 92 → 100 % en 32 min), pente de Full en arrière ; descente
    deux fois plus rapide ; signes de l'ordre, en avant comme en arrière."""
    p = parametres_kvlcc2()
    n = p.n_MCR
    half, full = 0.10 * n / 6.0, 0.10 * n / 30.0
    sea_1, sea_2 = 0.22 * n / 900.0, 0.08 * n / 1920.0
    for sens in (1, -1):
        def dc(a, b):
            return sens * p.derivee_consigne(sens * a * n, sens * b * n, sens)
        assert dc(0.30, 0.40) == pytest.approx(0.10 * n / machine_module.TAU_CONSIGNE)   # sans attente
        assert dc(0.50, 0.90) == pytest.approx(half)
        assert dc(0.57, 0.90) == pytest.approx(full)                    # trou de 55 à 60 % : pente de Full
        assert dc(0.65, 0.90) == pytest.approx(full)
        assert dc(0.80, 0.90) == pytest.approx(sea_1 if sens > 0 else full)
        assert dc(0.95, 0.99) == pytest.approx(sea_2 if sens > 0 else full)
        assert dc(0.50, 0.30) == pytest.approx(-2.0 * half)
        assert dc(0.65, 0.30) == pytest.approx(-2.0 * full)
        assert dc(0.80, 0.30) == pytest.approx(-2.0 * (sea_1 if sens > 0 else full))   # programme à l'envers
        assert dc(0.95, 0.30) == pytest.approx(-2.0 * (sea_2 if sens > 0 else full))
        assert dc(0.50, 0.50) == 0.0
        # zone linéaire : dérivée continue en l'ordre autour de la consigne
        assert dc(0.50, 0.50 + 1e-6) == pytest.approx(1e-5 * n) and dc(0.50, 0.50 - 1e-6) == pytest.approx(-1e-5 * n)
        # à l'approche d'une plage plus lente, la borne y descend sans saut
        assert dc(0.55 - 1e-9, 0.90) == pytest.approx(full, rel=1e-5)


def instants_consigne(m, e, c, duree, fractions):
    """Premier instant (s) où |consigne| franchit chaque fraction du régime MCR (en montée ou en descente, selon le
    sens de la variation), interpolé au pas de 20 ms."""
    p = next(x for x in m.modules if x.nom == "machine").p
    serie = [(0.0, abs(lire(m, e, "consigne_0")))]
    simuler(m, e, c, duree, lambda t, x: serie.append((t, abs(lire(m, x, "consigne_0")))))
    montee = serie[-1][1] > serie[0][1]
    resultat = {}
    for f in fractions:
        seuil = f * p.n_MCR
        for (t0, a), (t1, b) in zip(serie, serie[1:]):
            if (a < seuil <= b) if montee else (a > seuil >= b):
                resultat[f] = t0 + (seuil - a) / (b - a) * (t1 - t0)
                break
    return resultat


@pytest.mark.parametrize("ordre", [73.71, -68.7])
def test_consigne_temps_par_plage_depuis_l_arret(ordre):
    """§ 5.4 : Stop → En avant toute et Stop → En arrière toute : Half (45-55 %) parcouru en 6 s, Full de manœuvre
    (60-70 %) en 30 s, 55-60 % en 15 s ; au-dessus de 70 %, programme de charge en avant (70-71 % en 900/22 s), pente
    de Full en arrière (70-71 % en 3 s) ; à la zone linéaire près (TAU_CONSIGNE, 0,1 s, à l'entrée d'une plage plus lente)."""
    m = vitesse_tenue(modele("kvlcc2", jeu=True))
    c = ordres(m, regime=ordre * TR_MIN)
    t = instants_consigne(m, machine_en_service(m, ordres(m, regime=0.0)), c, 150.0,
                          (0.45, 0.55, 0.60, 0.70, 0.71))
    assert t[0.55] - t[0.45] == pytest.approx(6.0, abs=0.1)
    assert t[0.60] - t[0.55] == pytest.approx(15.0, abs=0.05)
    assert t[0.70] - t[0.60] == pytest.approx(30.0, abs=0.25)
    assert t[0.71] - t[0.70] == pytest.approx(900.0 / 22.0 if ordre > 0 else 3.0, abs=0.05)


def test_consigne_descente_en_moitie_moins_de_temps():
    """§ 5.4 : de 69 % du MCR à Très lentement : 65-60 % en 7,5 s, 55-45 % en 3 s (moitié des temps de montée)."""
    m = vitesse_tenue(modele("kvlcc2", jeu=True))
    depart = machine_en_service(m, ordres(m, regime=0.69 * parametres_kvlcc2().n_MCR), 4.0)
    t = instants_consigne(m, depart, ordres(m, regime=26.0 * TR_MIN), 30.0, (0.65, 0.60, 0.55, 0.45))
    assert t[0.60] - t[0.65] == pytest.approx(7.5, abs=0.05)
    assert t[0.45] - t[0.55] == pytest.approx(3.0, abs=0.1)


def instants_loi(p, a0: float, a1: float, sens: int, fractions, duree: float) -> dict:
    """Consigne seule (loi `derivee_consigne`, RK4 au pas de 20 ms) de a0 à a1 (fractions du MCR, sens de marche) :
    premier instant où elle franchit chaque fraction."""
    c, cible, h, t = sens * a0 * p.n_MCR, sens * a1 * p.n_MCR, PAS, 0.0
    instants = {}
    while t < duree and len(instants) < len(fractions):
        k1 = p.derivee_consigne(c, cible, sens)
        k2 = p.derivee_consigne(c + 0.5 * h * k1, cible, sens)
        k3 = p.derivee_consigne(c + 0.5 * h * k2, cible, sens)
        k4 = p.derivee_consigne(c + h * k3, cible, sens)
        suivant = c + h * (k1 + 2.0 * k2 + 2.0 * k3 + k4) / 6.0
        for f in fractions:
            seuil = f * p.n_MCR
            if f not in instants and min(abs(c), abs(suivant)) <= seuil <= max(abs(c), abs(suivant))                     and abs(suivant) != abs(c):
                instants[f] = t + h * (seuil - abs(c)) / (abs(suivant) - abs(c))
        c, t = suivant, t + h
    return instants


def test_programme_de_charge_en_deux_temps_et_baisse_en_moitie_moins_de_temps():
    """§ 5.4 (WinGD, MIM RT-flex58T-E, tableau 5-2) : en avant, 70 → 92 % du MCR en 15 min (Full sea 1), puis 92 → 100 %
    en 32 min (Full sea 2) ; la baisse suit le programme à l'envers en moitié moins de temps ; en arrière, au-dessus de
    70 %, pente de Full prolongée dans les deux sens ; à la zone linéaire près (TAU_CONSIGNE, 0,1 s)."""
    p = parametres_kvlcc2()
    t = instants_loi(p, 0.69, 0.99, 1, (0.70, 0.92, 0.96), 3000.0)
    assert t[0.92] - t[0.70] == pytest.approx(900.0, abs=0.2)
    assert t[0.96] - t[0.92] == pytest.approx(0.04 / 0.08 * 1920.0, abs=0.2)
    t = instants_loi(p, 0.99, 0.69, 1, (0.96, 0.92, 0.70), 2000.0)
    assert t[0.92] - t[0.96] == pytest.approx(0.04 / 0.08 * 960.0, abs=0.2)
    assert t[0.70] - t[0.92] == pytest.approx(450.0, abs=0.2)
    t = instants_loi(p, 0.69, 0.90, -1, (0.70, 0.80), 200.0)
    assert t[0.80] - t[0.70] == pytest.approx(30.0, abs=0.2)
    t = instants_loi(p, 0.90, 0.69, -1, (0.80, 0.70), 200.0)
    assert t[0.70] - t[0.80] == pytest.approx(15.0, abs=0.2)

@pytest.mark.parametrize("ordre", [52.0, -52.0])
def test_programme_ne_retient_pas_la_remontee_au_ralenti(ordre):
    """§ 5.4 : après un lancement, la consigne atteint le régime minimal pendant la stabilisation, en avant comme en
    arrière : sous son seuil, le programme de charge n'agit pas."""
    m, d = kvlcc2()
    m = vitesse_tenue(m)
    c = ordres(m, regime=ordre * TR_MIN)
    e = machine_en_service(m, ordres(m, regime=0.0))
    t_marche = next(t for t, phase, _, _ in phases(m, e, c, 15.0)[0] if phase == "marche")
    fin_stabilisation = simuler(m, e, c, t_marche + d["duree_stabilisation_s"] - 0.1)
    assert ligne(m, fin_stabilisation, c)["regime_vise"] == pytest.approx(math.copysign(d["regime_min_tr_min"], ordre)
                                                                          * TR_MIN)
    assert abs(lire(m, fin_stabilisation, "consigne_0")) / TR_MIN == pytest.approx(d["regime_min_tr_min"], abs=0.05)


def test_sauvegarde_et_restauration_en_cours_de_montee_au_bit_pres():
    """§ 4.5 : sauvegarde puis restauration de l'état en pleine montée (plages Half et Full franchies ensuite), suite
    identique au bit près."""
    m, _ = kvlcc2()
    c = ordres(m, regime=N0)
    e = simuler(m, machine_en_service(m, ordres(m, regime=0.0)), c, 12.0)
    sauvegarde = e.copie()
    empreinte = e.empreinte()
    suite = simuler(m, e, c, 30.0)
    assert e.empreinte() == empreinte
    assert simuler(m, sauvegarde, c, 30.0).empreinte() == suite.empreinte()
    assert abs(lire(m, suite, "consigne_0")) > 0.60 * parametres_kvlcc2().n_MCR


# --- Loi d'inversion (ferry d'Hiroshima) ---------------------------------------------------------------------------
def regimes_loi_inversion(u: float, instants) -> dict:
    """Régime bâbord (tr/min) aux instants donnés après l'ordre d'inverser de l'avant toute à l'arrière toute."""
    m = modele("ferry_hiroshima", jeu=True)
    d = donnees("ferry_hiroshima")["machine"]["dynamique"]
    avant = ordres(m, regime=d["regime_reference_tr_min"] * TR_MIN)
    arriere = ordres(m, regime=-d["regime_arriere_max_tr_min"] * TR_MIN)
    releve = {}

    def suivi(t, x):
        for instant in instants:
            if abs(t - instant) < 0.5 * PAS:
                releve[instant] = lire(m, x, "regime_reel_0") / TR_MIN

    simuler(vitesse_tenue(m), machine_en_service(m, avant, u), arriere, max(instants), suivi)
    return releve


def test_loi_d_inversion_delai_puis_pente_constante():
    """§ 5.4 : `loi_inversion` : le régime rejoint l'ordre à pente constante après un délai."""
    d = donnees("ferry_hiroshima")["machine"]["dynamique"]
    n = regimes_loi_inversion(0.0, (2.0, 4.0, 10.0, 20.0, 30.0, 100.0))
    assert d["delai_s"] > 4.0
    assert n[2.0] == n[4.0] == pytest.approx(d["regime_reference_tr_min"])          # pendant le délai, rien ne bouge
    pente = d["pente_fraction_s"] * d["regime_reference_tr_min"]                    # tr/min par seconde
    assert (n[10.0] - n[20.0]) / 10.0 == pytest.approx(pente, rel=1e-6)
    assert (n[20.0] - n[30.0]) / 10.0 == pytest.approx(pente, rel=1e-6)
    assert n[10.0] == pytest.approx(d["regime_reference_tr_min"] - pente * (10.0 - d["delai_s"]), rel=1e-3)
    assert n[100.0] == pytest.approx(-d["regime_arriere_max_tr_min"], rel=1e-6)     # l'ordre est rejoint, pas dépassé


def test_loi_d_inversion_sans_moulinet_ni_air():
    """§ 5.4 : `loi_inversion` : sans moulinet ni air : le régime suit la même loi quelle que soit la vitesse du
    navire."""
    instants = (5.0, 15.0, 40.0, 60.0)
    assert regimes_loi_inversion(0.0, instants) == regimes_loi_inversion(8.0, instants)
    m = modele("ferry_hiroshima", jeu=True)
    assert "pression_air" not in m.variables


# --- Pas variable dynamique (Côte d'Opale) -----------------------------------------------------------------------------
def cote_d_opale():
    return modele("ferry_cote_d_opale", jeu=True), donnees("ferry_cote_d_opale")["machine"]["dynamique"]


@pytest.mark.parametrize("levier", [-1.0, -0.6, -0.2, 0.0, 0.2, 0.5, 0.8, 1.0])
def test_mode_combine_regime_et_pas_du_combinateur(levier):
    """§ 5.4 : mode combiné : le combinateur tire régime et pas du levier (régime minimal 70 %)."""
    m, d = cote_d_opale()
    c = ordres(m, pas=levier, mode=0.0)
    machine = ligne(m, etat(m), c)
    nominal = d["regime_nominal_tr_min"] * TR_MIN
    assert machine["mode"] == "combine"
    assert 0.70 * nominal * (1.0 - 1e-12) <= machine["regime_vise"] <= nominal * (1.0 + 1e-12)
    if levier == 0.0:
        assert machine["regime_vise"] == pytest.approx(0.70 * nominal) and machine["pas_consigne"] == 0.0
    else:
        assert machine["pas_consigne"] * levier > 0.0


@pytest.mark.parametrize("levier", [-1.0, -0.6, -0.2, 0.0, 0.2, 0.5, 0.8, 1.0])
def test_mode_manoeuvre_regime_constant(levier):
    """§ 5.4 : mode manœuvre : régime constant, le levier donne le pas."""
    m, d = cote_d_opale()
    machine = ligne(m, etat(m), ordres(m, pas=levier, mode=1.0))
    assert machine["mode"] == "manoeuvre"
    assert machine["regime_vise"] == pytest.approx(d["regime_nominal_tr_min"] * TR_MIN, rel=1e-12)
    assert machine["pas_consigne"] * levier > 0.0 or (levier == 0.0 and machine["pas_consigne"] == 0.0)


def vitesse_hydraulique() -> float:
    """Vitesse hydraulique du pas du Côte d'Opale, fraction de P_D_max par seconde."""
    helice = donnees("ferry_cote_d_opale")["helices"][0]
    return helice["vitesse_pas_P_D_s"] / helice["P_D_max"]


def pas_babord_apres(m, e, c, instants) -> dict:
    releve = {}

    def suivi(t, x):
        for instant in instants:
            if abs(t - instant) < 0.5 * PAS:
                releve[instant] = lire(m, x, "pas_babord")

    return releve, simuler(vitesse_tenue(m), e, c, max(instants), suivi)


def test_decharge_en_30_s_au_moins():
    """§ 5.4 : mode combiné, décharge de 30 s au moins (de 100 % à 0 % de pas ; MaK VM 43 C 08.2012 § 2.4, descente
    normale) : hors urgence, le pas ne descend pas plus vite."""
    m, d = cote_d_opale()
    assert d["duree_decharge_min_s"] == 30.0
    e = poser(m, machine_en_service(m, ordres(m, pas=0.6, mode=0.0)), pas_babord=0.6, pas_tribord=0.6)
    releve, _ = pas_babord_apres(m, e, ordres(m, pas=0.0, mode=0.0), (1.0, 4.0))
    assert (releve[1.0] - releve[4.0]) / 3.0 == pytest.approx(1.0 / 30.0, rel=1e-6)


def test_urgence_a_la_vitesse_hydraulique():
    """§ 5.4 : mode combiné, vitesse hydraulique seule en urgence (grand déplacement du levier de l'avant vers
    l'arrière)."""
    m, _ = cote_d_opale()
    hydraulique = vitesse_hydraulique()
    assert hydraulique > 1.0 / 15.0
    e = poser(m, machine_en_service(m, ordres(m, pas=0.6, mode=0.0)), pas_babord=0.6, pas_tribord=0.6)
    c = ordres(m, pas=-1.0, mode=0.0)
    releve, fin = pas_babord_apres(m, e, c, (1.0, 4.0, 12.0))
    assert ligne(m, fin, c)["urgence"]
    assert (releve[1.0] - releve[4.0]) / 3.0 == pytest.approx(hydraulique, rel=1e-6)
    assert releve[12.0] < 0.0                                             # le pas passe en arrière sans attendre
    # un petit déplacement du levier n'est pas une urgence
    c = ordres(m, pas=0.3, mode=0.0)
    assert not ligne(m, simuler(vitesse_tenue(m), e, c, 1.0), c)["urgence"]


def urgence_levier_glisse(duree: float) -> bool:
    """Mode combiné, point fixe : levier glissé de +1 à −1 en `duree` s (ordres intermédiaires à chaque pas) ;
    urgence reconnue à la fin ?"""
    m, _ = cote_d_opale()
    fige = vitesse_tenue(m)
    e = machine_en_service(m, ordres(m, pas=1.0, mode=0.0))
    n = int(round(duree / PAS))
    for k in range(n):
        e = simuler(fige, e, ordres(m, pas=1.0 - 2.0 * (k + 1) / n, mode=0.0), PAS)
    return e.discrets["machine"]["lignes"][0]["urgence"]


def test_urgence_sur_levier_glisse_en_quelques_secondes():
    """§ 5.4 : mode combiné, urgence aussi sur un levier glissé (conning) de ≥ +0,5 à ≤ −0,5 en FENETRE_URGENCE_S au
    plus ; une course plus lente n'est pas une urgence."""
    assert machine_module.FENETRE_URGENCE_S == 5.0
    assert urgence_levier_glisse(2.0)                 # demi-course (+0,5 → −0,5) en 1 s
    assert urgence_levier_glisse(9.6)                 # demi-course en 4,8 s
    assert not urgence_levier_glisse(10.4)            # demi-course en 5,2 s


def test_fenetre_d_urgence_expiree_levier_tenu_sous_le_seuil():
    """§ 5.4 : levier +1, puis 0,3 tenu au-delà de la fenêtre, puis −1 : pas d'urgence ; l'horloge machine s'est
    arrêtée à la fin de la fenêtre (rien ne la laisse ouverte)."""
    m, _ = cote_d_opale()
    fige = vitesse_tenue(m)
    tenu, arriere = ordres(m, pas=0.3, mode=0.0), ordres(m, pas=-1.0, mode=0.0)
    e = simuler(fige, machine_en_service(m, ordres(m, pas=1.0, mode=0.0)), tenu, 2.0 * machine_module.FENETRE_URGENCE_S)
    assert derivee(m, e, tenu, "horloge_machine") == 0.0
    e = simuler(fige, e, arriere, 1.0)
    assert not e.discrets["machine"]["lignes"][0]["urgence"]


def test_passage_manoeuvre_combine_en_pleine_montee_sans_chute_de_puissance():
    """§ 5.4 : en mode manœuvre, l'enveloppe suit la charge réelle + marge ; passer en mode combiné pendant la montée
    en charge (point fixe, levier +100 %) ne fait pas descendre la puissance sous sa valeur à la bascule."""
    m, _ = cote_d_opale()
    fige = vitesse_tenue(m)
    manoeuvre, combine = ordres(m, pas=1.0, mode=1.0), ordres(m, pas=1.0, mode=0.0)
    for bascule in (4.0, 8.5):                   # 8,5 s : montée de charge la plus raide (15 %/s)
        e = simuler(fige, en_service(m, ordres(m, pas=0.0, mode=1.0)), manoeuvre, bascule)
        depart = contexte(m, e, manoeuvre)["helices"][0]["puissance"]      # juste avant la bascule
        puissances = []
        simuler(fige, e, combine, 30.0, lambda t, x: puissances.append(contexte(m, x, combine)["helices"][0]["puissance"]))
        assert min(puissances) >= depart * (1.0 - 1e-6)


def puissance_babord_point_fixe(mode: float, duree: float) -> float:
    """Point fixe, vitesse tenue : levier 0 → +100 %, puissance bâbord (fraction de puissance_max) après `duree` s."""
    m, d = cote_d_opale()
    c = ordres(m, pas=1.0, mode=mode)
    e = simuler(vitesse_tenue(m), en_service(m, ordres(m, pas=0.0, mode=mode)), c, duree)
    return contexte(m, e, c)["helices"][0]["puissance"] / (d["puissance_max_kW"] * 1000.0)


def test_mode_manoeuvre_sans_programme_de_charge():
    """§ 5.4 (décision ETDEL du 15/11/2026) : en mode manœuvre, ni programme de charge ni pente d'urgence : depuis le
    pas nul, la ligne prend sa pleine charge (régulation de charge, 98 % au frottement près) dès que le pas y arrive."""
    assert puissance_babord_point_fixe(1.0, 20.0) > 0.97


def test_mode_combine_garde_son_programme_de_charge():
    """§ 5.4 : en mode combiné, l'enveloppe du programme de charge borne toujours la puissance (MaK : 50 % en 50 s,
    puis 0,28 %/s) : depuis le pas nul, la ligne est sous 80 % de sa puissance une minute après l'ordre ; sans
    programme (comme en manœuvre, 98 %) ou à la pente d'urgence (1,8 %/s), elle serait au-dessus de 95 %."""
    assert puissance_babord_point_fixe(0.0, 60.0) < 0.80


def pentes_avant_arriere_avant(mode: float) -> tuple[list, list]:
    """Levier +100 % → −100 % (60 s) → +100 % (60 s) au point fixe, vitesse tenue : pentes du pas bâbord (fraction de
    P_D_max par seconde) en course libre (|pas| < 0,3, loin des bornes du limiteur de charge), (descente, montée)."""
    m, _ = cote_d_opale()
    avant, arriere = ordres(m, pas=1.0, mode=mode), ordres(m, pas=-1.0, mode=mode)
    serie = []
    e = simuler(vitesse_tenue(m), en_service(m, avant), arriere, 60.0, lambda t, x: serie.append(lire(m, x, "pas_babord")))
    descente = [(b - a) / PAS for a, b in zip(serie, serie[1:]) if abs(a) < 0.3 and abs(b) < 0.3]
    serie = [serie[-1]]
    simuler(vitesse_tenue(m), e, avant, 60.0, lambda t, x: serie.append(lire(m, x, "pas_babord")))
    montee = [((a, b), (b - a) / PAS) for a, b in zip(serie, serie[1:]) if abs(a) < 0.3 and abs(b) < 0.3]
    return descente, montee


def test_mode_manoeuvre_vitesse_hydraulique_dans_les_deux_sens():
    """§ 5.4 : en mode manœuvre, le pas suit le levier à la vitesse hydraulique seule dans les deux sens (ni programme
    normal ni décharge) : mêmes vitesses de l'avant vers l'arrière et de l'arrière vers l'avant."""
    descente, montee = pentes_avant_arriere_avant(1.0)
    hydraulique = vitesse_hydraulique()
    assert len(descente) > 100 and len(montee) > 100
    assert all(p == pytest.approx(-hydraulique, rel=1e-6) for p in descente)
    assert all(p == pytest.approx(hydraulique, rel=1e-6) for _, p in montee)


def test_mode_combine_programme_de_pas_inchange():
    """§ 5.4 : en mode combiné, l'urgence (avant toute → arrière toute) descend à la vitesse hydraulique ; le retour vers
    l'avant suit la décharge (30 s) en arrière, puis le programme normal (50 % du pas en 8 s) en avant."""
    descente, montee = pentes_avant_arriere_avant(0.0)
    d = donnees("ferry_cote_d_opale")["machine"]["dynamique"]
    programme = d["programme_pas_fractions"][1] / d["programme_pas_temps_s"][1]
    assert all(p == pytest.approx(-vitesse_hydraulique(), rel=1e-6) for p in descente)
    assert all(p == pytest.approx(1.0 / d["duree_decharge_min_s"], rel=1e-6) for (a, b), p in montee if b < 0.0)
    assert all(p == pytest.approx(programme, rel=1e-6) for (a, b), p in montee if a >= 0.0)


def test_changement_de_mode_pendant_la_course_sans_a_coup():
    """§ 5.4 : passer du mode combiné au mode manœuvre pendant une décharge : le pas reste continu (actionneur intégré)
    et la vitesse du nouveau mode s'applique dès le pas de calcul suivant."""
    m, d = cote_d_opale()
    combine, manoeuvre = ordres(m, pas=0.0, mode=0.0), ordres(m, pas=0.0, mode=1.0)
    e = poser(m, machine_en_service(m, ordres(m, pas=0.6, mode=0.0)), pas_babord=0.6, pas_tribord=0.6)
    e = simuler(vitesse_tenue(m), e, combine, 1.0)                          # décharge en cours
    debut = lire(m, e, "pas_babord")
    assert debut == pytest.approx(0.6 - 1.0 / d["duree_decharge_min_s"], rel=1e-6)
    apres = simuler(vitesse_tenue(m), e, manoeuvre, PAS)
    assert (debut - lire(m, apres, "pas_babord")) / PAS == pytest.approx(vitesse_hydraulique(), rel=1e-6)


def test_mise_en_drapeau_et_sortie_en_90_s():
    """§ 5.4 : mise en drapeau et sortie du drapeau en 90 s ; en drapeau, la ligne est débrayée."""
    m, d = cote_d_opale()
    assert d["duree_drapeau_s"] == 90.0
    fige = vitesse_tenue(m)
    embraye, drapeau = ordres(m, pas=0.3), ordres(m, pas=0.3, drapeau_babord=1.0)

    def embrayage(e, c):
        return ligne(m, e, c)["embrayage"]

    e = simuler(fige, machine_en_service(m, embraye), drapeau, 0.1)
    assert embrayage(e, drapeau) == "mise_en_drapeau"
    debut = e.discrets["machine"]["lignes"][0]["t0"]
    e = simuler(fige, poser(m, e, horloge_machine=debut + 89.5), drapeau, 0.2)
    assert embrayage(e, drapeau) == "mise_en_drapeau"
    e = simuler(fige, e, drapeau, 0.6)
    assert embrayage(e, drapeau) == "drapeau"
    assert contexte(m, e, drapeau)["drapeaux"] == [True, False]
    assert derivee(m, e, drapeau, "regime_reel_0") < 0.0                  # arbre débrayé : il ralentit
    e = simuler(fige, e, embraye, 0.1)
    assert embrayage(e, embraye) == "sortie_drapeau"
    debut = e.discrets["machine"]["lignes"][0]["t0"]
    e = simuler(fige, poser(m, e, horloge_machine=debut + 89.5), embraye, 0.2)
    assert embrayage(e, embraye) == "sortie_drapeau"
    e = simuler(fige, e, embraye, 0.6)
    assert embrayage(e, embraye) == "embraye"
    assert ligne(m, e, embraye, 1)["embrayage"] == "embraye"              # la ligne tribord n'a pas bougé


def test_montee_en_charge_puissance_bornee_et_regime_tenu():
    """§ 5.4 : enveloppe de charge et régulation de charge par le couple disponible : du levier 0 au levier 100 % en
    mode manœuvre, la puissance absorbée ne dépasse jamais la puissance admise et le régime reste constant."""
    m, d = cote_d_opale()
    nominal = d["regime_nominal_tr_min"] * TR_MIN
    c = ordres(m, pas=1.0, mode=1.0)
    exces, regimes, puissances = [], [], []

    def suivi(t, x):
        if round(t / PAS) % 10 == 0:
            ctx = contexte(m, x, c)
            for helice, admise in zip(ctx["helices"], ctx["puissance_max"]):
                exces.append(helice["puissance"] - admise * (1.0 + 1e-9))
                puissances.append(helice["puissance"])
            regimes.append(ctx["n_P"][0] / nominal)

    au_pas_nul = ordres(m, pas=0.0, mode=1.0)
    e = simuler(m, machine_en_service(m, au_pas_nul), au_pas_nul, 20.0)       # régulateur de régime convergé
    assert lire(m, e, "regime_reel_0") == pytest.approx(nominal, rel=1e-3)
    simuler(m, e, c, 60.0, suivi)
    assert max(exces) <= 0.0
    assert min(regimes) > 0.97 and max(regimes) < 1.03
    assert max(puissances) > 0.5 * d["puissance_max_kW"] * 1000.0          # la ligne a bien pris de la charge
    assert max(puissances) <= d["puissance_max_kW"] * 1000.0


def test_survitesse_le_pas_suit_son_automate_seul():
    """§ 5.4 : en réduisant le pas en route, l'hélice est entraînée par l'eau et le régime monte ; l'automate du pas est
    indépendant de la survitesse : le pas descend à la vitesse hydraulique du mode manœuvre, sans retenue par le
    régime (levier 0,9 → 0, mode manœuvre, 20 nœuds tenus)."""
    m, d = cote_d_opale()
    route, reduit = ordres(m, pas=0.9, mode=1.0), ordres(m, pas=0.0, mode=1.0)
    pas, regimes = [], []

    def suivi(t, x):
        pas.append(lire(m, x, "pas_babord"))
        regimes.append(lire(m, x, "regime_reel_0"))

    e = en_service(m, route, u=20.0 * NOEUD)
    simuler(vitesse_tenue(m), e, reduit, 20.0, suivi)
    hydraulique = PAS * vitesse_hydraulique()                               # fraction de pas par pas de calcul
    pentes = [a - b for a, b in zip([lire(m, e, "pas_babord")] + pas, pas) if b > 0.1]
    assert max(regimes) > 1.02 * d["regime_nominal_tr_min"] * TR_MIN       # l'eau entraîne bien l'arbre
    assert min(pentes) == pytest.approx(hydraulique, rel=1e-6) and max(pentes) == pytest.approx(hydraulique, rel=1e-6)
    assert abs(pas[int(round((0.9 / vitesse_hydraulique() + 1.0) / PAS))]) < 0.01


def test_survitesse_regime_tenu_par_le_regulateur_du_moteur():
    """§ 5.4 et § 5.13 : réduire le pas de l'avant toute à l'arrière toute à 24 nœuds tenus : le régulateur du moteur
    garde le régime sous 110 % du nominal ; l'hélice à pas nul en route ne rend qu'un faible couple (helices.py)."""
    m, d = cote_d_opale()
    nominal = d["regime_nominal_tr_min"] * TR_MIN
    e = en_service(m, ordres(m, pas=1.0, mode=1.0), u=24.0 * NOEUD)
    regimes = []
    simuler(vitesse_tenue(m), e, ordres(m, pas=-1.0, mode=1.0), 60.0,
            lambda t, x: regimes.append(lire(m, x, "regime_reel_0") / nominal))
    assert max(regimes) <= 1.10


# --- Contrat des modules et déterminisme ---------------------------------------------------------------------------
@pytest.mark.parametrize("navire, depart, suite", [
    ("kvlcc2", {"regime": 26.0 * TR_MIN}, {"regime": -26.0 * TR_MIN, "barre": 0.3}),
    ("ferry_hiroshima", {"regime": 2.0}, {"regime": -1.5, "barre": -0.2, "propulseur_etrave": 1.0}),
    ("ferry_cote_d_opale", {"pas": 0.3}, {"pas": -0.8, "barre": 0.2, "drapeau_tribord": 1.0, "propulseur": 1.0}),
])
def test_etat_dans_l_etat_du_navire_fonctions_pures_et_deterministes(navire, depart, suite):
    """§ 4.5 : tout état évolutif est dans EtatNavire, jamais dans le module ; efforts et dérivées sont des fonctions
    pures. § 4.8 : deux exécutions donnent le même état au bit près."""
    m = modele_de(donnees(navire), jeu=True)
    c = ordres(m, **suite)
    e = machine_en_service(m, ordres(m, **depart), 2.0)
    empreinte = e.empreinte()
    derivee_1 = evaluer(m, e, c, ENV)[0]
    fin_1 = simuler(m, e, c, 8.0)
    assert e.empreinte() == empreinte                                      # l'état d'entrée n'est pas modifié
    assert (evaluer(m, e, c, ENV)[0] == derivee_1).all()                   # rien n'est resté dans les modules
    assert simuler(m, e, c, 8.0).empreinte() == fin_1.empreinte()
    neuf = modele_de(donnees(navire), jeu=True)
    assert simuler(neuf, e, c, 8.0).empreinte() == fin_1.empreinte()
    assert fin_1.empreinte() != empreinte
