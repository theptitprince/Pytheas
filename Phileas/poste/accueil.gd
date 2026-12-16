# ETDEL © 2026 — écran d'accueil de Phileas (J6a) : adresse du serveur, puis navire et rôle de la fenêtre
#
# Ouvert par le poste quand Phileas est lancé sans aucune option (double-clic sur Phileas-Vue.exe ou
# Phileas-Instruments.exe). Étape 1 : adresse et port TCP du serveur (défaut 127.0.0.1 et le port du protocole ;
# dernière adresse gardée dans fichier_reglages, sauf
# --sans-reglages), bouton « Se connecter ». Étape 2, session établie : navires attribués à une cabine par l'instructeur
# (salle.cabines, avec le nombre de fenêtres qui les suivent déjà), rôle de la fenêtre (tout-en-un, conning, vue 3D ;
# ECDIS de Phileas ECDIS depuis J18 ; radar de Phileas Radar depuis J20), bouton « Embarquer ». Sans navire attribué, l'écran le dit et attend la salle
# suivante. Rien n'est calculé ici : le poste se connecte (connexion_demandee) et demande le navire (embarquement_demande).
# 0.13.2 : la session de l'écran d'accueil n'occupe aucun navire ; navire et rôle partent ensemble à l'embarquement.
# Rôles : tout-en-un (seule sur son navire) et conning conduisent ; vue 3D, ECDIS et radar affichent. J7 :
# feux, signaux, vue (onglets du conning), et « plusieurs onglets » : cases à cocher, regroupés dans une fenêtre
# (« fe700,feux »).
# Un refus du serveur (fenêtre tout-en-un exclusive) rouvre cet écran avec le motif en clair (afficher_refus).
# J8 : niveau de rendu de la vue 3D (compatibilité, standard, élevé ; socle/rendu.gd), gardé ; un changement de moteur
# de Godot relance Phileas (même écran d'accueil), un changement sans changement de moteur s'applique tout de suite.
# 0.16.0 (J9a) : deux applications (poste/applications.gd) : l'écran ne propose que les rôles de la sienne (Phileas Vue :
# vue 3D, vue + conning, et la tout-en-un, outil d'essai ; Phileas Instruments : conning, onglets et instruments ;
# J18, Phileas ECDIS : l'ECDIS ; sans niveau de rendu hors de Phileas Vue) ; nouveaux rôles vue_conning et
# instruments (gyro et compas, clinomètre, aussi en cases à cocher). Le serveur, le navire et le rôle de l'embarquement
# sont gardés (choix_garde) : Phileas Vue relancé sans option les reprend sans écran d'accueil (ni clavier ni souris).
# 0.17.0 (J9b) : bouton « Écran de cabine » : la fenêtre se signale au serveur comme un écran de la cabine (grand
# numéro) et attend que l'instructeur l'installe au configurateur ; ce choix est gardé (ecran_garde) : l'exécutable
# relancé sans option redevient écran de cabine, sans écran d'accueil. Onglets libres (demande d'ETDEL) : Conduite
# seule, ou n'importe quels onglets cochés (conduite, instruments, appareils, feux, signaux, vue, mouillage,
# amarrage) ; « Conning complet » garde tous les onglets.
class_name Accueil
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const Habillage := preload("res://poste/habillage.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const Rendu := preload("res://socle/rendu.gd")
const Applications := preload("res://poste/applications.gd")

## Adresse et port choisis : le poste ouvre la session.
signal connexion_demandee(adresse: String, port: int)
## Navire et rôle choisis : le poste demande le navire et prend la disposition du rôle.
signal embarquement_demande(navire: String, role: String)
## J8 : niveau de rendu changé sans changer de moteur (standard ↔ élevé) : le poste l'applique à la vue 3D.
signal rendu_change(niveau: String)
## 0.17.0 : « Écran de cabine » choisi : le poste se connecte en écran piloté par le serveur (mode configuration).
signal configuration_demandee(adresse: String, port: int)

## Rôles proposés, dans l'ordre (J18 : ECDIS, application Phileas ECDIS ; J20 : radar, application Phileas Radar) ;
## ROLE_ONGLETS : cases à cocher.
const ROLE_ONGLETS := "onglets"
const ROLES: Array[Array] = [
	[Protocole.FENETRE_VUE3D, "Vue 3D (passerelle) — affichage seul"],
	[Protocole.FENETRE_VUE_CONNING, "Vue 3D et bande d'instruments (un écran) — conduit"],
	[Protocole.FENETRE_CONDUITE, "Conduite (instruments de conduite et commandes) — conduit"],
	[Protocole.FENETRE_CONNING, "Conning complet (tous les onglets) — conduit"],
	[Protocole.APPAREIL_NAVIPILOT, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_NAVIPILOT]],
	[Protocole.APPAREIL_FE700, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_FE700]],
	[Protocole.APPAREIL_GP170, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_GP170]],
	[Protocole.INSTRUMENT_GYRO, "Gyrocompas et compas magnétique"],
	[Protocole.APPAREIL_DS80, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_DS80]],
	[Protocole.INSTRUMENT_CLINOMETRE, "Clinomètre"],
	[Protocole.FENETRE_FEUX, "Feux de navigation"],
	[Protocole.FENETRE_SIGNAUX, "Signaux sonores"],
	[Protocole.FENETRE_VUE, "Vue (pilote la vue 3D du navire)"],
	[ROLE_ONGLETS, "Plusieurs onglets dans cette fenêtre (cocher ci-dessous)"],
	[Protocole.FENETRE_ECDIS, "ECDIS (Phileas ECDIS) — affichage seul"],
	[Protocole.FENETRE_RADAR, "Radar (Phileas Radar) — affichage seul"],
	[Protocole.FENETRE_TOUT_EN_UN, "Tout-en-un — OUTIL D'ESSAI (vérité du serveur) — seule sur son navire"],
]
## Rôles regroupables proposés en cases à cocher (Protocole.FENETRES_ONGLETS).
const ROLES_COCHES: Array[Array] = [[Protocole.FENETRE_CONDUITE, "Conduite"],
		[Protocole.INSTRUMENT_GYRO, "Gyro et compas"],
		[Protocole.INSTRUMENT_CLINOMETRE, "Clino"], [Protocole.FENETRE_FEUX, "Feux"], [Protocole.FENETRE_SIGNAUX, "Signaux"],
		[Protocole.FENETRE_VUE, "Vue"], [Protocole.FENETRE_MOUILLAGE, "Mouillage"],
		[Protocole.FENETRE_AMARRAGE, "Amarrage"], [Protocole.FENETRE_CONNING, "Conning complet"],
		# 0.20.0 (J11b) : appareils à l'image des appareils réels ; côte à côte (pupitre).
		[Protocole.APPAREIL_NAVIPILOT, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_NAVIPILOT]],
		[Protocole.APPAREIL_RD50, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_RD50]],
		[Protocole.APPAREIL_RD33, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_RD33]],
		[Protocole.APPAREIL_FE700, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_FE700]],
		[Protocole.APPAREIL_DS80, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_DS80]],
		[Protocole.APPAREIL_GP170, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_GP170]],
		[Protocole.APPAREIL_FA170, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_FA170]],
		[Protocole.APPAREIL_ZOELLNER, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_ZOELLNER]],
		[Protocole.APPAREIL_INDICATEURS, Applications.LIBELLES_APPAREILS[Protocole.APPAREIL_INDICATEURS]],
		[Protocole.FENETRE_MOSAIQUE, "Côte à côte"]]

