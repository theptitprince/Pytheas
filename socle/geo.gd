# ETDEL © 2026 — géodésie du poste : WGS84 ↔ Lambert Manche, plan de calcul de toutes les zones, convergence des méridiens
#
# Pendant GDScript de pytheas/commun/geo.py (cahier § 4.7, § 7.3.1) : geo_vers_monde, monde_vers_geo et
# convergence_monde, en (x, y) du Lambert Manche ; une zone les emploie en (n, e) = (y, x) (Protocole.Zone).
# Convergence γ (rad) : angle du Nord grille par rapport au Nord vrai, γ > 0 quand le Nord grille est à l'Est du Nord
# vrai ; cap grille ψ_g = ψ − γ, ψ cap vrai.
#
# Usage : const Geo := preload("res://socle/geo.gd") ; Geo.geo_vers_monde(lat, lon) → [x, y].
extends RefCounted


## √(x² + y²) sans débordement.
static func _hypot(x: float, y: float) -> float:
	var ax := absf(x)
	var ay := absf(y)
	var m := maxf(ax, ay)
	if m == 0.0:
		return 0.0
	var rx := ax / m
	var ry := ay / m
	return m * sqrt(rx * rx + ry * ry)


static func _normaliser_longitude(lon: float) -> float:
	return fposmod(lon + 180.0, 360.0) - 180.0


# --- Lambert Manche : plan du monde (cahier § 4.7, § 7.3.1) -----------------------------------------------------
# Pendant de geo_vers_monde, monde_vers_geo et convergence de geo.py : conique conforme de Lambert à deux parallèles
# sur l'ellipsoïde WGS84, un seul plan pour toute la Manche. Mêmes paramètres que la définition PROJ du § 7.3.1 :
#   +proj=lcc +lat_0=49.75 +lon_0=-1.3333333333 +lat_1=48.8333333333 +lat_2=50.6666666667
#   +x_0=500000 +y_0=500000 +datum=WGS84 +units=m
# Formules : Snyder J. P. (1987), Map Projections — A Working Manual, USGS PP 1395, éq. 15-1 à 15-11 et 7-9.
# Coordonnées : x vers l'Est, y vers le Nord grille (m), positives sur toute la région. Doubles seulement : à 500 km
# de l'origine, un Vector2 ne garderait que 6 cm. Contrôlé contre geo.py par outils/verifier_geo.gd.
const DEMI_GRAND_AXE_WGS84 := 6378137.0
const APLATISSEMENT_WGS84 := 1.0 / 298.257223563   # NIMA TR8350.2 (WGS84)
const LM_LAT0 := 49.75
const LM_LON0 := -1.3333333333
const LM_LAT1 := 48.8333333333
const LM_LAT2 := 50.6666666667
const LM_X0 := 500000.0
const LM_Y0 := 500000.0

static var _lm_e := sqrt(APLATISSEMENT_WGS84 * (2.0 - APLATISSEMENT_WGS84))
static var _lm_n := (log(_lm_m(deg_to_rad(LM_LAT1)) / _lm_m(deg_to_rad(LM_LAT2)))
		/ log(_lm_t(deg_to_rad(LM_LAT1)) / _lm_t(deg_to_rad(LM_LAT2))))   # constante du cône
static var _lm_af := (DEMI_GRAND_AXE_WGS84 * _lm_m(deg_to_rad(LM_LAT1))
		/ (_lm_n * pow(_lm_t(deg_to_rad(LM_LAT1)), _lm_n)))
static var _lm_rho0 := _lm_af * pow(_lm_t(deg_to_rad(LM_LAT0)), _lm_n)   # rayon du parallèle d'origine


## Latitude, longitude WGS84 (degrés) → [x, y] (m) du Lambert Manche, en doubles.
static func geo_vers_monde(lat: float, lon: float) -> PackedFloat64Array:
	var rho := _lm_af * pow(_lm_t(deg_to_rad(lat)), _lm_n)
	var theta := _lm_n * deg_to_rad(_normaliser_longitude(lon - LM_LON0))
	return PackedFloat64Array([LM_X0 + rho * sin(theta), LM_Y0 + _lm_rho0 - rho * cos(theta)])


## [x, y] (m) du Lambert Manche → [latitude, longitude] WGS84 (degrés), en doubles.
static func monde_vers_geo(x: float, y: float) -> PackedFloat64Array:
	var dx := x - LM_X0                    # depuis le sommet du cône : dx vers l'Est, dy vers le Sud grille
	var dy := _lm_rho0 - (y - LM_Y0)
	var t := pow(_hypot(dx, dy) / _lm_af, 1.0 / _lm_n)
	var phi := PI / 2.0 - 2.0 * atan(t)
	for _i in 6:   # point fixe de l'éq. 7-9 : l'erreur est divisée par plus de 100 à chaque tour (≈ e²·cos² φ)
		var s := _lm_e * sin(phi)
		phi = PI / 2.0 - 2.0 * atan(t * pow((1.0 - s) / (1.0 + s), _lm_e / 2.0))
	return PackedFloat64Array([rad_to_deg(phi), _normaliser_longitude(rad_to_deg(atan2(dx, dy) / _lm_n) + LM_LON0)])


## Convergence γ (rad, comme convergence ci-dessus ; geo.py la rend en degrés) au point (x, y) du Lambert Manche ;
## γ > 0 : Nord grille à l'Est du Nord vrai. γ = n·(λ − λ0) : c'est l'angle polaire au sommet du cône.
static func convergence_monde(x: float, y: float) -> float:
	return atan2(x - LM_X0, _lm_rho0 - (y - LM_Y0))


## Rotation d'affichage (rad) qui met le Nord vrai en haut d'un écran en plan Lambert : γ au centre (x, y) de la vue,
## arrondie à PAS_ROTATION_NORD pour que le fond S-57 ne se redessine qu'au changement de palier. Seule source,
## appelée par l'ECDIS et la carte de l'instructeur : les deux écrans tournent ensemble. Vue Godot : rotation = +γ.
const PAS_ROTATION_NORD := 0.05 * PI / 180.0   # 0,05° : erreur d'arrondi ≤ 0,025°, sous la lecture d'un trait (chiffrage nord_vrai)

static func rotation_nord_vrai(x: float, y: float) -> float:
	return snappedf(convergence_monde(x, y), PAS_ROTATION_NORD)


## t de Snyder (éq. 15-9) : tan(π/4 − φ/2) corrigé de l'excentricité.
static func _lm_t(phi: float) -> float:
	var s := _lm_e * sin(phi)
	return tan(PI / 4.0 - phi / 2.0) / pow((1.0 - s) / (1.0 + s), _lm_e / 2.0)


static func _lm_m(phi: float) -> float:
	var s := _lm_e * sin(phi)
	return cos(phi) / sqrt(1.0 - s * s)
