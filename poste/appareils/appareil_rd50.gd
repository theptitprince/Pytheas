# ETDEL © 2026 — afficheur à distance à l'image du Furuno RD-50 (J11b) : vent, cap, barre, giration, vitesse, fond
#
# 0.20.0 (J11b). D'après la description publique du RD-50 (notice OME-44530-D6 : touches, écrans de données,
# affichages du chapitre 2, référentiels du vent § 2.3 et 2.13 ; résumé dans docs/recherches/
# appareils_reels_references.md § 3), redessiné, sans logo :
# - écran couleur de 8,4 pouces (4:3) dans un boîtier au format DIN ; touches PWR, DISP (écran suivant), MENU/ESC,
#   ENT, DAY/NT (jour : texte noir sur fond blanc ; nuit : l'inverse, fond noir), BRILL ▲▼ et croix ;
# - jusqu'à 5 écrans de données (DISP les fait défiler), chacun divisé en 1 à 4 zones ; chaque zone montre une
#   grandeur en mode numérique ou graphique : vent, cap (gyrocompas), angle et ordre de barre, taux de giration (ROT),
#   vitesse (loch : sur l'eau et sur le fond ; GPS : SOG), profondeur (sondeur, transducteur avant), position et heure
#   UTC (GPS) ; une grandeur dont l'instrument est hors service, muet ou éteint s'affiche en tirets ;
# - vent : trois référentiels de la notice, tous tirés des mesures de l'anémomètre (rien de la vérité) : vrai (repère
#   nord, « T » : direction d'où vient le vent vrai), théorique (angle relatif à l'étrave du vent vrai, vitesse comme si
#   le navire était stoppé), relatif (apparent : angle et vitesse relatifs au navire en marche) ; relatif et théorique
#   en 360° ou en 180° (bâbord / tribord indiqués) ; moyenne du vent réglable (moyenne vectorielle glissante calculée par
#   l'afficheur, comme l'appareil réel) ; unité du vent kn ou m/s ;
# - plusieurs exemplaires réglés chacun sur ses écrans : réglages d'affichage gardés par fenêtre (cabine).
# Non simulé (n'apparaît pas) : guirlande de RD-50 et télécommande, arbre et moteur, température de l'eau, distance du
# trajet, point de passage, graphes temporels, mode simulation de l'appareil, menus d'installation.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "rd50"
const NOEUD := 1852.0 / 3600.0
## Grandeurs des zones (ordre du choix au menu) et libellés d'écran.
const GRANDEURS: Array[String] = ["vent", "cap", "barre", "rot", "vitesse", "profondeur", "position", "heure"]
const LIBELLES := {"vent": "WIND", "cap": "HEADING", "barre": "RUDDER", "rot": "ROT", "vitesse": "SPEED",
		"profondeur": "DEPTH", "position": "POSITION", "heure": "UTC"}
## Grandeurs sans affichage graphique (numérique seulement).
const NUMERIQUES_SEULS: Array[String] = ["position", "heure"]
const NUMERIQUE := "n"
const GRAPHIQUE := "g"
const PAGES_MAX := 5
const ZONES_MAX := 4
## Référentiels du vent (notice § 2.3) et moyennes proposées (s ; 0 : sans moyenne ; ESTIME, la notice en laisse le
## choix au menu système sans liste publiée).
const REFERENTIELS: Array[String] = ["vrai", "theorique", "relatif"]
const NOMS_REFERENTIELS := {"vrai": "TRUE", "theorique": "THEORETICAL", "relatif": "RELATIVE"}
const NOMS_COURTS := {"vrai": "TRUE", "theorique": "THEO", "relatif": "REL"}
const MOYENNES_VENT: Array[int] = [0, 5, 10, 30, 60]
const UNITES_VENT: Array[String] = ["kn", "m/s"]
## Échelles des graphiques (ESTIME, choix d'affichage) : giration ±30 °/min, vitesse 0 à 30 nœuds.
const ROT_ECHELLE := 30.0
const VITESSE_ECHELLE := 30.0
## Écrans par défaut (ESTIME, adaptés de la notice : vent, cap, barre et giration, données) ; « grandeur:mode » par
## zone, zones séparées par « , », écrans par « | ».
const ECRANS_DEFAUT := "vent:g|cap:g|barre:g,rot:g|cap:n,vitesse:n,profondeur:n,vent:n|position:n,heure:n,vitesse:n"
## Lignes du menu.
const MENU_ECRANS := 0
const MENU_ZONES := 1
const MENU_ZONE_1 := 2
const MENU_REFERENTIEL := 6
const MENU_ECHELLE := 7
const MENU_MOYENNE := 8
const MENU_UNITE := 9
const LIGNES_MENU := 10

var _menu := -1                            # ligne choisie du menu (−1 : fermé)
var _echantillons_vent: Array = []         # [t (s de simulation), référentiel → Vector2 (vitesse × direction)]


func _init() -> void:
	super()
	sous_tension = false                   # interrupteur PWR local : éteint à la création de la cabine (§ 6.5)


func taille_facade() -> Vector2:
	return Vector2(320.0, 230.0)            # ESTIME : boîtier DIN d'un écran de 8,4 pouces, touches à droite


func rect_ecran() -> Rect2:
	return Rect2(16.0, 16.0, 232.0, 174.0)  # 4:3


