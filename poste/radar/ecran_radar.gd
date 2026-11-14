# ETDEL © 2026 — Phileas Radar : écran radar à la manière du Sperry BridgeMaster E (rôle de fenêtre radar, J20)
#
# Client radar (docs/20_instruments.md § 6.3, docs/50_postes.md § 11.4) : la vidéo brute du serveur arrive en UDP
# (video_radar.gd) ; tout le traitement d'affichage est fait ici, sur la carte graphique : image polaire traitée
# (traite.gdshader : STC, FTC, AUTO, gain, 8 niveaux) et instant du dernier écho de chaque case (trainees.gdshader),
# retraitées ligne par ligne au fil des rayons reçus, puis PPI rond (ppi.gdshader). Émission, échelle et impulsion
# partent au serveur (message radar), jamais réglées ici. Première version, sans ARPA.
# Aspect d'après les images d'ETDEL (docs/references_visuelles/radar_sperry_bridgemaster_e_ecran.png et
# radar_sperry_bridgemaster_e_pcbme.jpg) et la note docs/recherches/radar_bridgemaster_e.md (Sperry BridgeMaster E User
# Guide 65800010A-6, « UG ») ; rien n'est recopié d'une figure de la notice, sans logo. Disposition dessinée dans un
# repère de référence LARGEUR_REF × HAUTEUR_REF (proportions de l'écran du PCBME), mise à l'échelle et centrée.
# Commande à la souris comme la boule et les deux touches (UG 2.6–2.11) : clic gauche choisir ou basculer, clic droit
# liste ou annuler ; barre (GAIN, RAIN, SEA) : clic sur le libellé, déplacement horizontal de la souris ou molette, clic
# pour valider ; EBL et VRM : clic sur la valeur, la ligne ou le cercle suit le curseur dans le PPI, clic pour valider,
# ou saisis et tirés directement dans le PPI ; HL tenu : ligne de foi et synthétiques masqués (UG 3.9).
# Mesures seules (règle 4) : HDG du gyro, SOG et COG du GPS (flux instruments et NMEA de la cabine) ; instrument absent :
# tirets. Cap en haut : gisements relatifs, relèvements vrais par le gyro ; nord en haut (gyro exigé) : chaque rayon est
# tourné du cap porté par le rayon.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const VideoRadar := preload("res://poste/radar/video_radar.gd")
const SHADER_TRAITE := preload("res://poste/radar/traite.gdshader")
const SHADER_TRAINEES := preload("res://poste/radar/trainees.gdshader")
const SHADER_PPI := preload("res://poste/radar/ppi.gdshader")

const MILLE := 1852.0
const NOEUD := 1852.0 / 3600.0
## Échelles du radar du serveur (milles ; MSC.192(79) § 5.10.1, pytheas/serveur/capteurs/radar/antenne.py).
const ECHELLES: Array[float] = [0.25, 0.5, 0.75, 1.5, 3.0, 6.0, 12.0, 24.0]
const ECHELLE_DEFAUT := 6.0            # celle de l'émetteur du serveur sans réglage (NOTICE_RADAR.md)
## Cercles fixes : [pas (milles), nombre] par échelle. ESTIME : pas « rond » donnant 3 à 6 cercles, 6 dès 1,5 mille comme
## l'image d'ETDEL à 6 milles (RR 1.0 NM) ; table usuelle des radars de la CEI 62388, non relue.
const CERCLES := {0.25: [0.05, 5], 0.5: [0.1, 5], 0.75: [0.25, 3], 1.5: [0.25, 6], 3.0: [0.5, 6], 6.0: [1.0, 6],
		12.0: [2.0, 6], 24.0: [4.0, 6]}
## Traînées SHORT et LONG (s) selon l'échelle (UG 5.8–5.9, note radar_bridgemaster_e.md) : [échelle max, SHORT, LONG].
const DUREES_TRAINEES := [[0.25, 10.0, 30.0], [0.75, 15.0, 45.0], [3.0, 30.0, 90.0], [INF, 60.0, 180.0]]
const TRAINEES := ["OFF", "SHORT", "LONG"]
## Impulsions SP, MP, LP (UG 3.6 : SP jusqu'à 3 NM, MP de 0,5 à 24, LP dès 3) sur les six du FAR-2127 du serveur (bandes
## courte, moyenne, longue d'antenne.py) : [code, échelle min, échelle max, impulsion jusqu'au seuil, seuil (NM),
## impulsion au-delà]. ESTIME : la plus courte de la bande sur les petites échelles.
const IMPULSIONS := [["SP", 0.0, 3.0, 0.07e-6, 0.75, 0.15e-6], ["MP", 0.5, 24.0, 0.3e-6, 3.0, 0.5e-6],
		["LP", 3.0, 24.0, 0.7e-6, 6.0, 1.2e-6]]
