# ETDEL © 2026 — poste instructeur (J12, 0.22.0) : page « Environnement » (champs, zones de l'instructeur, marée)
#
# Page du panneau de droite du poste instructeur, et les incrustations de la carte qui vont avec (couche_champs.gd,
# legende_champs.gd). Vérité, signalée comme telle (règle 4 : elle ne va jamais aux cabines).
#   - Navire choisi : grandeurs locales publiées (champs.navires : courant vers où il porte, vent d'où il vient, rafale,
#     marée au-dessus du ZH de référence, visibilité, masse volumique de l'eau) ; efforts par module (X, Y en kN, N en
#     kN·m, repère navire) quand le serveur les publie (contrôle de la physique), en vecteurs sur le navire et en
#     courbes (efforts_modules.gd).
#   - Zones de l'instructeur (editeur_zones.gd) : liste, nouvelle zone dessinée à la souris sur la carte (un clic par
#     sommet ; clic sur le premier sommet, double-clic ou Entrée : fermeture ; Échap : abandon), sommets de la zone
#     choisie déplacés à la souris, sommet ajouté en tirant le milieu d'un côté, retiré par un clic droit ; réglages
#     de la zone (vent nœuds et degrés d'où il vient, courant nœuds et degrés vers où il porte, visibilité en milles,
#     facteur de rafale, largeur de la bordure en milles), suppression ; « Envoyer les zones » : le jeu complet part
#     au serveur (message zones), en préparation comme pendant l'exercice. Zones montrées : celles de la préparation
#     (salle.preparation.zones) en préparation, celles en vigueur (champs.zones) pendant l'exercice, la copie de
#     travail tant qu'elle n'est pas envoyée.
#   - Marée (ETDEL, 16/12/2026) : deux réglages, le coefficient et l'instant (date et heure UTC) d'une pleine mer au port de
#     référence, avant et pendant l'exercice (message environnement, objet maree) ; la hauteur suit l'heure de l'exercice.
#     Hauteur courante, sens et pleines mers voisines au port de référence ; courbe d'un port au choix (message marees).
#   - Portes d'écluse (champs.portes) : une case par porte (libellé = nom), cochée = forcée fermée ; chaque changement
#     envoie le jeu complet des portes forcées (message environnement, portes_forcees), avant et pendant l'exercice.
#   - Sources des données de marée et de courant (champs.sources, marees.sources) et « Ne pas utiliser pour la
#     navigation ».
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")
const CielCalcul := preload("res://socle/ciel.gd")
const GrilleChamps := preload("res://instructeur/environnement/grille_champs.gd")
const EditeurZones := preload("res://instructeur/environnement/editeur_zones.gd")
const CoucheChamps := preload("res://instructeur/environnement/couche_champs.gd")
const LegendeChamps := preload("res://instructeur/environnement/legende_champs.gd")
const CourbeMaree := preload("res://instructeur/environnement/courbe_maree.gd")
const EffortsModules := preload("res://instructeur/environnement/efforts_modules.gd")

const NOEUD := Unites.METRES_PAR_SECONDE_PAR_NOEUD
const MILLE := Unites.METRES_PAR_MILLE
const TOLERANCE_PX := 9.0               # px : prise d'un sommet ou d'un milieu de côté

var client: Node = null                 # ClientPytheas
var carte: Control = null               # Carte2D
var editeur := EditeurZones.new()
var grille: RefCounted = null           # GrilleChamps du dernier message champs
var couche: CoucheChamps
var legende: LegendeChamps
var courbe: CourbeMaree
var salle: Protocole.Salle = null
var navire := ""                        # navire choisi au poste instructeur
var champs := {}                        # dernier message champs (forme canonique, zones comprises)
var marees := {}
var notifier := Callable()              # notification du poste (texte)

var _id_zones := -1
var _statut_zones := ""
var _glisse := -1                       # sommet tiré de la zone choisie (−1 : aucun)
var _maj := false
var _signature_terres := ""
var _terres: Array = []

var _liste_zones: ItemList
var _bouton_dessin: Button
var _bouton_annuler: Button
var _bouton_supprimer: Button
var _bouton_envoyer: Button
var _texte_zones: Label
var _reglages_zone: GridContainer
var _nom_zone: LineEdit
var _cases := {}                        # vent, courant, visibilite, rafales → CheckBox
var _vent_noeuds: SpinBox
var _vent_degres: SpinBox
var _courant_noeuds: SpinBox
var _courant_degres: SpinBox
var _visibilite: SpinBox
var _rafales: SpinBox
var _bordure: SpinBox
var _titre_navire: Label
var _grandeurs: GridContainer
var _valeurs_navire := {}
var _bouton_efforts: CheckButton
var _efforts: GridContainer
var _vecteurs: EffortsModules.Vecteurs
var _courbes: EffortsModules.Courbes
var _heure := NAN                       # heure de simulation du dernier état (courbes des efforts)
var _efforts_directs := false          # 0.31.0 : message efforts reçu (labo) : les courbes ne suivent que lui
var _ports: OptionButton
var _coefficient: SpinBox               # réglage de la marée du monde (message environnement, objet maree)
var _pm: LineEdit                       # instant de la pleine mer réglée au port de référence (UTC)
var _maree_courante: Label              # hauteur au port de référence, sens, pleines mers voisines
var _bouton_maree: Button
var _texte_maree: Label
var _id_maree := -1
var _boite_portes: VBoxContainer        # une case par porte d'écluse
var _texte_portes: Label
var _signature_portes := ""             # id et noms des portes de la boîte (reconstruite quand elle change)
var _forcees: Array = []                # id des portes forcées (état local, jeu complet envoyé)
var _id_portes := -1                    # message portes_forcees en attente d'accusé
var _statut_maree := ""
var _niveau_avant := NAN                # hauteur au port de référence avant le réglage accusé, d'ici les champs suivants
var _maree_modifiee := false            # saisie en cours : les valeurs publiées ne l'écrasent pas
var _extremes: Label
var _sources: Label


