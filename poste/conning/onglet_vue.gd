# ETDEL © 2026 — onglet Vue du conning : point de vue et orientation de la vue extérieure (vue 3D) de la cabine
#
# J7 (0.14.0) : pilote les fenêtres vue 3D qui suivent le même navire, sur ce PC ou un autre (message vue, relayé par
# le serveur à ses fenêtres ; dans la tout-en-un, sa propre passerelle 3D) :
# - plan du navire vu du dessus, un point par poste : timonerie, ailerons bâbord et tribord, arrière de la passerelle,
#   plages de manœuvre (0.15.1 : quatre points au bordé, avant et arrière, bâbord et tribord) ; un clic s'y place ;
#   regard du poste en trait. 0.15.1 (remarque d'ETDEL) : le même schéma que le plan des points de vue de la
#   passerelle 3D (PlanPostes.schema : largeur exagérée, points écartés, ordre de l'avant à l'arrière gardé), sans
#   texte d'aide : seul le nom court du point choisi est écrit ;
# - regard (0.15.1, demande d'ETDEL : « un cercle à 360° avec un arc de cercle par-dessus qui montre l'ouverture (la
#   zone vue), et qu'on peut bouger précisément » ; croquis docs/references_visuelles/vue_cercle_360_arc_champ.png) :
#   grand cercle gradué tous les 10° autour du contour du navire (l'avant en haut), arc épais dont la largeur est le
#   champ horizontal réellement vu (champ_horizontal : champ vertical de la caméra et format de la fenêtre de vue,
#   16:9 par défaut ; il se resserre aux jumelles) et dont le milieu est le relèvement du regard (relatif à l'avant) ;
#   on fait glisser l'arc au doigt ou à la souris (saisi sur l'arc, il garde son écart au pointeur ; plus le pointeur
#   s'éloigne du centre, plus le réglage est fin), un appui ailleurs sur le cercle y amène l'arc, la molette le tourne
#   de 1° (Maj : 5°) ; le relèvement s'écrit en convention marine (« 0° », « 30° Td », « 120° Bd », « 180° ») ; ordres
#   envoyés au plus PERIODE_GLISSE s pendant un glissé, le dernier au relâchement ;
# - site vers le haut et vers le bas (PAS_SITE), horizon (site 0), droit devant (avant, horizon) ;
# - jumelles : champ de vision de CHAMP_JUMELLES degrés, ou champ normal (CHAMP_NORMAL) ; bouton lumineux, éclairé aux
#   jumelles (ni mot d'état ni mode d'emploi à l'écran).
# 0.17.0 (J9b, vue panoramique) : `regler_panorama(ecrans)` (écrans de vue de toute la cabine, calculés par le serveur
# d'après la cabine dessinée : {ecran, azimut (rad), gauche, droite, bas, haut (tangentes)}, poste/arguments.gd) : l'arc
# couvre l'ensemble des écrans de vue, un secteur par écran (azimut + atan(gauche) à azimut + atan(droite)), tourné
# avec le regard et resserré aux jumelles comme la vue (angles divisés par le grossissement
# k = tan(CHAMP_NORMAL/2) / tan(champ/2), vue3d/panorama.gd) ; sans appel, un seul arc comme avant.
# Le dernier ordre de vue l'emporte : la vue 3D garde son clavier et sa souris. L'onglet montre ses propres ordres et
# les vues relayées par le serveur (afficher_vue : ordres d'une autre fenêtre du navire, et l'état de la fenêtre de vue
# quand elle le publie).
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const PostesVue := preload("res://socle/postes_vue.gd")
const PlanPostes := preload("res://poste/plan_postes.gd")
const Carte2D := preload("res://poste/carte_2d.gd")