## Palettes (UG 3.22–3.23 : intensités seules). ESTIME : intensités relatives.
const PALETTES := ["DAY", "NIGHT 1", "NIGHT 2", "NIGHT 3"]
const INTENSITES := [1.0, 0.7, 0.45, 0.28]
## Couleurs mesurées sur les images d'ETDEL : écritures vertes (PCBME), échos jaunes (BridgeMaster E), fond des barres
## gris (PCBME) ; curseur, EBL et VRM blancs, données en défaut rouges (UG 2.7, 4.2, 6.2 ; rouge : ESTIME).
const VERT := Color8(95, 189, 95)
const JAUNE := Color8(255, 255, 60)
const GRIS_BARRE := Color8(128, 128, 128)
const BLANC := Color(1, 1, 1)
const ROUGE := Color8(230, 40, 40)
const FOND := Color(0, 0, 0)
## Gain conseillé : léger chatoiement du fond (UG 3.13). 0,85 : seuil 2,5 dB, niveau 1 dès 6,25 dB au-dessus du bruit
## (traitement_radar.gdshaderinc), dépassé par 1,5 % des cases de bruit seul (puissance exponentielle : e^(−10^0,625)).
const GAIN_DEFAUT := 0.85
## FTC : longueur de la moyenne (m). ESTIME : constante de temps de 1 µs (c·τ/2 = 150 m), de l'ordre de l'impulsion
## longue, pour qu'un écho ponctuel ne s'efface pas lui-même ; de 1 à 32 cases.
const LONGUEUR_FTC := 150.0
## Réglage d'une barre : déplacement de la souris (unités de référence) pour 100 % ; pas d'un cran de molette. ESTIME.
const COURSE_BARRE := 200.0
const PAS_MOLETTE := 0.02
## Cap du gyro absent depuis ce délai (ms) : retour en cap en haut. ESTIME (trois périodes des phrases du gyro et plus).
const PERTE_CAP_MS := 5000
## Saisie directe d'une EBL ou d'un VRM dans le PPI : distance au trait (unités de référence). ESTIME.
const PRISE := 6.0

## Repère de référence (proportions de l'écran du PCBME, image d'ETDEL, sans la barre de titre).
const LARGEUR_REF := 975.0
const HAUTEUR_REF := 652.0
const CENTRE := Vector2(338, 326)
const R_VIDEO := 286.0
const TAILLE_TEXTE := 13.0
const ZONES := {
	"range": Rect2(14, 6, 124, 44), "plus": Rect2(138, 6, 24, 22), "moins": Rect2(138, 28, 24, 22),
	"rr": Rect2(14, 50, 148, 18), "tx": Rect2(14, 78, 100, 34), "emission": Rect2(14, 118, 72, 18),
	"impulsion": Rect2(14, 142, 36, 28), "hl": Rect2(14, 502, 30, 16), "gain": Rect2(14, 566, 92, 17),
	"rain": Rect2(14, 587, 92, 17), "sea": Rect2(14, 604, 92, 17), "mode": Rect2(106, 587, 48, 34),
	"mouvement": Rect2(657, 6, 63, 32), "presentation": Rect2(667, 46, 63, 18), "hdg": Rect2(738, 6, 225, 34),
	"sog": Rect2(738, 46, 225, 34), "trails": Rect2(728, 123, 235, 18), "alarme": Rect2(757, 232, 206, 28),
	"brill": Rect2(887, 581, 76, 18), "curseur": Rect2(600, 608, 363, 34),
}
## Tableau EBL et VRM : lignes EBL 1, VRM 1, EBL 2, VRM 2 (UG 6.2).
const TABLE_EBL := Rect2(758, 151, 205, 72)
const COLONNE_VALEUR := 108.0
const LIGNES_EBL := ["EBL 1", "VRM 1", "EBL 2", "VRM 2"]
## Défauts à la mise en service : EBL 5° et 355°, VRM 2,5 et 4,5 milles (UG 6.2–6.7).
const EBL_DEFAUT := [5.0, 355.0]
const VRM_DEFAUT := [2.5, 4.5]

## Posés par le poste avant l'ajout à l'arbre.
var client: Node = null                # ClientPytheas
var port_video := Protocole.PORT_VIDEO_DEFAUT
var essai := ""                        # --radar-essai

var video := VideoRadar.new()
var emission := false                  # démarrage toujours en veille (UG 2.2–2.11)
var echelle := ECHELLE_DEFAUT
var impulsion_choisie := 0.0           # s ; 0 : selon l'échelle (serveur)
var cercles := true
var nord_en_haut := false
var palette := 0
var automatique := false
var gain_man := GAIN_DEFAUT            # gain gardé à part en MAN et en AUTO (UG 3.13)
var gain_auto := GAIN_DEFAUT
var mer := 0.0
var pluie := 0.0
var trainees := 0                      # indice de TRAINEES
var ebl_actif := [false, false]
var ebl_valeur := [NAN, NAN]           # rad ; vrai si ebl_vrai, sinon relatif
var ebl_vrai := [false, false]
var vrm_actif := [false, false]
var vrm_distance := [NAN, NAN]         # m
var hl_tenu := false
## Mesures (rad, m/s ; NAN : instrument absent).
var hdg := NAN
var sog := NAN
var cog := NAN
var _mesures_recues := false           # un état du navire est arrivé (avant : pas de retour en cap en haut)
var _cap_vu_ms := 0                    # dernier cap du gyro reçu (horloge, ms)

