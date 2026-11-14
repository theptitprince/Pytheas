# ETDEL © 2026 — Phileas ECDIS : écran ECDIS à la manière du Sperry VisionMaster FT (rôle de fenêtre ecdis, J18)
#
# Étape 1 (contenu validé par ETDEL le 14/11/2026) : carte S-57, navire propre, configuration de l'affichage. Ni cibles,
# ni outils, ni routes, ni alertes. Zones, libellés et comportements d'après la note docs/recherches/ecdis_visionmaster_ft.md
# (Sperry Marine, VisionMaster FT ECDIS User Guide 65900012 rév. A, « UG c-p », lue sans ses figures) ; rien n'est
# recopié d'une figure, sans logo ; libellés à bord en anglais, ceux de la notice.
#
# Carte : rendu S-57 commun (socle/carte_s57/carte_s57.gd), cellules du paquet de la zone (client_pytheas
# carte_s57_recue), choisies selon l'échelle ; palettes Day Bright, Dusk, Night (S-52) ; « Overscale » orange en haut à
# droite quand l'échelle dépasse celle de la cellule dessinée, trame de pointillés verticaux au-delà du double (UG 4-5 à
# 4-7) ; « No Chart » sans cellule ; barre d'échelle verticale en bas à gauche (UG 3-48) ; flèche du nord (UG 3-19).
# Présentation : TM seul, navire replacé quand il sort des limites TM (90 % de la fenêtre, UG 3-20) ; N UP (défaut) et
# C UP (cap du moment, figé), retour en N UP après 30 s de cap invalide (UG 3-18, 6-5) ; échelle A (celle de la cellule
# sous le navire) ou manuelle, 1:500 à 1:20 000 000 (UG 3-26) ; clic droit sur la carte : Pan, Off-centre Own Ship,
# Zoom Here, Centre (UG 3-23).
# Aspect (ETDEL : l'étape 1 était trop loin d'un VisionMaster FT) d'après l'écran complet de la notice ECDIS-E 65934012
# rév. B (UG 2-7, 2-9, 2-10, ch. 12, figures vues), et la photo officielle Sperry de l'écran large (ibs2.png, regardée
# seulement) pour les couleurs : thème aubergine, champs en creux à valeurs vertes, boutons mauves en relief.
# Panneau CID à gauche, sur toute la hauteur (écran large, UG 2-7) : onglets Default (HDG et règle, STW, POS, COG et
# règle, SOG avant, au milieu et arrière), Docking (HDG, COG, ROT et son échelle, SOG) et Environment (vent vrai et
# relatif, profondeur et son historique avec l'isobathe de sécurité, tangage et roulis) ; date et heure UTC en bas.
# Upper Toolbar au-dessus de la carte, en deux lignes : HDG/COG et STW/SOG (valeur, unité, source ; un capteur de chaque
# sorte par navire : pas de menu Sensors), T Vector et sa durée, S-57 - Metres, N UP / C UP et TM, ◄ échelle (A) ►,
# affichage de la carte. Lower Toolbar (surgit au bas de l'écran) : position, source, qualité ; Curs (fenêtre Cursor) et
# date-heure UTC ; Display Base et Display Chart (à maintien) ; Centre ; STD (clic droit : Chart Settings) ; CID
# (panneau montré ou masqué) ; Show Menu. Main Menu en grille en bas à droite au survol de Show Menu, réduit à
# Charts → Settings, NAV Tools → Display Settings, Brilliance → Day Night Modes ; fenêtres flottantes déplaçables
# (barre de titre, ^ et X).
# Navire propre (règle 4 : mesures seules, etat_carte_mesure du poste ; sans GPS : ni navire ni prédicteur) : contour à
# l'échelle (Lpp × B de la description), double cercle de 6 et 3 mm s'il ferait moins de 6 mm ; ligne de foi jusqu'au
# bord ; vecteur depuis O (UG : depuis le CCRP), graduations d'une minute, la sixième doublée, flèche double fond,
# simple eau ; prédicteur (socle/predicteur_ecdis.gd, § 6.4) en contours orange fins ; trace ; navire orange si le cap
# est invalide (UG 3-5 à 3-8, 3-17, 5-25 à 5-41).
# Commande à la souris comme la boule et ses deux touches (UG 2-3, 2-14 à 2-18) : clic gauche choisir ou basculer, clic
# droit liste ; données vertes, invalides en tirets orange, absentes en tirets rouges, commandes blanches, survol jaune
# (UG 3-8, 3-12).
# Réglages gardés côté poste (fichier_reglages, user://), sauf --capture et --sans-reglages.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const CarteS57 := preload("res://socle/carte_s57/carte_s57.gd")
const Repere := preload("res://socle/repere.gd")
const Geo := preload("res://socle/geo.gd")
const PredicteurEcdis := preload("res://socle/predicteur_ecdis.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const Manoeuvre := preload("res://poste/manoeuvre.gd")
const Carte2D := preload("res://poste/carte_2d.gd")

static var fichier_reglages := "user://ecdis.cfg"

const NOEUD := 1852.0 / 3600.0
const MILLE := 1852.0
## Hauteur des barres d'outils (px logiques). ESTIME : deux lignes de texte de 14 px.
const HAUT_BARRE := 46.0
## La Lower Toolbar surgit quand le curseur arrive à ce nombre de px du bas, et se replie quand il remonte au-dessus
## d'elle (UG 2-12). ESTIME.
const ZONE_SURGIR := 6.0
## Limites TM : 90 % de la fenêtre (UG 3-20) ; le navire replacé est posé à 95 % de la limite, à l'opposé de sa route.
const LIMITE_TM := 0.9
const REPLACEMENT_TM := 0.95
## Échelles des touches Up/Down et de la molette, de 1:500 à 1:20 000 000 (bornes : UG 3-26). ESTIME : suite 1-2-5.
const ECHELLES: Array[float] = [500.0, 1000.0, 2000.0, 5000.0, 10000.0, 20000.0, 50000.0, 100000.0, 200000.0,
		500000.0, 1e6, 2e6, 5e6, 1e7, 2e7]
const ECHELLE_DEFAUT := 20000.0        # ESTIME : échelle manuelle sans cellule sous le navire
## Cap invalide depuis 30 s : retour en N UP (UG 3-18, 6-5).
const CAP_PERDU_MS := 30000
## COG en tirets sous 0,5 nœud (UG 3-12).
const COG_MIN := 0.5 * NOEUD
## Navire à l'échelle s'il fait au moins 6 mm, sinon deux cercles de 6 et 3 mm de diamètre (UG 3-5) ; mm → px logiques
## au pixel de CarteS57.TAILLE_PIXEL_M (0,28 mm, ESTIME du rendu commun).
const NAVIRE_MIN_MM := 6.0
const CERCLES_MM: Array[float] = [6.0, 3.0]
## Vecteur : 6 min par défaut (MSC.1/Circ.1609, § 6.4), de 1 à 60 min (ESTIME, comme le radar) ; graduations d'une
## minute, la sixième doublée (UG 3-6). Longueur des graduations et des flèches (px) : ESTIME.
const DUREE_VECTEUR_DEFAUT := 6.0
const DUREE_VECTEUR_MIN := 1.0
const DUREE_VECTEUR_MAX := 60.0
const DEMI_GRADUATION := 4.0
const FLECHE := 10.0
## Réglage de la durée au déplacement de la souris (boule) : px par minute. ESTIME.
const PX_PAR_MINUTE := 10.0
## Trace (Ownship History, Live : de 6 min à 24 h, UG 5-25) ; durées proposées et défaut ESTIME ; un point toutes les
## PAS_TRACE s de simulation (ESTIME).
const DUREES_TRACE: Array[float] = [6.0, 12.0, 30.0, 60.0, 120.0, 180.0, 360.0, 720.0, 1440.0]
const DUREE_TRACE_DEFAUT := 60.0
const PAS_TRACE := 10.0
## Profondeurs (Chart Settings, Depths, UG 4-75 à 4-83 d'après la note) : Safety depth, Safety contour 30 m, Shallow
## 2 m, Deep 30 m. Bornes ESTIME (champ de trois chiffres) ; pas 0,1 m.
const PROFONDEUR_MAX := 99.9
const DEFAUTS_PROFONDEURS := {"securite_sondes": 30.0, "securite": 30.0, "faible": 2.0, "grande": 30.0}
## Échelle du texte de 1,0 à 2,5 (UG, Chart Settings, Text Scale).
const TEXTE_MIN := 1.0
const TEXTE_MAX := 2.5
## Palettes (UG 12-2, Day Night Modes ; Day Black hors de cette étape) : clé de CarteS57.PALETTES, libellé, intensité des
## barres et des menus (ESTIME, comme les palettes du radar).
const PALETTES := [["DAY_BRIGHT", "Day Bright", 1.0], ["DUSK", "Dusk", 0.7], ["NIGHT", "Night", 0.45]]
## Couleurs de l'interface (# ESTIME : mesurées sur la photo officielle Sperry de l'écran ECDIS large, ibs2.png, à
## l'écran, sans l'enregistrer ; moyennes de 2 × 2 à 3 × 3 pixels, compression comprise ; complétées à l'œil sur les
## figures de la notice) : fond aubergine des panneaux et bandeaux, bloc un ton plus clair, ligne du vecteur en vigueur
## violette, ligne de l'autre sorte gris mauve, onglets gris mauve, sources en relief mauve clair, graphe bleu nuit,
## valeurs vertes (19,166,27 dans le panneau ; 5,239,3 dans le bandeau : moyenne retenue), libellés gris clair.
const AUBERGINE := Color8(55, 39, 65)
const BLOC := Color8(64, 44, 75)
const BANDE_ACTIVE := Color8(138, 96, 165)
const BANDE := Color8(86, 76, 98)
const ONGLET := Color8(114, 107, 125)
const GRAPHE := Color8(21, 11, 72)
const VERT := Color8(12, 202, 15)
const LIBELLE := Color8(160, 164, 173)
const FILET_SOMBRE := Color8(25, 18, 30)             # barre de titre de la fenêtre Cursor de la photo
## À l'œil sur la photo (ESTIME) : creux plus foncé que le fond, filet clair des creux et reliefs, bouton mauve, tirets
## rouges d'un capteur absent (Pitch et Roll de la photo).
const CHAMP := Color8(36, 25, 44)
const FILET_CLAIR := Color8(112, 98, 126)
const BOUTON := Color8(84, 64, 100)
const ROUGE := Color8(220, 50, 50)
## Orange des données invalides et de la mention Overscale (UG 3-12, 4-5) : jeton CURSR de la S-52 (DAY_BRIGHT).
const ORANGE := Color8(235, 125, 54)
## Survol jaune (UG 2-14 : texte blanc → jaune).
const JAUNE := Color8(255, 255, 60)
const BLANC := Color(1, 1, 1)
const TAILLE := 13
const TAILLE_PETITE := 11
## Upper Toolbar : largeur d'un bloc HDG/COG ou STW/SOG (px). ESTIME, proportions de la figure UG 2-7.
const LARGEUR_DONNEE := 160.0
## Panneau CID : environ 20 % de la largeur (figure UG 2-7), borné (px). ESTIME.
const PART_CID := 0.2
const CID_MIN := 250.0
const CID_MAX := 340.0
## Pages du CID de cette étape (UG ch. 12 ; Route, Sea & PSP : étapes suivantes).
const PAGES := [["default", "Default"], ["docking", "Docking"], ["environment", "Environment"]]
## ROT sous lequel le sens s'écrit « Steady » (°/min). ESTIME.
const ROT_STABLE := 0.5
## Historique de la profondeur : 10 min (axe « History Time in Minutes » de la photo), un point toutes les 5 s de
## simulation (ESTIME), échelle 0 à 50 m (axe de la photo).
const HISTORIQUE_PROFONDEUR := 600.0
const PAS_PROFONDEUR := 5.0
const PROFONDEUR_GRAPHE := 50.0
const MOIS := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
## Main Menu de cette étape : entrée, [sous-entrée, fonction].
const SOUS_MENUS := [["Charts", [["Settings", "chart"]]], ["NAV Tools", [["Display Settings", "display"]]],
		["Brilliance", [["Day Night Modes", "brilliance"]]]]
## Trame d'Overscale : traits verticaux tous les PAS_TRAME px, pointillés TIRET_TRAME / VIDE_TRAME (ESTIME, d'après le
## motif OVERSC01 de la S-52 : pointillés verticaux).
const PAS_TRAME := 12.0
const TIRET_TRAME := 2.0
const VIDE_TRAME := 4.0
## Barre d'échelle (UG 3-48, S-52 SCALEB10 et SCALEB11) : 1 mille en dixièmes, ou 10 milles en milles ; ici la plus
## longue de 0,1 à 100 milles qui tient dans 40 % de la hauteur de la carte (ESTIME), en dix segments.
const LONGUEURS_BARRE: Array[float] = [0.1, 1.0, 10.0, 100.0]

## Posés par le poste avant l'ajout à l'arbre.
var client: Node = null                # ClientPytheas
var essai := ""                        # --ecdis-essai

## Réglages (gardés).
var nord_en_haut := true
var auto := true
var denominateur := ECHELLE_DEFAUT
var vecteur_fond := true               # faux : vecteur sur l'eau
var duree_vecteur := DUREE_VECTEUR_DEFAUT
var graduations := true
var trace_active := true
var duree_trace := DUREE_TRACE_DEFAUT  # min
var silhouettes := true
var intervalle := Manoeuvre.INTERVALLE_DEFAUT
var duree_prediction := Manoeuvre.DUREE_DEFAUT
var vecteur_courbe := false
var palette := 0                       # indice de PALETTES
var couches := CarteS57.STANDARD       # Layers : Standard ou All (CarteS57.TOUT)
var scamin := true
var quatre_teintes := true
var texte_important := true
var noms := true
var feux := true
var echelle_texte := 1.0
var profondeurs := DEFAUTS_PROFONDEURS.duplicate()

var carte: CarteS57
var _zone_carte: Control                # carte sous l'Upper Toolbar
var _dessus: Control                    # navire, trame, barre d'échelle, mentions (repère de _zone_carte)
var _barres: Control                    # Upper et Lower Toolbar
var _menu: PanelContainer
var _fenetre: PanelContainer
var _fenetre_curseur: PanelContainer
var _valeurs_curseur: Array[Label] = []
var _fenetres_placees := false
var _titre_sous_menu: Label
var _liste_sous_menu: VBoxContainer
var _boutons_menu := {}
var _titre_fenetre: Label
var _corps_fenetre: VBoxContainer
var _fonction := ""
var _liste_carte: PopupMenu
var _liste_presentation: PopupMenu
var _confirmation: ConfirmationDialog
var _theme := Theme.new()
var _police := SystemFont.new()
var _etiquette_securite: Label

var _zone: Protocole.Zone = null
var _description: Protocole.DescriptionNavire = null
var _propre: Protocole.EtatNavire = null      # navire de la carte (etat_carte_mesure)
var _mesure: Protocole.EtatNavire = null      # navire du flux (mesures, sources)
var _pose: Interpolateur.Pose = null
var _heure := NAN
var _trace := PackedVector3Array()            # (n, e, heure)
var _centre := Vector2.ZERO                   # point de la carte au centre de la zone de carte
var _rotation := 0.0                          # rad, rotation de la vue (C UP : −cap grille au choix)
var _libre := false                           # vue déplacée (Pan, Zoom Here) : plus de replacement TM
var _cadre := false                           # premier cadrage sur le navire fait
var _mode := ""                               # "", pan, decentrer
var _souris := Vector2(-1, -1)
var _survol := ""
var _zones := {}                              # zone cliquable → Rect2 (repère de l'écran)
var _bas_visible := false
var _bas_force := false
var _menu_ms := 0
var _reglage_duree := false
var _duree_avant := 0.0                       # durée avant le réglage (clic droit : rendue)
var _base_duree := 0.0                        # durée au dernier cran de molette (le déplacement repart d'elle)
var _x_reglage := 0.0
var _base_tenue := false
var _carte_tenue := false
var _cap_vu_ms := 0
var _essai_cup := false
var _cid := true                              # panneau CID montré (bouton CID)
var _page := "default"                        # page du CID
var _l_panneau := 0.0                         # largeur du panneau CID (0 : masqué)
var _profondeurs_hist := PackedVector2Array() # (heure, profondeur)


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# ESTIME : police sans empattement, comme les écritures du VisionMaster.
	_police.font_names = PackedStringArray(["Arial", "Segoe UI", "Liberation Sans", "sans-serif"])
	_construire_theme()
	_zone_carte = Control.new()
	_zone_carte.name = "ZoneCarte"
	_zone_carte.clip_contents = true
	_zone_carte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_zone_carte)
	carte = CarteS57.new()
	carte.name = "CarteS57"
	carte.carte = self
	carte.garder_reglages = false
	carte.canevas = false                 # ESTIME : pas de canevas sur l'ECDIS (aucune mention dans la note)
	carte.avant_mentions = _dessiner_trame
	carte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_zone_carte.add_child(carte)
	carte.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dessus = Control.new()
	_dessus.name = "NavireEtMentions"
	_dessus.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_zone_carte.add_child(_dessus)
	_dessus.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dessus.draw.connect(_dessiner_dessus)
	_barres = Control.new()
	_barres.name = "Barres"
	_barres.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_barres)
	_barres.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_barres.draw.connect(_dessiner_barres)
	_construire_menu()
	_construire_fenetre()
	_liste_carte = _liste(["Pan", "Off-centre Own Ship", "Zoom Here", "Centre"], _choisir_liste_carte)
	_liste_presentation = _liste(["N UP", "C UP"], func(i: int) -> void: _presenter(i == 0))
	_confirmation = ConfirmationDialog.new()
	_confirmation.theme = _theme
	_confirmation.title = "Day Night Modes"
	_confirmation.dialog_text = "Select Night mode?"
	_confirmation.confirmed.connect(func() -> void: _choisir_palette(2, true))
	add_child(_confirmation)
	resized.connect(_placer)
	charger_reglages()
	_appliquer_carte()
	_placer()
	_cap_vu_ms = Time.get_ticks_msec()
	if not essai.is_empty():
		appliquer_essai(essai)


