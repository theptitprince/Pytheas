# ETDEL © 2026 — publication de l'état du monde : instantanés pris après chaque pas, messages etat, monde, instruments
"""Publication de l'état du monde vers les clients (message « etat » du protocole, `pytheas.commun.protocole`).

Deux temps, deux threads (§ 4.8) :
1. thread physique, après chaque pas (rappel `apres_pas` de `BouclePhysique`) : `prendre_instantane` recopie les
   dictionnaires d'états et de commandes du monde, pas leur contenu. Quelques microsecondes, sans verrou ni
   attente : un `EtatNavire` n'est jamais modifié après sa création (le RK4 en crée un nouveau à chaque pas) et
   `Commandes` est immuable, des références suffisent ;
2. thread réseau (asyncio), toutes les `periode_etats` s d'horloge : `message_etat` construit le message à partir
   du dernier instantané, sans rien lire de ce qui évolue dans le monde.

Grandeurs publiées (conventions du § 4.7) :
- position : (n, e) du plan de calcul, et (lat, lon) WGS84 par `PlanMonde.vers_wgs84` ;
- cap grille ψ_g = η[5], intégré sans bornes et ramené dans [0, 2π[ ; cap vrai ψ = ψ_g + γ, γ convergence des
  méridiens à la position du navire ;
- vitesses fond (u, v, r) dans le repère navire ; vitesse fond √(u² + v²) ; route fond vraie
  ψ_g + atan2(v, u) + γ, direction de (ṅ, ė) = R(ψ_g)·(u, v) ramenée au Nord vrai, null sous VITESSE_ROUTE_MIN ;
- vitesse surface : norme de (u_r, v_r), ν_r = ν − ν_c avec ν_c le courant au milieu fourni par l'environnement du
  monde (réglages de l'instantané), exprimé dans le repère navire comme le fait l'intégrateur ; égale à la vitesse
  fond en eau calme. Le fournisseur d'environnement est une fonction pure (§ 4.5) : l'appeler ici, hors du thread
  physique, ne change rien à la simulation ;
- gîte φ = η[3] (rad, > 0 sur tribord) et vitesse de roulis p = ν[3] (rad/s) (J3, 0.9.0) : publiées seulement pour
  un navire intégré en 4DDL (roulis parmi `ModeleNavire.ddl_actifs`) ; un navire en 3DDL garde les trames de la 0.8.0 ;
- vitesses transversales fond aux perpendiculaires avant et arrière (0.4.0), à ±Lpp/2 du milieu O, Lpp du navire de
  l'exercice : v_avant = v + r·Lpp/2, v_arriere = v − r·Lpp/2 (repère navire, > 0 vers tribord ; r > 0 seul :
  l'avant va sur tribord, l'arrière sur bâbord) ;
- barre ordonnée (ordre « barre ») et barre réelle de chaque safran (actionneurs « barre_reelle_<i> ») ;
- régime ordonné (ordre « regime ») et régime réel de chaque hélice : actionneurs « regime_reel_<i> » s'ils
  existent (dynamique de la machine, J4), sinon l'ordre, puisque la machine de J1 tient le régime ordonné ;
- navire à hélices nommées (0.5.0, `ModeleNavire.noms_helices`) : régime ordonné de chaque hélice (ordres
  « regime_<nom> », « regimes_ordonnes », dans l'ordre de [[helices]]), « regime_ordonne » en étant la moyenne ;
  champ absent pour un navire sans hélice nommée (trame de la 0.4.0) ;
- propulseurs latéraux commandables (0.5.0, `commandes.propulseurs_commandables`) : ordre « propulseur_<nom> » et
  ordre réel (actionneur « propulseur_<nom> » du module propulseurs_lateraux, qui suit l'ordre avec la montée de la
  poussée ; l'ordre lui-même si le module n'a pas cet actionneur) et « poussee » : effort latéral réel du propulseur
  (N, repère navire, > 0 vers tribord ; ctx["propulseurs"][i]["Y"] du module, efficacité selon la vitesse comprise ;
  null si l'évaluation des modules échoue ; 30 octets au plus par propulseur) ; champ absent pour un navire sans
  propulseur ;
  propulseurs en service (J6a, deux propulseurs ou plus) : « en_service », nombre, jusqu'à la 0.15.0 ; 0.15.1 :
  « choisis », masque (bit i : propulseur i ; `commandes.masque_en_service`), 12 octets au plus (« ,"choisis":7 »),
  3 de moins que « en_service » ; un propulseur sans puissance (mode requis, `propulseurs_lateraux`) garde son ordre
  publié, son réel redescend : rien n'est ajouté à l'état (le poste le déduit de « modes » et de
  navires[].propulseurs_mode_requis) ;
- safrans nommés (0.6.0, `ModeleNavire.noms_safrans`, safrans séparés) : barre ordonnée de chaque safran (ordres
  « barre_<nom> », « barres_ordonnees », dans l'ordre de [[safrans]]), « barre_ordonnee » en étant la moyenne ;
  champ absent pour des safrans sans nom (barre commune, trame de la 0.5.0) ;
- hélices à pas variable (0.6.0, `ModeleNavire.noms_helices_pas_variable`), dans l'ordre de [[helices]] : pas ordonné
  (ordres « pas_<nom> », fraction de P_D_max, « pas_ordonnes »), pas réel (« pas » : P_D publié par le module hélices
  dans ctx, pas effectif après le limiteur de charge, rapporté à P_D_max ; à défaut l'actionneur « pas_<nom> », lu
  comme une fraction de P_D_max, puis l'ordre), ligne en drapeau (ordre « drapeau_<nom> » ≥ 0,5, « drapeaux »),
  puissance absorbée (« puissances », kW : « puissance » publiée en W par le module hélices ; champ absent si une
  hélice ne la publie pas) ; régime ordonné de chaque ligne (« regimes_ordonnes ») : son régime constant
  ([[helices]] regime_tr_min) si elle est embrayée, 0 en drapeau ; régime réel : ctx["n_P"] de la machine. Ces
  grandeurs calculées viennent d'une évaluation des modules (`integrateur.evaluer`, fonction pure) sur l'état et les
  ordres de l'instantané, avec l'environnement du monde : sans effet sur la simulation ; une panne de cette
  évaluation (calcul divergent) laisse les replis ci-dessus et retire « puissances ». Champs absents pour un navire
  à pas fixe, sauf « puissances » (0.26.0) : à pas fixe, machine dynamique dont la puissance maximale est donnée
  (`commandes.puissance_max_ligne`, jauge de charge du conning), « puissance » de chaque hélice en quatre quadrants
  (2π·n·Q), en kW, absent si une hélice ne la publie pas ; une ligne de deux-temps : 39 octets au plus ;
- machine (J4, machine dynamique de `pytheas.serveur.physique.machine` : ctx["n_P"], ctx["pas_consigne"],
  ctx["drapeaux"] et ctx["machine"] = {"lignes": [...], "air": {...}}), grandeurs calculées par une évaluation des
  modules comme pour le pas variable : régime réel de chaque ligne (actionneurs « regime_reel_<i> », signé,
  « regimes ») ; machine à modes (pas variable dynamique) : consigne de régime de chaque ligne (« regimes_ordonnes » :
  ctx["machine"]["lignes"][i]["regime_vise"], 0 pour une ligne en drapeau ; pas fixe : l'ordre, comme avant),
  consigne de pas (« pas_ordonnes » : ctx["pas_consigne"]), levier (« leviers » : ordre « pas_<nom> », position du
  levier) et mode (« modes » : ctx["machine"]["lignes"][i]["mode"]) de chaque ligne ; air de lancement
  (ctx["machine"]["air"], en bar) : pression des bouteilles (« pression_air », convertie en Pa), compresseurs en
  marche (« compresseurs_air ») et alarmes de la machine (« alarmes_machine » : AIR_BAS si alarme_basse_pression,
  LANCEMENT_REFUSE si lancement_refuse). Champs absents d'un navire dont la machine ne publie rien de cela (machine à
  régime imposé de J1 : trames de la 0.6.0) ;
- petits fonds (J5, 0.10.0) : « sonde » (hauteur d'eau au milieu, m), « hsq » (hauteur sous quille : plus petite
  hauteur d'eau aux cinq points de carène, moins le tirant d'eau d de navire.toml et le squat) et « squat » (squat de
  Barrass, m), tirés des hauteurs d'eau de l'environnement du monde et de la vitesse surface
  (`petits_fonds.grandeurs_fond`, sans évaluation des modules) ; arrondis au centimètre (DECIMALES_FOND) ; « squat »
  omis quand il est nul à cette précision ; les trois absents d'une zone sans bathymétrie ni profondeur (hauteurs
  infinies) : un tel navire garde les trames de la 0.9.0. 0.13.2 (décision d'ETDEL) : publiés à toute profondeur dès
  que la zone a des fonds (jusqu'à la 0.13.1, absents à h/T ≥ `petits_fonds.H_T_PROFOND`, 4) ; le sondeur des
  cabines (J7) lit la sonde partout. Le calcul (squat de Barrass compris) est inchangé. 0.15.1 (« on joue le vrai » :
  sondeur à deux transducteurs) : « sonde » et « squat » ne sont plus publiés (vérités sans instrument à bord) ;
  « sondes » = [avant, arrière] : distance de chaque transducteur au fond (m, au centimètre), hauteur d'eau de la zone
  au transducteur ([sondeur] de navire.toml, `bibliotheque.positions_sondeur`, dans le plan diamétral ; enfoncement
  du navire en eau moins dense que celle de la zone retranché, § 5.8) moins
  l'enfoncement du transducteur, posé au ras de la quille : tirant d'eau d plus le squat de Barrass, le même aux deux
  (ESTIME : enfoncement uniforme, sans assiette ni pilonnement avant J13 ; gîte négligée, transducteurs sur l'axe) ;
  négative sur un fond plus haut que la quille ; null si elle n'est pas finie. « hsq » reste publiée (alerte
  `echouage`, poste instructeur). 26 octets au plus (« ,"sondes":[123.45,123.45] ») contre 28 pour « sonde » et
  « squat » ; 11 octets de plus que « sonde » seule quand le squat est nul (ferry de 100 m : 813 octets au plus en
  route au lieu de 804, ci-dessous) ;
- alertes : A_TERRE si l'étrave, l'arrière, les flancs au milieu ou le milieu (points (±Lpp/2, 0), (0, ±B/2),
  (0, 0) du repère navire) sont dans une terre de la zone ; HORS_ZONE si le milieu sort de l'emprise ; ECHOUAGE
  (0.10.0) si la hauteur sous quille est négative ; depuis J6a, le navire échoué est figé (champ « fige ») ;
- navire figé (J6a, § 5.10 ; `pytheas.serveur.contacts`) : « fige » = {"cause", "objet"} du contact qui l'a figé
  (cause parmi CAUSES_FIGEAGE de `pytheas.commun.types`), absent sinon : un navire non figé garde les trames de la
  0.12.0 ; un navire figé publie sa position et son cap gardés et des vitesses nulles ;
- feux de navigation (J7, 0.14.0 ; `pytheas.serveur.feux_navire`) : « feux » = entier dont le bit i vaut 1 quand le
  feu i de la description du navire (message « navires », champ « feux ») est allumé (EtatNavire.discrets["feux"]),
  absent quand tous sont éteints : un navire aux feux éteints garde les trames de la 0.13.2 ; 12 octets au plus
  (« ,"feux":8191 ») : l'E-Flexer, à 1 231 octets au plus en 0.13.2, en fait au plus 1 243, sous le budget de 1 250 ;
- marques de jour (0.15.1) : « marques » = lettres des marques hissées, de haut en bas (EtatNavire.discrets["marques"],
  `protocole.LETTRES_MARQUES`), absent sans marque ; 17 octets au plus (« ,"marques":"BLBV" ») : l'E-Flexer en fait
  au plus 1 260 avec tous ses feux allumés (mesure du 29/10/2026 ; 1 252 avec « choisis » et « sondes » ; en eau
  profonde de la zone d'essai : 1 233, 1 139 et 1 121 octets) ; budget porté
  à 1 280 octets par navire (PROTOCOLE_RESEAU.md § 12 : six navires de ce genre tiennent toujours dans un datagramme,
  avec l'en-tête de 400 octets). Le pilote automatique n'ajoute rien à l'état : son état part en TCP (etat_pilote) ;
- environnement (0.4.0, champ de premier niveau) : vent et courant effectifs au pas publié
  (`Monde.environnement_effectif`, recopié dans l'instantané), sous la forme de `protocole.message_reglages` ; depuis
  la 0.6.0, après un réglage, ils vont vers la cible en `monde.RAMPE_ENVIRONNEMENT_S` s de temps simulé (la cible
  est rendue par l'accusé du réglage, pas par l'état). La vitesse surface est calculée avec ces mêmes valeurs.

Tout nombre publié est fini (protocole) : une valeur non finie, qui ne peut venir que d'un calcul divergent, est
publiée null plutôt que d'empêcher la publication de tout l'état, comme le prévoit le message etat du protocole (un
poste peut écarter cet état et le signaler comme illisible).

Taille (mesures de 0.4.0) : un en-tête de 200 à 280 octets environ, réglages d'environnement compris (99 octets au
calme, 156 avec des vitesses et des directions à 17 chiffres significatifs), et 550 à 575 octets par navire
(v_avant et v_arriere compris : KVLCC2 en giration, nombres à 17 chiffres significatifs). Au-delà de treize navires
environ, l'état ne tient plus dans un datagramme (TAILLE_MAX_DATAGRAMME) : limite connue, à lever par un découpage
des états au jalon du trafic. Un navire à deux hélices nommées, deux safrans et un propulseur (0.5.0) : 742 octets
pour un navire d'essai de ce genre, dont 148 pour « regimes_ordonnes » et « propulseurs »
(nombres à 17 chiffres significatifs). ferry_hiroshima en service (mesure de revue du 27/10/2026 :
3 000 pas, barre 0,6 rad et propulseur à −0,7, retard à 17 chiffres
significatifs, un état sur 50 ; relevée de nouveau le 27/10/2026 avec le propulseur de 100 kN choisi par ETDEL) :
partie propre au navire 813 octets au plus en route (essai_ferry_libre ; 0.15.1 : « sondes » à la place de « sonde »,
804 en 0.15.0 ; 0.13.2 : « sonde » et « hsq » publiées à toute profondeur dans la zone d'essai, 778 en 0.13.1 ; J3,
4DDL : gîte et vitesse de roulis en plus ; 723 en 0.8.0) et 739 stoppé (essai_ferry_arret ; 729 en 0.15.0, 704 en
0.13.1 ; 646 en 0.8.0, 648 avant la coque basse vitesse de J4, 649 en 0.6.0), sous les 850 octets par navire de
PROTOCOLE_RESEAU.md § 12 ;
en-tête et environnement, communs à tous les navires, 375 octets dans ces sessions au calme (J12 : Lune et facteur de
rafale compris ; 283 en 0.21.0 ; J12a : visibilité et soleil compris ; 218 en 0.10.0 ; jusqu'à 280 environ
avec vent et courant réglés, mesures de 0.4.0 ci-dessus). Les états complets d'un ferry seul (936 et 867 octets ici
; 913 et 845 dans les sessions de l'intégration) sont des maxima observés, pas des bornes : le décompte se fait par
navire. Avec 280 octets d'en-tête et 850 par navire (plus la virgule qui les sépare), neuf navires de ce genre
tiennent dans un datagramme (7 938 octets, 254 de marge). Un navire à deux lignes à pas variable, deux safrans
séparés et trois propulseurs (0.6.0) : 1 074 octets pour un navire d'essai de ce genre, dont 234 pour
« barres_ordonnees », « pas_ordonnes », « pas »,
« drapeaux » et « puissances » (nombres à 17 chiffres significatifs) ; budget de 1 200 octets par navire de ce genre
(PROTOCOLE_RESEAU.md § 12) : avec 280 octets d'en-tête, six tiennent dans un datagramme (7 486 octets). Ferry classe
E-Flexer en service (mesure de l'intégration du 27/10/2026, navire et scénarios de la bibliothèque : mêmes
conditions que ferry_hiroshima ci-dessus, `propulseur` à −0,7) : partie propre au navire 1 049 octets au plus en
route (essai_eflexer_libre), 983 stoppé
(essai_eflexer_arret), 959 sur une ligne (essai_eflexer_une_ligne) en 0.6.0 ; J4 (machine à modes : « leviers » et
« modes » en plus, mesure du 27/10/2026 sur la machine du lot propulsion du jour) : 1 136, 1 037 et 1 019 ; J3 (4DDL,
« gite » et « p » en plus, 28/10/2026) : 1 189, 1 095 et 1 077, sous le budget de 1 200 octets (marge de 11 octets). J5
(0.10.0, petits fonds : « sonde », « hsq » et « squat » au centimètre, 38 octets au plus, absents à h/T ≥ 4) : 1 216
octets au plus dans essai_eflexer_petits_fonds ; budget porté à
1 250 octets par navire (PROTOCOLE_RESEAU.md § 12 : six navires de ce genre tiennent toujours dans un datagramme).
0.13.2 (sonde et hauteur sous quille publiées à toute profondeur, mesure du 28/10/2026 par les mêmes essais) : 1 229,
1 134 et 1 117 octets en eau profonde de la zone d'essai, 1 231 au plus en petits fonds : budget de 1 250 octets tenu
(marge de 19 octets). KVLCC2 (J4, air de lancement : « pression_air », « compresseurs_air », « alarmes_machine »)
: environ 80 octets de plus qu'en 0.6.0. Coût : l'évaluation des modules d'un navire à pas variable (J4 : de tout
navire à machine dynamique) ajoute environ 0,2 ms par état publié (0,24 ms pour tout le message de l'E-Flexer,
contre un pas de 0,25 à 0,30 ms), dans le thread réseau et dans celui des journaux.

J12a (0.11.0) : visibilité dans l'environnement (`visibilite`, m) et position du soleil au centre de la zone (champ de
premier niveau « soleil » : hauteur et azimut vrais, rad, arrondis à DECIMALES_SOLEIL ; `pytheas.commun.soleil`, à la
date du début de l'exercice plus l'heure de simulation ; null pour un exercice sans date). Communs à tous les navires,
ils ne pèsent que sur l'en-tête : 65 octets environ, 366 octets au plus pour l'en-tête avec vent, courant et
visibilité à 17 chiffres significatifs ; budget d'en-tête porté à 380 octets (PROTOCOLE_RESEAU.md § 12 : neuf ferries
de 850 octets, 8 039 octets, ou six navires de 1 250 octets, 7 886 octets, tiennent toujours dans un datagramme).
0.15.1 : météo visuelle (« nuages » et « pluie », 0 à 1 au millième, absents à leur défaut) dans l'environnement :
29 octets au plus de plus ; budget d'en-tête porté à 400 octets (PROTOCOLE_RESEAU.md § 12 : six navires de 1 280
octets avec cet en-tête, 8 086 octets, tiennent dans un datagramme).

0.18.0 (J10) : un PNJ cinématique (`Monde.est_cinematique`, `pytheas.serveur.trafic.cinematique`) n'a ni barre, ni
machine, ni modèle évalué : sa partie de l'état ne demande aucune évaluation de module. Publié : position, caps,
vitesses (u : vitesse fond dans l'axe, v nul, r), vitesse et route fond, vitesse surface (u moins le courant au milieu,
repère horizontal du cap), v_avant et v_arriere, gîte et vitesse de roulis (« gite », « p » : roulis illustratif,
toujours publiés), « barre_ordonnee » et « regime_ordonne » nuls, « barres » et « regimes » vides (ni safran ni hélice
publiés ; ni pas, ni leviers, ni propulseurs, ni air de lancement), hauteur sous quille et sondes (fonds de la zone,
comme un navire joué), figé, feux, marques, route, statut (0.26.0, appliqué : `Monde.statut_pnj`), alertes.
Pilonnement et tangage illustratifs sont dans l'état du monde (η : z, θ ; ν : ẇ, q) mais pas dans le protocole 1 (à
ajouter par l'agent principal s'il le décide)."""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Any, Mapping

