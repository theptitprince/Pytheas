# ETDEL © 2026 — base des instruments de la cabine : contrat, mise à l'échelle, interrupteur, cibles tactiles
#
# J9a (0.16.0). Chaque instrument (instrument_<nom>.gd, `const INSTRUMENT := "<nom>"`) étend ce script et se dessine
# seul dans son rectangle, dans le langage visuel d'OpenBridge (style_openbridge.gd, palette nuit). Contrat suivi par
# le conning et le poste (document d'interfaces J9a, § 7) :
#   var description: Protocole.DescriptionNavire ; var etat: Protocole.EtatNavire
#   var envoyer_afficheur := Callable()   # (INSTRUMENT, marche: bool), posée par le poste
#   var envoyer_ais := Callable()         # transpondeur AIS seulement : (en_service: bool, statut: int)
#   func afficher_navire(description) ; func afficher_etat(etat_navire)
#   func en_marche() -> bool ; func alarme_active() -> bool ; func alarme_a_acquitter() -> bool
#   func acquitter_alarmes()
# « On joue le vrai » : l'instrument ne montre que ses mesures (etat.mesures[INSTRUMENT], SI et radians, converties
# pour l'affichage) ; mesure absente ou NAN : tirets. Interrupteur marche/arrêt de l'afficheur (bouton rond en haut à
# droite) : éteint, écran noir et rien d'autre que l'interrupteur, pas d'alarme ; l'ordre part par envoyer_afficheur et
# l'état revient par etat.afficheurs (bord qui clignote tant que l'ordre n'est pas publié). Instrument hors service sur
# le navire (absent de etat.instruments) : écran noir, interrupteur terne et sans effet. Aucun texte d'aide.
# Mise à l'échelle : le côté court du rectangle vaut COTE_REFERENCE px de référence (moins pour un rectangle allongé :
# cote_reference) ; la disposition suit la forme du rectangle (bande, paysage, portrait), du téléphone au grand écran.
# Texte dessiné à la taille d'écran (net).
# Cibles tactiles : au moins CIBLE_MIN px d'écran (agrandies au toucher si l'instrument est très petit).
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Style := preload("res://poste/instruments/style_openbridge.gd")
const Unites := preload("res://socle/unites.gd")

const COTE_REFERENCE := 440.0              # px de référence sur le côté court (rectangle presque carré)
const COTE_REFERENCE_BANDE := 300.0        # px de référence sur le côté court d'une bande (rapport ≥ RAPPORT_BANDE)
const RAPPORT_BANDE := 3.0
const ECHELLE_MIN := 0.2
const ECHELLE_MAX := 4.0
const CIBLE_MIN := 40.0                    # px d'écran, cible tactile
const HAUT_ENTETE := 56.0                  # px de référence : titre et interrupteur
const COTE_INTERRUPTEUR := 44.0
const MARGE := 12.0
const ECART := 8.0
const DELAI_ATTENTE := 3.0                 # s : au-delà, un ordre non publié n'est plus montré en attente
const PERIODE_ATTENTE := 0.15              # s, clignotement d'un ordre en attente
const REDESSINS_PAR_SECONDE := 10.0

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
## Posée par le poste : envoyer_afficheur.call(INSTRUMENT, marche) (interrupteur de l'afficheur).
var envoyer_afficheur := Callable()
## Posée par le poste (transpondeur AIS seulement) : envoyer_ais.call(en_service, statut).
var envoyer_ais := Callable()

var _nom := ""
var _e := 1.0
var _reference := Vector2(COTE_REFERENCE, COTE_REFERENCE)
var _cibles: Array[Dictionary] = []
var _marche_demandee: Variant = null       # bool : ordre de l'interrupteur envoyé, pas encore publié
var _instant_marche := 0.0
var _attente_redessin := 0.0


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true


## Nom de l'instrument (constante INSTRUMENT du script de l'instrument).
func nom_instrument() -> String:
	if _nom.is_empty():
		var script := get_script() as Script
		if script != null:
			_nom = str(script.get_script_constant_map().get("INSTRUMENT", ""))
	return _nom


# --- Contrat ---------------------------------------------------------------------------------------------------------

func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	description = nouvelle
	queue_redraw()


func afficher_etat(etat_navire: Protocole.EtatNavire) -> void:
	etat = etat_navire
	if _marche_demandee != null and en_marche() == bool(_marche_demandee):
		_marche_demandee = null
	apres_etat()
	queue_redraw()


## Afficheur allumé (interrupteur) : absent de etat.afficheurs, ou vrai.
func en_marche() -> bool:
	return etat == null or bool(etat.afficheurs.get(nom_instrument(), true))


## Instrument installé et en service sur le navire (sans état reçu : supposé en service).
func en_service() -> bool:
	return etat == null or etat.instruments.has(nom_instrument())


func alarme_active() -> bool:
	return false


func alarme_a_acquitter() -> bool:
	return false


