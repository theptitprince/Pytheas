# ETDEL © 2026 — vitrine des navires 3D (outil hors jeu) : chaque navire de profil, de trois quarts avant et arrière,
# de jour et de nuit avec ses feux, capturé en images
#
# Lancement (avec une fenêtre : le rendu n'existe pas en --headless) :
#   godot --path phileas res://navires3d/vitrine.tscn -- --sortie <dossier> [--navire kvlcc2] [--plan profil_jour]
#         [--rendu standard]
# Sans --sortie, la vitrine reste ouverte sur le premier plan (Espace : plan suivant).
# Les descriptions des navires sont celles que le serveur publierait (message navires des scénarios d'essai :
# passerelle, feux) et l'apparence vient de la section [apparence] de leur navire.toml, lues par l'interpréteur Python du projet
# (.venv) : la vitrine montre les navires tels que la vue 3D les recevra.
extends Node3D

const Protocole := preload("res://reseau/protocole.gd")

const SCENARIOS: Array[String] = ["essai_libre", "essai_eflexer_libre", "essai_ferry_libre"]
const SCRIPT_PYTHON := """
import json
from pytheas.serveur.scenario.exercice import charger_exercice
from pytheas.serveur.commandes import message_navires
from pytheas.commun.bibliotheque import lire_navire
navires, vus = [], set()
for scenario in %s:
    for n in message_navires(charger_exercice(scenario, apercu=True))['navires']:
        if n['modele'] in vus:
            continue
        vus.add(n['modele'])
        n['nom'] = n['modele']
        n['apparence'] = lire_navire(n['modele']).get('apparence', {})
        navires.append(n)
print('NAVIRES_JSON:' + json.dumps({'type': 'navires', 'navires': navires}))
"""
const SHADER_MER := """
shader_type spatial;
render_mode cull_disabled;
uniform vec4 profonde : source_color = vec4(0.025, 0.085, 0.12, 1.0);
varying vec3 monde;
void vertex() { monde = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = monde.xz;
	float d = length(CAMERA_POSITION_WORLD - monde);
	// Houle courte, effacée au loin (pas de moiré).
	float f = exp(-d / 250.0);
	vec2 g = vec2(0.0);
	g += 0.05 * vec2(cos(p.x * 0.21 + p.y * 0.07), 0.3 * cos(p.x * 0.21 + p.y * 0.07)) * exp(-d / 450.0);
	g += 0.035 * vec2(0.4 * cos(p.x * 0.11 - p.y * 0.31), cos(p.x * 0.11 - p.y * 0.31)) * exp(-d / 700.0);
	g += 0.025 * vec2(cos(p.x * 0.9 + p.y * 0.5), cos(p.y * 0.8 - p.x * 0.3)) * f;
	vec3 n = normalize(vec3(-g.x, 1.0, -g.y));
	NORMAL = (VIEW_MATRIX * vec4(n, 0.0)).xyz;
	ALBEDO = profonde.rgb;
	ROUGHNESS = mix(0.22, 0.06, f);
	SPECULAR = 0.5;
}
"""

var _navires: Array[Protocole.DescriptionNavire] = []
var _apparences := {}
var _sortie := ""
var _filtre_navire := ""
var _filtre_plan := ""
var _rendu := Navire3D.RENDU_STANDARD
var _camera: Camera3D
var _soleil: DirectionalLight3D
var _environnement: Environment
var _ciel: ProceduralSkyMaterial
var _mer: MeshInstance3D
var _modele: Node3D
var _plans: Array[Dictionary] = []
var _indice := 0


func _ready() -> void:
	_lire_arguments()
	_construire_scene()
	if not _charger_navires():
		get_tree().quit(1)
		return
	_preparer_plans()
	if _sortie.is_empty():
		_montrer(0)
	else:
		_capturer_tout.call_deferred()


func _lire_arguments() -> void:
	var args := OS.get_cmdline_user_args()
	for i in args.size():
		var suivant := args[i + 1] if i + 1 < args.size() else ""
		match args[i]:
			"--sortie":
				_sortie = suivant
			"--navire":
				_filtre_navire = suivant
			"--plan":
				_filtre_plan = suivant
			"--rendu":
				_rendu = Navire3D.niveau_rendu(suivant)


func _construire_scene() -> void:
	_environnement = Environment.new()
	_environnement.background_mode = Environment.BG_SKY
	var ciel := Sky.new()
	_ciel = ProceduralSkyMaterial.new()
	ciel.sky_material = _ciel
	# Éclairage du ciel recalculé en entier à chaque changement d'heure (sinon la nuit garde la lumière du jour
	# pendant quelques images).
	ciel.process_mode = Sky.PROCESS_MODE_QUALITY
	_environnement.sky = ciel
	_environnement.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_environnement.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_environnement.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environnement.ssao_enabled = true
	_environnement.glow_enabled = true
	var monde := WorldEnvironment.new()
	monde.environment = _environnement
	add_child(monde)
	_soleil = DirectionalLight3D.new()
	_soleil.shadow_enabled = true
	_soleil.directional_shadow_max_distance = 900.0
	add_child(_soleil)
	_mer = MeshInstance3D.new()
	var plan := PlaneMesh.new()
	plan.size = Vector2(30000.0, 30000.0)
	plan.subdivide_depth = 0
	_mer.mesh = plan
	var shader := Shader.new()
	shader.code = SHADER_MER
	var materiau := ShaderMaterial.new()
	materiau.shader = shader
	_mer.material_override = materiau
	add_child(_mer)
	_camera = Camera3D.new()
	_camera.fov = 30.0
	_camera.near = 0.5
	_camera.far = 40000.0
	add_child(_camera)


