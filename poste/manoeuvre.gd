# ETDEL © 2026 — panneau de manœuvre du poste : vitesses transversales avant et arrière, réglage de la prédiction
#
# Onglet repliable placé entre la carte et le panneau de droite, ouvert ou fermé par son bouton d'onglet ou
# par la touche M (traitée par le poste ; touches de la table du poste, rappelées par regler_touches). Ouvert, il prend sa place dans la disposition et la carte se
# rétrécit d'autant : il ne recouvre rien de la carte, et le navire suivi reste au centre de ce qui en reste
# visible. Le contenu (300 × 400 px logiques environ, onglet de 30 px en plus) tient dans le canevas du poste
# (1280 × 720 px logiques au moins : socle/echelle_texte.gd). Aucun contrôle ne prend le focus : les touches
# commandent le navire.
#
# Vitesses (état publié, 10 Hz) : vitesses fond transversales aux perpendiculaires avant et arrière
# (v_avant, v_arriere ; > 0 vers tribord, « Td », sinon « Bd »), en nœuds à 2 décimales, avec une flèche sur
# un pictogramme du navire vu du dessus (avant en haut, tribord à droite) ; vitesse longitudinale fond u
# (« AV », « AR »). Un serveur 0.3.0 ne publie pas v_avant ni v_arriere : « --- ».
#
# Prédiction (silhouettes de la carte), partie montrée seulement quand la session en annonce une (0.6.0 : le serveur
# ne la lance plus par défaut ; ATTENTE, PERIMEE ou A_JOUR) : marche ou arrêt (touche V), intervalle entre deux silhouettes
# (INTERVALLES, 60 s par défaut), durée couverte (de 1 min à l'horizon annoncé par le serveur moins
# MARGE_HORIZON, par minute, 6 min par défaut, jamais moins que l'intervalle). Les réglages voulus sont
# gardés tels quels dans fichier_reglages (ConfigFile de user://) à chaque changement et relus au
# démarrage, une valeur invalide du fichier est ignorée (défaut à sa place) ; les valeurs appliquées,
# intervalle() et duree(), sont bornées par l'horizon de la session (HORIZON_PREDICTION_DEFAUT hors
# session).
class_name Manoeuvre
extends HBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Carte2D := preload("res://poste/carte_2d.gd")

## Intervalles proposés entre deux silhouettes (s de simulation).
const INTERVALLES: Array[float] = [10.0, 15.0, 20.0, 30.0, 60.0, 120.0, 180.0, 300.0]
const INTERVALLE_DEFAUT := 60.0
const DUREE_DEFAUT := 360.0            # s : 6 min
const PAS_DUREE := 60.0                # s : la durée se règle par minute
## Plus longue durée acceptée du fichier : la plus longue que permet le serveur, son horizon maximal admis
## (HORIZON_PREDICTION_MAX de pytheas/serveur/predicteur.py, 600 s) moins MARGE_HORIZON, soit 9 min.
const DUREE_MAX_REGLAGE := 540.0
## s de simulation retranchées de l'horizon pour la durée la plus longue : âge que peut prendre la dernière
## prédiction reçue devant l'heure affichée. Les silhouettes partent de l'heure affichée et rien n'est
## dessiné au-delà du dernier point : avec une durée égale à l'horizon, la dernière n'existait que juste
## après l'arrivée de chaque prédiction et clignotait (mesure de 0.4.0 : dessinée sur 15 % des images à ×1).
## Le serveur espace ses calculs d'un repos au moins égal à leur durée c : à ×20, l'âge monte à 20·3c
## environ, moins le retard d'affichage. Mesures de la revue 0.4.0 : 6 s au plus (c = 137 ms), 23 s pour un
## calcul de 437 ms (PC lent ou chargé) ; une minute couvre un calcul de 1 s.
const MARGE_HORIZON := 60.0
## Vitesse transversale (nœuds) d'une flèche de longueur maximale. Échelle en racine carrée pour que les
## faibles vitesses d'un accostage se voient. Ordre de grandeur : 2,7 nœuds à l'avant d'un VLCC qui gire à
## 30 °/min (ESTIME : r·Lpp/2, Lpp 320 m).
const ECHELLE_FLECHE := 3.0
## Vitesse longitudinale (nœuds) de la flèche la plus longue (vitesse de route d'un navire de commerce).
const ECHELLE_FLECHE_U := 16.0
const LARGEUR_CONTENU := 270.0         # px de la fenêtre de référence

