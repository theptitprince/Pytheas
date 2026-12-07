# ETDEL © 2026 — poste instructeur : prise d'un navire de la préparation sur la carte (clic : le choisit ; glissé : le déplace)
#
# Couche de la carte 2D (Carte2D.ajouter_couche), branchée à la fin de la chaîne de Carte2D.intercepteur_souris : les
# modes armés (placement d'un PNJ, traçage, dessin d'une zone) et l'éditeur de route passent avant et gardent leurs clics.
# Bouton gauche enfoncé sur un navire (coque à l'échelle, rayon minimal en px) : au-delà de SEUIL px de déplacement il
# suit le pointeur (silhouette fantôme) ; au relâchement sa position part, une seule fois (`fini`), puis il devient le
# navire choisi (`choisi`, qui peut changer de page), glissé ou non.
# Hors d'un navire l'événement n'est pas pris : panoramique et zoom de la carte inchangés. Aucune physique.
extends Control

const SEUIL := 4.0                     # px : en deçà, un clic ne déplace pas (même valeur que l'éditeur de route)
const RAYON_MIN := 12.0                # px : zone de prise minimale, carte dézoomée
const DEMI_LARGEUR := 0.08             # × Lpp ; ESTIME : largeur ≈ 0,16 Lpp pour un navire de commerce (rapport L/B de 6 à 7)

var actif := Callable()                # () -> bool : la préparation se prend (pas de mode armé, pas d'exercice en cours)
var navires := Callable()              # () -> Array de {nom, n, e, cap (rad), lpp (m)}
var plan_vers_ecran := Callable()      # (Vector2 n,e) -> Vector2 px
var ecran_vers_plan := Callable()      # (Vector2 px) -> Vector2 n,e
var echelle := Callable()              # () -> px par m
var choisi := Callable()               # (nom) : devient le navire choisi
var courant := Callable()              # () -> nom du navire déjà choisi : pris d'abord s'il est sous le pointeur
var fini := Callable()                 # (nom, Vector2 n,e) : glissé relâché

var _nom := ""
var _depart := Vector2.ZERO
var _glisse := false
var _pointeur := Vector2.ZERO


## Nom du navire sous le pointeur `px` ("" : aucun) ; le navire déjà choisi d'abord, sinon le plus proche de la coque, puis du centre.
func navire_sous(px: Vector2) -> String:
	var meilleur := ""
	var meilleure := INF
	var k: float = echelle.call()
	var portee := 100.0 / maxf(k, 1e-9)        # m qui donnent 100 px (1 m se perd à l'arrondi aux petites échelles)
	for nv: Dictionary in navires.call():
		var o: Vector2 = plan_vers_ecran.call(Vector2(nv["n"], nv["e"]))
		var avant: Vector2 = plan_vers_ecran.call(Vector2(float(nv["n"]) + portee * cos(float(nv["cap"])), float(nv["e"]) + portee * sin(float(nv["cap"]))))
		if (avant - o).is_zero_approx():       # direction perdue à l'arrondi
			continue
		var axe := (avant - o).normalized()
		var demi := maxf(0.5 * float(nv["lpp"]) * k, 0.0)
		var d_coque := px.distance_to(Geometry2D.get_closest_point_to_segment(px, o - axe * demi, o + axe * demi))
		if d_coque > maxf(RAYON_MIN, DEMI_LARGEUR * float(nv["lpp"]) * k):
			continue
		var cle := d_coque + 0.001 * px.distance_to(o)
		if nv["nom"] == courant.call():
			cle -= 1.0e6                       # navire déjà choisi : repris d'abord (un navire posé sur un autre)
		if cle < meilleure:
			meilleure = cle
			meilleur = str(nv["nom"])
	return meilleur


## Événement de souris de la carte ; vrai s'il est pris (la carte ne le traite pas).
func souris(event: InputEventMouse) -> bool:
	if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
		var bouton := event as InputEventMouseButton
		if bouton.pressed:
			_nom = ""
			if not bool(actif.call()):
				return false
			_nom = navire_sous(bouton.position)
			if _nom.is_empty():
				return false
			_depart = bouton.position
			_glisse = false
			return true
		if _nom.is_empty():
			return false
		var nom := _nom
		var deplace := _glisse
		_nom = ""
		_glisse = false
		queue_redraw()
		if deplace:                            # position lue avant tout changement de page (la carte peut se recentrer)
			fini.call(nom, ecran_vers_plan.call(bouton.position))
		choisi.call(nom)                       # choix et page au relâchement seulement : la carte ne bouge pas pendant le geste
		return true
	if event is InputEventMouseMotion and not _nom.is_empty():
		var mouvement := event as InputEventMouseMotion
		if not (mouvement.button_mask & MOUSE_BUTTON_MASK_LEFT):   # relâchement manqué : on abandonne, rien n'est envoyé
			_nom = ""
			_glisse = false
			queue_redraw()
			return false
		if _glisse or mouvement.position.distance_to(_depart) >= SEUIL:
			_glisse = true
			_pointeur = mouvement.position
			queue_redraw()
		return _glisse
	return false


func _draw() -> void:
	if not _glisse:
		return
	for nv: Dictionary in navires.call():
		if nv["nom"] == _nom:
			var k: float = echelle.call()
			var portee := 100.0 / maxf(k, 1e-9)
			var o: Vector2 = plan_vers_ecran.call(Vector2(nv["n"], nv["e"]))
			var avant: Vector2 = plan_vers_ecran.call(Vector2(float(nv["n"]) + portee * cos(float(nv["cap"])), float(nv["e"]) + portee * sin(float(nv["cap"]))))
			if (avant - o).is_zero_approx():
				return
			var axe := (avant - o).normalized()
			var demi := maxf(0.5 * float(nv["lpp"]) * k, RAYON_MIN)
			var couleur := Color(1.0, 0.75, 0.2, 0.9)   # ambre : fantôme, pas la vérité publiée
			draw_line(_pointeur - axe * demi, _pointeur + axe * demi, couleur, 3.0, true)
			draw_circle(_pointeur, 4.0, couleur)
			return