var _vue_traite: SubViewport
var _vue_trainees: SubViewport
var _materiaux: Array[ShaderMaterial] = []
var _ppi: ColorRect
var _dessus: Control
var _liste_brill: PopupMenu
var _police := SystemFont.new()
var _e := 1.0                          # px d'écran par unité de référence
var _origine := Vector2.ZERO
var _souris := Vector2(-1, -1)         # unités de référence
var _survol := ""
var _reglage := ""                     # "", gain, rain, sea, ebl0, ebl1, vrm0, vrm1
var _glisse := false                   # EBL ou VRM saisi dans le PPI (bouton tenu)
var _avant_reglage: Variant = null
var _depart_x := 0.0
var _navire_regle := ""                # navire auquel l'état de l'émetteur a été envoyé
var _portee_journal := NAN


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# ESTIME : police à chasse fixe et grasse, comme les écritures du PCBME.
	_police.font_names = PackedStringArray(["Consolas", "Lucida Console", "Courier New", "monospace"])
	_police.font_weight = 700
	var fond := ColorRect.new()
	fond.color = FOND
	fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fond.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fond)
	_vue_traite = _creer_vue(SHADER_TRAITE)
	_vue_trainees = _creer_vue(SHADER_TRAINEES)
	var materiau := ShaderMaterial.new()
	materiau.shader = SHADER_PPI
	materiau.set_shader_parameter("traite", _vue_traite.get_texture())
	materiau.set_shader_parameter("trainees", _vue_trainees.get_texture())
	_materiaux.append(materiau)
	_ppi = ColorRect.new()
	_ppi.material = materiau
	_ppi.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_ppi)
	_dessus = Control.new()
	_dessus.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dessus.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dessus.draw.connect(_dessiner)
	add_child(_dessus)
	_liste_brill = PopupMenu.new()
	for i in PALETTES.size():
		_liste_brill.add_item(PALETTES[i], i)
	_liste_brill.id_pressed.connect(func(i: int) -> void: palette = i)
	add_child(_liste_brill)
	resized.connect(_placer)
	_placer()
	_cap_vu_ms = Time.get_ticks_msec()
	var erreur := video.ecouter(port_video)
	print("PHILEAS radar : vidéo attendue sur le port UDP %d%s" % [port_video,
			"" if erreur == OK else " — port indisponible (erreur %d)" % erreur])
	if not essai.is_empty():
		appliquer_essai(essai)


func _exit_tree() -> void:
	video.fermer()
	print("PHILEAS radar : %d rayons reçus, %d datagrammes écartés" % [video.rayons_recus, video.datagrammes_ecartes])


func _creer_vue(shader: Shader) -> SubViewport:
	var vue := SubViewport.new()
	vue.size = Vector2i(VideoRadar.CASES, VideoRadar.RAYONS_PAR_TOUR)
	vue.disable_3d = true
	vue.transparent_bg = true
	vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vue.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	var materiau := ShaderMaterial.new()
	materiau.shader = shader
	materiau.set_shader_parameter("brut", video.texture)
	materiau.set_shader_parameter("masque", video.texture_masque)
	_materiaux.append(materiau)
	var rect := ColorRect.new()
	rect.size = Vector2(vue.size)
	rect.material = materiau
	vue.add_child(rect)
	add_child(vue)
	return vue


func _placer() -> void:
	if _ppi == null:
		return                          # pas encore prêt
	_e = minf(size.x / LARGEUR_REF, size.y / HAUTEUR_REF)
	_origine = (size - Vector2(LARGEUR_REF, HAUTEUR_REF) * _e) / 2.0
	_ppi.position = _p(CENTRE - Vector2(R_VIDEO, R_VIDEO))
	_ppi.size = Vector2.ONE * 2.0 * R_VIDEO * _e
	_regler("pas_r", 1.0 / maxf(R_VIDEO * _e, 1.0))


func _process(_delta: float) -> void:
	_regler_emetteur()
	video.recevoir()
	if not emission and is_finite(video.portee):
		video.vider()                   # veille : plus aucun rayon, PPI vide
		video.portee = NAN
	if video.effacee:
		video.effacee = false
		_vue_traite.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
		_vue_trainees.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	if is_finite(video.portee) and video.portee != _portee_journal:
		print("PHILEAS radar : vidéo reçue à %s NM (impulsion %s µs)" % [str(snappedf(video.portee / MILLE, 0.001)),
				str(snappedf(video.impulsion * 1e6, 0.01))])
	_portee_journal = video.portee
	if nord_en_haut and _mesures_recues and Time.get_ticks_msec() - _cap_vu_ms > PERTE_CAP_MS:
		_presenter(false)               # sans gyro, pas de nord en haut
	_ppi.visible = emission
	if is_finite(video.portee):
		_regler("zero_db", video.zero_db)
		_regler("pas_db", video.pas_db)
		var case := video.portee / VideoRadar.CASES
		_regler("taille_case", case)
		_regler("fenetre_ftc", clampi(roundi(LONGUEUR_FTC / case), 1, 32))
		_regler("maintenant_cs", fmod(roundf(video.heure * 100.0), 16777216.0))
	_regler("gain", gain_auto if automatique else gain_man)
	_regler("mer", mer)
	_regler("pluie", pluie)
	_regler("automatique", automatique)
	_regler("couleur_echo", Vector3(JAUNE.r, JAUNE.g, JAUNE.b))
	_regler("intensite", INTENSITES[palette])
	_regler("duree_trainees_cs", duree_trainees(_echelle_affichee(), trainees) * 100.0)
	_dessus.queue_redraw()


