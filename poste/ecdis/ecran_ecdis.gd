# ETDEL © 2026 — Phileas ECDIS : écran ECDIS à la manière du Sperry VisionMaster FT (rôle de fenêtre ecdis, J18)
#
# Zones, libellés et comportements d'après la notice ECDIS-E 65934012 rév. B (figures vues, « UG c-p ») et la note
# docs/recherches/ecdis_visionmaster_ft.md ; rien n'est recopié d'une figure, sans logo ; libellés à bord en anglais.
# Étape 1 (validée par ETDEL le 14/11/2026) : carte S-57, navire propre, configuration de l'affichage. Étape 2 : cibles
# AIS, CPA et TCPA calculés sur les messages AIS reçus, ERBL, Distance Line, Chart Query ; panneau CID complet (pages,
# fenêtre Docking, HUD widgets). Étape 3 : préparation et suivi des routes (poste/ecdis/routes_ecdis.gd, calculs dans
# poste/ecdis/route_ecdis.gd), page CID Route, fenêtres Bearing to Wheelover et Steering Mode & Route Info. Étape 4 :
# contrôle de la route (onglets Dngrs et CPs), Chart Dangers (poste/ecdis/veille_ecdis.gd, calculs dans
# poste/ecdis/dangers_ecdis.gd), alertes, indicateur et buzzer (poste/ecdis/alertes_ecdis.gd). Étape 5 : menu Sensors,
# sources propres à la fenêtre et estime (poste/ecdis/capteurs_ecdis.gd : l'ECDIS voit le navire par ses sources, avec sa
# propre pose) ; Parallel Index Lines et Clearing Lines (poste/ecdis/lignes_ecdis.gd) ; Ownship History, Event Marks,
# Man Overboard (poste/ecdis/historique_ecdis.gd) ; fenêtre d'une fonction du menu en haut à droite, au-dessus du
# sous-menu, et Main Menu jusqu'au bas de l'écran (UG 2-7, 2-11). Ni pistes radar.
#
# Carte : rendu S-57 commun (socle/carte_s57/carte_s57.gd), palettes Day Bright, Dusk, Night (S-52) ; « Overscale »
# orange quand l'échelle dépasse celle de la cellule sous le navire, trame de pointillés verticaux au-delà du double
# (UG 4-5 à 4-7) ; « No Chart » ; barre d'échelle en bas à gauche (UG 3-48) ; flèche du nord (UG 3-19). La carte
# remplit toute la fenêtre à droite du CID, sous l'Upper Toolbar compacte calée à droite (UG 2-7).
# Présentation : TM, limites à 90 % (UG 3-20) ; N UP et C UP (cap du moment, figé ; N UP après 30 s de cap invalide,
# UG 3-18, 6-5) ; échelle A ou manuelle, 1:500 à 1:20 000 000 (UG 3-26).
# Navire propre (règle 4 : mesures seules, etat_carte_mesure du poste ; sans GPS : ni navire ni prédicteur) : contour à
# l'échelle, double cercle sous 6 mm ; ligne de foi, vecteur gradué depuis O, prédicteur (§ 6.4), trace. Sans cap
# mesuré : ni ligne de foi ni prédicteur, contour orange orienté au COG (UG 3-8), cercles seuls sans COG. Connexion
# perdue : navire gardé à sa dernière place, orange, sans vecteur.
# Cibles AIS (UG 9-1 à 9-40) : messages reçus par le transpondeur du navire (rien sans AIS en service), position estimée
# depuis le dernier message (COG, SOG) ; Sleeping, Activated, Selected, à l'échelle, Dangerous (rouge fixe), Lost
# (croix, délais du FA-170 : socle/cibles_ais.gd) ; CPA, TCPA, BCR, BCT sur les mesures propres (GPS) ; fenêtres
# Selected Target, Multiple Targets, AIS Display, Limits and Settings.
# Outils : ERBL 1 et 2 (UG 10-1 à 10-7), Distance Line (UG 5-33), Chart Query (UG 4-67 à 4-71, poste/ecdis/requete_s57.gd).
# Commande à la souris comme la boule (UG 2-3, 2-14 à 2-18) : clic gauche choisir, clic droit liste ; données vertes,
# invalides en tirets orange, absentes en tirets rouges, survol jaune (UG 3-8, 3-12, 12-6).
# Réglages gardés côté poste (fichier_reglages, user://), sauf --capture et --sans-reglages.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const CarteS57 := preload("res://socle/carte_s57/carte_s57.gd")
const Repere := preload("res://socle/repere.gd")
const Geo := preload("res://socle/geo.gd")
const Horloge := preload("res://socle/horloge.gd")
const CiblesAis := preload("res://socle/cibles_ais.gd")
const PredicteurEcdis := preload("res://socle/predicteur_ecdis.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const Manoeuvre := preload("res://poste/manoeuvre.gd")
const Carte2D := preload("res://poste/carte_2d.gd")
const CalculsEcdis := preload("res://poste/ecdis/calculs_ecdis.gd")
const RequeteS57 := preload("res://poste/ecdis/requete_s57.gd")
const HudEcdis := preload("res://poste/ecdis/hud_ecdis.gd")
const RouteEcdis := preload("res://poste/ecdis/route_ecdis.gd")
const RoutesEcdis := preload("res://poste/ecdis/routes_ecdis.gd")
const DangersEcdis := preload("res://poste/ecdis/dangers_ecdis.gd")
const AlertesEcdis := preload("res://poste/ecdis/alertes_ecdis.gd")
const VeilleEcdis := preload("res://poste/ecdis/veille_ecdis.gd")
const CapteursEcdis := preload("res://poste/ecdis/capteurs_ecdis.gd")
const LignesEcdis := preload("res://poste/ecdis/lignes_ecdis.gd")
const HistoriqueEcdis := preload("res://poste/ecdis/historique_ecdis.gd")

static var fichier_reglages := "user://ecdis.cfg"

const NOEUD := 1852.0 / 3600.0
const MILLE := 1852.0
## Upper Toolbar : deux lignes fines ; Lower Toolbar : deux rangées de petits boutons (px ; ESTIME, figure UG 2-7).
const H_HAUT := 36.0
const H_BAS := 40.0
const LIMITE_TM := 0.9
const REPLACEMENT_TM := 0.95
const ECHELLES: Array[float] = [500.0, 1000.0, 2000.0, 5000.0, 10000.0, 20000.0, 50000.0, 100000.0, 200000.0,
		500000.0, 1e6, 2e6, 5e6, 1e7, 2e7]
const ECHELLE_DEFAUT := 20000.0
const CAP_PERDU_MS := 30000
const COG_MIN := 0.5 * NOEUD
const NAVIRE_MIN_MM := 6.0
const CERCLES_MM: Array[float] = [6.0, 3.0]
const DUREE_VECTEUR_DEFAUT := 6.0
const DUREE_VECTEUR_MIN := 1.0
const DUREE_VECTEUR_MAX := 60.0
const DEMI_GRADUATION := 4.0
const FLECHE := 10.0
## Réglage au déplacement de la souris (boule) : px par minute de vecteur, px par degré d'EBL. ESTIME.
const PX_PAR_MINUTE := 10.0
const PX_PAR_DEGRE := 2.0
const DUREES_TRACE: Array[float] = [6.0, 12.0, 30.0, 60.0, 120.0, 180.0, 360.0, 720.0, 1440.0]
const DUREE_TRACE_DEFAUT := 60.0
const PAS_TRACE := 10.0
const PROFONDEUR_MAX := 99.9
const DEFAUTS_PROFONDEURS := {"securite_sondes": 30.0, "securite": 30.0, "faible": 2.0, "grande": 30.0}
const TEXTE_MIN := 1.0
const TEXTE_MAX := 2.5
const PALETTES := [["DAY_BRIGHT", "Day Bright", 1.0], ["DUSK", "Dusk", 0.7], ["NIGHT", "Night", 0.45]]
## Couleurs de l'interface (# ESTIME). Relevé de pixels de l'agent principal sur un écran de jour public du VisionMaster
## FT (aeromarine.es, vmft_ecdis_screen_day.png, regardé seulement) : fond du CID, filet des groupes, creux et leur bord
## haut, onglets, Upper Toolbar (fond, cases de libellé, cases de texte gris-mauve), barre de titre grise et corps des
## fenêtres. Relevé sur la figure UG 2-7 (PDF p. 31, rendue à ×6, moyennes de 3 × 3 pixels) : boutons de la Lower
## Toolbar, fond, cases et rubrique choisie du Main Menu. À l'œil : le reste.
const FOND_CID := Color8(0x38, 0x2C, 0x44)
const FILET_CID := Color8(0x48, 0x37, 0x59)
const CHAMP := Color8(0x2B, 0x1D, 0x36)
const BORD_CHAMP := Color8(0x5C, 0x51, 0x62)
const ONGLET := Color8(0x41, 0x38, 0x4B)
const ONGLET_ACTIF := Color8(0x4E, 0x45, 0x58)
const FOND_HAUT := Color8(0x52, 0x3D, 0x64)
const LIBELLE_HAUT := Color8(0x6E, 0x51, 0x91)
const LIBELLE_HAUT_INACTIF := Color8(0x5E, 0x48, 0x78)   # à l'œil : ligne du vecteur hors service, un ton plus sombre
const CASE_TEXTE := Color8(0x70, 0x67, 0x78)
const TITRE_FENETRE := Color8(0x84, 0x82, 0x87)
const CORPS_FENETRE := Color8(0x32, 0x26, 0x3A)
const BOUTON := Color8(64, 44, 70)
const BOUTON_ENCLENCHE := Color8(88, 68, 98)               # à l'œil : un ton plus clair
const FOND_MENU := Color8(36, 25, 38)
const CASE_MENU := Color8(60, 48, 76)                     # figure UG 2-7 à ×12 : moyenne d'une case
const CHOISI_MENU := Color8(157, 130, 178)
const BOUTON_FENETRE := Color8(0x6A, 0x60, 0x72)           # à l'œil : gris-mauve des cases, sans violet saturé
const BOUTON_FENETRE_ACTIF := Color8(0x8C, 0x82, 0x96)
const GRAPHE := Color8(21, 11, 72)
const VERT := Color8(12, 202, 15)
const LIBELLE := Color8(160, 164, 173)
const FILET_SOMBRE := Color8(25, 18, 30)
const FILET_CLAIR := Color8(112, 98, 126)
const ROUGE := Color8(220, 50, 50)
const ORANGE := Color8(235, 125, 54)                      # CURSR de la S-52 (données invalides, Overscale, outils)
const JAUNE := Color8(255, 255, 60)
const BLANC := Color(1, 1, 1)
const TAILLE := 13
const TAILLE_PETITE := 11
const LARGEUR_MENU := 103.0                 # Show Menu : une colonne du Main Menu (LARGEUR_MAIN_MENU / 2)
## Panneau CID : environ 20 % de la largeur (figure UG 2-7), borné (px). ESTIME.
const PART_CID := 0.2
const CID_MIN := 250.0
const CID_MAX := 340.0
const H_ONGLETS := 16.0
## Pages du CID (UG 12-6 à 12-9 ; Route : étape 3).
const PAGES := [["default", "Default"], ["docking", "Docking"], ["environment", "Environment"], ["route", "Route"],
		["sea", "Sea"]]
const ROT_STABLE := 0.5
const HISTORIQUE_PROFONDEUR := 600.0
const PAS_PROFONDEUR := 5.0
const PROFONDEUR_GRAPHE := 50.0
const MOIS := ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
## Main Menu : entrée, [sous-entrée, fonction] (UG 9-1, 4-67, 5-1, 6-1, 8-1 ; Temp Route, File Import/Export, Line Of
## Position, Parallel Cursor absents). Ordre de la grille de la figure UG 2-7 (Targets, Alerts, Routes, Sensors, NAV
## Tools, Charts, System, Brilliance, Help), sans les rubriques vides ici : System, Help. Sensors : dossiers de la
## figure UG 6-1 (poste/ecdis/capteurs_ecdis.gd) ; NAV Tools dans l'ordre du ch. 5 (UG 5-1).
const SOUS_MENUS := [["Targets", [["Selected Target", "cible"], ["Multiple Targets", "liste"], ["AIS Display", "ais"],
		["Limits and Settings", "limites"]]], ["Alerts", [["Alerts", "alertes"], ["Mute Settings", "sourdine"]]],
		["Routes", [["Monitor Route", "monitor"], ["ETA Calculator", "eta"], ["Route ETA", "route_eta"],
		["Required Speed", "vitesse_requise"], ["Edit Route", "edit"], ["Route Status", "statut"],
		["Route Display Settings", "affichage_route"]]],
		["Sensors", [["Heading", "capteur:heading"], ["STW", "capteur:stw"], ["COG", "capteur:cog"], ["SOG", "capteur:sog"],
		["Position", "capteur:position"], ["Depth Below Keel", "capteur:depth"], ["Set and Drift", "capteur:set_drift"],
		["Rate of Turn", "capteur:rot"], ["Date and Time", "capteur:date_time"], ["Wind", "capteur:wind"]]],
		["NAV Tools", [["Parallel Index Lines", "pi"], ["Clearing Lines", "degagement"],
		["Ownship History", "historique"], ["Distance Line", "distance"], ["Display Settings", "display"],
		["Man Overboard", "mob"]]],
		["Charts", [["Settings", "chart"], ["Chart Query", "requete"], ["Chart Dangers", "dangers"]]],
		["Brilliance", [["Day Night Modes", "brilliance"]]]]
## Main Menu (figure UG 2-7, rendue à ×12) : largeur, hauteur d'une case (px), délai de fermeture après le départ du
## curseur (ms). ESTIME : mesures sur la figure ramenée à un écran de 1 920 px ; délai choisi.
const LARGEUR_MAIN_MENU := 208.0
const H_CASE_MENU := 21.0
const DELAI_MENU := 600
## Couleurs relevées sur la figure (moyennes ; texte flou à cette résolution, gris clair ESTIME) : bandes des titres,
## texte des rubriques, filet clair du relief.
const BANDE_MENU := Color8(32, 26, 33)
const TEXTE_MENU := Color8(205, 204, 212)
const RELIEF_MENU := Color8(92, 78, 108)
const PAS_TRAME := 12.0
const TIRET_TRAME := 2.0
const VIDE_TRAME := 4.0
const LONGUEURS_BARRE: Array[float] = [0.1, 1.0, 10.0, 100.0]
## Cibles : limites CPA (NM) et TCPA (min) par défaut de la note (UG 65900012 10-55 : 2 NM, 12 min) ; bornes UG 9-38
## (0,1 à 20 NM, 1 à 99 min). La notice ECDIS-E donne 0,2 NM et 10 min (question ouverte).
const LIMITE_CPA_DEFAUT := 2.0
const LIMITE_TCPA_DEFAUT := 12.0
## Symboles AIS (mm, ESTIME d'après les symboles AIS de la S-52 : triangle activé plus grand que le dormant), ligne de
## cap au-delà de la pointe, carré de sélection (côté), rayon de prise au clic (px).
const TRIANGLE_ACTIF_MM := Vector2(7.0, 4.0)
const TRIANGLE_DORMANT_MM := Vector2(4.5, 2.6)
const LIGNE_CAP_MM := 7.0
const CARRE_SELECTION_MM := 9.0
const PRISE_CIBLE := 14.0
const CIBLES_LISTE_MAX := 8                  # Multiple Targets : huit cibles (UG 9-17)
## ERBL : VRM par défaut 2,5 et 4,5 NM, EBL à 5° de part et d'autre du cap (UG 10-2, 10-7) ; tirets (px, ESTIME) :
## ERBL 1 et 2 de rapports différents, VRM en tirets longs.
const VRM_DEFAUT: Array[float] = [2.5, 4.5]
const EBL_DEFAUT: Array[float] = [5.0, -5.0]
const TIRETS_EBL := [[10.0, 5.0], [4.0, 4.0]]
const TIRETS_VRM := [[16.0, 6.0], [8.0, 6.0]]
const VRM_MAX := 96.0                         # NM, ESTIME
## Chart Query : rayon de recherche (px, ESTIME : « Small », UG 4-70) ; Query On repasse à Off après 15 s (UG 4-69).
const RAYON_REQUETE := 10.0
const REQUETE_MS := 15000
## Types (ITU-R M.1371-5, tableau 53) et statuts de navigation, libellés de la fiche.
const STATUTS := ["Under way using engine", "At anchor", "Not under command", "Restricted manoeuvrability",
		"Constrained by draught", "Moored", "Aground", "Engaged in fishing", "Under way sailing", "Reserved", "Reserved",
		"Towing astern", "Pushing ahead / towing alongside", "Reserved", "AIS-SART active", "Not defined"]
## Menu contextuel de la carte (UG 2-12).
enum {CTX_DORMIR, CTX_ERBL, CTX_DECENTRER, CTX_PAN, CTX_ZOOM, CTX_CENTRE, CTX_REQUETE, CTX_DEBUT_LIGNE, CTX_FIN_LIGNE}

## Posé par le poste avant l'ajout à l'arbre.
var essai := ""                        # --ecdis-essai

## Réglages (gardés).
var nord_en_haut := true
var auto := true
var denominateur := ECHELLE_DEFAUT
var vecteur_fond := true
var duree_vecteur := DUREE_VECTEUR_DEFAUT
var graduations := true
var trace_active := true
var duree_trace := DUREE_TRACE_DEFAUT
var silhouettes := true
var intervalle := Manoeuvre.INTERVALLE_DEFAUT
var duree_prediction := Manoeuvre.DUREE_DEFAUT
var vecteur_courbe := false
var palette := 0
var couches := CarteS57.STANDARD
var scamin := true
var quatre_teintes := true
var noms := true
var feux := true
var echelle_texte := 1.0
var profondeurs := DEFAUTS_PROFONDEURS.duplicate()
var limite_cpa := LIMITE_CPA_DEFAUT          # NM
var limite_tcpa := LIMITE_TCPA_DEFAUT        # min
var ais_entree := true                       # AIS Display : Enable Input
var dormantes := true                        # AIS Display : cibles dormantes montrées
var activer_auto := true                     # AIS Display : Activate on CPA/TCPA/BCR
var tri := "cpa"                             # Multiple Targets : cpa, tcpa, range

var carte: CarteS57
var _zone_carte: Control
var _dessus: Control
var _couche_routes: Control
var _barres: Control
var _cv: CanvasItem                          # toile des aides au dessin des barres et du CID
var _lp := 0.0                               # largeur du panneau en cours de dessin
var _menu: PanelContainer
var _fenetre: PanelContainer                 # fenêtre des réglages (chart, display, brilliance, ais, limites)
var _f_curseur: PanelContainer
var _f_cible: PanelContainer
var _f_liste: PanelContainer
var _f_distance: PanelContainer
var _f_requete: PanelContainer
var _f_docking: PanelContainer
var _fenetres: Array[PanelContainer] = []
var _valeurs_curseur: Array[Label] = []
var _valeurs_fiche := {}                     # clé → Label
var _liste_lignes: GridContainer
var _distance_lignes: VBoxContainer
var _requete_liste: ItemList
var _requete_texte: Label
var _requete_bouton: Button
var _fenetres_placees := false
var _titre_sous_menu: Label
var _liste_sous_menu: VBoxContainer
var _boutons_menu := {}
var _titre_fenetre: Label
var _corps_fenetre: VBoxContainer
var _fonction := ""
var _contexte: PopupMenu
var _liste_presentation: PopupMenu
var _liste_cid: PopupMenu
var _confirmation: ConfirmationDialog
var _theme := Theme.new()
var _theme_popups := Theme.new()
var _police := SystemFont.new()
var _police_grasse := SystemFont.new()
var _etiquette_securite: Label
var _huds := {}                              # genre → HudEcdis
var _routes := RoutesEcdis.new()             # routes : préparation, suivi, dessin, page CID Route
var _alertes := AlertesEcdis.new()           # étape 4 : alertes, indicateur, fenêtre Alerts, buzzer
var _veille := VeilleEcdis.new()             # étape 4 : Chart Dangers (Safety Checking), Crossing Safety Contour
var _capteurs := CapteursEcdis.new()         # étape 5 : menu Sensors, sources, estime, traces des capteurs
var _lignes := LignesEcdis.new()             # étape 5 : Parallel Index Lines, Clearing Lines
var _historique := HistoriqueEcdis.new()     # étape 5 : Ownship History, Event Marks, Man Overboard
var _interpolateur := Interpolateur.new()    # pose du navire tel que le voient les sources de l'ECDIS
var _heure_pose_max := INF
var _vecteur_force := false                 # stabilisation eau imposée par la position invalide (non gardée)
var _fenetre_menu: Control = null            # dernière fenêtre ouverte depuis le menu, à sa place (UG 2-11)
var _dangereuses_avant := {}                 # MMSI dangereuses et perdues au relevé précédent (alerte rouverte)
var _perdues_avant := {}
var _alertes_avant := {}
var _navire_alertes := ""                    # navire/modèle des alertes suivies
var _capteurs_vus := {}                    # données de navigation déjà reçues valides (alertes de capteur)
var _texte_indicateur := ""
var _phase_barres := false
var _essai_acquitter := INF                  # --ecdis-essai acquitter=<heure> : tout acquitter à cette heure

var _zone: Protocole.Zone = null
var _description: Protocole.DescriptionNavire = null
var _propre: Protocole.EtatNavire = null
var _mesure: Protocole.EtatNavire = null
var _pose: Interpolateur.Pose = null
var _hors_ligne := false
var _heure := NAN
var _heure_etat := NAN
var _exercice := ""
var _trace := PackedVector3Array()
var _centre := Vector2.ZERO
var _rotation := 0.0
var _libre := false
var _cadre := false
var _mode := ""
var _souris := Vector2(-1, -1)
var _survol := ""
var _zones := {}
var _rect_haut := Rect2()
var _bas_visible := true  # Lower Toolbar toujours affichée (ETDEL, 15/11/2026), et non surgissante (UG 2-12)
var _menu_ms := 0
var _menu_tenu := false                     # Main Menu ouvert d'un clic sur Show Menu (tactile)
var _rubrique := ""                         # rubrique choisie du Main Menu
var _fonction_menu := ""                    # dernière fonction ouverte depuis le menu
var _reglage := ""                           # duree, ebl0, vrm0, ebl1, vrm1 : valeur réglée à la souris
var _reglage_avant := 0.0
var _reglage_base := 0.0
var _x_reglage := 0.0
var _base_tenue := false
var _carte_tenue := false
var _cap_vu_ms := 0
var _essai_cup := false
var _cid := true
var _page := "default"
var _l_panneau := 0.0
var _profondeurs_hist := PackedVector2Array()
## Cibles AIS analysées au dernier état ; MMSI activés, choisi, numéros attribués.
var _cibles: Array[Dictionary] = []
var _activees := {}
var _choisie := 0
var _numeros := {}
var _numero_suivant := 1
var _liste_ms := 0
var _liste_mmsi := PackedInt64Array([-1])     # suite des MMSI des lignes de Multiple Targets
## ERBL : allumé, relèvement vrai (rad), VRM (NM).
var _erbl_on: Array[bool] = [false, false]
var _ebl: Array[float] = [NAN, NAN]
var _vrm: Array[float] = [2.5, 4.5]
## Distance Line : points (n, e du plan).
var _distance := PackedVector2Array()
## Chart Query : résultats, objet choisi, mode Query On.
var _requete: Array[Dictionary] = []
var _requete_bord := PackedVector2Array()
var _requete_on := false
var _requete_ms := 0
var _essai_activer := PackedStringArray()
var _essai_choisir := ""
var _essai_journal := false
var _essai_points := ""
var _journal_ms := 0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if OS.is_debug_build():
		CiblesAis.controler()
		CalculsEcdis.controler()
		RouteEcdis.controler()
		DangersEcdis.controler()
		AlertesEcdis.controler()
	# ESTIME : police sans empattement, comme les écritures du VisionMaster.
	_police.font_names = PackedStringArray(["Arial", "Segoe UI", "Liberation Sans", "sans-serif"])
	_police_grasse.font_names = _police.font_names
	_police_grasse.font_weight = 700
	_remplir_theme(_theme, 1.0)
	_remplir_theme(_theme_popups, 1.0)
	_zone_carte = Control.new()
	_zone_carte.name = "ZoneCarte"
	_zone_carte.clip_contents = true
	_zone_carte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_zone_carte)
	carte = CarteS57.new()
	carte.name = "CarteS57"
	carte.carte = self
	carte.garder_reglages = false
	carte.canevas = false
	carte.mention_discrete = true
	carte.marge_mention_bas = H_BAS           # Lower Toolbar toujours affichée : la mention passe au-dessus
	carte.avant_mentions = _dessiner_trame
	carte.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_zone_carte.add_child(carte)
	carte.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Routes : couche à part, redessinée au changement de vue ou de route seulement (pas à chaque image).
	_couche_routes = Control.new()
	_couche_routes.name = "Routes"
	_couche_routes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_zone_carte.add_child(_couche_routes)
	_couche_routes.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_couche_routes.draw.connect(func() -> void:
		if not _carte_tenue:
			_routes.dessiner(_couche_routes, vue_ecran()))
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
	_construire_fenetres()
	_routes.e = self
	_routes.construire()
	_alertes.e = self
	_alertes.construire()
	_veille.e = self
	_veille.construire()
	_capteurs.e = self
	_capteurs.construire()
	_lignes.e = self
	_lignes.construire()
	_historique.e = self
	_historique.construire()
	_contexte = _liste([], _choisir_contexte)
	_liste_presentation = _liste(["N UP", "C UP"], func(i: int) -> void: _presenter(i == 0))
	_liste_cid = _liste([], _choisir_cid)
	_confirmation = ConfirmationDialog.new()
	_confirmation.theme = _theme_popups
	_confirmation.title = "Day Night Modes"
	_confirmation.dialog_text = "Select Night mode?"
	_confirmation.confirmed.connect(func() -> void: _choisir_palette(2, true))
	_confirmation.canceled.connect(func() -> void:
		if _fonction == "brilliance" and _fenetre.visible:
			_ouvrir_fonction("brilliance"))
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
	liste.theme = _theme_popups
	for i in elements.size():
		liste.add_item(elements[i], i)
	liste.id_pressed.connect(choix)
	add_child(liste)
	return liste


