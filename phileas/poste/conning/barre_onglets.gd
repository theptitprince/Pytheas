# ETDEL © 2026 — barre des onglets du conning : un bouton par onglet, bascule du thème (sombre, clair)
#
# Normale (fenêtre conning, rôles d'onglets) : boutons de HAUTEUR px, cibles tactiles. Compacte (en tête du panneau de
# la tout-en-un, qui ne défile pas à 1 600 × 900) : une rangée de HAUTEUR_COMPACTE px, libellés courts, bascule du
# thème réduite ; un appui sur l'onglet ouvert le referme (retour à la carte).
extends "res://poste/conning/panneau_dessine.gd"

signal onglet_choisi(indice: int)
signal theme_bascule

const HAUTEUR := 48.0                  # px à l'échelle 1 : cible tactile
const HAUTEUR_COMPACTE := 32.0
const LARGEUR_ONGLET := 138.0
const LARGEUR_THEME := 150.0
const LARGEUR_THEME_COMPACTE := 56.0
const COURTS := {"Conduite": "Cond.", "Sondeur": "Sond.", "Signaux": "Sign.", "Mouillage": "Mouil.", "Amarrage": "Amarr."}

var titres := PackedStringArray()
## Onglet ouvert (−1 : aucun, barre compacte refermée).
var choisi := 0
var compacte := false
## Onglets qui signalent une alarme (indice → vrai) : titre clignotant (Sondeur).
var alarmes := {}


func _init() -> void:
	super._init()
	echelle_max = 1.0


func hauteur() -> float:
	return HAUTEUR_COMPACTE if compacte else HAUTEUR


func calculer_reference() -> void:
	reference = Vector2(maxf(size.x, 200.0), hauteur())


func dessiner() -> void:
	draw_rect(Rect2(Vector2.ZERO, reference), palette.fond)
	var largeur_theme := LARGEUR_THEME_COMPACTE if compacte else LARGEUR_THEME
	var place := reference.x - largeur_theme - 8.0
	var largeur_onglet := minf(LARGEUR_ONGLET, place / maxi(titres.size(), 1) - 4.0)
	var taille := 12 if compacte else 15
	for i in titres.size():
		var rect := Rect2(4.0 + i * (largeur_onglet + 4.0), 3.0, largeur_onglet, hauteur() - 6.0)
		var etat := "choisi" if i == choisi else ""
		if bool(alarmes.get(i, false)) and allumage_clignotant():
			etat = "alerte"
		var titre := titres[i]
		if compacte:
			titre = str(COURTS.get(titre, titre))
		bouton(rect, titre, onglet_choisi.emit.bind(i), etat, taille)
	var libelle := ("Jour" if not palette.clair else "Nuit") if compacte \
			else ("Thème clair" if not palette.clair else "Thème sombre")
	bouton(Rect2(reference.x - largeur_theme - 4.0, 3.0, largeur_theme, hauteur() - 6.0), libelle, theme_bascule.emit,
			"", 12 if compacte else 13)