func reglages_defaut() -> Dictionary:
	return {"ecrans": ECRANS_DEFAUT, "page": 0, "referentiel": "relatif", "echelle_vent": 360, "moyenne_vent": 10,
			"unite_vent": "kn"}


## DAY/NT : jour texte noir sur fond blanc ; nuit l'inverse (fond noir, texte ambré atténué) ; crépuscule : fond
## sombre bleuté, texte clair.
func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("10161e"), "texte": Color("c8d2dc"), "fort": Color("eef2f6"),
					"faible": Color("6c7884"), "accent": Color("4fa3e0"), "alarme": Color("e05040"),
					"grille": Color("2a3440"), "babord": Color("e04848"), "tribord": Color("38b060")}
		NUIT:
			return {"fond": Color("000000"), "texte": Color("b07a30"), "fort": Color("c88a38"),
					"faible": Color("5a3e18"), "accent": Color("b07a30"), "alarme": Color("a02818"),
					"grille": Color("2a1c0a"), "babord": Color("a02c20"), "tribord": Color("3a7a30")}
	return {"fond": Color("f4f4f0"), "texte": Color("181818"), "fort": Color("000000"), "faible": Color("7a7a7a"),
			"accent": Color("1450a0"), "alarme": Color("c01818"), "grille": Color("c8c8c4"),
			"babord": Color("c81e1e"), "tribord": Color("12882e")}


## Fond de jour : la luminosité ne l'assombrit qu'à peine (écran rétroéclairé blanc).
func couleur(cle: String) -> Color:
	var c: Color = palette().get(cle, Color.MAGENTA)
	if eclairage == JOUR:
		return c.lerp(Color(0.55, 0.55, 0.55), 0.5 * (1.0 - float(luminosite) / NIVEAUX_LUMINOSITE)) if cle == "fond" \
				else c
	return lum(c)


# --- Écrans et zones -----------------------------------------------------------------------------------------------

## Écrans réglés : tableau d'écrans, chacun un tableau de zones [grandeur, mode].
func ecrans() -> Array:
	var resultat := []
	for texte_ecran in str(reglage("ecrans")).split("|", false):
		var zones := []
		for texte_zone in texte_ecran.split(",", false):
			var morceaux := texte_zone.split(":")
			var grandeur := morceaux[0]
			if not GRANDEURS.has(grandeur):
				continue
			var mode := morceaux[1] if morceaux.size() > 1 and morceaux[1] == GRAPHIQUE else NUMERIQUE
			if NUMERIQUES_SEULS.has(grandeur):
				mode = NUMERIQUE
			zones.append([grandeur, mode])
			if zones.size() >= ZONES_MAX:
				break
		if not zones.is_empty():
			resultat.append(zones)
		if resultat.size() >= PAGES_MAX:
			break
	if resultat.is_empty():
		resultat.append([["cap", GRAPHIQUE]])
	return resultat


func _ecrire_ecrans(liste: Array) -> void:
	var textes := PackedStringArray()
	for zones: Array in liste:
		var t := PackedStringArray()
		for zone: Array in zones:
			t.append("%s:%s" % [zone[0], zone[1]])
		textes.append(",".join(t))
	poser_reglage("ecrans", "|".join(textes))


## Écran affiché (indice dans `ecrans()`).
func page() -> int:
	return clampi(int(reglage("page")), 0, ecrans().size() - 1)


## DISP : écran suivant.
func touche_disp() -> void:
	if _menu >= 0:
		return
	poser_reglage("page", (page() + 1) % ecrans().size())


## Essais et configuration : un seul écran d'une seule grandeur (exemplaire réglé sur une grandeur).
func regler_grandeur_unique(grandeur: String, mode := GRAPHIQUE) -> void:
	_ecrire_ecrans([[[grandeur, mode]]])
	poser_reglage("page", 0)


# --- Vent ----------------------------------------------------------------------------------------------------------

## Vent mesuré dans le référentiel `ref` (Vector2 : x = vitesse × sin(angle), y = vitesse × cos(angle) ; angle relatif
## à l'étrave, ou vrai pour « vrai ») ; Vector2(NAN, NAN) sans mesure.
func vent_mesure(ref: String) -> Vector2:
	var angle := NAN
	var vitesse := NAN
	match ref:
		"vrai":
			angle = mesure("anemometre", "vrai_direction")
			vitesse = mesure("anemometre", "vrai_vitesse")
		"theorique":
			angle = mesure("anemometre", "vrai_angle")
			vitesse = mesure("anemometre", "vrai_vitesse")
		_:
			angle = mesure("anemometre", "apparent_angle")
			vitesse = mesure("anemometre", "apparent_vitesse")
	if not (is_finite(angle) and is_finite(vitesse)):
		return Vector2(NAN, NAN)
	return Vector2(sin(angle), cos(angle)) * vitesse


func apres_etat() -> void:
	ajouter_vent(Horloge.heure)


func oublier_dates() -> void:
	_echantillons_vent.clear()


## Échantillon du vent à l'instant `t` (s de simulation), pour la moyenne.
func ajouter_vent(t: float) -> void:
	var echantillon := {}
	for ref in REFERENTIELS:
		echantillon[ref] = vent_mesure(ref)
	_echantillons_vent.append([t, echantillon])
	while not _echantillons_vent.is_empty() and t - float(_echantillons_vent[0][0]) > float(MOYENNES_VENT[-1]):
		_echantillons_vent.pop_front()


