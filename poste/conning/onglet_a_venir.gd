# ETDEL © 2026 — onglets du conning à venir (ANCHOR en J14, MOORING en J15) : cadre et mention en anglais, comme à bord
extends "res://poste/conning/panneau_dessine.gd"

const LARGEUR_PAYSAGE := 1180.0
const LARGEUR_MIN_TACTILE := 300.0

var titre := ""


func calculer_reference() -> void:
	var largeur := largeur_tactile(LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE)
	reference = Vector2(largeur, 640.0 if largeur >= LARGEUR_PAYSAGE else 360.0)


func dessiner() -> void:
	groupe(Rect2(0.0, 0.0, reference.x, reference.y), titre)
	texte_centre(reference.x * 0.5, reference.y * 0.45, "NOT AVAILABLE", 26, palette.texte_attenue)
