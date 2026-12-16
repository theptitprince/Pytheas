# ETDEL © 2026 — tests du contact d'une porte d'écluse fermée (§ 5.8, § 5.10) : faces, environnement local, figeage
"""Porte fermée visible en cabine = deux faces d'ouvrage nu (`contact.obstacles_porte`), ajoutées à l'environnement
local (`EnvironnementZone.portes_fermees`) à l'état effectif (marée et forçage) ; figeage par la règle du quai nu
(`serveur/contacts.py`, 0,4 m/s). Chaîne réelle : `Monde.avancer`, `EnvironnementZone` sur une marée de monde
fabriquée, `ControleurContacts`, Côte d'Opale de la bibliothèque. Aucun fichier du monde distribué n'est lu."""

from __future__ import annotations

import numpy as np
import pytest

from pytheas.serveur.contacts import ControleurContacts, GeometrieNavire
from pytheas.serveur.environnement.champs import EnvironnementZone
from pytheas.serveur.monde import Monde
from pytheas.serveur.navire import ddl_navire, modele_depuis_navire
from pytheas.serveur.physique.contact import EPAISSEUR_PORTE, OUVRAGE, obstacles_porte, points_plan

from pytheas.serveur.environnement.champs import GeometrieZone
from pytheas.serveur.environnement.maree_monde import MareeMonde, PlanEau, Porte

from .conftest import fiche

# Marée fabriquée, comme tests/environnement/test_maree_portes.py : h = 2 cos(2πt/P), uniforme, sans courant.
PERIODE = 44700.0
CARRE = GeometrieZone(np.array([0.0, 0.0, 10.0, 10.0]), np.array([0.0, 10.0, 10.0, 0.0]))


def maree(plans, portes) -> MareeMonde:
    amplitudes = np.zeros((3, 1, 2, 2), dtype=complex)
    amplitudes[0] = 2.0
    return MareeMonde(95.0, 0.0, PERIODE, np.array([1]), 0.0, 0.0, 1000.0, amplitudes, 0.0,
                      plans=tuple(plans), portes=tuple(portes))


def ecluse(ident: str, cote: float) -> PlanEau:
    return PlanEau(CARRE, "ecluse", cote, (5.0, 5.0), ident)

NOM = "ferry_cote_d_opale"
N_PORTE = 500.0                                  # porte en travers du chenal, d'Ouest en Est, en n = 500
PORTE = dict(id="P", nom="Porte d'essai", segment=((N_PORTE, 470.0), (N_PORTE, 530.0)), entre=("A", "mer"))


def porte_monde(cabine: bool = True, epaisseur: float | None = None):
    """Marée fabriquée (h = 2 cos 2πt/P) : écluse A de cote 1,5 m, porte P ouverte à t = 0, fermée à P/4."""
    return maree([ecluse("A", 1.5)], [Porte(**PORTE, cabine=cabine, epaisseur=epaisseur)])


def fournisseur(m, debut: float = 0.0) -> EnvironnementZone:
    f = EnvironnementZone(None, 1025.0, debut_unix=debut, rafales_actives=False, monde=m)
    d = fiche(NOM)["dimensions"]
    f.declarer_navire(NOM, d["Lpp"], d["B"], d.get("L_OA"), d["d"])
    return f


@pytest.fixture(scope="module")
def modele():
    return modele_depuis_navire(NOM, ddl_navire(fiche(NOM)))


def etrave(etat) -> float:
    """n de l'étrave (sommet le plus au Nord du contour de contact)."""
    points = points_plan(GeometrieNavire.depuis_navire(fiche(NOM)).contour, *etat.eta[[0, 1, 5]])
    return max(p[0] for p in points)


def lancer(modele, f, u: float, ecart: float = 0.2, forcees=(), pas: int = 1500, x0=None):
    """Navire cap au Nord, axe sur e = 500, étrave `ecart` m au Sud de la face Sud de la porte, vitesse fond u, machine
    stoppée ; `pas` pas de 20 ms. Rend (monde, relevé [(t, u, v, r, ψ, n, e, étrave)])."""
    monde = Monde(environnement=f, contacts=ControleurContacts({NOM: GeometrieNavire.depuis_navire(fiche(NOM))}))
    x = modele.etat_initial(nu=(u, 0.0, 0.0, 0.0, 0.0, 0.0)) if x0 is None else x0
    if x0 is None:
        x.eta[1] = 500.0
        x.eta[0] = N_PORTE - 0.5 * EPAISSEUR_PORTE - ecart - (etrave(x) - x.eta[0])
    monde.ajouter_navire(NOM, modele, x)
    if forcees:
        monde.regler_portes(list(forcees))
    releve = []
    for _ in range(pas):
        monde.avancer()
        s = monde.etats[NOM]
        releve.append((monde.heure, *map(float, s.nu[[0, 1, 5]]), float(s.eta[5]), float(s.eta[0]), float(s.eta[1]),
                       etrave(s)))
    return monde, releve


# --- Faces ---------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("epaisseur, attendue", ((None, EPAISSEUR_PORTE), (2.0, 2.0)))
def test_deux_faces_opposees_decalees_de_la_demi_epaisseur(epaisseur, attendue):
    m = porte_monde(epaisseur=epaisseur)
    faces = obstacles_porte(m.portes[0])
    assert [f.genre for f in faces] == [OUVRAGE, OUVRAGE] and {f.nom for f in faces} == {"Porte d'essai"}
    assert sorted(f.a[0] for f in faces) == pytest.approx([N_PORTE - attendue / 2, N_PORTE + attendue / 2])
    assert all(f.a[0] - N_PORTE == pytest.approx(f.normale[0] * attendue / 2) for f in faces)   # normale vers l'eau
    assert faces[0].normale == pytest.approx(tuple(-c for c in faces[1].normale))
    assert all(f.profondeur == pytest.approx(attendue / 2) and f.raideur is None for f in faces)