## Vent affiché dans le référentiel réglé (ou `referentiel` s'il est donné), moyenne vectorielle sur la durée réglée :
## [angle (rad, [0, 2π[), vitesse (m/s)] ; [NAN, NAN] sans mesure.
func vent_affiche(referentiel := "") -> Array:
	var ref := str(reglage("referentiel")) if referentiel.is_empty() else referentiel
	var duree := float(int(reglage("moyenne_vent")))
	var instant := Horloge.heure
	var somme := Vector2.ZERO
	var n := 0
	for i in range(_echantillons_vent.size() - 1, -1, -1):
		var e: Array = _echantillons_vent[i]
		if n > 0 and instant - float(e[0]) > duree:
			break
		var v: Vector2 = (e[1] as Dictionary).get(ref, Vector2(NAN, NAN))
		if not is_finite(v.x):
			if n == 0:
				return [NAN, NAN]           # dernière mesure absente : plus de vent affiché
			break
		somme += v
		n += 1
	if n == 0:
		var v := vent_mesure(ref)
		if not is_finite(v.x):
			return [NAN, NAN]
		somme = v
		n = 1
	var moyenne := somme / n
	return [fposmod(atan2(moyenne.x, moyenne.y), TAU), moyenne.length()]


## Vitesse du vent dans l'unité réglée.
func vitesse_vent_unite(v: float) -> float:
	return v if str(reglage("unite_vent")) == "m/s" else v / NOEUD


# --- Autres grandeurs ----------------------------------------------------------------------------------------------

## Angle de barre réel moyen des safrans (rad, > 0 tribord) ; NAN sans mesure (RSA).
func barre_reelle() -> float:
	if etat == null:
		return NAN
	var barre: Variant = etat.mesures.get("barre")
	if typeof(barre) != TYPE_DICTIONARY:
		return NAN
	var barres: Variant = (barre as Dictionary).get("barres")
	if typeof(barres) != TYPE_ARRAY and typeof(barres) != TYPE_PACKED_FLOAT64_ARRAY:
		return NAN
	var somme := 0.0
	var n := 0
	for b: Variant in barres:
		if (typeof(b) == TYPE_FLOAT or typeof(b) == TYPE_INT) and is_finite(float(b)):
			somme += float(b)
			n += 1
	return somme / n if n > 0 else NAN


## Ordre de barre publié (état des commandes : ordre de la barre ou du pilote) ; NAN sans état.
func ordre_barre() -> float:
	return NAN if etat == null else etat.barre_ordonnee


static func texte_cote(angle: float, decimales := 1) -> String:
	if not is_finite(angle):
		return "- - -"
	var deg := rad_to_deg(angle)
	var format := "%%s %%.%df" % decimales
	if absf(deg) < 0.05:
		return format % [" ", 0.0]
	return format % ["S" if deg > 0.0 else "P", absf(deg)]


static func texte_cap(angle: float) -> String:
	return "- - -" if not is_finite(angle) else "%05.1f" % fposmod(rad_to_deg(angle), 360.0)


static func texte_vitesse(v: float) -> String:
	return "- - -" if not is_finite(v) else "%.1f" % (v / NOEUD)


static func texte_position(lat: float, lon: float) -> PackedStringArray:
	if not (is_finite(lat) and is_finite(lon)):
		return PackedStringArray(["- - -", "- - -"])
	var la := absf(lat)
	var lo := absf(lon)
	return PackedStringArray(["%02d°%06.3f'%s" % [int(la), (la - int(la)) * 60.0, "N" if lat >= 0.0 else "S"],
			"%03d°%06.3f'%s" % [int(lo), (lo - int(lo)) * 60.0, "E" if lon >= 0.0 else "W"]])


# --- Menu ----------------------------------------------------------------------------------------------------------

func touche_menu() -> void:
	_menu = 0 if _menu < 0 else -1
	queue_redraw()


func menu_ouvert() -> bool:
	return _menu >= 0


func touche_haut() -> void:
	if _menu >= 0:
		_menu = _ligne_suivante(-1)
	else:
		regler_luminosite(1)
	queue_redraw()


func touche_bas() -> void:
	if _menu >= 0:
		_menu = _ligne_suivante(1)
	else:
		regler_luminosite(-1)
	queue_redraw()


## Ligne suivante du menu dans le sens `sens`, en sautant les zones absentes de l'écran affiché.
func _ligne_suivante(sens: int) -> int:
	var ligne := _menu
	for i in LIGNES_MENU:
		ligne = posmod(ligne + sens, LIGNES_MENU)
		if _ligne_visible(ligne):
			return ligne
	return _menu


func _ligne_visible(ligne: int) -> bool:
	if ligne >= MENU_ZONE_1 and ligne < MENU_ZONE_1 + ZONES_MAX:
		return ligne - MENU_ZONE_1 < (ecrans()[page()] as Array).size()
	return true


func touche_gauche() -> void:
	changer_ligne(-1)


func touche_droite() -> void:
	changer_ligne(1)


func touche_ent() -> void:
	if _menu >= 0:
		changer_ligne(1)


func choisir_ligne(ligne: int) -> void:
	_menu = ligne
	queue_redraw()