func _regler(nom: String, valeur: Variant) -> void:
	for materiau in _materiaux:
		materiau.set_shader_parameter(nom, valeur)


## État de l'émetteur envoyé au serveur dès que la fenêtre suit un navire (et à chaque reconnexion).
func _regler_emetteur() -> void:
	var navire := _navire()
	if navire != _navire_regle:
		_navire_regle = navire
		if not navire.is_empty():
			_envoyer(emission, echelle * MILLE, impulsion_choisie)


func _navire() -> String:
	if client == null or not client.session_etablie():
		return ""
	return client.navire_conduit


func _envoyer(emission_v: Variant, portee_v: Variant, impulsion_v: Variant) -> void:
	if not _navire().is_empty():
		client.envoyer_radar(_navire(), emission_v, portee_v, impulsion_v)


## Mesures du navire de la cabine (flux instruments et NMEA ; null : aucune).
func afficher_navire(navire: Protocole.EtatNavire) -> void:
	_mesures_recues = _mesures_recues or navire != null
	hdg = navire.cap_vrai if navire != null else NAN
	if is_finite(hdg):
		_cap_vu_ms = Time.get_ticks_msec()
	sog = navire.vitesse_fond if navire != null else NAN
	cog = navire.route_fond if navire != null else NAN


## Durée des traînées (s) à l'échelle `milles` (indice de TRAINEES ; 0 : aucune).
static func duree_trainees(milles: float, indice: int) -> float:
	if indice == 0:
		return 0.0
	for ligne: Array in DUREES_TRAINEES:
		if milles <= float(ligne[0]) + 1e-6:
			return float(ligne[indice])
	return 0.0


## Code SP, MP ou LP d'une impulsion (s) ; "" : inconnue.
static func code_impulsion(duree: float) -> String:
	if not is_finite(duree) or duree <= 0.0:
		return ""
	return "SP" if duree < 0.2e-6 else ("MP" if duree < 0.6e-6 else "LP")


## Impulsions permises à l'échelle `milles` : [[code, durée (s)]].
static func impulsions_permises(milles: float) -> Array:
	var permises := []
	for i: Array in IMPULSIONS:
		if milles >= float(i[1]) - 1e-6 and milles <= float(i[2]) + 1e-6:
			permises.append([i[0], float(i[3]) if milles <= float(i[4]) + 1e-6 else float(i[5])])
	return permises


## Échelle de la vidéo reçue (milles), à défaut celle choisie.
func _echelle_affichee() -> float:
	if not is_finite(video.portee):
		return echelle
	var proche := echelle
	for e in ECHELLES:
		if absf(e * MILLE - video.portee) < absf(proche * MILLE - video.portee):
			proche = e
	return proche


# --- Repères ---------------------------------------------------------------------------------------------------------

func _p(v: Vector2) -> Vector2:
	return _origine + v * _e


func _rect(r: Rect2) -> Rect2:
	return Rect2(_p(r.position), r.size * _e)


## Cap entre l'écran et le nord en nord en haut : cap porté par la vidéo, à défaut le gyro.
func _cap_video() -> float:
	return video.cap if is_finite(video.cap) else hdg


## Relèvement vrai d'un gisement à l'écran (rad ; NAN sans cap).
func _vrai(ecran: float) -> float:
	return fposmod(ecran, TAU) if nord_en_haut else fposmod(ecran + hdg, TAU)


func _relatif(ecran: float) -> float:
	return fposmod(ecran - _cap_video(), TAU) if nord_en_haut else fposmod(ecran, TAU)


func _ecran_ebl(i: int) -> float:
	var v: float = ebl_valeur[i]
	if ebl_vrai[i]:
		return v if nord_en_haut else v - hdg
	return v + _cap_video() if nord_en_haut else v


func _poser_ebl(i: int, ecran: float) -> void:
	ebl_vrai[i] = is_finite(_vrai(ecran))
	ebl_valeur[i] = _vrai(ecran) if ebl_vrai[i] else _relatif(ecran)


## Gisement à l'écran (rad, 0 en haut, sens horaire) et distance (m) d'un point de référence.
func _polaire(point: Vector2) -> Vector2:
	var d := point - CENTRE
	return Vector2(fposmod(atan2(d.x, -d.y), TAU), d.length() / R_VIDEO * _echelle_affichee() * MILLE)


func _dans_ppi(point: Vector2) -> bool:
	return point.distance_to(CENTRE) <= R_VIDEO


# --- Commande à la souris --------------------------------------------------------------------------------------------

func _gui_input(evenement: InputEvent) -> void:
	if evenement is InputEventMouseMotion:
		_souris = ((evenement as InputEventMouseMotion).position - _origine) / _e
		_survol = _zone(_souris)
		mouse_default_cursor_shape = Control.CURSOR_CROSS if _dans_ppi(_souris) else Control.CURSOR_ARROW
		_suivre_reglage()
	elif evenement is InputEventMouseButton:
		var bouton := evenement as InputEventMouseButton
		_souris = (bouton.position - _origine) / _e
		if bouton.button_index == MOUSE_BUTTON_WHEEL_UP or bouton.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			if bouton.pressed and _reglage in ["gain", "rain", "sea"]:
				_regler_barre(_valeur_barre(_reglage) + (PAS_MOLETTE if bouton.button_index == MOUSE_BUTTON_WHEEL_UP
						else -PAS_MOLETTE))
		elif bouton.button_index == MOUSE_BUTTON_LEFT:
			if bouton.pressed:
				_clic_gauche()
			else:
				hl_tenu = false
				if _glisse:
					_glisse = false
					_reglage = ""
		elif bouton.button_index == MOUSE_BUTTON_RIGHT and bouton.pressed:
			_clic_droit(bouton.global_position)
	accept_event()