func acquitter_alarmes() -> void:
	pass


# --- Mesures -----------------------------------------------------------------------------------------------------

## Mesure `cle` de l'instrument (SI, rad) ; NAN si elle est absente, nulle (sans objet) ou non numérique.
func mesure(cle: String) -> float:
	if etat == null or not en_service():
		return NAN
	var grandeurs: Variant = etat.mesures.get(nom_instrument())
	if typeof(grandeurs) != TYPE_DICTIONARY:
		return NAN
	var valeur: Variant = (grandeurs as Dictionary).get(cle)
	if typeof(valeur) == TYPE_FLOAT or typeof(valeur) == TYPE_INT:
		return float(valeur)
	return NAN


## À redéfinir : après chaque état reçu (mémoires de l'instrument : gîte maximale…).
func apres_etat() -> void:
	pass


# --- Interrupteur ----------------------------------------------------------------------------------------------------

## Interrupteur de l'afficheur : demande l'état contraire de l'état publié (ou de l'ordre en attente).
func basculer_marche() -> void:
	if not en_service() or not envoyer_afficheur.is_valid():
		return
	var voulu := not (bool(_marche_demandee) if marche_en_attente() else en_marche())
	_marche_demandee = voulu
	_instant_marche = _maintenant()
	envoyer_afficheur.call(nom_instrument(), voulu)


## Vrai tant qu'un ordre de l'interrupteur est envoyé et pas encore publié (DELAI_ATTENTE au plus).
func marche_en_attente() -> bool:
	return _marche_demandee != null and _maintenant() - _instant_marche < DELAI_ATTENTE


static func _maintenant() -> float:
	return Time.get_ticks_msec() / 1000.0


## Phase visible du clignotement d'un ordre en attente.
static func clignote() -> bool:
	return fmod(_maintenant(), 2.0 * PERIODE_ATTENTE) < PERIODE_ATTENTE


# --- Dessin ----------------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_attente_redessin -= delta
	if _attente_redessin <= 0.0:
		_attente_redessin = 1.0 / REDESSINS_PAR_SECONDE
		queue_redraw()


## Échelle (px d'écran par px de référence) et taille de référence du dernier dessin.
func echelle() -> float:
	return _e


func reference() -> Vector2:
	return _reference


func _draw() -> void:
	_cibles.clear()
	if size.x <= 1.0 or size.y <= 1.0:
		return
	_e = clampf(minf(size.x, size.y) / cote_reference(size), ECHELLE_MIN, ECHELLE_MAX)
	_reference = size / _e
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(_e, _e))
	var tout := Rect2(Vector2.ZERO, _reference)
	var bouton := Rect2(_reference.x - MARGE - COTE_INTERRUPTEUR, (HAUT_ENTETE - COTE_INTERRUPTEUR) * 0.5,
			COTE_INTERRUPTEUR, COTE_INTERRUPTEUR)
	if not en_service() or not en_marche():
		draw_rect(tout, Style.NOIR)
		var actif := en_service()
		Style.interrupteur(self, bouton, false, marche_en_attente(), clignote(), actif)
		if actif:
			cible(bouton, basculer_marche)
	else:
		draw_rect(tout, Style.SURFACE)
		Style.texte(self, _e, Vector2(MARGE + 4.0, HAUT_ENTETE * 0.5 + Style.TAILLE_TITRE * 0.36), titre(),
				Style.TAILLE_TITRE, Style.TEXTE_SECONDAIRE)
		var largeur_entete := bouton.position.x - MARGE * 2.0 - Style.largeur(self, _e, titre(), Style.TAILLE_TITRE)
		dessiner_entete(Rect2(MARGE * 2.0 + Style.largeur(self, _e, titre(), Style.TAILLE_TITRE) + ECART, 0.0,
				maxf(largeur_entete - ECART * 2.0, 0.0), HAUT_ENTETE))
		Style.interrupteur(self, bouton, true, marche_en_attente(), clignote(), true)
		cible(bouton, basculer_marche)
		draw_line(Vector2(0.0, HAUT_ENTETE), Vector2(_reference.x, HAUT_ENTETE), Style.BORDURE, 1.0)
		dessiner(Rect2(MARGE, HAUT_ENTETE + MARGE, _reference.x - 2.0 * MARGE,
				_reference.y - HAUT_ENTETE - 2.0 * MARGE))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## Côté court du dessin de référence pour un rectangle de taille `taille` : COTE_REFERENCE jusqu'au rapport 1,6, puis
## de moins en moins jusqu'à COTE_REFERENCE_BANDE pour une bande (rapport 3 et plus), pour que le texte et les touches
## d'un instrument allongé (bande sous la vue, téléphone en hauteur) ne deviennent pas minuscules.
static func cote_reference(taille: Vector2) -> float:
	var rapport := maxf(taille.x, taille.y) / maxf(minf(taille.x, taille.y), 1.0)
	return lerpf(COTE_REFERENCE, COTE_REFERENCE_BANDE, clampf((rapport - 1.6) / (RAPPORT_BANDE - 1.6), 0.0, 1.0))


