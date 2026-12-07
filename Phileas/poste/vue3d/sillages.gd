# ETDEL © 2026 — sillages des navires de la vue 3D (J8) : écume de l'arrière et ondes divergentes de l'étrave
#
# Affichage seul : le poste garde la trace des positions publiées de chaque navire (un point tous les 3 m ou toutes les
# 2 s, au plus TRACE_MAX points ou AGE_MAX s) et en tire des rubans d'écume posés sur la mer (vue3d/ecume.gdshader),
# reconstruits à chaque image ; aucun calcul du monde (pas de vagues, rien ne revient au serveur).
# - Sillage turbulent : derrière le tableau, de la largeur du navire, qui s'élargit lentement (demi-largeur
#   0,5·B·(0,85 + 0,3·√(d/B)), d la distance parcourue depuis) ; intensité selon la vitesse surface publiée au passage
#   (pleine à 3 m/s), effacée avec l'âge (constante de 50 s).
# - Ondes divergentes de l'étrave : deux bras partant de l'étrave à l'angle de Kelvin, arctan(1/√8) = 19,47° de part
#   et d'autre de la route (Kelvin 1887 ; Lighthill, *Waves in Fluids*, 1978, § 3.10), suivis le long de la trace
#   (le « V » suit les changements de route), largeur et intensité décroissantes avec la distance (choix de rendu).
# Longueurs : ESTIME, choix de rendu calés sur les captures (docs/recherches/j8_scene_3d.md).
# 0.15.1 (mer du vent) : les rubans suivent les vagues (vue3d/ecume.gdshader, vue3d/vagues.gdshaderinc) ; le sillage
# turbulent est découpé en travers (COLONNES) dès que la mer est formée, pour épouser les vagues ; remous des hélices
# (`brassage`, de −1 à 1 : poussée des hélices rapportée à une poussée de route, signe de la poussée) : bouillonnement
# derrière le tableau, plus long que le navire est lent ; poussée en arrière : remous le long des hanches (le courant
# des hélices part vers l'avant sous la coque). Choix de rendu, ESTIME.
extends RefCounted

const SHADER_ECUME := preload("res://poste/vue3d/ecume.gdshader")

const PAS_DISTANCE := 3.0          # m entre deux points de la trace
const PAS_TEMPS := 2.0             # s entre deux points (navire lent)
const TRACE_MAX := 160
const AGE_MAX := 150.0             # s
const VITESSE_PLEINE := 3.0        # m/s : écume pleine (6 nœuds)
const AGE_ECUME := 50.0            # s
const TAN_KELVIN := 0.35355339059327373   # tan 19,47° = 1/√8
const HAUTEUR := 0.07              # m au-dessus de la mer (au-dessus de l'écume du rivage)
## 0.15.1 : colonnes du sillage turbulent en travers, selon la hauteur de la mer (m) : 1 par mer plate.
const COLONNES_MER := 4
const HS_COLONNES := 0.4

var parent: Node3D
var materiau: ShaderMaterial
## nom → {points: Array[Dictionary], noeud: MeshInstance3D, maillage: ImmediateMesh, L, B, n, e, cap, v}
var _traces := {}
## 0.15.1 : hauteur significative de la mer (m), pour découper les rubans.
var hs := 0.0


func _init(noeud: Node3D) -> void:
	parent = noeud
	materiau = ShaderMaterial.new()
	materiau.shader = SHADER_ECUME


## Position courante d'un navire (m, rad, m/s, s de simulation), sa longueur hors tout et sa largeur.
func suivre(nom: String, n: float, e: float, cap_grille: float, vitesse: float, heure: float, longueur: float,
		largeur: float, brassage := 0.0) -> void:
	var trace: Dictionary = _traces.get(nom, {})
	if trace.is_empty():
		var maillage := ImmediateMesh.new()
		var noeud := MeshInstance3D.new()
		noeud.name = ("Sillage_" + nom).validate_node_name()
		noeud.mesh = maillage
		noeud.material_override = materiau
		noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		noeud.extra_cull_margin = 4096.0
		parent.add_child(noeud)
		trace = {"points": [], "noeud": noeud, "maillage": maillage}
		_traces[nom] = trace
	trace["L"] = longueur
	trace["B"] = largeur
	trace["n"] = n
	trace["e"] = e
	trace["cap"] = cap_grille
	trace["v"] = vitesse
	trace["t"] = heure
	trace["brassage"] = brassage
	var points: Array = trace["points"]
	var dernier: Dictionary = points.back() if not points.is_empty() else {}
	if dernier.is_empty() or Vector2(n - float(dernier["n"]), e - float(dernier["e"])).length() >= PAS_DISTANCE \
			or heure - float(dernier["t"]) >= PAS_TEMPS or heure < float(dernier["t"]):
		var s := 0.0
		if not dernier.is_empty():
			s = float(dernier["s"]) + Vector2(n - float(dernier["n"]), e - float(dernier["e"])).length()
			if heure < float(dernier["t"]):        # retour en arrière de l'heure (nouvelle session) : trace vidée
				points.clear()
				s = 0.0
		points.append({"n": n, "e": e, "cap": cap_grille, "v": vitesse, "t": heure, "s": s})
	while points.size() > TRACE_MAX or (not points.is_empty() and heure - float(points[0]["t"]) > AGE_MAX):
		points.pop_front()


