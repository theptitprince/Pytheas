# ETDEL © 2026 — automate de signaux sonores à l'image du Zöllner Signal Automaton 10+SGA (J11b)
#
# 0.20.0 (J11b). D'après la fiche produit publique du 10+SGA (06100091EN4, 01/2025 : fonctions, clavier à membrane à
# symboles, découpe DIN 43700 de 139 × 139 mm ; résumé dans docs/recherches/appareils_reels_references.md § 5),
# redessiné, sans logo ni marque d'agrément :
# - règle 34 (RIPAM) : présélection du signal de manœuvre (un son bref : je viens sur tribord ; deux : sur bâbord ;
#   trois : je bats en arrière ; au moins cinq : doute, règle 34 d), puis déclenchement (une fois) ;
# - règle 35 : présélection de la situation (navire à propulsion mécanique faisant route avec erre, 35 a : un son
#   prolongé ; faisant route sans erre, 35 b : deux sons prolongés séparés d'environ 2 s ; NUC, capacité de manœuvre
#   restreinte, handicapé par son tirant d'eau, voilier, pêche, remorquant ou poussant, 35 c : un prolongé suivi de deux
#   brefs ; remorqué, 35 e : un prolongé suivi de trois brefs ; au mouillage, 35 g : la cloche n'est pas simulée, seul
#   le signal facultatif au sifflet bref, prolongé, bref est proposé) et automatique marche / arrêt : le signal part
#   aussitôt puis à l'intervalle réglé (affiché en secondes, au plus 2 min : RIPAM, règle 35), par le minuteur de
#   l'automate (côté appareil, comme l'appareil réel) ;
# - SOS (morse … — — — …, annexe IV), signal général d'alarme (sept sons brefs suivis d'un son prolongé), sifflet à la
#   main (tenu : début à l'appui, fin au relâchement) ;
# - variateur d'éclairage du clavier : DIM (jour, crépuscule, nuit) et luminosité ▲▼.
# Les signaux partent au serveur (message signal : motif de durées son, silence…, ou sifflet tenu), qui les relaie à
# toutes les cabines et les journalise ; le feu de manœuvre est couplé au sifflet par le serveur. Durées : son bref
# 1 s et prolongé 5 s (règle 32 : bref « environ une seconde », prolongé « de quatre à six secondes ») ; intervalles
# entre sons : 1 s (règle 34 a « environ une seconde »), 2 s pour 35 b (« environ 2 secondes ») ; morse : point 1 s,
# trait 3 s, 1 s entre les éléments, 3 s entre les lettres (ESTIME, rapports du code morse appliqués au son bref).
# Non simulé (n'apparaît pas) : cloche et gong (règle 35 g), lampe de manœuvre seule et lampe « stand by », boutons
# déportés, choix entre deux sifflets, alarme d'abandon, alimentation.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "zoellner"
const BREF := 1.0                          # s (RIPAM, règle 32 a)
const PROLONGE := 5.0                      # s (RIPAM, règle 32 c : de 4 à 6 s)
const ECART := 1.0                         # s (règle 34 a)
const ECART_35B := 2.0                     # s (règle 35 b)
## Intervalle de l'automatique (s) : au plus 2 min (règle 35) ; plus court et pas de réglage : ESTIME.
const INTERVALLE_MIN := 30
const INTERVALLE_MAX := 120
const PAS_INTERVALLE := 10
## Signaux de la règle 34 : [code, motif (s), forme du symbole (« . » bref, « - » prolongé)].
const SIGNAUX_34 := {
	"tribord": [[BREF], "."],
	"babord": [[BREF, ECART, BREF], ".."],
	"arriere": [[BREF, ECART, BREF, ECART, BREF], "..."],
	"doute": [[BREF, ECART, BREF, ECART, BREF, ECART, BREF, ECART, BREF], "....."],
}
const ORDRE_34: Array[String] = ["tribord", "babord", "arriere", "doute"]
## Signaux de la règle 35.
const SIGNAUX_35 := {
	"erre": [[PROLONGE], "-"],
	"sans_erre": [[PROLONGE, ECART_35B, PROLONGE], "--"],
	"restreint": [[PROLONGE, ECART, BREF, ECART, BREF], "-.."],
	"remorque": [[PROLONGE, ECART, BREF, ECART, BREF, ECART, BREF], "-..."],
	"mouillage": [[BREF, ECART, PROLONGE, ECART, BREF], ".-."],
}
const ORDRE_35: Array[String] = ["erre", "sans_erre", "restreint", "remorque", "mouillage"]
## SOS en morse (point = son bref, trait = 3 s ; ESTIME) et signal général d'alarme (7 brefs, 1 prolongé).
const MOTIF_SOS: Array[float] = [1.0, 1.0, 1.0, 1.0, 1.0, 3.0, 3.0, 1.0, 3.0, 1.0, 3.0, 3.0, 1.0, 1.0, 1.0, 1.0, 1.0]
const MOTIF_ALARME_GENERALE: Array[float] = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,
		5.0]

