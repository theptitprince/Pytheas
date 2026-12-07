# ETDEL © 2026 — tests : navire de trafic à quai (accostage, immobile, appareillage, rejeu) sur le monde manche
"""0.31.0, décisions d'ETDEL du 17/11/2026 (`.claude/taches/trafic_a_quai.md`, étape 2) : un navire de trafic au statut
« a_quai » posé à moins d'une largeur d'une face de quai s'y colle (cap de la face, bord donné par le cap posé), écarté au
plus juste là où la grille du fond déborde le trait du quai, sinon refusé avec motif ; immobile et jamais figé par son
quai ; il repasse « route » dès qu'il prend de l'erre et n'est plus à quai au premier point de route ; rejoué au bit
près. Données réelles (monde `manche` de `Pytheas\\monde`, Port 2000 et Le Havre, lu par son chemin ; quais repris
des zones `port_2000` et `le_havre` de l'édition 3, mêmes faces, numéros au FIDN du monde) : essais sautés s'il manque."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from pytheas.commun.bibliotheque import ErreurBibliotheque, lire_navire
from pytheas.commun.zone import charger_zone
from pytheas.serveur.physique.contact import OUVRAGE, obstacles_zone
from pytheas.serveur.scenario.exercice import ECART_QUAI_MAX, PAS_ECART_QUAI, charger_exercice, pnj_depuis_journal, preparer_pnj

MONDE = Path(__file__).resolve().parents[2] / "monde" / "manche" / "monde.json"   # monde du dépôt où le test tourne
B = float(lire_navire("ferry_eflexer")["dimensions"]["B"])
NOEUD = 1852.0 / 3600.0
DIX_MINUTES = 30000                # pas de 20 ms
# Empreinte du navire « transit » (non à quai) après 3000 pas, calculée avec le code d'avant l'étape 2 (chantier
# instructeur, commit bd1a56a) : un navire qui n'est pas à quai calcule exactement comme avant.
EMPREINTE_TRANSIT = "aae07717759a206571eca649ff54de40c17e41afe9ee2e648ef903580a3765cd"
TRANSIT = '''[[navires]]
nom = "transit"
modele = "ferry_eflexer"
joue = false
lat = 49.4701882
lon = 0.1004075
cap_vrai_deg = 132.654
vitesse_noeuds = 8.0
regime = "autopropulsion"
statut = "route"
[navires.route]
vitesse_noeuds = 6.0
[[navires.route.points]]
lat = 49.4690
lon = 0.1023
statut = "manoeuvre_restreinte"
[[navires.route.points]]
lat = 49.4660
lon = 0.1070
'''


@pytest.fixture(scope="module")
def manche():
    if not MONDE.is_file():
        pytest.skip(f"monde manche absent ({MONDE})")
    zone = charger_zone(MONDE)
    return MONDE, zone, [o for o in obstacles_zone(zone, journal=lambda s: None) if o.genre == OUVRAGE]


def fiche(tmp_path, zone_nom, *navires, environnement="maree_m = 4.79\nvent_noeuds = 12.0\nvent_direction_deg = 240.0"):
    """Scénario écrit dans tmp_path (marée fixe au niveau moyen : ZH à −4,79 m du NM, `niveaux` du monde, vent pour les mouvements illustratifs)."""
    chemin = tmp_path / f"fiche_{len(list(tmp_path.iterdir()))}.toml"
    chemin.write_text(f'[identite]\nnom = "Trafic à quai"\nformat = 1\n[simulation]\nzone = "{zone_nom}"\n'
                      f'graine = 20261117\n[environnement]\n{environnement}\n' + "\n".join(navires), encoding="utf-8")
    return chemin


def navire(zone, nom, n, e, cap_grille, vitesse=0.0, statut="a_quai", modele="ferry_eflexer", suite=""):
    """[[navires]] non joué posé au milieu (n, e) du plan, cap grille donné (cap vrai = cap grille + γ)."""
    lat, lon = (float(v) for v in zone.plan.vers_wgs84(n, e))
    cap_vrai = (math.degrees(cap_grille) + float(zone.plan.convergence(lat, lon))) % 360.0      # γ en degrés
    return (f'[[navires]]\nnom = "{nom}"\nmodele = "{modele}"\njoue = false\nlat = {lat!r}\nlon = {lon!r}\n'
            f'cap_vrai_deg = {cap_vrai!r}\nvitesse_noeuds = {vitesse!r}\nregime = "autopropulsion"\n'
            f'statut = "{statut}"\n{suite}\n')


def face_proche(zone, faces, lat, lon):
    """Face d'ouvrage la plus proche du point WGS84 et pied de la perpendiculaire (n, e) du point sur elle."""
    n, e = (float(v) for v in zone.plan.vers_plan(lat, lon))

    def pied(o):
        tn, te = o.b[0] - o.a[0], o.b[1] - o.a[1]
        f = min(1.0, max(0.0, ((n - o.a[0]) * tn + (e - o.a[1]) * te) / (tn * tn + te * te)))
        return o.a[0] + f * tn, o.a[1] + f * te

    face = min(faces, key=lambda o: math.dist((n, e), pied(o)))
    return face, pied(face)


