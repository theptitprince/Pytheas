# ETDEL © 2026 — vitrine des navires 3D (outil hors jeu) : chaque navire de profil, de trois quarts avant et arrière,
# de jour et de nuit avec ses feux, ses marques de jour (0.15.1), ses livrées nommées (0.18.0), capturé en images
#
# Lancement (avec une fenêtre : le rendu n'existe pas en --headless) :
#   godot --path phileas res://navires3d/vitrine.tscn -- --sortie <dossier> [--navire kvlcc2] [--plan profil_jour]
#         [--prefixe coherence_] [--rendu standard] [--livree <nom>]
# Sans --sortie, la vitrine reste ouverte sur le premier plan (Espace : plan suivant). `--prefixe` : plans dont le nom
# commence ainsi ; les plans « coherence_* » (audit de cohérence géométrique de la 0.15.1) font le tour de chaque
# navire de près et regardent depuis la timonerie et les ailerons meublés (vue3d/timonerie.gd). `--livree` : livrée
# nommée de tous les plans (nom ajouté au nom des images). Plans « livrees_* » (0.18.0) : chaque livrée du modèle
# (« defaut » puis les livrées nommées) de trois quarts avant, de jour, dans livrees_<modele>_<livree>.png, puis la
# planche de toutes les livrées du modèle côte à côte, livrees_<modele>_planche.png (`--prefixe livrees_`).
# `--vues` (0.26.0) : vues de la fiche de manœuvre de tous les navires qui en ont une, ou de `--navire` : profil et dessus en
# projection orthogonale, fond transparent, dans Pytheas/navires/<nom>/ (vue_profil.png, vue_dessus.png, vues.json) ; à relancer quand
# le modèle d'un navire change.
# Les descriptions des navires sont celles que le serveur publierait (message navires des scénarios d'essai :
# passerelle, feux) et l'apparence vient de la section [apparence] de leur navire.toml, lues par l'interpréteur Python du dépôt
# Pytheas voisin (.venv) : la vitrine montre les navires tels que la vue 3D les recevra.
extends Node3D

const Protocole := preload("res://reseau/protocole.gd")
const Timonerie := preload("res://poste/vue3d/timonerie.gd")
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")