import numpy as np

from pytheas.commun.protocole import (
    A_TERRE, AIR_BAS, CHAMPS_ETAT_COMMANDES, DECIMALES_FOND, DECIMALES_SOLEIL, ECHOUAGE, ETAT, HORS_ZONE,
    INSTRUMENTS, INSTRUMENTS_FLUX, LANCEMENT_REFUSE, MONDE, VITESSE_ROUTE_MIN, angle_0_2pi, message_reglages,
)
from pytheas.commun.bibliotheque import positions_loch, positions_sondeur
from pytheas.commun.etoiles import orientation_ciel
from pytheas.commun.lune import position_lune, position_lune_maree
from pytheas.commun.soleil import position_soleil
from pytheas.commun.types import ROULIS, Commandes, EnvironnementLocal, EtatNavire, ReglagesEnvironnement
from pytheas.serveur.commandes import (
    MODULE_MACHINE, PASCALS_PAR_BAR, SEUIL_DRAPEAU, commande_barre, commande_drapeau, commande_pas,
    commande_propulseur, commande_regime, lignes_mode, lignes_pas_variable, masque_en_service,
    propulseurs_commandables, puissance_max_ligne, tirants_eau,
)
from pytheas.serveur.integrateur import angles_repere, evaluer, matrice_rotation
from pytheas.serveur.monde import Monde
from pytheas.serveur.physique.petits_fonds import coefficient_bloc, grandeurs_fond
from pytheas.serveur.trafic.cinematique import CLE_ETAT as CLE_ROUTE, etat_public_route

