# ETDEL © 2026 — style des instruments de la cabine : palette nuit et dessins partagés, dans le langage d'OpenBridge
#
# J9a (0.16.0). Langage visuel repris d'OpenBridge Design System, OpenBridge Web Components v1.0.1 (17/04/2026),
# licence Apache-2.0 (Ocean Industries Concept Lab, AHO ; OpenBridge Components AS ;
# https://github.com/Ocean-Industries-Concept-Lab/openbridge-webcomponents). Seule la v1.0.1 sert de référence : les
# versions de moins de 180 jours sont sous AGPL-3.0 (docs/recherches/ressources_libres.md § 8). Rien n'est copié ni
# téléchargé : les instruments sont redessinés en `Control` Godot (draw_*), d'après les principes du design system :
# palette « nuit » à faible luminance (fonds presque noirs, aucune grande surface claire, texte gris et non blanc,
# couleurs franches réservées au sens : bâbord rouge, tribord vert, alarme rouge, avertissement orange, données mises
# en avant en bleu), « instrument field » (titre court en petit, valeur en grand, unité en petit à sa suite), cadrans
# à graduations fines sur anneau sombre, boutons à coins arrondis.
# ESTIME (méthode) : les valeurs des couleurs ci-dessous sont reconstituées d'après le thème « night » d'OpenBridge tel
# qu'on le connaît (variables de conteneur, d'élément, d'instrument et d'alerte), sans relevé dans les fichiers de la
# v1.0.1 ; à confronter à la palette publiée de la v1.0.1 si un écart gêne. Tailles de police en pixels de référence
# (côté court de l'instrument : instrument_openbridge.gd, COTE_REFERENCE), mises à l'échelle avec l'instrument.
#
# Les fonctions de dessin prennent l'instrument (`ci`, un Control) et son échelle `e` (px d'écran par px de
# référence) : la géométrie se dessine sous la transformation d'échelle posée par l'instrument ; le texte se dessine
# sans elle, à la taille de police multipliée par `e`, pour rester net à toute taille (téléphone, grand écran).
extends RefCounted

# --- Palette nuit (OpenBridge 1.0.1, Apache-2.0 ; valeurs ESTIME, voir l'en-tête) --------------------------------
const FOND := Color("0a0b0c")              # fond de l'application
const SURFACE := Color("131517")           # conteneur (fond d'un instrument)
const SECTION := Color("1a1d20")           # section d'un conteneur, champ, bouton au repos
const BORDURE := Color("2a2e33")           # séparateurs, bord d'un bouton au repos
const CADRE := Color("3a3f45")             # anneau d'un cadran (cadre d'instrument)
const GRADUATION := Color("6a737b")        # graduations
const TEXTE_FORT := Color("c3c9ce")        # valeurs
const TEXTE := Color("9aa2a9")             # texte courant, étiquettes de graduation
const TEXTE_SECONDAIRE := Color("646c73")  # titres, unités
const ACCENT := Color("3a7fbf")            # donnée mise en avant, choix en service
const ALARME := Color("c4352b")
const AVERTISSEMENT := Color("c7860f")
const BABORD := Color("c0403c")            # rouge bâbord
const TRIBORD := Color("2f9a5e")           # vert tribord
const MARCHE := Color("3a9d63")            # lampe de l'interrupteur, appareil sous tension
const AIGUILLE := Color("d9dee2")
const NOIR := Color.BLACK                  # écran éteint

# --- Tailles de police (px de référence) ---------------------------------------------------------------------------
const TAILLE_TITRE := 16.0
const TAILLE_ETIQUETTE := 14.0
const TAILLE_GRADUATION := 13.0
const TAILLE_VALEUR := 44.0
const TAILLE_BOUTON := 15.0
const RAYON_COIN := 6.0

## Sans mesure (NAN, rien reçu) : tirets à la place de la valeur.
const TIRETS := "- - -"
## Essais : un instrument qui porte cette métadonnée (un Array) y reçoit chaque texte dessiné.
const META_RELEVE := "releve_textes"


# --- Texte ---------------------------------------------------------------------------------------------------------

static func _taille_px(e: float, taille: float) -> int:
	return maxi(roundi(taille * e), 5)


## Largeur d'une chaîne (px de référence).
static func largeur(ci: Control, e: float, chaine: String, taille: float) -> float:
	var police := ci.get_theme_default_font()
	return police.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, _taille_px(e, taille)).x / e