const PAS_SITE := 5.0                   # degrés par appui
const SITE_MAX := 60.0                  # degrés
const CHAMP_NORMAL := 40.0              # degrés (PostesVue.CHAMP_DEFAUT)
const CHAMP_DEPART := 75.0              # degrés (PostesVue.CHAMP_MAX) : vue au plus large au départ (0.25.0)
const CHAMP_JUMELLES := 7.0             # degrés (PostesVue.CHAMP_MIN : jumelles 7 × 50)
const RAYON_POINT := 15.0               # px de référence, points du plan
## Format (largeur / hauteur) de la fenêtre de vue supposé tant qu'il n'est pas connu : écran 16:9 (J9 : panoramique
## de plusieurs écrans, l'arc couvrira leur ensemble).
const FORMAT_DEFAUT := 16.0 / 9.0
## Cercle du regard (px de référence) : centre, rayon, épaisseur de l'arc du champ, zone sensible autour du cercle.
const CENTRE_CERCLE := Vector2(690.0, 330.0)
const RAYON_CERCLE := 225.0
const EPAISSEUR_ARC := 30.0
const ZONE_INTERIEURE := 0.55           # × rayon : en deçà, un appui ne touche pas au regard (contour du navire)
const ZONE_EXTERIEURE := 45.0           # px au-delà du cercle
const PERIODE_GLISSE := 0.1             # s entre deux ordres pendant un glissé (10 par seconde au plus)

var description: Protocole.DescriptionNavire = null
## Envoi (Callable(poste: String, azimut, site, champ en degrés, NAN : inchangé) -> int, posé par le conning).
var envoyer := Callable()
var actif := false
## Point de vue en vigueur (noms du protocole, degrés ; azimut relatif à l'avant, > 0 vers tribord, dans ]−180, 180]).
var poste := "timonerie"
var azimut := 0.0
var site := 0.0
var champ := CHAMP_DEPART
## Format de la fenêtre de vue (largeur / hauteur), pour le champ horizontal de l'arc.
var format := FORMAT_DEFAUT
## 0.17.0 : écrans de vue de la cabine (vide : une seule fenêtre de vue, de format `format`).
var ecrans_panorama: Array[Dictionary] = []

var _arc_saisi := false                 # arc saisi (bouton ou doigt appuyé)
var _ecart_glisse := 0.0                # degrés : azimut − angle du pointeur à la saisie
var _azimut_a_envoyer := false
var _prochain_envoi_ms := 0


func calculer_reference() -> void:
	reference = Vector2(1180.0, 640.0)


## Champ horizontal (degrés) d'une caméra de champ vertical `vertical` (degrés) dans une fenêtre de format `rapport`.
static func champ_horizontal(vertical: float, rapport: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(vertical) * 0.5) * rapport))


## Relèvement relatif en convention marine : « 0° », « 180° », sinon « 30° Td » ou « 120° Bd ».
static func texte_azimut(degres: float) -> String:
	var arrondi := roundi(wrapf(degres, -180.0, 180.0))
	if arrondi == 0:
		return "0°"
	if absi(arrondi) == 180:
		return "180°"
	return "%d° %s" % [absi(arrondi), "Td" if arrondi > 0 else "Bd"]


## 0.17.0 (J9b) : écrans de vue de toute la cabine ({ecran, azimut (rad), gauche, droite, bas, haut}) : l'arc couvre
## leur ensemble ; un tableau vide revient à l'arc d'une seule fenêtre de vue. Écrans mal formés ignorés.
func regler_panorama(ecrans: Array) -> void:
	ecrans_panorama.clear()
	for e: Variant in ecrans:
		if not e is Dictionary:
			continue
		var valide := true
		for cle: String in ["azimut", "gauche", "droite"]:
			valide = valide and (e as Dictionary).has(cle) and is_finite(float(e[cle]))
		if valide and float(e["gauche"]) < float(e["droite"]):
			ecrans_panorama.append((e as Dictionary).duplicate())
	queue_redraw()


