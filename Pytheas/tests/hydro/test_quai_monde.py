# ETDEL © 2026 — tests : fond au pied des quais et faces de quai d'une zone du monde (étude du 15/11/2026)
"""Écrits d'après `.claude/taches/quai_fond_et_faces.md` et l'étude `echouage_quai.md` (décision d'ETDEL du 15/11/2026),
docs/10_physique.md § 5.8 (fond) et § 5.10 (contacts). Étape 1 : sur une zone du monde, une maille au-dessus de la
PM95 ne relève pas le fond de l'eau voisine (mur vertical) ; plage, talus et « à terre » inchangés. Étape 2 : faces
de quai tirées des SLCONS de quai des cellules S-57, ouvrage nu (figé au-delà de 0,05 m/s de vitesse normale).
Données réelles (zone `manche` de `monde\\`, session d'ETDEL) : essais sautés si elles manquent."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
import pytest

from pytheas.commun.bathymetrie import BathymetrieGrille
from pytheas.commun.types import EnvironnementLocal, EtatNavire
from pytheas.serveur.contacts import ControleurContacts, GeometrieNavire
from pytheas.serveur.environnement.uniforme import points_carene
from pytheas.serveur.physique.petits_fonds import coefficient_bloc, grandeurs_fond

from .conftest import fiche

NOM = "ferry_eflexer"
LPP, B, D = (fiche(NOM)["dimensions"][c] for c in ("Lpp", "B", "d"))
ZH, PM95 = -4.79, 3.15              # niveaux de Port 2000 (monde.json : zh, pm95 au-dessus du niveau moyen)
COTE_TERRE = ZH - PM95              # cote au ZH (positive vers le bas) au-dessus de laquelle c'est la terre
MAREE = 4.79                        # mi-marée : niveau moyen, marée du scénario d'ETDEL
MAREE_PM95 = PM95 - ZH
PAS = 5.0
QUAI, FOND = 5.05, -19.89           # altitudes NM de la maille de quai et de sa voisine en eau (étude, Port 2000)
RACINE = Path(__file__).resolve().parents[2]
SESSION = Path(r"D:\CLAUDE_CODE\_SIMU\Pytheas\enregistrements\sessions\2026-11-15_180755_port_2000_eflexer_maquette")


def grille(altitudes: np.ndarray, terre: bool = True) -> BathymetrieGrille:
    """Grille du monde (coin sud-ouest en (0, 0), pas de 5 m) ; `terre` : avec la cote de la PM95 (zone du monde)."""
    lignes, colonnes = altitudes.shape
    return BathymetrieGrille.depuis_monde(altitudes, 0.0, 0.0, PAS, ZH, n_min=0.0, n_max=lignes * PAS, e_min=0.0,
                                          e_max=colonnes * PAS, pas_grille_message=PAS, isobathes=(),
                                          **({"cote_terre": COTE_TERRE} if terre else {}))


def quai_vertical(lignes: int = 60, colonnes: int = 40, colonne_quai: int = 20) -> np.ndarray:
    """Quai rectiligne au Nord grille : mailles de quai à l'Est de `colonne_quai`, eau à l'Ouest."""
    altitudes = np.full((lignes, colonnes), FOND, dtype=np.float32)
    altitudes[:, colonne_quai:] = QUAI
    return altitudes


def isoligne_pm95(colonne_quai: int = 20) -> float:
    """Abscisse Est de l'isoligne PM95 de l'interpolation bilinéaire entre la maille d'eau et la maille de quai."""
    return (colonne_quai + 0.5) * PAS - PAS * (QUAI - PM95) / (QUAI - FOND)


def examen_fond(bathy: BathymetrieGrille, n: float, e: float, psi: float, maree: float = MAREE):
    """(hauteurs aux cinq points de carène, détail du figeage ou None) d'un E-Flexer immobile au milieu (n, e)."""
    hauteurs = np.maximum(bathy.cotes(*points_carene(n, e, psi, LPP, B)) + maree, 0.0)
    etat = EtatNavire.repos()
    etat.eta[[0, 1, 5]] = n, e, psi
    controleur = ControleurContacts({"A": GeometrieNavire.depuis_navire(fiche(NOM))})
    nouveaux, _ = controleur.examiner(1, {"A": etat}, {"A": EnvironnementLocal(hauteurs_eau=hauteurs)})
    return hauteurs, (nouveaux["A"].discrets.get("fige") if "A" in nouveaux else None)


