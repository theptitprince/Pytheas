# ETDEL © 2026 — pupitre vu du haut : incrustation des leviers du transmetteur, de la barre et des propulseurs
#
# Choix d'ETDEL (cahier § 11.2, repris dès le poste 2D pour les navires à plusieurs leviers) : pupitre « vu du haut »
# à la manière d'un jeu de simulation navale, assumé comme une aide d'interface sans prétention de réalisme ;
# désactivé par défaut, montré ou masqué par une touche (Tab par défaut, table des touches) ; l'état est gardé dans
# fichier_reglages (ConfigFile de user://). Il s'adapte au navire décrit par le serveur :
#   - un levier de transmetteur par ligne d'arbres commandée (un pour le KVLCC2 ; bâbord à gauche et tribord à
#     droite du bi-hélice), crans aux positions du transmetteur (communes aux lignes, Stop en bas, nom au milieu) ;
#     poignée au levier voulu, triangle blanc au réel ; navire à pas variable (0.6.0) : levier de pas (crans au pas
#     des positions), sous chaque levier le pas voulu et réel en %, le régime et la puissance de la ligne, et une case
#     DRAPEAU cliquable (éclairée en orange quand la ligne est voulue débrayée ; libellé fixe depuis la 0.15.1) ;
#   - l'indicateur de barre : cadran de ±barre_max, triangle bleu à la barre voulue, aiguille à la barre réelle
#     (indicateur seulement) ; safrans commandés un à un (barres séparées, 0.6.0) : un cadran par safran, et sous
#     eux le bouton lumineux SYNCHRO (0.15.1, couplage des safrans, commandes.gd : éclairé quand ils sont couplés) ;
#   - le levier des propulseurs d'étrave (J6a, demande d'ETDEL : commande commune, jamais un propulseur seul) :
#     crans de 10 %, bâbord à gauche, tribord à droite (> 0 : l'étrave poussée vers tribord) ; poignée à l'ordre
#     commun voulu, triangle blanc au réel (du premier propulseur en service) ; plusieurs propulseurs (0.15.1, demande
#     d'ETDEL : choisir lesquels sont en service) : sous le levier, plan de l'avant du navire (vu du dessus, étrave à
#     droite) avec un bouton lumineux par propulseur sur l'axe, le plus avancé à droite (éclairé : en service ; sombre :
#     arrêté ; pas de mot d'état), un clic le met en service ou l'arrête ; molette sur le plan : combinaison suivante
#     ou précédente. Hors du
#     mode de la machine qui alimente les propulseurs (navires[].propulseurs_mode_requis : E-Flexer, mode manœuvre),
#     levier grisé et boutons sombres, sans effet (l'ordre commun reste réglable et enregistré, sans effet).
# Marche arrière (J4) : les crans du KVLCC2 vont d'En arrière toute (en bas) à En avant toute (en haut), Stop entre les
# deux. Leviers continus des ferries : glissière de −100 % (en bas, arrière toute) à +100 % (en haut), graduée tous les
# 10 % (échelle au milieu : AV 100, 50, Stop, 50, AR 100), un clic sur un levier lui donne le pour cent du point
# cliqué, un clic sur l'échelle le donne à toutes les lignes ; triangle blanc au réel (régime réel, ou pas réel, ramené
# au levier) ; sous l'échelle, à pas variable avec modes, la case du mode (MANŒUVRE ou COMBINÉ, cliquable : change le
# mode de toutes les lignes). Air de lancement (navire qui le publie) : manomètre de 0 à pression_max (bar), secteur
# rouge sous la pression minimale de lancement, orange jusqu'à l'alarme ; « COMPR. » quand les compresseurs tournent ;
# alarmes de la machine écrites dessous (AIR BAS, LANCEMENT REFUSÉ).
# Valeurs voulue et réelle sous chaque organe. Souris : un clic sur un cran d'un levier lui donne ce cran (sur le nom
# d'une position du transmetteur : à toutes les lignes), un clic sur la case « drapeau » d'une ligne la met en
# drapeau ou l'embraye ; la molette (0.6.0) règle l'organe sous le pointeur comme celle du panneau de commandes (levier
# d'une ligne, ou toutes sur les noms des positions ; cadran de la barre, ou d'un safran ; propulseur), ailleurs elle
# passe à la carte (zoom), comme le bouton droit. Les ordres passent par les commandes du poste
# (mêmes envois, mêmes valeurs voulues que le panneau de droite) : le pupitre ne fait que les montrer et les donner,
# il ne calcule rien (§ 3).
# Dessin à la main à une taille de référence (taille_reference) ; placé en bas au centre de la carte, au-dessus de
# l'échelle graphique et des mentions de source, réduit par `scale` quand la carte est trop étroite (panneaux
# ouverts). Redessiné seulement quand une valeur montrée change.
# Fenêtre conning (0.13.1, demande d'ETDEL : « la fenêtre conning devrait ressembler au pupitre ») : le poste place le
# pupitre dans sa console (`plein`) ; il y est toujours affiché, centré et agrandi pour la remplir, sans rappel de Tab.
# Lecture seule (0.13.2, fenêtre vue 3D : seules les fenêtres tout-en-un et conning donnent des ordres) : le pupitre
# montre les ordres en cours (publiés par le serveur) et les valeurs réelles, titre « PUPITRE — AFFICHAGE » ; clics et
# molette sur les organes sont sans effet (la molette ne passe pas non plus à la vue), curseur ordinaire.
# 0.16.0, bande d'instruments de vue_conning (`bande`, remarque d'ETDEL : bande illisible à 1 600 × 900) : pupitre plus
# bas pour être plus grand à la hauteur de la bande : sans rangée du titre, course des leviers de COURSE_BANDE px,
# police d'au moins TAILLE_MIN_BANDE px.
# 0.17.0 (J9b, demande d'ETDEL : les commandes dans le langage d'OpenBridge, comme les instruments en J9a ; ce dessin
# remplace celui décrit plus haut, mêmes organes, mêmes ordres) : chaque
# organe est redessiné par poste/instruments/commandes_openbridge.gd (OpenBridge Web Components v1.0.1, Apache-2.0,
# esprit et formes seulement) dans la palette nuit : leviers en piste étroite graduée (réel en remplissage depuis le
# zéro, ordre voulu en poignée claire), positions du transmetteur en liste où la position commune est éclairée, barre
# et safrans en arc sous le pivot (vue de dessus : pelle vers la droite pour une barre à tribord, filets rouge et vert,
# consigne en triangle), propulseurs en piste couchée, manomètre à zones et voyant des compresseurs ; boutons lumineux
# selon la règle du synoptique de la 0.15.1 (éclairés selon l'état publié, sombres sinon, ordre en attente : bord qui
# clignote ; DRAPEAU, propulseurs en service), mode de la machine en groupe de deux segments (MANŒUVRE, COMBINÉ) ;
# cibles de 40 px de référence au moins. Tactile (Android) : on glisse sur un
# levier, l'échelle, la piste des propulseurs ou le cadran d'un safran (la barre suit le doigt, au degré) ; un appui sur
# un cran, l'échelle ou le cadran donne l'ordre du point touché ; dans un onglet qui défile, un appui hors des organes
# passe à l'onglet (défilement). Mêmes ordres (commandes.gd, inchangé) ; molette et clavier inchangés.
# Commande par groupe d'organes (ETDEL, 07/11/2026 ; croquis Gnomon/Sans titre.png) : boutons lumineux de prise de commande
# près de leurs organes, allumés quand cette fenêtre tient le groupe, tous libellés TAKE COMMAND (instruments en anglais,
# choix d'ETDEL), sauf SYNCHRO : sous l'échelle des leviers ; sous le cadran du safran bâbord TAKE COMMAND et SYNCHRO, sous
# celui du safran tribord TAKE COMMAND, ou sous la barre commune ; sous les propulseurs. Seuls les boutons utiles au navire.
# Organe non tenu : grisé, sans effet (mais à jour) ; safran tribord sous synchro : sans effet, pas grisé (il suit la commande
# du bâbord).
class_name Pupitre
extends Control

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Commandes := preload("res://poste/commandes.gd")
const Conning := preload("res://poste/conning.gd")
const Palette := preload("res://poste/conning/palette.gd")
const Style := preload("res://poste/instruments/style_openbridge.gd")
const Cmd := preload("res://poste/instruments/commandes_openbridge.gd")