def pose_au_large(face, pied, distance, ecart_cap=math.radians(4.0), longitudinal=0.0):
    """(n, e, cap grille) d'un navire posé `distance` m au large de son flanc (milieu à B/2 + distance de la face),
    cap de la face plus `ecart_cap`, décalé de `longitudinal` m le long de la face."""
    tn, te = face.b[0] - face.a[0], face.b[1] - face.a[1]
    lg = math.hypot(tn, te)
    tn, te = tn / lg, te / lg
    d = 0.5 * B + distance
    return (pied[0] + longitudinal * tn + d * face.normale[0], pied[1] + longitudinal * te + d * face.normale[1],
            math.atan2(te, tn) + ecart_cap)


def ecart(etat, face):
    """Écart (m) du flanc à la face : distance du milieu à la droite de la face moins B/2."""
    n, e = float(etat.eta[0]), float(etat.eta[1])
    return (n - face.a[0]) * face.normale[0] + (e - face.a[1]) * face.normale[1] - 0.5 * B


def milieu(face):
    return 0.5 * (face.a[0] + face.b[0]), 0.5 * (face.a[1] + face.b[1])


def atlantique(faces):
    """Plus long segment du Quai de l'Atlantique (Port 2000) : 191,5 m, 12,6 m sous le ZH au pied (face sûre)."""
    return max((o for o in faces if o.nom == "Quai de l'Atlantique"), key=lambda o: math.dist(o.a, o.b))


def charger(tmp_path, chemin_zone, *navires):
    return charger_exercice(fiche(tmp_path, "manche", *navires), zone=chemin_zone)


def cap_de(face):
    return math.atan2(face.b[1] - face.a[1], face.b[0] - face.a[0])


def cap_vrai(zone, n, e, cap_grille):
    """Cap vrai (rad) d'un cap grille au point (n, e) (γ de la zone, en degrés)."""
    return cap_grille + math.radians(float(zone.plan.convergence(*zone.plan.vers_wgs84(n, e))))


# --- Accostage ----------------------------------------------------------------------------------------------------------
def test_a_quai_colle_a_une_face_sure(tmp_path, manche):
    """Posé à 5 m au large, cap à 4° de celui de la face, 10 nœuds : collé (écart nul), cap de la face, arrêté."""
    chemin, zone, faces = manche
    face = atlantique(faces)
    n, e, cap = pose_au_large(face, milieu(face), 5.0)
    etat = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap, vitesse=10.0)).monde.etats["quai"]
    assert abs(ecart(etat, face)) < 1e-6
    assert abs(math.remainder(float(etat.eta[5]) - cap_de(face), 2.0 * math.pi)) < 1e-9
    assert float(etat.nu[0]) == 0.0 and etat.discrets["quai"] is True and etat.discrets["statut"] == "a_quai"
    # Écart nul au bit près : milieu = pied de la perpendiculaire + B/2 vers l'eau, exactement.
    from pytheas.serveur.physique.contact import IndexObstacles
    from pytheas.serveur.scenario.exercice import accoster

    resultat = accoster(zone.avec_maree(4.79), IndexObstacles(faces), lire_navire("ferry_eflexer"), n, e, cap, "essai")
    (an, ae), (bn, be) = face.a, face.b
    lg = math.hypot(bn - an, be - ae)
    tn, te = (bn - an) / lg, (be - ae) / lg
    s = (n - an) * tn + (e - ae) * te
    assert resultat[:2] == (an + s * tn + 0.5 * B * face.normale[0], ae + s * te + 0.5 * B * face.normale[1])


def test_a_quai_bord_donne_par_le_cap_pose(tmp_path, manche):
    """Cap posé à l'opposé : cap de la face plus 180°, le flanc de l'autre bord collé à la face."""
    chemin, zone, faces = manche
    face = atlantique(faces)
    n, e, cap = pose_au_large(face, milieu(face), 5.0, ecart_cap=math.radians(176.0))
    etat = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap)).monde.etats["quai"]
    assert abs(math.remainder(float(etat.eta[5]) - cap_de(face) - math.pi, 2.0 * math.pi)) < 1e-9
    assert abs(ecart(etat, face)) < 1e-6


