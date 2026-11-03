# ETDEL © 2026 — conning à onglets (J7) : Conduite, Pilote, Sondeur, instruments, Feux, Signaux, Vue, Mouillage, Amarrage
#
# 0.20.0 (J11b, demande d'ETDEL du 02/11/2026) : appareils à l'image des appareils réels (poste/appareils/
# appareil_<nom>.tscn : FA-170, FE-700, RD-50, DS-80, GP-170, NAVIPILOT 4000, automate de signaux Zöllner, tableau des
# feux NL95), un onglet chacun (rôle de fenêtre Protocole.APPAREILS, regroupable), à côté des instruments OpenBridge qui
# restent ; le conning complet n'en a pas (configurations enregistrées inchangées). Rôle « mosaique » : tous les onglets
# de la fenêtre côte à côte, sans barre d'onglets (pupitre d'appareils sur un écran) ; les alarmes des appareils restent
# signalées par leur voyant et le buzzer. Callables des appareils posées par le poste : envoyer_pilote, envoyer_feux,
# envoyer_signal, envoyer_voyage_ais (en plus de envoyer_afficheur, envoyer_ais et prendre_commande).
#
# 0.16.0 (J9a, « on joue le vrai ») : un onglet par instrument (GPS, Gyro, Compas, Loch, Anémo, Clino, AIS), qui
# instancie phileas/poste/instruments/instrument_<nom>.gd (contrat du chantier des instruments : afficher_navire,
# afficher_etat, Callables envoyer_afficheur et envoyer_ais, interface commune des alarmes) ; rôles de fenêtre
# Protocole.FENETRES_INSTRUMENTS (regroupables : « gps,loch ») ; la tout-en-un (vérité, outil d'essai) n'a pas ces
# onglets. Les Callables du poste (envoyer_afficheur, envoyer_ais, prendre_commande) sont posées ici et transmises aux
# onglets. Prise de commande : bouton lumineux COMMANDE dans la barre des fenêtres qui peuvent conduire (pas la
# tout-en-un, exclusive sur son navire) ; fenêtre spectatrice (etat.aux_commandes faux) : commandes de la Conduite et du
# Pilote affichées mais inactives ; feux, signaux, vue, instruments, afficheurs et AIS restent utilisables.
# 0.15.1 : onglet Pilote auto (pilote automatique calculé par le serveur ; rôle de fenêtre pilote, regroupable) ;
# onglet Feux refait (navire vu de dessus, mât de signalisation, marques de jour).
# J7 (0.14.0, demande d'ETDEL du 28/10/2026) : panneau compact, pas forcément plein écran, mélange du pupitre vu du
# haut et des conning des simulateurs professionnels (inspiration seulement). Une barre d'onglets en haut (cibles
# tactiles ; 0.15.1 : thème sombre seulement, décision d'ETDEL), puis l'onglet choisi (gardé dans les réglages
# locaux, user://conning.cfg), dessiné à la main et mis à l'échelle de la place (panneau_dessine.gd).
# Onglets selon les rôles de la fenêtre (Protocole.roles_fenetre) : conning et tout-en-un, tous ; sondeur, feux,
# signaux, vue, le leur ; plusieurs rôles regroupés (« sondeur,feux ») : leurs onglets, dans cet ordre. Le conning ne
# calcule rien : il montre l'état publié par le serveur et envoie les ordres par les fonctions que lui donne le poste
# (commandes.gd et le pupitre pour la conduite ; messages feux, signal et vue du protocole).
# Alarmes (0.15.1, demande d'ETDEL : « s'il y a une alarme quelconque, l'onglet en question clignote et un buzzer
# sonne ») : chaque onglet qui surveille quelque chose expose alarme_active(), alarme_a_acquitter() et
# acquitter_alarmes() (Conduite : alarmes publiées par le serveur ; Sondeur : seuil ; Pilote auto : écart de cap). Tant
# qu'une alarme d'un onglet n'est pas acquittée, son titre clignote dans la barre (normale ou compacte de la
# tout-en-un) et le buzzer sonne (alarme_a_acquitter : le poste en donne le bip à sons.gd) ; acquittée (dans l'onglet)
# et toujours présente, le titre reste éclairé fixe. 0.15.2 (ETDEL : « l'alarme acquittée sur une fenêtre devrait
# l'être sur toutes les fenêtres et stopper le buzzer ») : les onglets partagent le suivi des alarmes du conning
# (`alarmes`, alarmes_partagees.gd) ; l'acquittement part au serveur (message acquitter, `alarmes.envoyer` posé par le
# poste), qui le renvoie à toutes les fenêtres du navire (etat_acquittements, `afficher_acquittements`) : buzzer coupé
# et titre éclairé fixe partout.
# Tout-en-un (`compact`) : son panneau de droite garde l'ancien conning en texte et les commandes (il ne défile pas à
# 1 600 × 900 : les cadrans n'y seraient pas lisibles) ; le conning à onglets n'y met qu'une barre compacte, et
# l'onglet choisi s'ouvre en grand dans `incrustation`, cadre posé sur la carte par le poste (Conduite sans pupitre :
# les commandes restent à droite, et le pupitre par Tab) ; un second appui sur l'onglet ouvert le referme.
# 0.16.0, bande de vue_conning (`bande`, posé par le poste avant configurer ; remarque d'ETDEL : bande illisible à
# 1 600 × 900) : barre d'onglets en une seule rangée (COMMANDE à droite) ; la Conduite y met cadrans et pupitre sur une
# seule rangée, sur toute la largeur ; l'onglet choisi prend sa place.
# 0.17.0 (J9b, Phileas Instruments sur Android : tablette et téléphones, portrait et paysage) : mode tactile
# (`tactile`, socle/android.gd : appareil mobile, ou place plus haute que large ; jamais une fenêtre de PC plus large
# que haute, où rien ne change) : barre d'onglets à cibles de 48 dp défilable au doigt (barre_onglets.gd), onglets
# dessinés qui remplissent la largeur et défilent au doigt, rangés en blocs quand elle est étroite (téléphone en
# portrait ; panneau_dessine.gd), instruments OpenBridge déjà disposés selon la forme de leur place. Aucun texte d'aide
# ajouté, thème sombre inchangé.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Palette := preload("res://poste/conning/palette.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const BarreOnglets := preload("res://poste/conning/barre_onglets.gd")
const OngletConduite := preload("res://poste/conning/onglet_conduite.gd")
const OngletSondeur := preload("res://poste/conning/onglet_sondeur.gd")
const OngletFeux := preload("res://poste/conning/onglet_feux.gd")
const OngletSignaux := preload("res://poste/conning/onglet_signaux.gd")
const OngletVue := preload("res://poste/conning/onglet_vue.gd")
const OngletPilote := preload("res://poste/conning/onglet_pilote.gd")
const OngletAVenir := preload("res://poste/conning/onglet_a_venir.gd")
const Pupitre := preload("res://poste/pupitre.gd")
const Commandes := preload("res://poste/commandes.gd")
const Sons := preload("res://poste/conning/sons.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
const Android := preload("res://socle/android.gd")

const CONDUITE := "conduite"
const SONDEUR := "sondeur"
const FEUX := "feux"
const SIGNAUX := "signaux"
const VUE := "vue"
const PILOTE := "pilote"
const MOUILLAGE := "mouillage"
const AMARRAGE := "amarrage"
## 0.16.0 : onglets des instruments (même nom que l'instrument et que le rôle de fenêtre, Protocole.INSTRUMENTS).
const GPS := "gps"
const GYRO := "gyro"
const MAGNETIQUE := "magnetique"
const LOCH := "loch"
const ANEMOMETRE := "anemometre"
const CLINOMETRE := "clinometre"
const AIS := "ais"
const INSTRUMENTS: Array[String] = [GPS, GYRO, MAGNETIQUE, LOCH, ANEMOMETRE, CLINOMETRE, AIS]
## 0.20.0 (J11b) : appareils réels (même nom que le rôle de fenêtre, Protocole.APPAREILS) ; scène de chacun.
const CHEMIN_APPAREIL := "res://poste/appareils/appareil_%s.tscn"
const TITRES_APPAREILS := {"fa170": "FA-170", "fe700": "FE-700", "rd50": "RD-50", "ds80": "DS-80", "gp170": "GP-170",
		"navipilot": "NAVIPILOT", "zoellner": "Signaux auto", "nl95": "Tableau feux",
		"rd33": "RD-33"}
## Script d'un instrument (chantier des instruments OpenBridge), chargé à la configuration.
const CHEMIN_INSTRUMENT := "res://poste/instruments/instrument_%s.gd"
const TITRES := {CONDUITE: "Conduite", SONDEUR: "Sondeur", FEUX: "Feux", SIGNAUX: "Signaux", VUE: "Vue",
		PILOTE: "Pilote", MOUILLAGE: "Mouillage", AMARRAGE: "Amarrage", GPS: "GPS", GYRO: "Gyro",
		MAGNETIQUE: "Compas", LOCH: "Loch", ANEMOMETRE: "Anémo", CLINOMETRE: "Clino", AIS: "AIS"}
## Fenêtre conning : tous les onglets, dans cet ordre (conduite, instruments, puis le reste).
const TOUS: Array[String] = [CONDUITE, PILOTE, SONDEUR, GPS, GYRO, MAGNETIQUE, LOCH, ANEMOMETRE, CLINOMETRE, AIS, FEUX,
		SIGNAUX, VUE, MOUILLAGE, AMARRAGE]
## Tout-en-un (vérité, outil d'essai ; barre compacte qui ne défile pas) : sans les onglets des instruments.
const TOUT_EN_UN: Array[String] = [CONDUITE, SONDEUR, FEUX, SIGNAUX, VUE, PILOTE, MOUILLAGE, AMARRAGE]
## 0.17.0, mode tactile : hauteur (px logiques) sous laquelle la barre n'a qu'une rangée (téléphone en paysage).
const HAUTEUR_DEUX_RANGEES := 600.0
## Demande de commande non publiée : le bord du bouton clignote au plus ce temps (ms).
const ATTENTE_COMMANDE_MS := 5000

## Fichier des réglages (thème, onglet) ; les essais en prennent un autre.
static var fichier_reglages := "user://conning.cfg"

var palette := Palette.new()
var onglets: Array[String] = []
var choisi := 0
var barre: BarreOnglets
var conduite: OngletConduite = null
var sondeur: OngletSondeur = null
var feux: OngletFeux = null
var signaux: OngletSignaux = null
var vue: OngletVue = null
var pilote: OngletPilote = null
var _panneaux := {}                     # onglet → Control
## 0.15.2 : alarmes des onglets et leur acquittement, tenu par le serveur (partagé par les onglets).
var alarmes := AlarmesPartagees.new()
var _navire_suivi := ""                 # navire suivi (alarmes oubliées quand il change)
var _contenu: Control
## Tout-en-un : barre compacte dans le panneau, onglets ouverts dans `incrustation` (cadre posé sur la carte).
var compact := false
var incrustation: Control = null
## 0.16.0 : bande d'instruments de vue_conning (barre en rangée, Conduite en une rangée avec le pupitre).
var bande := false
## 0.17.0 : mode tactile (posé par _disposer selon socle/android.gd) : barre défilable à cibles de 48 dp, onglets qui
## remplissent la largeur, rangés en blocs si elle est étroite, glisser pour défiler.
var tactile := false
## 0.16.0 : onglets des instruments (nom → Control de instrument_<nom>.gd).
var instruments := {}
## 0.20.0 : appareils réels (nom → Control de appareil_<nom>.tscn) ; mosaïque (onglets côte à côte, sans barre).
var appareils := {}
var mosaique := false
## 0.16.0 : vrai si la fenêtre peut prendre la commande du navire (FENETRES_CONDUITE, sauf la tout-en-un exclusive).
var peut_prendre_commande := false
## 0.16.0 : vrai si cette fenêtre peut conduire mais n'est pas aux commandes (spectatrice).
var spectatrice := false
var _commande_demandee_ms := -ATTENTE_COMMANDE_MS
var _etat_navire: Protocole.EtatNavire = null

## 0.16.0, Callables posées par le poste et transmises aux onglets : interrupteur d'un afficheur
## (instrument: String, marche: bool), transpondeur AIS (en_service: bool, statut: int), prise de commande ().
var envoyer_afficheur := Callable():
	set(valeur):
		envoyer_afficheur = valeur
		_transmettre_callables()
var envoyer_ais := Callable():
	set(valeur):
		envoyer_ais = valeur
		_transmettre_callables()
var prendre_commande := Callable():
	set(valeur):
		prendre_commande = valeur
		_transmettre_callables()
## 0.20.0 (J11b), Callables des appareils réels posées par le poste : réglages du pilote (reglages: Dictionary) -> int,
## feux (feux: Dictionary) -> int, signal sonore (action: String, motif: PackedFloat64Array) -> int, données de voyage
## AIS (voyage: Dictionary) -> int.
var envoyer_pilote := Callable():
	set(valeur):
		envoyer_pilote = valeur
		_transmettre_callables()
var envoyer_feux := Callable():
	set(valeur):
		envoyer_feux = valeur
		_transmettre_callables()
var envoyer_signal := Callable():
	set(valeur):
		envoyer_signal = valeur
		_transmettre_callables()
var envoyer_voyage_ais := Callable():
	set(valeur):
		envoyer_voyage_ais = valeur
		_transmettre_callables()


## Onglets d'une fenêtre selon ses rôles (« conning », « sondeur,feux »…) : conning (et vue_conning) ont tout, la
## tout-en-un tout sauf les instruments. 0.17.0 (demande d'ETDEL) : chaque onglet est aussi un rôle (conduite,
## mouillage, amarrage compris), regroupables librement (« conduite,pilote ») ; conning reste le conning complet.
static func onglets_des_roles(fenetre: String) -> Array[String]:
	var resultat: Array[String] = []
	for role in Protocole.roles_fenetre(fenetre):
		var ajout: Array[String] = []
		if Protocole.APPAREILS.has(role):                # 0.20.0 (J11b) : appareils réels
			ajout = [role]
		elif role == Protocole.FENETRE_CONNING or role == Protocole.FENETRE_VUE_CONNING:
			ajout = TOUS
		elif role == Protocole.FENETRE_TOUT_EN_UN:
			ajout = TOUT_EN_UN
		elif Protocole.FENETRES_INSTRUMENTS.has(role):
			ajout = [role]
		elif role == Protocole.FENETRE_SONDEUR:
			ajout = [SONDEUR]
		elif role == Protocole.FENETRE_FEUX:
			ajout = [FEUX]
		elif role == Protocole.FENETRE_SIGNAUX:
			ajout = [SIGNAUX]
		elif role == Protocole.FENETRE_VUE:
			ajout = [VUE]
		elif role == Protocole.FENETRE_PILOTE:
			ajout = [PILOTE]
		elif role == Protocole.FENETRE_CONDUITE:      # 0.17.0 : onglets libres (demande d'ETDEL)
			ajout = [CONDUITE]
		elif role == Protocole.FENETRE_MOUILLAGE:
			ajout = [MOUILLAGE]
		elif role == Protocole.FENETRE_AMARRAGE:
			ajout = [AMARRAGE]
		for onglet in ajout:
			if not resultat.has(onglet):
				resultat.append(onglet)
	return resultat


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	barre = BarreOnglets.new()
	barre.name = "Barre"
	add_child(barre)
	barre.onglet_choisi.connect(choisir)
	barre.commande_demandee.connect(demander_commande)
	_contenu = Control.new()
	_contenu.name = "Contenu"
	_contenu.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(_contenu)
	resized.connect(_disposer)


## Onglets de la fenêtre ; `en_tete` : tout-en-un (barre compacte, onglets en incrustation, Conduite sans pupitre) ;
## `pupitre` : celui du poste (déplacé dans l'onglet Conduite), `commandes` : valeurs voulues et envoi des ordres.
func configurer(fenetre: String, en_tete: bool, pupitre: Pupitre, commandes: Commandes, sons: Sons) -> void:
	for panneau: Control in _panneaux.values():
		panneau.queue_free()
	_panneaux.clear()
	conduite = null
	sondeur = null
	feux = null
	signaux = null
	vue = null
	pilote = null
	instruments.clear()
	appareils.clear()
	onglets = onglets_des_roles(fenetre)
	mosaique = Protocole.roles_fenetre(fenetre).has(Protocole.FENETRE_MOSAIQUE)
	compact = en_tete and incrustation != null
	peut_prendre_commande = false
	for role in Protocole.roles_fenetre(fenetre):
		if role != Protocole.FENETRE_TOUT_EN_UN and (Protocole.FENETRES_CONDUITE.has(role)
				or role == Protocole.FENETRE_VUE_CONNING):
			peut_prendre_commande = true
	barre.commande_visible = peut_prendre_commande
	spectatrice = false
	if commandes != null and onglets.has(CONDUITE):
		# 0.15.1 : couplage des safrans gardé par fenêtre (conning, tout-en-un), couplés par défaut.
		commandes.charger_couplage("couples_" + fenetre.replace(",", "_"))
	barre.compacte = compact
	barre.rangee = bande and not compact
	for onglet in onglets:
		var panneau: Control
		match onglet:
			CONDUITE:
				conduite = OngletConduite.new()
				conduite.commandes = commandes
				conduite.en_bande = bande and not compact
				conduite.taille_min = OngletConduite.TAILLE_MIN_BANDE if conduite.en_bande else 0
				if not compact and pupitre != null:
					conduite.pupitre = pupitre
				panneau = conduite
			SONDEUR:
				sondeur = OngletSondeur.new()
				panneau = sondeur
			FEUX:
				feux = OngletFeux.new()
				panneau = feux
			SIGNAUX:
				signaux = OngletSignaux.new()
				signaux.sons = sons
				panneau = signaux
			VUE:
				vue = OngletVue.new()
				panneau = vue
			PILOTE:
				pilote = OngletPilote.new()
				panneau = pilote
			GPS, GYRO, MAGNETIQUE, LOCH, ANEMOMETRE, CLINOMETRE, AIS:
				panneau = _nouvel_instrument(onglet)
				instruments[onglet] = panneau
			"fa170", "fe700", "rd50", "ds80", "gp170", "navipilot", "zoellner", "nl95", "rd33":
				panneau = _nouvel_appareil(onglet, fenetre)
				appareils[onglet] = panneau
			_:
				var a_venir := OngletAVenir.new()
				a_venir.titre = TITRES[onglet]
				a_venir.jalon = "jalon J14" if onglet == MOUILLAGE else "jalon J15"
				a_venir.detail = ("Ancres, chaîne, guindeau, tenue selon la nature du fond, évitage." if onglet == MOUILLAGE
						else "Amarres, treuils, bollards des quais, efforts sur le navire amarré.")
				panneau = a_venir
		panneau.name = titre(onglet)
		if "alarmes" in panneau and panneau.get("alarmes") is AlarmesPartagees:
			panneau.set("alarmes", alarmes)          # 0.15.2 : suivi des alarmes partagé
		if compact:
			incrustation.add_child(panneau)
		else:
			_contenu.add_child(panneau)
		_panneaux[onglet] = panneau
	barre.titres = PackedStringArray()
	for onglet in onglets:
		barre.titres.append(titre(onglet))
	barre.visible = not mosaique
	_transmettre_callables()
	charger_reglages()
	_appliquer_palette()
	_disposer()


## Onglet d'un instrument : script du chantier des instruments (instrument_<nom>.gd) ; s'il manque ou ne se charge
## pas, un écran noir à sa place (afficheur sans appareil).
func _nouvel_instrument(nom: String) -> Control:
	var chemin := CHEMIN_INSTRUMENT % nom
	var script: Script = load(chemin) as Script if ResourceLoader.exists(chemin) else null
	if script != null and script.can_instantiate():
		var objet: Object = script.new()
		if objet is Control:
			(objet as Control).clip_contents = true
			return objet
		if objet != null and not (objet is RefCounted):
			objet.free()
	var noir := ColorRect.new()
	noir.color = Color.BLACK
	return noir


## Titre d'un onglet (barre d'onglets).
static func titre(onglet: String) -> String:
	return str(TITRES_APPAREILS.get(onglet, TITRES.get(onglet, onglet)))


## 0.20.0 (J11b) : onglet d'un appareil réel (scène appareil_<nom>.tscn) ; s'il manque, un écran noir à sa place.
## Réglages d'affichage gardés par appareil et par fenêtre (rôles de la fenêtre).
func _nouvel_appareil(nom: String, fenetre: String) -> Control:
	var chemin := CHEMIN_APPAREIL % nom
	if ResourceLoader.exists(chemin):
		var scene := load(chemin) as PackedScene
		if scene != null:
			var appareil := scene.instantiate() as Control
			if appareil != null:
				appareil.set("cle_reglages", fenetre.replace(",", "_"))
				return appareil
	var noir := ColorRect.new()
	noir.color = Color.BLACK
	return noir


## Callables du poste transmises aux onglets (afficheurs : sondeur et instruments ; AIS ; commande).
func _transmettre_callables() -> void:
	for appareil: Control in appareils.values():
		for cle: String in ["envoyer_afficheur", "envoyer_ais", "prendre_commande", "envoyer_pilote", "envoyer_feux",
				"envoyer_signal", "envoyer_voyage_ais"]:
			if cle in appareil:
				appareil.set(cle, get(cle))
	if sondeur != null:
		sondeur.envoyer_afficheur = envoyer_afficheur
	for instrument: Control in instruments.values():
		if "envoyer_afficheur" in instrument:
			instrument.set("envoyer_afficheur", envoyer_afficheur)
		if "envoyer_ais" in instrument:
			instrument.set("envoyer_ais", envoyer_ais)


## Bouton COMMANDE : demande la commande du navire pour cette fenêtre (rien si elle l'a déjà).
func demander_commande() -> void:
	if not peut_prendre_commande or (_etat_navire != null and _etat_navire.aux_commandes):
		return
	if prendre_commande.is_valid():
		prendre_commande.call()
		_commande_demandee_ms = Time.get_ticks_msec()


## Vrai si cette fenêtre est aux commandes du navire (état publié).
func aux_commandes() -> bool:
	return _etat_navire != null and _etat_navire.aux_commandes


## Onglet choisi (indice dans `onglets`) ; gardé dans les réglages. Tout-en-un : l'onglet déjà ouvert se referme (−1).
func choisir(indice: int) -> void:
	if onglets.is_empty():
		return
	if compact and indice == choisi:
		indice = -1
	choisi = clampi(indice, -1 if compact else 0, onglets.size() - 1)
	barre.choisi = choisi
	for i in onglets.size():
		(_panneaux[onglets[i]] as Control).visible = i == choisi or mosaique
	if conduite != null and conduite.pupitre != null:
		conduite.pupitre.visible = onglet_choisi() == CONDUITE
	if incrustation != null:
		incrustation.visible = compact and choisi >= 0
	_disposer()
	_enregistrer()


## Onglet par son nom ("" s'il n'existe pas dans cette fenêtre).
func choisir_onglet(onglet: String) -> void:
	var indice := onglets.find(onglet)
	if indice >= 0:
		choisir(indice)


## 0.15.2 (essais, --acquitter-essai) : appui sur le bouton ACQUITTER de l'onglet ouvert, par un clic à son centre comme
## à la souris (bouton dessiné et actif) ; rend l'onglet, "" s'il n'y avait pas de bouton à presser.
func appuyer_acquitter() -> String:
	var onglet := onglet_choisi()
	var panneau: Control = _panneaux.get(onglet)
	if panneau == null or not panneau.has_method("point_cible"):
		return ""
	var point: Vector2 = panneau.call("point_cible", "acquitter_alarmes")
	if is_nan(point.x):
		return ""
	for presse: bool in [true, false]:
		var clic := InputEventMouseButton.new()
		clic.button_index = MOUSE_BUTTON_LEFT
		clic.pressed = presse
		clic.position = point
		panneau.call("_gui_input", clic)
	return onglet


func onglet_choisi() -> String:
	return onglets[choisi] if choisi >= 0 and choisi < onglets.size() else ""


func _appliquer_palette() -> void:
	barre.palette = palette
	if incrustation is ColorRect:
		(incrustation as ColorRect).color = Color(palette.fond, 0.97)
	for panneau: Control in _panneaux.values():
		if "palette" in panneau and panneau.get("palette") is Palette:
			panneau.set("palette", palette)
	if conduite != null and conduite.pupitre != null:
		conduite.pupitre.palette = palette
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), palette.fond)