## État de la prédiction, écrit sous ses réglages (regler_statut).
const HORS_SESSION := 0
const SANS_PREDICTION := 1             # le serveur n'en publie pas (--horizon-prediction 0, serveur 0.3.0)
const ATTENTE := 2                     # aucune reçue dans la session
const PERIMEE := 3                     # des états arrivent, plus de prédiction
const A_JOUR := 4

## Fichier des réglages (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := "user://manoeuvre.cfg"

var ouvert := false
var prediction_active := true
## Touches du panneau et des silhouettes (rappels de l'onglet, des titres et du bouton), posées par le poste.
var touche_panneau := "M"
var touche_silhouettes := "V"

var _intervalle := INTERVALLE_DEFAUT   # s, réglage voulu
var _duree := DUREE_DEFAUT             # s, réglage voulu
var _horizon := NAN                    # s, annoncé par le serveur ; NAN : inconnu ou sans prédiction
var _statut := HORS_SESSION
var _erreur_signalee := false

var _onglet: Onglet
var _contenu: PanelContainer
var _aide_panneau: Label
var _aide_silhouettes: Label
var _pictogramme: Pictogramme
var _texte_avant: Label
var _texte_u: Label
var _texte_arriere: Label
var _partie_prediction: Array[Control] = []   # titre et case de la prédiction
var _bouton_prediction: Button
var _texte_intervalle: Label
var _texte_duree: Label
var _bouton_intervalle_moins: Button
var _bouton_intervalle_plus: Button
var _bouton_duree_moins: Button
var _bouton_duree_plus: Button
var _texte_statut: Label


## Bouton d'onglet vertical : texte tourné d'un quart de tour, lu de bas en haut.
class Onglet extends Button:
	var texte := ""

	## Longueur (px) d'un texte d'onglet dans la police du bouton.
	static func longueur(bouton: Button, contenu: String) -> float:
		var police := bouton.get_theme_font("font")
		return police.get_string_size(contenu, HORIZONTAL_ALIGNMENT_LEFT, -1, bouton.get_theme_font_size("font_size")).x

	func _draw() -> void:
		var police := get_theme_font("font")
		var taille := get_theme_font_size("font_size")
		var longueur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
		var montee := police.get_ascent(taille)
		var descente := police.get_descent(taille)
		draw_set_transform(Vector2(size.x * 0.5 + (montee - descente) * 0.5, size.y * 0.5 + longueur * 0.5), -PI / 2.0)
		draw_string(police, Vector2.ZERO, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, get_theme_color("font_color"))
		draw_set_transform(Vector2.ZERO, 0.0)