## Taille de police (px de référence) qui fait tenir `chaine` dans `largeur_max`, au plus `taille_max`.
static func taille_ajustee(ci: Control, e: float, chaine: String, taille_max: float, largeur_max: float) -> float:
	var l := largeur(ci, e, chaine, taille_max)
	if l <= largeur_max or l <= 0.0:
		return taille_max
	return maxf(taille_max * largeur_max / l, 6.0)


## Texte sur la ligne de base `ou.y` ; `alignement` −1 à gauche de `ou.x`, 0 centré, 1 à droite.
static func texte(ci: Control, e: float, ou: Vector2, chaine: String, taille: float, couleur: Color,
		alignement := -1) -> void:
	if chaine.is_empty():
		return
	if ci.has_meta(META_RELEVE):
		(ci.get_meta(META_RELEVE) as Array).append(chaine)
	var police := ci.get_theme_default_font()
	var t := _taille_px(e, taille)
	var l := police.get_string_size(chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
	var x := ou.x * e - l * (0.5 * (alignement + 1))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	ci.draw_string(police, Vector2(roundf(x), roundf(ou.y * e)), chaine, HORIZONTAL_ALIGNMENT_LEFT, -1, t, couleur)
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2(e, e))


## Texte centré verticalement sur `centre.y` (et aligné sur `centre.x` selon `alignement`).
static func texte_milieu(ci: Control, e: float, centre: Vector2, chaine: String, taille: float, couleur: Color,
		alignement := 0) -> void:
	var police := ci.get_theme_default_font()
	var t := _taille_px(e, taille)
	var decalage := (police.get_ascent(t) - police.get_descent(t)) * 0.5 / e
	texte(ci, e, Vector2(centre.x, centre.y + decalage), chaine, taille, couleur, alignement)


# --- Mise en forme des valeurs (affichage marin, virgule décimale) -----------------------------------------------

## Nombre à `decimales` ; NAN : tirets.
static func chiffres(valeur: float, decimales: int) -> String:
	if is_nan(valeur) or is_inf(valeur):
		return TIRETS
	var unite := pow(10.0, -decimales)
	if absf(valeur) < 0.5 * unite:
		valeur = 0.0
	return (("%." + str(decimales) + "f") % valeur).replace(".", ",")


## Cap ou route (rad) sur trois chiffres au dixième : « 095,3° » ; NAN : tirets.
static func cap_dixieme(angle: float) -> String:
	if is_nan(angle) or is_inf(angle):
		return TIRETS
	var dixiemes := posmod(roundi(fposmod(rad_to_deg(angle), 360.0) * 10.0), 3600)
	return "%03d,%d°" % [floori(dixiemes / 10.0), dixiemes % 10]


## Cap (rad) au demi-degré : « 093,5° », « 094,0° » ; NAN : tirets.
static func cap_demi_degre(angle: float) -> String:
	if is_nan(angle) or is_inf(angle):
		return TIRETS
	var demis := posmod(roundi(fposmod(rad_to_deg(angle), 360.0) * 2.0), 720)
	return "%03d,%d°" % [floori(demis / 2.0), 5 * (demis % 2)]


## Direction (rad) au degré : « 250° » ; NAN : tirets.
static func cap_degre(angle: float) -> String:
	if is_nan(angle) or is_inf(angle):
		return TIRETS
	return "%03d°" % posmod(roundi(fposmod(rad_to_deg(angle), 360.0)), 360)


## Degrés et minutes décimales au millième de minute, hémisphère après une espace : « 03°12,345′ N »,
## « 001°51,456′ W » (`chiffres_degres` : 2 en latitude, 3 en longitude) ; NAN : tirets.
static func degres_minutes(valeur: float, chiffres_degres: int, positif: String, negatif: String) -> String:
	if is_nan(valeur) or is_inf(valeur):
		return TIRETS
	var milliemes := roundi(absf(valeur) * 60000.0)
	var degres := floori(milliemes / 60000.0)
	var reste := milliemes - degres * 60000
	var hemisphere := positif if valeur >= 0.0 or milliemes == 0 else negatif
	var format := "%0" + str(chiffres_degres) + "d°%02d,%03d′ "
	return format % [degres, floori(reste / 1000.0), reste % 1000] + hemisphere


static func latitude(lat: float) -> String:
	return degres_minutes(lat, 2, "N", "S")