func _disposer() -> void:
	# 0.17.0 (J9b) : mode tactile (appareil mobile, ou place plus haute que large ; socle/android.gd) de la barre et des
	# onglets d'une fenêtre d'onglets (ni tout-en-un, ni bande de vue_conning).
	tactile = not compact and not bande and Android.tactile(size)
	barre.tactile = tactile
	barre.rangees_max = 1 if size.y < HAUTEUR_DEUX_RANGEES else 2
	for panneau: Control in _panneaux.values():
		if "tactile" in panneau:
			panneau.set("tactile", tactile)
	var haut := 0.0 if mosaique else barre.hauteur(size.x)
	if compact:
		custom_minimum_size.y = haut
	barre.position = Vector2.ZERO
	barre.size = Vector2(size.x, haut)
	var ecart := 2.0 if bande else 4.0          # 0.16.0 : bande au plus serré
	_contenu.position = Vector2(0.0, haut + ecart)
	_contenu.size = Vector2(size.x, maxf(size.y - haut - ecart, 0.0))
	var marge := Vector2(4.0, 4.0) if bande else Vector2(6.0, 6.0)
	if mosaique and not compact:
		_disposer_mosaique(marge)
		return
	for panneau: Control in _panneaux.values():
		if panneau.get_parent() == _contenu:
			panneau.position = Vector2(marge.x, 0.0)
			panneau.size = _contenu.size - Vector2(2.0 * marge.x, marge.y)
		elif incrustation != null:
			panneau.position = Vector2(10.0, 10.0)
			panneau.size = incrustation.size - Vector2(20.0, 20.0)
	if conduite != null:
		conduite.placer_pupitre()


