# ETDEL © 2026 — outil hors jeu : essai court de la prise d'un navire sur la carte du poste instructeur
#
#   godot --headless --path phileas --script res://outils/verifier_prise_navire.gd
#
# Prise sous le pointeur (coque, rayon minimal, le plus proche), seuil du glissé, clic sans glissé qui ne déplace rien,
# glissé qui part une seule fois au relâchement, mode inactif prioritaire, relâchement manqué. Sortie 0 si tout passe.
extends SceneTree

const PriseNavire := preload("res://instructeur/prise_navire.gd")

var _echecs := 0
var _choisis: Array[String] = []
var _finis: Array = []
var _actif := true
var _courant := ""
var _decalage := Vector2.ZERO


func _verifier(condition: bool, titre: String) -> void:
	print(("ok   " if condition else "ECHEC ") + titre)
	if not condition:
		_echecs += 1


func _bouton(pos: Vector2, appuye: bool) -> InputEventMouseButton:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = appuye
	e.position = pos
	return e


func _mouvement(pos: Vector2, masque := MOUSE_BUTTON_MASK_LEFT) -> InputEventMouseMotion:
	var e := InputEventMouseMotion.new()
	e.position = pos
	e.button_mask = masque
	return e


func _init() -> void:
	# Plan (n, e) -> écran (e, -n) × 0,1 px/m : 100 m = 10 px ; cap 90° (vers l'Est) = vers la droite de l'écran.
	var prise := PriseNavire.new()
	prise.actif = func() -> bool: return _actif
	prise.navires = func() -> Array:
		return [{"nom": "A", "n": 0.0, "e": 0.0, "cap": PI / 2.0, "lpp": 3000.0},     # 300 px de long
				{"nom": "B", "n": 0.0, "e": 0.0, "cap": PI / 2.0, "lpp": 3000.0},    # sur A
				{"nom": "C", "n": -1000.0, "e": 5000.0, "cap": 0.0, "lpp": 0.0}]     # inconnu : rayon minimal
	prise.plan_vers_ecran = func(p: Vector2) -> Vector2: return Vector2(p.y, -p.x) * 0.1 + _decalage
	prise.ecran_vers_plan = func(px: Vector2) -> Vector2:
		var q := px - _decalage
		return Vector2(-q.y, q.x) * 10.0
	prise.echelle = func() -> float: return 0.1
	prise.courant = func() -> String: return _courant
	prise.choisi = func(nom: String) -> void:
		_choisis.append(nom)
		_decalage = Vector2(30.0, 0.0)             # comme un changement de page : la carte se recentre
	prise.fini = func(nom: String, plan: Vector2) -> void: _finis.append([nom, plan])

	_verifier(prise.navire_sous(Vector2(100.0, 0.0)) == "A", "pointeur sur la coque : navire pris (A, premier à égalité)")
	_verifier(prise.navire_sous(Vector2(0.0, 11.0)) == "A", "juste à côté de la coque (11 px) : pris")
	_verifier(prise.navire_sous(Vector2(0.0, 40.0)) == "", "loin de la coque : rien")
	_verifier(prise.navire_sous(Vector2(500.0, 100.0)) == "C", "navire de longueur inconnue : rayon minimal")
	_verifier(prise.navire_sous(Vector2(511.0, 100.0)) == "C", "rayon minimal : 11 px pris")
	_verifier(prise.navire_sous(Vector2(530.0, 100.0)) == "", "rayon minimal : 30 px non pris")

	_courant = "B"
	_verifier(prise.navire_sous(Vector2(100.0, 0.0)) == "B", "deux navires l'un sur l'autre : le navire choisi d'abord")
	_courant = ""

	# Clic sans glissé : choisit, ne déplace rien.
	_verifier(prise.souris(_bouton(Vector2(500.0, 100.0), true)), "appui sur un navire : événement pris")
	_verifier(_choisis.is_empty(), "appui : rien ne change encore (ni choix ni page)")
	prise.souris(_mouvement(Vector2(502.0, 101.0)))
	prise.souris(_bouton(Vector2(502.0, 101.0), false))
	_verifier(_choisis == ["C"], "clic simple : navire choisi au relâchement")
	_verifier(_finis.is_empty(), "clic sans glissé (sous le seuil) : aucun déplacement")
	_decalage = Vector2.ZERO

	# Glissé : ne part qu'au relâchement, une fois, à la position du pointeur.
	prise.souris(_bouton(Vector2(500.0, 100.0), true))
	var pris := prise.souris(_mouvement(Vector2(520.0, 100.0)))
	prise.souris(_mouvement(Vector2(560.0, 140.0)))
	_verifier(pris and _finis.is_empty(), "glissé en cours : rien envoyé")
	_verifier(_choisis.size() == 1, "glissé en cours : toujours pas de choix")
	prise.souris(_bouton(Vector2(560.0, 140.0), false))
	_verifier(_finis.size() == 1 and _finis[0][0] == "C", "glissé relâché : un seul envoi, bon navire")
	_verifier(_finis[0][1].is_equal_approx(Vector2(-1400.0, 5600.0)), "glissé relâché : position du pointeur en plan, indépendante du recentrage de la page")
	_verifier(_choisis.size() == 2 and _choisis[1] == "C", "glissé relâché : choisi après l'envoi")
	_decalage = Vector2.ZERO

	# Hors d'un navire : non pris (panoramique de la carte), aucun choix.
	_choisis.clear()
	_verifier(not prise.souris(_bouton(Vector2(0.0, 300.0), true)), "appui dans l'eau : non pris (panoramique)")
	_verifier(not prise.souris(_mouvement(Vector2(30.0, 300.0))), "mouvement après appui dans l'eau : non pris")
	_verifier(not prise.souris(_bouton(Vector2(30.0, 300.0), false)), "relâchement après appui dans l'eau : non pris")
	_verifier(_choisis.is_empty() and _finis.size() == 1, "appui dans l'eau : rien choisi, rien déplacé")

	# Mode armé (actif faux) : rien n'est pris.
	_actif = false
	_verifier(not prise.souris(_bouton(Vector2(500.0, 100.0), true)), "mode armé ou exercice en cours : non pris")
	_verifier(_choisis.is_empty(), "mode armé : rien choisi")
	_actif = true

	# Relâchement manqué : mouvement sans bouton enfoncé abandonne, rien n'est envoyé.
	prise.souris(_bouton(Vector2(500.0, 100.0), true))
	prise.souris(_mouvement(Vector2(560.0, 100.0)))
	prise.souris(_mouvement(Vector2(600.0, 100.0), 0))
	prise.souris(_bouton(Vector2(600.0, 100.0), false))
	_verifier(_finis.size() == 1, "relâchement manqué : abandon, rien envoyé")

	prise.free()
	quit(0 if _echecs == 0 else 1)
