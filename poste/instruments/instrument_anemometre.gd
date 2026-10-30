# ETDEL © 2026 — anémomètre de la cabine (J9a, langage OpenBridge, palette nuit)
#
# Vent apparent mesuré par l'anémomètre : aiguille sur un cadran relatif à l'étrave (0 en haut, secteurs bâbord rouge
# et tribord vert, chiffres de 0 à 180 de chaque bord), angle relatif au degré avec son bord et vitesse en nœuds au
# dixième ; vent vrai calculé comme à bord (à partir du vent apparent, du cap gyro et de la vitesse fond, par le
# serveur) : index creux sur le cadran à son angle relatif, direction vraie d'où il vient au degré et vitesse. Sans
# gyro, pas de vent vrai (tirets). Mesures etat.mesures["anemometre"] : apparent_angle, apparent_vitesse, vrai_angle,
# vrai_vitesse, vrai_direction (rad, m/s ; angles relatifs dans le sens des aiguilles d'une montre depuis l'avant).
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "anemometre"


func titre() -> String:
	return "VENT"


## Angle relatif (rad) en degrés de 0 à 180 et son bord : ["035°", "Td"] ; NAN : tirets.
static func angle_relatif(angle: float) -> Array[String]:
	if is_nan(angle):
		return [Style.TIRETS, ""]
	var degres := posmod(roundi(fposmod(rad_to_deg(angle), 360.0)), 360)
	var resultat: Array[String] = ["%03d°" % degres, ""]
	if degres > 0 and degres < 180:
		resultat[1] = "Td"
	elif degres > 180:
		resultat = ["%03d°" % (360 - degres), "Bd"]
	return resultat


func dessiner(zone: Rect2) -> void:
	var parts := decouper(zone, 0.64)
	var cadran := parts[0]
	var centre := cadran.get_center()
	var rayon := minf(cadran.size.x, cadran.size.y) * 0.5 - 2.0
	Style.cadran_relatif(self, _e, centre, rayon)
	var anneau := clampf(rayon * 0.2, 18.0, 46.0)
	var interieur := rayon - anneau - clampf(rayon * 0.08, 10.0, 18.0) * 1.8
	Style.navire_dessus(self, centre, interieur * 0.9, interieur * 0.28, -PI * 0.5, Style.GRADUATION, Style.SECTION)
	var vrai := mesure("vrai_angle")
	if not is_nan(vrai):
		var a := vrai - PI * 0.5
		var dir := Vector2(cos(a), sin(a))
		var pointe := centre + dir * (rayon - anneau * 0.95)
		var t := Vector2(-dir.y, dir.x)
		var base := pointe + dir * anneau * 0.75
		var tri := PackedVector2Array([pointe, base + t * anneau * 0.32, base - t * anneau * 0.32, pointe])
		draw_polyline(tri, Style.ACCENT, 2.5, true)
	var apparent := mesure("apparent_angle")
	if not is_nan(apparent):
		Style.aiguille(self, centre, apparent - PI * 0.5, rayon - anneau * 0.6, Style.AIGUILLE,
				maxf(rayon * 0.025, 3.0), 0.0)
	var app := angle_relatif(apparent)
	var couleur_app := Style.TRIBORD if app[1] == "Td" else (Style.BABORD if app[1] == "Bd" else Style.TEXTE_FORT)
	var cases := grille(parts[1], 2, 2.0, 160.0)
	Style.champ(self, _e, cases[0], "APPARENT", [[app[0], app[1], couleur_app],
			[Style.chiffres(Unites.noeuds(mesure("apparent_vitesse")), 1), "nd"]])
	Style.champ(self, _e, cases[1], "VRAI", [[Style.cap_degre(mesure("vrai_direction")), "", Style.ACCENT],
			[Style.chiffres(Unites.noeuds(mesure("vrai_vitesse")), 1), "nd"]])