## Descriptions des navires par l'interpréteur Python du projet (message navires du serveur + [apparence]).
func _charger_navires() -> bool:
	var racine := ProjectSettings.globalize_path("res://").path_join("..").simplify_path()
	var python := racine.path_join(".venv/Scripts/python.exe")
	if not FileAccess.file_exists(python):
		python = "python"
	var sortie := []
	# Noms entre apostrophes : Windows retire les guillemets d'un argument de ligne de commande.
	var noms := PackedStringArray()
	for scenario in SCENARIOS:
		noms.append("'%s'" % scenario)
	var code := OS.execute(python, ["-c", SCRIPT_PYTHON % ("[" + ", ".join(noms) + "]")], sortie, true)
	var texte := "\n".join(sortie)
	var debut := texte.find("NAVIRES_JSON:")
	if code != 0 or debut < 0:
		push_error("vitrine : descriptions des navires illisibles (%d)\n%s" % [code, texte])
		return false
	var ligne := texte.substr(debut + "NAVIRES_JSON:".length()).split("\n")[0]
	var message: Dictionary = JSON.parse_string(ligne)
	for n: Dictionary in message["navires"]:
		_apparences[n["nom"]] = n.get("apparence", {})
		n.erase("apparence")
	var lecteur := Protocole.Lecteur.new()
	var navires := Protocole.lire_navires(message, lecteur)
	if not lecteur.valide():
		push_error("vitrine : " + lecteur.erreur)
		return false
	for description in navires.liste:
		if _filtre_navire.is_empty() or description.nom == _filtre_navire:
			_navires.append(description)
	return not _navires.is_empty()


## Plans de chaque navire : {navire, nom, azimut (degrés depuis l'avant, > 0 tribord), site (degrés), distance
## (fraction de L_OA), cible (repère navire), heure (« jour », « nuit », « crepuscule »), feux (noms), mer, interieur}.
func _preparer_plans() -> void:
	var route := ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe"]
	var mouillage := ["mouillage_avant", "mouillage_arriere", "ponts"]
	for d in _navires:
		var p := Navire3D.passerelle_de(d, _apparences.get(d.nom, {}))
		var milieu := Vector3(0.0, 0.0, 0.35 * p.franc_bord + 0.2 * p.chateau_hauteur)
		var liste := [
			{"nom": "profil_jour", "azimut": 90.0, "site": 3.0, "distance": 1.25, "cible": milieu, "heure": "jour"},
			{"nom": "trois_quarts_avant_jour", "azimut": 38.0, "site": 7.0, "distance": 1.05, "cible": milieu,
				"heure": "jour"},
			{"nom": "trois_quarts_arriere_jour", "azimut": 140.0, "site": 7.0, "distance": 1.05, "cible": milieu,
				"heure": "jour"},
			{"nom": "passerelle_proche", "azimut": 28.0, "site": 6.0, "distance": 0.33,
				"cible": Vector3(p.x - 0.03 * p.L_OA, 0.0, p.hauteur_oeil - 6.0), "heure": "jour"},
			{"nom": "pont_avant_proche", "azimut": 55.0, "site": 14.0, "distance": 0.3,
				"cible": Vector3(0.38 * p.L_OA, 0.0, p.franc_bord + 2.0), "heure": "jour"},
			{"nom": "arriere_proche", "azimut": 145.0, "site": 12.0, "distance": 0.35,
				"cible": Vector3(-0.4 * p.L_OA, 0.0, p.franc_bord), "heure": "jour"},
			{"nom": "carene", "azimut": 90.0, "site": 0.0, "distance": 1.25,
				"cible": Vector3(0.0, 0.0, 0.5 * p.franc_bord), "heure": "jour", "mer": false},
			{"nom": "vue_timonerie", "oeil": Vector3(p.x, 0.0, p.hauteur_oeil), "regard": Vector3(1.0, 0.0, -0.18),
				"heure": "jour", "interieur": true},
			{"nom": "trois_quarts_avant_nuit", "azimut": 35.0, "site": 3.0, "distance": 1.2, "cible": milieu,
				"heure": "nuit", "feux": route},
			{"nom": "trois_quarts_arriere_nuit", "azimut": 145.0, "site": 3.0, "distance": 1.2, "cible": milieu,
				"heure": "nuit", "feux": route},
			{"nom": "mouillage_nuit", "azimut": 70.0, "site": 4.0, "distance": 1.4, "cible": milieu, "heure": "nuit",
				"feux": mouillage},
			{"nom": "crepuscule", "azimut": 60.0, "site": 4.0, "distance": 1.6, "cible": milieu,
				"heure": "crepuscule", "feux": route},
		]
		for plan: Dictionary in liste:
			if not _filtre_plan.is_empty() and plan["nom"] != _filtre_plan:
				continue
			plan["navire"] = d
			_plans.append(plan)