if TYPE_CHECKING:
    from pytheas.serveur.scenario.exercice import Exercice, NavireExercice

PREFIXE_BARRE_REELLE = "barre_reelle_"   # actionneur de l'appareil à gouverner du safran i (module safrans)
PREFIXE_REGIME_REEL = "regime_reel_"     # actionneur du régime réel de l'hélice i (machine dynamique, J4)


@dataclass(frozen=True)
class Instantane:
    """État du monde à la fin d'un pas, pris dans le thread physique et lu tel quel par le thread réseau."""

    numero_pas: int
    heure: float                         # s de simulation (numero_pas × dt)
    etats: dict[str, EtatNavire]         # références : un EtatNavire n'est jamais modifié après sa création
    commandes: dict[str, Commandes]      # ordres en cours (immuables)
    # Vent et courant effectifs au pas (immuables) : rampe en cours comprise (`Monde.environnement_effectif`).
    environnement: ReglagesEnvironnement = ReglagesEnvironnement()
    # Navires publiés et mesures des capteurs par navire, calculés dans le thread physique aux pas qui précèdent une
    # échéance de publication (`flux.instantane_mesure`, § 4.8) ; None aux autres pas.
    navires: dict[str, dict[str, Any]] | None = None
    mesures: dict[str, dict[str, Any] | None] | None = None


def prendre_instantane(monde: Monde) -> Instantane:
    """Instantané du monde, dans le thread physique après un pas : copie des dictionnaires, pas des états."""
    return Instantane(monde.numero_pas, monde.heure, dict(monde.etats), dict(monde.commandes),
                      monde.environnement_effectif())


def instantane_initial(monde: Monde) -> Instantane:
    """Instantané avant le premier pas, les ordres déposés et pas encore appliqués comptés comme en cours.

    Les ordres initiaux d'un exercice sont déposés par `Monde.recevoir` et appliqués au début du pas 0 : sans eux,
    un exercice démarré en pause publierait une barre et un régime nuls jusqu'à la reprise. Un réglage
    d'environnement déposé ne change rien à l'environnement effectif de ce pas (sa rampe part de la valeur effective
    au pas d'acceptation, 0.6.0) : l'instantané publie l'environnement effectif du pas courant. À appeler avant le
    démarrage de la boucle physique, quand le monde n'est lu que par le thread appelant.
    """
    sauvegarde = monde.instantane()
    commandes = dict(monde.commandes)
    for navire, ordres in sauvegarde["en_attente"]:
        commandes[navire] = commandes[navire].avec(ordres)
    return Instantane(monde.numero_pas, monde.heure, dict(monde.etats), commandes, monde.environnement_effectif())


def message_etat(exercice: Exercice, instantane: Instantane, pause: bool, acceleration: float,
                 retard: float, numero_exercice: int = 0, declenche: bool = True,
                 eclairage: Mapping[str, Any] | None = None,
                 navires_calcules: Mapping[str, dict[str, Any]] | None = None,
                 acceleration_effective: float | None = None, retard_abandonne: float = 0.0) -> dict[str, Any]:
    """Message protocole « etat » complet : navires de l'exercice, dans l'ordre du scénario.

    pause et acceleration : réglages de la boucle physique au moment de la publication ; retard : s de simulation
    en retard sur l'horloge (statistiques de la boucle). 0.15.2 : numero_exercice, numéro de l'exercice servi par le
    serveur réseau (champ « exercice », publié seulement s'il n'est pas nul : le pas repart de 0 à chaque exercice
    servi, et un client ne doit plus écarter ces états comme déréglés). acceleration_effective : accélération tenue
    par la boucle (`BouclePhysique.acceleration_effective`), publiée seulement si elle est connue ; mesure d'horloge,
    jamais passée par les journaux (trace, empreintes). retard_abandonne : cumul des s de simulation dont le retard a
    été abandonné (`BouclePhysique.retard_abandonne`), publié seulement s'il est > 0.
    """
    # Marée et visibilité locale au navire, comme le flux monde (fenêtre tout_en_un) ; copies : dicts partagés.
    decalage = float((eclairage or {}).get("decalage", 0.0))           # 0.16.0 : heure d'éclairage
    navires = [{**navire, **champs_locaux_monde(exercice, instantane, navire, decalage)}
               for navire in navires_publies_ou(exercice, instantane, navires_calcules).values()]
    message = {
        "type": ETAT,
        "pas": int(instantane.numero_pas),
        "heure": _fini(instantane.heure),
        "pause": bool(pause),
        "acceleration": _fini(acceleration),
        "retard": _fini(retard),
        "navires": navires,
        "environnement": message_reglages(instantane.environnement),
        "soleil": message_soleil(exercice, instantane.heure + decalage),
    }
    lune = message_lune(exercice, instantane.heure + decalage)        # J12 : la Lune calculée par le serveur
    if lune is not None:
        message["lune"] = lune
    if numero_exercice:
        message["exercice"] = int(numero_exercice)
    if acceleration_effective is not None:
        message["acceleration_effective"] = _fini(acceleration_effective)
    if retard_abandonne > 0.0:
        message["retard_abandonne"] = _fini(retard_abandonne)
    if not declenche:                     # 0.16.0 : exercice lancé en pause, temps pas encore déclenché
        message["declenche"] = False
    message.update(champs_eclairage(eclairage))
    fermees = portes_fermees_cabine(exercice, instantane)
    if fermees:                                    # 0.29.0 : comme le flux monde (fenêtre tout_en_un)
        message["portes_fermees"] = fermees
    return message


