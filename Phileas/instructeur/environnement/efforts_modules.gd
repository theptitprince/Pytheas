# ETDEL © 2026 — poste instructeur : efforts par module du navire choisi, en vecteurs sur la carte et en courbes
#
# Vérité du serveur (contrôle de la physique, § 11.1) : efforts de chaque module publiés par les messages champs et
# efforts (mode labo, 2 Hz) (X, Y en N, N en N·m, repère navire). Vecteurs : couche de la carte 2D, un trait par module partant du milieu du navire (X vers
# l'avant, Y vers tribord), à une échelle commune (le plus grand effort sur LONGUEUR_MAX px, échelle écrite à côté).
# Courbes : X, Y et N de chaque module sur les DUREE dernières secondes de simulation (heure de l'état publié). Une
# couleur par module, la même sur la carte et dans les courbes. Aucun calcul de physique : valeurs publiées seules.
extends RefCounted

const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")

const DUREE := 120.0                 # s de simulation montrées dans les courbes (choix d'affichage)
const LONGUEUR_MAX := 90.0           # px du plus grand vecteur
## Une couleur par module, dans l'ordre alphabétique des modules publiés.
const TEINTES: Array[Color] = [Color("4fc3f7"), Color("f0a020"), Color("81c784"), Color("e57373"), Color("ba68c8"),
		Color("fff176"), Color("4db6ac"), Color("ff8a65"), Color("90a4ae"), Color("f06292")]


## Vecteurs X, Y de chaque module sur le navire choisi (couche de Carte2D).
class Vecteurs:
	extends Control
	var carte: Control = null              # Carte2D (ecran_depuis_plan)
	## Position (n, e) et cap grille (rad) du navire ; efforts publiés (module → [X, Y, N]) ; vide : rien à dessiner.
	var position_plan := Vector2(NAN, NAN)
	var cap_grille := 0.0
	var efforts := {}

	func _draw() -> void:
		if carte == null or efforts.is_empty() or not is_finite(position_plan.x):
			return
		var modules := efforts.keys()
		modules.sort()
		var plus_grand := 0.0
		for module: String in modules:
			var f: Array = efforts[module]
			plus_grand = maxf(plus_grand, Vector2(float(f[0]), float(f[1])).length())
		if plus_grand <= 0.0:
			return
		var origine: Vector2 = carte.call("ecran_depuis_plan", position_plan.x, position_plan.y)
		var echelle := LONGUEUR_MAX / plus_grand
		# Repère navire → plan (n, e) → écran : X le long du cap, Y vers tribord.
		var portee: float = 100.0 / maxf(float(carte.call("echelle_px_par_m")), 1e-9)    # m qui donnent 100 px (1 m se perd à l'arrondi aux petites échelles)
		var avant: Vector2 = carte.call("ecran_depuis_plan", position_plan.x + portee * cos(cap_grille),
				position_plan.y + portee * sin(cap_grille)) - origine
		var tribord: Vector2 = carte.call("ecran_depuis_plan", position_plan.x - portee * sin(cap_grille),
				position_plan.y + portee * cos(cap_grille)) - origine
		if avant.is_zero_approx() or tribord.is_zero_approx():    # direction perdue à l'arrondi : rien à dessiner
			return
		avant = avant.normalized()
		tribord = tribord.normalized()
		for module: String in modules:
			var f: Array = efforts[module]
			var bout := origine + (avant * float(f[0]) + tribord * float(f[1])) * echelle
			if bout.distance_to(origine) < 2.0:
				continue
			var couleur := TEINTES[modules.find(module) % TEINTES.size()]
			draw_line(origine, bout, couleur, 2.0, true)
			var d := (bout - origine).normalized()
			draw_colored_polygon(PackedVector2Array([bout, bout - d * 8.0 + d.orthogonal() * 4.0,
					bout - d * 8.0 - d.orthogonal() * 4.0]), couleur)
		var police := get_theme_default_font()
		draw_string(police, origine + Vector2(LONGUEUR_MAX * 0.3, LONGUEUR_MAX + 14.0),
				"%s kN = %d px" % [Unites.nombre(plus_grand / 1000.0, 0), roundi(LONGUEUR_MAX)],
				HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE, Habillage.TEXTE_CARTE)


## Courbes X, Y, N de chaque module sur les DUREE dernières secondes.
class Courbes:
	extends Control
	var historique: Array = []             # [heure (s de simulation), efforts]

	func _init() -> void:
		custom_minimum_size = Vector2(0.0, 210.0)

	## Ajoute les efforts publiés à l'heure de simulation `heure` ; un retour en arrière du temps vide l'historique.
	func ajouter(heure: float, efforts: Dictionary) -> void:
		if not is_finite(heure):
			return
		if not historique.is_empty() and heure < float(historique[-1][0]):
			historique.clear()
		historique.append([heure, efforts])
		while float(historique[-1][0]) - float(historique[0][0]) > DUREE:
			historique.pop_front()
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Habillage.EAU)
		if historique.size() < 2:
			return
		var modules: Array = (historique[-1][1] as Dictionary).keys()
		modules.sort()
		var police := get_theme_default_font()
		var fin := float(historique[-1][0])
		var hauteur := size.y / 3.0
		for k in 3:
			var cadre := Rect2(0.0, k * hauteur, size.x, hauteur - 4.0)
			var borne := 1.0
			for point: Array in historique:
				for module: String in point[1]:
					var valeurs: Array = point[1][module]
					borne = maxf(borne, absf(float(valeurs[k])))
			var zero := cadre.position.y + cadre.size.y * 0.5
			draw_line(Vector2(0.0, zero), Vector2(size.x, zero), Habillage.BORDURE, 1.0)
			for module: String in modules:
				var points := PackedVector2Array()
				for point: Array in historique:
					var valeurs: Variant = (point[1] as Dictionary).get(module)
					if valeurs == null:
						continue
					points.append(Vector2(size.x * (1.0 - (fin - float(point[0])) / DUREE),
							zero - float(valeurs[k]) / borne * cadre.size.y * 0.45))
				if points.size() >= 2:
					draw_polyline(points, TEINTES[modules.find(module) % TEINTES.size()], 1.25, true)
			draw_string(police, cadre.position + Vector2(4.0, 12.0), "%s ±%s %s" % [["X", "Y", "N"][k],
					Unites.nombre(borne / 1000.0, 0), ["kN", "kN", "kN·m"][k]], HORIZONTAL_ALIGNMENT_LEFT, -1,
					Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)
		var x := 4.0
		for module: String in modules:
			var nom := str(module).replace("_", " ")
			draw_string(police, Vector2(x, size.y - 2.0), nom, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE,
					TEINTES[modules.find(module) % TEINTES.size()])
			x += police.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x + 8.0