## Pictogramme du navire vu du dessus, avant en haut : flèches des vitesses transversales à l'avant et à
## l'arrière (vers tribord à droite en vert, vers bâbord à gauche en rouge), flèche de u sur l'axe.
class Pictogramme extends Control:
	var v_avant := NAN               # m/s
	var v_arriere := NAN             # m/s
	var u := NAN                     # m/s
	var rapport := 0.18              # B / Lpp dessiné (KVLCC2 : 58 / 320)

	func _init() -> void:
		custom_minimum_size = Vector2(112.0, 176.0)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	## Nouvelles vitesses (m/s, NAN : inconnue) ; redessin seulement si elles changent.
	func regler(avant: float, arriere: float, longitudinale: float) -> void:
		if _egales(avant, v_avant) and _egales(arriere, v_arriere) and _egales(longitudinale, u):
			return
		v_avant = avant
		v_arriere = arriere
		u = longitudinale
		queue_redraw()

	func _draw() -> void:
		var longueur := size.y - 20.0
		var largeur := clampf(longueur * rapport, 14.0, 36.0)
		var milieu := size * 0.5
		var coque := PackedVector2Array()
		for sommet in Carte2D.FORME_COQUE:
			coque.append(milieu + Vector2(sommet.y * largeur, -sommet.x * longueur))
		draw_colored_polygon(coque, Habillage.NAVIRE_REMPLISSAGE)
		coque.append(coque[0])
		draw_polyline(coque, Habillage.NAVIRE, 1.5, true)
		draw_dashed_line(milieu - Vector2(0.0, 0.5 * longueur), milieu + Vector2(0.0, 0.5 * longueur),
				Color(Habillage.TEXTE_ATTENUE, 0.6), 1.0, 4.0)
		var portee := size.x * 0.5 - 2.0
		_fleche_transversale(milieu - Vector2(0.0, 0.4 * longueur), v_avant, largeur, portee)
		_fleche_transversale(milieu + Vector2(0.0, 0.4 * longueur), v_arriere, largeur, portee)
		_fleche_longitudinale(milieu, u, longueur)

	## Flèche partie de l'axe en `origine`, vers la droite (tribord) si la vitesse est positive ; elle sort
	## de la coque et s'allonge jusqu'à `portee` px selon √(|v| / ECHELLE_FLECHE). Un point sous 0,005 nœud.
	func _fleche_transversale(origine: Vector2, vitesse: float, largeur: float, portee: float) -> void:
		if is_nan(vitesse):
			return
		var noeuds := Unites.noeuds(vitesse)
		if absf(noeuds) < 0.005:
			draw_circle(origine, 2.5, Habillage.TEXTE_ATTENUE)
			return
		var sens := 1.0 if noeuds > 0.0 else -1.0
		var depart := 0.5 * largeur + 8.0
		var longueur := depart + (portee - depart) * sqrt(minf(absf(noeuds) / ECHELLE_FLECHE, 1.0))
		_fleche(origine, origine + Vector2(sens * longueur, 0.0), Habillage.TRIBORD if sens > 0.0 else Habillage.BABORD)

	## Flèche de u sur l'axe, depuis le milieu : vers l'avant (le haut) en marche avant.
	func _fleche_longitudinale(milieu: Vector2, vitesse: float, longueur_coque: float) -> void:
		if is_nan(vitesse):
			return
		var noeuds := Unites.noeuds(vitesse)
		if absf(noeuds) < 0.005:
			return
		var sens := -1.0 if noeuds > 0.0 else 1.0
		var longueur := 10.0 + (0.3 * longueur_coque - 10.0) * sqrt(minf(absf(noeuds) / ECHELLE_FLECHE_U, 1.0))
		_fleche(milieu, milieu + Vector2(0.0, sens * longueur), Habillage.ACCENT)

	func _fleche(debut: Vector2, fin: Vector2, couleur: Color) -> void:
		var direction := (fin - debut).normalized()
		var travers := Vector2(-direction.y, direction.x)
		draw_line(debut, fin - direction * 6.0, couleur, 3.0, true)
		draw_colored_polygon(PackedVector2Array([
			fin, fin - direction * 9.0 + travers * 5.0, fin - direction * 9.0 - travers * 5.0]), couleur)

	static func _egales(a: float, b: float) -> bool:
		if is_nan(a) or is_nan(b):
			return is_nan(a) and is_nan(b)
		return absf(a - b) < 1e-6


