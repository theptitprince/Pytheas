# ETDEL © 2026 — éclairage de la vue 3D selon la hauteur du soleil : jour, crépuscule, nuit ; brume ; horizon
#
# Logique d'affichage pure (aucun calcul du monde) : la hauteur et l'azimut vrais du soleil et la visibilité
# météorologique sont publiés par le serveur (état). Seuils des périodes : crépuscule civil jusqu'à −6°, nautique
# jusqu'à −12° (définitions astronomiques usuelles, Bureau des longitudes) ; « jour » à partir de 0°.
# Couleurs et énergies : ESTIME, choix de rendu (réglés à l'œil sur les captures, docs/recherches/j12a_passerelle_3d.md ;
# J8 : horizon de la nuit un peu plus clair que le zénith, pour la silhouette des terres, docs/recherches/j8_scene_3d.md),
# sans prétention photométrique : seule la visibilité des feux (socle/feux.gd) suit une loi physique.
# Brume : densité de brouillard exponentiel de Godot (quantité 1 − exp(−densité·distance)) prise égale au coefficient
# d'extinction de Koschmieder σ = −ln 0,05 / V : à la distance V, le contraste d'un objet tombe à 5 % (OMM).
# Courbure de la Terre : un point à la distance horizontale d est abaissé de d²/(2·R_e), R_e = R/(1 − k) le rayon
# apparent de la Terre avec la réfraction terrestre (k = 0,13 : coefficient de réfraction usuel du rayon lumineux
# en atmosphère standard) ; l'horizon d'une passerelle de hauteur h est alors à √(2·R_e·h) (≈ 2,07·√h milles, proche
# de la formule usuelle 2,08·√h des tables). Même formule dans les shaders (poste/vue3d/courbure.gdshaderinc).
# J8 : lune (position et phase approximatives d'après la date de l'exercice et l'heure de simulation, pour le décor du
# ciel et la lumière de la nuit ; aucun effet sur le monde) : formules de faible précision de l'Astronomical Almanac
# (section D, « low-precision formulae for the Moon's coordinates », précision de 0,3° en longitude et 0,2° en latitude
# écliptiques ; parallaxe horizontale de même), temps sidéral moyen de Greenwich (Meeus 1991, chap. 12) ; fraction
# éclairée (1 − cos ψ)/2, ψ l'élongation Lune-Soleil (Meeus 1991, chap. 48, approximation de l'angle de phase par
# 180° − ψ) ; Soleil de faible précision (Astronomical Almanac, section C) pour l'élongation. La hauteur et l'azimut du
# Soleil restent ceux du serveur ; à reprendre côté serveur avec la marée (J12), qui demande la Lune.
# 0.15.1 (remarque d'ETDEL : la mer « change de couleur si c'est nuageux et venteux ») : météo visuelle publiée par le
# serveur (couverture nuageuse `nuages` de 0 à 1, défaut NUAGES_DEFAUT ; pluie `pluie` de 0 à 1) : `meteo()` grise et
# assombrit le ciel, la lumière directe du soleil passe en lumière diffuse sous un ciel couvert, la mer devient grise.
# Affichage seul ; choix de rendu (ESTIME, réglés sur les captures, docs/recherches/0151_eau_meteo.md).
class_name Ciel
extends RefCounted

const RAYON_TERRE := 6371000.0         # m, rayon moyen (UGGI)
const REFRACTION := 0.13               # coefficient de réfraction terrestre (atmosphère standard)
const KOSCHMIEDER := 2.995732273553991 # −ln 0,05

## 0.15.1 : couverture nuageuse et pluie par défaut (contrat de la météo visuelle : nuages 0,4, pluie 0).
const NUAGES_DEFAUT := 0.4
const PLUIE_DEFAUT := 0.0

## Périodes de la journée.
const JOUR := "jour"
const CREPUSCULE := "crepuscule"
const NUIT := "nuit"


## m : rayon apparent de la Terre (réfraction comprise).
static func rayon_apparent() -> float:
	return RAYON_TERRE / (1.0 - REFRACTION)


## m : abaissement apparent d'un point à `distance` m (horizontale) de l'observateur.
static func abaissement(distance: float) -> float:
	return distance * distance / (2.0 * rayon_apparent())


## m : distance de l'horizon de la mer pour un œil à `hauteur` m.
static func horizon(hauteur: float) -> float:
	return sqrt(2.0 * rayon_apparent() * maxf(hauteur, 0.0))


## Période de la journée pour une hauteur du soleil (rad).
static func periode(hauteur_soleil: float) -> String:
	var degres := rad_to_deg(hauteur_soleil)
	if degres >= 0.0:
		return JOUR
	if degres >= -12.0:
		return CREPUSCULE
	return NUIT


