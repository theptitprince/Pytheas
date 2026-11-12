# ETDEL © 2026 — clinomètre de la cabine : assiette et gîte (J9a, langage OpenBridge, palette nuit)
#
# Deux cadrans à pendule (référence docs/references_visuelles/clinometre_assiette_gite.png, inspiration seulement) :
# ASSIETTE (navire de profil, étrave à droite) et GÎTE (navire vu de l'arrière, tribord à droite), silhouettes
# inclinées de l'angle mesuré, aiguille vers le bord bas (vers l'arrière quand l'avant se lève, vers tribord pour une
# gîte sur tribord), valeurs au dixième de degré : gîte avec son bord (Bd, Td), assiette avec le côté le plus enfoncé
# (AR : navire sur l'arrière, AV : sur l'avant). Gîte maximale mémorisée de chaque bord (index sur le cadran et valeurs
# MAX), remise à zéro par la touche RAZ (et à la remise sous tension). Échelles : gîte ±45° (comme le clinomètre de la
# référence), assiette ±10° sur un arc agrandi cinq fois (une assiette de navire de commerce reste de quelques degrés).
# Mesures etat.mesures["clinometre"] : gite (rad, > 0 sur tribord), assiette (rad, > 0 l'avant se lève).
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "clinometre"
const GITE_ECHELLE := 45.0                 # degrés de chaque bord
const ASSIETTE_ECHELLE := 10.0             # degrés de chaque côté
const ASSIETTE_AGRANDIE := 5.0             # arc de ±50° pour ±10°

## Gîte maximale mémorisée sur bâbord et sur tribord (degrés, positives).
var gite_max_babord := 0.0
var gite_max_tribord := 0.0
var _etait_en_marche := true


func titre() -> String:
	return "CLINOMETER"


func apres_etat() -> void:
	var marche := en_marche() and en_service()
	if marche and not _etait_en_marche:
		remettre_a_zero()
	_etait_en_marche = marche
	if not marche:
		return
	var g := rad_to_deg(mesure("gite"))
	if is_nan(g):
		return
	gite_max_tribord = maxf(gite_max_tribord, g)
	gite_max_babord = maxf(gite_max_babord, -g)


## Touche RAZ : gîte maximale remise à zéro.
func remettre_a_zero() -> void:
	gite_max_babord = 0.0
	gite_max_tribord = 0.0
	queue_redraw()


## Gîte (rad) au dixième et son bord : ["3.2°", "STBD"].
static func texte_gite(gite: float) -> Array[String]:
	var d := rad_to_deg(gite)
	return [Style.chiffres(absf(d), 1) + ("°" if not is_nan(d) else ""), Style.bord(d, 1)]


## Assiette (rad) au dixième et le côté enfoncé : ["0.4°", "STERN"] (l'avant se lève : navire sur l'arrière).
static func texte_assiette(assiette: float) -> Array[String]:
	var d := rad_to_deg(assiette)
	var cote := Style.bord(d, 1)
	return [Style.chiffres(absf(d), 1) + ("°" if not is_nan(d) else ""),
			"STERN" if cote == "STBD" else ("HEAD" if cote == "PORT" else "")]


func dessiner(zone: Rect2) -> void:
	if zone.size.x >= zone.size.y * 2.6:
		_dessiner_bande(zone)
		return
	var bas := clampf(zone.size.y * 0.2, 56.0, 96.0)
	var cadrans := Rect2(zone.position, Vector2(zone.size.x, zone.size.y - bas - ECART))
	var cellules: Array[Rect2]
	if cadrans.size.x >= cadrans.size.y * 1.1:
		var l := (cadrans.size.x - ECART) * 0.5
		cellules = [Rect2(cadrans.position, Vector2(l, cadrans.size.y)),
				Rect2(cadrans.position + Vector2(l + ECART, 0.0), Vector2(l, cadrans.size.y))]
	else:
		var h := (cadrans.size.y - ECART) * 0.5
		cellules = [Rect2(cadrans.position, Vector2(cadrans.size.x, h)),
				Rect2(cadrans.position + Vector2(0.0, h + ECART), Vector2(cadrans.size.x, h))]
	_cadran(cellules[0], false)
	_cadran(cellules[1], true)
	var ligne := Rect2(zone.position.x, zone.end.y - bas, zone.size.x, bas)
	var l_bouton := clampf(ligne.size.x * 0.22, 64.0, 140.0)
	_maximum(Rect2(ligne.position, Vector2(ligne.size.x - l_bouton - ECART, bas)))
	var h_bouton := minf(bas, 52.0)
	_touche_raz(Rect2(ligne.end.x - l_bouton, ligne.position.y + (bas - h_bouton) * 0.5, l_bouton, h_bouton))


## Disposition en bande : assiette, gîte, puis la colonne MAX et RAZ.
func _dessiner_bande(zone: Rect2) -> void:
	var l_colonne := clampf(zone.size.x * 0.22, 180.0, 320.0)
	var l := (zone.size.x - l_colonne - 2.0 * ECART) * 0.5
	_cadran(Rect2(zone.position, Vector2(l, zone.size.y)), false)
	_cadran(Rect2(zone.position + Vector2(l + ECART, 0.0), Vector2(l, zone.size.y)), true)
	var x := zone.end.x - l_colonne
	var h_bouton := 52.0
	_maximum(Rect2(x, zone.position.y, l_colonne, zone.size.y - h_bouton - ECART))
	_touche_raz(Rect2(x, zone.end.y - h_bouton, l_colonne, h_bouton))