## Valeur de la ligne `_menu` du menu changée dans le sens `sens`.
func changer_ligne(sens: int) -> void:
	if _menu < 0:
		return
	var liste := ecrans()
	var p := page()
	match _menu:
		MENU_ECRANS:
			var n := clampi(liste.size() + sens, 1, PAGES_MAX)
			while liste.size() < n:
				liste.append([["cap", NUMERIQUE]])
			liste.resize(n)
			_ecrire_ecrans(liste)
			poser_reglage("page", mini(p, n - 1))
		MENU_ZONES:
			var zones: Array = liste[p]
			var n := clampi(zones.size() + sens, 1, ZONES_MAX)
			while zones.size() < n:
				zones.append(["vitesse", NUMERIQUE])
			zones.resize(n)
			_ecrire_ecrans(liste)
		MENU_REFERENTIEL:
			_cycler("referentiel", REFERENTIELS, sens)
		MENU_ECHELLE:
			poser_reglage("echelle_vent", 180 if int(reglage("echelle_vent")) == 360 else 360)
		MENU_MOYENNE:
			_cycler("moyenne_vent", MOYENNES_VENT, sens)
		MENU_UNITE:
			_cycler("unite_vent", UNITES_VENT, sens)
		_:
			var z := _menu - MENU_ZONE_1
			var zones: Array = liste[p]
			if z < zones.size():
				var choix := _choix_zones()
				var i := choix.find("%s:%s" % [zones[z][0], zones[z][1]])
				var suivant: String = choix[posmod(i + sens, choix.size())]
				zones[z] = suivant.split(":")
				_ecrire_ecrans(liste)
	queue_redraw()


## Choix d'une zone : chaque grandeur en graphique et en numérique (numérique seul pour position et heure).
static func _choix_zones() -> Array:
	var choix := []
	for g in GRANDEURS:
		if not NUMERIQUES_SEULS.has(g):
			choix.append("%s:%s" % [g, GRAPHIQUE])
		choix.append("%s:%s" % [g, NUMERIQUE])
	return choix


func _cycler(cle: String, valeurs: Array, sens: int) -> void:
	var i := valeurs.find(reglage(cle))
	poser_reglage(cle, valeurs[posmod(i + sens, valeurs.size())])


func _valeur_ligne(ligne: int) -> String:
	var liste := ecrans()
	match ligne:
		MENU_ECRANS:
			return str(liste.size())
		MENU_ZONES:
			return str((liste[page()] as Array).size())
		MENU_REFERENTIEL:
			return NOMS_REFERENTIELS[str(reglage("referentiel"))]
		MENU_ECHELLE:
			return "%d°" % int(reglage("echelle_vent"))
		MENU_MOYENNE:
			return "OFF" if int(reglage("moyenne_vent")) == 0 else "%d s" % int(reglage("moyenne_vent"))
		MENU_UNITE:
			return str(reglage("unite_vent"))
	var z := ligne - MENU_ZONE_1
	var zone: Array = (liste[page()] as Array)[z]
	return "%s %s" % [LIBELLES[zone[0]], "GRAPH" if zone[1] == GRAPHIQUE else "DIGIT"]


func _nom_ligne(ligne: int) -> String:
	match ligne:
		MENU_ECRANS:
			return "DATA SCREENS"
		MENU_ZONES:
			return "SCREEN %d DIVISION" % (page() + 1)
		MENU_REFERENTIEL:
			return "WIND REFERENCE"
		MENU_ECHELLE:
			return "WIND SCALE"
		MENU_MOYENNE:
			return "WIND AVERAGE"
		MENU_UNITE:
			return "WIND UNIT"
	return "ZONE %d" % (ligne - MENU_ZONE_1 + 1)


# --- Dessin --------------------------------------------------------------------------------------------------------

func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), Color("2a2d30"), 10.0)
	draw_rect(rect_ecran().grow(6.0), Color("111315"))
	var gris := {"couleur": Color("3c4045")}
	var x := 262.0
	var l := 46.0
	touche(Rect2(x, 16.0, l, 22.0), "PWR", basculer_marche,
			{"couleur": Color("463838"), "voyant": Color("40c060") if en_marche() else Color("203020")})
	touche(Rect2(x, 44.0, l, 22.0), "DISP", touche_disp, gris)
	touche(Rect2(x, 72.0, l, 22.0), "MENU\nESC", touche_menu, gris.merged({"taille": 7.0}))
	touche(Rect2(x, 100.0, l, 22.0), "ENT", touche_ent, gris)
	touche(Rect2(x, 128.0, l, 22.0), "DAY/NT", changer_eclairage, gris.merged({"taille": 7.5}))
	texte_milieu(Vector2(x + l * 0.5, 160.0), "BRILL", 7.0, Color("b8bcc0"), 0, police_facade())
	# Croix : ▲▼ (luminosité hors menu, lignes du menu), ◀▶ (valeur au menu).
	var c := Vector2(x + l * 0.5, 190.0)
	touche(Rect2(c.x - 9.0, c.y - 25.0, 18.0, 15.0), "@haut", touche_haut, gris)
	touche(Rect2(c.x - 9.0, c.y + 10.0, 18.0, 15.0), "@bas", touche_bas, gris)
	touche(Rect2(c.x - 26.0, c.y - 8.0, 15.0, 16.0), "@gauche", touche_gauche, gris)
	touche(Rect2(c.x + 11.0, c.y - 8.0, 15.0, 16.0), "@droite", touche_droite, gris)
	draw_circle(c, 5.0, Color("232629"))