const SCENARIOS: Array[String] = ["essai_libre", "essai_eflexer_libre", "essai_ferry_libre", "essai_peche_libre"]
## 0.18.0 : feux d'un navire en pêche, faisant route (règle 26 : feux de pêche, de côté et de poupe ; feu de mât
## éteint), plans « peche_* » des navires qui portent des feux de pêche.
const FEUX_EN_PECHE: Array[String] = ["cote_babord", "cote_tribord", "poupe", "peche_vert", "peche_rouge", "peche_blanc"]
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
## 0.26.0 : tous les navires qui ont une fiche de manœuvre (`--vues`).
const SCRIPT_VUES := "from pytheas.banc_essais.fiches import imprimer_navires_vues; imprimer_navires_vues()"
const VUE_LARGEUR_MAX := 3000.0      # pixels
const VUE_HAUTEUR_MAX := 1400.0
const VUE_MARGE := 1.0               # m autour du navire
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
var _prefixe := ""
var _rendu := Navire3D.RENDU_STANDARD
var _livree := ""
var _vues := false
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
	if _vues:
		_capturer_vues.call_deferred()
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
			"--prefixe":
				_prefixe = suivant
			"--rendu":
				_rendu = Navire3D.niveau_rendu(suivant)
			"--livree":
				_livree = suivant
			"--vues":
				_vues = true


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
	var racine := ProjectSettings.globalize_path("res://").path_join("../Pytheas").simplify_path()   # dépôt Pytheas, à côté
	var python := racine.path_join(".venv/Scripts/python.exe")
	if not FileAccess.file_exists(python):
		python = "python"
	var sortie := []
	# Noms entre apostrophes : Windows retire les guillemets d'un argument de ligne de commande.
	var noms := PackedStringArray()
	for scenario in SCENARIOS:
		noms.append("'%s'" % scenario)
	OS.set_environment("PYTHONPATH", racine)     # le code du dépôt Pytheas, pas celui installé dans .venv
	var script := SCRIPT_VUES if _vues else SCRIPT_PYTHON % ("[" + ", ".join(noms) + "]")
	var code := OS.execute(python, ["-c", script], sortie, true)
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
## (fraction de L_OA) ou distance_m (m), cible (repère navire) ou vers_marques (drisse des marques de jour), heure
## (« jour », « nuit », « crepuscule »), feux (noms), marques (lettres hissées), mer, interieur}. Les plans
## « photo_* » reprennent l'angle des photographies de comparaison (docs/recherches/j8_navires_3d.md § 3.2.1).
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
			{"nom": "photo_profil", "azimut": -90.0, "site": 1.0, "distance": 1.25, "cible": milieu, "heure": "jour"},
			{"nom": "photo_aerien_avant", "azimut": 36.0, "site": 17.0, "distance": 0.95, "cible": milieu,
				"heure": "jour"},
			{"nom": "photo_quai_avant", "azimut": 30.0, "site": 2.0, "distance": 1.1, "cible": milieu, "heure": "jour"},
			{"nom": "photo_dessus", "azimut": -150.0, "site": 72.0, "distance": 1.15, "cible": milieu,
				"heure": "jour"},
			{"nom": "photo_arriere", "azimut": -150.0, "site": 4.0, "distance": 0.75, "cible": milieu,
				"heure": "jour"},
		]
		# Ailerons (0.15.1) : de près, de dessous (fenêtre au plancher), et vus de l'aileron tribord vers l'arrière le long
		# du bord et vers le bas à travers la fenêtre du plancher.
		var aileron := Vector3(p.x - 2.0, p.y_aileron, p.hauteur_oeil - 1.0)
		liste.append({"nom": "aileron_proche", "azimut": 40.0, "site": 6.0, "distance_m": 38.0, "cible": aileron,
				"heure": "jour"})
		liste.append({"nom": "aileron_dessous", "azimut": 75.0, "site": -22.0, "distance_m": 22.0,
				"cible": Vector3(p.x - 0.7, p.y_aileron, p.hauteur_oeil - 2.2), "heure": "jour"})
		liste.append({"nom": "vue_aileron_arriere", "oeil": Vector3(p.x, p.y_aileron, p.hauteur_oeil),
				"regard": Vector3(-1.0, 0.1, -0.32), "heure": "jour", "interieur": true})
		liste.append({"nom": "vue_aileron_bas", "oeil": Vector3(p.x, p.y_aileron, p.hauteur_oeil),
				"regard": Vector3(-0.22, 0.0, -1.0), "heure": "jour", "interieur": true})
		var de_peche := d.indice_feu("peche_blanc") >= 0
		for marques: String in ["BLB", "BB", "B", "C"] + (["VH"] if de_peche else []):
			liste.append({"nom": "marques_" + marques, "azimut": 50.0, "site": 4.0, "distance_m": 42.0,
					"vers_marques": true, "heure": "jour", "marques": marques})
		if de_peche:
			# 0.18.0 : navire de pêche en pêche, de nuit (trois quarts avant et arrière, travers) et de jour (marque).
			liste.append_array([
				{"nom": "peche_nuit_avant", "azimut": 35.0, "site": 3.0, "distance": 2.2, "cible": milieu, "heure": "nuit",
					"feux": FEUX_EN_PECHE},
				{"nom": "peche_nuit_arriere", "azimut": 145.0, "site": 3.0, "distance": 2.2, "cible": milieu,
					"heure": "nuit", "feux": FEUX_EN_PECHE + ["ponts"]},
				{"nom": "peche_nuit_travers", "azimut": -90.0, "site": 2.0, "distance": 2.5, "cible": milieu,
					"heure": "nuit", "feux": FEUX_EN_PECHE},
				{"nom": "peche_jour_marque", "azimut": 40.0, "site": 5.0, "distance": 1.6, "cible": milieu,
					"heure": "jour", "marques": "VH"},
			])
		liste.append({"nom": "marques_BLB_loin", "azimut": 60.0, "site": 2.0, "distance": 0.9, "cible": milieu,
				"heure": "jour", "marques": "BLB"})
		liste.append_array(_plans_coherence(d, p))
		# Livrées (0.18.0) : la livrée par défaut puis chaque livrée nommée, de trois quarts avant, de jour ; la dernière
		# image d'un modèle porte la planche (images du modèle réunies, capture seulement).
		var noms_livrees := PackedStringArray([""])
		noms_livrees.append_array(Navire3D.Livree.noms_livrees(_apparences.get(d.nom, {})))
		for i in noms_livrees.size():
			var nom_livree := noms_livrees[i]
			liste.append({"nom": "livrees_" + (nom_livree if not nom_livree.is_empty() else "defaut"),
					"fichier": "livrees_%s_%s" % [d.nom, nom_livree if not nom_livree.is_empty() else "defaut"],
					"azimut": 38.0, "site": 7.0, "distance": 1.05, "cible": milieu, "heure": "jour",
					"livree": nom_livree, "planche": i == noms_livrees.size() - 1})
		for plan: Dictionary in liste:
			if not _filtre_plan.is_empty() and plan["nom"] != _filtre_plan:
				continue
			if not _prefixe.is_empty() and not String(plan["nom"]).begins_with(_prefixe):
				continue
			plan["navire"] = d
			_plans.append(plan)


