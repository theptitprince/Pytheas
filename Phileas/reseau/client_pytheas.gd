# ETDEL © 2026 — client réseau de Phileas : session TCP, abonnement UDP aux états, reconnexion automatique
#
# Suit la spécification pytheas/commun/PROTOCOLE_RESEAU.md (protocole 1, J6a) ; les messages sont construits et lus
# par reseau/protocole.gd. Déroulement d'une session :
#   1. connexion TCP, puis bonjour ;
#   2. bienvenue, zone, navires : la session est établie quand les trois sont reçus ;
#   3. abonnement UDP depuis la socket UDP du client vers le port_udp de bienvenue (qui fait foi),
#      renouvelé toutes les PERIODE_ABONNEMENT s ; états reçus en UDP. Un état dont le pas est
#      inférieur au dernier reçu est écarté (datagramme déréglé) ; un pas égal est normal en pause ;
#      0.15.2 : le pas repart de 0 à chaque exercice servi (préparation, lancement, arrêt), numéroté par
#      etat.exercice : un état d'un exercice plus récent est accepté quel que soit son pas, un état d'un exercice
#      plus ancien est écarté (avant la 0.15.2, pause, Arrêter puis Lancer laissaient le poste sans états tant que
#      le nouveau pas n'avait pas rejoint l'ancien : « Aucun état depuis N s », badge PAUSE resté affiché) ;
#      un état illisible (un nombre null après un calcul divergent, par exemple) est écarté, et l'heure
#      du dernier est gardée pour que le poste le distingue de l'absence d'états ; un datagramme d'un type
#      inconnu (le message prediction d'un serveur de la 0.4.0 à la 0.6.0, par exemple) est ignoré ;
#   4. ordres, réglages de la simulation et de l'environnement (vent et courant uniformes, 0.4.0), accusés
#      (valeurs retenues par le serveur) et erreurs, en TCP ;
#   5. au_revoir à la déconnexion ; fin envoyé par le serveur à son arrêt.
# J6a (protocole 1) : le client se présente avec un rôle (role : cabine par défaut, ou instructeur), le navire demandé
# (navire) et le rôle de sa fenêtre (fenetre). Après navires, le serveur envoie salle (état de l'exercice, préparation, cabines) ; quand la préparation change, il renvoie zone, navires et salle en
# cours de session : ils sont acceptés et réémis (zone_recue, navires_recus, salle_recue). Une cabine change de navire
# par choisir_navire (message cabine ; l'accusé porte le navire retenu, navire_conduit le suit) ; l'instructeur envoie
# preparation, exercice, liberer, scenario ; 0.13.2 : arret_serveur ; 0.15.2 : deplacer ; une cabine acquitte une
# alarme (acquitter) et reçoit les acquittements de son navire (etat_acquittements) ; écran d'accueil d'une cabine : bonjour sans navire
# (sans_navire), puis navire et rôle de la fenêtre par le message cabine. Un refus (fenêtre tout-en-un exclusive, poste
# instructeur déjà connecté) ferme la session avec son motif (dernier_echec), que le poste affiche.
# 0.16.0 (J9a, flux selon le rôle de la fenêtre, « on joue le vrai ») : le bonjour porte l'identité de la fenêtre
# (poste_fenetre : nom du PC ; numero_fenetre : rang sur ce PC) ; le serveur envoie sur la même socket UDP
#   - etat (vérité : tout-en-un, instructeur, mode labo) → etat_recu, Etat.flux == Protocole.ETAT ;
#   - monde (fenêtres de vue) → etat_recu, Etat.flux == Protocole.MONDE (tous les navires, pose et mouvement) ;
#   - instruments (autres fenêtres de cabine) → etat_recu, Etat.flux == Protocole.INSTRUMENTS_FLUX, un seul EtatNavire,
#     celui de la cabine, assemblé ici (assembler_mesures) : état des commandes du message instruments, mesures des
#     instruments en service reçues en NMEA (EtatNavire.mesures) et champs « de vérité » tirés de ces mesures (n, e,
#     lat, lon : GPS, projetés dans le plan de calcul de la zone par socle/geo.gd ; cap_vrai, r : gyro ; cap_grille =
#     cap_vrai − convergence ; u, v, v_avant, v_arriere, vitesse_surface : loch ; vitesse_fond, route_fond : GPS ;
#     gite : clinomètre ; sondes : sondeur), NAN si l'instrument n'est pas en service, n'a rien envoyé ou s'est tu
#     depuis plus de AGE_MAX_MESURE s ; aux_commandes = tient tous les safrans (etat_commande) ;
#   - datagrammes NMEA 0183 au format IEC 61162-450 (en-tête « UdPbC\0 », jamais du JSON) → mesures_nmea
#     (reseau/nmea.gd, une par session ; côtés des safrans tirés de la description du navire conduit).
# 0.18.0 : un état etat ou monde trop grand pour un datagramme arrive en plusieurs parties (partie, parties) de même
# (exercice, pas), réunies ici (_recevoir_partie) ; etat_recu ne publie l'état qu'une fois toutes ses parties reçues.
# PNJ et routes du poste instructeur : envoyer_pnj, envoyer_route.
# Ordre des états (exercice, pas) tenu par flux : un état monde et un état instruments d'un même pas sont acceptés tous
# deux ; dernier_exercice et dernier_pas sont ceux du dernier état accepté, tous flux confondus.
#
# Rien n'est bloquant (§ 4.8 : l'affichage ne gèle jamais) : sockets non bloquantes interrogées dans
# _process, envois TCP par un tampon vidé au rythme que la socket accepte, lecture bornée par image,
# résolution d'un nom d'hôte en tâche de fond. Serveur absent, perdu ou arrêté : nouvel essai toutes
# les DELAI_RECONNEXION s, sans fin, jusqu'à deconnecter().
#
# Pare-feu : contre un serveur local (127.0.0.0/8 ou ::1), la socket UDP est liée à la boucle locale,
# ce qui n'ouvre aucun port sur le réseau et n'appelle aucune autorisation du pare-feu de Windows.
class_name ClientPytheas
extends Node

# Préchargé : le poste démarre même sans le cache des classes globales (dossier .godot absent).
const Protocole := preload("res://reseau/protocole.gd")
const Nmea := preload("res://reseau/nmea.gd")
const Horloge := preload("res://socle/horloge.gd")
const PaquetZone := preload("res://reseau/paquet_zone.gd")

## Changement d'état de la connexion (HORS_LIGNE, CONNEXION, PRESENTATION, ETABLIE) et son motif.
signal etat_connexion_change(etat: String, message: String)
signal bienvenue_recue(bienvenue: Protocole.Bienvenue)
signal zone_recue(zone: Protocole.Zone)
signal navires_recus(navires: Protocole.Navires)
signal etat_recu(etat: Protocole.Etat)
signal accuse_recu(accuse: Protocole.Accuse)
signal erreur_recue(erreur: Protocole.ErreurServeur)
signal fin_recue(message: String)
## J6a : salle reçue (à l'ouverture, puis à chaque changement de l'exercice).
signal salle_recue(salle: Protocole.Salle)
## J7 : signal sonore d'un navire relayé par le serveur (toutes les cabines) ; point de vue relayé (fenêtres du navire).
signal son_recu(son: Protocole.Son)
signal vue_recue(vue: Protocole.Vue)
## 0.15.1 : état du pilote automatique d'un navire (à l'embarquement, puis à chaque changement).
signal pilote_recu(pilote: Protocole.EtatPilote)
## 0.15.2 : alarmes acquittées d'un navire (code → pas de leur dernier acquittement), tenues par le serveur.
signal acquittements_recus(navire: String, acquittements: Dictionary)
## Commande par groupe (07/11/2026) : qui tient quoi sur le navire conduit (commande_navire vient de changer).
signal commande_recue
## 0.17.0 (J9b) : affectation de l'écran de cette fenêtre (forme canonique du message affectation) ; état des écrans et
## des cabines, au poste instructeur (forme canonique du message cabines).
signal affectation_recue(affectation: Dictionary)
signal cabines_recues(etat: Dictionary)
## 0.19.0 (J11) : carte S-57 du paquet de la zone (rendu préparé par l'atelier de zones), au poste qui en veut
## (cartes_s57_voulues) ; fichier publié et données de rendu (JSON lu).
signal carte_s57_recue(fichier: Protocole.FichierPaquet, donnees: Dictionary)
## 0.21.0 (J11c) : index du décor 3D en tuiles (rôle decor3d, au poste qui a une vue 3D : decor3d_voulu) ou de la
## carte des cabines en tuiles (rôle carte_tuiles : carte_tuiles_voulues), lu et vérifié.
signal index_paquet_recu(role: String, donnees: Dictionary)
## 0.21.0 (J11c) : fichier secondaire du paquet (tuile) demandé par demander_fichier_paquet, intact sur ce PC :
## chemin local à lire (dossier du paquet du serveur, ou cache user://paquets/<zone>/).
signal fichier_paquet_recu(chemin: String, local: String)
## 0.22.0 (J12) : champs de l'environnement (vérité, forme canonique de Protocole.lire_champs, zones en vigueur
## comprises) et courbes de marée des ports (Protocole.lire_marees), reçus quand le bonjour les demande (champs_voulus).
signal champs_recus(champs: Dictionary)
signal marees_recues(marees: Dictionary)
## 0.31.0 : efforts par module (forme canonique de Protocole.lire_efforts), mode labo, toutes les PERIODE_EFFORTS s.
signal efforts_recus(efforts: Dictionary)

## États de la connexion.
const HORS_LIGNE := "hors_ligne"       # pas de session : en attente du prochain essai, ou déconnecté
const CONNEXION := "connexion"         # résolution du nom ou connexion TCP en cours
const PRESENTATION := "presentation"   # TCP ouvert, bonjour envoyé : bienvenue, zone et navires attendus
const ETABLIE := "etablie"             # session établie : états reçus, ordres permis

## s entre les débuts de deux essais de connexion (contrat J1b § 3.6).
const DELAI_RECONNEXION := 2.0
## s accordées à la connexion TCP : un serveur qui écoute répond en quelques millisecondes ; sous
## Windows, un refus sur la boucle locale n'est signalé qu'après environ 2 s (réémissions du SYN),
## l'essai est donc abandonné au bout de ce délai et le suivant part aussitôt.
const DELAI_CONNEXION := 2.0
## s accordées au serveur pour décrire le monde (bienvenue, zone, navires) après bonjour.
const DELAI_PRESENTATION := 5.0
## 16/12/2026 : s sans rien recevoir du serveur avant de lui écrire en TCP (au-delà de DUREE_ABONNEMENT, 5 s, il a coupé
## la session d'un poste muet ; cette fermeture se perd avec le Wi-Fi, une écriture la fait revenir), puis s accordées à
## sa réponse (ESTIME : plus que le gel de 15 s mesuré au chargement de la zone manche).
const SILENCE_SONDE := 5.0
const DELAI_SONDE := 20.0
const LECTURE_MAX_TCP := 1048576       # octets lus au plus par image
const DATAGRAMMES_MAX := 256           # datagrammes lus au plus par image
const ENVOI_MAX_EN_ATTENTE := 1048576  # octets : au-delà, le serveur ne lit plus, la session est perdue
const PERIODE_JOURNAL_DEFAUTS := 10.0  # s : un même message écarté n'est journalisé qu'une fois par période
## 0.16.0 : s de simulation ; une mesure NMEA plus vieille est oubliée (instrument devenu muet : hors service, panne) :
## ESTIME, trois périodes des phrases les plus lentes (GGA, RMC, ZDA, DPT, DBT, MWD à 1 Hz, pytheas/commun/nmea.py
## PERIODES).
const AGE_MAX_MESURE := 3.0
## 0.16.0 : clé des mesures de la barre (RSA, toujours émis, pas un instrument de Protocole.INSTRUMENTS).
const MESURE_BARRE := "barre"

