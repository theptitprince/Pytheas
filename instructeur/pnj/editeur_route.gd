# ETDEL © 2026 — poste instructeur (J10, 0.18.0) : éditeur de la route d'un PNJ (points tournants, vitesses,
# chronologie, giration, fin de route), en préparation et en direct
#
# L'éditeur tient un brouillon de la route du PNJ choisi (forme canonique, route_pnj.gd), copié de la route en vigueur
# publiée par le serveur (préparation : salle.preparation.navires[].route ; exercice : salle.routes) tant qu'il n'est
# pas modifié. Gestes sur la carte (Carte2D.intercepteur_souris) : « Tracer » enclenché, un clic gauche pose un point
# après le point choisi (à la fin s'il n'y en a pas) ; un clic sur un point le choisit, glisser le déplace ; Suppr
# supprime le point choisi, Échap quitte le traçage. Réglages : vitesse du premier segment, départ à une heure
# d'exercice (temps écoulé, hh:mm:ss ; décoché : aussitôt), fin de route ; au point choisi : nouvelle vitesse, attente,
# giration (automatique, rayon en milles ou angle de barre), statut de navigation pris au passage (0.26.0 ; inchangé
# par défaut). « Appliquer » envoie le brouillon (message route ; le
# serveur l'applique en préparation ou au pas suivant en direct, journalisé), « Sans route » envoie null (le PNJ
# garde cap et vitesse), « Annuler » revient à la route en vigueur. L'accusé du serveur clôt la modification ; la salle
# qui suit fait foi ; un refus laisse son motif sous l'éditeur jusqu'à l'envoi suivant. Le poste ne calcule rien de
# physique.
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const RoutePnj := preload("res://instructeur/pnj/route_pnj.gd")

## Le brouillon a changé (tracé à redessiner, liste des PNJ).
signal change

const PROXIMITE_POINT := 9.0          # px : un clic à moins de cette distance d'un point le choisit
const SEUIL_GLISSER := 3.0            # px : en deçà, un clic sur un point ne le déplace pas
const NOEUD := Unites.METRES_PAR_SECONDE_PAR_NOEUD

var client: Node = null               # ClientPytheas (envoyer_route)
var carte: Control = null             # Carte2D (ecran_depuis_plan, plan_depuis_ecran)
## PNJ édité ("" : aucun), brouillon, modifié depuis la route en vigueur, point choisi (−1 : aucun), traçage.
var nom := ""
var route := {}
var modifie := false
var point_choisi := -1
var tracer := false
## Position (n, e) du navire (premier segment), convergence (routes vraies affichées), vitesse par défaut d'une
## nouvelle route (m/s).
var position_navire := Vector2(NAN, NAN)
var gamma := 0.0
var vitesse_defaut := 10.0 * NOEUD
## Vrai quand le poste permet d'envoyer (session établie, salle reçue).
var envoi_possible := false
## Motif du dernier envoi refusé par le serveur ("" : aucun), gardé jusqu'à l'envoi suivant ou à « Annuler ».
var refus := ""

var _route_serveur := {}
var _id_envoi := -1
var _glisse := false
var _depart_glisse := Vector2.ZERO
var _deplace := false
var _maj := false
var _lignes_points := PackedStringArray()

var _titre: Label
var _bouton_tracer: Button
var _bouton_sans_route: Button
var _bouton_annuler: Button
var _bouton_appliquer: Button
var _vitesse_route: SpinBox
var _case_depart: CheckBox
var _depart: LineEdit
var _fin: OptionButton
var _points: ItemList
var _titre_point: Label
var _bouton_supprimer: Button
var _case_vitesse_point: CheckBox
var _vitesse_point: SpinBox
var _attente: SpinBox
var _giration: OptionButton
var _valeur_giration: SpinBox
var _statut_point: OptionButton
var _motif_refus: Label


func _init() -> void:
	add_theme_constant_override("separation", 6)
	_construire()