## Plans de l'audit de cohérence géométrique (0.15.1) : tour du navire de près (étrave, pont avant, passerelle et
## ailerons, mâts, cheminée, embarcations, arrière, ponts et rambardes), puis regards depuis la timonerie meublée et
## les ailerons (avant, travers, arrière), et depuis le bordé des plages de manœuvre (homme debout, œil 0,3 m en
## dedans du bordé : hauteur des pavois et des lisses). Cibles en fractions de la passerelle publiée (ESTIME).
func _plans_coherence(d: Protocole.DescriptionNavire, p: Protocole.Passerelle) -> Array:
	var L := p.L_OA
	var fb := p.franc_bord
	var av := 0.5 * L
	var ar := -0.5 * L
	var plancher := p.hauteur_oeil - 1.8
	var toit := plancher + 2.8
	var x_mat_ar := p.chateau_arriere
	var z_mat_ar := toit + 6.0
	var i_ar := d.indice_feu("mat_arriere")
	if i_ar >= 0:
		x_mat_ar = d.feux[i_ar].x
		z_mat_ar = d.feux[i_ar].z - 4.0
	# Embarcations : niche de l'E-Flexer, surplomb du ferry de 100 m, flanc du château du pétrolier (gabarits.gd).
	var x_emb := p.chateau_arriere + 6.0
	var y_emb := 0.42 * d.B
	var z_emb := fb + 4.0
	match Navire3D.gabarit_de(d, _apparences.get(d.nom, {})):
		"ferry_eflexer":
			x_emb = av - 0.407 * L
			y_emb = 0.5 * d.B
			z_emb = plancher - 5.0
		"ferry_hiroshima":
			x_emb = p.chateau_avant - 0.46 * (p.chateau_avant - p.chateau_arriere)
			y_emb = 0.5 * d.B
			z_emb = fb + 2.0
	var plans := [
		{"nom": "coherence_etrave", "azimut": 25.0, "site": 8.0, "distance_m": 45.0,
			"cible": Vector3(av - 8.0, 0.0, fb + 2.0)},
		{"nom": "coherence_etrave_dessus", "azimut": 20.0, "site": 38.0, "distance_m": 45.0,
			"cible": Vector3(av - 14.0, 0.0, fb + 1.0)},
		{"nom": "coherence_pont_avant", "azimut": 70.0, "site": 28.0, "distance_m": 60.0,
			"cible": Vector3(av - 0.12 * L, 0.0, fb + 1.0)},
		{"nom": "coherence_passerelle_face", "azimut": 4.0, "site": 6.0, "distance_m": 70.0,
			"cible": Vector3(p.x, 0.0, plancher + 1.0)},
		{"nom": "coherence_aileron_tribord", "azimut": 55.0, "site": 6.0, "distance_m": 24.0,
			"cible": Vector3(p.x - 1.0, p.y_aileron - 1.0, plancher)},
		{"nom": "coherence_aileron_dessous", "azimut": 100.0, "site": -14.0, "distance_m": 22.0,
			"cible": Vector3(p.x - 1.0, p.y_aileron - 2.5, plancher - 2.0)},
		{"nom": "coherence_aileron_arriere", "azimut": 150.0, "site": 10.0, "distance_m": 26.0,
			"cible": Vector3(p.x - 2.0, p.y_aileron - 1.0, plancher)},
		{"nom": "coherence_mat_radar", "azimut": 40.0, "site": 12.0, "distance_m": 34.0,
			"cible": Vector3(p.x - 2.0, 0.0, toit + 5.0)},
		{"nom": "coherence_toit_passerelle", "azimut": 140.0, "site": 30.0, "distance_m": 40.0,
			"cible": Vector3(p.x - 3.0, 0.0, toit)},
		{"nom": "coherence_cheminee_mat_arriere", "azimut": 110.0, "site": 12.0, "distance_m": 55.0,
			"cible": Vector3(x_mat_ar - 10.0, 0.0, z_mat_ar - 2.0)},
		{"nom": "coherence_embarcations", "azimut": 80.0, "site": 6.0, "distance_m": 38.0,
			"cible": Vector3(x_emb, y_emb, z_emb)},
		{"nom": "coherence_embarcations_dessus", "azimut": 70.0, "site": 35.0, "distance_m": 34.0,
			"cible": Vector3(x_emb, y_emb - 2.0, z_emb)},
		{"nom": "coherence_arriere", "azimut": 155.0, "site": 12.0, "distance_m": 55.0,
			"cible": Vector3(ar + 10.0, 0.0, fb)},
		{"nom": "coherence_arriere_dessus", "azimut": 175.0, "site": 35.0, "distance_m": 45.0,
			"cible": Vector3(ar + 12.0, 0.0, fb)},
		{"nom": "coherence_tableau", "azimut": 178.0, "site": 3.0, "distance_m": 45.0,
			"cible": Vector3(ar, 0.0, 0.5 * fb)},
		{"nom": "coherence_ponts_milieu", "azimut": 60.0, "site": 30.0, "distance_m": 90.0,
			"cible": Vector3(0.0, 0.0, fb + 4.0)},
	]
	# Regards de l'intérieur (timonerie meublée, ailerons) : regard = (avant, tribord, haut) du navire.
	var oeil := Vector3(p.x, 0.0, p.hauteur_oeil)
	var aileron := Vector3(p.x, p.y_aileron, p.hauteur_oeil)
	var babord := Vector3(p.x, -p.y_aileron, p.hauteur_oeil)
	for regard: Array in [["timonerie_avant", oeil, Vector3(1.0, 0.0, -0.18)],
			["timonerie_avant_bas", oeil, Vector3(1.0, 0.0, -0.47)],
			["timonerie_avant_tribord", oeil, Vector3(1.0, 1.0, -0.2)],
			["timonerie_avant_babord", oeil, Vector3(1.0, -1.0, -0.2)],
			["timonerie_travers_tribord", oeil, Vector3(0.0, 1.0, -0.15)],
			["timonerie_travers_babord", oeil, Vector3(0.0, -1.0, -0.15)],
			["timonerie_arriere", oeil + Vector3(-1.0, 0.0, 0.0), Vector3(-1.0, 0.0, -0.1)],
			["timonerie_plafond", oeil, Vector3(1.0, 0.3, 0.6)],
			["aileron_avant", aileron, Vector3(1.0, 0.0, -0.15)],
			["aileron_avant_bas", aileron, Vector3(1.0, 0.25, -0.6)],
			["aileron_travers", aileron, Vector3(0.0, 1.0, -0.2)],
			["aileron_arriere", aileron, Vector3(-1.0, 0.1, -0.2)],
			["aileron_vers_timonerie", aileron, Vector3(0.1, -1.0, -0.15)],
			["aileron_babord_avant", babord, Vector3(1.0, 0.0, -0.15)]]:
		plans.append({"nom": "coherence_vue_" + str(regard[0]), "oeil": regard[1], "regard": regard[2],
				"interieur": true, "mobilier": true})
	# Plages de manœuvre : homme debout au bordé (œil 1,7 m au-dessus du pont, 0,3 m en dedans du livet), vers le bord
	# et vers l'avant ou l'arrière.
	for plage: Array in [["plage_avant", p.plage_avant_x, 1.0], ["plage_arriere", p.plage_arriere_x, -1.0]]:
		var x := float(plage[1])
		if is_nan(x):
			continue
		plans.append({"nom": "coherence_bord_" + str(plage[0]), "plage": x, "sens": float(plage[2])})
	for plan: Dictionary in plans:
		plan["heure"] = "jour"
	return plans