# Tronçon de la face du quai 30000164 (164 de l'édition 3) où la grille du fond (mailles de 5 m) déborde le trait du
# quai : point posé (WGS84) et écart trouvé (mesuré au premier passage, 17/11/2026).
DEBORD_164 = (49.47938283077222, 0.13563769192347763, 1.45)


def test_a_quai_ecarte_au_plus_juste_ou_la_grille_deborde(tmp_path, manche):
    """Quai 30000164 : flanc sur la face à terre (grille) ; écarté au plus petit écart admis, au centimètre, sous B ; un
    pas plus près, le contrôle de position (tel qu'il est) refuse."""
    from pytheas.serveur.scenario.exercice import controler_position

    chemin, zone, faces = manche
    lat, lon, attendu = DEBORD_164
    face, _ = face_proche(zone, faces, lat, lon)
    n, e = (float(v) for v in zone.plan.vers_plan(lat, lon))
    exercice = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap_de(face)))
    etat = exercice.monde.etats["quai"]
    trouve = ecart(etat, face)
    assert 0.0 < trouve <= ECART_QUAI_MAX and trouve == pytest.approx(attendu, abs=0.006)
    nu = face.normale
    with pytest.raises(ErreurBibliotheque):
        controler_position(exercice.zone, lire_navire("ferry_eflexer")["dimensions"],
                           float(etat.eta[0]) - PAS_ECART_QUAI * nu[0], float(etat.eta[1]) - PAS_ECART_QUAI * nu[1],
                           float(etat.eta[5]), "essai")


def face_retenue(faces, etat):
    """Face contre laquelle le navire a été posé : parallèle à son cap, la plus proche de son flanc (écart ≥ 0)."""
    psi = float(etat.eta[5])
    paralleles = [o for o in faces if abs(math.sin(cap_de(o) - psi)) < 1e-9 and -1e-6 < ecart(etat, o) <= B]
    return min(paralleles, key=lambda o: ecart(etat, o))


# Quai des Amériques, ligne brisée : point posé (WGS84) où, flanc sur sa face, le contour pénètre un autre segment du
# même quai ; écart trouvé au premier passage (17/11/2026) : 1,15 m.
BRISEE_AMERIQUES = (49.47552334914461, 0.162920817415511, 1.15)


def test_a_quai_ligne_brisee_ecarte_pas_refuse(tmp_path, manche):
    """Quai des Amériques : flanc sur sa face, le contour pénètre un autre segment du même quai de plus de 1 mm ; écarté au
    plus petit écart (au centimètre, sous B) qui ne pénètre plus aucune face, au lieu d'être refusé."""
    from pytheas.serveur.physique.contact import contour_coque, penetration, points_plan

    chemin, zone, faces = manche
    lat, lon, attendu = BRISEE_AMERIQUES
    posee, _ = face_proche(zone, faces, lat, lon)
    n, e = (float(v) for v in zone.plan.vers_plan(lat, lon))
    etat = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap_de(posee))).monde.etats["quai"]
    face = face_retenue(faces, etat)
    assert face.nom == "Quai des Amériques" and 0.0 < ecart(etat, face) < B
    assert ecart(etat, face) == pytest.approx(attendu, abs=1e-6)
    contour = contour_coque(lire_navire("ferry_eflexer"))
    nu, psi = face.normale, float(etat.eta[5])

    def penetrations(recul):
        points = points_plan(contour, float(etat.eta[0]) - recul * nu[0], float(etat.eta[1]) - recul * nu[1], psi)
        return [penetration(points, o)[0] for o in faces if o is not face]

    assert max(penetrations(0.0)) <= 1e-3 < max(penetrations(ecart(etat, face)))          # flanc sur la face : pénètre
    # Un pas plus près : pénètre encore, ou refusé par le contrôle de position.
    if max(penetrations(PAS_ECART_QUAI)) <= 1e-3:
        from pytheas.serveur.scenario.exercice import controler_position
        with pytest.raises(ErreurBibliotheque):
            controler_position(zone.avec_maree(4.79), lire_navire("ferry_eflexer")["dimensions"],
                               float(etat.eta[0]) - PAS_ECART_QUAI * nu[0],
                               float(etat.eta[1]) - PAS_ECART_QUAI * nu[1], psi, "essai")


def test_a_quai_refuse_a_plus_d_une_largeur(tmp_path, manche):
    chemin, zone, faces = manche
    face = atlantique(faces)
    n, e, cap = pose_au_large(face, milieu(face), 2.0 * B)
    with pytest.raises(ErreurBibliotheque, match="aucune face de quai à moins d'une largeur"):
        charger(tmp_path, chemin, navire(zone, "quai", n, e, cap))


