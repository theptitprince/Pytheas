# ETDEL © 2026 — Phileas ECDIS : parcours à la souris rejoué par des événements d'entrée simulés (essais, captures)
#
# --ecdis-essai souris=<actions> : actions séparées par « ; », arguments par « : », coordonnées en pixels de la fenêtre.
#   p:<s>                  pause
#   c:x:y / d:x:y          clic gauche / droit (appui puis relâchement) ; ci / di : sur place
#   a:x:y / r:x:y          appui gauche / relâchement gauche seuls
#   m:x:y / mr:dx:dy       déplacement absolu / relatif (bouton gauche tenu s'il est appuyé)
#   g:x0:y0:x1:y1[:n]      glisser (appui, n déplacements, relâchement) ; gr:dx:dy[:n] : depuis la position actuelle
#   w:x:y:n[:f]            n crans de molette au point x, y (n > 0 vers le haut, n < 0 vers le bas) ; f : factor (pavé tactile)
#   b:<texte>[:droit]      clic au centre du contrôle visible le plus haut qui porte ce texte (bouton, étiquette ;
#                          « texte* » : texte qui commence ainsi)
#   bm:<texte>             comme b, dans le Main Menu seulement
#   l:<texte>              entrée d'une liste ouverte (menu contextuel, CID…) choisie au clavier (mise en avant, Entrée)
#   t:<texte>              texte tapé (touches)
#   k:<touche>             touche (nom Godot : Enter, Escape…)
#   s:<nom>                capture <dossier>/<nom>.png (souris_dossier=<dossier>)
#   e:<nom>                état écrit dans la sortie (ecran.etat_essai())
# Les événements passent par Input.parse_input_event : même chemin que la souris réelle, fenêtres et listes comprises.
extends Node

var ecran: Control
var actions := PackedStringArray()
var dossier := ""
var _appui := 0                              # masque des boutons tenus
var _pos := Vector2.ZERO


func _ready() -> void:
	_jouer.call_deferred()