func _montrer(i: int) -> void:
	_indice = i
	var plan := _plans[i]
	var d: Protocole.DescriptionNavire = plan["navire"]
	if _modele != null:
		_modele.queue_free()
	var options := {"interieur": bool(plan.get("interieur", false)), "livree": str(plan.get("livree", _livree))}
	_modele = Navire3D.construire(d, _rendu, _apparences.get(d.nom, {}), options)
	add_child(_modele)
	var p := Navire3D.passerelle_de(d, _apparences.get(d.nom, {}))
	_camera.near = 0.05 if plan.has("oeil") or plan.has("plage") else 0.5
	if bool(plan.get("mobilier", false)):
		var mobilier := Timonerie.new(_modele.get("timonerie"))
		_modele.add_child(mobilier.racine)
	if plan.has("plage"):
		# Homme debout au bordé de la plage : œil 1,7 m au-dessus du pont, 0,3 m en dedans du livet, regard vers le bord
		# et un peu vers l'avant (plage avant) ou l'arrière (plage arrière), vers le bas.
		var coque: RefCounted = _modele.get("coque")
		var x := float(plan["plage"])
		var pont: float = coque.call("hauteur_pont", x)
		var bord: float = coque.call("demi_largeur", x, pont - 0.05)
		var oeil := Vector3(x, bord - 0.3, pont + 1.7)
		var regard := Vector3(0.5 * float(plan["sens"]), 1.0, -0.8)
		_camera.fov = 70.0
		_camera.position = Vector3(oeil.y, oeil.z, -oeil.x)
		_camera.look_at(_camera.position + Vector3(regard.y, regard.z, -regard.x), Vector3.UP)
	elif plan.has("oeil"):
		var oeil: Vector3 = plan["oeil"]
		var regard: Vector3 = plan["regard"]
		_camera.fov = 55.0
		_camera.position = Vector3(oeil.y, oeil.z, -oeil.x)
		_camera.look_at(_camera.position + Vector3(regard.y, regard.z, -regard.x), Vector3.UP)
	else:
		var cible: Vector3 = plan.get("cible", Vector3.ZERO)
		var drisse: Dictionary = _modele.get("drisse_marques")
		if plan.get("vers_marques", false) and not drisse.is_empty():
			cible = Vector3(float(drisse["x"]), float(drisse["y"]), float(drisse["haut"]) - 2.5)
		var azimut := deg_to_rad(float(plan["azimut"]))
		var site := deg_to_rad(float(plan["site"]))
		# 0.18.0 : petit navire (moins de 40 m) cadré comme un navire de 40 m (sinon trop près de la caméra).
		var distance := float(plan.get("distance_m", float(plan.get("distance", 1.0)) * maxf(p.L_OA, 40.0)))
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
	Navire3D.regler_marques(_modele, str(plan.get("marques", "")))
	Navire3D.animer(_modele, _camera.global_position, hauteur_soleil)