def test_a_quai_refuse_au_quai_174(tmp_path, manche):
    """Quai 30000174 (174 de l'édition 3) : la grille ne rend l'eau qu'au-delà de 5 m de la face (28,95 m
    mesurés sur l'édition 3) : refusé avec motif."""
    chemin, zone, faces = manche
    face, pied = face_proche(zone, faces, 49.464438, 0.120993)
    assert face.nom == "quai 30000174"
    n, e, cap = pose_au_large(face, pied, 5.0, longitudinal=18.0)
    with pytest.raises(ErreurBibliotheque, match="aucune position admise à moins de 5 m"):
        charger(tmp_path, chemin, navire(zone, "quai", n, e, cap))


# Points posés (WGS84) dont l'écart admis avant la décision du 17/11/2026 (au plus B) dépassait 5 m, relevés au balayage
# du 17/11/2026 (`trafic_a_quai_2.md`) : refusés depuis, avec l'écart maximal dans le motif.
DEBORDS_AU_DELA = ((49.480719, 0.106763, 27.22), (49.479299, 0.136316, 24.98))


@pytest.mark.parametrize("lat, lon, ancien", DEBORDS_AU_DELA)
def test_a_quai_refuse_au_dela_de_5_m(tmp_path, manche, lat, lon, ancien):
    chemin, zone, faces = manche
    face, _ = face_proche(zone, faces, lat, lon)
    n, e = (float(v) for v in zone.plan.vers_plan(lat, lon))
    assert ancien > ECART_QUAI_MAX
    with pytest.raises(ErreurBibliotheque, match="aucune position admise à moins de 5 m"):
        charger(tmp_path, chemin, navire(zone, "quai", n, e, cap_de(face)))


def test_a_quai_le_havre(tmp_path, manche):
    """Le Havre, quai 20000041 (41 de l'édition 3) : accosté, écart sous une largeur."""
    chemin, zone, faces = manche
    lat, lon = 49.48224273733288, 0.10691029009794306
    face, _ = face_proche(zone, faces, lat, lon)
    n, e = (float(v) for v in zone.plan.vers_plan(lat, lon))
    etat = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap_de(face))).monde.etats["quai"]
    assert face.nom == "quai 20000041" and 0.0 <= ecart(etat, face) <= ECART_QUAI_MAX
    assert etat.discrets["quai"] is True and float(etat.nu[0]) == 0.0


# --- À quai, puis appareillage -------------------------------------------------------------------------------------
def appareillage(zone, face):
    """Navire posé 5 m au large de `face`, route à heure de départ 60 s : premier point 150 m devant et 20 m plus au
    large, second 600 m devant et 60 m plus au large."""
    n, e, cap = pose_au_large(face, milieu(face), 5.0)
    points = []
    for devant, large in ((150.0, 20.0), (600.0, 60.0)):
        pn = n + devant * math.cos(cap_de(face)) + large * face.normale[0]
        pe = e + devant * math.sin(cap_de(face)) + large * face.normale[1]
        lat, lon = (float(v) for v in zone.plan.vers_wgs84(pn, pe))
        points.append(f"[[navires.route.points]]\nlat = {lat!r}\nlon = {lon!r}\n")
    return navire(zone, "quai", n, e, cap, suite="[navires.route]\nvitesse_noeuds = 6.0\ndepart_s = 60.0\n"
                  + "".join(points))


def test_a_quai_immobile_non_fige_dix_minutes(tmp_path, manche):
    """Dix minutes à quai, vent de 12 nœuds : position et cap au bit près, arrêté, jamais figé, toujours « a_quai » ;
    mouvements illustratifs gardés (roulis non nul)."""
    chemin, zone, faces = manche
    face = atlantique(faces)
    n, e, cap = pose_au_large(face, milieu(face), 5.0)
    monde = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap)).monde
    depart = monde.etats["quai"]
    roulis = 0.0
    for _ in range(DIX_MINUTES):
        monde.avancer()
        etat = monde.etats["quai"]
        assert "fige" not in etat.discrets
        roulis = max(roulis, abs(float(etat.eta[3])))
    assert [float(v) for v in etat.eta[[0, 1, 5]]] == [float(v) for v in depart.eta[[0, 1, 5]]]
    assert float(etat.nu[0]) == 0.0 and etat.discrets["statut"] == "a_quai" and etat.discrets["quai"] is True
    assert roulis > 0.0 and monde.statut_pnj("quai", etat) == "a_quai"