static func longitude(lon: float) -> String:
	return degres_minutes(lon, 3, "E", "W")


## Bord d'une valeur signée (> 0 : tribord) telle qu'affichée à `decimales` : « Td », « Bd », ou "" si elle s'affiche
## nulle ou sans objet.
static func bord(valeur: float, decimales: int) -> String:
	if is_nan(valeur) or absf(valeur) < 0.5 * pow(10.0, -decimales):
		return ""
	return "Td" if valeur > 0.0 else "Bd"


## Couleur d'une valeur signée : rouge bâbord, vert tribord, texte fort si nulle ou sans objet.
static func couleur_bord(valeur: float, decimales: int) -> Color:
	match bord(valeur, decimales):
		"Td":
			return TRIBORD
		"Bd":
			return BABORD
	return TEXTE_FORT


# --- Formes ----------------------------------------------------------------------------------------------------------

## Rectangle à coins arrondis, rempli et bordé (sous la transformation d'échelle).
static func boite(ci: Control, rect: Rect2, fond: Color, bord_couleur: Color, epaisseur := 1.0,
		rayon := RAYON_COIN) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = fond
	style.border_color = bord_couleur
	style.set_border_width_all(maxi(roundi(epaisseur), 0))
	style.set_corner_radius_all(roundi(rayon))
	style.anti_aliasing = true
	ci.draw_style_box(style, rect)


## Arc (angles de l'écran, rad, sens des aiguilles d'une montre de `debut` à `fin`).
static func arc(ci: Control, centre: Vector2, rayon: float, debut: float, fin: float, couleur: Color,
		epaisseur: float) -> void:
	var points := maxi(ceili(absf(fin - debut) / deg_to_rad(3.0)), 2) + 1
	ci.draw_arc(centre, rayon, debut, fin, points, couleur, epaisseur, true)


## Triangle plein (pointe, base de largeur `l` à `h` derrière la pointe dans la direction `direction`).
static func fleche_triangle(ci: Control, pointe: Vector2, direction: Vector2, l: float, h: float,
		couleur: Color) -> void:
	var d := direction.normalized()
	var travers := Vector2(-d.y, d.x)
	var base := pointe - d * h
	ci.draw_colored_polygon(PackedVector2Array([pointe, base + travers * l * 0.5, base - travers * l * 0.5]), couleur)


## Flèche pleine de `depart` vers `arrivee` (corps de largeur `l`, tête plus large), à la façon d'OpenBridge.
static func fleche(ci: Control, depart: Vector2, arrivee: Vector2, l: float, couleur: Color) -> void:
	var v := arrivee - depart
	var longueur := v.length()
	if longueur < 1.0:
		return
	var d := v / longueur
	var t := Vector2(-d.y, d.x)
	var tete := minf(l * 1.6, longueur * 0.6)
	var cou := arrivee - d * tete
	ci.draw_colored_polygon(PackedVector2Array([
		depart + t * l * 0.32, cou + t * l * 0.32, cou + t * l, arrivee,
		cou - t * l, cou - t * l * 0.32, depart - t * l * 0.32]), couleur)


# --- Instrument field ------------------------------------------------------------------------------------------------

## Champ d'instrument (« instrument field ») : titre court en petit en haut à gauche, puis une ou plusieurs valeurs
## en grand, chacune suivie de son unité en petit. `valeurs` : [[valeur, unité, couleur], …] ; la taille de la valeur
## s'ajuste à la place (au plus `taille_max`).
static func champ(ci: Control, e: float, rect: Rect2, titre: String, valeurs: Array,
		taille_max := TAILLE_VALEUR, fond := SECTION) -> void:
	boite(ci, rect, fond, fond, 0.0)
	var marge := clampf(rect.size.x * 0.05, 6.0, 14.0)
	var haut_titre := 0.0
	if not titre.is_empty():
		haut_titre = TAILLE_ETIQUETTE + 8.0
		texte(ci, e, rect.position + Vector2(marge, 6.0 + TAILLE_ETIQUETTE), titre, TAILLE_ETIQUETTE,
				TEXTE_SECONDAIRE)
	var zone := Rect2(rect.position.x + marge, rect.position.y + haut_titre, rect.size.x - 2.0 * marge,
			rect.size.y - haut_titre)
	var taille := minf(taille_max, zone.size.y * 0.72)
	# Largeur totale à `taille` : valeurs, unités (0,42 de la valeur) et espaces.
	var total := 0.0
	for v: Array in valeurs:
		total += largeur(ci, e, str(v[0]), taille) + largeur(ci, e, " " + str(v[1]), taille * 0.42)
	total += (valeurs.size() - 1) * taille * 0.6
	if total > zone.size.x and total > 0.0:
		taille *= zone.size.x / total
	var x := zone.position.x
	var ligne := zone.get_center().y + taille * 0.36
	for v: Array in valeurs:
		var valeur := str(v[0])
		var couleur: Color = v[2] if v.size() > 2 else TEXTE_FORT
		texte(ci, e, Vector2(x, ligne), valeur, taille, couleur)
		x += largeur(ci, e, valeur, taille)
		if not str(v[1]).is_empty():
			texte(ci, e, Vector2(x + taille * 0.12, ligne), str(v[1]), taille * 0.42, TEXTE_SECONDAIRE)
			x += largeur(ci, e, " " + str(v[1]), taille * 0.42)
		x += taille * 0.6


