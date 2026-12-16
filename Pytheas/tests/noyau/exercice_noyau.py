# ETDEL © 2026 — tests du noyau : navires établis, monde d'essai en mémoire, exercice scripté et empreintes
"""Ce dont les tests du noyau ont besoin (docs/00_cadre.md § 4.5, § 4.7, § 4.8), sans serveur ni zone.

Les valeurs de ce fichier (vitesses, ordres, vent, courant, graine) sont des conditions d'essai, pas des données de
navire : elles ne servent qu'à mettre le monde en mouvement.

Lancé comme programme, il déroule l'exercice de référence et écrit son empreinte (test d'indépendance de
PYTHONHASHSEED, dans un sous-processus).
"""

from __future__ import annotations

import dataclasses
import hashlib
from collections.abc import Mapping

import numpy as np

from pytheas.commun.aleas import creer_aleas, tirer_normale
from pytheas.commun.bibliotheque import lire_navire
from pytheas.commun.types import (
    POINTS_COURANT, Commandes, Efforts, EnvironnementLocal, EtatNavire, ModuleBase, ReglagesEnvironnement,
)
from pytheas.serveur.commandes import developper, familles_modele
from pytheas.serveur.environnement.uniforme import vecteur_courant, vecteur_vent
from pytheas.serveur.integrateur import ModeleNavire, angles_repere, matrice_rotation
from pytheas.serveur.monde import Monde
from pytheas.serveur.navire import ddl_navire, modele_depuis_navire
from pytheas.serveur.physique.machine import avec_machine_dynamique, etablir_machine

# Navire → (ordres de départ, vitesse de départ en m/s) : en route, machine en avant.
DEPARTS = {
    "kvlcc2": ({"barre": 0.0, "regime": 1.2}, 7.9),
    "ferry_cote_d_opale": ({"barre": 0.0, "pas": 0.7}, 9.0),
}
NAVIRES = tuple(DEPARTS)
GRAINE = 20261110
VENT_COURANT = ReglagesEnvironnement(vent_vitesse=15.0, vent_direction=5.2, courant_vitesse=1.0,
                                     courant_direction=0.8)


# --- Forme canonique d'un objet (comparaison au bit près) ---------------------------------------------------------
def canon(objet, _vus: frozenset = frozenset()):
    """Forme comparable d'un objet quelconque : flottants et tableaux au bit près (NaN compris), tables triées."""
    if isinstance(objet, np.ndarray):
        return ("tableau", str(objet.dtype), objet.shape, objet.tobytes())
    if isinstance(objet, (bool, np.bool_)):
        return ("bool", bool(objet))
    if isinstance(objet, (float, np.floating)):
        return ("flottant", float(objet).hex())
    if isinstance(objet, (int, np.integer)):
        return ("entier", int(objet))
    if isinstance(objet, (str, bytes, type(None))):
        return objet
    if id(objet) in _vus:
        return ("cycle",)
    vus = _vus | {id(objet)}
    if isinstance(objet, Mapping):
        return ("table", tuple(sorted((repr(cle), canon(valeur, vus)) for cle, valeur in objet.items())))
    if isinstance(objet, (list, tuple)):
        return ("suite", tuple(canon(element, vus) for element in objet))
    if isinstance(objet, (set, frozenset)):
        return ("ensemble", tuple(sorted(repr(canon(element, vus)) for element in objet)))
    if dataclasses.is_dataclass(objet) and not isinstance(objet, type):
        return ("objet", type(objet).__qualname__,
                tuple((champ.name, canon(getattr(objet, champ.name), vus)) for champ in dataclasses.fields(objet)))
    if hasattr(objet, "__dict__"):
        return ("objet", type(objet).__qualname__, canon(vars(objet), vus))
    return ("autre", repr(objet))


# --- Navires ---------------------------------------------------------------------------------------------------------
def modele_joue(navire: str, ddl=None) -> ModeleNavire:
    """Modèle du navire tel que le jeu le construit : machine dynamique, degrés de liberté de sa fiche."""
    donnees = avec_machine_dynamique(lire_navire(navire))
    return modele_depuis_navire(donnees, ddl_navire(donnees) if ddl is None else ddl)


def ordres_developpes(modele: ModeleNavire, ordres: Mapping[str, float]) -> dict[str, float]:
    return developper(ordres, familles_modele(modele))


def etat_etabli(modele: ModeleNavire, ordres: Mapping[str, float], vitesse: float, graine: int = GRAINE,
                nom: str = "") -> EtatNavire:
    """Navire en route au cap grille 000 à `vitesse`, machine en service sous `ordres`, générateur des rafales."""
    etat = modele.etat_initial(nu=(vitesse, 0.0, 0.0, 0.0, 0.0, 0.0))
    etat = etablir_machine(modele, etat, Commandes(ordres_developpes(modele, ordres)))
    etat.aleas = creer_aleas(graine, nom, ("rafales",))
    return etat


