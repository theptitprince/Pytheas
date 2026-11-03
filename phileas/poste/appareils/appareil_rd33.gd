# ETDEL © 2026 — répétiteur d'anémomètre à l'image du Furuno RD-33 (après J11b)
#
# 0.21.0 (demande d'ETDEL du 03/11/2026, photo de l'écran de vent de son bord : un RD-33 ; brochure Furuno RD-33 et
# essai publié par Panbo, 2011 : touches DISP, APP/TRUE, MENU, START/CLEAR, ENT, BRILL et pavé à quatre flèches),
# redessiné d'après la photo, sans logo :
# - boîtier sombre, sans son étrier (choix d'ETDEL) ; écran couleur large (16:9) en haut ; deux rangées de
#   trois touches en dessous (DISP, APP/TRUE, MENU ; BRILL bleue, START/CLEAR, ENT), pavé rond à droite ;
# - écran 1 : cadran du vent relatif à l'étrave (0 en haut, 30 à 120 de chaque bord, secteurs bâbord rouge et tribord
#   vert jusqu'à 60°, silhouette du navire, aiguille), « App » ou « True » dans le cadran, direction du vent vrai (°T)
#   sous le cadran ; à droite, vitesse (W SPD) et angle (W Angle, 0 à 180° avec P ou S, ou 0 à 360°) ;
# - écran 2 (DISP) : vitesses et angles apparent et vrai côte à côte ;
# - APP/TRUE : vent apparent (relatif) ou vrai (angle relatif du vent vrai : « théorique » du RD-50) ;
# - MENU : échelle de l'angle, moyenne, unité ; ▲▼ ligne, ◀▶ et ENT valeur ;
# - BRILL : appui court, fenêtre de luminosité (BRILL niveau suivant, DISP jour / crépuscule / nuit) ou mise en marche
#   si éteint ; appui long, arrêt : afficheur « anemometre » (partagé avec l'onglet Anémo ; le capteur continue) ;
# - START/CLEAR (minuteur, distance du trajet) : touche présente, sans effet (non simulé).
# Calculs de l'afficheur RD-50 dont ce script hérite (référentiels, moyenne vectorielle glissante, unité) ; seules les
# mesures de l'anémomètre (rien de la vérité) ; anémomètre hors service ou muet : tirets, éteint : écran noir.
# Le nom du rôle (`rd33`) et l'instrument sont rendus par `nom_appareil` et `instrument` : la constante APPAREIL du
# RD-50 dont ce script hérite ne peut pas être redéclarée.
extends "res://poste/appareils/appareil_rd50.gd"

const NOM := "rd33"
const PAGES_VENT := "vent:g|vent:n"
const NOMS_ECLAIRAGE_ECRAN: Array[String] = ["DAY", "DUSK", "NIGHT"]
const DUREE_FENETRE_BRILL := 4.0          # s, fenêtre de luminosité (ESTIME)
## Lignes du menu de cet afficheur (le référentiel est à la touche APP/TRUE).
const LIGNES_VENT: Array[int] = [MENU_ECHELLE, MENU_MOYENNE, MENU_UNITE]
## Boîtier et écran (px de référence, ESTIME d'après la photo d'ETDEL : écran large de 4,3 pouces).
const BOITIER := Rect2(10.0, 10.0, 580.0, 410.0)

var _fenetre_brill := -100.0


func nom_appareil() -> String:
	return NOM


func instrument() -> String:
	return "anemometre"


func taille_facade() -> Vector2:
	return Vector2(600.0, 430.0)            # boîtier seul (sans étrier : choix d'ETDEL, 03/11/2026)


func rect_ecran() -> Rect2:
	return Rect2(120.0, 70.0, 340.0, 196.0)


func reglages_defaut() -> Dictionary:
	return {"ecrans": PAGES_VENT, "page": 0, "referentiel": "relatif", "echelle_vent": 180, "moyenne_vent": 10,
			"unite_vent": "kn"}