# --- Boutons ---------------------------------------------------------------------------------------------------------

## Bouton lumineux : éclairé de sa couleur quand la fonction est en service, sombre sinon (filet discret de sa
## couleur) ; aucun mot d'état, le libellé ne dit que la fonction. `attente` : ordre envoyé pas encore publié, bord
## qui clignote (`clignote` : phase visible). Inactif : libellé atténué.
static func bouton_lumineux(ci: Control, e: float, rect: Rect2, libelle: String, allume: bool, couleur: Color,
		attente := false, clignote := false, actif := true, taille := TAILLE_BOUTON) -> void:
	if allume:
		boite(ci, rect.grow(3.0), Color(couleur, 0.18), Color(couleur, 0.0), 0.0, RAYON_COIN + 3.0)
		boite(ci, rect, couleur.darkened(0.3), couleur, 1.5)
	else:
		boite(ci, rect, SECTION, BORDURE, 1.0)
		ci.draw_rect(Rect2(rect.position.x + 8.0, rect.end.y - 5.0, rect.size.x - 16.0, 2.0), Color(couleur, 0.45))
	if attente and clignote:
		boite(ci, rect.grow(2.0), Color(0.0, 0.0, 0.0, 0.0), ACCENT.lightened(0.3), 3.0, RAYON_COIN + 2.0)
	var encre := TEXTE_FORT if allume else (TEXTE if actif else TEXTE_SECONDAIRE)
	var t := taille_ajustee(ci, e, libelle, taille, rect.size.x - 12.0)
	texte_milieu(ci, e, rect.get_center() - Vector2(0.0, 1.0), libelle, t, encre)


## Interrupteur marche/arrêt de l'afficheur : bouton rond au symbole de mise sous tension (CEI 60417-5009), lampe
## éclairée sous tension, sombre hors tension ; `actif` faux (instrument hors service) : terne, sans effet.
static func interrupteur(ci: Control, rect: Rect2, allume: bool, attente := false, clignote := false,
		actif := true) -> void:
	var centre := rect.get_center()
	var rayon := minf(rect.size.x, rect.size.y) * 0.5
	if allume:
		ci.draw_circle(centre, rayon + 2.0, Color(MARCHE, 0.16))
	ci.draw_circle(centre, rayon, SECTION)
	arc(ci, centre, rayon - 0.5, 0.0, TAU, BORDURE if not allume else Color(MARCHE, 0.7), 1.0)
	if attente and clignote:
		arc(ci, centre, rayon + 1.5, 0.0, TAU, ACCENT.lightened(0.3), 3.0)
	var encre := MARCHE.lightened(0.15) if allume else (TEXTE_SECONDAIRE if actif else BORDURE)
	var r := rayon * 0.42
	arc(ci, centre, r, deg_to_rad(-55.0), deg_to_rad(235.0), encre, maxf(rayon * 0.1, 2.0))
	ci.draw_line(centre + Vector2(0.0, -r * 1.25), centre + Vector2(0.0, -r * 0.15), encre, maxf(rayon * 0.1, 2.0),
			true)


# --- Cadrans ---------------------------------------------------------------------------------------------------------