## 0.20.0 (J11b) : mosaïque : les onglets côte à côte dans `_contenu`, en grille (le nombre de colonnes qui donne les
## cases les plus proches du format moyen d'une façade d'appareil, RAPPORT_CASE_MOSAIQUE).
const RAPPORT_CASE_MOSAIQUE := 1.45


func _disposer_mosaique(marge: Vector2) -> void:
	var n := onglets.size()
	if n == 0:
		return
	var place := _contenu.size
	var meilleur := 1
	var meilleure_aire := -1.0
	for colonnes in range(1, n + 1):
		var lignes := ceili(float(n) / colonnes)
		var l := place.x / colonnes
		var h := place.y / lignes
		var aire := minf(l, h * RAPPORT_CASE_MOSAIQUE) * minf(h, l / RAPPORT_CASE_MOSAIQUE)
		if aire > meilleure_aire:
			meilleure_aire = aire
			meilleur = colonnes
	var lignes_retenues := ceili(float(n) / meilleur)
	var case := Vector2(place.x / meilleur, place.y / lignes_retenues)
	for i in n:
		var panneau: Control = _panneaux[onglets[i]]
		@warning_ignore("integer_division")
		panneau.position = Vector2((i % meilleur) * case.x, (i / meilleur) * case.y) + marge * 0.5
		panneau.size = case - marge
		panneau.visible = true


