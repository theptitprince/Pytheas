# ETDEL © 2026 — outil hors jeu : contrôle de l'orientation des étoiles de la vue 3D contre l'almanach de l'USNO
#
#   godot --headless --path phileas --script res://outils/verifier_etoiles.gd
#
# Rade du Havre (49,48° N, 0,10° E), 16/12/2026, 23 h UTC : le catalogue tourné comme dans la vue (vue3d/etoiles.gd) doit
# tomber sur les hauteurs et azimuts de l'USNO (https://aa.usno.navy.mil/api/celnav, lu le 16/12/2026), placés dans la
# scène par la fonction du soleil et de la lune (socle/ciel.gd) : ciel ni retourné ni décalé de la convergence.
# Tolérance 0,02°, celle de Pytheas (tests/noyau/test_etoiles.py). Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Etoiles := preload("res://poste/vue3d/etoiles.gd")
const Ciel := preload("res://socle/ciel.gd")

## pytheas.commun.etoiles.orientation_ciel à cette date et en ce lieu.
const CIEL := Quaternion(-0.060298, -0.341408, -0.924296, 0.159627)
const CONVERGENCE := 1.076                 # degrés, au Havre
## [nom, ascension droite, déclinaison J2000, hauteur, azimut vrai] (degrés)
const REFERENCE := [
	["Polaire", 37.9463, 89.2641, 50.047274, 359.615974],
	["Sirius", 101.2872, -16.7161, 18.346145, 148.803572],
	["Véga", 279.2346, 38.7837, 1.86797, 337.969387],
	["Dubhe", 165.9323, 61.7510, 39.661898, 37.940328],
]


func _init() -> void:
	var fautes := 0
	var etoiles := Etoiles.new()
	var directions: PackedVector3Array = etoiles.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var gamma := deg_to_rad(CONVERGENCE)
	var base := Etoiles.orientation(CIEL, gamma)
	for r: Array in REFERENCE:
		var ad := deg_to_rad(r[1])
		var dec := deg_to_rad(r[2])
		var equatoriale := Vector3(cos(dec) * cos(ad), cos(dec) * sin(ad), sin(dec))
		var au_catalogue := false
		for d in directions:
			au_catalogue = au_catalogue or d.distance_to(equatoriale) < 2.0e-5
		var attendue := Ciel.direction_soleil(deg_to_rad(r[3]), deg_to_rad(r[4]) - gamma)
		var ecart := rad_to_deg((base * equatoriale).distance_to(attendue))
		print("%s : écart %.4f°%s" % [r[0], ecart, "" if au_catalogue else ", absente du catalogue"])
		if ecart > 0.02 or not au_catalogue:
			fautes += 1
	print("verifier_etoiles : %d étoiles au catalogue, %d fautes ; %s" % [directions.size(), fautes,
			"conforme" if fautes == 0 else "NON CONFORME"])
	etoiles.free()
	quit(0 if fautes == 0 else 1)