const MARGE := 12.0                    # px, bord intérieur
const HAUT_TITRE := 24.0               # px, rangée du titre
const HAUT_SECTION := 18.0             # px, titres des organes
const HAUT_NOMS := 16.0                # px, noms des lignes d'arbres au-dessus de leur levier
const COURSE := 170.0                  # px, course d'un levier de transmetteur
const COURSE_BANDE := 120.0            # px, 0.16.0 : course d'un levier dans la bande de vue_conning
const TAILLE_MIN_BANDE := 13          # px, 0.16.0 : police au moins, dans la bande de vue_conning
const LARGEUR_LEVIER := 72.0           # px, colonne d'un levier de transmetteur (cible tactile)
const LARGEUR_LIBELLES := 172.0        # px, colonne des positions du transmetteur (ou de l'échelle)
const LARGEUR_CADRAN := 230.0          # px, barre commune
const RAYON_CADRAN := 96.0             # px
const LARGEUR_CADRAN_SAFRAN := 180.0   # px, un safran (barres séparées, un cadran par safran)
const RAYON_CADRAN_SAFRAN := 74.0      # px
const ECART_CADRANS := 8.0             # px entre deux cadrans de safran
const LIBELLE_PRISE := "TAKE COMMAND"  # boutons de prise de commande (choix d'ETDEL, 07/11/2026)
const LIBELLE_SYNCHRO := "SYNCHRO"
const LARGEUR_PRISE_SAFRAN := 104.0    # px, bouton TAKE COMMAND sous un cadran de safran
const LARGEUR_SYNCHRO := 70.0          # px, bouton SYNCHRO à sa droite
const HAUT_COUPLAGE := 44.0            # px, boutons de prise de commande sous les cadrans des safrans
const ECART_COUPLAGE := 66.0           # px du pivot des safrans (plus leur rayon) au haut de ces boutons
const HAUT_PRISE := 40.0               # px, autres boutons de prise de commande
const ECART_PRISE_MACHINES := 16.0     # px du bas de la course des leviers au bouton des machines
const ECART_PRISE_BARRE := 64.0        # px du cadran de la barre commune à son bouton
const LARGEUR_PRISE_PROPULSEURS := 150.0   # px, bouton de la barre commune et des propulseurs
const ECART_PRISE_PROPULSEURS := 8.0   # px du plan des propulseurs au bouton
const Y_PRISE_PROPULSEUR := 76.0       # px sous la piste d'un propulseur sans plan : bouton
const GRISE_NON_TENU := 0.62           # opacité du voile sur un organe que cette fenêtre ne tient pas
const Y_PIVOT := 22.0                  # px sous le titre d'un organe : pivot du cadran d'un safran
const LARGEUR_PROPULSEUR := 250.0      # px, levier des propulseurs
const HAUT_PLAN_PROPULSEURS := 56.0    # px, plan de l'avant et boutons des propulseurs en service (0.15.1)
const Y_LEVIER_PROPULSEUR := 70.0      # px sous le haut des organes : piste du levier des propulseurs
const Y_PLAN_PROPULSEURS := 76.0       # px sous la piste du levier des propulseurs : plan de l'avant
const HAUT_VALEURS := 40.0             # px, valeurs voulue et réelle sous un organe
const HAUT_VALEURS_PAS := 84.0         # px de plus sous un levier de pas : régime, puissance, bouton DRAPEAU
const HAUT_BOUTON := 40.0              # px, boutons (DRAPEAU, mode) : cible tactile
const ECART := 20.0                    # px entre deux organes
const ECART_BAS := 52.0                # px du bas de la carte : au-dessus de l'échelle et des mentions de source
const DEBATTEMENT_AIGUILLE := 70.0     # degrés d'arc de part et d'autre du zéro à ±barre_max
const CRANS_PROPULSEUR := 21           # de −100 % à +100 %, tous les 10 %
const LARGEUR_MANOMETRE := 140.0       # px, manomètre d'air de lancement (J4)
const RAYON_MANOMETRE := 52.0          # px
const PASCALS_PAR_BAR := 1e5
const PERIODE_ATTENTE := 0.15          # s, clignotement du bord d'un bouton dont l'ordre n'est pas encore publié

## Fichier des réglages (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := "user://pupitre.cfg"

## Commandes du poste : valeurs voulues et envoi des ordres (posées par le poste).
var commandes: Commandes = null
## Touche qui montre et masque le pupitre (rappel du titre, posé par le poste).
var touche := "Tab"
var affiche := false
## Fenêtre conning : pupitre seul dans sa console, centré, agrandi pour la remplir, toujours affiché (Tab sans effet).
var plein := false
## J7 : couleurs (thème sombre ; le conning à onglets donne la sienne, la même depuis la 0.15.1).
var palette := Palette.new()
## J7 : titre du pupitre (« COMMANDES » dans l'onglet Conduite du conning).
var titre := "CONTROLS"
## J7 : placé et mis à l'échelle par son parent (onglet Conduite du conning) : placer() n'y touche pas.
var place_par_parent := false
## 0.16.0 : bande d'instruments de vue_conning (posé par le poste) : sans titre, leviers de COURSE_BANDE px.
var bande := false:
	set(valeur):
		bande = valeur
		_dessine = []
		queue_redraw()
## 0.13.2 : fenêtre qui affiche seulement (vue 3D) : ordres en cours montrés, aucun ordre donné (posé par le poste).
var lecture_seule := false:
	set(valeur):
		lecture_seule = valeur
		mouse_default_cursor_shape = Control.CURSOR_ARROW if valeur else Control.CURSOR_POINTING_HAND
		_dessine = []
		queue_redraw()

var _description: Protocole.DescriptionNavire = null
var _etat: Protocole.EtatNavire = null
var _lignes := 1
var _cibles: Array[Dictionary] = []    # zones cliquables : {"rect": Rect2, "action": Callable}
## Organes réglés à la molette : {"rect": Rect2, "action": Callable(sens, maj)}.
var _zones_molette: Array[Dictionary] = []
## 0.17.0 : organes réglés en glissant (doigt ou souris) : {"rect": Rect2, "action": Callable(point)}.
var _zones_glisser: Array[Dictionary] = []
var _glissement := Callable()          # 0.17.0 : action de l'organe pris à l'appui, tant que l'appui dure
var _dessine := []                     # valeurs du dernier dessin
var _dernier_clic := Vector2.ZERO      # point du dernier clic (leviers continus, cadran : ordre du point cliqué)
var _en_attente := false               # 0.17.0 : un bouton montre un ordre en attente (bord qui clignote)
var _organe_tenu := true               # organe en cours de dessin tenu par cette fenêtre : ses zones sont actives
var _erreur_signalee := false


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var carte := get_parent() as Control
	if carte != null:
		carte.resized.connect(placer)
	charger_reglages()
	placer()


func _process(_delta: float) -> void:
	if not visible:
		return
	var valeurs := _valeurs()
	if valeurs != _dessine:
		_dessine = valeurs
		queue_redraw()


# --- Interface du poste --------------------------------------------------------------------------------

## Montre ou masque le pupitre (touche) ; gardé dans les réglages.
func basculer() -> void:
	if plein:
		return
	affiche = not affiche
	visible = affiche
	placer()
	_enregistrer()


## Navire joué : leviers et cadran à ses positions et bornes.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_description = description
	_lignes = commandes.nombre_lignes() if commandes != null else 1
	_dessine = []
	placer()
	queue_redraw()


## État publié du navire joué (null : plus d'état) : valeurs réelles.
func afficher_etat(etat: Protocole.EtatNavire) -> void:
	_etat = etat


## Relit le réglage (montré ou masqué) ; un fichier absent ou une valeur invalide laisse le défaut (masqué).
func charger_reglages() -> void:
	affiche = false
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) == OK and fichier.has_section_key("pupitre", "affiche"):
		var valeur: Variant = fichier.get_value("pupitre", "affiche")
		if typeof(valeur) == TYPE_BOOL:
			affiche = valeur
	visible = affiche


## Taille de référence du pupitre (px), selon le navire.
func taille_reference() -> Vector2:
	var largeur := MARGE + _largeur_transmetteurs() + ECART + _largeur_barres() + MARGE
	if _air() != null:
		largeur += ECART + LARGEUR_MANOMETRE
	if not _propulseurs().is_empty():
		largeur += ECART + LARGEUR_PROPULSEUR
	var hauteur := MARGE + _haut_titre() + HAUT_SECTION + HAUT_NOMS + _course() + 22.0 + HAUT_VALEURS \
			+ (HAUT_VALEURS_PAS if _pas_variable() else 0.0) + MARGE
	var haut := MARGE + _haut_titre()
	# Bouton des machines sous l'échelle.
	hauteur = maxf(hauteur, _y_prise_machines(haut) + HAUT_PRISE + MARGE)
	if not _propulseurs().is_empty() and commandes.choix_commande():
		# 0.15.1 : plan des propulseurs sous leur levier, et leur bouton.
		hauteur = maxf(hauteur, haut + Y_LEVIER_PROPULSEUR + Y_PLAN_PROPULSEURS + HAUT_PLAN_PROPULSEURS
				+ ECART_PRISE_PROPULSEURS + HAUT_PRISE + MARGE)
	if _safrans().size() >= 2:
		# Boutons de prise de commande sous les cadrans des safrans.
		hauteur = maxf(hauteur, _y_couplage(haut) + HAUT_COUPLAGE + MARGE)
	elif _description != null:
		# Bouton sous le cadran de la barre commune.
		hauteur = maxf(hauteur, _y_pivot(haut) + RAYON_CADRAN + ECART_PRISE_BARRE + HAUT_PRISE + MARGE)
	return Vector2(largeur, hauteur)