## Secteurs vus (degrés relatifs à l'avant, x début, y fin, x < y, non ramenés dans ]−180, 180]) : sans panorama, le
## champ horizontal de la fenêtre de vue centré sur le regard ; en vue panoramique, un secteur par écran de vue, tourné
## avec le regard, angles divisés par le grossissement des jumelles (comme la vue 3D, vue3d/panorama.gd).
func secteurs() -> Array[Vector2]:
	var resultat: Array[Vector2] = []
	if ecrans_panorama.is_empty():
		var demi := champ_horizontal(champ, format) * 0.5
		resultat.append(Vector2(azimut - demi, azimut + demi))
		return resultat
	var k := tan(deg_to_rad(CHAMP_NORMAL) * 0.5) / tan(deg_to_rad(clampf(champ, 1.0, 179.0)) * 0.5)
	for e: Dictionary in ecrans_panorama:
		var a := float(e["azimut"])
		resultat.append(Vector2(azimut + rad_to_deg(a + atan(float(e["gauche"]))) / k,
				azimut + rad_to_deg(a + atan(float(e["droite"]))) / k))
	return resultat


## Étendue de l'ensemble des secteurs vus, relative au regard (degrés : x bord bâbord, y bord tribord).
func etendue() -> Vector2:
	var resultat := Vector2(INF, -INF)
	for s in secteurs():
		resultat = Vector2(minf(resultat.x, s.x - azimut), maxf(resultat.y, s.y - azimut))
	return resultat


func choisir_poste(nom: String) -> void:
	_ordonner(nom, NAN, NAN, NAN)


func orienter(relevement: float) -> void:
	_ordonner("", wrapf(relevement, -180.0, 180.0), NAN, NAN)


## Regard tourné de `degres` (molette : 1°, Maj 5°).
func tourner(degres: float) -> void:
	orienter(azimut + degres)


func lever(sens: float) -> void:
	_ordonner("", NAN, clampf(site + sens * PAS_SITE, -SITE_MAX, SITE_MAX), NAN)


func horizon() -> void:
	_ordonner("", NAN, 0.0, NAN)


func droit_devant() -> void:
	_ordonner("", 0.0, 0.0, NAN)


func basculer_jumelles() -> void:
	_ordonner("", NAN, NAN, CHAMP_DEPART if champ <= CHAMP_JUMELLES + 0.01 else CHAMP_JUMELLES)


## Vue relayée par le serveur (ordre d'une autre fenêtre du navire, état de la fenêtre de vue ; radians, "" et NAN :
## inchangés) : l'arc la suit.
func afficher_vue(vue: Protocole.Vue) -> void:
	if vue == null or _arc_saisi:
		return
	_appliquer(vue.poste, NAN if is_nan(vue.azimut) else rad_to_deg(vue.azimut),
			NAN if is_nan(vue.site) else rad_to_deg(vue.site), NAN if is_nan(vue.champ) else rad_to_deg(vue.champ))


func _ordonner(nouveau_poste: String, nouvel_azimut: float, nouveau_site: float, nouveau_champ: float) -> void:
	if not actif or not envoyer.is_valid():
		return
	if int(envoyer.call(nouveau_poste, nouvel_azimut, nouveau_site, nouveau_champ)) < 0:
		return
	_appliquer(nouveau_poste, nouvel_azimut, nouveau_site, nouveau_champ)


func _appliquer(nouveau_poste: String, nouvel_azimut: float, nouveau_site: float, nouveau_champ: float) -> void:
	if not nouveau_poste.is_empty():
		var interne := PostesVue.poste_du_protocole(nouveau_poste)
		poste = PostesVue.POSTES_PROTOCOLE.get(interne, nouveau_poste)
		azimut = float(PostesVue.REGARD_DEFAUT.get(interne, 0.0))
		site = float(PostesVue.SITE_DEFAUT.get(interne, 0.0))
	if not is_nan(nouvel_azimut):
		azimut = wrapf(nouvel_azimut, -180.0, 180.0)
	if not is_nan(nouveau_site):
		site = nouveau_site
	if not is_nan(nouveau_champ):
		champ = nouveau_champ
	queue_redraw()


# --- Glissé de l'arc ----------------------------------------------------------------------------------------------

## Relèvement relatif (degrés, ]−180, 180]) du point `point` (coordonnées de référence) vu du centre du cercle.
static func angle_au_point(point: Vector2) -> float:
	var d := point - CENTRE_CERCLE
	return rad_to_deg(atan2(d.x, -d.y))


