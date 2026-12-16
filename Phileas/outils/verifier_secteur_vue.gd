# ETDEL © 2026 — outil hors jeu : contrôle du secteur annoncé (onglet VIEW, carte de l'instructeur) contre la vue 3D
#
#   godot --headless --path phileas --script res://outils/verifier_secteur_vue.gd
#
# Pour plusieurs vues (libre, placée par la cabine), champs, regards et formats de fenêtre : les gisements des bords
# gauche et droit de l'image, mesurés à travers la vraie caméra de la passerelle 3D (unproject_position de points de
# l'horizon), doivent être ceux qu'annoncent l'onglet VIEW d'une autre fenêtre et le poste instructeur, qui ne savent
# que la vue relayée par le serveur (poste/vue3d/panorama.gd, docs/50_postes.md § 11.2). Code de sortie : 0 si tout
# passe, 1 sinon.
extends SceneTree

const Passerelle := preload("res://poste/passerelle_3d.gd")
const OngletVue := preload("res://poste/conning/onglet_vue.gd")
const RegardsVues := preload("res://instructeur/regards_vues.gd")
const Protocole := preload("res://reseau/protocole.gd")

const TOLERANCE := 0.1                  # degrés
const FORMATS := {"16:9": Vector2(1600, 900), "4:3": Vector2(1024, 768), "portrait": Vector2(900, 1600),
		"vue et conning": Vector2(1600, 630)}
## Écran 27 pouces à 0,7 m de l'œil (cabine d'exemple) : de face, et tourné de 23,1° sur bâbord.
const ECRAN := {"ecran": 0, "azimut": 0.0, "gauche": -0.42715, "droite": 0.42715, "bas": -0.28572, "haut": 0.19429}
const ECRAN_BABORD := {"ecran": 0, "azimut": -0.403684, "gauche": -0.427217, "droite": 0.427091, "bas": -0.285722, "haut": 0.194291}


func _initialize() -> void:
	_verifier.call_deferred()


## Gisements (degrés, relatifs au regard : x bord gauche, y bord droit) des bords de l'image à l'horizon, par dichotomie.
static func _bords_vus(passerelle: Control) -> Vector2:
	var camera: Camera3D = passerelle.cameras_vue()[0]
	var largeur := float((camera.get_viewport() as SubViewport).size.x)
	var axe := -rad_to_deg(camera.rotation.y)
	var tete := (camera.get_parent() as Node3D).global_transform
	var bords := Vector2.ZERO
	for cote in 2:
		var dedans := 0.0
		var dehors := 89.0 * (1.0 if cote == 1 else -1.0)
		for i in 40:
			var milieu := 0.5 * (dedans + dehors)
			var a := deg_to_rad(axe + milieu)
			var x := camera.unproject_position(tete * (Vector3(sin(a), 0.0, -cos(a)) * 1000.0)).x
			if x > 0.0 and x < largeur:
				dedans = milieu
			else:
				dehors = milieu
		bords[cote] = axe + dedans
	return bords


func _verifier() -> void:
	var passerelle: Control = Passerelle.new()
	root.add_child(passerelle)
	var regards: Control = RegardsVues.new()
	var echecs := 0
	var nombre := 0
	var pire := 0.0
	# Champs libres : 60°, 90° et 107,5° à l'horizontale ; placés : jumelles quittées (75°), normal, molette, jumelles.
	var libre := [2.0 * rad_to_deg(atan(tan(deg_to_rad(30.0)) * 9.0 / 16.0)), 2.0 * rad_to_deg(atan(9.0 / 16.0)), 75.0]
	var cas := [["libre", [], libre], ["écran de face", [ECRAN], [75.0, 40.0, 22.9, 7.0]],
			["écran à bâbord", [ECRAN_BABORD], [75.0, 40.0, 22.9, 7.0]]]
	for c: Array in cas:
		passerelle.regler_panorama(c[1])
		for champ: float in c[2]:
			for format: String in FORMATS:
				passerelle.size = FORMATS[format]
				await process_frame
				passerelle.regler_champ(champ)
				for azimut: float in [0.0, 45.0, 90.0, 180.0]:
					passerelle.regler_regard(azimut, 0.0)
					var vu := _bords_vus(passerelle) + Vector2(azimut, azimut)
					var relayee := Protocole.Vue.new()
					relayee.azimut = deg_to_rad(azimut)
					relayee.champ = deg_to_rad(champ)
					relayee.set("panorama", c[1])
					var onglet: Control = OngletVue.new()
					onglet.afficher_vue(relayee)
					var annonces := {"VIEW": onglet.secteurs()[0],
							"instructeur": regards.call("secteurs", relayee)[0] if regards.has_method("secteurs") else Vector2(INF, INF)}
					for qui: String in annonces:
						nombre += 1
						var ecart: Vector2 = annonces[qui] - vu
						ecart = Vector2(absf(wrapf(ecart.x, -180.0, 180.0)), absf(wrapf(ecart.y, -180.0, 180.0)))
						pire = maxf(pire, maxf(ecart.x, ecart.y))
						if not maxf(ecart.x, ecart.y) <= TOLERANCE:
							echecs += 1
							if azimut == 0.0:
								print("  ÉCART %s, champ %.1f°, %s, %s : annoncé %+.1f° à %+.1f°, vu %+.1f° à %+.1f°" % [c[0],
										champ, format, qui, annonces[qui].x, annonces[qui].y, vu.x, vu.y])
					onglet.free()
	regards.free()
	passerelle.queue_free()
	print("verifier_secteur_vue : %d contrôles, écart au plus %.2f° ; %s" % [nombre, pire, "conforme" if echecs == 0 else "ECHEC (%d)" % echecs])
	quit(0 if echecs == 0 else 1)