def test_la_face_opposee_ne_tire_pas_un_navire_qui_entame_la_premiere():
    """Étrave 0,1 m dans la face Sud : la face Nord ne voit rien (profondeur e/2, voir obstacles_porte)."""
    from pytheas.serveur.physique.contact import penetration
    x = modele_depuis_navire(NOM).etat_initial()
    x.eta[1] = 500.0
    x.eta[0] = N_PORTE - 0.5 * EPAISSEUR_PORTE + 0.1 - (etrave(x) - x.eta[0])
    points = points_plan(GeometrieNavire.depuis_navire(fiche(NOM)).contour, *x.eta[[0, 1, 5]])
    sud, nord = sorted(obstacles_porte(porte_monde().portes[0]), key=lambda f: f.a[0])
    assert penetration(points, sud)[0] == pytest.approx(0.1) and penetration(points, nord) == (0.0, None)


# --- Environnement local ---------------------------------------------------------------------------------------------
def env(f, forcees=frozenset(), pas: int = 0, n: float = N_PORTE - 120.0):
    from pytheas.commun.types import EtatNavire, ReglagesEnvironnement
    etat = EtatNavire.repos()
    etat.eta[[0, 1]] = n, 500.0
    return f(NOM, etat, pas, ReglagesEnvironnement(portes_forcees=frozenset(forcees)))[0]


def test_porte_ouverte_forcee_fermee_par_la_maree_non_visible_ou_loin():
    f = fournisseur(porte_monde())
    assert env(f).obstacles == ()                                           # ouverte (h = 2 > 1,5)
    assert [o.nom for o in env(f, {"P"}).obstacles] == ["Porte d'essai"] * 2   # forcée fermée
    maree_basse = fournisseur(porte_monde(), debut=PERIODE / 4)
    assert len(env(maree_basse).obstacles) == 2                              # fermée par la marée
    assert env(f, {"P"}, n=N_PORTE - 1000.0).obstacles == ()                 # hors du rayon de recherche
    assert env(fournisseur(porte_monde(cabine=False)), {"P"}).obstacles == ()   # non visible en cabine
    assert fournisseur(porte_monde(cabine=False)).portes_fermees(0, frozenset({"P"})) is None


def test_sans_porte_visible_les_obstacles_restent_le_meme_objet(monkeypatch):
    zone = ("sentinelle",)
    for m in (None, porte_monde(cabine=False)):
        f = fournisseur(m) if m is not None else EnvironnementZone(None, 1025.0, rafales_actives=False)
        if m is None:
            f.declarer_navire(NOM, 200.0, 30.0)
        monkeypatch.setattr(type(f), "obstacles_proches", lambda self, nom, etat: zone)
        assert env(f, {"P"} if m is not None else frozenset()).obstacles is zone
        monkeypatch.undo()


def test_etat_calcule_une_fois_par_pas(monkeypatch):
    f = fournisseur(porte_monde())
    appels = []
    vrai = type(f.monde).portes_effectives
    monkeypatch.setattr(type(f.monde), "portes_effectives", lambda self, *a: appels.append(a) or vrai(self, *a))
    for n in (N_PORTE - 120.0, N_PORTE - 110.0, N_PORTE - 100.0):
        env(f, {"P"}, pas=3, n=n)
    env(f, {"P"}, pas=4)
    assert len(appels) == 2


# --- Chaîne réelle : contact, figeage ---------------------------------------------------------------------------------
def test_porte_fermee_a_0_3_m_s_navire_arrete_sans_figeage(modele):
    monde, releve = lancer(modele, fournisseur(porte_monde()), 0.3, forcees=("P",), pas=1500)
    assert "fige" not in monde.etats[NOM].discrets
    assert max(r[7] for r in releve) < N_PORTE - 0.5 * EPAISSEUR_PORTE + 0.3        # étrave jamais au travers
    assert releve[-1][1] <= 0.0                                                      # repoussé, plus d'erre en avant


def test_porte_fermee_a_0_5_m_s_navire_fige_ouvrage_la_porte(modele):
    monde, _ = lancer(modele, fournisseur(porte_monde()), 0.5, forcees=("P",), pas=100)
    fige = monde.etats[NOM].discrets["fige"]
    assert (fige["cause"], fige["objet"]) == ("ouvrage", "Porte d'essai") and fige["vitesse_normale"] > 0.4


def test_porte_ouverte_franchie(modele):
    monde, releve = lancer(modele, fournisseur(porte_monde()), 0.5, pas=500)
    assert "fige" not in monde.etats[NOM].discrets and releve[-1][7] > N_PORTE + 1.0


def test_porte_fermee_par_la_maree_contact(modele):
    monde, _ = lancer(modele, fournisseur(porte_monde(), debut=PERIODE / 4), 0.5, pas=100)
    assert monde.etats[NOM].discrets["fige"]["cause"] == "ouvrage"


def test_porte_fermee_non_visible_aucun_obstacle(modele):
    monde, releve = lancer(modele, fournisseur(porte_monde(cabine=False)), 0.5, forcees=("P",), pas=500)
    assert "fige" not in monde.etats[NOM].discrets and releve[-1][7] > N_PORTE + 1.0
