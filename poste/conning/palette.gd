# ETDEL © 2026 — palette du conning et du pupitre : thème sombre (seul thème)
#
# J7 (0.14.0) : le conning à onglets se dessine à la main dans cette palette : celle du poste (poste/habillage.gd),
# fonds presque noirs pour ne pas éblouir la passerelle de nuit. Couleurs des bords : rouge bâbord, vert tribord.
# 0.15.1 (décision d'ETDEL : « on oublie thème clair/sombre dans les écrans conning… thème sombre tout le temps ») :
# le thème clair de la 0.14.0 (et sa bascule, son réglage gardé, l'option --theme) est retiré.
extends RefCounted

const Habillage := preload("res://poste/habillage.gd")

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