## Rose de compas « cap en haut » : anneau, graduations au degré (si la place le permet), 5° et 10°, chiffres tous
## les 30° (N, E, S, W aux points cardinaux), ligne de foi fixe en haut. `cap` (rad) : NAN, rose arrêtée au nord sans
## ligne de foi éclairée.
static func rose(ci: Control, e: float, centre: Vector2, rayon: float, cap: float) -> void:
	ci.draw_circle(centre, rayon, SURFACE)
	arc(ci, centre, rayon, 0.0, TAU, CADRE, 2.0)
	var largeur_anneau := clampf(rayon * 0.2, 18.0, 46.0)
	arc(ci, centre, rayon - largeur_anneau, 0.0, TAU, BORDURE, 1.0)
	var c := 0.0 if is_nan(cap) else rad_to_deg(cap)
	var fins := rayon >= 120.0
	var taille := clampf(rayon * 0.085, 10.0, 20.0)
	for d in range(0, 360, 1 if fins else 5):
		var grand := d % 10 == 0
		var moyen := d % 5 == 0
		var angle := deg_to_rad(d - c - 90.0)
		var dir := Vector2(cos(angle), sin(angle))
		var l := largeur_anneau * (0.38 if grand else (0.26 if moyen else 0.14))
		ci.draw_line(centre + dir * (rayon - 1.0), centre + dir * (rayon - 1.0 - l),
				GRADUATION if not grand else TEXTE, 1.6 if grand else 1.0, true)
		if d % 30 == 0:
			var etiquette := {0: "N", 90: "E", 180: "S", 270: "W"}.get(d, str(int(d / 10.0))) as String
			var couleur := TEXTE_FORT if d % 90 == 0 else TEXTE
			texte_milieu(ci, e, centre + dir * (rayon - largeur_anneau - taille * 0.9), etiquette,
					taille * (1.15 if d % 90 == 0 else 1.0), couleur)
	# Ligne de foi (fixe, en haut).
	var pointe := centre + Vector2(0.0, -rayon + largeur_anneau * 0.55)
	fleche_triangle(ci, pointe, Vector2.DOWN, largeur_anneau * 0.6, largeur_anneau * 0.5,
			ACCENT if not is_nan(cap) else BORDURE)
	ci.draw_line(centre + Vector2(0.0, -rayon - 4.0), centre + Vector2(0.0, -rayon + largeur_anneau * 0.6),
			ACCENT if not is_nan(cap) else BORDURE, 2.5, true)


## Cadran relatif à l'étrave (anémomètre) : anneau gradué 0 en haut, chiffres de 30 en 30 de 0 à 180 de chaque bord,
## secteurs rouge (bâbord) et vert (tribord) le long de l'anneau intérieur.
static func cadran_relatif(ci: Control, e: float, centre: Vector2, rayon: float) -> void:
	ci.draw_circle(centre, rayon, SURFACE)
	arc(ci, centre, rayon, 0.0, TAU, CADRE, 2.0)
	var largeur_anneau := clampf(rayon * 0.2, 18.0, 46.0)
	var r_secteur := rayon - largeur_anneau * 0.45
	arc(ci, centre, r_secteur, deg_to_rad(-90.0), deg_to_rad(90.0), Color(TRIBORD, 0.55), largeur_anneau * 0.18)
	arc(ci, centre, r_secteur, deg_to_rad(90.0), deg_to_rad(270.0), Color(BABORD, 0.55), largeur_anneau * 0.18)
	var taille := clampf(rayon * 0.08, 10.0, 18.0)
	for d in range(0, 360, 5):
		var angle := deg_to_rad(d - 90.0)
		var dir := Vector2(cos(angle), sin(angle))
		var grand := d % 30 == 0
		var l := largeur_anneau * (0.32 if grand else (0.2 if d % 10 == 0 else 0.12))
		ci.draw_line(centre + dir * (rayon - 1.0), centre + dir * (rayon - 1.0 - l), TEXTE if grand else GRADUATION,
				1.6 if grand else 1.0, true)
		if grand:
			var valeur := d if d <= 180 else 360 - d
			texte_milieu(ci, e, centre + dir * (rayon - largeur_anneau - taille * 0.8), str(valeur), taille, TEXTE)