def message_soleil(exercice: Exercice, heure: float) -> dict[str, float] | None:
    """Hauteur et azimut vrais du soleil (rad, DECIMALES_SOLEIL) au centre de la zone, à la date du début de
    l'exercice plus `heure` s de simulation (J12a) ; None si l'heure n'est pas finie ou si l'exercice n'a pas de date
    de début (exercices fabriqués par les essais)."""
    debut = getattr(exercice, "debut", None)
    if debut is None or not math.isfinite(heure):
        return None
    date = debut + timedelta(seconds=float(heure))
    hauteur, azimut = position_soleil(date, float(exercice.zone.plan.lat0), float(exercice.zone.plan.lon0))
    azimut = round(azimut, DECIMALES_SOLEIL)
    return {"hauteur": round(hauteur, DECIMALES_SOLEIL), "azimut": 0.0 if azimut >= 2.0 * math.pi else azimut}


def message_lune(exercice: Exercice, heure: float) -> dict[str, Any] | None:
    """J12 : hauteur et azimut vrais de la Lune (rad, DECIMALES_SOLEIL), fraction éclairée du disque
    (DECIMALES_LUNE) et lune croissante, au centre de la zone, à l'heure de l'exercice (`pytheas.commun.lune`) : calée
    sur la marée réglée dans un monde à marée (ETDEL, 16/12/2026), sinon d'après la date ; None
    comme `message_soleil`."""
    debut = getattr(exercice, "debut", None)
    if debut is None or not math.isfinite(heure):
        return None
    date, lat, lon = (debut + timedelta(seconds=float(heure)), float(exercice.zone.plan.lat0),
                      float(exercice.zone.plan.lon0))
    maree = getattr(_environnement_retenu(exercice), "monde", None) if hasattr(exercice, "monde") else None
    lune = (position_lune(date, lat, lon) if maree is None else
            position_lune_maree(date, lat, lon, maree.port_reference, maree.lon_reference, maree.pm_reference,
                                maree.periode, maree.coefficient))
    azimut = round(float(lune["azimut"]), DECIMALES_SOLEIL)
    return {"hauteur": round(float(lune["hauteur"]), DECIMALES_SOLEIL),
            "azimut": 0.0 if azimut >= 2.0 * math.pi else azimut,
            "fraction": round(float(lune["fraction"]), DECIMALES_LUNE), "croissante": bool(lune["croissante"])}


# --- Un navire ---------------------------------------------------------------------------------------
def _navire_pnj(exercice: Exercice, navire: NavireExercice, nom: str, etat: EtatNavire, instantane: Instantane,
                lat: float, lon: float, gamma: float) -> dict[str, Any]:
    """0.18.0 : partie de l'état d'un PNJ cinématique (en-tête), sans évaluation de module."""
    eta, nu = etat.eta, etat.nu
    n, e, psi_g = float(eta[0]), float(eta[1]), float(eta[5])
    u, v, r = float(nu[0]), float(nu[1]), float(nu[5])
    demi_longueur = 0.5 * float(navire.donnees["dimensions"]["Lpp"])
    vitesse_fond = math.hypot(u, v)
    route_fond = (_angle(psi_g + math.atan2(v, u) + gamma)
                  if math.isfinite(vitesse_fond) and vitesse_fond >= VITESSE_ROUTE_MIN else None)
    env, _ = exercice.monde.environnement(nom, etat, instantane.numero_pas, instantane.environnement)
    courant = env.courant_milieu
    u_r, v_r = u, v
    if np.any(courant != 0.0) and math.isfinite(psi_g):
        c, s = math.cos(psi_g), math.sin(psi_g)
        u_r = u - (c * float(courant[0]) + s * float(courant[1]))
        v_r = v - (-s * float(courant[0]) + c * float(courant[1]))
    vitesse_surface = math.hypot(u_r, v_r)
    fond = grandeurs_fond(env.hauteurs_eau, vitesse_surface, 0.0, float(navire.donnees["dimensions"]["d"]),
                          coefficient_bloc(navire.donnees)) if math.isfinite(vitesse_surface) else None
    return {
        "nom": nom, "n": _fini(n), "e": _fini(e), "lat": _fini(lat), "lon": _fini(lon),
        "cap_grille": _angle(psi_g), "cap_vrai": _angle(psi_g + gamma), "u": _fini(u), "v": _fini(v), "r": _fini(r),
        "vitesse_fond": _fini(vitesse_fond), "route_fond": route_fond, "vitesse_surface": _fini(vitesse_surface),
        "v_avant": _fini(v + r * demi_longueur), "v_arriere": _fini(v - r * demi_longueur),
        "gite": _fini(float(eta[ROULIS])), "p": _fini(float(nu[ROULIS])),
        **_mouvements_illustratifs(eta),
        "barre_ordonnee": 0.0, "barres": [], "regime_ordonne": 0.0, "regimes": [],
        **_fond(fond, _sondes(exercice, navire, nom, env, n, e, psi_g, fond, instantane.numero_pas)),
        **_fige(etat), **_feux(etat), **_marques(etat), **_route(etat),
        "statut": exercice.monde.statut_pnj(nom, etat),             # 0.26.0 : vérité (§ 9.3)
        "alertes": _alertes(exercice, navire, n, e, psi_g) + _alerte_echouage(fond, etat),
    }


def _mouvements_illustratifs(eta: Any) -> dict[str, Any]:
    """0.18.0 : tangage (rad, > 0 l'avant se lève : η[4]) et pilonnement (m, > 0 vers le haut : −η[2]) d'un PNJ
    (mouvements illustratifs), publiés seulement s'ils ne sont pas nuls (vue 3D)."""
    champs: dict[str, Any] = {}
    tangage, pilonnement = float(eta[4]), -float(eta[2])
    if tangage != 0.0:
        champs["tangage"] = _fini(tangage)
    if pilonnement != 0.0:
        champs["pilonnement"] = _fini(pilonnement)
    return champs


