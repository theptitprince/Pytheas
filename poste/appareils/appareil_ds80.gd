# ETDEL © 2026 — loch Doppler à l'image du Furuno DS-80 (J11b) : vitesse sur l'eau, distance parcourue, gradation
#
# 0.20.0 (J11b). D'après la description publique de l'afficheur du DS-80 (notice OME-72470-R, § 1 : touches, écrans,
# erreur de vitesse ; résumé dans docs/recherches/appareils_reels_references.md § 7), redessiné, sans logo :
# - petit afficheur monochrome : vitesse longitudinale sur l'eau (STW, loch « loch », u_eau) en grands chiffres à sept
#   segments, flèche avant ou arrière, unité « kn » ; DISP : vitesse seule, ou vitesse et distance parcourue ;
# - distance parcourue (totalisateur de l'appareil : intégrale de la vitesse sur l'eau affichée, calculée par
#   l'afficheur comme sur l'appareil réel) et distance du voyage, remise à zéro au menu ;
# - menu (MENU, ▲▼ de la croix, ENT ; MENU pour sortir) : moyenne de la vitesse (15, 30, 45 ou 60 s ; notice, menu
#   système), remise à zéro de la distance du voyage ;
# - erreur de vitesse (mesure absente : instrument muet ou hors service) : la vitesse se fige, « kn » clignote, puis
#   « **.* » après 30 s (notice) ;
# - DIM : gradation jour, crépuscule, nuit ; ★ : luminosité (le contraste du LCD réel, 0 à 63, est ramené à la
#   luminosité de l'écran) ; POWER : afficheur du loch (message afficheur, partagé avec l'onglet Loch).
# Non simulé (n'apparaît pas) : choix de la source Doppler / GPS, profondeur de suivi, décalage de vitesse
# (étalonnage), mode simulation de l'appareil, sorties IEC 61162.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "ds80"
const INSTRUMENT := "loch"
const NOEUD := 1852.0 / 3600.0
const MILLE := 1852.0
const MOYENNES: Array[int] = [15, 30, 45, 60]       # s (notice, menu système)
const ERREUR_ETOILES := 30.0                         # s : « **.* » après 30 s sans vitesse (notice)
const ENTREES_MENU: Array[String] = ["MOYENNE", "RAZ VOYAGE"]

var _echantillons: Array = []                        # [instant (s), u_eau (m/s)] sur la durée de moyenne
var _derniere_vitesse := NAN                         # m/s, vitesse affichée (figée en cas d'erreur)
var _instant_erreur := -1.0                          # s, début de l'erreur de vitesse (−1 : pas d'erreur)
var _instant_integration := -1.0
var _menu := -1                                      # entrée du menu choisie (−1 : menu fermé)


func taille_facade() -> Vector2:
	return Vector2(288.0, 192.0)                      # ESTIME : proportions d'un afficheur de 144 × 96 mm


func rect_ecran() -> Rect2:
	return Rect2(18.0, 18.0, 180.0, 118.0)


func reglages_defaut() -> Dictionary:
	return {"moyenne": 30, "distance": true, "total_m": 0.0, "voyage_m": 0.0}


func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("3a2a10"), "texte": Color("ffd28a"), "fort": Color("ffe3b0"),
					"faible": Color("8a6a3a"), "accent": Color("ffd28a"), "alarme": Color("ff6040"),
					"grille": Color("5a4420")}
		NUIT:
			return {"fond": Color("050302"), "texte": Color("c98a2a"), "fort": Color("d89a3a"),
					"faible": Color("5a3c12"), "accent": Color("c98a2a"), "alarme": Color("c03020"),
					"grille": Color("1c1206")}
	return {"fond": Color("b9c3b0"), "texte": Color("1a1e18"), "fort": Color("0c0e0b"), "faible": Color("8c9686"),
			"accent": Color("1a1e18"), "alarme": Color("6a0c08"), "grille": Color("9aa594")}


## Couleur de l'écran : l'écran de jour (fond clair) ne s'assombrit pas avec la luminosité, il pâlit.
func couleur(cle: String) -> Color:
	if eclairage == JOUR and cle == "fond":
		return palette()["fond"].lerp(Color("dfe6d8"), 0.3 * (1.0 - float(luminosite) / NIVEAUX_LUMINOSITE))
	return lum(palette().get(cle, Color.MAGENTA))