static var fichier_reglages := "user://accueil.cfg"

## 0.16.0 : application de la fenêtre (poste/applications.gd), posée par le poste avant l'ajout à l'arbre : seuls ses
## rôles sont proposés.
var application := Applications.COMPLETE

var _adresse: LineEdit
var _port: SpinBox
var _bouton_connexion: Button
var _statut: Label
var _refus: Label                     # 0.13.2 : motif du dernier refus du serveur (en rouge)
var _etape_navire: VBoxContainer
var _liste: ItemList
var _roles: OptionButton
var _cases: Array[CheckBox] = []
var _ligne_cases: HFlowContainer
var _bouton_ecran: Button
var _bouton_embarquer: Button
var _navires: Array[String] = []
var _rendu: OptionButton
var _proposes: Array[Array] = []      # 0.16.0 : rôles de ROLES admis par l'application, dans l'ordre
var _coches: Array[Array] = []        # 0.16.0 : rôles de ROLES_COCHES admis par l'application


func _ready() -> void:
	# Toute la fenêtre : fond assombri qui prend la souris, cadre centré.
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var voile := ColorRect.new()
	voile.color = Color(Habillage.FOND, 0.92)
	voile.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(voile)
	var centre := CenterContainer.new()
	centre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	var cadre := PanelContainer.new()
	cadre.theme_type_variation = &"Panneau"
	cadre.custom_minimum_size = Vector2(620, 0)
	centre.add_child(cadre)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 10)
	cadre.add_child(colonne)
	var titre := Label.new()
	titre.text = "%s — cabine élève" % Applications.NOMS[application]
	titre.add_theme_font_size_override("font_size", 22)
	colonne.add_child(titre)
	var aide := Label.new()
	aide.text = "Serveur de simulation Pytheas (poste de l'instructeur) :"
	aide.add_theme_color_override("font_color", Habillage.TEXTE_ATTENUE)
	colonne.add_child(aide)
	var ligne := HBoxContainer.new()
	colonne.add_child(ligne)
	_adresse = LineEdit.new()
	_adresse.placeholder_text = "adresse du serveur"
	_adresse.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(_adresse)
	_port = SpinBox.new()
	_port.min_value = 1
	_port.max_value = 65535
	_port.step = 1
	_port.prefix = "TCP"
	_port.custom_minimum_size = Vector2(150, 0)
	ligne.add_child(_port)
	_bouton_connexion = Button.new()
	_bouton_connexion.text = "Se connecter"
	_bouton_connexion.pressed.connect(_connecter)
	ligne.add_child(_bouton_connexion)
	# 0.17.0 : écran de la cabine, installé par l'instructeur au configurateur (grand numéro jusqu'à son affectation).
	_bouton_ecran = Button.new()
	_bouton_ecran.name = "EcranDeCabine"
	_bouton_ecran.text = "Écran de cabine"
	_bouton_ecran.pressed.connect(_ecran_de_cabine)
	ligne.add_child(_bouton_ecran)
	_statut = Label.new()
	_statut.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_statut.add_theme_color_override("font_color", Habillage.TEXTE_ATTENUE)
	colonne.add_child(_statut)
	# J8 : niveau de rendu de la vue 3D.
	var ligne_rendu := HBoxContainer.new()
	ligne_rendu.visible = Applications.avec_3d(application)      # 0.16.0 : Phileas Instruments n'a pas de vue 3D
	colonne.add_child(ligne_rendu)
	var titre_rendu := Label.new()
	titre_rendu.text = "Rendu de la vue 3D :"
	ligne_rendu.add_child(titre_rendu)
	_rendu = OptionButton.new()
	_rendu.name = "Rendu"
	_rendu.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for i in Rendu.NIVEAUX.size():
		_rendu.add_item(str(Rendu.LIBELLES[Rendu.NIVEAUX[i]]), i)
	_rendu.select(maxi(Rendu.NIVEAUX.find(Rendu.niveau), 0))
	_rendu.item_selected.connect(func(i: int) -> void: choisir_rendu(Rendu.NIVEAUX[i]))
	ligne_rendu.add_child(_rendu)

	_etape_navire = VBoxContainer.new()
	_etape_navire.add_theme_constant_override("separation", 8)
	_etape_navire.visible = false
	colonne.add_child(_etape_navire)
	var titre_navire := Label.new()
	titre_navire.text = "Navire (attribué à une cabine par l'instructeur) :"
	_etape_navire.add_child(titre_navire)
	_liste = ItemList.new()
	_liste.custom_minimum_size = Vector2(0, 140)
	_liste.item_selected.connect(func(_i: int) -> void: _rafraichir_bouton())
	_etape_navire.add_child(_liste)
	var titre_role := Label.new()
	titre_role.text = "Rôle de cette fenêtre :"
	_etape_navire.add_child(titre_role)
	_roles = OptionButton.new()
	_coches.clear()
	for role_coche: Array in ROLES_COCHES:
		if Applications.role_admis(str(role_coche[0]), application):
			_coches.append(role_coche)
	_proposes.clear()
	for role_propose: Array in ROLES:
		var nom := str(role_propose[0])
		if (nom == ROLE_ONGLETS and _coches.size() > 1) or (nom != ROLE_ONGLETS
				and Applications.role_admis(nom, application)):
			_proposes.append(role_propose)
	for i in _proposes.size():
		_roles.add_item(_proposes[i][1], i)
	_roles.item_selected.connect(func(_i: int) -> void: _rafraichir_bouton())
	_etape_navire.add_child(_roles)
	_ligne_cases = HFlowContainer.new()
	_ligne_cases.add_theme_constant_override("h_separation", 12)
	for role_coche: Array in _coches:
		var case := CheckBox.new()
		case.text = str(role_coche[1])
		case.toggled.connect(func(_coche: bool) -> void: _rafraichir_bouton())
		_ligne_cases.add_child(case)
		_cases.append(case)
	_etape_navire.add_child(_ligne_cases)
	_refus = Label.new()
	_refus.name = "Refus"
	_refus.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_refus.add_theme_color_override("font_color", Habillage.ALERTE)
	_refus.visible = false
	_etape_navire.add_child(_refus)
	_bouton_embarquer = Button.new()
	_bouton_embarquer.text = "Embarquer"
	_bouton_embarquer.pressed.connect(_embarquer)
	_etape_navire.add_child(_bouton_embarquer)
	_rafraichir_bouton()