def _navire(exercice: Exercice, navire: NavireExercice, nom: str, etat: EtatNavire, instantane: Instantane,
            lat: float, lon: float, gamma: float) -> dict[str, Any]:
    est_cinematique = getattr(exercice.monde, "est_cinematique", None)
    if est_cinematique is not None and est_cinematique(nom):           # 0.18.0 : PNJ cinématique
        return _navire_pnj(exercice, navire, nom, etat, instantane, lat, lon, gamma)
    eta, nu, actionneurs = etat.eta, etat.nu, etat.actionneurs
    n, e, psi_g = float(eta[0]), float(eta[1]), float(eta[5])
    u, v, r = float(nu[0]), float(nu[1]), float(nu[5])
    demi_longueur = 0.5 * float(navire.donnees["dimensions"]["Lpp"])
    vitesse_fond = math.hypot(u, v)
    # Sans objet sous VITESSE_ROUTE_MIN, et sans valeur pour une vitesse non finie (atan2(∞, u) donnerait un
    # angle quelconque, publié comme s'il avait un sens).
    route_fond = (_angle(psi_g + math.atan2(v, u) + gamma)
                  if math.isfinite(vitesse_fond) and vitesse_fond >= VITESSE_ROUTE_MIN else None)

    commandes = instantane.commandes.get(nom, Commandes())
    modele = navire.modele
    # J3 : gîte et vitesse de roulis d'un navire en 4DDL (champs absents en 3DDL : trames de la 0.8.0).
    roulis = ({"gite": _fini(float(eta[ROULIS])), "p": _fini(float(nu[ROULIS]))}
              if ROULIS in getattr(modele, "ddl_actifs", ()) else {})
    variables = modele.variables
    env, _ = exercice.monde.environnement(nom, etat, instantane.numero_pas, instantane.environnement)
    barres = [float(actionneurs[i]) for i in _indices_actionneurs(variables, PREFIXE_BARRE_REELLE)]
    barres_supplements: dict[str, Any] = {}
    noms_safrans = getattr(modele, "noms_safrans", ())
    if noms_safrans:        # safrans nommés (0.6.0) : un ordre par safran, barre_ordonnee en est la moyenne
        barres_ordonnees = [float(commandes.valeur(commande_barre(safran))) for safran in noms_safrans]
        barre_ordonnee = sum(barres_ordonnees) / len(barres_ordonnees)
        barres_supplements["barres_ordonnees"] = [_fini(barre) for barre in barres_ordonnees]
    else:
        barre_ordonnee = commandes.valeur("barre")
    noms_helices = getattr(modele, "noms_helices", ())
    lignes_pas = lignes_pas_variable(modele)
    propulseurs = propulseurs_commandables(modele) if hasattr(modele, "noms_propulseurs") else ()
    # Hélices à pas variable (0.6.0), machine dynamique (J4) et propulseurs latéraux : grandeurs calculées par les
    # modules (pas effectif, régime réel, puissance, ctx["machine"], ctx["propulseurs"]).
    machine_evaluee = bool(lignes_pas) or _machine_dynamique(modele)
    ctx_modules = _contexte(modele, etat, commandes, env) if machine_evaluee or propulseurs else None
    ctx = ctx_modules if machine_evaluee else None
    machine = ctx.get("machine") if ctx is not None and isinstance(ctx.get("machine"), dict) else {}
    supplements: dict[str, Any] = {}
    nombre = len(navire.donnees.get("helices", ()))
    modes = lignes_mode(modele)
    consignes = _consignes_regime(machine, ctx, commandes, noms_helices) if modes else None
    if noms_helices:        # hélices nommées (0.5.0) : un ordre par ligne d'arbres, regime_ordonne en est la moyenne
        regimes_ordonnes = (consignes if consignes is not None else
                            [_regime_ordonne(navire, commandes, indice, helice, lignes_pas)
                             for indice, helice in enumerate(noms_helices)])
        regime_ordonne = sum(regimes_ordonnes) / len(regimes_ordonnes)
        supplements["regimes_ordonnes"] = [_fini(regime) for regime in regimes_ordonnes]
    else:
        regime_ordonne = float(commandes.valeur("regime"))
        regimes_ordonnes = [regime_ordonne] * nombre
    indices_regimes = _indices_actionneurs(variables, PREFIXE_REGIME_REEL)
    if indices_regimes:
        regimes = [float(actionneurs[i]) for i in indices_regimes]
    elif ctx is not None and len(ctx.get("n_P", ())) == len(regimes_ordonnes):
        # Pas variable : régime de la machine (drapeau : 0) ; J4 : régime réel de la machine dynamique.
        regimes = [float(n_P) for n_P in ctx["n_P"]]
    else:   # machine à régime constant (J1) : chaque ligne d'arbres tourne au régime ordonné
        regimes = regimes_ordonnes
    if lignes_pas:
        supplements.update(_pas_variable(navire, commandes, actionneurs, variables, noms_helices, lignes_pas, ctx))
        consignes_pas = _liste(ctx.get("pas_consigne") if ctx is not None and modes else None, nombre)
        if consignes_pas is not None:          # J4 : consigne de pas de la machine (mode manœuvre ou combinateur)
            supplements["pas_ordonnes"] = [_fini(consignes_pas[noms_helices.index(ligne)]) for ligne in lignes_pas]
    elif ctx is not None and puissance_max_ligne(navire.donnees) is not None:
        # Pas fixe (0.26.0) : puissance absorbée de chaque hélice, pour la jauge de charge (voir l'en-tête).
        puissances = _liste([h.get("puissance") if isinstance(h, dict) else None for h in ctx.get("helices", ())],
                            nombre)
        if puissances is not None:
            supplements["puissances"] = [_fini(puissance / 1000.0) for puissance in puissances]       # W → kW
    supplements.update(_machine(commandes, noms_helices, modes, machine))
    if propulseurs:         # propulseurs latéraux (0.5.0) : ordre, ordre réel (montée de la poussée) et poussée
        efforts = ctx_modules.get("propulseurs") if ctx_modules is not None else None
        if not (isinstance(efforts, (list, tuple)) and len(efforts) == len(propulseurs)):
            efforts = [{}] * len(propulseurs)       # évaluation en panne : poussée publiée null
        supplements["propulseurs"] = []
        for propulseur, effort in zip(propulseurs, efforts):
            commande = commande_propulseur(propulseur)
            ordre = float(commandes.valeur(commande))
            indice = _indice_actionneur(variables, commande)
            reel = ordre if indice is None else float(actionneurs[indice])
            supplements["propulseurs"].append({"nom": propulseur, "ordre": _fini(ordre), "reel": _fini(reel),
                                               "poussee": _fini(effort.get("Y", math.nan))})
        choisis = masque_en_service(modele, commandes.ordres)
        if choisis is not None:         # 0.15.1 : propulseurs en service, au choix (deux propulseurs ou plus)
            supplements["choisis"] = choisis

    u_eau, v_eau = _vitesses_eau(env, etat, modele)
    vitesse_surface = math.hypot(u_eau, v_eau)
    dimensions = navire.donnees["dimensions"]
    fond = grandeurs_fond(env.hauteurs_eau, vitesse_surface, 0.0, float(dimensions["d"]),
                          coefficient_bloc(navire.donnees)) if math.isfinite(vitesse_surface) else None
    return {
        "nom": nom,
        "n": _fini(n),
        "e": _fini(e),
        "lat": _fini(lat),
        "lon": _fini(lon),
        "cap_grille": _angle(psi_g),
        "cap_vrai": _angle(psi_g + gamma),
        "u": _fini(u),
        "v": _fini(v),
        "r": _fini(r),
        "vitesse_fond": _fini(vitesse_fond),
        "route_fond": route_fond,
        "vitesse_surface": _fini(vitesse_surface),
        "u_eau": _fini(u_eau),      # u_r signée (> 0 en avant) : sens de la vitesse surface du conning de la tout-en-un
        "v_avant": _fini(v + r * demi_longueur),
        "v_arriere": _fini(v - r * demi_longueur),
        **roulis,
        "barre_ordonnee": _fini(barre_ordonnee),
        "barres": [_fini(barre) for barre in barres],
        **barres_supplements,
        "regime_ordonne": _fini(regime_ordonne),
        "regimes": [_fini(regime) for regime in regimes],
        **supplements,
        **_fond(fond, _sondes(exercice, navire, nom, env, n, e, psi_g, fond, instantane.numero_pas)),
        **_fige(etat),
        **_feux(etat),
        **_marques(etat),
        **_route(etat),
        "alertes": _alertes(exercice, navire, n, e, psi_g) + _alerte_echouage(fond, etat),
    }


def _feux(etat: EtatNavire) -> dict[str, Any]:
    """Champ « feux » (J7) : feux de navigation allumés (entier, bit i : feu i de la description du navire), publié
    seulement s'il n'est pas nul (trames de la 0.13.2 inchangées, 12 octets au plus : budget de trame)."""
    feux = int(etat.discrets.get("feux", 0))
    return {"feux": feux} if feux else {}


def _marques(etat: EtatNavire) -> dict[str, Any]:
    """Champ « marques » (0.15.1) : marques de jour hissées, de haut en bas ; absent sans marque (trames de la 0.15.0
    inchangées)."""
    marques = str(etat.discrets.get("marques", ""))
    return {"marques": marques} if marques else {}


def _route(etat: EtatNavire) -> dict[str, Any]:
    """Champ « route » (0.18.0) : point visé et phase du suivi de route d'un PNJ ; absent sans route (trames de la
    0.17.0 inchangées). Vérité : publié dans l'état (poste instructeur, tout-en-un), ni dans monde ni dans instruments."""
    suivi = etat.discrets.get(CLE_ROUTE)
    if not isinstance(suivi, dict):
        return {}
    return {"route": etat_public_route(suivi, float(etat.nu[0]))}


def _alerte_echouage(fond: dict | None, etat: EtatNavire) -> list[str]:
    """Alerte `echouage` : critère de hauteur sous quille publiée, ou navire figé pour cause `echouage` (le figeage
    retient aussi le squat et la bande, que la hauteur publiée ne voit plus une fois le navire arrêté)."""
    fige = etat.discrets.get("fige")
    fige_echouage = isinstance(fige, dict) and fige.get("cause") == "echouage"
    return [ECHOUAGE] if fige_echouage or (fond is not None and fond["echouage"]) else []


def _fige(etat: EtatNavire) -> dict[str, Any]:
    """Champ « fige » (J6a) : cause et objet du contact qui a figé le navire ; absent pour un navire qui ne l'est pas
    (trames de la 0.12.0 inchangées)."""
    fige = etat.discrets.get("fige")
    if not isinstance(fige, dict):
        return {}
    return {"fige": {"cause": str(fige.get("cause", "")), "objet": str(fige.get("objet", ""))}}


def _fond(fond: dict | None, sondes: list[float | None]) -> dict[str, Any]:
    """Champs « hsq » (J5) et « sondes » (0.15.1), voir l'en-tête du module ; vide sans fond (zone sans bathymétrie
    ni profondeur). 0.13.2 : publiés à toute profondeur. « sonde » et « squat » ne sont plus publiés (0.15.1)."""
    if fond is None:
        return {}
    return {"hsq": _fini(round(fond["hsq"], DECIMALES_FOND)), "sondes": sondes}


