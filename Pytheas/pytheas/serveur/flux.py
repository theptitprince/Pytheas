# ETDEL © 2026 — flux du serveur (J9a) : vérité, monde, instruments et NMEA, AIS, sorties NMEA des cabines
"""Flux publiés par le serveur à chaque échéance de publication (0.16.0, jalon J9a ; PROTOCOLE_RESEAU.md § 7).

Principe (idée d'ETDEL du 29/10/2026 : « séparer affichage du monde et instruments ») : le serveur est le monde réel
simulé ; il envoie à chaque fenêtre ce que voit ou mesure son poste, rien de plus :
- **etat** (vérité complète, comme avant) : poste instructeur et fenêtre tout-en-un (outil d'essai, signalé) ;
- **monde** (fenêtres de vue : Phileas Vue) : pose et mouvement de tous les navires, feux et marques, mer et météo
  visibles, éclairage ; aucune commande, aucune mesure ;
- **instruments** (fenêtres d'instruments et de commande : Phileas Instruments) : le seul navire de la cabine, état
  de ses commandes, alarmes, instruments en service, afficheurs allumés, AIS ; jamais une
  grandeur du monde ;
- **NMEA 0183** au format IEC 61162-450 (datagrammes « UdPbC\\0 », bloc d'étiquette, phrases) : les mesures des
  capteurs en service du navire (`pytheas.serveur.capteurs`, `pytheas.commun.nmea`), envoyées aux mêmes fenêtres
  d'instruments (la fenêtre lit le NMEA comme un afficheur de bord), et, par cabine, vers l'adresse NMEA de la cabine
  (OpenCPN, ECDIS provisoire ; `SortieNmea`). Les capteurs mesurent toujours : un répétiteur éteint ne coupe pas le
  NMEA ; l'unité principale d'un instrument (§ 6.5, `UNITES_PRINCIPALES`), présente dans la cabine et éteinte, coupe
  ses phrases, comme à bord (`capteurs_eteints`). AIS : chaque navire dont le transducteur est en service (réglage de
  la cabine ; instrument « ais » en service ; FA-170 allumé s'il est dans la cabine) émet ses messages 1 (rapport de
  position, période de la classe A selon la vitesse) et 5 (données statiques, toutes les 6 min), reçus en VDM par les
  autres cabines et en VDO par la sienne.

Les mesures des capteurs se calculent dans le thread physique (`instantane_mesure`, § 4.8 : asyncio pour le réseau
seulement), aux pas qui précèdent une échéance de publication ; le reste du module construit les datagrammes (thread
réseau, à partir d'un instantané : rien n'y touche au monde), que `pytheas.serveur.reseau` envoie. Les périodes NMEA et AIS se comptent en pas de simulation,
comme celles d'instruments qui vivent dans le temps du monde : une échéance de publication porte les phrases dues
depuis la précédente, chacune une fois, avec la mesure du dernier pas ; en pause, le temps ne passe pas et aucune
phrase ne part. Une échéance dont l'instantané n'a pas de mesures (pas tombé hors de la fenêtre) n'en porte aucune :
ses phrases partent à la suivante, sans en perdre.
"""

from __future__ import annotations

import socket
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Iterable, Mapping

from pytheas.commun.nmea import (
    PERIODE_AIS_STATIQUE, SOURCE_AIS, Emetteur450, charge_ais_5, charge_ais_position, datagramme_brut,
    mmsi_fictif, periode_ais_classe_a, phrases_a_emettre, phrases_ais, sans_accents,
)
from pytheas.commun.protocole import (
    APPAREIL_DS80, APPAREIL_FA170, APPAREIL_FE700, APPAREIL_GP170, INSTRUMENT_AIS, INSTRUMENT_GPS1, INSTRUMENT_GPS2,
    INSTRUMENT_LOCH, INSTRUMENT_SONDEUR, INSTRUMENTS, decouper_datagrammes, encoder_datagramme, roles_fenetre,
)
from pytheas.serveur.capteurs import mesurer
from pytheas.serveur.feux_navire import statut_ais
from pytheas.serveur.publication import (
    Instantane, message_etat, message_instruments, message_monde, navires_publies, verite_capteurs,
)

if TYPE_CHECKING:
    from pytheas.serveur.scenario.exercice import Exercice