## Version du client annoncée dans bonjour (config/version de project.godot).
var version := str(ProjectSettings.get_setting("application/config/version", "0.0.0"))

var etat_connexion := HORS_LIGNE
var message_connexion := ""
var adresse := ""
var port_tcp := 0

## Description de la session en cours (null hors session).
var bienvenue: Protocole.Bienvenue = null
var zone: Protocole.Zone = null
var navires: Protocole.Navires = null
var dernier_etat: Protocole.Etat = null
var salle: Protocole.Salle = null

## J6a : présentation de la session (à régler avant connecter) : rôle, navire demandé, rôle de la
## fenêtre.
var role := Protocole.ROLE_CABINE
var navire_demande := ""
var fenetre := Protocole.FENETRE_DEFAUT
## 0.13.2 : écran d'accueil ouvert : le bonjour demande « aucun navire » (navire "") et la fenêtre choisit ensuite son
## navire et son rôle par le message cabine ; la session n'occupe ainsi aucun navire avant l'embarquement.
var sans_navire := false
## J6a : navire conduit par cette session (bienvenue.navire_joue, puis salle.navire et l'accusé d'un message cabine) ;
## "" : aucun.
var navire_conduit := ""
## Commande par groupe (07/11/2026) : dernier etat_commande du navire conduit ({"navire", "groupes"}) ; {} : tout est vacant.
var commande_navire := {}
var _commande_en_avance := {}          # etat_commande arrivé juste avant le message qui change le navire conduit
## 0.16.0 (J9a) : identité de la fenêtre annoncée au bonjour : PC qui la porte (défaut : nom de l'ordinateur) et rang de
## la fenêtre sur ce PC (--numero).
var poste_fenetre := OS.get_environment("COMPUTERNAME")
var numero_fenetre := 1
## 0.17.0 (J9b) : vue panoramique liée aux autres vues du navire (bonjour.vue_liee).
var vue_liee := false
## 0.22.0 (J12) : demande les messages champs et marees au bonjour (poste instructeur) ; derniers reçus ({} : aucun).
var champs_voulus := false
var derniers_champs := {}
var dernieres_marees := {}
## 0.17.0 : écran annoncé à chaque session établie (message ecran) : {poste, appareil, ecran, largeur, hauteur,
## largeur_mm, hauteur_mm, application, plateforme, libre} ; {} : aucune annonce (poste instructeur, essais).
var annonce_ecran := {}
## 0.17.0 : dernière affectation reçue ({} : aucune) ; dernier état des cabines (poste instructeur ; {} : aucun).
var derniere_affectation := {}
var cabines := {}
## 0.19.0 (J11) : vrai au poste instructeur : les cartes S-57 du paquet de la zone sont lues ou demandées.
var cartes_s57_voulues := false
## 0.21.0 (J11c) : le poste veut l'index du décor 3D en tuiles / de la carte des cabines en tuiles (à régler avant la
## connexion) ; derniers index lus, par rôle (repris par un afficheur créé après leur réception).
var decor3d_voulu := false
var carte_tuiles_voulues := false
var index_paquet := {}
var index_decor3d := {}
## 0.25.0 : index des constructions posées sur le terrain (rôle objets3d, au poste qui a une vue 3D : decor3d_voulu).
var index_objets3d := {}
## Fichiers secondaires demandés au serveur : chemin → FichierPaquet (taille et SHA-256 attendus).
var _secondaires_attendus := {}
var _empreinte_secondaires := ""
var _file_livraison: Array = []   # [nom_zone, empreinte, fichier] : un fichier du paquet lu et livré par image (_process)
var _lectures := {}               # empreinte|chemin → tâche de lecture d'une carte S-57 en cours (WorkerThreadPool)
## 0.19.0 : fichiers du paquet de la zone (lus sur ce PC ou reçus du serveur).
var paquet_zone := PaquetZone.new()

## Compteurs depuis le démarrage (bilan du poste).
var etats_recus := 0
var etats_ecartes := 0                 # datagrammes déréglés
var erreurs := 0                       # messages illisibles, erreurs et refus du serveur
var dernier_pas := -1                  # pas du dernier état accepté (−1 : aucun)
var dernier_exercice := -1             # 0.15.2 : numéro d'exercice du dernier état accepté (−1 : aucun)
## 0.16.0 : états acceptés et écartés (déréglés) par flux (Protocole.ETAT, MONDE, INSTRUMENTS_FLUX) ; datagrammes NMEA
## lus (au moins une phrase acceptée) et écartés (aucune phrase acceptée : sommes fausses, phrases inconnues).
var etats_recus_par_flux := {Protocole.ETAT: 0, Protocole.MONDE: 0, Protocole.INSTRUMENTS_FLUX: 0}
var etats_ecartes_par_flux := {Protocole.ETAT: 0, Protocole.MONDE: 0, Protocole.INSTRUMENTS_FLUX: 0}
## 0.18.0 : états publiés après réassemblage de plusieurs datagrammes ; réassemblages abandonnés (parties perdues).
var etats_reassembles := 0
var parties_abandonnees := 0
var datagrammes_nmea_lus := 0
var datagrammes_nmea_ecartes := 0
## 0.16.0 : mesures reçues en NMEA dans cette session (dernières valeurs de chaque instrument, heure de réception,
## cibles AIS : mesures_nmea.cibles_ais, navire propre : mesures_nmea.ais_propre) ; neuve à chaque session, à chaque
## changement de navire et à chaque nouvel exercice.
var mesures_nmea: Nmea.MesuresNmea = Nmea.MesuresNmea.new()

## Essais de connexion échoués depuis la dernière session établie, et motif du dernier échec ou de
## la dernière perte de session ("" : aucun).
var echecs_consecutifs := 0
var dernier_echec := ""

var _tcp: StreamPeerTCP = null
var _udp := PacketPeerUDP.new()
var _tampon := Protocole.TamponLignes.new()
var _a_envoyer := PackedByteArray()
var _ip := ""                          # adresse IP du serveur, après résolution
var _resolution := -1                  # identifiant de la résolution du nom en cours
var _reconnexion := false              # essais automatiques actifs (entre connecter et deconnecter)
var _debut_essai_ms := -1000000        # début du dernier essai de connexion
var _echeance_ms := 0                  # fin du délai de l'étape en cours, ou heure du prochain essai
var _prochain_abonnement_ms := 0
var _dernier_recu_ms := 0              # dernière réception du serveur, TCP ou UDP
var _sonde_ms := 0                     # écriture de contrôle restée sans réponse (0 : aucune)
var _dernier_etat_ms := -1
var _dernier_illisible_ms := -1        # dernier datagramme du serveur écarté comme illisible
var _prochain_id := 1
var _premier_id := 1                   # premier message de la session en cours : un fichier demandé avant est perdu
var _dernier_motif_journal := ""
var _dernier_defaut := ""              # dernier message écarté journalisé
var _defauts_tus := 0                  # répétitions de ce message depuis, non journalisées
var _prochain_journal_defaut_ms := 0
var _derniers_par_flux := {}           # 0.16.0 : flux → [exercice, pas] du dernier état accepté de ce flux
var _parties_en_cours := {}            # 0.18.0 : flux → {exercice, pas, parties, recues : partie → Etat}


# --- Interface ---------------------------------------------------------------------------------

## Ouvre une session avec le serveur ; en cas d'échec ou de perte, réessaie toutes les DELAI_RECONNEXION s.
func connecter(adresse_serveur: String, port: int) -> void:
	_fermer()
	adresse = adresse_serveur.strip_edges()
	port_tcp = port
	_reconnexion = true
	_dernier_motif_journal = ""
	echecs_consecutifs = 0
	dernier_echec = ""
	_tenter_connexion()


## Ferme la session (au_revoir) et arrête les essais automatiques. Jamais bloquant : au_revoir part
## avec ce qui attend encore d'être envoyé ; si le serveur ne lit plus, il est perdu et la fermeture
## de la connexion suffit (le serveur la voit de la même façon).
func deconnecter() -> void:
	_reconnexion = false
	if _tcp != null and _tcp.get_status() == StreamPeerTCP.STATUS_CONNECTED:
		_a_envoyer.append_array(Protocole.encoder_ligne(Protocole.au_revoir()))
		_vider_envoi()
	_fermer()
	_changer_etat(HORS_LIGNE, "déconnecté")


## Vrai quand bienvenue, zone et navires sont reçus : les ordres sont alors permis.
func session_etablie() -> bool:
	return etat_connexion == ETABLIE


## Envoie des ordres (valeurs SI : barre en rad, régime en tr/s) ; rend l'id du message,
## ou −1 si la session n'est pas établie ou qu'une valeur n'est pas un nombre fini.
func envoyer_ordres(navire: String, ordres: Dictionary) -> int:
	if not session_etablie() or ordres.is_empty():
		return -1
	return _envoyer_avec_id(Protocole.ordres(_prochain_id, navire, ordres))


## J6a, cabine : demande à conduire le navire `navire` ; 0.13.2 : avec le rôle de la fenêtre `nouvelle_fenetre` s'il
## est donné (écran d'accueil ; il devient celui du bonjour d'une reconnexion) ; rend l'id du message, ou −1.
func choisir_navire(navire: String, nouvelle_fenetre := "") -> int:
	if not session_etablie() or navire.is_empty():
		return -1
	navire_demande = navire
	if not nouvelle_fenetre.is_empty():
		fenetre = nouvelle_fenetre
	sans_navire = false
	return _envoyer_avec_id(Protocole.cabine(_prochain_id, navire, nouvelle_fenetre))


## J7 : feux de navigation du navire suivi (nom du feu → 0 ou 1) ; rend l'id, ou −1.
func envoyer_feux(navire: String, valeurs: Dictionary) -> int:
	if not session_etablie() or navire.is_empty() or valeurs.is_empty():
		return -1
	return _envoyer_avec_id(Protocole.feux(_prochain_id, navire, valeurs))


## 0.15.1 : marques de jour du navire suivi (lettres de haut en bas, "" : aucune) ; rend l'id, ou −1.
func envoyer_marques(navire: String, lettres: String) -> int:
	if not session_etablie() or navire.is_empty() or not Protocole.marques_valides(lettres):
		return -1
	return _envoyer_avec_id(Protocole.marques(_prochain_id, navire, lettres))