func _ready() -> void:
	add_theme_constant_override("separation", 0)
	var colonne_onglet := VBoxContainer.new()
	add_child(colonne_onglet)
	_onglet = Onglet.new()
	_onglet.focus_mode = Control.FOCUS_NONE
	_onglet.pressed.connect(basculer)
	colonne_onglet.add_child(_onglet)

	_contenu = PanelContainer.new()
	_contenu.theme_type_variation = &"Panneau"
	_contenu.custom_minimum_size = Vector2(LARGEUR_CONTENU, 0.0)
	add_child(_contenu)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 5)
	_contenu.add_child(colonne)

	# Vitesses : pictogramme et valeurs en regard de l'avant, du milieu et de l'arrière.
	var titre_manoeuvre := _titre("MANŒUVRE", "")
	_aide_panneau = titre_manoeuvre.get_child(1) as Label
	colonne.add_child(titre_manoeuvre)
	var vitesses := _case(colonne)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 6)
	vitesses.add_child(ligne)
	_pictogramme = Pictogramme.new()
	ligne.add_child(_pictogramme)
	var valeurs := VBoxContainer.new()
	valeurs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	valeurs.add_theme_constant_override("separation", 0)
	ligne.add_child(valeurs)
	_texte_avant = _valeur(valeurs, "TRANSVERSALE AVANT")
	valeurs.add_child(_ressort())
	_texte_u = _valeur(valeurs, "LONGITUDINALE")
	valeurs.add_child(_ressort())
	_texte_arriere = _valeur(valeurs, "TRANSVERSALE ARRIÈRE")
	vitesses.add_child(_etiquette("Vitesses fond, en nœuds", &"Legende"))

	# Prédiction : marche ou arrêt, intervalle, durée, état.
	var titre_prediction := _titre("PRÉDICTION", "")
	_aide_silhouettes = titre_prediction.get_child(1) as Label
	colonne.add_child(titre_prediction)
	var reglages := _case(colonne)
	_partie_prediction = [titre_prediction, reglages.get_parent() as Control]
	_bouton_prediction = _bouton("")
	_bouton_prediction.pressed.connect(basculer_prediction)
	reglages.add_child(_bouton_prediction)
	var ligne_intervalle := _ligne_reglage(reglages, "Intervalle", intervalle_suivant)
	_bouton_intervalle_moins = ligne_intervalle.get_child(1) as Button
	_texte_intervalle = ligne_intervalle.get_child(2) as Label
	_bouton_intervalle_plus = ligne_intervalle.get_child(3) as Button
	var ligne_duree := _ligne_reglage(reglages, "Durée", duree_suivante)
	_bouton_duree_moins = ligne_duree.get_child(1) as Button
	_texte_duree = ligne_duree.get_child(2) as Label
	_bouton_duree_plus = ligne_duree.get_child(3) as Button
	_texte_statut = _etiquette("", &"Legende")
	_texte_statut.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	reglages.add_child(_texte_statut)

	regler_touches(touche_panneau, touche_silhouettes)
	charger_reglages()
	effacer()


# --- Interface du poste --------------------------------------------------------------------------------

## Touches en vigueur du panneau et des silhouettes ("" : sans touche).
func regler_touches(panneau: String, silhouettes: String) -> void:
	touche_panneau = panneau
	touche_silhouettes = silhouettes
	if _onglet == null:
		return
	_onglet.texte = "MANŒUVRE" + ("  ·  " + panneau if not panneau.is_empty() else "")
	_onglet.custom_minimum_size = Vector2(30.0, maxf(170.0, Onglet.longueur(_onglet, _onglet.texte) + 36.0))
	_onglet.tooltip_text = "Panneau de manœuvre : ouvrir, fermer" + (" (%s)" % panneau if not panneau.is_empty() else "")
	_onglet.queue_redraw()
	_ecrire(_aide_panneau, (panneau + "  fermer") if not panneau.is_empty() else "")
	_ecrire(_aide_silhouettes, (silhouettes + "  afficher, masquer") if not silhouettes.is_empty() else "")
	_rafraichir()


## Ouvre ou ferme le panneau (bouton d'onglet, touche M) ; gardé dans les réglages.
func basculer() -> void:
	ouvert = not ouvert
	_appliquer_ouverture()
	_enregistrer()


## Silhouettes prédites montrées ou masquées (touche V) ; gardé dans les réglages.
func basculer_prediction() -> void:
	prediction_active = not prediction_active
	_rafraichir()
	_enregistrer()


## Intervalle proposé suivant (sens > 0) ou précédent (sens < 0), dans la durée maximale ; la durée voulue est
## portée à l'intervalle s'il la dépasse.
func intervalle_suivant(sens: int) -> void:
	var actuel := intervalle()
	var choisi := actuel
	if sens > 0:
		for valeur in INTERVALLES:
			if valeur > actuel and valeur <= _duree_max():
				choisi = valeur
				break
	elif sens < 0:
		for i in range(INTERVALLES.size() - 1, -1, -1):
			if INTERVALLES[i] < actuel:
				choisi = INTERVALLES[i]
				break
	if choisi == actuel:
		return
	_intervalle = choisi
	_duree = maxf(_duree, _duree_min(choisi))
	_rafraichir()
	_enregistrer()


