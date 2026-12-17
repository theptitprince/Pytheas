# ETDEL © 2026 — journal de fichier de chaque processus de Phileas : un fichier par application et par lancement
#
# Phileas Vue, Instruments, Radar et ECDIS partagent le même dossier user:// (mêmes réglages) : le journal de Godot
# (user://logs/godot.log) y est commun et s'écrase ou s'entremêle (essai du 17/12/2026). Il reste en service, en plus
# de ce journal, parce qu'il garde la trace d'un échec de démarrage d'avant le chargement de l'autoload (pilote
# graphique, pck, script préchargé), seule trace d'un exécutable sans console. Chargé d'office (autoload) avant la
# scène principale, ce nœud ajoute un Logger qui écrit user://logs/<application>_<date>_<heure>_<pid>.log : print
# (préfixe PHILEAS des modules), erreurs et avertissements du moteur et des scripts, avec leur pile d'appels. Les
# lignes du moteur d'avant son chargement restent sur la sortie standard et dans le godot.log. Ce journal par
# application est la référence pour dater un incident.
extends Node

const Applications := preload("res://poste/applications.gd")
const Arguments := preload("res://poste/arguments.gd")

const DOSSIER := "user://logs"
## Fichiers gardés par application, le nouveau compris (ESTIME : une séance d'essai lance chaque application quelques
## fois, relances comprises ; 10 garde la séance en cours et la précédente). Le ménage ne vise que <application>_*.log :
## les godot*.log du moteur ne sont pas touchés.
const GARDES := 10

var _ecrivain: Ecrivain


## Écrit chaque message dans un fichier ; appelé depuis n'importe quel thread (verrou), jamais de print ici.
class Ecrivain extends Logger:
	const TYPES := ["ERROR", "WARNING", "SCRIPT ERROR", "SHADER ERROR"]
	var chemin := ""
	var _fichier: FileAccess
	var _verrou := Mutex.new()
	var _vider_toujours := false

	func _init(dossier: String, application: String, gardes: int) -> void:
		DirAccess.make_dir_recursive_absolute(dossier)
		var prefixe := application + "_"
		var anciens := Array(DirAccess.get_files_at(dossier)).filter(func(f: String) -> bool:
			return f.begins_with(prefixe) and f.ends_with(".log"))
		anciens.sort()                     # date et heure dans le nom : ordre chronologique
		for i in maxi(anciens.size() - (gardes - 1), 0):
			DirAccess.remove_absolute(dossier.path_join(anciens[i]))   # ouvert par un autre processus : gardé
		var instant := Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_")
		chemin = dossier.path_join("%s%s_%d.log" % [prefixe, instant, OS.get_process_id()])
		_fichier = FileAccess.open(chemin, FileAccess.WRITE)
		# Même vidage que le journal de Godot : à chaque ligne si la sortie standard l'est (project.godot).
		_vider_toujours = bool(ProjectSettings.get_setting("application/run/flush_stdout_on_print", false))

	func _log_message(message: String, error: bool) -> void:
		_ecrire(message, error)

	func _log_error(function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool,
			error_type: int, script_backtraces: Array[ScriptBacktrace]) -> void:
		var texte := "%s: %s\n   at: %s (%s:%d)\n" % [TYPES[clampi(error_type, 0, TYPES.size() - 1)],
				rationale if not rationale.is_empty() else code, function, file, line]
		for pile in script_backtraces:
			texte += pile.format(3) + "\n"
		_ecrire(texte, true)

	func _ecrire(texte: String, erreur: bool) -> void:
		_verrou.lock()
		if _fichier != null:
			_fichier.store_string(texte if texte.ends_with("\n") else texte + "\n")
			if erreur or _vider_toujours:
				_fichier.flush()
		_verrou.unlock()

	func fermer() -> void:
		_verrou.lock()
		if _fichier != null:
			_fichier.close()
			_fichier = null
		_verrou.unlock()


func _init() -> void:
	_ecrivain = Ecrivain.new(DOSSIER, nom_application(), GARDES)
	OS.add_logger(_ecrivain)


func _exit_tree() -> void:
	OS.remove_logger(_ecrivain)
	_ecrivain.fermer()


## Nom du fichier : application de l'exécutable (ou --application), « instructeur » pour le poste instructeur,
## « phileas » pour le projet ouvert sans application.
static func nom_application() -> String:
	if OS.has_feature("instructeur") or Array(OS.get_cmdline_args()).any(func(a: String) -> bool:
			return a.ends_with("instructeur.tscn")):
		return "instructeur"
	var arguments := Arguments.new()
	arguments.lire(OS.get_cmdline_user_args())
	var application := Applications.courante(arguments.application)
	return application if not application.is_empty() else "phileas"