def test_a_quai_appareillage_a_60_s(tmp_path, manche):
    """Route à 60 s : arrêté et « a_quai » avant ; « route » au premier pas en erre (événement « statut ») ; `quai`
    gardé jusqu'au premier point, retiré à son passage ; jamais figé."""
    chemin, zone, faces = manche
    monde = charger(tmp_path, chemin, appareillage(zone, atlantique(faces))).monde
    while float(monde.etats["quai"].nu[0]) == 0.0:
        etat = monde.etats["quai"]
        assert etat.discrets["statut"] == "a_quai" and monde.heure < 60.0 + 0.1
        monde.avancer()
    etat = monde.etats["quai"]
    assert monde.heure >= 60.0 and etat.discrets["statut"] == "route" and etat.discrets["quai"] is True
    (statut,) = [ev for ev in monde.evenements if ev.get("quoi") == "statut"]
    assert statut["statut"] == "route" and statut["point"] == 0
    for _ in range(20000):
        monde.avancer()
        etat = monde.etats["quai"]
        assert "fige" not in etat.discrets
        if any(ev.get("quoi") == "point" for ev in monde.evenements):
            break
    assert "quai" not in etat.discrets and etat.discrets["statut"] == "route"
    for _ in range(500):
        monde.avancer()
        assert "fige" not in monde.etats["quai"].discrets


# --- Rejeu et sauvegarde -------------------------------------------------------------------------------------------
def test_a_quai_rejeu_au_bit_pres(tmp_path, manche):
    """Le même scénario chargé deux fois : accostage refait à l'identique, appareillage rejoué au bit près."""
    chemin, zone, faces = manche
    texte = appareillage(zone, atlantique(faces))
    mondes = [charger(tmp_path, chemin, texte, TRANSIT).monde for _ in range(2)]
    for monde in mondes:
        for _ in range(4500):
            monde.avancer()
    assert {nom: etat.empreinte() for nom, etat in mondes[0].etats.items()} == {
        nom: etat.empreinte() for nom, etat in mondes[1].etats.items()}
    assert mondes[0].etats["quai"].discrets["statut"] == "route"


def test_a_quai_sauvegarde_du_scenario_relue(tmp_path, manche, monkeypatch):
    """Scénario enregistré depuis la préparation (position posée gardée, arrondie à 10⁻⁹° par `scenario_toml`) puis
    rechargé : toujours collé à la même face au même cap (au bit près), déplacé de moins d'un millimètre le long d'elle
    (l'arrondi de la position posée) ; le scénario enregistré, chargé deux fois, donne le même état au bit près."""
    import pytheas.commun.zone as module_zone
    from pytheas.serveur.salle import ecrire_scenario, preparation_depuis_scenario

    chemin, zone, faces = manche
    fichier = fiche(tmp_path, "manche", appareillage(zone, atlantique(faces)))
    vrai = module_zone.charger_zone
    monkeypatch.setattr(module_zone, "charger_zone", lambda nom: vrai(chemin) if nom == "manche" else vrai(nom))
    enregistre = tmp_path / "enregistre.toml"
    ecrire_scenario(preparation_depuis_scenario(fichier), enregistre)
    face = atlantique(faces)
    avant, apres, encore = (charger_exercice(f, zone=chemin).monde.etats["quai"]
                            for f in (fichier, enregistre, enregistre))
    assert apres.empreinte() == encore.empreinte()
    assert float(apres.eta[5]) == float(avant.eta[5]) and abs(ecart(apres, face)) < 1e-6
    assert math.dist(apres.eta[:2], avant.eta[:2]) < 1e-3 and apres.discrets["quai"] is True


def test_a_quai_ajoute_en_direct_journalise_et_rejoue_au_bit_pres(tmp_path, manche):
    """Ajouté en direct (collé), puis route donnée : un second monde rejoué des journaux finit au bit près."""
    chemin, zone, faces = manche
    fichier = fiche(tmp_path, "manche", TRANSIT)
    joue = charger_exercice(fichier, zone=chemin)
    monde = joue.monde
    for _ in range(5):
        monde.avancer()
    face = atlantique(faces)
    n, e, cap = pose_au_large(face, milieu(face), 5.0)
    depot, navire_ex = preparer_pnj(joue, {"nom": "quai", "modele": "ferry_eflexer", "titre": "quai", "n": n, "e": e,
                                           "cap": cap_vrai(zone, n, e, cap), "vitesse": 3.0, "livree": "",
                                           "route": None, "statut": "a_quai"})
    assert depot.description["etat"]["discrets"]["quai"] is True and float(depot.etat.nu[0]) == 0.0
    monde.ajouter_en_direct(depot)
    joue.navires[depot.nom] = navire_ex
    for _ in range(100):
        monde.avancer()
    pn, pe = n + 300.0 * math.cos(cap_de(face)), e + 300.0 * math.sin(cap_de(face))
    monde.regler_route("quai", {"points": [{"n": pn, "e": pe, "vitesse": None, "attente": 0.0, "rayon": None,
                                            "barre": None}], "vitesse": 2.0, "depart": None, "fin": "stopper"})
    for _ in range(1500):
        monde.avancer()
    assert monde.etats["quai"].discrets["statut"] == "route"

    rejeu = charger_exercice(fichier, zone=chemin)
    autre = rejeu.monde
    while autre.numero_pas < monde.numero_pas:
        for pas, action, description in monde.journal_pnj:
            if pas == autre.numero_pas and action == "ajouter":
                depot, navire_ex = pnj_depuis_journal(rejeu, description)
                autre.ajouter_en_direct(depot)
                rejeu.navires[depot.nom] = navire_ex
        for pas, nom, route_journal in monde.journal_routes:
            if pas == autre.numero_pas:
                autre.regler_route(nom, route_journal)
        autre.avancer()
    assert {nom: etat.empreinte() for nom, etat in autre.etats.items()} == {
        nom: etat.empreinte() for nom, etat in monde.etats.items()}