## Durée allongée (sens > 0) ou raccourcie (sens < 0) d'une minute, entre l'intervalle et la durée maximale.
func duree_suivante(sens: int) -> void:
	var nouvelle := duree() + signf(sens) * PAS_DUREE
	if sens == 0 or nouvelle < _duree_min(intervalle()) or nouvelle > _duree_max():
		return
	_duree = nouvelle
	_rafraichir()
	_enregistrer()


## Intervalle appliqué (s) : le réglage, ou le plus grand intervalle proposé qui tient dans la durée maximale.
func intervalle() -> float:
	var maximum := _duree_max()
	if _intervalle <= maximum:
		return _intervalle
	var resultat := INTERVALLES[0]
	for valeur in INTERVALLES:
		if valeur <= maximum:
			resultat = valeur
	return resultat


## Durée appliquée (s) : le réglage, au moins l'intervalle (en minutes entières), au plus la durée maximale.
func duree() -> float:
	return clampf(_duree, _duree_min(intervalle()), _duree_max())


## Horizon des prédictions annoncé par bienvenue (s) ; NAN : serveur sans prédiction.
func regler_horizon(horizon: float) -> void:
	_horizon = horizon
	_rafraichir()


## Vrai si la partie « Prédiction » est montrée : la session annonce une prédiction.
func prediction_annoncee() -> bool:
	return _statut in [ATTENTE, PERIMEE, A_JOUR]


## État de la prédiction (HORS_SESSION, SANS_PREDICTION, ATTENTE, PERIMEE, A_JOUR).
func regler_statut(statut: int) -> void:
	if statut != _statut:
		_statut = statut
		_rafraichir()


## Description du navire joué : proportions du pictogramme.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_pictogramme.rapport = clampf(description.B / description.Lpp, 0.1, 0.3)
	_pictogramme.queue_redraw()


## État publié du navire joué (null : plus d'état).
func afficher_etat(etat: Protocole.EtatNavire) -> void:
	if etat == null:
		effacer()
		return
	_afficher_transversale(_texte_avant, etat.v_avant)
	_afficher_transversale(_texte_arriere, etat.v_arriere)
	_ecrire(_texte_u, texte_longitudinale(etat.u))
	_colorer(_texte_u, Habillage.TEXTE_FORT)
	_pictogramme.regler(etat.v_avant, etat.v_arriere, etat.u)


## Plus d'état : tirets, pictogramme sans flèche.
func effacer() -> void:
	for etiquette: Label in [_texte_avant, _texte_u, _texte_arriere]:
		_ecrire(etiquette, "---")
		_colorer(etiquette, Habillage.TEXTE_ATTENUE)
	_pictogramme.regler(NAN, NAN, NAN)


## Relit les réglages de fichier_reglages ; un fichier absent ou illisible, ou une valeur invalide (type,
## intervalle hors de INTERVALLES, durée hors des minutes entières de 1 min à DUREE_MAX_REGLAGE), laisse
## le défaut.
func charger_reglages() -> void:
	ouvert = false
	prediction_active = true
	_intervalle = INTERVALLE_DEFAUT
	_duree = DUREE_DEFAUT
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) == OK:
		var valeur: Variant = _lire(fichier, "panneau", "ouvert")
		if typeof(valeur) == TYPE_BOOL:
			ouvert = valeur
		valeur = _lire(fichier, "prediction", "active")
		if typeof(valeur) == TYPE_BOOL:
			prediction_active = valeur
		valeur = _lire(fichier, "prediction", "intervalle")
		if Protocole.est_nombre(valeur) and INTERVALLES.has(float(valeur)):
			_intervalle = float(valeur)
		valeur = _lire(fichier, "prediction", "duree")
		if Protocole.est_nombre(valeur) and float(valeur) >= PAS_DUREE and float(valeur) <= DUREE_MAX_REGLAGE \
				and fmod(float(valeur), PAS_DUREE) == 0.0:
			_duree = float(valeur)
	_appliquer_ouverture()
	_rafraichir()


# --- Textes ----------------------------------------------------------------------------------------------

