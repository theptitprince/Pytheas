# ETDEL © 2026 — contacts du monde (J6a, § 5.10) : échouage, abordage, défense surchargée, ouvrage heurté, bouée
"""Examen des contacts de tous les navires au début de chaque pas, et figeage (§ 5.10, décision d'ETDEL du 28/10/2026).

Aucun modèle d'avarie : un contact qui abîmerait réellement le navire le **fige** (« comme on arrête l'exercice sur un
vrai simulateur ») ; seuls les contacts sans dégât sont simulés (défenses, contact lent d'un ouvrage : module de forces
« contacts », `pytheas.serveur.physique.contact`). Le reste du monde continue.

Examen (`ControleurContacts.examiner`), au début de chaque pas du monde, après les libérations et les ordres du pas,
sur l'état de début de pas et l'environnement local que le monde vient de calculer pour l'intégrer (aucun calcul de
plus loin du port) :
- **échouage**, à toute vitesse : hauteur sous quille négative en un point de la coque : hauteur d'eau moins tirant d'eau,
  squat de Barrass à la vitesse surface (`petits_fonds.grandeurs_fond`, comme l'état publié) et enfoncement y·sin φ du
  point par la gîte (bord qui s'enfonce seulement ; ESTIME, bouchain vif) ; points : les cinq de la carène et, dans le
  monde livré, tout le contour (`hauteurs_contour` : un ouvrage passait entre les cinq, 0.29.0) ; une terre a une
  hauteur d'eau nulle : y entrer, c'est s'échouer ;
- **abordage** : contours des deux coques qui se coupent (`physique.contact.polygones_se_coupent`) : les deux sont
  figés (un navire déjà figé reste un obstacle et garde sa cause) ;
- **défense** surchargée : énergie ½·k·δ² au-delà de l'énergie nominale de la défense, k étant la raideur bornée
  pour le pas (`physique.contact.raideur`) ;
- **ouvrage** sans défense (quai nu, duc-d'Albe sans défense) touché à une vitesse normale d'approche au-delà de
  V_SEUIL_OUVRAGE (0,4 m/s, valeur d'ETDEL) ; plus lentement, le contact est simulé (pénalité du module contacts) ;
  0.31.0 : jamais, ni l'échouage sur le contour, pour un navire de trafic à quai (`discrets["quai"]`, jusqu'à son
  premier point de route : son arrière balaie le quai quand il appareille) ;
- **bouée** touchée (disque de RAYON_BOUEE) : événement journalisé, sans effet sur le navire ni sur la bouée.

Navire figé : `EtatNavire.discrets["fige"]` = {"cause" (CAUSES_FIGEAGE), "objet" (navire, défense, ouvrage touché, ou
« fond de x m »), "pas", "n", "e" (point du contact), "vitesse_normale" (m/s), "energie" (J)} ; vitesses mises à zéro ;
le monde ne l'intègre plus et ignore ses ordres (`pytheas.serveur.monde`). Libération par l'instructeur
(`Monde.liberer`) : la cause est retirée au début du pas suivant ; **règle de dégagement** : les contacts présents au
moment de la libération (clés de `discrets["degagement"]`) ne refigent pas le navire tant qu'ils n'ont pas cessé, pour
qu'il puisse se dégager (sinon un navire échoué ou au contact d'un autre serait refigé aussitôt) ; un nouveau contact
le refige.

Événements (`Monde.evenements`, relevés dans anomalies.jsonl, genre « contact ») : dictionnaires {"pas", "navire",
"genre" : "figeage", "bouee", "defense" (fin d'un appui sur une défense : énergie maximale et vitesse d'approche),
"liberation" ; "cause", "objet", "n", "e", "vitesse_normale", "energie" selon le genre}.

Déterminisme : l'examen ne dépend que des états de début de pas et de l'environnement local ; il ne change l'état d'un
navire que s'il a un contact (sinon les mêmes objets sont gardés : calcul identique au bit près à la 0.12.0). Ordre
fixe : navires dans l'ordre du monde, obstacles dans l'ordre de la zone.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np

from pytheas.commun.types import EnvironnementLocal, EtatNavire
from pytheas.serveur.physique.contact import (
    BOUEE, DEFENSE, OUVRAGE, boite, boites_disjointes, contact_ouvrage, contour_coque, distance_point_polygone,
    energie_defense, obstacles_atteints, points_contour, points_plan, polygones_se_coupent, vitesse_point,
)
from pytheas.serveur.physique.petits_fonds import coefficient_bloc, grandeurs_fond

# Vitesse normale d'approche au-delà de laquelle toucher un ouvrage sans défense est un accident (m/s) : 0,4 m/s,
# valeur d'ETDEL du 15/11/2026 (« on peut aller jusqu'à 0,4 m/s avant de figer »), à la place de l'estimation de
# 0,05 m/s de J6 ; plus lentement, le contact est simulé.
V_SEUIL_OUVRAGE = 0.4
# Ordre de priorité des causes quand plusieurs contacts figent un navire au même pas.
PRIORITE = ("abordage", "ouvrage", "defense", "echouage")


@dataclass(frozen=True)
class GeometrieNavire:
    """Ce que l'examen des contacts sait d'un navire : contour (repère navire), dimensions, C_b, masse (kg)."""

    contour: tuple[tuple[float, float], ...]
    Lpp: float
    B: float
    d: float
    C_b: float
    masse: float

    @classmethod
    def depuis_navire(cls, donnees: dict) -> GeometrieNavire:
        dimensions = donnees["dimensions"]
        masse = float(donnees["masse"]["masse_volumique_eau"]) * float(dimensions["deplacement_volume"])
        return cls(contour_coque(donnees), float(dimensions["Lpp"]), float(dimensions["B"]), float(dimensions["d"]),
                   coefficient_bloc(donnees), masse)


def _cause(cle: str) -> str:
    return cle.split(":", 1)[0]


def _fini(*valeurs: float) -> bool:
    return all(math.isfinite(v) for v in valeurs)


class ControleurContacts:
    """Examen des contacts de tous les navires d'un monde (voir l'en-tête) ; paramètres seulement."""

    def __init__(self, navires: Mapping[str, GeometrieNavire]) -> None:
        self.navires = dict(navires)

    def examiner(self, pas: int, etats: Mapping[str, EtatNavire], envs: Mapping[str, EnvironnementLocal],
                 liberes: frozenset[str] | set[str] = frozenset()) -> tuple[dict[str, EtatNavire], list[dict]]:
        """(nouveaux états des navires dont l'état discret change, événements) au début du pas `pas`."""
        noms, presents, figeants, bouees, appuis = self.releves(etats, envs)
        return self._decider(pas, etats, liberes, noms, presents, figeants, bouees, appuis)

    def releves(self, etats: Mapping[str, EtatNavire], envs: Mapping[str, EnvironnementLocal]) -> tuple:
        """(noms examinés, contacts présents {navire: {clé: détail}}, clés qui figent, bouées touchées, appuis sur
        les défenses) : relevé sans décision (aussi pour refuser un exercice dont un navire est au contact au départ)."""
        contours: dict[str, list[tuple[float, float]]] = {}
        boites: dict[str, tuple[float, float, float, float]] = {}
        for nom, etat in etats.items():
            geometrie = self.navires.get(nom)
            n, e, psi = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
            if geometrie is None or not _fini(n, e, psi):
                continue
            contours[nom] = points_plan(geometrie.contour, n, e, psi)
            boites[nom] = boite(contours[nom])

        # Contacts présents de chaque navire : clé → détails ; « figeants » : ceux qui figent.
        presents: dict[str, dict[str, dict[str, Any]]] = {nom: {} for nom in contours}
        figeants: dict[str, set[str]] = {nom: set() for nom in contours}
        bouees: dict[str, dict[str, tuple[float, float]]] = {nom: {} for nom in contours}
        appuis: dict[str, dict[str, tuple[float, float, float]]] = {nom: {} for nom in contours}  # défense → (δ, E, vn)

        for nom, points in contours.items():
            etat, geometrie, env = etats[nom], self.navires[nom], envs.get(nom)
            if env is None:
                continue
            if "fige" in etat.discrets:
                continue          # immobile : seul l'abordage (plus bas) le concerne encore, comme obstacle
            fond = self._echouage(etat, geometrie, env)
            if fond is not None:
                presents[nom]["echouage"] = fond
                figeants[nom].add("echouage")
            for obstacle in obstacles_atteints(points, getattr(env, "obstacles", ())):
                if obstacle.genre == BOUEE:
                    if distance_point_polygone(obstacle.a, points) < obstacle.rayon:
                        bouees[nom].setdefault(obstacle.nom, obstacle.a)
                    continue
                obstacle, delta, point = contact_ouvrage(points, obstacle)
                if point is None:
                    continue
                vn, ve = vitesse_point(etat, point)
                approche = -(vn * obstacle.normale[0] + ve * obstacle.normale[1])
                if obstacle.genre == DEFENSE:
                    energie = energie_defense(obstacle, delta, geometrie.masse)
                    ancien = appuis[nom].get(obstacle.nom)
                    if ancien is None or delta > ancien[0]:
                        appuis[nom][obstacle.nom] = (delta, energie, approche)
                    if energie > obstacle.energie_nominale:
                        cle = f"defense:{obstacle.nom}"
                        presents[nom][cle] = {"cause": "defense", "objet": obstacle.nom, "point": point,
                                              "vitesse_normale": approche, "energie": energie}
                        figeants[nom].add(cle)
                elif obstacle.genre == OUVRAGE:
                    cle = f"ouvrage:{obstacle.nom}"
                    detail = {"cause": "ouvrage", "objet": obstacle.nom, "point": point, "vitesse_normale": approche,
                              "energie": 0.5 * geometrie.masse * max(approche, 0.0) ** 2}
                    if cle not in presents[nom] or approche > presents[nom][cle]["vitesse_normale"]:
                        presents[nom][cle] = detail
                    if approche > V_SEUIL_OUVRAGE:
                        figeants[nom].add(cle)

        noms = list(contours)
        for i, nom in enumerate(noms):
            for autre in noms[i + 1:]:
                if boites_disjointes(boites[nom], boites[autre]):
                    continue
                if not polygones_se_coupent(contours[nom], contours[autre]):
                    continue
                a, b = etats[nom], etats[autre]
                relative = self._vitesse_relative(a, b)
                for x, y in ((nom, autre), (autre, nom)):
                    etat_x = etats[x]
                    point = (float(etat_x.eta[0]), float(etat_x.eta[1]))
                    presents[x][f"abordage:{y}"] = {"cause": "abordage", "objet": y, "point": point,
                                                    "vitesse_normale": relative,
                                                    "energie": 0.5 * self.navires[x].masse * relative ** 2}
                    figeants[x].add(f"abordage:{y}")
        return noms, presents, figeants, bouees, appuis

    def _decider(self, pas, etats, liberes, noms, presents, figeants, bouees, appuis
                 ) -> tuple[dict[str, EtatNavire], list[dict]]:
        nouveaux: dict[str, EtatNavire] = {}
        evenements: list[dict] = []
        for nom in noms:
            etat = etats[nom]
            if "fige" in etat.discrets:
                continue
            discrets = dict(etat.discrets)
            fige = False
            if nom in liberes:
                degagement = set(presents[nom])
                retenus: list[str] = []
            else:
                degagement = set(discrets.get("degagement", ())) & set(presents[nom])
                retenus = [cle for cle in figeants[nom] if cle not in set(discrets.get("degagement", ()))]
            if discrets.get("quai"):         # 0.31.0 : navire de trafic à quai : aucun ouvrage ne le fige
                retenus = [cle for cle in retenus if _cause(cle) != "ouvrage"]
            if degagement:
                discrets["degagement"] = sorted(degagement)
            else:
                discrets.pop("degagement", None)
            if retenus:
                cle = min(retenus, key=lambda c: (PRIORITE.index(_cause(c)), c))
                detail = presents[nom][cle]
                point = detail["point"]
                discrets["fige"] = {"cause": detail["cause"], "objet": detail["objet"], "pas": int(pas),
                                    "n": float(point[0]), "e": float(point[1]),
                                    "vitesse_normale": float(detail["vitesse_normale"]),
                                    "energie": float(detail["energie"])}
                discrets.pop("degagement", None)
                discrets.pop("bouees", None)
                discrets.pop("defenses", None)
                evenements.append({"pas": int(pas), "navire": nom, "genre": "figeage", **{
                    cle_: valeur for cle_, valeur in discrets["fige"].items() if cle_ != "pas"}})
                fige = True
            else:
                self._episodes(pas, nom, discrets, bouees[nom], appuis[nom], evenements)
            if discrets != etat.discrets:
                nu = np.zeros(6) if fige else etat.nu
                nouveaux[nom] = EtatNavire(etat.eta, nu, etat.actionneurs, discrets, etat.aleas)
        return nouveaux, evenements

    @staticmethod
    def _episodes(pas: int, nom: str, discrets: dict, bouees: dict[str, tuple[float, float]],
                  appuis: dict[str, tuple[float, float, float]], evenements: list[dict]) -> None:
        """Bouées touchées (événement à l'entrée en contact) et appuis sur les défenses (événement à la fin de
        l'appui : énergie maximale, vitesse d'approche du premier pas), suivis dans les états discrets."""
        avant = list(discrets.get("bouees", ()))
        for bouee, (n, e) in bouees.items():
            if bouee not in avant:
                evenements.append({"pas": int(pas), "navire": nom, "genre": "bouee", "objet": bouee,
                                   "n": float(n), "e": float(e)})
        if bouees:
            discrets["bouees"] = sorted(bouees)
        else:
            discrets.pop("bouees", None)
        suivis = {cle: list(valeur) for cle, valeur in discrets.get("defenses", {}).items()}
        for defense, (_delta, energie, approche) in appuis.items():
            if defense in suivis:
                suivis[defense][1] = max(suivis[defense][1], float(energie))
            else:
                suivis[defense] = [float(approche), float(energie)]
        for defense in sorted(set(suivis) - set(appuis)):
            approche, energie = suivis.pop(defense)
            evenements.append({"pas": int(pas), "navire": nom, "genre": "defense", "objet": defense,
                               "vitesse_normale": approche, "energie": energie})
        if suivis:
            discrets["defenses"] = suivis
        else:
            discrets.pop("defenses", None)

    @staticmethod
    def _echouage(etat: EtatNavire, geometrie: GeometrieNavire, env: EnvironnementLocal) -> dict | None:
        hauteurs = env.hauteurs_eau
        if not all(math.isfinite(h) for h in hauteurs.tolist()):
            return None
        psi, phi = float(etat.eta[5]), float(etat.eta[3])
        u, v = float(etat.nu[0]), float(etat.nu[1])
        courant = env.courant_milieu
        c, s = math.cos(psi), math.sin(psi)
        u_r = u - (float(courant[0]) * c + float(courant[1]) * s)
        v_r = v - (-float(courant[0]) * s + float(courant[1]) * c)
        vitesse = math.hypot(u_r, v_r)
        if not math.isfinite(vitesse):
            return None
        fond = grandeurs_fond(hauteurs, vitesse, 0.0, geometrie.d, geometrie.C_b)
        if fond is None:
            return None
        demi = 0.5 * geometrie.B
        y = np.array((0.0, 0.0, 0.0, -demi, demi))            # POINTS_CARENE : avant, milieu, arrière, bâbord, tribord
        if env.hauteurs_contour is not None and not etat.discrets.get("quai"):    # trafic à quai : comme pour l'ouvrage
            hauteurs = np.concatenate((hauteurs, env.hauteurs_contour))
            y = np.concatenate((y, points_contour(geometrie.contour)[1]))
        hsq = hauteurs - geometrie.d - fond["squat"] - np.maximum(y * math.sin(phi), 0.0)
        k = int(np.argmin(hsq))
        if hsq[k] >= 0.0:
            return None
        n, e = float(etat.eta[0]), float(etat.eta[1])
        vitesse_fond = math.hypot(u, v)
        return {"cause": "echouage", "objet": f"fond de {hauteurs[k]:.1f} m", "point": (n, e),
                "vitesse_normale": vitesse_fond, "energie": 0.5 * geometrie.masse * vitesse_fond ** 2}

    @staticmethod
    def _vitesse_relative(a: EtatNavire, b: EtatNavire) -> float:
        def fond(etat: EtatNavire) -> tuple[float, float]:
            psi, u, v = float(etat.eta[5]), float(etat.nu[0]), float(etat.nu[1])
            return u * math.cos(psi) - v * math.sin(psi), u * math.sin(psi) + v * math.cos(psi)
        (an, ae), (bn, be) = fond(a), fond(b)
        return math.hypot(an - bn, ae - be)