func _construire() -> void:
	_titre = _etiquette("ROUTE")
	_titre.name = "TitreRoute"
	_titre.add_theme_color_override("font_color", Habillage.ACCENT)
	add_child(_titre)
	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 4)
	add_child(actions)
	_bouton_tracer = _bouton("Tracer", func() -> void: regler_tracer(not tracer))
	_bouton_tracer.name = "BoutonTracer"
	_bouton_tracer.tooltip_text = "Poser des points tournants d'un clic sur la carte (Échap : fin du traçage)"
	_bouton_sans_route = _bouton("Sans route", sans_route)
	_bouton_sans_route.name = "BoutonSansRoute"
	_bouton_sans_route.tooltip_text = "Retirer la route : le navire garde son cap et ses machines"
	_bouton_annuler = _bouton("Annuler", annuler)
	_bouton_annuler.tooltip_text = "Revenir à la route en vigueur"
	_bouton_appliquer = _bouton("Appliquer", appliquer)
	_bouton_appliquer.name = "BoutonAppliquerRoute"
	_bouton_appliquer.tooltip_text = "Envoyer la route au serveur (en direct : appliquée au pas suivant)"
	for b: Button in [_bouton_tracer, _bouton_sans_route, _bouton_annuler, _bouton_appliquer]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		actions.add_child(b)
	_motif_refus = _etiquette("")                  # sous « Appliquer » : vu sans faire défiler le panneau
	_motif_refus.name = "MotifRefusRoute"
	_motif_refus.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_motif_refus.add_theme_color_override("font_color", Habillage.ALERTE)
	add_child(_motif_refus)
	var grille := GridContainer.new()
	grille.columns = 2
	add_child(grille)
	grille.add_child(_etiquette("Vitesse au départ (nd)"))
	_vitesse_route = _spin(0.0, RoutePnj.VITESSE_MAX_NOEUDS, 0.5)
	_vitesse_route.name = "VitesseRoute"
	_vitesse_route.tooltip_text = "Vitesse du premier segment, de la position du navire au point 1"
	_vitesse_route.value_changed.connect(func(_v: float) -> void: _changer_route())
	grille.add_child(_vitesse_route)
	_case_depart = CheckBox.new()
	_case_depart.name = "CaseDepart"
	_case_depart.text = "Départ à (hh:mm:ss)"
	_case_depart.focus_mode = Control.FOCUS_NONE
	_case_depart.tooltip_text = "Heure de l'exercice (temps écoulé depuis le début) du départ ; décoché : aussitôt"
	_case_depart.toggled.connect(func(_b: bool) -> void: _changer_route())
	grille.add_child(_case_depart)
	_depart = LineEdit.new()
	_depart.name = "Depart"
	_depart.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_depart.text_submitted.connect(func(_t: String) -> void: _changer_route())
	_depart.focus_exited.connect(_changer_route)
	grille.add_child(_depart)
	grille.add_child(_etiquette("Fin de route"))
	_fin = OptionButton.new()
	_fin.name = "Fin"
	_fin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for fin: String in Protocole.FINS_ROUTE:
		_fin.add_item(str(RoutePnj.LIBELLES_FIN.get(fin, fin)))
	_fin.item_selected.connect(func(_i: int) -> void: _changer_route())
	grille.add_child(_fin)
	_points = ItemList.new()
	_points.name = "Points"
	_points.custom_minimum_size = Vector2(0, 100)
	_points.focus_mode = Control.FOCUS_NONE
	_points.item_selected.connect(func(i: int) -> void: choisir_point(i))
	add_child(_points)
	var ligne_point := HBoxContainer.new()
	add_child(ligne_point)
	_titre_point = _etiquette("Point")
	_titre_point.name = "TitrePoint"
	_titre_point.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_titre_point.add_theme_color_override("font_color", Habillage.TEXTE_FORT)
	ligne_point.add_child(_titre_point)
	_bouton_supprimer = _bouton("Supprimer le point", func() -> void: supprimer_point(point_choisi))
	_bouton_supprimer.name = "BoutonSupprimerPoint"
	_bouton_supprimer.tooltip_text = "Supprimer le point choisi (Suppr)"
	ligne_point.add_child(_bouton_supprimer)
	var grille_point := GridContainer.new()
	grille_point.columns = 2
	add_child(grille_point)
	_case_vitesse_point = CheckBox.new()
	_case_vitesse_point.name = "CaseVitessePoint"
	_case_vitesse_point.text = "Vitesse ensuite (nd)"
	_case_vitesse_point.focus_mode = Control.FOCUS_NONE
	_case_vitesse_point.tooltip_text = "Nouvelle vitesse à partir de ce point ; décoché : vitesse inchangée"
	_case_vitesse_point.toggled.connect(func(_b: bool) -> void: _changer_point())
	grille_point.add_child(_case_vitesse_point)
	_vitesse_point = _spin(0.0, RoutePnj.VITESSE_MAX_NOEUDS, 0.5)
	_vitesse_point.name = "VitessePoint"
	_vitesse_point.value_changed.connect(func(_v: float) -> void: _changer_point())
	grille_point.add_child(_vitesse_point)
	# Attente sur sa ligne de la grille : préfixe et suffixe ne tenaient pas à côté de la giration (texte coupé).
	grille_point.add_child(_etiquette("Attente (min)"))
	_attente = _spin(0.0, Protocole.ROUTE_ATTENTE_MAX / 60.0, 0.5)
	_attente.name = "Attente"
	_attente.tooltip_text = "Arrêt au point avant de repartir"
	_attente.value_changed.connect(func(_v: float) -> void: _changer_point())
	grille_point.add_child(_attente)
	var ligne_attente := HBoxContainer.new()
	ligne_attente.add_theme_constant_override("separation", 4)
	add_child(ligne_attente)
	_giration = OptionButton.new()
	_giration.name = "Giration"
	for mode: String in RoutePnj.GIRATIONS:
		_giration.add_item(str(RoutePnj.LIBELLES_GIRATION[mode]))
	_giration.tooltip_text = "Giration au point tournant : automatique (selon le navire), rayon ou angle de barre"
	_giration.item_selected.connect(func(_i: int) -> void: _changer_giration())
	ligne_attente.add_child(_giration)
	_valeur_giration = _spin(RoutePnj.RAYON_MIN_MILLES, RoutePnj.RAYON_MAX_MILLES, 0.01)
	_valeur_giration.name = "ValeurGiration"
	_valeur_giration.value_changed.connect(func(_v: float) -> void: _changer_point())
	ligne_attente.add_child(_valeur_giration)
	var ligne_statut := HBoxContainer.new()
	ligne_statut.add_theme_constant_override("separation", 4)
	add_child(ligne_statut)
	ligne_statut.add_child(_etiquette("Statut au passage"))
	_statut_point = OptionButton.new()
	_statut_point.name = "StatutPoint"
	_statut_point.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_statut_point.clip_text = true
	_statut_point.add_item("Inchangé")
	for statut: String in Protocole.STATUTS_POINT_ROUTE:
		_statut_point.add_item(RoutePnj.texte_statut(statut))
	_statut_point.tooltip_text = "Statut de navigation (feux, marques, AIS) que le navire prend en passant ce point"
	_statut_point.item_selected.connect(func(_i: int) -> void: _changer_point())
	ligne_statut.add_child(_statut_point)
	_afficher()


