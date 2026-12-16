# ETDEL © 2026 — tests du noyau : temps réel sous Windows, variables BLAS, points d'entrée, boucle physique (règle 8)
"""§ 4.8, temps réel : variables BLAS à 1 avant l'import de numpy ; points d'entrée protégés par
`if __name__ == "__main__":` et `multiprocessing.freeze_support()` ; boucle physique dans un thread dédié, hors
asyncio, avec accumulateur et rattrapage (essayée ici sur une horloge factice : aucun test ne lit l'horloge du PC)."""

from __future__ import annotations

import ast
import json
import threading
import types

import pytest

from pytheas.serveur import boucle as module_boucle
from pytheas.serveur.boucle import ACCELERATION_MAX, BouclePhysique
from pytheas.serveur.monde import Monde

from .exercice_noyau import monde_essai

VARIABLES_BLAS = ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS")


# --- Variables BLAS --------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("paquet", ("pytheas", "pytheas.serveur", "pytheas.commun.types", "pytheas.banc_essais"))
def test_variables_blas_a_1_avant_numpy(python_neuf, paquet):
    """Dans un processus neuf où le PC impose 8 fils : après l'import du paquet, les quatre variables valent « 1 » ;
    numpy n'était pas chargé avant `pytheas`."""
    code = ("import json, os, sys\nimport pytheas\navant = 'numpy' in sys.modules\n"
            "valeurs = {v: os.environ.get(v) for v in %r}\nimport %s\n"
            "print(json.dumps([avant, valeurs, {v: os.environ.get(v) for v in %r}]))"
            % (VARIABLES_BLAS, paquet, VARIABLES_BLAS))
    numpy_avant, a_l_import, a_la_fin = json.loads(python_neuf("-c", code, **{v: "8" for v in VARIABLES_BLAS}))
    assert not numpy_avant
    assert a_l_import == a_la_fin == {variable: "1" for variable in VARIABLES_BLAS}


# --- Points d'entrée -------------------------------------------------------------------------------------------------
def _garde(noeud: ast.stmt) -> bool:
    """Vrai pour `if __name__ == "__main__":`."""
    return (isinstance(noeud, ast.If) and isinstance(noeud.test, ast.Compare)
            and isinstance(noeud.test.left, ast.Name) and noeud.test.left.id == "__name__"
            and len(noeud.test.comparators) == 1 and isinstance(noeud.test.comparators[0], ast.Constant)
            and noeud.test.comparators[0].value == "__main__")


def _appelle(noeuds, nom: str) -> bool:
    return any(isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", None)) == nom
               for bloc in noeuds for n in ast.walk(bloc))


def _fichiers_python(racine):
    return sorted((racine / "pytheas").rglob("*.py"))


def test_points_d_entree_proteges(racine):
    """Chaque `__main__.py` (lanceur, serveur, banc d'essais, point d'entrée unique) ne fait rien à l'import et, sous
    sa garde, appelle `multiprocessing.freeze_support()`."""
    points = [f for f in _fichiers_python(racine) if f.name == "__main__.py"]
    assert {f.parent.name for f in points} >= {"pytheas", "serveur", "lanceur", "banc_essais"}
    for fichier in points:
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        gardes = [noeud for noeud in arbre.body if _garde(noeud)]
        assert len(gardes) == 1, f"{fichier} : garde absente"
        assert _appelle(gardes[0].body, "freeze_support"), f"{fichier} : freeze_support absent de la garde"


def test_programmes_qui_lancent_des_processus_appellent_freeze_support(racine):
    """Un fichier lançable (garde `__main__`) qui emploie multiprocessing appelle `freeze_support()` sous sa garde."""
    fautifs = []
    for fichier in _fichiers_python(racine):
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        gardes = [noeud for noeud in arbre.body if _garde(noeud)]
        importes = {alias.name.split(".")[0] for n in ast.walk(arbre) if isinstance(n, ast.Import) for alias in n.names}
        importes |= {n.module.split(".")[0] for n in ast.walk(arbre) if isinstance(n, ast.ImportFrom) and n.module}
        if gardes and "multiprocessing" in importes and not _appelle(gardes[0].body, "freeze_support"):
            fautifs.append(str(fichier.relative_to(racine)))
    assert not fautifs


