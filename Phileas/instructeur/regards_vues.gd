# ETDEL © 2026 — poste instructeur : regard des vues 3D des cabines sur la carte (§ 10.2)
#
# Couche de la carte 2D : pour chaque navire dont une vue 3D a publié son point de vue (message vue relayé par le
# serveur), secteur que chaque écran de vue montre réellement (poste/vue3d/panorama.gd, le calcul de la caméra), tourné
# du regard (azimut relatif à l'avant, > 0 sur tribord).
extends Control

const Habillage := preload("res://poste/habillage.gd")
const Protocole := preload("res://reseau/protocole.gd")
const Panorama := preload("res://poste/vue3d/panorama.gd")
const PostesVue := preload("res://socle/postes_vue.gd")

const LONGUEUR := 70.0               # px des côtés du secteur (choix d'affichage)

var carte: Control = null            # Carte2D (ecran_depuis_plan)
var regards := {}                    # navire → Protocole.Vue (dernier point de vue publié)
var navires: Array = []              # Protocole.EtatNavire du dernier état


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func recevoir(vue: Protocole.Vue) -> void:
	regards[vue.navire] = vue
	queue_redraw()


## Secteurs vus (degrés relatifs à l'avant, x bord gauche, y bord droit) d'après la vue relayée.
static func secteurs(vue: Protocole.Vue) -> Array[Vector2]:
	var azimut := rad_to_deg(vue.azimut)
	var resultat := Panorama.secteurs(vue.panorama if vue.panorama != null else [],
			rad_to_deg(vue.champ) if is_finite(vue.champ) else PostesVue.CHAMP_MAX)
	for i in resultat.size():
		resultat[i] += Vector2(azimut, azimut)
	return resultat


func _draw() -> void:
	if carte == null:
		return
	for nv: Protocole.EtatNavire in navires:
		var vue: Protocole.Vue = regards.get(nv.nom)
		if vue == null or not is_finite(vue.azimut):
			continue
		var origine: Vector2 = carte.call("ecran_depuis_plan", nv.n, nv.e)
		var portee: float = LONGUEUR / maxf(float(carte.call("echelle_px_par_m")), 1e-9)    # m qui donnent LONGUEUR px (1 m se perdait dans l'arrondi aux petites échelles)
		for s in secteurs(vue):
			var points := PackedVector2Array([origine])
			for k in 9:
				var azimut := nv.cap_grille + deg_to_rad(lerpf(s.x, s.y, k / 8.0))
				var bout: Vector2 = carte.call("ecran_depuis_plan", nv.n + portee * cos(azimut), nv.e + portee * sin(azimut))
				points.append(bout)
			points.append(origine)
			if points[1].is_equal_approx(origine):    # direction perdue à l'arrondi : rien à dessiner
				continue
			draw_colored_polygon(points, Color(Habillage.ACCENT, 0.12))
			draw_polyline(points, Color(Habillage.ACCENT, 0.7), 1.0, true)