## 0.15.2 : acquittement d'une alarme du navire (code « genre:nom ») ; rend l'id, ou −1.
func envoyer_acquittement(navire: String, alarme: String) -> int:
	if not session_etablie() or navire.is_empty() or not Protocole.code_alarme_valide(alarme):
		return -1
	return _envoyer_avec_id(Protocole.acquitter(_prochain_id, navire, alarme))


## 0.15.1 : réglages du pilote automatique (clés de Protocole.CHAMPS_PILOTE) ; rend l'id, ou −1.
func envoyer_pilote(navire: String, reglages: Dictionary) -> int:
	if not session_etablie() or navire.is_empty() or reglages.is_empty():
		return -1
	for cle: String in reglages:
		if not Protocole.CHAMPS_PILOTE.has(cle):
			return -1
	return _envoyer_avec_id(Protocole.pilote(_prochain_id, navire, reglages))


## 0.16.0 : prise de commande du navire par cette fenêtre ; 07/11/2026 : `groupe`, ce qu'elle prend ("" : tout ce qu'elle
## peut tenir) ; rend l'id, ou −1.
func prendre_commande(navire: String, groupe := "") -> int:
	if not session_etablie() or navire.is_empty():
		return -1
	return _envoyer_avec_id(Protocole.commande(_prochain_id, navire, groupe))


## Commande par groupe (07/11/2026) : vrai si cette fenêtre tient tous les safrans du navire conduit (le pilote les demande) ;
## faux tant que rien n'est publié.
func tient_safrans() -> bool:
	if bienvenue == null or bienvenue.fenetre_id.is_empty():
		return false
	var groupes: Dictionary = commande_navire.get("groupes", {})
	var tient := false
	for groupe: String in groupes:
		if groupe != Protocole.GROUPE_BARRE and not groupe.begins_with(Protocole.PREFIXE_GROUPE_SAFRAN):
			continue
		if str(groupes[groupe]) != bienvenue.fenetre_id:
			return false
		tient = true
	return tient


## 0.17.0 : annonce (ou nouvelle annonce : écran changé) de l'écran de cette fenêtre ; rend l'id, ou −1.
func annoncer_ecran(annonce: Dictionary) -> int:
	annonce_ecran = annonce.duplicate()
	if not session_etablie() or annonce.is_empty() or not serveur_a_ecrans():
		return -1
	return _envoyer_avec_id(Protocole.ecran(_prochain_id, str(annonce.get("poste", "")),
			str(annonce.get("appareil", "")), int(annonce.get("ecran", 0)), int(annonce.get("largeur", 0)),
			int(annonce.get("hauteur", 0)), float(annonce.get("largeur_mm", 0.0)), float(annonce.get("hauteur_mm", 0.0)),
			str(annonce.get("application", "")), str(annonce.get("plateforme", "")), bool(annonce.get("libre", false)),
			Vector2i(int(annonce.get("fenetre_largeur", 0)), int(annonce.get("fenetre_hauteur", 0))),
			str(derniere_affectation.get("ident", ""))))   # 27/11/2026 : reconnectée, la fenêtre reprend son écran


## 0.17.0 : vrai si le serveur de la session connaît les écrans de cabine (version 0.17.0 ou plus récente) : un serveur
## antérieur refuserait le message ecran (type inconnu).
func serveur_a_ecrans() -> bool:
	if bienvenue == null:
		return false
	var parties := bienvenue.version.split(".")
	if parties.size() < 2 or not parties[0].is_valid_int() or not parties[1].is_valid_int():
		return false
	return parties[0].to_int() > 0 or parties[1].to_int() >= 17


## 0.17.0, poste instructeur : action du configurateur (Protocole.ACTIONS_CONFIGURATEUR ; champs : cabine, ident,
## mode, nom, nouveau_nom, archive, remplacer, disposition) ; rend l'id, ou −1.
func configurateur(action: String, champs := {}) -> int:
	if not session_etablie() or not Protocole.ACTIONS_CONFIGURATEUR.has(action):
		return -1
	return _envoyer_avec_id(Protocole.configurateur(_prochain_id, action, champs))


## 0.16.0 : interrupteur de l'afficheur d'un instrument du navire (0.31.0 : code d'afficheur, Protocole.AFFICHEURS) ;
## rend l'id, ou −1.
func envoyer_afficheur(navire: String, instrument: String, marche: bool, copie := "") -> int:
	if not session_etablie() or navire.is_empty() or not Protocole.AFFICHEURS.has(instrument):
		return -1
	return _envoyer_avec_id(Protocole.afficheur(_prochain_id, navire, instrument, marche, copie))


## J20 (0.39.0) : réglages de l'émetteur-récepteur du radar du navire (emission : bool ; portee : m, une des échelles ;
## impulsion : s, 0 : selon l'échelle ; emetteur : 0 TX A, 1 TX B ; afc : bool ; accord : 0 à 1 ; null : inchangé ;
## port_video : port UDP de la vidéo de la fenêtre, null : PORT_VIDEO_DEFAUT) ; rend l'id, ou −1.
func envoyer_radar(navire: String, emission: Variant, portee: Variant, impulsion: Variant, emetteur: Variant = null,
		afc: Variant = null, accord: Variant = null, port_video: Variant = null) -> int:
	if not session_etablie() or navire.is_empty() or [emission, portee, impulsion, emetteur, afc, accord].all(
			func(v: Variant) -> bool: return v == null):
		return -1
	return _envoyer_avec_id(Protocole.radar(_prochain_id, navire, emission, portee, impulsion, emetteur, afc, accord,
			port_video))


## 0.16.0 : transpondeur AIS (en_service : bool ou null ; statut de 0 à STATUT_AIS_MAX ou null) ; rend l'id, ou −1.
## 0.20.0 (J11b) : `voyage` : données de voyage du moniteur FA-170 (destination, tirant, eta, personnes ; absentes :
## inchangées), contrôlées par le serveur.
func envoyer_ais(navire: String, en_service: Variant, statut: Variant, voyage := {}) -> int:
	if not session_etablie() or navire.is_empty() or (en_service == null and statut == null and voyage.is_empty()):
		return -1
	if statut != null and (int(statut) < 0 or int(statut) > Protocole.STATUT_AIS_MAX):
		return -1
	return _envoyer_avec_id(Protocole.ais(_prochain_id, navire, en_service, statut, voyage))


## 0.16.0, instructeur : heure d'éclairage (ISO 8601 avec fuseau ; "" : heure de l'exercice), fondu en s ; rend l'id,
## ou −1.
func regler_eclairage(heure: String, transition := Protocole.TRANSITION_ECLAIRAGE_DEFAUT) -> int:
	if not session_etablie() or transition < 0.0:
		return -1
	return _envoyer_avec_id(Protocole.eclairage(_prochain_id, heure, transition))


## J7 : signal sonore (Protocole.ACTIONS_SIGNAL ; motif en s pour ACTION_MOTIF) ; rend l'id, ou −1.
func envoyer_signal(navire: String, action: String, motif := PackedFloat64Array()) -> int:
	if not session_etablie() or navire.is_empty() or not Protocole.ACTIONS_SIGNAL.has(action):
		return -1
	if action == Protocole.ACTION_MOTIF and (motif.is_empty() or motif.size() > Protocole.MOTIF_SIGNAL_MAX):
		return -1
	return _envoyer_avec_id(Protocole.signal_sonore(_prochain_id, navire, action, motif))


## J7 : point de vue de la vue extérieure (poste "" et nombres NAN : inchangés) ; rend l'id, ou −1.
func envoyer_vue(navire: String, poste := "", azimut := NAN, site := NAN, champ := NAN,
		recul := NAN) -> int:
	if not session_etablie() or navire.is_empty():
		return -1
	if poste.is_empty() and is_nan(azimut) and is_nan(site) and is_nan(champ) and is_nan(recul):
		return -1
	return _envoyer_avec_id(Protocole.vue(_prochain_id, navire, poste, azimut, site, champ, recul))


## 0.13.2, instructeur : demande l'arrêt du serveur ; rend l'id, ou −1.
func arreter_serveur() -> int:
	if not session_etablie():
		return -1
	return _envoyer_avec_id(Protocole.arret_serveur(_prochain_id))


## J6a, instructeur : préparation de l'exercice ; rend l'id du message, ou −1.
func envoyer_preparation(contenu: Dictionary) -> int:
	if not session_etablie():
		return -1
	return _envoyer_avec_id(Protocole.preparation(_prochain_id, contenu))


## J6a, instructeur : lancer ou arrêter l'exercice (Protocole.ACTIONS_EXERCICE) ; rend l'id, ou −1.
func commander_exercice(action: String) -> int:
	if not session_etablie() or not Protocole.ACTIONS_EXERCICE.has(action):
		return -1
	return _envoyer_avec_id(Protocole.exercice(_prochain_id, action))


## J6a, instructeur : libère un navire figé ; rend l'id, ou −1.
func liberer(navire: String) -> int:
	if not session_etablie() or navire.is_empty():
		return -1
	return _envoyer_avec_id(Protocole.liberer(_prochain_id, navire))


## 0.15.2, instructeur : déplace un navire (exercice en pause, ou en préparation) au point (n, e) du plan de calcul,
## au cap vrai `cap` (rad), à la vitesse fond `vitesse` (m/s) ; rend l'id, ou −1.
func deplacer(navire: String, n: float, e: float, cap: float, vitesse := 0.0) -> int:
	if not session_etablie() or navire.is_empty():
		return -1
	return _envoyer_avec_id(Protocole.deplacer(_prochain_id, navire, n, e, cap, vitesse))


## 0.18.0 (J10), instructeur : ajoute un PNJ (`action` « ajouter », `navire` : Dictionary {nom, modele, titre, n, e,
## cap, vitesse, livree, route, statut}) ou en retire un (« retirer », `navire` : son nom, String) ; 0.26.0 : change
## sa livrée en place (« livree », `navire` : son nom ; `livree`) ; rend l'id, ou −1.
func envoyer_pnj(action: String, navire: Variant, livree := "") -> int:
	if not session_etablie() or not Protocole.ACTIONS_PNJ.has(action):
		return -1
	if action == Protocole.ACTION_AJOUTER and typeof(navire) != TYPE_DICTIONARY:
		return -1
	if action != Protocole.ACTION_AJOUTER and (typeof(navire) != TYPE_STRING or str(navire).is_empty()):
		return -1
	return _envoyer_avec_id(Protocole.pnj(_prochain_id, action, navire, livree))


## 0.18.0 (J10), instructeur : route d'un PNJ (Dictionary, forme canonique) ou null (sans route) ; rend l'id, ou −1.
func envoyer_route(navire: String, route: Variant) -> int:
	if not session_etablie() or navire.is_empty() or (route != null and typeof(route) != TYPE_DICTIONARY):
		return -1
	return _envoyer_avec_id(Protocole.route(_prochain_id, navire, route))