## À redéfinir : titre court de l'instrument (en-tête).
func titre() -> String:
	return nom_instrument().to_upper()


## À redéfinir (facultatif) : indications de l'en-tête, entre le titre et l'interrupteur.
func dessiner_entete(_zone: Rect2) -> void:
	pass


## À redéfinir : dessin de l'instrument en marche dans `zone` (px de référence).
func dessiner(_zone: Rect2) -> void:
	pass


# --- Disposition -----------------------------------------------------------------------------------------------------

## Partage `zone` en [principal, secondaire] selon sa forme : côte à côte si elle est large, l'un sur l'autre si elle
## est haute ; le principal (cadran) prend au plus la part `part` et reste carré si possible.
func decouper(zone: Rect2, part := 0.6) -> Array[Rect2]:
	if zone.size.x >= zone.size.y:
		var l := minf(zone.size.y, zone.size.x * part)
		return [Rect2(zone.position, Vector2(l, zone.size.y)),
				Rect2(zone.position.x + l + ECART, zone.position.y, zone.size.x - l - ECART, zone.size.y)]
	var h := minf(zone.size.x, zone.size.y * part)
	return [Rect2(zone.position, Vector2(zone.size.x, h)),
			Rect2(zone.position.x, zone.position.y + h + ECART, zone.size.x, zone.size.y - h - ECART)]


## Cases d'une grille de `n` champs dans `zone`, au nombre de colonnes qui donne des cases proches de `rapport`
## (largeur / hauteur), hauteur au plus `haut_max`.
func grille(zone: Rect2, n: int, rapport := 2.4, haut_max := 120.0) -> Array[Rect2]:
	var cases: Array[Rect2] = []
	if n <= 0:
		return cases
	var meilleur := 1
	var ecart_min := INF
	for colonnes in range(1, n + 1):
		var lignes := ceili(float(n) / colonnes)
		var l := (zone.size.x - ECART * (colonnes - 1)) / colonnes
		var h := minf((zone.size.y - ECART * (lignes - 1)) / lignes, haut_max)
		if l <= 0.0 or h <= 0.0:
			continue
		var ecart_rapport := absf(log((l / h) / rapport))
		if ecart_rapport < ecart_min:
			ecart_min = ecart_rapport
			meilleur = colonnes
	var lignes := ceili(float(n) / meilleur)
	var l := (zone.size.x - ECART * (meilleur - 1)) / meilleur
	var h := minf((zone.size.y - ECART * (lignes - 1)) / lignes, haut_max)
	for i in n:
		@warning_ignore("integer_division")
		var ligne := i / meilleur
		cases.append(Rect2(zone.position.x + (i % meilleur) * (l + ECART), zone.position.y + ligne * (h + ECART), l, h))
	return cases


# --- Cibles tactiles -------------------------------------------------------------------------------------------------

## Zone cliquable (px de référence).
func cible(rect: Rect2, action: Callable) -> void:
	_cibles.append({"rect": rect, "action": action})


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT or not bouton.pressed:
		return
	if cliquer(bouton.position):
		accept_event()


## Appui au point `point` (px d'écran du contrôle) : action de la cible touchée (agrandie à CIBLE_MIN px d'écran au
## moins) ; vrai si une cible l'a pris.
func cliquer(point: Vector2) -> bool:
	var p := point / _e
	var cote_min := CIBLE_MIN / _e
	for i in range(_cibles.size() - 1, -1, -1):
		var rect: Rect2 = _cibles[i]["rect"]
		var dx := maxf(0.0, (cote_min - rect.size.x) * 0.5)
		var dy := maxf(0.0, (cote_min - rect.size.y) * 0.5)
		if rect.grow_individual(dx, dy, dx, dy).has_point(p):
			(_cibles[i]["action"] as Callable).call()
			queue_redraw()
			return true
	return false


## Essais : point d'écran au centre de la cible dont l'action est la méthode `methode` (liée ou non) de cet
## instrument au dernier dessin ; (NAN, NAN) s'il n'y en a pas.
func point_cible(methode: String, indice := 0) -> Vector2:
	var trouves := 0
	for c in _cibles:
		var action: Callable = c["action"]
		if action.get_object() == self and action.get_method() == methode:
			if trouves == indice:
				return (c["rect"] as Rect2).get_center() * _e
			trouves += 1
	return Vector2(NAN, NAN)


## Essais : rectangles des cibles (px d'écran) au dernier dessin.
func cibles_ecran() -> Array[Rect2]:
	var rects: Array[Rect2] = []
	for c in _cibles:
		var r: Rect2 = c["rect"]
		rects.append(Rect2(r.position * _e, r.size * _e))
	return rects