def test_aucun_module_n_agit_a_l_import(racine):
    """Mode « spawn » : chaque sous-processus réimporte les modules ; hors de la garde, un module ne lance rien (ni
    `main()`, ni sortie du programme, ni processus, ni thread)."""
    interdits = {"main", "exit", "_exit", "run", "Process", "Thread", "start", "Popen", "freeze_support"}
    fautifs = []
    for fichier in _fichiers_python(racine):
        for noeud in ast.parse(fichier.read_text(encoding="utf-8")).body:
            if _garde(noeud):
                continue
            hors_fonctions = [noeud] if not isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
                else []
            for bloc in hors_fonctions:
                for n in ast.walk(bloc):
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                        break
                    if isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", None)) in interdits:
                        fautifs.append(f"{fichier.relative_to(racine)}:{n.lineno}")
    assert not fautifs


# --- Boucle physique -------------------------------------------------------------------------------------------------
def test_boucle_dans_un_thread_dedie_hors_asyncio(racine):
    """La boucle physique est un thread ; ni elle, ni le monde, ni l'intégrateur, ni les modules physiques
    n'importent asyncio (qui ne sert qu'au réseau)."""
    assert issubclass(BouclePhysique, threading.Thread)
    serveur = racine / "pytheas" / "serveur"
    fichiers = [serveur / "boucle.py", serveur / "monde.py", serveur / "integrateur.py", serveur / "navire.py",
                *sorted((serveur / "physique").glob("*.py"))]
    for fichier in fichiers:
        arbre = ast.parse(fichier.read_text(encoding="utf-8"))
        importes = {alias.name.split(".")[0] for n in ast.walk(arbre) if isinstance(n, ast.Import) for alias in n.names}
        importes |= {n.module.split(".")[0] for n in ast.walk(arbre) if isinstance(n, ast.ImportFrom) and n.module}
        assert "asyncio" not in importes, fichier.name


class Horloge:
    """Horloge factice mise à la place du module `time` de la boucle : `sleep` avance l'heure d'une durée fixée par
    le test (`durees`, puis la durée demandée), et arrête la boucle à `fin`."""

    def __init__(self, boucle: BouclePhysique, fin: float, durees=()) -> None:
        self.t, self.fin, self.boucle, self.durees = 0.0, fin, boucle, list(durees)

    def perf_counter(self) -> float:
        return self.t

    def sleep(self, duree: float) -> None:
        self.t += self.durees.pop(0) if self.durees else duree
        if self.t >= self.fin - 1e-9:
            self.boucle._arret.set()


def _tourner(monkeypatch, monde, fin, acceleration=1.0, pause=False, durees=(), apres_pas=None) -> Horloge:
    boucle = BouclePhysique(monde, acceleration, apres_pas)
    boucle.pause(pause)
    horloge = Horloge(boucle, fin, durees)
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter,
                                                                    sleep=horloge.sleep))
    boucle.run()                              # dans le thread du test : rien ne dépend de l'ordonnanceur
    horloge.stats = boucle.stats
    return horloge


@pytest.mark.parametrize("acceleration", (1.0, 4.0, ACCELERATION_MAX))
def test_l_heure_de_simulation_suit_l_horloge_sans_deriver(monkeypatch, acceleration):
    """100 s d'horloge : l'heure de simulation vaut l'horloge × l'accélération, à un pas près (pas de dérive)."""
    monde = Monde()
    horloge = _tourner(monkeypatch, monde, 100.0, acceleration)
    assert abs(monde.heure - horloge.t * acceleration) <= monde.dt * (1.0 + acceleration)
    assert monde.numero_pas == pytest.approx(100.0 * acceleration / monde.dt, abs=1.0 + acceleration)


def test_en_pause_le_monde_n_avance_pas(monkeypatch):
    monde = Monde()
    _tourner(monkeypatch, monde, 5.0, pause=True)
    assert monde.numero_pas == 0


def test_retard_rattrape_sans_sauter_de_pas(monkeypatch):
    """Une attente qui dure 0,5 s au lieu de 20 ms : la boucle rattrape tous les pas dus, un par un, et le retard
    est mesuré dans les statistiques."""
    monde, numeros = Monde(), []
    horloge = _tourner(monkeypatch, monde, 1.0, durees=(0.5,), apres_pas=lambda m: numeros.append(m.numero_pas))
    assert numeros == list(range(1, monde.numero_pas + 1))
    assert abs(monde.heure - horloge.t) <= 2 * monde.dt
    assert horloge.stats.pas_effectues == monde.numero_pas


def test_acceleration_bornee():
    """§ 3 : accélération de ×1 à ×20 au plus."""
    assert ACCELERATION_MAX == 20.0
    for refusee in (0.0, -1.0, 20.5):
        with pytest.raises(ValueError):
            BouclePhysique(Monde(), refusee)