func _montrer(i: int) -> void:
	_indice = i
	var plan := _plans[i]
	var d: Protocole.DescriptionNavire = plan["navire"]
	if _modele != null:
		_modele.queue_free()
	var options := {"interieur": bool(plan.get("interieur", false))}
	_modele = Navire3D.construire(d, _rendu, _apparences.get(d.nom, {}), options)
	add_child(_modele)
	var p := Navire3D.passerelle_de(d, _apparences.get(d.nom, {}))
	if plan.has("oeil"):
		var oeil: Vector3 = plan["oeil"]
		var regard: Vector3 = plan["regard"]
		_camera.fov = 55.0
		_camera.position = Vector3(oeil.y, oeil.z, -oeil.x)
		_camera.look_at(_camera.position + Vector3(regard.y, regard.z, -regard.x), Vector3.UP)
	else:
		var cible: Vector3 = plan["cible"]
		var azimut := deg_to_rad(float(plan["azimut"]))
		var site := deg_to_rad(float(plan["site"]))
		var distance := float(plan["distance"]) * p.L_OA
		# Repère navire → Godot : (x, y, z) → (y, z, −x).
		var depuis := Vector3(cible.x + distance * cos(azimut) * cos(site),
				cible.y + distance * sin(azimut) * cos(site),
				cible.z + distance * sin(site))
		_camera.fov = 30.0
		_camera.position = Vector3(depuis.y, depuis.z, -depuis.x)
		_camera.look_at(Vector3(cible.y, cible.z, -cible.x), Vector3.UP)
	_mer.visible = bool(plan.get("mer", true))
	var hauteur_soleil := _eclairer(str(plan["heure"]), float(plan.get("azimut", 30.0)))
	var masque := 0
	for nom: String in plan.get("feux", []):
		var indice := d.indice_feu(nom)
		if indice >= 0:
			masque |= 1 << indice
	Navire3D.regler_feux(_modele, masque)
	Navire3D.animer(_modele, _camera.global_position, hauteur_soleil)


## Éclairage d'une heure : soleil, ciel, ambiance ; rend la hauteur du soleil (rad).
func _eclairer(heure: String, azimut_vue: float) -> float:
	var hauteur := 32.0
	match heure:
		"nuit":
			hauteur = -20.0
		"crepuscule":
			hauteur = -4.0
	# Soleil du côté de l'observateur, un peu sur l'avant : le flanc vu est éclairé.
	var azimut := deg_to_rad(azimut_vue - 35.0)
	var h := deg_to_rad(hauteur)
	var direction := Vector3(sin(azimut) * cos(h), sin(h), -cos(azimut) * cos(h))
	_soleil.visible = hauteur > -1.0
	if _soleil.visible:
		var haut := Vector3.UP if absf(direction.y) < 0.99 else Vector3.FORWARD
		_soleil.look_at_from_position(Vector3.ZERO, -direction, haut)
		_soleil.light_energy = 1.25
	match heure:
		"nuit":
			_ciel.sky_top_color = Color(0.005, 0.008, 0.02)
			_ciel.sky_horizon_color = Color(0.02, 0.03, 0.05)
			_ciel.ground_horizon_color = Color(0.01, 0.015, 0.025)
			_ciel.ground_bottom_color = Color(0.0, 0.0, 0.0)
			_environnement.ambient_light_energy = 0.1
		"crepuscule":
			_ciel.sky_top_color = Color(0.08, 0.12, 0.28)
			_ciel.sky_horizon_color = Color(0.85, 0.45, 0.25)
			_ciel.ground_horizon_color = Color(0.3, 0.2, 0.2)
			_ciel.ground_bottom_color = Color(0.02, 0.02, 0.03)
			_environnement.ambient_light_energy = 0.7
		_:
			_ciel.sky_top_color = Color(0.22, 0.42, 0.75)
			_ciel.sky_horizon_color = Color(0.68, 0.78, 0.88)
			_ciel.ground_horizon_color = Color(0.6, 0.68, 0.75)
			_ciel.ground_bottom_color = Color(0.1, 0.14, 0.18)
			_environnement.ambient_light_energy = 1.0
	return h


func _capturer_tout() -> void:
	DirAccess.make_dir_recursive_absolute(_sortie)
	for i in _plans.size():
		_montrer(i)
		for _k in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		var plan := _plans[i]
		var d: Protocole.DescriptionNavire = plan["navire"]
		var chemin := _sortie.path_join("%s_%s.png" % [d.nom, plan["nom"]])
		image.save_png(chemin)
		print("vitrine : %s (%d triangles)" % [chemin, _modele.get("triangles")])
	get_tree().quit()


func _unhandled_input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	if touche != null and touche.pressed and touche.keycode == KEY_SPACE and _sortie.is_empty():
		_montrer((_indice + 1) % _plans.size())
