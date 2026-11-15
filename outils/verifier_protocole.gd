# ETDEL © 2026 — outil hors jeu : relecture des trames d'exemple du protocole par reseau/protocole.gd
#
#   godot --headless --path phileas --script res://outils/verifier_protocole.gd -- <Pytheas>/pytheas/commun/exemples_protocole
#
# Le jeu de trames est celui de Pytheas, lu dans son dossier, jamais copié (PROTOCOLE_RESEAU.md § 11) : chaque trame
# valide (*.json : « trame », « lu ») doit donner la forme canonique « lu », à l'identique (nombres au bit près) ; chaque
# trame invalide (invalides/*.json) doit être refusée. Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Protocole := preload("res://reseau/protocole.gd")
const JsonStrict := preload("res://reseau/json_strict.gd")


func _init() -> void:
	var arguments := OS.get_cmdline_user_args()
	quit(0 if arguments.size() == 1 and _verifier(arguments[0]) else 1)


## Égalité de deux valeurs JSON ; les nombres se comparent en flottants (la forme canonique n'a que des flottants).
static func _egal(a: Variant, b: Variant) -> bool:
	if Protocole.est_nombre(a) and Protocole.est_nombre(b):
		return float(a) == float(b)
	if typeof(a) != typeof(b):
		return false
	if typeof(a) == TYPE_DICTIONARY:
		if a.size() != b.size():
			return false
		for cle: Variant in a:
			if not b.has(cle) or not _egal(a[cle], b[cle]):
				return false
		return true
	if typeof(a) == TYPE_ARRAY:
		if a.size() != b.size():
			return false
		for i: int in a.size():
			if not _egal(a[i], b[i]):
				return false
		return true
	return a == b


## Cas d'un dossier (objet JSON par fichier), ou {} avec un message si le fichier est illisible.
static func _cas(chemin: String) -> Dictionary:
	var cas: Variant = JsonStrict.new().lire(FileAccess.get_file_as_bytes(chemin), Protocole.IMBRICATION_MAX)
	if typeof(cas) != TYPE_DICTIONARY or typeof(cas.get("trame")) != TYPE_STRING:
		print("verifier_protocole : %s illisible" % chemin)
		return {}
	return cas


func _verifier(dossier: String) -> bool:
	var valides := 0
	var refusees := 0
	var fautes := 0
	for nom in DirAccess.get_files_at(dossier):
		if nom.get_extension() != "json":
			continue
		var cas := _cas(dossier.path_join(nom))
		var l := Protocole.Lecteur.new()
		var lu := Protocole.lire_message(str(cas.get("trame", "")).to_utf8_buffer(), l)
		if cas.is_empty() or not l.valide() or not _egal(lu, cas.get("lu")):
			fautes += 1
			print("verifier_protocole : %s : %s" % [nom, l.erreur if not l.valide() else "forme canonique différente"])
		else:
			valides += 1
	for nom in DirAccess.get_files_at(dossier.path_join("invalides")):
		if nom.get_extension() != "json":
			continue
		var cas := _cas(dossier.path_join("invalides").path_join(nom))
		var l := Protocole.Lecteur.new()
		Protocole.lire_message(str(cas.get("trame", "")).to_utf8_buffer(), l)
		if cas.is_empty() or l.valide():
			fautes += 1
			print("verifier_protocole : invalides/%s : trame acceptée" % nom)
		else:
			refusees += 1
	var juste := fautes == 0 and valides > 0 and refusees > 0
	print("verifier_protocole : %d trames valides relues à l'identique, %d trames invalides refusées, %d fautes ; %s"
			% [valides, refusees, fautes, "conforme" if juste else "ECHEC"])
	return juste
