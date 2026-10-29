# ETDEL © 2026 — onglets du conning à venir (Mouillage en J14, Amarrage en J15) : cadre et annonce
extends "res://poste/conning/panneau_dessine.gd"

var titre := ""
var jalon := ""
var detail := ""


func calculer_reference() -> void:
	reference = Vector2(1180.0, 640.0)


func dessiner() -> void:
	groupe(Rect2(0.0, 0.0, reference.x, reference.y), titre.to_upper())
	texte_centre(reference.x * 0.5, reference.y * 0.45, "%s : à venir (%s)" % [titre, jalon], 26, palette.texte_fort)
	texte_centre(reference.x * 0.5, reference.y * 0.45 + 40.0, detail, 15, palette.texte_attenue)
