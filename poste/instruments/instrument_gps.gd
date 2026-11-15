# ETDEL © 2026 — récepteur GPS/DGPS de la cabine (J9a, langage OpenBridge, palette nuit)
#
# Ce que montre un récepteur de passerelle (référence docs/references_visuelles/gps_dgps_navigateur.webp,
# inspiration seulement) : position WGS 84 en degrés et minutes décimales au millième de minute (N/S, E/W), vitesse et
# route fond (SOG au dixième de nœud, COG au dixième de degré ; route sans objet à l'arrêt), heure et date UTC, mode
# de la position (GPS, DGPS) en titre. Mesures du GPS de la fenêtre (0.31.0 : etat.capteur("gps")) : lat, lon en
# degrés ; sog m/s ; cog rad ; utc s depuis 1970 ; qualite 1 GPS, 2 DGPS ; aucune donnée ou qualité nulle : tirets.
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "gps"


## Qualité de la position (0 : pas de position).
func qualite() -> int:
	var q := mesure("qualite")
	return 0 if is_nan(q) else int(q)


## Position valable : latitude et longitude reçues, qualité non nulle (une qualité absente ne l'invalide pas).
func position_valable() -> bool:
	var q := mesure("qualite")
	return not is_nan(mesure("lat")) and not is_nan(mesure("lon")) and (is_nan(q) or q > 0.0)


func titre() -> String:
	return "DGPS" if qualite() == 2 else "GPS"


func texte_latitude() -> String:
	return Style.latitude(mesure("lat")) if position_valable() else Style.TIRETS


func texte_longitude() -> String:
	return Style.longitude(mesure("lon")) if position_valable() else Style.TIRETS


## SOG en nœuds au dixième.
func texte_sog() -> String:
	return Style.chiffres(Unites.noeuds(mesure("sog")), 1) if position_valable() else Style.TIRETS


## COG au dixième de degré (sans objet sous 0,01 m/s).
func texte_cog() -> String:
	return Style.cap_dixieme(mesure("cog")) if position_valable() else Style.TIRETS


## Heure UTC « hh:mm:ss ».
func texte_heure() -> String:
	var utc := mesure("utc")
	if is_nan(utc):
		return Style.TIRETS
	var d := Time.get_datetime_dict_from_unix_time(floori(utc))
	return "%02d:%02d:%02d" % [d["hour"], d["minute"], d["second"]]


## Date UTC « jj/mm/aaaa ».
func texte_date() -> String:
	var utc := mesure("utc")
	if is_nan(utc):
		return Style.TIRETS
	var d := Time.get_datetime_dict_from_unix_time(floori(utc))
	return "%02d/%02d/%04d" % [d["day"], d["month"], d["year"]]


func dessiner(zone: Rect2) -> void:
	var parts: Array[Rect2]
	if zone.size.x >= zone.size.y * 1.3:
		var l := zone.size.x * 0.56
		parts = [Rect2(zone.position, Vector2(l, zone.size.y)),
				Rect2(zone.position.x + l + ECART, zone.position.y, zone.size.x - l - ECART, zone.size.y)]
	else:
		var h := minf(zone.size.y * 0.42, zone.size.x * 0.55)
		parts = [Rect2(zone.position, Vector2(zone.size.x, h)),
				Rect2(zone.position.x, zone.position.y + h + ECART, zone.size.x, zone.size.y - h - ECART)]
	_position(parts[0])
	var cases := grille(parts[1], 4, 2.2, 150.0)
	Style.champ(self, _e, cases[0], "SOG", [[texte_sog(), "kn"]])
	Style.champ(self, _e, cases[1], "COG", [[texte_cog(), ""]])
	Style.champ(self, _e, cases[2], "UTC", [[texte_heure(), ""]])
	Style.champ(self, _e, cases[3], "DATE", [[texte_date(), ""]])


## Bloc de la position : latitude et longitude, alignées à droite (minutes l'une sous l'autre).
func _position(rect: Rect2) -> void:
	Style.boite(self, rect, Style.SECTION, Style.SECTION, 0.0)
	var marge := clampf(rect.size.x * 0.05, 8.0, 18.0)
	Style.texte(self, _e, rect.position + Vector2(marge, 6.0 + Style.TAILLE_ETIQUETTE), "WGS 84",
			Style.TAILLE_ETIQUETTE, Style.TEXTE_SECONDAIRE)
	var haut := rect.size.y - Style.TAILLE_ETIQUETTE - 12.0
	var ligne := haut * 0.5
	var lat := texte_latitude()
	var lon := texte_longitude()
	var echantillon := "000°00.000′ W"
	var taille := Style.taille_ajustee(self, _e, echantillon, minf(ligne * 0.62, 64.0), rect.size.x - 2.0 * marge)
	var x := rect.end.x - marge
	var pas := minf(ligne, taille * 1.45)
	var milieu := rect.position.y + Style.TAILLE_ETIQUETTE + 12.0 + haut * 0.5
	Style.texte_milieu(self, _e, Vector2(x, milieu - pas * 0.5), lat, taille, Style.TEXTE_FORT, 1)
	Style.texte_milieu(self, _e, Vector2(x, milieu + pas * 0.5), lon, taille, Style.TEXTE_FORT, 1)
