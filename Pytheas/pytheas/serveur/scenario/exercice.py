# ETDEL © 2026 — exercice : scénario chargé, zone, navires à leur état initial, monde prêt à tourner (§ 10.1)
"""Construction d'un exercice à partir d'un scénario de la bibliothèque (§ 10.1).

Un exercice réunit la zone (plan de calcul, terres, balises), le monde (pas fixe, § 4.8) et, pour chaque navire du
scénario, son modèle physique et ce qu'un poste doit savoir pour le commander : commandes, bornes, transmetteur
(message « navires » du protocole v0). `pytheas.serveur.boucle.BouclePhysique` le fait ensuite avancer.

État initial de chaque navire joué (0.18.0 : un PNJ est cinématique, voir PNJ plus bas), en route droite établie
(conditions du banc d'essais, § 5.13) :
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
  0 pour un propulseur absent de la table ; la poussée réelle est établie sous l'ordre au départ, comme la barre ;
  0.15.2 : navire à mode requis des propulseurs (E-Flexer), aucun propulseur en service au départ, ordre non nul refusé.

Navire à hélices à pas variable (0.6.0, ferry classe E-Flexer ; lignes que commande « pas_<nom> ») : chaque ligne
embrayée tourne à son régime constant (navire.toml), le scénario donne le pas, fraction du pas maximal P_D_max de
pas_min de la ligne (J4 : [[helices]] pas_min, pas inversé ; 0 sans lui) à PAS_MAX. Ordres initiaux, une valeur par
pièce nommée, jamais « pas » ni « barre » tels quels (le serveur les développe à la réception ; ici, ils vont aussi
directement au modèle pour établir les actionneurs) :
- pas = { babord = …, tribord = … } : pas ordonné de chaque ligne, toutes les lignes à pas variable exigées ;
- J4, machine à modes (« mode_<nom> » parmi les commandes : « pas_<nom> » y est la position du levier, de −1 à
  +1) : mode = "combine" ou "manoeuvre" (facultatif ; défaut : le mode par défaut de la machine, sans ordre de mode),
  le même à toutes les lignes, ordre « mode_<nom> » de chaque ligne (MODE_COMBINE 0, MODE_MANOEUVRE 1) ; pas = { … }
  y donne le levier de chaque ligne ; regime = "autopropulsion" : en mode manœuvre, le pas du point d'autopropulsion
  (cherché avec la machine à régime imposé, levier = pas en avant) ; en mode combiné, le levier du point
  d'autopropulsion, cherché par dichotomie avec la machine réelle (`_levier_autopropulsion`) ; mode refusé pour un
  navire dont la machine n'a pas de mode ;
- regime = "autopropulsion" : à vitesse_noeuds > 0, le pas du point d'autopropulsion (u̇ = 0, barre nulle,
  propulseurs stoppés : `point_autopropulsion_pas` du banc d'essais), le même à chaque ligne embrayée ; pas nul aux
  lignes en drapeau ; à l'arrêt, pas nul partout. Une vitesse que le pas maximal ne tient pas (limite de charge
  comprise) est refusée ;
- drapeaux = { babord = 1 } (1 ou true : ligne débrayée, hélice en drapeau ; 0 ou false : embrayée), facultatif,
  0 pour une ligne absente de la table ; ordre « drapeau_<nom> » de chaque ligne qui en a un ;
- regime_tr_min et regimes_tr_min sont refusés (le régime d'une ligne à pas variable n'est pas un ordre) ;
- barre : safrans nommés et commandés un à un (« barre_<nom> » parmi les commandes) : la barre de départ à
  chacun ; sinon « barre », comme avant.
Les pas réels (actionneurs du navire) sont établis sous les ordres au départ, comme la barre. Une ligne seule, ou des
pas différents, ne font pas un équilibre : le navire évolue dès le premier pas. Transmetteur d'un tel navire :
positions publiées avec leur « pas » (fraction) et le régime constant (« regime », tr/s).

Machine (J4) : le modèle du jeu prend la machine réelle du navire ([machine.dynamique] de navire.toml, mise à la place
de [machine] par `machine.avec_machine_dynamique` ; transmetteur : crans arrière de [transmetteur] positions_arriere,
publiés avant les crans avant, arrière toute en tête). Le point d'autopropulsion se cherche avec la machine à régime
imposé ([machine], celle du banc J1 : au point d'équilibre, la machine réelle tourne au régime ordonné), sauf en
mode combiné. Au départ, la machine est mise en service sous les ordres initiaux (`machine.etablir_machine` : régime
réel, bouteilles d'air pleines, séquence en marche), puis les actionneurs sont établis comme avant.

Environnement : le monde reçoit le fournisseur d'environnement de l'exercice (`fournisseur_environnement`, seul
endroit qui le choisit) et les réglages initiaux de la section [environnement] du scénario (vent et courant
uniformes, calme par défaut ; nœuds et degrés vrais du fichier → m/s et radians). Le fournisseur est un objet
picklable. C'est
`EnvironnementUniforme` (`pytheas.serveur.environnement`) : le vent et le courant
réglés, les mêmes partout, convertis du vrai vers le repère de calcul par la convergence à la position du navire ;
masse volumique de la zone ; J5 : hauteurs d'eau de la zone (bathymétrie ou profondeur unique) aux points de carène de
chaque navire, déclaré au fournisseur (`declarer_navire`) ; un navire dont un point de carène a moins d'eau que son
tirant d'eau au départ est refusé (échoué) ; le point d'autopropulsion se cherche dans l'eau calme du départ, avec
ses hauteurs d'eau (petits fonds compris).

Aléas (§ 4.8) : un générateur par sous-système et par navire, créé et tiré par `pytheas.commun.aleas` (graine du
scénario, nom du navire, sous-système) : « rafales » (raies tirées par le fournisseur à la déclaration du navire),
« mouvements » (mouvements illustratifs d'un PNJ). Leurs états sont dans `EtatNavire.aleas`. « livree » (livrée
« hasard ») est tiré une fois avant que le navire existe : il ne décide que de l'apparence et n'a pas d'état gardé.

Modules désactivés (§ 4.5) : `regler_modules_desactives` écarte des modules de forces de tous les navires des
exercices construits ensuite par ce processus (option --sans-module du serveur, notée dans session.json).

Courant au départ : vitesse_noeuds est une vitesse surface. Le navire part en équilibre dans la masse d'eau (§ 5.2 :
en courant uniforme, le mouvement relatif à l'eau est celui de l'eau calme) : sa vitesse fond est la vitesse
relative à l'eau de la route droite établie plus le courant au milieu que donne le fournisseur à sa position de
départ, exprimé dans le repère navire ; le point d'autopropulsion se cherche en eau calme. Le vent n'entre pas dans
l'état initial : le navire y répond dès le premier pas (dérive, perte de vitesse), limite connue de J1b.

Commandes d'un navire : « barre » s'il a un module safrans, « regime » s'il a un module machine (contrat des
commandes de `pytheas.serveur.physique`), plus « regime_<nom> » par hélice nommée et « propulseur_<nom> » par
propulseur latéral commandable ; 0.6.0 : « barre_<nom> » par safran nommé, « pas », « pas_<nom> » et
« drapeau_<nom> » au lieu des régimes pour un navire à pas variable, « propulseur » à partir de deux propulseurs
(liste : `commandes.commandes_modele` ; J4 : « mode », « mode_<nom> » d'une machine à modes). Bornes : barre à
±barre_max (le plus petit des [[safrans]]), régimes dans [regime_min, regime_max] avec regime_max de [transmetteur]
(navire à pas variable : son régime constant) et regime_min (J4, marche arrière) : [transmetteur] regime_min_tr_min,
à défaut le plus petit régime des positions s'il est négatif, sinon 0 (navire à pas variable : 0, la marche arrière
se fait au pas) ; pas de chaque ligne dans [`commandes.borne_basse_pas`, PAS_MAX] (−1, levier, pour une machine à
modes), propulseurs dans [−1, 1]. Un navire non joué sans [transmetteur] a pour régime maximal son plus grand régime
de départ (navire à pas variable : le régime constant de ses lignes) et pour régime minimal le plus petit, s'il est
négatif.

Cabines et contacts (J6a) : chaque navire joué a sa cabine (`NavireExercice.cabine`, [[navires]] cabine du scénario,
« Cabine <i> » par défaut : `lire_scenario`) ; un exercice peut n'avoir aucun navire joué (`navire_joue` ""). Le monde
reçoit l'examinateur des contacts (`pytheas.serveur.contacts`, géométrie de chaque navire) ; un exercice dont un navire
serait au contact dès le départ (coques qui se coupent, ouvrage ou défense touchés) est refusé.

Refus (ErreurBibliotheque, message en clair) : fichier absent ou mal formé, modèle physique incomplet, navire joué
sans [transmetteur], navire hors de l'emprise ou à terre au départ (étrave, arrière, flancs ou milieu), barre
au-delà de barre_max, régime hors de [regime_min, regime_max], pas sous le pas_min de sa ligne, accélération hors de
]0, ACCELERATION_MAX] ; regimes_tr_min pour un navire sans hélice nommée, ou qui omet une ligne d'arbres ou en nomme
une que le navire n'a pas ; propulseurs qui nomment un propulseur que le navire ne commande pas ; pas ou drapeaux
pour un navire sans hélice à pas variable, pas qui omet une ligne, pas ou drapeau d'une ligne inconnue,
regime_tr_min ou regimes_tr_min pour un navire à pas variable, pas et regime ensemble, autopropulsion en marche
toutes lignes en drapeau ou hors d'atteinte ; valeurs hors de leur domaine (vérifiées aussi par `lire_scenario`).

PNJ (0.18.0, J10 ; décision d'ETDEL du 02/11/2026 : PNJ cinématiques) : les navires non joués sont des PNJ
(`Monde.pnj`) : le serveur tient leurs feux et leurs marques (`feux_navire.feux_pnj`, nuit tirée du soleil à l'heure
d'éclairage : `Monde.nuit`) ; ils ne suivent pas la physique (`trafic.cinematique`) : ni point d'autopropulsion, ni
établissement des actionneurs, ni ordres initiaux, ni évaluation de module ; chacun reçoit ses paramètres cinématiques
(`cinematique.parametres_cinematiques`, tirés de navire.toml), un état de départ cinématique (position, cap, vitesse
fond du scénario dans l'axe ; mouvements illustratifs tirés du générateur « mouvements » du navire, mer établie au
vent du départ) et, s'il en a une ([navires.route] du scénario, points en WGS84 convertis dans le plan de calcul), sa
route dès le pas 0 (`discrets["route"]`, état de départ, sans journal : le scénario la porte) et son statut de
navigation (0.26.0, `[[navires]] statut` : `discrets["statut"]`, absent par défaut ; « peche » refusé à un navire sans
feux de pêche, `controler_statuts`) ; 0.31.0 : statut « a_quai » : le navire est posé contre sa face de quai par
`accoster` avant le contrôle de position (scénario, ajout en direct : refait à l'identique au chargement), à
l'arrêt, `discrets["quai"]` (aucun ouvrage ne le fige ni ne le refuse au départ). Une livrée se change en place (`changer_livree`). Le modèle du navire
(`ModeleNavire`) est construit comme pour un navire joué (description, commandes, actionneurs nuls) mais jamais
évalué. Livrée (`[[navires]] livree`) : "" (celle de [apparence]), le nom d'une livrée du modèle, ou "hasard" : tirage
déterministe (`resoudre_livrees` : générateur « livree » du navire ; les navires d'un même modèle prennent des livrées
différentes tant qu'il en reste). `preparer_pnj` prépare un PNJ ajouté en direct (`Monde.ajouter_en_direct`), en
quelques millisecondes. `charger_exercice(..., pnj_physiques=True)` (rejeu d'une session antérieure à la 0.18.0) : les
navires non joués sont préparés et intégrés comme en 0.17.0 (point d'autopropulsion, RK4), sans feux automatiques."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field, replace
from functools import lru_cache
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable, Mapping

import numpy as np

from pytheas.banc_essais.manoeuvres import (
    INDICE_U, NOEUD, PasInsuffisant, etablir_actionneurs, point_autopropulsion, point_autopropulsion_pas,
)
from pytheas.commun.aleas import creer_aleas, tirer_uniforme
from pytheas.commun.bibliotheque import (
    DEBUT_DEFAUT, NAVIRES_REMPLACES, ErreurBibliotheque, chemin_navire, lire_navire, lire_scenario,
)
from pytheas.commun.bibliotheque import REGIME_AUTOPROPULSION
from pytheas.commun.soleil import lire_date, position_soleil
from pytheas.commun.protocole import (
    FIN_ROUTE_DEFAUT, LIVREE_HASARD, lire_route,
    MODE_COMBINE, MODE_MANOEUVRE, MODES_PAS_VARIABLE, ORDRE_PAS_MAX, ORDRE_PAS_MIN, ORDRE_PROPULSEUR_MAX, angle_0_2pi,
    INSTRUMENTS,
)
from pytheas.commun.types import (
    BORDURE_ZONE_DEFAUT, FACTEUR_RAFALE_NUL, NUAGES_DEFAUT, PLUIE_DEFAUT, VISIBILITE_DEFAUT, Commandes,
    EnvironnementLocal, EtatNavire, ReglagesEnvironnement, ZoneEnvironnement,
)
from pytheas.commun.geo import EPOQUE_WMM, FIN_WMM, PlanMonde, declinaison_wmm
from pytheas.commun.zone import Zone, charger_zone
from pytheas.serveur import commandes as commandes_serveur
from pytheas.serveur.boucle import ACCELERATION_MAX
from pytheas.serveur.contacts import ControleurContacts, GeometrieNavire
from pytheas.serveur.commandes import noms_feux, noms_livrees
from pytheas.serveur.feux_navire import HAUTEUR_COUCHER, STATUT_PECHE, genre_peche
from pytheas.serveur.monde import DepotPnj, etat_depuis_journal, etat_journal
from pytheas.serveur.trafic.cinematique import (
    CLE_ETAT as CLE_ROUTE, CLE_MOUVEMENTS, CLE_QUAI, CLE_STATUT, STATUT_A_QUAI, etat_depart, hauteur_significative,
    mouvements_initiaux, parametres_cinematiques, route_initiale,
)
from pytheas.serveur.environnement import EnvironnementUniforme
from pytheas.serveur.environnement.champs import EnvironnementZone, fournisseur_j12
from pytheas.serveur.environnement.rafales import FACTEUR_RAFALE_DEFAUT
from pytheas.serveur.environnement.uniforme import points_carene
from pytheas.serveur.physique.petits_fonds import coefficient_bloc
from pytheas.serveur.integrateur import ModeleNavire, evaluer, matrice_rotation
from pytheas.serveur.monde import PAS_NOMINAL, FournisseurEnvironnement, Monde
from pytheas.serveur.navire import ddl_navire, modele_depuis_navire
from pytheas.serveur.pilote import parametres_fiche
from pytheas.serveur.capteurs import annee_decimale, coefficients_deviation, declinaison_zone
from pytheas.serveur.physique import ordonner
from pytheas.serveur.physique.contact import (
    DEFENSE, OUVRAGE, boite, boites_disjointes, contour_coque, dimensions_contour, contact_ouvrage, distance_point_polygone,
    points_plan, polygones_se_coupent,
)
from pytheas.serveur.physique.machine import avec_machine_dynamique, etablir_machine

REGIME_MIN = 0.0          # tr/s : régime minimal d'un navire sans marche arrière (J4 : regime_min du transmetteur)
# Pas de départ d'une ligne à pas variable, fraction du pas maximal P_D_max : les bornes de l'ordre du protocole ;
# J4 : la borne basse de chaque ligne est `commandes.borne_basse_pas` (−1 : levier d'une machine à modes).
# Dichotomie du levier d'autopropulsion en mode combiné (J4) : itérations, intervalle final.
ITERATIONS_LEVIER = 40
TOLERANCE_LEVIER = 1e-9
PAS_MIN = ORDRE_PAS_MIN
PAS_MAX = ORDRE_PAS_MAX
SOUS_SYSTEME_LIVREE = "livree"       # générateur de la livrée « hasard » de chaque navire (§ 4.8)
# 0.31.0 : navire de trafic à quai (`accoster`).
PAS_ECART_QUAI = 0.01      # m ; ESTIME : résolution de la recherche, sans portée nautique
# m ; ESTIME : tolérance numérique, sans portée nautique (écrasement d'arrondi mesuré : 1,3·10⁻¹⁰ m contre une face
# alignée sur celle du quai)
TOLERANCE_FACE = 1e-3
ECART_QUAI_MAX = 5.0       # m ; valeur d'ETDEL du 17/11/2026 : écart maximal entre un navire à quai et la face

_modules_desactives: tuple[str, ...] = ()


def regler_modules_desactives(noms: Iterable[str]) -> None:
    """§ 4.5 : modules de forces écartés de tous les navires des exercices construits ensuite (essais, débogage) ;
    ValueError pour un nom inconnu du registre."""
    global _modules_desactives
    noms = tuple(noms)
    ordonner((), noms)
    _modules_desactives = noms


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
    # ({"position": str, "libelle": str, "regime": tr/s}, ...), régime croissant (J4 : crans arrière, négatifs, en
    # tête) ; navire à pas variable (0.6.0) : plus "pas" (fraction de P_D_max, croissant), "regime" étant le régime
    # constant des lignes.
    transmetteur: tuple[dict, ...]
    # ("barre", "regime") ; navire à hélices nommées et propulseurs (0.5.0) : puis « regime_<nom> » par hélice et
    # « propulseur_<nom> » par propulseur commandable (`commandes.commandes_modele`).
    commandes: tuple[str, ...]
    # J6a : cabine à laquelle le navire est attribué (« Cabine 1 »…) ; "" pour un navire non joué.
    cabine: str = ""
    # 0.16.0 (J9a) : instruments en service sur le navire ([[navires]] instruments du scénario ; défaut : tous).
    instruments: tuple[str, ...] = INSTRUMENTS
    # 0.18.0 (J10) : livrée nommée appliquée ("" : celle de [apparence]), résolue (jamais « hasard »).
    livree: str = ""
    nom_ais: str = ""             # nom propre à l'exercice ([[navires]] nom_ais) ; "" : celui du modèle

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
            "titre": self.nom_ais or identite["nom"],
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

    def passerelle(self) -> dict | None:
        """Passerelle et silhouette du navire (J12a, `passerelle` du message « navires ») ; None sans
        [postes_de_vue] ni [silhouette] dans navire.toml."""
        vue, silhouette = self.donnees.get("postes_de_vue"), self.donnees.get("silhouette")
        if vue is None or silhouette is None:
            return None
        passerelle = {"x": float(vue["x"]), "y_aileron": float(vue["y_aileron"]),
                      "hauteur_oeil": float(vue["hauteur_oeil"]),
                      **{cle: float(silhouette[cle]) for cle in ("L_OA", "franc_bord", "chateau_arriere",
                                                                "chateau_avant", "chateau_hauteur")}}
        for plage in ("plage_avant", "plage_arriere"):      # J7 : plages de manœuvre, si navire.toml les déclare
            if f"x_{plage}" in vue:
                passerelle[plage] = {"x": float(vue[f"x_{plage}"]), "hauteur_oeil": float(vue[f"hauteur_{plage}"])}
                if f"x_borde_{plage}" in vue:               # 0.15.1 : points de vue au bordé
                    passerelle[plage]["borde"] = {"x": float(vue[f"x_borde_{plage}"]),
                                                  "y": float(vue[f"y_borde_{plage}"])}
        return passerelle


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
    navire_joue: str                      # premier navire joué ; "" s'il n'y en a pas (J6a)
    # J12a : date et heure UTC du pas 0 (éclairage des vues : position du soleil publiée dans l'état).
    debut: datetime = field(default_factory=lambda: lire_date(DEBUT_DEFAUT))

    def message_navires(self) -> dict:
        """Message « navires » complet, celui que publie le serveur réseau (`commandes.message_navires` : hélices
        nommées et propulseurs en plus de `NavireExercice.description` pour un navire qui en a)."""
        return commandes_serveur.message_navires(self)


@dataclass(frozen=True)
class ConvergenceZone:
    """0.15.1 : convergence des méridiens γ (rad) au point (n, e) du plan de calcul de la zone : cap vrai = cap grille
    + γ (§ 4.7), mesure du compas du pilote automatique. Objet figé et picklable, fonction pure."""

    plan: PlanMonde

    def __call__(self, n: float, e: float) -> float:
        lat, lon = self.plan.vers_wgs84(n, e)
        return float(np.radians(np.ravel(self.plan.convergence(lat, lon))[0]))


MAILLE_VARIATION = 1000.0   # m : la variation se prend au nœud le plus proche d'une grille de 1 km du plan de calcul


@dataclass(frozen=True)
class VariationZone:
    """Variation magnétique (déclinaison, rad, > 0 Est) du modèle WMM2025 (`geo.declinaison_wmm`) au point (n, e) du
    plan de calcul, à l'année décimale `annee` du début de l'exercice, pour une zone sans `[magnetisme]`. Prise au nœud
    le plus proche d'une grille de MAILLE_VARIATION : fonction de la seule position (rejeu au bit près), calcul mis en
    cache (≈ 80 µs par nœud) ; au plus 0,005 °/km de gradient sur la Manche, soit moins de 0,004° d'écart au point.
    Objet figé et picklable, fonction pure."""

    plan: PlanMonde
    annee: float

    def __call__(self, n: float, e: float) -> float:
        if not (math.isfinite(n) and math.isfinite(e)):
            return math.nan                     # position non finie : propagée au cap, comme avant
        return _variation_noeud(self.plan, self.annee, round(n / MAILLE_VARIATION), round(e / MAILLE_VARIATION))


@lru_cache(maxsize=4096)
def _variation_noeud(plan: PlanMonde, annee: float, i: int, j: int) -> float:
    lat, lon = plan.vers_wgs84(i * MAILLE_VARIATION, j * MAILLE_VARIATION)
    return math.radians(declinaison_wmm(float(lat), float(lon), annee))


def fournisseur_environnement(zone: Zone, debut: datetime | None = None, graine: int = 0,
                              environnement_j12: bool = False, reglages_maree: dict | None = None
                              ) -> FournisseurEnvironnement:
    """Fournisseur d'environnement d'un exercice dans cette zone (picklable, voir l'en-tête du module) ; J12 (0.22.0) :
    marée, courants de marée, zones, rafales et berges (`environnement.champs.EnvironnementZone`), sinon celui des
    versions antérieures (rejeu d'une session antérieure à la 0.22.0). 0.29.0 : `reglages_maree`, clés de marée
    d'un monde de [environnement] (`bibliotheque.CLES_MAREE_MONDE`)."""
    if environnement_j12:
        return fournisseur_j12(zone, debut if debut is not None else lire_date(DEBUT_DEFAUT), int(graine),
                               PAS_NOMINAL, reglages_maree=reglages_maree)
    return EnvironnementUniforme.depuis_zone(zone)


def reglages_scenario(section: Mapping[str, Any], environnement_j12: bool = False) -> ReglagesEnvironnement:
    """Réglages initiaux de la section [environnement] lue par lire_scenario (nœuds, degrés vrais), en SI ; J12 :
    facteur de rafale ([environnement] rafales, défaut FACTEUR_RAFALE_DEFAUT ; aucune rafale au rejeu d'une session
    antérieure à la 0.22.0)."""
    facteur = section.get("rafales", FACTEUR_RAFALE_DEFAUT) if environnement_j12 else FACTEUR_RAFALE_NUL
    return ReglagesEnvironnement(
        vent_vitesse=section["vent_noeuds"] * NOEUD,
        vent_direction=math.radians(section["vent_direction_deg"]),
        courant_vitesse=section["courant_noeuds"] * NOEUD,
        courant_direction=math.radians(section["courant_direction_deg"]),
        visibilite=section.get("visibilite_milles", VISIBILITE_DEFAUT / 1852.0) * 1852.0,
        nuages=section.get("nuages", NUAGES_DEFAUT),
        pluie=section.get("pluie", PLUIE_DEFAUT),
        facteur_rafale=float(facteur),
        portes_forcees=frozenset(section.get("portes_forcees", ())),
    )


def verifier_portes_forcees(monde: Monde) -> None:
    """0.29.0 : ErreurBibliotheque si le scénario force une porte que le monde de la zone ne porte pas (ou si la zone
    n'a aucune porte)."""
    connues = {q.id for q in getattr(getattr(monde.environnement, "monde", None), "portes", ())}
    inconnues = sorted(set(monde.portes_forcees) - connues)
    if inconnues:
        raise ErreurBibliotheque("[environnement] portes_forcees : porte(s) inconnue(s) de la zone : "
                                 + ", ".join(inconnues))


def zone_environnement(zone: Mapping[str, Any]) -> ZoneEnvironnement:
    """J12 : zone d'environnement d'une table [[environnement.zones]] lue par lire_scenario (nœuds, degrés vrais,
    milles) ou d'un message `zones` du protocole mis à la même forme, en SI."""
    def vitesse(cle):
        return None if cle not in zone else float(zone[cle]) * NOEUD

    def angle(cle):
        return None if cle not in zone else math.radians(float(zone[cle]))

    return ZoneEnvironnement(
        nom=str(zone["nom"]), points=tuple((float(lat), float(lon)) for lat, lon in zone["points"]),
        vent_vitesse=vitesse("vent_noeuds"), vent_direction=angle("vent_direction_deg"),
        courant_vitesse=vitesse("courant_noeuds"), courant_direction=angle("courant_direction_deg"),
        visibilite=None if "visibilite_milles" not in zone else float(zone["visibilite_milles"]) * 1852.0,
        facteur_rafale=None if "rafales" not in zone else float(zone["rafales"]),
        bordure=float(zone.get("bordure_m", BORDURE_ZONE_DEFAUT)))


def table_zone_environnement(zone: ZoneEnvironnement) -> dict[str, Any]:
    """J12 : table [[environnement.zones]] (scénario écrit par la salle) d'une zone d'environnement."""
    table: dict[str, Any] = {"nom": zone.nom, "points": [[lat, lon] for lat, lon in zone.points]}
    if zone.vent_vitesse is not None:
        table["vent_noeuds"] = round(zone.vent_vitesse / NOEUD, 2)
        table["vent_direction_deg"] = round(math.degrees(zone.vent_direction or 0.0) % 360.0, 1)
    if zone.courant_vitesse is not None:
        table["courant_noeuds"] = round(zone.courant_vitesse / NOEUD, 2)
        table["courant_direction_deg"] = round(math.degrees(zone.courant_direction or 0.0) % 360.0, 1)
    if zone.visibilite is not None:
        table["visibilite_milles"] = round(zone.visibilite / 1852.0, 3)
    if zone.facteur_rafale is not None:
        table["rafales"] = round(zone.facteur_rafale, 3)
    if zone.bordure != BORDURE_ZONE_DEFAUT:
        table["bordure_m"] = round(zone.bordure, 1)
    return table


def charger_exercice(scenario: str | Path, zone: str | Path | None = None, apercu: bool = False,
                     pnj_physiques: bool = False, environnement_j12: bool = True,
                     debut: datetime | None = None) -> Exercice:
    """Exercice du scénario `scenario` (nom dans la bibliothèque ou chemin d'un .toml).

    `zone` (nom ou chemin) remplace la zone du scénario. ErreurBibliotheque si un fichier est absent ou si le
    scénario est incohérent avec la zone ou les navires.

    `apercu` (J6a, préparation au poste instructeur) : mêmes contrôles et mêmes positions, caps et vitesses de départ,
    mais sans la recherche du point d'autopropulsion ni l'établissement des actionneurs (régimes et pas nuls) : quelques
    centièmes de seconde au lieu de plusieurs secondes pour l'E-Flexer. Un aperçu sert à montrer la situation de départ
    pendant la préparation ; il ne tourne jamais (le lancement reconstruit l'exercice complet).

    `pnj_physiques` (0.18.0, rejeu d'une session antérieure) : navires non joués physiques, comme en 0.17.0.

    `environnement_j12` (0.22.0) : environnement de la zone (marée prédite à la date de l'exercice, courants de marée,
    zones de l'instructeur, rafales, profil de berge : `environnement.champs`) ; faux au rejeu d'une session antérieure
    à la 0.22.0 : environnement uniforme et marée fixe, comme alors.

    `debut` (0.22.0) : date et heure UTC du début de l'exercice à la place de [simulation] debut (option --debut du
    serveur, notée dans session.json et reprise par le rejeu) : marée, courants, soleil, Lune et nuit la suivent.
    """
    chemin = Path(scenario)
    nom = chemin.stem if chemin.suffix == ".toml" else str(scenario)
    donnees = lire_scenario(scenario)
    simulation = donnees["simulation"]
    if simulation["acceleration"] > ACCELERATION_MAX:
        raise ErreurBibliotheque(f"scénario « {nom} » : [simulation] acceleration = {simulation['acceleration']:g} "
                                 f"hors de ]0, {ACCELERATION_MAX:g}]")
    zone_exercice = charger_zone(simulation["zone"] if zone is None else zone)
    if "maree_m" in donnees["environnement"]:          # 0.19.0 (J11) : marée fixe du scénario
        zone_exercice = zone_exercice.avec_maree(donnees["environnement"]["maree_m"])
    environnement = EnvironnementLocal(masse_volumique_eau=zone_exercice.masse_volumique_eau)
    debut = lire_date(simulation.get("debut", DEBUT_DEFAUT)) if debut is None else debut
    monde = Monde(dt=PAS_NOMINAL,
                  environnement=fournisseur_environnement(zone_exercice, debut, int(simulation["graine"]),
                                                          environnement_j12, donnees["environnement"]),
                  reglages_environnement=reglages_scenario(donnees["environnement"], environnement_j12))
    verifier_portes_forcees(monde)
    if environnement_j12:                              # J12 : zones d'environnement du scénario, sans rampe
        monde.zones_environnement = tuple(zone_environnement(z) for z in donnees["environnement"].get("zones", []))

    navires: dict[str, NavireExercice] = {}
    livrees = resoudre_livrees(donnees["navires"], int(simulation["graine"]))
    reglages = monde.reglages_environnement
    for description in donnees["navires"]:
        cinematique = not description["joue"] and not pnj_physiques
        navire, etat, ordres = _preparer_navire(nom, description, zone_exercice, environnement, monde, apercu,
                                                cinematique=cinematique)
        navire.livree = livrees.get(navire.nom, "")
        if cinematique:                # 0.18.0 : PNJ cinématique (feux et marques tenus par le serveur)
            monde.pnj.add(navire.nom)
            monde.noms_feux[navire.nom] = noms_feux(navire)
            parametres = parametres_cinematiques(navire.donnees)
            monde.parametres_cinematiques[navire.nom] = parametres
            route = (route_scenario(description["route"], zone_exercice) if description.get("route") is not None
                     else None)
            etat = _etat_pnj(navire, etat, parametres, int(simulation["graine"]), reglages, route,
                             description.get("statut", ""))
        monde.ajouter_navire(navire.nom, navire.modele, etat)
        # 0.15.1 : pilote automatique (Lpp, barre maximale du navire, gain et contre-barre de sa fiche).
        monde.parametres_pilote[navire.nom] = parametres_fiche(navire.donnees, navire.barre_max)
        if ordres:
            monde.recevoir(navire.nom, ordres)
        navires[navire.nom] = navire
    navire_joue = next((nom_navire for nom_navire, navire in navires.items() if navire.joue), "")
    # J6a : contacts (§ 5.10) ; aucun contact qui fige au départ (navires qui se touchent, sur un ouvrage, échoués).
    monde.contacts = ControleurContacts({nom_navire: GeometrieNavire.depuis_navire(navire.donnees)
                                         for nom_navire, navire in navires.items()})
    monde.convergence = ConvergenceZone(zone_exercice.plan)          # 0.15.1 : compas du pilote automatique
    # 0.16.0 : compas magnétique (capteurs et pilote sur compas) : déclinaison de la zone à la date du début de
    # l'exercice ([magnetisme] de zone.toml), déviation de chaque navire ([compas] de navire.toml). Zone sans
    # [magnetisme] (monde manche) : variation du modèle WMM2025 à la position de chaque navire (`VariationZone`).
    annee = annee_decimale(debut)
    declinaison = declinaison_zone(zone_exercice.magnetisme, annee)
    if not zone_exercice.magnetisme:
        monde.variation = VariationZone(zone_exercice.plan, annee)
        if not EPOQUE_WMM <= annee < FIN_WMM and not apercu:
            print(f"variation magnétique : {debut:%d/%m/%Y} hors de la validité du modèle WMM2025 ({EPOQUE_WMM:g} à "
                  f"{FIN_WMM:g}), extrapolée par sa variation séculaire", file=sys.stderr, flush=True)
    monde.magnetisme = {nom_navire: (declinaison, coefficients_deviation(navire.donnees.get("compas")))
                        for nom_navire, navire in navires.items()}
    monde.instruments = {nom_navire: navire.instruments for nom_navire, navire in navires.items()}   # pilote
    _verifier_contacts_depart(nom, monde)
    monde.nuit = NuitZone(debut, float(zone_exercice.plan.lat0), float(zone_exercice.plan.lon0))      # 0.18.0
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
        debut=debut,
    )


@dataclass(frozen=True)
class NuitZone:
    """0.18.0 : nuit (soleil sous HAUTEUR_COUCHER au centre de la zone) à `heure` s d'éclairage après le début de
    l'exercice ; objet figé et picklable, fonction pure (feux des PNJ)."""

    debut: datetime
    lat: float
    lon: float

    def __call__(self, heure: float) -> bool:
        if not math.isfinite(heure):
            return False
        hauteur, _ = position_soleil(self.debut + timedelta(seconds=float(heure)), self.lat, self.lon)
        return hauteur < HAUTEUR_COUCHER


def _etat_pnj(navire: NavireExercice, etat: EtatNavire, parametres: Any, graine: int,
              reglages: ReglagesEnvironnement, route: Mapping[str, Any] | None, statut: str) -> EtatNavire:
    """0.18.0 : état de départ cinématique d'un PNJ (position et cap grille de `etat`, vitesse fond dans l'axe) :
    mouvements illustratifs tirés du générateur « mouvements » du navire (ajouté aux générateurs de `etat`), mer
    établie au vent `reglages` ; route (None : sans route) ; 0.26.0 : statut de navigation ("" : par défaut, sans
    clé)."""
    controler_statuts(navire, statut, route)
    mouvements, aleas = mouvements_initiaux(graine, navire.nom, hauteur_significative(float(reglages.vent_vitesse)))
    discrets: dict[str, Any] = {CLE_MOUVEMENTS: mouvements}
    if route is not None:
        discrets[CLE_ROUTE] = route_initiale(route)
    if statut:
        discrets[CLE_STATUT] = statut
    if statut == STATUT_A_QUAI:          # 0.31.0 : posé contre sa face par `accoster` (`_preparer_navire`)
        discrets[CLE_QUAI] = True
    return etat_depart(len(navire.modele.variables), float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5]),
                       float(etat.nu[0]), parametres, discrets, float(reglages.vent_direction),
                       {**etat.aleas, **aleas})