def _sondes(exercice: Exercice, navire: NavireExercice, nom: str, env: EnvironnementLocal, n: float, e: float,
            psi_g: float, fond: dict | None, numero_pas: int | None = None) -> list[float | None]:
    """Distance de chaque transducteur du sondeur (avant, arrière) au fond, au centimètre (0.15.1, voir l'en-tête du
    module) ; [] sans fond. J12 : hauteurs d'eau du fournisseur d'environnement au pas (marée du moment, s'il en a
    une), sinon celles de la zone, moins l'enfoncement du navire en eau moins dense que celle de la zone, comme le
    fait la physique pour les hauteurs d'eau sous la carène (§ 5.8)."""
    if fond is None:
        return []
    enfoncement = float(navire.donnees["dimensions"]["d"]) + float(fond["squat"])
    abscisses = np.array(positions_sondeur(navire.donnees))
    fournisseur = exercice.monde.environnement
    hauteurs_points = getattr(fournisseur, "hauteurs_points", None)
    with np.errstate(invalid="ignore", over="ignore"):
        pn, pe = n + abscisses * math.cos(psi_g), e + abscisses * math.sin(psi_g)
        if hauteurs_points is not None and numero_pas is not None and math.isfinite(psi_g):
            hauteurs = hauteurs_points(int(numero_pas), pn, pe)
        else:
            hauteurs = exercice.zone.hauteurs_eau(pn, pe)
    enfoncement_eau = (fournisseur.enfoncement(nom, env.masse_volumique_eau)
                       if hasattr(fournisseur, "enfoncement") else 0.0)
    if enfoncement_eau > 0.0:
        hauteurs = np.maximum(hauteurs - enfoncement_eau, 0.0)
    return [_fini(round(float(h) - enfoncement, DECIMALES_FOND)) for h in hauteurs]


def _machine_dynamique(modele: Any) -> bool:
    """Vrai si le module machine du modèle a des actionneurs (machine dynamique, J4) : l'état publié se calcule alors
    sur une évaluation des modules."""
    return any(module.nom == MODULE_MACHINE and getattr(module, "variables", ())
               for module in getattr(modele, "modules", ()))


def _liste(valeur: Any, nombre: int) -> list[float] | None:
    """Liste de `nombre` nombres publiée par un module (ctx), sinon None (repli de l'appelant)."""
    if isinstance(valeur, (list, tuple)) and len(valeur) == nombre and nombre:
        try:
            return [float(element) for element in valeur]
        except (TypeError, ValueError):
            return None
    return None


def _consignes_regime(machine: dict, ctx: dict | None, commandes: Commandes,
                      noms_helices: tuple[str, ...]) -> list[float] | None:
    """Consigne de régime de chaque ligne d'une machine à modes (J4) : regime_vise de ctx["machine"]["lignes"], 0 pour
    une ligne dont le drapeau est ordonné (comme en 0.6.0, « drapeaux » de l'état) ou qui est en drapeau
    (ctx["drapeaux"]) ; None si le module ne la publie pas."""
    nombre = len(noms_helices)
    lignes = machine.get("lignes")
    if not isinstance(lignes, (list, tuple)) or len(lignes) != nombre or ctx is None:
        return None
    consignes = _liste([ligne.get("regime_vise") if isinstance(ligne, dict) else None for ligne in lignes], nombre)
    if consignes is None:
        return None
    drapeaux = ctx.get("drapeaux")
    if not (isinstance(drapeaux, (list, tuple)) and len(drapeaux) == nombre):
        drapeaux = [False] * nombre
    return [0.0 if drapeau or commandes.valeur(commande_drapeau(nom)) >= SEUIL_DRAPEAU else consigne
            for consigne, drapeau, nom in zip(consignes, drapeaux, noms_helices)]


def _machine(commandes: Commandes, noms_helices: tuple[str, ...], modes: tuple[str, ...],
             machine: dict) -> dict[str, Any]:
    """Champs « leviers », « modes », « pression_air », « compresseurs_air » et « alarmes_machine » (J4, voir l'en-tête
    du module), dans cet ordre ; chacun absent s'il est sans objet pour ce navire. `modes` : lignes d'une machine à
    modes (`commandes.lignes_mode`)."""
    champs: dict[str, Any] = {}
    if modes:
        champs["leviers"] = [_fini(float(commandes.valeur(commande_pas(ligne)))) for ligne in modes]
        lignes = machine.get("lignes")
        if isinstance(lignes, (list, tuple)) and len(lignes) == len(noms_helices):
            champs["modes"] = [str(lignes[noms_helices.index(ligne)].get("mode", "")) for ligne in modes]
    air = machine.get("air")
    if isinstance(air, dict) and air.get("pression_bar") is not None:
        champs["pression_air"] = _fini(float(air["pression_bar"]) * PASCALS_PAR_BAR)
        champs["compresseurs_air"] = bool(air.get("compresseurs", False))
        champs["alarmes_machine"] = [alarme for alarme, active in ((AIR_BAS, air.get("alarme_basse_pression")),
                                                                    (LANCEMENT_REFUSE, air.get("lancement_refuse")))
                                     if active]
    return champs


def _regime_ordonne(navire: NavireExercice, commandes: Commandes, indice: int, helice: str,
                    lignes_pas: tuple[str, ...]) -> float:
    """Régime ordonné (tr/s) de la ligne d'arbres nommée `helice` (indice dans [[helices]]) : ordre
    « regime_<nom> » à pas fixe ; à pas variable (0.6.0), le régime constant de la ligne si elle est embrayée, 0 si
    son drapeau est ordonné."""
    if helice not in lignes_pas:
        return float(commandes.valeur(commande_regime(helice)))
    if commandes.valeur(commande_drapeau(helice)) >= SEUIL_DRAPEAU:
        return 0.0
    return float(navire.donnees["helices"][indice]["regime_tr_min"]) / 60.0


def _contexte(modele: Any, etat: EtatNavire, commandes: Commandes, env: EnvironnementLocal) -> dict | None:
    """Contexte des modules (`integrateur.evaluer`, fonction pure) sur l'état et les ordres de l'instantané ; None si
    l'évaluation échoue (calcul divergent) : la publication ne s'arrête jamais là-dessus."""
    try:
        with np.errstate(all="ignore"):
            _, ctx = evaluer(modele, etat, commandes, env)
    except Exception:       # un état divergent ne doit pas empêcher la publication de l'état
        return None
    return ctx


def _pas_variable(navire: NavireExercice, commandes: Commandes, actionneurs: np.ndarray, variables: tuple[str, ...],
                  noms_helices: tuple[str, ...], lignes_pas: tuple[str, ...], ctx: dict | None) -> dict[str, Any]:
    """Champs « pas_ordonnes », « pas », « drapeaux » et « puissances » d'un navire à pas variable (0.6.0), dans
    l'ordre de [[helices]] (voir l'en-tête du module)."""
    helices = navire.donnees["helices"]
    publiees = list(ctx.get("helices", ())) if ctx is not None else []
    pas_ordonnes, pas, drapeaux, puissances = [], [], [], []
    puissances_publiees = ctx is not None
    for ligne in lignes_pas:
        indice = noms_helices.index(ligne)
        ordre = float(commandes.valeur(commande_pas(ligne)))
        grandeurs = publiees[indice] if indice < len(publiees) and isinstance(publiees[indice], dict) else {}
        if "P_D" in grandeurs:
            reel = float(grandeurs["P_D"]) / float(helices[indice]["P_D_max"])
        else:
            actionneur = _indice_actionneur(variables, commande_pas(ligne))
            reel = ordre if actionneur is None else float(actionneurs[actionneur])
        pas_ordonnes.append(_fini(ordre))
        pas.append(_fini(reel))
        drapeaux.append(bool(commandes.valeur(commande_drapeau(ligne)) >= SEUIL_DRAPEAU))
        if "puissance" in grandeurs:
            puissances.append(_fini(float(grandeurs["puissance"]) / 1000.0))       # W → kW
        else:
            puissances_publiees = False
    champs: dict[str, Any] = {"pas_ordonnes": pas_ordonnes, "pas": pas, "drapeaux": drapeaux}
    if puissances_publiees:
        champs["puissances"] = puissances
    return champs


def _vitesse_surface(env: EnvironnementLocal, etat: EtatNavire, modele: Any = None) -> float:
    """Norme de (u_r, v_r) : vitesse relative à l'eau (§ 5.2 ; repère des vitesses du navire, voir `_vitesses_eau`)."""
    return math.hypot(*_vitesses_eau(env, etat, modele))