func _ready() -> void:
	add_theme_constant_override("separation", 6)
	_construire()
	_afficher()


# --- Branchements -------------------------------------------------------------------------------------------

## Branche la page sur le client (champs, marées, accusés, erreurs) et la carte (couche, légende, gestes) ; le
## client doit demander les champs au bonjour (champs_voulus).
func brancher(client_pytheas: Node, carte_2d: Control) -> void:
	client = client_pytheas
	carte = carte_2d
	couche = CoucheChamps.new()
	couche.name = "CoucheChamps"
	couche.carte = carte
	couche.editeur = editeur
	carte.call("ajouter_couche", couche)
	# Sous les autres couches du poste (routes des PNJ), juste au-dessus du fond de la carte.
	var fond: Control = carte.get("_fond")
	if fond != null:
		carte.move_child(couche, fond.get_index() + 1)
	carte.connect("vue_changee", couche.queue_redraw)
	_vecteurs = EffortsModules.Vecteurs.new()
	_vecteurs.name = "VecteursEfforts"
	_vecteurs.carte = carte
	carte.call("ajouter_couche", _vecteurs)
	carte.connect("vue_changee", _vecteurs.queue_redraw)
	legende = LegendeChamps.new()
	legende.name = "LegendeChamps"
	carte.add_child(legende)
	legende.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	legende.grow_vertical = Control.GROW_DIRECTION_BEGIN
	# 0.31.0 : à droite des cotes de latitude et au-dessus des cotes de longitude de la carte S-57 (carte_marine.gd,
	# _dessiner_canevas : ligne de base à 52 px du bas, texte de 11 px).
	legende.offset_left = 10.0 + Carte2D.MARGE_COTES_S57
	legende.offset_bottom = -68.0
	legende.couche_choisie.connect(regler_couche)
	client.connect("champs_recus", recevoir_champs)
	client.connect("marees_recues", recevoir_marees)
	client.connect("efforts_recus", recevoir_efforts)
	client.connect("zone_recue", func(zone: Protocole.Zone) -> void:
		editeur.zone = zone
		couche.queue_redraw())
	client.connect("accuse_recu", recevoir_accuse)
	client.connect("erreur_recue", recevoir_erreur)


## Couche des champs montrée (GrilleChamps.COURANT, VENT, MAREE ; "" : aucune).
func regler_couche(nom: String) -> void:
	couche.regler_couche(nom)
	legende.regler_couche(nom)
	legende.regler_curseur(couche.curseur.x, couche.curseur.y)


func choisir_navire(nom: String) -> void:
	navire = nom
	_courbes.historique.clear()
	_afficher_navire()


func actualiser_salle(nouvelle: Protocole.Salle) -> void:
	salle = nouvelle
	if _id_maree < 0 and is_nan(_niveau_avant):
		_statut_maree = ""                          # effet du dernier réglage : d'une autre situation
	if not salle.en_cours() and editeur.reprendre(salle.preparation.zones):
		_afficher_zones()
	courbe.debut_unix = CielCalcul.secondes_unix(salle.preparation.debut)
	courbe.queue_redraw()
	_afficher_marees()


func actualiser_etat(etat: Protocole.Etat) -> void:
	_heure = etat.heure
	if _vecteurs != null:
		_vecteurs.position_plan = Vector2(NAN, NAN)
		for nv in etat.navires:
			if nv.nom == navire:
				_vecteurs.position_plan = Vector2(nv.n, nv.e)
				_vecteurs.cap_grille = nv.cap_grille
		_vecteurs.queue_redraw()
	var heure := etat.heure + etat.eclairage_decalage        # horloge de l'exercice, en s depuis le début
	if courbe.heure != heure:
		courbe.heure = heure
		courbe.queue_redraw()


## Message champs reçu : grille (terres de la zone masquées), couche, légende, zones en vigueur (exercice), grandeurs
## du navire choisi, sources.
func recevoir_champs(nouveaux: Dictionary) -> void:
	champs = nouveaux
	if is_finite(_niveau_avant) and not _reference().is_empty():     # premiers champs d'après le réglage : son effet
		_statut_maree = "Marée réglée : %s m → %s m." % [Unites.nombre(_niveau_avant, 2),
				Unites.nombre(float(_reference()["hauteur"]), 2)]
		_niveau_avant = NAN
	grille = GrilleChamps.new()
	grille.call("lire", champs, _polygones_terres())
	couche.gamma = _convergence()
	couche.regler_grille(grille, champs.get("ports", []), champs.get("portes", []))
	legende.regler_grille(grille, str(champs.get("utc", "")), champs.get("coefficient"))
	legende.regler_curseur(couche.curseur.x, couche.curseur.y)
	if salle != null and salle.en_cours() and editeur.reprendre(champs.get("zones", [])):
		_afficher_zones()
	_afficher_navire()
	_afficher_sources()
	_remplir_reglage_maree()
	_afficher_portes()
	if _vecteurs != null and not _vecteurs.efforts.is_empty() and not _efforts_directs:
		_courbes.ajouter(_heure, _vecteurs.efforts)