## Horloge (s) ; les essais en posent une autre (Callable() -> float) ; invalide : maintenant().
var horloge := Callable()
var _pre34 := "tribord"
var _pre35 := "erre"
var _auto35 := false
var _prochain_35 := INF                    # s, prochain signal automatique
var _fin_son := -INF                       # s, fin estimée du dernier signal envoyé (voyant du sifflet)
var _sifflet_tenu := false


func taille_facade() -> Vector2:
	return Vector2(280.0, 280.0)            # découpe carrée DIN 43700 (fiche : 139 × 139 mm)


## Afficheur de l'intervalle de l'automatique (chiffres à LED).
func rect_ecran() -> Rect2:
	return Rect2(196.0, 154.0, 66.0, 30.0)


func reglages_defaut() -> Dictionary:
	return {"intervalle": INTERVALLE_MAX}


func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("0a0202"), "texte": Color("d02a1a"), "fort": Color("e8301c"),
					"faible": Color("3a0a06"), "accent": Color("e8301c"), "alarme": Color("ff4020"),
					"grille": Color("200604")}
		NUIT:
			return {"fond": Color("050101"), "texte": Color("8a1a10"), "fort": Color("9a2012"),
					"faible": Color("2a0604"), "accent": Color("9a2012"), "alarme": Color("b02010"),
					"grille": Color("140302")}
	return {"fond": Color("0c0303"), "texte": Color("ff3a20"), "fort": Color("ff4a2a"), "faible": Color("4a0e08"),
			"accent": Color("ff4a2a"), "alarme": Color("ff4a2a"), "grille": Color("2a0806")}


func _t() -> float:
	return float(horloge.call()) if horloge.is_valid() else maintenant()


# --- Fonctions de l'automate ---------------------------------------------------------------------------------------

func presel_34() -> String:
	return _pre34


func presel_35() -> String:
	return _pre35


func automatique() -> bool:
	return _auto35


func intervalle() -> int:
	return clampi(int(reglage("intervalle")), INTERVALLE_MIN, INTERVALLE_MAX)


## Vrai pendant la durée estimée du dernier signal envoyé, ou sifflet tenu (voyant du sifflet).
func sonne() -> bool:
	return _sifflet_tenu or _t() < _fin_son


func choisir_34(code: String) -> void:
	if SIGNAUX_34.has(code):
		_pre34 = code
		queue_redraw()


func choisir_35(code: String) -> void:
	if SIGNAUX_35.has(code):
		_pre35 = code
		queue_redraw()


## Déclenchement du signal de manœuvre présélectionné (règle 34), une fois.
func declencher_34() -> void:
	_sonner(SIGNAUX_34[_pre34][0])