func _placer() -> void:
	if _zone_carte == null:
		return
	_l_panneau = clampf(size.x * PART_CID, CID_MIN, CID_MAX) if _cid else 0.0
	_zone_carte.position = Vector2(_l_panneau, 0.0)
	_zone_carte.size = Vector2(maxf(size.x - _l_panneau, 1.0), maxf(size.y, 1.0))
	_placer_fenetres()
	_vue_changee()


func _redessiner_barres() -> void:
	if _barres != null:
		_barres.queue_redraw()


# --- Interface du poste ----------------------------------------------------------------------------------------------

func afficher_zone(zone: Protocole.Zone) -> void:
	if _zone == null or _zone.nom != zone.nom:
		_cadre = false
	_zone = zone
	carte.afficher_zone(zone)
	_routes.recalculer()


func ajouter_rendu(nom_zone: String, chemin: String, donnees: Dictionary) -> void:
	carte.ajouter_rendu(nom_zone, chemin, donnees)


func afficher_description(description: Protocole.DescriptionNavire) -> void:
	# Autre navire (ou autre modèle sous le même nom) : ses acquittements ne valent plus (comme conning_onglets.gd).
	var navire := "%s/%s" % [description.nom, description.modele] if description != null else ""
	if navire != _navire_alertes and not _navire_alertes.is_empty():
		_alertes.oublier()
	_navire_alertes = navire
	_description = description
	_routes.recalculer()


## État de la carte (navire propre tel que le donnent ses instruments : etat_carte_mesure du poste) et navire du flux
## (mesures, instruments en service, messages AIS reçus) ; null : aucun. Fenêtre hors du rôle ECDIS : rien ne tourne.
## Étape 5 : l'ECDIS voit le navire par ses propres sources (menu Sensors, estime : poste/ecdis/capteurs_ecdis.gd) ; carte et
## pose (interpolateur propre à l'ECDIS) en découlent, l'état de carte du poste (GPS et gyro de la place) n'est pas lu.
func recevoir_etat(etat_carte: Protocole.Etat, navire: Protocole.EtatNavire) -> void:
	if not is_visible_in_tree():
		return
	if str(etat_carte.exercice) != _exercice:
		# Nouvel exercice : trace, historiques, estime, traces des capteurs, pose, MOB et Event Marks repartent de zéro (les
		# sources choisies restent : même séance) ; au premier état (exercice encore inconnu), les acquittements reçus à
		# l'embarquement (etat_acquittements, avant le premier état) sont gardés : le suivi des alarmes oublie lui-même un
		# exercice qui change (alarmes_partagees.gd, regler_pas).
		var premier := _exercice.is_empty()
		_exercice = str(etat_carte.exercice)
		_trace.clear()
		_profondeurs_hist.clear()
		_capteurs.nouvel_exercice()
		_capteurs_vus.clear()                    # alertes de capteur : on attend la première phrase de l'exercice
		_interpolateur.vider()
		_heure_pose_max = INF
		_pose = null
		_historique.oublier()
		if not premier:
			_alertes.oublier_entrees()
			_veille.oublier()
	var invalide_avant := _capteurs.position_invalide
	if etat_carte.flux == Protocole.INSTRUMENTS_FLUX:
		_mesure = _capteurs.assembler(navire, etat_carte.heure) if navire != null else null
		etat_carte = _capteurs.etat_carte(etat_carte, _mesure)
	else:
		_mesure = navire                         # vérité (mode labo, tout-en-un) : état reçu tel quel (règle 4)
	if _capteurs.position_invalide and not invalide_avant and vecteur_fond:
		# Position invalide : stabilisation eau (UG 6-8), sans changer le réglage gardé.
		vecteur_fond = false
		_vecteur_force = true
	_hors_ligne = false
	_alertes.suivi.regler_pas(etat_carte.exercice, etat_carte.pas)
	var propre := etat_carte.navire(navire.nom) if navire != null else null
	_propre = propre if propre != null and Carte2D.position_connue(propre) else null
	if _propre != null:
		_interpolateur.ajouter(_propre, etat_carte.heure, etat_carte.pause, etat_carte.acceleration,
				Time.get_ticks_usec() / 1e6)
		_heure_pose_max = etat_carte.heure + Interpolateur.EXTRAPOLATION_MAX * (0.0 if etat_carte.pause
				else etat_carte.acceleration)
	elif navire != null:
		_interpolateur.vider()
		_heure_pose_max = INF
		_pose = null
	if _cap_valide():
		_cap_vu_ms = Time.get_ticks_msec()
	_heure_etat = etat_carte.heure
	var d := navire.sondes[0] if navire != null and navire.sondes.size() > 0 else NAN
	var h := etat_carte.heure
	if not _profondeurs_hist.is_empty() and h < _profondeurs_hist[-1].x:
		_profondeurs_hist.clear()
	if is_finite(d) and (_profondeurs_hist.is_empty() or h - _profondeurs_hist[-1].x >= PAS_PROFONDEUR):
		_profondeurs_hist.append(Vector2(h, d))
		while _profondeurs_hist.size() > 1 and h - _profondeurs_hist[0].x > HISTORIQUE_PROFONDEUR:
			_profondeurs_hist.remove_at(0)
	_analyser_cibles()
	_maj_fenetres_cibles()
	_routes.maj_etat()
	_veille.maj_etat()
	_lignes.maj_etat()
	_historique.maj_etat()
	_relever_alertes()
	_maj_huds()
	_redessiner_barres()
	if _f_docking != null and _f_docking.visible:
		_f_docking.queue_redraw()
		for enfant in _f_docking.find_children("*", "Control", true, false):
			(enfant as Control).queue_redraw()


## Pose du poste (GPS et gyro de la place) : sans effet, l'ECDIS a sa pose (_poser, sur ses sources).
func poser_navire(_pose_poste: Interpolateur.Pose, _heure_poste: float) -> void:
	pass


func _poser(pose: Interpolateur.Pose, heure: float) -> void:
	_pose = pose
	_heure = heure
	if trace_active and is_finite(heure) and (_trace.is_empty() or heure - _trace[-1].z >= PAS_TRACE
			or heure < _trace[-1].z):
		if not _trace.is_empty() and heure < _trace[-1].z:
			_trace.clear()
		_trace.append(Vector3(pose.n, pose.e, heure))
		var plus_vieille := heure - DUREES_TRACE[-1] * 60.0
		var garder := _premier_point(plus_vieille)
		if garder > 0:
			_trace = _trace.slice(garder)
	if not _cadre and size.x > 0.0:
		_cadre = true
		_centrer()
	_dessus.queue_redraw()


## Place du poste sans position : sans effet (l'ECDIS juge sur ses sources, estime comprise).
func oublier_pose() -> void:
	pass


## Plus d'état publié (connexion perdue) : le navire reste à sa dernière place connue, orange, sans vecteur ni
## prédicteur ; plus de cible.
func oublier_etat() -> void:
	_hors_ligne = true
	_mesure = null
	_cibles.clear()
	_dessus.queue_redraw()
	_redessiner_barres()


func nouvelle_session() -> void:
	_trace.clear()
	_profondeurs_hist.clear()
	_pose = null
	_propre = null
	_mesure = null
	_hors_ligne = false
	_cadre = false
	_cibles.clear()
	_activees.clear()
	_numeros.clear()
	_numero_suivant = 1
	_choisie = 0
	_distance.clear()
	_maj_distance()
	_liste_mmsi = PackedInt64Array([-1])
	_alertes.oublier_entrees()                # acquittements du navire gardés (arrivent avant ou après ce point)
	_veille.oublier()
	_dangereuses_avant.clear()
	_perdues_avant.clear()
	_capteurs_vus.clear()
	_capteurs.oublier()                       # sources de la place à chaque séance (§ 6.8)
	_interpolateur.vider()
	_heure_pose_max = INF
	_historique.oublier()


## Acquittement d'une alerte venu du poste : envoi au serveur (Callable(code) -> int), acquittements du navire reçus.
func regler_envoi_acquittement(envoyer: Callable) -> void:
	_alertes.suivi.envoyer = envoyer


## Période des états du serveur (bienvenue) : retard de l'interpolateur de l'ECDIS, comme celui du poste.
func regler_periode_etats(periode: float) -> void:
	_interpolateur.periode_etats = periode


func afficher_acquittements(acquittements: Dictionary) -> void:
	_alertes.suivi.recevoir(acquittements)
	_redessiner_barres()


# --- Alertes (étape 4, poste/ecdis/alertes_ecdis.gd) ------------------------------------------------------------------

## Alertes du moment, relevées à chaque état : capteurs (UG 7-10 : capteurs de la navigation, Alarm), cibles
## (CPA/TCPA Limit, Lost Target : une cible nouvelle rouvre l'alerte), Chart Dangers et Crossing Safety Contour, route
## surveillée, Long Mute Length.
func _relever_alertes() -> void:
	var a := {}
	if _mesure != null:
		# Donnée inutilisable : capteur hors service, ou mesure perdue après avoir été reçue (au démarrage, l'ECDIS attend
		# la première phrase du capteur). Étape 5 : sources de l'ECDIS ; position : estimée jusqu'à DELAI_DR s, puis
		# inutilisable (UG 6-8, capteurs_ecdis.gd).
		var cog_attendu := not (is_finite(_mesure.vitesse_fond) and _mesure.vitesse_fond < COG_MIN)
		if _capteurs.position_invalide:
			a["position_unusable"] = {"details": "Source: %s." % _nom_source(Protocole.INSTRUMENT_GPS, "GPS")}
		for c: Array in [["true_heading_unusable", is_finite(_mesure.cap_vrai), Protocole.INSTRUMENT_GYRO, "Gyro"],
				["speed_over_ground_unusable", is_finite(_mesure.vitesse_fond), "sog", "GPS"],
				["course_over_ground_unusable", is_finite(_mesure.route_fond) or not cog_attendu, "cog", "GPS"]]:
			if bool(c[1]):
				_capteurs_vus[c[0]] = true
			elif _absent(c[2]) or _capteurs_vus.has(c[0]):
				a[c[0]] = {"details": "Source: %s." % _nom_source(c[2], c[3])}
		a.merge(_capteurs.alertes(_mesure))
	a.merge(_lignes.alertes())
	a.merge(_historique.alertes())
	var dangereuses := {}
	var perdues := {}
	for c in _cibles:
		var mmsi := int(c["mmsi"])
		if bool(c["dangereuse"]):
			dangereuses[mmsi] = true
		if bool(c["perdue"]) and _activees.has(mmsi):
			perdues[mmsi] = true
	if not dangereuses.is_empty():
		a["cpa_tcpa_limit"] = {"details": _noms_cibles(dangereuses),
				"nouveau": dangereuses.keys().any(func(m: int) -> bool: return not _dangereuses_avant.has(m))}
	if not perdues.is_empty():
		a["lost_target"] = {"details": _noms_cibles(perdues),
				"nouveau": perdues.keys().any(func(m: int) -> bool: return not _perdues_avant.has(m))}
	_dangereuses_avant = dangereuses
	_perdues_avant = perdues
	a.merge(_veille.alertes())
	a.merge(_routes.alertes())
	if _alertes.sourdine_longue():
		a["long_mute_length"] = {"details": "Unlimited" if _alertes.sourdine_illimitee else "%d min" % int(_alertes.duree_sourdine)}
	_alertes.relever(a)
	if _essai_acquitter < 0.0 and is_finite(_heure_etat):
		_essai_acquitter = _heure_etat - _essai_acquitter
	if is_finite(_essai_acquitter) and is_finite(_heure_etat) and _heure_etat >= _essai_acquitter:
		_essai_acquitter = INF
		for l in _alertes.liste():
			_alertes.acquitter(str(l["nom"]))
		print("PHILEAS ECDIS essai : alertes acquittées h=%.1f" % _heure_etat)
	if not essai.is_empty():
		for nom: String in a:
			if not _alertes_avant.has(nom):
				print("PHILEAS ECDIS alerte %s h=%.1f lat=%.7f lon=%.7f n=%.1f e=%.1f sog=%.2f details=\"%s\"" % [nom,
						_heure_etat, _mesure.lat if _mesure != null else NAN, _mesure.lon if _mesure != null else NAN,
						_mesure.n if _mesure != null else NAN, _mesure.e if _mesure != null else NAN,
						_mesure.vitesse_fond / NOEUD if _mesure != null else NAN, str(a[nom].get("details", ""))])
		var ind := _alertes.etat_indicateur()
		var texte := "%s|%s" % [ind["texte"], "acq" if bool(ind["acquittee"]) else "clignote"]
		if texte != _texte_indicateur:
			_texte_indicateur = texte
			print("PHILEAS ECDIS indicateur h=%.1f : %s" % [_heure_etat, texte])
	_alertes_avant = a


func _noms_cibles(mmsis: Dictionary) -> String:
	var noms := PackedStringArray()
	for c in _cibles:
		if mmsis.has(int(c["mmsi"])):
			noms.append(str(c["nom"]) if not str(c["nom"]).is_empty() else str(c["mmsi"]))
	return ", ".join(noms)


## Indice du premier point de la trace d'heure ≥ `heure` (recherche par dichotomie).
func _premier_point(heure: float) -> int:
	var bas := 0
	var haut := _trace.size()
	while bas < haut:
		var m := (bas + haut) >> 1
		if _trace[m].z < heure:
			bas = m + 1
		else:
			haut = m
	return bas


# --- Hôte du rendu S-57 ----------------------------------------------------------------------------------------------

func vue_ecran() -> Transform2D:
	return Transform2D(_rotation, Vector2(echelle_px_par_m(), echelle_px_par_m()), 0.0, _zone_carte.size * 0.5) \
			* Transform2D(0.0, -_centre)


func echelle_px_par_m() -> float:
	return 1.0 / (denominateur * CarteS57.TAILLE_PIXEL_M)


func _vue_changee() -> void:
	if carte != null:
		carte.queue_redraw()
	if _dessus != null:
		_dessus.queue_redraw()
	if _couche_routes != null:
		_couche_routes.queue_redraw()
	if _historique.couche != null:
		_historique.couche.queue_redraw()


# --- Boucle ----------------------------------------------------------------------------------------------------------

func _process(_delta: float) -> void:
	var pose := _interpolateur.pose(Time.get_ticks_usec() / 1e6)
	if pose != null:
		_poser(pose, minf(_interpolateur.heure_affichee(), _heure_pose_max))
	if auto and _pose != null:
		var d := carte.echelle_au_point(Repere.point_carte(_pose.n, _pose.e))
		if d > 0.0 and d != denominateur:
			_changer_echelle(d)
	if _essai_cup and _pose != null and _cap_valide():
		_essai_cup = false
		_presenter(false)
	if not _essai_points.is_empty() and _pose != null:
		_poser_essai_points()
	if not nord_en_haut and Time.get_ticks_msec() - _cap_vu_ms > CAP_PERDU_MS:
		_presenter(true)
	_suivre_tm()
	if _requete_on and Time.get_ticks_msec() - _requete_ms > REQUETE_MS:
		_requete_on = false                    # Query On repasse à Off (UG 4-69)
		_maj_bouton_requete()
	_souris = get_local_mouse_position()
	var survol := _zone_sous(_souris) if Rect2(Vector2.ZERO, size).has_point(_souris) else ""
	if survol != _survol:
		_survol = survol
		_redessiner_barres()
		_dessus.queue_redraw()
	if _survol == "menu" and not _menu.visible:
		_menu.visible = true                   # survol de Show Menu (UG 2-7)
		_menu_ms = Time.get_ticks_msec()
		_maj_entrees_menu()
	_suivre_menu()
	for f in _fenetres:
		if f.visible and (f.position.x + f.size.x > size.x or f.position.y + f.size.y > size.y):
			# Fenêtre agrandie (contenu refait) : gardée dans l'écran, calée à droite ou en bas.
			f.position = Vector2(clampf(f.position.x, 0.0, maxf(size.x - f.size.x - 2.0, 0.0)),
					clampf(f.position.y, 0.0, maxf(size.y - f.size.y - 2.0, 0.0)))
	if _f_curseur.visible:
		var lignes := _textes_curseur()
		for i in lignes.size():
			_valeurs_curseur[i].text = lignes[i]
	_alertes.maj()
	var phase := AlertesEcdis.clignote()
	if phase != _phase_barres:
		_phase_barres = phase                  # indicateur et icône clignotants
		if bool(_alertes.etat_indicateur()["clignote"]):
			_redessiner_barres()
	if _etiquette_securite != null and is_instance_valid(_etiquette_securite):
		var valeur := carte.isobathe_securite()
		_etiquette_securite.text = "Safety contour shown: %s" % ("%.1f m" % valeur if is_finite(valeur) else "none")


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


func _route_vraie() -> float:
	if _mesure != null and is_finite(_mesure.route_fond) and _mesure.vitesse_fond >= COG_MIN:
		return _mesure.route_fond
	if _mesure != null and is_finite(_mesure.cap_vrai):
		return _mesure.cap_vrai
	return 0.0


func _convergence() -> float:
	if _mesure != null and is_finite(_mesure.cap_vrai) and is_finite(_mesure.cap_grille):
		return _mesure.convergence()
	if _mesure != null and _zone != null and is_finite(_mesure.lat) and is_finite(_mesure.lon):
		return Geo.convergence(_mesure.lat, _mesure.lon, _zone.centre_lat, _zone.centre_lon)
	return 0.0


func _cap_valide() -> bool:
	return _mesure != null and is_finite(_mesure.cap_vrai)


func _cog_valide() -> bool:
	return _mesure != null and is_finite(_mesure.route_fond) and is_finite(_mesure.vitesse_fond) \
			and _mesure.vitesse_fond >= COG_MIN


func _poser_navire_ecran(ecran: Vector2) -> void:
	if _pose == null:
		return
	var vue := vue_ecran()
	_centre = Repere.point_carte(_pose.n, _pose.e) - vue.basis_xform_inv(ecran - _zone_carte.size * 0.5) \
			/ (echelle_px_par_m() * echelle_px_par_m())
	_vue_changee()


func _centrer() -> void:
	_libre = false
	_mode = ""
	if _pose != null:
		_centre = Repere.point_carte(_pose.n, _pose.e)
	_vue_changee()