## J6a, instructeur : charge un scénario de la bibliothèque, ou y enregistre la préparation ; rend l'id, ou −1.
func commander_scenario(action: String, nom: String, titre := "", remplacer := false) -> int:
	if not session_etablie() or nom.is_empty() or not Protocole.ACTIONS_SCENARIO.has(action):
		return -1
	return _envoyer_avec_id(Protocole.scenario(_prochain_id, action, nom, titre, remplacer))


## Règle la simulation : pause (bool) et accélération (]0, ACCELERATION_MAX]), null pour ne pas
## changer ; rend l'id du message, ou −1 s'il n'est pas envoyé.
func regler_simulation(pause: Variant = null, acceleration: Variant = null) -> int:
	if not session_etablie() or (pause == null and acceleration == null):
		return -1
	if pause != null and typeof(pause) != TYPE_BOOL:
		return -1
	if acceleration != null:
		if not Protocole.est_nombre(acceleration):
			return -1
		if float(acceleration) <= 0.0 or float(acceleration) > Protocole.ACCELERATION_MAX:
			return -1
	return _envoyer_avec_id(Protocole.simulation(_prochain_id, pause, acceleration))


## Règle le vent et le courant uniformes de l'exercice (Protocole.Fluide : vitesse en m/s, direction vraie en
## rad ; null pour ne pas changer) ; rend l'id du message, ou −1 s'il n'est pas envoyé (hors session, rien à
## régler, valeur non finie ou vitesse négative). Le serveur borne et rend les valeurs retenues dans l'accusé.
func regler_environnement(vent: Protocole.Fluide, courant: Protocole.Fluide, visibilite := NAN, nuages := NAN,
		pluie := NAN, rafales := NAN) -> int:
	if not session_etablie() or (vent == null and courant == null and is_nan(visibilite) and is_nan(nuages)
			and is_nan(pluie) and is_nan(rafales)):
		return -1
	# 0.15.1 : nuages et pluie (0 à 1 ; NAN : inchangés).
	for fraction: float in [nuages, pluie]:
		if not is_nan(fraction) and (not is_finite(fraction) or fraction < 0.0 or fraction > 1.0):
			return -1
	# 0.22.0 : facteur de rafale (RAFALES_MIN à RAFALES_MAX ; NAN : inchangé).
	if not is_nan(rafales) and (not is_finite(rafales) or rafales < Protocole.RAFALES_MIN
			or rafales > Protocole.RAFALES_MAX):
		return -1
	for fluide: Protocole.Fluide in [vent, courant]:
		if fluide != null and (not is_finite(fluide.vitesse) or not is_finite(fluide.direction) or fluide.vitesse < 0.0):
			return -1
	if not is_nan(visibilite) and (not is_finite(visibilite) or visibilite <= 0.0):
		return -1
	return _envoyer_avec_id(Protocole.environnement(_prochain_id, vent, courant, visibilite, nuages, pluie, rafales))


## Règle la marée du monde (instructeur) : coefficient entier de 20 à 120, port de référence (nom publié dans marees),
## heure UTC de sa PM (h décimales, [0 ; 24[) ; rend l'id du message, ou −1 s'il n'est pas envoyé (hors session ou
## valeur illisible selon le protocole). Le serveur refuse avec un motif (marée fixe, port inconnu).
func regler_maree(coefficient: int, pm: String) -> int:
	if not session_etablie():
		return -1
	var message := Protocole.environnement(_prochain_id, null, null, NAN, NAN, NAN, NAN,
			{"coefficient": coefficient, "pm": pm})
	var lecteur := Protocole.Lecteur.new()
	Protocole.lire_message(Protocole.encoder(message), lecteur)
	if not lecteur.valide():
		_journal("marée non envoyée : " + lecteur.erreur)
		return -1
	return _envoyer_avec_id(message)


## 0.22.0 (J12), instructeur : envoie le jeu complet des zones d'environnement (forme du message zones ; [] : aucune) ;
## rend l'id du message, ou −1 s'il n'est pas envoyé (hors session, plus de ZONES_MAX zones, ou message illisible
## selon le protocole : il est relu avant l'envoi).
func envoyer_zones(liste: Array) -> int:
	if not session_etablie() or liste.size() > Protocole.ZONES_MAX:
		return -1
	var message := Protocole.zones(_prochain_id, liste)
	var lecteur := Protocole.Lecteur.new()
	Protocole.lire_message(Protocole.encoder(message), lecteur)
	if not lecteur.valide():
		_journal("zones non envoyées : " + lecteur.erreur)
		return -1
	return _envoyer_avec_id(message)


## Secondes d'horloge depuis le dernier état accepté ; INF si aucun dans cette session.
func age_dernier_etat() -> float:
	if _dernier_etat_ms < 0:
		return INF
	return (Time.get_ticks_msec() - _dernier_etat_ms) / 1000.0


## Secondes d'horloge depuis le dernier datagramme du serveur écarté comme illisible (état mal formé, par
## exemple un nombre null après un calcul divergent) ; INF si aucun dans cette session.
func age_dernier_etat_illisible() -> float:
	if _dernier_illisible_ms < 0:
		return INF
	return (Time.get_ticks_msec() - _dernier_illisible_ms) / 1000.0


## Secondes avant le prochain essai de connexion (0 si aucun n'est prévu).
func secondes_avant_essai() -> float:
	if etat_connexion != HORS_LIGNE or not _reconnexion:
		return 0.0
	return maxf(0.0, (_echeance_ms - Time.get_ticks_msec()) / 1000.0)


## Octets reçus sur la session TCP (appelé par _process ; public pour les essais) : découpage en
## lignes, puis traitement de chaque message dans l'ordre.
func recevoir_octets_tcp(octets: PackedByteArray) -> void:
	_tampon.ajouter(octets)
	var lignes := _tampon.extraire()
	if not _tampon.erreur.is_empty():
		_defaut(_tampon.erreur)
		_perte("flux TCP illisible")
		return
	for ligne in lignes:
		if etat_connexion != PRESENTATION and etat_connexion != ETABLIE:
			return   # session close par le message précédent (fin, refus, défaut)
		if not ligne.is_empty():
			_traiter_ligne(ligne)


## Datagramme reçu du serveur (appelé par _process ; public pour les essais). 0.16.0 : un datagramme qui commence par
## l'en-tête IEC 61162-450 (« UdPbC » et un octet nul) est du NMEA, lu par mesures_nmea ; sinon c'est un message JSON
## (etat, monde, instruments).
func recevoir_datagramme(octets: PackedByteArray) -> void:
	if est_datagramme_nmea(octets):
		_recevoir_nmea(octets)
		return
	if octets.size() > Protocole.TAILLE_MAX_DATAGRAMME:
		_illisible("datagramme de %d octets (maximum %d)" % [octets.size(), Protocole.TAILLE_MAX_DATAGRAMME])
		return
	var lecteur := Protocole.Lecteur.new()
	var message := Protocole.decoder(octets, lecteur)
	if not lecteur.valide():
		_illisible("datagramme illisible : " + lecteur.erreur)
		return
	match message["type"]:
		Protocole.ETAT:
			_recevoir_partie(Protocole.lire_etat(message, lecteur), lecteur, "état")
		Protocole.MONDE:
			_recevoir_partie(Protocole.lire_monde(message, lecteur), lecteur, "monde")
		Protocole.INSTRUMENTS_FLUX:
			_recevoir_flux(Protocole.lire_instruments(message, lecteur), lecteur, "instruments")
		_:
			return   # type inconnu : ajout compatible d'une version future, ignoré


## 0.16.0 : vrai si le datagramme commence par l'en-tête IEC 61162-450 des phrases (« UdPbC » suivi d'un octet nul).
static func est_datagramme_nmea(octets: PackedByteArray) -> bool:
	var entete := Protocole.ENTETE_NMEA_450.to_ascii_buffer()
	return octets.size() > entete.size() and octets.slice(0, entete.size()) == entete and octets[entete.size()] == 0


## 0.16.0 : datagramme NMEA : phrases lues dans mesures_nmea (sommes de contrôle vérifiées par reseau/nmea.gd).
func _recevoir_nmea(octets: PackedByteArray) -> void:
	if etat_connexion != ETABLIE and etat_connexion != PRESENTATION:
		datagrammes_nmea_ecartes += 1
		return
	if mesures_nmea.recevoir(octets) > 0:
		datagrammes_nmea_lus += 1
	else:
		datagrammes_nmea_ecartes += 1


## 0.18.0 : datagramme etat ou monde lu, peut-être une partie d'un état découpé (Etat.parties > 1) : réuni aux autres
## parties du même (exercice, pas) et publié (_recevoir_flux) en un seul Etat, navires dans l'ordre des parties, quand
## toutes sont là. Une partie d'un pas plus ancien que le dernier état publié du flux, ou que l'état en cours de
## réassemblage, est écartée (déréglée) ; les parties reçues d'un pas dépassé par une partie d'un pas plus récent, ou
## d'un même pas renvoyé avant d'être complet (pause), sont abandonnées (parties_abandonnees). Un datagramme sans
## découpage (parties 1) passe directement, comme avant.
func _recevoir_partie(etat: Protocole.Etat, lecteur: Protocole.Lecteur, nature: String) -> void:
	if not lecteur.valide() or etat.parties <= 1:
		var attente: Dictionary = _parties_en_cours.get(etat.flux, {}) if lecteur.valide() else {}
		if not attente.is_empty() and etat_connexion == ETABLIE \
				and not _plus_ancien(etat.exercice, etat.pas, int(attente["exercice"]), int(attente["pas"])):
			_parties_en_cours.erase(etat.flux)   # état entier d'un pas au moins aussi récent : parties abandonnées
			parties_abandonnees += 1
		_recevoir_flux(etat, lecteur, nature)
		return
	if etat_connexion != ETABLIE:
		return   # partie arrivée avant la fin de la présentation : l'état suivant suffira
	var flux := etat.flux
	var dernier: Array = _derniers_par_flux.get(flux, [-1, -1])
	var en_cours: Dictionary = _parties_en_cours.get(flux, {})
	if _plus_ancien(etat.exercice, etat.pas, int(dernier[0]), int(dernier[1])) or (not en_cours.is_empty()
			and _plus_ancien(etat.exercice, etat.pas, int(en_cours["exercice"]), int(en_cours["pas"]))):
		etats_ecartes += 1
		etats_ecartes_par_flux[flux] = int(etats_ecartes_par_flux.get(flux, 0)) + 1
		return
	if not en_cours.is_empty():
		var recues: Dictionary = en_cours["recues"]
		if int(en_cours["exercice"]) != etat.exercice or int(en_cours["pas"]) != etat.pas 				or int(en_cours["parties"]) != etat.parties or recues.has(etat.partie):
			parties_abandonnees += 1
			en_cours = {}
	if en_cours.is_empty():
		en_cours = {"exercice": etat.exercice, "pas": etat.pas, "parties": etat.parties, "recues": {}}
		_parties_en_cours[flux] = en_cours
	var parties_recues: Dictionary = en_cours["recues"]
	parties_recues[etat.partie] = etat
	if parties_recues.size() < etat.parties:
		return
	_parties_en_cours.erase(flux)
	var complet: Protocole.Etat = parties_recues[0]
	for i in range(1, etat.parties):
		complet.navires.append_array((parties_recues[i] as Protocole.Etat).navires)
	complet.partie = 0
	complet.parties = 1
	etats_reassembles += 1
	_recevoir_flux(complet, lecteur, nature)