## Gîte maximale mémorisée de chaque bord.
func _maximum(rect: Rect2) -> void:
	var bd := Style.chiffres(gite_max_babord, 1) + "°"
	var td := Style.chiffres(gite_max_tribord, 1) + "°"
	Style.champ(self, _e, rect, "MAX", [[bd, "PORT", Style.BABORD], [td, "STBD", Style.TRIBORD]], 40.0)


func _touche_raz(rect: Rect2) -> void:
	Style.bouton_lumineux(self, _e, rect, "RESET", false, Style.ACCENT)
	cible(rect, remettre_a_zero)


## Un cadran : titre et valeur en haut, silhouette inclinée, échelle en arc et aiguille du pendule.
func _cadran(cellule: Rect2, gite: bool) -> void:
	Style.boite(self, cellule, Style.SECTION, Style.SECTION, 0.0)
	var angle := mesure("gite" if gite else "assiette")
	var textes := texte_gite(angle) if gite else texte_assiette(angle)
	Style.texte(self, _e, cellule.position + Vector2(12.0, 6.0 + Style.TAILLE_ETIQUETTE),
			"HEEL" if gite else "TRIM", Style.TAILLE_ETIQUETTE, Style.TEXTE_SECONDAIRE)
	var couleur := Style.couleur_bord(rad_to_deg(angle), 1) if gite else Style.TEXTE_FORT
	var haut_titre := Style.TAILLE_ETIQUETTE + 8.0
	var place: Rect2
	var cadran: Rect2
	if cellule.size.x > cellule.size.y * 1.6:
		# Cellule allongée (bande) : la valeur à gauche, le cadran à droite sur toute la hauteur.
		var l := cellule.size.x * 0.4
		place = Rect2(cellule.position.x + 12.0, cellule.position.y + haut_titre, l - 12.0,
				cellule.size.y - haut_titre - 8.0)
		cadran = Rect2(cellule.position.x + l, cellule.position.y + 8.0, cellule.size.x - l - 8.0,
				cellule.size.y - 16.0)
	else:
		var entete := clampf(cellule.size.y * 0.2, 34.0, 72.0)
		place = Rect2(cellule.position.x + 12.0, cellule.position.y + haut_titre, cellule.size.x - 24.0, entete)
		cadran = Rect2(cellule.position.x, place.end.y + 4.0, cellule.size.x, cellule.end.y - place.end.y - 4.0)
	Style.champ(self, _e, place, "", [[textes[0], textes[1], couleur]], minf(place.size.y * 0.8, 64.0),
			Color(0.0, 0.0, 0.0, 0.0))
	var rayon := minf(cadran.size.x * 0.42, cadran.size.y * 0.5)
	var centre := Vector2(cadran.get_center().x, cadran.position.y + cadran.size.y * 0.3)
	var taille := clampf(rayon * 0.13, 10.0, 15.0)
	var ouverture := deg_to_rad(GITE_ECHELLE if gite else ASSIETTE_ECHELLE * ASSIETTE_AGRANDIE)
	var bas := -GITE_ECHELLE if gite else -ASSIETTE_ECHELLE
	# Gîte : bâbord (valeurs < 0) à gauche ; assiette : avant enfoncé (valeurs < 0) à droite.
	var debut := PI * 0.5 + ouverture if gite else PI * 0.5 - ouverture
	var fin := PI * 0.5 - ouverture if gite else PI * 0.5 + ouverture
	Style.echelle_arc(self, _e, centre, rayon, debut, fin, bas, -bas, 1.0 if not gite else 5.0,
			5.0 if not gite else 15.0, taille, gite)
	var silhouette := Color(Style.GRADUATION, 1.0)
	var inclinaison := 0.0 if is_nan(angle) else angle
	if gite:
		Style.navire_face(self, centre - Vector2(0.0, rayon * 0.08), rayon * 0.8, inclinaison, silhouette,
				Color(Style.SURFACE, 0.6))
		_index_max(centre, rayon, debut, fin, -gite_max_babord, -GITE_ECHELLE, GITE_ECHELLE)
		_index_max(centre, rayon, debut, fin, gite_max_tribord, -GITE_ECHELLE, GITE_ECHELLE)
	else:
		Style.navire_profil(self, centre - Vector2(0.0, rayon * 0.02), rayon * 1.4, -inclinaison, silhouette,
				Color(Style.SURFACE, 0.6))
	if not is_nan(angle):
		var valeur := clampf(rad_to_deg(angle), bas, -bas)
		var a := lerpf(debut, fin, (valeur - bas) / (-2.0 * bas))
		Style.aiguille(self, centre, a, rayon * 0.96, Style.AIGUILLE, maxf(rayon * 0.03, 2.5), 0.0)


## Index de la gîte maximale d'un bord, à l'intérieur de l'arc.
func _index_max(centre: Vector2, rayon: float, debut: float, fin: float, valeur: float, bas: float,
		haut: float) -> void:
	if absf(valeur) < 0.05:
		return
	var a := lerpf(debut, fin, (clampf(valeur, bas, haut) - bas) / (haut - bas))
	var dir := Vector2(cos(a), sin(a))
	Style.fleche_triangle(self, centre + dir * (rayon - 1.0), dir, maxf(rayon * 0.1, 8.0), maxf(rayon * 0.1, 8.0),
			Style.ACCENT)