## Échelle en arc d'un cadran de `bas` à `haut` (valeurs) entre les angles d'écran `debut` et `fin` : graduations tous
## les `pas_petit`, étiquettes tous les `pas_grand` (valeur absolue), secteurs bâbord (valeurs < 0) et tribord (> 0).
static func echelle_arc(ci: Control, e: float, centre: Vector2, rayon: float, debut: float, fin: float, bas: float,
		haut: float, pas_petit: float, pas_grand: float, taille: float, secteurs := true) -> void:
	var milieu := lerpf(debut, fin, (0.0 - bas) / (haut - bas))
	if secteurs:
		var epaisseur := maxf(rayon * 0.06, 4.0)
		arc(ci, centre, rayon - epaisseur * 0.5, debut, milieu, Color(BABORD, 0.6), epaisseur)
		arc(ci, centre, rayon - epaisseur * 0.5, milieu, fin, Color(TRIBORD, 0.6), epaisseur)
	arc(ci, centre, rayon, debut, fin, CADRE, 1.5)
	var n := roundi((haut - bas) / pas_petit)
	for i in n + 1:
		var valeur := bas + i * pas_petit
		var angle := lerpf(debut, fin, (valeur - bas) / (haut - bas))
		var dir := Vector2(cos(angle), sin(angle))
		var grand := absf(fposmod(valeur + pas_grand * 0.5, pas_grand) - pas_grand * 0.5) < pas_petit * 0.25
		var l := rayon * (0.1 if grand else 0.05)
		ci.draw_line(centre + dir * rayon, centre + dir * (rayon + l), TEXTE if grand else GRADUATION,
				1.6 if grand else 1.0, true)
		if grand:
			texte_milieu(ci, e, centre + dir * (rayon + l + taille * 0.9), chiffres(absf(valeur), 0), taille, TEXTE)


## Arc du taux de giration au-dessus du navire : échelle de −`echelle` à +`echelle` °/min sur ±`ouverture` rad
## autour du haut, barre du zéro à la valeur (rouge bâbord, vert tribord) et index ; `rot` en °/min (NAN : rien).
static func arc_giration(ci: Control, e: float, centre: Vector2, rayon: float, rot: float, echelle: float,
		ouverture := deg_to_rad(55.0)) -> void:
	var haut := -PI * 0.5
	var debut := haut - ouverture
	var fin := haut + ouverture
	var epaisseur := maxf(rayon * 0.09, 6.0)
	arc(ci, centre, rayon, debut, fin, SECTION, epaisseur)
	var taille := clampf(rayon * 0.11, 10.0, 16.0)
	var pas := echelle / 6.0
	for i in 13:
		var valeur := -echelle + i * pas
		var angle := lerpf(debut, fin, float(i) / 12.0)
		var dir := Vector2(cos(angle), sin(angle))
		var grand := i % 3 == 0
		ci.draw_line(centre + dir * (rayon + epaisseur * 0.5), centre + dir * (rayon + epaisseur * 0.5
				+ (epaisseur * 0.9 if grand else epaisseur * 0.45)), TEXTE if grand else GRADUATION, 1.4, true)
		if grand:
			texte_milieu(ci, e, centre + dir * (rayon + epaisseur * 1.5 + taille * 0.8), chiffres(absf(valeur), 0),
					taille, TEXTE)
	if is_nan(rot):
		return
	var v := clampf(rot, -echelle, echelle)
	var angle_v := lerpf(haut, fin if v >= 0.0 else debut, absf(v) / echelle)
	if absf(angle_v - haut) > 0.002:
		arc(ci, centre, rayon, minf(haut, angle_v), maxf(haut, angle_v), TRIBORD if v > 0.0 else BABORD, epaisseur)
	var dir_v := Vector2(cos(angle_v), sin(angle_v))
	fleche_triangle(ci, centre + dir_v * (rayon - epaisseur * 0.5), -dir_v, epaisseur * 1.4, epaisseur * 1.1,
			AIGUILLE)


## Aiguille d'un cadran (angle de l'écran, rad), avec son moyeu.
static func aiguille(ci: Control, centre: Vector2, angle: float, longueur: float, couleur: Color,
		epaisseur := 4.0, queue := 0.12) -> void:
	var dir := Vector2(cos(angle), sin(angle))
	var travers := Vector2(-dir.y, dir.x)
	ci.draw_colored_polygon(PackedVector2Array([
		centre - dir * longueur * queue + travers * epaisseur * 0.6, centre + dir * longueur,
		centre - dir * longueur * queue - travers * epaisseur * 0.6]), couleur)
	ci.draw_circle(centre, epaisseur * 1.3, couleur)
	ci.draw_circle(centre, epaisseur * 0.5, SURFACE)


# --- Silhouettes du navire -------------------------------------------------------------------------------------------