# --- Données -----------------------------------------------------------------------------------------------

## Édite la route du PNJ `nom_pnj` : brouillon copié de la route en vigueur, rien de modifié.
func editer(nom_pnj: String, route_serveur: Variant) -> void:
	var meme := nom_pnj == nom
	nom = nom_pnj
	_route_serveur = RoutePnj.copie(route_serveur)
	if not meme:
		route = _route_serveur.duplicate(true)
		modifie = false
		point_choisi = -1
		_id_envoi = -1
		refus = ""
		if nom.is_empty():
			regler_tracer(false)
	elif not modifie:
		route = _route_serveur.duplicate(true)
		point_choisi = mini(point_choisi, RoutePnj.nombre_points(route) - 1)
	_afficher()
	change.emit()


## Accusé du serveur : la route envoyée est en vigueur (la salle qui suit la rend).
func recevoir_accuse(id: int) -> void:
	if id >= 0 and id == _id_envoi:
		_id_envoi = -1
		modifie = false
		_afficher()


## Refus du serveur : le brouillon reste modifié (à corriger, ou Annuler), le motif affiché sous l'éditeur.
func recevoir_erreur(erreur: Protocole.ErreurServeur) -> void:
	if erreur.id >= 0 and erreur.id == _id_envoi:
		_id_envoi = -1
		refus = erreur.message
		_afficher()


## Brouillon prêt à recevoir des points (nouvelle route à la vitesse par défaut s'il n'y en a pas).
func _route_editable() -> Dictionary:
	if route.is_empty():
		route = RoutePnj.nouvelle(vitesse_defaut)
	return route


func _modifier() -> void:
	modifie = true
	_afficher()
	change.emit()