# --- Calculs de l'afficheur ------------------------------------------------------------------------------------------

## Vitesse longitudinale sur l'eau mesurée (m/s) ; NAN : pas de mesure.
func vitesse_mesuree() -> float:
	return mesure(INSTRUMENT, "u_eau")


func apres_etat() -> void:
	integrer(maintenant(), vitesse_mesuree())


## Échantillon reçu à l'instant `t` (s) : moyenne glissante, totalisateurs, erreur de vitesse.
func integrer(t: float, u: float) -> void:
	if not is_finite(u):
		if _instant_erreur < 0.0:
			_instant_erreur = t
		_instant_integration = -1.0
		return
	_instant_erreur = -1.0
	_echantillons.append([t, u])
	var duree := float(int(reglage("moyenne")))
	while not _echantillons.is_empty() and t - float(_echantillons[0][0]) > duree:
		_echantillons.pop_front()
	var somme := 0.0
	for e: Array in _echantillons:
		somme += float(e[1])
	_derniere_vitesse = somme / _echantillons.size()
	if _instant_integration >= 0.0 and allume():
		var d := absf(u) * clampf(t - _instant_integration, 0.0, 2.0)
		_reglages["total_m"] = float(reglage("total_m")) + d
		_reglages["voyage_m"] = float(reglage("voyage_m")) + d
	_instant_integration = t


## Vitesse affichée (m/s, moyenne), NAN avant la première mesure.
func vitesse_affichee() -> float:
	return _derniere_vitesse


## Erreur de vitesse en cours depuis (s) ; −1 : pas d'erreur.
func duree_erreur(t := -1.0) -> float:
	if _instant_erreur < 0.0:
		return -1.0
	return (maintenant() if t < 0.0 else t) - _instant_erreur


# --- Touches -------------------------------------------------------------------------------------------------------

func touche_disp() -> void:
	poser_reglage("distance", not bool(reglage("distance")))


func touche_menu() -> void:
	_menu = 0 if _menu < 0 else -1
	queue_redraw()


func touche_haut() -> void:
	if _menu >= 0:
		_menu = posmod(_menu - 1, ENTREES_MENU.size())
		queue_redraw()


func touche_bas() -> void:
	if _menu >= 0:
		_menu = posmod(_menu + 1, ENTREES_MENU.size())
		queue_redraw()


func touche_ent() -> void:
	match _menu:
		0:
			var i := MOYENNES.find(int(reglage("moyenne")))
			poser_reglage("moyenne", MOYENNES[(i + 1) % MOYENNES.size()])
		1:
			poser_reglage("voyage_m", 0.0)


func touche_etoile() -> void:
	luminosite = luminosite % NIVEAUX_LUMINOSITE + 1
	enregistrer_reglages()
	queue_redraw()


func menu_ouvert() -> bool:
	return _menu >= 0


func choisir_menu(indice: int) -> void:
	_menu = indice
	queue_redraw()


# --- Dessin --------------------------------------------------------------------------------------------------------

func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), Color("24272b"), 12.0)
	draw_rect(rect_ecran().grow(5.0), Color("101214"))
	# Touches à droite de l'écran, en colonne ; croix (omnipad) en bas à droite ; POWER en bas à gauche.
	var x := 214.0
	var l := 58.0
	var h := 24.0
	var gris := {"couleur": Color("3b3f44")}
	touche(Rect2(x, 18.0, l, h), "MENU", touche_menu, gris)
	touche(Rect2(x, 48.0, l, h), "DISP", touche_disp, gris)
	touche(Rect2(x, 78.0, l, h), "ENT", touche_ent, gris)
	touche(Rect2(x, 108.0, l, h), "DIM", changer_eclairage, gris)
	touche(Rect2(18.0, 150.0, 40.0, 26.0), "@etoile", touche_etoile, gris)
	touche(Rect2(64.0, 150.0, 46.0, 26.0), "POWER", basculer_marche,
			{"couleur": Color("4a3a3a"), "voyant": Color("40c060") if en_marche() else Color("203020")})
	var c := Vector2(243.0, 160.0)
	touche(Rect2(c.x - 11.0, c.y - 26.0, 22.0, 18.0), "@haut", touche_haut, gris)
	touche(Rect2(c.x - 11.0, c.y + 8.0, 22.0, 18.0), "@bas", touche_bas, gris)
	draw_circle(c, 6.0, Color("2a2d31"))