func _liste(elements: Array, choix: Callable) -> PopupMenu:
	var liste := PopupMenu.new()
	liste.theme = _theme
	for i in elements.size():
		liste.add_item(elements[i], i)
	liste.id_pressed.connect(choix)
	add_child(liste)
	return liste


func _placer() -> void:
	if _zone_carte == null:
		return
	_l_panneau = clampf(size.x * PART_CID, CID_MIN, CID_MAX) if _cid else 0.0
	_zone_carte.position = Vector2(_l_panneau, HAUT_BARRE)
	_zone_carte.size = Vector2(maxf(size.x - _l_panneau, 1.0), maxf(size.y - HAUT_BARRE, 1.0))
	_placer_fenetres()
	_vue_changee()


# --- Interface du poste ----------------------------------------------------------------------------------------------

func afficher_zone(zone: Protocole.Zone) -> void:
	if _zone == null or _zone.nom != zone.nom:
		_cadre = false
	_zone = zone
	carte.afficher_zone(zone)


func ajouter_rendu(nom_zone: String, chemin: String, donnees: Dictionary) -> void:
	carte.ajouter_rendu(nom_zone, chemin, donnees)


func afficher_description(description: Protocole.DescriptionNavire) -> void:
	_description = description


## État de la carte (navire propre tel que le donnent ses instruments : etat_carte_mesure du poste) et navire du flux
## (mesures, instruments en service) ; null : aucun.
func recevoir_etat(etat_carte: Protocole.Etat, navire: Protocole.EtatNavire) -> void:
	_mesure = navire
	_propre = null
	if navire != null:
		_propre = etat_carte.navire(navire.nom)
		if _propre != null and not Carte2D.position_connue(_propre):
			_propre = null
	if _cap_valide():
		_cap_vu_ms = Time.get_ticks_msec()
	var d := navire.sondes[0] if navire != null and navire.sondes.size() > 0 else NAN
	var h := etat_carte.heure
	if not _profondeurs_hist.is_empty() and h < _profondeurs_hist[-1].x:
		_profondeurs_hist.clear()             # heure revenue en arrière : nouvel exercice
	if is_finite(d) and (_profondeurs_hist.is_empty() or h - _profondeurs_hist[-1].x >= PAS_PROFONDEUR):
		_profondeurs_hist.append(Vector2(h, d))
		while _profondeurs_hist.size() > 1 and h - _profondeurs_hist[0].x > HISTORIQUE_PROFONDEUR:
			_profondeurs_hist.remove_at(0)


## Pose interpolée du navire propre (poste : interpolateur) et heure de simulation affichée.
func poser_navire(pose: Interpolateur.Pose, heure: float) -> void:
	_pose = pose
	_heure = heure
	if trace_active and is_finite(heure) and (_trace.is_empty() or heure - _trace[-1].z >= PAS_TRACE
			or heure < _trace[-1].z):
		if not _trace.is_empty() and heure < _trace[-1].z:
			_trace.clear()                  # heure revenue en arrière : nouvel exercice
		_trace.append(Vector3(pose.n, pose.e, heure))
		var plus_vieille := heure - DUREES_TRACE[-1] * 60.0
		var garder := 0
		while garder < _trace.size() and _trace[garder].z < plus_vieille:
			garder += 1
		if garder > 0:
			_trace = _trace.slice(garder)
	if not _cadre and size.x > 0.0:
		_cadre = true
		_centrer()


## Position inconnue (pas de GPS) : ni navire, ni prédicteur ; la trace reste.
func oublier_pose() -> void:
	_pose = null
	_propre = null


## Plus d'état publié : le navire reste à sa dernière place connue, sans vecteur ni prédicteur.
func oublier_etat() -> void:
	_propre = null
	_mesure = null


func nouvelle_session() -> void:
	_trace.clear()
	_pose = null
	_propre = null
	_mesure = null
	_cadre = false


# --- Hôte du rendu S-57 ----------------------------------------------------------------------------------------------

## Vue : repère de la carte → repère de _zone_carte (rotation de la présentation, échelle, centre).
func vue_ecran() -> Transform2D:
	return Transform2D(_rotation, Vector2(echelle_px_par_m(), echelle_px_par_m()), 0.0, _zone_carte.size * 0.5) \
			* Transform2D(0.0, -_centre)


func echelle_px_par_m() -> float:
	return 1.0 / (denominateur * CarteS57.TAILLE_PIXEL_M)


func _vue_changee() -> void:
	if carte != null:
		carte.queue_redraw()


# --- Boucle ----------------------------------------------------------------------------------------------------------

func _process(_delta: float) -> void:
	if auto and _pose != null:
		var d := carte.echelle_au_point(Repere.point_carte(_pose.n, _pose.e))
		if d > 0.0 and d != denominateur:
			_changer_echelle(d)
	if _essai_cup and _pose != null and _cap_valide():
		_essai_cup = false
		_presenter(false)
	if not nord_en_haut and Time.get_ticks_msec() - _cap_vu_ms > CAP_PERDU_MS:
		_presenter(true)                   # cap invalide depuis 30 s (UG 3-18)
	_suivre_tm()
	# Souris lue à chaque image (elle peut être sur le menu ou une fenêtre, qui prennent ses événements).
	_souris = get_local_mouse_position()
	_survol = _zone_sous(_souris) if Rect2(Vector2.ZERO, size).has_point(_souris) else ""
	if _survol == "menu":
		_menu.visible = true                # menu au survol de Show Menu (UG 2-15)
	_bas_visible = _bas_force or _menu.visible or (_bas_visible and _souris.y >= size.y - HAUT_BARRE - 4.0) \
			or (_souris.y >= size.y - ZONE_SURGIR and _souris.y <= size.y + 2.0)
	_suivre_menu()
	if _fenetre_curseur.visible:
		var lignes := _textes_curseur()
		for i in lignes.size():
			_valeurs_curseur[i].text = lignes[i]
	if _etiquette_securite != null and is_instance_valid(_etiquette_securite):
		var valeur := carte.isobathe_securite()
		_etiquette_securite.text = "Safety contour shown: %s" % ("%.1f m" % valeur if is_finite(valeur) else "none")
	_dessus.queue_redraw()
	_barres.queue_redraw()


## TM : navire replacé à l'opposé de sa route quand il sort des limites (90 % de la zone de carte).
func _suivre_tm() -> void:
	if _pose == null or _libre or _zone_carte.size.x <= 0.0:
		return
	var vue := vue_ecran()
	var o := vue * Repere.point_carte(_pose.n, _pose.e)
	var demi := _zone_carte.size * 0.5
	var ecart := o - demi
	if absf(ecart.x) <= demi.x * LIMITE_TM and absf(ecart.y) <= demi.y * LIMITE_TM:
		return
	var route := _route_vraie()
	var gamma := _convergence()
	var direction := vue.basis_xform(Repere.point_carte(cos(route - gamma), sin(route - gamma))).normalized()
	if direction == Vector2.ZERO:
		direction = Vector2(0.0, -1.0)
	var t := minf(demi.x * LIMITE_TM / maxf(absf(direction.x), 1e-6), demi.y * LIMITE_TM / maxf(absf(direction.y), 1e-6))
	_poser_navire_ecran(demi - direction * t * REPLACEMENT_TM)


## Route vraie du navire (COG du GPS, à défaut cap) ; rad.
func _route_vraie() -> float:
	if _mesure != null and is_finite(_mesure.route_fond) and _mesure.vitesse_fond >= COG_MIN:
		return _mesure.route_fond
	if _mesure != null and is_finite(_mesure.cap_vrai):
		return _mesure.cap_vrai
	return _pose.cap_grille + _convergence() if _pose != null else 0.0


## Convergence des méridiens au navire (rad) : du gyro, sinon du point GPS, sinon nulle.
func _convergence() -> float:
	if _mesure != null and is_finite(_mesure.cap_vrai) and is_finite(_mesure.cap_grille):
		return _mesure.convergence()
	if _mesure != null and _zone != null and is_finite(_mesure.lat) and is_finite(_mesure.lon):
		return Geo.convergence(_mesure.lat, _mesure.lon, _zone.centre_lat, _zone.centre_lon)
	return 0.0


func _cap_valide() -> bool:
	return _mesure != null and is_finite(_mesure.cap_vrai)


## Vue décalée pour que le navire soit au point `ecran` de la zone de carte.
func _poser_navire_ecran(ecran: Vector2) -> void:
	if _pose == null:
		return
	var vue := vue_ecran()
	_centre = Repere.point_carte(_pose.n, _pose.e) - vue.basis_xform_inv(ecran - _zone_carte.size * 0.5) \
			/ (echelle_px_par_m() * echelle_px_par_m())
	_vue_changee()


