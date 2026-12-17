# ETDEL © 2026 — outil hors jeu : contrôle du journal de fichier par processus (socle/journal.gd)
#
#   godot --headless --path phileas --script res://outils/verifier_journal.gd
#
# Dans un dossier d'essai de user:// (retiré à la fin) : les plus anciens fichiers de l'application sont supprimés
# au-delà du nombre gardé, le nouveau fichier porte l'application et le pid, et reçoit un print (préfixe PHILEAS) et
# une erreur de script avec sa pile. Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Journal := preload("res://socle/journal.gd")


func _initialize() -> void:
	var dossier := "user://essai_journal_%d" % OS.get_process_id()
	DirAccess.make_dir_recursive_absolute(dossier)
	for nom: String in ["essai_2026-01-01_00-00-00_1.log", "essai_2026-01-02_00-00-00_2.log",
			"essai_2026-01-03_00-00-00_3.log", "vue_2026-01-01_00-00-00_4.log"]:
		FileAccess.open(dossier.path_join(nom), FileAccess.WRITE).close()
	var ecrivain := Journal.Ecrivain.new(dossier, "essai", 3)
	OS.add_logger(ecrivain)
	print("PHILEAS essai du journal")
	push_error("erreur d'essai du journal")
	OS.remove_logger(ecrivain)
	ecrivain.fermer()
	var texte := FileAccess.get_file_as_string(ecrivain.chemin)
	var fichiers := Array(DirAccess.get_files_at(dossier))
	var verifs := {
		"nom : application et pid": ecrivain.chemin.get_file().begins_with("essai_")
				and ecrivain.chemin.ends_with("_%d.log" % OS.get_process_id()) and not ":" in ecrivain.chemin.get_file(),
		"3 gardés, le nouveau compris : le plus ancien supprimé": not fichiers.has("essai_2026-01-01_00-00-00_1.log")
				and fichiers.has("essai_2026-01-02_00-00-00_2.log") and fichiers.has("essai_2026-01-03_00-00-00_3.log")
				and fichiers.filter(func(f: String) -> bool: return f.begins_with("essai_")).size() == 3,
		"autre application gardée": fichiers.has("vue_2026-01-01_00-00-00_4.log"),
		"print reçu": "PHILEAS essai du journal\n" in texte,
		"erreur reçue": "erreur d'essai du journal" in texte and "verifier_journal.gd" in texte,
		"nom de l'application": Journal.nom_application() == "phileas",
	}
	for nom: String in fichiers:
		DirAccess.remove_absolute(dossier.path_join(nom))
	DirAccess.remove_absolute(dossier)
	var echecs := 0
	for nom: String in verifs:
		if not verifs[nom]:
			echecs += 1
			print("verifier_journal : ECHEC ", nom)
	print("verifier_journal : %d contrôles ; %s" % [verifs.size(), "conforme" if echecs == 0 else "ECHEC"])
	quit(0 if echecs == 0 else 1)