func dessiner_ecran(zone: Rect2) -> void:
	var p := zone.grow(-6.0)
	var fort := couleur("fort")
	var faible := couleur("faible")
	if menu_ouvert():
		texte(p.position + Vector2(0.0, 14.0), "MENU", 12.0, fort)
		for i in ENTREES_MENU.size():
			var y := p.position.y + 34.0 + i * 22.0
			var valeur := "%d s" % int(reglage("moyenne")) if i == 0 else "%.2f NM" % (float(reglage("voyage_m")) / MILLE)
			if i == _menu:
				draw_rect(Rect2(p.position.x - 2.0, y - 13.0, p.size.x + 4.0, 18.0), fort)
				texte(Vector2(p.position.x + 2.0, y), ENTREES_MENU[i], 11.0, couleur("fond"))
				texte(Vector2(p.end.x - 2.0, y), valeur, 11.0, couleur("fond"), 1)
			else:
				texte(Vector2(p.position.x + 2.0, y), ENTREES_MENU[i], 11.0, fort)
				texte(Vector2(p.end.x - 2.0, y), valeur, 11.0, fort, 1)
			cible(Rect2(p.position.x, y - 14.0, p.size.x, 20.0), choisir_menu.bind(i))
		return
	var avec_distance := bool(reglage("distance"))
	var h := 54.0 if avec_distance else 74.0
	var u := vitesse_affichee()
	var erreur := duree_erreur()
	var chaine := "%4.1f" % absf(u / NOEUD) if is_finite(u) else "--.-"
	if erreur >= ERREUR_ETOILES:
		chaine = "**.*"
	var droite := p.end.x - 30.0
	segments(Vector2(droite, p.position.y + 6.0), chaine, h, fort, true, Color(fort, 0.06))
	# Flèche avant (vitesse positive) ou arrière, à gauche des chiffres.
	if is_finite(u) and erreur < ERREUR_ETOILES:
		var fx := p.position.x + 8.0
		var fy := p.position.y + 6.0 + h * 0.5
		var s := -1.0 if u >= 0.0 else 1.0
		draw_colored_polygon(PackedVector2Array([Vector2(fx, fy + s * 14.0), Vector2(fx - 7.0, fy), Vector2(fx + 7.0, fy)]),
				fort)
		draw_rect(Rect2(fx - 2.5, fy - (0.0 if s < 0.0 else 10.0), 5.0, 10.0), fort)
	if erreur < 0.0 or clignote():
		texte(Vector2(droite + 4.0, p.position.y + 6.0 + h), "kn", 13.0, fort)
	texte(Vector2(p.position.x, p.position.y + 10.0), "STW", 9.0, faible)
	if avec_distance:
		var y := p.position.y + h + 16.0
		draw_line(Vector2(p.position.x, y), Vector2(p.end.x, y), couleur("grille"), 1.0)
		texte(Vector2(p.position.x, y + 16.0), "TOTAL", 9.0, faible)
		texte(Vector2(p.end.x, y + 16.0), "%.1f NM" % (float(reglage("total_m")) / MILLE), 13.0, fort, 1)
		texte(Vector2(p.position.x, y + 34.0), "TRIP", 9.0, faible)
		texte(Vector2(p.end.x, y + 34.0), "%.2f NM" % (float(reglage("voyage_m")) / MILLE), 13.0, fort, 1)


# --- Essais --------------------------------------------------------------------------------------------------------

## Essais et captures : distances d'exemple, menu ouvert.
func preparer_essai() -> void:
	_reglages["total_m"] = 15234.0 * MILLE / 1000.0
	_reglages["voyage_m"] = 21.4 * MILLE
	integrer(maintenant() - 1.0, vitesse_mesuree())
	integrer(maintenant(), vitesse_mesuree())


func ouvrir_menu_essai() -> void:
	choisir_menu(0)
