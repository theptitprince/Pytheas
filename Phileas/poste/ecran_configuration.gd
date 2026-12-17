# ETDEL © 2026 — écran en mode configuration (J9b) : grand numéro, PC, écran, résolution ; identité de l'écran
#
# Idée d'ETDEL (30/10/2026) : on lance Phileas Vue ou Phileas Instruments sur chaque écran de la cabine ; chaque fenêtre
# s'annonce au serveur (message ecran : nom du PC, identifiant d'appareil, numéro d'écran de Windows, résolution,
# taille si le système la donne, application) et, tant qu'elle est en mode configuration, affiche en très grand le
# numéro que le serveur lui donne, comme « Identifier » des paramètres d'affichage de Windows : grand numéro, nom du
# PC, écran et résolution, place et cabine si l'instructeur l'a placée. L'identifiant d'appareil (tiré au premier
# lancement, gardé dans user://appareil.cfg) distingue deux PC du même nom ; l'adresse IP n'entre jamais dans
# l'identité. Le numéro clignote quand l'instructeur clique sur l'écran au configurateur (affectation.clignoter).
# Bouton « Changer de rôle » (16/12/2026) : retour à l'écran d'accueil, seule sortie de ce mode sur un téléphone.
# Affichage seul : l'identité de l'écran est calculée par le serveur (pytheas/serveur/cabines.py).
extends Control

const Habillage := preload("res://poste/habillage.gd")
const Applications := preload("res://poste/applications.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

signal accueil_demande

static var fichier_appareil := "user://appareil.cfg"
const DUREE_CLIGNOTEMENT := 4.0       # s : identification demandée par l'instructeur
const PERIODE_CLIGNOTEMENT := 0.5     # s

var numero := 0
var nom_place := ""
var cabine := ""
var message := ""                     # motif en clair (attente du serveur…)
## Alerte en grand au milieu de l'écran (application lancée qui ne montre pas le rôle de la place) ; "" : aucune.
var alerte := ""
var connexion := ""
var annonce := {}
## Superposé à une fenêtre en simulation, le temps d'une identification (fond transparent).
var transitoire := false
var _fin_clignotement_ms := 0
var _bouton := Button.new()


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	name = "EcranConfiguration"
	_bouton.text = "Changer de rôle"
	_bouton.custom_minimum_size = Vector2(200, 56)      # cible tactile
	_bouton.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE, 48)
	_bouton.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_bouton.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_bouton.pressed.connect(func() -> void: accueil_demande.emit())
	add_child(_bouton)


func _process(_delta: float) -> void:
	if transitoire and Time.get_ticks_msec() >= _fin_clignotement_ms:
		transitoire = false
		visible = false
	_bouton.visible = not transitoire
	queue_redraw()


## Le numéro clignote DUREE_CLIGNOTEMENT s (identification par l'instructeur) ; `par_dessus` : fenêtre en simulation
## (le grand numéro passe un instant par-dessus la vue ou les instruments).
func clignoter(par_dessus := false) -> void:
	_fin_clignotement_ms = Time.get_ticks_msec() + roundi(DUREE_CLIGNOTEMENT * 1000.0)
	if par_dessus:
		transitoire = true
		visible = true


func clignote() -> bool:
	return Time.get_ticks_msec() < _fin_clignotement_ms


func _draw() -> void:
	if not transitoire:
		draw_rect(Rect2(Vector2.ZERO, size), Habillage.FOND)
	var police := get_theme_default_font()
	var allume := not clignote() or int(Time.get_ticks_msec() / (PERIODE_CLIGNOTEMENT * 1000.0)) % 2 == 0
	var avec_alerte := not alerte.is_empty() and not transitoire
	var taille_numero := int(clampf(size.y * (0.2 if avec_alerte else 0.42), 48.0, 600.0))
	var texte_numero := str(numero) if numero > 0 else "…"
	var couleur := Habillage.ACCENT if allume else Color(Habillage.ACCENT, 0.15)
	var largeur := police.get_string_size(texte_numero, HORIZONTAL_ALIGNMENT_LEFT, -1, taille_numero).x
	var centre := Vector2(size.x * 0.5, size.y * (0.22 if avec_alerte else 0.46))
	if transitoire:
		var fond := Rect2(centre - Vector2(largeur * 0.5 + 40.0, taille_numero * 0.8), Vector2(largeur + 80.0,
				taille_numero * 1.05))
		draw_rect(fond, Color(Habillage.FOND, 0.85))
	draw_string(police, Vector2(centre.x - largeur * 0.5, centre.y + taille_numero * 0.12), texte_numero,
			HORIZONTAL_ALIGNMENT_LEFT, -1, taille_numero, couleur)
	if transitoire:
		return
	var taille := int(clampf(size.y * 0.035, 14.0, 40.0))
	var lignes := PackedStringArray()
	if not annonce.is_empty():
		lignes.append("%s — écran %d — %d × %d" % [annonce.get("poste", ""), int(annonce.get("ecran", 0)) + 1,
				int(annonce.get("largeur", 0)), int(annonce.get("hauteur", 0))])
		lignes.append(Applications.NOMS.get(str(annonce.get("application", "")), "Phileas"))
	if not nom_place.is_empty():
		lignes.append("%s — %s" % [cabine, nom_place])
	elif numero > 0:
		lignes.append("non attribué")
	if not message.is_empty():
		lignes.append(message)
	if not connexion.is_empty():
		lignes.append(connexion)
	var y := centre.y + taille_numero * 0.35 + taille * 1.6
	if avec_alerte:
		y = _dessiner_alerte(police, y) + taille * 1.6
	for ligne in lignes:
		var l := police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
		draw_string(police, Vector2(centre.x - l * 0.5, y), ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, taille,
				Habillage.TEXTE_ATTENUE)
		y += taille * 1.5