## Vitesse transversale (m/s) : « 0,97 nd Td » (> 0 : vers tribord), « 0,35 nd Bd » ; NAN : « --- ».
static func texte_transversale(vitesse: float) -> String:
	if is_nan(vitesse):
		return "---"
	var noeuds := Unites.noeuds(vitesse)
	return Unites.nombre(absf(noeuds), 2) + " nd" + _sens(noeuds, " Td", " Bd")


## Vitesse longitudinale (m/s) : « 10,02 nd AV » (> 0 : en avant), « 0,40 nd AR » ; NAN : « --- ».
static func texte_longitudinale(vitesse: float) -> String:
	if is_nan(vitesse):
		return "---"
	var noeuds := Unites.noeuds(vitesse)
	return Unites.nombre(absf(noeuds), 2) + " nd" + _sens(noeuds, " AV", " AR")


## Durée (s) : « 15 s », « 6 min », « 9 min 50 s ».
static func texte_duree(secondes: float) -> String:
	var total := roundi(secondes)
	if total < 60:
		return "%d s" % total
	var minutes := floori(total / 60.0)
	var reste := total - minutes * 60
	return "%d min" % minutes if reste == 0 else "%d min %02d s" % [minutes, reste]


# --- Interne --------------------------------------------------------------------------------------------

## s : durée maximale, horizon annoncé moins MARGE_HORIZON, arrondi à la minute inférieure (1 min au
## moins) : 9 min pour l'horizon de 10 min, par défaut et maximal.
func _duree_max() -> float:
	var horizon := _horizon if not is_nan(_horizon) else Protocole.HORIZON_PREDICTION_DEFAUT
	return maxf(PAS_DUREE, floorf((horizon - MARGE_HORIZON) / PAS_DUREE + 1e-9) * PAS_DUREE)


## s : durée minimale pour un intervalle, en minutes entières (1 min au moins).
static func _duree_min(valeur: float) -> float:
	return maxf(PAS_DUREE, ceilf(valeur / PAS_DUREE - 1e-9) * PAS_DUREE)


func _appliquer_ouverture() -> void:
	if _contenu == null:
		return
	_contenu.visible = ouvert
	_onglet.theme_type_variation = &"BoutonActif" if ouvert else &""
	_onglet.queue_redraw()


func _enregistrer() -> void:
	var fichier := ConfigFile.new()
	fichier.set_value("panneau", "ouvert", ouvert)
	fichier.set_value("prediction", "active", prediction_active)
	fichier.set_value("prediction", "intervalle", roundi(_intervalle))
	fichier.set_value("prediction", "duree", roundi(_duree))
	var erreur := fichier.save(fichier_reglages)
	if erreur != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS réglages de manœuvre non enregistrés dans %s (erreur %d)" % [fichier_reglages, erreur])


func _rafraichir() -> void:
	if _texte_statut == null:
		return
	for partie in _partie_prediction:
		partie.visible = prediction_annoncee()
	var rappel := " (%s)" % touche_silhouettes if not touche_silhouettes.is_empty() else ""
	_bouton_prediction.text = ("Silhouettes affichées" if prediction_active else "Silhouettes masquées") + rappel
	_bouton_prediction.theme_type_variation = &"BoutonActif" if prediction_active else &""
	var valeur_intervalle := intervalle()
	var valeur_duree := duree()
	_ecrire(_texte_intervalle, texte_duree(valeur_intervalle))
	_ecrire(_texte_duree, texte_duree(valeur_duree))
	var suivant_possible := false
	for valeur in INTERVALLES:
		suivant_possible = suivant_possible or (valeur > valeur_intervalle and valeur <= _duree_max())
	_bouton_intervalle_moins.disabled = valeur_intervalle <= INTERVALLES[0]
	_bouton_intervalle_plus.disabled = not suivant_possible
	_bouton_duree_moins.disabled = valeur_duree - PAS_DUREE < _duree_min(valeur_intervalle)
	_bouton_duree_plus.disabled = valeur_duree + PAS_DUREE > _duree_max()

	var texte := ""
	var couleur := Habillage.TEXTE_ATTENUE
	if not prediction_active:
		texte = "Silhouettes masquées : %s pour les afficher." % touche_silhouettes \
				if not touche_silhouettes.is_empty() else "Silhouettes masquées."
	else:
		match _statut:
			SANS_PREDICTION:
				texte = "Ce serveur ne publie pas de prédiction."
			ATTENTE:
				texte = "En attente de la première prédiction…"
			PERIMEE:
				texte = "Prédiction interrompue : le serveur n'en publie plus."
				couleur = Habillage.AVERTISSEMENT
			A_JOUR:
				texte = "Simulation du serveur" \
						+ ("." if is_nan(_horizon) else ", horizon %s." % texte_duree(_horizon))
			_:
				texte = "Hors session."
	_ecrire(_texte_statut, texte)
	_colorer(_texte_statut, couleur)


