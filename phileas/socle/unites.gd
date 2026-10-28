# ETDEL © 2026 — unités et textes de l'affichage marin : nœuds, degrés, milles, encablures, positions, heure
#
# Le serveur échange tout en SI (m, m/s, rad, rad/s, tr/s ; protocole v0) ; seul l'affichage passe
# aux unités marines (§ 4.7). Toutes les conversions et mises en forme du poste sont ici.
#
# Écriture française : virgule décimale, jamais de « −0 » ; caps et relèvements sur trois chiffres
# dans [0, 360[ (« 005,3° ») ; positions en degrés et minutes décimales (« 46°12,345'N 006°01,234'W »).
# Les arrondis se font sur des entiers (dixièmes de degré, millièmes de minute) avant la mise en
# forme, pour qu'aucun affichage ne montre « 360,0° » ni « 60,000' ».
# Une grandeur sans objet (NaN, null du protocole : route fond à l'arrêt) s'écrit avec des tirets.
class_name Unites
extends RefCounted

## Mille marin international, en mètres (BIPM, brochure SI, 9e édition 2019, tableau 8).
const METRES_PAR_MILLE := 1852.0
## Encablure : 0,1 mille (usage de la marine retenu par Pytheas, contrat J1b § 3.6).
const METRES_PAR_ENCABLURE := 185.2
## Nœud : un mille par heure, en m/s.
const METRES_PAR_SECONDE_PAR_NOEUD := 1852.0 / 3600.0


# --- Conversions -----------------------------------------------------------------------------

## Vitesse en nœuds d'une vitesse en m/s.
static func noeuds(vitesse: float) -> float:
	return vitesse / METRES_PAR_SECONDE_PAR_NOEUD


## Angle en degrés ramené dans [0, 360[ (caps, routes, relèvements), d'un angle en radians.
static func degres_0_360(angle: float) -> float:
	var degres := fposmod(rad_to_deg(angle), 360.0)
	return 0.0 if degres >= 360.0 else degres


## Taux de giration en °/min d'une vitesse de lacet en rad/s (r > 0 : abattée sur tribord).
static func degres_par_minute(r: float) -> float:
	return rad_to_deg(r) * 60.0


## Régime en tr/min d'un régime en tr/s.
static func tours_par_minute(regime: float) -> float:
	return regime * 60.0


## Régime en tr/s d'un régime en tr/min.
static func tours_par_seconde(regime_tr_min: float) -> float:
	return regime_tr_min / 60.0


## Distance en milles d'une distance en mètres.
static func milles(distance: float) -> float:
	return distance / METRES_PAR_MILLE


## Distance en encablures d'une distance en mètres.
static func encablures(distance: float) -> float:
	return distance / METRES_PAR_ENCABLURE


# --- Textes ----------------------------------------------------------------------------------

## Nombre avec `decimales` chiffres après la virgule décimale ; jamais « −0 ». NaN : « --- ».
static func nombre(valeur: float, decimales: int) -> String:
	if is_nan(valeur) or is_inf(valeur):
		return "---"
	var unite := pow(10.0, -decimales)
	if absf(valeur) < 0.5 * unite:
		valeur = 0.0
	var texte := ("%." + str(decimales) + "f") % valeur
	return texte.replace(".", ",")


## Cap, route ou relèvement (rad) : « 005,3° », dans [0, 360[ ; NaN : « ---,-° ».
static func texte_cap(angle: float) -> String:
	if is_nan(angle) or is_inf(angle):
		return "---,-°"
	var dixiemes := posmod(roundi(degres_0_360(angle) * 10.0), 3600)
	return "%03d,%d°" % [int(dixiemes / 10.0), dixiemes % 10]


## Vitesse (m/s) en nœuds : « 10,0 nd ».
static func texte_vitesse(vitesse: float) -> String:
	return nombre(noeuds(vitesse), 1) + " nd"


## Taux de giration (rad/s) : « 12,5 °/min Td » (r > 0, abattée sur tribord), « Bd » sur bâbord.
static func texte_giration(r: float) -> String:
	var valeur := degres_par_minute(r)
	return nombre(absf(valeur), 1) + " °/min" + _bord(valeur, 1)


## Gîte (rad, > 0 sur tribord, J3) au dixième de degré, comme un clinomètre : « 3,2° Td », « 0,7° Bd », « 0,0° ».
static func texte_gite(gite: float) -> String:
	var valeur := rad_to_deg(gite)
	return nombre(absf(valeur), 1) + "°" + _bord(valeur, 1)