## 0.31.0, mode labo : efforts par module publiés toutes les PERIODE_EFFORTS s (courbes en direct, à l'heure de
## simulation du message) ; le tableau suit le message champs.
func recevoir_efforts(message: Dictionary) -> void:
	_efforts_directs = true
	for nv: Dictionary in message.get("navires", []):
		if str(nv["nom"]) == navire and _vecteurs != null and _efforts.visible:
			_vecteurs.efforts = nv["efforts"]
			_vecteurs.queue_redraw()
			_courbes.ajouter(float(message["heure"]), nv["efforts"])


func recevoir_marees(nouvelles: Dictionary) -> void:
	marees = nouvelles
	courbe.marees = marees
	var avant := _ports.get_item_text(_ports.selected) if _ports.selected >= 0 else ""
	_ports.clear()
	for p: Dictionary in marees.get("ports", []):
		_ports.add_item(str(p["nom"]))
		if str(p["nom"]) == avant:
			_ports.select(_ports.item_count - 1)
	if avant.is_empty() and _ports.item_count > 0:
		_ports.select(0)                        # le serveur publie d'abord le port de référence de la marée
	courbe.port = _ports.selected
	_remplir_reglage_maree()
	_afficher_marees()
	_afficher_sources()


## Choisit le port de la courbe par son nom ; rend vrai s'il est publié.
func choisir_port(nom: String) -> bool:
	for k in _ports.item_count:
		if _ports.get_item_text(k) == nom:
			_ports.select(k)
			courbe.port = k
			_afficher_marees()
			return true
	return false


func recevoir_accuse(accuse: Protocole.Accuse) -> void:
	if _id_portes >= 0 and accuse.id == _id_portes:
		_id_portes = -1
		if _texte_portes != null:
			_texte_portes.text = "Portes forcées réglées sur le serveur."
		return
	if _id_maree >= 0 and accuse.id == _id_maree:
		_id_maree = -1
		_maree_modifiee = false
		_statut_maree = "Marée réglée sur le serveur."
		_remplir_reglage_maree()
		_niveau_avant = float(_reference().get("hauteur", NAN))
		return
	if accuse.id != _id_zones or _id_zones < 0:
		return
	_id_zones = -1
	if accuse.zones is Array:
		editeur.reprendre(accuse.zones, true)
	_statut_zones = "Zones en vigueur sur le serveur (rampe de 60 s)."
	print("INSTRUCTEUR zones accusées : %d zone(s)" % editeur.zones.size())
	_afficher_zones()


func recevoir_erreur(erreur: Protocole.ErreurServeur) -> void:
	if _id_portes >= 0 and erreur.id == _id_portes:
		_id_portes = -1
		if _texte_portes != null:
			_texte_portes.text = "Refusé par le serveur : " + erreur.message
		return
	if _id_maree >= 0 and erreur.id == _id_maree:
		_id_maree = -1
		_statut_maree = "Refusé par le serveur : " + erreur.message
		_texte_maree.text = _statut_maree
		return
	if erreur.id != _id_zones or _id_zones < 0:
		return
	_id_zones = -1
	_statut_zones = "Refusé par le serveur : " + erreur.message
	_afficher_zones()


## Envoie le jeu complet des zones (message zones) ; rend l'id du message, ou −1.
func envoyer_zones() -> int:
	if client == null:
		return -1
	var id: int = client.call("envoyer_zones", editeur.message())
	if id >= 0:
		_id_zones = id
		_statut_zones = "Envoi au serveur…"
		print("INSTRUCTEUR zones envoyées (id %d) : %d zone(s)" % [id, editeur.zones.size()])
	else:
		_statut_zones = "Zones non envoyées (hors session ou zone incomplète)."
	_afficher_zones()
	return id


# --- Gestes sur la carte ------------------------------------------------------------------------------------

## Événement de souris sur la carte ; vrai s'il est pris (dessin ou édition d'une zone, choix d'une zone sur la page).
func souris(event: InputEventMouse) -> bool:
	if carte == null:
		return false
	var plan: Vector2 = carte.call("plan_depuis_ecran", event.position)
	if event is InputEventMouseMotion:
		couche.curseur = plan
		legende.regler_curseur(plan.x, plan.y)
		if editeur.dessin_actif or not couche.portes.is_empty():
			couche.queue_redraw()
		if _glisse >= 0:
			if editeur.deplacer_sommet(_glisse, plan.x, plan.y):
				couche.queue_redraw()
				_afficher_zones()
			return true
		return false
	if not (event is InputEventMouseButton):
		return false
	var bouton := event as InputEventMouseButton
	if editeur.dessin_actif:
		if bouton.button_index == MOUSE_BUTTON_LEFT and bouton.pressed:
			if bouton.double_click:
				_fermer_dessin()
			elif editeur.poser_sommet(plan.x, plan.y, TOLERANCE_PX / float(carte.call("echelle_px_par_m"))):
				_apres_fermeture()
			couche.queue_redraw()
			return true
		return bouton.button_index == MOUSE_BUTTON_LEFT
	if bouton.button_index == MOUSE_BUTTON_LEFT and not bouton.pressed and _glisse >= 0:
		_glisse = -1
		return true
	if not is_visible_in_tree():
		return false
	if bouton.button_index == MOUSE_BUTTON_LEFT and bouton.pressed:
		var prise := _prise(event.position)
		if prise.x >= 0:
			if prise.y > 0.5:                      # milieu d'un côté : sommet inséré, puis tiré
				editeur.inserer_sommet(int(prise.x), plan.x, plan.y)
				_glisse = int(prise.x) + 1
			else:
				_glisse = int(prise.x)
			couche.queue_redraw()
			_afficher_zones()
			return true
		editeur.choisie = editeur.zone_au_point(plan.x, plan.y)
		couche.queue_redraw()
		_afficher_zones()
		return true
	if bouton.button_index == MOUSE_BUTTON_RIGHT and bouton.pressed:
		var prise := _prise(event.position)
		if prise.x >= 0 and prise.y < 0.5:
			editeur.retirer_sommet(int(prise.x))
			couche.queue_redraw()
			_afficher_zones()
			return true
	return false