## 0.18.0 : vrai si (exercice, pas) précède (exercice_ref, pas_ref).
static func _plus_ancien(exercice: int, pas: int, exercice_ref: int, pas_ref: int) -> bool:
	return exercice < exercice_ref or (exercice == exercice_ref and pas < pas_ref)


## État d'un flux (etat, monde, instruments) lu : écarté s'il est illisible ou déréglé, sinon assemblé (instruments)
## et émis par etat_recu. Son heure devient l'heure de simulation du poste (socle/horloge.gd, § 4.4).
func _recevoir_flux(etat: Protocole.Etat, lecteur: Protocole.Lecteur, nature: String) -> void:
	if not lecteur.valide():
		_illisible("%s mal formé : %s" % [nature, lecteur.erreur])
		return
	if etat_connexion != ETABLIE:
		return   # état arrivé avant la fin de la présentation : le suivant suffira
	var exercice_precedent := dernier_exercice
	if not accepter_etat(etat.exercice, etat.pas, etat.flux):
		etats_ecartes += 1
		etats_ecartes_par_flux[etat.flux] = int(etats_ecartes_par_flux.get(etat.flux, 0)) + 1
		return
	if exercice_precedent >= 0 and etat.exercice != exercice_precedent:
		# Nouvel exercice sur la même session : l'heure repart de 0, mesures et cibles AIS de l'ancien sont oubliées.
		mesures_nmea = Nmea.MesuresNmea.new()
		_regler_cotes_safrans()
	Horloge.heure = etat.heure
	if etat.flux == Protocole.INSTRUMENTS_FLUX:
		for etat_navire in etat.navires:
			assembler_mesures(etat_navire)
	elif etat.flux == Protocole.ETAT and not navire_conduit.is_empty():
		# La vérité ne dit pas quelle fenêtre est aux commandes : celle qui la reçoit (tout-en-un, exclusive ; serveur
		# en mode labo ; serveur antérieur à la 0.16.0, sans poste aux commandes) conduit le navire qu'elle suit, le
		# serveur refusant au besoin les ordres d'une fenêtre spectatrice (erreur).
		var conduit := etat.navire(navire_conduit)
		if conduit != null:
			conduit.aux_commandes = true
	dernier_etat = etat
	etats_recus += 1
	etats_recus_par_flux[etat.flux] = int(etats_recus_par_flux.get(etat.flux, 0)) + 1
	_dernier_etat_ms = Time.get_ticks_msec()
	etat_recu.emit(etat)


## 0.15.2 : vrai si un état (numéro d'exercice, pas) doit être accepté, et dernier exercice et dernier pas mis à jour :
## un exercice plus récent repart de son pas, quel qu'il soit ; dans le même exercice, un pas inférieur au dernier est
## un datagramme déréglé ; un état d'un exercice plus ancien (datagramme en retard sur l'arrêt ou le lancement) aussi.
## 0.16.0 : tenu par flux (`flux` : Protocole.ETAT, MONDE ou INSTRUMENTS_FLUX).
func accepter_etat(exercice: int, pas: int, flux := Protocole.ETAT) -> bool:
	var dernier: Array = _derniers_par_flux.get(flux, [-1, -1])
	if exercice < int(dernier[0]) or (exercice == int(dernier[0]) and pas < int(dernier[1])):
		return false
	_derniers_par_flux[flux] = [exercice, pas]
	dernier_exercice = exercice
	dernier_pas = pas
	return true


## 0.16.0 : EtatNavire du flux instruments complété par les mesures NMEA reçues (dernières valeurs des instruments en
## service, de moins de AGE_MAX_MESURE s de simulation) :
##   mesures : instrument → dictionnaire du contrat des mesures (copie ; « barre » : RSA, toujours émis) ;
##   lat, lon (GPS) et n, e (projetés dans le plan de calcul de la zone, centre de `zone`) ; vitesse_fond (SOG),
##   route_fond (COG) ; cap_vrai, r (gyrocompas) ; cap_grille = cap_vrai − γ (convergence au point GPS, au centre de
##   la zone sans GPS) ; u = u_fond, v_avant et v_arriere = vitesses fond transversales des transducteurs du loch,
##   v = leur moyenne (milieu du navire : transducteurs à ±Lpp/2 dans la bibliothèque), vitesse_surface = norme de la
##   vitesse surface au milieu (loch) ; gite (clinomètre) ; sondes = [avant, arriere] (sondeur, [] sans lui) ;
##   NAN pour toute grandeur sans mesure ; aux_commandes = la fenêtre tient tous les safrans (tient_safrans).
## 0.31.0 : GPS et gyro de la fenêtre (capteur_fenetre, EtatNavire.capteurs) : position, vitesses fond et cap en viennent.
func assembler_mesures(en: Protocole.EtatNavire) -> void:
	var maintenant := Horloge.ms()
	en.aux_commandes = tient_safrans()
	for sorte: String in [Protocole.INSTRUMENT_GPS, Protocole.INSTRUMENT_GYRO]:
		en.capteurs[sorte] = capteur_fenetre(sorte)
	var mesures := {}
	for instrument: String in mesures_nmea.mesures:
		if instrument != MESURE_BARRE and not en.instruments.has(instrument):
			continue   # instrument retiré par l'instructeur : ses phrases ne comptent pas
		if maintenant - int(mesures_nmea.heures.get(instrument, -1000000)) > roundi(AGE_MAX_MESURE * 1000.0):
			continue   # instrument devenu muet
		mesures[instrument] = (mesures_nmea.mesures[instrument] as Dictionary).duplicate(true)
	en.mesures = mesures
	for champ: String in ["n", "e", "lat", "lon", "cap_grille", "cap_vrai", "u", "v", "r", "vitesse_fond", "route_fond",
			"vitesse_surface", "v_avant", "v_arriere", "gite"]:
		en.set(champ, NAN)
	en.sondes = PackedFloat64Array()
	var gps: Dictionary = mesures.get(en.capteur(Protocole.INSTRUMENT_GPS), {})
	if not gps.is_empty():
		en.lat = _mesure(gps, "lat")
		en.lon = _mesure(gps, "lon")
		en.vitesse_fond = _mesure(gps, "sog")
		en.route_fond = _mesure(gps, "cog")
		if is_finite(en.lat) and is_finite(en.lon) and zone != null:
			var ne := zone.plan_depuis_wgs84(en.lat, en.lon)   # 0.28.0 : Lambert Manche si la zone a un plan
			en.n = ne[0]
			en.e = ne[1]
	var gyro: Dictionary = mesures.get(en.capteur(Protocole.INSTRUMENT_GYRO), {})
	if not gyro.is_empty():
		en.cap_vrai = _mesure(gyro, "cap")
		en.r = _mesure(gyro, "rot")
		if is_finite(en.cap_vrai):
			var gamma := 0.0
			if zone != null:
				var au_gps := is_finite(en.lat) and is_finite(en.lon)
				gamma = zone.convergence(en.lat if au_gps else zone.centre_lat, en.lon if au_gps else zone.centre_lon)
			en.cap_grille = fposmod(en.cap_vrai - gamma, TAU)
	var loch: Dictionary = mesures.get(Protocole.INSTRUMENT_LOCH, {})
	if not loch.is_empty():
		en.u = _mesure(loch, "u_fond")
		en.v_avant = _mesure(loch, "v_fond_avant")
		en.v_arriere = _mesure(loch, "v_fond_arriere")
		en.v = (en.v_avant + en.v_arriere) / 2.0
		var v_eau := (_mesure(loch, "v_eau_avant") + _mesure(loch, "v_eau_arriere")) / 2.0
		var u_eau := _mesure(loch, "u_eau")
		en.vitesse_surface = sqrt(u_eau * u_eau + v_eau * v_eau)
	var clinometre: Dictionary = mesures.get(Protocole.INSTRUMENT_CLINOMETRE, {})
	if not clinometre.is_empty():
		en.gite = _mesure(clinometre, "gite")
	var sondeur: Dictionary = mesures.get(Protocole.INSTRUMENT_SONDEUR, {})
	if not sondeur.is_empty():
		en.sondes = PackedFloat64Array([_mesure(sondeur, "avant"), _mesure(sondeur, "arriere")])
	# 0.20.0 (J11b) : messages AIS reçus (VDM des autres navires, VDO du sien), si le transpondeur du navire est en
	# service sur le navire (sinon le moniteur ne reçoit rien) : copiés pour le moniteur FA-170, qui en calcule seul
	# distance, relèvement, CPA et TCPA.
	en.cibles_ais = {}
	en.ais_propre = {}
	if en.instruments.has(Protocole.INSTRUMENT_AIS):
		en.cibles_ais = mesures_nmea.cibles_ais.duplicate(true)
		en.ais_propre = mesures_nmea.ais_propre.duplicate(true)


## Grandeur `cle` d'une mesure, NAN si elle manque ou n'est pas un nombre.
static func _mesure(mesure: Dictionary, cle: String) -> float:
	var valeur: Variant = mesure.get(cle)
	return float(valeur) if typeof(valeur) == TYPE_FLOAT or typeof(valeur) == TYPE_INT else NAN


## 0.31.0 (§ 6.5) : capteur (« gps2 »…) que montre cette fenêtre pour la sorte d'affichage `sorte` (« gps », « gyro ») :
## celui de sa place (affectation.gps, affectation.gyro) quand le serveur la pilote ; 1 sans place (ligne de commande,
## fenêtre libre, que l'identification d'un écran ne fait pas changer).
func capteur_fenetre(sorte: String) -> String:
	var placee := not derniere_affectation.is_empty() and not bool(annonce_ecran.get("libre", false))
	return sorte + str(int(derniere_affectation.get(sorte, 1.0)) if placee else 1)


## 0.16.0 : côté de chaque safran d'un navire dans l'ordre de ses safrans (lecture de la phrase RSA), comme le serveur
## (pytheas/serveur/flux.py, cotes_safrans) : un safran ou aucun, « axe » ; sinon « babord » si y < 0 ou si son nom
## le dit, « tribord » sinon.
static func cotes_safrans(description: Protocole.DescriptionNavire) -> PackedStringArray:
	var cotes := PackedStringArray()
	if description == null or description.safrans.size() <= 1:
		cotes.append("axe")
		return cotes
	for safran in description.safrans:
		cotes.append("babord" if safran.y < 0.0 or safran.nom.contains("babord") else "tribord")
	return cotes


