# ETDEL © 2026 — monde simulé : navires, environnement local, commandes et réglages journalisés, pas de simulation
"""Le monde fait avancer tous les navires d'un pas fixe.

Ordre d'un pas (§ 4.8) :
1. les commandes reçues depuis le pas précédent sont appliquées et journalisées avec le numéro du pas (`journal`) ;
   de même les réglages d'environnement déposés (`journal_environnement`), dans l'ordre de leur dépôt ;
2. l'environnement local de chaque navire est calculé par le fournisseur d'environnement, avec le vent et le
   courant effectifs du pas (`environnement_effectif`, rampe comprise ; il peut faire avancer les générateurs du
   navire) ;
3. chaque navire est intégré par RK4, puis ses modules mettent à jour leurs états discrets.

Réglages d'environnement (J1b, § 11.1) : vent et courant uniformes de l'exercice (`ReglagesEnvironnement`, convention
marine, directions vraies). Les réglages initiaux sont donnés à la construction (section [environnement] du
scénario) et s'appliquent dès le départ, sans rampe ; chaque réglage déposé par `regler_environnement` est accepté
au début du pas suivant, comme une commande, et entre dans `journal_environnement` avec le numéro de ce pas (la
cible, format inchangé) : un rejeu qui redépose chaque réglage juste avant son pas retrouve la trajectoire au bit
près. `regler_environnement` peut être appelée depuis un autre thread que celui qui fait avancer le monde (le
serveur réseau, pendant que la boucle physique tourne) : le dépôt est protégé par un verrou.

Rampe des réglages (0.6.0, choix d'ETDEL du 27/10/2026) : un réglage accepté n'est plus appliqué en échelon. Le vent
et le courant effectifs (ceux que reçoit le fournisseur d'environnement) vont de leur valeur au pas d'acceptation k₀
vers la cible (`reglages_environnement`, le dernier réglage accepté) en RAMPE_ENVIRONNEMENT_S s de temps simulé, soit
N = RAMPE_ENVIRONNEMENT_S/dt pas : au pas k, valeur = départ + (cible − départ)·(k − k₀)/N, bornée à la cible à partir
de k₀ + N. L'interpolation porte sur les vecteurs, composantes Nord et Est vraies de vitesse·(cos direction,
sin direction), pas sur les angles : un vent qui passe du 090 au 270 faiblit, s'annule à mi-rampe et forcit de
l'autre bord, sans tourner par le Nord ni par le Sud (à mi-rampe, le résidu d'arrondi des composantes, sous
RESIDU_RAMPE fois la vitesse, est ramené à une vitesse exactement nulle, avec la direction de la cible). Vent et
courant ont chacun leur rampe (`Rampe`) : un réglage qui laisse la cible du vent (ou du courant) inchangée ne touche
pas à sa rampe en cours ; sinon la nouvelle rampe repart de la valeur effective au pas d'acceptation (y compris au
milieu d'une rampe). La rampe ne dépend que du numéro de pas, de la valeur de départ et de la cible : déterministe,
rejouée au bit près à partir du journal (qui garde les cibles) ; `instantane` et `restaurer` portent les rampes en
cours. Sans réglage en cours de route, le monde calcule exactement comme avant (cible en vigueur passée telle quelle
au fournisseur) ; un réglage égal à la cible en vigueur est journalisé mais ne change rien. La valeur du pas k est
celle de l'instant k·dt, appliquée pendant le pas k : l'effectif ne bouge qu'à partir du pas k₀ + 1 et vaut la cible
(le même objet) à partir du pas k₀ + N.

Ordres d'un navire à pièces nommées (0.5.0, règle générale en 0.6.0 : `pytheas.serveur.commandes`) : `recevoir` y
développe chaque ordre sans suffixe d'une famille de pièces nommées (`commandes.familles_modele` : « regime » en
« regime_<nom> » par hélice à pas fixe, « barre » en « barre_<nom> » par safran nommé, « pas » en « pas_<nom> » par
hélice à pas variable, « propulseur » en « propulseur_<nom> » à partir de deux propulseurs), un ordre suffixé du même
dépôt l'emportant ; les ordres en cours, le journal et donc le rejeu ne portent que des ordres suffixés pour ces
familles. Un navire sans pièce nommée garde « barre » et « regime ». Le monde ne borne pas les ordres : c'est le
serveur réseau qui le fait, avant de les déposer.

Visibilité (J12a, 0.11.0) : troisième grandeur des réglages (`ReglagesEnvironnement.visibilite`, m), sans effet sur
la physique (elle n'est lue que par les vues). Même rampe de RAMPE_ENVIRONNEMENT_S s, sur le coefficient d'extinction
de l'atmosphère, proportionnel à 1/V (loi de Koschmieder : σ = −ln 0,05 / V) : la brume s'épaissit ou se lève comme
s'ajoutent ou se retirent des particules, au lieu de ne s'installer qu'en fin de rampe (une rampe linéaire sur V
passerait 10 milles → 200 m presque toute la rampe au-dessus d'un mille). Rampe propre (`RampeVisibilite`), comme le
vent et le courant ; sans réglage de visibilité, rien ne change.
Météo visuelle (0.15.1) : couverture du ciel et pluie (`ReglagesEnvironnement.nuages`, `pluie`, 0 à 1), sans effet sur
la physique ; rampe linéaire de RAMPE_ENVIRONNEMENT_S s chacune (`RampeScalaire`), comme la visibilité.

L'heure de simulation vaut numero_pas × dt : elle ne dérive pas par accumulation d'arrondis.

Contacts (J6a, § 5.10 ; `pytheas.serveur.contacts`) : avec un examinateur de contacts (`contacts`, posé par l'exercice),
chaque pas, après les libérations et les ordres du pas et le calcul de l'environnement local de chaque navire, examine
les contacts de tous les navires sur leur état de début de pas (échouage, abordage, défense surchargée, ouvrage heurté,
bouée) ; un navire **figé** (`EtatNavire.discrets["fige"]`) garde sa position et son cap, ses vitesses sont nulles, il
n'est plus intégré et ses ordres sont ignorés (ni appliqués ni journalisés) ; le reste du monde continue. Les
événements de contact vont dans `evenements`. `liberer` (instructeur, tout thread) dépose une libération, appliquée au
début du pas suivant (avant les ordres du pas) et journalisée dans `journal_liberations` avec son numéro, comme un
ordre : le rejeu la redépose avant son pas. 0.13.2 (décision d'ETDEL) : au même pas, les ordres du navire libéré sont
remis à zéro (`commandes.ordres_a_zero` : barre et safrans à 0, régime au Stop, levier ou pas à 0, propulseurs à 0 ;
nombre de propulseurs en service, mode et drapeaux inchangés), et ces ordres entrent dans `journal` avec le numéro du
pas, avant les ordres déposés pour ce pas : le journal des ordres les porte, et le rejeu les redépose comme tout
ordre. Le rejeu pose `remise_a_zero_liberation` à faux (il ne remet pas à zéro de lui-même) : une session de la
0.13.0 ou de la 0.13.1, sans ces ordres, se rejoue telle qu'elle a été jouée. Sans examinateur (banc d'essais, essais du noyau) ou sans contact, le
monde calcule exactement comme en 0.12.0 (l'environnement de chaque navire est calculé avant toute intégration, dans le
même ordre ; il ne dépend que de l'état de début de pas).
Feux de navigation (J7, 0.14.0 ; `pytheas.serveur.feux_navire`) : `regler_feux` (serveur réseau, tout thread) dépose
un ordre de feux (nom du feu → 0 ou 1, avec la liste des feux du navire), appliqué au début du pas suivant, après les
libérations et avant les ordres du pas : l'état des feux (entier, bit i : feu i) est écrit dans
`EtatNavire.discrets["feux"]` (absent tant qu'aucun ordre n'a été donné : tous éteints), et l'ordre entre dans
`journal_feux` (pas, navire, feux) ; le rejeu le redépose avant son pas. Aucun effet sur la physique ; un navire figé
garde ses feux et en reçoit les ordres (feux d'un navire échoué). Événements des cabines (J7) : `noter_cabine`
(signal sonore, point de vue de la vue extérieure, relayés par le serveur réseau) dépose un événement, journalisé au
début du pas suivant dans `journal_cabines` (pas, événement), dans l'ordre des autres journaux ; sans effet sur le
monde, le rejeu ne le redépose pas.
Marques de jour (0.15.1) : `regler_marques` dépose les marques hissées (chaîne de lettres, de haut en bas, "" : aucune),
appliquées au début du pas suivant comme les feux (après eux) : `EtatNavire.discrets["marques"]` (absent : aucune),
`journal_marques` (pas, navire, marques), redéposées par le rejeu ; aucun effet sur la physique.
Pilote automatique (0.15.1 ; `pytheas.serveur.pilote`) : `regler_pilote` dépose un réglage retenu (borné par
`pilote.borner_reglage`), appliqué au début du pas suivant, après les marques et avant les ordres du pas, et journalisé
dans `journal_pilote` (pas, navire, réglage), redéposé par le rejeu. L'état du pilote vit dans
`EtatNavire.discrets["pilote"]` (absent tant qu'aucun réglage n'a été donné : manuel). Un ordre de barre (« barre » ou
« barre_<nom> ») appliqué au navire, y compris la remise à zéro d'une libération, remet le pilote en manuel. Puis, pour
chaque navire non figé dont le pilote n'est pas en manuel, la barre du pilote (`pilote.pas_pilote`, sur l'état de début
de pas, cap vrai par la convergence `convergence(n, e)` posée par l'exercice) devient l'ordre de barre du navire
(développé par safran nommé), sans entrer dans `journal` : le rejeu la recalcule. Sans réglage du pilote, le monde
calcule exactement comme en 0.15.0.
Propulseurs d'étrave (0.15.1, demandes d'ETDEL) : `_appliquer` garde un seul des deux ordres de propulseurs en service,
le dernier reçu : « propulseurs_choisis » (masque, au choix) ou « propulseurs_en_service » (nombre, J6a, relu des
journaux anciens) ; le regroupement est celui de `commandes.regrouper_propulseurs`. L'alimentation des propulseurs dans
le seul mode requis de la machine (E-Flexer : mode manœuvre) est une règle du module propulseurs_lateraux, fonction des
ordres en cours : rien de plus dans le monde ; le rejeu la lève pour une session antérieure à la 0.15.1.
Service des propulseurs (0.15.2, ETDEL : « le mode manœuvre ne doit pas allumer les propulseurs ; il doit permettre de
les allumer ») : avec `regle_service_propulseurs` (vrai par défaut), un navire à mode requis entre au monde sans
propulseur en service (`commandes.ordres_initiaux_propulseurs`, ordres en cours de départ, non journalisés : refaits au
rejeu), et `_appliquer` passe les ordres fusionnés par `commandes.regle_service_propulseurs` avant le regroupement : hors
du mode requis, « propulseurs_choisis » est ramené à 0 (mise en service sans effet ; repasser en mode combiné déclenche
les propulseurs en service). Fonction des ordres journalisés : le rejeu la refait. Le rejeu d'une session antérieure à
la 0.15.2 la lève (`lever_regle_service_propulseurs`, avant le premier pas).
Déplacement par l'instructeur (0.15.2, demande d'ETDEL : « déséchouer un élève échoué ») : `deplacer` (tout thread)
dépose un navire à placer en (n, e), au cap grille donné, à la vitesse fond donnée (u, les autres vitesses nulles,
roulis, tangage et pilonnement nuls ; `etat_deplace`), appliqué au début du pas suivant, après les libérations et avant
les feux et les ordres du pas, et journalisé dans `journal_deplacements` (pas, navire, n, e, cap grille, vitesse) ;
le rejeu le redépose avant son pas. Les actionneurs (barre, machine, pas, propulseurs), les ordres en cours, les feux,
les marques et le pilote ne changent pas ; un navire figé est aussi libéré par le dépôt d'une libération (serveur,
règles de la 0.13.2). Le serveur ne l'accepte qu'exercice en pause : rien ne tourne entre le dépôt et le pas qui
l'applique, et `apercu_en_attente` donne aux postes, en attendant, l'état qui sera celui de ce pas.
Acquittement des alarmes (0.15.2, ETDEL : « l'alarme acquittée sur une fenêtre devrait l'être sur toutes les fenêtres
et stopper le buzzer ») : `acquitter` (serveur réseau, tout thread) note aussitôt, pour le navire et l'alarme (code
« genre:nom » du protocole, `protocole.lire_code_alarme`), le numéro du pas en cours dans `acquittements`
(navire → {alarme : pas}) et dans `journal_acquittements` (pas, navire, alarme) ; le rejeu le redépose avant ce pas.
Noté tout de suite, sans attendre le pas suivant : l'exercice peut être en pause, et le buzzer doit s'arrêter
aussitôt. Aucun effet sur la physique ni sur les états : une fenêtre tient une alarme pour acquittée si le pas de son
acquittement n'est pas antérieur au début de l'occurrence qu'elle voit (une alarme qui cesse puis revient après
l'acquittement est une nouvelle alarme, à acquitter).
0.16.0 (J9a) :
- Réglages des cabines sans effet sur la physique, notés aussitôt et journalisés avec le pas en cours, comme les
  acquittements (l'exercice peut être en pause ; le rejeu les redépose avant ce pas) : afficheurs allumés de chaque
  navire (`regler_afficheur`, interrupteur de chaque copie d'un afficheur, tous éteints au départ : un afficheur éteint
  ne coupe pas le capteur, ni la source du pilote ; l'unité principale éteinte coupe ses phrases NMEA, § 6.5,
  `flux.capteurs_eteints`, d'après « unites_principales », unités présentes dans la cabine) et transpondeur AIS (`regler_ais` : en service, statut de
  navigation), dans `reglages_cabines` (navire → {"afficheurs_allumes": ["instrument/copie", ...], "ais": {...}}) et
  `journal_reglages` (pas, navire, clé, valeur).
- Heure de l'exercice (une seule horloge, ETDEL du 16/12/2026) : `eclairage` = décalage (s) de l'heure de l'exercice sur
  début + temps écoulé, durée de la transition (s, faite par les vues) et numéro du changement ;
  `regler_eclairage` (instructeur, à tout moment) le publie aussitôt ; il est journalisé (`journal_eclairage`) au
  début du pas suivant, où la nuit des feux du trafic et la marée (hauteur, courant) le prennent ; l'heure UTC du GPS,
  le soleil et la lune le suivent aussi. Sessions antérieures (entrée du journal sans « horloge ») : sans effet sur la marée.
- Réglage d'environnement accepté au pas 0 d'un exercice lancé en pause (`sans_rampe_au_depart`, posé par la salle :
  avant le déclenchement du temps, les réglages de l'instructeur sont des conditions initiales) : sans rampe.
- Pilote automatique : loi du pilote des navires neufs (`loi_pilote` ; le rejeu d'une session antérieure pose
  `pilote.LOI_0151`) ; source du cap (GYRO 1, GYRO 2, mêmes mesures jusqu'à J16, ou compas magnétique :
  `mesures_pilote(source=…)`, cap compas tiré de la déclinaison de la zone (ou de la variation WMM2025 au navire, `variation`) et de la
  déviation du navire, `magnetisme`, posés par l'exercice) ; au changement de source, `regler` reçoit les mesures de la nouvelle source (reprise sans
  à-coup) ; sources absentes (`sources_absentes` : instrument hors service, `instruments` posés par l'exercice) :
  réglage refusé, retour en manuel, alarme (`pilote.surveiller_source`).
- `apercu_en_attente` compte aussi les ordres déposés (exercice lancé en pause : les cabines règlent leurs commandes,
  qui prennent effet au déclenchement du temps, et les voient aussitôt) et, au pas 0, l'environnement déposé.
0.18.0 (J10, navires PNJ cinématiques ; décision d'ETDEL du 02/11/2026) :
- PNJ (`pnj` : navires sans cabine, posés par l'exercice avec leurs `parametres_cinematiques`) : ni RK4, ni barre, ni
  machine ; chaque pas, après l'environnement local de chaque navire (calculé pour tous, dans le même ordre : contacts,
  générateurs) et l'examen des contacts, chaque PNJ non figé avance par `trafic.cinematique.avancer_pnj` (route suivie
  géométriquement, vitesse et giration bornées, mouvements illustratifs selon le vent effectif du pas), fonction pure
  de son état, de l'heure et du vent : rejouée sans journal propre. Un PNJ figé (abordage, échouage) reste figé. Ses
  ordres éventuels sont gardés, sans effet ; le pilote automatique ne le conduit pas. Un navire de cabine reste
  physique, au bit près comme en 0.17.0 (un monde sans PNJ calcule exactement comme en 0.17.0). Un navire de `pnj` sans
  paramètres cinématiques (rejeu d'une session antérieure à la 0.18.0 : l'exercice n'en pose pas) est intégré par RK4.
- Route d'un PNJ : `regler_route` (instructeur, tout thread) dépose une route canonique (ou None : sans route),
  appliquée au début du pas suivant, après le pilote et avant les ordres : `EtatNavire.discrets["route"]` =
  `cinematique.route_initiale(route)` ; sans route, la clé est retirée : le PNJ garde cap et vitesse ; journalisée
  dans `journal_routes` (pas, navire, route), redéposée par le rejeu. Événements de route (genre « route ») ajoutés à
  `evenements` avec le pas et le navire ; un PNJ dont la route finit par « disparaître » est retiré au début du pas
  suivant (`_retirer`).
- Feux et marques des PNJ (`pnj` : navires sans cabine, posés par l'exercice ; `feux_navire.feux_pnj`) : chaque pas,
  à la fin, après l'avance des navires (le statut changé à un point de route, l'erre et le figé de ce pas compris,
  pour qu'un état publié n'ait jamais un statut et des marques en désaccord), avant le numéro de pas suivant, l'état
  des feux et des marques de chaque PNJ est tiré de son statut (0.26.0, `statut_pnj` :
  discrets["statut"], ou échoué, non maître de sa manœuvre quand il est figé), de son erre et de la nuit (`nuit` :
  heure d'éclairage → vrai de nuit, posé par l'exercice, évalué à la seconde d'éclairage entière pour rester une
  fonction du pas) ou de la
  visibilité réduite ; non journalisé (fonction de l'état, des réglages d'environnement et de l'éclairage
  journalisés : refait au rejeu).
- PNJ ajoutés et retirés en direct (instructeur, 4e temps du déroulé) : `ajouter_en_direct` dépose un navire déjà
  préparé (modèle, état de départ, ordres initiaux, paramètres, géométrie des contacts) et `retirer_en_direct` un
  retrait, appliqués au tout début du pas suivant et journalisés dans `journal_pnj` (pas, action, description : pour
  un ajout, la description du navire et son état de départ complet, relus tels quels par le rejeu, au bit près).
- Marée d'un monde réglée par l'instructeur : `regler_maree` dépose un fournisseur neuf (construit hors du fil de la
  physique, `environnement.maree_monde.fournisseur_regle`) qui remplace `environnement` au début du pas suivant, après
  les zones ; journalisé dans `journal_maree` (pas, réglages convertis), le rejeu reconstruit le même fournisseur.
Trafic et vectorisation multi-navires viendront avec leurs jalons.
"""