## Centre : navire au centre de la carte, TM repris.
func _centrer() -> void:
	_libre = false
	_mode = ""
	if _pose != null:
		_centre = Repere.point_carte(_pose.n, _pose.e)
	_vue_changee()


## N UP ou C UP (cap du moment, figé ; refusé sans cap valide).
func _presenter(nord: bool) -> void:
	if not nord and (not _cap_valide() or _pose == null):
		return
	var ancre := _ancre()
	var point := vue_ecran().affine_inverse() * ancre
	nord_en_haut = nord
	_rotation = 0.0 if nord else -_pose.cap_grille
	_garder_point(point, ancre)
	_enregistrer()


## Point de l'écran gardé fixe pendant un changement de vue : le navire s'il est sur la carte et suivi, sinon le centre.
func _ancre() -> Vector2:
	var centre := _zone_carte.size * 0.5
	if _pose == null or _libre:
		return centre
	var o := vue_ecran() * Repere.point_carte(_pose.n, _pose.e)
	return o if Rect2(Vector2.ZERO, _zone_carte.size).has_point(o) else centre


func _garder_point(point: Vector2, ecran: Vector2) -> void:
	_centre = point - vue_ecran().basis_xform_inv(ecran - _zone_carte.size * 0.5) \
			/ (echelle_px_par_m() * echelle_px_par_m())
	_vue_changee()


func _changer_echelle(d: float) -> void:
	var ancre := _ancre()
	var point := vue_ecran().affine_inverse() * ancre
	denominateur = clampf(d, ECHELLES[0], ECHELLES[-1])
	_garder_point(point, ancre)


## Échelle suivante (sens > 0 : plus petite, dénominateur plus grand) ; passe en manuel.
func _echelle_suivante(sens: int) -> void:
	auto = false
	var choisie := denominateur
	if sens > 0:
		for e: float in ECHELLES:
			if e > denominateur * 1.0001:
				choisie = e
				break
	else:
		for i in range(ECHELLES.size() - 1, -1, -1):
			if ECHELLES[i] < denominateur * 0.9999:
				choisie = ECHELLES[i]
				break
	_changer_echelle(choisie)
	_enregistrer()


# --- Souris ----------------------------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var m := event as InputEventMouseMotion
		_souris = m.position
		_survol = _zone_sous(m.position)
		mouse_default_cursor_shape = Control.CURSOR_CROSS if _survol.is_empty() and _sur_carte(m.position) \
				else Control.CURSOR_ARROW
		if _mode == "pan":
			_centre -= vue_ecran().basis_xform_inv(m.relative) / (echelle_px_par_m() * echelle_px_par_m())
			_vue_changee()
		elif _reglage_duree:
			_regler_duree(_base_duree + (m.position.x - _x_reglage) / PX_PAR_MINUTE)
		accept_event()
		return
	if not event is InputEventMouseButton:
		return
	var b := event as InputEventMouseButton
	_souris = b.position
	var zone := _zone_sous(b.position)
	if b.button_index == MOUSE_BUTTON_WHEEL_UP or b.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		if b.pressed:
			var sens := 1 if b.button_index == MOUSE_BUTTON_WHEEL_UP else -1
			if _reglage_duree:
				_regler_duree(duree_vecteur + sens)
				_base_duree = duree_vecteur
				_x_reglage = b.position.x
			elif zone == "echelle" or zone == "plus" or zone == "moins" or (zone.is_empty() and _sur_carte(b.position)):
				_echelle_suivante(-sens)    # molette vers le haut : échelle plus grande
		accept_event()
		return
	if b.button_index == MOUSE_BUTTON_LEFT and not b.pressed:
		_base_tenue = false
		_carte_tenue = false
		_appliquer_carte()
		accept_event()
		return
	if not b.pressed:
		return
	accept_event()
	if _reglage_duree:
		if b.button_index == MOUSE_BUTTON_RIGHT:
			duree_vecteur = _duree_avant       # annulé
		_reglage_duree = false
		_enregistrer()
		return
	if b.button_index == MOUSE_BUTTON_RIGHT:
		match zone:
			"presentation":
				_ouvrir_liste(_liste_presentation, b.position)
			"stnd":
				_ouvrir_fonction("chart")
			"":
				if _sur_carte(b.position):
					_ouvrir_liste(_liste_carte, b.position)
		return
	if b.button_index != MOUSE_BUTTON_LEFT:
		return
	if not zone.is_empty():
		_cliquer(zone)
		return
	if _mode == "pan":
		_mode = ""
	elif _mode == "decentrer" and _sur_carte(b.position):
		_mode = ""
		_libre = false
		_poser_navire_ecran(b.position - _zone_carte.position)


func _cliquer(zone: String) -> void:
	match zone:
		"hdg":
			vecteur_fond = false
		"cog":
			vecteur_fond = true
		"duree":
			_reglage_duree = true
			_duree_avant = duree_vecteur
			_base_duree = duree_vecteur
			_x_reglage = _souris.x
		"presentation":
			_presenter(not nord_en_haut)
		"mouvement", "centre":
			_centrer()
		"echelle":
			auto = not auto
		"plus":
			_echelle_suivante(1)                # ► : dénominateur plus grand
		"moins":
			_echelle_suivante(-1)
		"base":
			_base_tenue = true
			_appliquer_carte()
		"chart":
			_carte_tenue = true
		"stnd":
			couches = CarteS57.STANDARD
			_appliquer_carte()
		"menu":
			_menu.visible = true
			_menu_ms = Time.get_ticks_msec()
		"curs":
			_basculer_curseur()
		"cid":
			_cid = not _cid
			_placer()
		_:
			if zone.begins_with("onglet:"):
				_page = zone.get_slice(":", 1)
	_enregistrer()


func _choisir_liste_carte(i: int) -> void:
	var point: Vector2 = _liste_carte.get_meta("position", _zone_carte.size * 0.5)
	match i:
		0:
			_mode = "pan"
			_libre = true
		1:
			_mode = "decentrer"
		2:
			auto = false
			var p := vue_ecran().affine_inverse() * point
			var plus_grande := denominateur
			for k in range(ECHELLES.size() - 1, -1, -1):
				if ECHELLES[k] < denominateur * 0.9999:
					plus_grande = ECHELLES[k]
					break
			denominateur = plus_grande
			_libre = true
			_centre = p
			_vue_changee()
			_enregistrer()
		3:
			_centrer()


func _ouvrir_liste(liste: PopupMenu, position_locale: Vector2) -> void:
	liste.set_meta("position", position_locale - _zone_carte.position)
	liste.position = Vector2i(get_screen_position() + position_locale)
	liste.popup()


func _sur_carte(p: Vector2) -> bool:
	return p.x >= _l_panneau and p.y >= HAUT_BARRE and not (_bas_visible and p.y >= size.y - HAUT_BARRE)


func _zone_sous(p: Vector2) -> String:
	for nom: String in _zones:
		if (nom.begins_with("bas_") and not _bas_visible):
			continue
		if (_zones[nom] as Rect2).has_point(p):
			return nom.trim_prefix("bas_")
	return ""


func _regler_duree(valeur: float) -> void:
	duree_vecteur = clampf(roundf(valeur * 2.0) / 2.0, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX)


func _suivre_menu() -> void:
	if not _menu.visible:
		return
	_menu.position = size - _menu.size - Vector2(2.0, HAUT_BARRE + 2.0)
	var dedans := Rect2(_menu.global_position - global_position, _menu.size).grow(4.0).has_point(_souris) \
			or _survol == "menu"
	if dedans:
		_menu_ms = Time.get_ticks_msec()
	elif Time.get_ticks_msec() - _menu_ms > 400:
		_menu.visible = false


# --- Réglages de la carte ------------------------------------------------------------------------------------------

## Réglages en vigueur appliqués au rendu S-57 (Display Base tenu : catégorie de base seule).
func _appliquer_carte() -> void:
	if carte == null:
		return
	carte.palette = PALETTES[palette][0]
	carte.categorie_max = CarteS57.BASE if _base_tenue else couches
	carte.scamin_actif = scamin
	carte.quatre_teintes = quatre_teintes
	carte.echelle_texte = echelle_texte
	carte.profondeur_faible = profondeurs["faible"]
	carte.profondeur_securite = profondeurs["securite"]
	carte.profondeur_grande = profondeurs["grande"]
	carte.profondeur_sondes = profondeurs["securite_sondes"]
	carte.montrer("noms", noms)
	carte.montrer("feux", feux)
	for categorie: String in ["sondes", "isobathes", "balisage"]:
		carte.montrer(categorie, true)  # sondes et isobathes : catégorie All (Layers)
	var intensite: float = PALETTES[palette][2]
	for element: CanvasItem in [_barres, _menu, _fenetre, _fenetre_curseur]:
		if element != null:
			element.modulate = Color(intensite, intensite, intensite)


func _choisir_palette(indice: int, confirme := false) -> void:
	if indice == 2 and not confirme and palette != 2:
		_confirmation.popup_centered()      # passage en Night confirmé (UG 12-2)
		return
	palette = indice
	_appliquer_carte()
	_enregistrer()
	if _fonction == "brilliance" and _fenetre.visible:
		_ouvrir_fonction("brilliance")


func charger_reglages() -> void:
	var f := ConfigFile.new()
	if f.load(fichier_reglages) != OK:
		return
	nord_en_haut = true                    # C UP ne se garde pas (cap du moment)
	auto = _lire(f, "auto", auto)
	denominateur = clampf(_lire(f, "echelle", denominateur), ECHELLES[0], ECHELLES[-1])
	vecteur_fond = _lire(f, "vecteur_fond", vecteur_fond)
	duree_vecteur = clampf(_lire(f, "duree_vecteur", duree_vecteur), DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX)
	graduations = _lire(f, "graduations", graduations)
	trace_active = _lire(f, "trace", trace_active)
	var t: float = _lire(f, "duree_trace", duree_trace)
	duree_trace = t if DUREES_TRACE.has(t) else DUREE_TRACE_DEFAUT
	silhouettes = _lire(f, "silhouettes", silhouettes)
	var i: float = _lire(f, "intervalle", intervalle)
	intervalle = i if Manoeuvre.INTERVALLES.has(i) else Manoeuvre.INTERVALLE_DEFAUT
	duree_prediction = clampf(_lire(f, "duree_prediction", duree_prediction), maxf(Manoeuvre.DUREE_MIN, intervalle),
			Manoeuvre.DUREE_MAX)
	vecteur_courbe = _lire(f, "vecteur_courbe", vecteur_courbe)
	palette = clampi(_lire(f, "palette", palette), 0, PALETTES.size() - 1)
	couches = CarteS57.TOUT if int(_lire(f, "couches", couches)) == CarteS57.TOUT else CarteS57.STANDARD
	scamin = _lire(f, "scamin", scamin)
	quatre_teintes = _lire(f, "quatre_teintes", quatre_teintes)
	texte_important = _lire(f, "texte_important", texte_important)
	noms = _lire(f, "noms", noms)
	feux = _lire(f, "feux", feux)
	echelle_texte = clampf(_lire(f, "echelle_texte", echelle_texte), TEXTE_MIN, TEXTE_MAX)
	_cid = _lire(f, "cid", _cid)
	var page: String = _lire(f, "page", _page)
	_page = page if PAGES.any(func(e: Array) -> bool: return e[0] == page) else "default"
	for cle: String in profondeurs:
		profondeurs[cle] = clampf(_lire(f, "profondeur_" + cle, profondeurs[cle]), 0.0, PROFONDEUR_MAX)
	profondeurs["faible"] = minf(profondeurs["faible"], profondeurs["securite"])
	profondeurs["grande"] = maxf(profondeurs["grande"], profondeurs["securite"])


## Valeur du fichier, du type du défaut ; le défaut si elle manque ou n'a pas son type.
static func _lire(f: ConfigFile, cle: String, defaut: Variant) -> Variant:
	var valeur: Variant = f.get_value("ecdis", cle, defaut)
	if typeof(defaut) == TYPE_FLOAT and (typeof(valeur) == TYPE_INT or typeof(valeur) == TYPE_FLOAT):
		return float(valeur) if is_finite(float(valeur)) else defaut
	return valeur if typeof(valeur) == typeof(defaut) else defaut


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var f := ConfigFile.new()
	var valeurs := {"auto": auto, "echelle": denominateur, "vecteur_fond": vecteur_fond, "duree_vecteur": duree_vecteur,
			"graduations": graduations, "trace": trace_active, "duree_trace": duree_trace, "silhouettes": silhouettes,
			"intervalle": intervalle, "duree_prediction": duree_prediction, "vecteur_courbe": vecteur_courbe,
			"palette": palette, "couches": couches, "scamin": scamin, "quatre_teintes": quatre_teintes,
			"texte_important": texte_important, "noms": noms, "feux": feux, "echelle_texte": echelle_texte,
			"cid": _cid, "page": _page}
	for cle: String in profondeurs:
		valeurs["profondeur_" + cle] = profondeurs[cle]
	for cle: String in valeurs:
		f.set_value("ecdis", cle, valeurs[cle])
	var erreur := f.save(fichier_reglages)
	if erreur != OK:
		print("PHILEAS réglages de l'ECDIS non enregistrés dans %s (erreur %d)" % [fichier_reglages, erreur])


