# ETDEL © 2026 — Phileas ECDIS : thème unique de l'écran (couleurs, tailles, contrôles, dessin des barres et du CID)
#
# Inspiré du VisionMaster FT (couleurs, disposition, libellés : docs/recherches/ecdis_visionmaster_ft.md), simplifié et
# harmonisé (ETDEL, 15/11/2026 : « des carrés sur des carrés… ça peut se simplifier et s'harmoniser ; arrondir si on veut,
# mais petit rayon ») :
# - un seul jeu de boîtes pour tout l'écran, construit ici, aucun réglage de style contrôle par contrôle ;
# - une valeur n'a un fond en creux que là où elle se saisit (champs, listes, ERBL, durée du vecteur) ; ailleurs elle est
#   posée sur le fond, verte ; les groupes se séparent par un filet ou un espace, jamais par un cadre ;
# - un seul bouton (gris-mauve, arrondi de RAYON px), survol jaune sur un ton plus clair, enclenché en violet ;
# - trois tailles de texte, une hauteur de ligne, une marge ;
# - ni dégradé, ni relief, ni ombre.
# Dusk et Night : contrôles atténués par leur modulate (ecran_ecdis.gd, _appliquer_carte), listes et dialogues (fenêtres à
# part) par le thème construit avec le facteur k de la palette.
extends RefCounted

## Couleurs (# ESTIME). Relevé de pixels de l'agent principal sur un écran de jour public du VisionMaster FT
## (aeromarine.es, vmft_ecdis_screen_day.png, regardé seulement) : fond du CID, filet des groupes, creux, onglets, ligne du
## vecteur en vigueur, barre de titre grise et corps des fenêtres. Photo Sperry (ibs2.png, regardée seulement) : valeurs
## vertes, libellés. À l'œil : le reste, dit à chaque ligne.
const FOND := Color8(0x38, 0x2C, 0x44)                 # CID, Upper et Lower Toolbar, Main Menu
const FILET := Color8(0x48, 0x37, 0x59)                # filet entre groupes
const CHAMP := Color8(0x2B, 0x1D, 0x36)                # creux d'une valeur à saisir
const ONGLET := Color8(0x41, 0x38, 0x4B)
const ONGLET_ACTIF := Color8(0x4E, 0x45, 0x58)
const TITRE_FENETRE := Color8(0x84, 0x82, 0x87)
const CORPS_FENETRE := Color8(0x32, 0x26, 0x3A)
const ENCLENCHE := Color8(0x6E, 0x51, 0x91)            # ligne du vecteur en vigueur : bouton enclenché, rubrique choisie
const ENCLENCHE_INACTIF := Color8(0x5E, 0x48, 0x78)    # à l'œil : ligne du vecteur hors service, un ton plus sombre
## Bouton : à l'œil, gris-mauve des cases de texte de l'Upper Toolbar (0x706778, relevé) assombri pour que le texte blanc
## garde au moins le contraste des rubriques du Main Menu d'avant (7,7:1) ; survol : gris-mauve des boutons d'avant.
const BOUTON := Color8(0x58, 0x4E, 0x62)
const BOUTON_SURVOL := Color8(0x6A, 0x60, 0x72)
const GRAPHE := Color8(21, 11, 72)
## Valeurs : vert du haut de l'écran de la photo Sperry (5, 239, 3 ; relevé de l'étape 1), posé sur le fond sans creux :
## contraste 8,3:1 sur FOND, au-dessus de celui de l'ancien vert moyen dans son creux (7,1:1).
const VERT := Color8(5, 239, 3)
const LIBELLE := Color8(160, 164, 173)
const FILET_CLAIR := Color8(112, 98, 126)              # à l'œil : bord des fenêtres sur la carte
## Tirets d'une donnée absente (rouge) ou invalide (orange), posés sur le fond sans creux. ESTIME : teintes d'avant
## (rouge à l'œil, orange CURSR) éclaircies jusqu'à retrouver au moins le contraste qu'elles avaient dans leur creux
## (rapport de contraste WCAG 2.1 : rouge 3,4:1, orange 5,7:1) : sur FOND, 4,0:1 et 5,9:1 ; en Night (tout à 0,45),
## 1,8:1 et 2,2:1 contre 1,5:1 et 2,0:1 avant.
const ROUGE := Color8(255, 80, 80)
const ORANGE_TEXTE := Color8(250, 150, 70)
const ORANGE := Color8(235, 125, 54)                   # CURSR de la S-52 (Overscale, outils sur la carte)
## Texte d'un bouton au repos : gris clair des rubriques du Main Menu relevé sur la figure UG 2-7 (205, 204, 212),
## éclairci d'un ton (ESTIME) pour garder sur BOUTON au moins le contraste des boutons de la Lower Toolbar d'avant (5,0:1) :
## 5,4:1 ; enclenché : blanc sur violet.
const TEXTE_BOUTON := Color8(215, 214, 222)
const JAUNE := Color8(255, 255, 60)                    # survol (UG 2-14)
const BLANC := Color(1, 1, 1)

