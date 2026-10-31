# ETDEL © 2026 — onglets du conning à venir (Mouillage en J14, Amarrage en J15) : cadre et annonce
#
# 0.17.0 (J9b, mode tactile) : place plus étroite que le dessin paysage (téléphone en portrait) : cadre à la largeur
# de la place, texte replié en lignes.
extends "res://poste/conning/panneau_dessine.gd"

const LARGEUR_PAYSAGE := 1180.0
const LARGEUR_MIN_TACTILE := 300.0

var titre := ""
var jalon := ""
var detail := ""


func calculer_reference() -> void:
	var largeur := largeur_tactile(LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE)
	reference = Vector2(largeur, 640.0 if largeur >= LARGEUR_PAYSAGE else 360.0)


func dessiner() -> void:
	groupe(Rect2(0.0, 0.0, reference.x, reference.y), titre.to_upper())
	if reference.x >= LARGEUR_PAYSAGE:
		texte_centre(reference.x * 0.5, reference.y * 0.45, "%s : à venir (%s)" % [titre, jalon], 26,
				palette.texte_fort)
		texte_centre(reference.x * 0.5, reference.y * 0.45 + 40.0, detail, 15, palette.texte_attenue)
		return
	var y := 110.0
	for ligne in replier("%s : à venir (%s)" % [titre, jalon], 26, reference.x - 40.0):
		texte_centre(reference.x * 0.5, y, ligne, 26, palette.texte_fort)
		y += 34.0
	y += 10.0
	for ligne in replier(detail, 15, reference.x - 40.0):
		texte_centre(reference.x * 0.5, y, ligne, 15, palette.texte_attenue)
		y += 22.0


## Texte replié en lignes de `largeur_max` px au plus (à la taille `taille`), coupé aux espaces.
func replier(chaine: String, taille: int, largeur_max: float) -> PackedStringArray:
	var lignes := PackedStringArray()
	var ligne := ""
	for mot in chaine.split(" ", false):
		var essai := mot if ligne.is_empty() else ligne + " " + mot
		if not ligne.is_empty() and largeur(essai, taille) > largeur_max:
			lignes.append(ligne)
			ligne = mot
		else:
			ligne = essai
	if not ligne.is_empty():
		lignes.append(ligne)
	return lignes