func _zone(point: Vector2) -> String:
	for nom: String in ZONES:
		if (ZONES[nom] as Rect2).has_point(point):
			return nom
	if TABLE_EBL.has_point(point):
		var ligne := clampi(int((point.y - TABLE_EBL.position.y) / (TABLE_EBL.size.y / 4.0)), 0, 3)
		var partie := "valeur" if point.x >= TABLE_EBL.position.x + COLONNE_VALEUR else "nom"
		return "%s%d_%s" % ["ebl" if ligne % 2 == 0 else "vrm", ligne / 2, partie]
	return "ppi" if _dans_ppi(point) else ""


func _clic_gauche() -> void:
	if not _reglage.is_empty():
		_reglage = ""                   # valider
		return
	var zone := _zone(_souris)
	match zone:
		"plus", "moins":
			var i := clampi(ECHELLES.find(echelle) + (1 if zone == "plus" else -1), 0, ECHELLES.size() - 1)
			if ECHELLES[i] != echelle:
				echelle = ECHELLES[i]
				impulsion_choisie = 0.0
				_envoyer(null, echelle * MILLE, 0)
		"rr":
			cercles = not cercles
		"emission":
			emission = not emission
			_envoyer(emission, null, null)
		"impulsion":
			_impulsion_suivante()
		"presentation":
			if nord_en_haut or is_finite(hdg):
				_presenter(not nord_en_haut)
		"trails":
			trainees = (trainees + 1) % TRAINEES.size()
		"gain":
			_commencer_reglage(zone)
		"rain", "sea":
			if not automatique:
				_commencer_reglage(zone)
		"mode":
			automatique = not automatique
		"hl":
			hl_tenu = true
		"brill":
			palette = 1 if palette == 0 or palette == PALETTES.size() - 1 else palette + 1
		"ppi":
			_saisir_dans_ppi()
		_:
			if zone.ends_with("_nom"):
				_basculer_synthetique(zone)
			elif zone.ends_with("_valeur") and _synthetique_actif(zone.left(4)):
				_commencer_reglage(zone.left(4))


func _clic_droit(position_ecran: Vector2) -> void:
	if not _reglage.is_empty():
		_annuler_reglage()
	elif _zone(_souris) == "brill":
		_liste_brill.position = Vector2i(position_ecran)
		_liste_brill.popup()


func _impulsion_suivante() -> void:
	var permises := impulsions_permises(echelle)
	if permises.is_empty():
		return
	var actuel := code_impulsion(video.impulsion if impulsion_choisie == 0.0 else impulsion_choisie)
	var k := 0
	for j in permises.size():
		if permises[j][0] == actuel:
			k = (j + 1) % permises.size()
	impulsion_choisie = float(permises[k][1])
	_envoyer(null, null, impulsion_choisie)


func _presenter(nord: bool) -> void:
	nord_en_haut = nord
	video.nord_en_haut = nord
	video.vider()


func _synthetique_actif(nom: String) -> bool:
	var i := int(nom.right(1))
	return ebl_actif[i] if nom.begins_with("ebl") else vrm_actif[i]


func _basculer_synthetique(zone: String) -> void:
	var i := int(zone.substr(3, 1))
	if zone.begins_with("ebl"):
		ebl_actif[i] = not ebl_actif[i]
		if ebl_actif[i] and is_nan(ebl_valeur[i]):
			_poser_ebl(i, deg_to_rad(EBL_DEFAUT[i]))
	else:
		vrm_actif[i] = not vrm_actif[i]
		if vrm_actif[i] and is_nan(vrm_distance[i]):
			vrm_distance[i] = VRM_DEFAUT[i] * MILLE


func _saisir_dans_ppi() -> void:
	var polaire := _polaire(_souris)
	var par_metre := R_VIDEO / (_echelle_affichee() * MILLE)
	for i in 2:
		if vrm_actif[i] and absf(polaire.y - vrm_distance[i]) * par_metre <= PRISE:
			_commencer_reglage("vrm%d" % i)
			_glisse = true
			return
		if ebl_actif[i]:
			var ecart := absf(angle_difference(polaire.x, _ecran_ebl(i)))
			if ecart < PI / 2.0 and sin(ecart) * polaire.y * par_metre <= PRISE:
				_commencer_reglage("ebl%d" % i)
				_glisse = true
				return


func _commencer_reglage(nom: String) -> void:
	_reglage = nom
	_depart_x = _souris.x
	var i := int(nom.right(1))
	_avant_reglage = _valeur_barre(nom) if nom in ["gain", "rain", "sea"] else (
			[ebl_valeur[i], ebl_vrai[i]] if nom.begins_with("ebl") else vrm_distance[i])