## Éclairage d'une heure : soleil, ciel, ambiance ; rend la hauteur du soleil (rad).
func _eclairer(heure: String, azimut_vue: float, hauteur_jour := 32.0) -> float:
	var hauteur := hauteur_jour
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
	var planche: Array[Image] = []
	for i in _plans.size():
		_montrer(i)
		for _k in 12:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var image := get_viewport().get_texture().get_image()
		var plan := _plans[i]
		var d: Protocole.DescriptionNavire = plan["navire"]
		var nom := str(plan.get("fichier", "%s_%s" % [d.nom, plan["nom"]]))
		if not _livree.is_empty() and not plan.has("livree"):
			nom += "_" + _livree
		var chemin := _sortie.path_join(nom + ".png")
		image.save_png(chemin)
		print("vitrine : %s (%d triangles)" % [chemin, _modele.get("triangles")])
		if plan.has("livree"):
			planche.append(image)
			if bool(plan.get("planche", false)):
				var chemin_planche := _sortie.path_join("livrees_%s_planche.png" % d.nom)
				_planche(planche).save_png(chemin_planche)
				print("vitrine : " + chemin_planche)
				planche.clear()
	get_tree().quit()


## 0.26.0 : vues de la fiche de manœuvre de chaque navire (pytheas/banc_essais/fiches_pdf.py) : profil vu de tribord, l'avant à
## droite ; dessus, l'avant à droite et bâbord en haut ; projection orthogonale, sans mer ni ombres. vues.json donne le cadre
## de chaque image en mètres : x depuis le milieu de Lpp, et h : hauteur au-dessus de la flottaison, ou distance vers bâbord.
func _capturer_vues() -> void:
	_mer.visible = false
	_soleil.shadow_enabled = false
	var vue := SubViewport.new()
	vue.transparent_bg = true
	vue.msaa_3d = Viewport.MSAA_8X
	vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vue)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect = Camera3D.KEEP_HEIGHT
	vue.add_child(camera)
	var navires := ProjectSettings.globalize_path("res://").path_join("../Pytheas/navires").simplify_path()
	for d in _navires:
		var modele := ModeleTiers.construire_navire(d, _rendu, _apparences.get(d.nom, {}), {})
		add_child(modele)
		Navire3D.regler_feux(modele, 0)
		Navire3D.regler_marques(modele, "")
		var boite := _boite_visible(modele)
		var x := [-boite.end.z - VUE_MARGE, -boite.position.z + VUE_MARGE]
		var fin_haut := boite.end.y + VUE_MARGE
		var debut_haut := boite.position.y - VUE_MARGE
		var babord := [-boite.end.x - VUE_MARGE, -boite.position.x + VUE_MARGE]
		var dossier := navires.path_join(d.nom)
		var cadres := {"format": 1}
		# Profil : caméra sur tribord, regard vers bâbord.
		var hauteur_soleil := _eclairer("jour", 90.0)
		var depuis := Vector3(boite.end.x + 100.0, 0.5 * (debut_haut + fin_haut), -0.5 * (x[0] + x[1]))
		cadres["profil"] = await _capturer_vue(vue, camera, modele, depuis, Vector3.LEFT, Vector3.UP, x, [debut_haut, fin_haut],
				boite.size.x + 200.0, hauteur_soleil, dossier.path_join("vue_profil.png"))
		# Dessus : caméra au zénith, bâbord en haut de l'image.
		hauteur_soleil = _eclairer("jour", 90.0, 62.0)
		depuis = Vector3(-0.5 * (babord[0] + babord[1]), boite.end.y + 100.0, -0.5 * (x[0] + x[1]))
		cadres["dessus"] = await _capturer_vue(vue, camera, modele, depuis, Vector3.DOWN, Vector3.LEFT, x, babord,
				boite.size.y + 200.0, hauteur_soleil, dossier.path_join("vue_dessus.png"))
		var fichier := FileAccess.open(dossier.path_join("vues.json"), FileAccess.WRITE)
		fichier.store_string(JSON.stringify(cadres, " ") + "\n")
		fichier.close()
		print("vitrine : vues de %s (%d triangles)" % [d.nom, modele.get("triangles")])
		modele.queue_free()
		await get_tree().process_frame
	ModeleTiers.oublier()
	get_tree().quit()