## Ouvre l'écran : dernière adresse gardée, sinon `adresse` et `port` (arguments du poste) ; `imposee` : celle des
## arguments (--accueil avec --serveur, essais).
func ouvrir(adresse: String, port: int, imposee := false) -> void:
	var fichier := ConfigFile.new()
	if not imposee and fichier.load(fichier_reglages) == OK:
		adresse = str(fichier.get_value("serveur", "adresse", adresse))
		port = int(fichier.get_value("serveur", "port_tcp", port))
	_adresse.text = adresse
	_port.value = port
	_etape_navire.visible = false
	visible = true
	_statut.text = "Adresse par défaut : ce PC (127.0.0.1), port %d." % Protocole.PORT_TCP_DEFAUT


## Étape 2 : navires attribués de la salle.
func afficher_salle(salle: Protocole.Salle) -> void:
	_etape_navire.visible = true
	var choisi := ""
	if _liste.get_selected_items().size() > 0:
		choisi = _navires[_liste.get_selected_items()[0]]
	_liste.clear()
	_navires.clear()
	for cabine in salle.cabines:
		var prepare := salle.preparation.navire(cabine.navire)
		var titre := prepare.titre if prepare != null else cabine.navire
		var fenetres := "" if cabine.fenetres == 0 else "  — %d fenêtre(s) déjà" % cabine.fenetres
		_liste.add_item("%s : %s (%s)%s" % [cabine.cabine, cabine.navire, titre, fenetres])
		_navires.append(cabine.navire)
		if cabine.navire == choisi or (choisi.is_empty() and _navires.size() == 1):
			_liste.select(_navires.size() - 1)
	if _navires.is_empty():
		_statut.text = "Connecté. L'instructeur n'a encore attribué aucun navire à une cabine : en attente…"
	else:
		_statut.text = "Connecté. Exercice %s." % ("en cours" if salle.en_cours() else "en préparation")
	_rafraichir_bouton()