## Sommet (y = 0) ou milieu de côté (y = 1, côté du sommet x au suivant) de la zone choisie sous le point de l'écran ;
## x = −1 : aucun.
func _prise(ecran: Vector2) -> Vector2:
	var sommets := editeur.sommets_plan(editeur.choisie)
	var points := PackedVector2Array()
	for s in sommets:
		points.append(carte.call("ecran_depuis_plan", s.x, s.y))
	for k in points.size():
		if points[k].distance_to(ecran) <= TOLERANCE_PX:
			return Vector2(k, 0)
	for k in points.size():
		if ((points[k] + points[(k + 1) % points.size()]) * 0.5).distance_to(ecran) <= TOLERANCE_PX:
			return Vector2(k, 1)
	return Vector2(-1, 0)


func _unhandled_key_input(event: InputEvent) -> void:
	if not editeur.dessin_actif or not (event is InputEventKey) or not (event as InputEventKey).pressed:
		return
	match (event as InputEventKey).keycode:
		KEY_ESCAPE:
			annuler_dessin()
			get_viewport().set_input_as_handled()
		KEY_ENTER, KEY_KP_ENTER:
			_fermer_dessin()
			get_viewport().set_input_as_handled()


func commencer_dessin() -> void:
	if editeur.dessin_actif:
		_fermer_dessin()
		return
	if editeur.commencer_dessin():
		_statut_zones = ""
	_afficher_zones()


func annuler_dessin() -> void:
	editeur.annuler_dessin()
	couche.queue_redraw()
	_afficher_zones()


func _fermer_dessin() -> void:
	if editeur.fermer_dessin():
		_apres_fermeture()
	couche.queue_redraw()
	_afficher_zones()


func _apres_fermeture() -> void:
	print("INSTRUCTEUR zone « %s » dessinée (%d sommets)" % [editeur.nom_zone(editeur.choisie),
			(editeur.zones[editeur.choisie]["points"] as Array).size()])
	_afficher_zones()


func supprimer_zone() -> void:
	editeur.supprimer_zone(editeur.choisie)
	couche.queue_redraw()
	_afficher_zones()


# --- Construction -------------------------------------------------------------------------------------------