def test_ordres_deposes_dans_la_boucle_appliques_au_pas_suivant(monkeypatch):
    """§ 4.2 : une commande reçue par la boucle est appliquée au début du pas suivant et journalisée avec son
    numéro."""
    monde = monde_essai(("kvlcc2",))
    recus = {}

    def apres_pas(m):
        if m.numero_pas == 10:
            boucle.envoyer("kvlcc2", {"barre": 0.2})
            recus["depose_apres_le_pas"] = m.numero_pas
    boucle = BouclePhysique(monde, 1.0, apres_pas)
    horloge = Horloge(boucle, 0.5)
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter,
                                                                    sleep=horloge.sleep))
    boucle.run()
    entrees = [(e.numero_pas, dict(e.ordres)) for e in monde.journal if "barre" in e.ordres and e.numero_pas > 0]
    assert recus == {"depose_apres_le_pas": 10} and entrees == [(10, {"barre": 0.2})]


# --- Retard vrai et accélération effective (mesures d'horloge, hors du monde) -----------------------------------------
def _tourner_lent(monkeypatch, monde, pas, cout, acceleration=1.0, apres_pas=None) -> tuple[BouclePhysique, Horloge]:
    """`pas` pas dont chacun coûte `cout` s d'horloge factice (monde plus lent que dt si cout > dt / accélération) ;
    arrêt au nombre de pas, car en surcharge la boucle ne dort plus. `apres_pas(monde, boucle)`."""
    boucle = BouclePhysique(monde, acceleration)
    horloge = Horloge(boucle, float("inf"))

    def apres(m):
        horloge.t += cout
        if apres_pas is not None:
            apres_pas(m, boucle)
        if m.numero_pas >= pas:
            boucle._arret.set()
    boucle._apres_pas = apres
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter,
                                                                    sleep=horloge.sleep))
    boucle.run()
    return boucle, horloge


def test_retard_mesure_quand_le_pas_est_plus_lent_que_dt(monkeypatch):
    """Pas de 30 ms d'horloge pour 20 ms simulées, à ×1 : le retard est l'heure due à l'instant de la lecture (temps
    de rattrapage compris), pas un reste de moins d'un pas."""
    monde = Monde()
    boucle, horloge = _tourner_lent(monkeypatch, monde, 500, 0.03)
    vrai = horloge.t - monde.heure                       # ×1 : heure due = horloge
    assert vrai > 4.0
    assert boucle.retard_actuel() == pytest.approx(vrai, abs=1e-9)
    assert boucle.stats.retard_max >= boucle.stats.retard > 2.0      # fin de tour : très au-delà d'un pas
    assert boucle.stats.retard <= vrai


def test_retard_sous_un_pas_en_temps_reel_tenu(monkeypatch):
    monde = Monde()
    horloge = _tourner(monkeypatch, monde, 10.0)
    assert horloge.stats.retard_max <= monde.dt + 1e-9


@pytest.mark.parametrize(("acceleration", "cout", "attendue"), ((1.0, 0.0, 1.0), (4.0, 0.0, 4.0),
                                                                  (1.0, 0.03, 0.02 / 0.03), (4.0, 0.01, 2.0)))
def test_acceleration_effective(monkeypatch, acceleration, cout, attendue):
    """Accélération tenue sur la fenêtre, lue tous les 10 pas comme le ferait la publication : ×1 et ×4 tenus (pas
    instantané) ; pas de 30 ms à ×1 → 2/3 ; pas de 10 ms à ×4 → ×2. Inconnue tant que la fenêtre est trop courte."""
    lues = []

    def lire(m, boucle):
        if m.numero_pas % 10 == 0:
            lues.append(boucle.acceleration_effective())
    _tourner_lent(monkeypatch, Monde(), 2000, cout, acceleration, apres_pas=lire)
    assert lues[0] is None
    assert lues[-1] == pytest.approx(attendue, rel=0.005)


def test_acceleration_effective_inconnue_en_pause_et_apres_changement(monkeypatch):
    """En pause : None ; un changement d'accélération vide la fenêtre (pas de fausse alerte pendant 5 s)."""
    boucle = BouclePhysique(Monde(), 1.0)
    horloge = Horloge(boucle, float("inf"))
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter,
                                                                    sleep=horloge.sleep))
    boucle.pause(True)
    assert boucle.acceleration_effective() is None
    boucle.pause(False)
    for _ in range(3):
        boucle.acceleration_effective()
        horloge.t += 1.0
    assert boucle.acceleration_effective() is not None
    boucle.regler_acceleration(4.0)
    assert boucle.acceleration_effective() is None


