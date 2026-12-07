# ETDEL © 2026 — répétiteur de gyrocompas de la cabine (J9a, langage OpenBridge, palette nuit)
#
# Rose graduée « cap en haut » (ligne de foi fixe), cap vrai au dixième de degré, et taux de giration en °/min sur un
# arc au-dessus du navire vu de dessus, au centre de la rose (idée de docs/references_visuelles/
# conning_integre_idees_giration_entouree.png, entourée par ETDEL ; inspiration seulement). Abréviations de
# l'IEC 62288 (HDG, ROT). Mesures du gyro de la fenêtre (0.31.0 : etat.capteur("gyro")) : cap (rad vrai), rot
# (rad/s, > 0 : abattée sur tribord).
# Échelle de l'arc de giration : 30, 60, 120 ou 300 °/min, la plus petite qui contient la valeur (on ne redescend
# qu'en dessous de 80 % de l'échelle inférieure, pour que l'échelle ne batte pas).
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "gyro"
const ECHELLES_GIRATION: Array[float] = [30.0, 60.0, 120.0, 300.0]   # °/min

var _echelle_giration := ECHELLES_GIRATION[0]


func titre() -> String:
	return "GYRO"


## Taux de giration en °/min (NAN sans mesure).
func giration() -> float:
	return Unites.degres_par_minute(mesure("rot"))


func texte_cap() -> String:
	return Style.cap_dixieme(mesure("cap"))


func texte_giration() -> String:
	return Style.chiffres(absf(giration()), 1)


## Échelle de l'arc de giration (°/min), mise à jour avec la valeur.
func echelle_giration() -> float:
	var g := absf(giration())
	if is_nan(g):
		return _echelle_giration
	var i := ECHELLES_GIRATION.find(_echelle_giration)
	while i < ECHELLES_GIRATION.size() - 1 and g > ECHELLES_GIRATION[i]:
		i += 1
	while i > 0 and g < 0.8 * ECHELLES_GIRATION[i - 1]:
		i -= 1
	_echelle_giration = ECHELLES_GIRATION[i]
	return _echelle_giration


func dessiner(zone: Rect2) -> void:
	var parts := decouper(zone, 0.64)
	var cadran := parts[0]
	var centre := cadran.get_center()
	var rayon := minf(cadran.size.x, cadran.size.y) * 0.5 - 2.0
	var cap := mesure("cap")
	Style.rose(self, _e, centre, rayon, cap)
	var anneau := clampf(rayon * 0.2, 18.0, 46.0)
	var interieur := rayon - anneau - clampf(rayon * 0.085, 10.0, 20.0) * 2.0
	var centre_navire := centre + Vector2(0.0, interieur * 0.18)
	Style.navire_dessus(self, centre_navire, interieur * 0.98, interieur * 0.3, -PI * 0.5, Style.GRADUATION,
			Style.SECTION)
	Style.arc_giration(self, _e, centre_navire, interieur * 0.78, giration(), echelle_giration())
	var g := giration()
	var cases := grille(parts[1], 2, 2.0, 160.0)
	Style.champ(self, _e, cases[0], "HDG", [[texte_cap(), ""]], 56.0)
	Style.champ(self, _e, cases[1], "ROT", [[texte_giration(), ("°/min " + Style.bord(g, 1)).strip_edges(),
			Style.couleur_bord(g, 1)]], 56.0)