## --ecdis-essai : « cle=valeur » séparés par « , » : palette=day|dusk|night, presentation=cup, echelle=N (0 : A),
## couches=base|standard|all, quatre=0|1, securite=M, sondes=M, texte=X, bas, menu=chart|display|brilliance|liste,
## garder (réglages enregistrés comme par l'utilisateur, si l'écriture est permise : essai de relecture),
## page=default|docking|environment, curseur (fenêtre Cursor ouverte), cid=0 (panneau masqué).
func appliquer_essai(spec: String) -> void:
	for morceau in spec.split(",", false):
		var cle := morceau.get_slice("=", 0).strip_edges()
		var valeur := morceau.get_slice("=", 1).strip_edges() if "=" in morceau else ""
		match cle:
			"palette":
				palette = {"day": 0, "dusk": 1, "night": 2}.get(valeur, 0)
			"presentation":
				_essai_cup = valeur == "cup"
			"echelle":
				auto = valeur.to_float() <= 0.0
				if not auto:
					denominateur = clampf(valeur.to_float(), ECHELLES[0], ECHELLES[-1])
			"couches":
				_base_tenue = valeur == "base"
				couches = CarteS57.TOUT if valeur == "all" else CarteS57.STANDARD
			"quatre":
				quatre_teintes = valeur != "0"
			"securite":
				profondeurs["securite"] = valeur.to_float()
				profondeurs["faible"] = minf(profondeurs["faible"], profondeurs["securite"])
				profondeurs["grande"] = maxf(profondeurs["grande"], profondeurs["securite"])
			"sondes":
				profondeurs["securite_sondes"] = valeur.to_float()
			"texte":
				echelle_texte = clampf(valeur.to_float(), TEXTE_MIN, TEXTE_MAX)
			"bas":
				_bas_force = true
			"garder":
				_enregistrer.call_deferred()
			"page":
				_page = valeur
			"curseur":
				_basculer_curseur()
			"cid":
				_cid = valeur != "0"
				_placer()
			"menu":
				if valeur == "liste":
					_menu.visible = true
					_choisir_sous_menu("Charts")
					_menu_ms = Time.get_ticks_msec() + 3600000
				else:
					_ouvrir_fonction(valeur)
	_appliquer_carte()


# --- Dessin de la carte : navire, trame, mentions --------------------------------------------------------------------

func _px_mm(mm: float) -> float:
	return mm / 1000.0 / CarteS57.TAILLE_PIXEL_M


func _c(jeton: String) -> Color:
	return carte.c(jeton)


func _dessiner_dessus() -> void:
	var vue := vue_ecran()
	var taille := _zone_carte.size
	var dessinees := carte.cellules_rendu_dessinees()
	if dessinees.is_empty():
		_texte_centre(_dessus, taille * 0.5, "No Chart", Color(ORANGE * _intensite(), 1.0), 22)
	var plus_fine := INF
	for cellule: CarteS57.CelluleRendu in dessinees:
		if cellule.echelle > 0.0:
			plus_fine = minf(plus_fine, cellule.echelle)
	if denominateur < plus_fine * 0.999:
		var texte := "Overscale (x%s)" % String.num(plus_fine / denominateur, 1)
		var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE).x
		_dessus.draw_string(_police, Vector2(_zone_carte.size.x - largeur - 12.0, 22.0), texte, HORIZONTAL_ALIGNMENT_LEFT,
				-1, TAILLE, Color(ORANGE * _intensite(), 1.0))
	_dessiner_nord(vue)
	_dessiner_barre_echelle()
	if _carte_tenue:
		return                             # Display Chart tenu : la carte seule
	_dessiner_trace(vue)
	if _pose != null and _propre != null:
		_dessiner_navire(vue)


func _intensite() -> float:
	return PALETTES[palette][2]


## Trame d'Overscale (pointillés verticaux) sur les cellules dessinées à plus du double de leur échelle, tracée par le
## rendu S-57 sous sa mention (avant_mentions) ; la mention « Overscale » est au-dessus (_dessiner_dessus).
func _dessiner_trame(cible: CanvasItem) -> void:
	var vue := vue_ecran()
	var segments := PackedVector2Array()
	for cellule: CarteS57.CelluleRendu in carte.cellules_rendu_dessinees():
		if cellule.echelle <= 0.0 or cellule.echelle <= 2.0 * denominateur:
			continue
		# shortcut: trame sur toute l'emprise, même sous une cellule plus fine dessinée par-dessus ; à découper quand une
		# zone aura des cellules imbriquées.
		var coins := PackedVector2Array()
		var r := cellule.emprise if not cellule.illimitee else carte._vue_carte(vue)
		for coin: Vector2 in [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]:
			coins.append(vue * coin)
		_trame_verticale(coins, segments)
	if not segments.is_empty():
		cible.draw_multiline(segments, _c("CHGRD"), 1.0)


## Pointillés verticaux tous les PAS_TRAME px dans le polygone convexe `coins` (repère de la zone de carte).
func _trame_verticale(coins: PackedVector2Array, segments: PackedVector2Array) -> void:
	var x0 := INF
	var x1 := -INF
	for p in coins:
		x0 = minf(x0, p.x)
		x1 = maxf(x1, p.x)
	x0 = maxf(x0, 0.0)
	x1 = minf(x1, _zone_carte.size.x)
	var x := ceilf(x0 / PAS_TRAME) * PAS_TRAME
	while x <= x1:
		var y0 := INF
		var y1 := -INF
		for k in coins.size():
			var a := coins[k]
			var b := coins[(k + 1) % coins.size()]
			if (a.x - x) * (b.x - x) <= 0.0 and a.x != b.x:
				var y := lerpf(a.y, b.y, (x - a.x) / (b.x - a.x))
				y0 = minf(y0, y)
				y1 = maxf(y1, y)
		y0 = maxf(y0, 0.0)
		y1 = minf(y1, _zone_carte.size.y)
		var y := ceilf(y0 / (TIRET_TRAME + VIDE_TRAME)) * (TIRET_TRAME + VIDE_TRAME)
		while y < y1:
			segments.append(Vector2(x, y))
			segments.append(Vector2(x, minf(y + TIRET_TRAME, y1)))
			y += TIRET_TRAME + VIDE_TRAME
		x += PAS_TRAME


## Flèche du nord vrai, en haut à gauche de la carte (UG 3-19).
func _dessiner_nord(vue: Transform2D) -> void:
	var gamma := _convergence()
	var direction := vue.basis_xform(Repere.point_carte(cos(-gamma), sin(-gamma))).normalized()
	var centre := Vector2(34.0, 40.0)
	var teinte := _c("CHBLK")
	var pointe := centre + direction * 18.0
	var travers := Vector2(-direction.y, direction.x)
	_dessus.draw_line(centre - direction * 18.0, pointe, teinte, 1.5, true)
	_dessus.draw_colored_polygon(PackedVector2Array([pointe, pointe - direction * 9.0 + travers * 5.0,
			pointe - direction * 9.0 - travers * 5.0]), teinte)
	_texte_centre(_dessus, centre - direction * 28.0 + Vector2(0.0, 4.0), "N", teinte, TAILLE_PETITE)