func _process(_delta: float) -> void:
	barre.alarmes = etats_alarmes()
	barre.aux_commandes = aux_commandes()
	barre.commande_en_attente = Time.get_ticks_msec() - _commande_demandee_ms < ATTENTE_COMMANDE_MS
	if not mosaique and not is_equal_approx(barre.size.y, barre.hauteur(size.x)):
		_disposer()
	if incrustation != null and incrustation.visible:
		_disposer()


# --- Alarmes des onglets (0.15.1) ---------------------------------------------------------------------------------

## Onglets de la fenêtre qui exposent l'interface commune des alarmes : {indice dans `onglets` : panneau}.
func _onglets_a_alarmes() -> Dictionary:
	var resultat := {}
	for i in onglets.size():
		var panneau: Control = _panneaux.get(onglets[i])
		if panneau != null and panneau.has_method("alarme_a_acquitter"):
			resultat[i] = panneau
	return resultat


## État d'alarme de chaque onglet : {indice : ALARME_A_ACQUITTER (titre clignotant) ou ALARME_ACQUITTEE (titre éclairé
## fixe)} ; un onglet sans alarme n'y est pas.
func etats_alarmes() -> Dictionary:
	var etats := {}
	var panneaux := _onglets_a_alarmes()
	for i: int in panneaux:
		var panneau: Control = panneaux[i]
		if bool(panneau.call("alarme_a_acquitter")):
			etats[i] = BarreOnglets.ALARME_A_ACQUITTER
		elif bool(panneau.call("alarme_active")):
			etats[i] = BarreOnglets.ALARME_ACQUITTEE
	return etats


