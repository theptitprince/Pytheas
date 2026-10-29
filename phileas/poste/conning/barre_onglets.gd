# ETDEL © 2026 — barre des onglets du conning : un bouton par onglet
#
# Normale (fenêtre conning, rôles d'onglets) : boutons de HAUTEUR px, cibles tactiles. Compacte (en tête du panneau de
# la tout-en-un, qui ne défile pas à 1 600 × 900) : une rangée de HAUTEUR_COMPACTE px, libellés courts ; un appui sur
# l'onglet ouvert le referme (retour à la carte). 0.15.1 (décision d'ETDEL) : plus de bascule du thème (sombre
# seulement).
extends "res://poste/conning/panneau_dessine.gd"

signal onglet_choisi(indice: int)

const HAUTEUR := 48.0                  # px à l'échelle 1 : cible tactile
const HAUTEUR_COMPACTE := 32.0
const LARGEUR_ONGLET := 138.0
const COURTS := {"Conduite": "Cond.", "Sondeur": "Sond.", "Signaux": "Sign.", "Pilote auto": "Pilote",
		"Mouillage": "Mouil.", "Amarrage": "Amarr."}

var titres := PackedStringArray()
## Onglet ouvert (−1 : aucun, barre compacte refermée).
var choisi := 0
var compacte := false
const ALARME_A_ACQUITTER := 2           # 0.15.1 : alarme d'un onglet à acquitter : titre clignotant
const ALARME_ACQUITTEE := 1             # acquittée et toujours présente : titre éclairé fixe

## 0.15.1 : alarme de chaque onglet (indice → ALARME_A_ACQUITTER ou ALARME_ACQUITTEE), posée par le conning à onglets.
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
	var place := reference.x - 8.0
	var largeur_onglet := minf(LARGEUR_ONGLET, place / maxi(titres.size(), 1) - 4.0)
	var taille := 12 if compacte else 15
	for i in titres.size():
		var rect := Rect2(4.0 + i * (largeur_onglet + 4.0), 3.0, largeur_onglet, hauteur() - 6.0)
		var etat := "choisi" if i == choisi else ""
		var alarme := int(alarmes.get(i, 0))
		if alarme == ALARME_ACQUITTEE or (alarme == ALARME_A_ACQUITTER and allumage_clignotant()):
			etat = "alerte"
		var titre := titres[i]
		if compacte:
			titre = str(COURTS.get(titre, titre))
		bouton(rect, titre, onglet_choisi.emit.bind(i), etat, taille)
