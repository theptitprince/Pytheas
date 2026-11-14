# ETDEL © 2026 — Phileas ECDIS : calculs d'affichage sur les seules mesures reçues (Set and Drift)
#
# Set and Drift (CID, pages Environment et Sea ; VisionMaster FT ECDIS-E, UG 12-9) : courant déduit par l'ECDIS de
# ses mesures, vecteur fond (GPS : SOG, COG) moins vecteur eau (loch : vitesses longitudinale et transversale sur
# l'eau, rapportées au cap du gyro). Calcul d'affichage de l'ECDIS sur ses mesures, comme le CPA (exception de la
# règle 2 à faire valider, § 6.1) ; le courant vrai du serveur n'est jamais lu (règle 4).
extends RefCounted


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


## Contrôle par assertions (version de débogage) : courant traversier, courant nul, mesure manquante, navire mouillé.
static func controler() -> void:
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