func _construire() -> void:
	# Marée en tête, réglages avant la courbe : visibles sans défiler (ETDEL, 14/12/2026).
	add_child(_titre("MARÉE"))
	var reglage := GridContainer.new()
	reglage.name = "ReglageMaree"
	reglage.columns = 2
	reglage.add_theme_constant_override("h_separation", 6)
	add_child(reglage)
	reglage.add_child(_etiquette("Coefficient", &""))
	_coefficient = _spin(20.0, 120.0, 1.0, "")
	_coefficient.name = "CoefficientMaree"
	_coefficient.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_coefficient.value_changed.connect(func(_v: float) -> void: _saisie_maree())
	_coefficient.get_line_edit().text_changed.connect(func(_t: String) -> void: _saisie_maree())   # dès la frappe
	reglage.add_child(_coefficient)
	reglage.add_child(_etiquette("Pleine mer (UTC)", &""))
	_pm = LineEdit.new()
	_pm.name = "PleineMerMaree"
	_pm.placeholder_text = "2026-06-21 12:00"
	_pm.tooltip_text = "Date et heure d'une pleine mer au port de référence ; la marée revient toutes les 12 h 25"
	_pm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pm.text_changed.connect(func(_t: String) -> void: _saisie_maree())
	_pm.text_submitted.connect(func(_t: String) -> void: appliquer_maree())
	reglage.add_child(_pm)
	_bouton_maree = _bouton("Appliquer", appliquer_maree)
	_bouton_maree.name = "BoutonAppliquerMaree"
	add_child(_bouton_maree)
	_maree_courante = _etiquette("", &"")
	_maree_courante.name = "MareeCourante"
	_maree_courante.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_maree_courante.add_theme_color_override("font_color", Habillage.TEXTE_FORT)
	add_child(_maree_courante)
	_texte_maree = _etiquette("", &"Legende")
	_texte_maree.name = "TexteReglageMaree"
	_texte_maree.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_texte_maree)
	_ports = OptionButton.new()
	_ports.name = "PortsMaree"
	_ports.focus_mode = Control.FOCUS_NONE
	_ports.item_selected.connect(func(rang: int) -> void:
		courbe.port = rang
		_afficher_marees())
	add_child(_ports)
	courbe = CourbeMaree.new()
	courbe.name = "CourbeMaree"
	add_child(courbe)
	_extremes = _etiquette("", &"Legende")
	_extremes.name = "ExtremesMaree"
	_extremes.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_extremes)

	add_child(_titre("NAVIRE CHOISI — VÉRITÉ"))
	_titre_navire = _etiquette("", &"Legende")
	add_child(_titre_navire)
	_grandeurs = GridContainer.new()
	_grandeurs.name = "GrandeursNavire"
	_grandeurs.columns = 2
	add_child(_grandeurs)
	for cle: String in ["courant", "vent", "rafale", "maree", "visibilite", "masse_volumique"]:
		var libelle := {"courant": "Courant", "vent": "Vent", "rafale": "Rafale", "maree": "Marée",
				"visibilite": "Visibilité", "masse_volumique": "Masse volumique"}[cle] as String
		_grandeurs.add_child(_etiquette(libelle, &""))
		var valeur := _etiquette("—", &"")
		valeur.name = "Valeur_" + cle
		valeur.add_theme_color_override("font_color", Habillage.TEXTE_FORT)
		_grandeurs.add_child(valeur)
		_valeurs_navire[cle] = valeur
	_bouton_efforts = CheckButton.new()
	_bouton_efforts.name = "BoutonEfforts"
	_bouton_efforts.text = "Efforts par module"
	_bouton_efforts.focus_mode = Control.FOCUS_NONE
	_bouton_efforts.toggled.connect(func(_actif: bool) -> void: _afficher_navire())
	add_child(_bouton_efforts)
	_efforts = GridContainer.new()
	_efforts.name = "Efforts"
	_efforts.columns = 4
	_efforts.add_theme_constant_override("h_separation", 10)
	add_child(_efforts)
	_courbes = EffortsModules.Courbes.new()
	_courbes.name = "CourbesEfforts"
	add_child(_courbes)

	add_child(_titre("ZONES DE L'INSTRUCTEUR"))
	_liste_zones = ItemList.new()
	_liste_zones.name = "ListeZones"
	_liste_zones.custom_minimum_size = Vector2(0.0, 92.0)
	_liste_zones.focus_mode = Control.FOCUS_NONE
	_liste_zones.item_selected.connect(func(rang: int) -> void:
		editeur.choisie = rang
		couche.queue_redraw()
		_afficher_zones())
	add_child(_liste_zones)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 4)
	add_child(ligne)
	_bouton_dessin = _bouton("Nouvelle zone", commencer_dessin)
	_bouton_dessin.name = "BoutonDessinZone"
	ligne.add_child(_bouton_dessin)
	_bouton_annuler = _bouton("Abandonner", annuler_dessin)
	_bouton_annuler.name = "BoutonAbandonZone"
	ligne.add_child(_bouton_annuler)
	_bouton_supprimer = _bouton("Supprimer", supprimer_zone)
	_bouton_supprimer.name = "BoutonSupprimerZone"
	ligne.add_child(_bouton_supprimer)
	_reglages_zone = GridContainer.new()
	_reglages_zone.name = "ReglagesZone"
	_reglages_zone.columns = 4
	_reglages_zone.add_theme_constant_override("h_separation", 4)
	add_child(_reglages_zone)
	_reglages_zone.add_child(_etiquette("Nom", &""))
	_nom_zone = LineEdit.new()
	_nom_zone.name = "NomZone"
	_nom_zone.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_nom_zone.text_submitted.connect(func(texte: String) -> void: _renommer(texte))
	_nom_zone.focus_exited.connect(func() -> void: _renommer(_nom_zone.text))
	_reglages_zone.add_child(_nom_zone)
	_reglages_zone.add_child(Control.new())
	_reglages_zone.add_child(Control.new())
	_vent_noeuds = _spin(0.0, 95.0, 1.0, "nd")
	_vent_degres = _spin(0.0, 359.0, 1.0, "°")
	_ligne_zone("vent", "Vent du", _vent_noeuds, _vent_degres)
	_courant_noeuds = _spin(0.0, 9.5, 0.1, "nd")
	_courant_degres = _spin(0.0, 359.0, 1.0, "°")
	_ligne_zone("courant", "Courant vers", _courant_noeuds, _courant_degres)
	_visibilite = _spin(0.03, 50.0, 0.01, "M")
	_ligne_zone("visibilite", "Visibilité", _visibilite, null)
	_rafales = _spin(Protocole.RAFALES_MIN, Protocole.RAFALES_MAX, 0.05, "")
	_rafales.prefix = "×"
	_ligne_zone("rafales", "Rafales", _rafales, null)
	_bordure = _spin(0.0, Protocole.BORDURE_ZONE_MAX / MILLE, 0.01, "M")
	_reglages_zone.add_child(_etiquette("", &""))
	_reglages_zone.add_child(_etiquette("Bordure", &""))
	_reglages_zone.add_child(_bordure)
	_reglages_zone.add_child(Control.new())
	_bordure.value_changed.connect(func(valeur: float) -> void: _regler("bordure", valeur * MILLE))
	_bouton_envoyer = _bouton("Envoyer les zones", func() -> void: envoyer_zones())
	_bouton_envoyer.name = "BoutonEnvoyerZones"
	add_child(_bouton_envoyer)
	_texte_zones = _etiquette("", &"Legende")
	_texte_zones.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_texte_zones)

	_boite_portes = VBoxContainer.new()
	_boite_portes.name = "PortesEcluse"
	_boite_portes.visible = false
	add_child(_boite_portes)

	_sources = _etiquette("", &"Legende")
	_sources.name = "SourcesEnvironnement"
	_sources.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sources.custom_minimum_size = Vector2(380.0, 0.0)
	add_child(_sources)


# --- Réglage de la marée ------------------------------------------------------------------------------------

func _saisie_maree() -> void:
	if _maj:
		return
	_maree_modifiee = true
	_bouton_maree.disabled = false


## Port de référence des derniers champs publiés ({nom, hauteur (m au-dessus du ZH), montante}) ; {} sans marée du monde.
func _reference() -> Dictionary:
	var ports: Array = champs.get("ports", [])
	return ports[0] if not ports.is_empty() else {}