## Navire vu de dessus, étrave vers `angle` (angle de l'écran, rad ; −π/2 : vers le haut), centré en `centre` :
## étrave en ogive, flancs droits, tableau arrière plat.
static func navire_dessus(ci: Control, centre: Vector2, longueur: float, largeur_navire: float, angle: float,
		contour: Color, remplissage: Color, epaisseur := 2.0) -> void:
	var points := contour_dessus(longueur, largeur_navire)
	var t := Transform2D(angle + PI * 0.5, centre)
	var poly := t * points
	ci.draw_colored_polygon(poly, remplissage)
	poly.append(poly[0])
	ci.draw_polyline(poly, contour, epaisseur, true)


## Contour du navire vu de dessus, étrave vers le haut (y < 0), centré sur l'origine.
static func contour_dessus(longueur: float, largeur_navire: float) -> PackedVector2Array:
	var demi_l := longueur * 0.5
	var demi_b := largeur_navire * 0.5
	var points := PackedVector2Array()
	var epaule := -demi_l + longueur * 0.32      # fin de l'ogive de l'étrave
	for i in 9:   # flanc tribord, de l'étrave à l'épaule (ogive)
		var s := float(i) / 8.0
		points.append(Vector2(demi_b * sin(s * PI * 0.5), lerpf(-demi_l, epaule, 1.0 - cos(s * PI * 0.5))))
	points.append(Vector2(demi_b, demi_l - longueur * 0.04))
	points.append(Vector2(demi_b * 0.9, demi_l))
	points.append(Vector2(-demi_b * 0.9, demi_l))
	points.append(Vector2(-demi_b, demi_l - longueur * 0.04))
	for i in range(8, 0, -1):   # flanc bâbord, de l'épaule à l'étrave
		var s := float(i) / 8.0
		points.append(Vector2(-demi_b * sin(s * PI * 0.5), lerpf(-demi_l, epaule, 1.0 - cos(s * PI * 0.5))))
	return points


## Navire de profil (étrave à droite), incliné de `angle` (rad, > 0 : sens des aiguilles d'une montre à l'écran).
static func navire_profil(ci: Control, centre: Vector2, longueur: float, angle: float, contour: Color,
		remplissage: Color) -> void:
	var l := longueur * 0.5
	var h := longueur * 0.11
	var coque := PackedVector2Array([Vector2(-l, -h * 0.55), Vector2(l * 0.86, -h * 0.55), Vector2(l, -h * 1.05),
			Vector2(l * 0.93, h * 0.2), Vector2(l * 0.8, h * 0.6), Vector2(-l * 0.9, h * 0.6),
			Vector2(-l, h * 0.05)])
	var chateau := PackedVector2Array([Vector2(-l * 0.82, -h * 0.55), Vector2(-l * 0.82, -h * 1.9),
			Vector2(-l * 0.5, -h * 1.9), Vector2(-l * 0.5, -h * 0.55)])
	var t := Transform2D(angle, centre)
	for forme: PackedVector2Array in [chateau, coque]:
		var poly := t * forme
		ci.draw_colored_polygon(poly, remplissage)
		poly.append(poly[0])
		ci.draw_polyline(poly, contour, 2.0, true)


## Navire vu de face (de l'arrière vers l'avant, tribord à droite), incliné de `angle` (rad, > 0 : sens des aiguilles
## d'une montre à l'écran, gîte sur tribord).
static func navire_face(ci: Control, centre: Vector2, largeur_navire: float, angle: float, contour: Color,
		remplissage: Color) -> void:
	var b := largeur_navire * 0.5
	var coque := PackedVector2Array([Vector2(-b, -b * 0.35), Vector2(b, -b * 0.35), Vector2(b, b * 0.2),
			Vector2(b * 0.8, b * 0.42), Vector2(-b * 0.8, b * 0.42), Vector2(-b, b * 0.2)])
	var chateau := PackedVector2Array([Vector2(-b * 0.7, -b * 0.35), Vector2(-b * 0.7, -b * 0.95),
			Vector2(b * 0.7, -b * 0.95), Vector2(b * 0.7, -b * 0.35)])
	var t := Transform2D(angle, centre)
	for forme: PackedVector2Array in [chateau, coque]:
		var poly := t * forme
		ci.draw_colored_polygon(poly, remplissage)
		poly.append(poly[0])
		ci.draw_polyline(poly, contour, 2.0, true)