## Densité du brouillard exponentiel (1/m) pour une visibilité `visibilite` m.
static func densite_brume(visibilite: float) -> float:
	return KOSCHMIEDER / maxf(visibilite, 1.0)


## Direction du soleil (vecteur unitaire vers le soleil) dans le repère d'affichage Godot (X Est, Y haut, Z Sud),
## pour une hauteur et un azimut grille (rad).
static func direction_soleil(hauteur: float, azimut_grille: float) -> Vector3:
	var horizontal := cos(hauteur)
	return Vector3(horizontal * sin(azimut_grille), sin(hauteur), -horizontal * cos(azimut_grille))


## Paramètres d'éclairage pour une hauteur du soleil (rad) : énergie du soleil et du ciel, couleurs du zénith, de
## l'horizon, de l'horizon côté soleil, du soleil et de la mer profonde. Interpolés entre des états repères.
static func eclairage(hauteur_soleil: float) -> Dictionary:
	var h := rad_to_deg(hauteur_soleil)
	# États repères (degrés de hauteur du soleil) ; ESTIME, choix de rendu.
	var reperes := [
		{"h": -18.0, "soleil": 0.0, "ciel": 0.05, "zenith": Color(0.004, 0.006, 0.016), "horizon": Color(0.028, 0.034, 0.05),
			"lueur": Color(0.028, 0.034, 0.05), "couleur_soleil": Color(1.0, 0.5, 0.3), "mer": Color(0.003, 0.006, 0.01)},
		{"h": -9.0, "soleil": 0.0, "ciel": 0.08, "zenith": Color(0.02, 0.035, 0.09), "horizon": Color(0.06, 0.07, 0.12),
			"lueur": Color(0.25, 0.14, 0.12), "couleur_soleil": Color(1.0, 0.45, 0.25), "mer": Color(0.01, 0.02, 0.035)},
		{"h": -3.0, "soleil": 0.0, "ciel": 0.25, "zenith": Color(0.08, 0.14, 0.3), "horizon": Color(0.42, 0.33, 0.35),
			"lueur": Color(0.95, 0.5, 0.25), "couleur_soleil": Color(1.0, 0.5, 0.25), "mer": Color(0.02, 0.05, 0.08)},
		{"h": 3.0, "soleil": 0.6, "ciel": 0.55, "zenith": Color(0.2, 0.36, 0.62), "horizon": Color(0.75, 0.65, 0.6),
			"lueur": Color(1.0, 0.68, 0.4), "couleur_soleil": Color(1.0, 0.7, 0.45), "mer": Color(0.03, 0.09, 0.13)},
		{"h": 15.0, "soleil": 1.0, "ciel": 0.9, "zenith": Color(0.2, 0.42, 0.78), "horizon": Color(0.7, 0.8, 0.9),
			"lueur": Color(0.95, 0.92, 0.85), "couleur_soleil": Color(1.0, 0.94, 0.85), "mer": Color(0.03, 0.12, 0.17)},
		{"h": 60.0, "soleil": 1.0, "ciel": 1.0, "zenith": Color(0.16, 0.38, 0.76), "horizon": Color(0.68, 0.79, 0.9),
			"lueur": Color(0.9, 0.92, 0.95), "couleur_soleil": Color(1.0, 0.98, 0.94), "mer": Color(0.03, 0.13, 0.18)},
	]
	if h <= float(reperes[0]["h"]):
		return (reperes[0] as Dictionary).duplicate()
	for k in range(1, reperes.size()):
		var b: Dictionary = reperes[k]
		if h <= float(b["h"]):
			var a: Dictionary = reperes[k - 1]
			var f := (h - float(a["h"])) / (float(b["h"]) - float(a["h"]))
			var resultat := {}
			for cle: String in a:
				if cle == "h":
					continue
				if a[cle] is Color:
					resultat[cle] = (a[cle] as Color).lerp(b[cle], f)
				else:
					resultat[cle] = lerpf(float(a[cle]), float(b[cle]), f)
			return resultat
	return (reperes[-1] as Dictionary).duplicate()


