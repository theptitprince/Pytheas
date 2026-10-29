# ETDEL © 2026 — jumelles de la passerelle 3D (J8) : icône cliquable et masque des deux oculaires
#
# Demande d'ETDEL (J8) : une icône cliquable pour prendre les jumelles, en plus de la molette. Clic : champ de vision
# des jumelles (7°, jumelles 7 × 50 : passerelle_3d.gd CHAMP_MIN) ; second clic : retour au champ d'avant. Le masque
# (deux cercles d'oculaires, noir autour) s'affiche dès que le champ est celui des jumelles, par l'icône ou la molette ;
# choix d'affichage courant des simulateurs (ESTIME). L'icône est dessinée ici (deux tubes et un pont), sans image.
extends Control

signal basculee

const TAILLE := Vector2(46.0, 34.0)
const CODE_MASQUE := """
shader_type canvas_item;
uniform vec2 taille = vec2(1600.0, 900.0);
void fragment() {
	vec2 p = (UV - 0.5) * taille;
	float r = taille.y * 0.47;
	float d = min(length(p - vec2(-r * 0.58, 0.0)), length(p - vec2(r * 0.58, 0.0)));
	float a = smoothstep(r - 3.0, r + 3.0, d);
	float vignette = smoothstep(r * 0.75, r, d) * 0.35;
	COLOR = vec4(0.0, 0.0, 0.0, max(a * 0.97, vignette));
}
"""

var actif := false:
	set(valeur):
		actif = valeur
		queue_redraw()
var _survol := false


func _ready() -> void:
	custom_minimum_size = TAILLE
	size = TAILLE
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	tooltip_text = "Jumelles (clic : prendre, reposer ; molette : champ de vision)"
	mouse_entered.connect(func() -> void:
		_survol = true
		queue_redraw())
	mouse_exited.connect(func() -> void:
		_survol = false
		queue_redraw())


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null and bouton.button_index == MOUSE_BUTTON_LEFT and bouton.pressed:
		basculee.emit()
		accept_event()


func _draw() -> void:
	var fond := Color(0.05, 0.07, 0.09, 0.78 if _survol else 0.62)
	draw_rect(Rect2(Vector2.ZERO, size), fond)
	var teinte := Color(0.35, 0.78, 1.0) if actif else Color(0.85, 0.88, 0.9)
	draw_rect(Rect2(Vector2.ZERO, size), teinte, false, 1.5 if actif else 1.0)
	# Deux tubes (vus de face : oculaires ronds), le pont entre eux, la molette de mise au point.
	var c := size * 0.5
	for s: float in [-1.0, 1.0]:
		var centre := c + Vector2(s * 9.0, 2.0)
		draw_circle(centre, 8.0, teinte, false, 2.0)
		draw_circle(centre, 3.5, teinte)
	draw_line(c + Vector2(-2.0, -1.0), c + Vector2(2.0, -1.0), teinte, 3.0)
	draw_rect(Rect2(c + Vector2(-2.0, -9.0), Vector2(4.0, 5.0)), teinte)


## Masque des oculaires : rectangle plein écran à shader (noir hors des deux cercles).
static func creer_masque() -> ColorRect:
	var masque := ColorRect.new()
	masque.name = "MasqueJumelles"
	masque.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var shader := Shader.new()
	shader.code = CODE_MASQUE
	var m := ShaderMaterial.new()
	m.shader = shader
	masque.material = m
	masque.visible = false
	return masque
