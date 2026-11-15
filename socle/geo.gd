# ETDEL © 2026 — géodésie du poste : WGS84 ↔ plan de calcul local (transverse de Mercator) et Lambert Manche du monde, convergence des méridiens
#
# Deux plans, comme geo.py : le plan de calcul local d'une zone (ci-dessous) et le Lambert Manche du monde
# (geo_vers_monde, monde_vers_geo, convergence_monde, en fin de fichier ; cahier § 4.7, § 7.3.1).
#
# Pendant GDScript de pytheas/commun/geo.py (cahier § 4.7) : transverse de Mercator locale de la zone, méridien
# central et latitude d'origine au centre de la zone (lat0, lon0), facteur d'échelle 1, ellipsoïde GRS80, pas de
# fausse origine ; n vers le Nord grille, e vers l'Est (m), nuls au centre. Série de Krüger à l'ordre 6 en n
# (troisième aplatissement), latitude conforme exacte, inversion par la méthode de Newton (Karney 2011) : mêmes
# formules et mêmes constantes que geo.py (écart de l'ordre du nanomètre à quelques dizaines de kilomètres du centre,
# vérifié au millimètre par phileas/tests/test_reseau_0160.gd sur des valeurs calculées par geo.py).
# Convergence γ (rad) : angle du Nord grille par rapport au Nord vrai, γ > 0 quand le Nord grille est à l'Est du Nord
# vrai ; cap grille ψ_g = ψ − γ, ψ cap vrai.
#
# Précision : les float de GDScript sont des doubles, mais Vector2 est en simple précision dans Godot 4.7.2 (24 bits
# de mantisse) : n et e à ±30 km y gardent ~2 mm, une latitude ~0,4 m seulement. Les fonctions *_f64 rendent des
# doubles (PackedFloat64Array) ; les formes en Vector2 (plan_depuis_wgs84, wgs84_depuis_plan) sont des commodités
# d'affichage. Le client réseau se sert des formes *_f64.
#
# Usage : const Geo := preload("res://socle/geo.gd") ; Geo.plan_depuis_wgs84_f64(lat, lon, lat0, lon0) → [n, e].
extends RefCounted

## GRS80 (Moritz 1980, Geodetic Reference System 1980), comme geo.py.
const DEMI_GRAND_AXE_GRS80 := 6378137.0
const APLATISSEMENT_GRS80 := 1.0 / 298.257222101
const ORDRE := 6

static var _pret := false
static var _A := 0.0                          # m, rayon rectifiant × a
static var _e := 0.0                          # première excentricité
static var _alpha := PackedFloat64Array()     # coefficients de la série directe (α1 … α6)
static var _beta := PackedFloat64Array()      # coefficients de la série inverse (β1 … β6)
static var _lat0_cache := NAN                 # dernière latitude d'origine, et son ordonnée depuis l'équateur
static var _ordonnee0_cache := 0.0


# --- Interface ---------------------------------------------------------------------------------------------------

## Latitude, longitude WGS84 (degrés) → [n, e] (m) dans le plan de calcul centré en (lat0, lon0), en doubles.
static func plan_depuis_wgs84_f64(lat: float, lon: float, lat0: float, lon0: float) -> PackedFloat64Array:
	var direct := _direct(deg_to_rad(lat), deg_to_rad(_normaliser_longitude(lon - lon0)))
	return PackedFloat64Array([direct[0] - _ordonnee0(lat0), direct[1]])


## [n, e] (m) du plan de calcul centré en (lat0, lon0) → [latitude, longitude] WGS84 (degrés), en doubles.
static func wgs84_depuis_plan_f64(n: float, e: float, lat0: float, lon0: float) -> PackedFloat64Array:
	_preparer()
	var xi := (n + _ordonnee0(lat0)) / _A
	var eta := e / _A
	var xi_p := xi
	var eta_p := eta
	for j in range(1, ORDRE + 1):
		var deux_j := 2.0 * j
		xi_p -= _beta[j - 1] * sin(deux_j * xi) * cosh(deux_j * eta)
		eta_p -= _beta[j - 1] * cos(deux_j * xi) * sinh(deux_j * eta)
	var tau_p := sin(xi_p) / _hypot(sinh(eta_p), cos(xi_p))
	var dlambda := atan2(sinh(eta_p), cos(xi_p))
	var phi := atan(_tau_geodesique(tau_p))
	return PackedFloat64Array([rad_to_deg(phi), _normaliser_longitude(rad_to_deg(dlambda) + lon0)])


## Convergence des méridiens γ (rad) au point WGS84 (lat, lon) ; γ > 0 : Nord grille à l'Est du Nord vrai.
static func convergence(lat: float, lon: float, lat0: float, lon0: float) -> float:
	return _direct(deg_to_rad(lat), deg_to_rad(_normaliser_longitude(lon - lon0)))[2]


## Commodité d'affichage : Vector2(n, e) (m), en simple précision (≈ 2 mm à 30 km du centre).
static func plan_depuis_wgs84(lat: float, lon: float, lat0: float, lon0: float) -> Vector2:
	var ne := plan_depuis_wgs84_f64(lat, lon, lat0, lon0)
	return Vector2(ne[0], ne[1])


## Commodité d'affichage : Vector2(lat, lon) (degrés), en simple précision (≈ 0,4 m : ne pas s'en servir pour calculer).
static func wgs84_depuis_plan(n: float, e: float, lat0: float, lon0: float) -> Vector2:
	var latlon := wgs84_depuis_plan_f64(n, e, lat0, lon0)
	return Vector2(latlon[0], latlon[1])