## Barre d'échelle verticale en bas à gauche (UG 3-48) : dix segments alternés.
func _dessiner_barre_echelle() -> void:
	var px_par_mille := echelle_px_par_m() * MILLE
	var longueur := LONGUEURS_BARRE[0]
	for l: float in LONGUEURS_BARRE:
		if l * px_par_mille <= _zone_carte.size.y * 0.4:
			longueur = l
	var hauteur := longueur * px_par_mille
	var bas := _zone_carte.size.y - (HAUT_BARRE + 14.0 if _bas_visible else 14.0)
	var x := 14.0
	var teinte := _c("SCLBR")
	for k in 10:
		var y0 := bas - hauteur * (k + 1) / 10.0
		if k % 2 == 0:
			_dessus.draw_rect(Rect2(x, y0, 4.0, hauteur / 10.0), teinte)
	_dessus.draw_rect(Rect2(x, bas - hauteur, 4.0, hauteur), teinte, false, 1.0)
	var texte := ("%s NM" % ("%.1f" % longueur if longueur < 1.0 else "%d" % int(longueur)))
	_dessus.draw_string(_police, Vector2(x + 8.0, bas - hauteur + 10.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1,
			TAILLE_PETITE, Color(BLANC * _intensite(), 1.0))


func _dessiner_trace(vue: Transform2D) -> void:
	if not trace_active or _trace.size() < 2 or not is_finite(_heure):
		return
	var depuis := _heure - duree_trace * 60.0
	var points := PackedVector2Array()
	for p in _trace:
		if p.z >= depuis:
			points.append(vue * Repere.point_carte(p.x, p.y))
	if _pose != null:
		points.append(vue * Repere.point_carte(_pose.n, _pose.e))
	if points.size() >= 2:
		_dessus.draw_polyline(points, _c("PSTRK"), 1.5, true)


func _dessiner_navire(vue: Transform2D) -> void:
	var o := vue * Repere.point_carte(_pose.n, _pose.e)
	var teinte := _c("SHIPS") if _cap_valide() else _c("CURSR")    # cap invalide : orange (UG 3-8)
	var orange := _c("CURSR")
	var gamma := _convergence()
	# Prédicteur (§ 6.4) : silhouettes en contours orange fins, vecteur courbe en tirets.
	if Carte2D.cinematique_connue(_propre):
		if silhouettes:
			for p in PredicteurEcdis.silhouettes(_pose.n, _pose.e, _pose.cap_grille, _propre.u, _propre.v, _propre.r,
					intervalle, duree_prediction, Carte2D.SILHOUETTES_MAX):
				_dessiner_coque(vue, p.x, p.y, p.z, orange, 1.0)
		if vecteur_courbe:
			var trace := PredicteurEcdis.trace(_pose.n, _pose.e, _pose.cap_grille, _propre.u, _propre.v, _propre.r,
					duree_prediction, 5.0)
			var points := PackedVector2Array()
			for p in trace:
				points.append(vue * Repere.point_carte(p.x, p.y))
			for k in range(0, points.size() - 1, 2):
				_dessus.draw_line(points[k], points[k + 1], orange, 1.0, true)
	# Ligne de foi jusqu'au bord de la carte.
	var foi := vue.basis_xform(Repere.point_carte(cos(_pose.cap_grille), sin(_pose.cap_grille))).normalized()
	_dessus.draw_line(o, o + foi * _zone_carte.size.length() * 2.0, teinte, 1.0, true)
	_dessiner_coque(vue, _pose.n, _pose.e, _pose.cap_grille, teinte, 1.5)
	# Vecteur : fond (COG, SOG du GPS) ou eau (cap et vitesse sur l'eau du loch).
	var vecteur := _vecteur_vrai()
	if vecteur.length() > 0.0:
		var bout_carte := vecteur * duree_vecteur * 60.0      # (n, e) vrais, m
		var grille := bout_carte.rotated(-gamma)              # vrai → grille : cap grille = cap vrai − γ
		var v := vue.basis_xform(Repere.point_carte(grille.x, grille.y))
		if v.length() >= 3.0:
			_dessiner_vecteur(o, v, teinte)


## Vecteur vitesse vrai (n, e en m/s) du réglage fond ou eau ; nul sans les mesures.
func _vecteur_vrai() -> Vector2:
	if _mesure == null:
		return Vector2.ZERO
	if vecteur_fond:
		if not is_finite(_mesure.vitesse_fond) or not is_finite(_mesure.route_fond):
			return Vector2.ZERO
		return Vector2(cos(_mesure.route_fond), sin(_mesure.route_fond)) * _mesure.vitesse_fond
	var eau := _vitesse_eau()
	if not _cap_valide() or not is_finite(eau.x) or eau == Vector2.ZERO:
		return Vector2.ZERO
	var route := _mesure.cap_vrai + atan2(eau.y, eau.x)
	return Vector2(cos(route), sin(route)) * eau.length()


## Vitesse sur l'eau dans le repère du navire (x avant, y tribord ; m/s) : loch (moyenne des transversales avant et
## arrière) ; vérité (mode labo) : vitesse surface, longitudinale ; NAN sans mesure.
func _vitesse_eau() -> Vector2:
	if _mesure == null:
		return Vector2(NAN, NAN)
	var loch: Dictionary = _mesure.mesures.get(Protocole.INSTRUMENT_LOCH, {})
	if not loch.is_empty():
		var u := float(loch.get("u_eau", NAN))
		var v := (float(loch.get("v_eau_avant", NAN)) + float(loch.get("v_eau_arriere", NAN))) * 0.5
		return Vector2(u, v if is_finite(v) else 0.0) if is_finite(u) else Vector2(NAN, NAN)
	if _mesure.mesures.is_empty() and is_finite(_mesure.vitesse_surface):
		return Vector2(_mesure.vitesse_surface, 0.0)
	return Vector2(NAN, NAN)


## Vecteur depuis O : graduations d'une minute (la sixième doublée), flèche double sur le fond, simple sur l'eau (UG 3-6).
func _dessiner_vecteur(o: Vector2, v: Vector2, teinte: Color) -> void:
	var bout := o + v
	_dessus.draw_line(o, bout, teinte, 1.5, true)
	var dir := v.normalized()
	var travers := Vector2(-dir.y, dir.x)
	if graduations:
		var segments := PackedVector2Array()
		for k in range(1, floori(duree_vecteur + 1e-6) + 1):
			var p := o + v * (k / duree_vecteur)
			segments.append_array([p - travers * DEMI_GRADUATION, p + travers * DEMI_GRADUATION])
			if k == 6:
				var q := p - dir * 3.0
				segments.append_array([q - travers * DEMI_GRADUATION, q + travers * DEMI_GRADUATION])
		_dessus.draw_multiline(segments, teinte, 1.0, true)
	for recul: float in ([0.0, 6.0] if vecteur_fond else [0.0]):
		var pointe := bout - dir * recul
		_dessus.draw_polyline(PackedVector2Array([pointe - dir * FLECHE + travers * FLECHE * 0.45, pointe,
				pointe - dir * FLECHE - travers * FLECHE * 0.45]), teinte, 1.5, true)


## Contour du navire au point (n, e) et au cap grille, à l'échelle, ou deux cercles de 6 et 3 mm s'il ferait moins de
## 6 mm (UG 3-5).
func _dessiner_coque(vue: Transform2D, n: float, e: float, cap_grille: float, teinte: Color, largeur: float) -> void:
	# Sans description reçue : symbole de 100 × 20 m, comme la carte 2D (Carte2D._points_coque).
	var lpp := _description.Lpp if _description != null and _description.Lpp > 0.0 else 100.0
	var b := _description.B if _description != null and _description.B > 0.0 else 20.0
	var o := vue * Repere.point_carte(n, e)
	if lpp * echelle_px_par_m() < _px_mm(NAVIRE_MIN_MM):
		for diametre: float in CERCLES_MM:
			_dessus.draw_arc(o, _px_mm(diametre) * 0.5, 0.0, TAU, 32, teinte, largeur, true)
		return
	var t := vue * Repere.transform_carte(n, e, cap_grille)
	var points := PackedVector2Array()
	for sommet in Carte2D.FORME_COQUE:
		points.append(t * Repere.point_navire_carte(sommet.x * lpp, sommet.y * b))
	points.append(points[0])
	_dessus.draw_polyline(points, teinte, largeur, true)


# --- Dessin des barres et du panneau CID -----------------------------------------------------------------------------

## Panneau CID (à gauche, sur toute la hauteur), Upper Toolbar (au-dessus de la carte), Lower Toolbar (surgie).
func _dessiner_barres() -> void:
	_zones.clear()
	if _l_panneau > 0.0:
		_dessiner_panneau()
	_dessiner_haut()
	if _bas_visible:
		_dessiner_bas()


## Upper Toolbar en deux lignes au-dessus de la carte (UG 2-7, 2-9) : HDG/COG et STW/SOG (valeur, unité, source ; la
## ligne du vecteur en vigueur surlignée : HDG/STW sur l'eau, COG/SOG sur le fond), T Vector et sa durée, type de carte,
## N UP/C UP et TM, échelle (◄ ►, A), affichage de la carte. Alertes, routes, outils : étapes suivantes (absents).
func _dessiner_haut() -> void:
	var x0 := _l_panneau
	var h := HAUT_BARRE * 0.5
	_barres.draw_rect(Rect2(x0, 0.0, size.x - x0, HAUT_BARRE), AUBERGINE)
	var sog := _mesure.vitesse_fond if _mesure != null else NAN
	var cog := _mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN else NAN
	var donnees := [
		[["HDG", _angle(_mesure.cap_vrai if _mesure != null else NAN), "°T", "GYR", Protocole.INSTRUMENT_GYRO],
				["STW", _vitesse(_vitesse_eau().x), "kn", "Log", Protocole.INSTRUMENT_LOCH]],
		[["COG", _angle(cog), "°T", "GPS", Protocole.INSTRUMENT_GPS],
				["SOG", _vitesse(sog), "kn", "GPS", Protocole.INSTRUMENT_GPS]]]
	for rang in 2:
		var y := rang * h
		var zone := "hdg" if rang == 0 else "cog"
		var actif := (rang == 0) != vecteur_fond
		_zones[zone] = Rect2(x0, y, 2.0 * LARGEUR_DONNEE, h)
		for k in 2:
			var d: Array = donnees[rang][k]
			var r := Rect2(x0 + k * LARGEUR_DONNEE, y, LARGEUR_DONNEE, h)
			_barres.draw_rect(r, BANDE_ACTIVE if actif else BANDE)
			_barres.draw_rect(r, FILET_SOMBRE, false, 1.0)
			_texte_dans(Rect2(r.position.x + 4.0, y, 30.0, h), d[0], JAUNE if _survol == zone else BLANC, TAILLE_PETITE)
			var champ := Rect2(r.position.x + 32.0, y + 2.0, 66.0, h - 4.0)
			_creux(champ)
			_valeur_dans(champ, d[1], d[4], TAILLE, HORIZONTAL_ALIGNMENT_RIGHT)
			_texte_dans(Rect2(r.position.x + 100.0, y, 22.0, h), d[2], BLANC, TAILLE_PETITE)
			_texte_dans(Rect2(r.position.x + 126.0, y, 32.0, h), d[3], BLANC, TAILLE_PETITE)
	var x := x0 + 2.0 * LARGEUR_DONNEE + 2.0
	# T Vector et sa durée (clic, puis molette ou déplacement ; clic : validé, clic droit : annulé).
	_case_haut(Rect2(x, 0.0, 140.0, h), "", "", BLANC)
	_case_haut(Rect2(x, h, 70.0, h), "", "T Vector", BLANC)
	var r_duree := Rect2(x + 70.0, h, 70.0, h)
	_zones["duree"] = r_duree
	_creux(r_duree.grow(-2.0))
	_texte_dans(r_duree, "%s min" % String.num(duree_vecteur, 1), JAUNE if _reglage_duree or _survol == "duree" else VERT,
			TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	x += 142.0
	_case_haut(Rect2(x, 0.0, 120.0, h), "", "S-57 - Metres", BLANC)
	_case_haut(Rect2(x, h, 120.0, h), "", "", BLANC)
	x += 122.0
	_case_haut(Rect2(x, 0.0, 86.0, h), "presentation", "N UP" if nord_en_haut else "C UP", BLANC, true)
	_case_haut(Rect2(x + 86.0, 0.0, 86.0, h), "mouvement", "TM", BLANC, true)
	_case_haut(Rect2(x, h, 22.0, h), "moins", "◄", BLANC)
	_case_haut(Rect2(x + 22.0, h, 128.0, h), "echelle", "1:%s%s" % [_milliers(denominateur), "  A" if auto else ""],
			BLANC, true)
	_case_haut(Rect2(x + 150.0, h, 22.0, h), "plus", "►", BLANC)
	x += 174.0
	var affichage := "Base Chart Display" if _base_tenue else ("All Chart Display" if couches == CarteS57.TOUT
			else "Standard Chart Display")
	_case_haut(Rect2(x, 0.0, 190.0, h), "", "", BLANC)
	_case_haut(Rect2(x, h, 190.0, h), "", affichage, BLANC)


## Case de l'Upper Toolbar : fond du bandeau, filet ; texte centré (survol jaune si c'est une commande).
func _case_haut(r: Rect2, zone: String, texte: String, teinte: Color, commande := false) -> void:
	_barres.draw_rect(r, AUBERGINE)
	_barres.draw_rect(r, FILET_CLAIR if commande else FILET_SOMBRE, false, 1.0)
	if not zone.is_empty():
		_zones[zone] = r
	_texte_dans(r, texte, JAUNE if not zone.is_empty() and _survol == zone else teinte, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)


## Lower Toolbar (UG 2-7, 2-10), sous la carte : position du navire, source et qualité ; Curs et date-heure UTC ;
## Display Base et Display Chart (à maintien) ; Centre ; STD (clic droit : Chart Settings) ; CID ; Show Menu. Les autres
## boutons de la notice sont absents (étapes suivantes).
func _dessiner_bas() -> void:
	var x0 := _l_panneau
	var h := HAUT_BARRE * 0.5
	var y := size.y - HAUT_BARRE
	_barres.draw_rect(Rect2(x0, y, size.x - x0, HAUT_BARRE), AUBERGINE)
	var lat := _mesure.lat if _mesure != null else NAN
	var lon := _mesure.lon if _mesure != null else NAN
	var gps := _instrument(Protocole.INSTRUMENT_GPS)
	_creux(Rect2(x0 + 2.0, y + 2.0, 150.0, HAUT_BARRE - 4.0))
	_valeur_dans(Rect2(x0 + 6.0, y, 140.0, h), _latitude(lat) if is_finite(lat) else "", Protocole.INSTRUMENT_GPS,
			TAILLE_PETITE)
	_valeur_dans(Rect2(x0 + 6.0, y + h, 140.0, h), _longitude(lon) if is_finite(lon) else "", Protocole.INSTRUMENT_GPS,
			TAILLE_PETITE)
	_texte_dans(Rect2(x0 + 156.0, y, 60.0, h), "GPS", BLANC, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(Rect2(x0 + 156.0, y + h, 60.0, h), _qualite(gps, is_finite(lat)), BLANC, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)
	var x := x0 + 220.0
	_bouton_bas(Rect2(x, y + 1.0, 70.0, h - 2.0), "curs", "Curs", _fenetre_curseur.visible)
	_texte_dans(Rect2(x, y + h, 160.0, h), _date_heure(gps), BLANC, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	x += 164.0
	_bouton_bas(Rect2(x, y + 1.0, 104.0, h - 2.0), "base", "Display Base", _base_tenue)
	_bouton_bas(Rect2(x, y + h + 1.0, 104.0, h - 2.0), "chart", "Display Chart", _carte_tenue)
	x += 108.0
	_bouton_bas(Rect2(x, y + 1.0, 66.0, h - 2.0), "centre", "Centre", false)
	x += 70.0
	_bouton_bas(Rect2(x, y + 1.0, 52.0, h - 2.0), "stnd", "STD", couches == CarteS57.STANDARD)
	x += 56.0
	_bouton_bas(Rect2(x, y + 1.0, 48.0, h - 2.0), "cid", "CID", _cid)
	_bouton_bas(Rect2(size.x - 96.0, y + 1.0, 94.0, HAUT_BARRE - 2.0), "menu", "Show Menu", _menu.visible)


## Bouton mauve en relief (zone de la Lower Toolbar) ; `actif` : en vigueur (fond violet).
func _bouton_bas(r: Rect2, nom: String, texte: String, actif: bool) -> void:
	_zones["bas_" + nom] = r
	_relief(r, actif)
	_texte_dans(r, texte, JAUNE if _survol == nom else BLANC, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)


## Panneau CID (UG 2-7, ch. 12) : onglets en haut, blocs de libellés et de champs en creux (valeurs vertes, tirets
## rouges sans instrument, orange sans mesure), date et heure UTC en bas ; mesures seules.
func _dessiner_panneau() -> void:
	var l := _l_panneau
	_barres.draw_rect(Rect2(0.0, 0.0, l, size.y), AUBERGINE)
	_barres.draw_line(Vector2(l - 1.0, 0.0), Vector2(l - 1.0, size.y), FILET_SOMBRE, 2.0)
	var largeur := (l - 4.0) / PAGES.size()
	for i in PAGES.size():
		var nom := "onglet:" + str(PAGES[i][0])
		var r := Rect2(2.0 + i * largeur, 2.0, largeur - 2.0, 20.0)
		_zones[nom] = r
		_barres.draw_rect(r, BANDE_ACTIVE if _page == PAGES[i][0] else ONGLET)
		_barres.draw_rect(r, FILET_SOMBRE, false, 1.0)
		_texte_dans(r, PAGES[i][1], JAUNE if _survol == nom else (BLANC if _page == PAGES[i][0] else FILET_SOMBRE),
				TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	var y := 26.0
	match _page:
		"docking":
			y = _bloc_cap(y, "HDG", _mesure.cap_vrai if _mesure != null else NAN, "Gyro", Protocole.INSTRUMENT_GYRO)
			y = _bloc_cog_rot(y)
			y = _bloc_sog(y, "SOG Data")
			y = _bloc_position(y)
		"environment":
			y = _bloc_vent(y)
			y = _bloc_profondeur(y)
			y = _bloc_assiette(y)
			y = _bloc_position(y)
		_:
			y = _bloc_cap(y, "HDG", _mesure.cap_vrai if _mesure != null else NAN, "Gyro", Protocole.INSTRUMENT_GYRO)
			y = _bloc_stw(y)
			y = _bloc_position(y)
			var sog := _mesure.vitesse_fond if _mesure != null else NAN
			y = _bloc_cap(y, "COG", _mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN else NAN,
					"GPS", Protocole.INSTRUMENT_GPS)
			y = _bloc_sog(y, "SOG")
	_bloc_heure()


## Cadre d'un bloc du panneau de `hauteur` px à partir de `y`, dessiné avant son contenu.
func _bloc(y: float, hauteur: float) -> void:
	var r := Rect2(4.0, y, _l_panneau - 9.0, hauteur)
	_barres.draw_rect(r, BLOC)
	_barres.draw_rect(r, FILET_SOMBRE, false, 1.0)


func _colonnes() -> Array[float]:
	var l := _l_panneau - 9.0
	return [10.0, 4.0 + l * 0.35, 4.0 + l * 0.68, 4.0 + l - 4.0]   # libellé, valeur, source, bord droit


## Ligne « libellé  [valeur]  [source] » à `y` (haut de la ligne, 22 px).
func _ligne(y: float, libelle: String, valeur: String, instrument: String, source: String,
		taille := TAILLE_PETITE + 1) -> void:
	var c := _colonnes()
	_texte_dans(Rect2(c[0], y, c[1] - c[0], 22.0), libelle, LIBELLE, TAILLE_PETITE)
	var r := Rect2(c[1], y + 1.0, c[2] - c[1] - 4.0, 20.0)
	_creux(r)
	_valeur_dans(r, valeur, instrument, taille, HORIZONTAL_ALIGNMENT_CENTER)
	if not source.is_empty():
		var s := Rect2(c[2], y + 1.0, c[3] - c[2], 20.0)
		_creux(s)
		_texte_dans(s, source, VERT if not _absent(instrument) else ROUGE, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)


## HDG ou COG : valeur et source, règle graduée défilante à index vert (UG 12-2).
func _bloc_cap(y: float, libelle: String, valeur: float, source: String, instrument: String) -> float:
	_bloc(y, 68.0)
	_ligne(y + 4.0, libelle, _angle(valeur), instrument, source)
	_regle(Rect2(12.0, y + 30.0, _l_panneau - 25.0, 34.0), valeur)
	return _fin_bloc(y, 68.0)


func _fin_bloc(y: float, hauteur: float) -> float:
	return y + hauteur + 4.0


func _regle(r: Rect2, valeur: float) -> void:
	var milieu := r.get_center().x
	var px := r.size.x / 40.0                                # ± 20° visibles
	var base := valeur if is_finite(valeur) else 0.0
	var segments := PackedVector2Array()
	var centre := rad_to_deg(base)
	for d in range(floori(centre - 20.0), ceili(centre + 20.0) + 1):
		var xx := milieu + (d - centre) * px
		if xx < r.position.x or xx > r.end.x:
			continue
		var longueur := 9.0 if d % 10 == 0 else (6.0 if d % 5 == 0 else 3.5)
		segments.append_array([Vector2(xx, r.position.y), Vector2(xx, r.position.y + longueur)])
		segments.append_array([Vector2(xx, r.end.y), Vector2(xx, r.end.y - longueur)])
		if d % 10 == 0:
			_texte_dans(Rect2(xx - 15.0, r.position.y + 9.0, 30.0, 16.0), "%03d" % posmod(d, 360), LIBELLE,
					TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	_barres.draw_multiline(segments, LIBELLE, 1.0)
	if is_finite(valeur):
		_barres.draw_line(Vector2(milieu, r.position.y), Vector2(milieu, r.end.y), VERT, 2.0)
		_barres.draw_colored_polygon(PackedVector2Array([Vector2(milieu - 6.0, r.position.y - 1.0),
				Vector2(milieu + 6.0, r.position.y - 1.0), Vector2(milieu, r.position.y + 6.0)]), VERT)


## STW : longitudinale (flèche avant ou arrière au-dessus) et transversale (flèche bâbord ou tribord) du loch.
func _bloc_stw(y: float) -> float:
	_bloc(y, 58.0)
	var eau := _vitesse_eau()
	_ligne(y + 10.0, "STW", _vitesse(absf(eau.x)) if is_finite(eau.x) else "", Protocole.INSTRUMENT_LOCH, "")
	_fleche_fa(y + 4.0, eau.x)
	_ligne(y + 34.0, "", _vitesse(absf(eau.y)) if is_finite(eau.y) else "", Protocole.INSTRUMENT_LOCH, "Log")
	_fleche_ps(y + 34.0, eau.y)
	return _fin_bloc(y, 58.0)


## COG (CCRP) et ROT : valeur en °/min, sens (Steady, Port, Stbd) et échelle de 30 à 30 °/min (UG 12-2).
func _bloc_cog_rot(y: float) -> float:
	_bloc(y, 88.0)
	var sog := _mesure.vitesse_fond if _mesure != null else NAN
	_ligne(y + 4.0, "COG (CCRP)", _angle(_mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN
			else NAN), Protocole.INSTRUMENT_GPS, "GPS")
	var rot := rad_to_deg(_mesure.r) * 60.0 if _mesure != null and is_finite(_mesure.r) else NAN
	var sens := ""
	if is_finite(rot):
		sens = "Steady" if absf(rot) < ROT_STABLE else ("Stbd" if rot > 0.0 else "Port")
	_ligne(y + 30.0, "ROT", "%05.1f °/min" % absf(rot) if is_finite(rot) else "", Protocole.INSTRUMENT_GYRO, "")
	var c := _colonnes()
	var s := Rect2(c[2], y + 31.0, c[3] - c[2], 20.0)
	_creux(s)
	_valeur_dans(s, sens, Protocole.INSTRUMENT_GYRO, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	var r := Rect2(16.0, y + 58.0, _l_panneau - 33.0, 26.0)
	var segments := PackedVector2Array([Vector2(r.position.x, r.position.y + 10.0), Vector2(r.end.x, r.position.y + 10.0)])
	for k in range(-3, 4):
		var xx := r.get_center().x + k * r.size.x / 6.0
		segments.append_array([Vector2(xx, r.position.y + 4.0), Vector2(xx, r.position.y + 10.0)])
		_texte_dans(Rect2(xx - 12.0, r.position.y + 11.0, 24.0, 14.0), str(absi(k * 10)), LIBELLE, TAILLE_PETITE - 2,
				HORIZONTAL_ALIGNMENT_CENTER)
	_barres.draw_multiline(segments, LIBELLE, 1.0)
	if is_finite(rot):
		var xr := r.get_center().x + clampf(rot, -30.0, 30.0) / 30.0 * r.size.x * 0.5
		_barres.draw_colored_polygon(PackedVector2Array([Vector2(xr - 5.0, r.position.y), Vector2(xr + 5.0, r.position.y),
				Vector2(xr, r.position.y + 8.0)]), VERT)
	return _fin_bloc(y, 88.0)


## SOG : transversales avant (Bow P/S), au milieu (CCRP P/S), longitudinale (CCRP F/A), arrière (Stern P/S), source.
func _bloc_sog(y: float, titre: String) -> float:
	_bloc(y, 126.0)
	_texte_dans(Rect2(10.0, y + 2.0, 120.0, 18.0), titre, LIBELLE, TAILLE_PETITE)
	var loch := Protocole.INSTRUMENT_LOCH
	var v_avant := _mesure.v_avant if _mesure != null else NAN
	var v_milieu := _mesure.v if _mesure != null else NAN
	var u := _mesure.u if _mesure != null else NAN
	var v_arriere := _mesure.v_arriere if _mesure != null else NAN
	_ligne(y + 22.0, "Bow P/S", _vitesse(absf(v_avant)) if is_finite(v_avant) else "", loch, "")
	_fleche_ps(y + 22.0, v_avant)
	_ligne(y + 46.0, "CCRP P/S", _vitesse(absf(v_milieu)) if is_finite(v_milieu) else "", loch, "Log")
	_fleche_ps(y + 46.0, v_milieu)
	_ligne(y + 76.0, "CCRP F/A", _vitesse(absf(u)) if is_finite(u) else "", loch, "")
	_fleche_fa(y + 70.0, u)
	_ligne(y + 100.0, "Stern P/S", _vitesse(absf(v_arriere)) if is_finite(v_arriere) else "", loch, "")
	_fleche_ps(y + 100.0, v_arriere)
	return _fin_bloc(y, 126.0)


## Flèche blanche de sens transversal à droite du champ de la ligne `y` (vers tribord si v > 0).
func _fleche_ps(y: float, v: float) -> void:
	if not is_finite(v) or absf(v) < 0.005 * NOEUD:
		return
	var c := _colonnes()
	var x := c[2] - 1.0 if v > 0.0 else c[1] - 3.0
	var s := 1.0 if v > 0.0 else -1.0
	_barres.draw_colored_polygon(PackedVector2Array([Vector2(x, y + 4.0), Vector2(x, y + 18.0), Vector2(x + s * 7.0,
			y + 11.0)]), BLANC)


## Flèche blanche de sens longitudinal au-dessus du champ de la ligne `y` (vers le haut en marche avant).
func _fleche_fa(y: float, u: float) -> void:
	if not is_finite(u) or absf(u) < 0.005 * NOEUD:
		return
	var c := _colonnes()
	var x := (c[1] + c[2] - 4.0) * 0.5
	var s := -1.0 if u > 0.0 else 1.0
	var base := y + 5.0
	_barres.draw_colored_polygon(PackedVector2Array([Vector2(x - 7.0, base), Vector2(x + 7.0, base), Vector2(x,
			base + s * 6.0)]), BLANC)


## Vent vrai (direction d'où il vient, vitesse) et relatif (angle, vitesse) de l'anémomètre.
func _bloc_vent(y: float) -> float:
	_bloc(y, 72.0)
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var anemo := Protocole.INSTRUMENT_ANEMOMETRE
	_texte_dans(Rect2(10.0, y + 2.0, 120.0, 18.0), "Wind", LIBELLE, TAILLE_PETITE)
	var dv := float(a.get("vrai_direction", NAN))
	var vv := float(a.get("vrai_vitesse", NAN))
	var ar := float(a.get("apparent_angle", NAN))
	var vr := float(a.get("apparent_vitesse", NAN))
	_ligne(y + 22.0, "True", _angle(dv), anemo, _vitesse(vv) if is_finite(vv) else "--.-")
	_ligne(y + 46.0, "Relative", _angle(ar), anemo, _vitesse(vr) if is_finite(vr) else "--.-")
	return _fin_bloc(y, 72.0)


## Profondeur sous le transducteur avant (sondeur) et historique de 10 min, isobathe de sécurité tracée.
func _bloc_profondeur(y: float) -> float:
	_bloc(y, 184.0)
	var d := _mesure.sondes[0] if _mesure != null and _mesure.sondes.size() > 0 else NAN
	_ligne(y + 4.0, "Depth", "%.1f m" % d if is_finite(d) else "", Protocole.INSTRUMENT_SONDEUR, "ECHO")
	var g := Rect2(12.0, y + 32.0, _l_panneau - 64.0, 120.0)
	_barres.draw_rect(g, GRAPHE)
	_barres.draw_rect(g, FILET_CLAIR, false, 1.0)
	var grille := PackedVector2Array()
	for m in range(0, int(PROFONDEUR_GRAPHE) + 1, 5):
		var yy := g.position.y + m / PROFONDEUR_GRAPHE * g.size.y
		grille.append_array([Vector2(g.position.x, yy), Vector2(g.end.x, yy)])
		if m % 10 == 0:
			_texte_dans(Rect2(g.end.x + 3.0, yy - 7.0, 40.0, 14.0), "%d m" % m, LIBELLE, TAILLE_PETITE - 2)
	_barres.draw_multiline(grille, Color(FILET_CLAIR, 0.5), 1.0)
	var securite := carte.isobathe_securite()
	if not is_finite(securite):
		securite = profondeurs["securite"]
	if securite <= PROFONDEUR_GRAPHE:
		var ys := g.position.y + securite / PROFONDEUR_GRAPHE * g.size.y
		_barres.draw_line(Vector2(g.position.x, ys), Vector2(g.end.x, ys), BLANC, 1.0)
		_texte_dans(Rect2(g.position.x, ys - 16.0, g.size.x, 14.0), "Safety Contour", BLANC, TAILLE_PETITE - 1,
				HORIZONTAL_ALIGNMENT_CENTER)
	if is_finite(_heure) and _profondeurs_hist.size() >= 2:
		var points := PackedVector2Array()
		for p in _profondeurs_hist:
			var xx := g.end.x - (_heure - p.x) / HISTORIQUE_PROFONDEUR * g.size.x
			if xx >= g.position.x:
				points.append(Vector2(xx, g.position.y + minf(p.y, PROFONDEUR_GRAPHE) / PROFONDEUR_GRAPHE * g.size.y))
		if points.size() >= 2:
			_barres.draw_polyline(points, VERT, 1.5)
	for k in 3:
		_texte_dans(Rect2(g.position.x + k * g.size.x * 0.5 - 12.0, g.end.y + 1.0, 24.0, 14.0), str(10 - 5 * k), LIBELLE,
				TAILLE_PETITE - 2, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(Rect2(g.position.x, g.end.y + 14.0, g.size.x, 14.0), "History Time in Minutes", LIBELLE,
			TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	return _fin_bloc(y, 184.0)


## Pitch et Roll du clinomètre, au signe de la notice (positif : avant qui plonge, tribord qui se lève), silhouettes.
func _bloc_assiette(y: float) -> float:
	_bloc(y, 86.0)
	var cl := _instrument(Protocole.INSTRUMENT_CLINOMETRE)
	var tangage := -float(cl.get("assiette", NAN))      # Pytheas : θ > 0 l'avant se lève
	var roulis := -float(cl.get("gite", NAN))           # Pytheas : φ > 0 gîte sur tribord
	var clino := Protocole.INSTRUMENT_CLINOMETRE
	var c := _colonnes()
	var demi := (_l_panneau - 9.0) * 0.5
	for k in 2:
		var x := 4.0 + k * demi
		var valeur := tangage if k == 0 else roulis
		_texte_dans(Rect2(x + 6.0, y + 4.0, 36.0, 20.0), "Pitch" if k == 0 else "Roll", LIBELLE, TAILLE_PETITE)
		var r := Rect2(x + 42.0, y + 4.0, demi - 48.0, 20.0)
		_creux(r)
		_valeur_dans(r, "%.1f°" % (snappedf(rad_to_deg(valeur), 0.1) + 0.0) if is_finite(valeur) else "", clino, TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
		_texte_dans(Rect2(x, y + 26.0, demi, 14.0), "Positive is Bow Down" if k == 0 else "Positive is Starboard Up",
				LIBELLE, TAILLE_PETITE - 2, HORIZONTAL_ALIGNMENT_CENTER)
		var centre := Vector2(x + demi * 0.5, y + 62.0)
		var angle := valeur if is_finite(valeur) else 0.0
		var forme := PackedVector2Array([Vector2(-34, -6), Vector2(30, -6), Vector2(38, -12), Vector2(36, 2),
				Vector2(-30, 8), Vector2(-36, 2)]) if k == 0 else PackedVector2Array([Vector2(-22, -10), Vector2(22, -10),
				Vector2(20, 4), Vector2(0, 14), Vector2(-20, 4)])
		# k = 0 : avant à droite, la proue plonge pour un tangage positif ; k = 1 : vu de l'arrière, tribord à droite.
		_barres.draw_colored_polygon(Transform2D(angle if k == 0 else -angle, centre) * forme, LIBELLE)
		_barres.draw_line(centre - Vector2(demi * 0.42, 0.0), centre + Vector2(demi * 0.42, 0.0), FILET_CLAIR, 1.0)
	return _fin_bloc(y, 86.0)


## Position du GPS, source et qualité (UG 3-12).
func _bloc_position(y: float) -> float:
	_bloc(y, 52.0)
	var lat := _mesure.lat if _mesure != null else NAN
	var lon := _mesure.lon if _mesure != null else NAN
	var gps := Protocole.INSTRUMENT_GPS
	_ligne(y + 4.0, "POS", _latitude(lat) if is_finite(lat) else "", gps, "GPS", TAILLE_PETITE - 1)
	_ligne(y + 28.0, "", _longitude(lon) if is_finite(lon) else "", gps, _qualite(_instrument(gps), is_finite(lat)),
			TAILLE_PETITE - 1)
	return _fin_bloc(y, 52.0)


## Date et heure UTC du GPS et décalage du fuseau (+0 : UTC), en bas du panneau.
func _bloc_heure() -> void:
	var y := size.y - 52.0
	var gps := _instrument(Protocole.INSTRUMENT_GPS)
	var utc := float(gps.get("utc", NAN))
	var l := _l_panneau - 9.0
	var r1 := Rect2(8.0, y, l - 8.0, 20.0)
	var r2 := Rect2(8.0, y + 24.0, l - 52.0, 20.0)
	var r3 := Rect2(l - 40.0, y + 24.0, 40.0, 20.0)
	for r: Rect2 in [r1, r2, r3]:
		_creux(r)
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc))) if is_finite(utc) else {}
	_texte_dans(r1, "%02d %s %04d" % [t["day"], MOIS[int(t["month"]) - 1], t["year"]] if is_finite(utc) else "-- --- ----",
			BLANC if is_finite(utc) else ROUGE, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(r2, "%02d:%02d:%02d UTC" % [t["hour"], t["minute"], t["second"]] if is_finite(utc) else "--:--:-- UTC",
			BLANC if is_finite(utc) else ROUGE, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(r3, "+0", BLANC, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)


func _qualite(gps: Dictionary, connue: bool) -> String:
	if not connue:
		return ""
	return "Differential" if float(gps.get("qualite", NAN)) == 2.0 else "Normal"


func _date_heure(gps: Dictionary) -> String:
	var utc := float(gps.get("utc", NAN))
	if not is_finite(utc):
		return "-- --- ---- --:--:-- UTC"
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc)))
	return "%02d %s %04d %02d:%02d:%02d UTC" % [t["day"], MOIS[int(t["month"]) - 1], t["year"], t["hour"], t["minute"],
			t["second"]]


## Mesures de l'instrument ({} : aucune).
func _instrument(nom: String) -> Dictionary:
	return _mesure.mesures.get(nom, {}) if _mesure != null else {}


## Champ en creux : fond foncé, filet sombre en haut et à gauche, clair en bas et à droite.
func _creux(r: Rect2) -> void:
	_barres.draw_rect(r, CHAMP)
	_barres.draw_polyline(PackedVector2Array([r.position + Vector2(0, r.size.y), r.position, r.position + Vector2(r.size.x,
			0)]), FILET_SOMBRE, 1.0)
	_barres.draw_polyline(PackedVector2Array([r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0,
			r.size.y)]), FILET_CLAIR, 1.0)


## Bouton en relief : fond mauve (violet s'il est en vigueur), filet clair en haut et à gauche, sombre en bas et à droite.
func _relief(r: Rect2, actif: bool) -> void:
	_barres.draw_rect(r, BANDE_ACTIVE if actif else BOUTON)
	_barres.draw_polyline(PackedVector2Array([r.position + Vector2(0, r.size.y), r.position, r.position + Vector2(r.size.x,
			0)]), FILET_CLAIR, 1.0)
	_barres.draw_polyline(PackedVector2Array([r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0,
			r.size.y)]), FILET_SOMBRE, 1.0)


## Valeur d'un instrument : verte ; vide : tirets rouges sans l'instrument en service, orange sans mesure (invalide).
func _valeur_dans(r: Rect2, texte: String, instrument: String, taille: int,
		alignement := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	if texte.is_empty():
		_texte_dans(r, "- - -", ROUGE if _absent(instrument) else ORANGE, taille, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_texte_dans(r, texte, VERT, taille, alignement)


## Texte centré verticalement dans `r`, aligné à gauche, au centre ou à droite.
func _texte_dans(r: Rect2, texte: String, teinte: Color, taille: int, alignement := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	if texte.is_empty():
		return
	var y := r.position.y + (r.size.y + _police.get_ascent(taille) - _police.get_descent(taille)) * 0.5
	_barres.draw_string(_police, Vector2(r.position.x + 2.0, y), texte, alignement, maxf(r.size.x - 4.0, 1.0), taille,
			teinte)


## Lecture du curseur (fenêtre Cursor, UG 3-10) : latitude, longitude, distance et relèvement vrai depuis le navire (et
## l'inverse), temps pour y aller à la SOG ; tirets hors de la carte.
func _textes_curseur() -> PackedStringArray:
	var vide := PackedStringArray(["--°--.---'-", "---°--.---'-", "--.-- NM", "---.-°", "(---.-°)", "TTG --:--:--"])
	if not _sur_carte(_souris) or _zone == null or not _survol.is_empty():
		return vide
	var point := Repere.plan_depuis_carte(vue_ecran().affine_inverse() * (_souris - _zone_carte.position))
	var wgs := Geo.wgs84_depuis_plan_f64(point.x, point.y, _zone.centre_lat, _zone.centre_lon)
	var lignes := vide.duplicate()
	lignes[0] = _latitude(wgs[0])
	lignes[1] = _longitude(wgs[1])
	if _pose != null:
		var d := Vector2(point.x - _pose.n, point.y - _pose.e)
		var releve := fposmod(atan2(d.y, d.x) + _convergence(), TAU)
		var milles := d.length() / MILLE
		lignes[2] = "%s NM" % String.num(milles, 2 if milles < 10.0 else 1)
		lignes[3] = "%05.1f°" % rad_to_deg(releve)
		lignes[4] = "(%05.1f°)" % fposmod(rad_to_deg(releve) + 180.0, 360.0)
		var sog := _mesure.vitesse_fond if _mesure != null else NAN
		if is_finite(sog) and sog > 0.1 * NOEUD:
			var s := roundi(d.length() / sog)
			lignes[5] = "TTG %02d:%02d:%02d" % [s / 3600, (s / 60) % 60, s % 60]
	return lignes


func _ecrire(p: Vector2, texte: String, teinte: Color, taille: int) -> void:
	_barres.draw_string(_police, p, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, teinte)


func _texte_centre(cible: CanvasItem, p: Vector2, texte: String, teinte: Color, taille: int) -> void:
	var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	cible.draw_string(_police, p - Vector2(largeur * 0.5, 0.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, teinte)


## Vrai si l'instrument n'est pas en service sur le navire (données absentes : tirets).
func _absent(instrument: String) -> bool:
	return _mesure == null or not _mesure.instruments.has(instrument)


# --- Textes ----------------------------------------------------------------------------------------------------------

static func _angle(rad: float) -> String:
	return "" if not is_finite(rad) else "%05.1f°" % fposmod(rad_to_deg(rad), 360.0)


static func _vitesse(ms: float) -> String:
	return "" if not is_finite(ms) else "%4.1f kn" % (ms / NOEUD)


static func _nombre(valeur: float, decimales: int) -> String:
	return String.num(valeur, decimales) if decimales > 0 and fmod(valeur, 1.0) != 0.0 else str(int(roundf(valeur)))


static func _milliers(valeur: float) -> String:
	var texte := str(int(roundf(valeur)))
	var sortie := ""
	while texte.length() > 3:
		sortie = "," + texte.right(3) + sortie
		texte = texte.left(texte.length() - 3)
	return texte + sortie


static func _latitude(valeur: float) -> String:
	if not is_finite(valeur):
		return "--°--.---'-"
	var minutes := absf(valeur) * 60.0
	return "%02d°%06.3f'%s" % [floori(minutes / 60.0), fmod(minutes, 60.0), "N" if valeur >= 0.0 else "S"]


static func _longitude(valeur: float) -> String:
	if not is_finite(valeur):
		return "---°--.---'-"
	var minutes := absf(valeur) * 60.0
	return "%03d°%06.3f'%s" % [floori(minutes / 60.0), fmod(minutes, 60.0), "E" if valeur >= 0.0 else "W"]


# --- Menu et fenêtres flottantes ------------------------------------------------------------------------------------

func _boite(fond: Color, bord: Color, marge := 4.0) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = fond
	b.border_color = bord
	b.set_border_width_all(1)
	b.set_content_margin_all(marge)
	return b


## Thème des fenêtres et du menu : fond aubergine, boutons mauves (violet en vigueur), champs en creux à valeur verte,
## libellés gris clair, survol jaune.
func _construire_theme() -> void:
	_theme.default_font = _police
	_theme.default_font_size = TAILLE_PETITE + 1
	for type: String in ["PanelContainer", "PopupMenu", "AcceptDialog"]:
		_theme.set_stylebox("panel", type, _boite(AUBERGINE, FILET_CLAIR, 6.0))
	var bouton := _boite(BOUTON, FILET_CLAIR, 3.0)
	var actif := _boite(BANDE_ACTIVE, FILET_CLAIR, 3.0)
	for type: String in ["Button", "OptionButton"]:
		for etat: String in ["normal", "hover", "disabled"]:
			_theme.set_stylebox(etat, type, bouton)
		_theme.set_stylebox("pressed", type, actif)
		_theme.set_stylebox("hover_pressed", type, actif)
		_theme.set_stylebox("focus", type, StyleBoxEmpty.new())
		_theme.set_color("font_color", type, BLANC)
		_theme.set_color("font_hover_color", type, JAUNE)
		_theme.set_color("font_pressed_color", type, BLANC)
		_theme.set_color("font_hover_pressed_color", type, JAUNE)
		_theme.set_color("font_focus_color", type, BLANC)
	var vide := StyleBoxEmpty.new()
	vide.set_content_margin_all(2.0)
	for etat: String in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		_theme.set_stylebox(etat, "CheckBox", vide)
	_theme.set_color("font_color", "CheckBox", LIBELLE)
	_theme.set_color("font_pressed_color", "CheckBox", BLANC)
	_theme.set_color("font_hover_color", "CheckBox", JAUNE)
	_theme.set_color("font_hover_pressed_color", "CheckBox", JAUNE)
	var creux := _boite(CHAMP, FILET_SOMBRE, 3.0)
	_theme.set_stylebox("normal", "LineEdit", creux)
	_theme.set_stylebox("focus", "LineEdit", _boite(CHAMP, JAUNE, 3.0))
	_theme.set_color("font_color", "LineEdit", VERT)
	_theme.set_color("font_color", "Label", LIBELLE)
	_theme.set_color("font_color", "PopupMenu", LIBELLE)
	_theme.set_color("font_hover_color", "PopupMenu", JAUNE)
	_theme.set_stylebox("hover", "PopupMenu", _boite(BANDE_ACTIVE, BANDE_ACTIVE, 2.0))


## Main Menu (UG 2-7) en bas à droite : grille de deux colonnes (Charts, NAV Tools, Brilliance pour cette étape), le
## sous-menu choisi en liste au-dessus avec son titre.
func _construire_menu() -> void:
	_menu = PanelContainer.new()
	_menu.name = "Menu"
	_menu.theme = _theme
	_menu.visible = false
	add_child(_menu)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 2)
	colonne.custom_minimum_size = Vector2(230.0, 0.0)
	_menu.add_child(colonne)
	_titre_sous_menu = _titre_menu("")
	colonne.add_child(_titre_sous_menu)
	_liste_sous_menu = VBoxContainer.new()
	_liste_sous_menu.add_theme_constant_override("separation", 2)
	colonne.add_child(_liste_sous_menu)
	colonne.add_child(_titre_menu("Main Menu"))
	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", 2)
	grille.add_theme_constant_override("v_separation", 2)
	colonne.add_child(grille)
	for entree: Array in SOUS_MENUS:
		var bouton := _bouton_menu(entree[0])
		bouton.toggle_mode = true
		bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var nom: String = entree[0]
		bouton.pressed.connect(func() -> void: _choisir_sous_menu(nom))
		bouton.mouse_entered.connect(func() -> void: _choisir_sous_menu(nom))
		grille.add_child(bouton)
		_boutons_menu[nom] = bouton
	_choisir_sous_menu("")


func _titre_menu(texte: String) -> Label:
	var titre := Label.new()
	titre.text = texte
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titre.add_theme_color_override("font_color", BLANC)
	titre.add_theme_font_size_override("font_size", TAILLE + 1)
	return titre


## Sous-menu de l'entrée `nom` du Main Menu ("" : aucun) : titre et entrées au-dessus de la grille.
func _choisir_sous_menu(nom: String) -> void:
	_titre_sous_menu.text = nom
	_titre_sous_menu.visible = not nom.is_empty()
	for enfant in _liste_sous_menu.get_children():
		enfant.queue_free()
	for cle: String in _boutons_menu:
		(_boutons_menu[cle] as Button).set_pressed_no_signal(cle == nom)
	for entree: Array in SOUS_MENUS:
		if entree[0] != nom:
			continue
		for element: Array in entree[1]:
			var bouton := _bouton_menu(element[0])
			var fonction: String = element[1]
			bouton.pressed.connect(func() -> void: _ouvrir_fonction(fonction))
			_liste_sous_menu.add_child(bouton)
	_menu.size = Vector2.ZERO               # repris à sa taille ; replacé en bas à droite par _suivre_menu


func _bouton_menu(texte: String) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	return bouton


## Fenêtre flottante (UG 2-11, fenêtres déplaçables) : barre de titre sombre au titre blanc, ^ (replier) et X (fermer),
## déplacée en tirant sa barre ; corps aubergine. Rend [cadre, titre, corps].
func _creer_fenetre(nom: String, position_depart: Vector2) -> Array:
	var cadre := PanelContainer.new()
	cadre.name = nom
	cadre.theme = _theme
	cadre.visible = false
	cadre.add_theme_stylebox_override("panel", _boite(AUBERGINE, FILET_CLAIR, 2.0))
	add_child(cadre)
	cadre.position = position_depart
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 4)
	cadre.add_child(colonne)
	var tete := PanelContainer.new()
	tete.add_theme_stylebox_override("panel", _boite(FILET_SOMBRE, FILET_SOMBRE, 2.0))
	tete.mouse_default_cursor_shape = Control.CURSOR_MOVE
	colonne.add_child(tete)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 2)
	tete.add_child(ligne)
	var titre := Label.new()
	titre.add_theme_color_override("font_color", BLANC)
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var corps := VBoxContainer.new()
	corps.add_theme_constant_override("separation", 3)
	var marge := MarginContainer.new()
	for cote: String in ["left", "right", "bottom"]:
		marge.add_theme_constant_override("margin_" + cote, 6)
	marge.add_child(corps)
	var replier := _bouton_menu("^")
	replier.custom_minimum_size = Vector2(22.0, 0.0)
	replier.pressed.connect(func() -> void:
		marge.visible = not marge.visible
		cadre.reset_size())
	ligne.add_child(replier)
	var fermer := _bouton_menu("X")
	fermer.custom_minimum_size = Vector2(22.0, 0.0)
	fermer.pressed.connect(func() -> void: cadre.visible = false)
	ligne.add_child(fermer)
	colonne.add_child(marge)
	tete.gui_input.connect(func(e: InputEvent) -> void:
		var m := e as InputEventMouseMotion
		if m != null and (m.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
			cadre.position = (cadre.position + m.relative).clamp(Vector2.ZERO, size - Vector2(60.0, 24.0)))
	return [cadre, titre, corps]


func _construire_fenetre() -> void:
	var f := _creer_fenetre("Fonction", Vector2.ZERO)
	_fenetre = f[0]
	_titre_fenetre = f[1]
	_corps_fenetre = f[2]
	var c := _creer_fenetre("Cursor", Vector2.ZERO)
	_fenetre_curseur = c[0]
	(c[1] as Label).text = "Cursor"
	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", 3)
	grille.add_theme_constant_override("v_separation", 3)
	(c[2] as VBoxContainer).add_child(grille)
	_valeurs_curseur.clear()
	for i in 6:
		var champ := Label.new()
		champ.add_theme_stylebox_override("normal", _boite(CHAMP, FILET_SOMBRE, 3.0))
		champ.add_theme_color_override("font_color", VERT)
		champ.custom_minimum_size = Vector2(82.0 if i in [3, 4] else 180.0, 0.0)
		_valeurs_curseur.append(champ)
	# Lat, Lon, Range sur toute la largeur ; Bearing (T) et son inverse côte à côte ; TTG.
	for i in [0, 1, 2]:
		grille.add_child(_valeurs_curseur[i])
		grille.add_child(Control.new())
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 3)
	ligne.add_child(_valeurs_curseur[3])
	var t := Label.new()
	t.text = " T "
	t.add_theme_color_override("font_color", BLANC)
	ligne.add_child(t)
	ligne.add_child(_valeurs_curseur[4])
	grille.add_child(ligne)
	grille.add_child(Control.new())
	grille.add_child(_valeurs_curseur[5])
	grille.add_child(Control.new())
	_placer_fenetres()


## Places de départ : fonction en haut à droite de la carte, Cursor en bas à gauche de la carte.
func _placer_fenetres() -> void:
	if _fenetre == null or size.x <= 0.0:
		return
	if not _fenetres_placees:
		_fenetres_placees = true
		_fenetre.position = Vector2(size.x - 330.0, HAUT_BARRE + 6.0)
		_fenetre_curseur.position = Vector2(_l_panneau + 70.0, size.y - HAUT_BARRE - 200.0)


func _basculer_curseur() -> void:
	_fenetre_curseur.visible = not _fenetre_curseur.visible
	_fenetre_curseur.reset_size()


## Fenêtre de la fonction (chart, display, brilliance), refaite à chaque ouverture, à sa place.
func _ouvrir_fonction(fonction: String) -> void:
	for enfant in _corps_fenetre.get_children():
		enfant.queue_free()
	_etiquette_securite = null
	_fonction = fonction
	match fonction:
		"chart":
			_titre_fenetre.text = "Chart Settings"
			_remplir_chart()
		"display":
			_titre_fenetre.text = "Display Settings"
			_remplir_display()
		"brilliance":
			_titre_fenetre.text = "Day Night Modes"
			var ligne := HBoxContainer.new()
			_corps_fenetre.add_child(ligne)
			for i in PALETTES.size():
				var bouton := _bouton_menu(PALETTES[i][1])
				bouton.toggle_mode = true
				bouton.button_pressed = i == palette
				var indice := i
				bouton.pressed.connect(func() -> void: _choisir_palette(indice))
				ligne.add_child(bouton)
		_:
			_fenetre.visible = false
			_fonction = ""
			return
	_fenetre.visible = true
	_fenetre.reset_size()
	_appliquer_carte()


func _section(texte: String) -> void:
	var titre := Label.new()
	titre.text = texte
	titre.add_theme_color_override("font_color", BLANC)
	_corps_fenetre.add_child(titre)


func _case(texte: String, valeur: bool, changer: Callable) -> void:
	var case := CheckBox.new()
	case.text = texte
	case.focus_mode = Control.FOCUS_NONE
	case.button_pressed = valeur
	case.toggled.connect(func(oui: bool) -> void:
		changer.call(oui)
		_appliquer_carte()
		_enregistrer())
	_corps_fenetre.add_child(case)


func _nombre_regle(texte: String, valeur: float, mini: float, maxi: float, pas: float, changer: Callable) -> SpinBox:
	var ligne := HBoxContainer.new()
	_corps_fenetre.add_child(ligne)
	var titre := Label.new()
	titre.text = texte
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var champ := SpinBox.new()
	champ.min_value = mini
	champ.max_value = maxi
	champ.step = pas
	champ.value = valeur
	champ.custom_minimum_size = Vector2(96.0, 0.0)
	champ.value_changed.connect(func(v: float) -> void:
		changer.call(v)
		_appliquer_carte()
		_enregistrer())
	ligne.add_child(champ)
	return champ


func _choix(texte: String, elements: Array, choisi: int, changer: Callable) -> void:
	var ligne := HBoxContainer.new()
	_corps_fenetre.add_child(ligne)
	var titre := Label.new()
	titre.text = texte
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var liste := OptionButton.new()
	liste.focus_mode = Control.FOCUS_NONE
	for e: String in elements:
		liste.add_item(e)
	liste.select(choisi)
	liste.item_selected.connect(func(i: int) -> void:
		changer.call(i)
		_enregistrer())
	ligne.add_child(liste)


## Chart Settings (UG 4-75 à 4-83, d'après la note) : Layers, Symbology, Depths.
func _remplir_chart() -> void:
	_section("Layers")
	var ligne := HBoxContainer.new()
	_corps_fenetre.add_child(ligne)
	var groupe := ButtonGroup.new()
	for entree: Array in [["Standard", CarteS57.STANDARD], ["All", CarteS57.TOUT]]:
		var bouton := _bouton_menu(entree[0])
		bouton.toggle_mode = true
		bouton.button_group = groupe
		bouton.button_pressed = couches == int(entree[1])
		var valeur: int = entree[1]
		bouton.pressed.connect(func() -> void:
			couches = valeur
			_appliquer_carte()
			_enregistrer())
		ligne.add_child(bouton)
	_section("Symbology")
	_case("Scamin Filtering", scamin, func(oui: bool) -> void: scamin = oui)
	_case("Four Shade Depths", quatre_teintes, func(oui: bool) -> void: quatre_teintes = oui)
	_case("Important Text", texte_important, func(oui: bool) -> void: texte_important = oui)
	_section("Other Text")
	_case("Names", noms, func(oui: bool) -> void: noms = oui)
	_case("Light Description", feux, func(oui: bool) -> void: feux = oui)
	_nombre_regle("Text Scale", echelle_texte, TEXTE_MIN, TEXTE_MAX, 0.1, func(v: float) -> void: echelle_texte = v)
	_section("Depths")
	_nombre_regle("Safety Depth (m)", profondeurs["securite_sondes"], 0.0, PROFONDEUR_MAX, 0.1,
			func(v: float) -> void: profondeurs["securite_sondes"] = v)
	var champs := []
	for entree: Array in [["Shallow Contour (m)", "faible"], ["Safety Contour (m)", "securite"],
			["Deep Contour (m)", "grande"]]:
		var cle: String = entree[1]
		champs.append(_nombre_regle(entree[0], profondeurs[cle], 0.0, PROFONDEUR_MAX, 0.1,
				func(v: float) -> void: profondeurs[cle] = v))
	# Shallow ≤ Safety ≤ Deep (S-52) : chaque champ borné par ses voisins.
	var borner := func() -> void:
		(champs[0] as SpinBox).max_value = (champs[1] as SpinBox).value
		(champs[1] as SpinBox).min_value = (champs[0] as SpinBox).value
		(champs[1] as SpinBox).max_value = (champs[2] as SpinBox).value
		(champs[2] as SpinBox).min_value = (champs[1] as SpinBox).value
	borner.call()
	for champ: SpinBox in champs:
		champ.value_changed.connect(func(_v: float) -> void: borner.call())
	_etiquette_securite = Label.new()
	_corps_fenetre.add_child(_etiquette_securite)


## Display Settings (NAV Tools) : vecteur, trace, prédicteur (réglages de poste/manoeuvre.gd repris).
func _remplir_display() -> void:
	_section("Vectors")
	_nombre_regle("Vector Time (min)", duree_vecteur, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX, 0.5,
			func(v: float) -> void: duree_vecteur = v)
	_case("Time Marks", graduations, func(oui: bool) -> void: graduations = oui)
	_section("Ownship History")
	_case("Track", trace_active, func(oui: bool) -> void: trace_active = oui)
	var durees := []
	for d: float in DUREES_TRACE:
		durees.append("%d min" % int(d) if d < 60.0 else "%d h" % int(d / 60.0))
	_choix("Track Time", durees, DUREES_TRACE.find(duree_trace), func(i: int) -> void: duree_trace = DUREES_TRACE[i])
	_section("Predictor")
	_case("Predicted Ship", silhouettes, func(oui: bool) -> void: silhouettes = oui)
	var intervalles := []
	for i: float in Manoeuvre.INTERVALLES:
		intervalles.append(Manoeuvre.texte_duree(i))
	_choix("Interval", intervalles, Manoeuvre.INTERVALLES.find(intervalle), func(i: int) -> void:
		intervalle = Manoeuvre.INTERVALLES[i]
		duree_prediction = maxf(duree_prediction, ceilf(intervalle / Manoeuvre.PAS_DUREE) * Manoeuvre.PAS_DUREE))
	var temps := []
	var d := Manoeuvre.DUREE_MIN
	while d <= Manoeuvre.DUREE_MAX:
		temps.append(Manoeuvre.texte_duree(d))
		d += Manoeuvre.PAS_DUREE
	_choix("Time", temps, roundi((duree_prediction - Manoeuvre.DUREE_MIN) / Manoeuvre.PAS_DUREE), func(i: int) -> void:
		duree_prediction = maxf(Manoeuvre.DUREE_MIN + i * Manoeuvre.PAS_DUREE, intervalle))
	_case("Curved Vector", vecteur_courbe, func(oui: bool) -> void: vecteur_courbe = oui)