func _annuler_reglage() -> void:
	var i := int(_reglage.right(1))
	if _reglage in ["gain", "rain", "sea"]:
		_regler_barre(float(_avant_reglage))
	elif _reglage.begins_with("ebl"):
		ebl_valeur[i] = _avant_reglage[0]
		ebl_vrai[i] = _avant_reglage[1]
	else:
		vrm_distance[i] = _avant_reglage
	_reglage = ""
	_glisse = false


func _suivre_reglage() -> void:
	if _reglage in ["gain", "rain", "sea"]:
		_regler_barre(float(_avant_reglage) + (_souris.x - _depart_x) / COURSE_BARRE)
	elif not _reglage.is_empty() and _dans_ppi(_souris):
		var polaire := _polaire(_souris)
		var i := int(_reglage.right(1))
		if _reglage.begins_with("ebl"):
			_poser_ebl(i, polaire.x)
		else:
			vrm_distance[i] = polaire.y


func _valeur_barre(nom: String) -> float:
	match nom:
		"gain":
			return gain_auto if automatique else gain_man
		"rain":
			return pluie
	return mer


func _regler_barre(valeur: float) -> void:
	valeur = clampf(valeur, 0.0, 1.0)
	match _reglage:
		"gain":
			if automatique:
				gain_auto = valeur
			else:
				gain_man = valeur
		"rain":
			pluie = valeur
		"sea":
			mer = valeur


## Essais et captures (--radar-essai) : « cle=valeur » séparés par « , ».
func appliquer_essai(spec: String) -> void:
	for morceau in spec.split(",", false):
		var cle := morceau.get_slice("=", 0).strip_edges()
		var valeur := morceau.get_slice("=", 1).strip_edges()
		match cle:
			"emission":
				emission = valeur == "1"
			"portee":
				echelle = valeur.to_float() if ECHELLES.has(valeur.to_float()) else echelle
			"palette":
				palette = clampi(valeur.to_int(), 0, PALETTES.size() - 1)
			"gain":
				gain_man = clampf(valeur.to_float(), 0.0, 1.0)
				gain_auto = gain_man
			"mer":
				mer = clampf(valeur.to_float(), 0.0, 1.0)
			"pluie":
				pluie = clampf(valeur.to_float(), 0.0, 1.0)
			"auto":
				automatique = valeur == "1"
			"trainees":
				trainees = maxi(TRAINEES.find(valeur.to_upper()), 0)
			"nup":
				_presenter(valeur == "1")
			"rr":
				cercles = valeur == "1"
			"ebl1", "ebl2":
				var i := int(cle.right(1)) - 1
				ebl_actif[i] = true
				_poser_ebl(i, deg_to_rad(valeur.to_float()))
			"vrm1", "vrm2":
				var i := int(cle.right(1)) - 1
				vrm_actif[i] = true
				vrm_distance[i] = valeur.to_float() * MILLE
			_:
				print("PHILEAS radar : --radar-essai, clé inconnue « %s »" % cle)


# --- Dessin ----------------------------------------------------------------------------------------------------------

func _couleur(c: Color) -> Color:
	var k: float = INTENSITES[palette]
	return Color(c.r * k, c.g * k, c.b * k, c.a)


func _taille(facteur := 1.0) -> int:
	return maxi(roundi(TAILLE_TEXTE * facteur * _e), 6)


## Texte centré dans un rectangle de référence (alignement 0 : centré, −1 : à gauche, 1 : à droite).
func _texte(r: Rect2, texte: String, couleur: Color, alignement := 0, facteur := 1.0) -> void:
	var taille := _taille(facteur)
	var rect := _rect(r)
	var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	var marge := 4.0 * _e
	var x := rect.position.x + (rect.size.x - largeur) / 2.0
	if alignement < 0:
		x = rect.position.x + marge
	elif alignement > 0:
		x = rect.end.x - marge - largeur
	var y := rect.position.y + (rect.size.y + _police.get_ascent(taille) - _police.get_descent(taille)) / 2.0
	_dessus.draw_string(_police, Vector2(x, y), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, _couleur(couleur))


func _cadre(r: Rect2, nom := "") -> void:
	var couleur := BLANC if not nom.is_empty() and nom == _survol and _reglage.is_empty() else VERT
	_dessus.draw_rect(_rect(r), _couleur(couleur), false, maxf(1.0, _e))


func _trait(a: Vector2, b: Vector2, couleur: Color, epaisseur := 1.0) -> void:
	_dessus.draw_line(_p(a), _p(b), _couleur(couleur), maxf(1.0, epaisseur * _e))


func _point_ppi(gisement: float, rayon: float) -> Vector2:
	return CENTRE + Vector2(sin(gisement), -cos(gisement)) * rayon


func _dessiner() -> void:
	_dessiner_ppi()
	_dessiner_haut_gauche()
	_dessiner_bas_gauche()
	_dessiner_colonne()