# --- Étape 1 : fond au pied d'un quai vertical ------------------------------------------------------------------------
@pytest.mark.parametrize("distance", (0.5, 1.0, 2.1))
def test_quai_vertical_pas_d_echouage_le_long_du_mur(distance):
    """Cap au Nord, flanc tribord à `distance` m de l'isoligne PM95 : 19,89 m d'eau sous le flanc, pas d'échouage."""
    e = isoligne_pm95() - distance - 0.5 * B
    hauteurs, fige = examen_fond(grille(quai_vertical()), 150.0, e, 0.0)
    assert fige is None
    assert hauteurs == pytest.approx(np.full(5, -FOND), abs=1e-5)


def test_quai_vertical_sans_correction_la_rampe_echouait():
    """Référence : sans la cote de la PM95 (rampe sur une maille), à 1 m de l'isoligne, le flanc lit moins que le tirant d'eau."""
    e = isoligne_pm95() - 1.0 - 0.5 * B
    hauteurs, fige = examen_fond(grille(quai_vertical(), terre=False), 150.0, e, 0.0)
    assert hauteurs.min() < D and fige is not None and fige["cause"] == "echouage"


def test_derriere_l_isoligne_fige_fond_nul():
    """Flanc tribord 0,2 m derrière l'isoligne PM95 : à terre, hauteur d'eau nulle, figé pour échouage."""
    e = isoligne_pm95() + 0.2 - 0.5 * B
    hauteurs, fige = examen_fond(grille(quai_vertical()), 150.0, e, 0.0)
    assert hauteurs.min() == 0.0
    assert fige is not None and fige["cause"] == "echouage" and fige["objet"] == "fond de 0.0 m"


@pytest.mark.parametrize("pente", (1.0 / 50.0, 1.0 / 5.0))
def test_plage_inchangee(pente):
    """Plage (altitude croissant vers l'Est) : hauteurs d'eau à mi-marée identiques au bit près, et lieu de
    l'échouage (premier point où la hauteur sous le flanc passe sous le tirant d'eau) identique à mi-marée et à la PM95,
    avec et sans la cote de la PM95."""
    colonnes = int(math.ceil((QUAI - FOND) / (pente * PAS))) + 20
    e_noeuds = (np.arange(colonnes) + 0.5) * PAS
    altitudes = np.tile((FOND + pente * (e_noeuds - 10.0 * PAS)).astype(np.float32), (8, 1))
    avec, sans = grille(altitudes), grille(altitudes, terre=False)
    e = np.arange(0.0, colonnes * PAS, 0.01)
    n = np.full(e.shape, 20.0)
    for maree in (MAREE, MAREE_PM95):
        h_avec = np.maximum(avec.cotes(n, e) + maree, 0.0)
        h_sans = np.maximum(sans.cotes(n, e) + maree, 0.0)
        if maree == MAREE:
            assert np.array_equal(h_avec, h_sans)
        assert np.argmax(h_avec < D) == np.argmax(h_sans < D) > 0


def _grille_rugueuse(graine: int = 7) -> np.ndarray:
    """Fonds irréguliers de −25 m à +8 m (eau, estran, terre), pour les propriétés générales."""
    return np.random.default_rng(graine).uniform(-25.0, 8.0, (40, 40)).astype(np.float32)


def test_fond_jamais_moins_profond_et_a_terre_inchange():
    """100 000 points : cote corrigée ≥ cote brute ; « à terre » (cote < PM95) identique."""
    alt = _grille_rugueuse()
    avec, sans = grille(alt), grille(alt, terre=False)
    rng = np.random.default_rng(3)
    n, e = rng.uniform(0.0, 200.0, 100_000), rng.uniform(0.0, 200.0, 100_000)
    c_avec, c_sans = avec.cotes(n, e), sans.cotes(n, e)
    assert np.all(c_avec >= c_sans)
    assert np.array_equal(c_avec < COTE_TERRE, c_sans < COTE_TERRE)
    assert np.mean(c_avec != c_sans) > 0.0          # la correction joue bien sur une grille mêlée