func oublier(nom: String) -> void:
	if _traces.has(nom):
		(_traces[nom]["noeud"] as Node).queue_free()
		_traces.erase(nom)


func vider() -> void:
	for nom: String in _traces.keys():
		oublier(nom)


## Nombre de points de la trace d'un navire (essais).
func nombre_points(nom: String) -> int:
	return (_traces[nom]["points"] as Array).size() if _traces.has(nom) else 0


## Rubans reconstruits pour tous les navires ; `temps` : heure affichée (animation de l'écume et des vagues : même
## valeur que pour la mer), `lumiere` : 0 à 1.
func construire(temps: float, lumiere: float) -> void:
	materiau.set_shader_parameter("temps", temps)
	materiau.set_shader_parameter("lumiere", lumiere)
	for nom: String in _traces:
		_construire_trace(_traces[nom])


func _construire_trace(trace: Dictionary) -> void:
	var maillage: ImmediateMesh = trace["maillage"]
	maillage.clear_surfaces()
	var points: Array = trace["points"]
	if points.size() < 2:
		return
	var L: float = trace["L"]
	var B: float = trace["B"]
	var heure: float = trace["t"]
	var dernier: Dictionary = points.back()
	var s_actuel := float(dernier["s"]) + Vector2(float(trace["n"]) - float(dernier["n"]),
			float(trace["e"]) - float(dernier["e"])).length()
	# Échantillons du plus récent (position actuelle) au plus ancien.
	var echantillons: Array[Dictionary] = [{"n": trace["n"], "e": trace["e"], "cap": trace["cap"], "v": trace["v"],
			"t": heure, "s": s_actuel}]
	for i in range(points.size() - 1, -1, -1):
		echantillons.append(points[i])
	var colonnes := COLONNES_MER if hs >= HS_COLONNES else 1
	for c in colonnes:
		_ruban_turbulent(maillage, echantillons, L, B, heure, s_actuel, c, colonnes)
	for cote: float in [-1.0, 1.0]:
		_bras_kelvin(maillage, echantillons, L, B, heure, s_actuel, cote)
	_remous_helices(maillage, echantillons[0], L, B, float(trace.get("brassage", 0.0)))


## Point du plan de la scène (X, Z) = (e, −n) d'un échantillon décalé de `x` m sur l'avant et `y` m sur tribord.
static func _point(ech: Dictionary, x: float, y: float) -> Vector2:
	var cap := float(ech["cap"])
	var n := float(ech["n"]) + x * cos(cap) - y * sin(cap)
	var e := float(ech["e"]) + x * sin(cap) + y * cos(cap)
	return Vector2(e, -n)


static func _travers(ech: Dictionary) -> Vector2:
	var cap := float(ech["cap"])
	return Vector2(cos(cap), sin(cap))          # tribord dans le plan (X, Z) : (e, −n) de (−sin, cos) → (cos, sin)


## Colonne `colonne` (sur `colonnes`) du sillage turbulent : bande de travers [colonne, colonne + 1]/colonnes.
func _ruban_turbulent(maillage: ImmediateMesh, echantillons: Array[Dictionary], L: float, B: float, heure: float,
		s_actuel: float, colonne := 0, colonnes := 1) -> void:
	maillage.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, materiau)
	for ech in echantillons:
		var d := maxf(s_actuel - float(ech["s"]), 0.0)
		var age := maxf(heure - float(ech["t"]), 0.0)
		var force := clampf(float(ech["v"]) / VITESSE_PLEINE, 0.0, 1.0) * exp(-age / AGE_ECUME)
		force *= clampf(d / (0.15 * B) + 0.35, 0.0, 1.0)
		var demi := 0.5 * B * (0.85 + 0.3 * sqrt(d / maxf(B, 1.0)))
		var centre := _point(ech, -0.5 * L, 0.0)
		var travers := _travers(ech)
		for j in 2:
			var x := float(colonne + j) / colonnes            # 0 (bâbord) à 1 (tribord)
			var p := centre + travers * (2.0 * x - 1.0) * demi
			maillage.surface_set_color(Color(1.0, 1.0, 1.0, force))
			maillage.surface_set_uv(Vector2(x, float(ech["s"])))
			maillage.surface_set_normal(Vector3.UP)
			maillage.surface_add_vertex(Vector3(p.x, HAUTEUR, p.y))
	maillage.surface_end()