def _alertes(exercice: Exercice, navire: NavireExercice, n: float, e: float, psi_g: float) -> list[str]:
    """Alertes du navire, dans l'ordre de ALERTES.

    Calcul divergent : un milieu non fini est hors zone ; sans cap fini, seul le milieu est cherché à terre.
    """
    zone = exercice.zone
    if not (math.isfinite(n) and math.isfinite(e)):
        return [HORS_ZONE]
    points = [(0.0, 0.0)]
    c, s = 1.0, 0.0
    if math.isfinite(psi_g):
        dimensions = navire.donnees["dimensions"]
        demi_longueur, demi_largeur = 0.5 * float(dimensions["Lpp"]), 0.5 * float(dimensions["B"])
        c, s = math.cos(psi_g), math.sin(psi_g)
        points += [(demi_longueur, 0.0), (-demi_longueur, 0.0), (0.0, demi_largeur), (0.0, -demi_largeur)]
    alertes = []
    # Repère navire (x avant, y tribord) → plan de calcul :
    # n = n_O + x·cos ψ_g − y·sin ψ_g ;  e = e_O + x·sin ψ_g + y·cos ψ_g.
    if any(zone.a_terre(n + x * c - y * s, e + x * s + y * c) for x, y in points):
        alertes.append(A_TERRE)
    if not zone.dans_emprise(n, e):
        alertes.append(HORS_ZONE)
    return alertes


@functools.lru_cache(maxsize=64)
def _indices_actionneurs(variables: tuple[str, ...], prefixe: str) -> tuple[int, ...]:
    """Indices dans `actionneurs` des variables « <prefixe><i> », rangés par i croissant."""
    trouves = []
    for indice, nom in enumerate(variables):
        suffixe = nom[len(prefixe):]
        if nom.startswith(prefixe) and suffixe.isdecimal():     # isdigit admettrait « ² », que int() refuse
            trouves.append((int(suffixe), indice))
    return tuple(indice for _, indice in sorted(trouves))


@functools.lru_cache(maxsize=64)
def _indice_actionneur(variables: tuple[str, ...], nom: str) -> int | None:
    """Indice dans `actionneurs` de la variable `nom`, None si le modèle ne la déclare pas."""
    return variables.index(nom) if nom in variables else None


def _fini(valeur: float) -> float | None:
    """Nombre JSON publiable : la valeur si elle est finie, sinon null (protocole : ni NaN ni infini)."""
    valeur = float(valeur)
    return valeur if math.isfinite(valeur) else None


def _angle(angle: float) -> float | None:
    """Cap ou route publiable : ramené dans [0, 2π[ s'il est fini, sinon null (math.fmod refuse l'infini)."""
    return angle_0_2pi(angle) if math.isfinite(angle) else None


# --- 0.16.0 (J9a) : flux « monde » et « instruments », vérité des capteurs ----------------------------------------
# Précision des nombres du flux « monde » (choix d'affichage : il ne sert qu'aux vues, qui interpolent) : positions au
# centimètre, angles au 1/100 000 de radian (0,0006°, 3 mm à 300 m), vitesses au millimètre par seconde, giration au
# micro-radian par seconde, régimes et pas au millième.
DECIMALES_MONDE = {"n": 2, "e": 2, "cap_grille": 5, "cap_vrai": 5, "u": 3, "v": 3, "r": 6, "gite": 5, "p": 6,
                   "tangage": 5, "pilonnement": 2,
                   "vitesse_surface": 3}
DECIMALES_MONDE_LISTES = 3
# J12 : fraction éclairée de la Lune au millième ; marée publiée (m) au centimètre ; visibilité locale au mètre.
DECIMALES_LUNE = 3
DECIMALES_MAREE = 2
# Quaternion du ciel étoilé : 1e-6 ≈ 0,4″, sous le pixel aux jumelles.
DECIMALES_CIEL = 6


def navires_publies(exercice: Exercice, instantane: Instantane) -> dict[str, dict[str, Any]]:
    """0.16.0 : partie « navires » du message etat, par nom, dans l'ordre du scénario (calculée une fois par
    publication, puis partagée par les flux etat, monde et instruments). Une seule conversion de repère pour tous les
    navires (les fonctions de geo.py sont vectorisées) ; une position non finie donne des NaN, publiés null, sans
    avertissement de numpy à chaque publication."""
    zone = exercice.zone
    navires = dict(exercice.navires)        # copie : le thread réseau ajoute ou retire du trafic pendant ce calcul
    noms = [nom for nom in navires if nom in instantane.etats]
    if not noms:
        return {}
    etats = [instantane.etats[nom] for nom in noms]
    n = np.array([float(etat.eta[0]) for etat in etats])
    e = np.array([float(etat.eta[1]) for etat in etats])
    with np.errstate(invalid="ignore", over="ignore"):
        lat, lon = zone.plan.vers_wgs84(n, e)
        gamma = np.radians(zone.plan.convergence(lat, lon))
    return {nom: _navire(exercice, navires[nom], nom, etat, instantane, float(lat[indice]),
                         float(lon[indice]), float(gamma[indice]))
            for indice, (nom, etat) in enumerate(zip(noms, etats))}


def navires_publies_ou(exercice: Exercice, instantane: Instantane,
                       navires: Mapping[str, dict[str, Any]] | None) -> Mapping[str, dict[str, Any]]:
    """Navires publiés donnés, sinon calculés (`navires_publies`)."""
    return navires_publies(exercice, instantane) if navires is None else navires


def champs_eclairage(eclairage: Mapping[str, Any] | None) -> dict[str, Any]:
    """0.16.0 : champ « eclairage » des flux (décalage de l'heure d'éclairage sur celle de l'exercice, s ; transition,
    s ; numéro du changement), publié seulement après un premier changement par l'instructeur."""
    if not eclairage or not int(eclairage.get("changement", 0)):
        return {}
    return {"eclairage": {"decalage": float(eclairage["decalage"]), "transition": float(eclairage["transition"]),
                          "changement": int(eclairage["changement"])}}


def _arrondi(valeur: Any, decimales: int) -> Any:
    return None if valeur is None else round(float(valeur), decimales) + 0.0