func dessiner_ecran(zone: Rect2) -> void:
	var p := zone.grow(-4.0)
	if menu_ouvert():
		_dessiner_menu(p)
		return
	var liste := ecrans()
	var zones: Array = liste[page()]
	# Bandeau : numéro de l'écran et mini-plan de la boucle des écrans.
	var bandeau := Rect2(p.position, Vector2(p.size.x, 12.0))
	texte(bandeau.position + Vector2(1.0, 9.0), "DATA %d" % (page() + 1), 7.5, couleur("faible"))
	for i in liste.size():
		var r := Rect2(p.end.x - (liste.size() - i) * 9.0, bandeau.position.y + 2.0, 7.0, 7.0)
		draw_rect(r, couleur("fort") if i == page() else couleur("grille"), i == page())
	var corps := Rect2(p.position.x, p.position.y + 14.0, p.size.x, p.size.y - 14.0)
	var cases := _cases(corps, zones.size())
	for i in zones.size():
		var z: Array = zones[i]
		if i > 0:
			draw_rect(cases[i].grow(1.0), couleur("grille"), false, 1.0)
		if zones.size() > 1:
			draw_rect(cases[i], couleur("grille"), false, 1.0)
		_dessiner_zone(cases[i].grow(-2.0), str(z[0]), str(z[1]))


## Cases d'un écran divisé en `n` zones (2 : côte à côte ; 3 : une grande en haut, deux en bas ; 4 : quatre).
static func _cases(r: Rect2, n: int) -> Array[Rect2]:
	var cases: Array[Rect2] = []
	var demi := r.size * 0.5
	match n:
		1:
			cases.append(r)
		2:
			cases.append(Rect2(r.position, Vector2(demi.x, r.size.y)))
			cases.append(Rect2(r.position + Vector2(demi.x, 0.0), Vector2(demi.x, r.size.y)))
		3:
			cases.append(Rect2(r.position, Vector2(r.size.x, demi.y)))
			cases.append(Rect2(r.position + Vector2(0.0, demi.y), demi))
			cases.append(Rect2(r.position + demi, demi))
		_:
			for i in 4:
				@warning_ignore("integer_division")
				cases.append(Rect2(r.position + Vector2((i % 2) * demi.x, (i / 2) * demi.y), demi))
	return cases


func _dessiner_menu(p: Rect2) -> void:
	texte(p.position + Vector2(2.0, 11.0), "MENU", 10.0, couleur("fort"))
	draw_line(p.position + Vector2(0.0, 15.0), p.position + Vector2(p.size.x, 15.0), couleur("grille"), 1.0)
	var y := p.position.y + 20.0
	var h := 14.5
	for ligne in LIGNES_MENU:
		if not _ligne_visible(ligne):
			continue
		var r := Rect2(p.position.x, y, p.size.x, h - 1.5)
		var choisie := ligne == _menu
		if choisie:
			draw_rect(r, couleur("accent"))
		var c := couleur("fond") if choisie else couleur("texte")
		texte(Vector2(r.position.x + 3.0, r.end.y - 3.5), _nom_ligne(ligne), 8.0, c)
		texte(Vector2(r.end.x - 3.0, r.end.y - 3.5), _valeur_ligne(ligne), 8.0, c, 1)
		cible(r, choisir_ligne.bind(ligne))
		y += h


func _dessiner_zone(r: Rect2, grandeur: String, mode: String) -> void:
	var titre_taille := clampf(r.size.y * 0.08, 6.0, 10.0)
	texte(r.position + Vector2(2.0, titre_taille + 1.0), LIBELLES[grandeur], titre_taille, couleur("faible"))
	var corps := Rect2(r.position.x, r.position.y + titre_taille + 3.0, r.size.x, r.size.y - titre_taille - 3.0)
	match grandeur:
		"vent":
			_zone_vent(corps, mode)
		"cap":
			_zone_cap(corps, mode)
		"barre":
			_zone_barre(corps, mode)
		"rot":
			_zone_rot(corps, mode)
		"vitesse":
			_zone_vitesse(corps, mode)
		"profondeur":
			_zone_profondeur(corps, mode)
		"position":
			var lignes := texte_position(mesure("gps", "lat"), mesure("gps", "lon"))
			_valeur(Rect2(corps.position, Vector2(corps.size.x, corps.size.y * 0.5)), lignes[0], "")
			_valeur(Rect2(corps.position + Vector2(0.0, corps.size.y * 0.5), Vector2(corps.size.x, corps.size.y * 0.5)),
					lignes[1], "")
		"heure":
			var utc := mesure("gps", "utc")
			var t := "- - -"
			if is_finite(utc):
				var d := Time.get_datetime_dict_from_unix_time(int(floorf(utc)))
				t = "%02d:%02d:%02d" % [d["hour"], d["minute"], d["second"]]
			_valeur(corps, t, "UTC")


## Valeur numérique centrée dans `r` : grand chiffre, unité en petit à droite (taille ajustée à la place).
func _valeur(r: Rect2, valeur: String, unite: String, c := Color(0, 0, 0, 0)) -> void:
	var couleur_valeur := couleur("fort") if c.a == 0.0 else c
	var taille := clampf(r.size.y * 0.55, 7.0, 48.0)
	var largeur := largeur_texte(valeur, taille) + (largeur_texte(unite, taille * 0.4) + 3.0 if not unite.is_empty() else 0.0)
	if largeur > r.size.x * 0.94:
		taille *= r.size.x * 0.94 / largeur
		largeur = r.size.x * 0.94
	var x := r.get_center().x - largeur * 0.5
	var y := r.get_center().y + taille * 0.35
	texte(Vector2(x, y), valeur, taille, couleur_valeur)
	if not unite.is_empty():
		texte(Vector2(x + largeur_texte(valeur, taille) + 3.0, y), unite, taille * 0.4, couleur("texte"))