## Angle de barre (rad) au degré, comme un axiomètre (demande d'ETDEL, 0.6.0) : « 10° Td » (δ > 0 : barre à tribord),
## « 10° Bd », « 0° ».
static func texte_barre(barre: float) -> String:
	var valeur := rad_to_deg(barre)
	return nombre(absf(valeur), 0) + "°" + _bord(valeur, 0)


## Régime (tr/s) en tr/min : « 55,3 tr/min ».
static func texte_regime(regime: float) -> String:
	return nombre(tours_par_minute(regime), 1) + " tr/min"


## Propulseur latéral (fraction du régime maximal, > 0 : l'étrave vers tribord) en pour cent : « 30 % Td »,
## « 20 % Bd », « 0 % ».
static func texte_propulseur(fraction: float) -> String:
	var pour_cent := fraction * 100.0
	return nombre(absf(pour_cent), 0) + " %" + _bord(pour_cent, 0)


## Pas d'une hélice à pas variable (fraction du pas maximal en avant, P_D_max) en pour cent : « 75 % » ; un pas
## négatif (marche arrière, J4) garde son signe : « −40 % ». NaN : « --- % ».
static func texte_pas(fraction: float) -> String:
	return pour_cent(fraction) + " %"


## Fraction en pour cent, sans unité, à l'unité : « 75 », « −40 » (signe moins typographique), « --- » pour NaN.
static func pour_cent(fraction: float) -> String:
	var texte := nombre(fraction * 100.0, 0)
	return "−" + texte.substr(1) if texte.begins_with("-") and texte != "---" else texte


## Puissance (kW) à l'unité, milliers séparés par une espace insécable : « 9 870 kW » ; NaN : « --- kW ».
static func texte_puissance(kilowatts: float) -> String:
	var texte := nombre(kilowatts, 0)
	if texte == "---":
		return texte + " kW"
	var signe := "−" if texte.begins_with("-") else ""
	var chiffres := texte.trim_prefix("-")
	var groupes := PackedStringArray()
	while chiffres.length() > 3:
		groupes.insert(0, chiffres.right(3))
		chiffres = chiffres.left(chiffres.length() - 3)
	groupes.insert(0, chiffres)
	return signe + " ".join(groupes) + " kW"


## Distance (m) : en milles à partir d'un mille (« 1,25 M »), en encablures en dessous (« 4,6 enc »).
static func texte_distance(distance: float) -> String:
	if is_nan(distance) or is_inf(distance):
		return "---"
	if absf(distance) >= METRES_PAR_MILLE:
		return nombre(milles(distance), 2) + " M"
	return nombre(encablures(distance), 1) + " enc"


## Latitude (degrés décimaux WGS84) : « 46°12,345'N ».
static func texte_latitude(lat: float) -> String:
	return _degres_minutes(lat, 2, "N", "S")


## Longitude (degrés décimaux WGS84) : « 006°01,234'W ».
static func texte_longitude(lon: float) -> String:
	return _degres_minutes(lon, 3, "E", "W")


## Position WGS84 : « 46°12,345'N 006°01,234'W ».
static func texte_position(lat: float, lon: float) -> String:
	return texte_latitude(lat) + " " + texte_longitude(lon)


## Heure de simulation (s depuis le début de l'exercice) : « hh:mm:ss », heures au-delà de 24 comprises.
static func texte_heure(secondes: float) -> String:
	if is_nan(secondes) or is_inf(secondes) or secondes < 0.0:
		return "--:--:--"
	var total := floori(secondes)
	var heures := floori(total / 3600.0)
	var minutes := floori((total - heures * 3600) / 60.0)
	return "%02d:%02d:%02d" % [heures, minutes, total - heures * 3600 - minutes * 60]


# --- Aides -----------------------------------------------------------------------------------

## Suffixe de bord d'une valeur signée (> 0 : tribord) : « Td », « Bd », ou rien si elle s'affiche nulle.
static func _bord(valeur: float, decimales: int) -> String:
	if absf(valeur) < 0.5 * pow(10.0, -decimales):
		return ""
	return " Td" if valeur > 0.0 else " Bd"


## Degrés et minutes décimales au millième de minute ; hémisphère par le signe (0 : positif).
static func _degres_minutes(valeur: float, chiffres_degres: int, positif: String, negatif: String) -> String:
	if is_nan(valeur) or is_inf(valeur):
		return "--°--,---'" + positif
	var milliemes := roundi(absf(valeur) * 60000.0)   # millièmes de minute
	var degres := floori(milliemes / 60000.0)
	var reste := milliemes - degres * 60000
	var hemisphere := positif if valeur >= 0.0 or milliemes == 0 else negatif
	var format := "%0" + str(chiffres_degres) + "d°%02d,%03d'"
	return format % [degres, floori(reste / 1000.0), reste % 1000] + hemisphere