## Tailles (px ; ESTIME, à l'œil sur la figure UG 2-7 ramenée à 1 920 px) : petite (unités, sources, graduations), normale
## (libellés, valeurs, boutons), grande (cap et route du CID).
const TAILLE_PETITE := 11
const TAILLE := 13
const TAILLE_GRANDE := 18
const H_LIGNE := 22.0          # une ligne de libellé et valeur
const MARGE := 8.0             # bord du panneau et des fenêtres
const ESPACE := 4.0            # entre deux contrôles
const RAYON := 2               # arrondi des boîtes

static var _boites := {}


## Boîte plate : fond, arrondi, marges ; bord seulement si `bord` est opaque.
static func boite(fond: Color, marge := Vector2(6.0, 3.0), bord := Color(0, 0, 0, 0), rayon := RAYON) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = fond
	b.set_corner_radius_all(rayon)
	b.anti_aliasing = false            # rayon de 2 px : coins nets sans la frange antialiasée (moins de sommets à chaque image)
	b.content_margin_left = marge.x
	b.content_margin_right = marge.x
	b.content_margin_top = marge.y
	b.content_margin_bottom = marge.y
	if bord.a > 0.0:
		b.border_color = bord
		b.set_border_width_all(1)
	return b


static func _vide(marge := Vector2(6.0, 3.0)) -> StyleBoxEmpty:
	var b := StyleBoxEmpty.new()
	b.content_margin_left = marge.x
	b.content_margin_right = marge.x
	b.content_margin_top = marge.y
	b.content_margin_bottom = marge.y
	return b