## 0.15.1 : éclairage `lumiere` (eclairage()) modifié par la météo : couverture `nuages` (0 à 1) et `pluie` (0 à 1).
## - `voile` : part du ciel couvert d'une couche uniforme (stratus, 0 à 1), dès 55 % de couverture ou sous la pluie ;
## - soleil : la lumière directe s'efface derrière le voile (diffuse sous un ciel couvert) ;
## - ciel et horizon gris, plus sombres sous la pluie ; mer grise et sombre ; lumière ambiante un peu plus faible.
## Résultat : copie de `lumiere` avec ces valeurs changées, plus `voile`.
static func meteo(lumiere: Dictionary, nuages: float, pluie: float) -> Dictionary:
	var r := lumiere.duplicate()
	var n := clampf(nuages, 0.0, 1.0)
	var p := clampf(pluie, 0.0, 1.0)
	var voile := clampf(maxf(smoothstep(0.55, 0.95, n), p * 0.9), 0.0, 1.0)
	r["voile"] = voile
	r["soleil"] = float(lumiere["soleil"]) * (1.0 - 0.88 * voile) * (1.0 - 0.15 * smoothstep(0.3, 0.6, n) * (1.0 - voile))
	r["ciel"] = float(lumiere["ciel"]) * (1.0 - 0.3 * voile - 0.25 * p)
	var sombre := 1.0 - 0.25 * voile - 0.35 * p
	for cle: String in ["zenith", "horizon", "lueur"]:
		var c: Color = lumiere[cle]
		var l := c.get_luminance()
		# Ciel couvert : gris uniforme, le zénith à peine plus sombre que l'horizon.
		var gris := Color(l, l, l * 1.04) * sombre
		if cle == "zenith":
			var h: Color = lumiere["horizon"]
			var lh := h.get_luminance()
			gris = Color(lh, lh, lh * 1.04) * sombre * 0.82
		r[cle] = c.lerp(gris, voile)
	var mer: Color = lumiere["mer"]
	var lm := mer.get_luminance()
	r["mer"] = mer.lerp(Color(lm * 0.75, lm * 0.95, lm * 0.95) * (1.0 - 0.3 * p), voile)
	return r


## 0.16.0 (J9a, heure d'éclairage changée par l'instructeur) : soleil (hauteur, azimut ; rad) affiché à la fraction
## `fraction` (0 à 1) du fondu de `depart` à `cible` : hauteur interpolée, azimut par le plus court, progression adoucie
## (smoothstep) ; choix d'affichage, sans effet sur le monde.
static func soleil_fondu(depart: Vector2, cible: Vector2, fraction: float) -> Vector2:
	var t := smoothstep(0.0, 1.0, clampf(fraction, 0.0, 1.0))
	return Vector2(lerpf(depart.x, cible.x, t), fposmod(lerp_angle(depart.y, cible.y, t), TAU))


# --- Lune (J8) ----------------------------------------------------------------------------------------------------

const JOUR_JULIEN_UNIX := 2440587.5    # jour julien du 1er janvier 1970 à 0 h UTC
const J2000 := 2451545.0
## Demi-diamètre apparent moyen de la Lune (rad) : 15,5′ (Meeus 1991, chap. 47 : 358 473 400 / (Δ km) secondes).
const DEMI_DIAMETRE_LUNE := 0.004509


## Secondes Unix d'une date ISO 8601 avec fuseau (« 2026-06-21T10:00:00Z », « …+02:00 ») ; NAN si elle est illisible
## ou sans fuseau (même règle que le serveur, pytheas.commun.soleil.lire_date).
static func secondes_unix(texte: String) -> float:
	var t := texte.strip_edges()
	var decalage := 0.0
	if t.ends_with("Z") or t.ends_with("z"):
		t = t.substr(0, t.length() - 1)
	elif t.length() > 6 and (t[t.length() - 6] == "+" or t[t.length() - 6] == "-") and t[t.length() - 3] == ":":
		var heures := t.substr(t.length() - 5, 2)
		var minutes := t.substr(t.length() - 2, 2)
		if not heures.is_valid_int() or not minutes.is_valid_int():
			return NAN
		decalage = (heures.to_int() * 3600.0 + minutes.to_int() * 60.0) * (1.0 if t[t.length() - 6] == "+" else -1.0)
		t = t.substr(0, t.length() - 6)
	else:
		return NAN
	var morceaux := t.split("T")
	if morceaux.size() != 2:
		return NAN
	var date := morceaux[0].split("-")
	var heure := morceaux[1].split(":")
	if date.size() != 3 or heure.size() < 2 or heure.size() > 3:
		return NAN
	for champ: String in [date[0], date[1], date[2], heure[0], heure[1]]:
		if not champ.is_valid_int():
			return NAN
	var secondes := 0.0
	if heure.size() == 3:
		if not heure[2].is_valid_float():
			return NAN
		secondes = heure[2].to_float()
	var jour := {"year": date[0].to_int(), "month": date[1].to_int(), "day": date[2].to_int(),
			"hour": heure[0].to_int(), "minute": heure[1].to_int(), "second": 0}
	if jour["month"] < 1 or jour["month"] > 12 or jour["day"] < 1 or jour["day"] > 31 or jour["hour"] > 23 			or jour["minute"] > 59 or secondes >= 61.0:
		return NAN
	return float(Time.get_unix_time_from_datetime_dict(jour)) + secondes - decalage