def route_scenario(section: Mapping[str, Any], zone: Zone) -> dict[str, Any]:
    """0.18.0 : route canonique (protocole, plan de calcul, SI) d'une table [navires.route] du scénario (WGS84, nœuds,
    degrés), déjà vérifiée par `lire_scenario`."""
    points = []
    for point in section["points"]:
        n, e = zone.plan.vers_plan(float(point["lat"]), float(point["lon"]))
        points.append({"n": float(n), "e": float(e),
                       "vitesse": float(point["vitesse_noeuds"]) * NOEUD if "vitesse_noeuds" in point else None,
                       "attente": float(point.get("attente_s", 0.0)),
                       "rayon": float(point["rayon_m"]) if "rayon_m" in point else None,
                       "barre": math.radians(float(point["barre_deg"])) if "barre_deg" in point else None,
                       "statut": point.get("statut")})
    return lire_route({"points": points, "vitesse": float(section["vitesse_noeuds"]) * NOEUD,
                       "depart": float(section["depart_s"]) if "depart_s" in section else None,
                       "fin": section.get("fin", FIN_ROUTE_DEFAUT)})


def section_route(route: Mapping[str, Any], zone: Zone) -> dict[str, Any]:
    """0.18.0 : table [navires.route] du scénario (WGS84, nœuds, degrés) d'une route canonique (inverse de
    `route_scenario`, à l'arrondi de la conversion près)."""
    points = []
    for point in route["points"]:
        lat, lon = zone.plan.vers_wgs84(float(point["n"]), float(point["e"]))
        table: dict[str, Any] = {"lat": float(lat), "lon": float(lon)}
        if point.get("vitesse") is not None:
            table["vitesse_noeuds"] = float(point["vitesse"]) / NOEUD
        if float(point.get("attente", 0.0)):
            table["attente_s"] = float(point["attente"])
        if point.get("rayon") is not None:
            table["rayon_m"] = float(point["rayon"])
        if point.get("barre") is not None:
            table["barre_deg"] = math.degrees(float(point["barre"]))
        if point.get(CLE_STATUT) is not None:
            table["statut"] = str(point[CLE_STATUT])
        points.append(table)
    section: dict[str, Any] = {"vitesse_noeuds": float(route["vitesse"]) / NOEUD,
                               "fin": str(route.get("fin", FIN_ROUTE_DEFAUT))}
    if route.get("depart") is not None:
        section["depart_s"] = float(route["depart"])
    section["points"] = points
    return section