## Jour : fond blanc, cadran blanc, texte noir ; crépuscule : fond sombre ; nuit : fond noir, texte ambré.
func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("10161e"), "texte": Color("c8d2dc"), "fort": Color("eef2f6"),
					"faible": Color("6c7884"), "accent": Color("c8d2dc"), "alarme": Color("e05040"),
					"grille": Color("3a4652"), "cadran": Color("1a222c"), "silhouette": Color("3a4652"),
					"babord": Color("e04848"), "tribord": Color("38b060")}
		NUIT:
			return {"fond": Color("000000"), "texte": Color("b07a30"), "fort": Color("c88a38"),
					"faible": Color("5a3e18"), "accent": Color("c88a38"), "alarme": Color("a02818"),
					"grille": Color("3a2810"), "cadran": Color("0a0602"), "silhouette": Color("2a1c0a"),
					"babord": Color("a02c20"), "tribord": Color("3a7a30")}
	return {"fond": Color("f4f4f2"), "texte": Color("202020"), "fort": Color("000000"), "faible": Color("7a7a7a"),
			"accent": Color("303030"), "alarme": Color("c01818"), "grille": Color("9a9a9a"), "cadran": Color("ffffff"),
			"silhouette": Color("d8d8d4"), "babord": Color("d02020"), "tribord": Color("18a040")}


func ecrans() -> Array:
	var resultat := []
	for zones: Array in super():
		if zones.size() == 1 and str(zones[0][0]) == "vent":
			resultat.append(zones)
	if resultat.is_empty():
		resultat = [[["vent", GRAPHIQUE]], [["vent", NUMERIQUE]]]
	return resultat


## Vent vrai affiché (APP/TRUE).
func vent_vrai_choisi() -> bool:
	return str(reglage("referentiel")) == "theorique"


# --- Touches ---------------------------------------------------------------------------------------------------------

func fenetre_brill_ouverte() -> bool:
	return maintenant() - _fenetre_brill < DUREE_FENETRE_BRILL


func touche_brill() -> void:
	if not en_marche():
		basculer_marche()
		return
	if fenetre_brill_ouverte():
		luminosite = luminosite % NIVEAUX_LUMINOSITE + 1
		enregistrer_reglages()
	_fenetre_brill = maintenant()
	queue_redraw()


## Appui long sur BRILL : arrêt.
func touche_brill_long() -> void:
	if en_marche():
		basculer_marche()


func touche_disp() -> void:
	if fenetre_brill_ouverte():
		changer_eclairage()               # DISP dans la fenêtre de luminosité : jour, crépuscule, nuit
		_fenetre_brill = maintenant()
		return
	super()


func touche_app_true() -> void:
	poser_reglage("referentiel", "relatif" if vent_vrai_choisi() else "theorique")


func touche_menu() -> void:
	_menu = LIGNES_VENT[0] if _menu < 0 else -1
	queue_redraw()


func touche_haut() -> void:
	if _menu >= 0:
		super()


func touche_bas() -> void:
	if _menu >= 0:
		super()


func _ligne_visible(ligne: int) -> bool:
	return LIGNES_VENT.has(ligne)


# --- Dessin : façade -------------------------------------------------------------------------------------------------

