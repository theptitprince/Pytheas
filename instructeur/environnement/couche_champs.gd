# ETDEL © 2026 — poste instructeur (J12, 0.22.0) : champs de l'environnement et zones de l'instructeur sur la carte
#
# Couche de la carte 2D du poste instructeur (Carte2D.ajouter_couche : sous les navires, au-dessus de la carte S-57),
# vérité signalée comme telle. Affichage inspiré des cartes de vent et de courant grand public (Windy) :
#   - couche choisie (courant, vent ou marée) en teintes lissées sur la grille du message champs (une case par texel,
#     filtrage linéaire ; cases à terre transparentes) ;
#   - courant et vent : flèches sur un réseau régulier de l'écran (ECART_FLECHES px, longueur et pointe selon la
#     vitesse) ; particules retirées (ETDEL, 14/11/2026 : « pas vraiment utile ») ;
#   - marée : hauteur aux ports (champs.ports : nom, hauteur au-dessus du ZH du port, montante ou descendante) ;
#   - zones de l'instructeur (editeur_zones.gd) : polygone teinté, bordure intérieure de raccord en tirets, nom et
#     réglages ; zone choisie en évidence avec ses sommets ; dessin en cours (sommets posés, côté élastique au curseur).
# Directions : composantes du message vers le Nord vrai et l'Est vrai ; la carte est orientée Nord grille, d'où la
# rotation par la convergence γ au centre de la vue (Protocole.Zone ; ψ_g = ψ − γ).
# Aucune physique : valeurs publiées par le serveur, interpolées pour l'affichage (grille_champs.gd).
extends Control

const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")
const Protocole := preload("res://reseau/protocole.gd")
const GrilleChamps := preload("res://instructeur/environnement/grille_champs.gd")
const EditeurZones := preload("res://instructeur/environnement/editeur_zones.gd")

const AUCUNE := ""
const COUCHES: Array[String] = [AUCUNE, GrilleChamps.COURANT, GrilleChamps.VENT, GrilleChamps.MAREE]
const OPACITE_TEINTES := 0.55
const ECART_FLECHES := 56.0             # px entre deux flèches
const COULEUR_ZONE := Color("d68fe8")
const COULEUR_ZONE_CHOISIE := Color("f0a020")
const RAYON_SOMMET := 5.0
const TIRET := 7.0
const BLANC := 5.0

var carte: Control = null               # Carte2D
var grille: RefCounted = null           # GrilleChamps ; null : aucun champ reçu
var editeur: RefCounted = null          # EditeurZones
var couche := AUCUNE                    # aucune au départ : la carte S-57 de jour reste lisible
var ports: Array = []                   # champs.ports (forme canonique)
var portes: Array = []                  # champs.portes (vérité) : {id, nom, ouverte, segment [[n, e], [n, e]]}
var curseur := Vector2(NAN, NAN)        # (n, e) du curseur sur la carte ; NAN : hors carte
var gamma := 0.0                        # rad, convergence au centre de la zone

var _texture: ImageTexture = null
var _texture_couche := "-"


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


## Nouvelle grille (message champs reçu) : teintes refaites au prochain dessin.
func regler_grille(nouvelle: RefCounted, ports_publies: Array, portes_publiees: Array = []) -> void:
	grille = nouvelle
	ports = ports_publies
	portes = portes_publiees
	_texture_couche = "-"
	queue_redraw()


func regler_couche(nom: String) -> void:
	if nom == couche:
		return
	couche = nom
	_texture_couche = "-"
	queue_redraw()


func _ecran(n: float, e: float) -> Vector2:
	return carte.call("ecran_depuis_plan", n, e) if carte != null else Vector2(e, -n)


func _plan(ecran: Vector2) -> Vector2:
	return carte.call("plan_depuis_ecran", ecran) if carte != null else Vector2(-ecran.y, ecran.x)


## Direction à l'écran (vecteur unité, y vers le bas) d'un vecteur (Nord vrai, Est vrai) : azimut grille = vrai − γ, puis
## la matrice de la vue (Nord vrai en haut sur la carte S-57 : rotation γ ; sans carte, Nord grille en haut).
func direction_ecran(v: Vector2) -> Vector2:
	var azimut := atan2(v.y, v.x) - gamma
	var direction := Vector2(sin(azimut), -cos(azimut))
	return (carte.call("vue_ecran") as Transform2D).basis_xform(direction).normalized() if carte != null else direction


