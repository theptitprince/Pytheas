# ETDEL © 2026 — pupitre vu du haut : incrustation des leviers du transmetteur, de la barre et des propulseurs
#
# Choix d'ETDEL (cahier § 11.2, repris dès le poste 2D pour les navires à plusieurs leviers) : pupitre « vu du haut »
# à la manière d'un jeu de simulation navale, assumé comme une aide d'interface sans prétention de réalisme ;
# désactivé par défaut, montré ou masqué par une touche (Tab par défaut, table des touches) ; l'état est gardé dans
# fichier_reglages (ConfigFile de user://). Il s'adapte au navire décrit par le serveur :
#   - un levier de transmetteur par ligne d'arbres commandée (un pour le KVLCC2 ; bâbord à gauche et tribord à
#     droite du bi-hélice), crans aux positions du transmetteur (communes aux lignes, Stop en bas, nom au milieu) ;
#     poignée au régime voulu, triangle blanc au régime réel ;
#   - l'indicateur de barre : cadran de ±barre_max, triangle bleu à la barre voulue, aiguille à la barre réelle
#     (indicateur seulement) ;
#   - un levier par propulseur latéral : crans de 10 %, bâbord à gauche, tribord à droite (> 0 : l'étrave poussée
#     vers tribord) ; poignée à l'ordre voulu, triangle blanc au réel.
# Valeurs voulue et réelle sous chaque organe. Souris : un clic sur un cran d'un levier lui donne ce cran (sur le nom
# d'une position du transmetteur : à toutes les lignes) ; molette et bouton droit passent à la carte. Les ordres
# passent par les commandes du poste (mêmes envois, mêmes valeurs voulues que le panneau de droite) : le pupitre
# ne fait que les montrer et les donner, il ne calcule rien (§ 3).
# Dessin à la main à une taille de référence (taille_reference) ; placé en bas au centre de la carte, au-dessus de
# l'échelle graphique et des mentions de source, réduit par `scale` quand la carte est trop étroite (panneaux
# ouverts). Redessiné seulement quand une valeur montrée change.
class_name Pupitre
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Commandes := preload("res://poste/commandes.gd")

const MARGE := 12.0                    # px, bord intérieur
const HAUT_TITRE := 20.0               # px, rangée du titre
const HAUT_SECTION := 18.0             # px, titres des organes
const HAUT_NOMS := 14.0                # px, noms des lignes d'arbres au-dessus de leur levier
const COURSE := 150.0                  # px, course d'un levier de transmetteur
const LARGEUR_LEVIER := 64.0           # px, colonne d'un levier de transmetteur
const LARGEUR_LIBELLES := 154.0        # px, colonne des positions du transmetteur
const LARGEUR_CADRAN := 210.0          # px, indicateur de barre
const LARGEUR_PROPULSEUR := 236.0      # px, levier d'un propulseur
const HAUT_VALEURS := 36.0             # px, valeurs voulue et réelle sous un organe
const ECART := 20.0                    # px entre deux organes
const ECART_BAS := 52.0                # px du bas de la carte : au-dessus de l'échelle et des mentions de source
const DEBATTEMENT_AIGUILLE := 70.0     # degrés de l'aiguille de part et d'autre du zéro à ±barre_max
const CRANS_PROPULSEUR := 21           # de −100 % à +100 %, tous les 10 %

## Fichier des réglages (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := "user://pupitre.cfg"

## Commandes du poste : valeurs voulues et envoi des ordres (posées par le poste).
var commandes: Commandes = null
## Touche qui montre et masque le pupitre (rappel du titre, posé par le poste).
var touche := "Tab"
var affiche := false

var _description: Protocole.DescriptionNavire = null
var _etat: Protocole.EtatNavire = null
var _lignes := 1
var _cibles: Array[Dictionary] = []    # zones cliquables : {"rect": Rect2, "action": Callable}
var _dessine := []                     # valeurs du dernier dessin
var _erreur_signalee := false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var carte := get_parent() as Control
	if carte != null:
		carte.resized.connect(placer)
	charger_reglages()
	placer()


func _process(_delta: float) -> void:
	if not visible:
		return
	var valeurs := _valeurs()
	if valeurs != _dessine:
		_dessine = valeurs
		queue_redraw()


