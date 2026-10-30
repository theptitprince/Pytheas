# ETDEL © 2026 — vitrine des instruments de la cabine : démonstration avec des mesures d'exemple, et captures
#
# J9a (0.16.0). Affiche tous les instruments de phileas/poste/instruments/ avec des mesures d'exemple (valeurs de
# démonstration, sans physique : elles ne viennent pas du serveur) qui varient lentement ; l'interrupteur et l'AIS
# répondent comme le ferait le serveur (état publié une demi-seconde après l'ordre). Captures (fenêtre ouverte, pas
# en mode sans écran : le rendu hors écran en a besoin) :
#   "$GODOT_PYTHEAS" --path phileas res://poste/instruments/vitrine_instruments.tscn -- --capture <dossier>
# écrit dans <dossier> instrument_<nom>.png (tablette 1280 × 800) et instrument_<nom>_telephone.png (412 × 915) ;
# avec --variantes <dossier2>, aussi chaque instrument en bande (1600 × 260), sans mesure, éteint et hors service.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Style := preload("res://poste/instruments/style_openbridge.gd")

const NOMS: Array[String] = ["gps", "gyro", "magnetique", "loch", "anemometre", "clinometre", "ais"]
const TAILLES := {"": Vector2i(1280, 800), "_telephone": Vector2i(412, 915)}
const TAILLES_VARIANTES := {"_bande": Vector2i(1600, 260), "_carre": Vector2i(480, 480)}
const DELAI_SERVEUR := 0.5                 # s, état « publié » après un ordre (démonstration)

var description := Protocole.DescriptionNavire.new()
var etat := Protocole.EtatNavire.new()
var _instruments: Array[Control] = []
var _temps := 0.0
var _a_publier: Array[Dictionary] = []     # {"instant", "action"}


static func script_instrument(nom: String) -> GDScript:
	return load("res://poste/instruments/instrument_%s.gd" % nom) as GDScript


## Navire d'exemple.
static func description_exemple() -> Protocole.DescriptionNavire:
	var d := Protocole.DescriptionNavire.new()
	d.nom = "ferry_eflexer"
	d.modele = "ferry_eflexer"
	d.titre = "Ferry classe E-Flexer"
	d.Lpp = 202.0
	d.B = 27.8
	d.d = 6.4
	return d


## Mesures d'exemple (§ 2 du document d'interfaces : SI, radians), à l'instant `t` (s) de la démonstration.
static func mesures_exemple(t := 0.0) -> Dictionary:
	var cap := deg_to_rad(95.3 + 4.0 * sin(t / 12.0))
	var rot := deg_to_rad(12.5 * cos(t / 12.0)) / 60.0
	var gite := deg_to_rad(3.2 + 1.5 * sin(t / 3.0))
	var declinaison := deg_to_rad(0.6)
	var deviation := deg_to_rad(1.2)
	return {
		"gps": {"lat": 50.966612 + t * 1e-6, "lon": 1.851210 + t * 2e-6, "sog": 6.2, "cog": deg_to_rad(118.4),
				"utc": 1793361803.0 + t, "qualite": 1},
		"gyro": {"cap": cap, "rot": rot},
		"magnetique": {"cap": fposmod(cap - declinaison - deviation, TAU), "deviation": deviation,
				"declinaison": declinaison},
		"loch": {"u_eau": 6.4, "v_eau_avant": 0.15, "v_eau_arriere": -0.21, "u_fond": 6.2, "v_fond_avant": 0.36,
				"v_fond_arriere": -0.05},
		"anemometre": {"apparent_angle": deg_to_rad(35.0 + 3.0 * sin(t)), "apparent_vitesse": 9.4,
				"vrai_angle": deg_to_rad(62.0), "vrai_vitesse": 5.0, "vrai_direction": deg_to_rad(157.0)},
		"clinometre": {"gite": gite, "assiette": deg_to_rad(-0.4)},
	}


func _ready() -> void:
	description = description_exemple()
	etat.mesures = mesures_exemple()
	etat.ais_statut = 0
	var arguments := OS.get_cmdline_user_args()
	var i := arguments.find("--capture")
	if i >= 0 and i + 1 < arguments.size():
		var dossier := arguments[i + 1]
		if dossier.get_extension() == "png":
			dossier = dossier.get_base_dir()
		var j := arguments.find("--variantes")
		await _capturer(dossier, arguments[j + 1] if j >= 0 and j + 1 < arguments.size() else "")
		get_tree().quit()
		return
	for nom in NOMS:
		var instrument := _nouvel_instrument(nom)
		add_child(instrument)
		_instruments.append(instrument)
	_disposer()
	resized.connect(_disposer)