def resoudre_livrees(navires: list[Mapping[str, Any]], graine: int) -> dict[str, str]:
    """0.18.0 : livrée appliquée à chaque navire (nom → livrée, "" : celle de [apparence]) : la livrée demandée si le
    modèle l'a ("" sinon) ; « hasard » : tirage déterministe (`_ordre_livrees`), parmi la livrée par défaut et les
    livrées nommées du modèle, sans reprendre une livrée déjà prise par un autre navire du même modèle tant qu'il en
    reste (deux PNJ d'un même modèle ne se ressemblent pas)."""
    resultat: dict[str, str] = {}
    pris: dict[str, set[str]] = {}
    for navire in navires:                    # livrées demandées par leur nom
        demande = str(navire.get("livree", "") or "")
        if demande == LIVREE_HASARD:
            continue
        noms = noms_livrees(lire_navire(navire["modele"]))
        livree = demande if demande in noms else ""
        resultat[navire["nom"]] = livree
        pris.setdefault(navire["modele"], set()).add(livree)
    for navire in navires:                    # livrées tirées, dans l'ordre du scénario
        if str(navire.get("livree", "") or "") != LIVREE_HASARD:
            continue
        modele = navire["modele"]
        ordre = _ordre_livrees(graine, navire["nom"], noms_livrees(lire_navire(modele)))
        resultat[navire["nom"]] = tirer_livree(ordre, pris.setdefault(modele, set()))
    return resultat