def test_diffusion_des_tableaux_comme_le_radar():
    """Axes (k, 1) et (1, m) combinés par diffusion (appel du radar) : mêmes valeurs que point par point."""
    bathy = grille(_grille_rugueuse())
    axe_n, axe_e = np.linspace(1.0, 190.0, 37), np.linspace(2.0, 195.0, 41)
    N, E = np.meshgrid(axe_n, axe_e, indexing="ij")
    assert np.array_equal(bathy.cotes(axe_n[:, None], axe_e[None, :]), bathy.cotes(N, E))


def test_transect_en_eau_continu_saut_a_la_seule_limite_de_la_terre():
    """Quai à angle (terre au Nord-Est), fond en eau de l'étude : transects au pas de 1 cm dans toutes les directions ;
    hauteur d'eau continue en eau (moins de 1 mm sur 1 cm), saut seulement entre un point à terre et un point en eau."""
    alt = np.full((60, 40), FOND, dtype=np.float32)
    alt[30:, 20:] = QUAI                     # terre au Nord-Est du coin (n = 152,5 ; e = 102,5)
    bathy = grille(alt)
    s = np.arange(-2000, 2001) * 0.01
    sauts_terre = 0
    for angle in np.radians(np.arange(0.0, 360.0, 7.5)):
        n, e = 150.0 + s * math.cos(angle), 100.0 + s * math.sin(angle)
        cotes = bathy.cotes(n, e)
        h = np.maximum(cotes + MAREE, 0.0)
        eau = cotes >= COTE_TERRE
        sauts = np.abs(np.diff(h))
        assert np.all(sauts[eau[1:] & eau[:-1]] < 1e-3)
        sauts_terre += int(np.count_nonzero(sauts[eau[1:] != eau[:-1]] > 1e-3))
    assert sauts_terre > 0


def _zone(nom: str):
    if not (RACINE / "monde" / nom / "monde.json").is_file():
        pytest.skip(f"zone {nom} absente de monde\\")
    from pytheas.commun.zone import charger_zone
    return charger_zone(nom)


@pytest.mark.parametrize("nom", ["manche"])
def test_zone_du_monde_fond_jamais_moins_profond_a_terre_inchange(nom):
    """Données réelles, 100 000 points de l'emprise du Havre et de Port 2000 (n 470 000 à 473 000, e 600 000 à 606 000 :
    la carte du monde `manche` n'a pas le niveau de 25 m, donc au large la cote physique diffère de la carte) : cote
    physique ≥ cote de la carte (brute) ; `Zone.a_terre` identique au critère d'avant (cote brute au-dessus de la PM95)."""
    zone = _zone(nom)
    bathy = zone.bathymetrie
    rng = np.random.default_rng(11)
    n = rng.uniform(470_000.0, 473_000.0, 100_000)
    e = rng.uniform(600_000.0, 606_000.0, 100_000)
    physique, brute = bathy.cotes(n, e), bathy.cotes_carte(n, e)
    assert np.all(physique >= brute)
    assert [zone.a_terre(a, b) for a, b in zip(n.tolist(), e.tolist())] == (brute < zone.cote_terre).tolist()


def test_etat_d_etdel_au_pas_76933_hauteur_sous_quille_d_au_moins_13_m():
    """Session d'ETDEL (Port 2000, 15/11/2026, figée au pas 76 933 « fond de 6.4 m ») : à la même position et au même
    cap, la hauteur sous quille est d'au moins 13 m (19,89 m d'eau, tirant d'eau 6,4 m)."""
    if not (SESSION / "trace_etats.csv").is_file():
        pytest.skip("session d'ETDEL absente")
    zone = _zone("manche")
    figeage = [json.loads(l) for l in (SESSION / "anomalies.jsonl").read_text(encoding="utf-8").splitlines()
               if '"figeage"' in l][0]
    assert figeage["pas"] == 76933
    with open(SESSION / "trace_etats.csv", encoding="utf-8") as fichier:
        derniere = list(csv.DictReader(fichier))[-1]          # navire figé : position et cap du pas 76 933
    n, e = float(derniere["n_m"]), float(derniere["e_m"])
    assert (n, e) == (figeage["n"], figeage["e"])
    gamma = zone.plan.convergence(float(derniere["lat_deg"]), float(derniere["lon_deg"]))
    psi = math.radians(float(derniere["cap_vrai_deg"]) - gamma)
    hauteurs = zone.avec_maree(MAREE).hauteurs_eau(*points_carene(n, e, psi, LPP, B))
    fond = grandeurs_fond(hauteurs, figeage["vitesse_normale"], 0.0, D, coefficient_bloc(fiche(NOM)))
    assert fond["hsq"] >= 13.0