FLUX_ETAT = "etat"
FLUX_MONDE = "monde"
FLUX_INSTRUMENTS = "instruments"
FLUX_NMEA = "nmea"
# Ports et groupes de la sortie NMEA des cabines (installation/NOTICE_OPENCPN.md) : cabine n → port PORT_NMEA_DEFAUT
# + (n − 1) ; en multidiffusion, groupe GROUPE_NMEA_PREFIXE + n (plage 239.192.0.0/16 de l'IEC 61162-450, portée
# locale à l'organisation, RFC 2365).
PORT_NMEA_DEFAUT = 10110
GROUPE_NMEA_PREFIXE = "239.192.0."
FORMATS_NMEA = ("450", "brut")
# Types AIS (ITU-R M.1371-5, tableau 53) selon le genre du navire (navires[].type_navire) : ESTIME, correspondance
# simple sur le genre écrit sans accent ; 70 (cargo) par défaut.
TYPE_AIS_DEFAUT = 70
TYPES_AIS = (("petrol", 80), ("tanker", 80), ("passagers", 60), ("ferry", 60), ("roulier", 60))
# § 6.5 : unité principale d'un instrument (rôle de l'appareil → capteurs qu'elle fait émettre) : un écho-sondeur, un
# loch, un récepteur GPS, un transpondeur AIS éteints n'émettent plus rien (l'appareil est la source de ses phrases ;
# notices lues : docs/recherches/appareils_reels_references.md). Tout autre afficheur (copie « sondeur@… » de l'onglet
# ECHO SOUNDER, RD-33, RD-50) est un répétiteur ; gyro, compas magnétique, anémomètre et
# clinomètre n'ont aucune unité principale dans la cabine. shortcut: un GP-170 fait émettre les deux GPS (la place qui
# dit lequel il montre n'est pas dans le journal) ; à revoir avec les pannes de capteurs (J16).
UNITES_PRINCIPALES = {APPAREIL_FE700: (INSTRUMENT_SONDEUR,), APPAREIL_DS80: (INSTRUMENT_LOCH,),
                      APPAREIL_GP170: (INSTRUMENT_GPS1, INSTRUMENT_GPS2), APPAREIL_FA170: (INSTRUMENT_AIS,)}
# Réglage de cabine (journalisé et rejoué comme « afficheurs_allumes ») : rôles des unités principales qu'a la cabine du
# navire, déclarés par `declarer_unites_principales` ; absent : aucune, tout est émis comme avant.
REGLAGE_UNITES = "unites_principales"


@dataclass
class ConfigNmea:
    """Sortie NMEA des cabines (section [nmea] de config_locale.toml) : active, format (« 450 » : IEC 61162-450 ;
    « brut » : NMEA 0183 seul), adresse de destination (unicast ; ignorée en multidiffusion), port de la cabine 1
    (cabine n : + n − 1), multidiffusion (groupe 239.192.0.n), adresses par cabine (nom de cabine → adresse)."""

    active: bool = True
    format: str = "450"
    adresse: str = "127.0.0.1"
    port_base: int = PORT_NMEA_DEFAUT
    multidiffusion: bool = False
    adresses: dict[str, str] = field(default_factory=dict)

    def destination(self, cabine: str, rang: int) -> tuple[str, int]:
        """(adresse, port) de la cabine `cabine`, de rang `rang` (1, 2…) parmi les cabines de l'exercice."""
        numero = numero_cabine(cabine, rang)
        if self.multidiffusion:
            return f"{GROUPE_NMEA_PREFIXE}{min(max(numero, 1), 254)}", self.port_base + numero - 1
        return self.adresses.get(cabine, self.adresse), self.port_base + numero - 1


def numero_cabine(cabine: str, rang: int) -> int:
    """Numéro d'une cabine : le nombre qui termine son nom (« Cabine 2 » → 2), sinon son rang."""
    chiffres = ""
    for caractere in reversed(cabine.strip()):
        if not caractere.isdigit():
            break
        chiffres = caractere + chiffres
    return int(chiffres) if chiffres and 0 < int(chiffres) < 1000 else rang


@dataclass
class _NavireNmea:
    """Émission NMEA d'un navire : compteurs IEC 61162-450, échéances AIS (en pas de simulation), canal AIS du
    prochain message 1 (rapports alternés sur AIS 1 et AIS 2, ITU-R M.1371-5, annexe 2)."""

    emetteur: Emetteur450 = field(default_factory=Emetteur450)
    prochain_ais: int = 0
    prochain_statique: int = 0
    canal_b: bool = False
    # 0.20.0 (J11b) : données de voyage du dernier message 5 émis ; un changement le fait réémettre aussitôt
    # (ITU-R M.1371-5, annexe 2 § 4.3.1 : données statiques et de voyage toutes les 6 min et à chaque changement).
    voyage: tuple[Any, ...] | None = None


