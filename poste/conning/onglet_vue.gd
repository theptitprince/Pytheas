# ETDEL © 2026 — onglet Vue du conning : point de vue et orientation de la vue extérieure (vue 3D) de la cabine
#
# J7 (0.14.0) : pilote les fenêtres vue 3D qui suivent le même navire, sur ce PC ou un autre (message vue, relayé par
# le serveur à ses fenêtres ; dans la tout-en-un, sa propre passerelle 3D) :
# - plan du navire vu du dessus (silhouette de la carte, comme le plan des points de vue de la passerelle 3D), un
#   point par poste : timonerie, ailerons bâbord et tribord, arrière de la passerelle, plages de manœuvre avant et
#   arrière ; un clic s'y place ; regard du poste en trait ;
# - orientation : avant, arrière, travers bâbord et tribord, secteurs de 45° (rose de huit boutons), site vers le haut et
#   vers le bas (PAS_SITE), horizon (site 0), droit devant (avant, horizon) ;
# - jumelles : champ de vision de CHAMP_JUMELLES degrés, ou champ normal (CHAMP_NORMAL).
# Le dernier ordre de vue reçu l'emporte : la vue 3D garde son clavier et sa souris, et cet onglet ne montre que les
# ordres qu'il a donnés (il ne voit pas ce que l'on fait à la souris dans la vue 3D).
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Carte2D := preload("res://poste/carte_2d.gd")
const Passerelle3D := preload("res://poste/passerelle_3d.gd")

const PAS_SITE := 5.0                   # degrés par appui
const SITE_MAX := 60.0                  # degrés
const CHAMP_NORMAL := 40.0              # degrés (Passerelle3D.CHAMP_DEFAUT)
const CHAMP_JUMELLES := 7.0             # degrés (Passerelle3D.CHAMP_MIN : jumelles 7 × 50)
const NOMS := {"timonerie": "Timonerie", "aileron_babord": "Aileron bâbord", "aileron_tribord": "Aileron tribord",
		"arriere": "Arrière passerelle", "plage_avant": "Plage avant", "plage_arriere": "Plage arrière"}
## Rose des secteurs : [relèvement relatif (degrés), libellé].
const SECTEURS := [[0.0, "AV"], [45.0, "45 Td"], [90.0, "Travers\nTd"], [135.0, "135 Td"], [180.0, "AR"],
		[-135.0, "135 Bd"], [-90.0, "Travers\nBd"], [-45.0, "45 Bd"]]

var description: Protocole.DescriptionNavire = null
## Envoi (Callable(poste: String, azimut, site, champ en degrés, NAN : inchangé) -> int, posé par le conning).
var envoyer := Callable()
var actif := false
## Dernier point de vue ordonné (noms du protocole, degrés).
var poste := "timonerie"
var azimut := 0.0
var site := 0.0
var champ := CHAMP_NORMAL


func calculer_reference() -> void:
	reference = Vector2(1180.0, 640.0)


func choisir_poste(nom: String) -> void:
	_ordonner(nom, NAN, NAN, NAN)


func orienter(relevement: float) -> void:
	_ordonner("", relevement, NAN, NAN)


func lever(sens: float) -> void:
	_ordonner("", NAN, clampf(site + sens * PAS_SITE, -SITE_MAX, SITE_MAX), NAN)


func horizon() -> void:
	_ordonner("", NAN, 0.0, NAN)


func droit_devant() -> void:
	_ordonner("", 0.0, 0.0, NAN)


func basculer_jumelles() -> void:
	_ordonner("", NAN, NAN, CHAMP_NORMAL if champ <= CHAMP_JUMELLES + 0.01 else CHAMP_JUMELLES)


func _ordonner(nouveau_poste: String, nouvel_azimut: float, nouveau_site: float, nouveau_champ: float) -> void:
	if not actif or not envoyer.is_valid():
		return
	if int(envoyer.call(nouveau_poste, nouvel_azimut, nouveau_site, nouveau_champ)) < 0:
		return
	if not nouveau_poste.is_empty():
		poste = nouveau_poste
		var interne := Passerelle3D.poste_du_protocole(nouveau_poste)
		azimut = float(Passerelle3D.REGARD_DEFAUT.get(interne, 0.0))
		site = 0.0
	if not is_nan(nouvel_azimut):
		azimut = nouvel_azimut
	if not is_nan(nouveau_site):
		site = nouveau_site
	if not is_nan(nouveau_champ):
		champ = nouveau_champ