func _afficher_transversale(etiquette: Label, vitesse: float) -> void:
	_ecrire(etiquette, texte_transversale(vitesse))
	var couleur := Habillage.TEXTE_FORT
	if is_nan(vitesse):
		couleur = Habillage.TEXTE_ATTENUE
	elif absf(Unites.noeuds(vitesse)) >= 0.005:
		couleur = Habillage.TRIBORD if vitesse > 0.0 else Habillage.BABORD
	_colorer(etiquette, couleur)


## Suffixe de sens d'une vitesse en nœuds : `positif`, `negatif`, ou rien si elle s'affiche nulle (0,00).
static func _sens(noeuds: float, positif: String, negatif: String) -> String:
	if absf(noeuds) < 0.005:
		return ""
	return positif if noeuds > 0.0 else negatif


## Valeur d'une clé du fichier, null si elle manque (ConfigFile.get_value signale une clé absente).
static func _lire(fichier: ConfigFile, section: String, cle: String) -> Variant:
	if not fichier.has_section_key(section, cle):
		return null
	return fichier.get_value(section, cle)


# --- Construction ------------------------------------------------------------------------------------------

func _titre(texte: String, touches: String) -> HBoxContainer:
	var ligne := HBoxContainer.new()
	ligne.add_child(_etiquette(texte, &"Titre"))
	var aide := _etiquette(touches, &"Legende")
	aide.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	aide.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	ligne.add_child(aide)
	return ligne


func _case(parent: VBoxContainer) -> VBoxContainer:
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	parent.add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 5)
	boite.add_child(colonne)
	return colonne


## Légende puis valeur (chasse fixe), alignées à droite ; rend l'étiquette de la valeur.
func _valeur(parent: VBoxContainer, legende: String) -> Label:
	var titre := _etiquette(legende, &"Legende")
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	parent.add_child(titre)
	var valeur := _etiquette("", &"ValeurMoyenne")
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	parent.add_child(valeur)
	return valeur


## Ligne « légende   −   valeur   + » ; les boutons appellent `action` avec −1 et +1.
func _ligne_reglage(parent: VBoxContainer, legende: String, action: Callable) -> HBoxContainer:
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 4)
	parent.add_child(ligne)
	var titre := _etiquette(legende, &"")
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var moins := _bouton("−")
	moins.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	moins.custom_minimum_size = Vector2(34.0, 0.0)
	moins.pressed.connect(action.bind(-1))
	ligne.add_child(moins)
	var valeur := _etiquette("", &"ValeurMoyenne")
	valeur.custom_minimum_size = Vector2(76.0, 0.0)
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ligne.add_child(valeur)
	var plus := _bouton("+")
	plus.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	plus.custom_minimum_size = Vector2(34.0, 0.0)
	plus.pressed.connect(action.bind(1))
	ligne.add_child(plus)
	return ligne


func _ressort() -> Control:
	var ressort := Control.new()
	ressort.size_flags_vertical = Control.SIZE_EXPAND_FILL
	ressort.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return ressort


func _etiquette(texte: String, variation: StringName) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = variation
	return etiquette


func _bouton(texte: String) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return bouton


## Couleur du texte d'une étiquette, changée seulement si elle diffère (chaque changement la redessine).
static func _colorer(etiquette: Label, couleur: Color) -> void:
	if etiquette.get_theme_color("font_color") != couleur:
		etiquette.add_theme_color_override("font_color", couleur)


static func _ecrire(etiquette: Label, texte: String) -> void:
	if etiquette.text != texte:
		etiquette.text = texte