## 0.16.0 : navire conduit par la session ; un changement de navire repart de mesures NMEA neuves.
func _changer_navire_conduit(nom: String) -> void:
	if nom != navire_conduit and not navire_conduit.is_empty():
		mesures_nmea = Nmea.MesuresNmea.new()
	var autre_navire := nom != navire_conduit
	navire_conduit = nom
	if autre_navire:
		# 07/11/2026 : sans message, tout est vacant sur le nouveau navire.
		commande_navire = _commande_en_avance if _commande_en_avance.get("navire") == nom else {}
		_commande_en_avance = {}
		commande_recue.emit()
	_regler_cotes_safrans()


## 0.16.0 : côtés des safrans du navire conduit posés sur le lecteur NMEA (description du message navires).
func _regler_cotes_safrans() -> void:
	var description: Protocole.DescriptionNavire = null
	if navires != null and not navire_conduit.is_empty():
		description = navires.navire(navire_conduit)
	mesures_nmea.cotes_safrans = cotes_safrans(description)


# --- Boucle ------------------------------------------------------------------------------------

func _process(_delta: float) -> void:
	if not _file_livraison.is_empty():   # un fichier par image (empreinte, lecture, livraison) : plus d'arrêt de 7 à 15 s sur manche
		var e: Array = _file_livraison.pop_front()
		_obtenir_fichier(e[0], e[1], e[2])
		while not _file_livraison.is_empty() and _file_livraison[0][2].role == Protocole.ROLE_FICHIER_CARTE_S57:
			e = _file_livraison.pop_front()  # cartes S-57 : lues en tâches de fond, toutes lancées d'un coup
			_obtenir_fichier(e[0], e[1], e[2])
	var maintenant := Time.get_ticks_msec()
	match etat_connexion:
		HORS_LIGNE:
			if _reconnexion and maintenant >= _echeance_ms:
				_tenter_connexion()
		CONNEXION:
			_suivre_connexion(maintenant)
		PRESENTATION, ETABLIE:
			_suivre_session(maintenant)


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_PREDELETE:
		for cle: String in _lectures.keys():
			_attendre_lecture(cle)
		_fermer()


## Nouvel essai de connexion. Un nom d'hôte est résolu en IPv4 seulement : le serveur écoute en IPv4
## (127.0.0.1, ou 0.0.0.0 avec --ecoute) et la première adresse IPv6 rendue par le système ne le
## joindrait pas ; un serveur IPv6 se désigne par son adresse.
func _tenter_connexion() -> void:
	_fermer()
	_debut_essai_ms = Time.get_ticks_msec()
	_echeance_ms = _debut_essai_ms + roundi(DELAI_CONNEXION * 1000.0)
	if adresse.is_empty():
		_perte("adresse du serveur vide")
		return
	var ip := "127.0.0.1" if adresse.to_lower() == "localhost" else adresse
	if ip.is_valid_ip_address():
		_ouvrir_tcp(ip)
		return
	_resolution = IP.resolve_hostname_queue_item(adresse, IP.TYPE_IPV4)
	if _resolution == IP.RESOLVER_INVALID_ID:
		_resolution = -1
		_perte("résolution de « %s » impossible" % adresse)
		return
	_changer_etat(CONNEXION, "recherche de %s…" % adresse)


func _ouvrir_tcp(ip: String) -> void:
	_ip = ip
	_echeance_ms = Time.get_ticks_msec() + roundi(DELAI_CONNEXION * 1000.0)
	_tcp = StreamPeerTCP.new()
	var erreur := _tcp.connect_to_host(_ip, port_tcp)
	if erreur != OK:
		_perte("connexion à %s impossible (erreur %d)" % [_cible(), erreur])
		return
	_changer_etat(CONNEXION, "connexion à %s…" % _cible())


func _suivre_connexion(maintenant: int) -> void:
	if _resolution != -1:
		match IP.get_resolve_item_status(_resolution):
			IP.RESOLVER_STATUS_DONE:
				var ip := IP.get_resolve_item_address(_resolution)
				IP.erase_resolve_item(_resolution)
				_resolution = -1
				_ouvrir_tcp(ip)
			IP.RESOLVER_STATUS_WAITING:
				if maintenant > _echeance_ms:
					_perte("« %s » : pas de réponse du service de noms" % adresse)
			_:
				_perte("nom d'hôte inconnu : %s" % adresse)
		return
	if _tcp == null:
		return
	_tcp.poll()
	match _tcp.get_status():
		StreamPeerTCP.STATUS_CONNECTED:
			_tcp.set_no_delay(true)
			_commencer_presentation()
		StreamPeerTCP.STATUS_CONNECTING:
			if maintenant > _echeance_ms:
				_perte("aucun serveur ne répond à %s" % _cible())
		_:
			_perte("connexion refusée à %s (aucun serveur n'écoute)" % _cible())


## Connexion TCP ouverte : nouvelle session, bonjour envoyé, description du monde attendue.
func _commencer_presentation() -> void:
	_reinitialiser_session()
	_premier_id = _prochain_id
	_echeance_ms = Time.get_ticks_msec() + roundi(DELAI_PRESENTATION * 1000.0)
	_changer_etat(PRESENTATION, "présentation à %s…" % _cible())
	_a_envoyer.append_array(Protocole.encoder_ligne(Protocole.bonjour(version, role, navire_demande, fenetre,
			sans_navire, poste_fenetre, numero_fenetre, vue_liee, champs_voulus)))
	_vider_envoi()


func _suivre_session(maintenant: int) -> void:
	if _tcp == null:
		return
	_tcp.poll()
	# Les octets reçus avant une fermeture sont lus d'abord (le message fin précède la fermeture).
	if _tcp.get_status() == StreamPeerTCP.STATUS_CONNECTED:
		var disponibles := _tcp.get_available_bytes()
		if disponibles > 0:
			_noter_reception()
			var resultat := _tcp.get_partial_data(mini(disponibles, LECTURE_MAX_TCP))
			if int(resultat[0]) != OK:
				_perte("erreur de lecture sur la session TCP")
				return
			recevoir_octets_tcp(resultat[1])
	else:
		_perte("connexion fermée par le serveur")
		return
	if etat_connexion != PRESENTATION and etat_connexion != ETABLIE:
		return
	_vider_envoi()
	if etat_connexion == PRESENTATION and maintenant > _echeance_ms:
		_perte("description du monde incomplète après %d s" % roundi(DELAI_PRESENTATION))
		return
	if bienvenue != null and etat_connexion != HORS_LIGNE:
		_lire_udp()
		if maintenant >= _prochain_abonnement_ms:
			_envoyer_abonnement()
	if etat_connexion == ETABLIE:
		_surveiller_silence(maintenant)


func _noter_reception() -> void:
	_dernier_recu_ms = Time.get_ticks_msec()
	_sonde_ms = 0


## Coupure que le poste n'a pas vue (Wi-Fi perdu, veille) : serveur muet depuis SILENCE_SONDE s, l'annonce de l'écran lui
## est renvoyée ; il répond (un écran en configuration ne reçoit aucun état), ou la connexion morte se déclare.
func _surveiller_silence(maintenant: int) -> void:
	if _sonde_ms > 0:
		if maintenant - _sonde_ms > roundi(DELAI_SONDE * 1000.0):
			_perte("plus rien reçu du serveur")
	elif maintenant - _dernier_recu_ms > roundi(SILENCE_SONDE * 1000.0):
		_sonde_ms = maintenant
		annoncer_ecran(annonce_ecran)


# --- Messages TCP du serveur -----------------------------------------------------------------------

func _traiter_ligne(ligne: PackedByteArray) -> void:
	var lecteur := Protocole.Lecteur.new()
	var message := Protocole.decoder(ligne, lecteur)
	if not lecteur.valide():
		_defaut("message TCP illisible : " + lecteur.erreur)
		return
	var nature: String = message["type"]
	if bienvenue == null and nature != Protocole.BIENVENUE and nature != Protocole.REFUS:
		_defaut("premier message attendu : bienvenue (reçu : %s)" % nature)
		_perte("présentation non conforme")
		return
	match nature:
		Protocole.BIENVENUE:
			_recevoir_bienvenue(message, lecteur)
		Protocole.ZONE:
			var nouvelle_zone := Protocole.lire_zone(message, lecteur)
			if lecteur.valide():
				# 0.19.0 : carte complète déjà lue pour ce paquet : elle remplace aussitôt le message allégé.
				var complete := paquet_zone.complete_connue(nouvelle_zone)
				zone = complete if complete != null else nouvelle_zone
				zone_recue.emit(zone)
				_verifier_session()
				_preparer_paquet(nouvelle_zone)
		Protocole.FICHIER_MORCEAU:
			var morceau := Protocole.lire_morceau(message, lecteur)
			if lecteur.valide():
				_recevoir_morceau(morceau)
		Protocole.NAVIRES:
			var nouveaux_navires := Protocole.lire_navires(message, lecteur)
			if lecteur.valide():
				navires = nouveaux_navires
				_regler_cotes_safrans()
				navires_recus.emit(navires)
				_verifier_session()
		Protocole.SALLE:
			var nouvelle_salle := Protocole.lire_salle(message, lecteur)
			if lecteur.valide():
				salle = nouvelle_salle
				_changer_navire_conduit(salle.navire)
				salle_recue.emit(salle)
		Protocole.ACCUSE:
			var accuse := Protocole.lire_accuse(message, lecteur)
			if lecteur.valide():
				if not accuse.navire.is_empty():
					_changer_navire_conduit(accuse.navire)
				accuse_recu.emit(accuse)
		Protocole.ERREUR:
			var erreur := Protocole.lire_erreur(message, lecteur)
			if lecteur.valide():
				erreurs += 1
				_journal("erreur du serveur (message %d) : %s" % [erreur.id, erreur.message])
				erreur_recue.emit(erreur)
		Protocole.SON:
			var son := Protocole.lire_son(message, lecteur)
			if lecteur.valide():
				son_recu.emit(son)
		Protocole.VUE:
			var vue := Protocole.lire_vue(message, lecteur)
			if lecteur.valide():
				vue_recue.emit(vue)
		Protocole.ETAT_PILOTE:
			var pilote := Protocole.lire_etat_pilote(message, lecteur)
			if lecteur.valide():
				pilote_recu.emit(pilote)
		Protocole.AFFECTATION:
			var affectation := Protocole.lire_affectation(message, lecteur)
			if lecteur.valide():
				derniere_affectation = affectation
				affectation_recue.emit(affectation)
		Protocole.CABINES:
			var etat_cabines := Protocole.lire_cabines(message, lecteur)
			if lecteur.valide():
				cabines = etat_cabines
				cabines_recues.emit(etat_cabines)
		Protocole.ETAT_ACQUITTEMENTS:
			var lu := Protocole.lire_etat_acquittements(message, lecteur)
			if lecteur.valide():
				acquittements_recus.emit(str(lu["navire"]), lu["acquittements"] as Dictionary)
		Protocole.ETAT_COMMANDE:
			var lu_commande := Protocole.lire_etat_commande(message, lecteur)
			if lecteur.valide() and str(lu_commande["navire"]) == navire_conduit:
				commande_navire = lu_commande
				commande_recue.emit()
			elif lecteur.valide():
				_commande_en_avance = lu_commande
		Protocole.CHAMPS:
			var champs_lus := Protocole.lire_champs(message, lecteur)
			if lecteur.valide():
				derniers_champs = champs_lus
				champs_recus.emit(champs_lus)
		Protocole.MAREES:
			var marees_lues := Protocole.lire_marees(message, lecteur)
			if lecteur.valide():
				dernieres_marees = marees_lues
				marees_recues.emit(marees_lues)
		Protocole.EFFORTS:
			var efforts_lus := Protocole.lire_efforts(message, lecteur)
			if lecteur.valide():
				efforts_recus.emit(efforts_lus)
		Protocole.REFUS:
			erreurs += 1
			_perte("refusé par le serveur : " + Protocole.lire_motif(message, lecteur))
			return
		Protocole.FIN:
			var motif := Protocole.lire_motif(message, lecteur)
			fin_recue.emit(motif)
			_perte("serveur arrêté" + ("" if motif.is_empty() else " : " + motif))
			return
		_:
			return   # type inconnu : ajout compatible d'une version future, ignoré
	if not lecteur.valide():
		_defaut("message %s mal formé : %s" % [nature, lecteur.erreur])


