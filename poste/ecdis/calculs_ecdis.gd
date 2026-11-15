# ETDEL © 2026 — Phileas ECDIS : calculs d'affichage sur les seules mesures reçues (Set and Drift)
#
# Set and Drift (CID, pages Environment et Sea ; VisionMaster FT ECDIS-E, UG 12-9) : courant déduit par l'ECDIS de
# ses mesures, vecteur fond (GPS : SOG, COG) moins vecteur eau (loch : vitesses longitudinale et transversale sur
# l'eau, rapportées au cap du gyro). Calcul d'affichage de l'ECDIS sur ses mesures, comme le CPA (exception de la
# règle 2 à faire valider, § 6.1) ; le courant vrai du serveur n'est jamais lu (règle 4).
#
# Étape 5 : estime (DR) sur le cap et la vitesse mesurés, écart des positions et des caps des capteurs, géométrie des
# lignes de parallel index et des Clearing Lines (notice 65934012, UG 5-2 à 5-18, 6-8).
extends RefCounted

const Geo := preload("res://socle/geo.gd")
const Dangers := preload("res://poste/ecdis/dangers_ecdis.gd")


## Set (rad vrai, direction vers où porte le courant, [0, 2π[) et drift (m/s) : Vector2(set, drift) ; NAN s'il
## manque une mesure. sog, cog : GPS ; u_eau (avant), v_eau (tribord) : loch, m/s ; cap : gyro, rad vrai. Navire
## arrêté sur le fond (SOG sous 0,01 m/s, sans COG : le GPS n'en donne pas, § 6.2) : vecteur fond nul.
static func set_derive(sog: float, cog: float, u_eau: float, v_eau: float, cap: float) -> Vector2:
	var arrete := is_finite(sog) and sog < 0.01 and not is_finite(cog)
	if not (is_finite(sog) and (is_finite(cog) or arrete) and is_finite(u_eau) and is_finite(v_eau) and is_finite(cap)):
		return Vector2(NAN, NAN)
	var fond := Vector2.ZERO if arrete else Vector2(cos(cog), sin(cog)) * sog       # (Nord, Est)
	var eau := Vector2(u_eau * cos(cap) - v_eau * sin(cap), u_eau * sin(cap) + v_eau * cos(cap))
	var courant := fond - eau
	if courant.length() < 1e-6:
		return Vector2(0.0, 0.0)
	return Vector2(fposmod(atan2(courant.y, courant.x), TAU), courant.length())


## Vitesse de l'estime (UG 6-8 : « own ship's direction and speed » ; navire en stabilisation eau quand la position est
## perdue) : vitesse sur l'eau du loch (u_eau avant, v_eau tribord ; v_eau inconnue : 0) portée au cap du gyro (rad vrai),
## ramenée au Nord grille du plan par la convergence `gamma` ; [n, e] en m/s (doubles) ; NAN sans cap ou sans loch. Ni
## courant ni dérive saisie : l'écart avec la position vraie est le courant subi (estime pure).
static func vitesse_estime(cap_vrai: float, u_eau: float, v_eau: float, gamma: float) -> PackedFloat64Array:
	if not (is_finite(cap_vrai) and is_finite(u_eau) and is_finite(gamma)):
		return PackedFloat64Array([NAN, NAN])
	var v := v_eau if is_finite(v_eau) else 0.0
	var c := cap_vrai - gamma
	return PackedFloat64Array([u_eau * cos(c) - v * sin(c), u_eau * sin(c) + v * cos(c)])


## Position estimée [n, e] (doubles : un Vector2 en simple précision perdrait le mm à quelques km) après `dt` s à la
## vitesse `vitesse` [n, e] (m/s) depuis `position` [n, e].
static func estime(position: PackedFloat64Array, vitesse: PackedFloat64Array, dt: float) -> PackedFloat64Array:
	return PackedFloat64Array([position[0] + vitesse[0] * dt, position[1] + vitesse[1] * dt])


## Écart (m) de deux positions WGS84 (degrés), dans le plan de la zone de centre (lat0, lon0) ; NAN s'il en manque une.
static func ecart_positions(lat1: float, lon1: float, lat2: float, lon2: float, lat0: float, lon0: float) -> float:
	if not (is_finite(lat1) and is_finite(lon1) and is_finite(lat2) and is_finite(lon2)):
		return NAN
	var a := Geo.plan_depuis_wgs84_f64(lat1, lon1, lat0, lon0)
	var b := Geo.plan_depuis_wgs84_f64(lat2, lon2, lat0, lon0)
	return Vector2(a[0] - b[0], a[1] - b[1]).length()