## Image d'une vue et son cadre : `x` et `h` (m, débuts et fins) tiennent l'image, sans en changer l'échelle.
func _capturer_vue(vue: SubViewport, camera: Camera3D, modele: Node3D, depuis: Vector3, regard: Vector3, haut: Vector3,
		x: Array, h: Array, profondeur: float, hauteur_soleil: float, chemin: String) -> Dictionary:
	var large := float(x[1]) - float(x[0])
	var haute := float(h[1]) - float(h[0])
	var echelle := minf(VUE_LARGEUR_MAX / large, VUE_HAUTEUR_MAX / haute)
	vue.size = Vector2i(ceili(large * echelle), ceili(haute * echelle))
	var fin_x := float(x[0]) + vue.size.x / echelle
	var fin_h := float(h[0]) + vue.size.y / echelle
	camera.size = vue.size.y / echelle
	camera.near = 1.0
	camera.far = profondeur
	camera.position = depuis + 0.5 * (vue.size.y / echelle - haute) * haut
	camera.position += 0.5 * (vue.size.x / echelle - large) * regard.cross(haut)
	camera.look_at(camera.position + regard, haut)
	Navire3D.animer(modele, camera.global_position, hauteur_soleil)
	for _k in 8:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	vue.get_texture().get_image().save_png(chemin)
	return {"image": chemin.get_file(), "x": [float(x[0]), fin_x], "h": [float(h[0]), fin_h]}