func _recevoir_bienvenue(message: Dictionary, lecteur: Protocole.Lecteur) -> void:
	if bienvenue != null:
		lecteur.echouer("bienvenue", "reçu deux fois dans la session")
		return
	var recu := Protocole.lire_bienvenue(message, lecteur)
	if not lecteur.valide():
		_defaut("bienvenue mal formé : " + lecteur.erreur)
		_perte("présentation refusée : " + lecteur.erreur)
		return
	bienvenue = recu
	_changer_navire_conduit(recu.navire_joue)
	if not _ip.is_empty() and not _ouvrir_udp():
		return
	_envoyer_abonnement()
	bienvenue_recue.emit(bienvenue)
	_verifier_session()


# --- Paquet de la zone (0.19.0, J11) ----------------------------------------------------------------

## Fichiers publiés du paquet que ce poste veut (carte complète ; cartes S-57 au poste instructeur) : lus sur ce PC
## s'ils y sont intacts, demandés au serveur sinon ; livrés hors de la lecture du message (call_deferred).
func _preparer_paquet(z: Protocole.Zone) -> void:
	if z.paquet == null:
		return
	if z.paquet.empreinte != _empreinte_secondaires:   # J11c : autre paquet : index et demandes oubliés
		_empreinte_secondaires = z.paquet.empreinte
		_secondaires_attendus.clear()
		paquet_zone.attendus.clear()
		index_paquet.clear()
		index_decor3d = {}
		index_objets3d = {}
	for fichier in z.paquet.fichiers:
		var voulu := fichier.role == Protocole.ROLE_FICHIER_AFFICHAGE \
				or (fichier.role == Protocole.ROLE_FICHIER_CARTE_S57 and cartes_s57_voulues) \
				or ((fichier.role == Protocole.ROLE_FICHIER_DECOR3D or fichier.role == Protocole.ROLE_FICHIER_OBJETS3D) and decor3d_voulu) \
				or (fichier.role == Protocole.ROLE_FICHIER_CARTE_TUILES and carte_tuiles_voulues) 				or (fichier.role in [Protocole.ROLE_FICHIER_MONDE, Protocole.ROLE_FICHIER_TUILES, Protocole.ROLE_FICHIER_BALISAGE,
						Protocole.ROLE_FICHIER_BANQUE, Protocole.ROLE_FICHIER_MER, Protocole.ROLE_FICHIER_PLANS_EAU] and decor3d_voulu)
		if not voulu or paquet_zone.deja_livre(z.paquet, fichier):
			continue
		_file_livraison.append([z.nom, z.paquet.empreinte, fichier])


## Un fichier du paquet : lu sur ce PC s'il y est intact, demandé au serveur sinon (appelé un fichier par image).
func _obtenir_fichier(nom_zone: String, empreinte: String, fichier: Protocole.FichierPaquet) -> void:
	if zone == null or zone.nom != nom_zone or zone.paquet == null or zone.paquet.empreinte != empreinte:
		return
	if paquet_zone.deja_livre(zone.paquet, fichier):
		return
	if fichier.role == Protocole.ROLE_FICHIER_CARTE_S57:
		var cle := empreinte + "|" + fichier.chemin
		if not _lectures.has(cle):
			_lectures[cle] = WorkerThreadPool.add_task(_lire_carte_s57.bind(nom_zone, zone.paquet, fichier,
					_carte_s57_lue.bind(nom_zone, empreinte, fichier)))
		return
	var local := PaquetZone.chemin_local(nom_zone, zone.paquet, fichier)
	if not local.is_empty():
		_livrer_fichier(nom_zone, empreinte, fichier, FileAccess.get_file_as_bytes(local))
		return
	_demander_fichier(fichier)


## Hors du fil d'affichage (statique : le client peut être libéré pendant ce temps) : contrôle et lecture d'une carte S-57
## de ce PC (188 Mo en 44 cartes sur manche).
static func _lire_carte_s57(nom_zone: String, paquet: Protocole.PaquetZone, fichier: Protocole.FichierPaquet, retour: Callable) -> void:
	var local := PaquetZone.chemin_local(nom_zone, paquet, fichier)
	var donnees: Variant = null if local.is_empty() else JSON.parse_string(FileAccess.get_file_as_string(local))
	retour.call_deferred(not local.is_empty(), donnees)


func _carte_s57_lue(presente: bool, donnees: Variant, nom_zone: String, empreinte: String, fichier: Protocole.FichierPaquet) -> void:
	_attendre_lecture(empreinte + "|" + fichier.chemin)
	if zone == null or zone.nom != nom_zone or zone.paquet == null or zone.paquet.empreinte != empreinte \
			or paquet_zone.deja_livre(zone.paquet, fichier):
		return                                     # zone changée entre-temps
	if presente:
		_livrer_carte_s57(fichier, donnees)
	else:
		_demander_fichier(fichier)


func _attendre_lecture(cle: String) -> void:
	if _lectures.has(cle):
		WorkerThreadPool.wait_for_task_completion(_lectures[cle])
		_lectures.erase(cle)


func _livrer_carte_s57(fichier: Protocole.FichierPaquet, donnees: Variant) -> void:
	if typeof(donnees) != TYPE_DICTIONARY:
		_defaut("carte S-57 %s illisible" % fichier.chemin)
		return
	paquet_zone.noter_livre(zone.paquet, fichier)
	_journal("carte S-57 %s lue" % fichier.chemin)
	carte_s57_recue.emit(fichier, donnees as Dictionary)


## Demande au serveur un fichier absent de ce PC, une seule fois à la fois.
func _demander_fichier(fichier: Protocole.FichierPaquet) -> void:
	if fichier.chemin in paquet_zone.attendus.values().map(func(f: Protocole.FichierPaquet) -> String:
			return f.chemin):
		return
	var id := _envoyer_avec_id(Protocole.fichier(_prochain_id, fichier.chemin))
	if id >= 0:
		paquet_zone.attendus[id] = fichier
		_journal("paquet de la zone : %s demandé au serveur (%d octets)" % [fichier.chemin, fichier.taille])


## J18 (ECDIS) : cartes S-57 du paquet voulues dès maintenant ; la zone déjà reçue (rôle choisi après la connexion, à
## l'écran d'accueil) voit ses cartes lues ou demandées tout de suite.
func vouloir_cartes_s57() -> void:
	if cartes_s57_voulues:
		return
	cartes_s57_voulues = true
	if zone != null:
		_preparer_paquet(zone)


func _recevoir_morceau(morceau: Dictionary) -> void:
	var octets := paquet_zone.recevoir(morceau)
	if not paquet_zone.erreur.is_empty():
		_defaut("paquet de la zone : " + paquet_zone.erreur)
		return
	if octets.is_empty() or zone == null or zone.paquet == null:
		return
	for fichier in zone.paquet.fichiers:
		if fichier.chemin == str(morceau["chemin"]) and fichier.sha256 == str(morceau["sha256"]):
			for id: int in paquet_zone.attendus.keys():
				if (paquet_zone.attendus[id] as Protocole.FichierPaquet).chemin == fichier.chemin:
					paquet_zone.attendus.erase(id)
			PaquetZone.enregistrer(zone.nom, fichier, octets)
			_livrer_fichier(zone.nom, zone.paquet.empreinte, fichier, octets)
			return
	var secondaire: Protocole.FichierPaquet = _secondaires_attendus.get(str(morceau["chemin"]))
	if secondaire != null and (secondaire.sha256.is_empty() or secondaire.sha256 == str(morceau["sha256"])):
		_secondaires_attendus.erase(secondaire.chemin)
		for id: int in paquet_zone.attendus.keys():
			if (paquet_zone.attendus[id] as Protocole.FichierPaquet).chemin == secondaire.chemin:
				paquet_zone.attendus.erase(id)
		if PaquetZone.enregistrer(zone.nom, secondaire, octets):
			fichier_paquet_recu.emit(secondaire.chemin, PaquetZone.chemin_cache(zone.nom, secondaire))
		else:
			_defaut("paquet de la zone : %s non écrit dans le cache" % secondaire.chemin)


## 0.21.0 (J11c) : fichier secondaire du paquet (tuile du décor 3D ou de la carte, chemin et empreinte lus dans son
## index) : livré par fichier_paquet_recu, depuis ce PC s'il y est intact, sinon après l'avoir demandé au serveur
## (une seule demande en cours par chemin ; chaque demande reçoit sa réponse, même un fichier déjà livré).
func demander_fichier_paquet(chemin: String, sha256: String, taille: int) -> void:
	if zone == null or zone.paquet == null or chemin.is_empty():
		return
	var connu := false
	for prefixe in Protocole.PREFIXES_SECONDAIRES:
		connu = connu or chemin.begins_with(prefixe)
	if not connu or ".." in chemin.split("/"):
		_defaut("paquet de la zone : fichier %s refusé (hors des tuiles)" % chemin)
		return
	var fichier := Protocole.FichierPaquet.new()
	fichier.chemin = chemin
	fichier.sha256 = sha256
	fichier.taille = taille
	var local := PaquetZone.chemin_local(zone.nom, zone.paquet, fichier)
	# 0.28.0 : l'index des tuiles du monde ne donne ni taille ni SHA-256 : le fichier se lit tel quel dans le dossier du
	# serveur sur ce PC ; sinon le serveur l'envoie avec la taille et le SHA-256 de son paquet (fichier_morceau), vérifiés.
	if sha256.is_empty() and not zone.paquet.chemin.is_empty() and FileAccess.file_exists(zone.paquet.chemin.path_join(chemin)):
		local = zone.paquet.chemin.path_join(chemin)
	if not local.is_empty():
		fichier_paquet_recu.emit.call_deferred(chemin, local)
		return
	if _secondaires_attendus.has(chemin):
		return
	var id := _envoyer_avec_id(Protocole.fichier(_prochain_id, chemin))
	if id >= 0:
		_secondaires_attendus[chemin] = fichier
		paquet_zone.attendus[id] = fichier