def contexte_initial(modele: ModeleNavire, etat: EtatNavire, env: EnvironnementLocal) -> dict:
    """Contexte posé par l'intégrateur avant les modules (registre : nu_r, nu_c, actionneurs)."""
    nu_c = np.zeros(6)
    nu_c[0:3] = matrice_rotation(*angles_repere(modele, etat.eta)).T @ env.courant_milieu
    return {"nu_r": etat.nu - nu_c, "nu_c": nu_c,
            "actionneurs": dict(zip(modele.variables, etat.actionneurs.tolist()))}


class EffortImpose(ModuleBase):
    """Module d'essai : un torseur constant, paramètre du module (aucun état)."""

    nom = "essai"

    def __init__(self, **efforts: float) -> None:
        self._efforts = Efforts(**efforts)

    def efforts(self, etat, env, cmd, ctx):
        return self._efforts


# --- Monde d'essai ---------------------------------------------------------------------------------------------------
def meteo_essai(nom: str, etat: EtatNavire, numero_pas: int,
                reglages: ReglagesEnvironnement) -> tuple[EnvironnementLocal, dict]:
    """Fournisseur d'environnement du monde d'essai : vent et courant des réglages (convergence nulle), rafale tirée
    du générateur « rafales » du navire (l'état des générateurs avance à chaque pas)."""
    tirage, aleas = tirer_normale(etat.aleas, "rafales", 2)
    vent = vecteur_vent(reglages, 0.0)
    courant = np.tile(vecteur_courant(reglages, 0.0), (len(POINTS_COURANT), 1))
    rafale = 0.1 * float(np.hypot(*vent)) * tirage
    return EnvironnementLocal(courant=courant, vent_vrai_10m=vent, rafale=rafale), aleas


def monde_essai(navires=NAVIRES, graine: int = GRAINE, reglages: ReglagesEnvironnement = VENT_COURANT,
                ddl=None) -> Monde:
    """Monde en mémoire, sous vent, courant et rafales, navires en route, ordres de départ déposés."""
    monde = Monde(environnement=meteo_essai, reglages_environnement=reglages)
    for nom in navires:
        ordres, vitesse = DEPARTS[nom]
        modele = modele_joue(nom, ddl)
        monde.ajouter_navire(nom, modele, etat_etabli(modele, ordres, vitesse, graine, nom))
        monde.recevoir(nom, ordres)
    return monde


def empreinte_monde(monde: Monde) -> str:
    h = hashlib.sha256(str(monde.numero_pas).encode())
    for nom in sorted(monde.etats):
        h.update(nom.encode())
        h.update(monde.etats[nom].empreinte().encode())
    return h.hexdigest()


# Exercice de référence : (pas, genre, arguments). Barre, renversement de marche du deux-temps, pas, propulseurs,
# changement de vent et de courant (rampe en cours jusqu'à la fin).
SCRIPT = (
    (40, "ordres", ("kvlcc2", {"barre": 0.35})),
    (60, "ordres", ("ferry_cote_d_opale", {"barre": -0.3, "pas": 0.4})),
    (100, "environnement", (ReglagesEnvironnement(vent_vitesse=20.0, vent_direction=3.5, courant_vitesse=1.5,
                                                  courant_direction=2.0),)),
    (150, "ordres", ("kvlcc2", {"regime": -0.6, "barre": -0.2})),
    (170, "ordres", ("ferry_cote_d_opale", {"pas": 0.9})),
    (180, "ordres", ("ferry_cote_d_opale", {"propulseur": 0.5, "barre": 0.2})),
)
DUREE = 300      # pas


def deposer(monde: Monde, script=SCRIPT) -> None:
    """Dépose ce que le script prévoit pour le pas courant du monde (appliqué au début de ce pas, § 4.8)."""
    for pas, genre, arguments in script:
        if pas != monde.numero_pas:
            continue
        if genre == "ordres":
            monde.recevoir(*arguments)
        else:
            monde.regler_environnement(*arguments)


def derouler(monde: Monde, fin: int = DUREE, script=SCRIPT) -> list[str]:
    """Avance le monde jusqu'au pas `fin` en suivant le script ; empreinte du monde après chaque pas."""
    empreintes = []
    while monde.numero_pas < fin:
        deposer(monde, script)
        monde.avancer()
        empreintes.append(empreinte_monde(monde))
    return empreintes


if __name__ == "__main__":
    print(derouler(monde_essai())[-1])