## Pose un point en (n, e) après le point choisi (à la fin s'il n'y en a pas) ; rend son rang, ou −1.
func ajouter_point(n: float, e: float) -> int:
	if nom.is_empty():
		return -1
	var r := _route_editable()
	var rang := RoutePnj.inserer(r, point_choisi + 1 if point_choisi >= 0 else RoutePnj.nombre_points(r), n, e)
	if rang < 0:
		return -1
	point_choisi = rang
	_modifier()
	return rang


func supprimer_point(rang: int) -> void:
	if rang < 0 or rang >= RoutePnj.nombre_points(route):
		return
	RoutePnj.supprimer(route, rang)
	point_choisi = mini(rang, RoutePnj.nombre_points(route) - 1)
	_modifier()


func deplacer_point(rang: int, n: float, e: float) -> void:
	if rang < 0 or rang >= RoutePnj.nombre_points(route):
		return
	RoutePnj.deplacer(route, rang, n, e)
	_modifier()


func choisir_point(rang: int) -> void:
	point_choisi = rang if rang >= 0 and rang < RoutePnj.nombre_points(route) else -1
	_afficher()
	change.emit()


func regler_tracer(actif: bool) -> void:
	tracer = actif and not nom.is_empty()
	_afficher()
	change.emit()


## Rang où le prochain point serait posé en traçage (−1 : pas de traçage).
func rang_insertion() -> int:
	if not tracer:
		return -1
	return point_choisi + 1 if point_choisi >= 0 else RoutePnj.nombre_points(route)


## « Appliquer » : brouillon envoyé (route, ou null s'il n'a aucun point) ; rend l'id, ou −1.
func appliquer() -> int:
	if nom.is_empty() or client == null or not envoi_possible:
		return -1
	var contenu: Variant = RoutePnj.message(route)
	_id_envoi = client.call("envoyer_route", nom, contenu)
	if _id_envoi >= 0:
		refus = ""
		print("INSTRUCTEUR route de %s envoyée (id %d) : %s" % [nom, _id_envoi,
				RoutePnj.resume(route if contenu != null else {})])
	_afficher()
	return _id_envoi


## « Sans route » : route null envoyée (le PNJ garde cap et vitesse) ; rend l'id, ou −1.
func sans_route() -> int:
	if nom.is_empty() or client == null or not envoi_possible:
		return -1
	route = {}
	point_choisi = -1
	regler_tracer(false)
	_id_envoi = client.call("envoyer_route", nom, null)
	modifie = _id_envoi >= 0
	if _id_envoi >= 0:
		refus = ""
		print("INSTRUCTEUR route de %s retirée (id %d)" % [nom, _id_envoi])
	_afficher()
	change.emit()
	return _id_envoi


## « Annuler » : retour à la route en vigueur.
func annuler() -> void:
	route = _route_serveur.duplicate(true)
	modifie = false
	refus = ""
	point_choisi = mini(point_choisi, RoutePnj.nombre_points(route) - 1)
	_afficher()
	change.emit()


# --- Contrôles ---------------------------------------------------------------------------------------------

func _changer_route() -> void:
	if _maj or nom.is_empty():
		return
	var avant := route.duplicate(true)
	var r := _route_editable()
	r["vitesse"] = _vitesse_route.value * NOEUD
	if not _case_depart.button_pressed:
		r["depart"] = null
	else:
		# Heure lue ; saisie vide ou illisible : heure précédente gardée (00:00:00 s'il n'y en avait pas).
		var depart := RoutePnj.lire_heure(_depart.text)
		r["depart"] = depart if is_finite(depart) else (r["depart"] if r.get("depart") != null else 0.0)
	r["fin"] = Protocole.FINS_ROUTE[maxi(_fin.selected, 0)]
	if r == avant:
		_afficher()                            # rien de changé (saisie quittée) : texte remis en forme
		return
	_modifier()


func _changer_point() -> void:
	if _maj or point_choisi < 0 or point_choisi >= RoutePnj.nombre_points(route):
		return
	var p: Dictionary = route["points"][point_choisi]
	p["vitesse"] = _vitesse_point.value * NOEUD if _case_vitesse_point.button_pressed else null
	p["attente"] = _attente.value * 60.0
	var mode: String = RoutePnj.GIRATIONS[maxi(_giration.selected, 0)]
	var valeur := _valeur_giration.value * Unites.METRES_PAR_MILLE if mode == RoutePnj.GIRATION_RAYON \
			else deg_to_rad(_valeur_giration.value)
	RoutePnj.regler_giration(p, mode, valeur)
	if _statut_point.selected > 0:
		p["statut"] = Protocole.STATUTS_POINT_ROUTE[_statut_point.selected - 1]
	else:
		p.erase("statut")
	_modifier()