## Cadran rond : anneau, graduations tous les 10° (longues tous les 30°).
func _cadran(centre: Vector2, rayon: float, rotation := 0.0, chiffres := false) -> void:
	draw_arc(centre, rayon, 0.0, TAU, 64, couleur("texte"), 1.0, true)
	for i in 36:
		var a := deg_to_rad(i * 10.0) - rotation
		var dir := Vector2(sin(a), -cos(a))
		var l := rayon * (0.12 if i % 3 == 0 else 0.06)
		draw_line(centre + dir * rayon, centre + dir * (rayon - l), couleur("texte"), 1.0, true)
		if chiffres and i % 3 == 0 and rayon > 18.0:
			var etiquette: String = "N" if i == 0 else ("E" if i == 9 else ("S" if i == 18 else ("W" if i == 27 else
					str(i))))
			texte_milieu(centre + dir * (rayon - l - 5.0), etiquette, clampf(rayon * 0.14, 5.0, 9.0), couleur("texte"))


func _zone_vent(r: Rect2, mode: String) -> void:
	var vent := vent_affiche()
	var ref := str(reglage("referentiel"))
	var unite := str(reglage("unite_vent"))
	var angle: float = vent[0]
	var vitesse: float = vent[1]
	var demi := int(reglage("echelle_vent")) == 180 and ref != "vrai"
	var texte_angle := "- - -"
	var cote := ""
	if is_finite(angle):
		if ref == "vrai":
			texte_angle = "%03d°T" % roundi(fposmod(rad_to_deg(angle), 360.0))
		elif demi:
			var deg := wrapf(rad_to_deg(angle), -180.0, 180.0)
			texte_angle = "%03d°" % roundi(absf(deg))
			cote = "STBD" if deg > 0.0 else ("PORT" if deg < 0.0 else "")
		else:
			texte_angle = "%03d°" % roundi(fposmod(rad_to_deg(angle), 360.0))
	var texte_vitesse_vent := "- - -" if not is_finite(vitesse) else "%.1f" % vitesse_vent_unite(vitesse)
	var etiquette: String = NOMS_COURTS[ref] + ("" if int(reglage("moyenne_vent")) == 0 else " AVG")
	if mode == GRAPHIQUE:
		var rayon := minf(r.size.x * 0.27, r.size.y * 0.45)
		var centre := Vector2(r.position.x + rayon + 6.0, r.get_center().y)
		if r.size.x < r.size.y * 1.3:
			centre = Vector2(r.get_center().x, r.position.y + rayon + 2.0)
			rayon = minf(r.size.x * 0.42, r.size.y * 0.34)
		_cadran(centre, rayon, 0.0, ref == "vrai")
		if ref != "vrai":
			# Navire vu de dessus, étrave en haut ; secteurs bâbord rouge et tribord vert près de l'étrave.
			draw_arc(centre, rayon * 0.9, -PI / 2.0 - deg_to_rad(60.0), -PI / 2.0, 16, couleur("babord"), 3.0)
			draw_arc(centre, rayon * 0.9, -PI / 2.0, -PI / 2.0 + deg_to_rad(60.0), 16, couleur("tribord"), 3.0)
			var l := rayon * 0.5
			draw_colored_polygon(PackedVector2Array([centre + Vector2(0, -l * 0.6), centre + Vector2(l * 0.16, -l * 0.25),
					centre + Vector2(l * 0.16, l * 0.5), centre + Vector2(-l * 0.16, l * 0.5),
					centre + Vector2(-l * 0.16, -l * 0.25)]), couleur("faible"))
		if is_finite(angle):
			var dir := Vector2(sin(angle), -cos(angle))
			var pointe := centre + dir * rayon * 0.35
			var queue := centre + dir * rayon * 0.98
			draw_line(queue, pointe, couleur("accent"), maxf(rayon * 0.05, 1.5), true)
			var cote_fleche := Vector2(-dir.y, dir.x)
			draw_colored_polygon(PackedVector2Array([pointe, pointe + dir * rayon * 0.16 + cote_fleche * rayon * 0.08,
					pointe + dir * rayon * 0.16 - cote_fleche * rayon * 0.08]), couleur("accent"))
		var zone_texte := Rect2(centre.x + rayon + 6.0, r.position.y, r.end.x - centre.x - rayon - 6.0, r.size.y)
		if centre.x == r.get_center().x:
			zone_texte = Rect2(r.position.x, centre.y + rayon + 2.0, r.size.x, r.end.y - centre.y - rayon - 2.0)
		texte(zone_texte.position + Vector2(2.0, 9.0), etiquette, 7.0, couleur("faible"))
		_valeur(Rect2(zone_texte.position + Vector2(0.0, 10.0), Vector2(zone_texte.size.x, (zone_texte.size.y - 10.0) * 0.5)),
				texte_angle, cote)
		_valeur(Rect2(zone_texte.position + Vector2(0.0, 10.0 + (zone_texte.size.y - 10.0) * 0.5),
				Vector2(zone_texte.size.x, (zone_texte.size.y - 10.0) * 0.5)), texte_vitesse_vent, unite)
	else:
		texte(Vector2(r.end.x - 2.0, r.position.y - 2.0), etiquette, 7.0, couleur("faible"), 1)
		_valeur(Rect2(r.position, Vector2(r.size.x * 0.55, r.size.y)), texte_angle, cote)
		_valeur(Rect2(r.position + Vector2(r.size.x * 0.55, 0.0), Vector2(r.size.x * 0.45, r.size.y)),
				texte_vitesse_vent, unite)