def test_navire_qui_n_est_pas_a_quai_inchange_au_bit_pres(tmp_path, manche):
    """Navire de trafic en route (statut, point qui change le statut) : même empreinte qu'avant l'étape 2."""
    chemin, _, _ = manche
    monde = charger_exercice(fiche(tmp_path, "manche", TRANSIT), zone=chemin).monde
    for _ in range(3000):
        monde.avancer()
    assert monde.etats["transit"].empreinte() == EMPREINTE_TRANSIT


# --- Déplacement par l'instructeur (étape 3) -----------------------------------------------------------------------------
def salle_de(exercice):
    from pytheas.serveur.salle import Salle

    return Salle.depuis_exercice(exercice, None)


def test_deplacer_a_quai_recolle_ou_refuse_sinon_inchange(tmp_path, manche):
    """Déplacé le long du quai (5 m au large, 10 nœuds demandés) : recollé, vitesse nulle ; à deux largeurs : refusé avec
    motif, navire inchangé ; un navire qui n'est pas à quai : déplacé tel quel (position, cap et vitesse demandés)."""
    from pytheas.serveur.salle import ErreurPreparation

    chemin, zone, faces = manche
    face = atlantique(faces)
    n, e, cap = pose_au_large(face, milieu(face), 5.0)
    exercice = charger(tmp_path, chemin, navire(zone, "quai", n, e, cap), TRANSIT)
    salle, monde = salle_de(exercice), exercice.monde
    monde.avancer()
    n2, e2, cap2 = pose_au_large(face, milieu(face), 5.0, longitudinal=20.0)
    salle.deplacer("quai", n2, e2, cap_vrai(zone, n2, e2, cap2), 10.0 * NOEUD)
    monde.avancer()
    etat = monde.etats["quai"]
    # Position journalisée (celle que le rejeu relit) : exactement l'état, et identique d'un pas à l'autre (u = 0).
    (_, _, jn, je, jcap, jv) = monde.journal_deplacements[-1]
    assert (float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])) == (jn, je, jcap) and jv == 0.0
    monde.avancer()
    assert [float(v) for v in monde.etats["quai"].eta[[0, 1, 5]]] == [jn, je, jcap]
    # Le quai de l'Atlantique compte quatre segments de 191,5 m de caps très voisins (écarts de 6 à 33 µrad) : la face
    # retenue est celle du cap rendu, collée exactement (pas le « plus long segment » de `atlantique`).
    retenue = face_retenue(faces, etat)
    assert retenue.nom == "Quai de l'Atlantique" and abs(ecart(etat, retenue)) < 1e-9
    assert float(etat.nu[0]) == 0.0 and etat.discrets["quai"] is True
    assert math.dist(etat.eta[:2], milieu(face)) > 15.0
    avant = monde.etats["quai"].empreinte()
    n3, e3, cap3 = pose_au_large(face, milieu(face), 2.0 * B)
    with pytest.raises(ErreurPreparation, match="aucune face de quai à moins d'une largeur"):
        salle.deplacer("quai", n3, e3, cap_vrai(zone, n3, e3, cap3), 0.0)
    assert monde.etats["quai"].empreinte() == avant and not monde._deplacements_en_attente
    monde.avancer()
    assert [float(v) for v in monde.etats["quai"].eta[[0, 1, 5]]] == [jn, je, jcap]
    tn, te = (float(v) for v in zone.plan.vers_plan(49.4650, 0.1050))
    salle.deplacer("transit", tn, te, 1.0, 3.0)
    monde.avancer()
    transit = monde.etats["transit"]
    assert math.dist(transit.eta[:2], (tn, te)) < 5.0 and float(transit.nu[0]) > 2.0