# --- Étape 2 : faces de quai ------------------------------------------------------------------------------------------
E_FACE = isoligne_pm95() - 2.45      # trait du quai 2,45 m devant l'isoligne PM95 (médiane mesurée à Port 2000)


def zone_quai_synthetique(e_face: float = E_FACE):
    """Zone du monde réduite : quai vertical synthétique et sa face (polyligne au Nord grille, à `e_face`)."""
    from types import SimpleNamespace

    from pytheas.commun.zone import Ouvrage

    bathy = grille(quai_vertical())
    face = Ouvrage("quai", "quai", np.array([[20.0, e_face], [150.0, e_face], [280.0, e_face]]), 0.0)
    return SimpleNamespace(ouvrages=(face,), balises=(), bathymetrie=bathy, cote_terre=COTE_TERRE,
                           a_terre=lambda n, e: bathy.cote(n, e) < COTE_TERRE)


def faces_synthetiques():
    from pytheas.serveur.physique.contact import obstacles_zone
    journal = []
    faces = obstacles_zone(zone_quai_synthetique(), journal.append)
    assert journal == []
    return faces


def test_face_devant_l_isoligne_cote_terre_par_la_polyligne():
    """Le trait est devant l'isoligne : le test à ±0,25 m échoue, la polyligne décide ; normale vers l'Ouest (l'eau)."""
    faces = faces_synthetiques()
    assert len(faces) == 2
    assert all(f.normale == pytest.approx((0.0, -1.0)) for f in faces)


def le_long_de_la_face(ecrasement: float, v: float) -> EtatNavire:
    """E-Flexer cap au Nord, flanc tribord enfoncé de `ecrasement` m dans la face, vitesse v vers elle."""
    etat = EtatNavire.repos()
    etat.eta[[0, 1]] = 150.0, E_FACE - 0.5 * B + ecrasement
    etat.nu[1] = v
    return etat


@pytest.mark.parametrize("v, attendu", ((0.02, None), (0.30, None), (0.50, "ouvrage")))
def test_poussee_lente_simulee_arrivee_rapide_figee(v, attendu):
    """Quai nu (§ 5.10) : à 0,02 m/s de vitesse normale le contact est simulé ; à 0,30 m/s aussi ; à 0,50 m/s le navire est figé
    pour « ouvrage » ; le fond au pied du quai (19,89 m) ne fige pas."""
    etat = le_long_de_la_face(0.01, v)
    hauteurs = np.maximum(grille(quai_vertical()).cotes(*points_carene(150.0, etat.eta[1], 0.0, LPP, B)) + MAREE, 0.0)
    controleur = ControleurContacts({"A": GeometrieNavire.depuis_navire(fiche(NOM))})
    nouveaux, _ = controleur.examiner(1, {"A": etat}, {"A": EnvironnementLocal(obstacles=faces_synthetiques(),
                                                                                hauteurs_eau=hauteurs)})
    fige = nouveaux["A"].discrets.get("fige") if "A" in nouveaux else None
    assert (fige or {}).get("cause") == attendu


