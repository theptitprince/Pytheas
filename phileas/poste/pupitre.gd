# ETDEL © 2026 — pupitre vu du haut : incrustation des leviers du transmetteur, de la barre et des propulseurs
#
# Choix d'ETDEL (cahier § 11.2, repris dès le poste 2D pour les navires à plusieurs leviers) : pupitre « vu du haut »
# à la manière d'un jeu de simulation navale, assumé comme une aide d'interface sans prétention de réalisme ;
# désactivé par défaut, montré ou masqué par une touche (Tab par défaut, table des touches) ; l'état est gardé dans
# fichier_reglages (ConfigFile de user://). Il s'adapte au navire décrit par le serveur :
#   - un levier de transmetteur par ligne d'arbres commandée (un pour le KVLCC2 ; bâbord à gauche et tribord à
#     droite du bi-hélice), crans aux positions du transmetteur (communes aux lignes, Stop en bas, nom au milieu) ;
#     poignée au levier voulu, triangle blanc au réel ; navire à pas variable (0.6.0) : levier de pas (crans au pas
#     des positions), sous chaque levier le pas voulu et réel en %, le régime et la puissance de la ligne, et une case
#     DRAPEAU cliquable (éclairée en orange quand la ligne est voulue débrayée ; libellé fixe depuis la 0.15.1) ;
#   - l'indicateur de barre : cadran de ±barre_max, triangle bleu à la barre voulue, aiguille à la barre réelle
#     (indicateur seulement) ; safrans commandés un à un (barres séparées, 0.6.0) : un cadran par safran, et sous
#     eux le bouton lumineux SYNCHRO (0.15.1, couplage des safrans, commandes.gd : éclairé quand ils sont couplés) ;
#   - le levier des propulseurs d'étrave (J6a, demande d'ETDEL : commande commune, jamais un propulseur seul) :
#     crans de 10 %, bâbord à gauche, tribord à droite (> 0 : l'étrave poussée vers tribord) ; poignée à l'ordre
#     commun voulu, triangle blanc au réel (du premier propulseur en service) ; plusieurs propulseurs (0.15.1, demande
#     d'ETDEL : choisir lesquels sont en service) : sous le levier, plan de l'avant du navire (vu du dessus, étrave à
#     droite) avec un bouton lumineux par propulseur sur l'axe, le plus avancé à droite (éclairé : en service ; sombre :
#     arrêté ; pas de mot d'état), un clic le met en service ou l'arrête ; molette sur le plan : combinaison suivante
#     ou précédente. Hors du
#     mode de la machine qui alimente les propulseurs (navires[].propulseurs_mode_requis : E-Flexer, mode manœuvre),
#     levier grisé et boutons sombres, sans effet (l'ordre commun reste réglable et enregistré, sans effet).
# Marche arrière (J4) : les crans du KVLCC2 vont d'En arrière toute (en bas) à En avant toute (en haut), Stop entre les
# deux. Leviers continus des ferries : glissière de −100 % (en bas, arrière toute) à +100 % (en haut), graduée tous les
# 10 % (échelle au milieu : AV 100, 50, Stop, 50, AR 100), un clic sur un levier lui donne le pour cent du point
# cliqué, un clic sur l'échelle le donne à toutes les lignes ; triangle blanc au réel (régime réel, ou pas réel, ramené
# au levier) ; sous l'échelle, à pas variable avec modes, la case du mode (MANŒUVRE ou COMBINÉ, cliquable : change le
# mode de toutes les lignes). Air de lancement (navire qui le publie) : manomètre de 0 à pression_max (bar), secteur
# rouge sous la pression minimale de lancement, orange jusqu'à l'alarme ; « COMPR. » quand les compresseurs tournent ;
# alarmes de la machine écrites dessous (AIR BAS, LANCEMENT REFUSÉ).
# Valeurs voulue et réelle sous chaque organe. Souris : un clic sur un cran d'un levier lui donne ce cran (sur le nom
# d'une position du transmetteur : à toutes les lignes), un clic sur la case « drapeau » d'une ligne la met en
# drapeau ou l'embraye ; la molette (0.6.0) règle l'organe sous le pointeur comme celle du panneau de commandes (levier
# d'une ligne, ou toutes sur les noms des positions ; cadran de la barre, ou d'un safran ; propulseur), ailleurs elle
# passe à la carte (zoom), comme le bouton droit. Les ordres passent par les commandes du poste
# (mêmes envois, mêmes valeurs voulues que le panneau de droite) : le pupitre ne fait que les montrer et les donner,
# il ne calcule rien (§ 3).
# Dessin à la main à une taille de référence (taille_reference) ; placé en bas au centre de la carte, au-dessus de
# l'échelle graphique et des mentions de source, réduit par `scale` quand la carte est trop étroite (panneaux
# ouverts). Redessiné seulement quand une valeur montrée change.
# Fenêtre conning (0.13.1, demande d'ETDEL : « la fenêtre conning devrait ressembler au pupitre ») : le poste place le
# pupitre dans sa console (`plein`) ; il y est toujours affiché, centré et agrandi pour la remplir, sans rappel de Tab.
# Lecture seule (0.13.2, fenêtre vue 3D : seules les fenêtres tout-en-un et conning donnent des ordres) : le pupitre
# montre les ordres en cours (publiés par le serveur) et les valeurs réelles, titre « PUPITRE — AFFICHAGE » ; clics et
# molette sur les organes sont sans effet (la molette ne passe pas non plus à la vue), curseur ordinaire.
# 0.16.0, bande d'instruments de vue_conning (`bande`, remarque d'ETDEL : bande illisible à 1 600 × 900) : pupitre plus
# bas pour être plus grand à la hauteur de la bande : sans rangée du titre, course des leviers de COURSE_BANDE px,
# police d'au moins TAILLE_MIN_BANDE px.
class_name Pupitre
extends Control

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Commandes := preload("res://poste/commandes.gd")
const Conning := preload("res://poste/conning.gd")
const Palette := preload("res://poste/conning/palette.gd")