class Flux:
    """Fabrique des datagrammes de chaque flux pour une échéance de publication (thread réseau)."""

    def __init__(self) -> None:
        self.dernier_pas = -1                   # pas de la dernière échéance (−1 : aucune ; tout est dû)
        self._navires: dict[str, _NavireNmea] = {}
        self.octets: dict[str, int] = {FLUX_ETAT: 0, FLUX_MONDE: 0, FLUX_INSTRUMENTS: 0, FLUX_NMEA: 0}
        self.datagrammes: dict[str, int] = {cle: 0 for cle in self.octets}

    def reinitialiser(self) -> None:
        """Nouvel exercice servi : compteurs de lignes et échéances AIS repartent."""
        self.dernier_pas = -1
        self._navires = {}

    def compter(self, flux: str, donnees: bytes, envois: int = 1) -> None:
        self.octets[flux] += len(donnees) * envois
        self.datagrammes[flux] += envois

    def publication(self, exercice: Exercice, instantane: Instantane, pause: bool, acceleration: float,
                    retard: float, numero_exercice: int, declenche: bool, hors_echeance: bool = False,
                    acceleration_effective: float | None = None, retard_abandonne: float = 0.0) -> Publication:
        """Datagrammes de cette échéance, construits à la demande ; ses phrases sont celles dues depuis le pas de la
        précédente. `hors_echeance` : publication faite entre deux échéances (premier état d'une session, changement
        montré en pause) : elle ne porte aucune phrase NMEA, les capteurs et l'AIS n'émettant qu'à leur cadence ; de
        même un instantané sans mesures, dont les phrases restent dues à l'échéance suivante."""
        intervalle = None
        if not hors_echeance and instantane.mesures is not None:
            fin = instantane.numero_pas
            if fin < self.dernier_pas:          # temps revenu en arrière : tout est dû, échéances AIS reprises
                self.dernier_pas = -1
                for etat_nmea in self._navires.values():
                    etat_nmea.prochain_ais = etat_nmea.prochain_statique = 0
            intervalle = (self.dernier_pas, fin)
            self.dernier_pas = fin
        return Publication(self, exercice, instantane, pause, acceleration, retard, numero_exercice, declenche,
                           intervalle, acceleration_effective, retard_abandonne)

    def navire_nmea(self, nom: str) -> _NavireNmea:
        if nom not in self._navires:
            self._navires[nom] = _NavireNmea()
        return self._navires[nom]


