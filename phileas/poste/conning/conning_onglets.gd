# ETDEL © 2026 — conning à onglets (J7) : Conduite, Sondeur, Feux, Signaux, Vue, Pilote auto, Mouillage et Amarrage
#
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

const CONDUITE := "conduite"
const SONDEUR := "sondeur"
const FEUX := "feux"
const SIGNAUX := "signaux"
const VUE := "vue"
const PILOTE := "pilote"
const MOUILLAGE := "mouillage"
const AMARRAGE := "amarrage"
const TITRES := {CONDUITE: "Conduite", SONDEUR: "Sondeur", FEUX: "Feux", SIGNAUX: "Signaux", VUE: "Vue",
		PILOTE: "Pilote auto", MOUILLAGE: "Mouillage", AMARRAGE: "Amarrage"}
const TOUS: Array[String] = [CONDUITE, SONDEUR, FEUX, SIGNAUX, VUE, PILOTE, MOUILLAGE, AMARRAGE]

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


## Onglets d'une fenêtre selon ses rôles (« conning », « sondeur,feux »…) : tout_en_un et conning ont tout.
static func onglets_des_roles(fenetre: String) -> Array[String]:
	var resultat: Array[String] = []
	for role in Protocole.roles_fenetre(fenetre):
		var ajout: Array[String] = []
		if role == Protocole.FENETRE_CONNING or role == Protocole.FENETRE_TOUT_EN_UN:
			ajout = TOUS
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
	onglets = onglets_des_roles(fenetre)
	compact = en_tete and incrustation != null
	if commandes != null and onglets.has(CONDUITE):
		# 0.15.1 : couplage des safrans gardé par fenêtre (conning, tout-en-un), couplés par défaut.
		commandes.charger_couplage("couples_" + fenetre.replace(",", "_"))
	barre.compacte = compact
	for onglet in onglets:
		var panneau: Control
		match onglet:
			CONDUITE:
				conduite = OngletConduite.new()
				conduite.commandes = commandes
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
			_:
				var a_venir := OngletAVenir.new()
				a_venir.titre = TITRES[onglet]
				a_venir.jalon = "jalon J14" if onglet == MOUILLAGE else "jalon J15"
				a_venir.detail = ("Ancres, chaîne, guindeau, tenue selon la nature du fond, évitage." if onglet == MOUILLAGE
						else "Amarres, treuils, bollards des quais, efforts sur le navire amarré.")
				panneau = a_venir
		panneau.name = TITRES[onglet]
		if "alarmes" in panneau:
			panneau.set("alarmes", alarmes)          # 0.15.2 : suivi des alarmes partagé
		if compact:
			incrustation.add_child(panneau)
		else:
			_contenu.add_child(panneau)
		_panneaux[onglet] = panneau
	barre.titres = PackedStringArray()
	for onglet in onglets:
		barre.titres.append(TITRES[onglet])
	charger_reglages()
	_appliquer_palette()
	_disposer()


## Onglet choisi (indice dans `onglets`) ; gardé dans les réglages. Tout-en-un : l'onglet déjà ouvert se referme (−1).
func choisir(indice: int) -> void:
	if onglets.is_empty():
		return
	if compact and indice == choisi:
		indice = -1
	choisi = clampi(indice, -1 if compact else 0, onglets.size() - 1)
	barre.choisi = choisi
	for i in onglets.size():
		(_panneaux[onglets[i]] as Control).visible = i == choisi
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
		panneau.set("palette", palette)
	if conduite != null and conduite.pupitre != null:
		conduite.pupitre.palette = palette
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), palette.fond)


func _disposer() -> void:
	var haut := barre.hauteur()
	if compact:
		custom_minimum_size.y = haut
	barre.position = Vector2.ZERO
	barre.size = Vector2(size.x, haut)
	_contenu.position = Vector2(0.0, haut + 4.0)
	_contenu.size = Vector2(size.x, maxf(size.y - haut - 4.0, 0.0))
	for panneau: Control in _panneaux.values():
		if panneau.get_parent() == _contenu:
			panneau.position = Vector2(6.0, 0.0)
			panneau.size = _contenu.size - Vector2(12.0, 6.0)
		elif incrustation != null:
			panneau.position = Vector2(10.0, 10.0)
			panneau.size = incrustation.size - Vector2(20.0, 20.0)
	if conduite != null:
		conduite.placer_pupitre()


func _process(_delta: float) -> void:
	barre.alarmes = etats_alarmes()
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
	_disposer()


func afficher_etat(etat: Protocole.Etat, etat_navire: Protocole.EtatNavire) -> void:
	if etat != null:
		alarmes.regler_pas(etat.exercice, etat.pas)        # 0.15.2 : avant les relevés des onglets
	if conduite != null:
		conduite.etat = etat_navire
	if sondeur != null:
		sondeur.afficher_etat(etat_navire, etat.heure if etat != null else 0.0)
	if feux != null:
		feux.afficher_etat(etat_navire, etat.soleil_hauteur if etat != null else NAN)
	if pilote != null:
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