## Automatique de la règle 35 : marche (signal aussitôt, puis à l'intervalle réglé) ou arrêt.
func basculer_automatique() -> void:
	if _auto35:
		_auto35 = false
		_prochain_35 = INF
	elif actif and envoyer_signal.is_valid():
		_auto35 = true
		_sonner(SIGNAUX_35[_pre35][0])
		_prochain_35 = _t() + intervalle()
	queue_redraw()


## Minuteur de l'automatique à l'instant `t` (s) : signal dû, puis le suivant à l'intervalle réglé. Exercice arrêté :
## l'automatique s'arrête.
func verifier_minuteur(t: float) -> void:
	if not _auto35:
		return
	if not actif or not envoyer_signal.is_valid():
		_auto35 = false
		_prochain_35 = INF
		return
	if t >= _prochain_35:
		_sonner(SIGNAUX_35[_pre35][0])
		_prochain_35 = maxf(_prochain_35 + intervalle(), t)


func regler_intervalle(sens: int) -> void:
	var nouveau := clampi(intervalle() + sens * PAS_INTERVALLE, INTERVALLE_MIN, INTERVALLE_MAX)
	poser_reglage("intervalle", nouveau)
	if _auto35:
		_prochain_35 = minf(_prochain_35, _t() + nouveau)


func intervalle_plus() -> void:
	regler_intervalle(1)


func intervalle_moins() -> void:
	regler_intervalle(-1)


func sos() -> void:
	_sonner(Array(MOTIF_SOS))


func alarme_generale() -> void:
	_sonner(Array(MOTIF_ALARME_GENERALE))


## Sifflet à la main : début à l'appui, fin au relâchement.
func sifflet_appui() -> void:
	if not actif or not envoyer_signal.is_valid():
		return
	if int(envoyer_signal.call(Protocole.ACTION_DEBUT, PackedFloat64Array())) >= 0:
		_sifflet_tenu = true
	queue_redraw()


func sifflet_relache() -> void:
	if not _sifflet_tenu:
		return
	_sifflet_tenu = false
	if envoyer_signal.is_valid():
		envoyer_signal.call(Protocole.ACTION_FIN, PackedFloat64Array())
	queue_redraw()


func luminosite_plus() -> void:
	regler_luminosite(1)


func luminosite_moins() -> void:
	regler_luminosite(-1)


## Motif envoyé au serveur (exercice en cours seulement) ; vrai s'il est parti.
func _sonner(motif: Array) -> bool:
	if not actif or not envoyer_signal.is_valid():
		return false
	if int(envoyer_signal.call(Protocole.ACTION_MOTIF, PackedFloat64Array(motif))) < 0:
		return false
	var duree := 0.0
	for d: float in motif:
		duree += d
	_fin_son = _t() + duree
	queue_redraw()
	return true


func _process(delta: float) -> void:
	verifier_minuteur(_t())
	super(delta)


func _exit_tree() -> void:
	sifflet_relache()                       # fenêtre fermée : le sifflet tenu cesse
	super()


# --- Dessin --------------------------------------------------------------------------------------------------------

## Couleur des symboles imprimés sur la membrane (rétroéclairés la nuit).
func _encre() -> Color:
	match eclairage:
		NUIT:
			return lum(Color("c88a30"))
		CREPUSCULE:
			return lum(Color("e0b060"))
	return Color("1a1c1e")


func _membrane() -> Color:
	return Color("c9ccc8") if eclairage == JOUR else Color("2c2f32")