## Écart (rad, de 0 à π) de deux caps ; NAN s'il en manque un.
static func ecart_caps(a: float, b: float) -> float:
	return absf(wrapf(a - b, -PI, PI)) if is_finite(a) and is_finite(b) else NAN


## Ligne de parallel index (UG 5-2, 5-7) : à `distance` m du point O du navire `o` (n, e), parallèle au relèvement grille
## `releve` (rad), du côté tribord (`tribord`) ou bâbord de ce relèvement. Rend [pied (point de la ligne le plus proche de
## O), direction unitaire (n, e)].
static func ligne_index(o: Vector2, releve: float, distance: float, tribord: bool) -> Array:
	var d := Vector2(cos(releve), sin(releve))
	var normale := Vector2(-d.y, d.x)             # tribord de la direction (n, e)
	return [o + normale * distance * (1.0 if tribord else -1.0), d]


## Distance (m) du point `p` à la droite passant par `pied` de direction unitaire `direction`.
static func distance_a_ligne(p: Vector2, pied: Vector2, direction: Vector2) -> float:
	return absf((p - pied).cross(direction))


## Clearing Line (UG 5-11, 5-12) dans le plan (n, e) : `o` origine ; ligne de relèvement (`relevement` vrai : le
## relèvement de l'origine vu du navire, `gamma` convergence) : segment plein de `debut` à `fin` m de l'origine, du côté
## opposé au relèvement (côté du navire) ; ligne de distance : arc de rayon `rayon` m autour de l'origine, de l'azimut
## vrai `debut` à `fin` (rad, sens des aiguilles d'une montre). Polyligne (arc : un point tous les 2° au plus).
static func polyligne_degagement(o: Vector2, distance: bool, relevement: float, rayon: float, debut: float, fin: float,
		gamma: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	if not distance:
		var d := Vector2(cos(relevement - gamma), sin(relevement - gamma))
		points.append(o - d * debut)
		points.append(o - d * fin)
		return points
	var etendue := fposmod(fin - debut, TAU)
	if etendue < 1e-9:
		etendue = TAU
	var n := maxi(2, ceili(etendue / deg_to_rad(2.0)) + 1)
	for k in n:
		var a := debut - gamma + etendue * k / (n - 1)
		points.append(o + Vector2(cos(a), sin(a)) * rayon)
	return points


## Région de sécurité (polygone convexe, n, e) qui touche la polyligne `ligne` (UG 5-18 : une Clearing Line surveillée
## devient un danger de la carte quand la région la coupe).
static func region_coupe(region: PackedVector2Array, ligne: PackedVector2Array) -> bool:
	if region.size() < 3:
		return false
	for k in ligne.size() - 1:
		if Dangers.convexes_se_coupent(region, PackedVector2Array([ligne[k], ligne[k + 1]])):
			return true
	return false


## Contrôle par assertions (version de débogage) : courant traversier, courant nul, mesure manquante, navire mouillé ;
## estime, écarts, lignes de parallel index, Clearing Lines.
static func controler() -> void:
	# Vector2 en simple précision : tolérances au mm. Estime : cap vrai 090, γ = 0, 6 nœuds sur l'eau, 5 min : 926 m vers l'Est ; dérive de 0,5 m/s sur tribord : vers le
	# Sud ; γ = 1° : route grille 089°.
	var six := 6.0 * 1852.0 / 3600.0
	var v_dr := vitesse_estime(PI / 2.0, six, 0.0, 0.0)
	var p_dr := estime(PackedFloat64Array([100.0, 200.0]), v_dr, 300.0)
	assert(absf(p_dr[0] - 100.0) < 1e-9 and absf(p_dr[1] - 200.0 - 926.0) < 1e-9, "estime Est")
	# 3 000 pas de 0,1 s à 30 km du centre : la somme garde le mm.
	var p := PackedFloat64Array([30000.0, 30000.0])
	for k in 3000:
		p = estime(p, v_dr, 0.1)
	assert(absf(p[1] - 30000.0 - 926.0) < 1e-6, "estime cumulée")
	assert(vitesse_estime(PI / 2.0, six, 0.5, 0.0)[0] < -0.499, "estime avec dérive")
	assert(absf(rad_to_deg(atan2(vitesse_estime(PI / 2.0, six, 0.0, deg_to_rad(1.0))[1],
			vitesse_estime(PI / 2.0, six, 0.0, deg_to_rad(1.0))[0])) - 89.0) < 1e-9, "estime γ")
	assert(is_nan(vitesse_estime(NAN, six, 0.0, 0.0)[0]), "estime sans cap")
	# Écarts : 0,001° de latitude ≈ 111 m ; caps 359° et 3° : 4°.
	var ecart := ecart_positions(46.0, -6.0, 46.001, -6.0, 46.0, -6.0)
	assert(ecart > 110.0 and ecart < 112.0, "écart des positions")
	assert(absf(rad_to_deg(ecart_caps(deg_to_rad(359.0), deg_to_rad(3.0))) - 4.0) < 1e-9, "écart des caps")
	# Parallel index : relèvement 000, 0,5 NM sur tribord : la ligne passe à 926 m à l'Est de O, à 926 m de O ; un point à
	# 1 852 m à l'Est de O est à 926 m de la ligne.
	var o := Vector2(1000.0, 2000.0)
	var l := ligne_index(o, 0.0, 926.0, true)
	assert((l[0] as Vector2).distance_to(Vector2(1000.0, 2926.0)) < 1e-3, "parallel index tribord")
	assert(absf(distance_a_ligne(o, l[0], l[1]) - 926.0) < 1e-3, "distance de O à la ligne")
	assert(absf(distance_a_ligne(o + Vector2(0.0, 1852.0), l[0], l[1]) - 926.0) < 1e-3, "distance d'un point à la ligne")
	assert((ligne_index(o, PI / 4.0, 100.0, false)[0] as Vector2).distance_to(o + Vector2(70.7107, -70.7107)) < 1e-3,
			"parallel index bâbord")
	# Clearing Line de relèvement 000 (origine au Nord du navire) : segment plein au Sud de l'origine, de 185 à 1 852 m ;
	# une région qui chevauche l'axe le coupe, une région à 50 m à l'Est ne le coupe pas.
	var cl := polyligne_degagement(o, false, 0.0, 0.0, 185.0, 1852.0, 0.0)
	assert(cl[0].distance_to(o - Vector2(185.0, 0.0)) < 1e-3 and cl[1].distance_to(o - Vector2(1852.0, 0.0)) < 1e-3,
			"Clearing Line de relèvement")
	var region := PackedVector2Array([o + Vector2(-600, -20), o + Vector2(-600, 20), o + Vector2(-700, 20),
			o + Vector2(-700, -20)])
	assert(region_coupe(region, cl), "région qui coupe la ligne")
	for k in region.size():
		region[k] += Vector2(0.0, 70.0)
	assert(not region_coupe(region, cl), "région à côté de la ligne")
	# Ligne de distance : demi-cercle de 1 NM du 090 au 270 par le Sud ; le point au Sud à 1 852 m est sur l'arc.
	var arc := polyligne_degagement(o, true, 0.0, 1852.0, PI / 2.0, 3.0 * PI / 2.0, 0.0)
	assert(arc[0].distance_to(o + Vector2(0.0, 1852.0)) < 1e-2 and arc[arc.size() - 1].distance_to(o - Vector2(0.0, 1852.0))
			< 1e-2, "arc : extrémités")
	assert(arc[arc.size() / 2].distance_to(o - Vector2(1852.0, 0.0)) < 1e-2, "arc : par le Sud")
	# Cap au Nord à 5 m/s sur l'eau, porté à l'Est : fond au 045 à 5√2 m/s → courant de 5 m/s vers l'Est.
	var r := set_derive(5.0 * sqrt(2.0), PI / 4.0, 5.0, 0.0, 0.0)
	assert(is_equal_approx(r.x, PI / 2.0) and is_equal_approx(r.y, 5.0), "Set and Drift traversier")
	# Cap à l'Est, dérive de 1 m/s sur tribord dans l'eau, fond égal à l'eau : courant nul.
	var cap := PI / 2.0
	r = set_derive(sqrt(26.0), cap + atan2(1.0, 5.0), 5.0, 1.0, cap)
	assert(r.y < 1e-6, "courant nul")
	assert(is_nan(set_derive(5.0, 0.0, NAN, 0.0, 0.0).x), "loch absent")
	# Mouillé cap au Nord dans 2 nœuds de courant portant au Sud : SOG nulle sans COG, eau 2 nœuds sur l'avant.
	var deux_noeuds := 2.0 * 1852.0 / 3600.0
	r = set_derive(0.0, NAN, deux_noeuds, 0.0, 0.0)
	assert(is_equal_approx(r.x, PI) and is_equal_approx(r.y, deux_noeuds), "navire mouillé dans le courant")
