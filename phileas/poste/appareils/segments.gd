# ETDEL © 2026 — chiffres à sept segments dessinés (afficheurs LCD et à LED des appareils réels, J11b)
#
# 0.20.0 (J11b) : police dessinée (aucune police téléchargée) : chaque caractère est un ensemble de segments
# hexagonaux (a en haut, puis b, c à droite, d en bas, e, f à gauche, g au milieu), inclinés de INCLINAISON comme sur
# les afficheurs réels ; point et deux-points sans largeur propre (collés au chiffre précédent). Caractères :
# chiffres, « - », espace, « * » (afficheur sans valeur : segment du milieu seul, comme le « **.* » du DS-80), et les
# lettres qu'un afficheur à sept segments sait montrer (A b C c d E F H h L n o P r t U u y).
extends RefCounted

const RAPPORT_LARGEUR := 0.56              # largeur d'un chiffre / hauteur
const RAPPORT_ESPACE := 0.30               # espace entre deux chiffres / hauteur
const RAPPORT_EPAISSEUR := 0.11            # épaisseur d'un segment / hauteur
const INCLINAISON := 0.08                  # décalage horizontal du haut / hauteur (italique des afficheurs)
const SEGMENTS := {
	"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc",
	"8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "*": "g", "_": "d",
	"A": "abcefg", "b": "cdefg", "C": "adef", "c": "deg", "d": "bcdeg", "E": "adefg", "F": "aefg", "H": "bcefg",
	"h": "cefg", "L": "def", "n": "ceg", "o": "cdeg", "P": "abefg", "r": "eg", "t": "defg", "U": "bcdef",
	"u": "cde", "y": "bcdfg", "S": "acdfg", "I": "bc", "O": "abcdef",
}


## Largeur d'une chaîne de hauteur `h` (px du repère courant).
static func largeur(chaine: String, h: float) -> float:
	var l := 0.0
	for caractere in chaine:
		if caractere == "." or caractere == ":" or caractere == ",":
			continue
		l += h * (RAPPORT_LARGEUR + RAPPORT_ESPACE)
	return maxf(l - h * RAPPORT_ESPACE, 0.0)


## Dessine `chaine` dans `ci`, coin haut gauche `ou`, hauteur `h`, couleur `c` ; `eteints` : couleur des segments
## éteints (transparente : invisibles ; un LCD réel les laisse deviner).
static func dessiner(ci: CanvasItem, ou: Vector2, chaine: String, h: float, c: Color,
		eteints := Color(0, 0, 0, 0)) -> void:
	var x := ou.x
	var w := h * RAPPORT_LARGEUR
	for caractere in chaine:
		if caractere == "." or caractere == ",":
			_point(ci, Vector2(x - h * RAPPORT_ESPACE * 0.5, ou.y + h), h, c)
			continue
		if caractere == ":":
			_point(ci, Vector2(x - h * RAPPORT_ESPACE * 0.5, ou.y + h * 0.33), h, c)
			_point(ci, Vector2(x - h * RAPPORT_ESPACE * 0.5, ou.y + h * 0.8), h, c)
			continue
		var allumes: String = SEGMENTS.get(caractere, SEGMENTS.get(caractere.to_upper(), ""))
		for s in "abcdefg":
			var couleur := c if allumes.contains(s) else eteints
			if couleur.a > 0.0:
				_segment(ci, Vector2(x, ou.y), w, h, s, couleur)
		x += w + h * RAPPORT_ESPACE


static func _point(ci: CanvasItem, centre: Vector2, h: float, c: Color) -> void:
	var r := h * RAPPORT_EPAISSEUR * 0.62
	ci.draw_circle(centre - Vector2(0.0, r), r, c)


## Un segment : hexagone allongé entre deux sommets du chiffre (repère du chiffre, y vers le bas), incliné.
static func _segment(ci: CanvasItem, coin: Vector2, w: float, h: float, nom: String, c: Color) -> void:
	var e := h * RAPPORT_EPAISSEUR
	var m := h * 0.5
	var debut := Vector2.ZERO
	var fin := Vector2.ZERO
	match nom:
		"a":
			debut = Vector2(0.0, 0.0); fin = Vector2(w, 0.0)
		"b":
			debut = Vector2(w, 0.0); fin = Vector2(w, m)
		"c":
			debut = Vector2(w, m); fin = Vector2(w, h)
		"d":
			debut = Vector2(0.0, h); fin = Vector2(w, h)
		"e":
			debut = Vector2(0.0, m); fin = Vector2(0.0, h)
		"f":
			debut = Vector2(0.0, 0.0); fin = Vector2(0.0, m)
		"g":
			debut = Vector2(0.0, m); fin = Vector2(w, m)
	var axe := (fin - debut).normalized()
	var normale := Vector2(-axe.y, axe.x)
	var a := debut + axe * (e * 0.6)
	var b := fin - axe * (e * 0.6)
	var points := PackedVector2Array([a, a + axe * e * 0.5 + normale * e * 0.5, b - axe * e * 0.5 + normale * e * 0.5,
			b, b - axe * e * 0.5 - normale * e * 0.5, a + axe * e * 0.5 - normale * e * 0.5])
	for i in points.size():
		var p := points[i]
		points[i] = coin + Vector2(p.x + (h - p.y) * INCLINAISON, p.y)
	ci.draw_colored_polygon(points, c)
