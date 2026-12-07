# ETDEL © 2026 — outil hors jeu : essai court des cabines nommées d'office du poste instructeur
#
#   godot --headless --path phileas --script res://outils/verifier_cabines_instructeur.gd
#
# Trois navires ajoutés sur une préparation vide (cabines Cabine 1, 2, 3 distinctes, tous joués), noms d'office sans
# collision, tri naturel (Cabine 2 avant Cabine 10), échange de cabines. Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Configurateur := preload("res://instructeur/configurateur/configurateur.gd")

var _echecs := 0


class CarteBidon extends Carte2D:
	func centre_plan() -> Vector2:
		return Vector2(1000.0, 2000.0)


class PosteBidon extends PosteInstructeur:
	var notes: Array[String] = []

	func preparation_modifiable() -> bool:
		return true

	func envoyer_preparation() -> int:
		return 0

	func _rafraichir() -> void:
		pass

	func notifier(texte: String) -> void:
		notes.append(texte)


func _verifier(condition: bool, titre: String) -> void:
	print(("ok   " if condition else "ECHEC ") + titre)
	if not condition:
		_echecs += 1


func _cabines() -> Array:
	return (_p.preparation["navires"] as Array).map(func(nv: Dictionary) -> String: return nv["cabine"])


var _p: PosteBidon


func _initialize() -> void:
	_p = PosteBidon.new()
	_p.configurateur = Configurateur.new()
	_p.carte = CarteBidon.new()
	_p._cabine = OptionButton.new()
	_p._cap = SpinBox.new()
	_p._vitesse = SpinBox.new()
	_p.salle = Protocole.Salle.new()
	_p.preparation = {"navires": []}
	for i in 3:
		_p.ajouter_navire("kvlcc2")
	_verifier(_cabines() == ["Cabine 1", "Cabine 2", "Cabine 3"], "trois navires, cabines distinctes : %s" % [_cabines()])
	_verifier((_p.preparation["navires"] as Array).all(func(nv: Dictionary) -> bool: return not str(nv["cabine"]).is_empty()),
			"aucun navire sans cabine")
	_verifier(_p.notes.size() == 2 and "en attente de cabine (Cabine 2)" in _p.notes[0], "notifications d'office : %s" % [_p.notes])
	# Pose : décalée vers l'Est (e), 2 × 300 m (longueur par défaut) d'écart entre navires, même n.
	var es: Array = (_p.preparation["navires"] as Array).map(func(nv: Dictionary) -> float: return nv["e"])
	_verifier(is_equal_approx(es[1] - es[0], 600.0) and is_equal_approx(es[2] - es[1], 600.0) and 			(_p.preparation["navires"] as Array).all(func(nv: Dictionary) -> bool: return is_equal_approx(nv["n"], 1000.0)),
			"navires ajoutés de suite : décalés vers l'Est, écart suffisant : %s" % [es])
	var libre := _p._pose_libre(Vector2(1000.0, 2000.0), "kvlcc2")
	_verifier(is_equal_approx(libre.y, 3800.0), "pose : premier point libre %s" % [libre])
	# Dépôt refusé : le navire revient, motif notifié ; accepté : il reste.
	var nv1: Dictionary = (_p.preparation["navires"] as Array)[0]
	_p._depot = {"nom": nv1["nom"], "avant": Vector2(1000.0, 2000.0), "apres": Vector2(5.0, 6.0)}
	nv1["n"] = 5.0
	nv1["e"] = 6.0
	var publiee := Protocole.Salle.new()
	publiee.preparation = Protocole.Preparation.new()
	var pn := Protocole.NavirePrepare.new()
	pn.nom = nv1["nom"]
	pn.n = 5.0
	pn.e = 6.0
	pn.motif = "contact au départ"
	publiee.preparation.navires.append(pn)
	_p.notes.clear()
	_p._verifier_depot(publiee)
	_verifier(nv1["n"] == 1000.0 and nv1["e"] == 2000.0 and _p.notes.size() == 1 and _p.notes[0].begins_with("Déplacement annulé : contact") 			and "contact au départ" in _p.notes[0], "dépôt refusé : retour à la position d'avant, motif notifié : %s" % [_p.notes])
	nv1["n"] = 5.0
	nv1["e"] = 6.0
	pn.motif = ""
	_p._depot = {"nom": nv1["nom"], "avant": Vector2(1000.0, 2000.0), "apres": Vector2(5.0, 6.0)}
	_p._verifier_depot(publiee)
	_verifier(nv1["n"] == 5.0 and _p._depot.is_empty(), "dépôt accepté : le navire reste")
	nv1["n"] = 1000.0
	nv1["e"] = 2000.0
	# Échange : le troisième prend Cabine 1, le premier prend Cabine 3.
	_p.navire_choisi = (_p.preparation["navires"] as Array)[2]["nom"]
	_p._remplir_cabines("Cabine 3")
	_p._cabine.select(1)
	_p._changer_navire()
	_verifier(_cabines() == ["Cabine 3", "Cabine 2", "Cabine 1"], "échange : %s" % [_cabines()])
	# Collision : « Cabine 2 » prise par un navire, « Cabine 10 » dans le configurateur.
	_p.configurateur.etat = {"cabines": [{"cabine": "Cabine 10"}, {"cabine": "Cabine 4"}]}
	var noms := _p.noms_cabines()
	_verifier(noms == ["Cabine 1", "Cabine 2", "Cabine 3", "Cabine 4", "Cabine 10"], "tri naturel : %s" % [noms])
	_p.ajouter_navire("kvlcc2")
	_verifier(_cabines()[2] == "Cabine 1" and _cabines()[3] == "Cabine 4", "cabine du configurateur prise avant l'office : %s" % [_cabines()])
	_p.ajouter_navire("kvlcc2")
	_verifier(_cabines()[4] == "Cabine 10", "puis Cabine 10 : %s" % [_cabines()])
	_p.ajouter_navire("kvlcc2")
	_verifier(_cabines()[5] == "Cabine 5", "puis nom d'office neuf : %s" % [_cabines()])
	quit(1 if _echecs > 0 else 0)