func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), Color("1e2023"), 8.0)
	var plaque := Rect2(Vector2(8.0, 8.0), taille - Vector2(16.0, 16.0))
	boitier(plaque, Color("b9bcb8") if eclairage == JOUR else Color("24272a"), 5.0, Color(0, 0, 0, 0.3))
	var encre := _encre()
	var membrane := _membrane()
	var options := {"couleur": membrane, "eclairee": false, "texte": encre}
	# Règle 34 : quatre présélections et déclenchement.
	_titre(Vector2(18.0, 22.0), "34")
	for i in ORDRE_34.size():
		var code := ORDRE_34[i]
		var r := Rect2(18.0 + i * 50.0, 28.0, 44.0, 44.0)
		touche(r, "", choisir_34.bind(code), options)
		_symbole_navire(r, code)
		_motif(Vector2(r.get_center().x, r.end.y - 7.0), str(SIGNAUX_34[code][1]), encre)
		voyant(Vector2(r.end.x - 6.0, r.position.y + 6.0), 2.6, Color("38d058"), _pre34 == code)
	var declenche := Rect2(218.0, 28.0, 44.0, 44.0)
	touche(declenche, "", declencher_34, options)
	_cornet(declenche.get_center() + Vector2(0.0, -4.0), 11.0, encre)
	texte_milieu(Vector2(declenche.get_center().x, declenche.end.y - 8.0), "34", 8.0, encre, 0, police_facade())
	# Règle 35 : cinq présélections, automatique, intervalle.
	_titre(Vector2(18.0, 92.0), "35")
	for i in ORDRE_35.size():
		var code := ORDRE_35[i]
		var r := Rect2(18.0 + i * 50.0, 98.0, 44.0, 44.0)
		touche(r, "", choisir_35.bind(code), options)
		_symbole_navire(r, code)
		_motif(Vector2(r.get_center().x, r.end.y - 7.0), str(SIGNAUX_35[code][1]), encre)
		voyant(Vector2(r.end.x - 6.0, r.position.y + 6.0), 2.6, Color("38d058"), _pre35 == code)
	var auto := Rect2(18.0, 150.0, 94.0, 36.0)
	touche(auto, "AUTO\nON / OFF", basculer_automatique, options.merged({"taille": 8.5}))
	voyant(Vector2(auto.end.x - 7.0, auto.position.y + 7.0), 3.0, Color("f0a020"), _auto35)
	touche(Rect2(118.0, 150.0, 34.0, 36.0), "@moins", intervalle_moins, options)
	touche(Rect2(156.0, 150.0, 34.0, 36.0), "@plus", intervalle_plus, options)
	texte_milieu(Vector2(229.0, 192.0), "s", 7.0, encre, 0, police_facade())
	# Ligne du bas : SOS, alarme générale, sifflet à la main, variateur.
	var sos_r := Rect2(18.0, 206.0, 52.0, 52.0)
	touche(sos_r, "SOS", sos, options.merged({"taille": 13.0, "couleur": Color("b8302a") if eclairage == JOUR
			else Color("4a1410"), "texte": Color("f4f4f0") if eclairage == JOUR else encre}))
	var alarme_r := Rect2(76.0, 206.0, 52.0, 52.0)
	touche(alarme_r, "", alarme_generale, options)
	_cloche_alarme(alarme_r.get_center() + Vector2(0.0, -5.0), 10.0, encre)
	_motif(Vector2(alarme_r.get_center().x, alarme_r.end.y - 8.0), ".......-", encre, 3.2)
	var sifflet_r := Rect2(134.0, 206.0, 64.0, 52.0)
	touche(sifflet_r, "", sifflet_appui, options.merged({"relache": sifflet_relache}))
	_cornet(sifflet_r.get_center(), 15.0, encre)
	voyant(Vector2(sifflet_r.end.x - 7.0, sifflet_r.position.y + 7.0), 3.0, Color("f0a020"), sonne())
	touche(Rect2(206.0, 206.0, 56.0, 22.0), "DIM", changer_eclairage, options.merged({"taille": 9.0}))
	touche(Rect2(206.0, 234.0, 26.0, 24.0), "@bas", luminosite_moins, options)
	touche(Rect2(236.0, 234.0, 26.0, 24.0), "@haut", luminosite_plus, options)