from __future__ import annotations

import copy
import dataclasses
import math
import threading
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

from pytheas.commun.protocole import (
    COMMANDE_CHOIX_PROPULSEURS, COMMANDE_EN_SERVICE, INSTRUMENTS, PREFIXE_BARRE, TRANSITION_ECLAIRAGE_DEFAUT,
    angle_0_2pi,
)
from pytheas.commun.types import (
    Commandes, EnvironnementLocal, EtatNavire, ReglagesEnvironnement, ZoneEnvironnement,
)
from pytheas.serveur.commandes import (
    developper, familles_modele, ordres_a_zero, ordres_initiaux_propulseurs, regle_service_propulseurs,
    regrouper_propulseurs,
)
from pytheas.serveur.feux_navire import appliquer_feux
from pytheas.serveur.integrateur import ModeleNavire, pas_rk4
from pytheas.serveur.pilote import (
    LOI_PILOTE, MODE_PILOTE_MANUEL, SOURCE_MAGNETIQUE, SOURCES_CAP, Mesures, ParametresPilote, pas_pilote,
    pilote_initial, regler as regler_pilote_etat, reprendre_manuel, source as source_pilote, source_retenue,
    surveiller_source,
)
from pytheas.serveur.capteurs import cap_compas
from pytheas.serveur.feux_navire import feux_pnj, marques_pnj, situation_pnj
from pytheas.serveur.trafic import cinematique

PAS_NOMINAL = 0.02  # s : pas fixe de 20 ms (§ 4.8)
# s de temps simulé : durée de la rampe d'un réglage d'environnement accepté (choix d'ETDEL du 27/10/2026).
RAMPE_ENVIRONNEMENT_S = 60.0
# Tolérance numérique, pas une grandeur physique (ESTIME, méthode) : à mi-rampe d'un renversement exact (090 → 270,
# même vitesse), cos et sin des directions en flottant ne s'annulent pas exactement et la somme des vecteurs laisse un
# résidu d'arrondi, mesuré de 0,6 à 1,3·10⁻¹⁶ fois la vitesse (de l'ordre de l'epsilon machine, 2,2·10⁻¹⁶) sur les
# renversements 000 → 180, 045 → 225, 090 → 270 et 135 → 315 ; une vitesse effective sous RESIDU_RAMPE fois la plus
# grande des deux extrémités est ce résidu, donc nulle. 10⁻¹² laisse un facteur de plusieurs milliers au-dessus du
# résidu et reste sous 10⁻¹⁰ m/s pour toute vitesse réglable.
RESIDU_RAMPE = 1e-12

# 0.15.2 : états discrets des contacts suivis (dégagement, bouées, défenses), oubliés quand l'instructeur déplace le
# navire : ils décrivaient des contacts à l'ancienne position.
DISCRETS_CONTACTS_DEPLACEMENT = ("fige", "degagement", "bouees", "defenses")


def etat_deplace(etat: EtatNavire, n: float, e: float, cap_grille: float, vitesse: float) -> EtatNavire:
    """0.15.2 : état d'un navire déplacé par l'instructeur (fonction pure) : milieu en (n, e), cap grille `cap_grille`,
    à plat (pilonnement, roulis et tangage nuls), vitesse fond `vitesse` en avant (u ; v, w, p, q, r nuls) ;
    actionneurs, générateurs aléatoires et autres états discrets inchangés ; figé et contacts suivis oubliés."""
    eta = etat.eta.copy()
    eta[:] = 0.0
    eta[0], eta[1], eta[5] = float(n), float(e), float(cap_grille)
    nu = etat.nu.copy()
    nu[:] = 0.0
    nu[0] = float(vitesse)
    discrets = {cle: valeur for cle, valeur in etat.discrets.items() if cle not in DISCRETS_CONTACTS_DEPLACEMENT}
    return EtatNavire(eta, nu, etat.actionneurs.copy(), discrets, etat.aleas)


FournisseurEnvironnement = Callable[[str, EtatNavire, int, ReglagesEnvironnement], tuple[EnvironnementLocal, dict]]
"""(nom du navire, état, numéro du pas, réglages effectifs à ce pas, rampe comprise) → (environnement local, nouvel état
des générateurs du navire). Vecteurs d'EnvironnementLocal dans le repère de calcul, sens « vers où va le fluide » ; la conversion des
directions vraies des réglages vers le repère de calcul se fait par la convergence γ à la position du navire
(ψ_g = ψ − γ, § 4.7). Fonction pure (§ 4.5) : le monde et la publication l'appellent chacun de leur côté."""


def environnement_calme(nom: str, etat: EtatNavire, numero_pas: int,
                        reglages: ReglagesEnvironnement) -> tuple[EnvironnementLocal, dict]:
    """Eau profonde, sans vent ni courant quels que soient les réglages ; ne consomme aucun aléa."""
    return EnvironnementLocal(), etat.aleas


@dataclass
class EntreeJournal:
    numero_pas: int
    navire: str
    ordres: Mapping[str, float]


