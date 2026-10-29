# ETDEL © 2026 — passerelle 3D du poste : vue depuis la timonerie et les ailerons, mer, ciel, brume, décor, feux
#
# Vue « mixte statique » (choix d'ETDEL du 27/10/2026, docs/50 § 11.2) : points de vue FIXES sur la passerelle du
# navire joué (timonerie, aileron bâbord, aileron tribord), regard orientable sur 360° et en site (souris : glisser
# avec le bouton droit ; touches de la table, réglables ; molette : champ de vision, de la vue normale aux jumelles) ;
# décor statique tiré du message « zone » (relief simple extrudé depuis le trait de côte, bâtiments, amers, quais et
# défenses, bouées AISM région A, feux) ; mer, ciel, soleil, jour, crépuscule et nuit selon la hauteur du soleil
# publiée par le serveur ; brume selon la visibilité publiée (même loi que la portée des feux, socle/feux.gd).
# Aucune physique : la pose du navire est celle de l'interpolateur du poste (position, cap grille), la gîte celle du
# dernier état (lissée) ; le tangage et le pilonnement ne sont pas encore simulés (J13).
#
# Repères (cahier § 4.7, socle/repere.gd) : X Est, Y haut, Z Sud ; un navire a l'avant vers −Z local, le tribord vers
# +X local. Origine flottante : le navire joué reste à l'origine de la scène et le monde (`_monde`) est déplacé de
# −(e, 0, −n) à chaque image : les positions proches de l'œil restent petites, la simple précision de Godot ne fait pas
# trembler la vue (écart de l'ordre du millimètre dans une zone de 24 km). Courbure de la Terre et réfraction dans
# les shaders (vue3d/courbure.gdshaderinc) : la mer s'arrête à l'horizon de la passerelle, les objets lointains
# s'enfoncent derrière lui.
# Feux : point lumineux de taille constante à l'écran, allumé selon ses phases à l'heure de simulation affichée, de la
# couleur de son secteur, avec l'éclat de l'éclairement reçu (loi d'Allard par la visibilité publiée) ; invisible sous
# le seuil de perception (jour ou nuit).
class_name Passerelle3D
extends SubViewportContainer

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Feux := preload("res://socle/feux.gd")
const Ciel := preload("res://socle/ciel.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
const SHADER_MER := preload("res://poste/vue3d/mer.gdshader")
const SHADER_FEU := preload("res://poste/vue3d/feu.gdshader")
const SHADER_CIEL := preload("res://poste/vue3d/ciel.gdshader")
const SHADER_VITRE := preload("res://poste/vue3d/vitre.gdshader")

## Postes de vue.
const TIMONERIE := "timonerie"
const AILERON_BABORD := "babord"
const AILERON_TRIBORD := "tribord"
const ARRIERE := "arriere"
## J7 : plages de manœuvre avant et arrière (navire.toml [postes_de_vue], sinon estimées : PLAGE_ESTIMEE_*).
const PLAGE_AVANT := "plage_avant"
const PLAGE_ARRIERE := "plage_arriere"
## Postes de vue, dans l'ordre du passage au suivant : ceux de la passerelle dans le sens des aiguilles d'une montre
## (vu du dessus), puis les plages de manœuvre (J7).
const POSTES: Array[String] = [TIMONERIE, AILERON_TRIBORD, ARRIERE, AILERON_BABORD, PLAGE_AVANT, PLAGE_ARRIERE]
## J7 : noms des postes dans le protocole (message vue, POSTES_VUE) : les ailerons y sont « aileron_babord » et
## « aileron_tribord ».
const POSTES_PROTOCOLE := {TIMONERIE: "timonerie", AILERON_BABORD: "aileron_babord", AILERON_TRIBORD: "aileron_tribord",
		ARRIERE: "arriere", PLAGE_AVANT: "plage_avant", PLAGE_ARRIERE: "plage_arriere"}
## J7 : plage non déclarée (ESTIME, choix d'affichage) : à 6 % de L_OA de l'étrave ou du tableau, yeux à 1,80 m
## au-dessus du pont (franc-bord).
const PLAGE_ESTIMEE_RECUL := 0.06
const HAUTEUR_YEUX := 1.8
## Arrière de la passerelle : yeux 4 m en arrière de ceux de la timonerie, dans l'axe (ESTIME).
const RECUL_ARRIERE := 4.0
## Regard par défaut de chaque poste (relèvement relatif, degrés) : droit devant ; des ailerons, le long du bord
## vers l'arrière n'est qu'un choix parmi d'autres : vers l'extérieur, perpendiculaire à l'axe (accostage).
const REGARD_DEFAUT := {TIMONERIE: 0.0, AILERON_BABORD: -90.0, AILERON_TRIBORD: 90.0, ARRIERE: 180.0, PLAGE_AVANT: 0.0,
		PLAGE_ARRIERE: 180.0}
const CHAMP_DEFAUT := 40.0             # degrés, champ vertical de la vue normale (choix d'affichage, proche de la vue
                                       # naturelle sur un écran de bureau : question ouverte à ETDEL)
const CHAMP_MIN := 7.0                 # degrés : jumelles 7 × 50 environ (champ de 7° à 7,5°)
const CHAMP_MAX := 75.0
const SITE_MAX := 80.0                 # degrés
const PAS_REGARD := 2.0                # degrés par appui (touche tenue : répétée)
const SENSIBILITE_SOURIS := 0.15       # degrés par pixel, à champ normal
const PORTEE_VUE := 60000.0            # m : plan lointain de la caméra
const RAYON_MER := 60000.0             # m : la mer couvre au-delà de l'horizon des passerelles (< 25 km)
const LISSAGE_GITE := 4.0              # 1/s : la gîte publiée à 10 Hz est lissée pour la caméra
const TAILLE_FEU_PX := 9.0             # px : diamètre apparent d'un feu
## Estimation d'une passerelle non déclarée dans navire.toml (ESTIME, choix d'affichage : timonerie au tiers arrière,
## yeux à 1,5·B au-dessus de la flottaison, ailerons au bordé) ; le poste le signale.
const PASSERELLE_ESTIMEE_X := -0.3
const PASSERELLE_ESTIMEE_HAUTEUR := 1.5

## Couleurs du décor (choix de rendu ; aucune livrée réelle).
const COULEURS_TERRES := {
	"cote": Color(0.36, 0.38, 0.28), "ile": Color(0.38, 0.39, 0.29), "roche": Color(0.3, 0.29, 0.27),
	"jetee": Color(0.56, 0.55, 0.52), "terre_plein": Color(0.5, 0.49, 0.46), "colline": Color(0.24, 0.3, 0.2),
}
const COULEURS_BATIMENTS := {
	"terminal": Color(0.82, 0.8, 0.74), "bureau": Color(0.85, 0.83, 0.78), "hangar": Color(0.55, 0.6, 0.66),
	"bourg": Color(0.8, 0.74, 0.62), "industrie": Color(0.62, 0.6, 0.58),
}
const ROUGE := Color(0.7, 0.08, 0.06)
const VERT := Color(0.05, 0.45, 0.15)
const NOIR := Color(0.04, 0.04, 0.04)
const JAUNE := Color(0.9, 0.72, 0.05)
const BLANC := Color(0.9, 0.9, 0.88)

## Statistiques des images par seconde (mesure de --mesure-ips).
var images := 0

var _vue: SubViewport
var _monde: Node3D                     # décor, autres navires, feux : déplacé de −position du navire joué
var _decor: Node3D
var _navire: Node3D                    # navire joué, à l'origine
var _modele: Node3D
var _tete: Node3D                      # yeux de l'officier (poste de vue), enfant du navire
var _camera: Camera3D
var _mer: MeshInstance3D
var _materiau_mer: ShaderMaterial
var _sillage: MeshInstance3D
var _materiau_sillage: StandardMaterial3D
var _soleil: DirectionalLight3D
var _environnement: Environment
var _materiau_ciel: ShaderMaterial
var _feux: Array[Dictionary] = []      # {feu: Protocole.Feu, noeud, materiau, intensite}
var _autres := {}                      # nom → Node3D

var _description: Protocole.DescriptionNavire = null
var _descriptions := {}                # nom → DescriptionNavire
var _navire_joue := ""
var _passerelle_estimee := false
var _n := 0.0
var _e := 0.0
var _cap_grille := 0.0
var _gite_cible := 0.0
var _gite := 0.0
var _vitesse := 0.0
var _convergence := 0.0
var _heure := 0.0
var _visibilite := Protocole.VISIBILITE_DEFAUT
var _soleil_hauteur := deg_to_rad(40.0)
var _soleil_azimut := PI
var _pose_connue := false

var poste := TIMONERIE
var lacet := 0.0                       # degrés, relèvement relatif du regard (> 0 sur tribord)
var site := 0.0                        # degrés (> 0 vers le haut)
var champ := CHAMP_DEFAUT
var _glisser := false
var _regards := {}                     # poste → Vector2(lacet, site) mémorisés en le quittant


func _ready() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	_vue = SubViewport.new()
	_vue.msaa_3d = Viewport.MSAA_4X
	_vue.positional_shadow_atlas_size = 0
	_vue.handle_input_locally = false
	add_child(_vue)
	_construire_scene()
	_appliquer_eclairage()
	lacet = REGARD_DEFAUT[poste]


func _construire_scene() -> void:
	_environnement = Environment.new()
	_environnement.background_mode = Environment.BG_SKY
	var ciel := Sky.new()
	_materiau_ciel = ShaderMaterial.new()
	_materiau_ciel.shader = SHADER_CIEL
	ciel.sky_material = _materiau_ciel
	ciel.radiance_size = Sky.RADIANCE_SIZE_128
	_environnement.sky = ciel
	_environnement.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_environnement.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	_environnement.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	_environnement.fog_enabled = true
	_environnement.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	var monde_env := WorldEnvironment.new()
	monde_env.environment = _environnement
	_vue.add_child(monde_env)

	_soleil = DirectionalLight3D.new()
	_soleil.shadow_enabled = true
	_soleil.directional_shadow_max_distance = 600.0
	_soleil.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_vue.add_child(_soleil)

	_monde = Node3D.new()
	_vue.add_child(_monde)
	_decor = Node3D.new()
	_monde.add_child(_decor)

	_mer = MeshInstance3D.new()
	_mer.mesh = _maillage_mer()
	_materiau_mer = ShaderMaterial.new()
	_materiau_mer.shader = SHADER_MER
	_mer.material_override = _materiau_mer
	_mer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_vue.add_child(_mer)

	_navire = Node3D.new()
	_vue.add_child(_navire)
	_tete = Node3D.new()
	_navire.add_child(_tete)
	_camera = Camera3D.new()
	_camera.near = 0.2
	_camera.far = PORTEE_VUE
	_camera.fov = champ
	_camera.current = true
	_tete.add_child(_camera)


# --- Données de la session -------------------------------------------------------------------------------------

## Nouvelle zone : décor reconstruit.
func afficher_zone(zone: Protocole.Zone) -> void:
	for enfant in _decor.get_children():
		_decor.remove_child(enfant)
		enfant.queue_free()
	_feux.clear()
	if zone == null:
		return
	for terre in zone.terres:
		_ajouter_terre(terre)
	for balise in zone.balises:
		_ajouter_balise(balise)
	if zone.decor != null:
		for volume in zone.decor.batiments:
			_ajouter_batiment(volume)
		for volume in zone.decor.ouvrages:
			_ajouter_ouvrage(volume)
		for amer in zone.decor.amers:
			_ajouter_amer(amer)
		for feu in zone.decor.feux:
			_ajouter_feu(feu)


## Navires de l'exercice : navire joué reconstruit à l'échelle de sa description, autres navires de même.
func afficher_navires(navires: Protocole.Navires, navire_joue: String) -> void:
	_navire_joue = navire_joue
	_descriptions.clear()
	for nom: String in _autres:
		(_autres[nom] as Node3D).queue_free()
	_autres.clear()
	if navires == null:
		return
	for description in navires.liste:
		_descriptions[description.nom] = description
	_description = navires.navire(navire_joue)
	if _modele != null:
		_modele.queue_free()
		_modele = null
	if _description != null:
		_passerelle_estimee = _description.passerelle == null
		_modele = construire_navire(_description, true)
		_navire.add_child(_modele)
		_construire_sillage()
		_placer_tete()                      # poste et regard gardés (nouveau navire, même session)


## État publié : autres navires, gîte, vitesse, visibilité, soleil, convergence.
func recevoir_etat(etat: Protocole.Etat) -> void:
	if etat == null:
		return
	_visibilite = etat.environnement.visibilite if etat.environnement != null else Protocole.VISIBILITE_DEFAUT
	if not is_nan(etat.soleil_hauteur):
		_soleil_hauteur = etat.soleil_hauteur
		_soleil_azimut = etat.soleil_azimut
	for navire in etat.navires:
		if navire.nom == _navire_joue:
			_gite_cible = navire.gite
			_vitesse = navire.vitesse_surface
			_convergence = navire.convergence()
			continue
		_poser_autre(navire)
	_appliquer_eclairage()


## Pose interpolée du navire joué et heure de simulation affichée (s).
func poser(pose: Interpolateur.Pose, heure: float) -> void:
	if pose == null:
		return
	_n = pose.n
	_e = pose.e
	_cap_grille = pose.cap_grille
	_pose_connue = true
	if not is_nan(heure):
		_heure = heure


func nouvelle_session() -> void:
	_pose_connue = false
	for nom: String in _autres:
		(_autres[nom] as Node3D).queue_free()
	_autres.clear()


# --- Regard ---------------------------------------------------------------------------------------------------

## Poste de vue : timonerie, aileron bâbord ou tribord, arrière de la passerelle. Le regard de chaque poste est
## mémorisé (relatif au navire : il tourne avec lui) : en revenant à un poste, on regarde où l'on regardait en le
## quittant ; à la première visite, la direction par défaut du poste (REGARD_DEFAUT).
func choisir_poste(nom: String) -> void:
	if not POSTES.has(nom):
		return
	_regards[poste] = Vector2(lacet, site)
	poste = nom
	var memoire: Vector2 = _regards.get(nom, Vector2(REGARD_DEFAUT[nom], 0.0))
	lacet = memoire.x
	site = memoire.y
	_placer_tete()


## Poste suivant (sens > 0) ou précédent (sens < 0) dans l'ordre de POSTES.
func poste_suivant(sens: int) -> void:
	var indice := POSTES.find(poste)
	choisir_poste(POSTES[posmod(indice + (1 if sens > 0 else -1), POSTES.size())])


func tourner(d_lacet: float, d_site: float) -> void:
	lacet = wrapf(lacet + d_lacet, -180.0, 180.0)
	site = clampf(site + d_site, -SITE_MAX, SITE_MAX)
	_orienter_camera()


## Regard droit devant (relèvement relatif 0, site 0).
func regard_defaut() -> void:
	lacet = 0.0
	site = 0.0
	_orienter_camera()


## Champ de vision par défaut (fin des jumelles).
func champ_defaut() -> void:
	champ = CHAMP_DEFAUT
	_camera.fov = champ


func regler_regard(relevement_relatif: float, site_regard: float) -> void:
	lacet = wrapf(relevement_relatif, -180.0, 180.0)
	site = clampf(site_regard, -SITE_MAX, SITE_MAX)
	_orienter_camera()


func zoomer(facteur: float) -> void:
	champ = clampf(champ / facteur, CHAMP_MIN, CHAMP_MAX)
	_camera.fov = champ


## Position des yeux (repère navire : x avant, y tribord, hauteur au-dessus de la flottaison), selon le poste.
func position_oeil() -> Vector3:
	var p := passerelle_de(_description)
	if p == null:
		return Vector3(0.0, 0.0, 20.0)
	return position_poste(p, poste)


## Yeux au poste `nom` d'une passerelle (repère navire : x avant, y tribord, hauteur au-dessus de la flottaison).
static func position_poste(p: Protocole.Passerelle, nom: String) -> Vector3:
	match nom:
		AILERON_BABORD:
			return Vector3(p.x, -p.y_aileron, p.hauteur_oeil)
		AILERON_TRIBORD:
			return Vector3(p.x, p.y_aileron, p.hauteur_oeil)
		ARRIERE:
			return Vector3(p.x - RECUL_ARRIERE, 0.0, p.hauteur_oeil)
		PLAGE_AVANT:
			if not is_nan(p.plage_avant_x):
				return Vector3(p.plage_avant_x, 0.0, p.plage_avant_hauteur)
			return Vector3(p.L_OA * (0.5 - PLAGE_ESTIMEE_RECUL), 0.0, p.franc_bord + HAUTEUR_YEUX)
		PLAGE_ARRIERE:
			if not is_nan(p.plage_arriere_x):
				return Vector3(p.plage_arriere_x, 0.0, p.plage_arriere_hauteur)
			return Vector3(-p.L_OA * (0.5 - PLAGE_ESTIMEE_RECUL), 0.0, p.franc_bord + HAUTEUR_YEUX)
	return Vector3(p.x, 0.0, p.hauteur_oeil)


## J7 : poste de la passerelle 3D d'un nom du protocole (message vue) ; "" s'il est inconnu.
static func poste_du_protocole(nom: String) -> String:
	for poste_vue: String in POSTES_PROTOCOLE:
		if POSTES_PROTOCOLE[poste_vue] == nom:
			return poste_vue
	return ""


## J7 : champ de vision (degrés) borné à celui de la passerelle (jumelles à CHAMP_MIN).
func regler_champ(degres: float) -> void:
	champ = clampf(degres, CHAMP_MIN, CHAMP_MAX)
	_camera.fov = champ


func passerelle_estimee() -> bool:
	return _passerelle_estimee


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null:
		# Bouton droit ou du milieu tenu : le bouton gauche reste aux clics des incrustations.
		if bouton.button_index == MOUSE_BUTTON_RIGHT or bouton.button_index == MOUSE_BUTTON_MIDDLE:
			_glisser = bouton.pressed
			accept_event()
		elif bouton.pressed and bouton.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoomer(1.15)
			accept_event()
		elif bouton.pressed and bouton.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoomer(1.0 / 1.15)
			accept_event()
		return
	var mouvement := event as InputEventMouseMotion
	if mouvement != null and _glisser:
		var gain := SENSIBILITE_SOURIS * champ / CHAMP_DEFAUT
		tourner(-mouvement.relative.x * gain, mouvement.relative.y * gain)
		accept_event()


func _placer_tete() -> void:
	var oeil := position_oeil()
	_tete.position = Vector3(oeil.y, oeil.z, -oeil.x)
	_orienter_camera()


func _orienter_camera() -> void:
	if _tete == null:
		return
	_tete.rotation = Vector3(deg_to_rad(site), -deg_to_rad(lacet), 0.0)


# --- Image -------------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	images += 1
	if not is_visible_in_tree():
		return
	_gite = lerpf(_gite, _gite_cible, 1.0 - exp(-LISSAGE_GITE * delta))
	# Origine flottante : le navire joué reste à l'origine ; le monde est déplacé (calcul en double précision).
	_monde.position = Vector3(-_e, 0.0, _n)
	_navire.basis = Repere.basis_godot(_cap_grille, 0.0, _gite)
	_materiau_mer.set_shader_parameter("decalage", Vector2(fposmod(_e, 1000.0), fposmod(-_n, 1000.0)))
	_materiau_mer.set_shader_parameter("temps", fposmod(_heure, 100000.0))
	if _materiau_sillage != null:
		var force := clampf(_vitesse / 8.0, 0.0, 1.0)
		_materiau_sillage.albedo_color = Color(0.92, 0.95, 0.97, 0.55 * force)
		_sillage.visible = force > 0.02
	_animer_feux()


## Feux : allumé ou éteint selon les phases, couleur du secteur où se trouve l'œil, éclat selon l'éclairement.
func _animer_feux() -> void:
	var seuil := Feux.seuil(_soleil_hauteur)
	var oeil := _tete.global_position     # repère de la scène (origine au navire joué)
	var n_oeil := _n - oeil.z
	var e_oeil := _e + oeil.x
	for entree in _feux:
		var feu: Protocole.Feu = entree["feu"]
		var noeud: MeshInstance3D = entree["noeud"]
		var dn := feu.n - n_oeil
		var de := feu.e - e_oeil
		var distance := sqrt(dn * dn + de * de + (feu.hauteur - oeil.y) * (feu.hauteur - oeil.y))
		var allume := Feux.allume(feu.phases, _heure)
		var couleur := ""
		if allume:
			# Relèvement vrai du feu depuis l'œil : relèvement grille + convergence (ψ = ψ_g + γ, § 4.7).
			couleur = Feux.couleur_vue(feu.couleur, feu.secteurs, atan2(de, dn) + _convergence)
		var eclat := 0.0
		if not couleur.is_empty():
			eclat = Feux.eclat(Feux.eclairement(float(entree["intensite"]), distance, _visibilite), seuil)
		noeud.visible = eclat > 0.0
		if noeud.visible:
			var materiau: ShaderMaterial = entree["materiau"]
			materiau.set_shader_parameter("couleur", Feux.couleur_affichage(couleur))
			materiau.set_shader_parameter("eclat", eclat)


## Ciel, soleil, lumière ambiante et brume selon la hauteur du soleil et la visibilité publiées.
func _appliquer_eclairage() -> void:
	var lumiere := Ciel.eclairage(_soleil_hauteur)
	var direction := Ciel.direction_soleil(_soleil_hauteur, _soleil_azimut - _convergence)
	_soleil.light_energy = float(lumiere["soleil"])
	_soleil.light_color = lumiere["couleur_soleil"]
	_soleil.visible = float(lumiere["soleil"]) > 0.001
	if _soleil.visible:
		var haut := Vector3.UP if absf(direction.y) < 0.999 else Vector3.FORWARD
		_soleil.basis = Basis.looking_at(-direction, haut)
	_materiau_ciel.set_shader_parameter("zenith", lumiere["zenith"])
	_materiau_ciel.set_shader_parameter("horizon", lumiere["horizon"])
	_materiau_ciel.set_shader_parameter("lueur", lumiere["lueur"])
	_materiau_ciel.set_shader_parameter("couleur_soleil", lumiere["couleur_soleil"])
	_materiau_ciel.set_shader_parameter("direction_soleil", direction)
	_materiau_ciel.set_shader_parameter("etoiles", clampf(-rad_to_deg(_soleil_hauteur) / 12.0 - 0.3, 0.0, 1.0))
	_environnement.ambient_light_energy = float(lumiere["ciel"])
	_environnement.background_energy_multiplier = 1.0
	_materiau_mer.set_shader_parameter("couleur_profonde", lumiere["mer"])
	# Brume : extinction de Koschmieder ; couleur de l'horizon, grisée par la brume épaisse.
	var densite := Ciel.densite_brume(_visibilite)
	_environnement.fog_density = densite
	var horizon: Color = lumiere["horizon"]
	var gris := Color(horizon.get_luminance(), horizon.get_luminance(), horizon.get_luminance())
	var epaisseur := clampf((5000.0 - _visibilite) / 4500.0, 0.0, 1.0)
	_environnement.fog_light_color = horizon.lerp(gris * 0.85, epaisseur)
	_environnement.fog_sky_affect = epaisseur
	_environnement.fog_light_energy = 1.0


# --- Construction du décor -----------------------------------------------------------------------------------------

static func materiau(couleur: Color, rugosite := 0.9) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER_DECOR
	m.set_shader_parameter("couleur", couleur)
	m.set_shader_parameter("rugosite", rugosite)
	return m


## Point de la scène d'un point (n, e) à la hauteur h (m au-dessus du zéro hydrographique), repère du monde.
static func point_scene(n: float, e: float, h: float) -> Vector3:
	return Repere.position_godot(n, e, -h)


func _instance(maillage: Mesh, couleur: Color, position := Vector3.ZERO, parent: Node3D = null) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = maillage
	instance.material_override = materiau(couleur)
	instance.position = position
	(_decor if parent == null else parent).add_child(instance)
	return instance


func _ajouter_terre(terre: Protocole.Terre) -> void:
	var contour := PackedVector2Array()
	for i in terre.n.size():
		contour.append(Vector2(terre.e[i], -terre.n[i]))     # plan horizontal de la scène : (X, Z)
	var maillage := prisme(contour, -3.0, terre.altitude)
	if maillage == null:
		return
	var couleur: Color = COULEURS_TERRES.get(terre.genre, COULEURS_TERRES["cote"])
	_instance(maillage, couleur)


func _ajouter_batiment(volume: Protocole.Volume) -> void:
	var contour := PackedVector2Array()
	for i in volume.n.size():
		contour.append(Vector2(volume.e[i], -volume.n[i]))
	var maillage := prisme(contour, volume.base - 0.5, volume.base + volume.hauteur)
	if maillage != null:
		_instance(maillage, COULEURS_BATIMENTS.get(volume.genre, Color(0.75, 0.73, 0.68)))


func _ajouter_ouvrage(volume: Protocole.Volume) -> void:
	var couleur := NOIR if volume.genre == "defense" else Color(0.82, 0.8, 0.72)
	for i in range(volume.n.size() - 1):
		var a := point_scene(volume.n[i], volume.e[i], volume.base)
		var b := point_scene(volume.n[i + 1], volume.e[i + 1], volume.base)
		var longueur := Vector2(b.x - a.x, b.z - a.z).length()
		if longueur <= 0.0:
			continue
		var boite := BoxMesh.new()
		boite.size = Vector3(volume.largeur, volume.hauteur, longueur)
		var instance := _instance(boite, couleur, (a + b) * 0.5 + Vector3(0.0, volume.hauteur * 0.5, 0.0))
		instance.rotation.y = atan2(b.x - a.x, b.z - a.z)


func _ajouter_amer(amer: Protocole.Amer) -> void:
	var racine := Node3D.new()
	racine.position = point_scene(amer.n, amer.e, amer.base)
	_decor.add_child(racine)
	var h := amer.hauteur
	match amer.genre:
		"chateau_eau":
			_instance(cylindre(1.6, 1.6, 0.0, h * 0.7), BLANC, Vector3.ZERO, racine)
			_instance(cylindre(4.0, 7.0, h * 0.7, h), Color(0.82, 0.82, 0.8), Vector3.ZERO, racine)
		"clocher":
			_instance(boite(5.0, 5.0, h * 0.6), Color(0.72, 0.68, 0.58), Vector3(0.0, h * 0.3, 0.0), racine)
			_instance(cylindre(3.4, 0.01, h * 0.6, h, 4), Color(0.25, 0.27, 0.3), Vector3.ZERO, racine)
		"cheminee":
			var bandes := 7
			for k in bandes:
				var couleur := ROUGE if k % 2 == 0 else BLANC
				_instance(cylindre(2.6 - 0.8 * k / bandes, 2.6 - 0.8 * (k + 1) / bandes, h * k / bandes,
						h * (k + 1) / bandes), couleur, Vector3.ZERO, racine)
		"grue":
			_instance(boite(2.0, 2.0, h * 0.75), JAUNE, Vector3(0.0, h * 0.375, 0.0), racine)
			_instance(boite(1.5, 1.5, 38.0), JAUNE, Vector3(0.0, h * 0.75, -14.0), racine)
			_instance(boite(6.0, 8.0, 4.0), Color(0.3, 0.3, 0.3), Vector3(0.0, h * 0.75 - 2.0, 3.0), racine)
		_:
			_instance(boite(4.0, 4.0, h), Color(0.7, 0.7, 0.7), Vector3(0.0, h * 0.5, 0.0), racine)


## Bouée AISM, région A : forme et couleurs du genre (latérales : cylindrique rouge et conique verte ; cardinales,
## danger isolé, eaux saines, spéciale : bouées à espar, bandes et voyants de leur genre).
func _ajouter_balise(balise: Protocole.Balise) -> void:
	var racine := Node3D.new()
	racine.position = point_scene(balise.n, balise.e, 0.0)
	racine.name = "Balise_" + balise.nom.validate_node_name()
	_decor.add_child(racine)
	match balise.genre:
		"laterale_babord":
			_instance(cylindre(1.2, 1.2, -0.5, 2.6), ROUGE, Vector3.ZERO, racine)
			_instance(cylindre(0.12, 0.12, 2.6, 3.6), ROUGE, Vector3.ZERO, racine)
			_instance(cylindre(0.4, 0.4, 3.6, 4.3), ROUGE, Vector3.ZERO, racine)
		"laterale_tribord":
			_instance(cylindre(1.25, 0.05, -0.5, 3.2), VERT, Vector3.ZERO, racine)
			_instance(cylindre(0.1, 0.1, 3.2, 3.6), VERT, Vector3.ZERO, racine)
			_instance(cylindre(0.45, 0.0, 3.6, 4.3), VERT, Vector3.ZERO, racine)
		"danger_isole":
			_espar(racine, [NOIR, ROUGE, NOIR], 7.0)
			_instance(sphere(0.35), NOIR, Vector3(0.0, 7.6, 0.0), racine)
			_instance(sphere(0.35), NOIR, Vector3(0.0, 8.4, 0.0), racine)
		"eaux_saines":
			var flotteur := _instance(cylindre(1.2, 0.5, -0.5, 4.5, 16), ROUGE, Vector3.ZERO, racine)
			var rayures := flotteur.material_override as ShaderMaterial
			rayures.set_shader_parameter("couleur2", BLANC)
			rayures.set_shader_parameter("rayures", 8.0)
			_instance(sphere(0.4), ROUGE, Vector3(0.0, 5.0, 0.0), racine)
		"speciale":
			_espar(racine, [JAUNE], 4.0)
			for angle: float in [PI / 4.0, -PI / 4.0]:
				var branche := _instance(boite(0.12, 0.12, 1.0), JAUNE, Vector3(0.0, 4.5, 0.0), racine)
				branche.rotation.z = angle
		_:
			if balise.genre.begins_with("cardinale_"):
				var bandes := {"cardinale_nord": [JAUNE, NOIR], "cardinale_sud": [NOIR, JAUNE],
						"cardinale_est": [NOIR, JAUNE, NOIR], "cardinale_ouest": [JAUNE, NOIR, JAUNE]}
				_espar(racine, bandes[balise.genre], 5.5)
				# Voyants : deux cônes noirs ; N pointes en haut, S en bas, E opposés par la base, W par la pointe.
				var pointes := {"cardinale_nord": [true, true], "cardinale_sud": [false, false],
						"cardinale_est": [true, false], "cardinale_ouest": [false, true]}
				var sens: Array = pointes[balise.genre]
				for k in 2:
					var bas := 6.0 + 0.85 * (1 - k)
					var en_haut: bool = sens[k]
					_instance(cylindre(0.4 if en_haut else 0.0, 0.0 if en_haut else 0.4, bas, bas + 0.7), NOIR,
							Vector3.ZERO, racine)
			else:
				_espar(racine, [Color(0.6, 0.6, 0.6)], 4.0)


## Bouée à espar : flotteur et fût de bandes horizontales (de bas en haut), hauteur `haut` au-dessus de l'eau.
func _espar(racine: Node3D, bandes: Array, haut: float) -> void:
	_instance(cylindre(1.2, 1.2, -0.5, 1.0), bandes[0], Vector3.ZERO, racine)
	var bas := 1.0
	var pas := (haut - bas) / bandes.size()
	for k in bandes.size():
		_instance(cylindre(0.45, 0.4, bas + pas * k, bas + pas * (k + 1)), bandes[k], Vector3.ZERO, racine)


func _ajouter_feu(feu: Protocole.Feu) -> void:
	# Support à terre (phare, tourelle, mât) du niveau de la mer au foyer ; la partie dans le relief est cachée.
	if feu.support in ["phare", "tourelle", "mat"]:
		var racine := Node3D.new()
		racine.position = point_scene(feu.n, feu.e, 0.0)
		_decor.add_child(racine)
		var haut := maxf(feu.hauteur - 1.0, 1.0)
		match feu.support:
			"phare":
				_instance(cylindre(3.0, 2.2, 0.0, haut - 2.5), BLANC, Vector3.ZERO, racine)
				_instance(cylindre(1.6, 1.6, haut - 2.5, haut + 1.0), Color(0.15, 0.15, 0.15), Vector3.ZERO, racine)
			"tourelle":
				_instance(cylindre(1.3, 1.0, 0.0, haut), BLANC if feu.couleur == "blanc" else (
						ROUGE if feu.couleur == "rouge" else VERT), Vector3.ZERO, racine)
			"mat":
				_instance(cylindre(0.15, 0.15, 0.0, haut), Color(0.85, 0.85, 0.85), Vector3.ZERO, racine)
				_instance(boite(2.0, 0.1, 1.5), BLANC, Vector3(0.0, haut - 0.6, 0.0), racine)
	var quad := QuadMesh.new()
	quad.size = Vector2(1.0, 1.0)
	var noeud := MeshInstance3D.new()
	noeud.mesh = quad
	var materiau_feu := ShaderMaterial.new()
	materiau_feu.shader = SHADER_FEU
	materiau_feu.set_shader_parameter("taille_px", TAILLE_FEU_PX)
	noeud.material_override = materiau_feu
	noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	noeud.position = point_scene(feu.n, feu.e, feu.hauteur)
	noeud.extra_cull_margin = 16384.0
	_decor.add_child(noeud)
	_feux.append({"feu": feu, "noeud": noeud, "materiau": materiau_feu, "intensite": Feux.intensite(feu.portee)})


func _poser_autre(etat: Protocole.EtatNavire) -> void:
	if not _autres.has(etat.nom):
		var description: Protocole.DescriptionNavire = _descriptions.get(etat.nom)
		if description == null:
			return
		var modele := construire_navire(description, false)
		_monde.add_child(modele)
		_autres[etat.nom] = modele
	var noeud: Node3D = _autres[etat.nom]
	noeud.transform = Repere.transform_godot(etat.n, etat.e, 0.0, etat.cap_grille, 0.0, etat.gite)


# --- Navires ---------------------------------------------------------------------------------------------------

## Passerelle d'une description ; estimée (constantes PASSERELLE_ESTIMEE_*) si le navire n'en déclare pas.
static func passerelle_de(description: Protocole.DescriptionNavire) -> Protocole.Passerelle:
	if description == null:
		return null
	if description.passerelle != null:
		return description.passerelle
	var p := Protocole.Passerelle.new()
	p.x = PASSERELLE_ESTIMEE_X * description.Lpp
	p.y_aileron = 0.5 * description.B
	p.hauteur_oeil = PASSERELLE_ESTIMEE_HAUTEUR * description.B
	p.L_OA = 1.04 * description.Lpp
	p.franc_bord = maxf(0.5 * description.d, 0.05 * description.Lpp)
	p.chateau_arriere = p.x - 0.06 * description.Lpp
	p.chateau_avant = p.x + 0.02 * description.Lpp
	p.chateau_hauteur = maxf(p.hauteur_oeil - p.franc_bord + 1.0, 1.0)
	return p


## Modèle simple d'un navire, à l'échelle de sa description (repère local : avant −Z, tribord +X, haut +Y, origine au
## milieu de Lpp à la flottaison) : coque à étrave pointue, pavois de l'avant, gaillard (mât avant du pétrolier), pont selon le type
## (pétrolier : tuyauteries longitudinales et manifold au milieu ; ferry : brise-lames et apparaux de mouillage),
## château jusqu'au pont de la passerelle, timonerie vitrée (montants, vitres de façade inclinées vers l'avant,
## allège, pupitre, plafond, plancher), ailerons ouverts avec pavois et main courante. Formes et dimensions : ESTIME,
## tirées de la description (Lpp, B, d) et de sa passerelle (navire.toml [postes_de_vue] et [silhouette]).
static func construire_navire(description: Protocole.DescriptionNavire, joue: bool) -> Node3D:
	var p := passerelle_de(description)
	var racine := Node3D.new()
	var L := p.L_OA
	var B := description.B
	var demi := 0.5 * B
	var avant := 0.5 * L
	var arriere := -0.5 * L
	var epaule := avant - 0.18 * L
	var fb := p.franc_bord
	# Contour du pont (x avant, y tribord) → plan de la scène locale (X = y, Z = −x).
	var contour := PackedVector2Array([
		Vector2(-demi * 0.92, -arriere), Vector2(demi * 0.92, -arriere), Vector2(demi, -(arriere + 0.08 * L)),
		Vector2(demi, -epaule), Vector2(demi * 0.55, -(avant - 0.05 * L)), Vector2(0.0, -avant),
		Vector2(-demi * 0.55, -(avant - 0.05 * L)), Vector2(-demi, -epaule), Vector2(-demi, -(arriere + 0.08 * L)),
	])
	_piece(racine, prisme(contour, -description.d, fb), COQUE_COULEUR, 0.7)
	_piece(racine, prisme(contour, fb, fb + 0.05), PONT_COULEUR, 0.85)
	# Pavois de l'avant, de l'épaule à l'étrave : arête claire qui dessine l'avant vu de la passerelle.
	for i: int in [3, 4, 5, 6]:
		var a := contour[i]
		var b := contour[i + 1]
		_poutre(racine, Vector3(a.x, fb + 0.6, a.y), Vector3(b.x, fb + 0.6, b.y), 0.25, 1.2, BLANC)
	# Gaillard : pont surélevé de 2,5 m sur l'avant (12 % de L_OA), mât avant.
	var debut_gaillard := avant - 0.12 * L
	var w0 := demi * (1.0 - 0.45 * (0.18 - 0.12) / 0.13)
	var gaillard := PackedVector2Array([Vector2(-w0, -debut_gaillard), Vector2(w0, -debut_gaillard),
			Vector2(demi * 0.55, -(avant - 0.05 * L)), Vector2(0.0, -avant), Vector2(-demi * 0.55, -(avant - 0.05 * L))])
	_piece(racine, prisme(gaillard, fb, fb + 2.5), COQUE_COULEUR, 0.7)
	_piece(racine, prisme(gaillard, fb + 2.5, fb + 2.55), PONT_COULEUR, 0.85)
	# Treuils de mouillage sur le gaillard.
	for cote: float in [-1.0, 1.0]:
		_piece(racine, boite(1.6, 2.4, 1.3), Color(0.15, 0.25, 0.4), 0.7,
				Vector3(cote * 0.3 * w0, fb + 2.55 + 0.65, -(debut_gaillard + 0.03 * L)))
	var petrolier := description.type_navire.to_lower().contains("trolier")
	if petrolier:
		# Mât avant, seulement sur le pétrolier (passerelle à l'arrière : loin, il reste fin). Sur les ferries, passerelle
		# à l'avant, il masquait l'axe devant l'officier (remarque d'ETDEL) : pas de mât avant.
		var hauteur_mat := clampf(0.06 * L, 8.0, 20.0)
		_piece(racine, cylindre(0.35, 0.25, fb + 2.5, fb + 2.5 + hauteur_mat, 8), BLANC, 0.6,
				Vector3(0.0, 0.0, -(avant - 0.07 * L)))
		# Tuyauteries de cargaison dans l'axe, du château au gaillard, et manifold transversal au milieu.
		var depart := p.chateau_avant + 3.0
		for y: float in [-1.5, 0.0, 1.5]:
			_poutre(racine, Vector3(y, fb + 1.0, -depart), Vector3(y, fb + 1.0, -debut_gaillard), 0.5, 0.5,
					Color(0.75, 0.75, 0.72))
		_poutre(racine, Vector3(-demi * 0.85, fb + 1.6, 0.0), Vector3(demi * 0.85, fb + 1.6, 0.0), 0.6, 0.6,
				Color(0.75, 0.75, 0.72))
		for cote: float in [-1.0, 1.0]:
			for k in 4:
				_piece(racine, cylindre(0.3, 0.3, fb, fb + 1.6, 8), Color(0.75, 0.75, 0.72), 0.6,
						Vector3(cote * demi * (0.55 + 0.08 * k), 0.0, 0.0))
		# Passerelle de circulation (catwalk) au-dessus des tuyauteries.
		_poutre(racine, Vector3(3.5, fb + 2.4, -depart), Vector3(3.5, fb + 2.4, -debut_gaillard), 1.0, 0.15,
				Color(0.6, 0.6, 0.58))
	else:
		# Ferry : brise-lames en V devant le château, pont garage fermé (coque haute).
		var pointe := Vector3(0.0, fb + 3.4, -(debut_gaillard + 0.5 * (avant - debut_gaillard)))
		for cote: float in [-1.0, 1.0]:
			_poutre(racine, pointe, Vector3(cote * w0 * 0.85, fb + 3.4, -(debut_gaillard + 2.0)), 0.3, 1.8, BLANC)
	# Château, jusqu'au pont de la passerelle (la timonerie est construite à part, au-dessus).
	var largeur_chateau := B * 0.92
	var plancher := p.hauteur_oeil - 1.8
	# Le château s'arrête à la façade de la timonerie (timonerie à l'avant du château, navire.toml) : l'avant du navire
	# reste visible par les vitres de façade.
	var chateau_avant := minf(p.chateau_avant, p.x + 1.2)
	var longueur_chateau := maxf(chateau_avant - p.chateau_arriere, 1.0)
	var haut_chateau := maxf(plancher, fb + 2.0)
	_piece(racine, boite(largeur_chateau, longueur_chateau, haut_chateau - fb), Color(0.88, 0.88, 0.85), 0.6,
			Vector3(0.0, 0.5 * (fb + haut_chateau), -(p.chateau_arriere + 0.5 * longueur_chateau)))
	racine.add_child(_timonerie(p, largeur_chateau, joue))
	racine.add_child(_ailerons(p, largeur_chateau))
	return racine


const COQUE_COULEUR := Color(0.16, 0.19, 0.23)
const PONT_COULEUR := Color(0.33, 0.36, 0.32)
const INTERIEUR := Color(0.62, 0.63, 0.62)
const PLAFOND := Color(0.16, 0.17, 0.18)
const PUPITRE := Color(0.09, 0.1, 0.11)
const MONTANT := Color(0.12, 0.13, 0.14)
## Inclinaison des vitres de façade vers l'avant (haut en avant) : 15°, valeur courante des passerelles (ESTIME ;
## l'inclinaison évite les reflets intérieurs).
const INCLINAISON_VITRES := 0.2617993877991494
const LARGEUR_VITRE := 1.6            # m entre montants (ESTIME)
const LARGEUR_MONTANT := 0.09         # m (ESTIME)


## Pièce de décor du navire : maillage, couleur, position locale.
static func _piece(parent: Node3D, maillage: Mesh, couleur: Color, rugosite: float,
		position := Vector3.ZERO) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = maillage
	instance.material_override = materiau(couleur, rugosite)
	instance.position = position
	parent.add_child(instance)
	return instance


## Poutre (boîte) de section largeur × hauteur entre deux points du plan horizontal (même hauteur).
static func _poutre(parent: Node3D, a: Vector3, b: Vector3, largeur: float, hauteur: float, couleur: Color) -> void:
	var longueur := Vector2(b.x - a.x, b.z - a.z).length()
	if longueur <= 0.0:
		return
	var instance := _piece(parent, boite(largeur, longueur, hauteur), couleur, 0.7, (a + b) * 0.5)
	instance.rotation.y = atan2(b.x - a.x, b.z - a.z)


## Timonerie : plancher, plafond, toit, allège et linteau, montants (vrais secteurs aveugles), vitres de façade
## inclinées vers l'avant, vitres latérales et arrière, pupitre sous les vitres de façade, sans essuie-glaces. Les
## vitres n'ont qu'une face, tournée vers le dehors : invisibles de l'intérieur. Plancher 1,80 m sous les yeux, allège à
## 1,0 m, haut des vitres à 2,45 m (au-dessus des 2,0 m de la règle de visibilité, OMI MSC/Circ.982), plafond à 2,65 m ;
## façade 1,2 m devant les yeux, fond 5 m derrière (ESTIME, choix d'affichage).
static func _timonerie(p: Protocole.Passerelle, largeur: float, interieur: bool) -> Node3D:
	var racine := Node3D.new()
	var plancher := p.hauteur_oeil - 1.8
	var allege := plancher + 1.0
	var linteau := plancher + 2.45
	var plafond := plancher + 2.65
	var avant := -(p.x + 1.2)
	var arriere := -(p.x - 5.0)
	var profondeur := arriere - avant
	var milieu := 0.5 * (avant + arriere)
	var demi := 0.5 * largeur
	var recul := tan(INCLINAISON_VITRES) * (linteau - allege)     # le haut des vitres avance d'autant
	var murs := Color(0.55, 0.56, 0.55)
	# Plancher, plafond (sombre : pas d'éblouissement la nuit), toit.
	_piece(racine, boite(largeur, profondeur, 0.1), PUPITRE, 0.9, Vector3(0.0, plancher - 0.05, milieu))
	_piece(racine, boite(largeur, profondeur + recul, 0.05), PLAFOND, 0.95, Vector3(0.0, plafond, milieu - 0.5 * recul))
	_piece(racine, boite(largeur + 0.6, profondeur + recul + 0.6, 0.15), murs, 0.6,
			Vector3(0.0, plafond + 0.12, milieu - 0.5 * recul))
	# Allège (sous les vitres) et linteau (au-dessus) sur les quatre faces.
	for face: Array in [[Vector3(largeur, 0.0, 0.15), avant, 0.0], [Vector3(largeur, 0.0, 0.15), arriere, 0.0]]:
		var taille: Vector3 = face[0]
		_piece(racine, boite(taille.x, taille.z, allege - plancher), murs, 0.6,
				Vector3(0.0, 0.5 * (plancher + allege), float(face[1])))
	_piece(racine, boite(largeur, 0.15, plafond - linteau), murs, 0.6,
			Vector3(0.0, 0.5 * (linteau + plafond), avant - recul))
	_piece(racine, boite(largeur, 0.15, plafond - linteau), murs, 0.6, Vector3(0.0, 0.5 * (linteau + plafond), arriere))
	for cote: float in [-1.0, 1.0]:
		_piece(racine, boite(0.15, profondeur, allege - plancher), murs, 0.6,
				Vector3(cote * demi, 0.5 * (plancher + allege), milieu))
		_piece(racine, boite(0.15, profondeur + recul, plafond - linteau), murs, 0.6,
				Vector3(cote * demi, 0.5 * (linteau + plafond), milieu - 0.5 * recul))
	# Montants de façade, inclinés comme les vitres.
	# Nombre impair de vitres de façade : une vitre, pas un montant, dans l'axe devant l'officier.
	var nombre := maxi(roundi(largeur / LARGEUR_VITRE), 3)
	if nombre % 2 == 0:
		nombre += 1
	for k in nombre + 1:
		var x := -demi + largeur * k / nombre
		var montant := _piece(racine, boite(LARGEUR_MONTANT, 0.12, (linteau - allege) / cos(INCLINAISON_VITRES)), MONTANT, 0.7,
				Vector3(x, 0.5 * (allege + linteau), avant - 0.5 * recul))
		montant.rotation.x = -INCLINAISON_VITRES
	# Montants latéraux et arrière (vitres droites).
	var nombre_cote := maxi(roundi(profondeur / LARGEUR_VITRE), 2)
	for cote: float in [-1.0, 1.0]:
		for k in range(1, nombre_cote):
			_piece(racine, boite(LARGEUR_MONTANT, LARGEUR_MONTANT, linteau - allege), MONTANT, 0.7,
					Vector3(cote * demi, 0.5 * (allege + linteau), avant + profondeur * k / nombre_cote))
	for k in range(1, nombre):
		_piece(racine, boite(LARGEUR_MONTANT, LARGEUR_MONTANT, linteau - allege), MONTANT, 0.7,
				Vector3(-demi + largeur * k / nombre, 0.5 * (allege + linteau), arriere))
	# Vitres (une face vers le dehors).
	var vitre_face := _vitre(racine, Vector2(largeur, (linteau - allege) / cos(INCLINAISON_VITRES)),
			Vector3(0.0, 0.5 * (allege + linteau), avant - 0.5 * recul - 0.02))
	vitre_face.rotation = Vector3(INCLINAISON_VITRES, PI, 0.0)    # ordre YXZ : demi-tour, puis inclinaison
	var vitre_arriere := _vitre(racine, Vector2(largeur, linteau - allege), Vector3(0.0, 0.5 * (allege + linteau),
			arriere + 0.02))
	vitre_arriere.rotation = Vector3.ZERO
	for cote: float in [-1.0, 1.0]:
		var vitre := _vitre(racine, Vector2(profondeur, linteau - allege),
				Vector3(cote * (demi + 0.02), 0.5 * (allege + linteau), milieu))
		vitre.rotation.y = cote * PI / 2.0
	if interieur:
		# Pupitre sous les vitres de façade (rebord de 0,9 m), sobre : les écrans restent en incrustation 2D.
		_piece(racine, boite(largeur * 0.7, 0.9, allege - 0.05 - plancher), PUPITRE, 0.8,
				Vector3(0.0, 0.5 * (plancher + allege - 0.05), avant + 0.45))
		_piece(racine, boite(largeur * 0.7, 0.95, 0.04), Color(0.2, 0.21, 0.22), 0.5,
				Vector3(0.0, allege - 0.03, avant + 0.47))
	return racine


static func _vitre(parent: Node3D, taille: Vector2, position: Vector3) -> MeshInstance3D:
	var quad := QuadMesh.new()
	quad.size = taille
	var instance := MeshInstance3D.new()
	instance.mesh = quad
	var m := ShaderMaterial.new()
	m.shader = SHADER_VITRE
	instance.material_override = m
	instance.position = position
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	return instance


## Ailerons ouverts : plancher au niveau de la timonerie, du château jusqu'à y_aileron + 0,5 m, pavois de 1,1 m et main
## courante sur l'avant, le bout et l'arrière (ESTIME).
static func _ailerons(p: Protocole.Passerelle, largeur_chateau: float) -> Node3D:
	var racine := Node3D.new()
	var plancher := p.hauteur_oeil - 1.8
	var avant := -(p.x + 1.75)
	var arriere := -(p.x - 1.75)
	var couleur := Color(0.86, 0.86, 0.83)
	for cote: float in [-1.0, 1.0]:
		var interieur := 0.5 * largeur_chateau
		var exterieur := maxf(p.y_aileron + 0.5, interieur + 0.5)
		var largeur := exterieur - interieur
		var centre: float = cote * 0.5 * (interieur + exterieur)
		_piece(racine, boite(largeur, arriere - avant, 0.25), couleur, 0.6,
				Vector3(centre, plancher - 0.125, 0.5 * (avant + arriere)))
		for bord: float in [avant, arriere]:
			_piece(racine, boite(largeur, 0.08, 1.1), couleur, 0.6, Vector3(centre, plancher + 0.55, bord))
			_piece(racine, boite(largeur, 0.18, 0.08), Color(0.55, 0.4, 0.25), 0.5, Vector3(centre, plancher + 1.12, bord))
		_piece(racine, boite(0.08, arriere - avant, 1.1), couleur, 0.6,
				Vector3(cote * exterieur, plancher + 0.55, 0.5 * (avant + arriere)))
		_piece(racine, boite(0.18, arriere - avant, 0.08), Color(0.55, 0.4, 0.25), 0.5,
				Vector3(cote * exterieur, plancher + 1.12, 0.5 * (avant + arriere)))
	return racine


func _construire_sillage() -> void:
	if _sillage != null:
		_sillage.queue_free()
	var p := passerelle_de(_description)
	var longueur := 2.5 * p.L_OA
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var debut := 0.5 * p.L_OA                # Z local de l'arrière (avant vers −Z)
	var largeur_debut := 0.45 * _description.B
	var largeur_fin := 1.6 * _description.B
	var tranches := 16
	for k in tranches:
		var z0 := debut + longueur * k / tranches
		var z1 := debut + longueur * (k + 1) / tranches
		var w0 := lerpf(largeur_debut, largeur_fin, float(k) / tranches)
		var w1 := lerpf(largeur_debut, largeur_fin, float(k + 1) / tranches)
		var a0 := 1.0 - float(k) / tranches
		var a1 := 1.0 - float(k + 1) / tranches
		var points := [Vector3(-w0, 0.05, z0), Vector3(w0, 0.05, z0), Vector3(w1, 0.05, z1), Vector3(-w1, 0.05, z1)]
		var alphas := [a0, a0, a1, a1]
		for i: int in [0, 2, 1, 0, 3, 2]:
			surface.set_color(Color(1.0, 1.0, 1.0, alphas[i]))
			surface.set_normal(Vector3.UP)
			surface.add_vertex(points[i])
	_sillage = MeshInstance3D.new()
	_sillage.mesh = surface.commit()
	_materiau_sillage = StandardMaterial3D.new()
	_materiau_sillage.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_materiau_sillage.vertex_color_use_as_albedo = true
	_materiau_sillage.cull_mode = BaseMaterial3D.CULL_DISABLED
	_materiau_sillage.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	_materiau_sillage.roughness = 0.9
	_sillage.material_override = _materiau_sillage
	_sillage.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_navire.add_child(_sillage)


# --- Géométrie --------------------------------------------------------------------------------------------------

## Prisme droit d'un polygone simple du plan horizontal (points (X, Z) de la scène), de `bas` à `haut` (Y) : dessus
## triangulé et parois ; null si le polygone n'est pas triangulable.
static func prisme(contour: PackedVector2Array, bas: float, haut: float) -> ArrayMesh:
	var triangles := Geometry2D.triangulate_polygon(contour)
	if triangles.is_empty():
		return null
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in range(0, triangles.size(), 3):
		var a := contour[triangles[k]]
		var b := contour[triangles[k + 1]]
		var c := contour[triangles[k + 2]]
		_triangle(surface, Vector3(a.x, haut, a.y), Vector3(b.x, haut, b.y), Vector3(c.x, haut, c.y), Vector3.UP)
	var nombre := contour.size()
	for i in nombre:
		var a := contour[i]
		var b := contour[(i + 1) % nombre]
		var arete := b - a
		if arete.length() <= 0.0:
			continue
		var normale := Vector2(arete.y, -arete.x).normalized()
		var milieu := (a + b) * 0.5
		if Geometry2D.is_point_in_polygon(milieu + normale * minf(0.01 * arete.length(), 0.05), contour):
			normale = -normale
		var n3 := Vector3(normale.x, 0.0, normale.y)
		var a_bas := Vector3(a.x, bas, a.y)
		var b_bas := Vector3(b.x, bas, b.y)
		var a_haut := Vector3(a.x, haut, a.y)
		var b_haut := Vector3(b.x, haut, b.y)
		_triangle(surface, a_bas, b_bas, b_haut, n3)
		_triangle(surface, a_bas, b_haut, a_haut, n3)
	return surface.commit()


## Triangle ajouté avec la normale `normale`, dans l'ordre qui le rend visible de ce côté (Godot : faces avant dans le
## sens des aiguilles d'une montre vues de face).
static func _triangle(surface: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, normale: Vector3) -> void:
	if (b - a).cross(c - a).dot(normale) > 0.0:
		var t := b
		b = c
		c = t
	for sommet: Vector3 in [a, b, c]:
		surface.set_normal(normale)
		surface.add_vertex(sommet)


## Tronc de cône vertical (rayons en bas et en haut), de `bas` à `haut`.
static func cylindre(rayon_bas: float, rayon_haut: float, bas: float, haut: float, segments := 12) -> ArrayMesh:
	var maillage := CylinderMesh.new()
	maillage.bottom_radius = rayon_bas
	maillage.top_radius = rayon_haut
	maillage.height = maxf(haut - bas, 0.01)
	maillage.radial_segments = segments
	maillage.rings = 1
	# CylinderMesh est centré sur son origine : sommets remontés pour aller de `bas` à `haut`.
	var resultat := ArrayMesh.new()
	var tableaux := maillage.get_mesh_arrays()
	var sommets: PackedVector3Array = tableaux[Mesh.ARRAY_VERTEX]
	var decalage := Vector3(0.0, 0.5 * (bas + haut), 0.0)
	for i in sommets.size():
		sommets[i] = sommets[i] + decalage
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	resultat.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	return resultat


static func boite(x: float, z: float, y: float) -> BoxMesh:
	var maillage := BoxMesh.new()
	maillage.size = Vector3(x, y, z)
	return maillage


static func sphere(rayon: float) -> SphereMesh:
	var maillage := SphereMesh.new()
	maillage.radius = rayon
	maillage.height = 2.0 * rayon
	maillage.radial_segments = 12
	maillage.rings = 6
	return maillage


## Mer : disque de RAYON_MER m en anneaux de plus en plus larges (la courbure abaisse chaque sommet).
static func _maillage_mer() -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var secteurs := 96
	var rayons := PackedFloat64Array([0.0])
	var r := 20.0
	while r < RAYON_MER:
		rayons.append(r)
		r *= 1.12
	rayons.append(RAYON_MER)
	for k in range(rayons.size() - 1):
		for s in secteurs:
			var a0 := TAU * s / secteurs
			var a1 := TAU * (s + 1) / secteurs
			var p00 := Vector3(rayons[k] * cos(a0), 0.0, rayons[k] * sin(a0))
			var p01 := Vector3(rayons[k] * cos(a1), 0.0, rayons[k] * sin(a1))
			var p10 := Vector3(rayons[k + 1] * cos(a0), 0.0, rayons[k + 1] * sin(a0))
			var p11 := Vector3(rayons[k + 1] * cos(a1), 0.0, rayons[k + 1] * sin(a1))
			_triangle(surface, p00, p10, p11, Vector3.UP)
			if k > 0:
				_triangle(surface, p00, p11, p01, Vector3.UP)
	return surface.commit()
