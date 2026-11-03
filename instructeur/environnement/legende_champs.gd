# ETDEL © 2026 — poste instructeur (J12, 0.22.0) : choix de la couche des champs, légende et valeur sous le curseur
#
# Incrustation en bas à gauche de la carte du poste instructeur, au-dessus de l'échelle graphique : boutons des couches
# (Courant, Vent, Marée ; un second appui sur la couche affichée l'éteint), case « Particules » (courant et vent :
# particules animées au lieu des flèches), échelle des couleurs graduée (nœuds ; m au-dessus du ZH de référence pour la
# marée), valeur sous le curseur (courant en nœuds et direction vers où il porte, vent en nœuds et direction d'où il
# vient, marée en m), heure UTC et coefficient de l'instantané, mention de la vérité et « Ne pas utiliser pour la
# navigation ».
extends PanelContainer

const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")
const GrilleChamps := preload("res://instructeur/environnement/grille_champs.gd")

signal couche_choisie(nom: String)
signal particules_choisies(actives: bool)

const LARGEUR := 330.0
const LIBELLES := {GrilleChamps.COURANT: "Courant", GrilleChamps.VENT: "Vent", GrilleChamps.MAREE: "Marée"}

var couche := GrilleChamps.COURANT
var grille: RefCounted = null
var _boutons := {}
var _particules: CheckBox
var _barre: Control
var _curseur: Label
var _instant: Label


func _ready() -> void:
	theme_type_variation = &"Badge"
	mouse_filter = Control.MOUSE_FILTER_STOP
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 3)
	add_child(colonne)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 3)
	colonne.add_child(ligne)
	for nom: String in [GrilleChamps.COURANT, GrilleChamps.VENT, GrilleChamps.MAREE]:
		var bouton := Button.new()
		bouton.name = "Couche_" + nom
		bouton.text = LIBELLES[nom]
		bouton.toggle_mode = true
		bouton.focus_mode = Control.FOCUS_NONE
		bouton.toggled.connect(func(actif: bool) -> void: _choisir(nom, actif))
		ligne.add_child(bouton)
		_boutons[nom] = bouton
	_particules = CheckBox.new()
	_particules.name = "Particules"
	_particules.text = "Particules"
	_particules.focus_mode = Control.FOCUS_NONE
	_particules.toggled.connect(func(actives: bool) -> void: particules_choisies.emit(actives))
	ligne.add_child(_particules)
	_barre = Control.new()
	_barre.name = "Echelle"
	_barre.custom_minimum_size = Vector2(LARGEUR, 30.0)
	_barre.draw.connect(_dessiner_barre)
	colonne.add_child(_barre)
	_curseur = _etiquette("", Habillage.TEXTE_FORT)
	_curseur.name = "ValeurCurseur"
	colonne.add_child(_curseur)
	_instant = _etiquette("", Habillage.TEXTE_ATTENUE)
	colonne.add_child(_instant)
	var verite := _etiquette("Vérité du serveur · ne pas utiliser pour la navigation", Habillage.AVERTISSEMENT)
	colonne.add_child(verite)
	regler_couche(couche)


func _etiquette(texte: String, couleur: Color) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = &"Legende"
	etiquette.add_theme_color_override("font_color", couleur)
	return etiquette


## Couche montrée (GrilleChamps.COURANT, VENT, MAREE ; "" : aucune) : boutons et légende mis à jour, sans signal.
func regler_couche(nom: String) -> void:
	couche = nom
	for cle: String in _boutons:
		(_boutons[cle] as Button).set_pressed_no_signal(cle == nom)
	_particules.disabled = nom == GrilleChamps.MAREE or nom.is_empty()
	_barre.visible = not nom.is_empty()
	_barre.queue_redraw()


func regler_particules(actives: bool) -> void:
	_particules.set_pressed_no_signal(actives)


func _choisir(nom: String, actif: bool) -> void:
	regler_couche(nom if actif else "")
	couche_choisie.emit(couche)


