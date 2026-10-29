# ETDEL © 2026 — palettes du conning et du pupitre : thème sombre (défaut, de nuit) et thème clair (de jour)
#
# J7 (0.14.0) : le conning à onglets se dessine à la main dans l'une de ces deux palettes ; la bascule (bouton du
# conning, gardée dans les réglages locaux) ne change que les couleurs. Thème sombre : celui du poste
# (poste/habillage.gd), fonds presque noirs pour ne pas éblouir la passerelle de nuit ; thème clair : fonds gris très
# clairs et cadrans blancs à graduations sombres, à la manière des conning de jour des simulateurs professionnels
# (inspiration seulement). Couleurs des bords : rouge bâbord, vert tribord, dans les deux thèmes.
extends RefCounted

const Habillage := preload("res://poste/habillage.gd")

var clair := false
var fond := Habillage.FOND                 # fond de la fenêtre
var panneau := Habillage.PANNEAU           # fond d'un onglet, d'un groupe
var case := Habillage.CASE                 # fond d'une case, d'un bouton au repos
var bordure := Habillage.BORDURE
var texte := Habillage.TEXTE
var texte_attenue := Habillage.TEXTE_ATTENUE
var texte_fort := Habillage.TEXTE_FORT
var accent := Habillage.ACCENT
var babord := Habillage.BABORD
var tribord := Habillage.TRIBORD
var alerte := Habillage.ALERTE
var avertissement := Habillage.AVERTISSEMENT
var succes := Habillage.SUCCES
var navire := Habillage.NAVIRE             # valeur réelle (triangle, aiguille secondaire)
var poignee := Color("1d4566")             # poignée d'un levier, case choisie
var fond_etiquette := Habillage.FOND_ETIQUETTE
var cadran := Color("0d141c")              # face d'un cadran
var cadran_bord := Color("3a4b5e")
var aiguille := Color("f2f5f7")
var lampe_eteinte := Color("2a3440")
var texte_sur_accent := Habillage.TEXTE_FORT


func _init(theme_clair := false) -> void:
	appliquer(theme_clair)


## Couleurs du thème clair (vrai) ou sombre.
func appliquer(theme_clair: bool) -> void:
	clair = theme_clair
	if not theme_clair:
		fond = Habillage.FOND
		panneau = Habillage.PANNEAU
		case = Habillage.CASE
		bordure = Habillage.BORDURE
		texte = Habillage.TEXTE
		texte_attenue = Habillage.TEXTE_ATTENUE
		texte_fort = Habillage.TEXTE_FORT
		accent = Habillage.ACCENT
		babord = Habillage.BABORD
		tribord = Habillage.TRIBORD
		alerte = Habillage.ALERTE
		avertissement = Habillage.AVERTISSEMENT
		succes = Habillage.SUCCES
		navire = Habillage.NAVIRE
		poignee = Color("1d4566")
		fond_etiquette = Habillage.FOND_ETIQUETTE
		cadran = Color("0d141c")
		cadran_bord = Color("3a4b5e")
		aiguille = Color("f2f5f7")
		lampe_eteinte = Color("2a3440")
		texte_sur_accent = Habillage.TEXTE_FORT
		return
	fond = Color("dfe4e9")
	panneau = Color("eceff2")
	case = Color("f8f9fa")
	bordure = Color("a3adb7")
	texte = Color("2b3640")
	texte_attenue = Color("5f6b77")
	texte_fort = Color("0d1720")
	accent = Color("0a64a4")
	babord = Color("c62828")
	tribord = Color("1b7f4c")
	alerte = Color("c62828")
	avertissement = Color("b86e00")
	succes = Color("1b7f4c")
	navire = Color("1a232c")
	poignee = Color("cfe2f2")
	fond_etiquette = Color(0.93, 0.95, 0.96, 0.96)
	cadran = Color("ffffff")
	cadran_bord = Color("7d8a97")
	aiguille = Color("101820")
	lampe_eteinte = Color("c8cfd6")
	texte_sur_accent = Color("ffffff")