# --- Interface du poste --------------------------------------------------------------------------------

## Montre ou masque le pupitre (touche) ; gardé dans les réglages.
func basculer() -> void:
	affiche = not affiche
	visible = affiche
	placer()
	_enregistrer()


## Navire joué : leviers et cadran à ses positions et bornes.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_description = description
	_lignes = commandes.nombre_lignes() if commandes != null else 1
	_dessine = []
	placer()
	queue_redraw()


## État publié du navire joué (null : plus d'état) : valeurs réelles.
func afficher_etat(etat: Protocole.EtatNavire) -> void:
	_etat = etat


## Relit le réglage (montré ou masqué) ; un fichier absent ou une valeur invalide laisse le défaut (masqué).
func charger_reglages() -> void:
	affiche = false
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) == OK and fichier.has_section_key("pupitre", "affiche"):
		var valeur: Variant = fichier.get_value("pupitre", "affiche")
		if typeof(valeur) == TYPE_BOOL:
			affiche = valeur
	visible = affiche


## Taille de référence du pupitre (px), selon le navire.
func taille_reference() -> Vector2:
	var largeur := MARGE + _largeur_transmetteurs() + ECART + LARGEUR_CADRAN + MARGE
	if not _propulseurs().is_empty():
		largeur += ECART + LARGEUR_PROPULSEUR
	return Vector2(largeur, MARGE + HAUT_TITRE + HAUT_SECTION + HAUT_NOMS + COURSE + 22.0 + HAUT_VALEURS + MARGE)


## En bas au centre de la carte, réduit si elle est trop étroite ou trop basse.
func placer() -> void:
	var carte := get_parent() as Control
	if carte == null:
		return
	var reference := taille_reference()
	size = reference
	var facteur := minf(1.0, minf((carte.size.x - 24.0) / reference.x, (carte.size.y * 0.5) / reference.y))
	facteur = maxf(facteur, 0.3)
	scale = Vector2(facteur, facteur)
	position = Vector2(roundf((carte.size.x - reference.x * facteur) * 0.5),
			roundf(carte.size.y - ECART_BAS - reference.y * facteur))


## Rectangle occupé sur la carte (coordonnées de la carte), vide s'il est masqué.
func rectangle_sur_la_carte() -> Rect2:
	if not visible:
		return Rect2()
	return Rect2(position, size * scale)


# --- Souris -----------------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT:
		return   # molette, bouton droit : à la carte
	accept_event()
	if not bouton.pressed or commandes == null or not commandes.actif():
		return
	for cible in _cibles:
		if (cible["rect"] as Rect2).has_point(bouton.position):
			(cible["action"] as Callable).call()
			_dessine = []
			return


# --- Dessin ---------------------------------------------------------------------------------------------