def _ordre_livrees(graine: int, nom: str, noms: Iterable[str]) -> list[str]:
    """Livrée par défaut ("") et livrées nommées du modèle, dans l'ordre tiré par le générateur « livree » du navire
    (graine de l'exercice, nom du navire, sous-système : § 4.8)."""
    choix = ["", *noms]
    u, _ = tirer_uniforme(creer_aleas(int(graine), nom, (SOUS_SYSTEME_LIVREE,)), SOUS_SYSTEME_LIVREE, len(choix))
    return [choix[int(i)] for i in np.argsort(u, kind="stable")]


def tirer_livree(ordre: list[str], prises: set[str]) -> str:
    """0.18.0 : première livrée de l'ordre tiré qui n'est pas déjà prise (toutes prises : on recommence), notée prise."""
    libres = [livree for livree in ordre if livree not in prises] or list(ordre)
    livree = libres[0] if libres else ""
    prises.add(livree)
    return livree


def changer_livree(exercice: Exercice, nom: str, livree: str) -> str:
    """0.26.0 (§ 9.4) : livrée du navire `nom` changée en place (publiée par le message navires suivant) ; rend la
    livrée appliquée. « hasard » : tirée parmi celles que n'ont ni lui ni les autres navires du même modèle.
    ErreurBibliotheque pour un navire ou une livrée inconnus."""
    navire = exercice.navires.get(nom)
    if navire is None:
        raise ErreurBibliotheque(f"navire inconnu : « {nom} »")
    noms = noms_livrees(navire.donnees)
    if livree == LIVREE_HASARD:
        prises = {autre.livree for autre in exercice.navires.values()
                  if autre.modele_bibliotheque == navire.modele_bibliotheque}
        livree = tirer_livree(_ordre_livrees(exercice.graine, nom, noms), prises)
    elif livree and livree not in noms:
        raise ErreurBibliotheque(f"navire « {nom} » : livrée inconnue « {livree} » du modèle "
                                 f"{navire.modele_bibliotheque}")
    navire.livree = livree
    return livree