## Vrai si `point` (référence) est sur la couronne sensible du cercle.
static func sur_le_cercle(point: Vector2) -> bool:
	var distance := point.distance_to(CENTRE_CERCLE)
	return distance >= ZONE_INTERIEURE * RAYON_CERCLE and distance <= RAYON_CERCLE + ZONE_EXTERIEURE


## Appui en `point` (référence) : sur l'arc, il est saisi tel quel ; ailleurs sur le cercle, l'arc y vient. Vrai si
## l'appui a pris l'arc.
func saisir(point: Vector2) -> bool:
	if not actif or not sur_le_cercle(point):
		return false
	var angle := angle_au_point(point)
	var vue := etendue()
	var ecart := wrapf(angle - azimut, -180.0, 180.0)
	_ecart_glisse = 0.0
	if ecart >= vue.x - 2.0 and ecart <= vue.y + 2.0:
		_ecart_glisse = wrapf(azimut - angle, -180.0, 180.0)
	_arc_saisi = true
	_prochain_envoi_ms = 0
	glisser(point)
	return true


## Pointeur en `point` (référence) pendant le glissé : l'arc suit, au dixième de degré ; plus le pointeur est loin du
## centre, plus le réglage est fin.
func glisser(point: Vector2) -> void:
	if not _arc_saisi or point.distance_to(CENTRE_CERCLE) < 1.0:
		return
	azimut = wrapf(snappedf(angle_au_point(point) + _ecart_glisse, 0.1), -180.0, 180.0)
	_azimut_a_envoyer = true
	if Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer_azimut()
	queue_redraw()


## Fin du glissé : le dernier relèvement part.
func lacher() -> void:
	if not _arc_saisi:
		return
	_arc_saisi = false
	if _azimut_a_envoyer:
		_envoyer_azimut()


func _envoyer_azimut() -> void:
	_azimut_a_envoyer = false
	_prochain_envoi_ms = Time.get_ticks_msec() + roundi(PERIODE_GLISSE * 1000.0)
	if actif and envoyer.is_valid():
		envoyer.call("", azimut, NAN, NAN)


func _gui_input(event: InputEvent) -> void:
	var point := Vector2.ZERO
	var souris := event as InputEventMouse
	if souris != null:
		point = (souris.position - decalage()) / echelle()
	var mouvement := event as InputEventMouseMotion
	if mouvement != null:
		if _arc_saisi:
			accept_event()
			glisser(point)
		return
	var bouton := event as InputEventMouseButton
	if bouton == null:
		return
	if bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		if bouton.pressed and actif and point.distance_to(CENTRE_CERCLE) <= RAYON_CERCLE + ZONE_EXTERIEURE:
			accept_event()
			tourner((1.0 if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0) * (5.0 if bouton.shift_pressed
					else 1.0))
		return
	if bouton.button_index != MOUSE_BUTTON_LEFT:
		return
	if not bouton.pressed and _arc_saisi:
		accept_event()
		lacher()
		return
	if bouton.pressed and not _sur_une_cible(point) and saisir(point):
		accept_event()
		return
	super._gui_input(event)


func _sur_une_cible(point: Vector2) -> bool:
	for rect in cibles():
		if rect.has_point(point):
			return true
	return false


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_VISIBILITY_CHANGED or quoi == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		lacher()
	super._notification(quoi)


# --- Dessin -------------------------------------------------------------------------------------------------------