## 0.13.2 : refus du serveur (choix du navire et du rôle) : motif en clair, au-dessus du bouton « Embarquer ».
func afficher_refus(motif: String) -> void:
	_refus.text = "Refusé par le serveur : %s." % motif
	if motif.contains("tout-en-un"):
		_refus.text += "\nUne fenêtre tout-en-un est seule sur son navire : choisir un autre rôle ou un autre navire."
	_refus.visible = true


## Texte du refus affiché ("" : aucun).
func texte_refus() -> String:
	return _refus.text if _refus.visible else ""


## État de la connexion (appelé par le poste plusieurs fois par seconde).
func afficher_connexion(etat: String, message: String, echec: String) -> void:
	if etat == ClientPytheas.ETABLIE:
		return
	_etape_navire.visible = false
	if etat == ClientPytheas.HORS_LIGNE and not echec.is_empty():
		_statut.text = "Pas de réponse : %s. Nouvel essai automatique." % echec
	elif etat != ClientPytheas.HORS_LIGNE:
		_statut.text = "Connexion : %s…" % message


## Navire choisi dans la liste ("" : aucun).
func navire_choisi() -> String:
	var choix := _liste.get_selected_items()
	return _navires[choix[0]] if choix.size() > 0 else ""


## Rôle choisi ; « plusieurs onglets » : les rôles cochés, séparés par Protocole.SEPARATEUR_FENETRES ("" : aucun).
func role_choisi() -> String:
	if _proposes.is_empty():
		return ""
	var role := str(_proposes[maxi(_roles.selected, 0)][0])
	if role != ROLE_ONGLETS:
		return role
	var coches := PackedStringArray()
	for i in _cases.size():
		if _cases[i].button_pressed:
			coches.append(str(_coches[i][0]))
	return Protocole.SEPARATEUR_FENETRES.join(coches)