class Publication:
    """Datagrammes d'une échéance de publication, construits une fois chacun, à la demande."""

    def __init__(self, flux: Flux, exercice: Exercice, instantane: Instantane, pause: bool, acceleration: float,
                 retard: float, numero_exercice: int, declenche: bool, intervalle: tuple[int, int] | None,
                 acceleration_effective: float | None = None, retard_abandonne: float = 0.0) -> None:
        self.flux = flux
        self.exercice = exercice
        self.instantane = instantane
        self.pause = pause
        self.acceleration = acceleration
        self.retard = retard
        self.acceleration_effective = acceleration_effective
        self.retard_abandonne = retard_abandonne
        self.numero_exercice = numero_exercice
        self.declenche = declenche
        # (pas de l'échéance précédente, pas de celle-ci) ; None hors échéance ou en pause : aucune phrase
        self.intervalle = intervalle if intervalle is not None and intervalle[1] > intervalle[0] else None
        monde = exercice.monde
        self.dt = float(monde.dt)
        self.eclairage = dict(getattr(monde, "eclairage", {}) or {})
        self._reglages = dict(getattr(monde, "reglages_cabines", {}) or {})
        self._navires: dict[str, dict[str, Any]] | None = None
        self._etat: list[bytes] | None = None
        self._monde: list[bytes] | None = None
        self._instruments: dict[str, bytes | None] = {}
        self._nmea: dict[str, list[tuple[str, str]]] = {}
        self._nmea_450: dict[str, list[bytes]] = {}
        self._ais: list[tuple[str, list[str], list[str]]] | None = None

    @property
    def navires(self) -> dict[str, dict[str, Any]]:
        if self._navires is None:
            self._navires = (self.instantane.navires if self.instantane.navires is not None
                             else navires_publies(self.exercice, self.instantane))
        return self._navires

    # --- JSON ------------------------------------------------------------------------------------------------
    def etat(self) -> bytes:
        """Datagramme etat (le premier s'il est découpé : `etats`)."""
        return self.etats()[0]

    def etats(self) -> list[bytes]:
        """0.18.0 : datagrammes etat (découpés au-delà de TAILLE_MAX_DATAGRAMME, `protocole.decouper_datagrammes`)."""
        if self._etat is None:
            self._etat = decouper_datagrammes(message_etat(
                self.exercice, self.instantane, self.pause, self.acceleration, self.retard, self.numero_exercice,
                self.declenche, self.eclairage, self.navires, self.acceleration_effective,
                self.retard_abandonne))
        return self._etat

    def monde(self) -> bytes:
        """Datagramme monde (le premier s'il est découpé : `mondes`)."""
        return self.mondes()[0]

    def mondes(self) -> list[bytes]:
        """0.18.0 : datagrammes monde (découpés au-delà de TAILLE_MAX_DATAGRAMME)."""
        if self._monde is None:
            self._monde = decouper_datagrammes(message_monde(
                self.exercice, self.instantane, self.pause, self.numero_exercice, self.declenche, self.eclairage,
                self.navires))
        return self._monde

    def instruments(self, nom: str) -> bytes | None:
        if nom not in self._instruments:
            message = message_instruments(self.exercice, self.instantane, nom, self.pause, self.numero_exercice,
                                          self.declenche, self._reglages.get(nom), self.eclairage, self.navires)
            self._instruments[nom] = None if message is None else encoder_datagramme(message)
        return self._instruments[nom]

    # --- Capteurs et NMEA --------------------------------------------------------------------------------------
    def mesures(self, nom: str) -> dict[str, Any] | None:
        """Mesures des instruments en service du navire, prises dans le thread physique (`instantane_mesure`)."""
        return (self.instantane.mesures or {}).get(nom)

    def phrases(self, nom: str) -> list[tuple[str, str]]:
        """Phrases NMEA (source, phrase) dues à cette échéance pour le navire (capteurs, puis AIS : VDO du sien, VDM
        des autres navires dont le transpondeur émet à cette échéance) ; aucune hors échéance ni en pause."""
        if self.intervalle is None:
            return []
        if nom not in self._nmea:
            mesures = self.mesures(nom)
            eteints = capteurs_eteints(self._reglages.get(nom))
            if mesures is not None and eteints:          # § 6.5 : unité principale éteinte, plus de phrase
                mesures = {capteur: mesure for capteur, mesure in mesures.items() if capteur not in eteints}
            phrases = ([] if mesures is None else
                       phrases_a_emettre(mesures, *self.intervalle, self.dt, cotes_safrans(self.exercice, nom)))
            navire = self.exercice.navires.get(nom)
            # Sans transpondeur parmi ses instruments en service, ou FA-170 éteint, un navire ne reçoit rien de l'AIS.
            if (navire is not None and INSTRUMENT_AIS in getattr(navire, "instruments", INSTRUMENTS)
                    and INSTRUMENT_AIS not in eteints):
                for source, vdo, vdm in self._messages_ais():
                    for texte in (vdo if source == nom else vdm):
                        phrases.append((SOURCE_AIS, texte))
            self._nmea[nom] = phrases
        return self._nmea[nom]

    def nmea_450(self, nom: str) -> list[bytes]:
        """Datagrammes IEC 61162-450 du navire (un par source ; les phrases AIS d'un même message groupées), les
        mêmes pour tous leurs destinataires : le compteur de lignes n: n'avance qu'une fois par publication."""
        if nom not in self._nmea_450:
            phrases = self.phrases(nom)
            emetteur = self.flux.navire_nmea(nom).emetteur
            capteurs = [(source, texte) for source, texte in phrases if source != SOURCE_AIS]
            datagrammes = emetteur.datagrammes(capteurs)
            ais = [texte for source, texte in phrases if source == SOURCE_AIS]
            for message in _messages_ais_groupes(ais):
                datagrammes.append(emetteur.datagramme(SOURCE_AIS, message, grouper=True))
            self._nmea_450[nom] = datagrammes
        return self._nmea_450[nom]

    def nmea_brut(self, nom: str) -> bytes:
        return datagramme_brut(self.phrases(nom))

    def _messages_ais(self) -> list[tuple[str, list[str], list[str]]]:
        """Messages AIS émis à cette échéance : (navire source, phrases VDO, phrases VDM)."""
        if self._ais is not None:
            return self._ais
        self._ais = []
        debut, fin = self.intervalle
        for nom, navire in self.exercice.navires.items():
            if INSTRUMENT_AIS not in getattr(navire, "instruments", INSTRUMENTS):
                continue
            ais = self._reglages.get(nom, {}).get("ais", {"en_service": True, "statut": 0})
            if not ais.get("en_service", True) or INSTRUMENT_AIS in capteurs_eteints(self._reglages.get(nom)):
                continue
            etat_nmea = self.flux.navire_nmea(nom)
            statut = int(ais.get("statut", 0))
            monde, etat = self.exercice.monde, self.instantane.etats.get(nom)
            if nom in monde.pnj and etat is not None:          # 0.26.0 : trafic : état accordé à son statut (§ 9.3)
                statut = statut_ais(monde.statut_pnj(nom, etat))
            mesures = None
            if fin >= etat_nmea.prochain_ais:
                mesures = self.mesures(nom)
                if mesures is not None:
                    mmsi = mmsi_fictif(nom)
                    charge, remplissage = charge_ais_position(mmsi, statut, mesures)
                    canal = "B" if etat_nmea.canal_b else "A"
                    etat_nmea.canal_b = not etat_nmea.canal_b
                    self._ais.append((nom, phrases_ais(charge, remplissage, propre=True, canal=canal),
                                      phrases_ais(charge, remplissage, canal=canal)))
                    # 0.31.0 : premier GPS et premier gyro en service (GPS 1, sinon GPS 2), comme le message 1.
                    gps = mesures.get("gps1") or mesures.get("gps2") or {}
                    gyro = mesures.get("gyro1") or mesures.get("gyro2") or {}
                    periode = periode_ais_classe_a(gps.get("sog"), gyro.get("rot"), statut)
                    etat_nmea.prochain_ais = _suivante(etat_nmea.prochain_ais, debut, fin, periode / self.dt)
            voyage = voyage_ais(ais)
            if fin >= etat_nmea.prochain_statique or voyage != etat_nmea.voyage:
                etat_nmea.voyage = voyage
                charge, remplissage = _charge_statique(navire, nom, ais)
                sequence = etat_nmea.emetteur.sequence_ais()
                self._ais.append((nom, phrases_ais(charge, remplissage, propre=True, sequence=sequence),
                                  phrases_ais(charge, remplissage, sequence=sequence)))
                etat_nmea.prochain_statique = _suivante(etat_nmea.prochain_statique, debut, fin,
                                                        PERIODE_AIS_STATIQUE / self.dt)
        return self._ais