func _livrer_fichier(nom_zone: String, empreinte: String, fichier: Protocole.FichierPaquet,
		octets: PackedByteArray) -> void:
	if zone == null or zone.nom != nom_zone or zone.paquet == null or zone.paquet.empreinte != empreinte:
		return                                     # zone changée entre-temps
	if paquet_zone.deja_livre(zone.paquet, fichier):
		return
	var texte := octets.get_string_from_utf8()
	if fichier.role == Protocole.ROLE_FICHIER_AFFICHAGE:
		var lecteur := Protocole.Lecteur.new()
		var complete := Protocole.lire_zone_complete(texte, lecteur)
		if not lecteur.valide() or complete.nom != zone.nom:
			_defaut("carte complète %s illisible : %s" % [fichier.chemin, lecteur.erreur])
			return
		complete.maree = zone.maree
		complete.paquet = zone.paquet
		paquet_zone.noter_livre(zone.paquet, fichier)
		paquet_zone.retenir_complete(complete)
		zone = complete
		_journal("carte complète de la zone %s lue (%s)" % [nom_zone, fichier.chemin])
		zone_recue.emit(zone)
	elif fichier.role == Protocole.ROLE_FICHIER_CARTE_S57:
		_livrer_carte_s57(fichier, JSON.parse_string(texte))
	elif fichier.role in [Protocole.ROLE_FICHIER_DECOR3D, Protocole.ROLE_FICHIER_CARTE_TUILES, Protocole.ROLE_FICHIER_OBJETS3D,
			Protocole.ROLE_FICHIER_MONDE, Protocole.ROLE_FICHIER_TUILES,    # 0.28.0 : monde.json et index des tuiles du monde
			Protocole.ROLE_FICHIER_BALISAGE, Protocole.ROLE_FICHIER_BANQUE, # 0.29.0 : balisage.json et catalogue de la banque,
			Protocole.ROLE_FICHIER_MER, Protocole.ROLE_FICHIER_PLANS_EAU]:  # index de la mer, plans d'eau et portes
		var index: Variant = JSON.parse_string(texte)
		if typeof(index) != TYPE_DICTIONARY:
			_defaut("index %s illisible" % fichier.chemin)
			return
		paquet_zone.noter_livre(zone.paquet, fichier)
		index_paquet[fichier.role] = index
		if fichier.role == Protocole.ROLE_FICHIER_DECOR3D:
			index_decor3d = index as Dictionary
		elif fichier.role == Protocole.ROLE_FICHIER_OBJETS3D:
			index_objets3d = index as Dictionary
		_journal("index %s lu (%s)" % [fichier.role, fichier.chemin])
		index_paquet_recu.emit(fichier.role, index as Dictionary)


## Passe à ETABLIE dès que bienvenue, zone et navires sont reçus.
func _verifier_session() -> void:
	if etat_connexion == PRESENTATION and bienvenue != null and zone != null and navires != null:
		_dernier_motif_journal = ""
		echecs_consecutifs = 0
		dernier_echec = ""
		_journal("session établie avec %s : scénario %s, navire joué %s"
				% [_cible(), bienvenue.scenario_nom, bienvenue.navire_joue])
		_changer_etat(ETABLIE, "connecté à %s" % _cible())
		if not annonce_ecran.is_empty():
			annoncer_ecran(annonce_ecran)          # 0.17.0 : l'écran se signale à chaque session (reconnexion comprise)
		for id: int in paquet_zone.attendus.keys():
			if id < _premier_id:                   # demandé à une session coupée avant son arrivée
				var fichier: Protocole.FichierPaquet = paquet_zone.attendus[id]
				paquet_zone.attendus.erase(id)
				paquet_zone.attendus[_envoyer_avec_id(Protocole.fichier(_prochain_id, fichier.chemin))] = fichier


# --- UDP -------------------------------------------------------------------------------------------

## Socket UDP de la session, liée à la boucle locale si le serveur est local, sinon à toutes les
## interfaces ; destination : port_udp annoncé par bienvenue.
func _ouvrir_udp() -> bool:
	_udp.close()
	_udp = PacketPeerUDP.new()   # jamais de bind sur un objet fermé (file de datagrammes non vidée : plantage de get_packet)
	var liaison := "*"
	if _ip.begins_with("127."):
		liaison = "127.0.0.1"
	elif _ip == "::1":
		liaison = "::1"
	var erreur := _udp.bind(0, liaison)
	if erreur == OK:
		erreur = _udp.set_dest_address(_ip, bienvenue.port_udp)
	if erreur != OK:
		_defaut("socket UDP impossible à ouvrir (erreur %d)" % erreur)
		_perte("états UDP impossibles à recevoir")
		return false
	return true


func _envoyer_abonnement() -> void:
	_prochain_abonnement_ms = Time.get_ticks_msec() + roundi(Protocole.PERIODE_ABONNEMENT * 1000.0)
	if bienvenue == null or not _udp.is_bound():
		return
	_udp.put_packet(Protocole.encoder_datagramme(Protocole.abonnement(bienvenue.session)))


func _lire_udp() -> void:
	var lus := 0
	while _udp.is_bound() and _udp.get_available_packet_count() > 0 and lus < DATAGRAMMES_MAX:
		var paquet := _udp.get_packet()
		lus += 1
		if _udp.get_packet_error() != OK:
			continue
		var source := _udp.get_packet_ip()
		if source != _ip and not source.ends_with(":" + _ip):
			continue   # datagramme étranger au serveur
		_noter_reception()
		recevoir_datagramme(paquet)
		if etat_connexion != ETABLIE and etat_connexion != PRESENTATION:
			return


# --- Envoi, fermeture, journal ---------------------------------------------------------------------

func _envoyer_avec_id(message: Dictionary) -> int:
	var octets := Protocole.encoder_ligne(message)
	if octets.is_empty():
		return -1
	var id := _prochain_id
	_prochain_id += 1
	_a_envoyer.append_array(octets)
	_vider_envoi()
	return id


func _vider_envoi() -> void:
	if _a_envoyer.is_empty() or _tcp == null or _tcp.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		return
	var resultat := _tcp.put_partial_data(_a_envoyer)
	if int(resultat[0]) != OK:
		_perte("erreur d'envoi sur la session TCP")
		return
	_a_envoyer = _a_envoyer.slice(int(resultat[1]))
	if _a_envoyer.size() > ENVOI_MAX_EN_ATTENTE:
		_perte("le serveur ne lit plus ses messages")


## Essai de connexion échoué ou session perdue : fermeture ; si les essais sont actifs, le suivant part
## DELAI_RECONNEXION s après le début du précédent, ou après la perte d'une session établie (le serveur
## rend alors l'écran à la fenêtre revenue, DELAI_REPRISE = 1,5 s : 27/11/2026). Un même motif
## n'est journalisé qu'une fois de suite.
func _perte(motif: String) -> void:
	var depart := _debut_essai_ms
	if etat_connexion == ETABLIE:
		echecs_consecutifs = 0
		depart = Time.get_ticks_msec()
	else:
		echecs_consecutifs += 1
	dernier_echec = motif
	_fermer()
	_echeance_ms = maxi(Time.get_ticks_msec(), depart + roundi(DELAI_RECONNEXION * 1000.0))
	if motif != _dernier_motif_journal:
		_journal(motif + (" ; nouvel essai toutes les %d s" % roundi(DELAI_RECONNEXION) if _reconnexion else ""))
		_dernier_motif_journal = motif
	_changer_etat(HORS_LIGNE, motif)


## Message illisible ou non conforme : compté et journalisé ; la session continue sauf décision contraire.
## Un même défaut qui se répète (un état mal formé arrive 10 fois par seconde) n'est journalisé qu'une
## fois par PERIODE_JOURNAL_DEFAUTS s ; le nombre de répétitions tues est écrit au signalement suivant.
func _defaut(motif: String) -> void:
	erreurs += 1
	var maintenant := Time.get_ticks_msec()
	if motif == _dernier_defaut and maintenant < _prochain_journal_defaut_ms:
		_defauts_tus += 1
		return
	if _defauts_tus > 0:
		_journal("défaut précédent répété %d fois sans être journalisé" % _defauts_tus)
	_journal("message écarté : " + motif)
	_dernier_defaut = motif
	_defauts_tus = 0
	_prochain_journal_defaut_ms = maintenant + roundi(PERIODE_JOURNAL_DEFAUTS * 1000.0)


## Datagramme du serveur écarté : défaut, et heure retenue pour que le poste ne l'attribue pas au réseau.
func _illisible(motif: String) -> void:
	_defaut(motif)
	_dernier_illisible_ms = Time.get_ticks_msec()


func _fermer() -> void:
	if _resolution != -1:
		IP.erase_resolve_item(_resolution)
		_resolution = -1
	if _tcp != null:
		_tcp.disconnect_from_host()
		_tcp = null
	_udp.close()
	_udp = PacketPeerUDP.new()
	_file_livraison.clear()
	_tampon.vider()
	_a_envoyer.clear()
	_reinitialiser_session()


func _reinitialiser_session() -> void:
	bienvenue = null
	zone = null
	navires = null
	salle = null
	navire_conduit = ""
	commande_navire = {}
	_commande_en_avance = {}
	dernier_etat = null
	dernier_pas = -1
	dernier_exercice = -1
	_derniers_par_flux.clear()
	_parties_en_cours.clear()
	_dernier_etat_ms = -1
	_dernier_illisible_ms = -1
	# 0.16.0 : mesures NMEA neuves à chaque session ; hors session, pas d'heure de simulation.
	mesures_nmea = Nmea.MesuresNmea.new()
	Horloge.heure = 0.0
	# 0.22.0 : champs et marées de la session précédente oubliés.
	derniers_champs = {}
	dernieres_marees = {}


func _changer_etat(etat: String, message: String) -> void:
	if etat == etat_connexion and message == message_connexion:
		return
	etat_connexion = etat
	message_connexion = message
	etat_connexion_change.emit(etat, message)


func _cible() -> String:
	return "%s:%d" % [adresse, port_tcp]


func _journal(texte: String) -> void:
	print("PHILEAS " + texte)


## 0.29.0 : règle les portes d'écluse forcées fermées (instructeur) : jeu complet d'id (champs.portes[].id), [] lève tout ;
## rend l'id du message, ou −1 s'il n'est pas envoyé. Le serveur refuse avec un motif un id inconnu.
func regler_portes_forcees(ids: Array) -> int:
	if not session_etablie():
		return -1
	var message := Protocole.environnement(_prochain_id, null, null, NAN, NAN, NAN, NAN, {}, ids)
	var lecteur := Protocole.Lecteur.new()
	Protocole.lire_message(Protocole.encoder(message), lecteur)
	if not lecteur.valide():
		_journal("portes forcées non envoyées : " + lecteur.erreur)
		return -1
	return _envoyer_avec_id(message)