func _dessiner_ppi() -> void:
	# Échelle des relèvements fixe : relatifs en cap en haut (ligne de foi sur 000), vrais en nord en haut ; cercle du bord
	# de la vidéo (images d'ETDEL).
	_dessus.draw_arc(_p(CENTRE), (R_VIDEO + 1.0) * _e, 0.0, TAU, 256, _couleur(VERT), 1.0)
	for degre in 360:
		var a := deg_to_rad(degre)
		var longueur := 9.0 if degre % 10 == 0 else (6.0 if degre % 5 == 0 else 3.0)
		_trait(_point_ppi(a, R_VIDEO + 2.0), _point_ppi(a, R_VIDEO + 2.0 + longueur), VERT)
		if degre % 10 == 0:
			var centre_texte := _point_ppi(a, R_VIDEO + 24.0)
			_texte(Rect2(centre_texte - Vector2(20, 8), Vector2(40, 16)), "%03d" % degre, VERT, 0, 0.9)
	if not emission:
		_texte(Rect2(CENTRE - Vector2(100, 12), Vector2(200, 24)), "STANDBY", VERT, 0, 1.6)
		return
	var portee := _echelle_affichee() * MILLE
	if hl_tenu:
		return                          # HL tenu : ligne de foi et synthétiques masqués (UG 3.9)
	var cap_foi := _cap_video() if nord_en_haut else 0.0
	if is_finite(cap_foi):
		_trait(CENTRE, _point_ppi(cap_foi, R_VIDEO), VERT)
	if cercles:
		var cercle: Array = CERCLES.get(_echelle_affichee(), [])
		for k in range(1, int(cercle[1]) + 1 if not cercle.is_empty() else 0):
			var rayon := float(cercle[0]) * k * MILLE / portee * R_VIDEO
			_dessus.draw_arc(_p(CENTRE), rayon * _e, 0.0, TAU, 128, _couleur(VERT), 1.0)
	for i in 2:
		if ebl_actif[i] and is_finite(_ecran_ebl(i)):
			_tirets(CENTRE, _point_ppi(_ecran_ebl(i), R_VIDEO))
		if vrm_actif[i] and vrm_distance[i] <= portee:
			_cercle_tirete(float(vrm_distance[i]) / portee * R_VIDEO)


func _tirets(a: Vector2, b: Vector2) -> void:
	_dessus.draw_dashed_line(_p(a), _p(b), _couleur(BLANC), maxf(1.0, _e), 8.0 * _e)


func _cercle_tirete(rayon: float) -> void:
	var segments := maxi(int(TAU * rayon / 8.0), 8)
	for k in range(0, segments, 2):
		var a0 := TAU * k / segments
		var a1 := TAU * (k + 1) / segments
		_trait(_point_ppi(a0, rayon), _point_ppi(a1, rayon), BLANC)


func _dessiner_haut_gauche() -> void:
	var r: Rect2 = ZONES["range"]
	_cadre(r)
	_texte(Rect2(r.position, Vector2(r.size.x, 18)), "RANGE", VERT)
	_texte(Rect2(r.position + Vector2(0, 20), Vector2(r.size.x, 22)), "%s NM" % (str(int(echelle)) if echelle == floorf(echelle)
			else str(echelle)), VERT)
	_cadre(ZONES["plus"], "plus")
	_texte(ZONES["plus"], "+", VERT)
	_cadre(ZONES["moins"], "moins")
	_texte(ZONES["moins"], "-", VERT)
	_cadre(ZONES["rr"], "rr")
	var cercle: Array = CERCLES.get(echelle, [0.0, 0])
	_texte(ZONES["rr"], "RR %s NM" % _milles(float(cercle[0])) if cercles else "RINGS OFF", VERT)
	r = ZONES["tx"]
	_cadre(r)
	_texte(Rect2(r.position, Vector2(r.size.x, r.size.y / 2.0)), "TX A (X)", VERT)
	_texte(Rect2(r.position + Vector2(0, r.size.y / 2.0), Vector2(r.size.x, r.size.y / 2.0)), "MASTER", VERT)
	_cadre(ZONES["emission"], "emission")
	_texte(ZONES["emission"], "STBY" if emission else "TRANSMIT", VERT)
	_cadre(ZONES["impulsion"], "impulsion")
	_texte(ZONES["impulsion"], code_impulsion(video.impulsion) if emission else "", VERT)


func _dessiner_bas_gauche() -> void:
	_cadre(ZONES["hl"], "hl")
	_texte(ZONES["hl"], "HL", BLANC if hl_tenu else VERT)
	for nom: String in ["gain", "rain", "sea"]:
		var r: Rect2 = ZONES[nom]
		var actif := nom == "gain" or not automatique
		if actif:
			_dessus.draw_rect(_rect(Rect2(r.position, Vector2(r.size.x * _valeur_barre(nom), r.size.y))),
					_couleur(GRIS_BARRE))
		_cadre(r, nom)
		_texte(r, nom.to_upper(), JAUNE if _reglage == nom else (VERT if actif else Color(VERT, 0.4)))
	_cadre(ZONES["mode"], "mode")
	_texte(ZONES["mode"], "AUTO" if automatique else "MAN", VERT)