## Mode de giration changé : bornes et valeur proposée (0,30 M de rayon, 15° de barre : choix d'interface), puis point.
func _changer_giration() -> void:
	if _maj:
		return
	_maj = true
	_regler_bornes_giration(RoutePnj.GIRATIONS[maxi(_giration.selected, 0)], NAN)
	_maj = false
	_changer_point()


func _regler_bornes_giration(mode: String, valeur: float) -> void:
	if mode == RoutePnj.GIRATION_BARRE:
		_valeur_giration.min_value = RoutePnj.BARRE_MIN_DEGRES
		_valeur_giration.max_value = RoutePnj.BARRE_MAX_DEGRES
		_valeur_giration.step = 1.0
		_poser(_valeur_giration, valeur if is_finite(valeur) else 15.0)
	else:
		_valeur_giration.min_value = RoutePnj.RAYON_MIN_MILLES
		_valeur_giration.max_value = RoutePnj.RAYON_MAX_MILLES
		_valeur_giration.step = 0.01
		_poser(_valeur_giration, valeur if is_finite(valeur) else 0.3)
	_valeur_giration.editable = mode != RoutePnj.GIRATION_AUTO and point_choisi >= 0
	_valeur_giration.modulate.a = 0.0 if mode == RoutePnj.GIRATION_AUTO else 1.0   # rien à régler : masquée


## Contrôles remplis depuis le brouillon (sans renvoyer de signal de changement).
func afficher() -> void:
	_afficher()


func _afficher() -> void:
	if _titre == null:
		return
	_maj = true
	var actif := not nom.is_empty()
	_titre.text = "ROUTE — " + nom if actif else "ROUTE"
	var a_route := not route.is_empty()
	_poser(_vitesse_route, float(route.get("vitesse", vitesse_defaut)) / NOEUD)
	var depart: Variant = route.get("depart")
	_case_depart.set_pressed_no_signal(depart != null)
	if not _depart.has_focus():
		_depart.text = Unites.texte_heure(float(depart)) if depart != null else ""
	_fin.select(maxi(Protocole.FINS_ROUTE.find(str(route.get("fin", Protocole.FIN_ROUTE_DEFAUT))), 0))
	# Liste des points reconstruite seulement quand elle change (l'état arrive à 10 Hz).
	var lignes := PackedStringArray()
	for i in RoutePnj.nombre_points(route):
		lignes.append(RoutePnj.texte_point(route, i, position_navire, gamma))
	if lignes != _lignes_points:
		_lignes_points = lignes
		_points.clear()
		for i in lignes.size():
			_points.add_item(lignes[i])
			_points.set_item_tooltip(i, lignes[i])
	if point_choisi >= 0 and point_choisi < _points.item_count:
		if not _points.is_selected(point_choisi):
			_points.select(point_choisi)
			_points.ensure_current_is_visible()
	else:
		_points.deselect_all()
	var p: Dictionary = route["points"][point_choisi] if point_choisi >= 0 \
			and point_choisi < RoutePnj.nombre_points(route) else {}
	_titre_point.text = "Point %d" % (point_choisi + 1) if not p.is_empty() else "Point"
	_case_vitesse_point.set_pressed_no_signal(p.get("vitesse") != null)
	_poser(_vitesse_point, float(p["vitesse"]) / NOEUD if p.get("vitesse") != null
			else float(route.get("vitesse", vitesse_defaut)) / NOEUD)
	_poser(_attente, float(p.get("attente", 0.0)) / 60.0)
	var mode := RoutePnj.giration(p) if not p.is_empty() else RoutePnj.GIRATION_AUTO
	_giration.select(RoutePnj.GIRATIONS.find(mode))
	var valeur := NAN
	if mode == RoutePnj.GIRATION_RAYON:
		valeur = float(p["rayon"]) / Unites.METRES_PAR_MILLE
	elif mode == RoutePnj.GIRATION_BARRE:
		valeur = rad_to_deg(float(p["barre"]))
	_regler_bornes_giration(mode, valeur)
	_statut_point.select(Protocole.STATUTS_POINT_ROUTE.find(str(p.get("statut", ""))) + 1)
	_motif_refus.text = "Refusé : " + refus
	_motif_refus.visible = not refus.is_empty()
	# États des boutons et des contrôles.
	_bouton_tracer.disabled = not actif
	_bouton_tracer.theme_type_variation = &"BoutonActif" if tracer else &""
	_bouton_sans_route.disabled = not actif or not envoi_possible or (not a_route and not modifie
			and _route_serveur.is_empty())
	_bouton_annuler.disabled = not modifie
	_bouton_appliquer.disabled = not actif or not envoi_possible or not modifie
	_bouton_appliquer.theme_type_variation = &"BoutonPause" if modifie else &""
	for controle: Control in [_vitesse_route, _case_depart, _fin]:
		_activer(controle, actif)
	_activer(_depart, actif and _case_depart.button_pressed)
	for controle: Control in [_bouton_supprimer, _case_vitesse_point, _attente, _giration, _statut_point]:
		_activer(controle, not p.is_empty())
	_activer(_vitesse_point, not p.is_empty() and _case_vitesse_point.button_pressed)
	_maj = false