def instantane_mesure(exercice: Exercice, instantane: Instantane) -> Instantane:
    """Thread physique (§ 4.8) : instantané complété des navires publiés et des mesures des instruments en service de
    chaque navire (dictionnaire du contrat des capteurs ; None pour un navire sans vérité publiable)."""
    navires = navires_publies(exercice, instantane)
    mesures: dict[str, dict[str, Any] | None] = {}
    for nom, publie in navires.items():
        navire = exercice.navires.get(nom)
        verite = verite_capteurs(exercice, instantane, nom, publie) if navire is not None else None
        if verite is None:
            mesures[nom] = None
            continue
        declinaison, deviation = getattr(exercice.monde, "magnetisme", {}).get(nom, (0.0, (0.0,) * 5))
        variation = getattr(exercice.monde, "variation", None)
        if variation is not None and publie.get("n") is not None and publie.get("e") is not None:
            declinaison = float(variation(publie["n"], publie["e"]))     # zone sans [magnetisme] : WMM2025
        mesures[nom] = mesurer(verite, getattr(navire, "instruments", INSTRUMENTS), declinaison, deviation)
    return replace(instantane, navires=navires, mesures=mesures)


def capteurs_eteints(reglages: Mapping[str, Any] | None) -> frozenset[str]:
    """§ 6.5 : capteurs dont l'unité principale est dans la cabine (réglage `REGLAGE_UNITES`) et éteinte, aucune de ses
    copies (« instrument/<rôle>@<fenêtre> » de « afficheurs_allumes ») n'étant allumée ; fonction des seuls réglages
    journalisés (§ 4.8 : le rejeu redonne les mêmes trames)."""
    reglages = reglages or {}
    allumees = {cle.partition("/")[2].partition("@")[0] for cle in reglages.get("afficheurs_allumes", ())}
    return frozenset(capteur for role in reglages.get(REGLAGE_UNITES, ()) if role not in allumees
                     for capteur in UNITES_PRINCIPALES.get(role, ()))