## Vrai si une alarme d'un onglet n'est pas acquittée : le buzzer sonne (le poste le donne à sons.gd).
func alarme_a_acquitter() -> bool:
	var panneaux := _onglets_a_alarmes()
	for i: int in panneaux:
		if bool((panneaux[i] as Control).call("alarme_a_acquitter")):
			return true
	return false


# --- Données du poste ---------------------------------------------------------------------------------------------

func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	# 0.15.2 : autre navire, ou autre modèle sous le même nom (ou plus aucun) : alarmes oubliées ; le même navire redécrit
	# (préparation renvoyée) les garde.
	var navire := "%s/%s" % [description.nom, description.modele] if description != null else ""
	if navire != _navire_suivi:
		alarmes.oublier()
		_navire_suivi = navire
	if conduite != null:
		conduite.description = description
	if sondeur != null:
		sondeur.afficher_navire(description)
	if feux != null:
		feux.afficher_navire(description)
	if signaux != null:
		signaux.description = description
	if vue != null:
		vue.description = description
	if pilote != null:
		pilote.afficher_navire(description)
	for instrument: Control in instruments.values():
		if instrument.has_method("afficher_navire"):
			instrument.call("afficher_navire", description)
	for appareil: Control in appareils.values():
		if appareil.has_method("afficher_navire"):
			appareil.call("afficher_navire", description)
	_disposer()