const MARGE := 12.0                    # px, bord intérieur
const HAUT_TITRE := 20.0               # px, rangée du titre
const HAUT_SECTION := 18.0             # px, titres des organes
const HAUT_NOMS := 14.0                # px, noms des lignes d'arbres au-dessus de leur levier
const COURSE := 150.0                  # px, course d'un levier de transmetteur
const COURSE_BANDE := 120.0            # px, 0.16.0 : course d'un levier dans la bande de vue_conning
const TAILLE_MIN_BANDE := 13          # px, 0.16.0 : police au moins, dans la bande de vue_conning
const LARGEUR_LEVIER := 64.0           # px, colonne d'un levier de transmetteur
const LARGEUR_LIBELLES := 154.0        # px, colonne des positions du transmetteur
const LARGEUR_CADRAN := 210.0          # px, indicateur de barre
const RAYON_CADRAN := 92.0             # px
const LARGEUR_CADRAN_SAFRAN := 168.0   # px, indicateur d'un safran (barres séparées, un cadran par safran)
const RAYON_CADRAN_SAFRAN := 72.0      # px
const ECART_CADRANS := 8.0             # px entre deux cadrans de safran
const LARGEUR_COUPLAGE := 124.0        # px, bouton SYNCHRO (couplage des safrans, 0.15.1)
const HAUT_COUPLAGE := 30.0            # px
const ECART_COUPLAGE := 56.0           # px du centre des cadrans de safran au haut du bouton SYNCHRO
const LARGEUR_PROPULSEUR := 236.0      # px, levier d'un propulseur
const HAUT_PLAN_PROPULSEURS := 52.0    # px, plan de l'avant et boutons des propulseurs en service (0.15.1)
const Y_LEVIER_PROPULSEUR := 62.0      # px sous le haut des organes : glissière du levier des propulseurs
const HAUT_VALEURS := 36.0             # px, valeurs voulue et réelle sous un organe
const HAUT_VALEURS_PAS := 50.0         # px de plus sous un levier de pas : régime, puissance, case du drapeau
const ECART := 20.0                    # px entre deux organes
const ECART_BAS := 52.0                # px du bas de la carte : au-dessus de l'échelle et des mentions de source
const DEBATTEMENT_AIGUILLE := 70.0     # degrés de l'aiguille de part et d'autre du zéro à ±barre_max
const CRANS_PROPULSEUR := 21           # de −100 % à +100 %, tous les 10 %
const LARGEUR_MANOMETRE := 132.0       # px, manomètre d'air de lancement (J4)
const RAYON_MANOMETRE := 50.0          # px
const PASCALS_PAR_BAR := 1e5

## Fichier des réglages (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := "user://pupitre.cfg"

## Commandes du poste : valeurs voulues et envoi des ordres (posées par le poste).
var commandes: Commandes = null
## Touche qui montre et masque le pupitre (rappel du titre, posé par le poste).
var touche := "Tab"
var affiche := false
## Fenêtre conning : pupitre seul dans sa console, centré, agrandi pour la remplir, toujours affiché (Tab sans effet).
var plein := false
## J7 : couleurs (thème sombre ; le conning à onglets donne la sienne, la même depuis la 0.15.1).
var palette := Palette.new()
## J7 : titre du pupitre (« COMMANDES » dans l'onglet Conduite du conning).
var titre := "PUPITRE"
## J7 : placé et mis à l'échelle par son parent (onglet Conduite du conning) : placer() n'y touche pas.
var place_par_parent := false
## 0.16.0 : bande d'instruments de vue_conning (posé par le poste) : sans titre, leviers de COURSE_BANDE px.
var bande := false:
	set(valeur):
		bande = valeur
		_dessine = []
		queue_redraw()
## 0.13.2 : fenêtre qui affiche seulement (vue 3D) : ordres en cours montrés, aucun ordre donné (posé par le poste).
var lecture_seule := false:
	set(valeur):
		lecture_seule = valeur
		mouse_default_cursor_shape = Control.CURSOR_ARROW if valeur else Control.CURSOR_POINTING_HAND
		_dessine = []
		queue_redraw()

var _description: Protocole.DescriptionNavire = null
var _etat: Protocole.EtatNavire = null
var _lignes := 1
var _cibles: Array[Dictionary] = []    # zones cliquables : {"rect": Rect2, "action": Callable}
## Organes réglés à la molette : {"rect": Rect2, "action": Callable(sens, maj)}.
var _zones_molette: Array[Dictionary] = []
var _dessine := []                     # valeurs du dernier dessin
var _dernier_clic := Vector2.ZERO      # point du dernier clic (leviers continus : pour cent du point cliqué)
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
	if plein:
		return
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
	var largeur := MARGE + _largeur_transmetteurs() + ECART + _largeur_barres() + MARGE
	if _air() != null:
		largeur += ECART + LARGEUR_MANOMETRE
	if not _propulseurs().is_empty():
		largeur += ECART + LARGEUR_PROPULSEUR
	var hauteur := MARGE + _haut_titre() + HAUT_SECTION + HAUT_NOMS + _course() + 22.0 + HAUT_VALEURS \
			+ (HAUT_VALEURS_PAS if _pas_variable() else 0.0) + MARGE
	if not _propulseurs().is_empty() and commandes.choix_commande():
		# 0.15.1 : plan des propulseurs sous leur levier.
		hauteur = maxf(hauteur, MARGE + _haut_titre() + Y_LEVIER_PROPULSEUR + 72.0 + HAUT_PLAN_PROPULSEURS + MARGE)
	if _safrans().size() >= 2:
		# Bouton SYNCHRO sous les cadrans des safrans.
		hauteur = maxf(hauteur, MARGE + _haut_titre() + HAUT_SECTION + HAUT_NOMS + _course() - 4.0 + ECART_COUPLAGE
				+ HAUT_COUPLAGE + MARGE)
	return Vector2(largeur, hauteur)


## En bas au centre de la carte, réduit si elle est trop étroite ou trop basse.
func placer() -> void:
	var carte := get_parent() as Control
	if carte == null:
		return
	var reference := taille_reference()
	size = reference
	if place_par_parent:
		return
	if plein:
		var echelle := clampf(minf((carte.size.x - 24.0) / reference.x, (carte.size.y - 24.0) / reference.y), 0.3, 2.5)
		scale = Vector2(echelle, echelle)
		position = ((carte.size - reference * echelle) * 0.5).round()
		return
	var facteur := minf(1.0, minf((carte.size.x - 24.0) / reference.x, (carte.size.y * 0.5) / reference.y))
	facteur = maxf(facteur, 0.3)
	scale = Vector2(facteur, facteur)
	position = Vector2(roundf((carte.size.x - reference.x * facteur) * 0.5),
			roundf(carte.size.y - ECART_BAS - reference.y * facteur))


## Rectangle occupé sur la carte (coordonnées de la carte), vide s'il est masqué.
func rectangle_sur_la_carte() -> Rect2:
	if not visible or plein:
		return Rect2()
	return Rect2(position, size * scale)


# --- Souris -----------------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null and bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_molette(bouton)
		return
	if bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT:
		return   # bouton droit, glissé : à la carte
	accept_event()
	if not bouton.pressed or lecture_seule or commandes == null or not commandes.actif():
		return
	_dernier_clic = bouton.position
	for cible in _cibles:
		if (cible["rect"] as Rect2).has_point(bouton.position):
			(cible["action"] as Callable).call()
			_dessine = []
			return


## Cran de molette : sur un organe, il le règle (sens > 0 vers le haut : vers l'avant, vers tribord ; Maj : barre de
## 5°) et la carte ne zoome pas ; ailleurs, il passe à la carte.
func _molette(bouton: InputEventMouseButton) -> void:
	for zone in _zones_molette:
		if (zone["rect"] as Rect2).has_point(bouton.position):
			accept_event()
			if bouton.pressed and not lecture_seule and commandes != null and commandes.actif():
				var crans := commandes.crans_molette(bouton)
				for i in absi(crans):
					(zone["action"] as Callable).call(signi(crans), bouton.shift_pressed)
				_dessine = []
			return


# --- Dessin ---------------------------------------------------------------------------------------------