func _zone_cap(r: Rect2, mode: String) -> void:
	var cap := mesure("gyro", "cap")
	if mode == GRAPHIQUE:
		var rayon := minf(r.size.x * 0.46, r.size.y * 0.46)
		var centre := r.get_center()
		if is_finite(cap):
			_cadran(centre, rayon, cap, true)
		else:
			draw_arc(centre, rayon, 0.0, TAU, 64, couleur("grille"), 1.0, true)
		# Ligne de foi.
		draw_colored_polygon(PackedVector2Array([centre + Vector2(0.0, -rayon + 1.0),
				centre + Vector2(-rayon * 0.06, -rayon - rayon * 0.1), centre + Vector2(rayon * 0.06, -rayon - rayon * 0.1)]),
				couleur("alarme"))
		_valeur(Rect2(centre - Vector2(rayon * 0.62, rayon * 0.3), Vector2(rayon * 1.24, rayon * 0.6)), texte_cap(cap),
				"°")
	else:
		_valeur(r, texte_cap(cap), "°")


## Arc gradué de ±`echelle` (degrés de l'affichage) sur ±`ouverture` degrés du cadran, aiguille à `valeur` et repère à
## `repere` (NAN : sans) ; `pas_fin` > 0 : petites graduations à ce pas. Ouverture de plus de 90° : cadran rond centré
## dans `r` (indicateurs de barre et de giration, appareil_indicateurs.gd).
func _arc_bord(r: Rect2, valeur: float, repere: float, echelle: float, pas: float, ouverture := 60.0,
		pas_fin := 0.0) -> void:
	var rond := ouverture > 90.0
	var rayon := minf(r.size.x, r.size.y) * 0.46 if rond else minf(r.size.x * 0.46, r.size.y * 0.85)
	var centre := r.get_center() if rond else Vector2(r.get_center().x, r.position.y + rayon + 4.0)
	var demi := deg_to_rad(ouverture)
	var debut := -PI / 2.0 - demi
	var fin := -PI / 2.0 + demi
	var points := 48 if rond else 24
	draw_arc(centre, rayon, debut, -PI / 2.0, points, couleur("babord"), 3.0, true)
	draw_arc(centre, rayon, -PI / 2.0, fin, points, couleur("tribord"), 3.0, true)
	if pas_fin > 0.0:
		var m := int(roundf(echelle / pas_fin))
		for i in range(-m, m + 1):
			var dir := Vector2.from_angle(-PI / 2.0 + demi * i / m)
			draw_line(centre + dir * rayon, centre + dir * rayon * 0.95, couleur("texte"), 1.0, true)
	var n := int(roundf(echelle / pas))
	for i in range(-n, n + 1):
		var a := -PI / 2.0 + demi * i / n
		var dir := Vector2.from_angle(a)
		draw_line(centre + dir * rayon, centre + dir * rayon * (0.86 if i % 2 == 0 else 0.92), couleur("texte"), 1.0, true)
		if i % 2 == 0 and rayon > 40.0:
			texte_milieu(centre + dir * rayon * 0.74, str(absi(roundi(pas * i))),
					rayon * 0.15 if rond else clampf(rayon * 0.09, 5.0, 9.0), couleur("texte"))
	if is_finite(repere):
		var a := -PI / 2.0 + demi * clampf(repere / echelle, -1.05, 1.05)
		var dir := Vector2.from_angle(a)
		var cote := Vector2(-dir.y, dir.x)
		var p0 := centre + dir * rayon * 1.02
		draw_colored_polygon(PackedVector2Array([p0, p0 + dir * rayon * 0.12 + cote * rayon * 0.06,
				p0 + dir * rayon * 0.12 - cote * rayon * 0.06]), couleur("accent"))
	if is_finite(valeur):
		var a := -PI / 2.0 + demi * clampf(valeur / echelle, -1.05, 1.05)
		draw_line(centre, centre + Vector2.from_angle(a) * rayon * 0.95, couleur("fort"), maxf(rayon * 0.035, 1.5), true)
	draw_circle(centre, maxf(rayon * 0.05, 2.0), couleur("fort"))


func _zone_barre(r: Rect2, mode: String) -> void:
	var reelle := barre_reelle()
	var ordre := ordre_barre()
	if mode == GRAPHIQUE:
		var echelle := 45.0 if description == null or description.barre_max <= 0.0 \
				else ceilf(rad_to_deg(description.barre_max) / 5.0) * 5.0
		_arc_bord(Rect2(r.position, Vector2(r.size.x, r.size.y * 0.66)), rad_to_deg(reelle), rad_to_deg(ordre),
				echelle, 5.0 if echelle <= 40.0 else 10.0 if echelle > 45.0 else 7.5)
		var bas := Rect2(r.position + Vector2(0.0, r.size.y * 0.68), Vector2(r.size.x, r.size.y * 0.32))
		_valeur(Rect2(bas.position, Vector2(bas.size.x * 0.55, bas.size.y)), texte_cote(reelle), "°")
		texte(Vector2(bas.end.x - 2.0, bas.position.y + 7.0), "ORDER", 6.5, couleur("faible"), 1)
		_valeur(Rect2(bas.position + Vector2(bas.size.x * 0.55, 6.0), Vector2(bas.size.x * 0.45, bas.size.y - 6.0)),
				texte_cote(ordre), "°", couleur("accent"))
	else:
		_valeur(Rect2(r.position, Vector2(r.size.x, r.size.y * 0.62)), texte_cote(reelle), "°")
		texte(Vector2(r.position.x + 2.0, r.position.y + r.size.y * 0.72), "ORDER", 6.5, couleur("faible"))
		_valeur(Rect2(r.position + Vector2(0.0, r.size.y * 0.62), Vector2(r.size.x, r.size.y * 0.38)),
				texte_cote(ordre), "°", couleur("accent"))