def test_deux_horloges_meme_trajectoire(monkeypatch):
    """Les mesures d'horloge n'entrent pas dans le monde : même exercice, même ordre déposé au pas 10, pas instantané
    contre pas de 50 ms (×1, boucle en surcharge, retard et accélération effective lus à chaque pas) : mêmes
    empreintes d'état après 300 pas."""
    empreintes = []
    for cout in (0.0, 0.05):
        monde = monde_essai(("kvlcc2",))

        def apres(m, boucle):
            boucle.retard_actuel()
            boucle.acceleration_effective()
            if m.numero_pas == 10:
                boucle.envoyer("kvlcc2", {"barre": 0.2})
        _tourner_lent(monkeypatch, monde, 300, cout, apres_pas=apres)
        assert monde.numero_pas == 300
        empreintes.append({nom: etat.empreinte() for nom, etat in monde.etats.items()})
    assert empreintes[0] == empreintes[1]


# --- Rattrapage borné par tour (pause et accélération relues en surcharge) ---------------------------------------------
SURCHARGE = 1.7                                          # pas coûtant 1,7 × dt / accélération d'horloge


def test_tour_de_rattrapage_borne_en_surcharge(monkeypatch):
    """Pas coûtant 1,7 × dt / accélération à ×4 : chaque tour dure au plus DUREE_TOUR plus un pas (les tours ne
    s'allongent plus de 1,7 fois en 1,7 fois) ; le retard non rattrapé est gardé et croît."""
    monde, tours = Monde(), []

    def lire(m, boucle):
        tours.append(module_boucle.time.perf_counter() - boucle._reference[0])
    cout = SURCHARGE * monde.dt / 4.0
    boucle, horloge = _tourner_lent(monkeypatch, monde, 3000, cout, 4.0, apres_pas=lire)
    assert max(tours) <= module_boucle.DUREE_TOUR + cout + 1e-9
    retard = horloge.t * 4.0 - monde.heure
    assert retard > 10.0 and boucle.retard_actuel() == pytest.approx(retard, abs=1e-9)


def test_pause_et_acceleration_prises_en_surcharge(monkeypatch):
    """×1, pas de 1,7 dt : au pas 600 (retard de plusieurs s), pause demandée ; plus aucun pas une seconde d'horloge
    plus tard au plus, retard gardé et constant en pause ; à la reprise, les pas continuent sans trou. Puis ×4
    demandé : en vigueur en moins d'une seconde d'horloge."""
    monde = Monde()
    boucle = BouclePhysique(monde, 1.0)
    horloge = Horloge(boucle, float("inf"))
    numeros, demandes, en_pause = [], {}, []
    cout = SURCHARGE * monde.dt

    def apres(m):
        horloge.t += cout
        numeros.append((m.numero_pas, horloge.t))
        if m.numero_pas == 600:
            boucle.pause(True)
            demandes["pause"] = horloge.t
        if m.numero_pas == 700:
            boucle.regler_acceleration(4.0)
            demandes["acceleration"] = horloge.t
        if "acceleration" in demandes and boucle._reference[2] == 4.0 and "prise" not in demandes:
            demandes["prise"] = horloge.t
        if m.numero_pas >= 900:
            boucle._arret.set()

    def dormir(duree):
        horloge.t += duree
        if boucle.en_pause:
            en_pause.append((horloge.t, boucle.retard_actuel(), monde.numero_pas))
            if horloge.t - demandes["pause"] > 5.0:
                boucle.pause(False)
    boucle._apres_pas = apres
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter, sleep=dormir))
    boucle.run()
    dernier_en_marche = max(t for n, t in numeros if t <= demandes["pause"] + 5.0)
    assert dernier_en_marche - demandes["pause"] < 1.0
    assert len({n for _, _, n in en_pause}) == 1 and len({r for _, r, _ in en_pause}) == 1
    assert en_pause[0][1] > 5.0                             # retard gardé pendant la pause
    assert [n for n, _ in numeros] == list(range(1, monde.numero_pas + 1))
    assert demandes["prise"] - demandes["acceleration"] < 1.0


def test_meme_duree_simulee_memes_pas_charge_ou_non(monkeypatch):
    """Sur une même durée simulée (400 pas), horloge non chargée contre pas de 1,7 dt (surcharge) : mêmes numéros de
    pas dans le même ordre, ordres journalisés aux mêmes pas, mêmes empreintes."""
    resultats = []
    for cout in (0.0, SURCHARGE * 0.02):
        monde, numeros = monde_essai(("kvlcc2",)), []

        def apres(m, boucle):
            numeros.append(m.numero_pas)
            boucle.retard_actuel()
            boucle.acceleration_effective()
            if m.numero_pas in (10, 250):
                boucle.envoyer("kvlcc2", {"barre": 0.2 if m.numero_pas == 10 else -0.1})
        _tourner_lent(monkeypatch, monde, 400, cout, apres_pas=apres)
        ordres = [(e.numero_pas, dict(e.ordres)) for e in monde.journal if "barre" in e.ordres and e.numero_pas > 0]
        resultats.append((numeros, ordres, {nom: etat.empreinte() for nom, etat in monde.etats.items()}))
    assert resultats[0][0] == list(range(1, 401))
    assert resultats[0] == resultats[1]


