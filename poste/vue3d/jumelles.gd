# ETDEL © 2026 — jumelles de la passerelle 3D (J8) : icône cliquable et masque des deux oculaires
#
# Demande d'ETDEL (J8) : une icône cliquable pour prendre les jumelles, en plus de la molette. Clic : champ de vision
# des jumelles (7°, jumelles 7 × 50 : passerelle_3d.gd CHAMP_MIN) ; second clic : retour au champ d'avant. Le masque
# (deux cercles d'oculaires, noir autour) s'affiche dès que le champ est celui des jumelles, par l'icône ou la molette ;
# choix d'affichage courant des simulateurs (ESTIME). L'icône est dessinée ici (deux tubes et un pont), sans image.
# 0.15.1 (demande d'ETDEL : « les jumelles devraient afficher le relèvement avec une mire ») : mire au centre (classe
# Mire ci-dessous), comme des jumelles marines à réticule, et relèvement gyro de l'axe de visée au bas du réticule.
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


## Mire des jumelles (0.15.1) : réticule fin, comme des jumelles marines à réticule (ESTIME, forme usuelle des
## réticules « mil » : échelle horizontale graduée en millièmes, traits verticaux), pour estimer distances et hauteurs
## (une hauteur de H m sous-tend H/D millièmes à D km) ; un millième = 1/1000 rad (approximation usuelle : 1 m à
## 1 000 m). Échelle horizontale de ±MILLIEMES_ECHELLE, traits tous les 5 millièmes (longs tous les 10), cote tous les
## 20 ; échelle verticale au-dessus de l'axe, traits tous les 5. Sous le réticule, le relèvement de l'axe de visée au
## dixième de degré : relèvement gyro (cap du gyro plus azimut relatif du regard, comme une alidade sur un répétiteur
## gyro ; relèvement gyro seulement, décision d'ETDEL), sans autre texte.
class Mire extends Control:
	const MILLIEMES_ECHELLE := 50
	const MILLIEMES_VERTICAL := 30
	const ENCRE := Color(0.06, 0.07, 0.07, 0.85)
	const CHIFFRES := Color(0.06, 0.07, 0.07, 0.9)

	## Pixels par millième (taille de la fenêtre et champ vertical des jumelles).
	var pixels_par_millieme := 7.0:
		set(valeur):
			if not is_equal_approx(valeur, pixels_par_millieme):
				pixels_par_millieme = valeur
				queue_redraw()
	## Relèvement gyro de l'axe de visée (degrés, 0 à 360).
	var releve := 0.0:
		set(valeur):
			if absf(valeur - releve) >= 0.05:
				releve = valeur
				queue_redraw()

	func _init() -> void:
		name = "MireJumelles"
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		visible = false

	## Texte du relèvement (« 123,4° »).
	static func texte_releve(degres: float) -> String:
		var r := fposmod(snappedf(degres, 0.1), 360.0)
		return ("%05.1f°" % r).replace(".", ",")

	func _draw() -> void:
		var c := size * 0.5
		var u := pixels_par_millieme
		var police := get_theme_default_font()
		var taille_police := clampi(roundi(size.y * 0.018), 11, 18)
		# Échelle horizontale.
		draw_line(c + Vector2(-MILLIEMES_ECHELLE * u, 0.0), c + Vector2(MILLIEMES_ECHELLE * u, 0.0), ENCRE, 1.0, true)
		for m in range(-MILLIEMES_ECHELLE, MILLIEMES_ECHELLE + 1, 5):
			var long := 0.0
			if m == 0:
				continue
			long = 9.0 if m % 10 == 0 else 5.0
			var x := c.x + m * u
			draw_line(Vector2(x, c.y - long), Vector2(x, c.y + long), ENCRE, 1.0, true)
			if m % 20 == 0:
				var cote := str(absi(m))
				var largeur := police.get_string_size(cote, HORIZONTAL_ALIGNMENT_LEFT, -1, taille_police).x
				draw_string(police, Vector2(x - 0.5 * largeur, c.y + long + taille_police + 2.0), cote,
						HORIZONTAL_ALIGNMENT_LEFT, -1, taille_police, CHIFFRES)
		# Échelle verticale au-dessus de l'axe, axe de visée.
		draw_line(c, c + Vector2(0.0, -MILLIEMES_VERTICAL * u), ENCRE, 1.0, true)
		for m in range(5, MILLIEMES_VERTICAL + 1, 5):
			var demi := 7.0 if m % 10 == 0 else 4.0
			draw_line(c + Vector2(-demi, -m * u), c + Vector2(demi, -m * u), ENCRE, 1.0, true)
		draw_line(c + Vector2(0.0, 12.0), c + Vector2(0.0, 24.0), ENCRE, 1.0, true)
		# Relèvement au bas du réticule.
		var texte := texte_releve(releve)
		var taille_releve := taille_police + 4
		var l := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille_releve).x
		draw_string(police, Vector2(c.x - 0.5 * l, c.y + 24.0 + taille_releve + 6.0), texte, HORIZONTAL_ALIGNMENT_LEFT,
				-1, taille_releve, CHIFFRES)
