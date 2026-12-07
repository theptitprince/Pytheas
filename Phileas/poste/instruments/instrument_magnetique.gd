# ETDEL © 2026 — répétiteur du compas magnétique de la cabine (J9a, langage OpenBridge, palette nuit)
#
# Répétiteur d'un compas magnétique à capteur électronique (de type fluxgate ; référence
# docs/references_visuelles/repetiteur_compas_magnetique.png, inspiration seulement) : rose « cap en haut », cap compas
# Cc au demi-degré (cap lu sur la rose : cap vrai − déclinaison − déviation, calculé par le serveur), déviation d et
# déclinaison D au dixième de degré, Est ou Ouest (W), comme les montre un compas électronique où elles sont
# enregistrées. Mesures etat.mesures["magnetique"] : cap, deviation, declinaison (rad ; > 0 Est).
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "magnetique"


func titre() -> String:
	return "MAG COMPASS"


func texte_cap() -> String:
	return Style.cap_demi_degre(mesure("cap"))


## Angle Est/Ouest au dixième de degré : « 1.2° E », « 0.6° W », « 0.0° » ; NAN : tirets.
static func texte_est_ouest(angle: float) -> String:
	if is_nan(angle):
		return Style.TIRETS
	var degres := rad_to_deg(angle)
	var texte := Style.chiffres(absf(degres), 1) + "°"
	if absf(degres) < 0.05:
		return texte
	return texte + (" E" if degres > 0.0 else " W")


func dessiner(zone: Rect2) -> void:
	var parts := decouper(zone, 0.64)
	var cadran := parts[0]
	var centre := cadran.get_center()
	var rayon := minf(cadran.size.x, cadran.size.y) * 0.5 - 2.0
	Style.rose(self, _e, centre, rayon, mesure("cap"))
	var anneau := clampf(rayon * 0.2, 18.0, 46.0)
	var interieur := rayon - anneau - clampf(rayon * 0.085, 10.0, 20.0) * 2.0
	Style.navire_dessus(self, centre, interieur * 0.8, interieur * 0.24, -PI * 0.5, Style.GRADUATION, Style.SECTION)
	var cases := grille(parts[1], 3, 2.2, 150.0)
	Style.champ(self, _e, cases[0], "HDG", [[texte_cap(), ""]], 56.0)
	Style.champ(self, _e, cases[1], "DEV", [[texte_est_ouest(mesure("deviation")), ""]])
	Style.champ(self, _e, cases[2], "VAR", [[texte_est_ouest(mesure("declinaison")), ""]])