## Thème des contrôles de l'écran, couleurs multipliées par `k` (1 pour les contrôles, atténués par leur modulate ; Dusk
## et Night pour les listes et dialogues, fenêtres à part). Variations : Titre (libellé blanc gras), Valeur (verte, sans
## creux), Zone (texte de plusieurs lignes en creux), TitreFenetre (barre grise), BoutonTitre (^ et X, plats), Releve
## (relevé réglé à la boule).
static func construire(theme: Theme, k: float, police: Font, grasse: Font) -> void:
	var f := func(c: Color) -> Color: return Color(c.r * k, c.g * k, c.b * k, c.a)
	theme.default_font = police
	theme.default_font_size = TAILLE
	# Fenêtres, listes déroulantes, dialogues : corps sombre, un filet clair pour les détacher de la carte.
	theme.set_stylebox("panel", "PanelContainer", boite(f.call(CORPS_FENETRE), Vector2(0.0, 0.0), f.call(FILET_CLAIR),
			RAYON + 1))
	theme.set_stylebox("panel", "AcceptDialog", boite(f.call(CORPS_FENETRE), Vector2(MARGE, MARGE), f.call(FILET_CLAIR),
			RAYON + 1))
	theme.set_stylebox("panel", "PopupMenu", boite(f.call(CORPS_FENETRE), Vector2(4.0, 4.0), f.call(FILET_CLAIR)))
	theme.set_type_variation("PanneauMenu", "PanelContainer")
	theme.set_stylebox("panel", "PanneauMenu", boite(f.call(FOND), Vector2(4.0, 4.0), f.call(FILET_CLAIR), RAYON + 1))
	theme.set_type_variation("TitreFenetre", "PanelContainer")
	var titre := boite(f.call(TITRE_FENETRE), Vector2(MARGE, 2.0))
	titre.corner_radius_bottom_left = 0
	titre.corner_radius_bottom_right = 0
	theme.set_stylebox("panel", "TitreFenetre", titre)
	for type: String in ["VBoxContainer", "HBoxContainer"]:
		theme.set_constant("separation", type, int(ESPACE))
	theme.set_constant("h_separation", "GridContainer", 8)
	theme.set_constant("v_separation", "GridContainer", int(ESPACE))
	for cote: String in ["left", "right", "bottom"]:
		theme.set_constant("margin_" + cote, "MarginContainer", int(MARGE))
	theme.set_constant("margin_top", "MarginContainer", 6)
	# Boutons : un seul bouton pour tout l'écran.
	for type: String in ["Button", "OptionButton"]:
		theme.set_stylebox("normal", type, boite(f.call(BOUTON)))
		theme.set_stylebox("hover", type, boite(f.call(BOUTON_SURVOL)))
		theme.set_stylebox("pressed", type, boite(f.call(ENCLENCHE)))
		theme.set_stylebox("hover_pressed", type, boite(f.call(ENCLENCHE)))
		theme.set_stylebox("disabled", type, boite(f.call(BOUTON)))
		theme.set_stylebox("focus", type, StyleBoxEmpty.new())
		theme.set_color("font_color", type, f.call(TEXTE_BOUTON))
		theme.set_color("font_hover_color", type, f.call(JAUNE))
		theme.set_color("font_pressed_color", type, f.call(BLANC))
		theme.set_color("font_hover_pressed_color", type, f.call(JAUNE))
		theme.set_color("font_focus_color", type, f.call(TEXTE_BOUTON))
		theme.set_color("font_disabled_color", type, f.call(LIBELLE))
	theme.set_type_variation("BoutonTitre", "Button")
	for etat: String in ["normal", "pressed", "disabled"]:
		theme.set_stylebox(etat, "BoutonTitre", _vide(Vector2(4.0, 3.0)))
	for etat: String in ["hover", "hover_pressed"]:
		theme.set_stylebox(etat, "BoutonTitre", boite(f.call(BOUTON_SURVOL), Vector2(4.0, 3.0)))
	theme.set_color("font_color", "BoutonTitre", f.call(BLANC))
	for etat: String in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		theme.set_stylebox(etat, "CheckBox", _vide(Vector2(2.0, 2.0)))
	theme.set_color("font_color", "CheckBox", f.call(LIBELLE))
	theme.set_color("font_pressed_color", "CheckBox", f.call(BLANC))
	theme.set_color("font_hover_color", "CheckBox", f.call(JAUNE))
	theme.set_color("font_hover_pressed_color", "CheckBox", f.call(JAUNE))
	theme.set_color("font_disabled_color", "CheckBox", f.call(LIBELLE * Color(1, 1, 1, 0.6)))
	# Relevé réglé à la boule (ERBL, UG 10-3) : creux plat au texte blanc ; survol jaune ; en réglage, vert au bord jaune ;
	# éteint (« Off ») : gris.
	theme.set_type_variation("Releve", "Button")
	for etat: String in ["normal", "hover", "disabled"]:
		theme.set_stylebox(etat, "Releve", boite(f.call(CHAMP), Vector2(6.0, 3.0)))
	for etat: String in ["pressed", "hover_pressed"]:
		theme.set_stylebox(etat, "Releve", boite(f.call(CHAMP), Vector2(6.0, 3.0), f.call(JAUNE)))
	theme.set_color("font_color", "Releve", f.call(BLANC))
	theme.set_color("font_hover_color", "Releve", f.call(JAUNE))
	theme.set_color("font_pressed_color", "Releve", f.call(VERT))
	theme.set_color("font_hover_pressed_color", "Releve", f.call(VERT))
	theme.set_color("font_disabled_color", "Releve", f.call(LIBELLE))
	# Saisie : creux plat, bord jaune quand le champ a la main.
	var creux := boite(f.call(CHAMP), Vector2(4.0, 2.0))
	theme.set_stylebox("normal", "LineEdit", creux)
	theme.set_stylebox("read_only", "LineEdit", _vide(Vector2(4.0, 2.0)))   # valeur calculée : rien à saisir, pas de creux
	theme.set_stylebox("focus", "LineEdit", boite(Color(0, 0, 0, 0), Vector2(4.0, 2.0), f.call(JAUNE)))
	theme.set_color("font_color", "LineEdit", f.call(VERT))
	theme.set_color("font_uneditable_color", "LineEdit", f.call(LIBELLE))
	theme.set_color("caret_color", "LineEdit", f.call(JAUNE))
	theme.set_color("selection_color", "LineEdit", f.call(ENCLENCHE))
	# Libellés : gris clair ; titres blancs gras ; valeurs vertes posées sur le fond ; texte long en creux.
	theme.set_color("font_color", "Label", f.call(LIBELLE))
	theme.set_type_variation("Titre", "Label")
	theme.set_color("font_color", "Titre", f.call(BLANC))
	theme.set_font("font", "Titre", grasse)
	theme.set_type_variation("Valeur", "Label")
	theme.set_color("font_color", "Valeur", f.call(VERT))
	theme.set_stylebox("normal", "Valeur", _vide(Vector2(2.0, 2.0)))
	theme.set_type_variation("Zone", "Label")
	theme.set_color("font_color", "Zone", f.call(BLANC))
	theme.set_stylebox("normal", "Zone", boite(f.call(CHAMP), Vector2(6.0, 4.0)))
	# Listes : creux plat, ligne choisie en violet.
	var choisi := boite(f.call(ENCLENCHE), Vector2(2.0, 1.0))
	for type: String in ["ItemList", "Tree"]:
		theme.set_stylebox("panel", type, boite(f.call(CHAMP), Vector2(4.0, 4.0)))
		theme.set_stylebox("focus", type, StyleBoxEmpty.new())
		theme.set_stylebox("selected", type, choisi)
		theme.set_stylebox("selected_focus", type, choisi)
	theme.set_stylebox("cursor", "Tree", StyleBoxEmpty.new())
	theme.set_stylebox("cursor_unfocused", "Tree", StyleBoxEmpty.new())
	theme.set_stylebox("hovered", "ItemList", boite(f.call(BOUTON), Vector2(2.0, 1.0)))
	theme.set_color("font_color", "ItemList", f.call(VERT))
	theme.set_color("font_selected_color", "ItemList", f.call(BLANC))
	theme.set_color("font_hovered_color", "ItemList", f.call(JAUNE))
	theme.set_color("font_color", "Tree", f.call(BLANC))
	theme.set_color("font_selected_color", "Tree", f.call(BLANC))
	theme.set_constant("draw_guides", "Tree", 0)              # lignes sans filet sous chacune
	theme.set_constant("draw_relationship_lines", "Tree", 0)
	theme.set_constant("item_margin", "Tree", 4)              # racine cachée : pas de retrait inutile
	# Onglets : bande sans cadre, onglet choisi un ton plus clair (comme ceux du CID), un filet sous la bande.
	var page := StyleBoxFlat.new()
	page.bg_color = Color(0, 0, 0, 0)
	page.border_color = f.call(FILET_CLAIR)
	page.border_width_top = 1
	page.content_margin_top = 6.0
	theme.set_stylebox("panel", "TabContainer", page)
	var onglet := boite(f.call(ONGLET_ACTIF), Vector2(8.0, 3.0))
	onglet.corner_radius_bottom_left = 0
	onglet.corner_radius_bottom_right = 0
	theme.set_stylebox("tab_selected", "TabContainer", onglet)
	for etat: String in ["tab_unselected", "tab_hovered", "tab_disabled", "tab_focus"]:
		theme.set_stylebox(etat, "TabContainer", _vide(Vector2(8.0, 3.0)))
	theme.set_stylebox("tabbar_background", "TabContainer", StyleBoxEmpty.new())
	theme.set_color("font_selected_color", "TabContainer", f.call(BLANC))
	theme.set_color("font_unselected_color", "TabContainer", f.call(LIBELLE))
	theme.set_color("font_hovered_color", "TabContainer", f.call(JAUNE))
	# Menus déroulants.
	theme.set_color("font_color", "PopupMenu", f.call(LIBELLE))
	theme.set_color("font_hover_color", "PopupMenu", f.call(JAUNE))
	theme.set_color("font_separator_color", "PopupMenu", f.call(BLANC))
	theme.set_stylebox("hover", "PopupMenu", boite(f.call(BOUTON_SURVOL), Vector2(4.0, 2.0)))
	var separateur := StyleBoxLine.new()
	separateur.color = f.call(FILET_CLAIR)
	separateur.thickness = 1
	theme.set_stylebox("separator", "PopupMenu", separateur)
	theme.set_stylebox("separator", "HSeparator", separateur)
	theme.set_constant("separation", "HSeparator", int(ESPACE))