func _draw() -> void:
	_cibles.clear()
	_zones_molette.clear()
	var taille := taille_reference()
	draw_rect(Rect2(Vector2.ZERO, taille), Color(palette.fond_etiquette, 0.9))
	draw_rect(Rect2(Vector2.ZERO, taille), palette.bordure, false, 1.0)
	var police := get_theme_default_font()
	if not bande:
		_texte(police, Vector2(MARGE, MARGE + 13.0), titre + " — AFFICHAGE" if lecture_seule else titre, 13,
				palette.accent)
	if not touche.is_empty() and not plein and not place_par_parent and not bande:
		var rappel := "%s  masquer" % touche
		var largeur := police.get_string_size(rappel, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		_texte(police, Vector2(taille.x - MARGE - largeur, MARGE + 13.0), rappel, Habillage.TAILLE_LEGENDE,
				palette.texte_attenue)
	if _description == null:
		_texte(police, Vector2(MARGE, MARGE + _haut_titre() + 30.0), "Hors session", Habillage.TAILLE_TEXTE,
				palette.texte_attenue)
		return
	var x := MARGE
	var haut := MARGE + _haut_titre()
	_dessiner_transmetteurs(police, x, haut)
	x += _largeur_transmetteurs() + ECART
	var safrans := _safrans()
	if safrans.is_empty():
		_dessiner_barre(police, x, haut, -1, "BARRE", LARGEUR_CADRAN, RAYON_CADRAN)
	else:
		for i in safrans.size():
			_dessiner_barre(police, x + i * (LARGEUR_CADRAN_SAFRAN + ECART_CADRANS), haut, i,
					"SAFRAN " + _nom_bord(safrans[i].nom).to_upper(), LARGEUR_CADRAN_SAFRAN, RAYON_CADRAN_SAFRAN)
		if safrans.size() >= 2:
			_dessiner_couplage(police, x + _largeur_barres() * 0.5,
					haut + HAUT_SECTION + HAUT_NOMS + _course() - 4.0 + ECART_COUPLAGE)
	x += _largeur_barres() + ECART
	if _air() != null:
		_dessiner_manometre(police, x, haut)
		x += LARGEUR_MANOMETRE + ECART
	if not _propulseurs().is_empty():
		_dessiner_propulseur(police, x, haut, taille.y - MARGE - haut)


## Leviers du transmetteur : colonnes des lignes (la première à gauche des positions, les autres à droite).
func _dessiner_transmetteurs(police: Font, x: float, haut: float) -> void:
	if _continu():
		_dessiner_leviers_continus(police, x, haut)
		return
	var positions := _description.transmetteur
	_texte(police, Vector2(x, haut + 12.0), "TRANSMETTEUR" if _lignes == 1 else "TRANSMETTEURS",
			Habillage.TAILLE_LEGENDE, palette.texte_attenue)
	var y_haut := haut + HAUT_SECTION + HAUT_NOMS + 11.0
	var x_libelles := x + (LARGEUR_LEVIER if _lignes > 1 else 0.0)
	var actif := _actif()
	var voulus := PackedFloat64Array()
	for ligne in _lignes:
		voulus.append(commandes.levier_voulu(ligne) if actif else NAN)
	# Positions, au milieu : un clic donne la position à toutes les lignes.
	for k in positions.size():
		var y := _y_cran(k, positions.size(), y_haut)
		var valeur := _valeur_position(positions[k])
		var toutes := actif
		for ligne in _lignes:
			toutes = toutes and absf(voulus[ligne] - valeur) <= Commandes.TOLERANCE_LEVIER
		var libelle := positions[k].libelle
		var couleur := palette.texte_fort if toutes else palette.texte
		var largeur := police.get_string_size(libelle, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		var x_texte := x_libelles + (LARGEUR_LIBELLES - largeur) * 0.5 if _lignes > 1 else x_libelles + 4.0
		_texte(police, Vector2(x_texte, y + 4.0), libelle, Habillage.TAILLE_LEGENDE, couleur)
		var pas := _course() / maxf(positions.size() - 1, 1)
		_cible(Rect2(x_libelles, y - pas * 0.5, LARGEUR_LIBELLES, pas), _regler_toutes.bind(valeur))
	_zone_molette(Rect2(x_libelles, haut, LARGEUR_LIBELLES, _hauteur_organes()), _molette_levier.bind(-1))
	var reels := PackedFloat64Array()
	if _etat != null:
		reels = _etat.pas if _pas_variable() else _etat.regimes
	for ligne in _lignes:
		var x_levier := x if ligne == 0 and _lignes > 1 else x_libelles + LARGEUR_LIBELLES + (ligne - 1) * LARGEUR_LEVIER
		if _lignes == 1:
			x_levier = x_libelles + LARGEUR_LIBELLES
		var reel := reels[ligne] if ligne < reels.size() else NAN
		_dessiner_levier(police, ligne, Rect2(x_levier, y_haut, LARGEUR_LEVIER, _course()), voulus[ligne], reel)
		_zone_molette(Rect2(x_levier, haut, LARGEUR_LEVIER, _hauteur_organes()),
				_molette_levier.bind(ligne if _lignes > 1 else -1))


## Un levier de transmetteur : glissière, crans, poignée (voulu), triangle (réel), nom et valeurs ; à pas variable,
## régime, puissance et case du drapeau en plus.
func _dessiner_levier(police: Font, ligne: int, cadre: Rect2, voulu: float, reel: float) -> void:
	var positions := _description.transmetteur
	var milieu := cadre.position.x + cadre.size.x * 0.5
	var y_haut := cadre.position.y
	if _lignes > 1:
		var nom := _description.helices[ligne].nom
		var etiquette := Commandes.nom_ligne(nom)
		var largeur := police.get_string_size(etiquette, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		_texte(police, Vector2(milieu - largeur * 0.5, y_haut - 13.0), etiquette, Habillage.TAILLE_LEGENDE,
				_couleur_bord(nom))
	draw_rect(Rect2(milieu - 4.0, y_haut - 6.0, 8.0, _course() + 12.0), palette.fond)
	draw_rect(Rect2(milieu - 4.0, y_haut - 6.0, 8.0, _course() + 12.0), palette.bordure, false, 1.0)
	var pas := _course() / maxf(positions.size() - 1, 1)
	for k in positions.size():
		var y := _y_cran(k, positions.size(), y_haut)
		var valeur := _valeur_position(positions[k])
		var sur := absf(voulu - valeur) <= Commandes.TOLERANCE_LEVIER
		draw_line(Vector2(milieu - 15.0, y), Vector2(milieu + 15.0, y), palette.accent if sur else palette.texte_attenue,
				2.0 if sur else 1.0)
		_cible(Rect2(cadre.position.x, y - pas * 0.5, cadre.size.x, pas), _regler_ligne.bind(ligne, valeur))
	if not is_nan(reel):
		var y_reel := _y_levier(reel, y_haut)
		var pointe := Vector2(milieu - 18.0, y_reel)
		draw_colored_polygon(PackedVector2Array([pointe, pointe + Vector2(-9.0, -6.0), pointe + Vector2(-9.0, 6.0)]),
				palette.navire)
	if not is_nan(voulu):
		var y_voulu := _y_levier(voulu, y_haut)
		var poignee := Rect2(milieu - 21.0, y_voulu - 7.0, 42.0, 14.0)
		draw_rect(poignee, palette.poignee)
		draw_rect(poignee, palette.accent, false, 2.0)
		draw_line(Vector2(milieu - 12.0, y_voulu), Vector2(milieu + 12.0, y_voulu), palette.texte_fort, 1.0)
	var y_valeurs := y_haut + _course() + 26.0
	if not _pas_variable():
		_valeurs_centrees(police, milieu, y_valeurs, Unites.nombre(Unites.tours_par_minute(voulu), 1),
				"réel " + Unites.nombre(Unites.tours_par_minute(reel), 1))
		return
	_valeurs_centrees(police, milieu, y_valeurs, Unites.texte_pas(voulu), "réel " + Unites.texte_pas(reel))
	_details_pas(police, ligne, milieu, y_valeurs)


## Leviers continus (J4) : colonnes des lignes de part et d'autre de l'échelle de −100 à +100 %.
func _dessiner_leviers_continus(police: Font, x: float, haut: float) -> void:
	_texte(police, Vector2(x, haut + 12.0), "LEVIERS", Habillage.TAILLE_LEGENDE, palette.texte_attenue)
	var y_haut := haut + HAUT_SECTION + HAUT_NOMS + 11.0
	var x_echelle := x + LARGEUR_LEVIER
	var actif := _actif()
	for k in range(-10, 11):
		var fraction := k / 10.0
		var y := _y_fraction(fraction, y_haut)
		var majeur := k % 5 == 0
		var milieu := x_echelle + LARGEUR_LIBELLES * 0.5
		if majeur:
			var texte := "Stop" if k == 0 else ("%s %d" % ["AV" if k > 0 else "AR", absi(k) * 10] if absi(k) == 10
					else str(absi(k) * 10))
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
			var couleur := palette.texte if k >= 0 else palette.avertissement
			_texte(police, Vector2(milieu - largeur * 0.5, y + 4.0), texte, Habillage.TAILLE_LEGENDE, couleur)
		else:
			draw_line(Vector2(milieu - 6.0, y), Vector2(milieu + 6.0, y), palette.texte_attenue, 1.0)
	_cible(Rect2(x_echelle, y_haut - 8.0, LARGEUR_LIBELLES, _course() + 16.0), _regler_toutes_au_point.bind(y_haut))
	_zone_molette(Rect2(x_echelle, haut, LARGEUR_LIBELLES, _hauteur_organes()), _molette_levier.bind(-1))
	for ligne in _lignes:
		var x_levier := x if ligne == 0 else x_echelle + LARGEUR_LIBELLES + (ligne - 1) * LARGEUR_LEVIER
		var voulu := commandes.levier_voulu(ligne) if actif else NAN
		var reel := commandes.fraction_reelle(_etat, ligne)
		_dessiner_levier_continu(police, ligne, Rect2(x_levier, y_haut, LARGEUR_LEVIER, _course()), voulu, reel)
		_zone_molette(Rect2(x_levier, haut, LARGEUR_LEVIER, _hauteur_organes()), _molette_levier.bind(ligne))
	if commandes.modes_permis():
		var combine := actif and commandes.mode_voulu(0) == Protocole.MODE_COMBINE
		var case_mode := Rect2(x_echelle + 22.0, y_haut + _course() + 26.0 + 52.0, LARGEUR_LIBELLES - 44.0, 17.0)
		draw_rect(case_mode, palette.poignee if actif else palette.fond)
		draw_rect(case_mode, palette.accent if actif else palette.bordure, false, 1.0)
		var texte_mode := ("COMBINÉ" if combine else "MANŒUVRE") if actif else "mode"
		var largeur_mode := police.get_string_size(texte_mode, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(11)).x
		_texte(police, Vector2(case_mode.get_center().x - largeur_mode * 0.5, case_mode.position.y + 13.0), texte_mode,
				11, palette.texte_fort if actif else palette.texte_attenue)
		_cible(case_mode.grow(2.0), _basculer_mode)


## Un levier continu : glissière, crans tous les 10 % (Stop marqué), poignée (voulu), triangle (réel), nom et
## valeurs ; à pas variable, régime, puissance et case du drapeau en plus (comme un levier de pas).
func _dessiner_levier_continu(police: Font, ligne: int, cadre: Rect2, voulu: float, reel: float) -> void:
	var milieu := cadre.position.x + cadre.size.x * 0.5
	var y_haut := cadre.position.y
	var nom := _description.helices[ligne].nom
	var etiquette := Commandes.nom_ligne(nom)
	var largeur := police.get_string_size(etiquette, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
	_texte(police, Vector2(milieu - largeur * 0.5, y_haut - 13.0), etiquette, Habillage.TAILLE_LEGENDE, _couleur_bord(nom))
	draw_rect(Rect2(milieu - 4.0, y_haut - 6.0, 8.0, _course() + 12.0), palette.fond)
	draw_rect(Rect2(milieu - 4.0, y_haut - 6.0, 8.0, _course() + 12.0), palette.bordure, false, 1.0)
	for k in range(-10, 11, 5):
		var y := _y_fraction(k / 10.0, y_haut)
		draw_line(Vector2(milieu - (15.0 if k == 0 else 10.0), y), Vector2(milieu + (15.0 if k == 0 else 10.0), y),
				palette.texte_attenue, 2.0 if k == 0 else 1.0)
	_cible(Rect2(cadre.position.x, y_haut - 8.0, cadre.size.x, _course() + 16.0),
			_regler_ligne_au_point.bind(ligne, y_haut))
	if not is_nan(reel):
		var pointe := Vector2(milieu - 18.0, _y_fraction(reel, y_haut))
		draw_colored_polygon(PackedVector2Array([pointe, pointe + Vector2(-9.0, -6.0), pointe + Vector2(-9.0, 6.0)]),
				palette.navire)
	if not is_nan(voulu):
		var y_voulu := _y_fraction(voulu, y_haut)
		var poignee := Rect2(milieu - 21.0, y_voulu - 7.0, 42.0, 14.0)
		draw_rect(poignee, palette.poignee)
		draw_rect(poignee, palette.avertissement if voulu < -0.0049 else palette.accent, false, 2.0)
		draw_line(Vector2(milieu - 12.0, y_voulu), Vector2(milieu + 12.0, y_voulu), palette.texte_fort, 1.0)
	var y_valeurs := y_haut + _course() + 26.0
	if not _pas_variable():
		var regime := _etat.regimes[ligne] if _etat != null and ligne < _etat.regimes.size() else NAN
		_valeurs_centrees(police, milieu, y_valeurs, Commandes.texte_fraction(voulu),
				"réel " + Unites.nombre(Unites.tours_par_minute(regime), 0))
		return
	var pas := _etat.pas[ligne] if _etat != null and ligne < _etat.pas.size() else NAN
	_valeurs_centrees(police, milieu, y_valeurs, Commandes.texte_fraction(voulu), "pas " + Unites.texte_pas(pas))
	_details_pas(police, ligne, milieu, y_valeurs)


## Sous un levier de pas : régime et puissance de la ligne, case du drapeau (cliquable).
func _details_pas(police: Font, ligne: int, milieu: float, y_valeurs: float) -> void:
	var regime := _etat.regimes[ligne] if _etat != null and ligne < _etat.regimes.size() else NAN
	var puissance := _etat.puissances[ligne] if _etat != null and ligne < _etat.puissances.size() else NAN
	for k in 2:
		var texte := Unites.nombre(Unites.tours_par_minute(regime), 0) + " tr/min" if k == 0 \
				else Unites.texte_puissance(puissance)
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		_texte(police, Vector2(milieu - largeur * 0.5, y_valeurs + 30.0 + 14.0 * k), texte, Habillage.TAILLE_LEGENDE,
				palette.texte_attenue)
	if commandes != null and commandes.drapeau_permis(ligne):
		var voulu_drapeau := _actif() and commandes.drapeau_voulu(ligne)
		var reel_drapeau := _etat != null and ligne < _etat.drapeaux.size() and _etat.drapeaux[ligne]
		var case_drapeau := Rect2(milieu - 29.0, y_valeurs + 52.0, 58.0, 17.0)
		if voulu_drapeau:
			draw_rect(case_drapeau, palette.avertissement)
		draw_rect(case_drapeau, palette.avertissement if voulu_drapeau or reel_drapeau else palette.bordure, false,
				2.0 if reel_drapeau else 1.0)
		var texte := "DRAPEAU"           # 0.15.1 : libellé fixe, l'état se lit à la case éclairée (orange)
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(11)).x
		_texte(police, Vector2(milieu - largeur * 0.5, case_drapeau.position.y + 13.0), texte, 11,
				palette.fond if voulu_drapeau else palette.texte_attenue)
		_cible(case_drapeau.grow(2.0), _basculer_drapeau.bind(ligne))


## Manomètre d'air de lancement (J4) : cadran de 0 à pression_max en bar, secteurs rouge (sous la pression minimale de
## lancement) et orange (jusqu'à l'alarme), aiguille à la pression publiée ; compresseurs et alarmes dessous.
func _dessiner_manometre(police: Font, x: float, haut: float) -> void:
	var air := _air()
	_texte(police, Vector2(x, haut + 12.0), "AIR DE LANCEMENT", Habillage.TAILLE_LEGENDE, palette.texte_attenue)
	var maximum := air.pression_max / PASCALS_PAR_BAR
	var centre := Vector2(x + LARGEUR_MANOMETRE * 0.5, haut + HAUT_SECTION + HAUT_NOMS + 56.0)
	var debut := deg_to_rad(135.0)
	var course := deg_to_rad(270.0)
	var angle_de := func(bar: float) -> float: return debut + course * clampf(bar / maximum, 0.0, 1.0)
	var minimum := air.pression_min / PASCALS_PAR_BAR
	var alarme := air.pression_alarme / PASCALS_PAR_BAR
	draw_arc(centre, RAYON_MANOMETRE, debut, angle_de.call(minimum), 16, Color(palette.alerte, 0.8), 5.0, true)
	draw_arc(centre, RAYON_MANOMETRE, angle_de.call(minimum), angle_de.call(alarme), 8, Color(palette.avertissement, 0.8),
			5.0, true)
	draw_arc(centre, RAYON_MANOMETRE, angle_de.call(alarme), debut + course, 24, Color(palette.texte_attenue, 0.5), 2.0,
			true)
	var pas := 5.0 if maximum <= 40.0 else 10.0
	var k := 0
	while k * pas <= maximum + 1e-9:
		var angle: float = angle_de.call(k * pas)
		var direction := Vector2(cos(angle), sin(angle))
		draw_line(centre + direction * (RAYON_MANOMETRE - 8.0), centre + direction * (RAYON_MANOMETRE - 2.0),
				palette.texte_attenue, 1.0)
		if k % 2 == 0:
			var texte := str(roundi(k * pas))
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(10)).x
			_texte(police, centre + direction * (RAYON_MANOMETRE - 18.0) + Vector2(-largeur * 0.5, 4.0), texte, 10,
					palette.texte_attenue)
		k += 1
	var pression := _etat.pression_air / PASCALS_PAR_BAR if _etat != null else NAN
	if not is_nan(pression):
		var angle: float = angle_de.call(pression)
		draw_line(centre, centre + Vector2(cos(angle), sin(angle)) * (RAYON_MANOMETRE - 10.0), palette.texte_fort, 3.0,
				true)
	draw_circle(centre, 5.0, palette.texte_fort)
	var couleur := palette.texte_fort
	if not is_nan(pression) and pression < alarme:
		couleur = palette.alerte if pression < minimum else palette.avertissement
	var texte_pression := Unites.nombre(pression, 1) + " bar"
	var fixe := Habillage.police_chasse_fixe()
	var largeur_pression := fixe.get_string_size(texte_pression, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(14)).x
	draw_string(fixe, Vector2(centre.x - largeur_pression * 0.5, centre.y + RAYON_MANOMETRE + 16.0), texte_pression,
			HORIZONTAL_ALIGNMENT_LEFT, -1, 14, couleur)
	var lignes := PackedStringArray()
	if _etat != null and _etat.compresseurs_air:
		lignes.append("compresseurs")
	if _etat != null:
		for alarme_machine in _etat.alarmes_machine:
			lignes.append(Conning.texte_alarme(alarme_machine))
	for i in lignes.size():
		var largeur := police.get_string_size(lignes[i], HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		var alerte := i > 0 or (_etat != null and not _etat.compresseurs_air)
		_texte(police, Vector2(centre.x - largeur * 0.5, centre.y + RAYON_MANOMETRE + 32.0 + 14.0 * i), lignes[i],
				Habillage.TAILLE_LEGENDE, palette.alerte if alerte else palette.texte_attenue)


## Indicateur de barre : cadran de ±barre_max (bâbord à gauche, rouge ; tribord à droite, vert) ; `safran` −1 pour
## la barre commune, sinon l'indice du safran commandé un à un.
func _dessiner_barre(police: Font, x: float, haut: float, safran: int, titre: String, largeur_cadran: float,
		rayon: float) -> void:
	_texte(police, Vector2(x, haut + 12.0), titre, Habillage.TAILLE_LEGENDE, palette.texte_attenue)
	_zone_molette(Rect2(x, haut, largeur_cadran, _hauteur_organes()), _molette_barre.bind(safran))
	var barre_max := maxf(rad_to_deg(_description.barre_max), 1.0)
	var centre := Vector2(x + largeur_cadran * 0.5, haut + HAUT_SECTION + HAUT_NOMS + _course() - 4.0)
	var debattement := deg_to_rad(DEBATTEMENT_AIGUILLE)
	draw_arc(centre, rayon, -PI / 2.0 - debattement, -PI / 2.0, 24, Color(palette.babord, 0.7), 5.0, true)
	draw_arc(centre, rayon, -PI / 2.0, -PI / 2.0 + debattement, 24, Color(palette.tribord, 0.7), 5.0, true)
	var graduation := 5.0
	var k := -floori(barre_max / graduation)
	while k * graduation <= barre_max + 1e-9:
		var degres := k * graduation
		var angle := _angle_barre(degres, barre_max)
		var direction := Vector2(cos(angle), sin(angle))
		var majeure := roundi(degres) % 10 == 0
		draw_line(centre + direction * (rayon - (12.0 if majeure else 7.0)), centre + direction * (rayon - 3.0),
				palette.texte_attenue, 1.0)
		# 0.16.0 : dans la bande (police plus grande), chiffres tous les 20°.
		if majeure and (not bande or roundi(degres) % 20 == 0):
			var texte := str(absi(roundi(degres)))
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(10)).x
			var ancre := centre + direction * (rayon - 22.0)
			_texte(police, ancre + Vector2(-largeur * 0.5, 4.0), texte, 10, palette.texte_attenue)
		k += 1
	var actif := _actif()
	var voulue := NAN
	if actif:
		voulue = commandes.barre_voulue() if safran < 0 else commandes.barre_safran_voulue(safran)
	var reelle := NAN
	var indice_reel := maxi(safran, 0)
	if _etat != null and indice_reel < _etat.barres.size():
		reelle = _etat.barres[indice_reel]
	if not is_nan(reelle):
		reelle = rad_to_deg(reelle)
		var angle := _angle_barre(clampf(reelle, -barre_max, barre_max), barre_max)
		draw_line(centre, centre + Vector2(cos(angle), sin(angle)) * (rayon - 14.0), palette.texte_fort, 3.0, true)
	draw_circle(centre, 6.0, palette.texte_fort)
	if not is_nan(voulue):
		var angle := _angle_barre(clampf(voulue, -barre_max, barre_max), barre_max)
		var direction := Vector2(cos(angle), sin(angle))
		var travers := Vector2(-direction.y, direction.x)
		var pointe := centre + direction * (rayon - 4.0)
		var base := centre + direction * (rayon + 9.0)
		var triangle := PackedVector2Array([pointe, base + travers * 7.0, base - travers * 7.0])
		draw_colored_polygon(triangle, palette.accent)
		triangle.append(triangle[0])
		draw_polyline(triangle, palette.texte_fort, 1.0, true)
	_valeurs_centrees(police, centre.x, centre.y + 30.0,
			Unites.texte_barre(deg_to_rad(voulue)) if not is_nan(voulue) else "--°",
			"réelle " + (Unites.texte_barre(deg_to_rad(reelle)) if not is_nan(reelle) else "--°"))


## Bouton lumineux SYNCHRO (0.15.1) : éclairé quand les safrans sont couplés, sombre (filet de sa couleur) découplés ;
## pas de mot d'état. Un clic couple ou découple (commandes.basculer_couplage).
func _dessiner_couplage(police: Font, milieu: float, y: float) -> void:
	var rect := Rect2(milieu - LARGEUR_COUPLAGE * 0.5, y, LARGEUR_COUPLAGE, HAUT_COUPLAGE)
	var couples := commandes.safrans_couples()
	var style := StyleBoxFlat.new()
	style.set_corner_radius_all(5)
	style.set_border_width_all(1)
	style.anti_aliasing = true
	if couples:
		var halo := StyleBoxFlat.new()
		halo.bg_color = Color(palette.accent, 0.22)
		halo.set_corner_radius_all(8)
		draw_style_box(halo, rect.grow(3.0))
		style.bg_color = palette.accent
		style.border_color = palette.accent.lightened(0.35)
	else:
		style.bg_color = palette.case
		style.border_color = palette.bordure
	draw_style_box(style, rect)
	if not couples:
		draw_rect(Rect2(rect.position.x + 6.0, rect.end.y - 5.0, rect.size.x - 12.0, 2.0), Color(palette.accent, 0.55))
	var libelle := "SYNCHRO"
	var largeur := police.get_string_size(libelle, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(13)).x
	_texte(police, Vector2(milieu - largeur * 0.5, y + HAUT_COUPLAGE * 0.5 + 5.0), libelle, 13,
			Color("101418") if couples else palette.texte)
	if not lecture_seule:
		_cible(rect, commandes.basculer_couplage)


## Levier commun des propulseurs (J6a) : glissière horizontale, crans de 10 %, poignée (ordre commun voulu), triangle
## (réel du premier propulseur en service) ; plusieurs propulseurs (0.15.1) : plan de l'avant et boutons lumineux des
## propulseurs en service. Sans puissance (mode requis de la machine) : levier grisé, boutons sombres.
func _dessiner_propulseur(police: Font, x: float, haut: float, hauteur: float) -> void:
	var propulseurs := _propulseurs()
	var montre := commandes.propulseur_montre()
	var propulseur := propulseurs[montre]
	var plusieurs := propulseurs.size() > 1
	var alimentes := commandes.propulseurs_alimentes()
	_texte(police, Vector2(x, haut + 12.0), "PROPULSEURS D'ÉTRAVE" if plusieurs
			else "PROPULSEUR " + Commandes.nom_propulseur(propulseur.nom).to_upper(),
			Habillage.TAILLE_LEGENDE, palette.texte_attenue)
	var avec_plan := commandes.choix_commande()
	var y := haut + Y_LEVIER_PROPULSEUR if avec_plan else haut + maxf(HAUT_SECTION + HAUT_NOMS + 30.0, hauteur * 0.45)
	_zone_molette(Rect2(x, haut, LARGEUR_PROPULSEUR, y + 60.0 - haut), _molette_propulseur)
	var serre := false
	var demi_poignee := 15.0
	var gauche := x + 18.0
	var droite := x + LARGEUR_PROPULSEUR - 18.0
	draw_rect(Rect2(gauche - 6.0, y - 4.0, droite - gauche + 12.0, 8.0), palette.fond)
	draw_rect(Rect2(gauche - 6.0, y - 4.0, droite - gauche + 12.0, 8.0), palette.bordure, false, 1.0)
	var actif := _actif()
	var voulu := commandes.propulseur_voulu() if actif else NAN
	# 0.15.1 : levier grisé sans puissance (couleurs éteintes, poignée sans éclairage).
	var vif := palette.accent if alimentes else palette.texte_attenue
	var pas := (droite - gauche) / (CRANS_PROPULSEUR - 1)
	for k in CRANS_PROPULSEUR:
		var fraction := (k - (CRANS_PROPULSEUR - 1) * 0.5) * Commandes.PAS_PROPULSEUR
		var xc := gauche + k * pas
		var majeur := k % 5 == 0
		var sur := absf(voulu - fraction) <= Commandes.TOLERANCE_PROPULSEUR
		var couleur := vif if sur else (palette.texte_attenue if alimentes else palette.bordure)
		draw_line(Vector2(xc, y - (12.0 if majeur else 8.0)), Vector2(xc, y - 5.0), couleur, 2.0 if sur else 1.0)
		_cible(Rect2(xc - pas * 0.5, y - (16.0 if serre else 24.0), pas, 32.0 if serre else 44.0),
				_regler_propulseur.bind(fraction))
	var publie := _etat.propulseur(propulseur.nom) if _etat != null else null
	var reel := publie.reel if publie != null else NAN
	if not is_nan(reel):
		var xr := _x_fraction(reel, gauche, droite)
		draw_colored_polygon(PackedVector2Array([Vector2(xr, y + 6.0), Vector2(xr - 6.0, y + 15.0),
				Vector2(xr + 6.0, y + 15.0)]), palette.navire if alimentes else palette.texte_attenue)
	if not is_nan(voulu):
		var xv := _x_fraction(voulu, gauche, droite)
		var poignee := Rect2(xv - 7.0, y - demi_poignee, 14.0, 2.0 * demi_poignee)
		draw_rect(poignee, palette.poignee if alimentes else palette.case)
		draw_rect(poignee, vif, false, 2.0)
		draw_line(Vector2(xv, y - demi_poignee + 6.0), Vector2(xv, y + demi_poignee - 6.0),
				palette.texte_fort if alimentes else palette.texte_attenue, 1.0)
	var texte_voulu := Unites.texte_propulseur(voulu) if not is_nan(voulu) else "--- %"
	var texte_reel := "réel " + (Unites.texte_propulseur(reel) if not is_nan(reel) else "--- %")
	if not serre:
		_texte(police, Vector2(gauche - 14.0, y + 30.0), "Bd", Habillage.TAILLE_LEGENDE, palette.babord)
		_texte(police, Vector2(droite - 2.0, y + 30.0), "Td", Habillage.TAILLE_LEGENDE, palette.tribord)
		_texte(police, Vector2((gauche + droite) * 0.5 - 3.0, y + 30.0), "0", Habillage.TAILLE_LEGENDE,
				palette.texte_attenue)
		_valeurs_centrees(police, (gauche + droite) * 0.5, y + 52.0, texte_voulu, texte_reel, alimentes)
		if avec_plan:
			_dessiner_plan_propulseurs(police, Rect2(x + 8.0, y + 72.0, LARGEUR_PROPULSEUR - 16.0,
					HAUT_PLAN_PROPULSEURS), alimentes)
		return
	# Serré : « Bd   40 % Td   réel 38 % Td   Td » sur une ligne, sous la glissière.
	var y_texte := y + 30.0
	_texte(police, Vector2(gauche - 14.0, y_texte), "Bd", Habillage.TAILLE_LEGENDE, palette.babord)
	_texte(police, Vector2(droite - 2.0, y_texte), "Td", Habillage.TAILLE_LEGENDE, palette.tribord)
	var fixe := Habillage.police_chasse_fixe()
	var largeur_voulu := fixe.get_string_size(texte_voulu, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(13)).x
	var largeur_reel := police.get_string_size(texte_reel, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
	var debut := (gauche + droite - largeur_voulu - 10.0 - largeur_reel) * 0.5
	draw_string(fixe, Vector2(debut, y_texte), texte_voulu, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(13),
			palette.texte_fort if actif else palette.texte_attenue)
	_texte(police, Vector2(debut + largeur_voulu + 10.0, y_texte), texte_reel, Habillage.TAILLE_LEGENDE,
			palette.texte_attenue)


## 0.15.1 : plan de l'avant du navire (étrave à droite, `Commandes.contour_plan`) et un bouton lumineux par propulseur
## (`Commandes.rectangles_plan` : le plus avancé à droite) : éclairé quand il est en service (voulu ici, ou publié en
## lecture seule), sombre sinon, sans mot d'état ; libellé : son numéro. Sans puissance, tous sombres et sans effet.
## Clic : le propulseur mis en service ou arrêté ; molette sur le plan : combinaison suivante ou précédente.
func _dessiner_plan_propulseurs(police: Font, cadre: Rect2, alimentes: bool) -> void:
	var contour := Commandes.contour_plan(cadre)
	draw_colored_polygon(contour, palette.case)
	draw_polyline(contour, palette.bordure, 1.5, true)
	draw_dashed_line(contour[0], contour[-1], palette.bordure, 1.0, 4.0)
	var propulseurs := _propulseurs()
	var rects := Commandes.rectangles_plan(propulseurs, cadre)
	var actif := _actif() and alimentes
	if actif:
		_zone_molette(cadre, _molette_choisis)
	for i in rects.size():
		var allume := actif and commandes.propulseur_choisi(i)
		var rect := rects[i]
		if allume:
			draw_rect(rect.grow(2.0), Color(palette.accent, 0.22))
			draw_rect(rect, palette.accent)
			draw_rect(rect, palette.accent.lightened(0.35), false, 1.0)
		else:
			draw_rect(rect, palette.fond)
			draw_rect(rect, palette.bordure, false, 1.0)
			draw_rect(Rect2(rect.position.x + 5.0, rect.end.y - 5.0, rect.size.x - 10.0, 2.0),
					Color(palette.accent, 0.45 if actif else 0.2))
		var libelle := Commandes.nom_court_propulseur(propulseurs[i].nom)
		var largeur := police.get_string_size(libelle, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(14)).x
		_texte(police, Vector2(rect.get_center().x - largeur * 0.5, rect.get_center().y + 5.0), libelle, 14,
				Color("101418") if allume else (palette.texte if actif else palette.texte_attenue))
		if actif:
			_cible(rect.grow(2.0), _basculer_propulseur.bind(i))


# --- Aides -------------------------------------------------------------------------------------------------

## Valeurs voulues montrées : commandes actives, ou lecture seule (ordres en cours publiés par le serveur).
func _actif() -> bool:
	return commandes != null and (commandes.actif() or lecture_seule)


func _pas_variable() -> bool:
	return commandes != null and _description != null and commandes.pas_variable()


## Leviers continus (J4, ferries).
func _continu() -> bool:
	return commandes != null and _description != null and commandes.leviers_continus()


## Air de lancement du navire (J4) ; null s'il n'en publie pas.
func _air() -> Protocole.AirLancement:
	return _description.air_lancement if _description != null else null


func _propulseurs() -> Array[Protocole.Propulseur]:
	if commandes == null or _description == null:
		return []
	return commandes.propulseurs_commandes()


## Safrans commandés un à un (un cadran chacun) ; vide : barre commune, un cadran.
func _safrans() -> Array[Protocole.Safran]:
	if commandes == null or _description == null:
		return []
	return commandes.safrans_commandes()


func _largeur_transmetteurs() -> float:
	return LARGEUR_LIBELLES + _lignes * LARGEUR_LEVIER


func _largeur_barres() -> float:
	var safrans := _safrans().size()
	if safrans == 0:
		return LARGEUR_CADRAN
	return safrans * LARGEUR_CADRAN_SAFRAN + (safrans - 1) * ECART_CADRANS


## Valeur d'une position pour les leviers : régime, ou pas d'un navire à pas variable.
func _valeur_position(position_transmetteur: Protocole.PositionTransmetteur) -> float:
	return commandes.valeur_position(position_transmetteur) if commandes != null else position_transmetteur.regime


## Ordonnée du cran `k` (0 : Stop, en bas) parmi `nombre`.
func _y_cran(k: int, nombre: int, y_haut: float) -> float:
	if nombre <= 1:
		return y_haut + _course() * 0.5
	return y_haut + _course() * (1.0 - float(k) / (nombre - 1))


## Ordonnée d'un levier (régime ou pas) : entre les crans des deux positions qui l'encadrent, bornée aux crans
## extrêmes.
func _y_levier(valeur: float, y_haut: float) -> float:
	var positions := _description.transmetteur
	var nombre := positions.size()
	if nombre == 0:
		return y_haut + _course()
	if valeur <= _valeur_position(positions[0]):
		return _y_cran(0, nombre, y_haut)
	for k in range(1, nombre):
		if valeur <= _valeur_position(positions[k]):
			var ecart := _valeur_position(positions[k]) - _valeur_position(positions[k - 1])
			var t := (valeur - _valeur_position(positions[k - 1])) / ecart if ecart > 0.0 else 1.0
			return lerpf(_y_cran(k - 1, nombre, y_haut), _y_cran(k, nombre, y_haut), t)
	return _y_cran(nombre - 1, nombre, y_haut)


## Ordonnée d'un levier continu (fraction de −1 à +1 : de bas en haut de la course).
func _y_fraction(fraction: float, y_haut: float) -> float:
	return y_haut + _course() * (1.0 - (clampf(fraction, -1.0, 1.0) + 1.0) * 0.5)


## Fraction d'un levier continu au point d'ordonnée `y` (au pour cent).
func _fraction_au_point(y: float, y_haut: float) -> float:
	return clampf(roundf((1.0 - 2.0 * (y - y_haut) / _course()) * 100.0) / 100.0, -1.0, 1.0)


## Angle de dessin (rad, repère de l'écran) d'une barre en degrés : zéro en haut, tribord à droite.
static func _angle_barre(degres: float, barre_max: float) -> float:
	return -PI / 2.0 + deg_to_rad(DEBATTEMENT_AIGUILLE) * degres / barre_max


static func _x_fraction(fraction: float, gauche: float, droite: float) -> float:
	return lerpf(gauche, droite, (clampf(fraction, -1.0, 1.0) + 1.0) * 0.5)


## Nom d'un bord pour les titres : « bâbord », « tribord », sinon le nom.
static func _nom_bord(nom: String) -> String:
	return "bâbord" if nom == "babord" else nom


func _couleur_bord(nom: String) -> Color:
	return palette.babord if nom == "babord" else (palette.tribord if nom == "tribord" else palette.texte)


func _cible(rect: Rect2, action: Callable) -> void:
	_cibles.append({"rect": rect, "action": action})


func _zone_molette(rect: Rect2, action: Callable) -> void:
	_zones_molette.append({"rect": rect, "action": action})


## Hauteur des organes, du titre de leur section au bas du pupitre.
func _hauteur_organes() -> float:
	return taille_reference().y - MARGE - (MARGE + _haut_titre())


## 0.16.0 : course des leviers (px) : COURSE, ou COURSE_BANDE dans la bande de vue_conning.
func _course() -> float:
	return COURSE_BANDE if bande else COURSE


## 0.16.0 : hauteur de la rangée du titre (px) : aucune dans la bande de vue_conning.
func _haut_titre() -> float:
	return 0.0 if bande else HAUT_TITRE


func _molette_levier(sens: int, _maj: bool, ligne: int) -> void:
	commandes.levier_molette(ligne, sens)


func _molette_barre(sens: int, maj: bool, safran: int) -> void:
	if safran < 0:
		commandes.barre_de(sens * (5.0 if maj else 1.0))
	else:
		commandes.barre_safran_de(safran, sens * (5.0 if maj else 1.0))


func _molette_propulseur(sens: int, _maj: bool) -> void:
	commandes.propulseur_de(sens)


func _molette_choisis(sens: int, _maj: bool) -> void:
	var nombre := Commandes.masque_tous(_propulseurs().size()) + 1
	commandes.regler_choisis(posmod(commandes.choisis_voulus() + sens, nombre))


func _basculer_propulseur(indice: int) -> void:
	commandes.basculer_propulseur(indice)


func _regler_toutes(valeur: float) -> void:
	commandes.leviers_a(valeur)


func _regler_ligne(ligne: int, valeur: float) -> void:
	if _lignes > 1:
		commandes.levier_a(ligne, valeur)
	else:
		commandes.leviers_a(valeur)


func _basculer_drapeau(ligne: int) -> void:
	commandes.basculer_drapeau(ligne)


func _basculer_mode() -> void:
	commandes.basculer_mode()


func _regler_ligne_au_point(ligne: int, y_haut: float) -> void:
	commandes.levier_a(ligne, _fraction_au_point(_dernier_clic.y, y_haut))


func _regler_toutes_au_point(y_haut: float) -> void:
	commandes.leviers_a(_fraction_au_point(_dernier_clic.y, y_haut))


func _regler_propulseur(fraction: float) -> void:
	commandes.propulseur_a(fraction)


func _texte(police: Font, ou: Vector2, texte: String, taille: int, couleur: Color) -> void:
	draw_string(police, ou, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(taille), couleur)


## 0.16.0 : taille de police dessinée : au moins TAILLE_MIN_BANDE dans la bande de vue_conning.
func _t(taille: int) -> int:
	return maxi(taille, TAILLE_MIN_BANDE) if bande else taille


## Valeur voulue (chasse fixe, claire) puis réelle (atténuée), centrées sous un organe.
func _valeurs_centrees(police: Font, milieu: float, y: float, voulue: String, reelle: String, vive := true) -> void:
	var fixe := Habillage.police_chasse_fixe()
	var largeur := fixe.get_string_size(voulue, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(14)).x
	draw_string(fixe, Vector2(milieu - largeur * 0.5, y), voulue, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(14),
			palette.texte_fort if _actif() and vive else palette.texte_attenue)
	largeur = police.get_string_size(reelle, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
	_texte(police, Vector2(milieu - largeur * 0.5, y + 16.0), reelle, Habillage.TAILLE_LEGENDE, palette.texte_attenue)


## Valeurs montrées : le pupitre n'est redessiné que si l'une change.
func _valeurs() -> Array:
	var valeurs := [_description, _actif(), touche, size, plein, lecture_seule, palette, titre]
	if commandes != null:
		valeurs.append(commandes.safrans_couples())
	if _actif():
		valeurs.append(commandes.barre_voulue())
		for i in _safrans().size():
			valeurs.append(commandes.barre_safran_voulue(i))
		for ligne in _lignes:
			valeurs.append(commandes.levier_voulu(ligne))
			valeurs.append(commandes.drapeau_voulu(ligne))
			valeurs.append(commandes.mode_voulu(ligne))
		valeurs.append(commandes.propulseur_voulu())
		valeurs.append(commandes.choisis_voulus())
	if _etat != null:
		valeurs.append(_etat.barres)
		valeurs.append(_etat.regimes)
		valeurs.append(_etat.pas)
		valeurs.append(_etat.puissances)
		valeurs.append(_etat.drapeaux)
		valeurs.append(_etat.pression_air)
		valeurs.append(_etat.compresseurs_air)
		valeurs.append(_etat.alarmes_machine)
		for propulseur in _etat.propulseurs:
			valeurs.append(propulseur.reel)
		valeurs.append(_etat.choisis)
		valeurs.append(_etat.modes)
	return valeurs


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.set_value("pupitre", "affiche", affiche)
	var erreur := fichier.save(fichier_reglages)
	if erreur != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS réglage du pupitre non enregistré dans %s (erreur %d)" % [fichier_reglages, erreur])