def test_deplacer_a_quai_journalise_et_rejoue_au_bit_pres(tmp_path, manche):
    """Déplacement journalisé (position collée), rejoué sur un second monde depuis `journal_deplacements` : états
    identiques au bit près."""
    chemin, zone, faces = manche
    face = atlantique(faces)
    fichier = fiche(tmp_path, "manche", navire(zone, "quai", *pose_au_large(face, milieu(face), 5.0)))
    joue = charger_exercice(fichier, zone=chemin)
    salle, monde = salle_de(joue), joue.monde
    for _ in range(5):
        monde.avancer()
    n2, e2, cap2 = pose_au_large(face, milieu(face), 5.0, longitudinal=-30.0)
    salle.deplacer("quai", n2, e2, cap_vrai(zone, n2, e2, cap2), 3.0)
    for _ in range(200):
        monde.avancer()
    assert len(monde.journal_deplacements) == 1
    autre = charger_exercice(fichier, zone=chemin).monde
    while autre.numero_pas < monde.numero_pas:
        for pas, nom, *valeurs in monde.journal_deplacements:
            if pas == autre.numero_pas:
                autre.deplacer(nom, *valeurs)
        autre.avancer()
    assert monde.etats["quai"].empreinte() == autre.etats["quai"].empreinte()


# --- Fond au pied des faces de quai (§ 5.8, décision B d'ETDEL du 27/11/2026) -------------------------------------------
# Poses de l'étude `quai_appareillage_etude.md` (relevé trafic_controle, D) : (modèle, n, e, cap grille en degrés), mêmes
# faces sur les zones de l'édition 3 et sur `manche` ; avance (m) de la première dent de l'isoligne PM95 relevée au
# repos, flanc côté quai à écart 0 (même étude, § 1 et § 4).
COPIE_MONDE = Path(__file__).resolve().parents[2] / "monde"
POSES = {"joannes_couvert": ("conteneurs_blandine_delmas", 470695.8, 606047.1, 280.0),
         "quai_41": ("ferry_eflexer", 471248.7, 604548.7, 84.0)}
DENTS = {("port_2000", "joannes_couvert"): 27.5, ("le_havre", "quai_41"): 6.5,
         ("manche", "joannes_couvert"): 27.2, ("manche", "quai_41"): 6.8}


def exercice_pose(tmp_path, zone_nom, pose, route=(), vitesse_route=3.0, joue=False, environnement="vent_noeuds = 0.0"):
    """Exercice sur la zone de la copie (`monde/<zone_nom>`) : navire « quai » (trafic à quai, ou joué) posé à `pose` ;
    route [(avance, large)] depuis la pose collée, parallèle à la face. Rend (exercice, face retenue)."""
    chemin = COPIE_MONDE / zone_nom / "monde.json"
    if not chemin.is_file():
        pytest.skip(f"zone {zone_nom} absente ({chemin})")
    modele, n0, e0, capg = POSES[pose]
    zone = charger_zone(chemin)

    def charger_texte(n, e, cap_grille, points, joue=False):
        suite = f"[navires.route]\nvitesse_noeuds = {vitesse_route}\n" if points else ""
        for pn, pe in points:
            lat, lon = (float(v) for v in zone.plan.vers_wgs84(pn, pe))
            suite += f"[[navires.route.points]]\nlat = {lat!r}\nlon = {lon!r}\n"
        texte = navire(zone, "quai", n, e, cap_grille, vitesse=4.0 if joue else 0.0, modele=modele, suite=suite)
        if joue:
            texte = texte.replace("joue = false", "joue = true").replace('statut = "a_quai"\n', "")
        return charger_exercice(fiche(tmp_path, zone_nom, texte, environnement=environnement), zone=chemin)

    ex = charger_texte(n0, e0, math.radians(capg), ())
    etat = ex.monde.etats["quai"]
    n, e, psi = (float(etat.eta[i]) for i in (0, 1, 5))
    largeur = float(lire_navire(modele)["dimensions"]["B"])
    faces = [o for o in ex.monde.environnement.obstacles.proches(n, e, 400.0) if o.genre == OUVRAGE]
    distance = lambda o: (n - o.a[0]) * o.normale[0] + (e - o.a[1]) * o.normale[1] - 0.5 * largeur
    face = min((o for o in faces if abs(math.sin(cap_de(o) - psi)) < 1e-9 and -1e-3 < distance(o) <= largeur),
               key=distance)
    if joue or route:
        points = [(n + a * math.cos(psi) + l * face.normale[0], e + a * math.sin(psi) + l * face.normale[1])
                  for a, l in route]
        decale = 0.01 if joue else 0.0           # joué : posé 1 cm au large (contact au départ refusé à 0 m)
        ex = charger_texte(n + decale * face.normale[0], e + decale * face.normale[1], psi, points, joue)
    return ex, face