def controler_statuts(navire: NavireExercice, statut: str, route: Mapping[str, Any] | None) -> None:
    """0.26.0 : statut « peche » (au départ ou à un point de la route) refusé pour un navire sans feux de pêche
    ([identite] peche) : ErreurBibliotheque."""
    statuts = [statut, *(point.get(CLE_STATUT) for point in (route or {}).get("points", ()))]
    if STATUT_PECHE in statuts and not genre_peche(navire.donnees):
        raise ErreurBibliotheque(f"navire « {navire.nom} » ({navire.modele_bibliotheque}) : statut « {STATUT_PECHE} » "
                                 "pour un navire sans feux de pêche ([identite] peche)")


def preparer_pnj(exercice: Exercice, navire: Mapping[str, Any]) -> tuple[DepotPnj, NavireExercice]:
    """0.18.0 : PNJ ajouté en direct (message pnj « ajouter », forme canonique : nom, modele, titre, n, e, cap vrai,
    vitesse, livree, route ; 0.26.0 : statut), cinématique : à sa vitesse (fond, dans l'axe) et à son cap, mouvements
    illustratifs tirés du générateur « mouvements » du navire, mer établie au vent retenu (`Monde.reglages_retenus`) ;
    quelques millisecondes (ni point d'autopropulsion ni évaluation de module). Livrée « hasard » tirée parmi celles que
    n'ont pas les navires présents du même modèle (`_ordre_livrees`). ErreurBibliotheque pour un modèle inconnu, une
    position hors de l'emprise, à terre ou échouée."""
    zone, monde = exercice.zone, exercice.monde
    nom, modele = str(navire["nom"]), str(navire["modele"])
    lat, lon = zone.plan.vers_wgs84(float(navire["n"]), float(navire["e"]))
    description = {"nom": nom, "modele": modele, "joue": False, "cabine": "", "lat": float(lat), "lon": float(lon),
                   "cap_vrai_deg": math.degrees(angle_0_2pi(float(navire["cap"]))) % 360.0,
                   "vitesse_noeuds": float(navire["vitesse"]) / NOEUD, "regime": REGIME_AUTOPROPULSION,
                   "barre_deg": 0.0, "statut": str(navire.get("statut", "") or ""),
                   "nom_ais": str(navire.get("nom_ais", "") or "")}
    environnement = EnvironnementLocal(masse_volumique_eau=zone.masse_volumique_eau)
    navire_ex, etat, ordres = _preparer_navire(exercice.nom, description, zone, environnement, monde,
                                               cinematique=True)
    livree = str(navire.get("livree", "") or "")
    noms = noms_livrees(navire_ex.donnees)
    if livree == LIVREE_HASARD:
        prises = {autre.livree for autre in exercice.navires.values() if autre.modele_bibliotheque == modele}
        livree = tirer_livree(_ordre_livrees(exercice.graine, nom, noms), prises)
    navire_ex.livree = livree if livree in noms else ""
    route = navire.get("route")
    parametres = parametres_cinematiques(navire_ex.donnees)
    etat = _etat_pnj(navire_ex, etat, parametres, int(exercice.graine), monde.reglages_retenus(),
                     lire_route(route) if route is not None else None, str(navire.get("statut", "") or ""))
    declinaison = next(iter(monde.magnetisme.values()), (0.0, ()))[0]
    journal = {"navire": {**dict(navire), "livree": navire_ex.livree}, "etat": etat_journal(etat),
               "ordres": {cle: float(valeur) for cle, valeur in ordres.items()}}
    return DepotPnj(nom=nom, modele=navire_ex.modele, etat=etat, ordres=dict(ordres),
                    parametres_pilote=parametres_fiche(navire_ex.donnees, navire_ex.barre_max),
                    parametres_cinematiques=parametres, geometrie=GeometrieNavire.depuis_navire(navire_ex.donnees),
                    magnetisme=(declinaison, coefficients_deviation(navire_ex.donnees.get("compas"))),
                    noms_feux=noms_feux(navire_ex), description=journal), navire_ex


def pnj_depuis_journal(exercice: Exercice, description: Mapping[str, Any]) -> tuple[DepotPnj, NavireExercice]:
    """0.18.0 (rejeu) : PNJ ajouté en direct relu du journal (`Monde.journal_pnj`) : navire reconstruit, état de départ
    et ordres journalisés, tels quels (au bit près ; paramètres cinématiques retirés de navire.toml)."""
    demande = dict(description["navire"])
    demande["modele"] = NAVIRES_REMPLACES.get(demande["modele"], demande["modele"])
    depot, navire = preparer_pnj(exercice, demande)
    return replace(depot, etat=etat_depuis_journal(description["etat"]),
                   ordres={cle: float(valeur) for cle, valeur in description["ordres"].items()},
                   description=description), navire


def _verifier_contacts_depart(scenario: str, monde: Monde) -> None:
    """ErreurBibliotheque si un navire est au contact au pas 0 (J6a) : coques qui se coupent, défense ou ouvrage
    touchés, échoué (aussi refusé navire par navire) ; une bouée touchée est admise ; 0.31.0 : un ouvrage touché par un
    navire de trafic à quai (`discrets["quai"]`) aussi."""
    envs = {nom: monde.environnement(nom, etat, monde.numero_pas, monde.reglages_environnement)[0]
            for nom, etat in monde.etats.items()}
    _, presents, _, _, appuis = monde.contacts.releves(monde.etats, envs)
    for nom in presents:
        quai = monde.etats[nom].discrets.get(CLE_QUAI)
        contacts = [f"{detail['cause']} : {detail['objet']}" for detail in presents[nom].values()
                    if not (quai and detail["cause"] == OUVRAGE)]
        contacts += [f"défense : {defense}" for defense in appuis[nom]]
        if contacts:
            raise ErreurBibliotheque(f"scénario « {scenario} », navire « {nom} » : contact au départ "
                                     f"({' ; '.join(sorted(set(contacts)))})")


