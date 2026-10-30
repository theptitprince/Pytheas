# ETDEL © 2026 — palette du conning et du pupitre : thème sombre (seul thème), palette nuit d'OpenBridge
#
# J7 (0.14.0) : le conning à onglets se dessine à la main dans cette palette : celle du poste (poste/habillage.gd),
# fonds presque noirs pour ne pas éblouir la passerelle de nuit. Couleurs des bords : rouge bâbord, vert tribord.
# 0.15.1 (décision d'ETDEL : « on oublie thème clair/sombre dans les écrans conning… thème sombre tout le temps ») :
# le thème clair de la 0.14.0 (et sa bascule, son réglage gardé, l'option --theme) est retiré.
# 0.16.0 (J9a) : les onglets du conning prennent la palette nuit des instruments, dans le langage d'OpenBridge
# (poste/instruments/style_openbridge.gd, chantier des instruments : FOND, SURFACE, SECTION…), pour que conning et
# instruments ne fassent qu'un ; le style est lu à la création (sans lui, ou s'il ne se charge pas, la palette du poste
# reste), une couleur qu'il ne donne pas garde celle du poste.
extends RefCounted

const Habillage := preload("res://poste/habillage.gd")
const CHEMIN_STYLE := "res://poste/instruments/style_openbridge.gd"
## Couleur de la palette → constante du style OpenBridge qui la donne.
const DEPUIS_STYLE := {
	"fond": "FOND", "panneau": "SURFACE", "case": "SECTION", "bordure": "BORDURE", "texte": "TEXTE",
	"texte_attenue": "TEXTE_SECONDAIRE", "texte_fort": "TEXTE_FORT", "accent": "ACCENT", "babord": "BABORD",
	"tribord": "TRIBORD", "alerte": "ALARME", "avertissement": "AVERTISSEMENT", "succes": "MARCHE",
	"cadran": "FOND", "cadran_bord": "CADRE", "aiguille": "AIGUILLE", "lampe_eteinte": "SECTION",
	"texte_sur_accent": "TEXTE_FORT",
}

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
## Vrai si la palette nuit d'OpenBridge a été lue.
var openbridge := false

static var _style_lu := false
static var _constantes_style := {}


func _init() -> void:
	var constantes := constantes_style()
	for nom: String in DEPUIS_STYLE:
		var valeur: Variant = constantes.get(DEPUIS_STYLE[nom])
		if valeur is Color:
			set(nom, valeur)
			openbridge = true
	if openbridge:
		poignee = accent.darkened(0.55)


## Constantes du style OpenBridge (lu une fois) ; vide s'il n'existe pas ou ne se charge pas.
static func constantes_style() -> Dictionary:
	if not _style_lu:
		_style_lu = true
		if ResourceLoader.exists(CHEMIN_STYLE):
			var script := load(CHEMIN_STYLE) as Script
			if script != null and script.can_instantiate():
				_constantes_style = script.get_script_constant_map()
	return _constantes_style