func _nouvel_instrument(nom: String) -> Control:
	var instrument: Control = script_instrument(nom).new()
	instrument.set("envoyer_afficheur", _afficheur)
	instrument.set("envoyer_ais", _ais)
	instrument.call("afficher_navire", description)
	instrument.call("afficher_etat", etat)
	return instrument


func _disposer() -> void:
	var colonnes := 4 if size.x >= size.y else 2
	var lignes := ceili(float(_instruments.size()) / colonnes)
	var case_taille := Vector2((size.x - 4.0 * (colonnes + 1)) / colonnes, (size.y - 4.0 * (lignes + 1)) / lignes)
	for i in _instruments.size():
		_instruments[i].position = Vector2(4.0 + (i % colonnes) * (case_taille.x + 4.0),
				4.0 + floori(float(i) / colonnes) * (case_taille.y + 4.0))
		_instruments[i].size = case_taille


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Style.FOND)


func _process(delta: float) -> void:
	if _instruments.is_empty():
		return
	_temps += delta
	etat.mesures = mesures_exemple(_temps)
	for k in range(_a_publier.size() - 1, -1, -1):
		if _temps >= float(_a_publier[k]["instant"]):
			(_a_publier[k]["action"] as Callable).call()
			_a_publier.remove_at(k)
	for instrument in _instruments:
		instrument.call("afficher_etat", etat)


## Ce que ferait le serveur : afficheur allumé ou éteint, publié après DELAI_SERVEUR.
func _afficheur(nom: String, marche: bool) -> void:
	var publier := func() -> void:
		if marche:
			etat.afficheurs.erase(nom)
		else:
			etat.afficheurs[nom] = false
	_a_publier.append({"instant": _temps + DELAI_SERVEUR, "action": publier})


## Ce que ferait le serveur : transpondeur AIS réglé, publié après DELAI_SERVEUR.
func _ais(en_service: bool, statut: int) -> void:
	var publier := func() -> void:
		etat.ais_en_service = en_service
		etat.ais_statut = statut
	_a_publier.append({"instant": _temps + DELAI_SERVEUR, "action": publier})


# --- Captures ---------------------------------------------------------------------------------------------------------

func _capturer(dossier: String, dossier_variantes: String) -> void:
	DirAccess.make_dir_recursive_absolute(dossier)
	for nom in NOMS:
		for suffixe: String in TAILLES:
			await _capture(nom, TAILLES[suffixe], dossier.path_join("instrument_%s%s.png" % [nom, suffixe]), "")
	if dossier_variantes.is_empty():
		return
	DirAccess.make_dir_recursive_absolute(dossier_variantes)
	for nom in NOMS:
		for suffixe: String in TAILLES_VARIANTES:
			await _capture(nom, TAILLES_VARIANTES[suffixe],
					dossier_variantes.path_join("instrument_%s%s.png" % [nom, suffixe]), "")
		for variante: String in ["sans_mesure", "eteint", "hors_service"]:
			await _capture(nom, Vector2i(640, 400),
					dossier_variantes.path_join("instrument_%s_%s.png" % [nom, variante]), variante)


## Une capture : l'instrument seul dans un rendu hors écran de la taille voulue.
func _capture(nom: String, taille: Vector2i, chemin: String, variante: String) -> void:
	var vue := SubViewport.new()
	vue.size = taille
	vue.transparent_bg = false
	vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vue)
	var e := Protocole.EtatNavire.new()
	e.mesures = {} if variante == "sans_mesure" else mesures_exemple()
	if variante == "eteint":
		e.afficheurs[nom] = false
	if variante == "hors_service":
		var liste := PackedStringArray(Protocole.INSTRUMENTS)
		liste.remove_at(liste.find(nom))
		e.instruments = liste
	var instrument := _nouvel_instrument(nom)
	instrument.size = Vector2(taille)
	vue.add_child(instrument)
	instrument.call("afficher_etat", e)
	instrument.call("afficher_etat", e)
	for _k in 4:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var image := vue.get_texture().get_image()
	var erreur := image.save_png(chemin)
	print("capture %s : %s" % [chemin, "écrite" if erreur == OK else "ERREUR %d" % erreur])
	vue.queue_free()