func _jouer() -> void:
	for action in actions:
		var a := action.split(":")
		match a[0]:
			"p":
				await get_tree().create_timer(a[1].to_float()).timeout
			"c", "d", "ci", "di":
				var bouton := MOUSE_BUTTON_LEFT if a[0].begins_with("c") else MOUSE_BUTTON_RIGHT
				if a.size() > 2:
					await _bouger(_point(a, 1))
				await _bouton(bouton, true)
				await _bouton(bouton, false)
			"a", "r":
				await _bouger(_point(a, 1))
				await _bouton(MOUSE_BUTTON_LEFT, a[0] == "a")
			"m":
				await _bouger(_point(a, 1))
			"mr":
				await _bouger(_pos + _point(a, 1))
			"w":
				var cran := MOUSE_BUTTON_WHEEL_UP if a[3].to_int() > 0 else MOUSE_BUTTON_WHEEL_DOWN
				for i in absi(a[3].to_int()):
					await _bouger(_point(a, 1))
					for appui in [true, false]:
						var b := InputEventMouseButton.new()
						b.button_index = cran
						b.pressed = appui
						b.position = _pos
						b.global_position = _pos
						if a.size() > 4:
							b.factor = a[4].to_float()
						Input.parse_input_event(b)
						await _image()
			"g", "gr":
				var debut := _point(a, 1) if a[0] == "g" else _pos
				var fin := _point(a, 3) if a[0] == "g" else _pos + _point(a, 1)
				var n := a[5 if a[0] == "g" else 3].to_int() if a.size() > (5 if a[0] == "g" else 3) else 12
				await _bouger(debut)
				await _bouton(MOUSE_BUTTON_LEFT, true)
				for i in n:
					await _bouger(debut.lerp(fin, float(i + 1) / n))
				await _bouton(MOUSE_BUTTON_LEFT, false)
			"b", "bm":
				var c := _controle(a[1], ecran.get("_menu") if a[0] == "bm" else null)
				if c == null:
					print("PHILEAS ECDIS souris : « %s » introuvable" % a[1])
					continue
				var p := get_tree().root.get_final_transform() * c.get_global_transform_with_canvas() * (c.size * 0.5)
				print("PHILEAS ECDIS souris : « %s » en %d, %d" % [a[1], p.x, p.y])
				var bouton := MOUSE_BUTTON_RIGHT if a.size() > 2 and a[2] == "droit" else MOUSE_BUTTON_LEFT
				await _bouger(p)
				await _bouton(bouton, true)
				await _bouton(bouton, false)
			"l":
				# Entrée d'une liste ouverte (PopupMenu) : mise en avant puis touche Entrée, comme au clavier.
				var trouve := false
				for m: PopupMenu in get_tree().root.find_children("*", "PopupMenu", true, false):
					if not m.visible:
						continue
					for i in m.item_count:
						if m.get_item_text(i) == a[1]:
							m.set_focused_item(i)
							await _image()
							for appui in [true, false]:
								var k := InputEventKey.new()
								k.keycode = KEY_ENTER
								k.pressed = appui
								Input.parse_input_event(k)
								await _image()
							trouve = true
							break
					if trouve:
						break
				print("PHILEAS ECDIS souris : entrée « %s » %s" % [a[1], "choisie" if trouve else "introuvable"])
			"t":
				for car in a[1]:
					var k := InputEventKey.new()
					k.unicode = car.unicode_at(0)
					k.pressed = true
					Input.parse_input_event(k)
					await _image()
			"k":
				for appui in [true, false]:
					var k := InputEventKey.new()
					k.keycode = OS.find_keycode_from_string(a[1])
					k.pressed = appui
					Input.parse_input_event(k)
					await _image()
			"s":
				await RenderingServer.frame_post_draw
				var chemin := dossier.path_join(a[1] + ".png")
				DirAccess.make_dir_recursive_absolute(dossier)
				var erreur := get_viewport().get_texture().get_image().save_png(chemin)
				print("PHILEAS ECDIS souris : capture %s (%d)" % [chemin, erreur])
			"e":
				print("PHILEAS ECDIS souris %s : %s" % [a[1], ecran.etat_essai()])
	print("PHILEAS ECDIS souris : parcours fini")


func _point(a: PackedStringArray, i: int) -> Vector2:
	return Vector2(a[i].to_float(), a[i + 1].to_float())


func _bouger(p: Vector2) -> void:
	var m := InputEventMouseMotion.new()
	m.position = p
	m.global_position = p
	m.relative = p - _pos
	m.button_mask = _appui
	_pos = p
	Input.parse_input_event(m)
	await _image()


func _bouton(bouton: MouseButton, appui: bool) -> void:
	var b := InputEventMouseButton.new()
	b.button_index = bouton
	b.pressed = appui
	b.position = _pos
	b.global_position = _pos
	var masque := 1 << (bouton - 1)
	_appui = (_appui | masque) if appui else (_appui & ~masque)
	b.button_mask = _appui
	Input.parse_input_event(b)
	await _image()


func _image() -> void:
	await get_tree().process_frame
	await get_tree().process_frame


## Contrôle visible le plus haut (dernier dans l'ordre de dessin) dont le texte est `texte`.
func _controle(texte: String, n: Node = null) -> Control:
	n = ecran if n == null else n
	if n is CanvasItem and not (n as CanvasItem).is_visible_in_tree():
		return null
	var t := str(n.get("text")) if n is BaseButton or n is Label else ""
	var trouve: Control = n if not t.is_empty() and (t == texte or (texte.ends_with("*") and
			t.begins_with(texte.trim_suffix("*")))) else null
	for enfant in n.get_children():
		var dessous := _controle(texte, enfant)
		if dessous != null:
			trouve = dessous
	return trouve