## Initialise les champs sur ce que le serveur publie (coefficient des champs, PM des marées), sauf saisie en cours ; grisés
## quand la zone est à marée fixe (aucun coefficient publié) ou sans courbes.
func _remplir_reglage_maree() -> void:
	if _coefficient == null:
		return
	var publie: Variant = champs.get("coefficient")
	var actif := publie != null and _ports.item_count > 0
	_coefficient.editable = actif
	_pm.editable = actif
	_bouton_maree.disabled = not actif or not _maree_modifiee
	_afficher_maree_courante()
	if not actif:
		_texte_maree.text = "Marée fixe de la zone : pas de coefficient à régler." if publie == null else ""
		return
	_texte_maree.text = _statut_maree
	if _maree_modifiee:
		return
	_maj = true
	_coefficient.value = clampf(float(publie), 20.0, 120.0)
	if not _pm.has_focus():
		_pm.text = PosteInstructeur.texte_instant(PosteInstructeur.lire_instant(str(champs.get("pm", "")))).left(16)
	_maj = false


## Pleine mer publiée au port de référence (s Unix, à la minute) : la dernière passée (`sens` −1) ou la prochaine (+1) ; NAN
## si la courbe n'en montre pas.
func _pleine_mer(sens: int) -> float:
	var ports: Array = marees.get("ports", [])
	if ports.is_empty() or not is_finite(courbe.debut_unix):
		return NAN
	var meilleur := NAN
	var ecart := INF
	for x: Dictionary in ports[0].get("extremes", []):          # le serveur publie d'abord le port de référence
		var d := float(x["heure"]) - courbe.heure
		if bool(x["pleine"]) and absf(d) < ecart and (d <= 0.0) == (sens < 0):
			ecart = absf(d)
			meilleur = roundf((courbe.debut_unix + float(x["heure"])) / 60.0) * 60.0
	return meilleur


## Hauteur d'eau au port de référence, sens de la marée, pleines mers précédente et suivante.
func _afficher_maree_courante() -> void:
	var port := _reference()
	_maree_courante.visible = not port.is_empty()
	if port.is_empty():
		return
	var texte := "%s : %s m, marée %s" % [port["nom"], Unites.nombre(float(port["hauteur"]), 2),
			"montante" if bool(port["montante"]) else "descendante"]
	var pms := PackedStringArray()
	for sens in [-1, 1]:
		var pm := _pleine_mer(sens)
		if is_finite(pm):
			var d := Time.get_datetime_dict_from_unix_time(int(pm))
			pms.append("%02d:%02d le %02d/%02d" % [d["hour"], d["minute"], d["day"], d["month"]])
	_maree_courante.text = texte + ("" if pms.is_empty() else "\nPM %s" % " · ".join(pms))


## Envoie le réglage de la marée (message environnement, objet maree) ; rend l'id du message, ou −1.
func appliquer_maree() -> int:
	if client == null or not client.call("session_etablie"):
		return -1
	var pm := PosteInstructeur.lire_instant(_pm.text)
	if is_nan(pm):
		_statut_maree = "Pleine mer : date et heure UTC attendues (2026-06-21 12:00)."
		_texte_maree.text = _statut_maree
		return -1
	_id_maree = int(client.call("regler_maree", roundi(_coefficient.value), PosteInstructeur.texte_iso(pm)))
	if _id_maree < 0:
		_statut_maree = "Réglage non envoyé (hors session ou valeur refusée)."
		_texte_maree.text = _statut_maree
		return -1
	_statut_maree = "Envoi au serveur…"
	_texte_maree.text = _statut_maree
	print("INSTRUCTEUR marée envoyée (id %d) : coefficient %d, PM %s" % [_id_maree, roundi(_coefficient.value),
			PosteInstructeur.texte_iso(pm)])
	return _id_maree


## Ligne de réglage d'une zone : case (réglage actif), libellé, une ou deux saisies.
func _ligne_zone(cle: String, libelle: String, premiere: SpinBox, seconde: SpinBox) -> void:
	var case := CheckBox.new()
	case.name = "Case_" + cle
	case.focus_mode = Control.FOCUS_NONE
	case.toggled.connect(func(_actif: bool) -> void: _appliquer_reglage(cle))
	_cases[cle] = case
	_reglages_zone.add_child(case)
	_reglages_zone.add_child(_etiquette(libelle, &""))
	_reglages_zone.add_child(premiere)
	premiere.value_changed.connect(func(_v: float) -> void: _appliquer_reglage(cle))
	if seconde != null:
		_reglages_zone.add_child(seconde)
		seconde.value_changed.connect(func(_v: float) -> void: _appliquer_reglage(cle))
	else:
		_reglages_zone.add_child(Control.new())


## Réglage `cle` de la zone choisie repris des saisies (case décochée : null).
func _appliquer_reglage(cle: String) -> void:
	if _maj:
		return
	var actif := (_cases[cle] as CheckBox).button_pressed
	var valeur: Variant = null
	if actif:
		match cle:
			"vent":
				valeur = {"vitesse": _vent_noeuds.value * NOEUD, "direction": deg_to_rad(_vent_degres.value)}
			"courant":
				valeur = {"vitesse": _courant_noeuds.value * NOEUD, "direction": deg_to_rad(_courant_degres.value)}
			"visibilite":
				valeur = _visibilite.value * MILLE
			"rafales":
				valeur = _rafales.value
	_regler(cle, valeur)


func _regler(cle: String, valeur: Variant) -> void:
	if _maj:
		return
	if not editeur.regler(cle, valeur):
		_statut_zones = "Une zone garde au moins un réglage."
	couche.queue_redraw()
	_afficher_zones()