func dessiner() -> void:
	groupe(Rect2(0.0, 0.0, 420.0, 640.0), "POINT DE VUE")
	_plan(Rect2(0.0, 30.0, 420.0, 560.0))
	texte_centre(210.0, 620.0, str(PostesVue.NOMS_COURTS.get(PostesVue.poste_du_protocole(poste), poste)), 18,
			palette.accent)
	groupe(Rect2(432.0, 0.0, 748.0, 640.0), "REGARD")
	_cercle()
	# Site et champ.
	var x := 960.0
	var etat_bouton := "" if actif else "inactif"
	bouton(Rect2(x, 40.0, 200.0, 64.0), "Site +%d°  ▲" % roundi(PAS_SITE), lever.bind(1.0), etat_bouton, 16)
	texte_centre(x + 100.0, 136.0, "site %+d°" % roundi(site), 18, palette.texte_fort, true)
	bouton(Rect2(x, 152.0, 200.0, 64.0), "Site −%d°  ▼" % roundi(PAS_SITE), lever.bind(-1.0), etat_bouton, 16)
	bouton(Rect2(x, 236.0, 200.0, 64.0), "Horizon", horizon, etat_bouton, 16)
	bouton(Rect2(x, 320.0, 200.0, 64.0), "Droit devant", droit_devant, etat_bouton, 16)
	var jumelles := champ <= CHAMP_JUMELLES + 0.01
	bouton_lumineux(Rect2(x, 420.0, 200.0, 80.0), "JUMELLES\n%d°" % roundi(CHAMP_JUMELLES), basculer_jumelles, jumelles,
			palette.accent, false, 16, actif)
	if not actif:
		texte(Vector2(452.0, 610.0), "Hors session", 13, palette.avertissement)


## Cercle du regard : graduations, contour du navire (l'avant en haut) et poste choisi, arc du champ horizontal centré
## sur le relèvement du regard, relèvement écrit.
func _cercle() -> void:
	var centre := CENTRE_CERCLE
	draw_arc(centre, RAYON_CERCLE, 0.0, TAU, 128, palette.texte_attenue, 2.0, true)
	for k in 36:
		var angle := deg_to_rad(k * 10.0) - PI / 2.0
		var direction := Vector2(cos(angle), sin(angle))
		var longueur := 22.0 if k % 9 == 0 else (14.0 if k % 3 == 0 else 7.0)
		draw_line(centre + direction * (RAYON_CERCLE - EPAISSEUR_ARC * 0.5 - longueur),
				centre + direction * (RAYON_CERCLE - EPAISSEUR_ARC * 0.5 - 2.0), palette.texte_attenue,
				2.0 if k % 9 == 0 else 1.0, true)
	# Navire, l'avant en haut, aux proportions de sa description ; poste choisi et ses directions vues.
	var oeil := centre
	if description != null and description.Lpp > 0.0:
		var p := PostesVue.passerelle_de(description)
		var echelle_navire := 1.3 * RAYON_CERCLE / maxf(maxf(p.L_OA, description.Lpp), 1.0)
		var point := func(x: float, y: float) -> Vector2: return centre + Vector2(y, -x) * echelle_navire
		var contour := PackedVector2Array()
		for sommet in Carte2D.FORME_COQUE:
			contour.append(point.call(sommet.x * description.Lpp, sommet.y * description.B))
		draw_colored_polygon(contour, Color(palette.texte_attenue, 0.18))
		contour.append(contour[0])
		draw_polyline(contour, palette.texte, 1.5, true)
		var interne := PostesVue.poste_du_protocole(poste)
		if not interne.is_empty():
			var position_oeil := PostesVue.position_poste(p, interne)
			oeil = point.call(position_oeil.x, position_oeil.y)
	# 0.17.0 : un secteur par écran de vue (un seul sans panorama).
	var secteurs_vus := secteurs()
	for s in secteurs_vus:
		var demi_champ := (s.y - s.x) * 0.5
		var debut := deg_to_rad(s.x) - PI / 2.0
		var fin := deg_to_rad(s.y) - PI / 2.0
		# Directions vues depuis le poste : éventail léger jusqu'au cercle intérieur.
		var eventail := PackedVector2Array([oeil])
		var pas := maxi(4, ceili(demi_champ / 4.0))
		for k in pas * 2 + 1:
			var angle := lerpf(debut, fin, float(k) / (pas * 2))
			eventail.append(oeil + Vector2(cos(angle), sin(angle)) * RAYON_CERCLE * 0.45)
		draw_colored_polygon(eventail, Color(palette.accent, 0.16))
	draw_circle(oeil, 6.0, palette.accent)
	# Arc du champ (un par écran de vue, séparés d'un trait), et repère du milieu (relèvement du regard).
	for s in secteurs_vus:
		draw_arc(centre, RAYON_CERCLE, deg_to_rad(s.x) - PI / 2.0, deg_to_rad(s.y) - PI / 2.0,
				maxi(8, ceili((s.y - s.x) * 0.5)), palette.accent, EPAISSEUR_ARC, true)
	if secteurs_vus.size() > 1:
		for s in secteurs_vus:
			for bord: float in [s.x, s.y]:
				var direction_bord := Vector2(cos(deg_to_rad(bord) - PI / 2.0), sin(deg_to_rad(bord) - PI / 2.0))
				draw_line(centre + direction_bord * (RAYON_CERCLE - EPAISSEUR_ARC * 0.5),
						centre + direction_bord * (RAYON_CERCLE + EPAISSEUR_ARC * 0.5), palette.fond, 2.0, true)
	var milieu := deg_to_rad(azimut) - PI / 2.0
	var direction := Vector2(cos(milieu), sin(milieu))
	draw_line(centre + direction * (RAYON_CERCLE - EPAISSEUR_ARC * 0.5), centre + direction * (RAYON_CERCLE
			+ EPAISSEUR_ARC * 0.5 + 8.0), palette.texte_fort, 3.0, true)
	texte_centre(centre.x, centre.y + RAYON_CERCLE + 56.0, texte_azimut(azimut), 24, palette.texte_fort, true)