@pytest.mark.parametrize("v", (0.02, 0.04))
def test_le_navire_ne_traverse_pas_la_face(v):
    """Embardée seule, masse du navire (sans masse ajoutée : le cas le plus dur), RK4 au pas de 20 ms pendant 30 s,
    réaction du module contacts : la face repousse le navire, l'écrasement reste de l'ordre du centimètre."""
    from pytheas.serveur.physique.contact import creer

    module, faces = creer(fiche(NOM)), faces_synthetiques()
    masse = module.masse
    env = EnvironnementLocal(obstacles=faces)

    def acceleration(e: float, vitesse: float) -> float:
        etat = EtatNavire.repos()
        etat.eta[[0, 1]] = 150.0, e
        etat.nu[1] = vitesse
        return module.efforts(etat, env, None, {}).Y / masse

    e, vitesse, dt = E_FACE - 0.5 * B, v, 0.02
    ecrasement_max = 0.0
    for _ in range(1500):
        k1 = (vitesse, acceleration(e, vitesse))
        k2 = (vitesse + 0.5 * dt * k1[1], acceleration(e + 0.5 * dt * k1[0], vitesse + 0.5 * dt * k1[1]))
        k3 = (vitesse + 0.5 * dt * k2[1], acceleration(e + 0.5 * dt * k2[0], vitesse + 0.5 * dt * k2[1]))
        k4 = (vitesse + dt * k3[1], acceleration(e + dt * k3[0], vitesse + dt * k3[1]))
        e += dt / 6.0 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
        vitesse += dt / 6.0 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        ecrasement_max = max(ecrasement_max, e + 0.5 * B - E_FACE)
    assert 0.0 < ecrasement_max < 0.05 and vitesse < 0.0


ATTENDU = {"manche": (34, 16360.8)}     # SLCONS CATSLC 6 des cellules les plus fines ; mesure sur le monde manche (f276c028a1fe)
# Avant : 32 quais, 15 144,3 m (1c1ef0a3d43e, éd. 4). Les 2 quais en plus sont les deux « Quai de l'Europe » (310,5 et 905,9 m)
# du maître neuf havre_bassins (bassins à flot du Havre, monde f276c028a1fe) ; les 32 autres (le_havre, port_2000) sont inchangés.
# Boîte du Havre et de Port 2000 (Lambert Manche) : les quais du monde y sont tous (n 468 393 à 472 251, e 603 330 à 609 594) ;
# les tuiles ajoutées plus tard ailleurs ne changent pas la mesure. Élargie de e 606 000 à 610 000 et n 470 000 à 468 000.
BOITE = (468_000.0, 473_000.0, 600_000.0, 610_000.0)      # n_min, n_max, e_min, e_max


def _dans_boite(points) -> bool:
    n, e = np.asarray(points, dtype=float).T
    return bool(np.all((n >= BOITE[0]) & (n <= BOITE[1]) & (e >= BOITE[2]) & (e <= BOITE[3])))


@pytest.mark.parametrize("nom", ["manche"])
def test_zone_du_monde_faces_de_quai(nom):
    """Zone réelle : faces de quai tirées des cellules (sans doublon entre cellules), aucune écartée, côté terre de
    chaque face vérifié : jamais de terre devant et d'eau derrière à un pas de grille du milieu de la face."""
    from pytheas.serveur.physique.contact import OUVRAGE, obstacles_zone

    zone = _zone(nom)
    nombre, longueur = ATTENDU[nom]
    ouvrages = [o for o in zone.ouvrages if _dans_boite(o.points)]
    assert len(ouvrages) == nombre and {o.genre for o in ouvrages} == {"quai"}
    total = sum(float(np.hypot(*np.diff(o.points, axis=0).T).sum()) for o in ouvrages)
    assert total == pytest.approx(longueur, abs=1.0)
    journal = []
    noms = {o.nom for o in ouvrages}    # faces des ouvrages retenus : un quai à cheval sur la limite de la boîte (Bougainville) n'est ni retenu ni compté
    faces = [o for o in obstacles_zone(zone, journal.append) if o.genre == OUVRAGE and o.nom in noms]
    assert journal == [] and len(faces) == sum(len(o.points) - 1 for o in ouvrages)
    pas = zone.bathymetrie.pas
    for face in faces:
        milieu = (0.5 * (face.a[0] + face.b[0]), 0.5 * (face.a[1] + face.b[1]))
        devant = zone.a_terre(milieu[0] + face.normale[0] * pas, milieu[1] + face.normale[1] * pas)
        derriere = zone.a_terre(milieu[0] - face.normale[0] * pas, milieu[1] - face.normale[1] * pas)
        assert not (devant and not derriere), (face.nom, milieu)
    assert all(face.profondeur == pas for face in faces)