## Alerte en grand, sur un bandeau de la couleur d'alerte au milieu de l'écran (au plus haut en `y_min`) ; rend le bas
## du bandeau.
func _dessiner_alerte(police: Font, y_min: float) -> float:
	var taille := int(clampf(minf(size.y * 0.055, size.x * 0.04), 18.0, 72.0))   # tient aussi sur un téléphone
	var largeur := size.x * 0.84
	var marge := taille * 0.7
	var bloc := police.get_multiline_string_size(alerte, HORIZONTAL_ALIGNMENT_CENTER, largeur, taille)
	var haut := maxf(y_min, size.y * 0.5 - bloc.y * 0.5 - marge)
	var cadre := Rect2(size.x * 0.5 - largeur * 0.5 - marge, haut, largeur + 2.0 * marge, bloc.y + 2.0 * marge)
	draw_rect(cadre, Habillage.ALERTE)
	draw_multiline_string(police, Vector2(cadre.position.x + marge, haut + marge + police.get_ascent(taille)), alerte,
			HORIZONTAL_ALIGNMENT_CENTER, largeur, taille, -1, Habillage.TEXTE_FORT)
	return cadre.end.y


## Identifiant d'appareil stable (tiré au premier lancement : 16 chiffres hexadécimaux), gardé dans user://.
static func identifiant_appareil() -> String:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_appareil) == OK:
		var lu := str(fichier.get_value("appareil", "identifiant", ""))
		if lu.length() >= 8:
			return lu
	var aleatoire := Crypto.new().generate_random_bytes(8)
	var identifiant := aleatoire.hex_encode()
	if ReglagesLocaux.ecriture_permise():           # --sans-reglages (essais, captures) : identifiant de la séance
		fichier.set_value("appareil", "identifiant", identifiant)
		fichier.save(fichier_appareil)
	return identifiant


## Nom du PC (ou de l'appareil Android : son modèle) annoncé au serveur ; `poste` : --poste s'il est donné.
static func nom_poste(poste := "") -> String:
	if not poste.is_empty():
		return poste
	for variable: String in ["COMPUTERNAME", "HOSTNAME"]:
		var valeur := OS.get_environment(variable)
		if not valeur.is_empty():
			return valeur
	var modele := OS.get_model_name()
	return modele if not modele.is_empty() and modele != "GenericDevice" else "PHILEAS"


## Annonce de l'écran de la fenêtre `fenetre` (message ecran) : PC, appareil, numéro d'écran, résolution, taille (mm,
## d'après la densité sur Android seulement : Windows ne la donne pas de façon sûre ; la taille de l'image de la place,
## saisie au configurateur, en tient lieu), application, plateforme, libre, taille de la fenêtre (px).
static func annonce_fenetre(fenetre: Window, poste: String, application: String, libre: bool) -> Dictionary:
	var numero_ecran := fenetre.current_screen if fenetre != null else 0
	var taille := DisplayServer.screen_get_size(numero_ecran)
	if (taille.x <= 0 or taille.y <= 0) and fenetre != null:
		taille = fenetre.size                     # sans affichage (essais) : la taille de la fenêtre
	var mm := Vector2.ZERO
	if OS.has_feature("android"):
		var dpi := float(DisplayServer.screen_get_dpi(numero_ecran))
		if dpi > 0.0:
			mm = Vector2(taille) / dpi * 25.4
	return {"poste": nom_poste(poste), "appareil": identifiant_appareil(), "ecran": numero_ecran,
			"largeur": taille.x, "hauteur": taille.y, "largeur_mm": snappedf(mm.x, 1.0), "hauteur_mm": snappedf(mm.y, 1.0),
			"application": application, "plateforme": OS.get_name().to_lower(), "libre": libre,
			"fenetre_largeur": fenetre.size.x if fenetre != null else 0,
			"fenetre_hauteur": fenetre.size.y if fenetre != null else 0}