## Grille reçue (légende de la marée sur son étendue) ; heure UTC et coefficient de l'instantané.
func regler_grille(nouvelle: RefCounted, utc: String, coefficient: Variant) -> void:
	grille = nouvelle
	var texte := "Champs du %s" % utc.replace("T", " ").replace("Z", " UTC") if not utc.is_empty() else ""
	if coefficient != null:
		texte += " · coefficient %d" % roundi(float(coefficient))
	_instant.text = texte
	_barre.queue_redraw()


## Valeur sous le curseur au point (n, e) ; NAN : curseur hors de la carte.
func regler_curseur(n: float, e: float) -> void:
	var texte := ""
	if grille != null and not is_nan(n) and not couche.is_empty():
		match couche:
			GrilleChamps.COURANT:
				texte = "Courant : " + GrilleChamps.texte_courant(grille.call("vecteur", couche, n, e))
			GrilleChamps.VENT:
				texte = "Vent : " + GrilleChamps.texte_vent(grille.call("vecteur", couche, n, e))
			GrilleChamps.MAREE:
				texte = "Marée : " + GrilleChamps.texte_maree(grille.call("maree_au_point", n, e)) + " au-dessus du ZH"
	if _curseur.text != texte:
		_curseur.text = texte


## Graduations de la légende : [valeur, texte].
func graduations() -> Array:
	var resultat := []
	match couche:
		GrilleChamps.COURANT:
			for v: float in [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0]:
				resultat.append([v, Unites.nombre(v, 1 if v < 1.0 and v > 0.0 else 0)])
		GrilleChamps.VENT:
			for v: float in [0.0, 8.0, 16.0, 24.0, 34.0, 44.0, 56.0]:
				resultat.append([v, Unites.nombre(v, 0)])
		GrilleChamps.MAREE:
			var etendue: Vector2 = grille.call("etendue_maree") if grille != null else Vector2(0.0, 2.0)
			for k in 5:
				var v := lerpf(etendue.x, etendue.y, k / 4.0)
				resultat.append([v, Unites.nombre(v, 1)])
	return resultat


func _dessiner_barre() -> void:
	var police := get_theme_default_font()
	var graduees := graduations()
	if graduees.is_empty():
		return
	var unite := "m" if couche == GrilleChamps.MAREE else "nd"
	var largeur_unite := police.get_string_size(unite, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x + 6.0
	var bord := Rect2(0.0, 2.0, _barre.size.x - largeur_unite, 10.0)
	var pas := 64
	for k in pas:
		var t := (k + 0.5) / pas
		var couleur := _couleur(t, graduees)
		_barre.draw_rect(Rect2(bord.position.x + bord.size.x * k / pas, bord.position.y, bord.size.x / pas + 0.6,
				bord.size.y), couleur)
	_barre.draw_rect(bord, Habillage.BORDURE, false, 1.0)
	for k in graduees.size():
		var x := bord.position.x + bord.size.x * float(k) / (graduees.size() - 1)
		_barre.draw_line(Vector2(x, bord.end.y), Vector2(x, bord.end.y + 3.0), Habillage.TEXTE, 1.0)
		var texte: String = graduees[k][1]
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x
		var gauche := clampf(x - largeur * 0.5, 0.0, bord.end.x - largeur)
		_barre.draw_string(police, Vector2(gauche, bord.end.y + 15.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1,
				Habillage.TAILLE_LEGENDE, Habillage.TEXTE)
	_barre.draw_string(police, Vector2(bord.end.x + 6.0, bord.end.y + 15.0), unite, HORIZONTAL_ALIGNMENT_LEFT, -1,
			Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)


## Couleur à la position t (0 à 1) de la barre : graduations également espacées.
func _couleur(t: float, graduees: Array) -> Color:
	var position_graduee := t * (graduees.size() - 1)
	var k := mini(int(floorf(position_graduee)), graduees.size() - 2)
	var valeur := lerpf(float(graduees[k][0]), float(graduees[k + 1][0]), position_graduee - k)
	match couche:
		GrilleChamps.COURANT:
			return GrilleChamps.couleur_courant(valeur)
		GrilleChamps.VENT:
			return GrilleChamps.couleur_vent(valeur)
	var etendue: Vector2 = grille.call("etendue_maree") if grille != null else Vector2(0.0, 2.0)
	return GrilleChamps.couleur_maree(valeur, etendue.x, etendue.y)