func dessiner_facade(_taille: Vector2) -> void:
	boitier(BOITIER, Color("2e3033"), 36.0, Color(1, 1, 1, 0.06))
	draw_rect(Rect2(90.0, 46.0, 400.0, 236.0), Color("17181a"))    # cadre de l'écran
	draw_rect(Rect2(245.0, 52.0, 90.0, 12.0), Color("232427"))     # plaque (sans logo)
	var gris := {"couleur": Color("222326"), "taille": 12.0, "forme": "ronde"}
	var petit := gris.merged({"taille": 10.0}, true)
	touche(Rect2(106.0, 312.0, 68.0, 42.0), "DISP", touche_disp, gris)
	touche(Rect2(186.0, 312.0, 68.0, 42.0), "APP
TRUE", touche_app_true, petit)
	touche(Rect2(266.0, 312.0, 68.0, 42.0), "MENU", touche_menu, gris)
	touche(Rect2(106.0, 366.0, 68.0, 42.0), "@marche", touche_brill,
			{"couleur": Color("2f6fb8"), "forme": "ronde", "long": touche_brill_long,
			"voyant": Color("40c060") if en_marche() else Color("203020")})
	texte_milieu(Vector2(140.0, 414.0), "BRILL", 8.0, Color("b8bcc0"), 0, police_facade())
	touche(Rect2(186.0, 366.0, 68.0, 42.0), "START
CLEAR", Callable(), petit)     # minuteur : non simulé
	touche(Rect2(266.0, 366.0, 68.0, 42.0), "ENT", touche_ent, gris)
	# Pavé rond à quatre flèches.
	var c := Vector2(420.0, 358.0)
	draw_circle(c, 50.0, Color("1a1b1d"))
	draw_circle(c, 46.0, Color("222326"))
	touche(Rect2(c.x - 15.0, c.y - 44.0, 30.0, 26.0), "@haut", touche_haut, {"couleur": Color("222326")})
	touche(Rect2(c.x - 15.0, c.y + 18.0, 30.0, 26.0), "@bas", touche_bas, {"couleur": Color("222326")})
	touche(Rect2(c.x - 44.0, c.y - 15.0, 26.0, 30.0), "@gauche", touche_gauche, {"couleur": Color("222326")})
	touche(Rect2(c.x + 18.0, c.y - 15.0, 26.0, 30.0), "@droite", touche_droite, {"couleur": Color("222326")})


# --- Dessin : écran ----------------------------------------------------------------------------------------------------

func dessiner_ecran(zone: Rect2) -> void:
	if menu_ouvert():
		_dessiner_menu(zone.grow(-5.0))
	elif page() == 0:
		_ecran_cadran(zone)
	else:
		_ecran_chiffres(zone)
	if fenetre_brill_ouverte():
		_fenetre_luminosite(zone)


## Texte de l'angle relatif `angle` (rad) : 0 à 180 avec P ou S, ou 0 à 360 (réglage de l'échelle) ; [valeur, bord].
func texte_angle(angle: float) -> Array:
	if not is_finite(angle):
		return ["- - -", ""]
	if int(reglage("echelle_vent")) == 360:
		return ["%.1f" % fposmod(rad_to_deg(angle), 360.0), ""]
	var deg := wrapf(rad_to_deg(angle), -180.0, 180.0)
	return ["%.1f" % absf(deg), "S" if deg > 0.0 else ("P" if deg < 0.0 else "")]


func texte_vitesse_vent(vitesse: float) -> String:
	return "- - -" if not is_finite(vitesse) else "%.1f" % vitesse_vent_unite(vitesse)


func _ecran_cadran(zone: Rect2) -> void:
	var vent := vent_affiche(-1.0, "theorique" if vent_vrai_choisi() else "relatif")
	var angle: float = vent[0]
	var cote := zone.size.y
	var centre := Vector2(zone.position.x + cote * 0.5 + 2.0, zone.position.y + cote * 0.5)
	var rayon := cote * 0.47
	draw_circle(centre, rayon, couleur("cadran"))
	draw_arc(centre, rayon, 0.0, TAU, 72, couleur("grille"), 1.5, true)
	# Secteurs du près : bâbord rouge, tribord vert, jusqu'à 60°.
	draw_arc(centre, rayon * 0.93, -PI / 2.0 - deg_to_rad(60.0), -PI / 2.0 - deg_to_rad(2.0), 20, couleur("babord"),
			rayon * 0.09)
	draw_arc(centre, rayon * 0.93, -PI / 2.0 + deg_to_rad(2.0), -PI / 2.0 + deg_to_rad(60.0), 20, couleur("tribord"),
			rayon * 0.09)
	for i in 36:
		var a := deg_to_rad(i * 10.0)
		var dir := Vector2(sin(a), -cos(a))
		var l := rayon * (0.1 if i % 3 == 0 else 0.05)
		draw_line(centre + dir * rayon, centre + dir * (rayon - l), couleur("texte"), 1.0, true)
		if i % 3 == 0 and i >= 3 and i <= 33 and i != 15 and i != 18 and i != 21:
			var valeur := i * 10 if i <= 18 else 360 - i * 10
			texte_milieu(centre + dir * rayon * 0.72, str(valeur), rayon * 0.13, couleur("texte"))
	# Silhouette du navire, étrave en haut.
	var h := rayon * 0.62
	draw_colored_polygon(PackedVector2Array([centre + Vector2(0.0, -h), centre + Vector2(h * 0.2, -h * 0.45),
			centre + Vector2(h * 0.2, h * 0.75), centre + Vector2(-h * 0.2, h * 0.75),
			centre + Vector2(-h * 0.2, -h * 0.45)]), couleur("silhouette"))
	texte_milieu(centre + Vector2(0.0, rayon * 0.42), "True" if vent_vrai_choisi() else "App", rayon * 0.12,
			couleur("texte"))
	if is_finite(angle):
		var dir := Vector2(sin(angle), -cos(angle))
		draw_line(centre - dir * rayon * 0.12, centre + dir * rayon * 0.86, couleur("accent"), maxf(rayon * 0.045, 1.5),
				true)
		draw_circle(centre, rayon * 0.06, couleur("accent"))
	# Direction du vent vrai sous le cadran.
	var vrai := vent_affiche(-1.0, "vrai")
	var boite := Rect2(centre.x - rayon * 0.42, centre.y + rayon * 0.6, rayon * 0.84, rayon * 0.36)
	draw_rect(boite, couleur("fond"))
	draw_rect(boite, couleur("grille"), false, 1.0)
	var direction := "- - -" if not is_finite(float(vrai[0])) else "%03d°T" % roundi(fposmod(rad_to_deg(vrai[0]), 360.0))
	_valeur(boite.grow(-2.0), direction, "")
	# Vitesse et angle à droite.
	var droite := Rect2(zone.position.x + cote + 8.0, zone.position.y + 4.0, zone.end.x - zone.position.x - cote - 12.0,
			zone.size.y - 8.0)
	var demi := Vector2(droite.size.x, droite.size.y * 0.5 - 2.0)
	var prefixe := "T" if vent_vrai_choisi() else "A"
	_case(Rect2(droite.position, demi), "%s W SPD (%s)" % [prefixe, str(reglage("unite_vent"))],
			texte_vitesse_vent(vent[1]), "")
	var a := texte_angle(angle)
	_case(Rect2(droite.position + Vector2(0.0, demi.y + 4.0), demi), "%s W Angle (°)" % prefixe, a[0], a[1])


func _ecran_chiffres(zone: Rect2) -> void:
	var p := zone.grow(-4.0)
	var demi := (p.size - Vector2(4.0, 4.0)) * 0.5
	var apparent := vent_affiche(-1.0, "relatif")
	var vrai := vent_affiche(-1.0, "theorique")
	var unite := str(reglage("unite_vent"))
	var a_app := texte_angle(apparent[0])
	var a_vrai := texte_angle(vrai[0])
	_case(Rect2(p.position, demi), "A W SPD (%s)" % unite, texte_vitesse_vent(apparent[1]), "")
	_case(Rect2(p.position + Vector2(demi.x + 4.0, 0.0), demi), "A W Angle (°)", a_app[0], a_app[1])
	_case(Rect2(p.position + Vector2(0.0, demi.y + 4.0), demi), "T W SPD (%s)" % unite, texte_vitesse_vent(vrai[1]), "")
	_case(Rect2(p.position + demi + Vector2(4.0, 4.0), demi), "T W Angle (°)", a_vrai[0], a_vrai[1])


## Case de données : titre en petit sur la ligne du haut, grand chiffre, bord (P ou S) en petit.
func _case(r: Rect2, titre: String, valeur: String, bord: String) -> void:
	draw_rect(r, couleur("grille"), false, 1.0)
	var h_titre := clampf(r.size.y * 0.16, 8.0, 14.0)
	draw_line(Vector2(r.position.x, r.position.y + h_titre + 3.0), Vector2(r.end.x, r.position.y + h_titre + 3.0),
			couleur("grille"), 1.0)
	texte(r.position + Vector2(4.0, h_titre), titre, h_titre * 0.85, couleur("texte"))
	_valeur(Rect2(r.position.x, r.position.y + h_titre + 4.0, r.size.x, r.size.y - h_titre - 4.0), valeur, bord)


func _fenetre_luminosite(zone: Rect2) -> void:
	var r := Rect2(zone.get_center() - Vector2(90.0, 26.0), Vector2(180.0, 52.0))
	draw_rect(r, couleur("fond"))
	draw_rect(r, couleur("fort"), false, 1.0)
	texte(r.position + Vector2(8.0, 14.0), "BRILL", 9.0, couleur("fort"))
	texte(r.position + Vector2(r.size.x - 8.0, 14.0), NOMS_ECLAIRAGE_ECRAN[eclairage], 9.0, couleur("fort"), 1)
	for i in NIVEAUX_LUMINOSITE:
		var b := Rect2(r.position.x + 10.0 + i * 20.5, r.position.y + 24.0, 16.0, 16.0)
		draw_rect(b, couleur("fort") if i < luminosite else Color(couleur("fort"), 0.2))


# --- Essais --------------------------------------------------------------------------------------------------------

func preparer_essai() -> void:
	for i in 5:
		ajouter_vent(maintenant() - 4.0 + i)


func ouvrir_menu_essai() -> void:
	_menu = LIGNES_VENT[0]
	queue_redraw()