def glisse(etat, avance, large=0.0, normale=(0.0, 0.0), quai=True):
    """État au repos glissé de `avance` m sur son cap et de `large` m selon la normale ; sans `quai` : navire joué."""
    from pytheas.commun.types import EtatNavire

    psi = float(etat.eta[5])
    eta = etat.eta.copy()
    eta[0] += avance * math.cos(psi) + large * normale[0]
    eta[1] += avance * math.sin(psi) + large * normale[1]
    discrets = dict(etat.discrets) if quai else {}
    return EtatNavire(eta, etat.nu * 0.0, etat.actionneurs, discrets, etat.aleas)


def figeants(monde, etat):
    env, _ = monde.environnement("quai", etat, monde.numero_pas, monde.reglages_environnement)
    return monde.contacts.releves({"quai": etat}, {"quai": env})[2]["quai"]


@pytest.mark.parametrize("zone_nom, pose", sorted(DENTS))
def test_pied_de_quai_au_repos_sur_la_dent(tmp_path, zone_nom, pose):
    """Glissé au repos jusqu'à la première dent, avec et sans `quai` : pas d'échouage ; témoin, flanc 6 m derrière la face
    (au-delà d'un pas de 5 m) : « echouage »."""
    ex, face = exercice_pose(tmp_path, zone_nom, pose)
    monde, depart = ex.monde, ex.monde.etats["quai"]
    for quai in (True, False):
        assert "echouage" not in figeants(monde, glisse(depart, DENTS[zone_nom, pose], quai=quai))
    assert "echouage" in figeants(monde, glisse(depart, 0.0, -6.0, face.normale))


@pytest.mark.parametrize("zone_nom, pose", sorted(DENTS))
def test_pied_de_quai_appareillage_parallele_non_fige(tmp_path, zone_nom, pose):
    """Trafic à quai, route parallèle à la face depuis la pose collée, 3 nœuds : jamais figé sur 115 m (dents franchies)."""
    ex, _ = exercice_pose(tmp_path, zone_nom, pose, route=((400.0, 0.0), (1000.0, 0.0)))
    monde, depart = ex.monde, ex.monde.etats["quai"]
    avance = 0.0
    while avance < 115.0:
        monde.avancer()
        etat = monde.etats["quai"]
        assert "fige" not in etat.discrets, etat.discrets.get("fige")
        avance = math.dist(etat.eta[:2], depart.eta[:2])


@pytest.mark.parametrize("zone_nom, pose, environnement", [
    ("port_2000", "joannes_couvert", "maree_m = 1.0"), ("port_2000", "joannes_couvert", "maree_m = 6.0"),
    ("le_havre", "quai_41", "maree_m = 1.0"), ("le_havre", "quai_41", "maree_m = 6.0"),
    ("manche", "quai_41", "maree_pm_h = 3.0"), ("manche", "quai_41", "maree_pm_h = -3.0"),
    ("manche", "joannes_couvert", "maree_pm_h = 3.0"), ("manche", "joannes_couvert", "maree_pm_h = -3.0")])
def test_pied_de_quai_navire_joue_le_long_du_quai(tmp_path, zone_nom, pose, environnement):
    """Navire joué (RK4), posé 1 cm au large de la pose collée du trafic, lancé à 4 nœuds le long du quai sans barre ;
    marée basse et haute (zones à marée fixe), montante et descendante (manche : PM de Brest, port par défaut, dans 3 h
    = marée descendante au quai, il y a 3 h = montante ; relevé de `surelevation`) : ni figé ni échoué sur 30 m (figé à
    6,4 m au quai 41 avant le correctif)."""
    ex, _ = exercice_pose(tmp_path, zone_nom, pose, joue=True, environnement=environnement + "\nvent_noeuds = 0.0")
    monde = ex.monde
    depart = monde.etats["quai"]
    assert float(depart.nu[0]) > 0.0
    avance = 0.0
    while avance < 30.0 and monde.numero_pas < 20000:
        monde.avancer()
        etat = monde.etats["quai"]
        assert "fige" not in etat.discrets, etat.discrets.get("fige")
        avance = math.dist(etat.eta[:2], depart.eta[:2])
    assert avance >= 30.0


def test_pied_de_quai_appareillage_rejoue_au_bit_pres(tmp_path):
    """Appareillage parallèle du quai 41 (`manche`, dent franchie à 6,8 m) chargé deux fois : états identiques au bit
    près après 3000 pas."""
    mondes = [exercice_pose(tmp_path, "manche", "quai_41", route=((400.0, 0.0), (1000.0, 0.0)))[0].monde
              for _ in range(2)]
    for monde in mondes:
        for _ in range(3000):
            monde.avancer()
    assert mondes[0].etats["quai"].empreinte() == mondes[1].etats["quai"].empreinte()
    assert "fige" not in mondes[0].etats["quai"].discrets