## Boîte (repère de la scène) de ce qui se dessine du modèle.
func _boite_visible(modele: Node3D) -> AABB:
	var boite := AABB()
	var premiere := true
	for instance in ModeleTiers._instances(modele):
		if instance.mesh == null or not instance.is_visible_in_tree():
			continue
		var morceau := instance.global_transform * instance.mesh.get_aabb()
		boite = morceau if premiere else boite.merge(morceau)
		premiere = false
	return boite


## Planche : images réunies sur deux colonnes, chacune à moitié de sa taille, dans l'ordre des livrées (la livrée par
## défaut en haut à gauche).
func _planche(images: Array[Image]) -> Image:
	var largeur := images[0].get_width() / 2
	var hauteur := images[0].get_height() / 2
	var lignes := (images.size() + 1) / 2
	var planche := Image.create(2 * largeur, lignes * hauteur, false, images[0].get_format())
	planche.fill(Color(0.06, 0.07, 0.08))
	for i in images.size():
		var petite := images[i].duplicate() as Image
		petite.resize(largeur, hauteur, Image.INTERPOLATE_LANCZOS)
		planche.blit_rect(petite, Rect2i(0, 0, largeur, hauteur), Vector2i((i % 2) * largeur, (i / 2) * hauteur))
	return planche


func _unhandled_input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	if touche != null and touche.pressed and touche.keycode == KEY_SPACE and _sortie.is_empty():
		_montrer((_indice + 1) % _plans.size())