@dataclass(frozen=True)
class Rampe:
    """Rampe d'un vecteur de l'environnement (vent ou courant) : de `depart` au pas `pas_debut` à `cible` au pas
    `pas_debut + nombre_pas`, par interpolation linéaire des composantes Nord et Est vraies (en-tête du module).

    `depart` et `cible` : (vitesse en m/s, direction vraie en rad dans [0, 2π[), dans la convention marine du réglage
    (le vent par la direction d'où il vient, le courant par celle vers où il porte) ; interpoler le vecteur « d'où
    vient » ou le vecteur « vers où va l'air » donne la même valeur (l'un est l'opposé de l'autre). Immuable : un
    instantané en garde la référence.
    """

    pas_debut: int
    nombre_pas: int
    depart: tuple[float, float]
    cible: tuple[float, float]

    def finie(self, numero_pas: int) -> bool:
        """Vrai à partir du pas où la valeur est la cible."""
        return numero_pas - self.pas_debut >= self.nombre_pas

    def valeur(self, numero_pas: int) -> tuple[float, float]:
        """(vitesse, direction) au pas `numero_pas` : `depart` jusqu'à `pas_debut`, `cible` (le tuple lui-même) à
        partir de `pas_debut + nombre_pas`. Vitesse nulle en cours de rampe (vecteurs opposés à mi-rampe, où ne
        reste qu'un résidu d'arrondi sous RESIDU_RAMPE fois la plus grande des deux vitesses) : exactement 0, direction
        de la cible."""
        k = numero_pas - self.pas_debut
        if k <= 0:
            return self.depart
        if k >= self.nombre_pas:
            return self.cible
        f = k / self.nombre_pas
        (v0, a0), (v1, a1) = self.depart, self.cible
        n0, e0 = v0 * math.cos(a0), v0 * math.sin(a0)
        n1, e1 = v1 * math.cos(a1), v1 * math.sin(a1)
        n, e = n0 + (n1 - n0) * f, e0 + (e1 - e0) * f
        vitesse = math.hypot(n, e)
        if vitesse <= RESIDU_RAMPE * max(v0, v1):
            return 0.0, a1
        return vitesse, angle_0_2pi(math.atan2(e, n))


@dataclass(frozen=True)
class RampeVisibilite:
    """Rampe de la visibilité (J12a) : 1/V linéaire de `depart` au pas `pas_debut` à `cible` au pas
    `pas_debut + nombre_pas` (m, visibilités > 0). Immuable."""

    pas_debut: int
    nombre_pas: int
    depart: float
    cible: float

    def finie(self, numero_pas: int) -> bool:
        return numero_pas - self.pas_debut >= self.nombre_pas

    def valeur(self, numero_pas: int) -> float:
        k = numero_pas - self.pas_debut
        if k <= 0:
            return self.depart
        if k >= self.nombre_pas:
            return self.cible
        f = k / self.nombre_pas
        return 1.0 / (1.0 / self.depart + (1.0 / self.cible - 1.0 / self.depart) * f)


@dataclass(frozen=True)
class RampeScalaire:
    """Rampe linéaire d'une grandeur sans effet physique (0.15.1 : nuages, pluie), de `depart` au pas `pas_debut` à
    `cible` au pas `pas_debut + nombre_pas`. Immuable."""

    pas_debut: int
    nombre_pas: int
    depart: float
    cible: float

    def finie(self, numero_pas: int) -> bool:
        return numero_pas - self.pas_debut >= self.nombre_pas

    def valeur(self, numero_pas: int) -> float:
        k = numero_pas - self.pas_debut
        if k <= 0:
            return self.depart
        if k >= self.nombre_pas:
            return self.cible
        return self.depart + (self.cible - self.depart) * (k / self.nombre_pas)


def _vent(reglages: ReglagesEnvironnement) -> tuple[float, float]:
    return reglages.vent_vitesse, reglages.vent_direction


def _courant(reglages: ReglagesEnvironnement) -> tuple[float, float]:
    return reglages.courant_vitesse, reglages.courant_direction


def reglages_effectifs(cible: ReglagesEnvironnement, rampe_vent: Rampe | None, rampe_courant: Rampe | None,
                       numero_pas: int, rampe_visibilite: RampeVisibilite | None = None,
                       rampe_nuages: RampeScalaire | None = None,
                       rampe_pluie: RampeScalaire | None = None,
                       rampe_facteur_rafale: RampeScalaire | None = None) -> ReglagesEnvironnement:
    """Vent, courant, visibilité, nuages et pluie effectifs au pas `numero_pas` : la cible elle-même (même objet) sans
    rampe en cours à ce pas, sinon la valeur de chaque rampe (la cible pour une grandeur sans rampe)."""
    rampes = (rampe_vent, rampe_courant, rampe_visibilite, rampe_nuages, rampe_pluie, rampe_facteur_rafale)
    if all(rampe is None or rampe.finie(numero_pas) for rampe in rampes):
        return cible
    vent = _vent(cible) if rampe_vent is None else rampe_vent.valeur(numero_pas)
    courant = _courant(cible) if rampe_courant is None else rampe_courant.valeur(numero_pas)
    visibilite = cible.visibilite if rampe_visibilite is None else rampe_visibilite.valeur(numero_pas)
    nuages = cible.nuages if rampe_nuages is None else rampe_nuages.valeur(numero_pas)
    pluie = cible.pluie if rampe_pluie is None else rampe_pluie.valeur(numero_pas)
    facteur = cible.facteur_rafale if rampe_facteur_rafale is None else rampe_facteur_rafale.valeur(numero_pas)
    return ReglagesEnvironnement(vent[0], vent[1], courant[0], courant[1], visibilite, nuages, pluie, facteur,
                                 cible.zones)


@dataclass(frozen=True)
class TransitionZone:
    """J12 : zone d'environnement qui apparaît (intensité de `depart` à 1) ou disparaît (de `depart` à 0) en
    RAMPE_ENVIRONNEMENT_S s à partir du pas `pas_debut` (même rampe que le vent réglé). Immuable."""

    zone: ZoneEnvironnement
    pas_debut: int
    nombre_pas: int
    apparition: bool
    depart: float

    def finie(self, numero_pas: int) -> bool:
        return numero_pas - self.pas_debut >= self.nombre_pas

    def intensite(self, numero_pas: int) -> float:
        k = min(max(numero_pas - self.pas_debut, 0), self.nombre_pas)
        cible = 1.0 if self.apparition else 0.0
        return self.depart + (cible - self.depart) * (k / self.nombre_pas)


@dataclass(frozen=True)
class DepotPnj:
    """0.18.0 : PNJ préparé pour être ajouté en direct (`Monde.ajouter_en_direct`) : modèle du navire (jamais évalué :
    commandes, actionneurs), état de départ cinématique et ordres (vides), paramètres du pilote de cap (inutilisés par
    un PNJ, gardés pour les lectures communes) et cinématiques, géométrie des contacts, magnétisme (déclinaison,
    déviation), noms des feux ; `description` : ce que garde le journal (navire du message pnj, état de départ complet
    et ordres), relu tel quel par le rejeu."""

    nom: str
    modele: ModeleNavire
    etat: EtatNavire
    ordres: Mapping[str, float]
    parametres_pilote: ParametresPilote
    parametres_cinematiques: Any
    geometrie: Any
    magnetisme: tuple[float, tuple[float, ...]]
    noms_feux: tuple[str, ...]
    description: Mapping[str, Any]


def etat_journal(etat: EtatNavire) -> dict[str, Any]:
    """0.18.0 : état complet d'un navire pour le journal (nombres écrits par repr, relus au bit près)."""
    return {"eta": [float(x) for x in etat.eta], "nu": [float(x) for x in etat.nu],
            "actionneurs": [float(x) for x in etat.actionneurs], "discrets": copy.deepcopy(etat.discrets),
            "aleas": copy.deepcopy(etat.aleas)}


def etat_depuis_journal(lu: Mapping[str, Any]) -> EtatNavire:
    """0.18.0 : état relu du journal (`etat_journal`)."""
    import numpy as np

    return EtatNavire(np.array(lu["eta"], dtype=float), np.array(lu["nu"], dtype=float),
                      np.array(lu["actionneurs"], dtype=float), copy.deepcopy(dict(lu["discrets"])),
                      copy.deepcopy(dict(lu.get("aleas", {}))))


def a_l_heure(fournisseur: Any, decalage: float) -> Any:
    """Le fournisseur d'environnement à l'heure de l'exercice décalée de `decalage` s (marée, courant) ; le même s'il y est
    déjà ou s'il n'a pas d'horloge (environnement uniforme)."""
    if getattr(fournisseur, "decalage", decalage) == decalage:
        return fournisseur
    return dataclasses.replace(fournisseur, decalage=decalage, _cache={})