func dessiner_ecran(zone: Rect2) -> void:
	var p := zone.grow(-4.0)
	segments(Vector2(p.end.x - 2.0, p.position.y + 1.0), "%3d" % intervalle(), p.size.y - 2.0, couleur("fort"), true,
			couleur("grille"))


## Numéro de règle imprimé en tête d'une rangée.
func _titre(ou: Vector2, numero: String) -> void:
	texte(ou, "RULE " + numero, 7.5, _encre() if eclairage != JOUR else Color("2a2c2e"), -1, police_facade())


## Motif imprimé (« . » point : son bref ; « - » trait : son prolongé), centré en `centre`.
func _motif(centre: Vector2, forme: String, c: Color, unite := 4.0) -> void:
	var largeurs := []
	var total := 0.0
	for s in forme:
		var l := unite * (2.6 if s == "-" else 1.0)
		largeurs.append(l)
		total += l + unite * 0.7
	total -= unite * 0.7
	var x := centre.x - total * 0.5
	for i in forme.length():
		var l: float = largeurs[i]
		if forme[i] == "-":
			draw_rect(Rect2(x, centre.y - unite * 0.4, l, unite * 0.8), c)
		else:
			draw_circle(Vector2(x + l * 0.5, centre.y), unite * 0.45, c)
		x += l + unite * 0.7


## Symbole d'une touche de présélection : navire vu de dessus (étrave en haut) et indication de la situation.
func _symbole_navire(r: Rect2, code: String) -> void:
	var c := _encre()
	var centre := r.get_center() + Vector2(0.0, -5.0)
	if code == "mouillage":
		_ancre(centre, 9.0, c)
		return
	var l := 11.0
	var coque := PackedVector2Array([centre + Vector2(0.0, -l), centre + Vector2(l * 0.32, -l * 0.45),
			centre + Vector2(l * 0.32, l * 0.7), centre + Vector2(-l * 0.32, l * 0.7),
			centre + Vector2(-l * 0.32, -l * 0.45)])
	var epaisseur := 1.4
	match code:
		"tribord":
			draw_polyline(_ferme(coque), c, epaisseur, true)
			draw_arc(centre + Vector2(l * 0.9, -l * 0.1), l * 0.55, PI * 1.05, PI * 1.6, 8, c, epaisseur, true)
			symbole(centre + Vector2(l * 1.05, -l * 0.62), 3.0, "droite", c)
		"babord":
			draw_polyline(_ferme(coque), c, epaisseur, true)
			draw_arc(centre + Vector2(-l * 0.9, -l * 0.1), l * 0.55, -PI * 0.6, -PI * 0.05, 8, c, epaisseur, true)
			symbole(centre + Vector2(-l * 1.05, -l * 0.62), 3.0, "gauche", c)
		"arriere":
			draw_polyline(_ferme(coque), c, epaisseur, true)
			draw_line(centre + Vector2(l * 0.8, -l * 0.5), centre + Vector2(l * 0.8, l * 0.6), c, epaisseur, true)
			symbole(centre + Vector2(l * 0.8, l * 0.75), 3.0, "bas", c)
		"doute":
			draw_polyline(_ferme(coque), c, epaisseur, true)
			draw_line(centre + Vector2(l * 0.85, -l * 0.8), centre + Vector2(l * 0.85, l * 0.1), c, 2.0, true)
			draw_circle(centre + Vector2(l * 0.85, l * 0.5), 1.3, c)
		"erre":
			draw_colored_polygon(coque, c)
			draw_line(centre + Vector2(l * 0.85, l * 0.5), centre + Vector2(l * 0.85, -l * 0.6), c, epaisseur, true)
			symbole(centre + Vector2(l * 0.85, -l * 0.8), 3.0, "haut", c)
		"sans_erre":
			draw_colored_polygon(coque, c)
		"restreint":
			draw_polyline(_ferme(coque), c, epaisseur, true)
			# Boule, losange, boule (marque de la capacité de manœuvre restreinte).
			var x := centre.x + l * 0.85
			draw_circle(Vector2(x, centre.y - l * 0.7), 1.8, c)
			draw_colored_polygon(PackedVector2Array([Vector2(x, centre.y - l * 0.4), Vector2(x + 2.0, centre.y - l * 0.1),
					Vector2(x, centre.y + l * 0.2), Vector2(x - 2.0, centre.y - l * 0.1)]), c)
			draw_circle(Vector2(x, centre.y + l * 0.5), 1.8, c)
		"remorque":
			draw_polyline(_ferme(coque), c, epaisseur, true)
			draw_line(centre + Vector2(0.0, -l), centre + Vector2(0.0, -l * 1.35), c, epaisseur, true)
			draw_colored_polygon(PackedVector2Array([centre + Vector2(l * 0.45, -l * 1.35),
					centre + Vector2(l * 0.2, -l * 1.7), centre + Vector2(-l * 0.2, -l * 1.7),
					centre + Vector2(-l * 0.45, -l * 1.35)]), c)


