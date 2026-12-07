# ETDEL © 2026 — habillage du poste : palette de nuit, polices et thème Godot, construits dans le code
#
# Passerelle de nuit : fond très sombre, aucune grande surface claire, textes gris clair plutôt que
# blancs, couleurs franches réservées au sens (rouge bâbord, vert tribord, rouge et orange des
# alertes, bleu des données du navire). Les chiffres qui changent (conning, heure, curseur) sont en
# police à chasse fixe : ils ne « dansent » pas quand leur valeur change.
# Tailles en pixels logiques (0.6.0) : le canevas n'est plus étiré avec la fenêtre (display/window/stretch, mode
# disabled) ; textes et panneaux gardent leur taille quand la fenêtre change et la carte prend la place gagnée.
# L'échelle du texte (socle/echelle_texte.gd, réglable, par défaut celle de l'écran) multiplie tout le canevas.
# Conning plus compact en 0.6.0 (demande d'ETDEL) : valeurs 26 → 20 px, valeurs moyennes 18 → 15, texte 15 → 14,
# marges des cases et des boutons réduites ; le panneau de droite tient sans défilement à 1600 × 900 pour les trois
# navires de la bibliothèque.
# Police à chasse fixe : police du système (Cascadia Mono, Consolas sous Windows ; DejaVu Sans Mono,
# Liberation Mono ailleurs) ; rien n'est embarqué, aucune licence de police à suivre.
class_name Habillage
extends RefCounted

# --- Palette de l'interface ----------------------------------------------------------------------
const FOND := Color("0a0e13")
const BANDEAU := Color("0e141b")
const PANNEAU := Color("10161e")
const CASE := Color("151e29")
const BORDURE := Color("243241")
const TEXTE := Color("c5d0da")
const TEXTE_ATTENUE := Color("7a8896")
const TEXTE_FORT := Color("e6edf3")
const ACCENT := Color("4aaee3")          # données du navire, éléments actifs
const BABORD := Color("e0474c")          # rouge bâbord
const TRIBORD := Color("2fa36b")         # vert tribord
const ALERTE := Color("c62828")          # à terre, hors ligne
const AVERTISSEMENT := Color("f0a020")   # hors zone, pause, retard, connexion en cours
const SUCCES := Color("2fa36b")          # session établie

# --- Palette de la carte -------------------------------------------------------------------------
const EAU := Color("08141f")
const HORS_EMPRISE := Color("03070b")
const BORD_EMPRISE := Color("3a5470")
const QUADRILLAGE := Color("15293d")
const TEXTE_CARTE := Color("8ea3b5")
const TERRE := Color("2c2a1d")
const COTE := Color("9b8c5a")
const NAVIRE := Color("eef3f6")
const NAVIRE_REMPLISSAGE := Color(0.93, 0.95, 0.97, 0.22)
const AUTRE_NAVIRE := Color("9aa7b2")
const LIGNE_CAP := Color(0.93, 0.95, 0.97, 0.75)
const VECTEUR := Color("4aaee3")
const SILLAGE := Color("c9a227")
## Silhouettes prédites : violet, seule teinte libre de la carte (ni bord, ni alerte, ni vecteur, ni sillage),
## un peu transparent pour que les silhouettes qui se chevauchent restent lisibles.
const PREDICTION := Color("b48cf0d9")
## Indicateur de vent et de courant (coin de la carte) : vent en blanc cassé, courant en turquoise, distincts du
## bleu du vecteur vitesse et du vert de tribord.
const VENT := Color("dfe6ec")
const COURANT := Color("46d1c4")
const CURSEUR := Color("9fd3f0")
const FOND_ETIQUETTE := Color(0.03, 0.06, 0.09, 0.82)

# --- Balisage AISM (région A) ---------------------------------------------------------------------
const BALISE_ROUGE := Color("d8383d")
const BALISE_VERTE := Color("2f9e5f")
const BALISE_JAUNE := Color("e3c02e")
const BALISE_NOIRE := Color("161616")
const BALISE_BLANCHE := Color("e6e6e6")
## Le noir des voyants et des corps, invisible sur l'eau de nuit, est bordé de ce gris clair.
const BALISE_LISERE := Color("cfd6dc")

# --- Tailles (pixels logiques) ------------------------------------------------------------------------
const TAILLE_TEXTE := 14
const TAILLE_LEGENDE := 12
const TAILLE_TITRE := 12
const TAILLE_VALEUR := 20
const TAILLE_VALEUR_MOYENNE := 15
const TAILLE_HEURE := 18
const TAILLE_CARTE := 12
## Marges intérieures (px) : cases du conning et du panneau de commandes, boutons.
const MARGE_CASE_H := 8.0
const MARGE_CASE_V := 2.0
const MARGE_BOUTON_H := 8.0
const MARGE_BOUTON_V := 1.0