# --- Dessin direct (Upper et Lower Toolbar, CID) -----------------------------------------------------------------------

static func _boite_cache(cle: String, fond: Color) -> StyleBoxFlat:
	if not _boites.has(cle):
		_boites[cle] = boite(fond, Vector2.ZERO)
	return _boites[cle]


## Fond en creux d'une valeur à saisir.
static func creux(cv: CanvasItem, r: Rect2) -> void:
	cv.draw_style_box(_boite_cache("creux", CHAMP), r)


## Bouton dessiné : enclenché en violet, survolé un ton plus clair (le texte jaune est à la charge de l'appelant).
static func bouton(cv: CanvasItem, r: Rect2, enclenche: bool, survol: bool) -> void:
	if enclenche:
		cv.draw_style_box(_boite_cache("enclenche", ENCLENCHE), r)
	else:
		cv.draw_style_box(_boite_cache("survol" if survol else "bouton", BOUTON_SURVOL if survol else BOUTON), r)


## Case pleine d'une couleur d'état (alerte, dangers, MOB, ligne du vecteur) au même arrondi que les boutons.
static func case(cv: CanvasItem, r: Rect2, fond: Color) -> void:
	var b := _boite_cache("case", fond)
	b.bg_color = fond
	cv.draw_style_box(b, r)


## Onglet choisi d'une bande d'onglets dessinée (CID) : un ton plus clair, coins hauts arrondis.
static func onglet(cv: CanvasItem, r: Rect2) -> void:
	if not _boites.has("onglet"):
		var b := boite(ONGLET_ACTIF, Vector2.ZERO)
		b.corner_radius_bottom_left = 0
		b.corner_radius_bottom_right = 0
		_boites["onglet"] = b
	cv.draw_style_box(_boites["onglet"], r)


## Filet horizontal entre deux groupes.
static func filet(cv: CanvasItem, x0: float, x1: float, y: float) -> void:
	cv.draw_line(Vector2(x0, floorf(y) + 0.5), Vector2(x1, floorf(y) + 0.5), FILET, 1.0)
