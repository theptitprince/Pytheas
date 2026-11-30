# ETDEL © 2026 — poste instructeur (J10, 0.18.0) : tracé des routes des PNJ sur la carte en vérité
#
# Couche de la carte 2D (Carte2D.ajouter_couche : sous les navires, au-dessus des terres), redessinée quand la vue
# change ou que les données changent. Pour chaque PNJ qui a une route : segments entre les points tournants, points
# numérotés (1 à n), segment de départ en tirets depuis la position du navire (vers le premier point en préparation ;
# vers le point visé pendant l'exercice, les segments déjà parcourus pâlis), segment de retour en tirets si la route
# boucle, symbole de fin au dernier point (barre : stopper ; croix : disparaître ; ancre : mouiller ; rien : continuer). Le point visé
# (etat.navires[].route.point) est plein. Route du PNJ choisi en évidence (orange, réglages écrits à côté des points),
# les autres en ocre pâle ; point choisi dans l'éditeur cerclé de blanc. En traçage : segment élastique du point
# d'insertion au curseur, avec route vraie et distance ; en placement d'un PNJ : silhouette au curseur, au cap réglé.
# Aucune physique : positions publiées, routes de la salle (ou brouillon de l'éditeur pour le PNJ choisi).
# Traits (décision d'ETDEL, carte plus fine) : largeurs de Carte2D (TRAIT_FIN à TRAIT_FORT, TRAIT_CHOISI pour le point
# choisi), toutes antialiasées et fixes à l'écran quel que soit le zoom ; pointes de flèche bordées d'un trait fin.
extends Control

const Habillage := preload("res://poste/habillage.gd")
const Carte2D := preload("res://poste/carte_2d.gd")
const Repere := preload("res://socle/repere.gd")
const Unites := preload("res://socle/unites.gd")
const RoutePnj := preload("res://instructeur/pnj/route_pnj.gd")

const COULEUR_CHOISIE := Color("f0a020")        # Habillage.AVERTISSEMENT : route du PNJ choisi
const COULEUR_AUTRE := Color(0.78, 0.62, 0.36, 0.75)
const COULEUR_SELECTION := Color("e6edf3")
const RAYON_POINT := 4.5                        # px
const RAYON_VISE := 6.5
const RAYON_SELECTION := 10.0
const TIRET := 8.0
const BLANC := 6.0

## Routes à dessiner : tableau de {"nom", "route" (forme canonique), "depart": Vector2 (n, e) de la position du navire
## (NAN : inconnue), "point": indice visé (−1 : inconnu), "en_cours": bool (exercice en cours)}.
var routes: Array[Dictionary] = []
## PNJ choisi (route en évidence) et point choisi dans l'éditeur (−1 : aucun).
var choisi := ""
var point_choisi := -1
## Traçage : curseur (n, e) dans un Vector2 (NAN : hors carte) et rang d'insertion du prochain point (−1 : pas de
## traçage) ; convergence pour la route vraie affichée.
var curseur := Vector2(NAN, NAN)
var insertion := -1
var gamma := 0.0
## Placement d'un PNJ : silhouette au curseur au cap vrai `cap_fantome` (rad) ; faux : pas de placement.
var placement := false
var cap_fantome := 0.0

var carte: Control = null       # Carte2D (vue_ecran, ecran_depuis_plan)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _ecran(n: float, e: float) -> Vector2:
	return carte.call("ecran_depuis_plan", n, e) if carte != null else Vector2(e, -n)


func _draw() -> void:
	if carte == null:
		return
	var police := get_theme_default_font()
	var choisie: Dictionary = {}
	for r in routes:
		if r["nom"] == choisi:
			choisie = r
		else:
			_dessiner_route(r, COULEUR_AUTRE, false, police)
	if not choisie.is_empty():
		_dessiner_route(choisie, COULEUR_CHOISIE, true, police)
	_dessiner_elastique(choisie, police)
	_dessiner_fantome()