static func _ferme(points: PackedVector2Array) -> PackedVector2Array:
	var resultat := points.duplicate()
	resultat.append(points[0])
	return resultat


func _ancre(centre: Vector2, r: float, c: Color) -> void:
	draw_circle(centre + Vector2(0.0, -r), r * 0.18, c)
	draw_line(centre + Vector2(0.0, -r * 0.8), centre + Vector2(0.0, r * 0.9), c, 1.6, true)
	draw_line(centre + Vector2(-r * 0.4, -r * 0.45), centre + Vector2(r * 0.4, -r * 0.45), c, 1.4, true)
	draw_arc(centre + Vector2(0.0, r * 0.1), r * 0.8, PI * 0.15, PI * 0.85, 12, c, 1.6, true)


## Cornet du sifflet et ondes sonores.
func _cornet(centre: Vector2, r: float, c: Color) -> void:
	draw_colored_polygon(PackedVector2Array([centre + Vector2(-r * 0.8, -r * 0.18), centre + Vector2(-r * 0.2, -r * 0.18),
			centre + Vector2(r * 0.3, -r * 0.55), centre + Vector2(r * 0.3, r * 0.55), centre + Vector2(-r * 0.2, r * 0.18),
			centre + Vector2(-r * 0.8, r * 0.18)]), c)
	for i in 2:
		var rayon := r * (0.55 + 0.25 * i)
		draw_arc(centre + Vector2(r * 0.15, 0.0), rayon, -0.6, 0.6, 8, c, 1.3, true)


## Signal général d'alarme : cloche stylisée.
func _cloche_alarme(centre: Vector2, r: float, c: Color) -> void:
	draw_colored_polygon(PackedVector2Array([centre + Vector2(-r * 0.25, -r * 0.7), centre + Vector2(r * 0.25, -r * 0.7),
			centre + Vector2(r * 0.55, r * 0.25), centre + Vector2(r * 0.8, r * 0.5), centre + Vector2(-r * 0.8, r * 0.5),
			centre + Vector2(-r * 0.55, r * 0.25)]), c)
	draw_circle(centre + Vector2(0.0, r * 0.7), r * 0.15, c)


# --- Essais --------------------------------------------------------------------------------------------------------

## Essais et captures : règle 35 c présélectionnée, automatique en marche (voyant), sans rien envoyer.
func preparer_essai() -> void:
	if not envoyer_signal.is_valid():
		envoyer_signal = func(_action: String, _motif: PackedFloat64Array) -> int: return 1
	_pre34 = "babord"
	_pre35 = "restreint"
	_auto35 = true
	_prochain_35 = _t() + intervalle()


## L'automate n'a pas de menu à écran : la présélection et le réglage de l'intervalle en tiennent lieu.
func ouvrir_menu_essai() -> void:
	_pre35 = "remorque"
	poser_reglage("intervalle", 90)