func afficher_etat(etat: Protocole.Etat, etat_navire: Protocole.EtatNavire) -> void:
	if etat != null:
		alarmes.regler_pas(etat.exercice, etat.pas)        # 0.15.2 : avant les relevés des onglets
	_etat_navire = etat_navire
	# 0.16.0 : fenêtre qui peut conduire sans être aux commandes : commandes de la Conduite et du Pilote inactives.
	spectatrice = peut_prendre_commande and etat_navire != null and not etat_navire.aux_commandes
	if etat_navire != null and etat_navire.aux_commandes:
		_commande_demandee_ms = -ATTENTE_COMMANDE_MS
	for instrument: Control in instruments.values():
		if instrument.has_method("afficher_etat"):
			instrument.call("afficher_etat", etat_navire)
	for appareil: Control in appareils.values():
		if "spectatrice" in appareil:
			appareil.set("spectatrice", spectatrice)
		if appareil.has_method("afficher_etat"):
			appareil.call("afficher_etat", etat_navire)
	if conduite != null:
		conduite.spectatrice = spectatrice
		conduite.etat = etat_navire
	if sondeur != null:
		sondeur.afficher_etat(etat_navire, etat.heure if etat != null else 0.0)
	if feux != null:
		feux.afficher_etat(etat_navire, etat.soleil_hauteur if etat != null else NAN)
	if pilote != null:
		pilote.spectatrice = spectatrice
		pilote.afficher_etat(etat_navire)