func _draw() -> void:
	if carte == null:
		return
	if grille != null and couche != AUCUNE and grille.call("porte", couche):
		_dessiner_teintes()
		if couche == GrilleChamps.MAREE:
			_dessiner_ports()
		else:
			_dessiner_fleches()
	_dessiner_zones()
	_dessiner_portes()


# --- Teintes -------------------------------------------------------------------------------------------------

func _dessiner_teintes() -> void:
	if _texture_couche != couche:
		_texture = ImageTexture.create_from_image(grille.call("image_teintes", couche, OPACITE_TEINTES))
		_texture_couche = couche
	var pas: float = grille.get("pas")
	var n_haut: float = float(grille.get("n_min")) + (int(grille.get("lignes")) - 0.5) * pas
	var e_gauche: float = float(grille.get("e_min")) - 0.5 * pas
	var coin := Vector2(e_gauche, -n_haut)                                    # repère de la carte (e, −n)
	var oppose := Vector2(e_gauche + int(grille.get("colonnes")) * pas, -(n_haut - int(grille.get("lignes")) * pas))
	draw_set_transform_matrix(carte.call("vue_ecran"))                         # vue tournée : le rectangle suit la matrice
	draw_texture_rect(_texture, Rect2(coin, oppose - coin), false)
	draw_set_transform_matrix(Transform2D.IDENTITY)


# --- Flèches -------------------------------------------------------------------------------------------------

func _dessiner_fleches() -> void:
	var reference := 2.0 if couche == GrilleChamps.COURANT else 25.0     # nœuds : flèche la plus longue
	var colonnes := int(size.x / ECART_FLECHES) + 1
	var lignes := int(size.y / ECART_FLECHES) + 1
	var decalage := Vector2(fposmod(size.x, ECART_FLECHES), fposmod(size.y, ECART_FLECHES)) * 0.5
	for a in lignes:
		for b in colonnes:
			var centre := decalage + Vector2(b, a) * ECART_FLECHES
			var plan := _plan(centre)
			var v: Vector2 = grille.call("vecteur", couche, plan.x, plan.y)
			if is_nan(v.x):
				continue
			var noeuds := Unites.noeuds(v.length())
			if noeuds < 0.05:
				continue
			var longueur := lerpf(12.0, 40.0, clampf(noeuds / reference, 0.0, 1.0))
			var d := direction_ecran(v)
			_fleche(centre - d * longueur * 0.5, centre + d * longueur * 0.5, Color(1, 1, 1, 0.92))


func _fleche(debut: Vector2, fin: Vector2, couleur: Color) -> void:
	var d := (fin - debut).normalized()
	var normale := Vector2(-d.y, d.x)
	var pointe := PackedVector2Array([fin, fin - d * 8.0 + normale * 4.0, fin - d * 8.0 - normale * 4.0])
	var ombre := Color(0.02, 0.04, 0.07, 0.75)
	draw_line(debut, fin - d * 6.0, ombre, 3.2, true)
	draw_line(debut, fin - d * 6.0, couleur, 1.4, true)
	draw_colored_polygon(pointe, couleur)
	pointe.append(fin)
	draw_polyline(pointe, ombre, 1.0, true)


# --- Marée aux ports -----------------------------------------------------------------------------------------

func _dessiner_ports() -> void:
	var police := get_theme_default_font()
	if editeur == null:
		return
	var zone: Protocole.Zone = editeur.get("zone")
	for port: Dictionary in ports:
		var plan := zone.plan_depuis_wgs84(float(port["lat"]), float(port["lon"]))
		var point := _ecran(plan[0], plan[1])
		if not Rect2(Vector2.ZERO, size).grow(40.0).has_point(point):
			continue
		draw_circle(point, 4.5, Habillage.FOND_ETIQUETTE)
		draw_circle(point, 3.0, Color("f5f0c0"))
		var texte := "%s  %s m %s" % [port["nom"], Unites.nombre(float(port["hauteur"]), 2),
				"↑" if bool(port.get("montante", true)) else "↓"]
		_etiquette(police, point + Vector2(8.0, 4.0), texte, Habillage.TEXTE_FORT)


func _etiquette(police: Font, position_texte: Vector2, texte: String, couleur: Color) -> void:
	var taille := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE)
	draw_rect(Rect2(position_texte + Vector2(-3.0, -taille.y + 2.0), taille + Vector2(6.0, 4.0)), Habillage.FOND_ETIQUETTE)
	draw_string(police, position_texte, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE, couleur)


# --- Portes d'écluse (vérité) : trait vert ouverte, rouge fermée (forcée : marque blanche) ; nom au survol -----------------------------------