## Choisit un rôle par son nom (essais) ; plusieurs rôles d'onglets : « plusieurs onglets » et les cases cochées.
func choisir_role(nom: String) -> void:
	var roles := Protocole.roles_fenetre(nom)
	var cible := nom if roles.size() <= 1 else ROLE_ONGLETS
	for i in _proposes.size():
		if _proposes[i][0] == cible:
			_roles.select(i)
	for i in _cases.size():
		_cases[i].button_pressed = roles.size() > 1 and roles.has(str(_coches[i][0]))
	_rafraichir_bouton()


## J8 : niveau de rendu choisi : gardé ; relance de Phileas si le moteur de Godot change (vrai : relance partie).
func choisir_rendu(nom: String) -> bool:
	if not Rendu.est_niveau(nom):
		return false
	Rendu.garder(nom)
	var moteur := RenderingServer.get_current_rendering_method()
	if Rendu.methode(nom) != moteur:
		if Rendu.relance_permise(PackedStringArray()) and Rendu.relancer(nom):
			_statut.text = "Phileas redémarre avec le rendu « %s »…" % Rendu.LIBELLES[nom]
			get_tree().quit()
			return true
		_statut.text = "Rendu « %s » : pris en compte au prochain démarrage." % Rendu.LIBELLES[nom]
		return false
	Rendu.niveau = nom
	rendu_change.emit(nom)
	return false


func _connecter() -> void:
	var adresse := _adresse.text.strip_edges()
	if adresse.is_empty():
		_statut.text = "Adresse du serveur vide."
		return
	if ReglagesLocaux.ecriture_permise():
		var fichier := ConfigFile.new()
		fichier.set_value("serveur", "adresse", adresse)
		fichier.set_value("serveur", "port_tcp", int(_port.value))
		fichier.save(fichier_reglages)
	_statut.text = "Connexion à %s:%d…" % [adresse, int(_port.value)]
	connexion_demandee.emit(adresse, int(_port.value))