@dataclass
class Monde:
    dt: float = PAS_NOMINAL
    environnement: FournisseurEnvironnement = environnement_calme
    modeles: dict[str, ModeleNavire] = field(default_factory=dict)
    etats: dict[str, EtatNavire] = field(default_factory=dict)
    commandes: dict[str, Commandes] = field(default_factory=dict)
    numero_pas: int = 0
    journal: list[EntreeJournal] = field(default_factory=list)
    # Réglages d'environnement en vigueur, c'est-à-dire la cible du dernier réglage accepté (réglages initiaux : ceux
    # du scénario, appliqués sans rampe), et journal de leurs changements (cibles, avec le pas d'acceptation).
    reglages_environnement: ReglagesEnvironnement = field(default_factory=ReglagesEnvironnement)
    journal_environnement: list[tuple[int, ReglagesEnvironnement]] = field(default_factory=list)
    # Rampes en cours du vent et du courant effectifs vers leur cible (None : effectif = cible), immuables.
    rampe_vent: Rampe | None = None
    rampe_courant: Rampe | None = None
    rampe_visibilite: RampeVisibilite | None = None          # J12a
    rampe_nuages: RampeScalaire | None = None                # 0.15.1
    rampe_pluie: RampeScalaire | None = None
    rampe_facteur_rafale: RampeScalaire | None = None        # J12
    # J12 : zones d'environnement de l'instructeur en vigueur (cibles ; celles du scénario, sans rampe), transitions en
    # cours (apparition ou disparition), journal (pas, zones) et dépôts en attente.
    zones_environnement: tuple[ZoneEnvironnement, ...] = ()
    transitions_zones: tuple[TransitionZone, ...] = ()
    journal_zones: list[tuple[int, tuple[ZoneEnvironnement, ...]]] = field(default_factory=list)
    _zones_en_attente: list[tuple[ZoneEnvironnement, ...]] = field(default_factory=list, repr=False)
    # Marée d'un monde réglée par l'instructeur : journal (pas, réglages convertis : maree_coefficient, maree_port,
    # maree_pm_h) et dépôts en attente (fournisseur neuf, réglages), appliqués au début du pas suivant.
    journal_maree: list[tuple[int, dict]] = field(default_factory=list)
    _maree_en_attente: list[tuple[Any, dict]] = field(default_factory=list, repr=False)
    _retenu: tuple | None = field(default=None, repr=False)      # dernier rendu de `environnement_retenu`
    # Portes d'écluse forcées fermées par l'instructeur (§ 5.8) : jeu en vigueur, journal (pas, id triés) et dépôts en
    # attente ; amorcé par `reglages_environnement.portes_forcees` (scénario).
    portes_forcees: frozenset = frozenset()
    journal_portes: list[tuple[int, list[str]]] = field(default_factory=list)
    _portes_en_attente: list[frozenset] = field(default_factory=list, repr=False)
    # J6a : examinateur des contacts (`contacts.ControleurContacts`, None : aucun), événements de contact, libérations
    # journalisées (pas, navire) et en attente du pas suivant.
    contacts: Any = None
    evenements: list[dict] = field(default_factory=list)
    journal_liberations: list[tuple[int, str]] = field(default_factory=list)
    # 0.13.2 : ordres remis à zéro à la libération (et journalisés) ; faux au rejeu, qui redépose ceux du journal.
    remise_a_zero_liberation: bool = True
    # 0.15.2 : règle du service des propulseurs d'un navire à mode requis (en-tête) ; levée au rejeu d'une session
    # antérieure (`lever_regle_service_propulseurs`).
    regle_service_propulseurs: bool = True
    _ordres_initiaux: dict[str, dict[str, float]] = field(default_factory=dict, repr=False)
    _liberations_en_attente: list[str] = field(default_factory=list, repr=False)
    # 0.15.2 : déplacements par l'instructeur journalisés (pas, navire, n, e, cap grille, vitesse) et en attente
    # (navire, n, e, cap grille, vitesse).
    journal_deplacements: list[tuple[int, str, float, float, float, float]] = field(default_factory=list)
    _deplacements_en_attente: list[tuple[str, float, float, float, float]] = field(default_factory=list, repr=False)
    # J7 : ordres de feux journalisés (pas, navire, feux) et en attente (navire, feux, noms des feux du navire) ;
    # événements des cabines (signal, vue) journalisés (pas, événement) et en attente.
    journal_feux: list[tuple[int, str, dict]] = field(default_factory=list)
    journal_cabines: list[tuple[int, dict]] = field(default_factory=list)
    _feux_en_attente: list[tuple[str, dict, tuple]] = field(default_factory=list, repr=False)
    # 0.15.1 : marques de jour journalisées (pas, navire, marques) et en attente (navire, marques) ; réglages du pilote
    # journalisés (pas, navire, réglage) et en attente ; paramètres du pilote de chaque navire et convergence des
    # méridiens γ(n, e) (rad, posées par l'exercice ; None : 0).
    journal_marques: list[tuple[int, str, str]] = field(default_factory=list)
    journal_pilote: list[tuple[int, str, dict]] = field(default_factory=list)
    parametres_pilote: dict[str, ParametresPilote] = field(default_factory=dict)
    convergence: Callable[[float, float], float] | None = None
    # Variation magnétique (rad, > 0 Est) au point (n, e), posée par l'exercice d'une zone sans [magnetisme] (modèle
    # WMM2025) ; None : déclinaison de `magnetisme`.
    variation: Callable[[float, float], float] | None = None
    _marques_en_attente: list[tuple[str, str]] = field(default_factory=list, repr=False)
    # 0.15.2 : acquittements des alarmes (navire → {alarme : pas}) et leur journal (pas, navire, alarme).
    acquittements: dict[str, dict[str, int]] = field(default_factory=dict)
    journal_acquittements: list[tuple[int, str, str]] = field(default_factory=list)
    # 0.16.0 : réglages des cabines sans effet physique (afficheurs éteints, AIS) et leur journal (pas, navire, clé,
    # valeur) ; heure d'éclairage (décalage sur l'heure de l'exercice, s ; transition, s ; numéro du changement) et son
    # journal (pas, décalage, transition) ; loi des pilotes neufs ; magnétisme de chaque navire (déclinaison de la
    # zone, rad ; coefficients de déviation A à E du navire, rad), posé par l'exercice (absent : 0).
    reglages_cabines: dict[str, dict[str, Any]] = field(default_factory=dict)
    journal_reglages: list[tuple[int, str, str, Any]] = field(default_factory=list)
    eclairage: dict[str, float] = field(default_factory=lambda: {
        "decalage": 0.0, "transition": TRANSITION_ECLAIRAGE_DEFAUT, "changement": 0})
    journal_eclairage: list[tuple[int, float, float, bool]] = field(default_factory=list)
    decalage_horloge: float = 0.0            # décalage en vigueur pour la marée (s), pris au début du pas
    # Décalage de l'heure d'éclairage appliqué à la nuit des feux du trafic (s) et réglages en attente du prochain pas.
    _decalage_nuit: float = 0.0
    _eclairage_en_attente: list[tuple[float, float, bool]] = field(default_factory=list, repr=False)
    loi_pilote: int = LOI_PILOTE
    # 0.16.0 : réglage d'environnement accepté au pas 0 appliqué sans rampe (condition initiale) : posé par la salle
    # pour un exercice lancé en pause par le poste instructeur (temps pas encore déclenché) et par le rejeu d'une telle
    # session (session.json « pause ») ; faux sinon (rampe dès le pas 0, comme jusqu'à la 0.15.2).
    sans_rampe_au_depart: bool = False
    magnetisme: dict[str, tuple[float, tuple[float, ...]]] = field(default_factory=dict)
    # Instruments en service de chaque navire, posés par l'exercice (absent : tous) : sources du cap du pilote.
    instruments: dict[str, tuple[str, ...]] = field(default_factory=dict)
    _pilote_en_attente: list[tuple[str, dict]] = field(default_factory=list, repr=False)
    # 0.18.0 (J10) : PNJ cinématiques (paramètres de chaque PNJ) ; routes des PNJ (journal (pas, navire, route), dépôts
    # en attente) ; PNJ dont le serveur tient les feux et les marques, noms de leurs feux (ordre des bits), nuit selon
    # l'heure d'éclairage (posée par l'exercice ; None : jour) ; PNJ ajoutés ou retirés en direct (journal (pas,
    # action, description), dépôts en attente) ; navires à retirer au pas suivant (fin de route « disparaître »).
    parametres_cinematiques: dict[str, Any] = field(default_factory=dict)
    journal_routes: list[tuple[int, str, dict | None]] = field(default_factory=list)
    pnj: set[str] = field(default_factory=set)
    noms_feux: dict[str, tuple[str, ...]] = field(default_factory=dict)
    nuit: Callable[[float], bool] | None = None
    journal_pnj: list[tuple[int, str, dict]] = field(default_factory=list)
    _routes_en_attente: list[tuple[str, dict | None]] = field(default_factory=list, repr=False)
    _pnj_en_attente: list[tuple[str, Any]] = field(default_factory=list, repr=False)
    _a_retirer: list[str] = field(default_factory=list, repr=False)
    _cabines_en_attente: list[dict] = field(default_factory=list, repr=False)
    _en_attente: list[tuple[str, dict]] = field(default_factory=list, repr=False)
    _environnement_en_attente: list[ReglagesEnvironnement] = field(default_factory=list, repr=False)
    _verrou_environnement: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.portes_forcees:                 # forçage initial du scénario ([environnement] portes_forcees)
            self.portes_forcees = frozenset(self.reglages_environnement.portes_forcees)

    @property
    def heure(self) -> float:
        """Heure de simulation (s) depuis le début de l'exercice."""
        return self.numero_pas * self.dt

    def ajouter_navire(self, nom: str, modele: ModeleNavire, etat: EtatNavire) -> None:
        if nom in self.modeles:
            raise ValueError(f"navire « {nom} » déjà présent")
        self.modeles[nom] = modele
        self.etats[nom] = etat
        # 0.15.2 : navire à mode requis sans propulseur en service au départ (en-tête) ; ordres de départ retenus pour
        # `lever_regle_service_propulseurs` (le rejeu peut avoir levé le mode requis du module avant de l'appeler).
        initiaux = ordres_initiaux_propulseurs(modele) if self.regle_service_propulseurs else {}
        self._ordres_initiaux[nom] = dict(initiaux)
        self.commandes[nom] = Commandes(initiaux)

    def lever_regle_service_propulseurs(self) -> None:
        """0.15.2 : rejeu d'une session antérieure (`pytheas.outils.rejouer`), avant le premier pas : ni propulseurs hors
        service au départ, ni règle du mode requis sur leur service, comme quand elle a été jouée."""
        self.regle_service_propulseurs = False
        for nom in self.modeles:
            initiaux = self._ordres_initiaux.pop(nom, {})
            ordres = self.commandes[nom].ordres
            if initiaux and all(ordres.get(commande) == valeur for commande, valeur in initiaux.items()):
                self.commandes[nom] = Commandes({c: v for c, v in ordres.items() if c not in initiaux})

    def recevoir(self, navire: str, ordres: Mapping[str, float]) -> None:
        """Ordres reçus : appliqués au début du prochain pas ; ordres sans suffixe développés par pièce nommée."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        self._en_attente.append((navire, developper(ordres, familles_modele(self.modeles[navire]))))

    def regler_environnement(self, reglages: ReglagesEnvironnement) -> None:
        """Réglages d'environnement déposés (la cible) : acceptés au début du prochain pas et journalisés avec son
        numéro ; le vent et le courant effectifs y vont en RAMPE_ENVIRONNEMENT_S s de temps simulé (en-tête).

        Appelable depuis un autre thread que celui qui fait avancer le monde.
        """
        if not isinstance(reglages, ReglagesEnvironnement):
            raise TypeError(f"ReglagesEnvironnement attendu, reçu {type(reglages).__name__}")
        with self._verrou_environnement:
            self._environnement_en_attente.append(reglages)

    def liberer(self, navire: str) -> None:
        """Libère un navire figé (instructeur, J6a) au début du prochain pas ; journalisée avec son numéro.

        Appelable depuis un autre thread ; KeyError pour un navire inconnu. Sans effet (mais journalisée) sur un navire
        qui n'est pas figé à ce pas."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        with self._verrou_environnement:
            self._liberations_en_attente.append(navire)

    def present(self, navire: str) -> bool:
        """Navire au monde au prochain pas : présent, ou ajouté en direct et pas encore appliqué (pause), sans les
        retraits déposés. Appelable depuis un autre thread."""
        with self._verrou_environnement:
            return navire in self._noms_au_prochain_pas()

    def _noms_au_prochain_pas(self) -> set[str]:
        """Sous le verrou : navires du monde après application des PNJ ajoutés ou retirés en direct, dans l'ordre."""
        noms = set(self.modeles)
        for action, element in self._pnj_en_attente:
            if action == "ajouter":
                noms.add(element.nom)
            else:
                noms.discard(element)
        return noms

    def deplacer(self, navire: str, n: float, e: float, cap_grille: float, vitesse: float = 0.0) -> None:
        """0.15.2 : navire déplacé par l'instructeur (milieu en (n, e), cap grille, vitesse fond en avant) au début du
        prochain pas, journalisé avec son numéro (`etat_deplace`). Appelable depuis un autre thread ; KeyError pour un
        navire inconnu (un PNJ ajouté en pause est connu), ValueError pour une valeur non finie. Ne libère pas un navire
        figé à lui seul : le serveur dépose d'abord sa libération (`liberer`), qui remet ses ordres à zéro."""
        if not self.present(navire):
            raise KeyError(f"navire inconnu : {navire}")
        valeurs = (float(n), float(e), float(cap_grille), float(vitesse))
        if not all(math.isfinite(valeur) for valeur in valeurs):
            raise ValueError(f"déplacement de « {navire} » : valeurs non finies {valeurs}")
        with self._verrou_environnement:
            self._deplacements_en_attente.append((navire, *valeurs))

    def apercu_en_attente(self, etats: Mapping[str, EtatNavire],
                          commandes: Mapping[str, Commandes]) -> tuple[dict, dict] | None:
        """0.15.2 : (états, commandes) d'un instantané (`etats`, `commandes`, jamais modifiés) complétés des libérations
        et des déplacements en attente, tels que les appliquera le prochain pas ; None s'il n'y en a pas. Sert à la
        publication pendant la pause (rien ne tourne : sans cela, les postes ne verraient le navire déplacé qu'à la
        reprise) ; fonction de lecture, sans effet sur le monde, appelable depuis tout thread."""
        with self._verrou_environnement:
            liberations = list(self._liberations_en_attente)
            deplacements = list(self._deplacements_en_attente)
            pnj = list(self._pnj_en_attente)               # 0.18.0 : PNJ ajoutés ou retirés en direct
        if not liberations and not deplacements and not pnj:
            return None
        etats, commandes = dict(etats), dict(commandes)
        for action, element in pnj:
            if action == "ajouter":
                etats[element.nom] = element.etat
                commandes[element.nom] = Commandes({**ordres_initiaux_propulseurs(element.modele),
                                                   **dict(element.ordres)})
            else:
                etats.pop(element, None)
                commandes.pop(element, None)
        for navire in liberations:
            etat = etats.get(navire)
            if etat is None or "fige" not in etat.discrets:
                continue
            discrets = {cle: valeur for cle, valeur in etat.discrets.items() if cle != "fige"}
            etats[navire] = EtatNavire(etat.eta, etat.nu, etat.actionneurs, discrets, etat.aleas)
            if self.remise_a_zero_liberation and navire in commandes:
                commandes[navire] = commandes[navire].avec(ordres_a_zero(self.modeles[navire]))
        for navire, n, e, cap_grille, vitesse in deplacements:
            if navire in etats:
                etats[navire] = etat_deplace(etats[navire], n, e, cap_grille, vitesse)
        return etats, commandes

    def regler_feux(self, navire: str, feux: Mapping[str, float], noms: tuple[str, ...]) -> None:
        """J7 : ordre de feux de navigation (nom → 0 ou 1) du navire, dont les feux sont `noms` (ordre des bits),
        appliqué au début du prochain pas et journalisé avec son numéro. Appelable depuis un autre thread ; KeyError
        pour un navire inconnu ou un feu qu'il n'a pas."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        appliquer_feux(0, feux, tuple(noms))            # KeyError pour un feu inconnu, avant tout dépôt
        with self._verrou_environnement:
            self._feux_en_attente.append((navire, {nom: float(valeur) for nom, valeur in feux.items()}, tuple(noms)))

    def regler_marques(self, navire: str, marques: str) -> None:
        """0.15.1 : marques de jour hissées (lettres de haut en bas, "" : aucune ; vérifiées par le serveur réseau),
        appliquées au début du prochain pas et journalisées avec son numéro. Appelable depuis un autre thread ;
        KeyError pour un navire inconnu."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        with self._verrou_environnement:
            self._marques_en_attente.append((navire, str(marques)))

    def acquitter(self, navire: str, alarme: str) -> int:
        """0.15.2 : alarme `alarme` du navire acquittée au pas en cours, noté aussitôt et journalisé (en-tête) ; rend ce
        numéro de pas. Appelable depuis un autre thread ; KeyError pour un navire inconnu."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        with self._verrou_environnement:
            pas = int(self.numero_pas)
            acquittees = dict(self.acquittements.get(navire, {}))
            acquittees[str(alarme)] = pas
            self.acquittements = {**self.acquittements, navire: acquittees}     # remplacé d'un bloc (lecteurs)
            self.journal_acquittements.append((pas, navire, str(alarme)))
        return pas

    def acquittements_navire(self, navire: str) -> dict[str, int]:
        """0.15.2 : alarmes acquittées du navire et pas de leur dernier acquittement (copie ; {} : aucune)."""
        return dict(self.acquittements.get(navire, {}))

    def marques(self, navire: str) -> str:
        """0.15.1 : marques de jour hissées ("" : aucune)."""
        return str(self.etats[navire].discrets.get("marques", ""))

    def regler_pilote(self, navire: str, reglage: Mapping[str, Any]) -> None:
        """0.15.1 : réglage retenu du pilote automatique (`pilote.borner_reglage`), appliqué au début du prochain pas et
        journalisé avec son numéro. Appelable depuis un autre thread ; KeyError pour un navire inconnu ou sans
        paramètres de pilote."""
        if navire not in self.modeles or navire not in self.parametres_pilote:
            raise KeyError(f"navire inconnu ou sans pilote : {navire}")
        with self._verrou_environnement:
            self._pilote_en_attente.append((navire, dict(reglage)))

    def pilote(self, navire: str) -> dict:
        """0.15.1 : état du pilote du navire (manuel, réglages par défaut, tant qu'aucun réglage n'a été donné) ;
        0.16.0 : un pilote jamais réglé suit la loi `loi_pilote` (celle de la 0.15.x au rejeu d'une session
        antérieure)."""
        etat = self.etats[navire].discrets.get("pilote")
        return dict(etat) if etat is not None else pilote_initial(self.parametres_pilote[navire], self.loi_pilote)

    def mesures_pilote(self, navire: str, etat: EtatNavire | None = None, source: str | None = None) -> Mesures:
        """0.15.1 : mesures du pilote sur l'état `etat` (par défaut l'état courant) : cap vrai (cap grille + γ), r, u,
        barre réelle moyenne des safrans. 0.16.0 : cap de la source `source` (par défaut celle du pilote du navire) :
        gyrocompas (cap vrai) ou compas magnétique (cap compas : cap vrai − déclinaison − déviation, comme le capteur
        du compas, `capteurs.cap_compas`)."""
        etat = self.etats[navire] if etat is None else etat
        n, e, psi_g = float(etat.eta[0]), float(etat.eta[1]), float(etat.eta[5])
        gamma = 0.0 if self.convergence is None else float(self.convergence(n, e))
        variables = self.modeles[navire].variables
        barres = [float(etat.actionneurs[i]) for i, nom in enumerate(variables) if nom.startswith("barre_reelle_")]
        barre = sum(barres) / len(barres) if barres else 0.0
        cap = angle_0_2pi(psi_g + gamma)
        if source is None:
            pilote = etat.discrets.get("pilote")
            source = source_pilote(pilote) if pilote is not None else None
        if source == SOURCE_MAGNETIQUE:
            declinaison, deviation = self.magnetisme.get(navire, (0.0, (0.0,) * 5))
            if self.variation is not None:
                declinaison = float(self.variation(n, e))
            cap = angle_0_2pi(cap_compas(angle_0_2pi(cap - declinaison), deviation)[0])
        return Mesures(cap, float(etat.nu[5]), float(etat.nu[0]), barre)

    def sources_absentes(self, navire: str) -> tuple[str, ...]:
        """Sources du cap absentes pour le pilote du navire : instrument hors service (§ 6.10 ; un afficheur éteint ne
        retire pas la source, § 6.5)."""
        en_service = self.instruments.get(navire, INSTRUMENTS)
        return tuple(nom for nom in SOURCES_CAP if nom not in en_service)

    # --- 0.18.0 (J10) : routes des PNJ, PNJ ajoutés et retirés en direct ------------------------------
    def regler_route(self, navire: str, route: Mapping[str, Any] | None) -> None:
        """0.18.0 : route canonique du navire (`protocole.lire_route` ; None : sans route), appliquée au début du
        prochain pas et journalisée avec son numéro. Appelable depuis un autre thread ; KeyError pour un navire inconnu
        ou qui n'est pas un PNJ cinématique (un PNJ ajouté en pause est connu) ; ValueError pour une route sans point ou
        de fin inconnue."""
        if route is not None:
            cinematique.route_initiale(route)           # ValueError avant tout dépôt
        with self._verrou_environnement:
            cinematiques = set(self.parametres_cinematiques) | {
                depot.nom for action, depot in self._pnj_en_attente
                if action == "ajouter" and depot.parametres_cinematiques is not None}
            if navire not in self._noms_au_prochain_pas() or (route is not None and navire not in cinematiques):
                raise KeyError(f"navire inconnu ou qui n'est pas un navire de trafic : {navire}")
            self._routes_en_attente.append((navire, copy.deepcopy(dict(route)) if route is not None else None))

    def route(self, navire: str) -> dict | None:
        """0.18.0 : route en vigueur du navire (forme canonique), None sans route."""
        etat = self.etats[navire].discrets.get(cinematique.CLE_ETAT)
        return None if etat is None else copy.deepcopy(etat["route"])

    def ajouter_en_direct(self, depot: DepotPnj) -> None:
        """0.18.0 : PNJ préparé (`DepotPnj`) ajouté au tout début du prochain pas, journalisé avec son numéro.
        Appelable depuis un autre thread ; ValueError pour un nom déjà pris (ou déjà déposé)."""
        with self._verrou_environnement:
            if depot.nom in self._noms_au_prochain_pas():
                raise ValueError(f"navire « {depot.nom} » déjà présent")
            self._pnj_en_attente.append(("ajouter", depot))

    def retirer_en_direct(self, navire: str) -> None:
        """0.18.0 : navire retiré au tout début du prochain pas, journalisé avec son numéro. Appelable depuis un
        autre thread ; KeyError pour un navire inconnu (un PNJ ajouté en pause est connu)."""
        with self._verrou_environnement:
            if navire not in self._noms_au_prochain_pas():
                raise KeyError(f"navire inconnu : {navire}")
            self._pnj_en_attente.append(("retirer", navire))

    def _ajouter_pnj(self, depot: DepotPnj) -> None:
        nom = depot.nom
        self.ajouter_navire(nom, depot.modele, depot.etat)
        self.parametres_pilote[nom] = depot.parametres_pilote
        if depot.parametres_cinematiques is not None:
            self.parametres_cinematiques[nom] = depot.parametres_cinematiques
        self.magnetisme = {**self.magnetisme, nom: depot.magnetisme}
        self.noms_feux[nom] = tuple(depot.noms_feux)
        self.pnj.add(nom)
        if self.contacts is not None and depot.geometrie is not None:
            self.contacts.navires[nom] = depot.geometrie
        if depot.ordres:
            self._appliquer(nom, depot.ordres, journaliser=False)
        self.journal_pnj.append((self.numero_pas, "ajouter", copy.deepcopy(dict(depot.description))))
        self.evenements.append({"pas": self.numero_pas, "navire": nom, "genre": "route", "quoi": "ajout"})

    def _retirer(self, nom: str) -> None:
        """Navire retiré du monde (instructeur, ou fin de route « disparaître »)."""
        if nom not in self.modeles:
            return
        for table in (self.modeles, self.etats, self.commandes, self.parametres_pilote, self.parametres_cinematiques,
                      self.noms_feux, self._ordres_initiaux):
            table.pop(nom, None)
        self.magnetisme = {cle: valeur for cle, valeur in self.magnetisme.items() if cle != nom}
        self.reglages_cabines = {cle: valeur for cle, valeur in self.reglages_cabines.items() if cle != nom}
        self.pnj.discard(nom)
        if self.contacts is not None:
            self.contacts.navires.pop(nom, None)
        self._en_attente = [(navire, ordres) for navire, ordres in self._en_attente if navire != nom]
        self.evenements.append({"pas": self.numero_pas, "navire": nom, "genre": "route", "quoi": "retrait"})

    def _appliquer_pnj(self) -> None:
        """Début du pas : fins de route « disparaître » du pas précédent, puis PNJ ajoutés ou retirés en direct."""
        # Sous le verrou de bout en bout : `present` ne voit jamais un PNJ ni déposé ni au monde.
        with self._verrou_environnement:
            pnj, self._pnj_en_attente = self._pnj_en_attente, []
            for nom in self._a_retirer:
                self._retirer(nom)
            self._a_retirer = []
            for action, element in pnj:
                if action == "ajouter":
                    if element.nom not in self.modeles:
                        self._ajouter_pnj(element)
                elif element in self.modeles:
                    self.journal_pnj.append((self.numero_pas, "retirer", {"nom": element}))
                    self._retirer(element)

    def _appliquer_routes(self) -> None:
        """Routes déposées (après le pilote, avant les ordres) : état initial, ou retrait (cap et vitesse gardés)."""
        with self._verrou_environnement:
            routes, self._routes_en_attente = self._routes_en_attente, []
        for navire, route in routes:
            if navire not in self.modeles:
                continue
            self.journal_routes.append((self.numero_pas, navire, copy.deepcopy(route)))
            if route is not None:
                self._ecrire_discret(navire, cinematique.CLE_ETAT, cinematique.route_initiale(route))
            elif cinematique.CLE_ETAT in self.etats[navire].discrets:
                self._ecrire_discret(navire, cinematique.CLE_ETAT, None)

    def est_cinematique(self, navire: str) -> bool:
        """0.18.0 : le navire est un PNJ cinématique (ni RK4, ni barre, ni machine) ; 0.26.0 : un PNJ ajouté en direct
        et pas encore au monde aussi (aperçu publié en pause, `apercu_en_attente`)."""
        if navire in self.modeles:
            return navire in self.pnj and navire in self.parametres_cinematiques
        depot = self._depot_en_attente(navire)
        return depot is not None and depot.parametres_cinematiques is not None

    def _depot_en_attente(self, navire: str) -> DepotPnj | None:
        """PNJ ajouté en direct et pas encore au monde (`ajouter_en_direct`) ; None sinon. Tout fil (liste copiée)."""
        if navire in self.modeles:
            return None
        return next((depot for action, depot in list(self._pnj_en_attente)
                     if action == "ajouter" and depot.nom == navire), None)

    def _avancer_pnj(self, nom: str, etat: EtatNavire, reglages: ReglagesEnvironnement) -> EtatNavire:
        """Un pas d'un PNJ cinématique non figé (en-tête du module) ; événements notés, retrait au pas suivant."""
        nouveau, evenements, disparu = cinematique.avancer_pnj(
            etat, self.parametres_cinematiques[nom], self.heure, self.dt, float(reglages.vent_vitesse),
            float(reglages.vent_direction))
        for evenement in evenements:
            self.evenements.append({**evenement, "pas": self.numero_pas, "navire": nom})
        if disparu and nom not in self._a_retirer:
            self._a_retirer.append(nom)
        return nouveau

    def est_nuit(self) -> bool:
        """0.18.0 : nuit à l'heure d'éclairage du pas (seconde entière : fonction du pas et de l'éclairage seuls)."""
        if self.nuit is None:
            return False
        return bool(self.nuit(float(math.floor(self.heure + self._decalage_nuit))))

    def statut_pnj(self, nom: str, etat: EtatNavire) -> str:
        """0.26.0 : statut appliqué du navire de trafic `nom` dans l'état `etat` (`feux_navire.situation_pnj`) ; feux
        d'un PNJ déposé et pas encore au monde : ceux de son dépôt (statut par défaut de l'aperçu publié en pause)."""
        depot = self._depot_en_attente(nom)
        noms = self.noms_feux.get(nom, ()) if depot is None else tuple(depot.noms_feux)
        return situation_pnj(etat.discrets.get("fige"), str(etat.discrets.get(cinematique.CLE_STATUT, "")), noms)

    def _feux_pnj(self, visibilite: float) -> None:
        """Feux et marques des PNJ, d'après leur statut, leur erre, la nuit et la visibilité (en-tête du module)."""
        if not self.pnj:
            return
        nuit = self.est_nuit()
        for nom in sorted(self.pnj):
            if nom not in self.etats:
                continue
            etat = self.etats[nom]
            situation = self.statut_pnj(nom, etat)
            erre = "fige" not in etat.discrets and float(etat.nu[0]) != 0.0
            masque = feux_pnj(self.noms_feux.get(nom, ()), situation, erre, nuit, visibilite)
            marques = marques_pnj(situation)
            if int(etat.discrets.get("feux", 0)) != masque:
                self._ecrire_discret(nom, "feux", masque or None)
            if str(etat.discrets.get("marques", "")) != marques:
                self._ecrire_discret(nom, "marques", marques or None)

    # --- 0.16.0 : réglages des cabines et heure d'éclairage (sans effet physique) ----------------------
    def regler_afficheur(self, navire: str, instrument: str, marche: bool, copie: str = "") -> int:
        """Interrupteur de la copie `copie` de l'afficheur `instrument` du navire (§ 6.5 : chaque copie a le sien,
        toutes éteintes au départ ; éteint : écran noir, pas d'alarme ; le capteur continue de mesurer), noté aussitôt
        et journalisé avec le pas en cours ; rend ce pas. KeyError pour un navire inconnu."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        cle = f"{instrument}/{copie}"
        with self._verrou_environnement:
            reglages = dict(self.reglages_cabines.get(navire, {}))
            allumes = {nom for nom in reglages.get("afficheurs_allumes", []) if nom != cle}
            if marche:
                allumes.add(cle)
            reglages["afficheurs_allumes"] = sorted(allumes)
            return self._noter_reglage(navire, "afficheurs_allumes", reglages)

    def regler_ais(self, navire: str, en_service: bool | None, statut: int | None,
                   voyage: Mapping[str, Any] | None = None) -> int:
        """0.16.0 : transpondeur AIS du navire (en service ou non, statut de navigation ; None : inchangé), noté
        aussitôt et journalisé avec le pas en cours ; rend ce pas. KeyError pour un navire inconnu. 0.20.0 (J11b) :
        données de voyage `voyage` (destination, tirant, eta, personnes ; déjà bornées par le réseau ; une clé absente
        ou None : inchangée), gardées dans le même réglage « ais » (le rejeu le redépose tel quel)."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        with self._verrou_environnement:
            reglages = dict(self.reglages_cabines.get(navire, {}))
            ais = dict(reglages.get("ais", {"en_service": True, "statut": 0}))
            if en_service is not None:
                ais["en_service"] = bool(en_service)
            if statut is not None:
                ais["statut"] = int(statut)
            for cle in ("destination", "tirant", "eta", "personnes"):
                valeur = (voyage or {}).get(cle)
                if valeur is not None:
                    ais[cle] = valeur
            reglages["ais"] = ais
            return self._noter_reglage(navire, "ais", reglages)

    def _noter_reglage(self, navire: str, cle: str, reglages: dict[str, Any]) -> int:
        """Réglages de cabine du navire remplacés d'un bloc (lecteurs d'autres threads) et journalisés (verrou tenu)."""
        pas = int(self.numero_pas)
        self.reglages_cabines = {**self.reglages_cabines, navire: reglages}
        self.journal_reglages.append((pas, navire, cle, copy.deepcopy(reglages[cle])))
        return pas

    def poser_reglage(self, navire: str, cle: str, valeur: Any) -> int:
        """0.16.0 : réglage de cabine journalisé redéposé tel quel (rejeu) ; rend le pas en cours."""
        if navire not in self.modeles:
            raise KeyError(f"navire inconnu : {navire}")
        with self._verrou_environnement:
            reglages = dict(self.reglages_cabines.get(navire, {}))
            reglages[str(cle)] = copy.deepcopy(valeur)
            return self._noter_reglage(navire, str(cle), reglages)

    def reglage_cabine(self, navire: str, cle: str, defaut: Any = None) -> Any:
        """0.16.0 : réglage de cabine du navire (« afficheurs_allumes », « ais »), `defaut` s'il n'a pas été donné."""
        return copy.deepcopy(self.reglages_cabines.get(navire, {}).get(cle, defaut))

    def regler_eclairage(self, decalage: float, transition: float, horloge: bool = True) -> None:
        """Heure de l'exercice = début + temps écoulé + `decalage` s, atteinte par les vues en `transition` s. Publiée
        aussitôt (`eclairage` : les vues la suivent aussi en pause) ; la nuit des feux du trafic et la marée la prennent
        au début du prochain pas, où elle est journalisée avec son numéro. `horloge` faux (rejeu d'une session
        antérieure au 16/12/2026) : éclairage seul, marée inchangée. Appelable depuis un autre thread."""
        if not (math.isfinite(decalage) and math.isfinite(transition) and transition >= 0.0):
            raise ValueError(f"éclairage : décalage {decalage!r} ou transition {transition!r} invalides")
        with self._verrou_environnement:
            self.eclairage = {"decalage": float(decalage), "transition": float(transition),
                              "changement": int(self.eclairage.get("changement", 0)) + 1}
            self._eclairage_en_attente.append((float(decalage), float(transition), bool(horloge)))

    def _ecrire_discret(self, navire: str, cle: str, valeur: Any) -> None:
        """Un état discret du navire remplacé (None : retiré), dans un nouvel EtatNavire."""
        etat = self.etats[navire]
        discrets = dict(etat.discrets)
        if valeur is None:
            discrets.pop(cle, None)
        else:
            discrets[cle] = valeur
        self.etats[navire] = EtatNavire(etat.eta, etat.nu, etat.actionneurs, discrets, etat.aleas)

    def noter_cabine(self, evenement: Mapping[str, Any]) -> None:
        """J7 : événement d'une cabine (signal sonore, point de vue), journalisé au début du prochain pas ; sans effet
        sur le monde. Appelable depuis un autre thread."""
        with self._verrou_environnement:
            self._cabines_en_attente.append(dict(evenement))

    def feux(self, navire: str) -> int:
        """J7 : état des feux du navire (entier, bit i : feu i), 0 tant qu'aucun ordre n'a été donné."""
        return int(self.etats[navire].discrets.get("feux", 0))

    def fige(self, navire: str) -> dict | None:
        """État figé du navire (cause, objet…), None s'il ne l'est pas (lecture dans le thread du monde)."""
        return self.etats[navire].discrets.get("fige")

    @property
    def nombre_pas_rampe(self) -> int:
        """Pas d'une rampe d'environnement : RAMPE_ENVIRONNEMENT_S s de temps simulé (au moins un pas)."""
        return max(1, round(RAMPE_ENVIRONNEMENT_S / self.dt))

    def environnement_effectif(self, numero_pas: int | None = None) -> ReglagesEnvironnement:
        """Vent et courant effectifs au pas `numero_pas` (par défaut le pas courant : celui de l'état du monde, que
        le prochain `avancer` intégrera), rampes en cours comprises ; la cible en vigueur sans rampe. Les réglages
        déposés et pas encore acceptés n'y entrent pas (une rampe part de la valeur effective à son acceptation).

        À appeler dans le thread qui fait avancer le monde (ou quand il est arrêté)."""
        pas = self.numero_pas if numero_pas is None else numero_pas
        effectifs = reglages_effectifs(self.reglages_environnement, self.rampe_vent, self.rampe_courant, pas,
                                       self.rampe_visibilite, self.rampe_nuages, self.rampe_pluie,
                                       self.rampe_facteur_rafale)
        if self.zones_environnement or self.transitions_zones:          # J12 : zones de l'instructeur
            effectifs = dataclasses.replace(effectifs, zones=self.zones_effectives(pas))
        if self.portes_forcees != effectifs.portes_forcees:       # une levée `[]` doit effacer celles du scénario
            effectifs = dataclasses.replace(effectifs, portes_forcees=self.portes_forcees)
        return effectifs

    def regler_portes(self, forcees) -> None:
        """Portes d'écluse forcées fermées (le jeu complet, qui remplace le précédent) : acceptées au début du prochain
        pas, après la marée, et journalisées avec son numéro ; tout thread. Id inconnu : ValueError, rien déposé."""
        forcees = frozenset(forcees)
        marees = getattr(self.environnement_retenu(), "monde", None)
        inconnues = sorted(forcees - {porte.id for porte in getattr(marees, "portes", ())})
        if inconnues:
            raise ValueError(f"porte(s) inconnue(s) : {', '.join(map(str, inconnues))}")
        with self._verrou_environnement:
            self._portes_en_attente.append(forcees)

    def portes_forcees_retenues(self) -> frozenset:
        """Dernier jeu de portes forcées déposé, sinon celui en vigueur (comme `zones_retenues`)."""
        with self._verrou_environnement:
            if self._portes_en_attente:
                return self._portes_en_attente[-1]
        return self.portes_forcees

    def regler_zones(self, zones) -> None:
        """J12 : zones d'environnement déposées (le jeu complet, qui remplace le précédent) : acceptées au début du
        prochain pas et journalisées avec son numéro ; tout thread."""
        zones = tuple(zones)
        if not all(isinstance(zone, ZoneEnvironnement) for zone in zones):
            raise TypeError("ZoneEnvironnement attendues")
        with self._verrou_environnement:
            self._zones_en_attente.append(zones)

    def regler_maree(self, environnement: FournisseurEnvironnement, reglages: Mapping[str, Any]) -> None:
        """Marée d'un monde réglée : le fournisseur neuf (`maree_monde.fournisseur_regle`, construit hors du fil de la
        physique) remplace l'actuel au début du prochain pas, journalisé avec son numéro et les réglages ; tout
        thread."""
        with self._verrou_environnement:
            self._maree_en_attente.append((environnement, dict(reglages)))

    def environnement_retenu(self) -> FournisseurEnvironnement:
        """Fournisseur retenu : le dernier déposé par `regler_maree` (appliqué au prochain pas) s'il y en a, sinon
        celui en vigueur ; ce que la publication montre pendant la pause, comme `reglages_retenus`."""
        with self._verrou_environnement:
            environnement = self._maree_en_attente[-1][0] if self._maree_en_attente else self.environnement
            decalage = next((d for d, _, horloge in reversed(self._eclairage_en_attente) if horloge), self.decalage_horloge)
            if self._retenu is None or self._retenu[0] is not environnement or self._retenu[1] != decalage:
                self._retenu = (environnement, decalage, a_l_heure(environnement, decalage))
            return self._retenu[2]

    def zones_retenues(self) -> tuple[ZoneEnvironnement, ...]:
        """J12 : dernier jeu de zones déposé, sinon celui en vigueur."""
        with self._verrou_environnement:
            if self._zones_en_attente:
                return self._zones_en_attente[-1]
        return self.zones_environnement

    def zones_effectives(self, numero_pas: int | None = None) -> tuple[ZoneEnvironnement, ...]:
        """J12 : zones effectives au pas : zones qui disparaissent (intensité décroissante), puis zones en vigueur
        (intensité 1, ou croissante si elles apparaissent) dans leur ordre ; une zone d'intensité nulle est omise."""
        pas = self.numero_pas if numero_pas is None else numero_pas
        apparitions = {}
        sortantes = []
        for transition in self.transitions_zones:
            if transition.apparition:
                apparitions[transition.zone] = transition
            elif not transition.finie(pas):
                intensite = transition.intensite(pas)
                if intensite > 0.0:
                    sortantes.append(dataclasses.replace(transition.zone, intensite=intensite))
        retenues = []
        for zone in self.zones_environnement:
            transition = apparitions.get(zone)
            if transition is None or transition.finie(pas):
                retenues.append(zone)
            else:
                intensite = transition.intensite(pas)
                if intensite > 0.0:
                    retenues.append(dataclasses.replace(zone, intensite=intensite))
        return tuple(sortantes + retenues)

    def _accepter_zones(self, cibles: tuple[ZoneEnvironnement, ...], pas: int) -> None:
        """J12 : jeu de zones accepté au pas `pas` : une zone retirée ou changée disparaît, une zone nouvelle ou changée
        apparaît (rampes de RAMPE_ENVIRONNEMENT_S s, depuis son intensité effective) ; une zone inchangée garde sa
        rampe ; au pas 0 d'un exercice lancé en pause (`sans_rampe_au_depart`), sans rampe."""
        if pas == 0 and self.sans_rampe_au_depart:
            self.zones_environnement = cibles
            self.transitions_zones = ()
            return
        effectives = {dataclasses.replace(z, intensite=1.0): z.intensite for z in self.zones_effectives(pas)}
        # Disparitions en cours gardées (sauf d'une zone qui revient), disparitions nouvelles.
        transitions = [t for t in self.transitions_zones if not t.apparition and not t.finie(pas)
                       and t.zone not in cibles]
        for zone in self.zones_environnement:
            if zone not in cibles and zone in effectives:
                transitions = [t for t in transitions if t.zone != zone]
                transitions.append(TransitionZone(zone, pas, self.nombre_pas_rampe, False, effectives[zone]))
        for zone in cibles:
            if zone in self.zones_environnement:          # inchangée : sa rampe d'apparition éventuelle continue
                transitions += [t for t in self.transitions_zones if t.apparition and t.zone == zone
                                and not t.finie(pas)]
                continue
            depart = effectives.get(zone, 0.0)
            if depart < 1.0:
                transitions.append(TransitionZone(zone, pas, self.nombre_pas_rampe, True, depart))
        self.zones_environnement = cibles
        self.transitions_zones = tuple(transitions)

    def reglages_retenus(self) -> ReglagesEnvironnement:
        """Cible retenue : le dernier réglage déposé (accepté au prochain pas) s'il y en a, sinon la cible en
        vigueur."""
        with self._verrou_environnement:
            if self._environnement_en_attente:
                return self._environnement_en_attente[-1]
        return self.reglages_environnement

    def _accepter_environnement(self, cible: ReglagesEnvironnement, pas: int) -> None:
        """Réglage accepté au début du pas `pas` : nouvelle cible ; rampe du vent (du courant) qui repart de la
        valeur effective à ce pas si sa cible change, inchangée sinon ; pas de rampe si l'effectif est déjà la cible."""
        if pas == 0 and self.sans_rampe_au_depart:
            # 0.16.0 : au pas 0 (exercice lancé en pause, avant le déclenchement du temps), un réglage est une condition
            # initiale : appliqué tel quel, sans rampe.
            self.reglages_environnement = cible
            self.rampe_vent = self.rampe_courant = self.rampe_visibilite = None
            self.rampe_nuages = self.rampe_pluie = self.rampe_facteur_rafale = None
            return
        en_vigueur = self.reglages_environnement
        effectifs = self.environnement_effectif(pas)
        for grandeur, lire in (("vent", _vent), ("courant", _courant)):
            nouvelle = lire(cible)
            if nouvelle == lire(en_vigueur):
                continue
            depart = lire(effectifs)
            rampe = None if depart == nouvelle else Rampe(pas, self.nombre_pas_rampe, depart, nouvelle)
            setattr(self, f"rampe_{grandeur}", rampe)
        if cible.visibilite != en_vigueur.visibilite:
            depart = effectifs.visibilite
            self.rampe_visibilite = (None if depart == cible.visibilite
                                     else RampeVisibilite(pas, self.nombre_pas_rampe, depart, cible.visibilite))
        for grandeur in ("nuages", "pluie", "facteur_rafale"):          # 0.15.1 ; J12 : facteur de rafale
            nouvelle = getattr(cible, grandeur)
            if nouvelle != getattr(en_vigueur, grandeur):
                depart = getattr(effectifs, grandeur)
                setattr(self, f"rampe_{grandeur}", None if depart == nouvelle
                        else RampeScalaire(pas, self.nombre_pas_rampe, depart, nouvelle))
        self.reglages_environnement = cible

    def _clore_rampes(self, pas: int) -> None:
        """Rampes arrivées à leur cible au pas `pas` retirées : l'effectif est alors la cible elle-même."""
        if self.rampe_vent is not None and self.rampe_vent.finie(pas):
            self.rampe_vent = None
        if self.rampe_courant is not None and self.rampe_courant.finie(pas):
            self.rampe_courant = None
        if self.rampe_visibilite is not None and self.rampe_visibilite.finie(pas):
            self.rampe_visibilite = None
        for grandeur in ("nuages", "pluie", "facteur_rafale"):
            rampe = getattr(self, f"rampe_{grandeur}")
            if rampe is not None and rampe.finie(pas):
                setattr(self, f"rampe_{grandeur}", None)
        if self.transitions_zones and any(t.finie(pas) for t in self.transitions_zones):      # J12
            self.transitions_zones = tuple(t for t in self.transitions_zones if not t.finie(pas))

    def avancer(self) -> None:
        """Un pas de simulation pour tous les navires."""
        self._appliquer_pnj()                       # 0.18.0 : PNJ ajoutés ou retirés en direct
        with self._verrou_environnement:
            liberations, self._liberations_en_attente = self._liberations_en_attente, []
            deplacements, self._deplacements_en_attente = self._deplacements_en_attente, []
            feux, self._feux_en_attente = self._feux_en_attente, []
            cabines, self._cabines_en_attente = self._cabines_en_attente, []
            marques, self._marques_en_attente = self._marques_en_attente, []
            pilotes, self._pilote_en_attente = self._pilote_en_attente, []
            eclairages, self._eclairage_en_attente = self._eclairage_en_attente, []
        # Dépôt pour un navire qui a quitté le monde entre-temps (trafic retiré, fin de route) : ignoré, non journalisé.
        liberations = [navire for navire in liberations if navire in self.modeles]
        deplacements, feux, marques, pilotes = ([depot for depot in depots if depot[0] in self.modeles]
                                                for depots in (deplacements, feux, marques, pilotes))
        for decalage, transition, horloge in eclairages:      # nuit des feux du trafic et marée : au pas, comme tout réglage
            self._decalage_nuit = decalage
            if horloge:
                self.decalage_horloge = decalage
            self.journal_eclairage.append((self.numero_pas, decalage, transition, horloge))
        liberes: set[str] = set()
        for navire in liberations:
            self.journal_liberations.append((self.numero_pas, navire))
            etat = self.etats[navire]
            if "fige" in etat.discrets:
                discrets = {cle: valeur for cle, valeur in etat.discrets.items() if cle != "fige"}
                self.etats[navire] = EtatNavire(etat.eta, etat.nu, etat.actionneurs, discrets, etat.aleas)
                liberes.add(navire)
                self.evenements.append({"pas": self.numero_pas, "navire": navire, "genre": "liberation",
                                        "cause": etat.discrets["fige"].get("cause", "")})
                if self.remise_a_zero_liberation:
                    self._appliquer(navire, ordres_a_zero(self.modeles[navire]))
        for navire, n, e, cap_grille, vitesse in deplacements:      # 0.15.2 : déplacements par l'instructeur
            self.etats[navire] = etat_deplace(self.etats[navire], n, e, cap_grille, vitesse)
            self.journal_deplacements.append((self.numero_pas, navire, n, e, cap_grille, vitesse))
        for navire, ordre, noms in feux:              # J7 : feux de navigation, figé ou non
            etat = self.etats[navire]
            discrets = dict(etat.discrets)
            discrets["feux"] = appliquer_feux(int(discrets.get("feux", 0)), ordre, noms)
            self.etats[navire] = EtatNavire(etat.eta, etat.nu, etat.actionneurs, discrets, etat.aleas)
            self.journal_feux.append((self.numero_pas, navire, ordre))
        for evenement in cabines:
            self.journal_cabines.append((self.numero_pas, evenement))
        for navire, hissees in marques:              # 0.15.1 : marques de jour, figé ou non
            self._ecrire_discret(navire, "marques", hissees or None)
            self.journal_marques.append((self.numero_pas, navire, hissees))
        for navire, reglage in pilotes:              # 0.15.1 : réglages du pilote automatique
            # 0.16.0 : mesures de la source du cap retenue après ce réglage (reprise sans à-coup au changement).
            actuel = self.pilote(navire)
            absentes = self.sources_absentes(navire)
            nouveau = regler_pilote_etat(actuel, reglage, self.mesures_pilote(
                navire, source=source_retenue(actuel, reglage, absentes)), absentes)
            self._ecrire_discret(navire, "pilote", nouveau)
            self.journal_pilote.append((self.numero_pas, navire, dict(reglage)))
        self._appliquer_routes()                     # 0.18.0 : routes des PNJ
        for navire, ordres in self._en_attente:
            if "fige" in self.etats[navire].discrets:
                continue                      # navire figé : ordres ignorés, ni appliqués ni journalisés (J6a)
            self._appliquer(navire, ordres)
        self._en_attente.clear()
        self._piloter()
        with self._verrou_environnement:
            deposes, self._environnement_en_attente = self._environnement_en_attente, []
        for reglages in deposes:
            self._accepter_environnement(reglages, self.numero_pas)
            self.journal_environnement.append((self.numero_pas, reglages))
        with self._verrou_environnement:            # J12 : zones d'environnement de l'instructeur
            zones_deposees, self._zones_en_attente = self._zones_en_attente, []
        for zones in zones_deposees:
            self._accepter_zones(zones, self.numero_pas)
            self.journal_zones.append((self.numero_pas, zones))
        with self._verrou_environnement:            # marée d'un monde : le fournisseur est remplacé, jamais modifié
            marees, self._maree_en_attente = self._maree_en_attente, []
        for environnement, reglages in marees:
            self.environnement = environnement
            self.journal_maree.append((self.numero_pas, reglages))
        self.environnement = a_l_heure(self.environnement, self.decalage_horloge)
        with self._verrou_environnement:            # portes forcées : après la marée (ses portes peuvent changer)
            portes, self._portes_en_attente = self._portes_en_attente, []
        for forcees in portes:
            self.portes_forcees = forcees
            self.journal_portes.append((self.numero_pas, sorted(forcees)))

        self._clore_rampes(self.numero_pas)
        reglages = self.environnement_effectif()
        envs: dict[str, EnvironnementLocal] = {}
        for nom in self.modeles:
            etat = self.etats[nom]
            env, aleas = self.environnement(nom, etat, self.numero_pas, reglages)
            if aleas is not etat.aleas:
                self.etats[nom] = EtatNavire(etat.eta, etat.nu, etat.actionneurs, etat.discrets, aleas)
            envs[nom] = env
        if self.contacts is not None:
            nouveaux, evenements = self.contacts.examiner(self.numero_pas, self.etats, envs, liberes)
            self.etats.update(nouveaux)
            self.evenements.extend(evenements)
        for nom, modele in self.modeles.items():
            etat = self.etats[nom]
            if "fige" in etat.discrets:
                continue                      # navire figé : ni mouvement ni actionneurs (J6a)
            if self.est_cinematique(nom):    # 0.18.0 : PNJ cinématique
                self.etats[nom] = self._avancer_pnj(nom, etat, reglages)
                continue
            self.etats[nom] = pas_rk4(modele, etat, self.commandes[nom], envs[nom], self.dt)
        # 0.18.0 : feux et marques des PNJ, après leur avance : tirés du statut, de l'erre et du figé de l'état publié.
        self._feux_pnj(reglages.visibilite)
        self.numero_pas += 1

    def _appliquer(self, navire: str, ordres: Mapping[str, float], journaliser: bool = True) -> None:
        """Ordres appliqués au pas courant (fusionnés avec ceux en cours, propulseurs regroupés) et journalisés ;
        0.15.1 : un ordre de barre remet le pilote automatique en manuel."""
        commandes = self.commandes[navire].avec(ordres)
        # 0.15.1 : choix des propulseurs en service (masque) ou nombre en service (J6a, journaux anciens) : le dernier
        # reçu l'emporte, l'autre est retiré des ordres en cours.
        for recue, retiree in ((COMMANDE_CHOIX_PROPULSEURS, COMMANDE_EN_SERVICE),
                               (COMMANDE_EN_SERVICE, COMMANDE_CHOIX_PROPULSEURS)):
            if recue in ordres and retiree in commandes.ordres:
                commandes = Commandes({c: v for c, v in commandes.ordres.items() if c != retiree})
        # 0.15.2 : hors du mode requis, aucun propulseur en service (mise en service sans effet, déclenchement).
        if self.regle_service_propulseurs:
            regles = regle_service_propulseurs(self.modeles[navire], commandes.ordres)
            if regles is not commandes.ordres:
                commandes = Commandes(regles)
        # J6a : commande commune des propulseurs d'étrave (propulseurs hors service ramenés à 0).
        regroupes = regrouper_propulseurs(self.modeles[navire], commandes.ordres)
        self.commandes[navire] = commandes if regroupes is commandes.ordres else Commandes(regroupes)
        if journaliser:
            self.journal.append(EntreeJournal(self.numero_pas, navire, ordres))
        pilote = self.etats[navire].discrets.get("pilote")
        if pilote is not None and pilote["mode"] != MODE_PILOTE_MANUEL and any(
                commande == "barre" or commande.startswith(PREFIXE_BARRE) for commande in ordres):
            self._ecrire_discret(navire, "pilote", reprendre_manuel(pilote))

    def _piloter(self) -> None:
        """0.15.1 : barre du pilote automatique de chaque navire non figé qui n'est pas en manuel, posée comme ordre de
        barre (non journalisé : recalculé au rejeu) ; nouvel état du pilote. Source du cap absente : retour en
        manuel et alarme (`pilote.surveiller_source`)."""
        for navire in self.modeles:
            etat = self.etats[navire]
            pilote = etat.discrets.get("pilote")
            if pilote is not None:
                surveille = surveiller_source(pilote, self.sources_absentes(navire))
                if surveille != pilote:
                    self._ecrire_discret(navire, "pilote", surveille)
                    etat, pilote = self.etats[navire], surveille
            if pilote is None or pilote["mode"] == MODE_PILOTE_MANUEL or "fige" in etat.discrets:
                continue
            if self.est_cinematique(navire):
                continue                      # 0.18.0 : un PNJ cinématique n'a ni barre ni pilote
            barre, nouveau = pas_pilote(pilote, self.parametres_pilote[navire], self.mesures_pilote(navire, etat),
                                        self.dt)
            self._ecrire_discret(navire, "pilote", nouveau)
            if barre is not None:
                ordres = developper({"barre": float(barre)}, familles_modele(self.modeles[navire]))
                self.commandes[navire] = self.commandes[navire].avec(ordres)

    # --- Sauvegarde et restauration (retour arrière) ------------------------------------------
    def instantane(self) -> dict:
        """Copie indépendante de tout ce qui évolue : suffit pour repartir au bit près."""
        with self._verrou_environnement:
            environnement_en_attente = list(self._environnement_en_attente)
            liberations_en_attente = list(self._liberations_en_attente)
            deplacements_en_attente = list(self._deplacements_en_attente)
            zones_en_attente = list(self._zones_en_attente)
            maree_en_attente = list(self._maree_en_attente)
            portes_en_attente = list(self._portes_en_attente)
        with self._verrou_environnement:
            feux_en_attente = copy.deepcopy(self._feux_en_attente)
            marques_en_attente = list(self._marques_en_attente)
            pilote_en_attente = copy.deepcopy(self._pilote_en_attente)
            routes_en_attente = copy.deepcopy(self._routes_en_attente)
            pnj_en_attente = list(self._pnj_en_attente)
            eclairage_en_attente = list(self._eclairage_en_attente)
        return {
            # 0.18.0 : routes et PNJ en attente, navires présents (PNJ ajoutés ou retirés en direct) et leurs paramètres.
            "routes_en_attente": routes_en_attente,
            "pnj_en_attente": pnj_en_attente,
            "a_retirer": list(self._a_retirer),
            "modeles": dict(self.modeles),
            "parametres_pilote": dict(self.parametres_pilote),
            "parametres_cinematiques": dict(self.parametres_cinematiques),
            "pnj": set(self.pnj),
            "noms_feux": dict(self.noms_feux),
            "magnetisme": dict(self.magnetisme),
            "geometries": None if self.contacts is None else dict(self.contacts.navires),
            "reglages_cabines": copy.deepcopy(self.reglages_cabines),         # 0.16.0
            "eclairage": dict(self.eclairage),
            "decalage_nuit": self._decalage_nuit,
            "decalage_horloge": self.decalage_horloge,
            "eclairage_en_attente": eclairage_en_attente,
            "acquittements": copy.deepcopy(self.acquittements),
            "liberations_en_attente": liberations_en_attente,
            "deplacements_en_attente": deplacements_en_attente,
            "feux_en_attente": feux_en_attente,
            "marques_en_attente": marques_en_attente,
            "pilote_en_attente": pilote_en_attente,
            "numero_pas": self.numero_pas,
            "etats": {nom: etat.copie() for nom, etat in self.etats.items()},
            "commandes": dict(self.commandes),
            "en_attente": copy.deepcopy(self._en_attente),
            "reglages_environnement": self.reglages_environnement,       # immuable
            "rampe_vent": self.rampe_vent,                               # immuables
            "rampe_courant": self.rampe_courant,
            "rampe_visibilite": self.rampe_visibilite,
            "rampe_nuages": self.rampe_nuages,
            "rampe_pluie": self.rampe_pluie,
            "rampe_facteur_rafale": self.rampe_facteur_rafale,           # J12
            "zones_environnement": self.zones_environnement,
            "transitions_zones": self.transitions_zones,
            "zones_en_attente": zones_en_attente,
            "environnement_en_attente": environnement_en_attente,
            "environnement": self.environnement,                         # fournisseur (marée réglée), immuable
            "maree_en_attente": maree_en_attente,
            "portes_forcees": self.portes_forcees,                       # immuable
            "portes_en_attente": portes_en_attente,
        }

    def restaurer(self, instantane: dict) -> None:
        self.numero_pas = instantane["numero_pas"]
        if "modeles" in instantane:                  # 0.18.0
            self.modeles = dict(instantane["modeles"])
            self.parametres_pilote = dict(instantane["parametres_pilote"])
            self.parametres_cinematiques = dict(instantane["parametres_cinematiques"])
            self.pnj = set(instantane["pnj"])
            self.noms_feux = dict(instantane["noms_feux"])
            self.magnetisme = dict(instantane["magnetisme"])
            if self.contacts is not None and instantane.get("geometries") is not None:
                self.contacts.navires = dict(instantane["geometries"])
            self._a_retirer = list(instantane.get("a_retirer", ()))
        self.etats = {nom: etat.copie() for nom, etat in instantane["etats"].items()}
        self.commandes = dict(instantane["commandes"])
        self._en_attente = copy.deepcopy(instantane["en_attente"])
        self.reglages_environnement = instantane["reglages_environnement"]
        self.rampe_vent = instantane["rampe_vent"]
        self.rampe_courant = instantane["rampe_courant"]
        self.rampe_visibilite = instantane.get("rampe_visibilite")
        self.rampe_nuages = instantane.get("rampe_nuages")
        self.rampe_pluie = instantane.get("rampe_pluie")
        self.rampe_facteur_rafale = instantane.get("rampe_facteur_rafale")            # J12
        self.zones_environnement = instantane.get("zones_environnement", ())
        self.transitions_zones = instantane.get("transitions_zones", ())
        with self._verrou_environnement:
            self._zones_en_attente = list(instantane.get("zones_en_attente", ()))
            self._environnement_en_attente = list(instantane["environnement_en_attente"])
            self._maree_en_attente = list(instantane.get("maree_en_attente", ()))
            self._portes_en_attente = list(instantane.get("portes_en_attente", ()))
            self._liberations_en_attente = list(instantane.get("liberations_en_attente", ()))
            self._deplacements_en_attente = list(instantane.get("deplacements_en_attente", ()))
            self._feux_en_attente = copy.deepcopy(list(instantane.get("feux_en_attente", ())))
            self._marques_en_attente = list(instantane.get("marques_en_attente", ()))
            self._pilote_en_attente = copy.deepcopy(list(instantane.get("pilote_en_attente", ())))
            self._routes_en_attente = copy.deepcopy(list(instantane.get("routes_en_attente", ())))
            self._pnj_en_attente = list(instantane.get("pnj_en_attente", ()))
            self._eclairage_en_attente = list(instantane.get("eclairage_en_attente", ()))
        self.portes_forcees = instantane.get("portes_forcees", frozenset())
        self.journal_routes = [entree for entree in self.journal_routes if entree[0] < self.numero_pas]
        self.journal_pnj = [entree for entree in self.journal_pnj if entree[0] < self.numero_pas]
        self.journal_feux = [entree for entree in self.journal_feux if entree[0] < self.numero_pas]
        self.journal_marques = [entree for entree in self.journal_marques if entree[0] < self.numero_pas]
        self.acquittements = copy.deepcopy(instantane.get("acquittements", {}))
        self.reglages_cabines = copy.deepcopy(instantane.get("reglages_cabines", {}))          # 0.16.0
        self.journal_reglages = [entree for entree in self.journal_reglages if entree[0] < self.numero_pas]
        if "eclairage" in instantane:
            self.eclairage = dict(instantane["eclairage"])
            self._decalage_nuit = float(instantane.get("decalage_nuit", self.eclairage["decalage"]))
            self.decalage_horloge = float(instantane.get("decalage_horloge", 0.0))
        self.journal_eclairage = [entree for entree in self.journal_eclairage if entree[0] < self.numero_pas]
        self.journal_acquittements = [entree for entree in self.journal_acquittements if entree[0] < self.numero_pas]
        self.journal_pilote = [entree for entree in self.journal_pilote if entree[0] < self.numero_pas]
        self.journal_cabines = [entree for entree in self.journal_cabines if entree[0] < self.numero_pas]
        self.journal = [entree for entree in self.journal if entree.numero_pas < self.numero_pas]
        self.journal_liberations = [entree for entree in self.journal_liberations if entree[0] < self.numero_pas]
        self.journal_deplacements = [entree for entree in self.journal_deplacements if entree[0] < self.numero_pas]
        self.evenements = [evenement for evenement in self.evenements if evenement["pas"] < self.numero_pas]
        self.journal_environnement = [entree for entree in self.journal_environnement
                                      if entree[0] < self.numero_pas]
        self.journal_zones = [entree for entree in self.journal_zones if entree[0] < self.numero_pas]
        self.environnement = instantane.get("environnement", self.environnement)
        self.journal_maree = [entree for entree in self.journal_maree if entree[0] < self.numero_pas]
        self.journal_portes = [entree for entree in self.journal_portes if entree[0] < self.numero_pas]