func _dessiner_route(r: Dictionary, couleur: Color, en_evidence: bool, police: Font) -> void:
	var route: Dictionary = r["route"]
	var points: Array = route.get("points", [])
	if points.is_empty():
		return
	var ecrans := PackedVector2Array()
	for p: Dictionary in points:
		ecrans.append(_ecran(float(p["n"]), float(p["e"])))
	var vise := int(r.get("point", -1))
	var en_cours := bool(r.get("en_cours", false))
	var depart: Vector2 = r.get("depart", Vector2(NAN, NAN))
	var largeur := Carte2D.TRAIT_FORT if en_evidence else Carte2D.TRAIT
	var pale := Color(couleur, couleur.a * 0.35)
	# Segment de départ (tirets) : depuis le navire vers le premier point, ou vers le point visé en cours d'exercice.
	if is_finite(depart.x) and is_finite(depart.y):
		var cible := clampi(vise, 0, points.size() - 1) if en_cours and vise >= 0 else 0
		_tirets(_ecran(depart.x, depart.y), ecrans[cible], couleur, Carte2D.TRAIT_FIN)
	for i in range(1, ecrans.size()):
		var deja := en_cours and vise >= 0 and i < vise          # segment déjà parcouru
		draw_line(ecrans[i - 1], ecrans[i], pale if deja else couleur, largeur, true)
		_fleche(ecrans[i - 1], ecrans[i], pale if deja else couleur)
	if str(route.get("fin", "")) == "boucler" and ecrans.size() >= 2:
		_tirets(ecrans[ecrans.size() - 1], ecrans[0], couleur, Carte2D.TRAIT_FIN)
	_dessiner_fin(route, ecrans, couleur)
	for i in ecrans.size():
		var p: Dictionary = points[i]
		var plein := i == vise
		if plein:
			draw_circle(ecrans[i], RAYON_VISE, couleur, true, -1.0, true)
			draw_arc(ecrans[i], RAYON_VISE + 2.5, 0.0, TAU, 32, COULEUR_SELECTION, Carte2D.TRAIT, true)
		else:
			draw_circle(ecrans[i], RAYON_POINT, Habillage.EAU, true, -1.0, true)
			draw_arc(ecrans[i], RAYON_POINT, 0.0, TAU, 24, couleur, Carte2D.TRAIT, true)
		if float(p.get("attente", 0.0)) > 0.0:          # attente : carré autour du point, calé sur les pixels (net)
			var cote := RAYON_POINT + 4.0
			var coin := (ecrans[i] - Vector2(cote, cote)).round() + Vector2(0.5, 0.5)
			draw_rect(Rect2(coin, Vector2(cote, cote) * 2.0), couleur, false, Carte2D.TRAIT_FIN, true)
		if en_evidence and i == point_choisi:
			draw_arc(ecrans[i], RAYON_SELECTION, 0.0, TAU, 40, COULEUR_SELECTION, Carte2D.TRAIT_CHOISI, true)
		var texte := "%d" % (i + 1)
		var taille := Habillage.TAILLE_CARTE + (1 if en_evidence else 0)
		var position := ecrans[i] + Vector2(8.0, -7.0)
		_texte(police, position, texte, taille, couleur.lightened(0.2) if en_evidence else couleur)
		if en_evidence:
			var reglages := RoutePnj.textes_reglages_point(p)
			if not reglages.is_empty():
				_texte(police, position + Vector2(0.0, taille + 2.0), "  ".join(reglages), Habillage.TAILLE_CARTE - 1,
						Habillage.TEXTE_CARTE)


## Symbole de fin au dernier point : barre (stopper), croix (disparaître), ancre (mouiller) ; rien si la route boucle ou continue.
func _dessiner_fin(route: Dictionary, ecrans: PackedVector2Array, couleur: Color) -> void:
	var dernier := ecrans[ecrans.size() - 1]
	var direction := Vector2.UP
	if ecrans.size() >= 2 and ecrans[ecrans.size() - 2].distance_to(dernier) > 1.0:
		direction = (dernier - ecrans[ecrans.size() - 2]).normalized()
	var travers := Vector2(-direction.y, direction.x)
	var centre := dernier + direction * 14.0
	match str(route.get("fin", "")):
		"stopper":
			draw_line(centre - travers * 7.0, centre + travers * 7.0, couleur, Carte2D.TRAIT_FORT, true)
		"disparaitre":
			draw_line(centre + Vector2(-5.0, -5.0), centre + Vector2(5.0, 5.0), couleur, Carte2D.TRAIT_FORT, true)
			draw_line(centre + Vector2(-5.0, 5.0), centre + Vector2(5.0, -5.0), couleur, Carte2D.TRAIT_FORT, true)
		"mouiller":
			draw_line(centre + Vector2(0.0, -7.0), centre + Vector2(0.0, 6.0), couleur, Carte2D.TRAIT, true)
			draw_line(centre + Vector2(-3.5, -4.0), centre + Vector2(3.5, -4.0), couleur, Carte2D.TRAIT, true)
			draw_arc(centre + Vector2(0.0, 1.0), 5.0, 0.15 * PI, 0.85 * PI, 12, couleur, Carte2D.TRAIT, true)