## 0.15.1 : point de vue relayé par le serveur pour le navire suivi (ordre d'une autre fenêtre, état de la fenêtre de
## vue) : l'arc du regard de l'onglet Vue le suit.
func afficher_vue(relayee: Protocole.Vue) -> void:
	if vue != null:
		vue.afficher_vue(relayee)


## 0.15.2 : alarmes acquittées du navire suivi (etat_acquittements du serveur : code → pas).
func afficher_acquittements(acquittements: Dictionary) -> void:
	alarmes.recevoir(acquittements)


## 0.15.1 : état du pilote automatique du navire suivi (etat_pilote, accusé d'un message pilote).
func afficher_pilote(etat_pilote: Protocole.EtatPilote) -> void:
	if pilote != null:
		pilote.afficher_pilote(etat_pilote)
	for appareil: Control in appareils.values():
		if appareil.has_method("afficher_pilote"):
			appareil.call("afficher_pilote", etat_pilote)


## Activité des organes : session établie, navire suivi, exercice en cours (feux, signaux) ; la vue l'est en
## préparation aussi.
func activer(en_cours: bool, session: bool, _preparation: bool) -> void:
	if feux != null:
		feux.actif = en_cours
	if signaux != null:
		signaux.actif = en_cours
		if not en_cours:
			signaux.relacher_sifflet()
	if vue != null:
		vue.actif = session
	if pilote != null:
		pilote.actif = en_cours
	for appareil: Control in appareils.values():
		if "actif" in appareil:
			appareil.set("actif", en_cours)


# --- Réglages locaux ----------------------------------------------------------------------------------------------

func charger_reglages() -> void:
	var fichier := ConfigFile.new()
	var onglet := ""
	if fichier.load(fichier_reglages) == OK:
		var lu: Variant = fichier.get_value("affichage", "onglet_" + _cle_fenetre(), "")
		onglet = lu if typeof(lu) == TYPE_STRING else ""
	var indice := onglets.find(onglet)
	choisi = -2                             # aucun : le choix qui suit n'est pas une fermeture
	if not onglets.is_empty():
		choisir(-1 if compact else maxi(indice, 0))


func _cle_fenetre() -> String:
	return "_".join(PackedStringArray(onglets))


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise() or onglets.is_empty():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	if fichier.has_section_key("affichage", "theme_clair"):
		fichier.erase_section_key("affichage", "theme_clair")      # 0.15.1 : thème clair retiré
	if choisi >= 0:
		fichier.set_value("affichage", "onglet_" + _cle_fenetre(), onglets[choisi])
	fichier.save(fichier_reglages)