# --- Gestes sur la carte -----------------------------------------------------------------------------------

## Rang du point du brouillon sous le point d'écran `ecran` (px de la carte), −1 s'il n'y en a pas.
func point_sous(ecran: Vector2) -> int:
	if carte == null:
		return -1
	var meilleur := -1
	var distance := PROXIMITE_POINT
	for i in RoutePnj.nombre_points(route):
		var p: Dictionary = route["points"][i]
		var d: float = (carte.call("ecran_depuis_plan", float(p["n"]), float(p["e"])) as Vector2).distance_to(ecran)
		if d <= distance:
			distance = d
			meilleur = i
	return meilleur


## Événement de souris sur la carte ; vrai s'il est pris (la carte ne le traite pas).
func souris(event: InputEventMouse) -> bool:
	if nom.is_empty() or carte == null:
		return false
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		var bouton := event as InputEventMouseButton
		if bouton.pressed:
			var rang := point_sous(bouton.position)
			if rang < 0 and not tracer:
				return false
			if rang < 0:
				var plan: Vector2 = carte.call("plan_depuis_ecran", bouton.position)
				rang = ajouter_point(plan.x, plan.y)
				if rang < 0:
					return true
			else:
				choisir_point(rang)
			_glisse = true
			_deplace = false
			_depart_glisse = bouton.position
			return true
		if _glisse:
			_glisse = false
			return true
		return false
	if event is InputEventMouseMotion and _glisse:
		var mouvement := event as InputEventMouseMotion
		if _deplace or mouvement.position.distance_to(_depart_glisse) >= SEUIL_GLISSER:
			_deplace = true
			var plan: Vector2 = carte.call("plan_depuis_ecran", mouvement.position)
			deplacer_point(point_choisi, plan.x, plan.y)
		return true
	return false


func _unhandled_key_input(event: InputEvent) -> void:
	if not is_visible_in_tree() or nom.is_empty() or not (event is InputEventKey) or not event.pressed:
		return
	match (event as InputEventKey).keycode:
		KEY_DELETE:
			if point_choisi >= 0:
				supprimer_point(point_choisi)
				get_viewport().set_input_as_handled()
		KEY_ESCAPE:
			if tracer:
				regler_tracer(false)
				get_viewport().set_input_as_handled()


# --- Éléments ----------------------------------------------------------------------------------------------

func _etiquette(texte: String) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	return etiquette


func _bouton(texte: String, action: Callable) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.pressed.connect(action)
	return bouton


func _spin(minimum: float, maximum: float, pas: float) -> SpinBox:
	var spin := SpinBox.new()
	spin.min_value = minimum
	spin.max_value = maximum
	spin.step = pas
	spin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return spin


## Valeur d'une boîte numérique, sauf pendant sa saisie (l'état publié à 10 Hz n'écrase pas ce qui est tapé).
static func _poser(spin: SpinBox, valeur: float) -> void:
	if not spin.get_line_edit().has_focus() and spin.value != valeur:
		spin.value = valeur


static func _activer(controle: Control, actif: bool) -> void:
	if controle is BaseButton:
		(controle as BaseButton).disabled = not actif
	elif controle is LineEdit:
		(controle as LineEdit).editable = actif
	elif controle is SpinBox:
		(controle as SpinBox).editable = actif