func _renommer(texte: String) -> void:
	if _maj or editeur.choisie < 0:
		return
	if not editeur.renommer(texte):
		_statut_zones = "Nom vide ou déjà pris."
	couche.queue_redraw()
	_afficher_zones()


# --- Affichage ----------------------------------------------------------------------------------------------

func _afficher() -> void:
	_afficher_zones()
	_afficher_navire()
	_afficher_marees()
	_afficher_sources()


func _afficher_zones() -> void:
	if _liste_zones == null:
		return
	_maj = true
	_liste_zones.clear()
	for zone in editeur.zones:
		_liste_zones.add_item("%s — %s" % [zone["nom"], EditeurZones.resume(zone)])
	if editeur.choisie >= 0 and editeur.choisie < _liste_zones.item_count:
		_liste_zones.select(editeur.choisie)
	var zone: Dictionary = editeur.zones[editeur.choisie] if editeur.choisie >= 0 else {}
	_reglages_zone.visible = not zone.is_empty()
	if not zone.is_empty():
		if not _nom_zone.has_focus():
			_nom_zone.text = str(zone["nom"])
		for cle: String in _cases:
			(_cases[cle] as CheckBox).button_pressed = zone.get(cle) != null
		_vent_noeuds.editable = zone["vent"] != null
		_vent_degres.editable = zone["vent"] != null
		_courant_noeuds.editable = zone["courant"] != null
		_courant_degres.editable = zone["courant"] != null
		_visibilite.editable = zone["visibilite"] != null
		_rafales.editable = zone["rafales"] != null
		if zone["vent"] != null:
			_vent_noeuds.value = Unites.noeuds(float(zone["vent"]["vitesse"]))
			_vent_degres.value = fposmod(rad_to_deg(float(zone["vent"]["direction"])), 360.0)
		if zone["courant"] != null:
			_courant_noeuds.value = Unites.noeuds(float(zone["courant"]["vitesse"]))
			_courant_degres.value = fposmod(rad_to_deg(float(zone["courant"]["direction"])), 360.0)
		if zone["visibilite"] != null:
			_visibilite.value = float(zone["visibilite"]) / MILLE
		if zone["rafales"] != null:
			_rafales.value = float(zone["rafales"])
		_bordure.value = float(zone["bordure"]) / MILLE
	_maj = false
	_bouton_dessin.text = "Fermer la zone" if editeur.dessin_actif else "Nouvelle zone"
	_bouton_dessin.disabled = client == null or (not editeur.dessin_actif and editeur.zones.size() >= Protocole.ZONES_MAX)
	_bouton_annuler.visible = editeur.dessin_actif
	_bouton_supprimer.disabled = editeur.choisie < 0 or editeur.dessin_actif
	_bouton_envoyer.disabled = not editeur.modifiee or editeur.dessin_actif
	_bouton_envoyer.theme_type_variation = &"BoutonPause" if editeur.modifiee else &""
	var texte := _statut_zones
	if editeur.dessin_actif:
		texte = "Dessin : %d sommet(s)." % editeur.dessin.size()
	elif editeur.modifiee:
		texte = "Zones modifiées, non envoyées."
	if _texte_zones.text != texte:
		_texte_zones.text = texte


func _afficher_navire() -> void:
	if _grandeurs == null:
		return
	var donnees := {}
	for nv: Dictionary in champs.get("navires", []):
		if str(nv["nom"]) == navire or (donnees.is_empty() and navire.is_empty()):
			donnees = nv
	_titre_navire.text = str(donnees.get("nom", navire)) if not donnees.is_empty() else "Aucun champ publié."
	var textes := {"courant": "—", "vent": "—", "rafale": "—", "maree": "—", "visibilite": "—", "masse_volumique": "—"}
	if not donnees.is_empty():
		if donnees["courant"] != null:
			textes["courant"] = "%s nd vers %03d°" % [Unites.nombre(Unites.noeuds(float(donnees["courant"]["vitesse"])), 1),
					posmod(roundi(rad_to_deg(float(donnees["courant"]["direction"]))), 360)]
		if donnees["vent"] != null:
			textes["vent"] = "%s nd du %03d°" % [Unites.nombre(Unites.noeuds(float(donnees["vent"]["vitesse"])), 1),
					posmod(roundi(rad_to_deg(float(donnees["vent"]["direction"]))), 360)]
		if donnees["rafale"] != null:
			textes["rafale"] = "%s nd" % Unites.nombre(Unites.noeuds(float(donnees["rafale"])), 1)
		if donnees["maree"] != null:
			textes["maree"] = "%s m au-dessus du ZH" % Unites.nombre(float(donnees["maree"]), 2)
		if donnees["visibilite"] != null:
			textes["visibilite"] = "%s M" % Unites.nombre(float(donnees["visibilite"]) / MILLE, 2)
		if donnees["masse_volumique"] != null:
			textes["masse_volumique"] = "%s kg/m³" % Unites.nombre(float(donnees["masse_volumique"]), 1)
	for cle: String in textes:
		(_valeurs_navire[cle] as Label).text = textes[cle]
	var efforts: Dictionary = donnees.get("efforts", {})
	_bouton_efforts.visible = not efforts.is_empty()
	_efforts.visible = _bouton_efforts.button_pressed and not efforts.is_empty()
	_courbes.visible = _efforts.visible
	if _vecteurs != null:
		_vecteurs.efforts = efforts if _efforts.visible else {}
		_vecteurs.queue_redraw()
	for enfant in _efforts.get_children():
		_efforts.remove_child(enfant)
		enfant.queue_free()
	if _efforts.visible:
		for entete: String in ["Module", "X (kN)", "Y (kN)", "N (kN·m)"]:
			_efforts.add_child(_etiquette(entete, &"Legende"))
		for module: String in efforts:
			var valeurs: Array = efforts[module]
			_efforts.add_child(_etiquette(module.replace("_", " "), &""))
			for k in 3:
				var texte := Unites.nombre(float(valeurs[k]) / 1000.0, 1) if k < valeurs.size() else "—"
				var etiquette := _etiquette(texte, &"")
				etiquette.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
				_efforts.add_child(etiquette)