func _presenter(nord: bool) -> void:
	if not nord and (not _cap_valide() or _pose == null):
		return
	var ancre := _ancre()
	var point := vue_ecran().affine_inverse() * ancre
	nord_en_haut = nord
	_rotation = 0.0 if nord else -(_mesure.cap_vrai - _convergence())
	_garder_point(point, ancre)
	_redessiner_barres()
	_enregistrer()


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
	_effacer_requete()                        # résultats effacés au changement d'échelle (UG 4-69)
	_redessiner_barres()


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
		var sur_carte := _zone_sous(m.position).is_empty() and _sur_carte(m.position)
		if _routes.glisser(m.position - _zone_carte.position):
			accept_event()
			return
		mouse_default_cursor_shape = Control.CURSOR_ARROW if not sur_carte else (Control.CURSOR_HELP if _requete_on else
				(Control.CURSOR_MOVE if _routes.prise(m.position - _zone_carte.position) else Control.CURSOR_CROSS))
		if _mode == "pan":
			_centre -= vue_ecran().basis_xform_inv(m.relative) / (echelle_px_par_m() * echelle_px_par_m())
			_vue_changee()
		elif not _reglage.is_empty():
			_regler(_reglage_base, m.position.x - _x_reglage)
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
			if not _reglage.is_empty():
				_regler(_valeur_reglee(), sens * _pas_molette())
				_reglage_base = _valeur_reglee()
				_x_reglage = b.position.x
			elif zone == "echelle" or zone == "plus" or zone == "moins" or (zone.is_empty() and _sur_carte(b.position)):
				_echelle_suivante(-sens)
		accept_event()
		return
	if b.button_index == MOUSE_BUTTON_LEFT and not b.pressed:
		_routes.relacher()
		_carte_tenue = false
		if _base_tenue:
			_base_tenue = false
			_appliquer_carte()
		_vue_changee()
		_redessiner_barres()
		accept_event()
		return
	if not b.pressed:
		return
	accept_event()
	_redessiner_barres()
	if _menu_tenu and _menu.visible:
		_basculer_menu()                        # menu tenu (Show Menu recouvert) : un clic hors du menu le ferme
		return
	if not _reglage.is_empty():
		if b.button_index == MOUSE_BUTTON_RIGHT:
			_poser_valeur(_reglage_avant)        # annulé
		_reglage = ""
		_enregistrer()
		return
	if b.button_index == MOUSE_BUTTON_RIGHT:
		match zone:
			"presentation":
				_ouvrir_liste(_liste_presentation, b.position)
			"stnd":
				_ouvrir_fonction("chart")
			"alerte":
				_alertes.ouvrir()                 # clic droit sur l'indicateur : fenêtre Alerts (UG 7-3)
			"":
				if _sur_carte(b.position):
					_ouvrir_contexte(b.position)
		return
	if b.button_index != MOUSE_BUTTON_LEFT:
		return
	if not zone.is_empty():
		_cliquer(zone)
		return
	if not _sur_carte(b.position):
		return
	var dans_carte := b.position - _zone_carte.position
	if _mode == "pan":
		_mode = ""
		return
	if _mode == "decentrer":
		_mode = ""
		_libre = false
		_poser_navire_ecran(dans_carte)
		return
	if _historique.appuyer(dans_carte) or _lignes.appuyer(dans_carte) or _routes.appuyer(dans_carte):
		return
	var mmsi := _cible_sous(dans_carte)
	if mmsi != 0:
		_cliquer_cible(mmsi)
	elif _requete_on:
		_interroger(dans_carte)
	elif _f_distance.visible:
		_ajouter_point_distance(dans_carte)


func _cliquer(zone: String) -> void:
	match zone:
		"hdg":
			vecteur_fond = false
			_vecteur_force = false
		"cog":
			vecteur_fond = true
			_vecteur_force = false
		"duree", "ebl0", "vrm0", "ebl1", "vrm1":
			if zone != "duree" and not _erbl_on[int(zone.right(1))]:
				return
			_reglage = zone
			_reglage_avant = _valeur_reglee()
			_reglage_base = _reglage_avant
			_x_reglage = _souris.x
		"erbl0", "erbl1":
			_basculer_erbl(int(zone.right(1)))
		"presentation":
			_presenter(not nord_en_haut)
		"mouvement", "centre":
			_centrer()
		"echelle":
			auto = not auto
		"plus":
			_echelle_suivante(1)
		"moins":
			_echelle_suivante(-1)
		"base":
			_base_tenue = true
			_appliquer_carte()
		"chart":
			_carte_tenue = true
			_vue_changee()
		"stnd":
			if couches != CarteS57.STANDARD:
				couches = CarteS57.STANDARD
				_appliquer_carte()
		"menu":
			_basculer_menu()
		"curs":
			_basculer(_f_curseur)
		"query":
			if _f_requete.visible:
				_f_requete.visible = false
				_requete_on = false
			else:
				_ouvrir_fonction("requete")
				_requete_on = true
				_requete_ms = Time.get_ticks_msec()
				_maj_bouton_requete()
		"cid":
			_ouvrir_liste_cid()
		"ais":
			_ouvrir_fonction("ais")
		"route":
			_routes.cliquer_bandeau()
		"alerte":
			_alertes.acquitter_indicateur()
		"sourdine":
			_alertes.basculer_sourdine()
		"icone_dangers":
			_ouvrir_fonction("dangers")
		"mob":
			_historique.demarrer_mob(true)        # bouton MOB de l'Upper Toolbar : marque aussitôt à O (UG 5-41)
		"onglet_prec", "onglet_suiv":
			var i := 0
			for k in PAGES.size():
				if PAGES[k][0] == _page:
					i = k
			_page = PAGES[posmod(i + (1 if zone == "onglet_suiv" else -1), PAGES.size())][0]
		_:
			if zone.begins_with("onglet:"):
				_page = zone.get_slice(":", 1)
	_redessiner_barres()
	_enregistrer()


func _ouvrir_contexte(p: Vector2) -> void:
	_contexte.clear()
	_routes.contexte(_contexte, p - _zone_carte.position)
	_lignes.contexte(_contexte, p - _zone_carte.position)
	var mmsi := _cible_sous(p - _zone_carte.position)
	_contexte.set_meta("mmsi", mmsi)
	if mmsi != 0 and _activees.has(mmsi):
		_contexte.add_item("Set to Sleeping", CTX_DORMIR)
	_contexte.add_item("Adjust EBL/VRM1", CTX_ERBL)
	_contexte.add_item("Off-centre Own Ship", CTX_DECENTRER)
	_contexte.add_item("Pan", CTX_PAN)
	_contexte.add_item("Zoom Here", CTX_ZOOM)
	_contexte.add_item("Centre", CTX_CENTRE)
	_contexte.add_item("Query Chart", CTX_REQUETE)
	if _f_distance.visible:
		_contexte.add_item("Place Distance Line Start", CTX_DEBUT_LIGNE)
		_contexte.add_item("Place Distance Line End", CTX_FIN_LIGNE)
	_contexte.reset_size()
	_ouvrir_liste(_contexte, p)


func _choisir_contexte(id: int) -> void:
	var point: Vector2 = _contexte.get_meta("position", _zone_carte.size * 0.5)
	match id:
		CTX_DORMIR:
			_activees.erase(int(_contexte.get_meta("mmsi", 0)))
		CTX_ERBL:
			_regler_erbl_au_point(point)
		CTX_DECENTRER:
			_mode = "decentrer"
		CTX_PAN:
			_mode = "pan"
			_libre = true
		CTX_ZOOM:
			_libre = true
			_centre = vue_ecran().affine_inverse() * point
			_echelle_suivante(-1)
		CTX_CENTRE:
			_centrer()
		CTX_REQUETE:
			_ouvrir_fonction("requete")
			_interroger(point)
		CTX_DEBUT_LIGNE:
			_distance.clear()
			_ajouter_point_distance(point)
		CTX_FIN_LIGNE:
			_ajouter_point_distance(point)
		_:
			if id >= LignesEcdis.CTX_PREMIER:
				_lignes.choisir_contexte(id, point)
			else:
				_routes.choisir_contexte(_contexte, id, point)
	_vue_changee()
	_redessiner_barres()


func _ouvrir_liste(liste: PopupMenu, position_locale: Vector2) -> void:
	liste.set_meta("position", position_locale - _zone_carte.position)
	liste.position = Vector2i(get_screen_transform() * position_locale)
	liste.popup()


## Bouton CID (UG 12-1) : Side Panel, fenêtres Bearing to Wheelover, Docking, Steering Mode & Route Info, HUD widgets.
func _ouvrir_liste_cid() -> void:
	_liste_cid.clear()
	_liste_cid.add_check_item("Side Panel", 0)
	_liste_cid.set_item_checked(0, _cid)
	_liste_cid.add_separator()
	_liste_cid.add_item("Bearing to Wheelover", 2)
	_liste_cid.add_item("Docking", 1)
	_liste_cid.add_item("Steering Mode & Route Info", 3)
	_liste_cid.add_separator("HUD Widgets")
	var i := 4
	for genre: String in HudEcdis.TITRES:
		_liste_cid.add_check_item(HudEcdis.TITRES[genre], i)
		_liste_cid.set_item_checked(_liste_cid.get_item_index(i), _huds.has(genre) and (_huds[genre] as Control).visible)
		i += 1
	_liste_cid.reset_size()
	var r: Rect2 = _zones.get("bas_cid", Rect2(_souris, Vector2.ZERO))
	_ouvrir_liste(_liste_cid, r.position - Vector2(0.0, 150.0))


func _choisir_cid(id: int) -> void:
	match id:
		0:
			_cid = not _cid
			_placer()
		1:
			_basculer(_f_docking)
		2:
			_routes.basculer("btw")
		3:
			_routes.basculer("steering")
		_:
			_basculer_hud(HudEcdis.TITRES.keys()[id - 4])
	_redessiner_barres()
	_enregistrer()


func _sur_carte(p: Vector2) -> bool:
	return p.x >= _l_panneau and not _rect_haut.has_point(p) and not (_bas_visible and p.y >= size.y - H_BAS)


func _zone_sous(p: Vector2) -> String:
	for nom: String in _zones:
		if nom.begins_with("bas_") and not _bas_visible:
			continue
		if (_zones[nom] as Rect2).has_point(p):
			return nom.trim_prefix("bas_")
	return ""


func _valeur_reglee() -> float:
	match _reglage:
		"duree":
			return duree_vecteur
		"ebl0", "ebl1":
			return _ebl[int(_reglage.right(1))]
		"vrm0", "vrm1":
			return _vrm[int(_reglage.right(1))]
	return 0.0


func _pas_molette() -> float:
	if _reglage.begins_with("ebl"):
		return 1.0 * PX_PAR_DEGRE
	if _reglage.begins_with("vrm"):
		return 10.0
	return PX_PAR_MINUTE


## Valeur réglée depuis `base` après `dx` px de déplacement (boule) : durée du vecteur (½ min), EBL (½°), VRM (au pixel
## de la carte).
func _regler(base: float, dx: float) -> void:
	match _reglage:
		"duree":
			_poser_valeur(base + dx / PX_PAR_MINUTE)
		"ebl0", "ebl1":
			_poser_valeur(base + deg_to_rad(dx / PX_PAR_DEGRE))
		"vrm0", "vrm1":
			_poser_valeur(base + dx / (echelle_px_par_m() * MILLE))
	_redessiner_barres()
	_dessus.queue_redraw()


func _poser_valeur(valeur: float) -> void:
	match _reglage:
		"duree":
			duree_vecteur = clampf(roundf(valeur * 2.0) / 2.0, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX)
		"ebl0", "ebl1":
			_ebl[int(_reglage.right(1))] = fposmod(deg_to_rad(roundf(rad_to_deg(valeur) * 2.0) / 2.0), TAU)
		"vrm0", "vrm1":
			_vrm[int(_reglage.right(1))] = clampf(snappedf(valeur, 0.01), 0.0, VRM_MAX)


func _suivre_menu() -> void:
	if not _menu.visible:
		return
	_maj_entrees_menu()                       # fenêtre fermée par son X : entrée éteinte
	# Calé à droite, jusqu'au bas de l'écran, à la place de Show Menu (figure UG 2-7).
	_menu.position = Vector2(size.x - _menu.size.x - 2.0, size.y - _menu.size.y)
	if _menu_tenu:
		return
	var dedans := Rect2(_menu.position, _menu.size).grow(6.0).has_point(_souris) or _survol == "menu"
	var f := _fenetre_de(_fonction_menu)
	if not dedans and f != null and f.visible:
		dedans = Rect2(f.global_position - global_position, f.size).grow(6.0).has_point(_souris)
	if dedans:
		_menu_ms = Time.get_ticks_msec()
	elif Time.get_ticks_msec() - _menu_ms > DELAI_MENU:
		_menu.visible = false


# --- Cibles AIS ------------------------------------------------------------------------------------------------------

## Cibles reçues analysées (UG 9-2 à 9-12) : position estimée depuis le dernier message (COG, SOG ; plan de la zone,
## vitesse ramenée au Nord grille par la convergence au navire propre), distance, relèvement vrai, CPA, TCPA, BCR, BCT
## (propre : GPS, COG et SOG ; étrave à Lpp/2 en avant de O sur le cap gyro), perte, danger, activation d'office.
func _analyser_cibles() -> void:
	_cibles.clear()
	if _mesure == null or _zone == null or not ais_entree:
		return                                  # entrée AIS coupée (UG 9-23) : ni dessin, ni liste, ni fiche
	var maintenant := Horloge.ms()
	var gamma := _convergence()
	var o := Vector2(_mesure.n, _mesure.e)
	var propre_connu := is_finite(o.x) and is_finite(o.y)
	# shortcut: convergence du navire propre pour toutes les cibles (écart Δλ·sin φ : 6 m de CPA à 5 NM dans la zone
	# d'essai) ; à prendre au point de chaque cible quand les zones s'étendront sur plusieurs degrés de longitude.
	var v_propre := _vitesse_grille(_mesure.vitesse_fond, _mesure.route_fond, gamma)
	var etrave := Vector2(cos(_mesure.cap_vrai - gamma), sin(_mesure.cap_vrai - gamma)) if _cap_valide() \
			else Vector2.ZERO
	var avance := _description.Lpp * 0.5 if _description != null and _description.Lpp > 0.0 else 0.0
	for cle: Variant in _mesure.cibles_ais:
		var d: Dictionary = _mesure.cibles_ais[cle]
		if not d.has("recu_ms"):
			continue                        # seulement des données statiques
		var age := (maintenant - int(d["recu_ms"])) / 1000.0
		var lat := CiblesAis.nombre(d, "lat")
		var lon := CiblesAis.nombre(d, "lon")
		if age >= CiblesAis.EFFACEMENT or not is_finite(lat) or not is_finite(lon):
			continue
		var mmsi := int(cle)
		if not _numeros.has(mmsi):
			_numeros[mmsi] = _numero_suivant
			_numero_suivant += 1
		var sog := CiblesAis.nombre(d, "sog")
		var v := _vitesse_grille(sog, CiblesAis.nombre(d, "cog"), gamma)
		var ne := Geo.plan_depuis_wgs84_f64(lat, lon, _zone.centre_lat, _zone.centre_lon)
		var p := Vector2(ne[0], ne[1]) + (v * age if is_finite(v.x) else Vector2.ZERO)
		var cap := CiblesAis.nombre(d, "cap")
		var c := {"mmsi": mmsi, "num": _numeros[mmsi], "nom": str(d.get("nom", "")).strip_edges(), "d": d, "age": age,
				"p": p, "v": v, "cap_g": cap - gamma if is_finite(cap) else NAN,
				"perdue": age > CiblesAis.delai_perte(sog, int(d.get("statut", 15))),
				"dist": NAN, "rlv": NAN, "cpa": NAN, "tcpa": NAN, "bcr": NAN, "bct": NAN, "dangereuse": false}
		if propre_connu:
			var rel := p - o
			c["dist"] = rel.length()
			c["rlv"] = fposmod(atan2(rel.y, rel.x) + gamma, TAU)
			if is_finite(v.x) and is_finite(v_propre.x):
				c.merge(CiblesAis.rapprochement(rel, v_propre, v, etrave, avance), true)
		var tcpa: float = c["tcpa"]
		# Infraction : CPA et TCPA positifs, sous les limites (UG 9-10) ; une cible perdue n'en donne pas (UG 9-7).
		c["dangereuse"] = not bool(c["perdue"]) and is_finite(tcpa) and tcpa > 0.0 \
				and float(c["cpa"]) <= limite_cpa * MILLE and tcpa <= limite_tcpa * 60.0
		if bool(c["dangereuse"]) and activer_auto:
			_activees[mmsi] = true
		for texte in _essai_activer:
			if str(c["nom"]).to_lower().contains(texte) or str(mmsi) == texte:
				_activees[mmsi] = true
		if not _essai_choisir.is_empty() and (str(c["nom"]).to_lower().contains(_essai_choisir) or str(mmsi) == _essai_choisir):
			_essai_choisir = ""
			_choisir(mmsi)
		_cibles.append(c)
	if _essai_journal and Time.get_ticks_msec() - _journal_ms >= 5000:
		_journal_ms = Time.get_ticks_msec()
		_ecrire_journal()


## Vitesse (n, e du plan, m/s) depuis la SOG (m/s) et le COG (rad vrai) ; nulle à l'arrêt sans COG ; NAN sinon.
static func _vitesse_grille(sog: float, cog: float, gamma: float) -> Vector2:
	if is_finite(sog) and is_finite(cog):
		return Vector2(cos(cog - gamma), sin(cog - gamma)) * sog
	if is_finite(sog) and sog < 0.01:
		return Vector2.ZERO
	return Vector2(NAN, NAN)


## --ecdis-essai journal : cibles reçues et calculs, pour le contrôle à la main du CPA et du TCPA.
func _ecrire_journal() -> void:
	var gps := _instrument(Protocole.INSTRUMENT_GPS)
	print("PHILEAS ECDIS propre h=%.1f lat=%.7f lon=%.7f cog=%.3f sog=%.4f montrees=%d" % [_heure_etat,
			float(gps.get("lat", NAN)), float(gps.get("lon", NAN)), rad_to_deg(float(gps.get("cog", NAN))),
			float(gps.get("sog", NAN)) / NOEUD, _cibles_montrees().size()])
	for c in _cibles:
		var d: Dictionary = c["d"]
		print("PHILEAS ECDIS cible %d %s mmsi=%d lat=%.7f lon=%.7f cog=%.2f sog=%.2f age=%.1f etat=%s cpa=%.4f tcpa=%.3f" % [
				int(c["num"]), str(c["nom"]), int(c["mmsi"]), CiblesAis.nombre(d, "lat"), CiblesAis.nombre(d, "lon"),
				rad_to_deg(CiblesAis.nombre(d, "cog")), CiblesAis.nombre(d, "sog") / NOEUD, float(c["age"]), _etat_cible(c),
				float(c["cpa"]) / MILLE, float(c["tcpa"]) / 60.0])


func _etat_cible(c: Dictionary) -> String:
	var mmsi := int(c["mmsi"])
	var etats := PackedStringArray(["activated" if _activees.has(mmsi) else "sleeping"])
	if mmsi == _choisie:
		etats.append("selected")
	if bool(c["dangereuse"]):
		etats.append("dangerous")
	if bool(c["perdue"]):
		etats.append("lost")
	return "+".join(etats)


func _cible(mmsi: int) -> Dictionary:
	for c in _cibles:
		if int(c["mmsi"]) == mmsi:
			return c
	return {}


## Cibles dessinées : conditions de rendu (UG 9-2 : position et cap propres valides, entrée AIS) et filtre des dormantes.
func _cibles_montrees() -> Array[Dictionary]:
	var montrees: Array[Dictionary] = []
	if not ais_entree or _pose == null or _propre == null or not _cap_valide():
		return montrees
	for c in _cibles:
		if dormantes or _activees.has(int(c["mmsi"])):
			montrees.append(c)
	return montrees


## MMSI de la cible dessinée la plus proche du point `p` de la carte (0 : aucune à PRISE_CIBLE px).
func _cible_sous(p: Vector2) -> int:
	var vue := vue_ecran()
	var meilleure := 0
	var ecart := PRISE_CIBLE
	for c in _cibles_montrees():
		var q: Vector2 = c["p"]
		var e := (vue * Repere.point_carte(q.x, q.y)).distance_to(p)
		if e < ecart:
			ecart = e
			meilleure = int(c["mmsi"])
	return meilleure


## Clic sur une cible (UG 9-5) : dormante → activée ; activée → choisie (fiche Selected Target).
func _cliquer_cible(mmsi: int) -> void:
	if not _activees.has(mmsi):
		_activees[mmsi] = true
	else:
		_choisir(mmsi)
	_dessus.queue_redraw()


func _choisir(mmsi: int) -> void:
	_activees[mmsi] = true
	_choisie = mmsi
	_maj_fiche()
	_f_cible.visible = true
	_f_cible.reset_size()


# --- Outils : ERBL, Distance Line, Chart Query ----------------------------------------------------------------------

func _basculer_erbl(i: int) -> void:
	_erbl_on[i] = not _erbl_on[i]
	if _erbl_on[i] and not is_finite(_ebl[i]):
		var cap := _mesure.cap_vrai if _cap_valide() else 0.0
		_ebl[i] = fposmod(cap + deg_to_rad(EBL_DEFAUT[i]), TAU)
	_dessus.queue_redraw()


## Adjust EBL/VRM1 (menu contextuel, UG 10-7) : ERBL 1 allumé, passant par le point (relèvement et distance depuis O).
func _regler_erbl_au_point(point: Vector2) -> void:
	if _pose == null:
		return
	var q := Repere.plan_depuis_carte(vue_ecran().affine_inverse() * point)
	var d := q - Vector2(_pose.n, _pose.e)
	_ebl[0] = fposmod(atan2(d.y, d.x) + _convergence(), TAU)
	_vrm[0] = clampf(snappedf(d.length() / MILLE, 0.01), 0.0, VRM_MAX)
	_erbl_on[0] = true


func _ajouter_point_distance(point: Vector2) -> void:
	_distance.append(Repere.plan_depuis_carte(vue_ecran().affine_inverse() * point))
	_maj_distance()
	_dessus.queue_redraw()