## En bas au centre de la carte, réduit si elle est trop étroite ou trop basse.
func placer() -> void:
	var carte := get_parent() as Control
	if carte == null:
		return
	var reference := taille_reference()
	size = reference
	if place_par_parent:
		return
	if plein:
		var echelle := clampf(minf((carte.size.x - 24.0) / reference.x, (carte.size.y - 24.0) / reference.y), 0.3, 2.5)
		scale = Vector2(echelle, echelle)
		position = ((carte.size - reference * echelle) * 0.5).round()
		return
	var facteur := minf(1.0, minf((carte.size.x - 24.0) / reference.x, (carte.size.y * 0.5) / reference.y))
	facteur = maxf(facteur, 0.3)
	scale = Vector2(facteur, facteur)
	position = Vector2(roundf((carte.size.x - reference.x * facteur) * 0.5),
			roundf(carte.size.y - ECART_BAS - reference.y * facteur))


## Rectangle occupé sur la carte (coordonnées de la carte), vide s'il est masqué.
func rectangle_sur_la_carte() -> Rect2:
	if not visible or plein:
		return Rect2()
	return Rect2(position, size * scale)


# --- Souris et toucher ------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null and bouton.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_molette(bouton)
		return
	var mouvement := event as InputEventMouseMotion
	if mouvement != null:
		# 0.17.0 : glissé sur l'organe pris à l'appui (levier, échelle, propulseurs, safran).
		if _glissement.is_valid() and (mouvement.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
			accept_event()
			if not lecture_seule and commandes != null and commandes.actif():
				_glissement.call(mouvement.position)
				_dessine = []
		return
	if bouton == null or bouton.button_index != MOUSE_BUTTON_LEFT:
		return   # bouton droit : à la carte
	if not bouton.pressed:
		if _glissement.is_valid() or not _parent_defile():
			accept_event()
		_glissement = Callable()
		return
	# 0.17.0 : dans un onglet qui défile (tactile), un appui hors des organes lui revient (défilement au doigt).
	if not _organe_a(bouton.position) and _parent_defile():
		return
	accept_event()
	_glissement = Callable()
	if lecture_seule or commandes == null or not commandes.actif():
		return
	_dernier_clic = bouton.position
	for zone in _zones_glisser:
		if (zone["rect"] as Rect2).has_point(bouton.position):
			_glissement = zone["action"]
			break
	for cible in _cibles:
		if (cible["rect"] as Rect2).has_point(bouton.position):
			(cible["action"] as Callable).call()
			_dessine = []
			return


## Cran de molette : sur un organe, il le règle (sens > 0 vers le haut : vers l'avant, vers tribord ; Maj : barre de
## 5°) et la carte ne zoome pas ; ailleurs, il passe à la carte.
func _molette(bouton: InputEventMouseButton) -> void:
	for zone in _zones_molette:
		if (zone["rect"] as Rect2).has_point(bouton.position):
			accept_event()
			if bouton.pressed and not lecture_seule and commandes != null and commandes.actif():
				var crans := commandes.crans_molette(bouton)
				for i in absi(crans):
					(zone["action"] as Callable).call(signi(crans), bouton.shift_pressed)
				_dessine = []
			return


## 0.17.0 : vrai si un organe (cible ou zone à glisser) est au point `point`.
func _organe_a(point: Vector2) -> bool:
	for liste: Array in [_cibles, _zones_glisser]:
		for zone: Dictionary in liste:
			if (zone["rect"] as Rect2).has_point(point):
				return true
	return false


## 0.17.0 : vrai si le parent est un onglet du conning qui défile (mode tactile).
func _parent_defile() -> bool:
	var parent := get_parent()
	return parent != null and parent.has_method("defile") and bool(parent.call("defile"))


# --- Dessin ---------------------------------------------------------------------------------------------

func _draw() -> void:
	_cibles.clear()
	_zones_molette.clear()
	_zones_glisser.clear()
	_en_attente = false
	_organe_tenu = true
	var taille := taille_reference()
	Cmd.boite(self, Rect2(Vector2.ZERO, taille), Color(Style.SURFACE, 0.97), Style.BORDURE, 1.0, 8.0)
	var police := get_theme_default_font()
	if not bande:
		_texte(police, Vector2(MARGE + 2.0, MARGE + 14.0), titre + " — DISPLAY ONLY" if lecture_seule else titre, 14,
				Style.TEXTE)
	if not touche.is_empty() and not plein and not place_par_parent and not bande:
		var rappel := "%s  hide" % touche
		var largeur := police.get_string_size(rappel, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		_texte(police, Vector2(taille.x - MARGE - largeur, MARGE + 14.0), rappel, Habillage.TAILLE_LEGENDE,
				Style.TEXTE_SECONDAIRE)
	if _description == null:
		_texte(police, Vector2(MARGE, MARGE + _haut_titre() + 30.0), "OFFLINE", Habillage.TAILLE_TEXTE,
				Style.TEXTE_SECONDAIRE)
		return
	var x := MARGE
	var haut := MARGE + _haut_titre()
	var hauteur_organes := taille.y - MARGE - haut
	_organe_tenu = _tient(Protocole.GROUPE_MACHINES)
	_dessiner_transmetteurs(police, x, haut)
	_griser(Rect2(x, haut, _largeur_transmetteurs(), hauteur_organes))
	_organe_tenu = true
	_prise_commande(police, Rect2(x + (LARGEUR_LEVIER if _lignes > 1 else 0.0) + 6.0, _y_prise_machines(haut),
			LARGEUR_LIBELLES - 12.0, HAUT_PRISE), LIBELLE_PRISE, Protocole.GROUPE_MACHINES)
	x += _largeur_transmetteurs() + ECART
	var safrans := _safrans()
	if safrans.is_empty():
		_organe_tenu = _tient(Protocole.GROUPE_BARRE)
		_dessiner_barre(police, x, haut, -1, "RUDDER", LARGEUR_CADRAN, RAYON_CADRAN)
		_griser(Rect2(x, haut, LARGEUR_CADRAN, hauteur_organes))
		_organe_tenu = true
		_prise_commande(police, Rect2(x + (LARGEUR_CADRAN - LARGEUR_PRISE_PROPULSEURS) * 0.5,
				_y_pivot(haut) + RAYON_CADRAN + ECART_PRISE_BARRE, LARGEUR_PRISE_PROPULSEURS, HAUT_PRISE), LIBELLE_PRISE,
				Protocole.GROUPE_BARRE)
	else:
		for i in safrans.size():
			var x_safran := x + i * (LARGEUR_CADRAN_SAFRAN + ECART_CADRANS)
			_organe_tenu = commandes.safran_actif(i)
			_dessiner_barre(police, x_safran, haut, i, "RUDDER " + Commandes.nom_ligne(safrans[i].nom).to_upper(),
					LARGEUR_CADRAN_SAFRAN, RAYON_CADRAN_SAFRAN)
			if not commandes.safran_suit(i):
				_griser(Rect2(x_safran, haut, LARGEUR_CADRAN_SAFRAN, hauteur_organes))
			_organe_tenu = true
			_prises_safran(police, x_safran, _y_couplage(haut), i)
	x += _largeur_barres() + ECART
	if _air() != null:
		_dessiner_manometre(police, x, haut)
		x += LARGEUR_MANOMETRE + ECART
	if not _propulseurs().is_empty():
		_organe_tenu = _tient(Protocole.GROUPE_PROPULSEURS)
		var y_prise := _dessiner_propulseur(police, x, haut, hauteur_organes)
		_griser(Rect2(x, haut, LARGEUR_PROPULSEUR, hauteur_organes))
		_organe_tenu = true
		_prise_commande(police, Rect2(x + (LARGEUR_PROPULSEUR - LARGEUR_PRISE_PROPULSEURS) * 0.5, y_prise,
				LARGEUR_PRISE_PROPULSEURS, HAUT_PRISE), LIBELLE_PRISE, Protocole.GROUPE_PROPULSEURS)


## Commande par groupe : vrai si cette fenêtre tient le groupe.
func _tient(groupe: String) -> bool:
	return commandes == null or commandes.tient(groupe)


## Voile sur un organe que cette fenêtre ne tient pas (dessiné après lui, avant son bouton) ; ni dans une fenêtre qui ne fait
## qu'afficher, ni hors exercice (rien à griser : pas d'ordre voulu à montrer).
func _griser(zone: Rect2) -> void:
	if not _organe_tenu and not lecture_seule and _actif():
		draw_rect(zone, Color(Style.SURFACE, GRISE_NON_TENU))


## Bouton lumineux de prise de commande : allumé quand cette fenêtre tient `bouton`, bord qui clignote tant que sa demande
## n'est pas publiée ; un appui prend la commande, sans effet s'il est déjà allumé.
func _prise_commande(police: Font, rect: Rect2, libelle: String, bouton: String) -> void:
	var actif := _actif() and not lecture_seule
	var attente := actif and commandes.demande_en_cours(bouton)
	_en_attente = _en_attente or attente
	Cmd.bouton_lumineux(self, police, rect, libelle, _t(12), commandes.bouton_allume(bouton), Style.ACCENT, attente,
			_clignote(), actif)
	if actif:
		_cible(rect, commandes.presser.bind(bouton))


## Boutons sous le cadran d'un safran : le sien ; sous le premier, aussi SYNCHRO, à sa droite (croquis).
func _prises_safran(police: Font, x: float, y: float, indice: int) -> void:
	var groupe: String = commandes.groupe_safran(indice)
	if indice > 0:
		_prise_commande(police, Rect2(x + (LARGEUR_CADRAN_SAFRAN - LARGEUR_PRISE_SAFRAN) * 0.5, y, LARGEUR_PRISE_SAFRAN,
				HAUT_COUPLAGE), LIBELLE_PRISE, groupe)
		return
	_prise_commande(police, Rect2(x + 1.0, y, LARGEUR_PRISE_SAFRAN, HAUT_COUPLAGE), LIBELLE_PRISE, groupe)
	_prise_commande(police, Rect2(x + LARGEUR_CADRAN_SAFRAN - LARGEUR_SYNCHRO - 1.0, y, LARGEUR_SYNCHRO, HAUT_COUPLAGE),
			LIBELLE_SYNCHRO, Commandes.BOUTON_SYNCHRO)


## Titre d'un organe (petites capitales du conteneur).
func _titre_organe(police: Font, x: float, haut: float, texte: String) -> void:
	_texte(police, Vector2(x, haut + 12.0), texte, Habillage.TAILLE_LEGENDE, Style.TEXTE_SECONDAIRE)


## Transmetteur à crans (KVLCC2) : liste des positions au milieu (la position commune à toutes les lignes éclairée ; un
## appui la donne à toutes), un levier par ligne (la première à gauche des positions, les autres à droite).
func _dessiner_transmetteurs(police: Font, x: float, haut: float) -> void:
	if _continu():
		_dessiner_leviers_continus(police, x, haut)
		return
	var positions := _description.transmetteur
	_titre_organe(police, x, haut, "TELEGRAPH" if _lignes == 1 else "TELEGRAPHS")
	var y_haut := haut + HAUT_SECTION + HAUT_NOMS + 11.0
	var x_libelles := x + (LARGEUR_LEVIER if _lignes > 1 else 0.0)
	var actif := _actif()
	var voulus := PackedFloat64Array()
	for ligne in _lignes:
		voulus.append(commandes.levier_voulu(ligne) if actif else NAN)
	var pas := _course() / maxf(positions.size() - 1, 1)
	var haut_rangee := minf(pas, 26.0)
	for k in positions.size():
		var y := _y_cran(k, positions.size(), y_haut)
		var valeur := _valeur_position(positions[k])
		var toutes := actif
		for ligne in _lignes:
			toutes = toutes and absf(voulus[ligne] - valeur) <= Commandes.TOLERANCE_LEVIER
		var rangee := Rect2(x_libelles + 2.0, y - haut_rangee * 0.5 + 1.0, LARGEUR_LIBELLES - 4.0, haut_rangee - 2.0)
		if toutes:
			Cmd.boite(self, rangee, Cmd.CHOISI, Cmd.CHOISI_BORD, 1.0, 4.0)
		var libelle := positions[k].libelle
		var taille_libelle := Cmd.taille_ajustee(police, libelle, _t(Habillage.TAILLE_LEGENDE), LARGEUR_LIBELLES - 16.0)
		var largeur := police.get_string_size(libelle, HORIZONTAL_ALIGNMENT_LEFT, -1, taille_libelle).x
		var x_texte := x_libelles + (LARGEUR_LIBELLES - largeur) * 0.5 if _lignes > 1 else x_libelles + 10.0
		var couleur := Cmd.ENCRE_ALLUMEE if toutes else (Style.TEXTE_FORT if absf(valeur) < 1e-9 else Style.TEXTE)
		draw_string(police, Vector2(x_texte, y + taille_libelle * 0.36), libelle, HORIZONTAL_ALIGNMENT_LEFT, -1,
				taille_libelle, couleur)
		_cible(Rect2(x_libelles, y - pas * 0.5, LARGEUR_LIBELLES, pas), _regler_toutes.bind(valeur))
	_zone_molette(Rect2(x_libelles, haut, LARGEUR_LIBELLES, _hauteur_organes()), _molette_levier.bind(-1))
	_zone_glisser(Rect2(x_libelles, y_haut - pas * 0.5, LARGEUR_LIBELLES, _course() + pas),
			_glisser_cran.bind(-1, y_haut))
	var reels := PackedFloat64Array()
	if _etat != null:
		reels = _etat.pas if _pas_variable() else _etat.regimes
	for ligne in _lignes:
		var x_levier := x if ligne == 0 and _lignes > 1 else x_libelles + LARGEUR_LIBELLES + (ligne - 1) * LARGEUR_LEVIER
		if _lignes == 1:
			x_levier = x_libelles + LARGEUR_LIBELLES
		var reel := reels[ligne] if ligne < reels.size() else NAN
		_dessiner_levier(police, ligne, Rect2(x_levier, y_haut, LARGEUR_LEVIER, _course()), voulus[ligne], reel)
		_zone_molette(Rect2(x_levier, haut, LARGEUR_LEVIER, _hauteur_organes()),
				_molette_levier.bind(ligne if _lignes > 1 else -1))


## Un levier à crans : piste graduée à chaque position (Stop marqué), réel en remplissage depuis Stop, poignée à l'ordre
## voulu ; nom et valeurs ; à pas variable, régime, puissance et bouton DRAPEAU en plus.
func _dessiner_levier(police: Font, ligne: int, cadre: Rect2, voulu: float, reel: float) -> void:
	var positions := _description.transmetteur
	var milieu := cadre.position.x + cadre.size.x * 0.5
	var y_haut := cadre.position.y
	if _lignes > 1:
		_nom_levier(police, ligne, milieu, y_haut)
	var pas := _course() / maxf(positions.size() - 1, 1)
	var graduations := []
	for k in positions.size():
		var y := _y_cran(k, positions.size(), y_haut)
		var valeur := _valeur_position(positions[k])
		graduations.append([y, 2 if absf(valeur) < 1e-9 else 1])
		_cible(Rect2(cadre.position.x, y - pas * 0.5, cadre.size.x, pas), _regler_ligne.bind(ligne, valeur))
	_zone_glisser(Rect2(cadre.position.x, y_haut - pas * 0.5, cadre.size.x, _course() + pas),
			_glisser_cran.bind(ligne if _lignes > 1 else -1, y_haut))
	Cmd.levier_vertical(self, _piste_levier(milieu, y_haut), graduations, _y_levier(0.0, y_haut),
			_y_levier(reel, y_haut) if not is_nan(reel) else NAN, _y_levier(voulu, y_haut) if not is_nan(voulu) else NAN)
	var y_valeurs := _y_valeurs(y_haut)
	if not _pas_variable():
		_valeurs_centrees(police, milieu, y_valeurs, Unites.nombre(Unites.tours_par_minute(voulu), 1),
				"act " + Unites.nombre(Unites.tours_par_minute(reel), 1))
		return
	_valeurs_centrees(police, milieu, y_valeurs, Unites.texte_pas(voulu), "act " + Unites.texte_pas(reel))
	_details_pas(police, ligne, milieu, y_valeurs)


## Leviers continus (J4) : colonnes des lignes de part et d'autre de l'échelle de −100 à +100 % ; sous l'échelle, le
## mode de la machine (pas variable à modes).
func _dessiner_leviers_continus(police: Font, x: float, haut: float) -> void:
	_titre_organe(police, x, haut, "LEVERS")
	var y_haut := haut + HAUT_SECTION + HAUT_NOMS + 11.0
	var x_echelle := x + LARGEUR_LEVIER
	var actif := _actif()
	var milieu := x_echelle + LARGEUR_LIBELLES * 0.5
	for k in range(-10, 11):
		var y := _y_fraction(k / 10.0, y_haut)
		if k % 5 == 0:
			var texte := "STOP" if k == 0 else ("%s %d" % ["AHD" if k > 0 else "AST", absi(k) * 10] if absi(k) == 10
					else str(absi(k) * 10))
			var taille := _t(Habillage.TAILLE_LEGENDE + (1 if k == 0 else 0))
			Cmd.texte_centre(self, police, Vector2(milieu, y), texte, taille, Style.TEXTE_FORT if k == 0 else Style.TEXTE)
			var demi := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x * 0.5 + 8.0
			for cote: float in [-1.0, 1.0]:
				draw_line(Vector2(milieu + cote * demi, y), Vector2(milieu + cote * (demi + 12.0), y), Style.GRADUATION,
						1.0)
		else:
			draw_line(Vector2(milieu - 5.0, y), Vector2(milieu + 5.0, y), Style.GRADUATION, 1.0)
	_cible(Rect2(x_echelle, y_haut - 8.0, LARGEUR_LIBELLES, _course() + 16.0), _regler_toutes_au_point.bind(y_haut))
	_zone_molette(Rect2(x_echelle, haut, LARGEUR_LIBELLES, _hauteur_organes()), _molette_levier.bind(-1))
	_zone_glisser(Rect2(x_echelle, y_haut - 8.0, LARGEUR_LIBELLES, _course() + 16.0),
			_glisser_toutes_continu.bind(y_haut))
	for ligne in _lignes:
		var x_levier := x if ligne == 0 else x_echelle + LARGEUR_LIBELLES + (ligne - 1) * LARGEUR_LEVIER
		var voulu := commandes.levier_voulu(ligne) if actif else NAN
		var reel := commandes.fraction_reelle(_etat, ligne)
		_dessiner_levier_continu(police, ligne, Rect2(x_levier, y_haut, LARGEUR_LEVIER, _course()), voulu, reel)
		_zone_molette(Rect2(x_levier, haut, LARGEUR_LEVIER, _hauteur_organes()), _molette_levier.bind(ligne))
	if commandes.modes_permis():
		_dessiner_mode(police, Rect2(x_echelle + 6.0, _y_bouton(y_haut), LARGEUR_LIBELLES - 12.0, HAUT_BOUTON))


## Mode de la machine (J4) : groupe de deux segments MANŒUVRE et COMBINÉ, celui du mode publié éclairé, celui de l'ordre
## pas encore publié au bord qui clignote ; un appui sur l'autre segment change le mode de toutes les lignes.
func _dessiner_mode(police: Font, rect: Rect2) -> void:
	var actif := _actif()
	var voulu := commandes.mode_voulu(0) if actif else NAN
	var publie := voulu
	if _etat != null and not _etat.modes.is_empty():
		publie = Commandes.mode_de(_etat.modes[0])
	var indice_voulu := _indice_mode(voulu)
	var indice_publie := _indice_mode(publie)
	var attente := actif and not lecture_seule and indice_voulu >= 0 and indice_voulu != indice_publie
	_en_attente = _en_attente or attente
	var rects := Cmd.segments(self, police, rect, ["CONST RPM", "COMBINATOR"], indice_publie, _t(12),
			indice_voulu if attente else -1, _clignote(), actif and not lecture_seule)
	if actif:
		for i in rects.size():
			if i != indice_voulu:
				_cible(Rect2(rects[i].position.x, rect.position.y, rects[i].size.x, rect.size.y), _basculer_mode)


## Segment d'un mode : 0 manœuvre, 1 combiné, −1 inconnu.
static func _indice_mode(mode: float) -> int:
	if is_nan(mode):
		return -1
	return 1 if is_equal_approx(mode, Protocole.MODE_COMBINE) else 0


## Un levier continu : piste graduée tous les 10 % (Stop marqué), réel en remplissage depuis Stop, poignée à l'ordre
## voulu ; nom et valeurs ; à pas variable, régime, puissance et bouton DRAPEAU en plus (comme un levier de pas).
func _dessiner_levier_continu(police: Font, ligne: int, cadre: Rect2, voulu: float, reel: float) -> void:
	var milieu := cadre.position.x + cadre.size.x * 0.5
	var y_haut := cadre.position.y
	_nom_levier(police, ligne, milieu, y_haut)
	var graduations := []
	for k in range(-10, 11):
		graduations.append([_y_fraction(k / 10.0, y_haut), 2 if k == 0 else (1 if k % 5 == 0 else 0)])
	_cible(Rect2(cadre.position.x, y_haut - 8.0, cadre.size.x, _course() + 16.0),
			_regler_ligne_au_point.bind(ligne, y_haut))
	_zone_glisser(Rect2(cadre.position.x, y_haut - 8.0, cadre.size.x, _course() + 16.0),
			_glisser_ligne_continu.bind(ligne, y_haut))
	Cmd.levier_vertical(self, _piste_levier(milieu, y_haut), graduations, _y_fraction(0.0, y_haut),
			_y_fraction(reel, y_haut) if not is_nan(reel) else NAN, _y_fraction(voulu, y_haut) if not is_nan(voulu)
			else NAN)
	var y_valeurs := _y_valeurs(y_haut)
	if not _pas_variable():
		var regime := _etat.regimes[ligne] if _etat != null and ligne < _etat.regimes.size() else NAN
		_valeurs_centrees(police, milieu, y_valeurs, Commandes.texte_fraction(voulu),
				"act " + Unites.nombre(Unites.tours_par_minute(regime), 0))
		return
	var pas := _etat.pas[ligne] if _etat != null and ligne < _etat.pas.size() else NAN
	_valeurs_centrees(police, milieu, y_valeurs, Commandes.texte_fraction(voulu), "pitch " + Unites.texte_pas(pas))
	_details_pas(police, ligne, milieu, y_valeurs)


## Nom de la ligne au-dessus de son levier, dans la couleur de son bord.
func _nom_levier(police: Font, ligne: int, milieu: float, y_haut: float) -> void:
	var nom := _description.helices[ligne].nom
	Cmd.texte_centre(self, police, Vector2(milieu, y_haut - 19.0), Commandes.nom_ligne(nom),
			_t(Habillage.TAILLE_LEGENDE + 1), _couleur_bord(nom))


## Piste d'un levier (px) centrée sur `milieu`, de y_haut à y_haut + course (un peu au-delà des crans extrêmes).
func _piste_levier(milieu: float, y_haut: float) -> Rect2:
	return Rect2(milieu - 8.0, y_haut - 6.0, 16.0, _course() + 12.0)


## Sous un levier de pas : régime et puissance de la ligne, bouton lumineux DRAPEAU (éclairé en orange quand la ligne
## est débrayée d'après l'état publié ; bord qui clignote tant que l'ordre n'est pas publié).
func _details_pas(police: Font, ligne: int, milieu: float, y_valeurs: float) -> void:
	var regime := _etat.regimes[ligne] if _etat != null and ligne < _etat.regimes.size() else NAN
	var puissance := _etat.puissances[ligne] if _etat != null and ligne < _etat.puissances.size() else NAN
	for k in 2:
		var texte := Unites.nombre(Unites.tours_par_minute(regime), 0) + " rpm" if k == 0 \
				else Unites.texte_puissance(puissance)
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
		_texte(police, Vector2(milieu - largeur * 0.5, y_valeurs + 36.0 + 16.0 * k), texte, Habillage.TAILLE_LEGENDE,
				Style.TEXTE_SECONDAIRE)
	if commandes != null and commandes.drapeau_permis(ligne):
		var voulu_drapeau := _actif() and commandes.drapeau_voulu(ligne)
		var publie := voulu_drapeau
		if _etat != null and ligne < _etat.drapeaux.size():
			publie = _etat.drapeaux[ligne]
		var attente := _actif() and not lecture_seule and _etat != null and voulu_drapeau != publie
		_en_attente = _en_attente or attente
		var rect := Rect2(milieu - LARGEUR_LEVIER * 0.5 + 4.0, y_valeurs + 60.0, LARGEUR_LEVIER - 8.0, HAUT_BOUTON)
		Cmd.bouton_lumineux(self, police, rect, "FEATHER", _t(11), publie, Style.AVERTISSEMENT, attente, _clignote(),
				_actif() and not lecture_seule)
		_cible(rect, _basculer_drapeau.bind(ligne))


## Manomètre d'air de lancement (J4) : de 0 à pression_max en bar, zones rouge (sous la pression minimale de
## lancement) et orange (jusqu'à l'alarme), aiguille à la pression publiée ; voyant des compresseurs et alarmes dessous.
func _dessiner_manometre(police: Font, x: float, haut: float) -> void:
	var air := _air()
	_titre_organe(police, x, haut, "STARTING AIR")
	var maximum := air.pression_max / PASCALS_PAR_BAR
	var minimum := air.pression_min / PASCALS_PAR_BAR
	var alarme := air.pression_alarme / PASCALS_PAR_BAR
	var centre := Vector2(x + LARGEUR_MANOMETRE * 0.5, haut + HAUT_SECTION + HAUT_NOMS + 56.0)
	var pression := _etat.pression_air / PASCALS_PAR_BAR if _etat != null else NAN
	Cmd.manometre(self, police, centre, RAYON_MANOMETRE, maximum, minimum, alarme, pression,
			5.0 if maximum <= 40.0 else 10.0, _t(10))
	var couleur := Style.TEXTE_FORT
	if not is_nan(pression) and pression < alarme:
		couleur = Style.ALARME if pression < minimum else Style.AVERTISSEMENT
	var fixe := Habillage.police_chasse_fixe()
	var texte_pression := Unites.nombre(pression, 1)
	var largeur_pression := fixe.get_string_size(texte_pression, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(16)).x
	var largeur_unite := police.get_string_size(" bar", HORIZONTAL_ALIGNMENT_LEFT, -1, _t(11)).x
	var x_valeur := centre.x - (largeur_pression + largeur_unite) * 0.5
	var y_valeur := centre.y + RAYON_MANOMETRE + 18.0
	draw_string(fixe, Vector2(x_valeur, y_valeur), texte_pression, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(16), couleur)
	_texte(police, Vector2(x_valeur + largeur_pression, y_valeur), " bar", 11, Style.TEXTE_SECONDAIRE)
	# Voyant des compresseurs (éclairé quand ils tournent) ; alarmes de la machine.
	var y_voyant := y_valeur + 20.0
	var en_marche := _etat != null and _etat.compresseurs_air
	Cmd.voyant(self, Vector2(x + 14.0, y_voyant - 4.0), 6.0, en_marche, Style.MARCHE)
	_texte(police, Vector2(x + 26.0, y_voyant), "COMPRESSORS", 11, Style.TEXTE if en_marche else Style.TEXTE_SECONDAIRE)
	if _etat != null:
		for i in _etat.alarmes_machine.size():
			var ligne := Conning.texte_alarme(_etat.alarmes_machine[i])
			var t := Cmd.taille_ajustee(police, ligne, _t(Habillage.TAILLE_LEGENDE), LARGEUR_MANOMETRE)
			var largeur := police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
			draw_string(police, Vector2(centre.x - largeur * 0.5, y_voyant + 18.0 + 14.0 * i), ligne,
					HORIZONTAL_ALIGNMENT_LEFT, -1, t, Style.ALARME)


## Cadran de la barre (`safran` −1) ou d'un safran commandé un à un : arc sous le pivot (barre à tribord : pelle vers la
## droite), réel en remplissage et pelle, ordre voulu en triangle ; un appui ou un glissé sur le cadran donne la barre
## du point touché (au degré) ; valeurs voulue et réelle dessous.
func _dessiner_barre(police: Font, x: float, haut: float, safran: int, titre_barre: String, largeur_cadran: float,
		rayon: float) -> void:
	_titre_organe(police, x, haut, titre_barre)
	_zone_molette(Rect2(x, haut, largeur_cadran, _hauteur_organes()), _molette_barre.bind(safran))
	var barre_max := maxf(rad_to_deg(_description.barre_max), 1.0)
	var centre := Vector2(x + largeur_cadran * 0.5, _y_pivot(haut))
	var actif := _actif()
	var voulue := NAN
	if actif:
		voulue = commandes.barre_voulue() if safran < 0 else commandes.barre_safran_voulue(safran)
	var reelle := NAN
	var indice_reel := maxi(safran, 0)
	if _etat != null and indice_reel < _etat.barres.size():
		reelle = rad_to_deg(_etat.barres[indice_reel])
	Cmd.safran(self, police, centre, rayon, barre_max, DEBATTEMENT_AIGUILLE, reelle, voulue, _t(10),
			20 if bande else 10)
	var zone := Rect2(x, centre.y - 8.0, largeur_cadran, rayon + 26.0)
	_cible(zone, _regler_barre_au_point.bind(safran, centre, barre_max))
	_zone_glisser(zone, _glisser_barre.bind(safran, centre, barre_max))
	_valeurs_centrees(police, centre.x, centre.y + rayon + 38.0,
			Unites.texte_barre(deg_to_rad(voulue)) if not is_nan(voulue) else "--°",
			"act " + (Unites.texte_barre(deg_to_rad(reelle)) if not is_nan(reelle) else "--°"))


## Levier commun des propulseurs (J6a) : piste couchée graduée tous les 10 % (zéro au milieu, tribord à droite), réel
## (du premier propulseur en service) en remplissage, poignée à l'ordre commun voulu ; un appui sur un cran donne ses
## 10 %, un glissé le pour cent du point. Plusieurs propulseurs (0.15.1) : plan de l'avant et boutons lumineux des
## propulseurs en service. Sans puissance (mode requis de la machine) : levier éteint, boutons sombres sans effet. Rend
## l'ordonnée libre pour le bouton de prise de commande.
func _dessiner_propulseur(police: Font, x: float, haut: float, hauteur: float) -> float:
	var propulseurs := _propulseurs()
	var montre := commandes.propulseur_montre()
	var propulseur := propulseurs[montre]
	var plusieurs := propulseurs.size() > 1
	var alimentes := commandes.propulseurs_alimentes()
	_titre_organe(police, x, haut, "BOW THRUSTERS" if plusieurs else _nom_propulseur(propulseur.nom))
	var avec_plan := commandes.choix_commande()
	var y := haut + Y_LEVIER_PROPULSEUR if avec_plan else haut + maxf(HAUT_SECTION + HAUT_NOMS + 30.0, hauteur * 0.45)
	_zone_molette(Rect2(x, haut, LARGEUR_PROPULSEUR, y + 60.0 - haut), _molette_propulseur)
	var gauche := x + 18.0
	var droite := x + LARGEUR_PROPULSEUR - 18.0
	var actif := _actif()
	var voulu := commandes.propulseur_voulu() if actif else NAN
	var pas := (droite - gauche) / (CRANS_PROPULSEUR - 1)
	var graduations := []
	for k in CRANS_PROPULSEUR:
		var fraction := (k - (CRANS_PROPULSEUR - 1) * 0.5) * Commandes.PAS_PROPULSEUR
		var xc := gauche + k * pas
		graduations.append([xc, 2 if k * 2 == CRANS_PROPULSEUR - 1 else (1 if k % 5 == 0 else 0)])
		_cible(Rect2(xc - pas * 0.5, y - 24.0, pas, 44.0), _regler_propulseur.bind(fraction))
	_zone_glisser(Rect2(gauche - pas * 0.5, y - 24.0, droite - gauche + pas, 44.0),
			_glisser_propulseur.bind(gauche, droite))
	var publie := _etat.propulseur(propulseur.nom) if _etat != null else null
	var reel := publie.reel if publie != null else NAN
	Cmd.levier_horizontal(self, Rect2(gauche - 6.0, y - 7.0, droite - gauche + 12.0, 14.0), graduations,
			_x_fraction(0.0, gauche, droite), _x_fraction(reel, gauche, droite) if not is_nan(reel) else NAN,
			_x_fraction(voulu, gauche, droite) if not is_nan(voulu) else NAN, alimentes)
	_texte(police, Vector2(gauche - 14.0, y + 32.0), "P", Habillage.TAILLE_LEGENDE, Style.BABORD)
	_texte(police, Vector2(droite - 4.0, y + 32.0), "S", Habillage.TAILLE_LEGENDE, Style.TRIBORD)
	Cmd.texte_centre(self, police, Vector2((gauche + droite) * 0.5, y + 27.0), "0", _t(Habillage.TAILLE_LEGENDE),
			Style.TEXTE_SECONDAIRE)
	var texte_voulu := Unites.texte_propulseur(voulu) if not is_nan(voulu) else "--- %"
	var texte_reel := "act " + (Unites.texte_propulseur(reel) if not is_nan(reel) else "--- %")
	_valeurs_centrees(police, (gauche + droite) * 0.5, y + 50.0, texte_voulu, texte_reel, alimentes)
	if avec_plan:
		_dessiner_plan_propulseurs(police, Rect2(x + 8.0, y + Y_PLAN_PROPULSEURS, LARGEUR_PROPULSEUR - 16.0,
				HAUT_PLAN_PROPULSEURS), alimentes)
		return y + Y_PLAN_PROPULSEURS + HAUT_PLAN_PROPULSEURS + ECART_PRISE_PROPULSEURS
	return y + Y_PRISE_PROPULSEUR


## 0.15.1 : plan de l'avant du navire (étrave à droite, `Commandes.contour_plan`) et un bouton lumineux par propulseur
## (places de `Commandes.rectangles_plan`, le plus avancé à droite, hauteur portée à la cible tactile) : éclairé quand il
## est en service d'après l'état publié, sombre sinon, bord qui clignote tant que l'ordre n'est pas publié ; libellé :
## son numéro. Sans puissance, tous sombres et sans effet. Appui : le propulseur mis en service ou arrêté ; molette sur
## le plan : combinaison suivante ou précédente.
func _dessiner_plan_propulseurs(police: Font, cadre: Rect2, alimentes: bool) -> void:
	var contour := Commandes.contour_plan(cadre)
	draw_colored_polygon(contour, Style.SECTION)
	draw_polyline(contour, Style.CADRE, 1.5, true)
	draw_dashed_line(contour[0], contour[-1], Style.BORDURE, 1.0, 4.0)
	var propulseurs := _propulseurs()
	var rects := Commandes.rectangles_plan(propulseurs, cadre)
	var actif := _actif() and alimentes
	if actif:
		_zone_molette(cadre, _molette_choisis)
	var publies := _etat.choisis if _etat != null else -1
	for i in rects.size():
		var voulu := actif and commandes.propulseur_choisi(i)
		var publie := voulu if publies < 0 else actif and (publies >> i) & 1 == 1
		var attente := actif and not lecture_seule and publies >= 0 and voulu != publie
		_en_attente = _en_attente or attente
		var rect := rects[i]
		var hauteur := minf(maxf(rect.size.y, HAUT_BOUTON + 2.0), cadre.size.y - 4.0)
		rect = Rect2(rect.position.x, rect.get_center().y - hauteur * 0.5, rect.size.x, hauteur)
		Cmd.bouton_lumineux(self, police, rect, _nom_propulseur(propulseurs[i].nom).replace(" THRUSTER", "")
				.trim_prefix("BOW "), _t(15), publie,
				Style.ACCENT, attente, _clignote(), actif and not lecture_seule)
		if actif:
			_cible(rect, _basculer_propulseur.bind(i))


# --- Aides -------------------------------------------------------------------------------------------------

## Valeurs voulues montrées : commandes actives, ou lecture seule (ordres en cours publiés par le serveur).
func _actif() -> bool:
	return commandes != null and (commandes.actif() or lecture_seule)


func _pas_variable() -> bool:
	return commandes != null and _description != null and commandes.pas_variable()


## Leviers continus (J4, ferries).
func _continu() -> bool:
	return commandes != null and _description != null and commandes.leviers_continus()


## Air de lancement du navire (J4) ; null s'il n'en publie pas.
func _air() -> Protocole.AirLancement:
	return _description.air_lancement if _description != null else null


func _propulseurs() -> Array[Protocole.Propulseur]:
	if commandes == null or _description == null:
		return []
	return commandes.propulseurs_commandes()


## Safrans commandés un à un (un cadran chacun) ; vide : barre commune, un cadran.
func _safrans() -> Array[Protocole.Safran]:
	if commandes == null or _description == null:
		return []
	return commandes.safrans_commandes()


func _largeur_transmetteurs() -> float:
	return LARGEUR_LIBELLES + _lignes * LARGEUR_LEVIER


func _largeur_barres() -> float:
	var safrans := _safrans().size()
	if safrans == 0:
		return LARGEUR_CADRAN
	return safrans * LARGEUR_CADRAN_SAFRAN + (safrans - 1) * ECART_CADRANS


## Valeur d'une position pour les leviers : régime, ou pas d'un navire à pas variable.
func _valeur_position(position_transmetteur: Protocole.PositionTransmetteur) -> float:
	return commandes.valeur_position(position_transmetteur) if commandes != null else position_transmetteur.regime


## Ordonnée du cran `k` (0 : le plus en arrière, en bas) parmi `nombre`.
func _y_cran(k: int, nombre: int, y_haut: float) -> float:
	if nombre <= 1:
		return y_haut + _course() * 0.5
	return y_haut + _course() * (1.0 - float(k) / (nombre - 1))


## Ordonnée d'un levier (régime ou pas) : entre les crans des deux positions qui l'encadrent, bornée aux crans
## extrêmes.
func _y_levier(valeur: float, y_haut: float) -> float:
	var positions := _description.transmetteur
	var nombre := positions.size()
	if nombre == 0:
		return y_haut + _course()
	if valeur <= _valeur_position(positions[0]):
		return _y_cran(0, nombre, y_haut)
	for k in range(1, nombre):
		if valeur <= _valeur_position(positions[k]):
			var ecart := _valeur_position(positions[k]) - _valeur_position(positions[k - 1])
			var t := (valeur - _valeur_position(positions[k - 1])) / ecart if ecart > 0.0 else 1.0
			return lerpf(_y_cran(k - 1, nombre, y_haut), _y_cran(k, nombre, y_haut), t)
	return _y_cran(nombre - 1, nombre, y_haut)


## Ordonnée d'un levier continu (fraction de −1 à +1 : de bas en haut de la course).
func _y_fraction(fraction: float, y_haut: float) -> float:
	return y_haut + _course() * (1.0 - (clampf(fraction, -1.0, 1.0) + 1.0) * 0.5)


## Fraction d'un levier continu au point d'ordonnée `y` (au pour cent).
func _fraction_au_point(y: float, y_haut: float) -> float:
	return clampf(roundf((1.0 - 2.0 * (y - y_haut) / _course()) * 100.0) / 100.0, -1.0, 1.0)


static func _x_fraction(fraction: float, gauche: float, droite: float) -> float:
	return lerpf(gauche, droite, (clampf(fraction, -1.0, 1.0) + 1.0) * 0.5)


## Ordonnée de base (ligne de la valeur voulue) sous un levier dont la course commence à `y_haut`.
func _y_valeurs(y_haut: float) -> float:
	return y_haut + _course() + 28.0


## Haut des boutons (DRAPEAU, mode) sous un levier de pas dont la course commence à `y_haut`.
func _y_bouton(y_haut: float) -> float:
	return _y_valeurs(y_haut) + 60.0


## Pivot des cadrans de barre et de safran, sous le titre des organes (`haut` : haut des organes).
static func _y_pivot(haut: float) -> float:
	return haut + HAUT_SECTION + Y_PIVOT


## Haut du bouton MACHINES, sous l'échelle des leviers (`haut` : haut des organes).
func _y_prise_machines(haut: float) -> float:
	return haut + HAUT_SECTION + HAUT_NOMS + 11.0 + _course() + ECART_PRISE_MACHINES


## Haut des boutons de prise de commande sous les cadrans des safrans.
static func _y_couplage(haut: float) -> float:
	return _y_pivot(haut) + RAYON_CADRAN_SAFRAN + ECART_COUPLAGE


## Titre d'un propulseur seul, en anglais : « BOW THRUSTER », « BOW THRUSTER 2 », « STERN THRUSTER ».
static func _nom_propulseur(nom: String) -> String:
	if nom.begins_with("etrave"):
		return ("BOW THRUSTER " + nom.substr(7)).strip_edges()
	if nom.begins_with("arriere"):
		return ("STERN THRUSTER " + nom.substr(8)).strip_edges()
	return nom.replace("_", " ").to_upper() + " THRUSTER"


func _couleur_bord(nom: String) -> Color:
	return Style.BABORD if nom == "babord" else (Style.TRIBORD if nom == "tribord" else Style.TEXTE)


func _cible(rect: Rect2, action: Callable) -> void:
	if _organe_tenu:
		_cibles.append({"rect": rect, "action": action})


func _zone_molette(rect: Rect2, action: Callable) -> void:
	if _organe_tenu:
		_zones_molette.append({"rect": rect, "action": action})


func _zone_glisser(rect: Rect2, action: Callable) -> void:
	if _organe_tenu:
		_zones_glisser.append({"rect": rect, "action": action})


## Hauteur des organes, du titre de leur section au bas du pupitre.
func _hauteur_organes() -> float:
	return taille_reference().y - MARGE - (MARGE + _haut_titre())


## 0.16.0 : course des leviers (px) : COURSE, ou COURSE_BANDE dans la bande de vue_conning.
func _course() -> float:
	return COURSE_BANDE if bande else COURSE


## 0.16.0 : hauteur de la rangée du titre (px) : aucune dans la bande de vue_conning.
func _haut_titre() -> float:
	return 0.0 if bande else HAUT_TITRE


## Phase visible du clignotement d'un ordre en attente.
static func _clignote() -> bool:
	return fmod(Time.get_ticks_msec() / 1000.0, 2.0 * PERIODE_ATTENTE) < PERIODE_ATTENTE


func _molette_levier(sens: int, _maj: bool, ligne: int) -> void:
	commandes.levier_molette(ligne, sens)


func _molette_barre(sens: int, maj: bool, safran: int) -> void:
	if safran < 0:
		commandes.barre_de(sens * (5.0 if maj else 1.0))
	else:
		commandes.barre_safran_de(safran, sens * (5.0 if maj else 1.0))


func _molette_propulseur(sens: int, _maj: bool) -> void:
	commandes.propulseur_de(sens)


func _molette_choisis(sens: int, _maj: bool) -> void:
	var nombre := Commandes.masque_tous(_propulseurs().size()) + 1
	commandes.regler_choisis(posmod(commandes.choisis_voulus() + sens, nombre))


func _basculer_propulseur(indice: int) -> void:
	commandes.basculer_propulseur(indice)


func _regler_toutes(valeur: float) -> void:
	commandes.leviers_a(valeur)


func _regler_ligne(ligne: int, valeur: float) -> void:
	if _lignes > 1:
		commandes.levier_a(ligne, valeur)
	else:
		commandes.leviers_a(valeur)


func _basculer_drapeau(ligne: int) -> void:
	commandes.basculer_drapeau(ligne)


func _basculer_mode() -> void:
	commandes.basculer_mode()


func _regler_ligne_au_point(ligne: int, y_haut: float) -> void:
	commandes.levier_a(ligne, _fraction_au_point(_dernier_clic.y, y_haut))


func _regler_toutes_au_point(y_haut: float) -> void:
	commandes.leviers_a(_fraction_au_point(_dernier_clic.y, y_haut))


func _regler_propulseur(fraction: float) -> void:
	commandes.propulseur_a(fraction)


## 0.17.0 : appui sur le cadran de la barre ou d'un safran : barre du point touché.
func _regler_barre_au_point(safran: int, centre: Vector2, barre_max: float) -> void:
	_glisser_barre(_dernier_clic, safran, centre, barre_max)


# --- Glissés (0.17.0) : seul un changement de valeur donne un ordre -------------------------------------------------

## Levier à crans (`ligne` −1 : toutes les lignes) : cran le plus proche du point.
func _glisser_cran(point: Vector2, ligne: int, y_haut: float) -> void:
	var positions := _description.transmetteur
	if positions.is_empty():
		return
	var k := clampi(roundi((1.0 - (point.y - y_haut) / _course()) * (positions.size() - 1)), 0, positions.size() - 1)
	var valeur := _valeur_position(positions[k])
	if ligne < 0:
		if not _toutes_a(valeur):
			commandes.leviers_a(valeur)
	elif absf(commandes.levier_voulu(ligne) - valeur) > Commandes.TOLERANCE_LEVIER:
		_regler_ligne(ligne, valeur)


## Échelle des leviers continus : toutes les lignes au pour cent du point.
func _glisser_toutes_continu(point: Vector2, y_haut: float) -> void:
	var fraction := _fraction_au_point(point.y, y_haut)
	if not _toutes_a(fraction):
		commandes.leviers_a(fraction)


## Levier continu d'une ligne : pour cent du point.
func _glisser_ligne_continu(point: Vector2, ligne: int, y_haut: float) -> void:
	var fraction := _fraction_au_point(point.y, y_haut)
	if absf(commandes.levier_voulu(ligne) - fraction) > Commandes.TOLERANCE_LEVIER:
		commandes.levier_a(ligne, fraction)


## Piste des propulseurs : ordre commun au pour cent du point.
func _glisser_propulseur(point: Vector2, gauche: float, droite: float) -> void:
	var fraction := clampf(roundf(((point.x - gauche) / maxf(droite - gauche, 1.0) * 2.0 - 1.0) * 100.0) / 100.0,
			-1.0, 1.0)
	if absf(commandes.propulseur_voulu() - fraction) > Commandes.TOLERANCE_PROPULSEUR:
		commandes.propulseur_a(fraction)


## Cadran de la barre (`safran` −1) ou d'un safran : barre du point, au degré (sans effet au-dessus du pivot).
func _glisser_barre(point: Vector2, safran: int, centre: Vector2, barre_max: float) -> void:
	var degres := Cmd.barre_au_point(point, centre, barre_max, DEBATTEMENT_AIGUILLE)
	if is_nan(degres):
		return
	degres = clampf(roundf(degres), -floorf(barre_max), floorf(barre_max)) + 0.0
	if safran < 0:
		if absf(commandes.barre_voulue() - degres) > 1e-6:
			commandes.barre_a(degres)
	elif absf(commandes.barre_safran_voulue(safran) - degres) > 1e-6:
		commandes.barre_safran_a(safran, degres)


## Vrai si toutes les lignes sont voulues à `valeur`.
func _toutes_a(valeur: float) -> bool:
	for ligne in _lignes:
		if absf(commandes.levier_voulu(ligne) - valeur) > Commandes.TOLERANCE_LEVIER:
			return false
	return true


func _texte(police: Font, ou: Vector2, texte: String, taille: int, couleur: Color) -> void:
	draw_string(police, ou, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(taille), couleur)


## 0.16.0 : taille de police dessinée : au moins TAILLE_MIN_BANDE dans la bande de vue_conning.
func _t(taille: int) -> int:
	return maxi(taille, TAILLE_MIN_BANDE) if bande else taille


## Valeur voulue (chasse fixe, claire) puis réelle (atténuée), centrées sous un organe.
func _valeurs_centrees(police: Font, milieu: float, y: float, voulue: String, reelle: String, vive := true) -> void:
	var fixe := Habillage.police_chasse_fixe()
	var largeur := fixe.get_string_size(voulue, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(15)).x
	draw_string(fixe, Vector2(milieu - largeur * 0.5, y), voulue, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(15),
			Style.TEXTE_FORT if _actif() and vive else Style.TEXTE_SECONDAIRE)
	largeur = police.get_string_size(reelle, HORIZONTAL_ALIGNMENT_LEFT, -1, _t(Habillage.TAILLE_LEGENDE)).x
	_texte(police, Vector2(milieu - largeur * 0.5, y + 18.0), reelle, Habillage.TAILLE_LEGENDE, Style.TEXTE_SECONDAIRE)


## Valeurs montrées : le pupitre n'est redessiné que si l'une change (ou, ordre en attente, au clignotement).
func _valeurs() -> Array:
	var valeurs := [_description, _actif(), touche, size, plein, lecture_seule, palette, titre]
	if _en_attente:
		valeurs.append(_clignote())
	if commandes != null:
		valeurs.append(commandes.valeurs_commande())
	if _actif():
		valeurs.append(commandes.barre_voulue())
		for i in _safrans().size():
			valeurs.append(commandes.barre_safran_voulue(i))
		for ligne in _lignes:
			valeurs.append(commandes.levier_voulu(ligne))
			valeurs.append(commandes.drapeau_voulu(ligne))
			valeurs.append(commandes.mode_voulu(ligne))
		valeurs.append(commandes.propulseur_voulu())
		valeurs.append(commandes.choisis_voulus())
		valeurs.append(commandes.propulseurs_alimentes())
	if _etat != null:
		valeurs.append(_etat.barres)
		valeurs.append(_etat.regimes)
		valeurs.append(_etat.pas)
		valeurs.append(_etat.puissances)
		valeurs.append(_etat.drapeaux)
		valeurs.append(_etat.pression_air)
		valeurs.append(_etat.compresseurs_air)
		valeurs.append(_etat.alarmes_machine)
		for propulseur in _etat.propulseurs:
			valeurs.append(propulseur.reel)
		valeurs.append(_etat.choisis)
		valeurs.append(_etat.modes)
	return valeurs


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.set_value("pupitre", "affiche", affiche)
	var erreur := fichier.save(fichier_reglages)
	if erreur != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS réglage du pupitre non enregistré dans %s (erreur %d)" % [fichier_reglages, erreur])