func _afficher_marees() -> void:
	if courbe == null:
		return
	courbe.queue_redraw()
	var lignes := courbe.lignes_extremes()
	var coefficient := courbe.coefficient()
	if is_finite(coefficient):
		var port_coefficient := str(marees.get("port_coefficient", ""))
		lignes.append("Coefficient %d%s" % [roundi(coefficient),
				" (%s)" % port_coefficient if not port_coefficient.is_empty() else ""])
	_extremes.text = "\n".join(lignes) if not marees.is_empty() else "Aucune courbe publiée."


# --- Portes d'écluse : forçage ---------------------------------------------------------------------------------

## Cases des portes du dernier message champs ; l'état publié (forcee) remplace l'état local sauf envoi en attente.
func _afficher_portes() -> void:
	var portes: Array = champs.get("portes", [])
	_boite_portes.visible = not portes.is_empty()
	if _id_portes < 0:
		_forcees = []
		for porte: Dictionary in portes:
			if bool(porte.get("forcee", false)):
				_forcees.append(str(porte["id"]))
	var signature := "|".join(portes.map(func(p: Dictionary) -> String: return "%s=%s" % [p["id"], p["nom"]]))
	if signature != _signature_portes:
		_signature_portes = signature
		for enfant in _boite_portes.get_children():
			_boite_portes.remove_child(enfant)
			enfant.queue_free()
		_texte_portes = null
		if portes.is_empty():
			return
		_boite_portes.add_child(_titre("PORTES D'ÉCLUSE — VÉRITÉ"))
		for porte: Dictionary in portes:
			var case := CheckBox.new()
			case.name = "Porte_" + str(porte["id"])
			case.text = str(porte["nom"])
			case.tooltip_text = "Forcer cette porte fermée"
			case.focus_mode = Control.FOCUS_NONE
			case.toggled.connect(_forcer_porte.bind(str(porte["id"])))
			_boite_portes.add_child(case)
		_texte_portes = _etiquette("", &"Legende")
		_texte_portes.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_boite_portes.add_child(_texte_portes)
	for porte: Dictionary in portes:
		var case := _boite_portes.get_node_or_null("Porte_" + str(porte["id"])) as CheckBox
		if case != null:
			case.set_pressed_no_signal(_forcees.has(str(porte["id"])))


func _forcer_porte(forcee: bool, id: String) -> void:
	if forcee and not _forcees.has(id):
		_forcees.append(id)
	elif not forcee:
		_forcees.erase(id)
	if client == null:
		return
	_id_portes = int(client.call("regler_portes_forcees", _forcees.duplicate()))
	_texte_portes.text = "Envoi au serveur…" if _id_portes >= 0 else "Réglage non envoyé (hors session)."
	print("INSTRUCTEUR portes forcées envoyées (id %d) : %s" % [_id_portes, _forcees])


func _afficher_sources() -> void:
	if _sources == null:
		return
	var sources := PackedStringArray()
	for liste: Variant in [champs.get("sources", []), marees.get("sources", [])]:
		for source: Variant in liste:
			if not sources.has(str(source)):
				sources.append(str(source))
	_sources.text = "Sources : " + " ; ".join(sources) if not sources.is_empty() else ""


## Polygones des terres de la zone (plan : x = n, y = e), recalculés quand la zone change.
func _polygones_terres() -> Array:
	var zone: Protocole.Zone = client.get("zone") if client != null else null
	if zone == null:
		return []
	var signature := "%s:%d:%s" % [zone.nom, zone.terres.size(), str(zone.complete)]
	if signature != _signature_terres:
		_signature_terres = signature
		_terres.clear()
		for terre in zone.terres:
			var polygone := PackedVector2Array()
			for i in terre.n.size():
				polygone.append(Vector2(terre.n[i], terre.e[i]))
			if polygone.size() >= 3:
				_terres.append(polygone)
	return _terres


## Convergence des méridiens au centre de la vue (rad), dans le plan de calcul (Lambert Manche).
func _convergence() -> float:
	var zone: Protocole.Zone = client.get("zone") if client != null else null
	if zone == null or carte == null:
		return 0.0
	var centre: Vector2 = carte.call("centre_plan")
	return zone.convergence_plan(centre.x, centre.y)


func _titre(texte: String) -> Label:
	var etiquette := _etiquette(texte, &"Titre")
	return etiquette


func _etiquette(texte: String, variation: StringName) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = variation
	return etiquette


func _bouton(texte: String, action: Callable) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bouton.pressed.connect(action)
	return bouton


func _spin(minimum: float, maximum: float, pas: float, suffixe: String) -> SpinBox:
	var spin := SpinBox.new()
	spin.min_value = minimum
	spin.max_value = maximum
	spin.step = pas
	spin.suffix = suffixe
	spin.custom_minimum_size = Vector2(96.0, 0.0)
	spin.get_line_edit().focus_mode = Control.FOCUS_CLICK
	return spin