static var _police_fixe: Font = null


## Police à chasse fixe du système (créée une fois).
static func police_chasse_fixe() -> Font:
	if _police_fixe == null:
		var police := SystemFont.new()
		police.font_names = PackedStringArray([
			"Cascadia Mono", "Consolas", "DejaVu Sans Mono", "Liberation Mono", "Noto Sans Mono", "Monospace"])
		police.font_weight = 500
		_police_fixe = police
	return _police_fixe


## Thème complet du poste.
static func creer_theme() -> Theme:
	var theme := Theme.new()
	theme.default_font_size = TAILLE_TEXTE

	# Textes.
	theme.set_color("font_color", "Label", TEXTE)
	_variation_texte(theme, "Legende", TAILLE_LEGENDE, TEXTE_ATTENUE, false)
	_variation_texte(theme, "Valeur", TAILLE_VALEUR, TEXTE_FORT, true)
	_variation_texte(theme, "ValeurMoyenne", TAILLE_VALEUR_MOYENNE, TEXTE_FORT, true)
	_variation_texte(theme, "Heure", TAILLE_HEURE, TEXTE_FORT, true)
	_variation_texte(theme, "Titre", TAILLE_TITRE, ACCENT, false)
	_variation_texte(theme, "Attribution", 11, TEXTE_ATTENUE, false)
	_variation_texte(theme, "TitreMessage", 20, TEXTE_FORT, false)
	_variation_texte(theme, "Touche", TAILLE_TEXTE, ACCENT, true)
	_variation_texte(theme, "AlerteTexte", 22, Color.WHITE, false)
	_variation_texte(theme, "AlerteTexteSombre", 22, Color("1a1200"), false)
	_variation_texte(theme, "Badge", 14, Color("1a1200"), false)
	theme.set_stylebox("normal", "Badge", _boite(AVERTISSEMENT, AVERTISSEMENT, 3, 8, 2))
	# Pastilles d'alerte du conning, à la hauteur de la ligne de son titre.
	_variation_texte(theme, "PastilleRouge", TAILLE_LEGENDE, Color.WHITE, false)
	theme.set_stylebox("normal", "PastilleRouge", _boite(ALERTE, ALERTE, 3, 6, 0))
	_variation_texte(theme, "PastilleOrange", TAILLE_LEGENDE, Color("1a1200"), false)
	theme.set_stylebox("normal", "PastilleOrange", _boite(AVERTISSEMENT, AVERTISSEMENT, 3, 6, 0))
	_variation_texte(theme, "BadgeDiscret", 14, TEXTE, false)
	theme.set_stylebox("normal", "BadgeDiscret", _boite(CASE, BORDURE, 3, 8, 2))

	# Panneaux.
	theme.set_stylebox("panel", "Panel", _boite(FOND, FOND, 0, 0, 0))
	theme.set_stylebox("panel", "PanelContainer", _boite(PANNEAU, PANNEAU, 0, 0, 0))
	_variation_panneau(theme, "Bandeau", _bordure_basse(_boite(BANDEAU, BORDURE, 0, 12, 4)))
	_variation_panneau(theme, "Panneau", _bordure_gauche(_boite(PANNEAU, BORDURE, 0, 10, 3)))
	_variation_panneau(theme, "Case", _boite(CASE, CASE, 4, MARGE_CASE_H, MARGE_CASE_V))
	_variation_panneau(theme, "Message", _boite(Color(0.06, 0.09, 0.12, 0.94), AVERTISSEMENT, 6, 22, 16, 2))
	_variation_panneau(theme, "Aide", _boite(Color(0.05, 0.07, 0.10, 0.97), ACCENT, 6, 22, 16, 2))
	_variation_panneau(theme, "Notification", _boite(Color(0.05, 0.08, 0.11, 0.92), BORDURE, 4, 14, 6, 1))
	_variation_panneau(theme, "AlerteRouge", _boite(ALERTE, Color("ff8a80"), 4, 18, 6, 2))
	_variation_panneau(theme, "AlerteOrange", _boite(AVERTISSEMENT, Color("ffe0a0"), 4, 18, 6, 2))

	# Boutons : aucun ne prend le focus du clavier (les touches commandent le navire).
	var bouton := _boite(Color("1a2532"), Color("2b3b4c"), 4, MARGE_BOUTON_H, MARGE_BOUTON_V)
	theme.set_stylebox("normal", "Button", bouton)
	theme.set_stylebox("hover", "Button", _boite(Color("22324a"), Color("3a5068"), 4, MARGE_BOUTON_H, MARGE_BOUTON_V))
	theme.set_stylebox("pressed", "Button", _boite(Color("1d4566"), ACCENT, 4, MARGE_BOUTON_H, MARGE_BOUTON_V))
	theme.set_stylebox("disabled", "Button",
			_boite(Color("121921"), Color("1c2632"), 4, MARGE_BOUTON_H, MARGE_BOUTON_V))
	theme.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	theme.set_color("font_color", "Button", TEXTE)
	theme.set_color("font_hover_color", "Button", TEXTE_FORT)
	theme.set_color("font_pressed_color", "Button", TEXTE_FORT)
	theme.set_color("font_disabled_color", "Button", Color("4a5662"))
	theme.set_type_variation("BoutonActif", "Button")
	var actif := _boite(Color("1d4566"), ACCENT, 4, MARGE_BOUTON_H, MARGE_BOUTON_V, 2)
	theme.set_stylebox("normal", "BoutonActif", actif)
	theme.set_stylebox("hover", "BoutonActif", actif)
	theme.set_stylebox("pressed", "BoutonActif", actif)
	theme.set_color("font_color", "BoutonActif", TEXTE_FORT)
	theme.set_type_variation("BoutonPause", "Button")
	var pause := _boite(AVERTISSEMENT, Color("ffe0a0"), 4, MARGE_BOUTON_H, MARGE_BOUTON_V, 2)
	theme.set_stylebox("normal", "BoutonPause", pause)
	theme.set_stylebox("hover", "BoutonPause", pause)
	theme.set_stylebox("pressed", "BoutonPause", pause)
	theme.set_color("font_color", "BoutonPause", Color("1a1200"))
	theme.set_color("font_hover_color", "BoutonPause", Color("1a1200"))
	theme.set_color("font_pressed_color", "BoutonPause", Color("1a1200"))

	# Curseur de barre.
	var piste := _boite(Color("1a2532"), BORDURE, 3, 0, 0)
	piste.content_margin_top = 4.0
	piste.content_margin_bottom = 4.0
	theme.set_stylebox("slider", "HSlider", piste)
	theme.set_stylebox("grabber_area", "HSlider", _boite(Color(0.29, 0.68, 0.89, 0.35), Color(0.29, 0.68, 0.89, 0.35), 3, 0, 0))
	theme.set_stylebox("grabber_area_highlight", "HSlider", _boite(Color(0.29, 0.68, 0.89, 0.5), Color(0.29, 0.68, 0.89, 0.5), 3, 0, 0))

	# Séparateurs, défilement, bulles d'aide.
	var ligne := StyleBoxLine.new()
	ligne.color = BORDURE
	ligne.thickness = 1
	theme.set_stylebox("separator", "HSeparator", ligne)
	var ligne_verticale := StyleBoxLine.new()
	ligne_verticale.color = BORDURE
	ligne_verticale.thickness = 1
	ligne_verticale.vertical = true
	theme.set_stylebox("separator", "VSeparator", ligne_verticale)
	theme.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	theme.set_stylebox("panel", "TooltipPanel", _boite(Color("10161e"), BORDURE, 4, 10, 6, 1))
	theme.set_color("font_color", "TooltipLabel", TEXTE)
	return theme