## Cap grille ψ_g = ψ − γ (rad), ramené dans [0, 2π[.
static func cap_grille(cap_vrai: float, lat: float, lon: float, lat0: float, lon0: float) -> float:
	return fposmod(cap_vrai - convergence(lat, lon, lat0, lon0), TAU)


# --- Calcul (Karney 2011, comme geo.py) ------------------------------------------------------------------------

## Rayon rectifiant et coefficients α (direct) et β (inverse) de la série de Krüger à l'ordre 6 (Karney C. F. F.
## (2011), Transverse Mercator with an accuracy of a few nanometers, J. Geodesy 85).
static func _preparer() -> void:
	if _pret:
		return
	var f := APLATISSEMENT_GRS80
	var n := f / (2.0 - f)
	var n2 := n * n
	var n3 := n2 * n
	var n4 := n3 * n
	var n5 := n4 * n
	var n6 := n5 * n
	var a_sur_a := (1.0 + n2 / 4.0 + n4 / 64.0 + n6 / 256.0) / (1.0 + n)
	_alpha = PackedFloat64Array([
		n / 2 - 2 * n2 / 3 + 5 * n3 / 16 + 41 * n4 / 180 - 127 * n5 / 288 + 7891 * n6 / 37800,
		13 * n2 / 48 - 3 * n3 / 5 + 557 * n4 / 1440 + 281 * n5 / 630 - 1983433 * n6 / 1935360,
		61 * n3 / 240 - 103 * n4 / 140 + 15061 * n5 / 26880 + 167603 * n6 / 181440,
		49561 * n4 / 161280 - 179 * n5 / 168 + 6601661 * n6 / 7257600,
		34729 * n5 / 80640 - 3418889 * n6 / 1995840,
		212378941 * n6 / 319334400,
	])
	_beta = PackedFloat64Array([
		n / 2 - 2 * n2 / 3 + 37 * n3 / 96 - n4 / 360 - 81 * n5 / 512 + 96199 * n6 / 604800,
		n2 / 48 + n3 / 15 - 437 * n4 / 1440 + 46 * n5 / 105 - 1118711 * n6 / 3870720,
		17 * n3 / 480 - 37 * n4 / 840 - 209 * n5 / 4480 + 5569 * n6 / 90720,
		4397 * n4 / 161280 - 11 * n5 / 504 - 830251 * n6 / 7257600,
		4583 * n5 / 161280 - 108847 * n6 / 3991680,
		20648693 * n6 / 638668800,
	])
	_A = DEMI_GRAND_AXE_GRS80 * a_sur_a
	_e = sqrt(f * (2.0 - f))
	_pret = true


## Ordonnée (depuis l'équateur) de la latitude d'origine lat0 (degrés), gardée pour la dernière lat0 demandée.
static func _ordonnee0(lat0: float) -> float:
	_preparer()
	if lat0 != _lat0_cache:
		_ordonnee0_cache = _direct(deg_to_rad(lat0), 0.0)[0]
		_lat0_cache = lat0
	return _ordonnee0_cache


## τ′ = tan de la latitude conforme, à partir de τ = tan φ.
static func _tau_conforme(tau: float) -> float:
	var sigma := sinh(_e * atanh(_e * tau / _hypot(1.0, tau)))
	return tau * _hypot(1.0, sigma) - sigma * _hypot(1.0, tau)


## Inverse de _tau_conforme par la méthode de Newton (six itérations, comme geo.py).
static func _tau_geodesique(tau_p: float) -> float:
	var e2 := _e * _e
	var tau := tau_p / (1.0 - e2)
	for _i in 6:
		var tau_p_i := _tau_conforme(tau)
		var d_tau := ((tau_p - tau_p_i) / _hypot(1.0, tau_p_i)
				* (1.0 + (1.0 - e2) * tau * tau) / ((1.0 - e2) * _hypot(1.0, tau)))
		tau += d_tau
	return tau


## [ordonnée y depuis l'équateur (m), abscisse x (m), convergence γ (rad)].
static func _direct(phi: float, dlambda: float) -> PackedFloat64Array:
	_preparer()
	var tau_p := _tau_conforme(tan(phi))
	var xi_p := atan2(tau_p, cos(dlambda))
	var eta_p := asinh(sin(dlambda) / _hypot(tau_p, cos(dlambda)))
	var xi := xi_p
	var eta := eta_p
	var p := 1.0
	var q := 0.0
	for j in range(1, ORDRE + 1):
		var deux_j := 2.0 * j
		var a := _alpha[j - 1]
		xi += a * sin(deux_j * xi_p) * cosh(deux_j * eta_p)
		eta += a * cos(deux_j * xi_p) * sinh(deux_j * eta_p)
		p += deux_j * a * cos(deux_j * xi_p) * cosh(deux_j * eta_p)
		q += deux_j * a * sin(deux_j * xi_p) * sinh(deux_j * eta_p)
	var gamma := atan2(tau_p * tan(dlambda), _hypot(1.0, tau_p)) + atan2(q, p)
	return PackedFloat64Array([_A * xi, _A * eta, gamma])


## √(x² + y²) sans débordement (les arguments restent ici de l'ordre de l'unité).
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


## t de Snyder (éq. 15-9) : tan(π/4 − φ/2) corrigé de l'excentricité.
static func _lm_t(phi: float) -> float:
	var s := _lm_e * sin(phi)
	return tan(PI / 4.0 - phi / 2.0) / pow((1.0 - s) / (1.0 + s), _lm_e / 2.0)


static func _lm_m(phi: float) -> float:
	var s := _lm_e * sin(phi)
	return cos(phi) / sqrt(1.0 - s * s)