func _zone_rot(r: Rect2, mode: String) -> void:
	var rot := mesure("gyro", "rot")
	var par_minute := rad_to_deg(rot) * 60.0 if is_finite(rot) else NAN
	var t := "- - -" if not is_finite(rot) else texte_cote(rot * 60.0, 1)
	if mode == GRAPHIQUE:
		_arc_bord(Rect2(r.position, Vector2(r.size.x, r.size.y * 0.72)), par_minute, NAN, ROT_ECHELLE, 5.0)
		_valeur(Rect2(r.position + Vector2(0.0, r.size.y * 0.72), Vector2(r.size.x, r.size.y * 0.28)), t, "°/min")
	else:
		_valeur(r, t, "°/min")


func _zone_vitesse(r: Rect2, mode: String) -> void:
	var stw := mesure("loch", "u_eau")
	var sog := mesure("gps", "sog")
	if not is_finite(sog):
		sog = mesure("loch", "u_fond")
	if mode == GRAPHIQUE:
		# Barre horizontale 0–30 nœuds : vitesse sur l'eau (pleine) et sur le fond (repère).
		var barre := Rect2(r.position.x + 6.0, r.position.y + r.size.y * 0.15, r.size.x - 12.0, r.size.y * 0.2)
		draw_rect(barre, couleur("grille"), false, 1.0)
		if is_finite(stw):
			draw_rect(Rect2(barre.position, Vector2(barre.size.x * clampf(stw / NOEUD / VITESSE_ECHELLE, 0.0, 1.0),
					barre.size.y)), couleur("accent"))
		if is_finite(sog):
			var x := barre.position.x + barre.size.x * clampf(sog / NOEUD / VITESSE_ECHELLE, 0.0, 1.0)
			draw_line(Vector2(x, barre.position.y - 3.0), Vector2(x, barre.end.y + 3.0), couleur("fort"), 2.0)
		for i in 7:
			var x := barre.position.x + barre.size.x * i / 6.0
			draw_line(Vector2(x, barre.end.y), Vector2(x, barre.end.y + 3.0), couleur("texte"), 1.0)
			if r.size.x > 90.0:
				texte_milieu(Vector2(x, barre.end.y + 8.0), str(i * 5), 6.0, couleur("texte"))
		var bas := Rect2(r.position.x, r.position.y + r.size.y * 0.5, r.size.x, r.size.y * 0.5)
		texte(bas.position + Vector2(2.0, 7.0), "STW", 6.5, couleur("faible"))
		texte(bas.position + Vector2(bas.size.x * 0.5 + 2.0, 7.0), "SOG", 6.5, couleur("faible"))
		_valeur(Rect2(bas.position, Vector2(bas.size.x * 0.5, bas.size.y)), texte_vitesse(stw), "kn")
		_valeur(Rect2(bas.position + Vector2(bas.size.x * 0.5, 0.0), Vector2(bas.size.x * 0.5, bas.size.y)),
				texte_vitesse(sog), "kn")
	else:
		texte(r.position + Vector2(2.0, r.size.y * 0.3), "STW", 6.5, couleur("faible"))
		texte(r.position + Vector2(2.0, r.size.y * 0.8), "SOG", 6.5, couleur("faible"))
		_valeur(Rect2(r.position, Vector2(r.size.x, r.size.y * 0.5)), texte_vitesse(stw), "kn")
		_valeur(Rect2(r.position + Vector2(0.0, r.size.y * 0.5), Vector2(r.size.x, r.size.y * 0.5)), texte_vitesse(sog),
				"kn")


func _zone_profondeur(r: Rect2, mode: String) -> void:
	var fond := profondeur("avant")
	var t := "- - -" if not is_finite(fond) else "%.1f" % fond
	if mode == GRAPHIQUE:
		# Colonne d'eau : surface en haut, fond à sa profondeur sur une échelle de 0 à 50 m (ESTIME, choix d'affichage).
		var colonne := Rect2(r.position.x + 6.0, r.position.y + 2.0, r.size.x * 0.25, r.size.y - 4.0)
		draw_rect(colonne, couleur("grille"), false, 1.0)
		if is_finite(fond):
			var y := colonne.position.y + colonne.size.y * clampf(fond / 50.0, 0.0, 1.0)
			draw_rect(Rect2(colonne.position.x, y, colonne.size.x, colonne.end.y - y), couleur("faible"))
			draw_line(Vector2(colonne.position.x, y), Vector2(colonne.end.x, y), couleur("fort"), 2.0)
		_valeur(Rect2(colonne.end.x + 4.0, r.position.y, r.end.x - colonne.end.x - 4.0, r.size.y), t, "m")
	else:
		_valeur(r, t, "m")