# --- Retard abandonné, pas rattrapé (gel, sortie de pause ; décision d'ETDEL du 01/12/2026) -----------------------------
def test_gel_de_30_s_pas_de_rattrapage(monkeypatch):
    """Saut d'horloge de 30 s entre deux tours (gel du PC) : aucun pas de rattrapage, le cumul vaut ≈ 30 s, et la
    boucle repart au pas où elle était."""
    monde = Monde()
    boucle = BouclePhysique(monde, 1.0)
    horloge = Horloge(boucle, 31.0, durees=(0.02, 0.02, 30.0))
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter,
                                                                    sleep=horloge.sleep))
    boucle.run()
    assert boucle.retard_abandonne() == pytest.approx(30.0, abs=0.05)
    assert monde.numero_pas <= int((31.0 - 30.0) / monde.dt) + 3           # 1 s d'horloge après le gel, pas 31 s
    assert boucle.retard_actuel() <= monde.dt + 1e-9


def test_pause_avec_retard_puis_reprise_abandonne_le_retard(monkeypatch):
    """Pas de 30 ms à ×1 (retard croissant) ; pause au pas 200 ; reprise 2 s d'horloge plus tard : retard rabattu à 0
    à la reprise, cumul égal au retard dû à l'entrée en pause."""
    monde = Monde()
    boucle = BouclePhysique(monde, 1.0)
    horloge = Horloge(boucle, float("inf"))
    vus = {}

    def apres(m):
        horloge.t += 0.03
        if m.numero_pas == 200:
            vus["retard_pause"] = boucle.retard_actuel()
            vus["pas_pause"] = m.numero_pas
            boucle.pause(True)
            vus["t_pause"] = horloge.t
        if "repris" in vus and "cumul" not in vus:
            vus["retard_reprise"] = boucle.retard_actuel()
            vus["cumul"] = boucle.retard_abandonne()
            boucle._arret.set()

    def dormir(duree):
        horloge.t += duree
        if boucle.en_pause and horloge.t - vus["t_pause"] > 2.0:
            vus["repris"] = True
            boucle.pause(False)
    boucle._apres_pas = apres
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter, sleep=dormir))
    boucle.run()
    assert vus["retard_pause"] > 1.5
    assert vus["cumul"] == pytest.approx(vus["retard_pause"], abs=0.1)
    assert vus["retard_reprise"] < vus["retard_pause"] / 4          # reparti de 0, un pas lent plus tard


def test_surcharge_ordinaire_n_abandonne_rien(monkeypatch):
    boucle, _ = _tourner_lent(monkeypatch, Monde(), 500, 0.03)
    assert boucle.retard_abandonne() == 0.0 and boucle.retard_actuel() > 4.0


def test_ralentir_abandonne_le_retard(monkeypatch):
    """Pas de 30 ms à ×5 (retard croissant), puis ×1 : le monde ne continue pas à rattraper (séance du 14/12/2026 : ×3,75
    pendant 42 s après le retour à ×1) ; accélérer, lui, n'abandonne rien."""
    boucle = BouclePhysique(Monde(), 1.0)
    horloge, vus = Horloge(boucle, float("inf")), {}

    def apres(m):
        horloge.t += 0.03
        if m.numero_pas == 10:
            boucle.regler_acceleration(5.0)
        if m.numero_pas == 20:
            vus["en_accelerant"] = boucle.retard_abandonne()
        if m.numero_pas == 200:
            vus["retard"] = boucle.retard_actuel()
            boucle.regler_acceleration(1.0)
        if m.numero_pas > 200 and boucle.retard_abandonne() > 0.0:
            vus["apres"] = boucle.retard_actuel()
            boucle._arret.set()
        assert m.numero_pas < 400
    boucle._apres_pas = apres
    monkeypatch.setattr(module_boucle, "time", types.SimpleNamespace(perf_counter=horloge.perf_counter,
                                                                    sleep=horloge.sleep))
    boucle.run()
    assert vus["en_accelerant"] == 0.0 and vus["retard"] > 10.0
    assert boucle.retard_abandonne() == pytest.approx(vus["retard"], abs=1.0) and vus["apres"] < 0.1