## 0.17.0 : « Écran de cabine » : adresse gardée avec ce choix, puis connexion en écran piloté par le serveur.
func _ecran_de_cabine() -> void:
	var adresse := _adresse.text.strip_edges()
	if adresse.is_empty():
		_statut.text = "Adresse du serveur vide."
		return
	if application != Applications.COMPLETE:
		garder_choix(adresse, int(_port.value), "", Protocole.FENETRE_ECRAN)
	configuration_demandee.emit(adresse, int(_port.value))


func _embarquer() -> void:
	var navire := navire_choisi()
	if navire.is_empty():
		return
	_refus.visible = false
	if application != Applications.COMPLETE:       # seul un exécutable exporté (Phileas Vue) le reprend
		garder_choix(_adresse.text.strip_edges(), int(_port.value), navire, role_choisi())
	embarquement_demande.emit(navire, role_choisi())


## 0.16.0 : serveur, navire et rôle de l'embarquement, gardés (sauf --sans-reglages) pour la relance de Phileas Vue
## sans option.
static func garder_choix(adresse: String, port: int, navire: String, role: String) -> void:
	if not ReglagesLocaux.ecriture_permise() or adresse.is_empty():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	fichier.set_value("serveur", "adresse", adresse)
	fichier.set_value("serveur", "port_tcp", port)
	fichier.set_value("cabine", "navire", navire)
	fichier.set_value("cabine", "role", role)
	fichier.save(fichier_reglages)


## Adresse et port du serveur saisis à l'accueil {"adresse", "port_tcp"}, communs à toutes les fenêtres du PC (même
## dossier user:// pour Phileas Vue et Phileas Instruments) ; {} si aucune n'a été saisie.
static func adresse_gardee() -> Dictionary:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK or str(fichier.get_value("serveur", "adresse", "")).is_empty():
		return {}
	return {"adresse": str(fichier.get_value("serveur", "adresse", "")),
			"port_tcp": int(fichier.get_value("serveur", "port_tcp", Protocole.PORT_TCP_DEFAUT))}


## 0.17.0 : écran de cabine gardé {"adresse", "port_tcp"} (dernier choix : « Écran de cabine ») ; {} sinon.
static func ecran_garde() -> Dictionary:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK or str(fichier.get_value("cabine", "role", "")) != Protocole.FENETRE_ECRAN:
		return {}
	var adresse := str(fichier.get_value("serveur", "adresse", ""))
	if adresse.is_empty():
		return {}
	return {"adresse": adresse, "port_tcp": int(fichier.get_value("serveur", "port_tcp", Protocole.PORT_TCP_DEFAUT))}


## 0.16.0 : dernier embarquement gardé {"adresse", "port_tcp", "navire", "role"} ; {} s'il n'y en a pas, ou si le rôle
## n'est pas admis par `application_choix`.
static func choix_garde(application_choix: String) -> Dictionary:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK or not fichier.has_section_key("cabine", "role"):
		return {}
	var choix := {"adresse": str(fichier.get_value("serveur", "adresse", "")),
			"port_tcp": int(fichier.get_value("serveur", "port_tcp", Protocole.PORT_TCP_DEFAUT)),
			"navire": str(fichier.get_value("cabine", "navire", "")), "role": str(fichier.get_value("cabine", "role", ""))}
	if str(choix["adresse"]).is_empty() or not Applications.role_admis(str(choix["role"]), application_choix):
		return {}
	return choix


func _rafraichir_bouton() -> void:
	if _ligne_cases != null and _roles != null:
		_ligne_cases.visible = not _proposes.is_empty() \
				and str(_proposes[maxi(_roles.selected, 0)][0]) == ROLE_ONGLETS
	if _bouton_embarquer != null:
		_bouton_embarquer.disabled = navire_choisi().is_empty() or role_choisi().is_empty()