def declarer_unites_principales(monde: Any, fenetres: Mapping[str, Iterable[str]]) -> None:
    """Unités principales des fenêtres de cabine connectées de chaque navire (`fenetres` : navire → rôles de ses
    fenêtres, bonjour.fenetre) : réglage `REGLAGE_UNITES` du navire recalculé à chaque appel, noté et journalisé au pas
    en cours (`Monde.poser_reglage`) quand il change ; une fenêtre fermée, ou qui change de rôle ou de navire, retire
    son unité (le navire quitté émet de nouveau). Appelé par le réseau pendant l'exercice (thread réseau ; réglages
    sous verrou) ; un navire retiré entre-temps par le thread physique est sauté."""
    for navire in list(monde.modeles):
        presentes = sorted({role for fenetre in fenetres.get(navire, ()) for role in roles_fenetre(fenetre)
                            if role in UNITES_PRINCIPALES})
        try:
            if presentes != list(monde.reglage_cabine(navire, REGLAGE_UNITES, [])):
                monde.poser_reglage(navire, REGLAGE_UNITES, presentes)
        except KeyError:
            continue                                         # navire retiré par le thread physique


def _suivante(prevue: int, debut: int, fin: int, periode: float) -> int:
    """Pas de l'émission suivante, une période (en pas) après l'émission prévue si elle tombait dans l'intervalle
    (debut, fin] (cadence tenue quelle que soit la durée simulée d'une échéance), sinon après `fin`."""
    return (prevue if debut < prevue <= fin else fin) + max(1, round(periode))


def _messages_ais_groupes(phrases: Iterable[str]) -> list[list[str]]:
    """Phrases AIS regroupées par message (champs « total » et « rang » de VDM/VDO)."""
    messages: list[list[str]] = []
    for texte in phrases:
        champs = texte.split(",")
        rang = int(champs[2]) if len(champs) > 2 and champs[2].isdigit() else 1
        if rang == 1 or not messages:
            messages.append([texte])
        else:
            messages[-1].append(texte)
    return messages


def cotes_safrans(exercice: Exercice, nom: str) -> tuple[str, ...] | None:
    """Côté de chaque safran du navire (RSA : champ 1 tribord, champ 3 bâbord) : « babord » si y < 0 ou si son nom le
    dit, « tribord » sinon, « axe » pour un safran unique ; None : ordre par défaut du module NMEA."""
    navire = exercice.navires.get(nom)
    if navire is None:
        return None
    safrans = navire.donnees.get("safrans") or []
    if len(safrans) <= 1:
        return ("axe",)
    cotes = []
    for safran in safrans:
        nom_safran = str(safran.get("nom", ""))
        y = float(safran.get("y", safran.get("y_R", 0.0)) or 0.0)
        cotes.append("babord" if y < 0.0 or "babord" in nom_safran else "tribord")
    return tuple(cotes)


def voyage_ais(ais: Mapping[str, Any]) -> tuple[Any, ...]:
    """0.20.0 : données de voyage d'un réglage « ais » (destination, tirant, eta ; non disponibles par défaut)."""
    return (str(ais.get("destination", "") or ""), float(ais.get("tirant", 0.0) or 0.0), str(ais.get("eta", "") or ""))


def eta_ais(eta: str) -> tuple[int, int, int, int]:
    """0.20.0 : champ ETA du message 5 (mois, jour, heure, minute) d'une heure « MMJJhhmm » ; "" : non disponible
    (0, 0, 24, 60)."""
    if len(eta) != 8 or not eta.isdigit():
        return (0, 0, 24, 60)
    return (int(eta[0:2]), int(eta[2:4]), int(eta[4:6]), int(eta[6:8]))