## Segment élastique du traçage, du point d'insertion (ou du navire) au curseur, route vraie et distance au curseur.
func _dessiner_elastique(choisie: Dictionary, police: Font) -> void:
	if insertion < 0 or choisie.is_empty() or not is_finite(curseur.x) or not is_finite(curseur.y):
		return
	var points: Array = (choisie["route"] as Dictionary).get("points", [])
	var origine: Vector2 = choisie.get("depart", Vector2(NAN, NAN))
	if insertion > 0 and insertion - 1 < points.size():
		origine = Vector2(float(points[insertion - 1]["n"]), float(points[insertion - 1]["e"]))
	var bout := _ecran(curseur.x, curseur.y)
	if is_finite(origine.x) and is_finite(origine.y):
		var depuis := _ecran(origine.x, origine.y)
		_tirets(depuis, bout, COULEUR_SELECTION, Carte2D.TRAIT)
		if insertion < points.size():           # insertion entre deux points : vers le suivant aussi
			var suivant: Dictionary = points[insertion]
			_tirets(bout, _ecran(float(suivant["n"]), float(suivant["e"])), COULEUR_SELECTION, Carte2D.TRAIT_FIN)
		var texte := "%03d° %s" % [roundi(rad_to_deg(RoutePnj.route_vraie(origine, curseur, gamma))) % 360,
				Unites.texte_distance_instructeur(origine.distance_to(curseur))]
		var taille := Habillage.TAILLE_CARTE + 1
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
		var cadre := Rect2(bout + Vector2(14.0, 10.0), Vector2(largeur + 10.0, taille + 8.0))
		if cadre.end.x > size.x - 4.0:            # près du bord : étiquette de l'autre côté du curseur
			cadre.position.x = bout.x - 14.0 - cadre.size.x
		if cadre.end.y > size.y - 4.0:
			cadre.position.y = bout.y - 10.0 - cadre.size.y
		draw_rect(cadre, Habillage.FOND_ETIQUETTE)
		draw_string(police, cadre.position + Vector2(5.0, taille + 1.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille,
				COULEUR_SELECTION)
	draw_circle(bout, RAYON_POINT, Color(COULEUR_SELECTION, 0.6), true, -1.0, true)


## Silhouette du PNJ à placer, au curseur, au cap réglé (cap vrai rendu en grille par la convergence).
func _dessiner_fantome() -> void:
	if not placement or not is_finite(curseur.x) or not is_finite(curseur.y):
		return
	var o := _ecran(curseur.x, curseur.y)
	var cap_grille := cap_fantome - gamma
	var avant := Repere.point_carte(cos(cap_grille), sin(cap_grille))
	if carte != null:
		avant = (carte.call("vue_ecran") as Transform2D).basis_xform(avant).normalized()     # vue tournée (Nord vrai en haut)
	var travers := Vector2(-avant.y, avant.x)
	var forme := PackedVector2Array([o + avant * 14.0, o - avant * 10.0 + travers * 5.0, o - avant * 10.0 - travers * 5.0])
	draw_colored_polygon(forme, Color(COULEUR_CHOISIE, 0.35))
	forme.append(forme[0])
	draw_polyline(forme, COULEUR_CHOISIE, Carte2D.TRAIT, true)
	_tirets(o, o + avant * 60.0, COULEUR_CHOISIE, Carte2D.TRAIT_FIN)


func _fleche(a: Vector2, b: Vector2, couleur: Color) -> void:
	var longueur := a.distance_to(b)
	if longueur < 40.0:
		return
	var direction := (b - a) / longueur
	var travers := Vector2(-direction.y, direction.x)
	var milieu := a.lerp(b, 0.5) + direction * 4.0
	var pointe := PackedVector2Array([milieu, milieu - direction * 7.0 + travers * 3.5, milieu - direction * 7.0 - travers * 3.5])
	draw_colored_polygon(pointe, couleur)
	Carte2D.bordure(self, pointe, couleur)


func _tirets(a: Vector2, b: Vector2, couleur: Color, largeur: float) -> void:
	if a.distance_to(b) >= 1.0:
		draw_dashed_line(a, b, couleur, largeur, TIRET, true, true)


func _texte(police: Font, position: Vector2, texte: String, taille: int, couleur: Color) -> void:
	var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	draw_rect(Rect2(position + Vector2(-2.0, -taille), Vector2(largeur + 4.0, taille + 4.0)), Habillage.FOND_ETIQUETTE)
	draw_string(police, position, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, couleur)