## Jour julien (UTC) de secondes Unix.
static func jour_julien(secondes: float) -> float:
	return secondes / 86400.0 + JOUR_JULIEN_UNIX


## Coordonnées écliptiques géocentriques de la Lune (rad) : Vector3(longitude, latitude, parallaxe horizontale).
static func ecliptique_lune(jd: float) -> Vector3:
	var t := (jd - J2000) / 36525.0
	var lam := 218.32 + 481267.881 * t 			+ 6.29 * _sin_d(135.0 + 477198.87 * t) - 1.27 * _sin_d(259.3 - 413335.36 * t) 			+ 0.66 * _sin_d(235.7 + 890534.22 * t) + 0.21 * _sin_d(269.9 + 954397.74 * t) 			- 0.19 * _sin_d(357.5 + 35999.05 * t) - 0.11 * _sin_d(186.5 + 966404.03 * t)
	var beta := 5.13 * _sin_d(93.3 + 483202.02 * t) + 0.28 * _sin_d(228.2 + 960400.89 * t) 			- 0.28 * _sin_d(318.3 + 6003.15 * t) - 0.17 * _sin_d(217.6 - 407332.21 * t)
	var parallaxe := 0.9508 + 0.0518 * _cos_d(135.0 + 477198.87 * t) + 0.0095 * _cos_d(259.3 - 413335.36 * t) 			+ 0.0078 * _cos_d(235.7 + 890534.22 * t) + 0.0028 * _cos_d(269.9 + 954397.74 * t)
	return Vector3(deg_to_rad(fposmod(lam, 360.0)), deg_to_rad(beta), deg_to_rad(parallaxe))


## Longitude écliptique apparente du Soleil (rad), faible précision (0,01°).
static func longitude_soleil(jd: float) -> float:
	var n := jd - J2000
	var l := 280.460 + 0.9856474 * n
	var g := 357.528 + 0.9856003 * n
	return deg_to_rad(fposmod(l + 1.915 * _sin_d(g) + 0.020 * _sin_d(2.0 * g), 360.0))


## Fraction éclairée du disque de la Lune (0 : nouvelle lune, 1 : pleine lune).
static func fraction_eclairee_lune(jd: float) -> float:
	var lune := ecliptique_lune(jd)
	var cos_elongation := cos(lune.y) * cos(lune.x - longitude_soleil(jd))
	return 0.5 * (1.0 - cos_elongation)


## Hauteur (topocentrique, parallaxe comprise, sans réfraction) et azimut vrai (compté du Nord vers l'Est) de la Lune
## (rad), en un lieu (degrés, longitude positive à l'Est) : Vector2(hauteur, azimut).
static func position_lune(jd: float, lat_deg: float, lon_deg: float) -> Vector2:
	var lune := ecliptique_lune(jd)
	var t := (jd - J2000) / 36525.0
	var obliquite := deg_to_rad(23.439291 - 0.0130042 * t)
	var l := cos(lune.y) * cos(lune.x)
	var m := cos(obliquite) * cos(lune.y) * sin(lune.x) - sin(obliquite) * sin(lune.y)
	var n := sin(obliquite) * cos(lune.y) * sin(lune.x) + cos(obliquite) * sin(lune.y)
	var ascension := atan2(m, l)
	var declinaison := asin(clampf(n, -1.0, 1.0))
	var sideral := deg_to_rad(fposmod(280.46061837 + 360.98564736629 * (jd - J2000) + lon_deg, 360.0))
	var angle_horaire := sideral - ascension
	var phi := deg_to_rad(lat_deg)
	var sin_h := sin(phi) * sin(declinaison) + cos(phi) * cos(declinaison) * cos(angle_horaire)
	var hauteur := asin(clampf(sin_h, -1.0, 1.0))
	var azimut := atan2(-cos(declinaison) * sin(angle_horaire),
			sin(declinaison) * cos(phi) - cos(declinaison) * sin(phi) * cos(angle_horaire))
	return Vector2(hauteur - lune.z * cos(hauteur), fposmod(azimut, TAU))


## Éclairement relatif de la lumière de la Lune (0 à 1 : pleine lune haute), pour la nuit de la vue 3D : fraction
## éclairée (loi de phase simplifiée, la pleine lune domine : puissance 1,5, ESTIME) et hauteur (masse d'air).
static func lumiere_lune(hauteur: float, fraction: float) -> float:
	if hauteur <= 0.0:
		return 0.0
	return pow(clampf(fraction, 0.0, 1.0), 1.5) * clampf(sin(hauteur) * 2.5, 0.0, 1.0)


static func _sin_d(degres: float) -> float:
	return sin(deg_to_rad(degres))


static func _cos_d(degres: float) -> float:
	return cos(deg_to_rad(degres))