## Relèvement vrai (rad) et distance (m) de a vers b (plan de la zone ; loxodromie confondue avec la droite du plan aux
## distances de la zone : shortcut, à reprendre au-delà de 75 NM, où la notice trace aussi l'orthodromie).
func _relevement(a: Vector2, b: Vector2) -> Vector2:
	var d := b - a
	var gamma := 0.0
	if _zone != null:
		var wgs := Geo.wgs84_depuis_plan_f64(a.x, a.y, _zone.centre_lat, _zone.centre_lon)
		gamma = Geo.convergence(wgs[0], wgs[1], _zone.centre_lat, _zone.centre_lon)
	return Vector2(fposmod(atan2(d.y, d.x) + gamma, TAU), d.length())


func _interroger(point: Vector2) -> void:
	var q := Repere.plan_depuis_carte(vue_ecran().affine_inverse() * point)
	var noms := {}
	for cellule: CarteS57.CelluleRendu in carte.cellules_rendu_dessinees():
		noms[cellule.nom] = true
	var rendus: Array = []
	for rendu: Dictionary in carte.rendus_zone():
		if noms.has(str(rendu.get("cellule", ""))):
			rendus.append(rendu)
	_requete = RequeteS57.chercher(rendus, q, RAYON_REQUETE / echelle_px_par_m())
	_requete_on = false
	_requete_liste.clear()
	for objet in _requete:
		_requete_liste.add_item(RequeteS57.nom_classe(str(objet["c"])))
	_requete_liste.set_meta("point", q)
	if not _requete.is_empty():
		_requete_liste.select(0)
	_choisir_objet(0)
	_maj_bouton_requete()
	_f_requete.visible = true


func _choisir_objet(i: int) -> void:
	_requete_bord = PackedVector2Array()
	if i < 0 or i >= _requete.size():
		_requete_texte.text = "No object found" if _requete_liste.has_meta("point") else ""
		_dessus.queue_redraw()
		return
	var objet := _requete[i]
	if not objet.has("carte"):
		var carte_pts := PackedVector2Array()
		for p in (objet["points"] as PackedVector2Array):
			carte_pts.append(Repere.point_carte(p.x, p.y))
		objet["carte"] = carte_pts
		if str(objet["genre"]) == "surface":
			var couleurs := PackedColorArray()
			couleurs.resize(carte_pts.size())
			couleurs.fill(Color(1, 1, 1, 0.25))
			objet["couleurs"] = couleurs
	if str(objet["genre"]) == "surface":
		for p in RequeteS57.bord(objet["points"], objet["triangles"]):
			_requete_bord.append(Repere.point_carte(p.x, p.y))
	var position_objet: Vector2 = (objet["points"] as PackedVector2Array)[0] if str(objet["genre"]) == "point" \
			else _requete_liste.get_meta("point", Vector2.ZERO)
	var lignes := PackedStringArray([RequeteS57.nom_classe(str(objet["c"]))])
	if _zone != null:
		var wgs := Geo.wgs84_depuis_plan_f64(position_objet.x, position_objet.y, _zone.centre_lat, _zone.centre_lon)
		lignes.append("Position: %s  %s" % [_latitude(wgs[0]), _longitude(wgs[1])])
	lignes.append("Dataset: %s" % str(objet["cellule"]))
	var attributs: Dictionary = objet["a"]
	for cle: String in attributs:
		lignes.append("%s (%s): %s" % [RequeteS57.nom_attribut(cle), cle, str(attributs[cle])])
	_requete_texte.text = "\n".join(lignes)
	_f_requete.reset_size()
	_dessus.queue_redraw()


func _effacer_requete() -> void:
	if _requete.is_empty() and _requete_liste == null:
		return
	_requete.clear()
	_requete_bord = PackedVector2Array()
	if _requete_liste != null:
		_requete_liste.clear()
		_requete_liste.remove_meta("point")
		_requete_texte.text = ""
	if _dessus != null:
		_dessus.queue_redraw()
	if _couche_routes != null:
		_couche_routes.queue_redraw()


func _maj_bouton_requete() -> void:
	if _requete_bouton != null:
		_requete_bouton.text = "Query On" if _requete_on else "Query Off"
		_requete_bouton.set_pressed_no_signal(_requete_on)


# --- Réglages de la carte ------------------------------------------------------------------------------------------

## Réglages en vigueur appliqués au rendu S-57 (sans effet s'ils n'ont pas changé : gardes des setters) et intensité de
## l'interface (Dusk, Night) : modulate des contrôles, thème des listes et dialogues (fenêtres à part).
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
		carte.montrer(categorie, true)
	var k: float = PALETTES[palette][2]
	for element: CanvasItem in [_barres, _menu] + _fenetres + _huds.values():
		if element != null:
			element.modulate = Color(k, k, k)
	_remplir_theme(_theme_popups, k)
	_redessiner_barres()
	_vue_changee()


func _choisir_palette(indice: int, confirme := false) -> void:
	if indice == 2 and not confirme and palette != 2:
		_confirmation.popup_centered()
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
	nord_en_haut = true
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
	limite_cpa = clampf(_lire(f, "limite_cpa", limite_cpa), 0.1, 20.0)
	limite_tcpa = clampf(_lire(f, "limite_tcpa", limite_tcpa), 1.0, 99.0)
	ais_entree = _lire(f, "ais_entree", ais_entree)
	dormantes = _lire(f, "dormantes", dormantes)
	activer_auto = _lire(f, "activer_auto", activer_auto)
	var t_ri: String = _lire(f, "tri", tri)
	tri = t_ri if t_ri in ["cpa", "tcpa", "range"] else "cpa"
	for k in 2:
		_vrm[k] = clampf(_lire(f, "vrm%d" % (k + 1), VRM_DEFAUT[k]), 0.0, VRM_MAX)
	_routes.lire_reglages(f)
	_alertes.lire_reglages(f)
	_veille.lire_reglages(f)
	_lignes.lire_reglages(f)
	_historique.lire_reglages(f)


static func _lire(f: ConfigFile, cle: String, defaut: Variant) -> Variant:
	var valeur: Variant = f.get_value("ecdis", cle, defaut)
	if typeof(defaut) == TYPE_FLOAT and (typeof(valeur) == TYPE_INT or typeof(valeur) == TYPE_FLOAT):
		return float(valeur) if is_finite(float(valeur)) else defaut
	return valeur if typeof(valeur) == typeof(defaut) else defaut


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise() or (not essai.is_empty() and not "garder" in essai.split(",")):
		return                                  # essais : réglages de l'utilisateur intacts, sauf essai « garder »
	var f := ConfigFile.new()
	var valeurs := {"auto": auto, "echelle": denominateur, "vecteur_fond": vecteur_fond or _vecteur_force, "duree_vecteur": duree_vecteur,
			"graduations": graduations, "trace": trace_active, "duree_trace": duree_trace, "silhouettes": silhouettes,
			"intervalle": intervalle, "duree_prediction": duree_prediction, "vecteur_courbe": vecteur_courbe,
			"palette": palette, "couches": couches, "scamin": scamin, "quatre_teintes": quatre_teintes, "noms": noms,
			"feux": feux, "echelle_texte": echelle_texte, "cid": _cid, "page": _page, "limite_cpa": limite_cpa,
			"limite_tcpa": limite_tcpa, "ais_entree": ais_entree, "dormantes": dormantes, "activer_auto": activer_auto,
			"tri": tri, "vrm1": _vrm[0], "vrm2": _vrm[1]}
	for cle: String in profondeurs:
		valeurs["profondeur_" + cle] = profondeurs[cle]
	valeurs.merge(_routes.reglages())
	valeurs.merge(_alertes.reglages())
	valeurs.merge(_veille.reglages())
	valeurs.merge(_lignes.reglages())
	valeurs.merge(_historique.reglages())
	for cle: String in valeurs:
		f.set_value("ecdis", cle, valeurs[cle])
	var erreur := f.save(fichier_reglages)
	if erreur != OK:
		print("PHILEAS réglages de l'ECDIS non enregistrés dans %s (erreur %d)" % [fichier_reglages, erreur])


## --ecdis-essai : « cle=valeur » séparés par « , » : palette=day|dusk|night, presentation=cup, echelle=N (0 : A),
## couches=base|standard|all, quatre=0|1, securite=M, sondes=M, texte=X, bas, menu=<fonction>|charts|targets, garder,
## page=default|docking|environment|route|sea, curseur, cid=0, activer=<nom ou MMSI> (répétable), choisir=<nom ou MMSI>,
## journal (cibles et calculs dans la sortie), ais=0 (Enable Input décoché), erbl (ERBL 1 et 2 allumés), distance (trois points posés autour du
## navire), requete=x:y (Chart Query au point, fractions de la carte), hud=<genre> (répétable), docking ; route_* :
## routes (poste/ecdis/routes_ecdis.gd, essai()) ; étape 4 : acquitter=<heure de simulation, s> (toutes les alertes
## acquittées dans cette fenêtre), lookahead=<N>nm|<N>min, menu=dangers|alertes|sourdine ; avec un essai, alertes et
## indicateur écrits dans la sortie ; étape 5 : menu_fonction=<fonction> (ouverte comme depuis le Main Menu),
## clés de capteurs_ecdis.gd (perte, source_*, place_*), lignes_ecdis.gd (pi, degagement), historique_ecdis.gd (mob,
## evenement, trace_capteur).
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
			"garder":
				_enregistrer.call_deferred()
			"page":
				_page = valeur
			"curseur":
				_basculer(_f_curseur)
			"cid":
				_cid = valeur != "0"
				_placer()
			"activer":
				_essai_activer.append(valeur.to_lower())
			"choisir":
				_essai_choisir = valeur.to_lower()
			"journal":
				_essai_journal = true
			"ais":
				ais_entree = valeur != "0"
			"erbl", "distance":
				_essai_points += cle + ";"
			"requete":
				_essai_points += "requete:%s;" % valeur
			"hud":
				_basculer_hud(valeur)
			"docking":
				_basculer(_f_docking)
			"acquitter":
				# Heure de simulation, ou « +N » : N s après le premier état reçu.
				_essai_acquitter = -valeur.to_float() if valeur.begins_with("+") else valeur.to_float()
			"danger_choisi":
				_veille.essai_choisir = true
			"alerte_details":
				_alertes.essai_details = true
			"groupes":
				_alertes.trier_groupes = true
			"lookahead":
				_veille.en_temps = valeur.ends_with("min")
				if _veille.en_temps:
					_veille.avance_min = valeur.trim_suffix("min").to_float()
				else:
					_veille.avance_nm = valeur.trim_suffix("nm").to_float()
			"menu":
				# Rubrique du Main Menu (« main » : menu seul), menu tenu ouvert ; sinon une fonction.
				var rubrique := ""
				for entree: Array in SOUS_MENUS:
					if str(entree[0]).to_lower().replace(" ", "_") == valeur:
						rubrique = entree[0]
				if not rubrique.is_empty() or valeur == "main":
					_basculer_menu()
					_choisir_sous_menu(rubrique)
				else:
					_ouvrir_fonction(valeur)
			"menu_fonction":
				# Fonction ouverte comme depuis le Main Menu (place UG 2-11), sa rubrique choisie, menu tenu ouvert.
				for entree: Array in SOUS_MENUS:
					for element: Array in entree[1]:
						if element[1] == valeur:
							_basculer_menu()
							_choisir_sous_menu(entree[0])
							_choisir_fonction_menu(valeur)
			_:
				if not (_capteurs.essai(cle, valeur) or _lignes.essai(cle, valeur) or _historique.essai(cle, valeur)):
					_routes.essai(cle, valeur)
	_appliquer_carte()


## Essais qui attendent le navire : ERBL allumés, points de la Distance Line, Chart Query.
func _poser_essai_points() -> void:
	var o := Vector2(_pose.n, _pose.e)
	for morceau in _essai_points.split(";", false):
		if morceau == "erbl":
			_basculer_erbl(0)
			_basculer_erbl(1)
		elif morceau == "distance":
			_f_distance.visible = true
			for d: Vector2 in [Vector2(0.0, 0.0), Vector2(900.0, 1300.0), Vector2(300.0, 2600.0)]:
				_distance.append(o + d)
			_maj_distance()
		elif morceau == "route_souris":
			_routes.essai_souris()
		elif morceau.begins_with("requete:"):
			var f := Vector2(morceau.get_slice(":", 1).to_float(), morceau.get_slice(":", 2).to_float())
			_ouvrir_fonction("requete")
			_interroger(_zone_carte.size * f)
	_essai_points = ""


# --- Dessin de la carte : navire, cibles, outils, mentions ----------------------------------------------------------

func _px_mm(mm: float) -> float:
	return mm / 1000.0 / CarteS57.TAILLE_PIXEL_M


func _c(jeton: String) -> Color:
	return carte.c(jeton)


func _intensite() -> float:
	return PALETTES[palette][2]


func _dessiner_dessus() -> void:
	var vue := vue_ecran()
	var taille := _zone_carte.size
	if carte.cellules_rendu_dessinees().is_empty():
		_texte_centre(_dessus, taille * 0.5, "No Chart", Color(ORANGE * _intensite(), 1.0), 22)
	# Overscale : échelle de la cellule sous le navire, à défaut au centre de la carte (UG 4-5).
	var point := Repere.point_carte(_pose.n, _pose.e) if _pose != null else _centre
	var cellule := carte.echelle_au_point(point)
	if cellule > 0.0 and denominateur < cellule * 0.999:
		var texte := "Overscale (x%s)" % String.num(cellule / denominateur, 1)
		var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE).x
		_dessus.draw_string(_police, Vector2(taille.x - largeur - 12.0, H_HAUT + 20.0), texte, HORIZONTAL_ALIGNMENT_LEFT,
				-1, TAILLE, Color(ORANGE * _intensite(), 1.0))
	_dessiner_nord(vue)
	_dessiner_barre_echelle()
	if _carte_tenue:
		return
	_dessiner_requete(vue)
	_veille.dessiner(_dessus, vue, _intensite())
	_lignes.dessiner(_dessus, vue)
	_historique.dessiner(_dessus, vue)
	_dessiner_trace(vue)
	_dessiner_distance(vue)
	if _pose != null and _propre != null:
		_dessiner_navire(vue)
		_dessiner_erbl(vue)
	_dessiner_cibles(vue)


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


