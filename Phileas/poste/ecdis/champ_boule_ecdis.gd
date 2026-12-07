# ETDEL © 2026 — Phileas ECDIS : champ numérique réglé à la boule, comme ceux de l'appareil
#
# VisionMaster FT ECDIS-E, UG 3-19, 8-14, 8-18, 10-3 : clic dans le champ, la valeur passe en vert (éditable) ; la boule vers
# la gauche diminue, vers la droite augmente ; un clic gauche accepte, un clic droit rend la valeur d'avant ; clic droit
# hors réglage : pavé numérique. Le réglage lui-même est tenu par l'écran ECDIS (ecran_ecdis.gd, _commencer_reglage
# « champ ») ; ce bouton en garde la valeur, les bornes, le pas et l'unité, avec l'interface d'un SpinBox (value,
# set_value_no_signal, editable, value_changed), et signale le début et la fin du réglage (l'objet réglé peut alors
# garder son état et le reprendre à l'annulation).
extends Button

signal value_changed(valeur: float)
signal reglage_commence
signal reglage_fini(annule: bool)

const PX_PAR_PAS := 3.0                      # px de boule par pas à vitesse lente (ESTIME, à l'essai)

var ecran: Control
var min_value := 0.0
var max_value := 100.0
var step := 1.0
var suffix := ""
var editable := true:
	set(oui):
		editable = oui
		disabled = not oui
		_afficher()
var vide := false:                           # sans objet (aucune route, aucun point) : champ vide
	set(oui):
		vide = oui
		_afficher()
var value: float:
	get:
		return _valeur
	set(v):
		var avant := _valeur
		set_value_no_signal(v)
		if _valeur != avant:
			value_changed.emit(_valeur)
var _valeur := 0.0


func _init() -> void:
	theme_type_variation = &"Releve"
	toggle_mode = true                       # enfoncé (vert, bord jaune) pendant le réglage
	focus_mode = Control.FOCUS_NONE
	alignment = HORIZONTAL_ALIGNMENT_LEFT
	custom_minimum_size = Vector2(84.0, 24.0)       # même hauteur vide ou remplie
	pressed.connect(func() -> void:
		set_pressed_no_signal(false)
		if editable and not vide and ecran != null:
			ecran._commencer_champ(self))
	gui_input.connect(func(e: InputEvent) -> void:
		var b := e as InputEventMouseButton
		if b != null and b.pressed and b.button_index == MOUSE_BUTTON_RIGHT and ecran != null:
			ecran._ouvrir_pave_pour("champ", self)      # pavé numérique (UG 3-19)
			accept_event())
	_afficher.call_deferred()                # valeur montrée même si personne ne la pose


func set_value_no_signal(v: float) -> void:
	_valeur = clampf(snappedf(v, step), min_value, max_value)
	vide = false
	_afficher()


func commencer() -> void:
	reglage_commence.emit()


func finir(annule: bool) -> void:
	reglage_fini.emit(annule)


func _afficher() -> void:
	if vide:
		text = ""
		return
	var decimales := maxi(0, ceili(-log(step) / log(10.0) - 1e-6))
	var espace := "" if suffix.is_empty() or suffix == "°" else " "          # « 320.9° », « 10 °/min » (UG 8-15)
	text = ("%." + str(decimales) + "f") % _valeur + espace + suffix
