# ETDEL © 2026 — essai : dossiers() et recherche du modèle reçu depuis un chantier (ignoré par git)
extends SceneTree

func _init() -> void:
	var M := load("res://navires3d/modele_tiers.gd")
	print("DOSSIERS ", M.dossiers())
	var t: Dictionary = M.trouver("peche_chalutier_20m")
	print("TROUVE ", t.get("dossier", t))
	quit()
