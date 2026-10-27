# ETDEL © 2026 — exercice : scénario chargé, zone, navires à leur état initial, monde prêt à tourner (§ 10.1)
"""Construction d'un exercice à partir d'un scénario de la bibliothèque (§ 10.1).

Un exercice réunit la zone (plan de calcul, terres, balises), le monde (pas fixe, § 4.8) et, pour chaque navire du
scénario, son modèle physique et ce qu'un poste doit savoir pour le commander : commandes, bornes, transmetteur
(message « navires » du protocole v0). `pytheas.serveur.boucle.BouclePhysique` le fait ensuite avancer.

État initial de chaque navire, en route droite établie (conditions du banc d'essais, § 5.13) :
- position : (lat, lon) du scénario → (n, e) par le plan de calcul de la zone ; cap grille ψ_g = cap vrai − γ,
  γ convergence des méridiens au point de départ (§ 4.7), ramené dans [0, 2π[ ;
- vitesse relative à l'eau : u_r = vitesse demandée, v_r = r = 0 ; vitesse fond = celle-ci plus le courant au départ
  (voir plus bas ; eau calme : vitesse fond = vitesse surface) ;
- régime « autopropulsion » : celui du point d'autopropulsion à la vitesse demandée, barre nulle (u̇ = 0,
  `pytheas.banc_essais.manoeuvres.point_autopropulsion`) ; régime imposé (regime_tr_min) : tel quel ;
  vitesse nulle en « autopropulsion » : navire au repos, régime 0 ;
- actionneurs (barre réelle de chaque safran) établis sous les ordres initiaux, la vitesse tenue constante
  (`etablir_actionneurs`). Avec une barre initiale non nulle, l'état n'est pas un équilibre : le navire entre en
  giration dès le premier pas, comme au banc.
Les ordres initiaux (barre, régime) sont déposés par `Monde.recevoir` avant le premier pas : appliqués au début du
pas 0 et journalisés avec son numéro, comme tout ordre (§ 4.8).

Navire à hélices nommées et propulseurs latéraux (0.5.0, ferry bi-hélice ; noms des commandes, développement de
« regime » et bornage : `pytheas.serveur.commandes`). Ordres initiaux, une valeur par ligne d'arbres et par
propulseur, jamais « regime » tel quel :
- lignes d'arbres : regime_tr_min ou « autopropulsion » (point d'autopropulsion à vitesse_noeuds, le même régime
  ordonné à toutes les lignes) donnent le même régime à toutes ; regimes_tr_min = { babord = …, tribord = … } donne
  celui de chaque ligne, toutes les lignes nommées du navire exigées (une ligne stoppée s'écrit = 0.0) ; une ligne
  seule en marche ou deux régimes différents ne font pas un équilibre : le navire évolue dès le premier pas ;
- propulseurs : propulseurs = { etrave = … } (fraction du régime maximal, de −1 à +1, > 0 poussant vers tribord),
  0 pour un propulseur absent de la table ; la poussée réelle est établie sous l'ordre au départ, comme la barre.

Environnement : le monde reçoit le fournisseur d'environnement de l'exercice (`fournisseur_environnement`, seul
endroit qui le choisit) et les réglages initiaux de la section [environnement] du scénario (vent et courant
uniformes, calme par défaut ; nœuds et degrés vrais du fichier → m/s et radians). Le fournisseur est un objet
picklable : le prédicteur de manœuvre le transmet tel quel à son processus ouvrier, qui calcule donc avec le même
environnement que le monde. C'est `EnvironnementUniforme` (`pytheas.serveur.environnement`) : le vent et le courant
réglés, les mêmes partout, convertis du vrai vers le repère de calcul par la convergence à la position du navire ;
eau profonde de la masse volumique de la zone. Une profondeur finie déclarée par la zone n'agit pas encore (petits
fonds : J5 et au-delà). Aucun sous-système ne tire d'aléa en J1b : la graine du scénario est gardée dans l'exercice
pour les générateurs de l'environnement (§ 4.8), à partir de J7 (rafales).

Courant au départ : vitesse_noeuds est une vitesse surface. Le navire part en équilibre dans la masse d'eau (§ 5.2 :
en courant uniforme, le mouvement relatif à l'eau est celui de l'eau calme) : sa vitesse fond est la vitesse
relative à l'eau de la route droite établie plus le courant au milieu que donne le fournisseur à sa position de
départ, exprimé dans le repère navire ; le point d'autopropulsion se cherche en eau calme. Le vent n'entre pas dans
l'état initial : le navire y répond dès le premier pas (dérive, perte de vitesse), limite connue de J1b.

Commandes d'un navire : « barre » s'il a un module safrans, « regime » s'il a un module machine (contrat des
commandes de `pytheas.serveur.physique`), plus « regime_<nom> » par hélice nommée et « propulseur_<nom> » par
propulseur latéral commandable (`commandes.commandes_modele`). Bornes : barre à ±barre_max (le plus petit des
[[safrans]]), régimes dans [regime_min, regime_max] avec regime_min = 0 (marche arrière : J4) et regime_max de
[transmetteur], propulseurs dans [−1, 1]. Un navire non joué sans [transmetteur] a pour régime maximal son plus
grand régime de départ.

Refus (ErreurBibliotheque, message en clair) : fichier absent ou mal formé, modèle physique incomplet, navire joué
sans [transmetteur], navire hors de l'emprise ou à terre au départ (étrave, arrière, flancs ou milieu), barre
au-delà de barre_max, régime au-delà de regime_max, accélération hors de ]0, ACCELERATION_MAX] ; regimes_tr_min
pour un navire sans hélice nommée, ou qui omet une ligne d'arbres ou en nomme une que le navire n'a pas ;
propulseurs qui nomment un propulseur que le navire ne commande pas ; valeurs hors de leur domaine (vérifiées aussi
par `lire_scenario`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from pytheas.banc_essais.manoeuvres import NOEUD, etablir_actionneurs, point_autopropulsion
from pytheas.commun.bibliotheque import ErreurBibliotheque, chemin_navire, lire_navire, lire_scenario
from pytheas.commun.protocole import ORDRE_PROPULSEUR_MAX, angle_0_2pi
from pytheas.commun.types import Commandes, EnvironnementLocal, EtatNavire, ReglagesEnvironnement
from pytheas.commun.zone import Zone, charger_zone
from pytheas.serveur import commandes as commandes_serveur
from pytheas.serveur.boucle import ACCELERATION_MAX
from pytheas.serveur.environnement import EnvironnementUniforme
from pytheas.serveur.integrateur import ModeleNavire, matrice_rotation
from pytheas.serveur.monde import PAS_NOMINAL, FournisseurEnvironnement, Monde
from pytheas.serveur.navire import modele_depuis_navire

REGIME_MIN = 0.0          # tr/s : positions en avant seulement (marche arrière : J4)


@dataclass
class NavireExercice:
    """Un navire de l'exercice : modèle physique, données de navire.toml et ce qu'un poste doit savoir."""

    nom: str                          # identifiant dans l'exercice (« propre »)
    modele_bibliotheque: str          # navire de la bibliothèque (« kvlcc2 »)
    donnees: dict                     # navire.toml lu
    modele: ModeleNavire
    joue: bool
    barre_max: float                  # rad
    vitesse_barre: float              # rad/s
    regime_min: float                 # tr/s
    regime_max: float                 # tr/s
    transmetteur: tuple[dict, ...]    # ({"position": str, "libelle": str, "regime": tr/s}, ...), régime croissant
    # ("barre", "regime") ; navire à hélices nommées et propulseurs (0.5.0) : puis « regime_<nom> » par hélice et
    # « propulseur_<nom> » par propulseur commandable (`commandes.commandes_modele`).
    commandes: tuple[str, ...]

    def bornes(self) -> dict[str, tuple[float, float]]:
        """Intervalle permis de chaque commande du navire (SI ; propulseurs : fraction de −1 à +1) :
        `pytheas.serveur.commandes.bornes_commandes`, celles du serveur réseau."""
        return commandes_serveur.bornes_commandes(self)

    def borner(self, ordres: Mapping[str, float]) -> dict[str, float]:
        """Ordres développés (« regime » en « regime_<nom> » pour un navire à hélices nommées) puis ramenés dans leurs
        bornes (barre à ±barre_max, régimes à [regime_min, regime_max], propulseurs à [−1, 1]) :
        `pytheas.serveur.commandes.borner_ordres`, comme le serveur réseau.

        KeyError (argument : nom de la commande) pour une commande que le navire n'a pas ; ValueError pour une
        valeur qui n'est pas un nombre fini. Rien n'est retenu si un seul ordre est refusé.
        """
        return commandes_serveur.borner_ordres(self, ordres)

    def description(self) -> dict:
        """Une entrée du message « navires » du protocole v0 (SI : m, rad, rad/s, tr/s)."""
        identite, dimensions = self.donnees["identite"], self.donnees["dimensions"]
        return {
            "nom": self.nom,
            "modele": self.modele_bibliotheque,
            "titre": identite["nom"],
            "type_navire": identite.get("type", ""),
            "joue": self.joue,
            "Lpp": float(dimensions["Lpp"]),
            "B": float(dimensions["B"]),
            "d": float(dimensions["d"]),
            "nombre_safrans": len(self.donnees.get("safrans", [])),
            "barre_max": self.barre_max,
            "vitesse_barre": self.vitesse_barre,
            "nombre_helices": len(self.donnees.get("helices", [])),
            "regime_min": self.regime_min,
            "regime_max": self.regime_max,
            "transmetteur": [dict(position) for position in self.transmetteur],
            "commandes": list(self.commandes),
        }


@dataclass
class Exercice:
    """Exercice prêt à tourner : zone, monde (navires à leur état initial, ordres initiaux déposés), navires."""

    nom: str                              # nom du scénario (fichier sans extension, « essai_libre »)
    titre: str
    graine: int                           # § 4.8
    acceleration: float                   # initiale
    pause: bool                           # initiale
    zone: Zone
    monde: Monde
    navires: dict[str, NavireExercice]    # dans l'ordre du scénario
    navire_joue: str

    def message_navires(self) -> dict:
        """Message « navires » complet, celui que publie le serveur réseau (`commandes.message_navires` : hélices
        nommées et propulseurs en plus de `NavireExercice.description` pour un navire qui en a)."""
        return commandes_serveur.message_navires(self)


def fournisseur_environnement(zone: Zone) -> FournisseurEnvironnement:
    """Fournisseur d'environnement d'un exercice dans cette zone (picklable, voir l'en-tête du module)."""
    return EnvironnementUniforme.depuis_zone(zone)


def reglages_scenario(section: Mapping[str, float]) -> ReglagesEnvironnement:
    """Réglages initiaux de la section [environnement] lue par lire_scenario (nœuds, degrés vrais), en SI."""
    return ReglagesEnvironnement(
        vent_vitesse=section["vent_noeuds"] * NOEUD,
        vent_direction=math.radians(section["vent_direction_deg"]),
        courant_vitesse=section["courant_noeuds"] * NOEUD,
        courant_direction=math.radians(section["courant_direction_deg"]),
    )


def charger_exercice(scenario: str | Path, zone: str | Path | None = None) -> Exercice:
    """Exercice du scénario `scenario` (nom dans la bibliothèque ou chemin d'un .toml).

    `zone` (nom ou chemin) remplace la zone du scénario. ErreurBibliotheque si un fichier est absent ou si le
    scénario est incohérent avec la zone ou les navires.
    """
    chemin = Path(scenario)
    nom = chemin.stem if chemin.suffix == ".toml" else str(scenario)
    donnees = lire_scenario(scenario)
    simulation = donnees["simulation"]
    if simulation["acceleration"] > ACCELERATION_MAX:
        raise ErreurBibliotheque(f"scénario « {nom} » : [simulation] acceleration = {simulation['acceleration']:g} "
                                 f"hors de ]0, {ACCELERATION_MAX:g}]")
    zone_exercice = charger_zone(simulation["zone"] if zone is None else zone)
    environnement = EnvironnementLocal(masse_volumique_eau=zone_exercice.masse_volumique_eau)
    monde = Monde(dt=PAS_NOMINAL, environnement=fournisseur_environnement(zone_exercice),
                  reglages_environnement=reglages_scenario(donnees["environnement"]))

    navires: dict[str, NavireExercice] = {}
    for description in donnees["navires"]:
        navire, etat, ordres = _preparer_navire(nom, description, zone_exercice, environnement, monde)
        monde.ajouter_navire(navire.nom, navire.modele, etat)
        if ordres:
            monde.recevoir(navire.nom, ordres)
        navires[navire.nom] = navire
    navire_joue = next(nom_navire for nom_navire, navire in navires.items() if navire.joue)
    return Exercice(
        nom=nom,
        titre=donnees["identite"]["nom"],
        graine=simulation["graine"],
        acceleration=float(simulation["acceleration"]),
        pause=simulation["pause"],
        zone=zone_exercice,
        monde=monde,
        navires=navires,
        navire_joue=navire_joue,
    )


def _preparer_navire(scenario: str, description: dict, zone: Zone, environnement: EnvironnementLocal,
                     monde: Monde) -> tuple[NavireExercice, EtatNavire, dict[str, float]]:
    """(navire de l'exercice, état initial, ordres initiaux) d'une entrée [[navires]] du scénario.

    `environnement` : eau calme de la zone, où se cherche le point d'autopropulsion (mouvement relatif à l'eau) ;
    le courant du départ vient du fournisseur et des réglages initiaux du monde.
    """
    dt = monde.dt
    nom, modele_bibliotheque = description["nom"], description["modele"]
    lieu = f"scénario « {scenario} », navire « {nom} » ({modele_bibliotheque})"
    donnees = lire_navire(modele_bibliotheque)
    try:
        modele = modele_depuis_navire(donnees)
    except KeyError as erreur:
        raise ErreurBibliotheque(f"{lieu} : modèle physique incomplet, clé {erreur.args[0]!r} absente "
                                 f"de {chemin_navire(modele_bibliotheque)}") from erreur
    except (ValueError, TypeError) as erreur:
        raise ErreurBibliotheque(f"{lieu} : modèle physique incomplet ({erreur})") from erreur
    joue = description["joue"]
    if joue and "transmetteur" not in donnees:
        raise ErreurBibliotheque(f"{lieu} : un navire joué doit avoir une section [transmetteur] dans "
                                 f"{chemin_navire(modele_bibliotheque)}")

    commandes = commandes_serveur.commandes_modele(modele)
    # Lignes d'arbres que commande « regime_<nom> » (hélices nommées et module machine) ; () : « regime » seul.
    lignes = tuple(nom for nom in modele.noms_helices if commandes_serveur.commande_regime(nom) in commandes)
    propulseurs = commandes_serveur.propulseurs_commandables(modele)
    safrans = donnees.get("safrans", []) if "barre" in commandes else []
    # Mêmes lectures que le module safrans, qui a déjà validé ces clés en construisant le modèle.
    barre_max = min((math.radians(float(s["barre_max_deg"])) for s in safrans), default=0.0)
    vitesse_barre = min((math.radians(float(s["vitesse_barre_deg_s"])) for s in safrans), default=0.0)

    # Ordres initiaux.
    barre = math.radians(description["barre_deg"])
    if abs(barre) > barre_max:
        raise ErreurBibliotheque(f"{lieu} : barre_deg = {description['barre_deg']:g} au-delà de "
                                 f"±{math.degrees(barre_max):g}° (barre maximale du navire)")
    vitesse = description["vitesse_noeuds"] * NOEUD
    # Régime de chaque ligne d'arbres ({"": régime} pour un navire sans hélice nommée), en tr/s.
    if "regimes_tr_min" in description:
        if not lignes:
            raise ErreurBibliotheque(f"{lieu} : regimes_tr_min impossible, le navire n'a pas d'hélice nommée "
                                     "([[helices]] nom) : utiliser regime_tr_min")
        par_ligne = _table_de_noms(lieu, "regimes_tr_min", description["regimes_tr_min"], lignes, "", 0.0, math.inf)
        manquantes = [nom for nom in lignes if nom not in par_ligne]
        if manquantes:
            raise ErreurBibliotheque(f"{lieu} : regimes_tr_min sans le régime de la ligne d'arbres "
                                     f"{', '.join(manquantes)} (une entrée par ligne : {', '.join(lignes)})")
        regimes = {nom: par_ligne[nom] / 60.0 for nom in lignes}
    else:
        if "regime_tr_min" in description:
            regime = description["regime_tr_min"] / 60.0
        elif vitesse > 0.0:
            regime = _regime_autopropulsion(lieu, modele, donnees, commandes, lignes, vitesse, environnement, dt)
        else:
            regime = 0.0
        regimes = dict.fromkeys(lignes or ("",), regime)
    if any(regime > 0.0 for regime in regimes.values()) and "regime" not in commandes:
        raise ErreurBibliotheque(f"{lieu} : régime demandé, mais le navire n'a pas de machine")
    ordres_propulseurs = _table_de_noms(lieu, "propulseurs", description.get("propulseurs", {}), propulseurs,
                                        "propulseur latéral commandable ([[propulseurs]] et module "
                                        f"{commandes_serveur.MODULE_PROPULSEURS})", -ORDRE_PROPULSEUR_MAX,
                                        ORDRE_PROPULSEUR_MAX)

    if "transmetteur" in donnees:
        section = donnees["transmetteur"]
        transmetteur = tuple({"position": position["position"], "libelle": position["libelle"],
                              "regime": position["regime_tr_min"] / 60.0} for position in section["positions"])
        regime_max = section["regime_max_tr_min"] / 60.0
    else:
        transmetteur, regime_max = (), max(regimes.values())
    for ligne, regime in regimes.items():
        if regime > regime_max:
            ligne = f" de la ligne d'arbres {ligne}" if ligne else ""
            raise ErreurBibliotheque(f"{lieu} : régime de départ{ligne} {regime * 60.0:.2f} tr/min au-delà du "
                                     f"régime maximal {regime_max * 60.0:.2f} tr/min de [transmetteur]")

    # Position et cap.
    lat, lon = description["lat"], description["lon"]
    n, e = zone.plan.vers_plan(lat, lon)
    cap_grille = angle_0_2pi(math.radians(description["cap_vrai_deg"] - float(zone.plan.convergence(lat, lon))))
    position = f"{lat:.7f}, {lon:.7f}"
    if not zone.dans_emprise(n, e):
        raise ErreurBibliotheque(f"{lieu} : position de départ ({position}) hors de l'emprise de la zone "
                                 f"« {zone.nom} » (n = {n:.0f} m, e = {e:.0f} m)")
    dimensions = donnees["dimensions"]
    for point, (n_point, e_point) in _points_carene(n, e, cap_grille, dimensions["Lpp"], dimensions["B"]).items():
        if zone.a_terre(n_point, e_point):
            raise ErreurBibliotheque(f"{lieu} : {point} à terre au départ ({position}, zone « {zone.nom} »)")

    ordres = {"barre": barre} if "barre" in commandes else {}
    if "regime" in commandes:       # navire à hélices nommées : un ordre par ligne, jamais « regime » tel quel
        ordres.update({commandes_serveur.commande_regime(nom): regimes[nom] for nom in lignes} if lignes
                      else {"regime": regimes[""]})
    ordres.update({commandes_serveur.commande_propulseur(nom): ordres_propulseurs.get(nom, 0.0)
                   for nom in propulseurs})
    eta = (n, e, 0.0, 0.0, 0.0, cap_grille)
    # Vitesse fond : vitesse relative à l'eau de la route droite établie, plus le courant au milieu (repère navire).
    dans_l_eau = modele.etat_initial(eta=eta, nu=(vitesse, 0.0, 0.0, 0.0, 0.0, 0.0))
    env_depart, _ = monde.environnement(nom, dans_l_eau, monde.numero_pas, monde.reglages_environnement)
    nu_c = matrice_rotation(0.0, 0.0, cap_grille).T @ np.asarray(env_depart.courant_milieu, dtype=float)
    depart = modele.etat_initial(eta=eta, nu=(vitesse + float(nu_c[0]), float(nu_c[1]), float(nu_c[2]),
                                              0.0, 0.0, 0.0))
    etat = etablir_actionneurs(modele, depart, Commandes(ordres), env_depart, dt)
    navire = NavireExercice(
        nom=nom,
        modele_bibliotheque=modele_bibliotheque,
        donnees=donnees,
        modele=modele,
        joue=joue,
        barre_max=barre_max,
        vitesse_barre=vitesse_barre,
        regime_min=REGIME_MIN if "regime" in commandes else 0.0,
        regime_max=regime_max if "regime" in commandes else 0.0,
        transmetteur=transmetteur,
        commandes=commandes,
    )
    return navire, etat, ordres


def _table_de_noms(lieu: str, cle: str, table: Any, noms: tuple[str, ...], sans: str, bas: float,
                   haut: float) -> dict[str, float]:
    """Table { nom = nombre } d'une entrée [[navires]] (regimes_tr_min, propulseurs) : noms parmi ceux du navire,
    nombres finis dans [bas, haut]. Forme et domaine sont déjà vérifiés par lire_scenario ; contrôlés ici aussi pour
    une entrée qui ne vient pas d'un fichier."""
    if not isinstance(table, Mapping):
        raise ErreurBibliotheque(f"{lieu} : {cle} doit être une table {{ nom = nombre, … }}")
    if table and not noms:
        raise ErreurBibliotheque(f"{lieu} : {cle} impossible, le navire n'a pas de {sans}")
    valeurs: dict[str, float] = {}
    for nom, valeur in table.items():
        if nom not in noms:
            raise ErreurBibliotheque(f"{lieu} : {cle} : « {nom} » inconnu du navire ({', '.join(noms)})")
        if (isinstance(valeur, bool) or not isinstance(valeur, (int, float)) or not math.isfinite(valeur)
                or not bas <= valeur <= haut):
            intervalle = f"[{bas:g}, {haut:g}]" if math.isfinite(haut) else f"[{bas:g}, +∞["
            raise ErreurBibliotheque(f"{lieu} : {cle}.{nom} = {valeur!r} : nombre de {intervalle} attendu")
        valeurs[nom] = float(valeur)
    return valeurs


def _regime_autopropulsion(lieu: str, modele: ModeleNavire, donnees: dict, commandes: tuple[str, ...],
                           lignes: tuple[str, ...], vitesse: float, environnement: EnvironnementLocal,
                           dt: float) -> float:
    """Régime (tr/s) du point d'autopropulsion à `vitesse` (m/s), barre nulle (point_autopropulsion du banc), le même
    régime ordonné à chaque ligne d'arbres nommée de `lignes` (ordres « regime_<nom> »)."""
    if "regime" not in commandes:
        raise ErreurBibliotheque(f"{lieu} : regime = \"autopropulsion\" impossible, le navire n'a pas de machine")
    diametre = donnees.get("helices", [{}])[0].get("D_P", 1.0)
    try:
        point = point_autopropulsion(modele, vitesse, regime_depart=vitesse / diametre, env=environnement, dt=dt,
                                     helices=lignes)
    except (ValueError, RuntimeError) as erreur:
        raise ErreurBibliotheque(f"{lieu} : point d'autopropulsion introuvable à {vitesse / NOEUD:g} nœuds "
                                 f"({erreur})") from erreur
    return point.regime


def _points_carene(n: float, e: float, cap_grille: float, Lpp: float, B: float) -> dict[str, tuple[float, float]]:
    """Milieu, étrave, arrière et flancs au milieu du navire dans le plan de calcul : (n, e) de chaque point."""
    cos_psi, sin_psi = math.cos(cap_grille), math.sin(cap_grille)
    repere_navire = {"le milieu": (0.0, 0.0), "l'étrave": (0.5 * Lpp, 0.0), "l'arrière": (-0.5 * Lpp, 0.0),
                     "le flanc bâbord": (0.0, -0.5 * B), "le flanc tribord": (0.0, 0.5 * B)}
    return {point: (n + x * cos_psi - y * sin_psi, e + x * sin_psi + y * cos_psi)
            for point, (x, y) in repere_navire.items()}