# --- Aides -------------------------------------------------------------------------------------------

static func _variation_texte(theme: Theme, nom: String, taille: int, couleur: Color, chasse_fixe: bool) -> void:
	theme.set_type_variation(nom, "Label")
	theme.set_font_size("font_size", nom, taille)
	theme.set_color("font_color", nom, couleur)
	if chasse_fixe:
		theme.set_font("font", nom, police_chasse_fixe())


static func _variation_panneau(theme: Theme, nom: String, boite: StyleBoxFlat) -> void:
	theme.set_type_variation(nom, "PanelContainer")
	theme.set_stylebox("panel", nom, boite)


## Boîte pleine à coins arrondis : fond, bordure (de largeur `epaisseur`), marges intérieures.
static func _boite(fond: Color, bordure: Color, rayon: int, marge_h: float, marge_v: float, epaisseur := 1) -> StyleBoxFlat:
	var boite := StyleBoxFlat.new()
	boite.bg_color = fond
	boite.border_color = bordure
	boite.set_border_width_all(epaisseur if bordure != fond else 0)
	boite.set_corner_radius_all(rayon)
	boite.content_margin_left = marge_h
	boite.content_margin_right = marge_h
	boite.content_margin_top = marge_v
	boite.content_margin_bottom = marge_v
	boite.anti_aliasing = rayon > 0
	return boite


static func _bordure_basse(boite: StyleBoxFlat) -> StyleBoxFlat:
	boite.set_border_width_all(0)
	boite.border_width_bottom = 1
	return boite


static func _bordure_gauche(boite: StyleBoxFlat) -> StyleBoxFlat:
	boite.set_border_width_all(0)
	boite.border_width_left = 1
	return boite