def message_monde(exercice: Exercice, instantane: Instantane, pause: bool, numero_exercice: int = 0,
                  declenche: bool = True, eclairage: Mapping[str, Any] | None = None,
                  navires: Mapping[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """0.16.0 (J9a) : message « monde » des fenêtres de vue : pose et mouvement de tous les navires (interpolation),
    régimes et pas réels (remous), feux et marques, environnement visible (mer selon le vent et le courant, visibilité,
    nuages, pluie) et éclairage (soleil à l'heure d'éclairage). Aucune commande ni mesure."""
    decalage = float((eclairage or {}).get("decalage", 0.0))
    liste = []
    for nom, publie in navires_publies_ou(exercice, instantane, navires).items():
        entree: dict[str, Any] = {"nom": nom}
        for cle in ("n", "e", "cap_grille", "cap_vrai", "u", "v", "r"):
            entree[cle] = _arrondi(publie[cle], DECIMALES_MONDE[cle])
        for cle in ("gite", "p", "tangage", "pilonnement"):           # 0.18.0 : tangage, pilonnement des PNJ
            if cle in publie:
                entree[cle] = _arrondi(publie[cle], DECIMALES_MONDE[cle])
        entree["vitesse_surface"] = _arrondi(publie["vitesse_surface"], DECIMALES_MONDE["vitesse_surface"])
        entree["regimes"] = [_arrondi(valeur, DECIMALES_MONDE_LISTES) for valeur in publie["regimes"]]
        if publie.get("pas"):
            entree["pas"] = [_arrondi(valeur, DECIMALES_MONDE_LISTES) for valeur in publie["pas"]]
        for cle in ("feux", "marques"):
            if cle in publie:
                entree[cle] = publie[cle]
        entree.update(champs_locaux_monde(exercice, instantane, publie, decalage))
        liste.append(entree)
    message = {"type": MONDE, "pas": int(instantane.numero_pas), "heure": _fini(instantane.heure),
               "pause": bool(pause), "navires": liste,
               "environnement": message_reglages(instantane.environnement),
               "soleil": message_soleil(exercice, instantane.heure + decalage)}
    lune = message_lune(exercice, instantane.heure + decalage)
    if lune is not None:
        message["lune"] = lune
    if numero_exercice:
        message["exercice"] = int(numero_exercice)
    if not declenche:
        message["declenche"] = False
    message.update(champs_eclairage(eclairage))
    fermees = portes_fermees_cabine(exercice, instantane)
    if fermees:                                    # 0.29.0 : absent sans porte fermée visible (messages inchangés)
        message["portes_fermees"] = fermees
    return message


def portes_fermees_cabine(exercice: Exercice, instantane: Instantane) -> list[str]:
    """0.29.0 : id triés des portes d'écluse à la fois visibles en cabine (clé « cabine » de plans_eau.json) et
    fermées (état effectif, forçage compris) ; la cabine en déduit ses feux, rien du forçage ne lui est publié."""
    fournisseur = exercice.monde.environnement
    maree = getattr(fournisseur, "monde", None)
    visibles = [q.id for q in getattr(maree, "portes", ()) if q.cabine]
    if not visibles:
        return []
    effectives = maree.portes_effectives(fournisseur.instant(instantane.numero_pas),
                                         instantane.environnement.portes_forcees)
    return sorted(pid for pid in visibles if not effectives[pid])


def message_instruments(exercice: Exercice, instantane: Instantane, nom: str, pause: bool, numero_exercice: int = 0,
                        declenche: bool = True, reglages: Mapping[str, Any] | None = None,
                        eclairage: Mapping[str, Any] | None = None,
                        navires: Mapping[str, dict[str, Any]] | None = None) -> dict[str, Any] | None:
    """0.16.0 (J9a) : message « instruments » du navire `nom` (fenêtres d'instruments et de commande de sa cabine) :
    état des commandes, alarmes, feux et marques, instruments en service, afficheurs allumés, transpondeur AIS ;
    aucune grandeur mesurée (elles partent en NMEA, des instruments en service). None si le navire
    n'est pas publié."""
    publie = navires_publies_ou(exercice, instantane, navires).get(nom)
    if publie is None:
        return None
    navire: dict[str, Any] = {"nom": nom, **{cle: publie[cle] for cle in CHAMPS_ETAT_COMMANDES if cle in publie}}
    instruments = list(getattr(exercice.navires.get(nom), "instruments", INSTRUMENTS))
    if instruments != list(INSTRUMENTS):
        navire["instruments"] = instruments
    reglages = reglages or {}
    allumes = list(reglages.get("afficheurs_allumes", ()))
    if allumes:
        navire["afficheurs_allumes"] = allumes
    ais = reglages.get("ais")
    if ais is not None:
        navire["ais"] = {"en_service": bool(ais.get("en_service", True)), "statut": int(ais.get("statut", 0))}
        # 0.20.0 (J11b) : données de voyage réglées (absentes : non disponibles).
        for cle, genre in (("destination", str), ("tirant", float), ("eta", str), ("personnes", int)):
            if ais.get(cle) not in (None, ""):
                navire["ais"][cle] = genre(ais[cle])
    decalage = float((eclairage or {}).get("decalage", 0.0))
    message = {"type": INSTRUMENTS_FLUX, "pas": int(instantane.numero_pas), "heure": _fini(instantane.heure),
               "pause": bool(pause), "navire": navire,
               "soleil": message_soleil(exercice, instantane.heure + decalage)}
    lune = message_lune(exercice, instantane.heure + decalage)
    if lune is not None:
        message["lune"] = lune
    if numero_exercice:
        message["exercice"] = int(numero_exercice)
    if not declenche:
        message["declenche"] = False
    return message


def verite_capteurs(exercice: Exercice, instantane: Instantane, nom: str,
                    publie: Mapping[str, Any] | None = None) -> dict[str, Any] | None:
    """0.16.0 (J9a) : grandeurs vraies du navire `nom` que mesurent ses capteurs (`pytheas.serveur.capteurs.mesurer`) :
    position WGS84, cap vrai, giration, vitesses fond et relatives à l'eau (repère des vitesses du navire, comme
    l'intégrateur), gîte et assiette, distances des transducteurs du sondeur au fond, tirants d'eau, vent vrai à 10 m
    (réglages effectifs : vent uniforme), abscisses des transducteurs du loch, barres réelles, heure UTC (début de
    l'exercice + temps de l'exercice + changement d'heure : une seule horloge). None si le navire n'est pas publié."""
    etat = instantane.etats.get(nom)
    navire = exercice.navires.get(nom)
    if etat is None or navire is None:
        return None
    if publie is None:
        publie = navires_publies(exercice, instantane).get(nom)
        if publie is None:
            return None
    env, _ = exercice.monde.environnement(nom, etat, instantane.numero_pas, instantane.environnement)
    u_r, v_r = _vitesses_eau(env, etat, navire.modele)
    debut = getattr(exercice, "debut", None)
    reglages = instantane.environnement
    vent_vitesse, vent_direction = float(reglages.vent_vitesse), float(reglages.vent_direction)
    if hasattr(exercice.monde.environnement, "reglages_locaux"):
        # J12 : vent vrai au navire (zones de l'instructeur et rafale comprises) : vent moyen plus rafale du repère de
        # calcul (sens « vers où va l'air »), ramené au vrai par la convergence, direction d'où il vient.
        w_n, w_e = (env.vent_vrai_10m + env.rafale).tolist()
        vent_vitesse = math.hypot(w_n, w_e)
        if vent_vitesse > 0.0 and publie.get("cap_vrai") is not None and publie.get("cap_grille") is not None:
            gamma = float(publie["cap_vrai"]) - float(publie["cap_grille"])
            vent_direction = angle_0_2pi(math.atan2(w_e, w_n) + gamma + math.pi)
    x_avant, x_arriere = positions_loch(navire.donnees)
    sondes = list(publie.get("sondes", ()))
    return {
        "lat": publie["lat"], "lon": publie["lon"], "cap_vrai": publie["cap_vrai"], "r": publie["r"],
        "u": publie["u"], "v": publie["v"], "u_r": _fini(u_r), "v_r": _fini(v_r),
        "vitesse_fond": publie["vitesse_fond"], "route_fond": publie["route_fond"],
        "gite": float(publie.get("gite") or 0.0), "assiette": _fini(float(etat.eta[4])),
        "sondes": sondes if len(sondes) == 2 else [None, None],
        "tirants": tirants_eau(navire.donnees),
        "vent_vitesse": vent_vitesse, "vent_direction": vent_direction,
        "x_loch_avant": x_avant, "x_loch_arriere": x_arriere,
        "barres": list(publie["barres"]),
        "utc": None if debut is None else debut + timedelta(
            seconds=float(instantane.heure) + float(getattr(exercice.monde, "eclairage", {}).get("decalage", 0.0))),
    }


def message_ciel(exercice: Exercice, heure: float, publie: Mapping[str, Any]) -> list[float] | None:
    """Orientation du ciel étoilé vue du navire (quaternion x, y, z, w, DECIMALES_CIEL ; `orientation_ciel`) à la date
    du début de l'exercice plus `heure` s ; None comme `message_soleil`, et pour un PNJ cinématique (aucune vue n'y est
    prise). Au navire, pas au centre de la zone : d'un bout à l'autre de la Manche, le ciel tourne de plusieurs degrés."""
    debut = getattr(exercice, "debut", None)
    est_cinematique = getattr(exercice.monde, "est_cinematique", None)
    if (debut is None or publie["lat"] is None or publie["lon"] is None or not math.isfinite(heure)
            or (est_cinematique is not None and est_cinematique(publie["nom"]))):
        return None
    quaternion = orientation_ciel(debut + timedelta(seconds=float(heure)), publie["lat"], publie["lon"])
    return [round(composante, DECIMALES_CIEL) for composante in quaternion]


def _environnement_retenu(exercice: Exercice) -> Any:
    retenu = getattr(exercice.monde, "environnement_retenu", None)
    return exercice.monde.environnement if retenu is None else retenu()


def champs_locaux_monde(exercice: Exercice, instantane: Instantane, publie: Mapping[str, Any],
                        decalage: float = 0.0) -> dict[str, Any]:
    """J12 : champs du navire dans le flux « monde » : hauteur de la marée au navire au-dessus du ZH de référence de
    la zone (« maree », m, DECIMALES_MAREE ; marée variable seulement : niveau de la mer de la vue 3D), visibilité
    locale (« visibilite », m, seulement quand une zone de l'instructeur la change : brume à la position de la
    caméra) et orientation du ciel étoilé (« ciel », `message_ciel`) à l'heure de l'exercice, changement d'heure compris
    (`decalage`, s)."""
    fournisseur = _environnement_retenu(exercice)       # en pause aussi : le niveau suit l'heure et la marée réglées
    champs: dict[str, Any] = {}
    n, e = publie.get("n"), publie.get("e")
    if n is None or e is None:
        return champs
    if getattr(fournisseur, "maree_variable", False):
        hauteur = np.ravel(fournisseur.surelevation(int(instantane.numero_pas), np.array([n]), np.array([e])))[0]
        champs["maree"] = _arrondi(hauteur, DECIMALES_MAREE)
    reglages = instantane.environnement
    if reglages.zones and hasattr(fournisseur, "visibilite_locale"):
        locale = fournisseur.visibilite_locale(reglages, float(n), float(e))
        if round(locale) != round(float(reglages.visibilite)):
            champs["visibilite"] = float(round(locale))
    ciel = message_ciel(exercice, instantane.heure + decalage, publie)
    if ciel is not None:
        champs["ciel"] = ciel
    return champs


def _vitesses_eau(env: EnvironnementLocal, etat: EtatNavire, modele: Any = None) -> tuple[float, float]:
    """(u_r, v_r) : vitesse fond moins le courant au milieu, dans le repère des vitesses du navire (comme
    `_vitesse_surface`)."""
    courant = env.courant_milieu
    u, v = float(etat.nu[0]), float(etat.nu[1])
    if np.any(courant != 0.0):
        if not np.all(np.isfinite(etat.eta[3:6])):
            return math.nan, math.nan
        angles = (angles_repere(modele, etat.eta) if hasattr(modele, "repere_horizontal")
                  else (etat.eta[3], etat.eta[4], etat.eta[5]))
        nu_c = matrice_rotation(*angles).T @ courant
        u, v = u - float(nu_c[0]), v - float(nu_c[1])
    return u, v