func _dessiner_colonne() -> void:
	_cadre(ZONES["mouvement"])
	_texte(ZONES["mouvement"], "RM(R)", VERT)
	_cadre(ZONES["presentation"], "presentation")
	_texte(ZONES["presentation"], "N UP" if nord_en_haut else "H UP", VERT)
	# HDG du gyro (rouge sur défaut, UG 4.2) ; COG du GPS, effacée sous 1 nœud ; SOG du GPS, source NAV (UG 4.5).
	var r: Rect2 = ZONES["hdg"]
	_cadre(r)
	_trait(r.position + Vector2(52, 0), r.position + Vector2(52, r.size.y), VERT)
	_trait(r.position + Vector2(167, 0), r.position + Vector2(167, r.size.y), VERT)
	_texte(Rect2(r.position, Vector2(52, r.size.y)), "HDG", VERT)
	_texte(Rect2(r.position + Vector2(52, 0), Vector2(115, r.size.y)),
			"%05.1f°" % fposmod(rad_to_deg(hdg), 360.0) if is_finite(hdg) else "---.-°", VERT if is_finite(hdg) else ROUGE)
	var cog_lisible := is_finite(cog) and is_finite(sog) and sog >= NOEUD
	_texte(Rect2(r.position + Vector2(167, 0), Vector2(58, r.size.y / 2.0)), "COG", VERT)
	_texte(Rect2(r.position + Vector2(167, r.size.y / 2.0), Vector2(58, r.size.y / 2.0)),
			"%03d°" % (roundi(rad_to_deg(cog)) % 360) if cog_lisible else "", VERT)
	r = ZONES["sog"]
	_cadre(r)
	_trait(r.position + Vector2(52, 0), r.position + Vector2(52, r.size.y), VERT)
	_trait(r.position + Vector2(167, 0), r.position + Vector2(167, r.size.y), VERT)
	_texte(Rect2(r.position, Vector2(52, r.size.y)), "SOG", VERT)
	_texte(Rect2(r.position + Vector2(52, 0), Vector2(115, r.size.y)),
			"%.1f KT" % (sog / NOEUD) if is_finite(sog) else "--.- KT", VERT)
	_texte(Rect2(r.position + Vector2(167, 0), Vector2(58, r.size.y)), "NAV" if is_finite(sog) else "", VERT)
	r = ZONES["trails"]
	_cadre(r, "trails")
	if trainees == 0:
		_texte(r, "TRAILS OFF", VERT)
	else:
		_texte(r, "R TRAILS %s" % TRAINEES[trainees], VERT, -1)
		_texte(r, _duree(duree_trainees(echelle, trainees)), VERT, 1)
	# EBL et VRM (UG 6.2) : valeur, ou OFF.
	var hauteur := TABLE_EBL.size.y / 4.0
	_cadre(TABLE_EBL)
	_trait(TABLE_EBL.position + Vector2(COLONNE_VALEUR, 0), TABLE_EBL.position + Vector2(COLONNE_VALEUR,
			TABLE_EBL.size.y), VERT)
	for ligne in 4:
		var y := TABLE_EBL.position.y + ligne * hauteur
		if ligne > 0:
			_trait(Vector2(TABLE_EBL.position.x, y), Vector2(TABLE_EBL.end.x, y), VERT)
		var i := ligne / 2
		var nom := "%s%d" % ["ebl" if ligne % 2 == 0 else "vrm", i]
		var case_nom := Rect2(TABLE_EBL.position.x, y, COLONNE_VALEUR, hauteur)
		var case_valeur := Rect2(TABLE_EBL.position.x + COLONNE_VALEUR, y, TABLE_EBL.size.x - COLONNE_VALEUR, hauteur)
		if _survol == nom + "_nom" and _reglage.is_empty():
			_cadre(case_nom, _survol)
		if _survol == nom + "_valeur" and _reglage.is_empty():
			_cadre(case_valeur, _survol)
		_texte(case_nom, LIGNES_EBL[ligne], VERT, -1)
		var texte := "OFF"
		if ligne % 2 == 0 and ebl_actif[i]:
			texte = "%05.1f° %s" % [fposmod(rad_to_deg(ebl_valeur[i]), 360.0), "T" if ebl_vrai[i] else "R"]
		elif ligne % 2 == 1 and vrm_actif[i]:
			texte = "%s NM" % _distance(vrm_distance[i])
		_texte(case_valeur, texte, JAUNE if _reglage == nom else VERT, 1)
	_cadre(ZONES["alarme"])
	_texte(ZONES["alarme"], "NO ALARMS", VERT)
	_cadre(ZONES["brill"], "brill")
	_texte(ZONES["brill"], "BRILL", VERT)
	# Lecture du curseur quand il est dans le PPI : distance et relèvement (vrai avec le gyro, sinon relatif).
	r = ZONES["curseur"]
	_cadre(r)
	if _dans_ppi(_souris) and emission:
		var polaire := _polaire(_souris)
		var vrai := _vrai(polaire.x)
		var releve := vrai if is_finite(vrai) else _relatif(polaire.x)
		_texte(r, "%s NM" % _distance(polaire.y), VERT, -1, 1.2)
		_texte(r, "%05.1f° %s" % [fposmod(rad_to_deg(releve), 360.0), "T" if is_finite(vrai) else "R"], VERT, 1, 1.2)


static func _milles(valeur: float) -> String:
	return String.num(valeur, 2) if valeur < 1.0 else "%.1f" % valeur


static func _distance(metres: float) -> String:
	return "%.2f" % (metres / MILLE) if metres < 10.0 * MILLE else "%.1f" % (metres / MILLE)


static func _duree(secondes: float) -> String:
	return "%d MIN" % roundi(secondes / 60.0) if fmod(secondes, 60.0) == 0.0 else "%d S" % roundi(secondes)