func _draw() -> void:
	_cibles.clear()
	var taille := taille_reference()
	draw_rect(Rect2(Vector2.ZERO, taille), Color(Habillage.FOND_ETIQUETTE, 0.9))
	draw_rect(Rect2(Vector2.ZERO, taille), Habillage.BORDURE, false, 1.0)
	var police := get_theme_default_font()
	_texte(police, Vector2(MARGE, MARGE + 13.0), "PUPITRE", 13, Habillage.ACCENT)
	if not touche.is_empty():
		var rappel := "%s  masquer" % touche
		var largeur := police.get_string_size(rappel, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x
		_texte(police, Vector2(taille.x - MARGE - largeur, MARGE + 13.0), rappel, Habillage.TAILLE_LEGENDE,
				Habillage.TEXTE_ATTENUE)
	if _description == null:
		_texte(police, Vector2(MARGE, MARGE + HAUT_TITRE + 30.0), "Hors session", Habillage.TAILLE_TEXTE,
				Habillage.TEXTE_ATTENUE)
		return
	var x := MARGE
	var haut := MARGE + HAUT_TITRE
	_dessiner_transmetteurs(police, x, haut)
	x += _largeur_transmetteurs() + ECART
	_dessiner_barre(police, x, haut)
	x += LARGEUR_CADRAN + ECART
	var propulseurs := _propulseurs()
	for i in propulseurs.size():
		var hauteur := (COURSE + 22.0 + HAUT_VALEURS + HAUT_SECTION + HAUT_NOMS) / propulseurs.size()
		_dessiner_propulseur(police, i, propulseurs[i], x, haut + i * hauteur, hauteur)


## Leviers du transmetteur : colonnes des lignes (la première à gauche des positions, les autres à droite).
func _dessiner_transmetteurs(police: Font, x: float, haut: float) -> void:
	var positions := _description.transmetteur
	_texte(police, Vector2(x, haut + 12.0), "TRANSMETTEUR" if _lignes == 1 else "TRANSMETTEURS",
			Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)
	var y_haut := haut + HAUT_SECTION + HAUT_NOMS + 11.0
	var x_libelles := x + (LARGEUR_LEVIER if _lignes > 1 else 0.0)
	var actif := _actif()
	var voulus := PackedFloat64Array()
	for ligne in _lignes:
		voulus.append(commandes.regime_voulu(ligne) if actif else NAN)
	# Positions, au milieu : un clic donne la position à toutes les lignes.
	for k in positions.size():
		var y := _y_cran(k, positions.size(), y_haut)
		var toutes := actif
		for ligne in _lignes:
			toutes = toutes and absf(voulus[ligne] - positions[k].regime) <= Commandes.TOLERANCE_REGIME
		var libelle := positions[k].libelle
		var couleur := Habillage.TEXTE_FORT if toutes else Habillage.TEXTE
		var largeur := police.get_string_size(libelle, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x
		var x_texte := x_libelles + (LARGEUR_LIBELLES - largeur) * 0.5 if _lignes > 1 else x_libelles + 4.0
		_texte(police, Vector2(x_texte, y + 4.0), libelle, Habillage.TAILLE_LEGENDE, couleur)
		var pas := COURSE / maxf(positions.size() - 1, 1)
		_cible(Rect2(x_libelles, y - pas * 0.5, LARGEUR_LIBELLES, pas), _regler_toutes.bind(positions[k].regime))
	var reels := _etat.regimes if _etat != null else PackedFloat64Array()
	for ligne in _lignes:
		var x_levier := x if ligne == 0 and _lignes > 1 else x_libelles + LARGEUR_LIBELLES + (ligne - 1) * LARGEUR_LEVIER
		if _lignes == 1:
			x_levier = x_libelles + LARGEUR_LIBELLES
		var reel := reels[ligne] if ligne < reels.size() else NAN
		_dessiner_levier(police, ligne, Rect2(x_levier, y_haut, LARGEUR_LEVIER, COURSE), voulus[ligne], reel)


## Un levier de transmetteur : glissière, crans, poignée (voulu), triangle (réel), nom et valeurs.
func _dessiner_levier(police: Font, ligne: int, cadre: Rect2, voulu: float, reel: float) -> void:
	var positions := _description.transmetteur
	var milieu := cadre.position.x + cadre.size.x * 0.5
	var y_haut := cadre.position.y
	if _lignes > 1:
		var nom := _description.helices[ligne].nom
		var etiquette := Commandes.nom_ligne(nom)
		var largeur := police.get_string_size(etiquette, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x
		var couleur := Habillage.BABORD if nom == "babord" else (Habillage.TRIBORD if nom == "tribord" else Habillage.TEXTE)
		_texte(police, Vector2(milieu - largeur * 0.5, y_haut - 13.0), etiquette, Habillage.TAILLE_LEGENDE, couleur)
	draw_rect(Rect2(milieu - 4.0, y_haut - 6.0, 8.0, COURSE + 12.0), Habillage.FOND)
	draw_rect(Rect2(milieu - 4.0, y_haut - 6.0, 8.0, COURSE + 12.0), Habillage.BORDURE, false, 1.0)
	var pas := COURSE / maxf(positions.size() - 1, 1)
	for k in positions.size():
		var y := _y_cran(k, positions.size(), y_haut)
		var sur := absf(voulu - positions[k].regime) <= Commandes.TOLERANCE_REGIME
		draw_line(Vector2(milieu - 15.0, y), Vector2(milieu + 15.0, y), Habillage.ACCENT if sur else Habillage.TEXTE_ATTENUE,
				2.0 if sur else 1.0)
		_cible(Rect2(cadre.position.x, y - pas * 0.5, cadre.size.x, pas), _regler_ligne.bind(ligne, positions[k].regime))
	if not is_nan(reel):
		var y_reel := _y_regime(reel, y_haut)
		var pointe := Vector2(milieu - 18.0, y_reel)
		draw_colored_polygon(PackedVector2Array([pointe, pointe + Vector2(-9.0, -6.0), pointe + Vector2(-9.0, 6.0)]),
				Habillage.NAVIRE)
	if not is_nan(voulu):
		var y_voulu := _y_regime(voulu, y_haut)
		var poignee := Rect2(milieu - 21.0, y_voulu - 7.0, 42.0, 14.0)
		draw_rect(poignee, Color("1d4566"))
		draw_rect(poignee, Habillage.ACCENT, false, 2.0)
		draw_line(Vector2(milieu - 12.0, y_voulu), Vector2(milieu + 12.0, y_voulu), Habillage.TEXTE_FORT, 1.0)
	var y_valeurs := y_haut + COURSE + 26.0
	_valeurs_centrees(police, milieu, y_valeurs, Unites.nombre(Unites.tours_par_minute(voulu), 1),
			"réel " + Unites.nombre(Unites.tours_par_minute(reel), 1))


## Indicateur de barre : cadran de ±barre_max (bâbord à gauche, rouge ; tribord à droite, vert).
func _dessiner_barre(police: Font, x: float, haut: float) -> void:
	_texte(police, Vector2(x, haut + 12.0), "BARRE", Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)
	var barre_max := maxf(rad_to_deg(_description.barre_max), 1.0)
	var centre := Vector2(x + LARGEUR_CADRAN * 0.5, haut + HAUT_SECTION + HAUT_NOMS + COURSE - 4.0)
	var rayon := 92.0
	var debattement := deg_to_rad(DEBATTEMENT_AIGUILLE)
	draw_arc(centre, rayon, -PI / 2.0 - debattement, -PI / 2.0, 24, Color(Habillage.BABORD, 0.7), 5.0, true)
	draw_arc(centre, rayon, -PI / 2.0, -PI / 2.0 + debattement, 24, Color(Habillage.TRIBORD, 0.7), 5.0, true)
	var graduation := 5.0
	var k := -floori(barre_max / graduation)
	while k * graduation <= barre_max + 1e-9:
		var degres := k * graduation
		var angle := _angle_barre(degres, barre_max)
		var direction := Vector2(cos(angle), sin(angle))
		var majeure := roundi(degres) % 10 == 0
		draw_line(centre + direction * (rayon - (12.0 if majeure else 7.0)), centre + direction * (rayon - 3.0),
				Habillage.TEXTE_ATTENUE, 1.0)
		if majeure:
			var texte := str(absi(roundi(degres)))
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, 10).x
			var ancre := centre + direction * (rayon - 22.0)
			_texte(police, ancre + Vector2(-largeur * 0.5, 4.0), texte, 10, Habillage.TEXTE_ATTENUE)
		k += 1
	var actif := _actif()
	var voulue := commandes.barre_voulue() if actif else NAN
	var reelle := _etat.barres[0] if _etat != null and not _etat.barres.is_empty() else NAN
	if not is_nan(reelle):
		reelle = rad_to_deg(reelle)
		var angle := _angle_barre(clampf(reelle, -barre_max, barre_max), barre_max)
		draw_line(centre, centre + Vector2(cos(angle), sin(angle)) * (rayon - 14.0), Habillage.TEXTE_FORT, 3.0, true)
	draw_circle(centre, 6.0, Habillage.TEXTE_FORT)
	if not is_nan(voulue):
		var angle := _angle_barre(clampf(voulue, -barre_max, barre_max), barre_max)
		var direction := Vector2(cos(angle), sin(angle))
		var travers := Vector2(-direction.y, direction.x)
		var pointe := centre + direction * (rayon - 4.0)
		var base := centre + direction * (rayon + 9.0)
		var triangle := PackedVector2Array([pointe, base + travers * 7.0, base - travers * 7.0])
		draw_colored_polygon(triangle, Habillage.ACCENT)
		triangle.append(triangle[0])
		draw_polyline(triangle, Habillage.TEXTE_FORT, 1.0, true)
	_valeurs_centrees(police, centre.x, centre.y + 30.0,
			Unites.texte_barre(deg_to_rad(voulue)) if not is_nan(voulue) else "--,-°",
			"réelle " + (Unites.texte_barre(deg_to_rad(reelle)) if not is_nan(reelle) else "--,-°"))


## Levier d'un propulseur latéral : glissière horizontale, crans de 10 %, poignée (voulu), triangle (réel).
func _dessiner_propulseur(police: Font, indice: int, propulseur: Protocole.Propulseur, x: float, haut: float,
		hauteur: float) -> void:
	_texte(police, Vector2(x, haut + 12.0), "PROPULSEUR " + Commandes.nom_propulseur(propulseur.nom).to_upper(),
			Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)
	var y := haut + maxf(HAUT_SECTION + HAUT_NOMS + 30.0, hauteur * 0.45)
	var gauche := x + 18.0
	var droite := x + LARGEUR_PROPULSEUR - 18.0
	draw_rect(Rect2(gauche - 6.0, y - 4.0, droite - gauche + 12.0, 8.0), Habillage.FOND)
	draw_rect(Rect2(gauche - 6.0, y - 4.0, droite - gauche + 12.0, 8.0), Habillage.BORDURE, false, 1.0)
	var actif := _actif()
	var voulu := commandes.propulseur_voulu(indice) if actif else NAN
	var pas := (droite - gauche) / (CRANS_PROPULSEUR - 1)
	for k in CRANS_PROPULSEUR:
		var fraction := (k - (CRANS_PROPULSEUR - 1) * 0.5) * Commandes.PAS_PROPULSEUR
		var xc := gauche + k * pas
		var majeur := k % 5 == 0
		var sur := absf(voulu - fraction) <= Commandes.TOLERANCE_PROPULSEUR
		var couleur := Habillage.ACCENT if sur else Habillage.TEXTE_ATTENUE
		draw_line(Vector2(xc, y - (12.0 if majeur else 8.0)), Vector2(xc, y - 5.0), couleur, 2.0 if sur else 1.0)
		_cible(Rect2(xc - pas * 0.5, y - 24.0, pas, 44.0), _regler_propulseur.bind(indice, fraction))
	_texte(police, Vector2(gauche - 14.0, y + 30.0), "Bd", Habillage.TAILLE_LEGENDE, Habillage.BABORD)
	_texte(police, Vector2(droite - 2.0, y + 30.0), "Td", Habillage.TAILLE_LEGENDE, Habillage.TRIBORD)
	_texte(police, Vector2((gauche + droite) * 0.5 - 3.0, y + 30.0), "0", Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)
	var publie := _etat.propulseur(propulseur.nom) if _etat != null else null
	var reel := publie.reel if publie != null else NAN
	if not is_nan(reel):
		var xr := _x_fraction(reel, gauche, droite)
		draw_colored_polygon(PackedVector2Array([Vector2(xr, y + 6.0), Vector2(xr - 6.0, y + 15.0),
				Vector2(xr + 6.0, y + 15.0)]), Habillage.NAVIRE)
	if not is_nan(voulu):
		var xv := _x_fraction(voulu, gauche, droite)
		var poignee := Rect2(xv - 7.0, y - 15.0, 14.0, 30.0)
		draw_rect(poignee, Color("1d4566"))
		draw_rect(poignee, Habillage.ACCENT, false, 2.0)
		draw_line(Vector2(xv, y - 9.0), Vector2(xv, y + 9.0), Habillage.TEXTE_FORT, 1.0)
	_valeurs_centrees(police, (gauche + droite) * 0.5, y + 52.0,
			Unites.texte_propulseur(voulu) if not is_nan(voulu) else "--- %",
			"réel " + (Unites.texte_propulseur(reel) if not is_nan(reel) else "--- %"))


# --- Aides -------------------------------------------------------------------------------------------------

func _actif() -> bool:
	return commandes != null and commandes.actif()


func _propulseurs() -> Array[Protocole.Propulseur]:
	if commandes == null or _description == null:
		return []
	return commandes.propulseurs_commandes()


func _largeur_transmetteurs() -> float:
	return LARGEUR_LIBELLES + _lignes * LARGEUR_LEVIER


## Ordonnée du cran `k` (0 : Stop, en bas) parmi `nombre`.
static func _y_cran(k: int, nombre: int, y_haut: float) -> float:
	if nombre <= 1:
		return y_haut + COURSE * 0.5
	return y_haut + COURSE * (1.0 - float(k) / (nombre - 1))


## Ordonnée d'un régime : entre les crans des deux positions qui l'encadrent, bornée aux crans extrêmes.
func _y_regime(regime: float, y_haut: float) -> float:
	var positions := _description.transmetteur
	var nombre := positions.size()
	if nombre == 0:
		return y_haut + COURSE
	if regime <= positions[0].regime:
		return _y_cran(0, nombre, y_haut)
	for k in range(1, nombre):
		if regime <= positions[k].regime:
			var ecart := positions[k].regime - positions[k - 1].regime
			var t := (regime - positions[k - 1].regime) / ecart if ecart > 0.0 else 1.0
			return lerpf(_y_cran(k - 1, nombre, y_haut), _y_cran(k, nombre, y_haut), t)
	return _y_cran(nombre - 1, nombre, y_haut)


## Angle de dessin (rad, repère de l'écran) d'une barre en degrés : zéro en haut, tribord à droite.
static func _angle_barre(degres: float, barre_max: float) -> float:
	return -PI / 2.0 + deg_to_rad(DEBATTEMENT_AIGUILLE) * degres / barre_max


static func _x_fraction(fraction: float, gauche: float, droite: float) -> float:
	return lerpf(gauche, droite, (clampf(fraction, -1.0, 1.0) + 1.0) * 0.5)


func _cible(rect: Rect2, action: Callable) -> void:
	_cibles.append({"rect": rect, "action": action})


func _regler_toutes(regime: float) -> void:
	commandes.regime_a(regime)


func _regler_ligne(ligne: int, regime: float) -> void:
	if _lignes > 1:
		commandes.regime_ligne_a(ligne, regime)
	else:
		commandes.regime_a(regime)


func _regler_propulseur(indice: int, fraction: float) -> void:
	commandes.propulseur_a(indice, fraction)


func _texte(police: Font, ou: Vector2, texte: String, taille: int, couleur: Color) -> void:
	draw_string(police, ou, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, couleur)


## Valeur voulue (chasse fixe, claire) puis réelle (atténuée), centrées sous un organe.
func _valeurs_centrees(police: Font, milieu: float, y: float, voulue: String, reelle: String) -> void:
	var fixe := Habillage.police_chasse_fixe()
	var largeur := fixe.get_string_size(voulue, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	draw_string(fixe, Vector2(milieu - largeur * 0.5, y), voulue, HORIZONTAL_ALIGNMENT_LEFT, -1, 14,
			Habillage.TEXTE_FORT if _actif() else Habillage.TEXTE_ATTENUE)
	largeur = police.get_string_size(reelle, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE).x
	_texte(police, Vector2(milieu - largeur * 0.5, y + 16.0), reelle, Habillage.TAILLE_LEGENDE, Habillage.TEXTE_ATTENUE)


## Valeurs montrées : le pupitre n'est redessiné que si l'une change.
func _valeurs() -> Array:
	var valeurs := [_description, _actif(), touche, size]
	if _actif():
		valeurs.append(commandes.barre_voulue())
		for ligne in _lignes:
			valeurs.append(commandes.regime_voulu(ligne))
		for i in _propulseurs().size():
			valeurs.append(commandes.propulseur_voulu(i))
	if _etat != null:
		valeurs.append(_etat.barres)
		valeurs.append(_etat.regimes)
		for propulseur in _etat.propulseurs:
			valeurs.append(propulseur.reel)
	return valeurs


func _enregistrer() -> void:
	var fichier := ConfigFile.new()
	fichier.set_value("pupitre", "affiche", affiche)
	var erreur := fichier.save(fichier_reglages)
	if erreur != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS réglage du pupitre non enregistré dans %s (erreur %d)" % [fichier_reglages, erreur])