func _dessiner_barre_echelle() -> void:
	var px_par_mille := echelle_px_par_m() * MILLE
	var longueur := LONGUEURS_BARRE[0]
	for l: float in LONGUEURS_BARRE:
		if l * px_par_mille <= _zone_carte.size.y * 0.4:
			longueur = l
	var hauteur := longueur * px_par_mille
	var bas := _zone_carte.size.y - (H_BAS + 14.0 if _bas_visible else 14.0)
	var x := 14.0
	var teinte := _c("SCLBR")
	for k in 10:
		var y0 := bas - hauteur * (k + 1) / 10.0
		if k % 2 == 0:
			_dessus.draw_rect(Rect2(x, y0, 4.0, hauteur / 10.0), teinte)
	_dessus.draw_rect(Rect2(x, bas - hauteur, 4.0, hauteur), teinte, false, 1.0)
	var texte := ("%s NM" % ("%.1f" % longueur if longueur < 1.0 else "%d" % int(longueur)))
	_dessus.draw_string(_police, Vector2(x + 8.0, bas - hauteur + 10.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1,
			TAILLE_PETITE, _c("CHBLK"))


func _dessiner_trace(vue: Transform2D) -> void:
	if not trace_active or not _historique.relier or _trace.size() < 2 or not is_finite(_heure):
		return
	var points := PackedVector2Array()
	for k in range(_premier_point(_heure - duree_trace * 60.0), _trace.size()):
		points.append(vue * Repere.point_carte(_trace[k].x, _trace[k].y))
	if _pose != null:
		points.append(vue * Repere.point_carte(_pose.n, _pose.e))
	if points.size() >= 2:
		_dessus.draw_polyline(points, _c("PSTRK"), 2.5, true)          # trace principale : trait plein épais (UG 5-27)


func _dessiner_navire(vue: Transform2D) -> void:
	var o := vue * Repere.point_carte(_pose.n, _pose.e)
	var cap_ok := _cap_valide() and not _hors_ligne
	var teinte := _c("SHIPS") if cap_ok else _c("CURSR")             # cap invalide, hors ligne : orange (UG 3-8)
	var orange := _c("CURSR")
	var gamma := _convergence()
	if _hors_ligne:
		_dessiner_coque(vue, _pose.n, _pose.e, _pose.cap_grille, orange, 1.5)     # dernière place connue
		return
	if not cap_ok:
		# Sans cap mesuré : ni ligne de foi ni prédicteur ; contour orienté au COG, à défaut cercles seuls.
		if _cog_valide():
			_dessiner_coque(vue, _pose.n, _pose.e, _mesure.route_fond - gamma, teinte, 1.5)
		else:
			for diametre: float in CERCLES_MM:
				_dessus.draw_arc(o, _px_mm(diametre) * 0.5, 0.0, TAU, 32, teinte, 1.5, true)
		_vecteur_navire(vue, o, gamma, teinte)
		return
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
	var foi := vue.basis_xform(Repere.point_carte(cos(_pose.cap_grille), sin(_pose.cap_grille))).normalized()
	_dessus.draw_line(o, o + foi * _zone_carte.size.length() * 2.0, teinte, 1.0, true)
	# Position estimée : contour orangé, ligne de foi gardée (UG 3-4, 6-10).
	_dessiner_coque(vue, _pose.n, _pose.e, _pose.cap_grille, orange if _capteurs.en_dr else teinte, 1.5)
	_vecteur_navire(vue, o, gamma, teinte)


func _vecteur_navire(vue: Transform2D, o: Vector2, gamma: float, teinte: Color) -> void:
	var vecteur := _vecteur_vrai()
	if vecteur.length() > 0.0:
		var grille := (vecteur * duree_vecteur * 60.0).rotated(-gamma)
		var v := vue.basis_xform(Repere.point_carte(grille.x, grille.y))
		if v.length() >= 3.0:
			_dessiner_vecteur(o, v, teinte)


func _vecteur_vrai() -> Vector2:
	if _mesure == null:
		return Vector2.ZERO
	if vecteur_fond:
		if not is_finite(_mesure.vitesse_fond) or not is_finite(_mesure.route_fond):
			return Vector2.ZERO
		return Vector2(cos(_mesure.route_fond), sin(_mesure.route_fond)) * _mesure.vitesse_fond
	var eau := _vitesse_eau()
	if not is_finite(eau.y):
		eau.y = 0.0                             # transversale inconnue : vecteur eau sur la ligne de foi
	if not _cap_valide() or not is_finite(eau.x) or eau == Vector2.ZERO:
		return Vector2.ZERO
	var route := _mesure.cap_vrai + atan2(eau.y, eau.x)
	return Vector2(cos(route), sin(route)) * eau.length()


func _vitesse_eau() -> Vector2:
	if _mesure == null:
		return Vector2(NAN, NAN)
	var loch: Dictionary = _mesure.mesures.get(Protocole.INSTRUMENT_LOCH, {})
	if not loch.is_empty():
		var u := float(loch.get("u_eau", NAN))
		# Transversale au milieu : moyenne de l'avant et de l'arrière ; NAN si l'une manque (tirets, pas de Set and Drift).
		var v := (float(loch.get("v_eau_avant", NAN)) + float(loch.get("v_eau_arriere", NAN))) * 0.5
		return Vector2(u, v) if is_finite(u) else Vector2(NAN, NAN)
	if _mesure.mesures.is_empty() and is_finite(_mesure.vitesse_surface):
		return Vector2(_mesure.vitesse_surface, 0.0)
	return Vector2(NAN, NAN)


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


func _dessiner_coque(vue: Transform2D, n: float, e: float, cap_grille: float, teinte: Color, largeur: float) -> void:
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


## Cibles AIS (UG 9-4 à 9-7) : triangle orienté au cap (à défaut au COG) ; dormante petite sans vecteur ; activée avec
## ligne de cap et vecteur COG/SOG en tirets depuis le centre (durée du vecteur propre, vrai), contour à l'échelle si
## sa longueur dépasse le triangle ; choisie : carré tireté ; dangereuse : rouge ; perdue (activée) : croix.
func _dessiner_cibles(vue: Transform2D) -> void:
	var px_m := echelle_px_par_m()
	# Étape 4 (UG 9-6, 9-7) : cible dangereuse rouge clignotante jusqu'à l'acquittement de CPA/TCPA Limit, puis rouge
	# fixe ; croix d'une cible perdue clignotante jusqu'à l'acquittement de Lost Target.
	var eteinte := not AlertesEcdis.clignote()
	var cpa_clignote := eteinte and _alertes.active("cpa_tcpa_limit") and not _alertes.acquittee("cpa_tcpa_limit")
	var perte_clignote := eteinte and _alertes.active("lost_target") and not _alertes.acquittee("lost_target")
	for c in _cibles_montrees():
		var mmsi := int(c["mmsi"])
		var q: Vector2 = c["p"]
		var o := vue * Repere.point_carte(q.x, q.y)
		if not Rect2(Vector2(-60.0, -60.0), _zone_carte.size + Vector2(120.0, 120.0)).has_point(o):
			continue
		var active := _activees.has(mmsi)
		var teinte := _c("DNGHL") if bool(c["dangereuse"]) and not cpa_clignote else _c("ARPAT")
		var v: Vector2 = c["v"]
		var cap: float = c["cap_g"]
		var angle := cap if is_finite(cap) else (atan2(v.y, v.x) if is_finite(v.x) and v != Vector2.ZERO else 0.0)
		var avant := vue.basis_xform(Repere.point_carte(cos(angle), sin(angle))).normalized()
		var travers := Vector2(-avant.y, avant.x)
		var taille := Vector2(_px_mm(TRIANGLE_ACTIF_MM.x), _px_mm(TRIANGLE_ACTIF_MM.y)) if active \
				else Vector2(_px_mm(TRIANGLE_DORMANT_MM.x), _px_mm(TRIANGLE_DORMANT_MM.y))
		# Triangle centré sur la position (centre de gravité) : pointe aux deux tiers de la hauteur en avant.
		var pointe := o + avant * taille.x * 2.0 / 3.0
		var base := o - avant * taille.x / 3.0
		var tri := PackedVector2Array([pointe, base + travers * taille.y * 0.5, base - travers * taille.y * 0.5, pointe])
		_dessus.draw_polyline(tri, teinte, 1.5 if active else 1.0, true)
		if active:
			var d: Dictionary = c["d"]
			var l := CiblesAis.nombre(d, "a") + CiblesAis.nombre(d, "b")
			var largeur := CiblesAis.nombre(d, "c") + CiblesAis.nombre(d, "d")
			if is_finite(cap) and l > 0.0 and largeur > 0.0 and l * px_m > taille.x:
				_dessiner_contour_cible(vue, q, cap, d, teinte)
			if is_finite(cap):
				_dessus.draw_line(pointe, pointe + avant * _px_mm(LIGNE_CAP_MM), teinte, 1.5, true)
			if is_finite(v.x) and v != Vector2.ZERO:
				var g := v * duree_vecteur * 60.0
				_tirets(_dessus, o, o + vue.basis_xform(Repere.point_carte(g.x, g.y)), 6.0, 4.0, teinte, 1.5, _visible())
			if bool(c["perdue"]) and not perte_clignote:
				var r := taille.x * 0.6
				var rouge := _c("DNGHL")
				_dessus.draw_line(o - Vector2(r, r), o + Vector2(r, r), rouge, 2.0, true)
				_dessus.draw_line(o + Vector2(-r, r), o + Vector2(r, -r), rouge, 2.0, true)
		if mmsi == _choisie:
			var a := _px_mm(CARRE_SELECTION_MM) * 0.5
			var coins := [o + Vector2(-a, -a), o + Vector2(a, -a), o + Vector2(a, a), o + Vector2(-a, a)]
			for k in 4:
				_tirets(_dessus, coins[k], coins[(k + 1) % 4], 4.0, 3.0, _c("ARPAT"), 1.0)


## Contour à l'échelle d'une cible (dimensions A, B, C, D depuis l'antenne, message 5), orienté à son cap.
func _dessiner_contour_cible(vue: Transform2D, q: Vector2, cap: float, d: Dictionary, teinte: Color) -> void:
	var a := CiblesAis.nombre(d, "a")
	var b := CiblesAis.nombre(d, "b")
	var bab := CiblesAis.nombre(d, "c")
	var tri := CiblesAis.nombre(d, "d")
	var pointe := a - 0.15 * (a + b)
	var t := vue * Repere.transform_carte(q.x, q.y, cap)
	var points := PackedVector2Array()
	for s: Vector2 in [Vector2(a, (tri - bab) * 0.5), Vector2(pointe, tri), Vector2(-b, tri), Vector2(-b, -bab),
			Vector2(pointe, -bab), Vector2(a, (tri - bab) * 0.5)]:
		points.append(t * Repere.point_navire_carte(s.x, s.y))
	_dessus.draw_polyline(points, teinte, 1.0, true)


## ERBL (UG 10-1 à 10-7) : EBL en tirets orange depuis O jusqu'au bord, VRM en cercle à tirets longs, trait à leur
## croisement ; motifs différents pour 1 et 2.
func _dessiner_erbl(vue: Transform2D) -> void:
	var o := vue * Repere.point_carte(_pose.n, _pose.e)
	var gamma := _convergence()
	var orange := _c("CURSR")
	for i in 2:
		if not _erbl_on[i] or not is_finite(_ebl[i]):
			continue
		var dir := vue.basis_xform(Repere.point_carte(cos(_ebl[i] - gamma), sin(_ebl[i] - gamma))).normalized()
		_tirets(_dessus, o, o + dir * (_zone_carte.size.length() + o.length()), TIRETS_EBL[i][0], TIRETS_EBL[i][1], orange, 1.5,
				_visible())
		var r := _vrm[i] * MILLE * echelle_px_par_m()
		if r > 2.0:
			_cercle_tirets(_dessus, o, r, TIRETS_VRM[i][0], TIRETS_VRM[i][1], orange, 1.5, _visible())
			var x := o + dir * r
			var t := Vector2(-dir.y, dir.x) * 6.0
			_dessus.draw_line(x - t, x + t, orange, 2.0, true)


func _dessiner_distance(vue: Transform2D) -> void:
	if not _f_distance.visible or _distance.is_empty():
		return
	var orange := _c("CURSR")
	var points := PackedVector2Array()
	for p in _distance:
		points.append(vue * Repere.point_carte(p.x, p.y))
	for k in points.size() - 1:
		_tirets(_dessus, points[k], points[k + 1], 8.0, 5.0, orange, 1.5, _visible())
	for p in points:
		_dessus.draw_circle(p, 3.5, orange)


## Objet choisi du Chart Query (UG 4-69) : point dans un carré blanc à fond clair, surface claire à bord blanc, ligne
## blanche.
func _dessiner_requete(vue: Transform2D) -> void:
	var i := _requete_liste.get_selected_items()[0] if _requete_liste != null and not _requete_liste.get_selected_items().is_empty() else -1
	if i < 0 or i >= _requete.size() or not _f_requete.visible:
		return
	var objet := _requete[i]
	if not objet.has("carte"):
		return
	var carte_pts: PackedVector2Array = objet["carte"]
	match str(objet["genre"]):
		"point":
			var r := Rect2(vue * carte_pts[0] - Vector2(12.0, 12.0), Vector2(24.0, 24.0))
			_dessus.draw_rect(r, Color(1, 1, 1, 0.3))
			_dessus.draw_rect(r, Color.WHITE, false, 1.5)
		_:
			# Géométrie en coordonnées de la carte (faite une fois, au choix de l'objet) ; la vue transforme le dessin.
			_dessus.draw_set_transform_matrix(vue)
			if str(objet["genre"]) == "ligne":
				_dessus.draw_polyline(carte_pts, Color.WHITE, -1.0)
			else:
				RenderingServer.canvas_item_add_triangle_array(_dessus.get_canvas_item(), objet["triangles"], carte_pts,
						objet["couleurs"])
				if not _requete_bord.is_empty():
					_dessus.draw_multiline(_requete_bord, Color.WHITE, -1.0)
			_dessus.draw_set_transform_matrix(Transform2D.IDENTITY)


## Rectangle de la carte où l'on dessine (marge de 20 px) : tirets et cercles découpés à lui.
func _visible() -> Rect2:
	return Rect2(Vector2.ZERO, _zone_carte.size).grow(20.0)


## Trait en tirets de a à b, seulement sur sa partie dans le cadre (découpe de Liang-Barsky), motif calé sur a.
static func _tirets(cv: CanvasItem, a: Vector2, b: Vector2, tiret: float, vide: float, teinte: Color, largeur: float,
		cadre := Rect2()) -> void:
	var l := a.distance_to(b)
	if l < 0.5:
		return
	var d := b - a
	var t0 := 0.0
	var t1 := 1.0
	if cadre.has_area():
		var ps := [-d.x, d.x, -d.y, d.y]
		var qs := [a.x - cadre.position.x, cadre.end.x - a.x, a.y - cadre.position.y, cadre.end.y - a.y]
		for k in 4:
			var p: float = ps[k]
			var q: float = qs[k]
			if absf(p) < 1e-9:
				if q < 0.0:
					return
				continue
			var r := q / p
			if p < 0.0:
				t0 = maxf(t0, r)
			else:
				t1 = minf(t1, r)
		if t0 >= t1:
			return
	var dir := d / l
	var pas := tiret + vide
	var segments := PackedVector2Array()
	var s := floorf(t0 * l / pas) * pas
	var fin := t1 * l
	while s < fin:
		segments.append(a + dir * maxf(s, t0 * l))
		segments.append(a + dir * minf(s + tiret, fin))
		s += pas
	if not segments.is_empty():
		cv.draw_multiline(segments, teinte, largeur, true)


## Cercle en tirets (centre o, rayon r, px), seulement sur l'arc vu dans le cadre ; tirets à angles fixes (motif stable).
static func _cercle_tirets(cv: CanvasItem, o: Vector2, r: float, tiret: float, vide: float, teinte: Color, largeur: float,
		cadre: Rect2) -> void:
	var coins := [cadre.position, Vector2(cadre.end.x, cadre.position.y), cadre.end, Vector2(cadre.position.x, cadre.end.y)]
	var loin := 0.0
	for c: Vector2 in coins:
		loin = maxf(loin, o.distance_to(c))
	var proche := o.distance_to(o.clamp(cadre.position, cadre.end))
	if r > loin or r < proche:
		return                                  # cercle entièrement hors du cadre
	var a0 := 0.0
	var a1 := TAU
	if not cadre.has_point(o):
		var milieu := (cadre.get_center() - o).angle()
		var bas := 0.0
		var haut := 0.0
		for c: Vector2 in coins:
			var e := wrapf((c - o).angle() - milieu, -PI, PI)
			bas = minf(bas, e)
			haut = maxf(haut, e)
		a0 = milieu + bas
		a1 = milieu + haut
	var pas := (tiret + vide) / r
	var morceaux := 1 if r > 200.0 else 3
	var segments := PackedVector2Array()
	for k in range(floori(a0 / pas), ceili(a1 / pas) + 1):
		var debut := k * pas
		var fin := debut + tiret / r
		for j in morceaux:
			segments.append(o + Vector2.from_angle(lerpf(debut, fin, float(j) / morceaux)) * r)
			segments.append(o + Vector2.from_angle(lerpf(debut, fin, float(j + 1) / morceaux)) * r)
	if not segments.is_empty():
		cv.draw_multiline(segments, teinte, largeur)


# --- Barres et panneau CID -------------------------------------------------------------------------------------------

func _dessiner_barres() -> void:
	_zones.clear()
	_cv = _barres
	if _l_panneau > 0.0:
		_lp = _l_panneau
		_dessiner_panneau()
	_dessiner_haut()
	if _bas_visible:
		_dessiner_bas()


## Upper Toolbar compacte calée à droite (UG 2-7, 2-9) : HDG/COG et STW/SOG (libellé sur fond mauve, valeur en creux,
## unité, source ; ligne du vecteur en vigueur plus claire), AIS (UG 3-26) sur T Vector, S-57 - Metres sur la route
## (« No Route Loaded », « Route MON: <nom> »), N UP/C UP, TM, échelle ; Alert Status Indicator sur le champ des
## messages permanents (affichage de la carte), sourdine du buzzer et icône des dangers (UG 2-7, 3-45, 7-3, 7-7) ; dans
## l'ordre de la figure UG 2-7.
func _dessiner_haut() -> void:
	var h := H_HAUT * 0.5
	var largeurs := [136.0, 136.0, 124.0, 150.0, 176.0, 176.0, 46.0, 32.0]
	var total := 0.0
	for l: float in largeurs:
		total += l
	var x0 := maxf(_l_panneau, size.x - total)
	_rect_haut = Rect2(x0, 0.0, size.x - x0, H_HAUT)
	_cv.draw_rect(_rect_haut, FOND_HAUT)
	var sog := _mesure.vitesse_fond if _mesure != null else NAN
	var cog := _mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN else NAN
	var donnees := [
		[["HDG", _angle(_mesure.cap_vrai if _mesure != null else NAN), "°T", _nom_source(Protocole.INSTRUMENT_GYRO, "GYR"), Protocole.INSTRUMENT_GYRO],
				["STW", _vitesse(_vitesse_eau().x), "kn", "Log", Protocole.INSTRUMENT_LOCH]],
		[["COG", _angle(cog), "°T", _nom_source("cog", "GPS"), "cog"],
				["SOG", _vitesse(sog), "kn", _nom_source("sog", "GPS"), "sog"]]]
	var x := x0
	for rang in 2:
		var y := rang * h
		var zone := "hdg" if rang == 0 else "cog"
		var actif := (rang == 0) != vecteur_fond
		_zones[zone] = Rect2(x, y, largeurs[0] + largeurs[1], h)
		for k in 2:
			var d: Array = donnees[rang][k]
			var r := Rect2(x + k * largeurs[0], y, largeurs[k], h)
			var lib := Rect2(r.position.x + 1.0, y + 1.0, 30.0, h - 2.0)
			_cv.draw_rect(lib, LIBELLE_HAUT if actif else LIBELLE_HAUT_INACTIF)
			_texte_dans(lib, d[0], JAUNE if _survol == zone else BLANC, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
			var champ := Rect2(r.position.x + 33.0, y + 2.0, 54.0, h - 4.0)
			_creux(champ)
			_valeur_dans(champ, d[1].trim_suffix(" kn"), d[4], TAILLE_PETITE, HORIZONTAL_ALIGNMENT_RIGHT)
			_texte_dans(Rect2(r.position.x + 88.0, y, 18.0, h), d[2], LIBELLE, TAILLE_PETITE - 2)
			_texte_dans(Rect2(r.position.x + 106.0, y, 30.0, h), d[3], LIBELLE, TAILLE_PETITE - 2)
	x += largeurs[0] + largeurs[1]
	# AIS Display (UG 3-26) : barre blanche en travers quand l'entrée AIS est coupée.
	var r_ais := Rect2(x + 1.0, 1.0, largeurs[2] - 2.0, h - 2.0)
	_case(r_ais, "ais", "AIS", CASE_TEXTE)
	if not ais_entree:
		_cv.draw_line(r_ais.position + Vector2(r_ais.size.x * 0.5 - 14.0, r_ais.size.y - 2.0),
				r_ais.position + Vector2(r_ais.size.x * 0.5 + 14.0, 2.0), BLANC, 2.0, true)
	_case(Rect2(x + 1.0, h + 1.0, 58.0, h - 2.0), "", "T Vector", CASE_TEXTE)
	var r_duree := Rect2(x + 61.0, h + 2.0, largeurs[2] - 63.0, h - 4.0)
	_zones["duree"] = r_duree
	_creux(r_duree)
	_texte_dans(r_duree, "%s min" % String.num(duree_vecteur, 1), JAUNE if _reglage == "duree" or _survol == "duree"
			else VERT, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	x += largeurs[2]
	_case(Rect2(x + 1.0, 1.0, largeurs[3] - 2.0, h - 2.0), "", "S-57 - Metres", CASE_TEXTE)
	_case(Rect2(x + 1.0, h + 1.0, largeurs[3] - 2.0, h - 2.0), "route", _routes.texte_bandeau(), CASE_TEXTE)
	x += largeurs[3]
	var demi: float = largeurs[4] * 0.5
	_case(Rect2(x + 1.0, 1.0, demi - 2.0, h - 2.0), "presentation", "N UP" if nord_en_haut else "C UP", CASE_TEXTE)
	_case(Rect2(x + demi + 1.0, 1.0, demi - 2.0, h - 2.0), "mouvement", "TM", CASE_TEXTE)
	_case(Rect2(x + 1.0, h + 1.0, 18.0, h - 2.0), "moins", "◄", CASE_TEXTE)
	_case(Rect2(x + 20.0, h + 1.0, largeurs[4] - 40.0, h - 2.0), "echelle", "1:%s%s" % [_milliers(denominateur),
			" A" if auto else ""], CASE_TEXTE)
	_case(Rect2(x + largeurs[4] - 19.0, h + 1.0, 18.0, h - 2.0), "plus", "►", CASE_TEXTE)
	x += largeurs[4]
	var affichage := "Base Chart Display" if _base_tenue else ("All Chart Display" if couches == CarteS57.TOUT
			else "Standard Chart Display")
	_indicateur(Rect2(x + 1.0, 1.0, largeurs[5] - 2.0, h - 2.0))
	_case(Rect2(x + 1.0, h + 1.0, largeurs[5] - 2.0, h - 2.0), "", affichage, CASE_TEXTE)
	x += largeurs[5]
	_bouton_sourdine(Rect2(x + 1.0, 1.0, 21.0, h - 2.0))
	_icone_dangers(Rect2(x + 23.0, 1.0, largeurs[6] - 24.0, h - 2.0))
	x += largeurs[6]
	_historique.bouton_mob(_cv, Rect2(x + 1.0, 1.0, size.x - x - 2.0, H_HAUT - 2.0))


## Alert Status Indicator (UG 7-3, 7-4) : alerte non acquittée la plus prioritaire sur fond clignotant (rouge, orangé),
## Alarms/Warnings Present sur fond fixe, Caution en jaune, No Alerts sur le fond du système.
func _indicateur(r: Rect2) -> void:
	var ind := _alertes.etat_indicateur()
	var p := int(ind["priorite"])
	var fond := CASE_TEXTE
	var encre := BLANC
	if p == AlertesEcdis.ALARM or p == AlertesEcdis.WARNING:
		if not bool(ind["clignote"]) or _phase_barres:
			fond = _alertes.couleur(p)
			encre = BLANC if p == AlertesEcdis.ALARM else Color.BLACK
	elif p == AlertesEcdis.CAUTION:
		encre = _alertes.couleur(p)
	_cv.draw_rect(r, fond)
	_cv.draw_rect(r, FILET_SOMBRE, false, 1.0)
	_zones["alerte"] = r
	_texte_dans(r, str(ind["texte"]), JAUNE if _survol == "alerte" and fond == CASE_TEXTE else encre, TAILLE_PETITE - 1,
			HORIZONTAL_ALIGNMENT_CENTER)


## Sourdine du buzzer (UG 7-7) : haut-parleur, barré d'un trait blanc en sourdine.
func _bouton_sourdine(r: Rect2) -> void:
	_cv.draw_rect(r, CASE_TEXTE)
	_cv.draw_rect(r, FILET_SOMBRE, false, 1.0)
	_zones["sourdine"] = r
	var c := r.get_center()
	var t := JAUNE if _survol == "sourdine" else Color8(250, 220, 80)
	_cv.draw_colored_polygon(PackedVector2Array([c + Vector2(-7, -2), c + Vector2(-4, -2), c + Vector2(0, -6),
			c + Vector2(0, 6), c + Vector2(-4, 2), c + Vector2(-7, 2)]), t)
	_cv.draw_arc(c + Vector2(1, 0), 4.0, -0.9, 0.9, 8, t, 1.2, true)
	_cv.draw_arc(c + Vector2(1, 0), 7.0, -0.9, 0.9, 8, t, 1.2, true)
	if _alertes.en_sourdine():
		_cv.draw_line(r.position + Vector2(2, r.size.y - 2), r.end - Vector2(2, r.size.y - 2), BLANC, 2.0, true)


## Icône des dangers (UG 3-45, 4-72) : fond rouge (danger non vu), jaune (prudence), sinon fond du système ; clic :
## fenêtre Chart Dangers.
func _icone_dangers(r: Rect2) -> void:
	var etat := _veille.etat_icone()
	var fond := CASE_TEXTE if etat.is_empty() else (Color8(220, 40, 30) if etat == "danger" else Color8(240, 230, 40))
	_cv.draw_rect(r, fond)
	_cv.draw_rect(r, FILET_SOMBRE, false, 1.0)
	_zones["icone_dangers"] = r
	var c := r.get_center()
	var t := JAUNE if _survol == "icone_dangers" else (Color.BLACK if etat == "prudence" else BLANC)
	_cv.draw_polyline(PackedVector2Array([c + Vector2(0, -6), c + Vector2(7, 6), c + Vector2(-7, 6), c + Vector2(0, -6)]),
			t, 1.3, true)
	_cv.draw_line(c + Vector2(0, -2), c + Vector2(0, 2.5), t, 1.5)
	_cv.draw_circle(c + Vector2(0, 4.3), 0.9, t)


## Case de l'Upper Toolbar : fond gris-mauve, filet sombre ; texte centré (survol jaune si c'est une commande).
func _case(r: Rect2, zone: String, texte: String, fond: Color) -> void:
	_cv.draw_rect(r, fond)
	_cv.draw_rect(r, FILET_SOMBRE, false, 1.0)
	if not zone.is_empty():
		_zones[zone] = r
	_texte_dans(r, texte, JAUNE if not zone.is_empty() and _survol == zone else BLANC, TAILLE_PETITE - 1,
			HORIZONTAL_ALIGNMENT_CENTER)


## Lower Toolbar (UG 2-7, 2-10) : position verte, GPS et qualité ; boutons plats en deux rangées jusqu'à Show Menu
## (Curs et Query, date-heure dessous ; Display Base et Display Chart ; ERBL 1 et 2 et leurs valeurs ; Centre et STD ;
## CID) ; un bouton enclenché un ton plus clair.
func _dessiner_bas() -> void:
	var x0 := _l_panneau
	var y := size.y - H_BAS
	var h := H_BAS * 0.5
	_cv.draw_rect(Rect2(x0, y, size.x - x0, H_BAS), FOND_CID)
	_cv.draw_line(Vector2(x0, y), Vector2(size.x, y), FILET_CID, 1.0)
	var lat := _mesure.lat if _mesure != null else NAN
	var lon := _mesure.lon if _mesure != null else NAN
	var gps := _instrument(Protocole.INSTRUMENT_GPS)
	_creux(Rect2(x0 + 2.0, y + 2.0, 148.0, H_BAS - 4.0))
	_valeur_dans(Rect2(x0 + 6.0, y + 1.0, 140.0, h), _latitude(lat) if is_finite(lat) else "", Protocole.INSTRUMENT_GPS,
			TAILLE)
	_valeur_dans(Rect2(x0 + 6.0, y + h - 1.0, 140.0, h), _longitude(lon) if is_finite(lon) else "",
			Protocole.INSTRUMENT_GPS, TAILLE)
	_texte_dans(Rect2(x0 + 152.0, y, 62.0, h), _nom_source(Protocole.INSTRUMENT_GPS, "GPS"), LIBELLE, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(Rect2(x0 + 152.0, y + h, 62.0, h), _qualite(gps, is_finite(lat)), LIBELLE, TAILLE_PETITE - 2,
			HORIZONTAL_ALIGNMENT_CENTER)
	var bases: Array[float] = [60.0, 60.0, 100.0, 200.0, 60.0, 50.0]
	var somme := 0.0
	for b: float in bases:
		somme += b
	var debut := x0 + 216.0
	var libre := size.x - LARGEUR_MENU - 4.0 - debut - 2.0 * bases.size()
	var extra := maxf(0.0, (libre - somme) / bases.size())
	var w: Array[float] = []
	for b: float in bases:
		w.append(b + extra)
	var x := debut
	_bouton_bas(Rect2(x, y + 1.0, w[0], h - 2.0), "curs", "Curs", _f_curseur.visible)
	_texte_dans(Rect2(x, y + h, w[0] + 2.0 + w[1], h), _date_heure(_instrument("heure")), LIBELLE, TAILLE_PETITE - 2,
			HORIZONTAL_ALIGNMENT_CENTER)
	x += w[0] + 2.0
	_bouton_bas(Rect2(x, y + 1.0, w[1], h - 2.0), "query", "Query", _f_requete.visible)
	x += w[1] + 2.0
	_bouton_bas(Rect2(x, y + 1.0, w[2], h - 2.0), "base", "Display Base", _base_tenue)
	_bouton_bas(Rect2(x, y + h + 1.0, w[2], h - 2.0), "chart", "Display Chart", _carte_tenue)
	x += w[2] + 2.0
	for i in 2:
		_erbl_bas(Rect2(x, y + i * h + 1.0, w[3], h - 2.0), i)
	x += w[3] + 2.0
	_bouton_bas(Rect2(x, y + 1.0, w[4], h - 2.0), "centre", "Centre", false)
	_bouton_bas(Rect2(x, y + h + 1.0, w[4], h - 2.0), "stnd", "STD", couches == CarteS57.STANDARD)
	x += w[4] + 2.0
	_bouton_bas(Rect2(x, y + 1.0, w[5], H_BAS - 2.0), "cid", "CID", _cid)
	# Show Menu : bouton de la rangée haute, de la largeur d'une colonne du Main Menu, sous lui (UG 2-7).
	_bouton_bas(Rect2(size.x - LARGEUR_MENU - 2.0, y + 1.0, LARGEUR_MENU, h - 2.0), "menu", "Show Menu", _menu.visible)


## ERBL n : bouton, puis relèvement (T, ou R en C UP) et distance du VRM, « Off » éteint (UG 10-2).
func _erbl_bas(r: Rect2, i: int) -> void:
	_bouton_bas(Rect2(r.position, Vector2(54.0, r.size.y)), "erbl%d" % i, "ERBL %d" % (i + 1), _erbl_on[i])
	var l := (r.size.x - 58.0) * 0.5
	var champs := [Rect2(r.position.x + 56.0, r.position.y, l, r.size.y), Rect2(r.position.x + 58.0 + l, r.position.y,
			l - 2.0, r.size.y)]
	var noms_zones := ["ebl%d" % i, "vrm%d" % i]
	for k in 2:
		var c: Rect2 = champs[k]
		_creux(c)
		_zones["bas_" + noms_zones[k]] = c
		var texte := "Off"
		if _erbl_on[i]:
			if k == 0:
				var relatif := not nord_en_haut and _cap_valide()
				var brg := _ebl[i] - (_mesure.cap_vrai if relatif else 0.0)
				texte = "%05.1f°%s" % [fposmod(rad_to_deg(brg), 360.0), "R" if relatif else "T"]
			else:
				texte = "%.2f NM" % _vrm[i]
		var teinte := LIBELLE if not _erbl_on[i] else (JAUNE if _reglage == noms_zones[k] or _survol == noms_zones[k]
				else VERT)
		_texte_dans(c, texte, teinte, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)


## Bouton plat de la Lower Toolbar, léger relief (filet clair en haut, sombre en bas) ; enclenché : un ton plus clair.
func _bouton_bas(r: Rect2, nom: String, texte: String, actif: bool) -> void:
	_zones["bas_" + nom] = r
	_cv.draw_rect(r, BOUTON_ENCLENCHE if actif else BOUTON)
	_cv.draw_line(r.position, Vector2(r.end.x, r.position.y), FILET_CLAIR, 1.0)
	_cv.draw_line(Vector2(r.position.x, r.end.y), r.end, FILET_SOMBRE, 1.0)
	_texte_dans(r, texte, JAUNE if _survol == nom else (BLANC if actif else LIBELLE), TAILLE_PETITE - 1,
			HORIZONTAL_ALIGNMENT_CENTER)


## Panneau CID (UG 12-6 à 12-9) : bande mince d'onglets et flèches ◄ ►, groupes encadrés d'un filet clair.
func _dessiner_panneau() -> void:
	var l := _l_panneau
	_cv.draw_rect(Rect2(0.0, 0.0, l, size.y), FOND_CID)
	_cv.draw_line(Vector2(l - 1.0, 0.0), Vector2(l - 1.0, size.y), FILET_SOMBRE, 2.0)
	_cv.draw_rect(Rect2(0.0, 0.0, l, H_ONGLETS + 2.0), ONGLET)
	var x := 2.0
	for i in PAGES.size():
		var nom := "onglet:" + str(PAGES[i][0])
		var texte: String = PAGES[i][1]
		var w := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_PETITE - 2).x + 10.0
		var r := Rect2(x, 1.0, w, H_ONGLETS)
		_zones[nom] = r
		var actif: bool = _page == PAGES[i][0]
		_cv.draw_rect(r, ONGLET_ACTIF if actif else ONGLET)
		_cv.draw_line(Vector2(r.end.x, r.position.y + 2.0), Vector2(r.end.x, r.end.y - 2.0), FILET_SOMBRE, 1.0)
		_texte_dans(r, texte, JAUNE if _survol == nom else (BLANC if actif else LIBELLE), TAILLE_PETITE - 2,
				HORIZONTAL_ALIGNMENT_CENTER)
		x += w + 1.0
	for k in 2:
		var nom := "onglet_prec" if k == 0 else "onglet_suiv"
		var r := Rect2(l - 32.0 + k * 15.0, 1.0, 14.0, H_ONGLETS)
		_zones[nom] = r
		_texte_dans(r, "◄" if k == 0 else "►", JAUNE if _survol == nom else BLANC, TAILLE_PETITE - 2,
				HORIZONTAL_ALIGNMENT_CENTER)
	var y := H_ONGLETS + 6.0
	match _page:
		"docking":
			y = _bloc_cap(y, "HDG", _mesure.cap_vrai if _mesure != null else NAN, _nom_source(Protocole.INSTRUMENT_GYRO, "Gyro"), Protocole.INSTRUMENT_GYRO, true)
			y = _bloc_cog_rot(y)
			y = _bloc_sog(y, "SOG Data", false)
			y = _bloc_position(y)
		"environment":
			y = _bloc_vent(y)
			y = _bloc_set_drift(y)
			y = _bloc_profondeur(y, 110.0)
			y = _bloc_assiette(y)
			y = _bloc_position(y)
		"route":
			y = _routes.dessiner_page(y)
			y = _bloc_cap(y, "Heading", _mesure.cap_vrai if _mesure != null else NAN, _nom_source(Protocole.INSTRUMENT_GYRO, "Gyro"), Protocole.INSTRUMENT_GYRO,
					false)
			y = _bloc_cog_rot(y)
			y = _bloc_position(y)
		"sea":
			y = _bloc_cadrans(y)
			y = _bloc_set_drift(y)
			y = _bloc_profondeur(y, 80.0)
			y = _bloc_assiette(y)
			y = _bloc_position(y)
		_:
			y = _bloc_cap(y, "HDG", _mesure.cap_vrai if _mesure != null else NAN, _nom_source(Protocole.INSTRUMENT_GYRO, "Gyro"), Protocole.INSTRUMENT_GYRO, true)
			y = _bloc_stw(y)
			y = _bloc_position(y)
			var sog := _mesure.vitesse_fond if _mesure != null else NAN
			y = _bloc_cap(y, "COG", _mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN else NAN,
					_nom_source("cog", "GPS"), "cog", false)
			y = _bloc_sog(y, "SOG", false)
	_bloc_heure()


## Groupe du panneau : filet clair autour (dessiné avant le contenu).
func _bloc(y: float, hauteur: float) -> void:
	_cv.draw_rect(Rect2(4.0, y, _lp - 9.0, hauteur), FILET_CID, false, 1.0)


func _colonnes() -> Array[float]:
	var l := _lp - 9.0
	return [10.0, 4.0 + l * 0.30, 4.0 + l * 0.66, 4.0 + l - 4.0]


## Ligne « libellé  [valeur]  [source] » à `y` (haut de la ligne, 22 px) ; libellé de groupe blanc et grand, de détail
## gris clair et petit.
func _ligne(y: float, libelle: String, valeur: String, instrument: String, source: String,
		taille := TAILLE_PETITE + 1, groupe := true) -> void:
	var c := _colonnes()
	_texte_dans(Rect2(c[0], y, c[1] - c[0], 22.0), libelle, BLANC if groupe else LIBELLE,
			TAILLE if groupe else TAILLE_PETITE - 1)
	var r := Rect2(c[1], y + 1.0, c[2] - c[1] - 4.0, 20.0)
	_creux(r)
	_valeur_dans(r, valeur, instrument, taille, HORIZONTAL_ALIGNMENT_CENTER)
	if not source.is_empty():
		var s := Rect2(c[2], y + 1.0, c[3] - c[2], 20.0)
		_creux(s)
		_texte_dans(s, source, VERT if not _absent(instrument) else ROUGE, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)


func _bloc_cap(y: float, libelle: String, valeur: float, source: String, instrument: String, grand: bool) -> float:
	_bloc(y, 68.0)
	_ligne(y + 4.0, libelle, _angle(valeur), instrument, source, TAILLE + 3 if grand else TAILLE_PETITE + 1)
	_regle(Rect2(12.0, y + 30.0, _lp - 25.0, 34.0), valeur)
	return _fin_bloc(y, 68.0)


func _fin_bloc(y: float, hauteur: float) -> float:
	return y + hauteur + 4.0


## Règle de cap défilante : graduations et chiffres blancs, index vert (triangle et trait).
func _regle(r: Rect2, valeur: float) -> void:
	var milieu := r.get_center().x
	var px := r.size.x / 40.0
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
			_texte_dans(Rect2(xx - 15.0, r.position.y + 9.0, 30.0, 16.0), "%03d" % posmod(d, 360), BLANC,
					TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	_cv.draw_multiline(segments, BLANC, 1.0)
	if is_finite(valeur):
		_cv.draw_line(Vector2(milieu, r.position.y), Vector2(milieu, r.end.y), VERT, 2.0)
		_cv.draw_colored_polygon(PackedVector2Array([Vector2(milieu - 6.0, r.position.y - 1.0),
				Vector2(milieu + 6.0, r.position.y - 1.0), Vector2(milieu, r.position.y + 6.0)]), VERT)


func _bloc_stw(y: float) -> float:
	_bloc(y, 58.0)
	var eau := _vitesse_eau()
	_ligne(y + 10.0, "STW", _vitesse(absf(eau.x)) if is_finite(eau.x) else "", Protocole.INSTRUMENT_LOCH, "")
	_fleche_fa(y + 4.0, eau.x)
	_ligne(y + 34.0, "", _vitesse(absf(eau.y)) if is_finite(eau.y) else "", Protocole.INSTRUMENT_LOCH, "Log")
	_fleche_ps(y + 34.0, eau.y)
	return _fin_bloc(y, 58.0)


func _bloc_cog_rot(y: float) -> float:
	_bloc(y, 88.0)
	var sog := _mesure.vitesse_fond if _mesure != null else NAN
	_ligne(y + 4.0, "COG (CCRP)", _angle(_mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN
			else NAN), "cog", _nom_source("cog", "GPS"), TAILLE_PETITE + 1, false)
	var rot := rad_to_deg(_mesure.r) * 60.0 if _mesure != null and is_finite(_mesure.r) else NAN
	var sens := ""
	if is_finite(rot):
		sens = "Steady" if absf(rot) < ROT_STABLE else ("Stbd" if rot > 0.0 else "Port")
	_ligne(y + 30.0, "ROT", "%05.1f °/min" % absf(rot) if is_finite(rot) else "", "rot", "")
	var c := _colonnes()
	var s := Rect2(c[2], y + 31.0, c[3] - c[2], 20.0)
	_creux(s)
	_valeur_dans(s, sens, "rot", TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	var r := Rect2(16.0, y + 58.0, _lp - 33.0, 26.0)
	var segments := PackedVector2Array([Vector2(r.position.x, r.position.y + 10.0), Vector2(r.end.x, r.position.y + 10.0)])
	for k in range(-3, 4):
		var xx := r.get_center().x + k * r.size.x / 6.0
		segments.append_array([Vector2(xx, r.position.y + 4.0), Vector2(xx, r.position.y + 10.0)])
		_texte_dans(Rect2(xx - 12.0, r.position.y + 11.0, 24.0, 14.0), str(absi(k * 10)), BLANC, TAILLE_PETITE - 2,
				HORIZONTAL_ALIGNMENT_CENTER)
	_cv.draw_multiline(segments, BLANC, 1.0)
	if is_finite(rot):
		var xr := r.get_center().x + clampf(rot, -30.0, 30.0) / 30.0 * r.size.x * 0.5
		_cv.draw_colored_polygon(PackedVector2Array([Vector2(xr - 5.0, r.position.y), Vector2(xr + 5.0, r.position.y),
				Vector2(xr, r.position.y + 8.0)]), VERT)
	return _fin_bloc(y, 88.0)


## SOG : transversales avant, au milieu, longitudinale, arrière ; libellés du CID (CCRP) ou de la fenêtre Docking (Ship,
## UG 12-2).
func _bloc_sog(y: float, titre: String, fenetre: bool) -> float:
	_bloc(y, 126.0)
	_texte_dans(Rect2(10.0, y + 2.0, 120.0, 18.0), titre, BLANC, TAILLE)
	var loch := Protocole.INSTRUMENT_LOCH
	var v_avant := _mesure.v_avant if _mesure != null else NAN
	var v_milieu := _mesure.v if _mesure != null else NAN
	var u := _mesure.u if _mesure != null else NAN
	var v_arriere := _mesure.v_arriere if _mesure != null else NAN
	var milieu := "Ship" if fenetre else "CCRP"
	_ligne(y + 22.0, "Bow P/S", _vitesse(absf(v_avant)) if is_finite(v_avant) else "", loch, "", TAILLE_PETITE + 1, false)
	_fleche_ps(y + 22.0, v_avant)
	_ligne(y + 46.0, milieu + " P/S", _vitesse(absf(v_milieu)) if is_finite(v_milieu) else "", loch, "Log",
			TAILLE_PETITE + 1, false)
	_fleche_ps(y + 46.0, v_milieu)
	_ligne(y + 76.0, milieu + " F/A", _vitesse(absf(u)) if is_finite(u) else "", loch, "", TAILLE_PETITE + 1, false)
	_fleche_fa(y + 70.0, u)
	_ligne(y + 100.0, "Stern P/S", _vitesse(absf(v_arriere)) if is_finite(v_arriere) else "", loch, "",
			TAILLE_PETITE + 1, false)
	_fleche_ps(y + 100.0, v_arriere)
	return _fin_bloc(y, 126.0)


func _fleche_ps(y: float, v: float) -> void:
	if not is_finite(v) or absf(v) < 0.005 * NOEUD:
		return
	var c := _colonnes()
	var x := c[2] - 1.0 if v > 0.0 else c[1] - 3.0
	var s := 1.0 if v > 0.0 else -1.0
	_cv.draw_colored_polygon(PackedVector2Array([Vector2(x, y + 4.0), Vector2(x, y + 18.0), Vector2(x + s * 7.0,
			y + 11.0)]), BLANC)


func _fleche_fa(y: float, u: float) -> void:
	if not is_finite(u) or absf(u) < 0.005 * NOEUD:
		return
	var c := _colonnes()
	var x := (c[1] + c[2] - 4.0) * 0.5
	var s := -1.0 if u > 0.0 else 1.0
	var base := y + 5.0
	_cv.draw_colored_polygon(PackedVector2Array([Vector2(x - 7.0, base), Vector2(x + 7.0, base), Vector2(x,
			base + s * 6.0)]), BLANC)


func _bloc_vent(y: float) -> float:
	_bloc(y, 72.0)
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var anemo := Protocole.INSTRUMENT_ANEMOMETRE
	_texte_dans(Rect2(10.0, y + 2.0, 120.0, 18.0), "Wind", BLANC, TAILLE)
	var vv := float(a.get("vrai_vitesse", NAN))
	var vr := float(a.get("apparent_vitesse", NAN))
	_ligne(y + 22.0, "True", _angle(float(a.get("vrai_direction", NAN))), anemo, _vitesse(vv) if is_finite(vv) else "--.-",
			TAILLE_PETITE + 1, false)
	_ligne(y + 46.0, "Relative", _angle(float(a.get("apparent_angle", NAN))), anemo,
			_vitesse(vr) if is_finite(vr) else "--.-", TAILLE_PETITE + 1, false)
	return _fin_bloc(y, 72.0)


## Page Sea (UG 12-9) : cadrans du vent relatif (avant en haut) et vrai (Nord en haut, navire au cap gyro), valeurs
## dessous.
func _bloc_cadrans(y: float) -> float:
	_bloc(y, 150.0)
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var anemo := Protocole.INSTRUMENT_ANEMOMETRE
	var demi := (_lp - 9.0) * 0.5
	var r := minf(demi * 0.5 - 8.0, 46.0)
	var cap := _mesure.cap_vrai if _cap_valide() else NAN
	for k in 2:
		var x := 4.0 + k * demi
		_texte_dans(Rect2(x, y + 2.0, demi, 16.0), "Relative Wind" if k == 0 else "True Wind", LIBELLE, TAILLE_PETITE - 1,
				HORIZONTAL_ALIGNMENT_CENTER)
		var angle := float(a.get("apparent_angle" if k == 0 else "vrai_direction", NAN))
		HudEcdis.cadran_vent(_cv, Vector2(x + demi * 0.5, y + 22.0 + r), r, 0.0 if k == 0 else cap, angle,
				Color8(60, 90, 190), BLANC, VERT)
		var vitesse := float(a.get("apparent_vitesse" if k == 0 else "vrai_vitesse", NAN))
		var c1 := Rect2(x + 4.0, y + 126.0, demi * 0.5 - 6.0, 20.0)
		var c2 := Rect2(x + demi * 0.5, y + 126.0, demi * 0.5 - 6.0, 20.0)
		_creux(c1)
		_creux(c2)
		_valeur_dans(c1, _angle(angle), anemo, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
		_valeur_dans(c2, _vitesse(vitesse), anemo, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	return _fin_bloc(y, 150.0)


## Set and Drift (pages Environment et Sea) : courant déduit des mesures (poste/ecdis/calculs_ecdis.gd) ; tirets
## rouges si un capteur manque, orange sans mesure.
func _bloc_set_drift(y: float) -> float:
	_bloc(y, 52.0)
	var sd := Vector2(NAN, NAN)
	var eau := _vitesse_eau()
	if _mesure != null:
		sd = CalculsEcdis.set_derive(_mesure.vitesse_fond, _mesure.route_fond, eau.x, eau.y, _mesure.cap_vrai)
	var manque := ""
	for instrument: String in ["sog", "cog", Protocole.INSTRUMENT_LOCH, Protocole.INSTRUMENT_GYRO]:
		if _absent(instrument):
			manque = instrument
	var source := manque if not manque.is_empty() else "sog"
	_ligne(y + 4.0, "Set", _angle(sd.x), source, "", TAILLE_PETITE + 1, false)
	_ligne(y + 28.0, "Drift", _vitesse(sd.y), source, "", TAILLE_PETITE + 1, false)
	return _fin_bloc(y, 52.0)


func _bloc_profondeur(y: float, h_graphe: float) -> float:
	var hauteur := h_graphe + 64.0
	_bloc(y, hauteur)
	var d := _mesure.sondes[0] if _mesure != null and _mesure.sondes.size() > 0 else NAN
	_ligne(y + 4.0, "Depth", "%.1f m" % d if is_finite(d) else "", Protocole.INSTRUMENT_SONDEUR, "ECHO")
	var g := Rect2(12.0, y + 30.0, _lp - 64.0, h_graphe)
	_cv.draw_rect(g, GRAPHE)
	_cv.draw_rect(g, FILET_CLAIR, false, 1.0)
	var grille := PackedVector2Array()
	for m in range(0, int(PROFONDEUR_GRAPHE) + 1, 5):
		var yy := g.position.y + m / PROFONDEUR_GRAPHE * g.size.y
		grille.append_array([Vector2(g.position.x, yy), Vector2(g.end.x, yy)])
		if m % 10 == 0:
			_texte_dans(Rect2(g.end.x + 3.0, yy - 7.0, 40.0, 14.0), "%d m" % m, LIBELLE, TAILLE_PETITE - 2)
	_cv.draw_multiline(grille, Color(FILET_CLAIR, 0.5), 1.0)
	var securite := carte.isobathe_securite()
	if not is_finite(securite):
		securite = profondeurs["securite"]
	if securite <= PROFONDEUR_GRAPHE:
		var ys := g.position.y + securite / PROFONDEUR_GRAPHE * g.size.y
		_cv.draw_line(Vector2(g.position.x, ys), Vector2(g.end.x, ys), BLANC, 1.0)
		_texte_dans(Rect2(g.position.x, ys - 16.0, g.size.x, 14.0), "Safety Contour", BLANC, TAILLE_PETITE - 1,
				HORIZONTAL_ALIGNMENT_CENTER)
	# Calé sur l'heure de l'état reçu (même sans GPS), tracé borné au cadre.
	if is_finite(_heure_etat) and _profondeurs_hist.size() >= 2:
		var points := PackedVector2Array()
		for p in _profondeurs_hist:
			var xx := g.end.x - (_heure_etat - p.x) / HISTORIQUE_PROFONDEUR * g.size.x
			if xx >= g.position.x and xx <= g.end.x:
				points.append(Vector2(xx, g.position.y + clampf(p.y, 0.0, PROFONDEUR_GRAPHE) / PROFONDEUR_GRAPHE * g.size.y))
		if points.size() >= 2:
			_cv.draw_polyline(points, VERT, 1.5)
	for k in 3:
		_texte_dans(Rect2(g.position.x + k * g.size.x * 0.5 - 12.0, g.end.y + 1.0, 24.0, 14.0), str(10 - 5 * k), LIBELLE,
				TAILLE_PETITE - 2, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(Rect2(g.position.x, g.end.y + 14.0, g.size.x, 14.0), "History Time in Minutes", LIBELLE,
			TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
	return _fin_bloc(y, hauteur)


func _bloc_assiette(y: float) -> float:
	_bloc(y, 86.0)
	var cl := _instrument(Protocole.INSTRUMENT_CLINOMETRE)
	var tangage := -float(cl.get("assiette", NAN))
	var roulis := -float(cl.get("gite", NAN))
	var clino := Protocole.INSTRUMENT_CLINOMETRE
	var demi := (_lp - 9.0) * 0.5
	for k in 2:
		var x := 4.0 + k * demi
		var valeur := tangage if k == 0 else roulis
		_texte_dans(Rect2(x + 6.0, y + 4.0, 36.0, 20.0), "Pitch" if k == 0 else "Roll", BLANC, TAILLE_PETITE)
		var r := Rect2(x + 42.0, y + 4.0, demi - 48.0, 20.0)
		_creux(r)
		_valeur_dans(r, "%.1f°" % (snappedf(rad_to_deg(valeur), 0.1) + 0.0) if is_finite(valeur) else "", clino,
				TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
		_texte_dans(Rect2(x, y + 26.0, demi, 14.0), "Positive is Bow Down" if k == 0 else "Positive is Starboard Up",
				LIBELLE, TAILLE_PETITE - 2, HORIZONTAL_ALIGNMENT_CENTER)
		var centre := Vector2(x + demi * 0.5, y + 62.0)
		var angle := valeur if is_finite(valeur) else 0.0
		var forme := PackedVector2Array([Vector2(-34, -6), Vector2(30, -6), Vector2(38, -12), Vector2(36, 2),
				Vector2(-30, 8), Vector2(-36, 2)]) if k == 0 else PackedVector2Array([Vector2(-22, -10), Vector2(22, -10),
				Vector2(20, 4), Vector2(0, 14), Vector2(-20, 4)])
		_cv.draw_colored_polygon(Transform2D(angle if k == 0 else -angle, centre) * forme, LIBELLE)
		_cv.draw_line(centre - Vector2(demi * 0.42, 0.0), centre + Vector2(demi * 0.42, 0.0), FILET_CLAIR, 1.0)
	return _fin_bloc(y, 86.0)


func _bloc_position(y: float) -> float:
	_bloc(y, 52.0)
	var lat := _mesure.lat if _mesure != null else NAN
	var lon := _mesure.lon if _mesure != null else NAN
	var gps := Protocole.INSTRUMENT_GPS
	_ligne(y + 4.0, "POS", _latitude(lat) if is_finite(lat) else "", gps, _nom_source(gps, "GPS"), TAILLE_PETITE - 1)
	_ligne(y + 28.0, "", _longitude(lon) if is_finite(lon) else "", gps, _qualite(_instrument(gps), is_finite(lat)),
			TAILLE_PETITE - 1)
	return _fin_bloc(y, 52.0)


## Date et heure UTC du GPS et décalage du fuseau, en bas du panneau, dans un groupe.
func _bloc_heure() -> void:
	var y := size.y - 56.0
	_bloc(y, 52.0)
	var gps := _instrument("heure")
	var utc := float(gps.get("utc", NAN))
	var l := _lp - 9.0
	var r1 := Rect2(10.0, y + 4.0, l - 12.0, 20.0)
	var r2 := Rect2(10.0, y + 28.0, l - 56.0, 20.0)
	var r3 := Rect2(l - 42.0, y + 28.0, 40.0, 20.0)
	for r: Rect2 in [r1, r2, r3]:
		_creux(r)
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc))) if is_finite(utc) else {}
	_texte_dans(r1, "%02d %s %04d" % [t["day"], MOIS[int(t["month"]) - 1], t["year"]] if is_finite(utc) else "- - -",
			BLANC if is_finite(utc) else ROUGE, TAILLE_PETITE + 1, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(r2, "%02d:%02d:%02d UTC" % [t["hour"], t["minute"], t["second"]] if is_finite(utc) else "- - -",
			BLANC if is_finite(utc) else ROUGE, TAILLE_PETITE + 1, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(r3, "+0", BLANC, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)


## Qualité de la position (UG 3-10) ; « DR » en estime (position de l'ECDIS sur la source choisie).
func _qualite(gps: Dictionary, connue: bool) -> String:
	if not connue:
		return ""
	if gps.is_empty() and _capteurs.en_dr:
		return "DR"
	return "Differential" if float(gps.get("qualite", NAN)) == 2.0 else "Normal"


func _date_heure(gps: Dictionary) -> String:
	var utc := float(gps.get("utc", NAN))
	if not is_finite(utc):
		return "-- --- ---- --:--:-- UTC"
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc)))
	return "%02d %s %04d %02d:%02d:%02d UTC" % [t["day"], MOIS[int(t["month"]) - 1], t["year"], t["hour"], t["minute"],
			t["second"]]


func _instrument(nom: String) -> Dictionary:
	return _mesure.mesures.get(_capteur(nom), {}) if _mesure != null else {}  # sources de l'ECDIS (menu Sensors)


## Capteur de la sorte `sorte` (« gps », « cog », « rot »…) ; état reçu tel quel (mode labo) : COG, SOG et date du GPS, ROT
## du gyro de la place.
func _capteur(sorte: String) -> String:
	var c := _mesure.capteur(sorte)
	if c in ["cog", "sog", "heure"]:
		return _mesure.capteur(Protocole.INSTRUMENT_GPS)
	if c == "rot":
		return _mesure.capteur(Protocole.INSTRUMENT_GYRO)
	return c


## Champ en creux : fond sombre, bord haut plus clair, filet sombre en bas.
func _creux(r: Rect2) -> void:
	_cv.draw_rect(r, CHAMP)
	_cv.draw_line(r.position, Vector2(r.end.x, r.position.y), BORD_CHAMP, 1.0)
	_cv.draw_line(Vector2(r.position.x, r.end.y), r.end, FILET_SOMBRE, 1.0)


## Valeur d'un instrument : verte ; vide : petits tirets rouges sans l'instrument en service (UG 12-6), orange sans
## mesure.
func _valeur_dans(r: Rect2, texte: String, instrument: String, taille: int,
		alignement := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	if texte.is_empty():
		_texte_dans(r, "- - -", ROUGE if _absent(instrument) else ORANGE, taille, HORIZONTAL_ALIGNMENT_CENTER)
	elif instrument == Protocole.INSTRUMENT_GPS and _capteurs.en_dr:
		# Position estimée : dégradée en jaune, invalide en orangé (UG 3-8, 3-9).
		_texte_dans(r, texte, ORANGE if _capteurs.position_invalide else JAUNE, taille, alignement)
	else:
		_texte_dans(r, texte, VERT, taille, alignement)


func _texte_dans(r: Rect2, texte: String, teinte: Color, taille: int, alignement := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	if texte.is_empty():
		return
	var y := r.position.y + (r.size.y + _police.get_ascent(taille) - _police.get_descent(taille)) * 0.5
	_cv.draw_string(_police, Vector2(r.position.x + 2.0, y), texte, alignement, maxf(r.size.x - 4.0, 1.0), taille, teinte)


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


func _texte_centre(cible: CanvasItem, p: Vector2, texte: String, teinte: Color, taille: int) -> void:
	var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	cible.draw_string(_police, p - Vector2(largeur * 0.5, 0.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, teinte)


## Libellé de la source d'une valeur (UG 2-7 : la source suit chaque valeur) : préfixe et numéro du capteur choisi
## (« GPS1 », « GYR2 », « Gyro1 ») ; « DR » pour la position estimée choisie.
func _nom_source(sorte: String, prefixe: String) -> String:
	if _mesure == null:
		return prefixe
	var c := _capteur(sorte)
	return "DR" if c == CapteursEcdis.DR else prefixe + c.right(1)


func _absent(instrument: String) -> bool:
	if _mesure != null and _mesure.capteur(instrument) == CapteursEcdis.DR:
		return false                            # estime : calculée par l'ECDIS
	return _mesure == null or not _mesure.instruments.has(_capteur(instrument))


# --- Textes ----------------------------------------------------------------------------------------------------------

static func _angle(rad: float) -> String:
	return "" if not is_finite(rad) else "%05.1f°" % fposmod(rad_to_deg(rad), 360.0)


static func _vitesse(ms: float) -> String:
	return "" if not is_finite(ms) else "%4.1f kn" % (ms / NOEUD)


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


## Type de navire (ITU-R M.1371-5, tableau 53).
static func _type_navire(code: int) -> String:
	if code >= 60 and code <= 69:
		return "Passenger"
	if code >= 70 and code <= 79:
		return "Cargo"
	if code >= 80 and code <= 89:
		return "Tanker"
	match code:
		30:
			return "Fishing"
		31, 32:
			return "Towing"
		35:
			return "Military"
		36:
			return "Sailing"
		37:
			return "Pleasure Craft"
		50:
			return "Pilot Vessel"
		52:
			return "Tug"
	return "Unknown" if code == 0 else str(code)


# --- Menu et fenêtres flottantes ------------------------------------------------------------------------------------

func _boite(fond: Color, bord: Color, marge := 4.0) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = fond
	b.border_color = bord
	b.set_border_width_all(1)
	b.set_content_margin_all(marge)
	return b


## Thème des fenêtres, du menu, des listes et dialogues, couleurs multipliées par `k` (Dusk, Night : listes et
## dialogues sont des fenêtres à part, hors du modulate des contrôles) : corps sombre, boutons gris-mauve, rubriques du
## Main Menu sur cases plates (choisie en mauve clair), champs en creux à valeur verte, libellés gris clair, survol jaune.
func _remplir_theme(theme: Theme, k: float) -> void:
	var f := func(c: Color) -> Color: return Color(c.r * k, c.g * k, c.b * k, c.a)
	theme.default_font = _police
	theme.default_font_size = TAILLE_PETITE + 1
	for type: String in ["PanelContainer", "PopupMenu", "AcceptDialog"]:
		theme.set_stylebox("panel", type, _boite(f.call(CORPS_FENETRE), f.call(FILET_CLAIR), 6.0))
	var bouton := _boite(f.call(BOUTON_FENETRE), f.call(FILET_SOMBRE), 3.0)
	var actif := _boite(f.call(BOUTON_FENETRE_ACTIF), f.call(FILET_SOMBRE), 3.0)
	for type: String in ["Button", "OptionButton"]:
		for etat: String in ["normal", "hover", "disabled"]:
			theme.set_stylebox(etat, type, bouton)
		theme.set_stylebox("pressed", type, actif)
		theme.set_stylebox("hover_pressed", type, actif)
		theme.set_stylebox("focus", type, StyleBoxEmpty.new())
		theme.set_color("font_color", type, f.call(BLANC))
		theme.set_color("font_hover_color", type, f.call(JAUNE))
		theme.set_color("font_pressed_color", type, f.call(BLANC))
		theme.set_color("font_hover_pressed_color", type, f.call(JAUNE))
		theme.set_color("font_focus_color", type, f.call(BLANC))
	theme.add_type("BoutonMenu")
	theme.set_type_variation("BoutonMenu", "Button")
	# Cases en léger relief : filet clair en haut, le fond du menu fait le filet sombre entre deux cases.
	var case_menu := _boite(f.call(CASE_MENU), f.call(RELIEF_MENU), 2.0)
	var choisie := _boite(f.call(CHOISI_MENU), f.call(RELIEF_MENU), 2.0)
	for b: StyleBoxFlat in [case_menu, choisie]:
		b.set_border_width_all(0)
		b.border_width_top = 1
	for etat: String in ["normal", "hover", "disabled"]:
		theme.set_stylebox(etat, "BoutonMenu", case_menu)
	theme.set_stylebox("pressed", "BoutonMenu", choisie)
	theme.set_stylebox("hover_pressed", "BoutonMenu", choisie)
	theme.set_color("font_color", "BoutonMenu", f.call(TEXTE_MENU))
	theme.set_color("font_pressed_color", "BoutonMenu", f.call(BLANC))
	theme.set_color("font_hover_color", "BoutonMenu", f.call(JAUNE))
	theme.set_color("font_hover_pressed_color", "BoutonMenu", f.call(JAUNE))
	theme.set_font_size("font_size", "BoutonMenu", TAILLE_PETITE + 1)
	var vide := StyleBoxEmpty.new()
	vide.set_content_margin_all(2.0)
	for etat: String in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		theme.set_stylebox(etat, "CheckBox", vide)
	theme.set_color("font_color", "CheckBox", f.call(LIBELLE))
	theme.set_color("font_pressed_color", "CheckBox", f.call(BLANC))
	theme.set_color("font_hover_color", "CheckBox", f.call(JAUNE))
	theme.set_color("font_hover_pressed_color", "CheckBox", f.call(JAUNE))
	theme.set_stylebox("normal", "LineEdit", _boite(f.call(CHAMP), f.call(BORD_CHAMP), 3.0))
	theme.set_stylebox("focus", "LineEdit", _boite(f.call(CHAMP), f.call(JAUNE), 3.0))
	theme.set_color("font_color", "LineEdit", f.call(VERT))
	theme.set_color("font_color", "Label", f.call(LIBELLE))
	theme.set_color("font_color", "PopupMenu", f.call(LIBELLE))
	theme.set_color("font_hover_color", "PopupMenu", f.call(JAUNE))
	theme.set_color("font_separator_color", "PopupMenu", f.call(BLANC))
	theme.set_stylebox("hover", "PopupMenu", _boite(f.call(BOUTON_FENETRE), f.call(BOUTON_FENETRE), 2.0))
	theme.set_stylebox("panel", "ItemList", _boite(f.call(CHAMP), f.call(BORD_CHAMP), 3.0))
	theme.set_stylebox("selected", "ItemList", _boite(f.call(BOUTON_FENETRE_ACTIF), f.call(BOUTON_FENETRE_ACTIF), 1.0))
	theme.set_stylebox("selected_focus", "ItemList", _boite(f.call(BOUTON_FENETRE_ACTIF), f.call(JAUNE), 1.0))
	theme.set_color("font_color", "ItemList", f.call(VERT))
	theme.set_color("font_selected_color", "ItemList", f.call(BLANC))


## Main Menu (UG 2-7, 2-11) collé en bas à droite, au-dessus de la Lower Toolbar et de Show Menu : sous-menu choisi en
## haut (titre blanc sur sa bande, entrées en cases pleine largeur), puis « Main Menu » blanc et grand sur sa bande, puis
## les rubriques en grille de deux colonnes (cases mauves en léger relief, rubrique choisie en mauve clair). Une rubrique
## se choisit au clic (pas au survol : le curseur passe d'une rubrique à l'autre sans rien changer) ; une entrée ouvre sa
## fenêtre, qui y reste en surbrillance tant qu'elle est ouverte, et la referme au second clic (UG 2-11).
func _construire_menu() -> void:
	_menu = PanelContainer.new()
	_menu.name = "Menu"
	_menu.theme = _theme
	_menu.visible = false
	_menu.add_theme_stylebox_override("panel", _boite(FOND_MENU, FILET_SOMBRE, 1.0))
	add_child(_menu)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 1)
	colonne.custom_minimum_size = Vector2(LARGEUR_MAIN_MENU, 0.0)
	_menu.add_child(colonne)
	_titre_sous_menu = _titre_menu("", TAILLE)
	colonne.add_child(_titre_sous_menu)
	_liste_sous_menu = VBoxContainer.new()
	_liste_sous_menu.add_theme_constant_override("separation", 1)
	colonne.add_child(_liste_sous_menu)
	colonne.add_child(_titre_menu("Main Menu", TAILLE + 2))
	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", 1)
	grille.add_theme_constant_override("v_separation", 1)
	colonne.add_child(grille)
	for entree: Array in SOUS_MENUS:
		var bouton := _bouton_menu(entree[0], true)
		bouton.toggle_mode = true
		bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var nom: String = entree[0]
		bouton.pressed.connect(func() -> void: _choisir_sous_menu(nom))
		grille.add_child(bouton)
		_boutons_menu[nom] = bouton
	_choisir_sous_menu("")


## Titre du menu : texte blanc gras centré sur sa bande sombre.
func _titre_menu(texte: String, taille: int) -> Label:
	var titre := Label.new()
	titre.text = texte
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titre.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	titre.custom_minimum_size = Vector2(0.0, H_CASE_MENU + 2.0)
	titre.add_theme_stylebox_override("normal", _boite(BANDE_MENU, BANDE_MENU, 1.0))
	titre.add_theme_color_override("font_color", BLANC)
	titre.add_theme_font_override("font", _police_grasse)
	titre.add_theme_font_size_override("font_size", taille)
	return titre


func _choisir_sous_menu(nom: String) -> void:
	_rubrique = nom
	_titre_sous_menu.text = nom
	_titre_sous_menu.visible = not nom.is_empty()
	for enfant in _liste_sous_menu.get_children():
		_liste_sous_menu.remove_child(enfant)
		enfant.queue_free()
	for cle: String in _boutons_menu:
		(_boutons_menu[cle] as Button).set_pressed_no_signal(cle == nom)
	for entree: Array in SOUS_MENUS:
		if entree[0] != nom:
			continue
		for element: Array in entree[1]:
			var bouton := _bouton_menu(element[0], true)
			bouton.toggle_mode = true
			var fonction: String = element[1]
			bouton.set_meta("fonction", fonction)
			bouton.pressed.connect(func() -> void: _choisir_fonction_menu(fonction))
			_liste_sous_menu.add_child(bouton)
	_maj_entrees_menu()
	_menu.reset_size()


## Entrée du sous-menu : ouvre la fonction, ou ferme sa fenêtre si elle est déjà ouverte (UG 2-11).
## UG 2-11 : la fenêtre s'ouvre en haut à droite, juste au-dessus du sous-menu ; elle remplace la fenêtre ouverte avant
## depuis le menu, sauf si celle-ci a été déplacée.
func _choisir_fonction_menu(fonction: String) -> void:
	var f := _fenetre_de(fonction)
	if f != null and f.visible:
		f.visible = false
		_fenetre_fermee(f)
	else:
		var avant := _fenetre_menu
		if avant != null and is_instance_valid(avant) and avant.visible and not bool(avant.get_meta("deplacee", false)):
			avant.visible = false
			_fenetre_fermee(avant)
		_ouvrir_fonction(fonction)
		_fonction_menu = fonction
		f = _fenetre_de(fonction)
		if f != null and f.visible:
			_fenetre_menu = f
			f.set_meta("deplacee", false)
			_placer_fenetre_menu.call_deferred(f)
	_maj_entrees_menu()


func _placer_fenetre_menu(f: Control) -> void:
	if not is_instance_valid(f):
		return
	f.reset_size()
	var haut_menu := _menu.position.y if _menu.visible else size.y - _menu.size.y
	f.position = Vector2(size.x - f.size.x - 2.0, maxf(H_HAUT + 2.0, haut_menu - f.size.y - 2.0))


## Entrées du sous-menu en surbrillance quand leur fenêtre est ouverte (UG 2-11).
func _maj_entrees_menu() -> void:
	for bouton: Button in _liste_sous_menu.get_children():
		var f := _fenetre_de(str(bouton.get_meta("fonction", "")))
		bouton.set_pressed_no_signal(f != null and f.visible)


## Fenêtre d'une fonction du Main Menu (null : aucune connue).
func _fenetre_de(fonction: String) -> Control:
	match fonction:
		"cible":
			return _f_cible
		"liste":
			return _f_liste
		"distance":
			return _f_distance
		"requete":
			return _f_requete
		"dangers":
			return _veille._f
		"alertes":
			return _alertes._f
		"sourdine":
			return _alertes._f_sourdine
		"chart", "display", "ais", "limites", "brilliance":
			return _fenetre if _fonction == fonction else null
	for module: Variant in [_capteurs, _lignes, _historique]:
		var f: Control = module.fenetre(fonction)
		if f != null:
			return f
	return _routes._f.get(fonction)


## Show Menu (UG 2-7) : le survol ouvre le Main Menu ; il reste ouvert tant que le curseur est sur Show Menu, dans le
## menu ou dans la fenêtre qu'il vient d'ouvrir, et se ferme DELAI_MENU ms après son départ. Un clic sur Show Menu
## l'ouvre et le tient ouvert (écran tactile, sans survol ; la notice ne parle que du survol), un second clic le ferme.
func _basculer_menu() -> void:
	_menu_tenu = not (_menu.visible and _menu_tenu)
	_menu.visible = _menu_tenu
	_menu_ms = Time.get_ticks_msec()
	_maj_entrees_menu()


func _bouton_menu(texte: String, rubrique := false) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	if rubrique:
		bouton.theme_type_variation = &"BoutonMenu"
		bouton.custom_minimum_size = Vector2(0.0, H_CASE_MENU)
	return bouton


## Fenêtre flottante (UG 2-11) : barre de titre grise au titre blanc, ^ (replier) et X (fermer), déplacée en tirant sa
## barre ; corps sombre. Rend [cadre, titre, corps].
func _creer_fenetre(nom: String, position_depart: Vector2) -> Array:
	var cadre := PanelContainer.new()
	cadre.name = nom
	cadre.theme = _theme
	cadre.visible = false
	cadre.add_theme_stylebox_override("panel", _boite(CORPS_FENETRE, FILET_CLAIR, 2.0))
	add_child(cadre)
	cadre.position = position_depart
	_fenetres.append(cadre)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 4)
	cadre.add_child(colonne)
	var tete := PanelContainer.new()
	tete.add_theme_stylebox_override("panel", _boite(TITRE_FENETRE, TITRE_FENETRE, 2.0))
	tete.mouse_default_cursor_shape = Control.CURSOR_MOVE
	colonne.add_child(tete)
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 2)
	tete.add_child(ligne)
	var titre := Label.new()
	titre.text = nom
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
	fermer.pressed.connect(func() -> void:
		cadre.visible = false
		_fenetre_fermee(cadre))
	ligne.add_child(fermer)
	colonne.add_child(marge)
	tete.gui_input.connect(func(e: InputEvent) -> void:
		var m := e as InputEventMouseMotion
		if m != null and (m.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
			cadre.set_meta("deplacee", true)          # déplacée : gardée à l'ouverture d'une autre fonction (UG 2-11)
			cadre.position = (cadre.position + m.relative).clamp(Vector2.ZERO, size - Vector2(60.0, 24.0)))
	return [cadre, titre, corps]


## Fermer la Distance Line efface la ligne (UG 5-34) ; fermer le Chart Query efface sa sélection.
func _fenetre_fermee(cadre: PanelContainer) -> void:
	if cadre == _f_distance:
		_distance.clear()
	elif cadre == _f_requete:
		_requete_on = false
		_effacer_requete()
	elif cadre == _historique._f_mob:
		_historique.fermee()
	_vue_changee()
	_redessiner_barres()


func _basculer(cadre: PanelContainer) -> void:
	cadre.visible = not cadre.visible
	cadre.reset_size()
	if not cadre.visible:
		_fenetre_fermee(cadre)
	_redessiner_barres()


## Label de valeur en creux (vert).
func _champ(largeur: float) -> Label:
	var champ := Label.new()
	champ.add_theme_stylebox_override("normal", _boite(CHAMP, BORD_CHAMP, 3.0))
	champ.add_theme_color_override("font_color", VERT)
	champ.custom_minimum_size = Vector2(largeur, 0.0)
	return champ


func _construire_fenetres() -> void:
	var f := _creer_fenetre("Fonction", Vector2.ZERO)
	_fenetre = f[0]
	_titre_fenetre = f[1]
	_corps_fenetre = f[2]
	# Cursor (UG 3-10).
	var c := _creer_fenetre("Cursor", Vector2.ZERO)
	_f_curseur = c[0]
	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", 3)
	grille.add_theme_constant_override("v_separation", 3)
	(c[2] as VBoxContainer).add_child(grille)
	_valeurs_curseur.clear()
	for i in 6:
		_valeurs_curseur.append(_champ(82.0 if i in [3, 4] else 180.0))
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
	# Selected Target (UG 9-11 à 9-15) : Target Data et AIS Info.
	var s := _creer_fenetre("Selected Target", Vector2.ZERO)
	_f_cible = s[0]
	var colonnes := HBoxContainer.new()
	colonnes.add_theme_constant_override("separation", 10)
	(s[2] as VBoxContainer).add_child(colonnes)
	for section: Array in [["Target Data", ["Target", "Range", "True Bearing", "CPA", "TCPA", "BCR", "BCT", "Heading",
			"COG", "SOG", "ROT"]], ["AIS Info", ["Name", "Class", "MMSI", "Call Sign", "IMO", "Vessel Type", "Length",
			"Beam", "Draught", "Destination", "ETA", "Nav Status", "Time"]]]:
		var corps := VBoxContainer.new()
		colonnes.add_child(corps)
		var titre := Label.new()
		titre.text = section[0]
		titre.add_theme_color_override("font_color", BLANC)
		titre.add_theme_font_override("font", _police_grasse)
		corps.add_child(titre)
		var g := GridContainer.new()
		g.columns = 2
		g.add_theme_constant_override("v_separation", 1)
		corps.add_child(g)
		for cle: String in section[1]:
			var l := Label.new()
			l.text = cle
			l.custom_minimum_size = Vector2(84.0, 0.0)
			l.add_theme_font_size_override("font_size", TAILLE_PETITE)
			g.add_child(l)
			var v := _champ(176.0)
			v.add_theme_font_size_override("font_size", TAILLE_PETITE)
			g.add_child(v)
			_valeurs_fiche[cle] = v
	# Multiple Targets (UG 9-17).
	var m := _creer_fenetre("Multiple Targets", Vector2.ZERO)
	_f_liste = m[0]
	var tris := HBoxContainer.new()
	var groupe := ButtonGroup.new()
	for entree: Array in [["CPA", "cpa"], ["TCPA", "tcpa"], ["Range", "range"]]:
		var b := _bouton_menu(entree[0])
		b.toggle_mode = true
		b.button_group = groupe
		b.button_pressed = tri == entree[1]
		b.custom_minimum_size = Vector2(70.0, 0.0)
		var cle: String = entree[1]
		b.pressed.connect(func() -> void:
			tri = cle
			_liste_ms = 0
			_maj_liste()
			_enregistrer())
		tris.add_child(b)
	(m[2] as VBoxContainer).add_child(tris)
	_liste_lignes = GridContainer.new()
	_liste_lignes.columns = 4
	_liste_lignes.add_theme_constant_override("h_separation", 2)
	_liste_lignes.add_theme_constant_override("v_separation", 2)
	(m[2] as VBoxContainer).add_child(_liste_lignes)
	# Distance Line (UG 5-33).
	var d := _creer_fenetre("Distance Line", Vector2.ZERO)
	_f_distance = d[0]
	_distance_lignes = VBoxContainer.new()
	(d[2] as VBoxContainer).add_child(_distance_lignes)
	var effacer := _bouton_menu("Clear")
	effacer.pressed.connect(func() -> void:
		_distance.clear()
		_maj_distance()
		_dessus.queue_redraw())
	(d[2] as VBoxContainer).add_child(effacer)
	_maj_distance()
	# Chart Query (UG 4-67 à 4-69) : Results, Description, flèches, Query On/Off, Clear Query.
	var q := _creer_fenetre("Chart Query", Vector2.ZERO)
	_f_requete = q[0]
	var cq: VBoxContainer = q[2]
	var r_titre := Label.new()
	r_titre.text = "Results"
	r_titre.add_theme_color_override("font_color", BLANC)
	cq.add_child(r_titre)
	_requete_liste = ItemList.new()
	_requete_liste.custom_minimum_size = Vector2(300.0, 110.0)
	_requete_liste.item_selected.connect(_choisir_objet)
	cq.add_child(_requete_liste)
	var fleches := HBoxContainer.new()
	for k in 2:
		var b := _bouton_menu("▲" if k == 0 else "▼")
		var sens := -1 if k == 0 else 1
		b.pressed.connect(func() -> void:
			if _requete.is_empty():
				return
			var choix := _requete_liste.get_selected_items()
			var i := clampi((choix[0] if not choix.is_empty() else 0) + sens, 0, _requete.size() - 1)
			_requete_liste.select(i)
			_choisir_objet(i))
		fleches.add_child(b)
	cq.add_child(fleches)
	var d_titre := Label.new()
	d_titre.text = "Description"
	d_titre.add_theme_color_override("font_color", BLANC)
	cq.add_child(d_titre)
	_requete_texte = Label.new()
	_requete_texte.custom_minimum_size = Vector2(300.0, 0.0)
	_requete_texte.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_requete_texte.add_theme_color_override("font_color", VERT)
	_requete_texte.add_theme_stylebox_override("normal", _boite(CHAMP, BORD_CHAMP, 4.0))
	cq.add_child(_requete_texte)
	var bas := HBoxContainer.new()
	_requete_bouton = _bouton_menu("Query Off")
	_requete_bouton.toggle_mode = true
	_requete_bouton.toggled.connect(func(oui: bool) -> void:
		_requete_on = oui
		_requete_ms = Time.get_ticks_msec()
		_maj_bouton_requete())
	bas.add_child(_requete_bouton)
	var vider := _bouton_menu("Clear Query")
	vider.pressed.connect(_effacer_requete)
	bas.add_child(vider)
	cq.add_child(bas)
	# Docking (UG 12-2) : dessinée comme les groupes du CID.
	var k := _creer_fenetre("Docking", Vector2.ZERO)
	_f_docking = k[0]
	var dessin := Control.new()
	dessin.custom_minimum_size = Vector2(280.0, 300.0)
	dessin.draw.connect(func() -> void: _dessiner_docking(dessin))
	(k[2] as VBoxContainer).add_child(dessin)
	_placer_fenetres()


func _dessiner_docking(dessin: Control) -> void:
	var cv := _cv
	var lp := _lp
	_cv = dessin
	_lp = dessin.size.x
	var zones := _zones.duplicate()
	var y := _bloc_cap(0.0, "HDG", _mesure.cap_vrai if _mesure != null else NAN, _nom_source(Protocole.INSTRUMENT_GYRO, "Gyro"), Protocole.INSTRUMENT_GYRO, true)
	y = _bloc_cog_rot(y)
	_bloc_sog(y, "SOG", true)
	_zones = zones
	_cv = cv
	_lp = lp


func _placer_fenetres() -> void:
	if _fenetre == null or size.x <= 0.0:
		return
	if not _fenetres_placees and _historique._f != null:
		_fenetres_placees = true
		_fenetre.position = Vector2(size.x - 330.0, H_HAUT + 30.0)
		_f_curseur.position = Vector2(_l_panneau + 70.0, size.y - H_BAS - 200.0)
		_f_cible.position = Vector2(_l_panneau + 60.0, H_HAUT + 40.0)
		_f_liste.position = Vector2(size.x - 640.0, H_HAUT + 30.0)
		_f_distance.position = Vector2(_l_panneau + 70.0, H_HAUT + 60.0)
		_f_requete.position = Vector2(_l_panneau + 60.0, H_HAUT + 60.0)
		_f_docking.position = Vector2(_l_panneau + 400.0, H_HAUT + 60.0)
		_veille._f.position = Vector2(size.x - 290.0, H_HAUT + 4.0)
		for f: Control in [_capteurs._f, _lignes._f_pi, _lignes._f_cl, _historique._f, _historique._f_mob]:
			f.position = Vector2(size.x - 360.0, H_HAUT + 4.0)
		_alertes._f.position = Vector2(size.x - 640.0, H_HAUT + 4.0)
		_alertes._f_sourdine.position = Vector2(size.x - 640.0, H_HAUT + 330.0)


## Fonctions du Main Menu et des boutons : fenêtres dédiées, ou fenêtre des réglages refaite à chaque ouverture.
func _ouvrir_fonction(fonction: String) -> void:
	if _routes.ouvrir(fonction) or _capteurs.ouvrir(fonction) or _lignes.ouvrir(fonction) or _historique.ouvrir(fonction):
		return
	match fonction:
		"cible":
			_maj_fiche()
			_f_cible.visible = true
			_f_cible.reset_size()
			return
		"liste":
			_liste_ms = 0
			_maj_liste()
			_f_liste.visible = true
			return
		"distance":
			_f_distance.visible = true
			_f_distance.reset_size()
			return
		"requete":
			_f_requete.visible = true
			_f_requete.reset_size()
			_redessiner_barres()
			return
		"dangers":
			_veille.ouvrir()
			return
		"alertes":
			_alertes.ouvrir()
			return
		"sourdine":
			_alertes.ouvrir_sourdine()
			return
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
		"ais":
			_titre_fenetre.text = "AIS Display"
			_remplir_ais()
		"limites":
			_titre_fenetre.text = "Limits and Settings"
			_section("Closest Point of Approach")
			_nombre_regle("CPA Limit (NM)", limite_cpa, 0.1, 20.0, 0.1, func(v: float) -> void: limite_cpa = v)
			_nombre_regle("TCPA Limit (min)", limite_tcpa, 1.0, 99.0, 1.0, func(v: float) -> void: limite_tcpa = v)
		"brilliance":
			_titre_fenetre.text = "Day Night Modes"
			var ligne := HBoxContainer.new()
			_corps_fenetre.add_child(ligne)
			var groupe := ButtonGroup.new()
			for i in PALETTES.size():
				var bouton := _bouton_menu(PALETTES[i][1])
				bouton.toggle_mode = true
				bouton.button_group = groupe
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


func _section(texte: String) -> void:
	var titre := Label.new()
	titre.text = texte
	titre.add_theme_color_override("font_color", BLANC)
	_corps_fenetre.add_child(titre)


func _case_cochee(texte: String, valeur: bool, changer: Callable) -> void:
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


## Chart Settings (UG 4-75 à 4-83) : Layers, Symbology, Depths. Important Text retiré : le rendu n'a aucun texte de ce
## groupe.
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
	_case_cochee("Scamin Filtering", scamin, func(oui: bool) -> void: scamin = oui)
	_case_cochee("Four Shade Depths", quatre_teintes, func(oui: bool) -> void: quatre_teintes = oui)
	_section("Other Text")
	_case_cochee("Names", noms, func(oui: bool) -> void: noms = oui)
	_case_cochee("Light Description", feux, func(oui: bool) -> void: feux = oui)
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


func _remplir_display() -> void:
	_section("Vectors")
	_nombre_regle("Vector Time (min)", duree_vecteur, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX, 0.5,
			func(v: float) -> void: duree_vecteur = v)
	_case_cochee("Time Marks", graduations, func(oui: bool) -> void: graduations = oui)
	_section("Predictor")
	_case_cochee("Predicted Ship", silhouettes, func(oui: bool) -> void: silhouettes = oui)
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
	_case_cochee("Curved Vector", vecteur_courbe, func(oui: bool) -> void: vecteur_courbe = oui)


## AIS Display (UG 9-23) : Enable Input, Activate on CPA/TCPA/BCR, filtre des cibles dormantes, Set All to Sleeping,
## nombre de cibles.
func _remplir_ais() -> void:
	_section("Settings")
	_case_cochee("Enable Input", ais_entree, func(oui: bool) -> void:
		ais_entree = oui
		_analyser_cibles()
		_maj_fenetres_cibles())
	_case_cochee("Activate on CPA/TCPA/BCR", activer_auto, func(oui: bool) -> void: activer_auto = oui)
	_section("Filter Settings")
	_case_cochee("Sleeping Targets", dormantes, func(oui: bool) -> void: dormantes = oui)
	var dormir := _bouton_menu("Set All to Sleeping")
	dormir.pressed.connect(func() -> void:
		_activees.clear()
		_dessus.queue_redraw())
	_corps_fenetre.add_child(dormir)
	var compte := Label.new()
	compte.text = "Targets: %d   Activated: %d" % [_cibles.size(), _activees.size()]
	_corps_fenetre.add_child(compte)


## Fiche de la cible choisie (UG 9-11 à 9-15) ; tirets sans donnée ; orange si la cible est perdue ou si les données
## propres manquent (UG 9-12), sauf identifiant, nom et type.
func _maj_fiche() -> void:
	if _f_cible == null:
		return
	var c := _cible(_choisie)
	var valeurs := {}
	for cle: String in _valeurs_fiche:
		valeurs[cle] = "---"
	var invalide := c.is_empty() or bool(c["perdue"]) or _mesure == null or not is_finite(_mesure.vitesse_fond)
	if not c.is_empty():
		var d: Dictionary = c["d"]
		var nom := str(c["nom"])
		valeurs["Target"] = "%d  %s" % [int(c["num"]), nom]
		valeurs["Range"] = _nm(float(c["dist"]))
		valeurs["True Bearing"] = _angle(float(c["rlv"]))
		valeurs["CPA"] = _nm(float(c["cpa"]))
		valeurs["TCPA"] = "%.1f min" % (float(c["tcpa"]) / 60.0) if is_finite(float(c["tcpa"])) else ""
		# Pas de passage devant l'étrave (temps ou distance non positifs) : « --.- » (UG 9-12).
		valeurs["BCR"] = _nm(float(c["bcr"])) if is_finite(float(c["bcr"])) else "--.-"
		valeurs["BCT"] = "%.1f min" % (float(c["bct"]) / 60.0) if is_finite(float(c["bct"])) else "--.-"
		valeurs["Heading"] = _angle(CiblesAis.nombre(d, "cap"))
		valeurs["COG"] = _angle(CiblesAis.nombre(d, "cog"))
		valeurs["SOG"] = _vitesse(CiblesAis.nombre(d, "sog"))
		var rot := CiblesAis.nombre(d, "rot")
		valeurs["ROT"] = "%+.0f °/min" % rad_to_deg(rot * 60.0) if is_finite(rot) else ""
		valeurs["Name"] = nom
		valeurs["Class"] = "A"
		valeurs["MMSI"] = str(int(c["mmsi"]))
		valeurs["Call Sign"] = str(d.get("indicatif", ""))
		valeurs["IMO"] = str(int(d.get("imo", 0))) if int(d.get("imo", 0)) > 0 else ""
		valeurs["Vessel Type"] = _type_navire(int(d.get("type_navire", 0))) if d.has("type_navire") else ""
		var l := CiblesAis.nombre(d, "a") + CiblesAis.nombre(d, "b")
		var b := CiblesAis.nombre(d, "c") + CiblesAis.nombre(d, "d")
		valeurs["Length"] = "%d m" % int(l) if is_finite(l) and l > 0.0 else ""
		valeurs["Beam"] = "%d m" % int(b) if is_finite(b) and b > 0.0 else ""
		var tirant := CiblesAis.nombre(d, "tirant")
		valeurs["Draught"] = "%.1f m" % tirant if is_finite(tirant) else ""
		valeurs["Destination"] = str(d.get("destination", ""))
		var eta := str(d.get("eta", ""))
		valeurs["ETA"] = "%s %s %s:%s UTC" % [eta.substr(2, 2), MOIS[clampi(eta.substr(0, 2).to_int(), 1, 12) - 1],
				eta.substr(4, 2), eta.substr(6, 2)] if eta.length() == 8 else ""
		var statut := int(d.get("statut", 15))
		valeurs["Nav Status"] = STATUTS[statut] if statut >= 0 and statut < STATUTS.size() else str(statut)
		valeurs["Time"] = "%d s" % int(float(c["age"])) + ("  Lost" if bool(c["perdue"]) else "")
	for cle: String in _valeurs_fiche:
		var label: Label = _valeurs_fiche[cle]
		var texte := str(valeurs[cle])
		label.text = texte if not texte.is_empty() else "---"
		var fixe := cle in ["Target", "Name", "Class", "MMSI", "Vessel Type"]
		label.add_theme_color_override("font_color", ORANGE if invalide and not fixe and not c.is_empty() else VERT)


static func _nm(m: float) -> String:
	return "%.2f NM" % (m / MILLE) if is_finite(m) else ""


## Multiple Targets (UG 9-17) : cibles activées, triées par CPA (TCPA positif seulement), TCPA ou distance ; huit au plus ;
## clic : sélection.
func _maj_liste() -> void:
	if _f_liste == null or not _f_liste.visible and _liste_ms != 0:
		return
	if Time.get_ticks_msec() - _liste_ms < 1000 and _liste_ms != 0:
		return
	_liste_ms = Time.get_ticks_msec()
	var liste: Array[Dictionary] = []
	for c in _cibles:
		if not _activees.has(int(c["mmsi"])):
			continue
		if tri != "range" and not (is_finite(float(c["tcpa"])) and float(c["tcpa"]) > 0.0):
			continue
		liste.append(c)
	var cle := {"cpa": "cpa", "tcpa": "tcpa", "range": "dist"}[tri] as String
	liste.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var x := float(a[cle])
		var y := float(b[cle])
		return x < y if is_finite(x) and is_finite(y) else is_finite(x))
	liste = liste.slice(0, CIBLES_LISTE_MAX)
	# Lignes refaites seulement si la suite des MMSI change ; sinon mises à jour en place (un clic n'est pas perdu).
	var mmsis := PackedInt64Array()
	for c in liste:
		mmsis.append(int(c["mmsi"]))
	if mmsis != _liste_mmsi:
		_liste_mmsi = mmsis
		for enfant in _liste_lignes.get_children():
			_liste_lignes.remove_child(enfant)
			enfant.queue_free()
		for titre: String in ["ID", "CPA", "TCPA", "Range"]:
			var l := Label.new()
			l.text = titre
			l.custom_minimum_size = Vector2(150.0 if titre == "ID" else 74.0, 0.0)
			_liste_lignes.add_child(l)
		for mmsi in mmsis:
			for k in 4:
				var b := _bouton_menu("")
				b.alignment = HORIZONTAL_ALIGNMENT_LEFT
				b.custom_minimum_size = Vector2(150.0 if k == 0 else 74.0, 0.0)
				var m := mmsi
				b.pressed.connect(func() -> void: _choisir(m))
				_liste_lignes.add_child(b)
	for i in liste.size():
		var c := liste[i]
		var textes := ["▲ %d %s" % [int(c["num"]), str(c["nom"]).left(12)], _nm(float(c["cpa"])),
				"%.1f min" % (float(c["tcpa"]) / 60.0) if is_finite(float(c["tcpa"])) else "", _nm(float(c["dist"]))]
		for k in 4:
			var b := _liste_lignes.get_child(4 + 4 * i + k) as Button
			b.text = str(textes[k]) if not str(textes[k]).is_empty() else "---"
			b.add_theme_color_override("font_color", _c("DNGHL") if bool(c["dangereuse"]) else VERT)
	_f_liste.reset_size()


func _maj_fenetres_cibles() -> void:
	if _f_cible != null and _f_cible.visible:
		_maj_fiche()
	if _f_liste != null and _f_liste.visible:
		_maj_liste()


## Distance Line : relèvement et distance de chaque segment, total (UG 5-33).
func _maj_distance() -> void:
	if _distance_lignes == null:
		return
	for enfant in _distance_lignes.get_children():
		enfant.queue_free()
	var total := 0.0
	for k in _distance.size() - 1:
		var r := _relevement(_distance[k], _distance[k + 1])
		total += r.y
		var l := _champ(260.0)
		l.text = "Leg %d   %05.1f°T   %.2f NM" % [k + 1, rad_to_deg(r.x), r.y / MILLE]
		_distance_lignes.add_child(l)
	var t := _champ(260.0)
	t.text = "Total   %.2f NM" % (total / MILLE) if _distance.size() >= 2 else "Left click on the chart to add points"
	_distance_lignes.add_child(t)
	_f_distance.reset_size()


## HUD widgets (UG 12-4) : sur la carte, valeurs mesurées.
func _basculer_hud(genre: String) -> void:
	if not HudEcdis.TITRES.has(genre):
		return
	if not _huds.has(genre):
		var hud := HudEcdis.new()
		hud.genre = genre
		hud.police = _police
		hud.position = Vector2(60.0 + 190.0 * _huds.size(), H_HAUT + 60.0)
		_zone_carte.add_child(hud)
		_huds[genre] = hud
		hud.visible = false
		_appliquer_carte()
	var h: Control = _huds[genre]
	h.visible = not h.visible
	_maj_huds()


func _maj_huds() -> void:
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var barre: Dictionary = _mesure.mesures.get("barre", {}) if _mesure != null else {}
	for genre: String in _huds:
		var hud: HudEcdis = _huds[genre]
		if not hud.visible:
			continue
		match genre:
			"true_wind":
				hud.valeurs = {"angle": float(a.get("vrai_direction", NAN)), "vitesse": float(a.get("vrai_vitesse", NAN)),
						"cap": _mesure.cap_vrai if _cap_valide() else NAN,
						"absent": _absent(Protocole.INSTRUMENT_ANEMOMETRE)}
			"relative_wind":
				hud.valeurs = {"angle": float(a.get("apparent_angle", NAN)),
						"vitesse": float(a.get("apparent_vitesse", NAN)), "absent": _absent(Protocole.INSTRUMENT_ANEMOMETRE)}
			_:
				hud.valeurs = {"barres": barre.get("barres", []), "absent": _mesure == null}
		hud.queue_redraw()