## Plan du navire, l'avant en haut, avec les points de vue cliquables : schéma de PlanPostes (pas à l'échelle).
func _plan(cadre: Rect2) -> void:
	if description == null:
		texte_centre(cadre.get_center().x, cadre.get_center().y, "Hors session", 16, palette.texte_attenue)
		return
	var p := PostesVue.passerelle_de(description)
	var longueur := minf(cadre.size.y - 2.0 * RAYON_POINT - 20.0, (cadre.size.x - 60.0) / (2.0 * PlanPostes.PROPORTION))
	var demi := longueur * PlanPostes.PROPORTION
	var origine := Vector2(cadre.get_center().x, cadre.get_center().y - 0.5 * longueur)
	var point := func(u: float, t: float) -> Vector2: return origine + Vector2(u * demi, t * longueur)
	var plan := PlanPostes.schema(p, PlanPostes.ECART_RAYONS * RAYON_POINT / longueur)
	var contour := PackedVector2Array()
	for sommet: Vector2 in plan["contour"]:
		contour.append(point.call(sommet.x, sommet.y))
	draw_colored_polygon(contour, Color(palette.texte_attenue, 0.18))
	contour.append(contour[0])
	draw_polyline(contour, palette.texte, 1.5, true)
	var chateau: Rect2 = plan["chateau"]
	if chateau.size.y > 0.0:
		var coin: Vector2 = point.call(chateau.position.x, chateau.position.y)
		draw_rect(Rect2(coin, (point.call(chateau.end.x, chateau.end.y) as Vector2) - coin),
				Color(palette.texte_attenue, 0.3))
	var postes: Dictionary = plan["postes"]
	if postes.has(PostesVue.AILERON_BABORD):
		draw_line(point.call(postes[PostesVue.AILERON_BABORD].x, plan["ailerons"]),
				point.call(postes[PostesVue.AILERON_TRIBORD].x, plan["ailerons"]), palette.texte_attenue, 5.0)
	var choisi_interne := PostesVue.poste_du_protocole(poste)
	for interne: String in PostesVue.POSTES:
		var nom: String = PostesVue.POSTES_PROTOCOLE[interne]
		var centre: Vector2 = point.call(postes[interne].x, postes[interne].y)
		var choisi := interne == choisi_interne
		if choisi:
			var angle := deg_to_rad(azimut) - PI / 2.0
			draw_line(centre, centre + Vector2(cos(angle), sin(angle)) * 40.0, palette.accent, 3.0, true)
		draw_circle(centre, RAYON_POINT, palette.accent if choisi else palette.case)
		draw_arc(centre, RAYON_POINT, 0.0, TAU, 24, palette.accent if choisi else palette.texte, 2.0, true)
		if actif:
			cible(Rect2(centre - Vector2(21.0, 21.0), Vector2(42.0, 42.0)), choisir_poste.bind(nom))