func dessiner() -> void:
	groupe(Rect2(0.0, 0.0, 420.0, 640.0), "POINT DE VUE")
	_plan(Rect2(0.0, 30.0, 420.0, 560.0))
	texte_centre(210.0, 620.0, NOMS.get(poste, poste), 18, palette.accent)
	groupe(Rect2(432.0, 0.0, 748.0, 640.0), "ORIENTATION DU REGARD")
	# Rose de huit secteurs autour d'un centre.
	var centre := Vector2(700.0, 300.0)
	var rayon := 190.0
	draw_arc(centre, rayon - 50.0, 0.0, TAU, 64, palette.bordure, 1.0, true)
	for secteur: Array in SECTEURS:
		var relevement := float(secteur[0])
		var angle := deg_to_rad(relevement) - PI / 2.0
		var ou := centre + Vector2(cos(angle), sin(angle)) * rayon
		var choisi := absf(wrapf(azimut - relevement, -180.0, 180.0)) < 0.5
		bouton(Rect2(ou - Vector2(52.0, 32.0), Vector2(104.0, 64.0)), str(secteur[1]), orienter.bind(relevement),
				"choisi" if choisi else ("" if actif else "inactif"), 14)
	# Regard au centre : silhouette et flèche du regard.
	var direction := deg_to_rad(azimut) - PI / 2.0
	draw_line(centre, centre + Vector2(cos(direction), sin(direction)) * 90.0, palette.accent, 4.0, true)
	draw_circle(centre, 8.0, palette.accent)
	texte_centre(centre.x, centre.y + 40.0, "%+d°" % roundi(azimut) if absf(azimut) > 0.5 else "0°", 16,
			palette.texte_fort, true)
	# Site et champ.
	var x := 960.0
	var etat_bouton := "" if actif else "inactif"
	bouton(Rect2(x, 40.0, 200.0, 64.0), "Site +%d°  ▲" % roundi(PAS_SITE), lever.bind(1.0), etat_bouton, 16)
	texte_centre(x + 100.0, 136.0, "site %+d°" % roundi(site), 18, palette.texte_fort, true)
	bouton(Rect2(x, 152.0, 200.0, 64.0), "Site −%d°  ▼" % roundi(PAS_SITE), lever.bind(-1.0), etat_bouton, 16)
	bouton(Rect2(x, 236.0, 200.0, 64.0), "Horizon", horizon, etat_bouton, 16)
	bouton(Rect2(x, 320.0, 200.0, 64.0), "Droit devant", droit_devant, etat_bouton, 16)
	var jumelles := champ <= CHAMP_JUMELLES + 0.01
	bouton(Rect2(x, 420.0, 200.0, 80.0), "JUMELLES\n%s" % ("en service (7°)" if jumelles else "champ normal"),
			basculer_jumelles, "choisi" if jumelles else etat_bouton, 16)
	texte(Vector2(452.0, 560.0), "Pilote la vue 3D de ce navire (fenêtres vue 3D, même sur un autre PC).", 13,
			palette.texte_attenue)
	texte(Vector2(452.0, 582.0), "Le clavier et la souris de la vue 3D restent utilisables : le dernier ordre l'emporte.",
			13, palette.texte_attenue)
	if not actif:
		texte(Vector2(452.0, 610.0), "Hors session : sans effet", 13, palette.avertissement)


## Plan du navire, l'avant en haut, avec les points de vue cliquables.
func _plan(cadre: Rect2) -> void:
	if description == null:
		texte_centre(cadre.get_center().x, cadre.get_center().y, "Hors session", 16, palette.texte_attenue)
		return
	var p := Passerelle3D.passerelle_de(description)
	var longueur := maxf(p.L_OA, description.Lpp)
	var echelle := minf((cadre.size.y - 40.0) / longueur, (cadre.size.x - 120.0) / maxf(description.B, 1.0))
	var milieu := cadre.get_center()
	var point := func(x: float, y: float) -> Vector2: return milieu + Vector2(y, -x) * echelle
	var contour := PackedVector2Array()
	for sommet in Carte2D.FORME_COQUE:
		contour.append(point.call(sommet.x * description.Lpp, sommet.y * description.B))
	draw_colored_polygon(contour, Color(palette.texte_attenue, 0.18))
	contour.append(contour[0])
	draw_polyline(contour, palette.texte, 1.5, true)
	var chateau := Rect2(point.call(p.chateau_avant, -0.5 * description.B * 0.9),
			Vector2(0.9 * description.B, p.chateau_avant - p.chateau_arriere) * echelle)
	draw_rect(chateau, Color(palette.texte_attenue, 0.3))
	for interne: String in Passerelle3D.POSTES:
		var nom: String = Passerelle3D.POSTES_PROTOCOLE[interne]
		var oeil := Passerelle3D.position_poste(p, interne)
		var centre: Vector2 = point.call(oeil.x, oeil.y)
		if interne == Passerelle3D.ARRIERE:
			# 4 m derrière la timonerie : point écarté pour rester cliquable, sur l'arrière de celui de la timonerie.
			var timonerie: Vector2 = point.call(p.x, 0.0)
			centre = Vector2(timonerie.x, maxf(centre.y, timonerie.y + 34.0))
		var choisi := nom == poste
		if choisi:
			var angle := deg_to_rad(azimut) - PI / 2.0
			draw_line(centre, centre + Vector2(cos(angle), sin(angle)) * 46.0, palette.accent, 3.0, true)
		draw_circle(centre, 13.0, palette.accent if choisi else palette.case)
		draw_arc(centre, 13.0, 0.0, TAU, 24, palette.accent if choisi else palette.texte, 2.0, true)
		var a_droite := oeil.y > 0.5 or interne == Passerelle3D.TIMONERIE or interne == Passerelle3D.PLAGE_AVANT \
				or interne == Passerelle3D.PLAGE_ARRIERE
		var etiquette := str(NOMS.get(nom, nom))
		if interne == Passerelle3D.TIMONERIE:
			texte(centre + Vector2(18.0, 30.0), etiquette, 13, palette.texte_fort if choisi else palette.texte)
		elif a_droite:
			texte(centre + Vector2(20.0, 5.0), etiquette, 13, palette.texte_fort if choisi else palette.texte)
		else:
			texte_droite(centre.x - 20.0, centre.y + 5.0, etiquette, 13, palette.texte_fort if choisi else palette.texte)
		if actif:
			cible(Rect2(centre - Vector2(24.0, 24.0), Vector2(48.0, 48.0)), choisir_poste.bind(nom))