func _dessiner_portes() -> void:
	var police := get_theme_default_font()
	for porte: Dictionary in portes:
		var s: Array = porte["segment"]
		var a := _ecran(s[0][0], s[0][1])
		var b := _ecran(s[1][0], s[1][1])
		draw_line(a, b, Color("30c050") if bool(porte["ouverte"]) else Color("e03030"), 4.0, true)
		var forcee := bool(porte.get("forcee", false))
		if forcee:    # marque du forçage : âme blanche et disque au milieu, sur le rouge de la porte fermée
			draw_line(a, b, Color.WHITE, 1.5, true)
			draw_circle((a + b) * 0.5, 4.0, Color.WHITE)
		if not is_nan(curseur.x):
			var c := _ecran(curseur.x, curseur.y)
			if Geometry2D.get_closest_point_to_segment(c, a, b).distance_to(c) <= 8.0:
				_etiquette(police, c + Vector2(10.0, -8.0), str(porte["nom"]) + (" (forcée)" if forcee else ""), Habillage.TEXTE_FORT)


# --- Zones de l'instructeur ----------------------------------------------------------------------------------

func _dessiner_zones() -> void:
	if editeur == null:
		return
	var police := get_theme_default_font()
	var zones: Array = editeur.get("zones")
	var choisie: int = editeur.get("choisie")
	var echelle: float = carte.call("echelle_px_par_m")
	for k in zones.size():
		var sommets: PackedVector2Array = editeur.call("sommets_plan", k)
		var ecran := PackedVector2Array()
		for s in sommets:
			ecran.append(_ecran(s.x, s.y))
		if ecran.size() < 3:
			continue
		var couleur := COULEUR_ZONE_CHOISIE if k == choisie else COULEUR_ZONE
		if not Geometry2D.triangulate_polygon(ecran).is_empty():
			draw_colored_polygon(ecran, Color(couleur, 0.16))
		var ferme := ecran.duplicate()
		ferme.append(ecran[0])
		draw_polyline(ferme, couleur, 2.0 if k == choisie else 1.5, true)
		# Bordure de raccord : contour intérieur à la largeur de la bordure, en tirets.
		var bordure := float(zones[k].get("bordure", 0.0)) * echelle
		if bordure >= 3.0:
			for interieur: PackedVector2Array in Geometry2D.offset_polygon(ecran, -bordure):
				var boucle := interieur.duplicate()
				boucle.append(interieur[0])
				_tirets(boucle, Color(couleur, 0.8))
		var centre := Vector2.ZERO
		for p in ecran:
			centre += p
		centre /= ecran.size()
		var titre := str(zones[k]["nom"])
		var largeur := police.get_string_size(titre, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE).x
		_etiquette(police, centre - Vector2(largeur * 0.5, 0.0), titre, couleur)
		var detail: String = EditeurZones.resume(zones[k])
		var largeur_detail := police.get_string_size(detail, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE).x
		_etiquette(police, centre + Vector2(-largeur_detail * 0.5, 17.0), detail, Habillage.TEXTE)
		if k == choisie:
			for p in ecran:
				draw_circle(p, RAYON_SOMMET + 1.5, Habillage.FOND_ETIQUETTE)
				draw_circle(p, RAYON_SOMMET, couleur)
			for i in ecran.size():
				var milieu := (ecran[i] + ecran[(i + 1) % ecran.size()]) * 0.5
				draw_circle(milieu, 3.0, Color(couleur, 0.6))
	# Dessin en cours.
	var dessin: PackedVector2Array = editeur.get("dessin")
	if bool(editeur.get("dessin_actif")):
		var points := PackedVector2Array()
		for s in dessin:
			points.append(_ecran(s.x, s.y))
		if not is_nan(curseur.x):
			points.append(_ecran(curseur.x, curseur.y))
		if points.size() >= 2:
			draw_polyline(points, COULEUR_ZONE_CHOISIE, 2.0, true)
		for i in dessin.size():
			draw_circle(points[i], RAYON_SOMMET + (2.5 if i == 0 else 0.0), COULEUR_ZONE_CHOISIE)


func _tirets(points: PackedVector2Array, couleur: Color) -> void:
	for i in points.size() - 1:
		var a := points[i]
		var b := points[i + 1]
		var longueur := a.distance_to(b)
		var t := 0.0
		while t < longueur:
			draw_line(a.lerp(b, t / longueur), a.lerp(b, minf(t + TIRET, longueur) / longueur), couleur, 1.2, true)
			t += TIRET + BLANC