def _preparer_navire(scenario: str, description: dict, zone: Zone, environnement: EnvironnementLocal,
                     monde: Monde, apercu: bool = False,
                     cinematique: bool = False) -> tuple[NavireExercice, EtatNavire, dict[str, float]]:
    """(navire de l'exercice, état initial, ordres initiaux) d'une entrée [[navires]] du scénario.

    `environnement` : eau calme de la zone, où se cherche le point d'autopropulsion (mouvement relatif à l'eau) ;
    le courant du départ vient du fournisseur et des réglages initiaux du monde.

    `cinematique` (0.18.0, PNJ) : mêmes contrôles (position, emprise, terre, fond), mais ni point d'autopropulsion, ni
    machine ni actionneurs établis, ni ordres (rendus vides) : état à la position et au cap grille du départ, vitesse
    du scénario en u (vitesse fond dans l'axe), le reste nul ; l'appelant en fait l'état cinématique.
    """
    apercu = apercu or cinematique
    dt = monde.dt
    nom, modele_bibliotheque = description["nom"], description["modele"]
    lieu = f"scénario « {scenario} », navire « {nom} » ({modele_bibliotheque})"
    donnees = lire_navire(modele_bibliotheque)
    nom_ais = str(description.get("nom_ais", "") or "").strip()
    if nom_ais:                          # partout où le navire porte son nom : AIS, instruments, coque
        donnees = {**donnees, "apparence": {**(donnees.get("apparence") or {}), "nom": nom_ais}}
    try:
        # J4 : machine réelle du jeu ; machine à régime imposé pour chercher le point d'autopropulsion.
        # J3 : degrés de liberté du navire ([roulis] ddl : 4DDL pour un navire joué qui a ses données de roulis).
        ddl = ddl_navire(donnees)
        modele = modele_depuis_navire(avec_machine_dynamique(donnees), ddl, _modules_desactives)
        modele_statique = (modele_depuis_navire(donnees, ddl, _modules_desactives)
                           if isinstance(donnees.get("machine"), dict)
                           and "dynamique" in donnees["machine"] else modele)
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
    # Lignes à pas variable (0.6.0, toujours nommées) : celles que commande « pas_<nom> » ; lignes qui se mettent en
    # drapeau : « drapeau_<nom> ».
    lignes_pas = tuple(nom for nom in modele.noms_helices if commandes_serveur.commande_pas(nom) in commandes)
    lignes_drapeau = tuple(nom for nom in modele.noms_helices
                           if commandes_serveur.commande_drapeau(nom) in commandes)
    propulseurs = commandes_serveur.propulseurs_commandables(modele)
    safrans = donnees.get("safrans", []) if "barre" in commandes else []
    # Mêmes lectures que le module safrans, qui a déjà validé ces clés en construisant le modèle.
    barre_max = min((math.radians(float(s["barre_max_deg"])) for s in safrans), default=0.0)
    vitesse_barre = min((math.radians(float(s["vitesse_barre_deg_s"])) for s in safrans), default=0.0)
    # Safrans commandés un à un (0.6.0, « barre_<nom> ») : la barre de départ va à chacun.
    barres = tuple(nom for nom in modele.noms_safrans if commandes_serveur.commande_barre(nom) in commandes)

    # Position et cap.
    lat, lon = description["lat"], description["lon"]
    n, e = zone.plan.vers_plan(lat, lon)
    cap_grille = angle_0_2pi(math.radians(description["cap_vrai_deg"] - float(zone.plan.convergence(lat, lon))))
    dimensions = donnees["dimensions"]
    # J12 : hauteurs d'eau à la marée du départ (fournisseur d'environnement de l'exercice).
    hauteurs_points = getattr(monde.environnement, "hauteurs_points", None)
    hauteurs_eau = (None if hauteurs_points is None
                    else (lambda pn, pe: hauteurs_points(monde.numero_pas, pn, pe)))
    a_quai = cinematique and description.get("statut") == STATUT_A_QUAI
    if a_quai:                          # 0.31.0 : navire de trafic posé contre sa face de quai
        n, e, cap_grille = accoster(zone, getattr(monde.environnement, "obstacles", ()), donnees, n, e, cap_grille,
                                    lieu, hauteurs_eau)
    hauteurs = controler_position(zone, dimensions, n, e, cap_grille, lieu, position=f"{lat:.7f}, {lon:.7f}",
                                  hauteurs_eau=hauteurs_eau)
    # J5 : hauteurs d'eau au départ ; le point d'autopropulsion se cherche dans cette eau (calme, même fond).
    if not zone.eau_profonde:
        environnement = EnvironnementLocal(hauteurs_eau=hauteurs,
                                           masse_volumique_eau=environnement.masse_volumique_eau)

    # Ordres initiaux.
    barre = math.radians(description["barre_deg"])
    if abs(barre) > barre_max:
        raise ErreurBibliotheque(f"{lieu} : barre_deg = {description['barre_deg']:g} au-delà de "
                                 f"±{math.degrees(barre_max):g}° (barre maximale du navire)")
    if "barre" not in commandes:
        ordres_barre: dict[str, float] = {}
    elif barres:
        ordres_barre = {commandes_serveur.commande_barre(nom): barre for nom in barres}
    else:
        ordres_barre = {"barre": barre}
    vitesse = 0.0 if a_quai else description["vitesse_noeuds"] * NOEUD
    ordres_propulseurs = _table_de_noms(lieu, "propulseurs", description.get("propulseurs", {}), propulseurs,
                                        "propulseur latéral commandable ([[propulseurs]] et module "
                                        f"{commandes_serveur.MODULE_PROPULSEURS})", -ORDRE_PROPULSEUR_MAX,
                                        ORDRE_PROPULSEUR_MAX)
    ordres_propulseurs = {commandes_serveur.commande_propulseur(nom): ordres_propulseurs.get(nom, 0.0)
                          for nom in propulseurs}
    if commandes_serveur.ordres_initiaux_propulseurs(modele) and any(ordres_propulseurs.values()):
        # 0.15.2 : navire à mode requis, aucun propulseur en service au départ (`Monde.ajouter_navire`).
        raise ErreurBibliotheque(f"{lieu} : propulseurs = {{…}} non nul refusé : les propulseurs de ce navire sont "
                                 "hors service au départ (mis en service par la cabine, dans le mode "
                                 f"{commandes_serveur.mode_requis_propulseurs(modele)} de la machine)")
    # Pas (0.6.0) : ordres « pas_<nom> » et « drapeau_<nom> » d'un navire à pas variable, vides sinon.
    ordres_pas: dict[str, float] = {}
    regimes: dict[str, float]
    if lignes_pas:
        ordres_pas = ({commandes_serveur.commande_pas(ligne): 0.0 for ligne in lignes_pas} if apercu else
                      _ordres_pas(lieu, description, donnees, modele, modele_statique, lignes_pas, lignes_drapeau,
                                  barres, vitesse, environnement, dt))
        regimes = {}
    elif any(cle in description for cle in ("pas", "drapeaux", "mode")):
        cle = next(cle for cle in ("pas", "drapeaux", "mode") if cle in description)
        raise ErreurBibliotheque(f"{lieu} : {cle} impossible, le navire n'a pas d'hélice à pas variable "
                                 "([[helices]] type = \"CPP\", commande pas_<nom>)")
    # Régime de chaque ligne d'arbres ({"": régime} pour un navire sans hélice nommée), en tr/s.
    elif "regimes_tr_min" in description:
        if not lignes:
            raise ErreurBibliotheque(f"{lieu} : regimes_tr_min impossible, le navire n'a pas d'hélice nommée "
                                     "([[helices]] nom) : utiliser regime_tr_min")
        par_ligne = _table_de_noms(lieu, "regimes_tr_min", description["regimes_tr_min"], lignes, "", -math.inf,
                                   math.inf)
        manquantes = [nom for nom in lignes if nom not in par_ligne]
        if manquantes:
            raise ErreurBibliotheque(f"{lieu} : regimes_tr_min sans le régime de la ligne d'arbres "
                                     f"{', '.join(manquantes)} (une entrée par ligne : {', '.join(lignes)})")
        regimes = {nom: par_ligne[nom] / 60.0 for nom in lignes}
    else:
        if "regime_tr_min" in description:
            regime = description["regime_tr_min"] / 60.0
        elif vitesse > 0.0 and not apercu:
            regime = _regime_autopropulsion(lieu, modele_statique, donnees, commandes, lignes, vitesse,
                                            environnement, dt)
        else:
            regime = 0.0
        regimes = dict.fromkeys(lignes or ("",), regime)
    if any(regime != 0.0 for regime in regimes.values()) and "regime" not in commandes:
        raise ErreurBibliotheque(f"{lieu} : régime demandé, mais le navire n'a pas de machine")

    if "transmetteur" in donnees:
        transmetteur, regime_min, regime_max = _transmetteur(donnees["transmetteur"], bool(lignes_pas))
    elif lignes_pas:            # régime constant des lignes à pas variable ([[helices]] regime_tr_min, tr/min)
        transmetteur = ()
        regime_min = REGIME_MIN
        regime_max = max(float(helice["regime_tr_min"]) / 60.0 for helice in donnees["helices"])
    else:
        transmetteur = ()
        regime_min, regime_max = min(REGIME_MIN, *regimes.values()), max(regimes.values())
    for ligne, regime in regimes.items():
        if regime > regime_max:
            ligne = f" de la ligne d'arbres {ligne}" if ligne else ""
            raise ErreurBibliotheque(f"{lieu} : régime de départ{ligne} {regime * 60.0:.2f} tr/min au-delà du "
                                     f"régime maximal {regime_max * 60.0:.2f} tr/min de [transmetteur]")
        if regime < regime_min:
            ligne = f" de la ligne d'arbres {ligne}" if ligne else ""
            raise ErreurBibliotheque(f"{lieu} : régime de départ{ligne} {regime * 60.0:.2f} tr/min en deçà du "
                                     f"régime minimal {regime_min * 60.0:.2f} tr/min de [transmetteur] (arrière)")

    ordres = dict(ordres_barre)
    if regimes and "regime" in commandes:   # hélices nommées : un ordre par ligne, jamais « regime » tel quel
        ordres.update({commandes_serveur.commande_regime(nom): regimes[nom] for nom in lignes} if lignes
                      else {"regime": regimes[""]})
    ordres.update(ordres_pas)
    ordres.update(ordres_propulseurs)
    eta = (n, e, 0.0, 0.0, 0.0, cap_grille)
    # Vitesse fond : vitesse relative à l'eau de la route droite établie, plus le courant au milieu (repère navire).
    dans_l_eau = modele.etat_initial(eta=eta, nu=(vitesse, 0.0, 0.0, 0.0, 0.0, 0.0))
    declarer = getattr(monde.environnement, "declarer_navire", None)
    aleas: dict = {}                    # états des générateurs du navire (§ 4.8)
    if isinstance(monde.environnement, EnvironnementZone):     # J12 : profil de berge, rafales, enfoncement
        aleas = declarer(nom, dimensions["Lpp"], dimensions["B"], dimensions_contour(donnees)[0], d=dimensions["d"],
                         C_b=coefficient_bloc(donnees), contour=contour_coque(donnees))
    elif declarer is not None:          # J5 : points de carène du navire pour les hauteurs d'eau ; J6a : obstacles
        declarer(nom, dimensions["Lpp"], dimensions["B"], dimensions_contour(donnees)[0])
    if cinematique:                     # 0.18.0 : PNJ cinématique (vitesse fond dans l'axe, ni machine ni ordres)
        etat = dans_l_eau
        ordres = {}
    else:
        env_depart, _ = monde.environnement(nom, dans_l_eau, monde.numero_pas, monde.reglages_environnement)
        nu_c = matrice_rotation(0.0, 0.0, cap_grille).T @ np.asarray(env_depart.courant_milieu, dtype=float)
        depart = modele.etat_initial(eta=eta, nu=(vitesse + float(nu_c[0]), float(nu_c[1]), float(nu_c[2]),
                                                  0.0, 0.0, 0.0))
        # J4 : machine réelle en service sous les ordres initiaux, puis actionneurs établis.
        etat = etablir_machine(modele, depart, Commandes(ordres))
        if not apercu:
            etat = etablir_actionneurs(modele, etat, Commandes(ordres), env_depart, dt)
    etat = replace(etat, aleas=aleas)
    navire = NavireExercice(
        nom=nom,
        modele_bibliotheque=modele_bibliotheque,
        donnees=donnees,
        modele=modele,
        joue=joue,
        barre_max=barre_max,
        vitesse_barre=vitesse_barre,
        regime_min=regime_min if "regime" in commandes or lignes_pas else 0.0,
        regime_max=regime_max if "regime" in commandes or lignes_pas else 0.0,
        transmetteur=transmetteur,
        commandes=commandes,
        cabine=description.get("cabine", "") if joue else "",
        instruments=tuple(description.get("instruments", INSTRUMENTS)),
        nom_ais=nom_ais,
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


def _transmetteur(section: dict, pas_variable: bool) -> tuple[tuple[dict, ...], float, float]:
    """(positions publiées, régime minimal et régime maximal en tr/s) de [transmetteur] (lu et vérifié par
    lire_navire).

    Positions publiées (J4) : crans arrière (positions_arriere) de l'arrière toute au plus proche du Stop, puis
    positions, dans l'ordre : régimes (et pas) croissants. Navire à pas fixe : {position, libelle, regime} de chaque
    position, regime_max_tr_min ; régime minimal (J4) : regime_min_tr_min, à défaut le plus petit régime des crans
    s'il est négatif, sinon REGIME_MIN (0). Navire à pas variable (0.6.0) : chaque position porte en plus son « pas »
    (fraction de P_D_max, ou levier d'une machine à modes ; négatif en arrière) ; « regime » y est le régime constant
    des lignes d'arbres (celui de la position, à défaut celui de la section) ; régime minimal REGIME_MIN."""
    positions = []
    for position in [*reversed(section.get("positions_arriere", [])), *section["positions"]]:
        publiee = {"position": position["position"], "libelle": position["libelle"]}
        if pas_variable:
            regime = position.get("regime_tr_min", section.get("regime_tr_min", 0.0))
            publiee.update(regime=float(regime) / 60.0, pas=float(position["pas"]))
        else:
            publiee["regime"] = position["regime_tr_min"] / 60.0
        positions.append(publiee)
    if "regime_max_tr_min" in section:
        regime_max = section["regime_max_tr_min"] / 60.0
    else:
        regime_max = max((position["regime"] for position in positions), default=0.0)
    if pas_variable:
        regime_min = REGIME_MIN
    elif "regime_min_tr_min" in section:
        regime_min = section["regime_min_tr_min"] / 60.0
    else:
        regime_min = min(REGIME_MIN, *(position["regime"] for position in positions))
    return tuple(positions), regime_min, regime_max


def _ordres_pas(lieu: str, description: dict, donnees: dict, modele: ModeleNavire, modele_statique: ModeleNavire,
                lignes_pas: tuple[str, ...], lignes_drapeau: tuple[str, ...], barres: tuple[str, ...], vitesse: float,
                environnement: EnvironnementLocal, dt: float) -> dict[str, float]:
    """Ordres de départ « pas_<nom> » et « drapeau_<nom> » d'un navire à pas variable, et J4 « mode_<nom> » d'une
    machine à modes (voir l'en-tête du module) ; `barres` : safrans commandés un à un (barre_<nom>), () pour la barre
    commune ; `donnees` : navire.toml lu (bornes du pas) ; `modele_statique` : machine à régime imposé (point
    d'autopropulsion en mode manœuvre)."""
    for cle in ("regime_tr_min", "regimes_tr_min"):
        if cle in description:
            raise ErreurBibliotheque(f"{lieu} : {cle} impossible, navire à hélices à pas variable : chaque ligne "
                                     "tourne à son régime constant (navire.toml) ; donner le pas "
                                     "(pas = { <ligne> = fraction de P_D_max, … }) ou regime = \"autopropulsion\"")
    if "pas" in description and "regime" in description:
        raise ErreurBibliotheque(f"{lieu} : pas et regime = \"autopropulsion\" ensemble : l'un ou l'autre")
    commande_pas = commandes_serveur.commande_pas
    drapeaux = _table_drapeaux(lieu, description.get("drapeaux", {}), lignes_drapeau)
    ordres_drapeaux = {commandes_serveur.commande_drapeau(nom): drapeaux.get(nom, 0.0) for nom in lignes_drapeau}
    # J4 : mode de départ (machine à modes seulement) : celui du scénario, sinon celui de la machine (sans ordre).
    lignes_mode = commandes_serveur.lignes_mode(modele)
    if "mode" in description and not lignes_mode:
        raise ErreurBibliotheque(f"{lieu} : mode impossible, la machine du navire n'a pas de mode (commande "
                                 "mode_<nom>)")
    ordres_modes: dict[str, float] = {}
    combine = False
    if "mode" in description:
        mode = description["mode"]
        if mode not in MODES_PAS_VARIABLE:
            raise ErreurBibliotheque(f"{lieu} : mode = {mode!r} : l'un de {', '.join(MODES_PAS_VARIABLE)} attendu")
        code = float(MODES_PAS_VARIABLE.index(mode))
        ordres_modes = {commandes_serveur.commande_mode(nom): code for nom in lignes_mode}
        combine = code == MODE_COMBINE
    elif lignes_mode:
        combine = _mode_par_defaut(modele, lignes_mode[0]) == MODES_PAS_VARIABLE[int(MODE_COMBINE)]
    if "pas" in description:
        par_ligne = _table_de_noms(lieu, "pas", description["pas"], lignes_pas, "hélice à pas variable", PAS_MIN,
                                   PAS_MAX)
        manquantes = [nom for nom in lignes_pas if nom not in par_ligne]
        if manquantes:
            raise ErreurBibliotheque(f"{lieu} : pas sans celui de la ligne d'arbres {', '.join(manquantes)} (une "
                                     f"entrée par ligne : {', '.join(lignes_pas)})")
        for nom in lignes_pas:
            bas = commandes_serveur.borne_basse_pas(modele, donnees, nom)
            if par_ligne[nom] < bas:
                raise ErreurBibliotheque(f"{lieu} : pas.{nom} = {par_ligne[nom]:g} sous le pas arrière maximal de la "
                                         f"ligne ({bas:g}, [[helices]] pas_arriere_max)")
        pas = {nom: par_ligne[nom] for nom in lignes_pas}
    elif description.get("regime") != "autopropulsion":
        raise ErreurBibliotheque(f"{lieu} : navire à hélices à pas variable : pas = {{ … }} ou "
                                 "regime = \"autopropulsion\" attendu")
    else:
        embrayees = tuple(nom for nom in lignes_pas if drapeaux.get(nom, 0.0) == 0.0)
        pas = dict.fromkeys(lignes_pas, 0.0)
        if vitesse > 0.0:
            if not embrayees:
                raise ErreurBibliotheque(f"{lieu} : regime = \"autopropulsion\" impossible à "
                                         f"{vitesse / NOEUD:g} nœuds, toutes les lignes d'arbres sont en drapeau")
            drapees = tuple(nom for nom in lignes_pas if nom not in embrayees)
            if combine:
                trouve = _levier_autopropulsion(lieu, modele, embrayees, {**ordres_modes, **ordres_drapeaux},
                                                barres, vitesse, environnement, dt)
            else:
                trouve = _pas_autopropulsion(lieu, modele_statique, lignes_pas, barres, drapees, vitesse,
                                             environnement, dt)
            pas.update(dict.fromkeys(embrayees, trouve))
    return {**ordres_modes, **{commande_pas(nom): pas[nom] for nom in lignes_pas}, **ordres_drapeaux}


def _mode_par_defaut(modele: ModeleNavire, ligne: str) -> str | None:
    """Mode d'une ligne sans ordre de mode (machine à modes, `mode` du module machine), None s'il est inconnu."""
    for module in modele.modules:
        if module.nom == commandes_serveur.MODULE_MACHINE and hasattr(module, "mode"):
            return str(module.mode(Commandes(), ligne))
    return None


def _levier_autopropulsion(lieu: str, modele: ModeleNavire, embrayees: tuple[str, ...], autres: dict[str, float],
                           barres: tuple[str, ...], vitesse: float, environnement: EnvironnementLocal,
                           dt: float) -> float:
    """Levier (de 0 à 1, le même à chaque ligne embrayée) du point d'autopropulsion à `vitesse` en mode combiné
    (J4) : u̇ = 0 à vitesse tenue, barre nulle, avec la machine réelle mise en service sous les ordres
    (`etablir_machine` : régime et pas aux consignes du combinateur ; les efforts n'en demandent pas plus, les
    actionneurs du régulateur sont établis ensuite, une fois, avec ceux du départ) ; racine encadrée dans [0, 1]
    (levier nul : poussée nulle ou négative ; levier 1 : elle doit l'emporter), resserrée par dichotomie
    (ITERATIONS_LEVIER, TOLERANCE_LEVIER). `autres` : ordres de mode et de drapeau."""
    nu0 = (vitesse, 0.0, 0.0, 0.0, 0.0, 0.0)
    barre = {commandes_serveur.commande_barre(nom): 0.0 for nom in barres} if barres else {"barre": 0.0}
    depart = modele.etat_initial(nu=nu0)

    def u_point(levier: float) -> float:
        cmd = Commandes({**barre, **autres, **{commandes_serveur.commande_pas(nom): levier for nom in embrayees}})
        derivee, _ = evaluer(modele, etablir_machine(modele, depart, cmd), cmd, environnement)
        return float(derivee[INDICE_U])

    bas, haut = 0.0, 1.0
    if u_point(haut) < 0.0:
        raise ErreurBibliotheque(f"{lieu} : {vitesse / NOEUD:g} nœuds hors d'atteinte en mode combiné sur "
                                 f"{len(embrayees)} ligne(s) d'arbres embrayée(s), même au levier avant toute ; "
                                 "réduire vitesse_noeuds ou donner le levier (pas = { … })")
    if u_point(bas) > 0.0:
        return bas
    for _ in range(ITERATIONS_LEVIER):
        if haut - bas <= TOLERANCE_LEVIER:
            break
        milieu = 0.5 * (bas + haut)
        if u_point(milieu) > 0.0:
            haut = milieu
        else:
            bas = milieu
    return 0.5 * (bas + haut)


def _table_drapeaux(lieu: str, table: Any, lignes: tuple[str, ...]) -> dict[str, float]:
    """drapeaux = { <ligne> = 1 ou true (en drapeau), 0 ou false (embrayée) } → { ligne : 1.0 ou 0.0 }."""
    if not isinstance(table, Mapping):
        raise ErreurBibliotheque(f"{lieu} : drapeaux doit être une table {{ ligne = 1 ou 0, … }}")
    if table and not lignes:
        raise ErreurBibliotheque(f"{lieu} : drapeaux impossible, le navire n'a pas de ligne d'arbres qui se met en "
                                 "drapeau (commande drapeau_<nom>)")
    valeurs: dict[str, float] = {}
    for nom, valeur in table.items():
        if nom not in lignes:
            raise ErreurBibliotheque(f"{lieu} : drapeaux : « {nom} » inconnu du navire ({', '.join(lignes)})")
        if isinstance(valeur, bool):
            valeurs[nom] = 1.0 if valeur else 0.0
        elif isinstance(valeur, (int, float)) and valeur in (0, 1):
            valeurs[nom] = float(valeur)
        else:
            raise ErreurBibliotheque(f"{lieu} : drapeaux.{nom} = {valeur!r} : 1 (true, en drapeau) ou 0 (false, "
                                     "embrayée) attendu")
    return valeurs


def _pas_autopropulsion(lieu: str, modele: ModeleNavire, lignes_pas: tuple[str, ...], barres: tuple[str, ...],
                        drapees: tuple[str, ...], vitesse: float, environnement: EnvironnementLocal,
                        dt: float) -> float:
    """Pas (fraction de P_D_max) du point d'autopropulsion à `vitesse` (m/s), barre nulle, le même à chaque ligne
    embrayée, pas nul aux lignes `drapees` (en drapeau) : `point_autopropulsion_pas` du banc d'essais, comme le régime
    d'un navire à pas fixe (`point_autopropulsion`). Les propulseurs latéraux n'y ont pas d'ordre (stoppés)."""
    try:
        point = point_autopropulsion_pas(modele, vitesse, lignes_pas, barres, env=environnement, dt=dt,
                                         drapeaux=drapees)
    except PasInsuffisant as erreur:
        raise ErreurBibliotheque(f"{lieu} : {vitesse / NOEUD:g} nœuds hors d'atteinte sur "
                                 f"{len(lignes_pas) - len(drapees)} ligne(s) d'arbres embrayée(s), même au pas "
                                 f"maximal ({erreur}) ; réduire vitesse_noeuds ou donner le pas") from erreur
    except (ValueError, RuntimeError) as erreur:
        raise ErreurBibliotheque(f"{lieu} : point d'autopropulsion introuvable à {vitesse / NOEUD:g} nœuds "
                                 f"({erreur})") from erreur
    return point.pas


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


def controler_position(zone: Zone, dimensions: Mapping[str, Any], n: float, e: float, cap_grille: float, lieu: str,
                       moment: str = "au départ", position: str | None = None,
                       hauteurs_eau: Any = None) -> np.ndarray:
    """Position d'un navire (milieu en (n, e), cap grille) contrôlée : dans l'emprise de la zone, ni à terre (milieu,
    étrave, arrière, flancs), ni échoué (hauteur d'eau sous le tirant d'eau `d`) ; ErreurBibliotheque sinon, avec
    `lieu`, `moment` (« au départ » ; 0.15.2 : « après le déplacement » d'un navire par l'instructeur) et `position`
    (texte, par défaut la latitude et la longitude du point). Rend les hauteurs d'eau aux points de la carène
    (`points_carene`). J12 : `hauteurs_eau(n, e)` (marée du moment, fournisseur d'environnement de l'exercice) à la
    place des hauteurs de la zone (marée fixe)."""
    if position is None:
        lat, lon = (float(valeur) for valeur in zone.plan.vers_wgs84(n, e))
        position = f"{lat:.7f}, {lon:.7f}"
    if not zone.dans_emprise(n, e):
        quand = "de départ" if moment == "au départ" else moment
        raise ErreurBibliotheque(f"{lieu} : position {quand} ({position}) hors de l'emprise de la zone "
                                 f"« {zone.nom} » (n = {n:.0f} m, e = {e:.0f} m)")
    for point, (n_point, e_point) in _points_carene(n, e, cap_grille, dimensions["Lpp"], dimensions["B"]).items():
        if zone.a_terre(n_point, e_point):
            raise ErreurBibliotheque(f"{lieu} : {point} à terre {moment} ({position}, zone « {zone.nom} »)")
    hauteurs = (zone.hauteurs_eau if hauteurs_eau is None else hauteurs_eau)(
        *points_carene(n, e, cap_grille, dimensions["Lpp"], dimensions["B"]))
    if not zone.eau_profonde and float(np.min(hauteurs)) < float(dimensions["d"]):
        raise ErreurBibliotheque(f"{lieu} : échoué {moment} ({position}, zone « {zone.nom} » : "
                                 f"{float(np.min(hauteurs)):.1f} m d'eau pour un tirant d'eau de "
                                 f"{float(dimensions['d']):.1f} m)")
    return hauteurs


def accoster(zone: Zone, obstacles: Any, donnees: Mapping[str, Any], n: float, e: float, cap_grille: float,
             lieu: str, hauteurs_eau: Any = None) -> tuple[float, float, float]:
    """0.31.0 (décisions d'ETDEL du 17/11/2026) : (n, e, cap grille) d'un navire de trafic à quai posé au milieu (n, e)
    au cap `cap_grille` ; fonction pure de la pose, du navire (`donnees`), des faces (`obstacles`, `IndexObstacles`
    du fournisseur d'environnement) et de la zone :
    - face : l'ouvrage nu (`OUVRAGE`) le plus proche du contour posé, à au plus une largeur B (le premier dans l'ordre
      de la zone à distance égale) ;
    - cap : celui de la face ou son opposé, le plus proche du cap posé (le bord en découle) ;
    - milieu : pied de la perpendiculaire sur la droite de la face, puis B/2 vers l'eau (le flanc sur la face), écarté
      au plus juste : le plus petit écart, par pas de PAS_ECART_QUAI, au plus ECART_QUAI_MAX, où le contour ne pénètre aucune autre
      face ni défense de plus de TOLERANCE_FACE (quai en ligne brisée) et que `controler_position` admet (la grille du
      fond déborde parfois le trait du quai).
    ErreurBibliotheque (motif) : aucune face à moins de B ; défense pénétrée flanc sur la face (quai à défenses, jalon
    Amarrage) ; aucun écart admis jusqu'à ECART_QUAI_MAX (dernier motif : terre, échouage, emprise, coin rentrant…)."""
    contour = contour_coque(dict(donnees))
    longueur, largeur, x_milieu = dimensions_contour(dict(donnees))
    rayon = 0.5 * longueur + abs(x_milieu) + largeur
    pose = points_plan(contour, n, e, cap_grille)
    faces = [o for o in (obstacles.proches(n, e, rayon) if obstacles else ()) if o.genre == OUVRAGE and o.a != o.b]
    distances = [0.0 if polygones_se_coupent(pose, [o.a, o.b]) else
                 min(distance_point_polygone(o.a, pose), distance_point_polygone(o.b, pose),
                     *(_distance_point_segment(p, o.a, o.b) for p in pose)) for o in faces]
    if not faces or min(distances) > largeur:
        raise ErreurBibliotheque(f"{lieu} : à quai : aucune face de quai à moins d'une largeur ({largeur:.1f} m) "
                                 "du navire posé")
    face = faces[distances.index(min(distances))]
    (an, ae), (bn, be), (nu_n, nu_e) = face.a, face.b, face.normale
    longueur_face = math.hypot(bn - an, be - ae)
    tn, te = (bn - an) / longueur_face, (be - ae) / longueur_face
    cap = math.atan2(te, tn)
    if abs(math.remainder(cap - cap_grille, 2.0 * math.pi)) > 0.5 * math.pi:
        cap += math.pi
    cap = angle_0_2pi(cap)
    s = (n - an) * tn + (e - ae) * te
    pied_n, pied_e = an + s * tn, ae + s * te
    # Autres faces et défenses que le contour peut atteindre à tout écart (milieu à au plus 1,5·B du pied).
    voisins = [o for o in (obstacles.proches(pied_n, pied_e, rayon + largeur) if obstacles else ())
               if o is not face and o.genre in (OUVRAGE, DEFENSE)]
    refus = ""
    for k in range(int(ECART_QUAI_MAX / PAS_ECART_QUAI) + 1):
        decalage = 0.5 * largeur + k * PAS_ECART_QUAI
        n_quai, e_quai = pied_n + decalage * nu_n, pied_e + decalage * nu_e
        collee = points_plan(contour, n_quai, e_quai, cap)
        boite_collee = boite(collee)
        autre = next((o for o in voisins if not boites_disjointes(boite_collee, o.boite)
                      and contact_ouvrage(collee, o)[1] > TOLERANCE_FACE), None)      # critère le moins cher d'abord
        if autre is not None:
            if k == 0 and autre.genre == DEFENSE:        # quai à défenses : refusé jusqu'au jalon Amarrage (étude)
                raise ErreurBibliotheque(f"{lieu} : à quai contre « {face.nom} » : quai à défenses (« {autre.nom} »), "
                                         "refusé jusqu'au jalon Amarrage")
            quoi = "la défense" if autre.genre == DEFENSE else "l'ouvrage"
            refus = f"le navire pénètre {quoi} « {autre.nom} » : coin, coude ou défense"
            continue
        try:
            controler_position(zone, donnees["dimensions"], n_quai, e_quai, cap, lieu, hauteurs_eau=hauteurs_eau)
            return n_quai, e_quai, cap
        except ErreurBibliotheque as erreur:
            refus = str(erreur).removeprefix(f"{lieu} : ")
    raise ErreurBibliotheque(f"{lieu} : à quai : aucune position admise à moins de {ECART_QUAI_MAX:.0f} m (écart "
                             f"maximal) de la face « {face.nom} » ({refus})")


def _distance_point_segment(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    dn, de = b[0] - a[0], b[1] - a[1]
    f = min(1.0, max(0.0, ((p[0] - a[0]) * dn + (p[1] - a[1]) * de) / (dn * dn + de * de)))
    return math.hypot(p[0] - a[0] - f * dn, p[1] - a[1] - f * de)


def _points_carene(n: float, e: float, cap_grille: float, Lpp: float, B: float) -> dict[str, tuple[float, float]]:
    """Milieu, étrave, arrière et flancs au milieu du navire dans le plan de calcul : (n, e) de chaque point."""
    cos_psi, sin_psi = math.cos(cap_grille), math.sin(cap_grille)
    repere_navire = {"le milieu": (0.0, 0.0), "l'étrave": (0.5 * Lpp, 0.0), "l'arrière": (-0.5 * Lpp, 0.0),
                     "le flanc bâbord": (0.0, -0.5 * B), "le flanc tribord": (0.0, 0.5 * B)}
    return {point: (n + x * cos_psi - y * sin_psi, e + x * sin_psi + y * cos_psi)
            for point, (x, y) in repere_navire.items()}