func _bras_kelvin(maillage: ImmediateMesh, echantillons: Array[Dictionary], L: float, B: float, heure: float,
		s_actuel: float, cote: float) -> void:
	maillage.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, materiau)
	var portee := 5.0 * L
	for ech in echantillons:
		var d := maxf(s_actuel - float(ech["s"]), 0.0)
		if d > portee:
			break
		var age := maxf(heure - float(ech["t"]), 0.0)
		var force := clampf(float(ech["v"]) / (VITESSE_PLEINE * 1.2), 0.0, 1.0) * 0.75 \
				* (1.0 - d / portee) * exp(-age / (AGE_ECUME * 1.5))
		var largeur := 1.5 + 0.03 * d + 0.08 * B
		var decalage := 0.5 * B * 0.55 + d * TAN_KELVIN
		var axe := _point(ech, 0.5 * L - 0.04 * L, 0.0)
		var travers := _travers(ech)
		for j in 2:
			var p := axe + travers * cote * (decalage + (float(j) - 0.5) * largeur)
			maillage.surface_set_color(Color(1.0, 1.0, 1.0, force))
			maillage.surface_set_uv(Vector2(float(j), d * 1.7))
			maillage.surface_set_normal(Vector3.UP)
			maillage.surface_add_vertex(Vector3(p.x, HAUTEUR - 0.01, p.y))
	maillage.surface_end()



## Remous des hélices (0.15.1) : `brassage` de −1 à 1 (poussée rapportée à une poussée de route, signe de la poussée).
## En avant : bouillonnement derrière le tableau, d'autant plus long et blanc que le navire va lentement (en route, il
## se fond dans le sillage) ; en arrière : remous le long des deux hanches, vers l'avant. Choix de rendu, ESTIME.
func _remous_helices(maillage: ImmediateMesh, ech: Dictionary, L: float, B: float, brassage: float) -> void:
	var force := clampf(absf(brassage), 0.0, 1.0)
	if force < 0.05:
		return
	var lent := 1.0 - smoothstep(1.0, 4.0, absf(float(ech["v"])))
	var intensite := force * (0.35 + 0.65 * lent)
	if intensite < 0.03:
		return
	maillage.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, materiau)
	var pas := 6
	if brassage > 0.0:
		var longueur := B * (0.8 + 2.2 * force) * (0.5 + 0.5 * lent)
		for i in pas + 1:
			var f := float(i) / pas
			var x := -0.5 * L - f * longueur
			var demi := 0.5 * B * (0.45 + 0.6 * f)
			var a := intensite * (1.0 - f * f)
			for j in 2:
				var p := _point(ech, x, (2.0 * j - 1.0) * demi)
				maillage.surface_set_color(Color(1.0, 1.0, 1.0, a))
				maillage.surface_set_uv(Vector2(float(j), -x * 1.3))
				maillage.surface_set_normal(Vector3.UP)
				maillage.surface_add_vertex(Vector3(p.x, HAUTEUR + 0.01, p.y))
	else:
		# Le long des hanches : de l'arrière vers 30 % de la longueur, deux bandes contre la coque.
		for cote: float in [-1.0, 1.0]:
			if cote > 0.0:
				maillage.surface_end()
				maillage.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, materiau)
			for i in pas + 1:
				var f := float(i) / pas
				var x := -0.5 * L - 0.1 * B + f * 0.35 * L
				var a := intensite * (1.0 - f)
				for j in 2:
					var y := cote * (0.5 * B * 0.9 + float(j) * B * (0.35 + 0.4 * force))
					var p := _point(ech, x, y)
					maillage.surface_set_color(Color(1.0, 1.0, 1.0, a))
					maillage.surface_set_uv(Vector2(float(j), x * 1.3))
					maillage.surface_set_normal(Vector3.UP)
					maillage.surface_add_vertex(Vector3(p.x, HAUTEUR + 0.01, p.y))
	maillage.surface_end()