def _charge_statique(navire: Any, nom: str, ais: Mapping[str, Any] | None = None) -> tuple[str, int]:
    """Message 5 du navire : MMSI fictif, nom (apparence, sinon titre), type AIS, dimensions depuis l'antenne GNSS
    (ESTIME : antenne au milieu de Lpp, dans l'axe), tirant d'eau. 0.20.0 (J11b) : données de voyage réglées au
    moniteur (`ais` : tirant, sinon le tirant de la fiche du navire ; destination ; ETA)."""
    donnees = navire.donnees
    dimensions = donnees.get("dimensions", {})
    lpp, largeur = float(dimensions.get("Lpp", 0.0)), float(dimensions.get("B", 0.0))
    apparence = donnees.get("apparence") or {}
    nom_ais = str(apparence.get("nom") or donnees.get("identite", {}).get("nom", nom)).upper()
    genre = sans_accents(str(donnees.get("identite", {}).get("type", "")
                             or donnees.get("identite", {}).get("nom", ""))).lower()
    type_ais = next((code for mot, code in TYPES_AIS if mot in genre), TYPE_AIS_DEFAUT)
    # 0.18.0 : type AIS donné par navire.toml ([ais] type_navire, ITU-R M.1371-5 tableau 53 : 30, navire en pêche).
    declare = (donnees.get("ais") or {}).get("type_navire") if isinstance(donnees.get("ais"), dict) else None
    if isinstance(declare, int) and not isinstance(declare, bool) and 0 <= declare <= 99:
        type_ais = declare
    indicatif = ("F" + str(mmsi_fictif(nom))[-6:])[:7]
    destination, tirant, eta = voyage_ais(ais or {})
    return charge_ais_5(mmsi_fictif(nom), nom_ais[:20], indicatif, type_ais, lpp / 2.0, lpp / 2.0, largeur / 2.0,
                        largeur / 2.0, tirant if tirant > 0.0 else float(dimensions.get("d", 0.0)), destination,
                        eta=eta_ais(eta))


class SortieNmea:
    """Sortie NMEA des cabines vers leur adresse (OpenCPN…) : socket UDP à part (un port fermé chez le destinataire ne
    gêne pas la socket des abonnements), envois non bloquants ; erreurs comptées, jamais levées."""

    def __init__(self, config: ConfigNmea) -> None:
        self.config = config
        self._socket: socket.socket | None = None
        self.envois = 0
        self.erreurs = 0
        self.octets = 0

    def ouvrir(self) -> None:
        if self._socket is not None or not self.config.active:
            return
        prise = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        prise.setblocking(False)
        if self.config.multidiffusion:
            prise.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)
        self._socket = prise

    def fermer(self) -> None:
        if self._socket is not None:
            self._socket.close()
            self._socket = None

    def envoyer(self, publication: Publication, cabines: Mapping[str, str]) -> None:
        """Phrases dues de chaque navire attribué à une cabine (`cabines` : navire → cabine), vers l'adresse de la
        cabine, au format de la configuration."""
        if self._socket is None:
            return
        for rang, (nom, cabine) in enumerate(sorted(cabines.items(), key=lambda paire: paire[1]), start=1):
            adresse = self.config.destination(cabine, rang)
            if self.config.format == "brut":
                donnees = [publication.nmea_brut(nom)]
            else:
                donnees = publication.nmea_450(nom)
            for datagramme in donnees:
                if len(datagramme) <= len(b"UdPbC\0"):
                    continue
                try:
                    self._socket.sendto(datagramme, adresse)
                    self.envois += 1
                    self.octets += len(datagramme)
                except OSError:
                    self.erreurs += 1


def lire_config_nmea(section: Mapping[str, Any] | None) -> ConfigNmea:
    """[nmea] de config_locale.toml → ConfigNmea (ValueError pour une valeur invalide)."""
    section = dict(section or {})
    config = ConfigNmea()
    if "active" in section:
        config.active = bool(section["active"])
    if "format" in section:
        if section["format"] not in FORMATS_NMEA:
            raise ValueError(f"[nmea] format = {section['format']!r} : {' ou '.join(FORMATS_NMEA)} attendu")
        config.format = str(section["format"])
    if "adresse" in section:
        config.adresse = str(section["adresse"])
    if "port_base" in section:
        port = int(section["port_base"])
        if not 1 <= port <= 65535 - 99:
            raise ValueError(f"[nmea] port_base = {port} : de 1 à 65436 attendu")
        config.port_base = port
    if "multidiffusion" in section:
        config.multidiffusion = bool(section["multidiffusion"])
    if "adresses" in section:
        config.adresses = {str(cabine): str(adresse) for cabine, adresse in dict(section["adresses"]).items()}
    return config
