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
# Présentation (UG 3-16, 3-30 à 3-36, 3-42) : TM, boîte TM limits (90 %, cachée ; Show, Set, Reset TM Limits au clic droit du
# bouton Motion Mode, TM au clic gauche) ; Off-centre Own Ship, Pan, Goto (poste/ecdis/goto_ecdis.gd), Zoom Here (cadre aux
# proportions de la carte, échelle quelconque : remarque 14 d'ETDEL), carte glissée à la souris (remarque 2) ; « TM Limits
# Off » en Pan, Goto, Zoom Here ou glisser ; Centre et MAX ; N UP et C UP (cap du moment, figé ; N UP après 30 s de cap invalide,
# UG 3-18, 6-5) ; échelle A ou manuelle, 1:500 à 1:20 000 000 (UG 3-26) ; molette sur la carte : zoom continu (ETDEL,
# 17/12/2026). Navire et tracés accrochés à lui dessinés sur la position lissée entre deux fix (poste/ecdis/lissage_ecdis.gd).
# Navire propre (règle 4 : mesures seules, etat_carte_mesure du poste ; sans GPS : ni navire ni prédicteur) : contour à
# l'échelle, double cercle sous 3 mm de largeur (UG 3-3), ligne de travers ; ligne de foi, vecteur gradué depuis O, prédicteur (§ 6.4), trace. Sans cap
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
# Style (ETDEL, 15/11/2026) : thème unique de l'écran (poste/ecdis/theme_ecdis.gd), VisionMaster simplifié : groupes du
# CID sans cadre, séparés d'un filet et répartis sur la hauteur ; valeur en creux seulement là où elle se saisit.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const CarteS57 := preload("res://socle/carte_s57/carte_s57.gd")
const Geo := preload("res://socle/geo.gd")
const Repere := preload("res://socle/repere.gd")
const Horloge := preload("res://socle/horloge.gd")
const CiblesAis := preload("res://socle/cibles_ais.gd")
const PredicteurEcdis := preload("res://socle/predicteur_ecdis.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const LissageEcdis := preload("res://poste/ecdis/lissage_ecdis.gd")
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
const ThemeEcdis := preload("res://poste/ecdis/theme_ecdis.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")
const GotoEcdis := preload("res://poste/ecdis/goto_ecdis.gd")
const RechercheEcdis := preload("res://poste/ecdis/recherche_ecdis.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")

static var fichier_reglages := "user://ecdis.cfg"

const NOEUD := 1852.0 / 3600.0
const MILLE := 1852.0
## Upper Toolbar : deux lignes fines ; Lower Toolbar : deux rangées de petits boutons (px ; ESTIME, figure UG 2-7).
const H_HAUT := 36.0
const H_BAS := 40.0
const LARGEURS_HAUT: Array[float] = [136.0, 136.0, 124.0, 150.0, 176.0, 176.0, 46.0, 32.0]   # colonnes de l'Upper Toolbar
const H_TITRE_FENETRE := 24.0                    # barre de titre d'une fenêtre flottante (prise du glisser)
const TM_DEFAUT := Rect2(0.05, 0.05, 0.9, 0.9)   # boîte TM limits : 90 % de la fenêtre de carte, centrée, et maximum (UG 3-16, 3-35)
const REPLACEMENT_TM := 0.95                  # ESTIME : navire replacé juste en dedans du bord opposé de la boîte TM
const TM_MIN := 0.25                          # ESTIME : côté du carré minimal de Set TM Limits, part de la hauteur (figure UG 3-36)
const MONTRER_TM_MS := 3000                   # Show TM Limits : « about three seconds » (UG 3-35)
const ZOOM_MS := 5000                         # Zoom Here : cadre retiré sans mouvement du curseur (« about five seconds », UG 3-42)
const ZOOM_MIN := 0.02                        # ESTIME : cadre de Zoom Here d'au moins 2 % de la fenêtre de carte
const SEUIL_GLISSER := 4.0                    # px, ESTIME : appui gauche devenu glisser de la carte
const ECHELLES: Array[float] = [500.0, 1000.0, 2000.0, 5000.0, 10000.0, 20000.0, 50000.0, 100000.0, 200000.0,
		500000.0, 1e6, 2e6, 5e6, 1e7, 2e7]
const ECHELLE_DEFAUT := 20000.0
## Facteur d'échelle par cran de molette sur la carte. ESTIME : quatre crans font un doublement (2^(1/4) ≈ 1,19), soit
## entre deux paliers de ECHELLES (rapport 2 à 2,5) en 4 ou 5 crans, assez fin pour un zoom continu.
const PAS_MOLETTE := 1.189207115002721
const CAP_PERDU_MS := 30000
const COG_MIN := 0.5 * NOEUD
const LIGNE_TRAVERS_MM := 10.0                # ligne de travers du navire propre (UG 3-2 : 10 mm par défaut, minimum)
const LARGEUR_MIN_MM := 3.0                  # largeur du navire à l'écran sous laquelle il passe en double cercle (UG 3-3)
const LARGEUR_COQUE := 1.2                   # px, ESTIME : contour du navire propre au trait fin, antialiasé
const CERCLES_MM: Array[float] = [6.0, 3.0]
const DUREE_VECTEUR_DEFAUT := 6.0
const DUREE_VECTEUR_MIN := 1.0
const DUREE_VECTEUR_MAX := 60.0
const DEMI_GRADUATION := 4.0
const FLECHE := 10.0
## Réglage au déplacement de la souris (boule) : px par minute de vecteur, px par degré d'EBL. ESTIME.
const PX_PAR_MINUTE := 10.0
const VITESSE_ACCEL := 400.0                  # px/s : au-delà, le pas d'un réglage à la boule grandit (ESTIME)
const PX_PAR_DEGRE := 2.0
const DUREES_TRACE: Array[float] = [6.0, 12.0, 30.0, 60.0, 120.0, 180.0, 360.0, 720.0, 1440.0]
const DUREE_TRACE_DEFAUT := 60.0
const PAS_TRACE := 10.0
const PROFONDEUR_MAX := 99.9
const DEFAUTS_PROFONDEURS := {"securite_sondes": 30.0, "securite": 30.0, "faible": 2.0, "grande": 30.0}
const TEXTE_MIN := 1.0
const TEXTE_MAX := 2.5
const PALETTES := [["DAY_BRIGHT", "Day Bright", 1.0], ["DUSK", "Dusk", 0.7], ["NIGHT", "Night", 0.45]]
## Couleurs et tailles : thème unique de l'écran (poste/ecdis/theme_ecdis.gd).
const FOND := ThemeEcdis.FOND
const GRAPHE := ThemeEcdis.GRAPHE
const VERT := ThemeEcdis.VERT
const LIBELLE := ThemeEcdis.LIBELLE
const FILET_CLAIR := ThemeEcdis.FILET_CLAIR
const ROUGE := ThemeEcdis.ROUGE
const ORANGE := ThemeEcdis.ORANGE
const JAUNE := ThemeEcdis.JAUNE
const BLANC := ThemeEcdis.BLANC
const TAILLE := ThemeEcdis.TAILLE
const TAILLE_PETITE := ThemeEcdis.TAILLE_PETITE
const TAILLE_GRANDE := ThemeEcdis.TAILLE_GRANDE
const H_LIGNE := ThemeEcdis.H_LIGNE
const MARGE := ThemeEcdis.MARGE
const LARGEUR_MENU := 103.0                 # Show Menu : une colonne du Main Menu (LARGEUR_MAIN_MENU / 2)
## Panneau CID : environ 20 % de la largeur (figure UG 2-7), borné (px). ESTIME.
const PART_CID := 0.2
const CID_MIN := 250.0
const CID_MAX := 340.0
const H_ONGLETS := 18.0
## Groupes du CID (px, ESTIME : lignes du thème) : hauteur naturelle, souplesse (hauteur que la règle de cap ou le graphe
## peut prendre en plus quand le panneau est haut), intervalle minimal entre deux groupes.
const H_LIGNE_GRANDE := 28.0
const H_CAP := 66.0
const SOUPLESSE_CAP := 30.0
const H_DEUX_LIGNES := 44.0
const H_TROIS_LIGNES := 66.0
const H_COG_ROT := 74.0
const H_SOG := 110.0
const H_CADRANS := 140.0
const SOUPLESSE_CADRANS := 120.0
const H_PROFONDEUR := 54.0                    # sans le graphe
const SOUPLESSE_GRAPHE := 160.0
const H_ASSIETTE := 100.0
## Docking (demande d'ETDEL, 15/11/2026 : silhouette vue de dessus, étrave en pointe, arrière carré, trois cases de vitesse
## dans la coque, valeurs grandes, « kn » petit) : hauteur minimale et souplesse du dessin, taille des valeurs (ESTIME).
const H_SILHOUETTE := 230.0
const SOUPLESSE_SILHOUETTE := 260.0
const TAILLE_DOCKING := 24
## Silhouettes Pitch et Roll (figure UG 12-9, relevées à l'œil, ESTIME), unités : longueur 100 (Pitch) ou largeur 100
## (Roll), origine sur la flottaison au milieu, y vers le bas. Pitch : coque (tableau, pont arrière, pont avant relevé,
## étrave inclinée, quille) et superstructure ; Roll : coque vue de l'arrière (murailles droites, bouchains, quille en
## V) et ailerons stabilisateurs.
const SILHOUETTE_PITCH = [
	[Vector2(-50, -6), Vector2(-24, -6), Vector2(-22, -10), Vector2(50, -14), Vector2(40, 15),
			Vector2(-40, 10), Vector2(-48, 4)],
	[Vector2(-34, -6), Vector2(-34, -16), Vector2(-8, -17), Vector2(-2, -11.6), Vector2(-22, -10), Vector2(-24, -6)]]
const SILHOUETTE_ROLL = [
	[Vector2(-50, -18), Vector2(-47, -20), Vector2(47, -20), Vector2(50, -18), Vector2(50, 9),
			Vector2(46, 20), Vector2(32, 26), Vector2(4, 28), Vector2(0, 33), Vector2(-4, 28), Vector2(-32, 26),
			Vector2(-46, 20), Vector2(-50, 9)]]
const AILERONS_ROLL = [[Vector2(-49, 14), Vector2(-70, 25)],
		[Vector2(49, 14), Vector2(70, 25)]]
const COQUE := Color8(206, 206, 216)          # gris très clair de la figure UG 12-9 (à l'œil, ESTIME), sans dégradé
const HORIZON := Color8(140, 120, 190)        # horizon violet de la figure UG 12-9 (à l'œil, ESTIME)
const ECART_MIN := 12.0
## Pages du CID (UG 12-6 à 12-9 ; Route : étape 3).
const PAGES := [["default", "Default"], ["docking", "Docking"], ["environment", "Environment"], ["route", "Route"],
		["sea", "Sea"]]
## Blocs du CID (ETDEL, 15/11/2026, remarques 6 et 16 : chaque groupe écrit une fois, réutilisé d'une page à l'autre ;
## pages composées par l'utilisateur, CID Page Settings) : identifiant → titre (anglais, menu). Le VisionMaster compose ses
## pages au CID Designer de l'outil de configuration (UG 12-1) ; ici l'opérateur les compose, écart voulu par ETDEL.
const BLOCS := {"hdg": "Heading", "stw": "Speed Through Water", "position": "Position", "cog": "Course Over Ground",
		"sog": "Speed Over Ground", "cog_rot": "COG and ROT", "rot": "Rate of Turn", "docking": "Docking",
		"propulsion": "Propulsion", "wind_relative": "Relative Wind", "wind_true": "True Wind", "wind": "Wind (Both)",
		"set_drift": "Set and Drift", "depth": "Depth", "pitch_roll": "Pitch and Roll", "route": "Route Data",
		"leg_turn": "Leg and Turn", "date_time": "Date and Time"}
## Contenu par défaut des pages, dans l'ordre de leurs figures (UG 12-2, 12-6 à 12-9) ; Docking : demande d'ETDEL
## (remarque 8 : propulsion après la silhouette) ; Route : Leg and Turn ajouté (remarque 19).
const PAGES_DEFAUT := {"default": ["hdg", "stw", "position", "cog", "sog", "date_time"],
		"docking": ["hdg", "cog_rot", "docking", "propulsion", "position", "date_time"],
		"environment": ["wind_relative", "wind_true", "depth", "position", "date_time"],
		"route": ["route", "leg_turn", "hdg", "rot", "position", "date_time"],
		"sea": ["wind", "set_drift", "depth", "pitch_roll", "position", "date_time"]}
## Échelle des blocs (remarque 6 : « ça fait vraiment tout petit ») : dessinés à l'échelle k = largeur / LARGEUR_REFERENCE,
## ramenée à ce que permet la hauteur (aucun vide : la page remplit le panneau), bornée à [K_MIN, K_MAX] (ESTIME :
## LARGEUR_REFERENCE est le panneau le plus étroit, CID_MIN, pour lequel les groupes ont été dessinés).
const LARGEUR_REFERENCE := 250.0
const K_MIN := 0.8
const K_MAX := 2.0
const ETIREMENT_MAX := 1.6                    # ESTIME : blocs de lignes étirés au plus de 60 % en hauteur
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
		["Route Display Settings", "affichage_route"], ["Search and Rescue", "sar"]]],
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
const H_CASE_MENU := 22.0
const DELAI_MENU := 600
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
const PRISE_ERBL := 6.0                       # px, ESTIME : prise de la ligne, du cercle et de l'intersection
## Curseurs au survol (UG 10-3, 10-4, 10-7 : flèche double sur l'intersection et le cercle) ; ligne : main de déplacement.
const CURSEURS_ERBL := {"e": Control.CURSOR_MOVE, "v": Control.CURSOR_BDIAGSIZE, "b": Control.CURSOR_HSIZE}
## Chart Query : rayon de recherche (px, ESTIME : « Small », UG 4-70) ; Query On repasse à Off après 15 s (UG 4-69).
const RAYON_REQUETE := 10.0
const REQUETE_MS := 15000
## Types (ITU-R M.1371-5, tableau 53) et statuts de navigation, libellés de la fiche.
const STATUTS := ["Under way using engine", "At anchor", "Not under command", "Restricted manoeuvrability",
		"Constrained by draught", "Moored", "Aground", "Engaged in fishing", "Under way sailing", "Reserved", "Reserved",
		"Towing astern", "Pushing ahead / towing alongside", "Reserved", "AIS-SART active", "Not defined"]
## Menu contextuel de la carte (UG 2-12).
enum {CTX_DORMIR, CTX_ERBL, CTX_DECENTRER, CTX_PAN, CTX_ZOOM, CTX_CENTRE, CTX_REQUETE, CTX_DEBUT_LIGNE, CTX_FIN_LIGNE,
		CTX_GOTO, CTX_FERMER}

## Posé par le poste avant l'ajout à l'arbre.
var essai := ""                        # --ecdis-essai

## Réglages (gardés).
var nord_en_haut := true
var auto := true
var denominateur := ECHELLE_DEFAUT
var vecteur_fond := true
var vecteurs_relatifs := false                  # Vector Mode R (UG 3-17) ; T par défaut
var pages_cid := PAGES_DEFAUT.duplicate(true)   # page → identifiants des blocs (CID Page Settings)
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
var _lp := 0.0                               # largeur du panneau en cours de dessin (unités des blocs)
var _k := 1.0                                # échelle des blocs en cours de dessin (_echelle)
var _s := 1.0                                # étirement vertical du bloc en cours de dessin (_echelle)
var _origine := Vector2.ZERO                 # origine des blocs en cours de dessin, px de la toile
var _f_pages: PanelContainer                 # CID Page Settings
var _ui_pages := {}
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
var _liste_routes: PopupMenu                     # routes à surveiller, sous la case route de l'Upper Toolbar
var _menu_route: PopupMenu                       # menu de la case route (Monitor Route, Route ETA, Select Route, Edit Route)
var _liste_vecteurs: PopupMenu                   # Vector Mode : True, Relative (clic droit)
var _confirmation: ConfirmationDialog
var _theme := Theme.new()
var _theme_popups := Theme.new()
var _k_popups := 1.0                         # intensité de la palette du thème des listes et dialogues
var _police := SystemFont.new()
var _police_grasse := SystemFont.new()
var _etiquette_securite: Label
var _huds := {}                              # genre → HudEcdis
var _souris_essai                            # --ecdis-essai souris=… (parcours simulé, outil d'essai chargé à la demande)
var _routes := RoutesEcdis.new()             # routes : préparation, suivi, dessin, page CID Route
var _alertes := AlertesEcdis.new()           # étape 4 : alertes, indicateur, fenêtre Alerts, buzzer
var _veille := VeilleEcdis.new()             # étape 4 : Chart Dangers (Safety Checking), Crossing Safety Contour
var _capteurs := CapteursEcdis.new()         # étape 5 : menu Sensors, sources, estime, traces des capteurs
var _lignes := LignesEcdis.new()             # étape 5 : Parallel Index Lines, Clearing Lines
var _historique := HistoriqueEcdis.new()     # étape 5 : Ownship History, Event Marks, Man Overboard
var _interpolateur := Interpolateur.new()    # pose du navire tel que le voient les sources de l'ECDIS
var _lissage := LissageEcdis.new()           # position dessinée lissée entre deux fix (poste/ecdis/lissage_ecdis.gd)
var _interpolateur_dessin := Interpolateur.new()   # pose dessinée : position lissée, cap reçu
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
var _pose: Interpolateur.Pose = null          # position reçue interpolée : mesures, calculs, trace, centrage
var _pose_dessin: Interpolateur.Pose = null   # position lissée : symbole du navire et tracés accrochés à lui
var _essai_poses := false                     # --ecdis-essai poses : pose dessinée et reçue à chaque image
var _hors_ligne := false
var _heure := NAN
var _heure_etat := NAN
var _exercice := ""
var _trace := PackedVector3Array()
var _centre := Vector2.ZERO
var _rotation := 0.0
var _libre := false                          # TM limits coupées (Pan, Goto, Zoom Here, carte glissée) : « TM Limits Off »
var _cadre := false
var _tm := TM_DEFAUT                         # boîte TM limits, fractions de la fenêtre de carte (non gardée, UG 3-35)
var _tm_montre_ms := -MONTRER_TM_MS          # Show TM Limits
var _reglage_tm := ""                        # Set TM Limits : « centre » (carré minimal au curseur), « taille »
var _tm_centre := Vector2.ZERO               # Set TM Limits : centre choisi (px de la carte)
var _zoom := Vector2(NAN, NAN)               # Zoom Here : point cliqué, centre du cadre (px de la carte)
var _zoom_ms := 0
var _glisse := Vector2(NAN, NAN)             # appui gauche sur un vide de la carte : dernier point (px de l'écran)
var _glisse_actif := false
var _liste_mouvement: PopupMenu              # Motion Mode, clic droit (figure UG 3-35)
var _goto := GotoEcdis.new()                 # Goto (lieux nommés)
var _recherche := RechercheEcdis.new()       # Search and Rescue (menu Routes ; notice 65900012, 8-52 à 8-56)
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
var _brut := 0.0                             # valeur réglée avant arrondi (fractions de pas gardées)
var _x_reglage := 0.0
var _t_reglage := 0                          # µs du dernier mouvement (vitesse du geste)
var _arme := false                           # appui gauche pendant un réglage : glisser règle, relâcher accepte
var _f_pave: PanelContainer                  # pavé numérique (UG 3-19)
var _pave_texte: Label
var _pave_cible := {}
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
## ERBL (UG 10-1 à 10-7) : EBL et VRM allumés chacun, relèvement (rad ; vrai, ou depuis le cap en R), relatif (R), VRM
## (NM) ; fenêtres ERBL 1 et 2 et leurs contrôles ; prise sur la carte (« ebl0 », « vrm0 », « bout0 » : ligne, cercle,
## intersection tirés) ; relâchement à avaler après un clic qui a fini un réglage.
var _ebl_on: Array[bool] = [false, false]
var _vrm_on: Array[bool] = [false, false]
var _ebl: Array[float] = [NAN, NAN]
var _ebl_relatif: Array[bool] = [false, false]
var _vrm: Array[float] = [2.5, 4.5]
var _f_erbl: Array[PanelContainer] = []
var _erbl_ctrl: Array[Dictionary] = []
var _tire_erbl := ""
var _avaler_relache := false
var _reglage_avant_erbl := []
var _champ_regle: Button                      # champ réglé à la boule (champ_boule_ecdis.gd)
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
var _essai_clino := Vector2(NAN, NAN)
var _essai_vitesses := Vector3(NAN, NAN, NAN)   # --ecdis-essai vitesses=<avant>:<longitudinale>:<arrière> (kn, Docking)
var _essai_points := ""
var _journal_ms := 0
var _essai_plan := false                       # --ecdis-essai plan : contrôle des conversions de la Zone
var _plan_ms := 0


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
		RechercheEcdis.controler()
	# ESTIME : police sans empattement, comme les écritures du VisionMaster.
	_police.font_names = PackedStringArray(["Arial", "Segoe UI", "Liberation Sans", "sans-serif"])
	_police_grasse.font_names = _police.font_names
	_police_grasse.font_weight = 700
	ThemeEcdis.construire(_theme, 1.0, _police, _police_grasse)
	ThemeEcdis.construire(_theme_popups, 1.0, _police, _police_grasse)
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
	_goto.e = self
	_goto.construire()
	_recherche.e = self
	_recherche.construire()
	_contexte = _liste([], _choisir_contexte)
	_liste_presentation = _liste(["N UP", "C UP"], func(i: int) -> void: _presenter(i == 0))
	_liste_cid = _liste([], _choisir_cid)
	_liste_mouvement = _liste([], _choisir_mouvement)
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
	for morceau in essai.split(",", false):
		if morceau.begins_with("reglages="):
			fichier_reglages = morceau.trim_prefix("reglages=")   # essais : fichier à part, celui de l'utilisateur intact
		elif morceau.begins_with("routes="):
			RouteEcdis.dossier = morceau.trim_prefix("routes=")   # essais : routes à part, celles de l'utilisateur intactes
	if not essai.is_empty() and not "routes=" in essai:
		RouteEcdis.dossier = "user://essais_routes_ecdis"   # essai sans routes= : jamais dans les routes de l'utilisateur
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
	# Écran redimensionné : fenêtres et HUD montrés gardés dans la zone utile (une fenêtre jamais ouverte garde sa place
	# nulle, qui lui vaut sa place de départ à l'ouverture).
	for c: Control in _fenetres:
		if c.visible:
			_borner(c)
	for c: Control in _huds.values():
		_borner(c)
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
		_interpolateur_dessin.vider()
		_lissage.vider()
		_heure_pose_max = INF
		_pose = null
		_pose_dessin = null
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
		var horloge := Time.get_ticks_usec() / 1e6
		_interpolateur.ajouter(_propre, etat_carte.heure, etat_carte.pause, etat_carte.acceleration, horloge)
		# Dessin : même état, position lissée entre deux fix (le GPS ne la change qu'une fois par seconde).
		var dessin := Protocole.EtatNavire.new()
		var lisse := _lissage.lisser(_propre.n, _propre.e, _propre.cap_grille, _propre.u, _propre.v, _propre.r,
				etat_carte.heure)
		dessin.n = lisse[0]
		dessin.e = lisse[1]
		dessin.cap_grille = _propre.cap_grille
		dessin.u = _propre.u
		dessin.v = _propre.v
		dessin.r = _propre.r
		_interpolateur_dessin.ajouter(dessin, etat_carte.heure, etat_carte.pause, etat_carte.acceleration, horloge)
		_heure_pose_max = etat_carte.heure + Interpolateur.EXTRAPOLATION_MAX * (0.0 if etat_carte.pause
				else etat_carte.acceleration)
	elif navire != null:
		_interpolateur.vider()
		_interpolateur_dessin.vider()
		_lissage.vider()
		_heure_pose_max = INF
		_pose = null
		_pose_dessin = null
	if _cap_valide():
		_cap_vu_ms = Time.get_ticks_msec()
	_heure_etat = etat_carte.heure
	# Historique sur la même source que la valeur (remarque 5 d'ETDEL) : sans sonde reçue, plus de point.
	var d := _mesure.sondes[0] if _mesure != null and _mesure.sondes.size() > 0 else NAN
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
	if _essai_plan and Time.get_ticks_msec() - _plan_ms >= 5000:
		_plan_ms = Time.get_ticks_msec()
		_journal_plan()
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
	_pose_dessin = null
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
	_interpolateur_dessin.vider()
	_lissage.vider()
	_heure_pose_max = INF
	_historique.oublier()


## Acquittement d'une alerte venu du poste : envoi au serveur (Callable(code) -> int), acquittements du navire reçus.
func regler_envoi_acquittement(envoyer: Callable) -> void:
	_alertes.suivi.envoyer = envoyer


## Période des états du serveur (bienvenue) : retard de l'interpolateur de l'ECDIS, comme celui du poste.
func regler_periode_etats(periode: float) -> void:
	_interpolateur.periode_etats = periode
	_interpolateur_dessin.periode_etats = periode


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
	return Transform2D(_rotation_nord() if nord_en_haut else _rotation, Vector2(echelle_px_par_m(), echelle_px_par_m()), 0.0, _zone_carte.size * 0.5) \
			* Transform2D(0.0, -_centre)


## N UP : Nord vrai en haut = rotation γ au centre de la vue (Geo.rotation_nord_vrai) ; C UP et H UP gardent _rotation.
func _rotation_nord() -> float:
	return Geo.rotation_nord_vrai(_centre.x, -_centre.y) if _zone != null else 0.0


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
	var horloge := Time.get_ticks_usec() / 1e6
	var pose := _interpolateur.pose(horloge)
	var pose_dessin := _interpolateur_dessin.pose(horloge)
	if pose != null:
		_pose_dessin = pose_dessin if pose_dessin != null else pose
		_poser(pose, minf(_interpolateur.heure_affichee(), _heure_pose_max))
		if _essai_poses:
			print("PHILEAS ECDIS pose_dessin t=%d h=%.3f n=%.3f e=%.3f n_recue=%.3f e_recue=%.3f" % [roundi(horloge * 1000.0),
					_interpolateur.heure_affichee(), _pose_dessin.n, _pose_dessin.e, _pose.n, _pose.e])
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
	if is_finite(_zoom.x) and Time.get_ticks_msec() - _zoom_ms > ZOOM_MS:
		_zoom = Vector2(NAN, NAN)                 # cadre de Zoom Here sans mouvement du curseur : retiré (UG 3-42)
		_dessus.queue_redraw()
	if _requete_on and Time.get_ticks_msec() - _requete_ms > REQUETE_MS:
		_requete_on = false                    # Query On repasse à Off (UG 4-69)
		_maj_bouton_requete()
	var survol := _zone_sous(_souris) if Rect2(Vector2.ZERO, size).has_point(_souris) and _reglage.is_empty() else ""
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
		if f.visible:
			_borner(f)                             # fenêtre agrandie (contenu refait) : gardée dans la zone utile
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


## True Motion (UG 3-16, 3-35) : CCRP au bord de la boîte TM, TM limits en service : navire replacé au bord opposé, la
## route du moment passant par le centre de la boîte.
func _suivre_tm() -> void:
	if _pose == null or _libre or _zone_carte.size.x <= 0.0:
		return
	var boite := _rect_tm()
	var ecart := vue_ecran() * Repere.point_carte(_pose.n, _pose.e) - boite.get_center()
	if absf(ecart.x) <= boite.size.x * 0.5 and absf(ecart.y) <= boite.size.y * 0.5:
		return
	_poser_navire_ecran(_bord_tm())
	if not essai.is_empty():
		print("PHILEAS ECDIS TM : navire replacé h=%.1f" % _heure)


## TM limits coupées (Pan, Goto, Zoom Here, carte glissée, point de route centré) : « TM Limits Off » ; échelle passée en
## manuel (UG 3-20 : « AUTO scale cannot be applied if True Motion limits are off » ; UG 3-21 : « switched from AUTO to
## Manual » en Pan). AUTO se choisit de nouveau, au clic sur l'échelle, une fois TM rétabli ; il n'est pas rétabli seul.
func couper_tm() -> void:
	_libre = true
	auto = false
	_redessiner_barres()


## TM limits rétablies sans déplacer le navire, sauf s'il est hors de la boîte : il est alors centré (UG 3-31 : « The
## system will automatically centre own ship if panning mode is switched off and own ship is currently outside the
## offset limits »).
func _reprendre_tm() -> void:
	_libre = false
	if _pose != null and not _rect_tm().has_point(vue_ecran() * Repere.point_carte(_pose.n, _pose.e)):
		_centrer()


## Boîte TM limits (px de la carte).
func _rect_tm() -> Rect2:
	return Rect2(_tm.position * _zone_carte.size, _tm.size * _zone_carte.size)


## Point du bord de la boîte TM d'où une ligne dans la direction de la route du moment passe par son centre (UG 3-16,
## 3-34), un peu en dedans (REPLACEMENT_TM).
func _bord_tm() -> Vector2:
	var boite := _rect_tm()
	var route := _route_vraie()
	var gamma := _convergence()
	var direction := vue_ecran().basis_xform(Repere.point_carte(cos(route - gamma), sin(route - gamma))).normalized()
	if direction == Vector2.ZERO:
		direction = Vector2(0.0, -1.0)
	var demi := boite.size * 0.5
	var t := minf(demi.x / maxf(absf(direction.x), 1e-6), demi.y / maxf(absf(direction.y), 1e-6))
	return boite.get_center() - direction * t * REPLACEMENT_TM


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
		return _zone.convergence(_mesure.lat, _mesure.lon)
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


## Centre (UG 3-34), TM du bouton Motion Mode (UG 3-35) : TM limits en service, CCRP au centre de la boîte TM.
func _centrer() -> void:
	_libre = false
	if _pose != null:
		_poser_navire_ecran(_rect_tm().get_center())
	_vue_changee()
	_redessiner_barres()


## MAX (UG 3-34) : CCRP au bord de la boîte TM, la route du moment passant par son centre.
func _maximum() -> void:
	_libre = false
	if _pose != null:
		_poser_navire_ecran(_bord_tm())
	_redessiner_barres()


## Off-centre Own Ship (UG 3-30) : CCRP au point choisi, ramené au bord le plus proche de la boîte TM s'il en sort.
func _decentrer(p: Vector2) -> void:
	var boite := _rect_tm().grow(-1.0)            # un pixel en dedans : pas de replacement TM à l'image suivante
	_libre = false
	_poser_navire_ecran(p.clamp(boite.position, boite.end))
	_redessiner_barres()


## Motion Mode, clic droit (figure UG 3-35) : RM (grisé : TM seul sur l'ECDIS-E, UG 3-16), TM, Show TM Limits, Reset TM
## Limits, Set TM Limits, Close Menu.
func _ouvrir_liste_mouvement(p: Vector2) -> void:
	var l := _liste_mouvement
	l.clear()
	l.add_radio_check_item("RM", 0)
	l.set_item_disabled(0, true)
	l.add_radio_check_item("TM", 1)
	l.set_item_checked(1, true)
	l.add_separator()
	l.add_item("Show TM Limits", 2)
	l.add_item("Reset TM Limits", 3)
	l.add_item("Set TM Limits", 4)
	l.add_separator()
	l.add_item("Close Menu", 5)
	l.reset_size()
	_ouvrir_liste(l, p)


func _choisir_mouvement(id: int) -> void:
	match id:
		1:
			_centrer()
		2:
			_tm_montre_ms = Time.get_ticks_msec()
			get_tree().create_timer(MONTRER_TM_MS / 1000.0).timeout.connect(_dessus.queue_redraw)   # sans pose : effacée quand même
		3:
			# Reset TM Limits : boîte par défaut, TM limits réactivées (UG 3-31, 3-35, même après Pan ou Goto) ; navire laissé
			# où il est (UG 3-36), centré seulement s'il est hors de la boîte (UG 3-31).
			_tm = TM_DEFAUT
			_reprendre_tm()
		4:
			_reglage_tm = "centre"
			_zoom = Vector2(NAN, NAN)
	_vue_changee()
	_redessiner_barres()


## Set TM Limits (UG 3-35) : boîte de centre `_tm_centre` réglée au curseur (demi-côtés : écarts du curseur au centre),
## au moins le carré minimal, au plus la boîte par défaut (« 90% being the maximum size of the box »).
func _boite_tm_reglee(souris: Vector2) -> Rect2:
	var maxi := Rect2(TM_DEFAUT.position * _zone_carte.size, TM_DEFAUT.size * _zone_carte.size)
	var demi_min := TM_MIN * _zone_carte.size.y * 0.5
	var c := _tm_centre if _reglage_tm == "taille" else souris
	c = c.clamp(maxi.position + Vector2(demi_min, demi_min), maxi.end - Vector2(demi_min, demi_min))
	var demi := Vector2(demi_min, demi_min)
	if _reglage_tm == "taille":
		demi = Vector2(maxf(absf(souris.x - c.x), demi_min), maxf(absf(souris.y - c.y), demi_min))
	demi = demi.min(Vector2(minf(c.x - maxi.position.x, maxi.end.x - c.x), minf(c.y - maxi.position.y, maxi.end.y - c.y)))
	return Rect2(c - demi, demi * 2.0)


## Clic gauche de Set TM Limits : centre choisi, puis boîte posée et navire mis en son centre (UG 3-35).
func _cliquer_tm(p: Vector2) -> void:
	if _reglage_tm == "centre":
		_tm_centre = _boite_tm_reglee(p).get_center()
		_reglage_tm = "taille"
		return
	var r := _boite_tm_reglee(p)
	_tm = Rect2(r.position / _zone_carte.size, r.size / _zone_carte.size)
	_reglage_tm = ""
	_centrer()


## Cadre de Zoom Here (UG 3-42 ; ETDEL, remarque 14) : centré sur le point cliqué, aux proportions de la fenêtre de carte,
## le curseur sur son bord.
func _cadre_zoom(souris: Vector2) -> Rect2:
	var demi := _zone_carte.size * 0.5
	var d := (souris - _zoom).abs()
	var f := maxf(maxf(d.x / demi.x, d.y / demi.y), ZOOM_MIN)
	return Rect2(_zoom - demi * f, demi * 2.0 * f)


## Clic gauche de Zoom Here : la carte montre exactement le cadre, à l'échelle qui en découle, non arrondie aux échelles
## prédéfinies (ETDEL, remarque 14) ; échelle manuelle, TM limits coupées (UG 3-42).
func _appliquer_zoom(souris: Vector2) -> void:
	var r := _cadre_zoom(souris)
	var point := vue_ecran().affine_inverse() * _zoom
	_zoom = Vector2(NAN, NAN)
	couper_tm()
	denominateur = clampf(denominateur * r.size.x / _zone_carte.size.x, ECHELLES[0], ECHELLES[-1])
	_garder_point(point, _zone_carte.size * 0.5)
	_effacer_requete()
	_redessiner_barres()
	_enregistrer()
	if not essai.is_empty():
		print("PHILEAS ECDIS Zoom Here : 1:%s" % _milliers(denominateur))


## Cadres de la carte : Zoom Here (pointillés), boîte TM (montrée 3 s, ou pendant Set TM Limits avec la boîte réglée en
## tirets ; couleur du curseur, ESTIME).
func _dessiner_cadres() -> void:
	var teinte := _c("CURSR")
	var souris := _souris - _zone_carte.position
	if is_finite(_zoom.x):
		_rect_tirets(_cadre_zoom(souris), teinte, 2.0, 3.0)
	if not _reglage_tm.is_empty() or Time.get_ticks_msec() - _tm_montre_ms < MONTRER_TM_MS:
		_dessus.draw_rect(_rect_tm(), teinte, false, 1.5)
	if not _reglage_tm.is_empty():
		_rect_tirets(_boite_tm_reglee(souris), teinte, 6.0, 4.0)


func _rect_tirets(r: Rect2, teinte: Color, tiret: float, vide: float) -> void:
	var coins := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y),
			r.position])
	_dessus.draw_multiline(HistoriqueEcdis.tirets(coins, tiret, vide), teinte, 1.5)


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
		if is_finite(_zoom.x) or not _reglage_tm.is_empty():
			_zoom_ms = Time.get_ticks_msec()        # cadre qui suit le curseur
			_dessus.queue_redraw()
		# Carte glissée (ETDEL, remarque 2) : appui gauche sur un vide de la carte, au-delà de SEUIL_GLISSER px, comme Pan
		# (TM Limits Off) ; le point pris reste sous le curseur.
		if (m.button_mask & MOUSE_BUTTON_MASK_LEFT) == 0:
			_glisse = Vector2(NAN, NAN)             # relâchement perdu (hors de la fenêtre) : plus de glisser
			_glisse_actif = false
		if is_finite(_glisse.x):
			if not _glisse_actif and m.position.distance_to(_glisse) > SEUIL_GLISSER:
				_glisse_actif = true
				couper_tm()
			if _glisse_actif:
				_centre -= vue_ecran().basis_xform_inv(m.position - _glisse) / (echelle_px_par_m() * echelle_px_par_m())
				_glisse = m.position
				_vue_changee()
		var prise_erbl := _erbl_sous(m.position - _zone_carte.position) if sur_carte else ""
		mouse_default_cursor_shape = Control.CURSOR_DRAG if _glisse_actif else (Control.CURSOR_ARROW if not sur_carte
				else (Control.CURSOR_HELP if _requete_on else (Control.CURSOR_MOVE if _routes.prise(m.position
				- _zone_carte.position) else (CURSEURS_ERBL[prise_erbl[0]] if not prise_erbl.is_empty() else
				Control.CURSOR_CROSS))))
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
			if zone == "echelle" or zone == "plus" or zone == "moins":
				_echelle_suivante(-sens)
			elif zone.is_empty() and _sur_carte(b.position):
				# Sur la carte : zoom continu (ETDEL, 17/12/2026, écart voulu : l'appareil, UG 3-21, n'a que boutons Up/Down et liste) ;
				# factor : crans fractionnaires des pavés tactiles (0 : souris, un cran).
				auto = false
				_changer_echelle(denominateur * pow(PAS_MOLETTE, -sens * (b.factor if b.factor > 0.0 else 1.0)))
				_enregistrer()
		accept_event()
		return
	if b.button_index == MOUSE_BUTTON_LEFT and not b.pressed:
		_routes.relacher()
		_tire_erbl = ""
		_glisse = Vector2(NAN, NAN)
		_glisse_actif = false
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
		_basculer_menu()                        # menu tenu (Show Menu recouvert) : un clic hors du menu le ferme et agit
	if b.button_index == MOUSE_BUTTON_RIGHT:
		if is_finite(_zoom.x) or not _reglage_tm.is_empty():
			_zoom = Vector2(NAN, NAN)                # Zoom Here (UG 3-42) ou Set TM Limits (ESTIME) annulé
			_reglage_tm = ""
			_dessus.queue_redraw()
			return
		match zone:
			"mouvement":
				_ouvrir_liste_mouvement(b.position)
			"duree":
				_ouvrir_pave_pour("duree")             # pavé numérique (UG 3-19)
			"presentation":
				_ouvrir_liste(_liste_presentation, b.position)
			"stnd":
				_ouvrir_fonction("chart")
			"alerte":
				_alertes.ouvrir()                 # clic droit sur l'indicateur : fenêtre Alerts (UG 7-3)
			"route":
				_ouvrir_menu_route()              # même menu qu'au clic gauche (remarque 9 d'ETDEL)
			"mode_vecteur":
				if _liste_vecteurs == null:
					_liste_vecteurs = _liste(["True", "Relative"], func(i: int) -> void:
						vecteurs_relatifs = i == 1
						_vue_changee()
						_redessiner_barres()
						_enregistrer())
				_liste_vecteurs.set_item_as_radio_checkable(0, true)
				_liste_vecteurs.set_item_as_radio_checkable(1, true)
				_liste_vecteurs.set_item_checked(0, not vecteurs_relatifs)
				_liste_vecteurs.set_item_checked(1, vecteurs_relatifs)
				_ouvrir_liste(_liste_vecteurs, b.position)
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
	if is_finite(_zoom.x):
		_appliquer_zoom(dans_carte)
		return
	if not _reglage_tm.is_empty():
		_cliquer_tm(dans_carte)
		return
	if _historique.appuyer(dans_carte) or _recherche.appuyer(dans_carte) or _lignes.appuyer(dans_carte) \
			or _routes.appuyer(dans_carte):
		return
	var mmsi := _cible_sous(dans_carte)
	if mmsi != 0:
		_cliquer_cible(mmsi)
	elif _requete_on:
		_interroger(dans_carte)
	elif _f_distance.visible:
		_ajouter_point_distance(dans_carte)
	else:
		_tire_erbl = _erbl_sous(dans_carte)      # ligne, cercle ou intersection d'un ERBL tirés (UG 10-3, 10-4, 10-7)
		if _tire_erbl.is_empty():
			_glisse = b.position                  # vide de la carte : glisser possible (ETDEL, remarque 2)
			_glisse_actif = false


func _cliquer(zone: String) -> void:
	match zone:
		"hdg":
			vecteur_fond = false
			_vecteur_force = false
		"cog":
			vecteur_fond = true
			_vecteur_force = false
		"duree":
			_commencer_reglage(zone)
		"mode_vecteur":
			vecteurs_relatifs = not vecteurs_relatifs
			_vue_changee()
		"erbl0", "erbl1":
			_ouvrir_erbl(int(zone.right(1)))
		"presentation":
			_presenter(not nord_en_haut)
		"mouvement", "centre":
			_centrer()
		"max":
			_maximum()
		"goto":
			var ll := _routes._lat_lon(_zone_carte.size * 0.5) if _zone != null else PackedFloat64Array([NAN, NAN])
			_goto.ouvrir(ll[0], ll[1])
		"echelle":
			auto = not auto and not _libre        # pas d'AUTO tant que les TM limits sont coupées (UG 3-20)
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
			_ouvrir_menu_route()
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
	_contexte.add_item("Goto..", CTX_GOTO)
	_contexte.add_item("Zoom Here", CTX_ZOOM)
	_contexte.add_item("Centre", CTX_CENTRE)
	_contexte.add_item("Query Chart", CTX_REQUETE)
	if _f_distance.visible:
		_contexte.add_item("Place Distance Line Start", CTX_DEBUT_LIGNE)
		_contexte.add_item("Place Distance Line End", CTX_FIN_LIGNE)
	_contexte.add_item("Close Menu", CTX_FERMER)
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
			_decentrer(point)
		CTX_PAN:
			couper_tm()                            # point choisi au centre, TM limits coupées (UG 3-31)
			_garder_point(vue_ecran().affine_inverse() * point, _zone_carte.size * 0.5)
		CTX_GOTO:
			var ll := _routes._lat_lon(point) if _zone != null else PackedFloat64Array([NAN, NAN])
			_goto.ouvrir(ll[0], ll[1])
		CTX_ZOOM:
			_zoom = point
			_zoom_ms = Time.get_ticks_msec()
			_reglage_tm = ""
		CTX_FERMER:
			pass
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


## Bouton CID (figure UG 12-1) : Bearing to Wheelover, Docking, Steering Mode & Route Info ; HUD widgets « (HUD) » dans
## l'ordre alphabétique de la figure ; Close Menu. Side Panel en tête (panneau latéral montré ou non, hors figure). HUD
## d'après le navire : Rudder (un indicateur par safran, remarque 11 d'ETDEL), Stern Thruster s'il a un propulseur arrière ;
## Bow Thruster grisé sans propulseur d'étrave, Azipod grisé (aucun navire n'en a), comme une case présente sans source.
## CID Page Settings en fin de liste (composition des pages, remarque 16 d'ETDEL).
func _ouvrir_liste_cid() -> void:
	_liste_cid.clear()
	_liste_cid.add_check_item("Side Panel", 0)
	_liste_cid.set_item_checked(0, _cid)
	_liste_cid.add_separator()
	_liste_cid.add_item("Bearing to Wheelover", 2)
	_liste_cid.add_item("Docking", 1)
	_liste_cid.add_item("Steering Mode & Route Info", 3)
	_liste_cid.add_separator()
	var genres := _genres_hud()
	var i := 0
	for genre: String in HudEcdis.TITRES:
		if genres.has(genre):
			_liste_cid.add_check_item(HudEcdis.TITRES[genre] + " (HUD)", 4 + i)
			var k := _liste_cid.get_item_index(4 + i)
			_liste_cid.set_item_checked(k, _huds.has(genre) and (_huds[genre] as Control).visible)
			_liste_cid.set_item_disabled(k, not genres[genre])
		i += 1
	_liste_cid.add_separator()
	_liste_cid.add_item("CID Page Settings", 98)
	_liste_cid.add_item("Close Menu", 99)
	_liste_cid.reset_size()
	var r: Rect2 = _zones.get("bas_cid", Rect2(_souris, Vector2.ZERO))
	_ouvrir_liste(_liste_cid, r.position - Vector2(0.0, _liste_cid.size.y))


## HUD proposés pour ce navire : genre → vrai s'il a une source (faux : case grisée).
func _genres_hud() -> Dictionary:
	var genres := {"azipod": false, "relative_wind": true, "true_wind": true, "bow_thruster": false, "rudder": true}
	for p in (_description.propulseurs if _description != null else []):
		genres["bow_thruster" if p.x >= 0.0 else "stern_thruster"] = true
	return genres


## Côté de chaque safran (« babord », « tribord » ; vide s'il est seul), lecture de la phrase RSA.
func _cotes_safrans() -> PackedStringArray:
	return ClientPytheas.cotes_safrans(_description)


## Propulseurs latéraux de l'avant (x ≥ 0) ou de l'arrière, dans l'ordre du navire.
func _propulseurs(avant: bool) -> Array:
	return (_description.propulseurs if _description != null else []).filter(func(p) -> bool: return (p.x >= 0.0) == avant)


## Case route de l'Upper Toolbar (« No Route Loaded », « Route MON: <nom> ») : un clic, gauche ou droit, avec ou sans route
## chargée, ouvre le menu Monitor Route, Route ETA, Select Route, Edit Route (ETDEL, 15/11/2026, remarque 9 : prime sur la
## question ouverte 55).
func _ouvrir_menu_route() -> void:
	if _menu_route == null:
		_menu_route = _liste(["Monitor Route", "Route ETA", "Select Route", "Edit Route"], func(i: int) -> void:
			match i:
				0:
					_routes.ouvrir("monitor")
				1:
					_routes.ouvrir("route_eta")
				2:
					_ouvrir_liste_routes.call_deferred()   # après la fermeture de ce menu
				3:
					_routes.ouvrir("edit")
			_redessiner_barres())
	_menu_route.reset_size()
	var r: Rect2 = _zones.get("route", Rect2(_souris, Vector2.ZERO))
	_ouvrir_liste(_menu_route, Vector2(r.position.x, r.end.y))


## Select Route (menu de la case route) : liste des routes enregistrées sans erreur, le choix la charge pour la
## surveillance (Load Route), « Unload » décharge la route surveillée.
func _ouvrir_liste_routes() -> void:
	if _liste_routes == null:
		_liste_routes = _liste([], func(i: int) -> void:
			var chemins: PackedStringArray = _liste_routes.get_meta("chemins", PackedStringArray())
			if i < chemins.size():
				_routes.surveiller_route(chemins[i])
			else:
				_routes._effacer_surveillee()
			_redessiner_barres())
	_liste_routes.clear()
	var chemins := PackedStringArray()
	for route: Dictionary in _routes.routes_valides():
		_liste_routes.add_check_item(str(route["nom"]), chemins.size())
		# Route surveillée : cochée et inactive (la choisir relancerait le suivi sans confirmation).
		var surveillee := not _routes.surveillee.is_empty() and str(route["chemin"]) == _routes._chemin_s
		_liste_routes.set_item_checked(chemins.size(), surveillee)
		_liste_routes.set_item_disabled(chemins.size(), surveillee)
		chemins.append(str(route["chemin"]))
	_liste_routes.set_meta("chemins", chemins)
	if _liste_routes.item_count == 0:
		_liste_routes.add_item("No Routes", 0)
		_liste_routes.set_item_disabled(0, true)
	if not _routes.surveillee.is_empty():
		_liste_routes.add_separator()
		_liste_routes.add_item("Unload", chemins.size())
	_liste_routes.reset_size()
	var r: Rect2 = _zones.get("route", Rect2(_souris, Vector2.ZERO))
	_ouvrir_liste(_liste_routes, Vector2(r.position.x, r.end.y))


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
		98:
			_ouvrir_pages_cid()
		99:
			pass                                     # Close Menu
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


## Toute la souris passe ici d'abord, quel que soit ce qu'elle survole : position (survol des barres, Show Menu) ; fenêtre
## flottante ou HUD cliqué mis au premier plan ; ligne, cercle ou intersection d'un ERBL tirés jusqu'au relâchement ;
## réglage à la boule en cours (relevé de la durée du vecteur, d'un ERBL, champ d'une fenêtre ; UG 3-19, 8-14, 10-3) :
## - la boule à gauche ou à droite règle (sans bouton tenu), le pas grandit avec la vitesse du geste ; molette : un pas ;
## - un appui gauche arme : glisser en le tenant règle aussi (tactile, sans survol), le relâchement accepte ;
## - un appui droit annule ; un chiffre tapé au clavier ouvre le pavé numérique du champ ;
## - Adjust EBL/VRM1 : l'ERBL suit le curseur jusqu'au relâchement.
## Pavé numérique ouvert : chiffres, point, Retour arrière, Entrée et Échap du clavier du PC.
func _input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	if touche != null and touche.pressed:
		if _f_pave.visible:
			_touche_pave(touche)
			get_viewport().set_input_as_handled()
		elif not _reglage.is_empty() and not _reglage.begins_with("point") and _chiffre(touche) != "":
			var nom := _reglage
			var champ := _champ_regle
			_finir_reglage(true)
			_ouvrir_pave_pour(nom, champ)
			_touche_pave(touche)
			get_viewport().set_input_as_handled()
		return
	var souris := event as InputEventMouse
	if souris == null or not is_visible_in_tree():
		return
	var p := get_global_transform_with_canvas().affine_inverse() * souris.position
	_souris = p
	var b := event as InputEventMouseButton
	if b != null and not b.pressed and _avaler_relache and b.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		_avaler_relache = false
		get_viewport().set_input_as_handled()
		return
	if b != null and b.pressed:
		_au_premier_plan(p)
	if not _tire_erbl.is_empty() and event is InputEventMouseMotion:
		_suivre_point_erbl(int(_tire_erbl.right(1)), p - _zone_carte.position, _tire_erbl.left(3).replace("bou", "bout"))
		return
	if _reglage.is_empty():
		return
	get_viewport().set_input_as_handled()
	var m := event as InputEventMouseMotion
	if m != null:
		if _reglage.begins_with("point"):
			_suivre_point_erbl(0, p - _zone_carte.position)
		elif _arme or (m.button_mask & MOUSE_BUTTON_MASK_LEFT) == 0:
			_regler_de(p.x - _x_reglage)
		_x_reglage = p.x
		return
	if b == null:
		return
	if b.pressed and (b.button_index == MOUSE_BUTTON_WHEEL_UP or b.button_index == MOUSE_BUTTON_WHEEL_DOWN):
		if not _reglage.begins_with("point"):
			_regler_de((1.0 if b.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0) * _pas_molette(), true)
	elif b.pressed and b.button_index == MOUSE_BUTTON_RIGHT:
		_finir_reglage(true)
		_avaler_relache = true
	elif b.button_index == MOUSE_BUTTON_LEFT:
		if b.pressed:
			_arme = true                          # appui armé : glisser règle, le relâchement accepte
			_x_reglage = p.x
		elif _arme:
			_finir_reglage(false)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_MOUSE_EXIT:
		_souris = Vector2(-1, -1)                 # curseur sorti de la fenêtre : plus de survol
	elif what in [NOTIFICATION_WM_WINDOW_FOCUS_OUT, NOTIFICATION_APPLICATION_FOCUS_OUT]:
		_glisse = Vector2(NAN, NAN)               # focus perdu : plus de glisser
		_glisse_actif = false


## Fenêtre flottante sous le point (la plus haute) mise au-dessus des autres ; à défaut, HUD sous le point au-dessus des
## autres HUD.
func _au_premier_plan(p: Vector2) -> void:
	for i in range(get_child_count() - 1, -1, -1):
		var f := get_child(i) as Control
		if f != null and f.visible and f.mouse_filter != Control.MOUSE_FILTER_IGNORE and f.get_rect().has_point(p):
			if f is PanelContainer and f in _fenetres:
				_monter(f)
			return                                # contrôle le plus haut sous le point (fenêtre, Main Menu)
	for i in range(_zone_carte.get_child_count() - 1, -1, -1):
		var h := _zone_carte.get_child(i) as Control
		if h is HudEcdis and h.visible and h.get_rect().has_point(p - _zone_carte.position):
			_zone_carte.move_child(h, -1)
			return


## Fenêtre flottante (ou Main Menu) mise au-dessus des fenêtres flottantes (et du Main Menu pour lui-même), sous les
## listes déroulantes : une liste ouverte ne se ferme pas.
func _monter(c: Control) -> void:
	var haut := c.get_index()
	for f: Control in _fenetres:
		haut = maxi(haut, f.get_index())
	if c == _menu or not _menu.visible:
		haut = maxi(haut, _menu.get_index())
	if c.get_index() < haut:
		move_child(c, haut)


## Champ numérique d'une fenêtre (champ_boule_ecdis.gd) réglé à la boule (UG 8-14, 8-18).
func _commencer_champ(champ: Button) -> void:
	if not _reglage.is_empty():
		_finir_reglage(false)
	_champ_regle = champ
	_commencer_reglage("champ")


## Réglage à la boule d'un relevé (« duree », « ebl<n> », « vrm<n> », « champ ») : le relevé passe en vert (UG 10-3).
func _commencer_reglage(nom: String) -> void:
	if nom.begins_with("ebl") or nom.begins_with("vrm"):
		if not (_ebl_on[int(nom.right(1))] or (nom.begins_with("vrm") and _vrm_on[int(nom.right(1))])):
			return
	if _reglage == nom:
		_finir_reglage(false)                     # second clic sur le relevé : accepté
		return
	if not _reglage.is_empty():
		_finir_reglage(false)
	_reglage = nom
	_reglage_avant = _valeur_reglee()
	_brut = _reglage_avant
	_x_reglage = _souris.x
	_t_reglage = Time.get_ticks_usec()
	_arme = false
	if _champ_regle != null and nom == "champ":
		_champ_regle.set_pressed_no_signal(true)
		_champ_regle.call("commencer")
	_maj_erbl()


func _finir_reglage(annule: bool) -> void:
	if annule:
		if _reglage.begins_with("point"):
			_ebl[0] = _reglage_avant_erbl[0]
			_vrm[0] = _reglage_avant_erbl[1]
			_ebl_on[0] = _reglage_avant_erbl[2]
			_vrm_on[0] = _reglage_avant_erbl[3]
		else:
			_poser_valeur(_reglage_avant)
	if _reglage == "champ" and is_instance_valid(_champ_regle):
		_champ_regle.set_pressed_no_signal(false)
		_champ_regle.call("finir", annule)        # annulé : l'objet réglé revient à son état d'avant (routes)
	_champ_regle = null
	_reglage = ""
	_arme = false
	_maj_erbl()
	_dessus.queue_redraw()
	_enregistrer()


func _valeur_reglee() -> float:
	match _reglage:
		"duree":
			return duree_vecteur
		"ebl0", "ebl1":
			return _ebl[int(_reglage.right(1))]
		"vrm0", "vrm1":
			return _vrm[int(_reglage.right(1))]
		"champ":
			return float(_champ_regle.get("value")) if is_instance_valid(_champ_regle) else 0.0
	return 0.0


## px de boule pour un cran de molette.
func _pas_molette() -> float:
	if _reglage.begins_with("ebl"):
		return 1.0 * PX_PAR_DEGRE
	if _reglage.begins_with("vrm"):
		return 10.0
	if _reglage == "champ":
		return ChampBoule.PX_PAR_PAS
	return PX_PAR_MINUTE * 0.5


## Valeur réglée de `dpx` px de boule : durée du vecteur (½ min), EBL (½°), VRM (au pixel de la carte), champ (son pas) ;
## au-delà de VITESSE_ACCEL px/s le geste compte plus (gain au carré de la vitesse, borné par la plage du champ : ESTIME,
## pour parcourir 0 à 99 999 m en un geste). La valeur brute garde les fractions de pas entre deux mouvements.
func _regler_de(dpx: float, sans_gain := false) -> void:
	var maintenant := Time.get_ticks_usec()
	var dt := maxf((maintenant - _t_reglage) / 1e6, 0.001)
	_t_reglage = maintenant
	var gain := 1.0
	var vitesse := absf(dpx) / dt
	if not sans_gain and vitesse > VITESSE_ACCEL:
		gain = minf(pow(vitesse / VITESSE_ACCEL, 2.0), _gain_max())
	match _reglage:
		"duree":
			_brut = clampf(_brut + dpx * gain / PX_PAR_MINUTE, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX)
		"ebl0", "ebl1":
			_brut += dpx * gain * deg_to_rad(1.0 / PX_PAR_DEGRE)
		"vrm0", "vrm1":
			_brut = clampf(_brut + dpx * gain / (echelle_px_par_m() * MILLE), 0.0, VRM_MAX)
		"champ":
			if not is_instance_valid(_champ_regle):
				return
			var unite := float(_champ_regle.get("step")) / ChampBoule.PX_PAR_PAS
			_brut = clampf(_brut + dpx * gain * unite, float(_champ_regle.get("min_value")),
					float(_champ_regle.get("max_value")))
	_poser_valeur(_brut)
	_maj_erbl()                                   # relevé de l'ERBL suivi pendant le réglage (UG 10-3)
	_redessiner_barres()
	_dessus.queue_redraw()


## Gain maximal du geste rapide : la plage du champ en environ 300 pas (au moins 1), 10 pour les relevés de la barre.
func _gain_max() -> float:
	if _reglage == "champ" and is_instance_valid(_champ_regle):
		var pas := maxf(float(_champ_regle.get("step")), 1e-6)
		return maxf(1.0, (float(_champ_regle.get("max_value")) - float(_champ_regle.get("min_value"))) / pas / 300.0)
	return 10.0


func _poser_valeur(valeur: float) -> void:
	match _reglage:
		"duree":
			duree_vecteur = clampf(roundf(valeur * 2.0) / 2.0, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX)
		"ebl0", "ebl1":
			_ebl[int(_reglage.right(1))] = fposmod(deg_to_rad(roundf(rad_to_deg(valeur) * 2.0) / 2.0), TAU)
		"vrm0", "vrm1":
			_vrm[int(_reglage.right(1))] = clampf(snappedf(valeur, 0.01), 0.0, VRM_MAX)
		"champ":
			if is_instance_valid(_champ_regle):
				_champ_regle.set("value", valeur)        # value_changed : la route suit le réglage


# --- Pavé numérique (UG 3-19 : clic droit sur le champ, chiffres, Back, OK) -------------------------------------------

## Pavé du relevé ou du champ `nom` (« duree », « ebl<n> », « vrm<n> », « champ » avec `champ`), posé près du curseur.
func _ouvrir_pave_pour(nom: String, champ: Button = null) -> void:
	match nom:
		"duree":
			_pave_cible = {"mini": DUREE_VECTEUR_MIN, "maxi": DUREE_VECTEUR_MAX, "poser": func(v: float) -> void:
				duree_vecteur = clampf(roundf(v * 2.0) / 2.0, DUREE_VECTEUR_MIN, DUREE_VECTEUR_MAX)}
		"ebl0", "ebl1":
			var i := int(nom.right(1))
			if not _ebl_on[i]:
				return
			_pave_cible = {"mini": 0.0, "maxi": 359.9, "poser": func(v: float) -> void:
				_ebl[i] = fposmod(deg_to_rad(snappedf(v, 0.1)), TAU)}
		"vrm0", "vrm1":
			var i := int(nom.right(1))
			if not (_ebl_on[i] or _vrm_on[i]):
				return
			_pave_cible = {"mini": 0.0, "maxi": VRM_MAX, "poser": func(v: float) -> void:
				_vrm[i] = snappedf(v, 0.01)}
		"champ":
			if champ == null or not bool(champ.get("editable")) or bool(champ.get("vide")):
				return
			_pave_cible = {"mini": float(champ.get("min_value")), "maxi": float(champ.get("max_value")),
					"poser": func(v: float) -> void:
						if is_instance_valid(champ):
							champ.set("value", v)}
		_:
			return
	_pave_texte.text = ""
	_f_pave.visible = true
	_f_pave.reset_size()
	_f_pave.position = (_souris + Vector2(-20.0, 16.0)).clamp(Vector2.ZERO, size - _f_pave.size)


## Chiffre ou point d'une touche du clavier (pavé du clavier compris), "" sinon.
static func _chiffre(t: InputEventKey) -> String:
	var c := char(t.unicode) if t.unicode > 0 else ""
	return c if c in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."] else ""


func _touche_pave(t: InputEventKey) -> void:
	var c := _chiffre(t)
	if not c.is_empty():
		_appuyer_pave(c)
	elif t.keycode == KEY_BACKSPACE:
		_appuyer_pave("Back")
	elif t.keycode == KEY_ENTER or t.keycode == KEY_KP_ENTER:
		_appuyer_pave("OK")
	elif t.keycode == KEY_ESCAPE:
		_f_pave.visible = false


func _appuyer_pave(touche: String) -> void:
	match touche:
		"Back":
			_pave_texte.text = _pave_texte.text.left(-1)
		"OK":
			var texte := _pave_texte.text
			_f_pave.visible = false
			if texte.is_valid_float() and not _pave_cible.is_empty():
				(_pave_cible["poser"] as Callable).call(clampf(texte.to_float(), _pave_cible["mini"], _pave_cible["maxi"]))
				_maj_erbl()
				_redessiner_barres()
				_dessus.queue_redraw()
				_enregistrer()
		".":
			if not "." in _pave_texte.text:
				_pave_texte.text += "."
		_:
			if _pave_texte.text.length() < 9:
				_pave_texte.text += touche


func _suivre_menu() -> void:
	if not _menu.visible:
		return
	_maj_entrees_menu()                       # fenêtre fermée par son X : entrée éteinte
	_monter(_menu)                            # Main Menu ouvert : au-dessus des fenêtres flottantes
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
		var ne := _zone.plan_depuis_wgs84(lat, lon)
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


## --ecdis-essai plan : conversions de la Zone, à confronter à pytheas.commun.geo (position GPS → plan ; coins de la
## carte : plan → Lat/Lon du curseur, relèvement et distance depuis O ; convergence ; points de la route éditée).
func _journal_plan() -> void:
	if _zone == null or _mesure == null:
		return
	var ne := _zone.plan_depuis_wgs84(_mesure.lat, _mesure.lon) if is_finite(_mesure.lat) else PackedFloat64Array([NAN, NAN])
	var ligne := "PHILEAS ECDIS plan zone=%s plan=%s gps=%.9f,%.9f ne=%.4f,%.4f mesure_ne=%.4f,%.4f gamma=%.6f gamma_mesure=%.6f dr=%s" % [
			_zone.nom, _zone.plan_nom if not _zone.plan_nom.is_empty() else "local", _mesure.lat, _mesure.lon, ne[0], ne[1],
			_mesure.n, _mesure.e, rad_to_deg(_zone.convergence(_mesure.lat, _mesure.lon)) if is_finite(_mesure.lat) else NAN,
			rad_to_deg(_convergence()), _capteurs.en_dr]
	if _pose != null:
		ligne += " pose=%.4f,%.4f" % [_pose.n, _pose.e]
	var taille := _zone_carte.size
	for coin: Vector2 in [Vector2(1, 1), Vector2(taille.x - 1, 1), Vector2(taille.x - 1, taille.y - 1), Vector2(1, taille.y - 1)]:
		var q := Repere.plan_depuis_carte(vue_ecran().affine_inverse() * coin)
		var w := _zone.wgs84_depuis_plan(q.x, q.y)
		var rd := _relevement(Vector2(_pose.n, _pose.e), q) if _pose != null else Vector2(NAN, NAN)
		ligne += " coin=%.4f,%.4f>%.9f,%.9f[%s %s]rb=%.4f,%.3f" % [q.x, q.y, w[0], w[1], _latitude(w[0]), _longitude(w[1]),
				rad_to_deg(rd.x), rd.y]
	for p: Dictionary in _routes.edition.get("points", []):
		var pn := _zone.plan_depuis_wgs84(float(p["lat"]), float(p["lon"]))
		ligne += " wp=%.9f,%.9f>%.4f,%.4f" % [float(p["lat"]), float(p["lon"]), pn[0], pn[1]]
	print(ligne)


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

## Bouton ERBL n de la Lower Toolbar : fenêtre ERBL n ouverte ou fermée (UG 10-2), posée au-dessus du bouton, l'autre
## fenêtre ERBL au-dessus d'elle si elle est ouverte (figure UG 10-2).
func _ouvrir_erbl(i: int) -> void:
	var f := _f_erbl[i]
	_basculer(f)
	if not f.visible or f.has_meta("deplacee"):
		return
	f.reset_size()
	var bouton: Rect2 = _zones.get("bas_erbl%d" % i, Rect2(size.x * 0.5, size.y - H_BAS, 60.0, 20.0))
	var y := size.y - H_BAS - f.size.y - 2.0
	var autre := _f_erbl[1 - i]
	if autre.visible and not autre.has_meta("deplacee") and absf(autre.position.y - y) < f.size.y:
		y = autre.position.y - f.size.y - 2.0
	f.position = Vector2(clampf(bouton.position.x, 0.0, maxf(size.x - f.size.x, 0.0)), maxf(y, H_HAUT))
	_maj_erbl()


## Bouton EBLn ou VRMn de la fenêtre : allumé ou éteint ; EBL allumé la première fois à 5° sur tribord du cap (EBL 1) ou
## sur bâbord (EBL 2), UG 10-2 ; réglages gardés une fois éteint.
func _basculer_ebl_vrm(i: int, vrm: bool) -> void:
	if _reglage.ends_with(str(i)):
		_finir_reglage(false)
	if vrm:
		_vrm_on[i] = not _vrm_on[i]
	else:
		_ebl_on[i] = not _ebl_on[i]
		if _ebl_on[i] and not is_finite(_ebl[i]):
			_ebl_relatif[i] = false
			_ebl[i] = fposmod((_mesure.cap_vrai if _cap_valide() else 0.0) + deg_to_rad(EBL_DEFAUT[i]), TAU)
	_maj_erbl()
	_dessus.queue_redraw()


## T/R de la fenêtre (UG 10-3) : relèvement vrai ou relatif au cap ; la ligne reste où elle est au basculement.
func _basculer_relatif(i: int) -> void:
	if not _cap_valide() or not is_finite(_ebl[i]):
		return
	var vrai := _ebl_vrai(i)
	_ebl_relatif[i] = not _ebl_relatif[i]
	_poser_ebl_vrai(i, vrai)
	_maj_erbl()


## Relèvement vrai de l'EBL n (rad) ; NAN en R sans cap.
func _ebl_vrai(i: int) -> float:
	if not _ebl_relatif[i]:
		return _ebl[i]
	return fposmod(_ebl[i] + _mesure.cap_vrai, TAU) if _cap_valide() else NAN


func _poser_ebl_vrai(i: int, vrai: float) -> void:
	var r := vrai - (_mesure.cap_vrai if _ebl_relatif[i] and _cap_valide() else 0.0)
	_ebl[i] = fposmod(deg_to_rad(roundf(rad_to_deg(r) * 10.0) / 10.0), TAU)


## Relèvement vrai (rad) et distance (NM) depuis O d'un point de la carte (px de la zone de la carte).
func _depuis_o(point: Vector2) -> Vector2:
	var q := Repere.plan_depuis_carte(vue_ecran().affine_inverse() * point)
	var rd := _relevement(Vector2(_pose_dessin.n, _pose_dessin.e), q)      # origine des ERBL : navire dessiné
	return Vector2(rd.x, rd.y / MILLE)


## Adjust EBL/VRM1 (menu contextuel, UG 10-7) : EBL 1 et VRM 1 allumés, passant par le point ; ils suivent ensuite la
## boule jusqu'au clic gauche (clic droit : réglages d'avant).
func _regler_erbl_au_point(point: Vector2) -> void:
	if _pose == null:
		return
	_reglage_avant_erbl = [_ebl[0], _vrm[0], _ebl_on[0], _vrm_on[0]]
	_ebl_on[0] = true
	_vrm_on[0] = true
	_suivre_point_erbl(0, point)
	_reglage = "point0"
	_maj_erbl()


## ERBL n passant par le point (px de la zone de la carte) : relèvement seul (ligne tirée), distance seule (cercle), ou
## les deux (intersection, Adjust EBL/VRM).
func _suivre_point_erbl(i: int, point: Vector2, quoi := "bout") -> void:
	if _pose == null:
		return
	var rd := _depuis_o(point)
	if quoi != "vrm":
		_poser_ebl_vrai(i, rd.x)
	if quoi != "ebl":
		_vrm[i] = clampf(snappedf(rd.y, 0.01), 0.0, VRM_MAX)
	_maj_erbl()
	_dessus.queue_redraw()


## Partie d'un ERBL sous le point (px de la zone de la carte), à PRISE_ERBL px : « bout<n> » (intersection), « vrm<n> »
## (cercle), « ebl<n> » (ligne) ; "" : rien.
func _erbl_sous(p: Vector2) -> String:
	if _pose == null or _carte_tenue:
		return ""
	var vue := vue_ecran()
	var o := vue * Repere.point_carte(_pose_dessin.n, _pose_dessin.e)      # ERBL accrochés au navire dessiné
	for i in 2:
		var r := _vrm[i] * MILLE * echelle_px_par_m()
		var vrai := _ebl_vrai(i)
		if _ebl_on[i] and is_finite(vrai):
			var dir := _direction_ecran(vue, vrai)
			if p.distance_to(o + dir * r) <= PRISE_ERBL:
				return "bout%d" % i
			var t := (p - o).dot(dir)
			if t > PRISE_ERBL and absf((p - o).cross(dir)) <= PRISE_ERBL:
				return "ebl%d" % i
		if _vrm_on[i] and r > 2.0 and absf(p.distance_to(o) - r) <= PRISE_ERBL:
			return "vrm%d" % i
	return ""


func _direction_ecran(vue: Transform2D, vrai: float) -> Vector2:
	var gamma := _convergence()
	return vue.basis_xform(Repere.point_carte(cos(vrai - gamma), sin(vrai - gamma))).normalized()


## Fenêtres ERBL 1 et 2 : boutons EBLn et VRMn (gras et violets allumés), relevés en creux (relèvement et réciproque,
## distance ; « Off » éteint ; verts pendant le réglage), T/R.
func _maj_erbl() -> void:
	for i in _erbl_ctrl.size():
		if not _f_erbl[i].visible:
			continue
		var c: Dictionary = _erbl_ctrl[i]
		(c["ebl"] as Button).set_pressed_no_signal(_ebl_on[i])
		(c["vrm"] as Button).set_pressed_no_signal(_vrm_on[i])
		var lecture_ebl: Button = c["lecture_ebl"]
		var lecture_vrm: Button = c["lecture_vrm"]
		lecture_ebl.disabled = not _ebl_on[i]
		lecture_vrm.disabled = not (_ebl_on[i] or _vrm_on[i])
		var r := rad_to_deg(_ebl[i]) if is_finite(_ebl[i]) else NAN
		var allume := _ebl_on[i] and is_finite(r)
		lecture_ebl.text = "%05.1f°  (%05.1f°)" % [fposmod(r, 360.0), fposmod(r + 180.0, 360.0)] if allume else "Off"
		lecture_vrm.text = "%.2f NM" % _vrm[i] if not lecture_vrm.disabled else "Off"
		lecture_ebl.set_pressed_no_signal(_reglage in ["ebl%d" % i, "point%d" % i])
		lecture_vrm.set_pressed_no_signal(_reglage in ["vrm%d" % i, "point%d" % i])
		(c["tr"] as Button).text = "R" if _ebl_relatif[i] else "T"
	_redessiner_barres()


func _ajouter_point_distance(point: Vector2) -> void:
	_distance.append(Repere.plan_depuis_carte(vue_ecran().affine_inverse() * point))
	_maj_distance()
	_dessus.queue_redraw()


## Relèvement vrai (rad) et distance (m) de a vers b, points (n, e) du plan de la zone : loxodromie sur l'ellipsoïde
## WGS84, indépendante du plan (shortcut : loxodromie seule, à reprendre au-delà de 75 NM, où la notice trace aussi
## l'orthodromie). Sans zone : droite du plan.
func _relevement(a: Vector2, b: Vector2) -> Vector2:
	var d := b - a
	if _zone == null:
		return Vector2(fposmod(atan2(d.y, d.x), TAU), d.length())
	var wa := _zone.wgs84_depuis_plan(a.x, a.y)
	var wb := _zone.wgs84_depuis_plan(b.x, b.y)
	return RouteEcdis.loxodromie(wa[0], wa[1], wb[0], wb[1])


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
	var position_objet := _position_objet(i)
	var lignes := PackedStringArray([RequeteS57.nom_classe(str(objet["c"]))])
	if _zone != null:
		var wgs := _zone.wgs84_depuis_plan(position_objet.x, position_objet.y)
		lignes.append("Position: %s  %s" % [_latitude(wgs[0]), _longitude(wgs[1])])
	lignes.append("Dataset: %s" % str(objet["cellule"]))
	var attributs: Dictionary = objet["a"]
	for cle: String in attributs:
		lignes.append("%s (%s): %s" % [RequeteS57.nom_attribut(cle), cle, str(attributs[cle])])
	_requete_texte.text = "\n".join(lignes)
	_f_requete.reset_size()
	_dessus.queue_redraw()


## Position (n, e) d'un objet du Chart Query : l'objet ponctuel, à défaut le point interrogé.
func _position_objet(i: int) -> Vector2:
	var point: Vector2 = _requete_liste.get_meta("point", Vector2(NAN, NAN))
	if i < 0 or i >= _requete.size() or str(_requete[i]["genre"]) != "point":
		return point
	return (_requete[i]["points"] as PackedVector2Array)[0]


## Position (n, e) de l'objet choisi dans le Chart Query (Start Position par Query, fenêtre Search and Rescue).
func position_objet_requete() -> Vector2:
	var choix := _requete_liste.get_selected_items()
	return _position_objet(choix[0] if not choix.is_empty() else 0)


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
	if k != _k_popups:
		_k_popups = k                            # listes et dialogues refaits au changement de palette seulement
		ThemeEcdis.construire(_theme_popups, k, _police, _police_grasse)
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
	vecteurs_relatifs = _lire(f, "vecteurs_relatifs", vecteurs_relatifs)
	# Pages du CID : blocs connus seulement, une fois chacun ; page absente ou illisible : contenu par défaut.
	var pages: Dictionary = _lire(f, "cid_pages", {})
	for p: String in PAGES_DEFAUT:
		if pages.get(p) is Array:
			var blocs := []
			for id: Variant in pages[p]:
				if BLOCS.has(str(id)) and not str(id) in blocs:
					blocs.append(str(id))
			pages_cid[p] = blocs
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
	_goto.lire_reglages(f)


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
			"tri": tri, "vrm1": _vrm[0], "vrm2": _vrm[1], "vecteurs_relatifs": vecteurs_relatifs, "cid_pages": pages_cid}
	for cle: String in profondeurs:
		valeurs["profondeur_" + cle] = profondeurs[cle]
	valeurs.merge(_routes.reglages())
	valeurs.merge(_alertes.reglages())
	valeurs.merge(_veille.reglages())
	valeurs.merge(_lignes.reglages())
	valeurs.merge(_historique.reglages())
	valeurs.merge(_goto.reglages())
	for cle: String in valeurs:
		f.set_value("ecdis", cle, valeurs[cle])
	var erreur := f.save(fichier_reglages)
	if erreur != OK:
		print("PHILEAS réglages de l'ECDIS non enregistrés dans %s (erreur %d)" % [fichier_reglages, erreur])


## --ecdis-essai : « cle=valeur » séparés par « , » : palette=day|dusk|night, presentation=cup, echelle=N (0 : A),
## couches=base|standard|all, quatre=0|1, securite=M, sondes=M, texte=X, bas, menu=<fonction>|charts|targets, garder,
## reglages=<fichier> (réglages lus et, avec garder, écrits dans ce fichier : lu dans _ready), routes=<dossier> (routes
## lues et écrites dans ce dossier, schémas de recherche compris : lu dans _ready),
## page=default|docking|environment|route|sea, curseur, cid=0, activer=<nom ou MMSI> (répétable), choisir=<nom ou MMSI>,
## journal (cibles et calculs dans la sortie), plan (conversions de la Zone dans la sortie), poses (pose dessinée et
## reçue à chaque image), ais=0 (Enable Input décoché), erbl (ERBL 1 et 2 allumés), distance (trois points posés autour du
## navire), requete=x:y (Chart Query au point, fractions de la carte), hud=<genre> (répétable), docking ; route_* :
## routes (poste/ecdis/routes_ecdis.gd, essai()) ; étape 4 : acquitter=<heure de simulation, s> (toutes les alertes
## acquittées dans cette fenêtre), lookahead=<N>nm|<N>min, menu=dangers|alertes|sourdine ; avec un essai, alertes et
## indicateur écrits dans la sortie ; étape 5 : menu_fonction=<fonction> (ouverte comme depuis le Main Menu),
## clés de capteurs_ecdis.gd (perte, source_*, place_*), lignes_ecdis.gd (pi, degagement), historique_ecdis.gd (mob,
## evenement, trace_capteur) ; souris=<parcours> et souris_dossier=<dossier des captures> (événements d'entrée simulés,
## poste/ecdis/souris_essai_ecdis.gd) ; clino=<pitch>:<roll> (degrés, dessin de la page Sea) ; vitesses=<avant>:
## <longitudinale>:<arrière> (nœuds, dessin de la silhouette Docking).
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
			"nuit_demandee":
				_choisir_palette.call_deferred(2)       # dialogue « Select Night mode? » ouvert (captures)
			"cid":
				_cid = valeur != "0"
				_placer()
			"activer":
				_essai_activer.append(valeur.to_lower())
			"choisir":
				_essai_choisir = valeur.to_lower()
			"journal":
				_essai_journal = true
			"plan":
				_essai_plan = true
			"poses":
				_essai_poses = true
			"clino":
				_essai_clino = Vector2(valeur.get_slice(":", 0).to_float(), valeur.get_slice(":", 1).to_float())
			"vitesses":
				_essai_vitesses = Vector3(valeur.get_slice(":", 0).to_float(), valeur.get_slice(":", 1).to_float(),
						valeur.get_slice(":", 2).to_float()) * NOEUD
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
			"souris", "souris_dossier":
				# Parcours à la souris par événements d'entrée simulés (poste/ecdis/souris_essai_ecdis.gd).
				if _souris_essai == null:
					_souris_essai = load("res://poste/ecdis/souris_essai_ecdis.gd").new()
					_souris_essai.ecran = self
					add_child.call_deferred(_souris_essai)
				if cle == "souris":
					_souris_essai.actions = valeur.split(";", false)
				else:
					_souris_essai.dossier = valeur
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


## État relevé par le parcours simulé (souris_essai_ecdis.gd, action e:) : ERBL, réglage en cours, fenêtres de dessus en
## dessous, HUD.
func etat_essai() -> String:
	var ouvertes := PackedStringArray()
	for i in range(get_child_count() - 1, -1, -1):
		var f := get_child(i) as PanelContainer
		if f != null and f in _fenetres and f.visible:
			ouvertes.append("%s@%d,%d" % [f.name, f.position.x, f.position.y])
	var huds := PackedStringArray()
	for genre: String in _huds:
		var h: Control = _huds[genre]
		huds.append("%s@%d,%d" % [genre, h.position.x, h.position.y])
	return "ebl=%s vrm=%s brg=%.1f/%.1f%s rng=%.2f/%.2f reglage=%s tire=%s fenetres=[%s] huds=[%s]" % [_ebl_on, _vrm_on,
			rad_to_deg(_ebl[0]), rad_to_deg(_ebl[1]), "R" if _ebl_relatif[0] else "T", _vrm[0], _vrm[1], _reglage,
			_tire_erbl, ", ".join(ouvertes), ", ".join(huds)] + " menu=%s requete=%d duree=%.1f valeur=%.2f pave=%s route=%s modifiee=%s" % [
			_menu.visible, _requete.size(), duree_vecteur, _valeur_reglee(), _pave_texte.text if _f_pave.visible else "-", _resume_route(),
			_routes.modifiee] + " page=%s blocs=%s vecteurs=%s" % [_page, ",".join(PackedStringArray(pages_cid.get(_page, []))),
			"R" if vecteurs_relatifs else "T"] + " mouvement=%s tm=%s/%s/%d echelle=%.1f auto=%s navire_ecran=%s lieux=%s surveillee=%s" % [
			"TM Limits Off" if _libre else "TM", _tm, _reglage_tm, Time.get_ticks_msec() - _tm_montre_ms, denominateur, auto, (vue_ecran() * Repere.point_carte(_pose.n, _pose.e)).round()
			if _pose != null else Vector2(NAN, NAN), ",".join(PackedStringArray(_goto.lieux.keys())), _routes.surveillee.get("nom", "")] + " sar=%s/%s/W%.1f depart=%s" % [_recherche.schema, _recherche._mode_depart, _recherche.valeurs["largeur"],
			", ".join(Array(_recherche._lat_lon(_recherche.depart)).map(func(x: float) -> String: return "%.5f" % x))]


## Route en préparation résumée pour les essais : XTD bâbord, tribord et vitesse (nœuds) de chaque branche.
func _resume_route() -> String:
	var t := PackedStringArray()
	for p: Dictionary in _routes.edition.get("points", []).slice(1):
		t.append("%d/%d/%.1f" % [p["xtd_babord"], p["xtd_tribord"], float(p["vitesse"]) / NOEUD])
	return " ".join(t)


## Essais qui attendent le navire : ERBL allumés, points de la Distance Line, Chart Query.
func _poser_essai_points() -> void:
	var o := Vector2(_pose.n, _pose.e)
	for morceau in _essai_points.split(";", false):
		if morceau == "erbl":
			_basculer_ebl_vrm(0, false)
			_basculer_ebl_vrm(0, true)
			_basculer_ebl_vrm(1, false)
			_basculer_ebl_vrm(1, true)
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
	_recherche.dessiner(_dessus, vue)
	_dessiner_trace(vue)
	_dessiner_distance(vue)
	if _pose != null and _propre != null:
		_dessiner_navire(vue)
		_dessiner_erbl(vue)
	_dessiner_cibles(vue)
	_dessiner_cadres()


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
	var hauteur := roundf(longueur * px_par_mille)
	var bas := roundf(_zone_carte.size.y - (H_BAS + 14.0 if _bas_visible else 14.0))
	var x := 14.0
	var teinte := _c("SCLBR")
	# Segments pleins un sur deux, calés sur les pixels ; contour d'un pixel au demi-pixel (net).
	for k in range(0, 10, 2):
		var y0 := roundf(bas - hauteur * (k + 1) / 10.0)
		_dessus.draw_rect(Rect2(x, y0, 4.0, roundf(bas - hauteur * k / 10.0) - y0), teinte)
	_dessus.draw_rect(Rect2(x + 0.5, bas - hauteur + 0.5, 3.0, hauteur - 1.0), teinte, false, 1.0)
	var texte := ("%s NM" % ("%.1f" % longueur if longueur < 1.0 else "%d" % int(longueur)))
	_dessus.draw_string(_police, Vector2(x + 8.0, bas - hauteur + 10.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1,
			TAILLE_PETITE, _c("CHBLK"))


func _dessiner_trace(vue: Transform2D) -> void:
	if not trace_active or not _historique.relier or _trace.size() < 2 or not is_finite(_heure):
		return
	var points := PackedVector2Array()
	for k in range(_premier_point(_heure - duree_trace * 60.0), _trace.size()):
		points.append(vue * Repere.point_carte(_trace[k].x, _trace[k].y))
	if _pose_dessin != null:
		points.append(vue * Repere.point_carte(_pose_dessin.n, _pose_dessin.e))   # dernier segment : jusqu'au navire dessiné
	if points.size() >= 2:
		_dessus.draw_polyline(points, _c("PSTRK"), 2.5, true)          # trace principale : trait plein épais (UG 5-27)


func _dessiner_navire(vue: Transform2D) -> void:
	var pd := _pose_dessin                       # symbole et tracés accrochés : position lissée
	var o := vue * Repere.point_carte(pd.n, pd.e)
	var cap_ok := _cap_valide() and not _hors_ligne
	var teinte := _c("SHIPS") if cap_ok else _c("CURSR")             # cap invalide, hors ligne : orange (UG 3-8)
	var orange := _c("CURSR")
	var gamma := _convergence()
	if _hors_ligne:
		_dessiner_coque(vue, pd.n, pd.e, pd.cap_grille, orange, LARGEUR_COQUE)     # dernière place connue
		return
	if not cap_ok:
		# Sans cap mesuré : ni ligne de foi ni prédicteur ; contour orienté au COG, à défaut cercles seuls.
		if _cog_valide():
			_dessiner_coque(vue, pd.n, pd.e, _mesure.route_fond - gamma, teinte, LARGEUR_COQUE)
		else:
			for diametre: float in CERCLES_MM:
				_dessus.draw_arc(o, _px_mm(diametre) * 0.5, 0.0, TAU, 48, teinte, LARGEUR_COQUE, true)
		_vecteur_navire(vue, o, gamma, teinte)
		return
	if Carte2D.cinematique_connue(_propre):
		if silhouettes:
			for p in PredicteurEcdis.silhouettes(pd.n, pd.e, pd.cap_grille, _propre.u, _propre.v, _propre.r,
					intervalle, duree_prediction, Carte2D.SILHOUETTES_MAX):
				_dessiner_coque(vue, p.x, p.y, p.z, orange, 1.0, false)
		if vecteur_courbe:
			var trace := PredicteurEcdis.trace(pd.n, pd.e, pd.cap_grille, _propre.u, _propre.v, _propre.r,
					duree_prediction, 5.0)
			var points := PackedVector2Array()
			for p in trace:
				points.append(vue * Repere.point_carte(p.x, p.y))
			for k in range(0, points.size() - 1, 2):
				_dessus.draw_line(points[k], points[k + 1], orange, 1.0, true)
	var foi := vue.basis_xform(Repere.point_carte(cos(pd.cap_grille), sin(pd.cap_grille))).normalized()
	_dessus.draw_line(o, o + foi * _zone_carte.size.length() * 2.0, teinte, 1.0, true)
	# Position estimée : contour orangé, ligne de foi gardée (UG 3-4, 6-10).
	_dessiner_coque(vue, pd.n, pd.e, pd.cap_grille, orange if _capteurs.en_dr else teinte, LARGEUR_COQUE)
	_vecteur_navire(vue, o, gamma, teinte)


func _vecteur_navire(vue: Transform2D, o: Vector2, gamma: float, teinte: Color) -> void:
	if vecteurs_relatifs:
		return                                  # Relative : pas de vecteur du navire propre (UG 3-18)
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


## Contour à l'échelle (UG 3-3 : quand la largeur du navire dépasse 3 mm à l'écran), sinon double cercle de 6 et 3 mm ;
## `propre` : navire propre, avec sa ligne de travers (minimised symbol, UG 3-3) ; silhouette du prédicteur (`propre` faux)
## trop petite pour son contour : rien (écart voulu par ETDEL, 15/11/2026, remarque 4 : la notice la dessine à l'échelle
## à toute échelle, UG 5-39).
func _dessiner_coque(vue: Transform2D, n: float, e: float, cap_grille: float, teinte: Color, largeur: float,
		propre := true) -> void:
	var lpp := _description.Lpp if _description != null and _description.Lpp > 0.0 else 100.0
	var b := _description.B if _description != null and _description.B > 0.0 else 20.0
	var o := vue * Repere.point_carte(n, e)
	var contour := b * echelle_px_par_m() > _px_mm(LARGEUR_MIN_MM)
	if propre:
		# Ligne de travers au CCRP (O), longueur par défaut et minimale de 10 mm (UG 3-2 ; réglage pour l'allonger non fait).
		var travers := vue.basis_xform(Repere.point_carte(-sin(cap_grille), cos(cap_grille))).normalized()
		var demi := _px_mm(LIGNE_TRAVERS_MM) * 0.5
		_dessus.draw_line(o - travers * demi, o + travers * demi, teinte, largeur, true)
	if not contour:
		if propre:
			for diametre: float in CERCLES_MM:
				_dessus.draw_arc(o, _px_mm(diametre) * 0.5, 0.0, TAU, 48, teinte, largeur, true)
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
	# Vitesse fond du navire propre (grille) pour les vecteurs relatifs ; inconnue : nulle.
	var propre_g := Vector2.ZERO
	if _mesure != null and is_finite(_mesure.vitesse_fond) and is_finite(_mesure.route_fond):
		propre_g = (Vector2(cos(_mesure.route_fond), sin(_mesure.route_fond)) * _mesure.vitesse_fond).rotated(-_convergence())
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
			if vecteurs_relatifs and is_finite(v.x):
				v -= propre_g                       # Relative : mouvement par rapport au navire propre (UG 3-18)
			if is_finite(v.x) and v.length() > 1e-3:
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


## ERBL (UG 10-1, 10-2, 10-7) : EBL en tirets orange depuis O ; VRM éteint : petit trait en travers de l'EBL à sa distance ;
## VRM allumé : cercle en tirets longs ; rapports de tirets propres à chaque ERBL.
func _dessiner_erbl(vue: Transform2D) -> void:
	var o := vue * Repere.point_carte(_pose_dessin.n, _pose_dessin.e)
	var orange := _c("CURSR")
	for i in 2:
		var r := _vrm[i] * MILLE * echelle_px_par_m()
		var vrai := _ebl_vrai(i)
		if _ebl_on[i] and is_finite(vrai):
			var dir := _direction_ecran(vue, vrai)
			_tirets(_dessus, o, o + dir * (_zone_carte.size.length() + o.length()), TIRETS_EBL[i][0], TIRETS_EBL[i][1], orange,
					1.5, _visible())
			if not _vrm_on[i] and r > 2.0:
				var x := o + dir * r
				var t := Vector2(-dir.y, dir.x) * 6.0
				_dessus.draw_line(x - t, x + t, orange, 2.0, true)
		if _vrm_on[i] and r > 2.0:
			_cercle_tirets(_dessus, o, r, TIRETS_VRM[i][0], TIRETS_VRM[i][1], orange, 1.5, _visible())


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
		_dessus.draw_circle(p, 3.5, orange, true, -1.0, true)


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
		cv.draw_multiline(segments, teinte, largeur, true)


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


## Upper Toolbar compacte calée à droite (UG 2-7, 2-9), sur le fond du CID : HDG/COG et STW/SOG (libellé en violet sur la
## ligne du vecteur en vigueur, valeur verte, unité, source), AIS (UG 3-26) et T Vector, S-57 - Metres et la route (« No
## Route Loaded », « Route MON: <nom> »), N UP/C UP, TM, échelle ; Alert Status Indicator et affichage de la carte,
## sourdine du buzzer et icône des dangers (UG 2-7, 3-45, 7-3, 7-7), MOB ; dans l'ordre de la figure UG 2-7. Commandes en
## boutons, textes posés sur le fond, durée du vecteur (réglée à la molette) en creux.
func _dessiner_haut() -> void:
	var h := H_HAUT * 0.5
	var largeurs := LARGEURS_HAUT
	_rect_haut = _rect_barre_haute()
	var x0 := _rect_haut.position.x
	_cv.draw_rect(_rect_haut, FOND)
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
			var lib := Rect2(r.position.x + 2.0, y + 1.0, 30.0, h - 2.0)
			ThemeEcdis.case(_cv, lib, ThemeEcdis.ENCLENCHE if actif else ThemeEcdis.ENCLENCHE_INACTIF)
			_texte_dans(lib, d[0], JAUNE if _survol == zone else BLANC, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
			_valeur_dans(Rect2(r.position.x + 33.0, y, 50.0, h), d[1].trim_suffix(" kn"), d[4], TAILLE,
					HORIZONTAL_ALIGNMENT_RIGHT)
			_texte_dans(Rect2(r.position.x + 83.0, y, 18.0, h), d[2], LIBELLE, TAILLE_PETITE)
			_texte_dans(Rect2(r.position.x + 100.0, y, 36.0, h), d[3], LIBELLE, TAILLE_PETITE)
	x += largeurs[0] + largeurs[1]
	# AIS Display (UG 3-26) : barre blanche en travers quand l'entrée AIS est coupée.
	var r_ais := Rect2(x + 1.0, 1.0, largeurs[2] - 2.0, h - 2.0)
	_bouton_dessine(r_ais, "ais", "AIS", false)
	if not ais_entree:
		_cv.draw_line(r_ais.position + Vector2(r_ais.size.x * 0.5 - 14.0, r_ais.size.y - 2.0),
				r_ais.position + Vector2(r_ais.size.x * 0.5 + 14.0, 2.0), BLANC, 2.0, true)
	# Vector Mode (UG 3-17, 3-18) : clic gauche bascule True / Relative, clic droit liste (remarque 12 d'ETDEL : le libellé
	# n'était pas un bouton).
	_bouton_dessine(Rect2(x + 1.0, h + 1.0, 58.0, h - 2.0), "mode_vecteur", "R Vector" if vecteurs_relatifs else "T Vector",
			false)
	var r_duree := Rect2(x + 61.0, h + 1.0, largeurs[2] - 63.0, h - 2.0)
	_zones["duree"] = r_duree
	ThemeEcdis.creux(_cv, r_duree)
	_texte_dans(r_duree, "%s min" % String.num(duree_vecteur, 1), JAUNE if _reglage == "duree" or _survol == "duree"
			else VERT, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	x += largeurs[2]
	_texte_dans(Rect2(x + 1.0, 0.0, largeurs[3] - 2.0, h), "S-57 - Metres", BLANC, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)
	_bouton_dessine(Rect2(x + 1.0, h + 1.0, largeurs[3] - 2.0, h - 2.0), "route", _routes.texte_bandeau(), false)
	x += largeurs[3]
	var demi: float = largeurs[4] * 0.5
	_bouton_dessine(Rect2(x + 1.0, 1.0, demi - 2.0, h - 2.0), "presentation", "N UP" if nord_en_haut else "C UP", false)
	# Motion Mode (UG 3-16, 3-35) : « TM Limits Off » en Pan, Goto, Zoom Here ou carte glissée.
	_bouton_dessine(Rect2(x + demi + 1.0, 1.0, demi - 2.0, h - 2.0), "mouvement", "TM Limits Off" if _libre else "TM",
			false)
	_bouton_dessine(Rect2(x + 1.0, h + 1.0, 18.0, h - 2.0), "moins", "◄", false)
	_bouton_dessine(Rect2(x + 21.0, h + 1.0, largeurs[4] - 42.0, h - 2.0), "echelle", "1:%s%s" % [_milliers(denominateur),
			" A" if auto else ""], false)
	_bouton_dessine(Rect2(x + largeurs[4] - 19.0, h + 1.0, 18.0, h - 2.0), "plus", "►", false)
	x += largeurs[4]
	var affichage := "Base Chart Display" if _base_tenue else ("All Chart Display" if couches == CarteS57.TOUT
			else "Standard Chart Display")
	_indicateur(Rect2(x + 1.0, 1.0, largeurs[5] - 2.0, h - 2.0))
	_texte_dans(Rect2(x + 1.0, h, largeurs[5] - 2.0, h), affichage, BLANC, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	x += largeurs[5]
	_bouton_sourdine(Rect2(x + 1.0, 1.0, 21.0, h - 2.0))
	_icone_dangers(Rect2(x + 23.0, 1.0, largeurs[6] - 24.0, h - 2.0))
	x += largeurs[6]
	_historique.bouton_mob(_cv, Rect2(x + 1.0, 1.0, size.x - x - 2.0, H_HAUT - 2.0))


## Rectangle de l'Upper Toolbar, calculé à la demande (juste avant le premier dessin et après un redimensionnement).
func _rect_barre_haute() -> Rect2:
	var total := 0.0
	for l: float in LARGEURS_HAUT:
		total += l
	var x0 := maxf(_l_panneau, size.x - total)
	return Rect2(x0, 0.0, size.x - x0, H_HAUT)


## Bouton dessiné d'une barre (zone de clic `zone`) : bouton du thème, texte blanc, jaune au survol.
func _bouton_dessine(r: Rect2, zone: String, texte: String, enclenche: bool) -> void:
	var survol := not zone.is_empty() and _survol == zone.trim_prefix("bas_")
	ThemeEcdis.bouton(_cv, r, enclenche, survol)
	if not zone.is_empty():
		_zones[zone] = r
	_texte_dans(r, texte, JAUNE if survol else (BLANC if enclenche else ThemeEcdis.TEXTE_BOUTON), TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)


## Alert Status Indicator (UG 7-3, 7-4) : alerte non acquittée la plus prioritaire sur fond clignotant (rouge, orangé),
## Alarms/Warnings Present sur fond fixe, Caution en jaune, No Alerts sur un bouton (clic : fenêtre Alerts).
func _indicateur(r: Rect2) -> void:
	var ind := _alertes.etat_indicateur()
	var p := int(ind["priorite"])
	var encre := BLANC
	var plein := false
	if p == AlertesEcdis.ALARM or p == AlertesEcdis.WARNING:
		if not bool(ind["clignote"]) or _phase_barres:
			plein = true
			ThemeEcdis.case(_cv, r, _alertes.couleur(p))
			encre = BLANC if p == AlertesEcdis.ALARM else Color.BLACK
	elif p == AlertesEcdis.CAUTION:
		encre = _alertes.couleur(p)
	if not plein:
		ThemeEcdis.bouton(_cv, r, false, _survol == "alerte")
	_zones["alerte"] = r
	_texte_dans(r, str(ind["texte"]), JAUNE if _survol == "alerte" and not plein else encre, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)


## Sourdine du buzzer (UG 7-7) : haut-parleur, barré d'un trait blanc en sourdine.
func _bouton_sourdine(r: Rect2) -> void:
	ThemeEcdis.bouton(_cv, r, false, _survol == "sourdine")
	_zones["sourdine"] = r
	var c := r.get_center()
	var t := JAUNE if _survol == "sourdine" else Color8(250, 220, 80)
	_triangle(PackedVector2Array([c + Vector2(-7, -2), c + Vector2(-4, -2), c + Vector2(0, -6),
			c + Vector2(0, 6), c + Vector2(-4, 2), c + Vector2(-7, 2)]), t)
	_cv.draw_arc(c + Vector2(1, 0), 4.0, -0.9, 0.9, 8, t, 1.2, true)
	_cv.draw_arc(c + Vector2(1, 0), 7.0, -0.9, 0.9, 8, t, 1.2, true)
	if _alertes.en_sourdine():
		_cv.draw_line(r.position + Vector2(2, r.size.y - 2), r.end - Vector2(2, r.size.y - 2), BLANC, 2.0, true)


## Icône des dangers (UG 3-45, 4-72) : fond rouge (danger non vu), jaune (prudence), sinon bouton ; clic : fenêtre Chart
## Dangers.
func _icone_dangers(r: Rect2) -> void:
	var etat := _veille.etat_icone()
	if etat.is_empty():
		ThemeEcdis.bouton(_cv, r, false, _survol == "icone_dangers")
	else:
		ThemeEcdis.case(_cv, r, Color8(220, 40, 30) if etat == "danger" else Color8(240, 230, 40))
	_zones["icone_dangers"] = r
	var c := r.get_center()
	var t := JAUNE if _survol == "icone_dangers" else (Color.BLACK if etat == "prudence" else BLANC)
	_cv.draw_polyline(PackedVector2Array([c + Vector2(0, -6), c + Vector2(7, 6), c + Vector2(-7, 6), c + Vector2(0, -6)]),
			t, 1.3, true)
	_cv.draw_line(c + Vector2(0, -2), c + Vector2(0, 2.5), t, 1.5, true)
	_cv.draw_circle(c + Vector2(0, 4.3), 0.9, t, true, -1.0, true)


## Polygone plein bordé d'un trait antialiasé (flèches, icônes, silhouettes).
func _triangle(points: PackedVector2Array, teinte: Color) -> void:
	_cv.draw_colored_polygon(points, teinte)
	var bord := points.duplicate()
	bord.append(points[0])
	_cv.draw_polyline(bord, teinte, 1.0, true)


## Lower Toolbar (UG 2-7, 2-10), sur le fond du CID : position verte, GPS et qualité ; boutons en deux rangées jusqu'à
## Show Menu (Curs et Query, date-heure dessous ; Display Base et Display Chart ; ERBL 1 et 2 et leurs valeurs, en creux :
## elles se règlent ; Centre et MAX ; Goto et STD ; CID) ; un bouton enclenché en violet.
func _dessiner_bas() -> void:
	var x0 := _l_panneau
	var y := size.y - H_BAS
	var h := H_BAS * 0.5
	_cv.draw_rect(Rect2(x0, y, size.x - x0, H_BAS), FOND)
	ThemeEcdis.filet(_cv, x0, size.x, y)
	var lat := _mesure.lat if _mesure != null else NAN
	var lon := _mesure.lon if _mesure != null else NAN
	var gps := _instrument(Protocole.INSTRUMENT_GPS)
	_valeur_dans(Rect2(x0 + MARGE, y + 1.0, 140.0, h), _latitude(lat) if is_finite(lat) else "", Protocole.INSTRUMENT_GPS,
			TAILLE)
	_valeur_dans(Rect2(x0 + MARGE, y + h - 1.0, 140.0, h), _longitude(lon) if is_finite(lon) else "",
			Protocole.INSTRUMENT_GPS, TAILLE)
	_texte_dans(Rect2(x0 + 152.0, y, 62.0, h), _nom_source(Protocole.INSTRUMENT_GPS, "GPS"), LIBELLE, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(Rect2(x0 + 152.0, y + h, 62.0, h), _qualite(gps, is_finite(lat)), LIBELLE, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)
	var bases: Array[float] = [60.0, 60.0, 100.0, 70.0, 60.0, 60.0, 50.0]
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
	_bouton_dessine(Rect2(x, y + 1.0, w[0], h - 2.0), "bas_curs", "Curs", _f_curseur.visible)
	_texte_dans(Rect2(x, y + h, w[0] + 2.0 + w[1], h), _date_heure(_instrument("heure")), LIBELLE, TAILLE_PETITE,
			HORIZONTAL_ALIGNMENT_CENTER)
	x += w[0] + 2.0
	_bouton_dessine(Rect2(x, y + 1.0, w[1], h - 2.0), "bas_query", "Query", _f_requete.visible)
	x += w[1] + 2.0
	_bouton_dessine(Rect2(x, y + 1.0, w[2], h - 2.0), "bas_base", "Display Base", _base_tenue)
	_bouton_dessine(Rect2(x, y + h + 1.0, w[2], h - 2.0), "bas_chart", "Display Chart", _carte_tenue)
	x += w[2] + 2.0
	for i in 2:
		_erbl_bas(Rect2(x, y + i * h + 1.0, w[3], h - 2.0), i)
	x += w[3] + 2.0
	_bouton_dessine(Rect2(x, y + 1.0, w[4], h - 2.0), "bas_centre", "Centre", false)
	_bouton_dessine(Rect2(x, y + h + 1.0, w[4], h - 2.0), "bas_max", "MAX", false)
	x += w[4] + 2.0
	_bouton_dessine(Rect2(x, y + 1.0, w[5], h - 2.0), "bas_goto", "Goto", _goto._f.visible)
	_bouton_dessine(Rect2(x, y + h + 1.0, w[5], h - 2.0), "bas_stnd", "STD", couches == CarteS57.STANDARD)
	x += w[5] + 2.0
	_bouton_dessine(Rect2(x, y + 1.0, w[6], H_BAS - 2.0), "bas_cid", "CID", _cid)
	# Show Menu : bouton de la rangée haute, de la largeur d'une colonne du Main Menu, sous lui (UG 2-7).
	_bouton_dessine(Rect2(size.x - LARGEUR_MENU - 2.0, y + 1.0, LARGEUR_MENU, h - 2.0), "bas_menu", "Show Menu",
			_menu.visible)


## Bouton ERBL n : ouvre la fenêtre ERBL n (UG 10-2), enclenché tant qu'elle est ouverte.
func _erbl_bas(r: Rect2, i: int) -> void:
	_bouton_dessine(r, "bas_erbl%d" % i, "ERBL %d" % (i + 1), _f_erbl[i].visible)


## Panneau CID (UG 12-6 à 12-9) : bande d'onglets et flèches ◄ ►, puis les groupes de la page, sans cadre, séparés d'un
## filet ; date et heure en bas.
func _dessiner_panneau() -> void:
	var l := _l_panneau
	_cv.draw_rect(Rect2(0.0, 0.0, l, size.y), FOND)
	_cv.draw_line(Vector2(l - 0.5, 0.0), Vector2(l - 0.5, size.y), ThemeEcdis.FILET, 1.0)
	# Bande d'onglets à l'échelle de la largeur (remarque 6), zones de clic en px de l'écran.
	var k := clampf(l / LARGEUR_REFERENCE, 1.0, K_MAX)
	_echelle(Vector2.ZERO, k)
	l /= k
	_cv.draw_rect(Rect2(0.0, 0.0, l, H_ONGLETS + 2.0), ThemeEcdis.ONGLET)
	# Onglets : largeur du texte et un jeu égal, réduit si la bande est étroite.
	var largeurs := []
	var textes := 0.0
	for page: Array in PAGES:
		largeurs.append(_police.get_string_size(page[1], HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_PETITE).x)
		textes += largeurs[-1]
	var jeu := clampf((l - 36.0 - 2.0 - textes) / PAGES.size(), 4.0, 12.0)
	var x := 2.0
	for i in PAGES.size():
		var nom := "onglet:" + str(PAGES[i][0])
		var r := Rect2(x, 2.0, largeurs[i] + jeu, H_ONGLETS)
		_zones[nom] = Rect2(r.position * k, r.size * k)
		var actif: bool = _page == PAGES[i][0]
		if actif:
			ThemeEcdis.onglet(_cv, r)
		_texte_dans(r, PAGES[i][1], JAUNE if _survol == nom else (BLANC if actif else LIBELLE), TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
		x += r.size.x
	for j in 2:
		var nom := "onglet_prec" if j == 0 else "onglet_suiv"
		var r := Rect2(l - 34.0 + j * 16.0, 2.0, 16.0, H_ONGLETS)
		_zones[nom] = Rect2(r.position * k, r.size * k)
		_texte_dans(r, "◄" if j == 0 else "►", JAUNE if _survol == nom else BLANC, TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
	_echelle(Vector2.ZERO, 1.0)
	_disposer(_groupes_page(), (H_ONGLETS + 2.0) * k + MARGE, size.y - MARGE)


## Blocs de la page en cours (CID Page Settings ; à défaut le contenu par défaut) : [hauteur, souplesse, dessin(y, h)].
func _groupes_page() -> Array:
	var groupes := []
	for id: String in pages_cid.get(_page, PAGES_DEFAUT.get(_page, [])):
		groupes.append(_groupe(id))
	return groupes


## Bloc `id` du CID (BLOCS) à la page en cours : [hauteur naturelle, souplesse (hauteur que la règle, le graphe ou la
## silhouette prend en plus quand il y a de la place), dessin(y, h)]. Libellés propres aux pages Route et Sea (« Heading »,
## « Position », System Date et System Time ; Sea : Time Zone Offset), comme leurs figures (UG 12-8, 12-9).
func _groupe(id: String) -> Array:
	var titree := _page in ["route", "sea"]
	match id:
		"hdg":
			return [H_CAP, SOUPLESSE_CAP, _bloc_cap.bind("Heading" if _page == "route" else "HDG",
					_mesure.cap_vrai if _mesure != null else NAN, _nom_source(Protocole.INSTRUMENT_GYRO, "Gyro"),
					Protocole.INSTRUMENT_GYRO)]
		"cog":
			var sog := _mesure.vitesse_fond if _mesure != null else NAN
			return [H_CAP, SOUPLESSE_CAP, _bloc_cap.bind("COG", _mesure.route_fond if _mesure != null and is_finite(sog)
					and sog >= COG_MIN else NAN, _nom_source("cog", "GPS"), "cog")]
		"stw":
			return [H_DEUX_LIGNES, 0.0, _bloc_stw]
		"sog":
			return [H_SOG, 0.0, _bloc_sog.bind("SOG")]
		"position":
			return [H_DEUX_LIGNES, 0.0, _bloc_position.bind("Position" if titree else "POS")]
		"cog_rot":
			return [H_COG_ROT, 0.0, _bloc_cog_rot.bind(true)]
		"rot":
			return [H_COG_ROT - H_LIGNE, 0.0, _bloc_cog_rot.bind(false)]
		"docking":
			return [H_SILHOUETTE, SOUPLESSE_SILHOUETTE, _bloc_docking, false]     # false : proportions gardées
		"propulsion":
			return [_hauteur_propulsion(), 0.0, _bloc_propulsion]
		"wind_relative", "wind_true":
			return [H_CADRANS, SOUPLESSE_CADRANS * 0.5, _bloc_rose.bind(id == "wind_true"), false]
		"wind":
			return [H_CADRANS, SOUPLESSE_CADRANS * 0.5, _bloc_cadrans, false]
		"set_drift":
			return [H_DEUX_LIGNES, 0.0, _bloc_set_drift]
		"depth":
			return [H_PROFONDEUR + 60.0, SOUPLESSE_GRAPHE, _bloc_profondeur]
		"pitch_roll":
			return [H_ASSIETTE, SOUPLESSE_CADRANS * 0.5, _bloc_assiette, false]
		"route":
			return [_routes.hauteur_page(), 0.0, _routes.dessiner_page]
		"leg_turn":
			return [_routes.hauteur_branche(), 0.0, _routes.dessiner_branche]
		"date_time":
			if not titree:
				return [H_DEUX_LIGNES, 0.0, _bloc_heure]
			return [H_TROIS_LIGNES if _page == "sea" else H_DEUX_LIGNES, 0.0, _bloc_heure_titree.bind(_page == "sea")]
	return [0.0, 0.0, func(y: float, _h: float) -> float: return y]


## Blocs posés de y0 à y1 (px de la toile) à l'échelle k (LARGEUR_REFERENCE, K_MIN, K_MAX) : la plus grande que permettent
## la largeur et la hauteur ; la hauteur libre qui reste va d'abord aux parties souples (règles de cap, graphe de
## profondeur, silhouette), puis en parts égales aux intervalles, chacun marqué d'un filet en son milieu ; le dernier bloc
## touche le bas. Les blocs dessinent en unités de bloc (_lp de large), _echelle les porte à l'écran.
func _disposer(groupes: Array, y0: float, y1: float) -> void:
	if groupes.is_empty():
		return
	var lp := _lp
	# Page trop chargée pour le panneau même à K_MIN : les derniers blocs sont masqués et une ligne le dit en bas (aucun
	# bloc ne sort du panneau ; la page se recompose dans CID Page Settings).
	var masques := 0
	if _hauteur_naturelle(groupes) * K_MIN > y1 - y0:
		var dispo := y1 - y0 - H_LIGNE * K_MIN      # place de la ligne qui dit les blocs masqués
		while groupes.size() > 1 and _hauteur_naturelle(groupes) * K_MIN > dispo:
			groupes = groupes.slice(0, groupes.size() - 1)
			masques += 1
	if masques > 0:
		y1 -= H_LIGNE * K_MIN
		_texte_dans(Rect2(MARGE, y1, lp - 2.0 * MARGE, H_LIGNE * K_MIN), "▼ %d more (CID Page Settings)" % masques,
				LIBELLE, TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	var n := groupes.size()
	var naturelle := _hauteur_naturelle(groupes)
	var souple := 0.0
	for g: Array in groupes:
		souple += g[1]
	var k := clampf(minf(lp / LARGEUR_REFERENCE, (y1 - y0) / maxf(naturelle, 1.0)), K_MIN, K_MAX)
	_lp = lp / k
	var libre := (y1 - y0) / k - naturelle
	var part := clampf(libre / souple, 0.0, 1.0) if souple > 0.0 else 0.0
	libre = maxf(libre - part * souple, 0.0)
	# Reste : les blocs de lignes s'étirent en hauteur (lignes espacées, textes à leur taille), jusqu'à ETIREMENT_MAX ; les
	# cadrans et silhouettes gardent leurs proportions ; le surplus seulement va aux intervalles.
	var etirables := 0.0
	for g: Array in groupes:
		if g.size() < 4 or bool(g[3]):
			etirables += g[0] + g[1] * part
	var s := clampf(1.0 + libre / maxf(etirables, 1.0), 1.0, ETIREMENT_MAX)
	var ecart := ECART_MIN + maxf(libre - (s - 1.0) * etirables, 0.0) / maxf(n - 1, 1)
	var y := y0
	for i in n:
		var g: Array = groupes[i]
		var sg := s if g.size() < 4 or bool(g[3]) else 1.0
		var hauteur: float = g[0] + g[1] * part
		_echelle(Vector2(0.0, y), k, sg)
		(g[2] as Callable).call(0.0, hauteur)
		y += hauteur * k * sg
		if i < n - 1:
			_echelle(Vector2.ZERO, 1.0)
			ThemeEcdis.filet(_cv, MARGE * k, lp - MARGE * k, y + ecart * k * 0.5)
			y += ecart * k
	_echelle(Vector2.ZERO, 1.0)
	_lp = lp


## Hauteur naturelle de blocs posés l'un sous l'autre, intervalles minimaux compris (unités des blocs).
func _hauteur_naturelle(groupes: Array) -> float:
	var h := ECART_MIN * (groupes.size() - 1)
	for g: Array in groupes:
		h += g[0]
	return h


## Toile des blocs à l'échelle `k` depuis `origine` (px), étirée de `etirement` en hauteur : le dessin suit la
## transformation ; les textes (_texte_dans) sont tracés hors transformation à la taille k × taille, nets à toute échelle.
func _echelle(origine: Vector2, k: float, etirement := 1.0) -> void:
	_origine = origine
	_k = k
	_s = etirement
	_cv.draw_set_transform(origine, 0.0, Vector2(k, k * etirement))


## Groupes enchaînés dans une fenêtre (Docking, Steering Mode & Route Info) : filet sous le groupe, y du suivant.
func _filet_sous(y: float) -> float:
	ThemeEcdis.filet(_cv, MARGE, _lp - MARGE, y + ECART_MIN * 0.5)
	return y + ECART_MIN


## Colonnes du panneau : libellé, valeur (alignée à droite), source.
func _colonnes() -> Array[float]:
	var l := _lp - 2.0 * MARGE
	return [MARGE, MARGE + l * 0.33, MARGE + l * 0.70, MARGE + l * 0.74, _lp - MARGE]


## Ligne « libellé  valeur  source » à `y` (haut de la ligne, `hauteur` px) : libellé de groupe blanc gras, de détail gris
## clair ; valeur verte posée sur le fond, alignée à droite ; source verte (rouge si l'instrument manque).
func _ligne(y: float, libelle: String, valeur: String, instrument: String, source: String,
		taille := TAILLE, groupe := true, hauteur := H_LIGNE) -> void:
	var c := _colonnes()
	if groupe:
		_titre_dans(Rect2(c[0], y, c[1] - c[0], hauteur), libelle)
	else:
		_texte_dans(Rect2(c[0], y, c[1] - c[0], hauteur), libelle, LIBELLE, TAILLE_PETITE)
	_valeur_dans(Rect2(c[1], y, c[2] - c[1], hauteur), valeur, instrument, taille, HORIZONTAL_ALIGNMENT_RIGHT)
	if not source.is_empty():
		_texte_dans(Rect2(c[3], y, c[4] - c[3], hauteur), source, VERT if not _absent(instrument) else ROUGE, TAILLE_PETITE)


## Cap (HDG, COG, Heading) : grande valeur et source, règle défilante dessous (hauteur souple).
func _bloc_cap(y: float, h: float, libelle: String, valeur: float, source: String, instrument: String) -> float:
	_ligne(y, libelle, _angle(valeur), instrument, source, TAILLE_GRANDE, true, H_LIGNE_GRANDE)
	_regle(Rect2(MARGE, y + H_LIGNE_GRANDE + 2.0, _lp - 2.0 * MARGE, h - H_LIGNE_GRANDE - 2.0), valeur)
	return y + h


## Règle de cap défilante (± 20°) : graduations fines en haut et en bas, chiffres au milieu, index vert (trait et deux
## pointes), le tout antialiasé.
func _regle(r: Rect2, valeur: float) -> void:
	var milieu := r.get_center().x
	var px := r.size.x / 40.0
	var base := valeur if is_finite(valeur) else 0.0
	var majeures := PackedVector2Array()
	var mineures := PackedVector2Array()
	var centre := rad_to_deg(base)
	for d in range(floori(centre - 20.0), ceili(centre + 20.0) + 1):
		var xx := milieu + (d - centre) * px
		if xx < r.position.x or xx > r.end.x:
			continue
		var longueur := 9.0 if d % 10 == 0 else (6.0 if d % 5 == 0 else 3.0)
		var graduations_d := majeures if d % 5 == 0 else mineures
		graduations_d.append_array([Vector2(xx, r.position.y), Vector2(xx, r.position.y + longueur)])
		graduations_d.append_array([Vector2(xx, r.end.y), Vector2(xx, r.end.y - longueur)])
		if d % 10 == 0 and xx - 12.0 >= r.position.x and xx + 12.0 <= r.end.x:
			_texte_dans(Rect2(xx - 15.0, r.get_center().y - 8.0, 30.0, 16.0), "%03d" % posmod(d, 360), BLANC,
					TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	_cv.draw_multiline(majeures, BLANC, 1.0, true)
	if not mineures.is_empty():
		_cv.draw_multiline(mineures, LIBELLE, 1.0, true)
	if is_finite(valeur):
		# Index de part et d'autre des chiffres, sans les barrer.
		var c := r.get_center().y
		_cv.draw_multiline(PackedVector2Array([Vector2(milieu, r.position.y + 5.0), Vector2(milieu, c - 8.0),
				Vector2(milieu, c + 8.0), Vector2(milieu, r.end.y - 5.0)]), VERT, 1.5, true)
		_triangle(PackedVector2Array([Vector2(milieu - 5.0, r.position.y), Vector2(milieu + 5.0, r.position.y),
				Vector2(milieu, r.position.y + 6.0)]), VERT)
		_triangle(PackedVector2Array([Vector2(milieu - 5.0, r.end.y), Vector2(milieu + 5.0, r.end.y),
				Vector2(milieu, r.end.y - 6.0)]), VERT)


## STW du loch : longitudinale (flèche avant/arrière) puis transversale (flèche bâbord/tribord) et source.
func _bloc_stw(y: float, h: float) -> float:
	var eau := _vitesse_eau()
	var longitudinale := _vitesse(absf(eau.x)) if is_finite(eau.x) else ""
	var transversale := _vitesse(absf(eau.y)) if is_finite(eau.y) else ""
	_ligne(y, "STW", longitudinale, Protocole.INSTRUMENT_LOCH, "")
	_fleche(y, eau.x, longitudinale, true)
	_ligne(y + H_LIGNE, "", transversale, Protocole.INSTRUMENT_LOCH, "Log")
	_fleche(y + H_LIGNE, eau.y, transversale, false)
	return y + h


## COG (CCRP) (sauf `cog` faux : page Route, figure UG 12-8), ROT et son échelle.
func _bloc_cog_rot(y: float, h: float, cog := true) -> float:
	var y_fin := y + h
	if cog:
		var sog := _mesure.vitesse_fond if _mesure != null else NAN
		_ligne(y, "COG (CCRP)", _angle(_mesure.route_fond if _mesure != null and is_finite(sog) and sog >= COG_MIN
				else NAN), "cog", _nom_source("cog", "GPS"), TAILLE, false)
	else:
		y -= H_LIGNE
	var rot := rad_to_deg(_mesure.r) * 60.0 if _mesure != null and is_finite(_mesure.r) else NAN
	var sens := ""
	if is_finite(rot):
		sens = "Steady" if absf(rot) < ROT_STABLE else ("Stbd" if rot > 0.0 else "Port")
	_ligne(y + H_LIGNE, "ROT", "%04.1f °/min" % absf(rot) if is_finite(rot) else "", "rot", "", TAILLE, false)  # « 00.0 », UG 12-2
	var c := _colonnes()
	_valeur_dans(Rect2(c[3], y + H_LIGNE, c[4] - c[3], H_LIGNE), sens, "rot", TAILLE_PETITE)
	# Échelle 30-0-30 : trait, graduations, chiffres, index vert.
	var r := Rect2(MARGE + 8.0, y + 2.0 * H_LIGNE + 2.0, _lp - 2.0 * MARGE - 16.0, H_COG_ROT - 2.0 * H_LIGNE - 2.0)
	var segments := PackedVector2Array([Vector2(r.position.x, r.position.y + 10.0), Vector2(r.end.x, r.position.y + 10.0)])
	for k in range(-3, 4):
		var xx := r.get_center().x + k * r.size.x / 6.0
		segments.append_array([Vector2(xx, r.position.y + 5.0), Vector2(xx, r.position.y + 10.0)])
		_texte_dans(Rect2(xx - 12.0, r.position.y + 11.0, 24.0, 14.0), str(absi(k * 10)), LIBELLE, TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
	_cv.draw_multiline(segments, BLANC, 1.0, true)
	if is_finite(rot):
		var xr := r.get_center().x + clampf(rot, -30.0, 30.0) / 30.0 * r.size.x * 0.5
		_triangle(PackedVector2Array([Vector2(xr - 5.0, r.position.y), Vector2(xr + 5.0, r.position.y),
				Vector2(xr, r.position.y + 8.0)]), VERT)
	return y_fin


## Docking (demande d'ETDEL, 15/11/2026, page et fenêtre ; vitesses de la figure UG 12-2) : silhouette du navire vue de
## dessus (étrave en pointe en haut, arrière carré), trois cases dans la coque : vitesse transversale à l'avant (Bow P/S),
## longitudinale au CCRP (CCRP F/A), transversale à l'arrière (Stern P/S) ; valeurs signées comme la figure (< 0 : vers
## bâbord ou l'arrière), grandes, « kn » petit ; flèche de sens ◄ ► à côté des transversales, ▲ ▼ au-dessus de la
## longitudinale, absente à vitesse affichée nulle. Rien d'autre (remarques 7 et 8 d'ETDEL, 15/11/2026 : ni libellés Bow
## P/S, CCRP F/A, Stern P/S, ni SOG Source), page et fenêtre.
## Mesures du loch Doppler (vitesses fond de ses deux transducteurs ; longitudinale : u_fond) : reseau/client_pytheas.gd.
func _bloc_docking(y: float, h: float) -> float:
	var loch := Protocole.INSTRUMENT_LOCH
	var largeur := clampf(_lp * 0.5, 120.0, 190.0)
	var cx := _lp * 0.5
	var haut := y + 4.0
	var hauteur := h - 8.0
	var epaule := minf(hauteur * 0.28, largeur * 0.9)              # longueur de l'avant effilé
	var coque := PackedVector2Array()
	for i in 13:
		var s := i / 12.0
		coque.append(Vector2(cx + largeur * 0.5 * (1.0 - (1.0 - s) * (1.0 - s)), haut + s * epaule))
	coque.append(Vector2(cx + largeur * 0.5, haut + hauteur))
	coque.append(Vector2(cx - largeur * 0.5, haut + hauteur))
	for i in range(12, 0, -1):                                     # l'étrave (s = 0) n'est pas répétée
		var s := i / 12.0
		coque.append(Vector2(cx - largeur * 0.5 * (1.0 - (1.0 - s) * (1.0 - s)), haut + s * epaule))
	_cv.draw_colored_polygon(coque, ThemeEcdis.ONGLET_ACTIF)
	coque.append(coque[0])
	_cv.draw_polyline(coque, BLANC, 1.2, true)
	var cases := [["Bow P/S", _mesure.v_avant if _mesure != null else NAN, false, haut + epaule],
			["CCRP F/A", _mesure.u if _mesure != null else NAN, true, haut + epaule + (hauteur - epaule) * 0.5],
			["Stern P/S", _mesure.v_arriere if _mesure != null else NAN, false, haut + hauteur - 26.0]]
	if is_finite(_essai_vitesses.x):
		for k in 3:
			cases[k][1] = _essai_vitesses[k]                       # captures du dessin des flèches
	for c: Array in cases:
		var v: float = c[1]
		var r := Rect2(cx - largeur * 0.36, float(c[3]) - 17.0, largeur * 0.72, 34.0)
		ThemeEcdis.creux(_cv, r)
		var texte := "%.1f" % (snappedf(v / NOEUD, 0.1) + 0.0) if is_finite(v) else ""
		if texte.is_empty():
			_valeur_dans(r, "", loch, TAILLE_DOCKING)
		else:
			var l_v := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_DOCKING).x
			var l_u := _police.get_string_size(" kn", HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_PETITE).x
			var x0 := r.get_center().x - (l_v + l_u) * 0.5
			_texte_dans(Rect2(x0 - 2.0, r.position.y, l_v + 12.0, r.size.y), texte, VERT, TAILLE_DOCKING)   # jeu : arrondi
			_texte_dans(Rect2(x0 + l_v - 2.0, r.position.y + 3.0, l_u + 4.0, r.size.y), " kn", VERT, TAILLE_PETITE)
		if not is_finite(v) or absf(snappedf(v / NOEUD, 0.1)) < 0.05:
			continue                                               # vitesse affichée nulle : pas de sens
		if bool(c[2]):
			var s := -1.0 if v > 0.0 else 1.0                      # > 0 : vers l'avant, pointe en haut
			var py := r.position.y - 9.0
			_triangle(PackedVector2Array([Vector2(cx - 8.0, py - s * 5.0), Vector2(cx + 8.0, py - s * 5.0),
					Vector2(cx, py + s * 5.0)]), BLANC)
		else:
			var s := 1.0 if v > 0.0 else -1.0                      # > 0 : vers tribord, pointe à droite
			var px := cx + s * (largeur * 0.36 + 9.0)
			var m := r.get_center().y
			_triangle(PackedVector2Array([Vector2(px - s * 5.0, m - 8.0), Vector2(px - s * 5.0, m + 8.0),
					Vector2(px + s * 5.0, m)]), BLANC)
	return y + h


## Propulsion (remarque 8 d'ETDEL, page Docking) : par ligne d'arbre (colonne Port, Stbd ; une seule sans nom) pas (pas
## variable), régime et puissance comme le conning les lit ; angle de chaque safran ; chaque propulseur latéral en barre
## P/S et %. Safrans : mesure RSA (_barres_rsa, comme le HUD Rudder) ; le reste sur l'état publié du navire (flux
## instruments : regimes, pas, puissances, propulseurs[].reel), faute de phrases RPM et TRD du serveur ; tirets sans
## valeur.
func _lignes_propulsion() -> Array:
	var d := _description
	var lignes := []
	var n := maxi(d.helices.size() if d != null else 1, 1)
	if _mesure != null and not _mesure.pas.is_empty():
		lignes.append(["Pitch", "pas"])
	lignes.append(["RPM", "regimes"])
	if _mesure != null and not _mesure.puissances.is_empty():
		lignes.append(["Power", "puissances"])
	lignes.append(["Rudder", "barres"])
	for avant: bool in [true, false]:
		var ps := _propulseurs(avant)
		for i in ps.size():
			lignes.append([("Bow Thr" if avant else "Stern Thr") + (" %d" % (i + 1) if ps.size() > 1 else ""), ps[i].nom])
	return [n, lignes]


func _hauteur_propulsion() -> float:
	return H_LIGNE * (1 + (_lignes_propulsion()[1] as Array).size())


func _bloc_propulsion(y: float, h: float) -> float:
	var d := _description
	var lp := _lignes_propulsion()
	var n: int = lp[0]
	var x0 := MARGE + 70.0
	var l := (_lp - MARGE - x0) / n
	_titre_dans(Rect2(MARGE, y, 120.0, H_LIGNE), "Propulsion")
	var noms := {"babord": "Port", "tribord": "Stbd"}
	for i in n:
		var nom: String = d.helices[i].nom if d != null and i < d.helices.size() else ""
		_texte_dans(Rect2(x0 + i * l, y, l, H_LIGNE), noms.get(nom, nom.capitalize()), LIBELLE, TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_RIGHT)
	var yy := y + H_LIGNE
	for ligne: Array in lp[1]:
		_texte_dans(Rect2(MARGE, yy, x0 - MARGE, H_LIGNE), ligne[0], LIBELLE, TAILLE_PETITE)
		var cle: String = ligne[1]
		if cle == "barres":
			var barres: Array = _barres_rsa()[0]               # mesure RSA, comme le HUD Rudder (règle 4)
			var nb := barres.size()
			for i in nb:
				var b: float = barres[i]
				var deg := rad_to_deg(b)
				_valeur_dans(Rect2(x0 + i * (_lp - MARGE - x0) / nb, yy, (_lp - MARGE - x0) / nb, H_LIGNE), "%.1f° %s" % [
						absf(deg), "S" if deg > 0.05 else ("P" if deg < -0.05 else "")] if is_finite(b) else "", "", TAILLE,
						HORIZONTAL_ALIGNMENT_RIGHT)
		elif cle in ["pas", "regimes", "puissances"]:
			var valeurs: PackedFloat64Array = _mesure.get(cle) if _mesure != null else PackedFloat64Array()
			for i in n:
				var v := valeurs[i] if i < valeurs.size() else NAN
				var texte := ""
				if is_finite(v):
					texte = {"pas": "%+.0f %%" % (v * 100.0), "regimes": "%.0f" % (v * 60.0),
							"puissances": "%.0f kW" % v}[cle]
				_valeur_dans(Rect2(x0 + i * l, yy, l, H_LIGNE), texte, "", TAILLE, HORIZONTAL_ALIGNMENT_RIGHT)
		else:
			# Propulseur latéral : jauge de 100 % P à 100 % S remplie depuis le milieu, valeur et sens (comme le HUD).
			var publie: Protocole.EtatPropulseur = _mesure.propulseur(cle) if _mesure != null else null
			var f := publie.reel if publie != null else NAN
			var j := Rect2(x0 + 4.0, yy + H_LIGNE * 0.5 - 4.0, (_lp - MARGE - x0) * 0.55, 8.0)
			_cv.draw_rect(j, LIBELLE, false, 1.0)
			_cv.draw_line(Vector2(j.get_center().x, j.position.y - 2.0), Vector2(j.get_center().x, j.end.y + 2.0), LIBELLE)
			if is_finite(f):
				var lj := clampf(f, -1.0, 1.0) * j.size.x * 0.5
				_cv.draw_rect(Rect2(j.get_center().x + minf(lj, 0.0), j.position.y + 1.0, absf(lj), j.size.y - 2.0), VERT)
			var pc := roundi(f * 100.0) if is_finite(f) else 0
			_valeur_dans(Rect2(j.end.x, yy, _lp - MARGE - j.end.x, H_LIGNE), "%d %% %s" % [absi(pc), "S" if pc > 0 else
					("P" if pc < 0 else "")] if is_finite(f) else "", "", TAILLE, HORIZONTAL_ALIGNMENT_RIGHT)
		yy += H_LIGNE
	return y + h


## SOG (page Default, UG 2-7 et 12-7) : transversales avant, au milieu (CCRP), longitudinale, arrière, valeurs signées
## (< 0 : vers bâbord ou l'arrière) et flèche de sens devant la valeur ; source sur la ligne du titre, comme les autres
## groupes (remarque 6 d'ETDEL : plus de libellé « Source » à part). Mesures du loch Doppler (vitesses fond de ses deux
## transducteurs ; CCRP : leur moyenne) : reseau/client_pytheas.gd.
func _bloc_sog(y: float, h: float, titre: String) -> float:
	var loch := Protocole.INSTRUMENT_LOCH
	var c := _colonnes()
	_titre_dans(Rect2(c[0], y, c[1] - c[0], H_LIGNE), titre)
	_texte_dans(Rect2(c[3], y, c[4] - c[3], H_LIGNE), "Log", VERT if not _absent(loch) else ROUGE, TAILLE_PETITE)
	var lignes := [["Bow P/S", _mesure.v_avant if _mesure != null else NAN, false],
			["CCRP P/S", _mesure.v if _mesure != null else NAN, false],
			["CCRP F/A", _mesure.u if _mesure != null else NAN, true],
			["Stern P/S", _mesure.v_arriere if _mesure != null else NAN, false]]
	for k in lignes.size():
		var l: Array = lignes[k]
		var yy := y + (k + 1) * H_LIGNE
		var v: float = l[1]
		var texte := "%.1f kn" % (snappedf(v / NOEUD, 0.1) + 0.0) if is_finite(v) else ""
		_ligne(yy, l[0], texte, loch, "", TAILLE, false)
		_fleche(yy, v, texte, bool(l[2]))
	return y + h


## Sens d'une vitesse (`texte` : sa valeur, alignée à droite) : ◄ ► (transversale) ou ▲ ▼ (longitudinale, `fa`) juste
## devant la valeur, centré sur sa ligne (remarque 6 d'ETDEL : flèches alignées sur leurs valeurs).
func _fleche(y: float, v: float, texte: String, fa: bool) -> void:
	if not is_finite(v) or absf(snappedf(v / NOEUD, 0.1)) < 0.05:
		return                                        # vitesse affichée nulle : pas de sens
	var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE).x
	var m := y + H_LIGNE * 0.5
	var x := _colonnes()[2] - 2.0 - largeur - 10.0     # milieu de la flèche, 5 px devant le texte
	if fa:
		var s := -1.0 if v > 0.0 else 1.0                # > 0 : vers l'avant, pointe en haut
		_triangle(PackedVector2Array([Vector2(x - 5.0, m - s * 4.0), Vector2(x + 5.0, m - s * 4.0),
				Vector2(x, m + s * 4.0)]), BLANC)
	else:
		var s := 1.0 if v > 0.0 else -1.0                # > 0 : vers tribord, pointe à droite
		_triangle(PackedVector2Array([Vector2(x - s * 4.0, m - 5.0), Vector2(x - s * 4.0, m + 5.0),
				Vector2(x + s * 4.0, m)]), BLANC)


## Pages Environment et Sea (figure UG 12-9) : cadrans du vent relatif (avant en haut) et vrai (Nord en haut, navire au
## cap gyro), valeurs juste dessous.
func _bloc_cadrans(y: float, h: float) -> float:
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var anemo := Protocole.INSTRUMENT_ANEMOMETRE
	var demi := (_lp - 2.0 * MARGE) * 0.5
	var r := minf(demi * 0.5 - 4.0, (h - 20.0 - H_LIGNE - 6.0) * 0.5)
	var y_valeurs := y + 20.0 + 2.0 * r + 6.0
	var cap := _mesure.cap_vrai if _cap_valide() else NAN
	for k in 2:
		var x := MARGE + k * demi
		_texte_dans(Rect2(x, y, demi, 16.0), "Relative Wind" if k == 0 else "True Wind", LIBELLE, TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
		var angle := float(a.get("apparent_angle" if k == 0 else "vrai_direction", NAN))
		HudEcdis.cadran_vent(_cv, Vector2(x + demi * 0.5, y + 20.0 + r), r, 0.0 if k == 0 else cap, angle,
				Color8(60, 90, 190), BLANC, VERT)
		var vitesse := float(a.get("apparent_vitesse" if k == 0 else "vrai_vitesse", NAN))
		_valeur_dans(Rect2(x, y_valeurs, demi * 0.5 - 2.0, H_LIGNE), _angle(angle), anemo, TAILLE,
				HORIZONTAL_ALIGNMENT_CENTER)
		_valeur_dans(Rect2(x + demi * 0.5, y_valeurs, demi * 0.5 - 2.0, H_LIGNE), _vitesse(vitesse), anemo, TAILLE,
				HORIZONTAL_ALIGNMENT_CENTER)
	return y + h


## Page Environment : une rangée par vent (relatif, avant en haut ; vrai, Nord en haut et navire au cap gyro), grand
## cadran à gauche (rayon selon la hauteur), à droite le titre, l'angle et la vitesse en grand, la source (« Wind »).
func _bloc_rose(y: float, h: float, vrai: bool) -> float:
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var anemo := Protocole.INSTRUMENT_ANEMOMETRE
	var r := minf((h - 8.0) * 0.5, (_lp - 2.0 * MARGE) * 0.26)
	var c := Vector2(MARGE + r + 2.0, y + h * 0.5)
	var angle := float(a.get("vrai_direction" if vrai else "apparent_angle", NAN))
	HudEcdis.cadran_vent(_cv, c, r, (_mesure.cap_vrai if _cap_valide() else NAN) if vrai else 0.0, angle,
			Color8(60, 90, 190), BLANC, VERT)
	var x := c.x + r + 10.0
	var l := _lp - MARGE - x
	var yy := y + h * 0.5 - 2.0 * H_LIGNE
	_titre_dans(Rect2(x, yy, l, H_LIGNE), "True Wind" if vrai else "Relative Wind")
	_valeur_dans(Rect2(x, yy + H_LIGNE, l, H_LIGNE_GRANDE), _angle(angle), anemo, TAILLE_GRANDE)
	_valeur_dans(Rect2(x, yy + H_LIGNE + H_LIGNE_GRANDE, l, H_LIGNE_GRANDE),
			_vitesse(float(a.get("vrai_vitesse" if vrai else "apparent_vitesse", NAN))), anemo, TAILLE_GRANDE)
	_texte_dans(Rect2(x, yy + H_LIGNE + 2.0 * H_LIGNE_GRANDE, l, H_LIGNE), "Wind", VERT if not _absent(anemo) else ROUGE,
			TAILLE_PETITE)
	return y + h


## Set and Drift (pages Environment et Sea) : courant déduit des mesures (poste/ecdis/calculs_ecdis.gd) ; tirets
## rouges si un capteur manque, orange sans mesure.
func _bloc_set_drift(y: float, h: float) -> float:
	var sd := Vector2(NAN, NAN)
	var eau := _vitesse_eau()
	if _mesure != null:
		sd = CalculsEcdis.set_derive(_mesure.vitesse_fond, _mesure.route_fond, eau.x, eau.y, _mesure.cap_vrai)
	var manque := ""
	for instrument: String in ["sog", "cog", Protocole.INSTRUMENT_LOCH, Protocole.INSTRUMENT_GYRO]:
		if _absent(instrument):
			manque = instrument
	var source := manque if not manque.is_empty() else "sog"
	_ligne(y, "Set", _angle(sd.x), source, "", TAILLE, false)
	_ligne(y + H_LIGNE, "Drift", _vitesse(sd.y), source, "", TAILLE, false)
	return y + h


## Profondeur sous le transducteur et son historique (graphe de hauteur souple).
func _bloc_profondeur(y: float, h: float) -> float:
	var d := _mesure.sondes[0] if _mesure != null and _mesure.sondes.size() > 0 else NAN
	_ligne(y, "Depth", "%.1f m" % d if is_finite(d) else "", Protocole.INSTRUMENT_SONDEUR, "ECHO")
	var g := Rect2(MARGE, y + H_LIGNE + 4.0, _lp - 2.0 * MARGE - 36.0, h - H_PROFONDEUR)
	_cv.draw_rect(g, GRAPHE)
	var grille := PackedVector2Array()
	for m in range(0, int(PROFONDEUR_GRAPHE) + 1, 5):
		var yy := g.position.y + m / PROFONDEUR_GRAPHE * g.size.y
		grille.append_array([Vector2(g.position.x, yy), Vector2(g.end.x, yy)])
		if m % 10 == 0:
			_texte_dans(Rect2(g.end.x + 3.0, yy - 7.0, 36.0, 14.0), "%d m" % m, LIBELLE, TAILLE_PETITE)
	_cv.draw_multiline(grille, Color(FILET_CLAIR, 0.5), 1.0)
	var securite := carte.isobathe_securite()
	if not is_finite(securite):
		securite = profondeurs["securite"]
	if securite <= PROFONDEUR_GRAPHE:
		var ys := g.position.y + securite / PROFONDEUR_GRAPHE * g.size.y
		_cv.draw_line(Vector2(g.position.x, ys), Vector2(g.end.x, ys), BLANC, 1.0)
		_texte_dans(Rect2(g.position.x, ys - 16.0, g.size.x, 14.0), "Safety Contour", BLANC, TAILLE_PETITE,
				HORIZONTAL_ALIGNMENT_CENTER)
	# Calé sur l'heure de l'état reçu (même sans GPS), tracé borné au cadre.
	if is_finite(_heure_etat) and _profondeurs_hist.size() >= 2:
		var points := PackedVector2Array()
		for p in _profondeurs_hist:
			var xx := g.end.x - (_heure_etat - p.x) / HISTORIQUE_PROFONDEUR * g.size.x
			if xx >= g.position.x and xx <= g.end.x:
				points.append(Vector2(xx, g.position.y + clampf(p.y, 0.0, PROFONDEUR_GRAPHE) / PROFONDEUR_GRAPHE * g.size.y))
		if points.size() >= 2:
			_cv.draw_polyline(points, VERT, 1.5, true)
	for k in 3:
		_texte_dans(Rect2(g.position.x + k * g.size.x * 0.5 - 12.0, g.end.y + 1.0, 24.0, 14.0), str(10 - 5 * k), LIBELLE,
				TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	_texte_dans(Rect2(g.position.x, g.end.y + 14.0, g.size.x, 14.0), "History Time in Minutes", LIBELLE,
			TAILLE_PETITE, HORIZONTAL_ALIGNMENT_CENTER)
	return y + h


## Pitch et Roll (page Sea, UG 12-9 et sa figure) : valeur du clinomètre, mention du sens, silhouette inclinée de l'angle
## mesuré (Pitch : profil, l'avant à droite, positif l'avant plongeant ; Roll : coupe vue de l'arrière, positif tribord
## levé) sur un horizon fixe qui la traverse ; sans mesure, silhouette droite.
func _bloc_assiette(y: float, h: float) -> float:
	var cl := _instrument(Protocole.INSTRUMENT_CLINOMETRE)
	var tangage := -float(cl.get("assiette", NAN))   # assiette > 0 : l'avant se lève
	var roulis := -float(cl.get("gite", NAN))        # gîte > 0 : sur tribord
	if is_finite(_essai_clino.x):
		tangage = deg_to_rad(_essai_clino.x)         # --ecdis-essai clino=<pitch>:<roll> (captures du dessin)
		roulis = deg_to_rad(_essai_clino.y)
	var clino := Protocole.INSTRUMENT_CLINOMETRE
	var demi := (_lp - 2.0 * MARGE) * 0.5
	var haut := y + H_LIGNE + 16.0                   # sous la mention
	for k in 2:
		var x := MARGE + k * demi
		var valeur := tangage if k == 0 else roulis
		_titre_dans(Rect2(x, y, 40.0, H_LIGNE), "Pitch" if k == 0 else "Roll")
		_valeur_dans(Rect2(x + 40.0, y, demi - 46.0, H_LIGNE), "%.1f°" % (snappedf(rad_to_deg(valeur), 0.1) + 0.0)
				if is_finite(valeur) else "", clino, TAILLE, HORIZONTAL_ALIGNMENT_RIGHT)
		# Mention longue de la photo : un point plus petit pour tenir dans la demi-largeur du panneau.
		_texte_dans(Rect2(x, y + H_LIGNE, demi, 14.0), "Positive is Bow Down" if k == 0 else "Positive is Starboard Up",
				LIBELLE, TAILLE_PETITE - 1, HORIZONTAL_ALIGNMENT_CENTER)
		var reste := y + h - haut
		var echelle := minf(demi * 0.84 / 100.0, reste / 36.0) if k == 0 else minf(demi * 0.8 / 140.0, reste / 56.0)
		var centre := Vector2(x + demi * 0.5, haut + reste * (0.45 if k == 0 else 0.4))
		var angle := valeur if is_finite(valeur) else 0.0
		var xf := Transform2D(angle if k == 0 else -angle, Vector2(echelle, echelle), 0.0, centre)
		for forme: Array in (SILHOUETTE_PITCH if k == 0 else SILHOUETTE_ROLL):
			var contour := xf * PackedVector2Array(forme)
			_cv.draw_colored_polygon(contour, COQUE)
			contour.append(contour[0])
			_cv.draw_polyline(contour, BLANC, 1.0, true)
		if k == 1:
			for aileron: Array in AILERONS_ROLL:
				_cv.draw_polyline(xf * PackedVector2Array(aileron), COQUE, 1.5, true)
		_cv.draw_line(centre - Vector2(demi * 0.46, 0.0), centre + Vector2(demi * 0.46, 0.0), HORIZON, 1.0, true)
	return y + h


## Position (« POS » : Default, Docking, Environment ; « Position » : Route et Sea, comme leurs figures).
func _bloc_position(y: float, h: float, libelle := "POS") -> float:
	var lat := _mesure.lat if _mesure != null else NAN
	var lon := _mesure.lon if _mesure != null else NAN
	var gps := Protocole.INSTRUMENT_GPS
	_ligne(y, libelle, _latitude(lat) if is_finite(lat) else "", gps, _nom_source(gps, "GPS"))
	_ligne(y + H_LIGNE, "", _longitude(lon) if is_finite(lon) else "", gps, _qualite(_instrument(gps), is_finite(lat)))
	return y + h


## Date et heure UTC du GPS et décalage du fuseau, en bas du panneau.
func _bloc_heure(y: float, h: float) -> float:
	var gps := _instrument("heure")
	var utc := float(gps.get("utc", NAN))
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc))) if is_finite(utc) else {}
	var c := _colonnes()
	_texte_dans(Rect2(c[0], y, c[2] - c[0], H_LIGNE), "%02d %s %04d" % [t["day"], MOIS[int(t["month"]) - 1], t["year"]]
			if is_finite(utc) else "- - -", BLANC if is_finite(utc) else ROUGE, TAILLE, HORIZONTAL_ALIGNMENT_RIGHT)
	_texte_dans(Rect2(c[0], y + H_LIGNE, c[2] - c[0], H_LIGNE), "%02d:%02d:%02d UTC" % [t["hour"], t["minute"],
			t["second"]] if is_finite(utc) else "- - -", BLANC if is_finite(utc) else ROUGE, TAILLE,
			HORIZONTAL_ALIGNMENT_RIGHT)
	_texte_dans(Rect2(c[3], y + H_LIGNE, c[4] - c[3], H_LIGNE), "+0", LIBELLE, TAILLE_PETITE)
	return y + h


## Date et heure titrées (figures UG 12-8 et 12-9) : System Date, System Time UTC ; Time Zone Offset (`decalage`, page Sea).
func _bloc_heure_titree(y: float, h: float, decalage: bool) -> float:
	var utc := float(_instrument("heure").get("utc", NAN))
	var t := Time.get_datetime_dict_from_unix_time(int(floorf(utc))) if is_finite(utc) else {}
	var c := _colonnes()
	var lignes := [["System Date", "%02d %s %04d" % [t["day"], MOIS[int(t["month"]) - 1], t["year"]] if not t.is_empty()
			else ""], ["System Time", "%02d:%02d:%02d UTC" % [t["hour"], t["minute"], t["second"]] if not t.is_empty() else ""]]
	if decalage:
		lignes.append(["Time Zone Offset", "+0:0"])
	for k in lignes.size():
		var yy := y + k * H_LIGNE
		_texte_dans(Rect2(c[0], yy, c[1] - c[0] + 30.0, H_LIGNE), lignes[k][0], LIBELLE, TAILLE_PETITE)
		var texte: String = lignes[k][1]
		_texte_dans(Rect2(c[1] + 20.0, yy, c[4] - c[1] - 20.0, H_LIGNE), texte if not texte.is_empty() else "- - -",
				BLANC if not texte.is_empty() else ROUGE, TAILLE, HORIZONTAL_ALIGNMENT_CENTER)
	return y + h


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


## Valeur d'un instrument : verte ; vide : petits tirets rouges sans l'instrument en service (UG 12-6), orange sans
## mesure.
func _valeur_dans(r: Rect2, texte: String, instrument: String, taille: int,
		alignement := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	if texte.is_empty():
		_texte_dans(r, "- - -", ROUGE if _absent(instrument) else ThemeEcdis.ORANGE_TEXTE, taille, HORIZONTAL_ALIGNMENT_CENTER)
	elif instrument == Protocole.INSTRUMENT_GPS and _capteurs.en_dr:
		# Position estimée : dégradée en jaune, invalide en orangé (UG 3-8, 3-9).
		_texte_dans(r, texte, ThemeEcdis.ORANGE_TEXTE if _capteurs.position_invalide else JAUNE, taille, alignement)
	else:
		_texte_dans(r, texte, VERT, taille, alignement)


func _texte_dans(r: Rect2, texte: String, teinte: Color, taille: int, alignement := HORIZONTAL_ALIGNMENT_LEFT,
		police: Font = null) -> void:
	if texte.is_empty():
		return
	var p := police if police != null else _police
	if _k != 1.0 or _s != 1.0:
		# Blocs à l'échelle : texte tracé hors transformation, à la taille k × taille (net), centré dans son rectangle.
		_cv.draw_set_transform(Vector2.ZERO)
		var t := maxi(roundi(taille * _k), 1)
		var e := Vector2(_k, _k * _s)
		var rr := Rect2(_origine + r.position * e, r.size * e)
		var yk := roundf(rr.position.y + (rr.size.y + p.get_ascent(t) - p.get_descent(t)) * 0.5)
		# Placé à la main, sans largeur imposée quand il tient (à l'arrondi de la taille près : jamais le dernier caractère
		# coupé).
		var w := p.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, t).x
		var place := maxf(rr.size.x - 4.0 * _k, 1.0)
		var xk := rr.position.x + 2.0 * _k
		if w > place + 2.0 * _k + 2.0:             # jeu : arrondi de la taille et crénage à l'échelle k
			# Trop long pour son rectangle (nom de route, de point) : coupé à sa place, comme à l'échelle 1.
			_cv.draw_string(p, Vector2(roundf(xk), yk), texte, HORIZONTAL_ALIGNMENT_LEFT, place, t, teinte)
			_cv.draw_set_transform(_origine, 0.0, e)
			return
		if alignement == HORIZONTAL_ALIGNMENT_RIGHT:
			xk = rr.end.x - 2.0 * _k - w
		elif alignement == HORIZONTAL_ALIGNMENT_CENTER:
			xk = rr.position.x + (rr.size.x - w) * 0.5
		_cv.draw_string(p, Vector2(roundf(xk), yk), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, t, teinte)
		_cv.draw_set_transform(_origine, 0.0, e)
		return
	var y := roundf(r.position.y + (r.size.y + p.get_ascent(taille) - p.get_descent(taille)) * 0.5)
	_cv.draw_string(p, Vector2(r.position.x + 2.0, y), texte, alignement, maxf(r.size.x - 4.0, 1.0), taille, teinte)


## Libellé de groupe du CID : blanc gras.
func _titre_dans(r: Rect2, texte: String) -> void:
	_texte_dans(r, texte, BLANC, TAILLE, HORIZONTAL_ALIGNMENT_LEFT, _police_grasse)


func _textes_curseur() -> PackedStringArray:
	var vide := PackedStringArray(["--°--.---'-", "---°--.---'-", "--.-- NM", "---.-°", "(---.-°)", "TTG --:--:--"])
	if not _sur_carte(_souris) or _zone == null or not _survol.is_empty():
		return vide
	var point := Repere.plan_depuis_carte(vue_ecran().affine_inverse() * (_souris - _zone_carte.position))
	var wgs := _zone.wgs84_depuis_plan(point.x, point.y)
	var lignes := vide.duplicate()
	lignes[0] = _latitude(wgs[0])
	lignes[1] = _longitude(wgs[1])
	if _pose != null:
		var rd := _relevement(Vector2(_pose.n, _pose.e), point)
		var releve := rd.x
		var milles := rd.y / MILLE
		lignes[2] = "%s NM" % String.num(milles, 2 if milles < 10.0 else 1)
		lignes[3] = "%05.1f°" % rad_to_deg(releve)
		lignes[4] = "(%05.1f°)" % fposmod(rad_to_deg(releve) + 180.0, 360.0)
		var sog := _mesure.vitesse_fond if _mesure != null else NAN
		if is_finite(sog) and sog > 0.1 * NOEUD:
			var s := roundi(rd.y / sog)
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
	var minutes := roundf(absf(valeur) * 60000.0) / 1000.0    # arrondi au millième d'abord : jamais « 60.000' »
	return "%02d°%06.3f'%s" % [floori(minutes / 60.0 + 1e-9), absf(minutes - floorf(minutes / 60.0 + 1e-9) * 60.0),
			"N" if valeur >= 0.0 else "S"]


static func _longitude(valeur: float) -> String:
	if not is_finite(valeur):
		return "---°--.---'-"
	var minutes := roundf(absf(valeur) * 60000.0) / 1000.0    # arrondi au millième d'abord : jamais « 60.000' »
	return "%03d°%06.3f'%s" % [floori(minutes / 60.0 + 1e-9), absf(minutes - floorf(minutes / 60.0 + 1e-9) * 60.0),
			"E" if valeur >= 0.0 else "W"]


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

## Main Menu (UG 2-7, 2-11) collé en bas à droite, au-dessus de la Lower Toolbar et de Show Menu : sous-menu choisi en
## haut (titre blanc, entrées en boutons pleine largeur), puis « Main Menu » en titre, puis les rubriques en grille de deux
## colonnes (boutons du thème, rubrique choisie enclenchée). Une rubrique se choisit au clic (pas au survol : le curseur
## passe d'une rubrique à l'autre sans rien changer) ; une entrée ouvre sa fenêtre, qui y reste enclenchée tant qu'elle
## est ouverte, et la referme au second clic (UG 2-11).
func _construire_menu() -> void:
	_menu = PanelContainer.new()
	_menu.name = "Menu"
	_menu.theme = _theme
	_menu.visible = false
	_menu.theme_type_variation = &"PanneauMenu"
	add_child(_menu)
	var colonne := VBoxContainer.new()
	colonne.custom_minimum_size = Vector2(LARGEUR_MAIN_MENU - 8.0, 0.0)
	_menu.add_child(colonne)
	_titre_sous_menu = _titre_menu("")
	colonne.add_child(_titre_sous_menu)
	_liste_sous_menu = VBoxContainer.new()
	colonne.add_child(_liste_sous_menu)
	colonne.add_child(_titre_menu("Main Menu"))
	var grille := GridContainer.new()
	grille.columns = 2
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


## Titre du menu : blanc gras centré.
func _titre_menu(texte: String) -> Label:
	var titre := Label.new()
	titre.text = texte
	titre.theme_type_variation = &"Titre"
	titre.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	titre.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	titre.custom_minimum_size = Vector2(0.0, H_CASE_MENU)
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
	for module: Variant in [_capteurs, _lignes, _historique, _recherche]:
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
		bouton.custom_minimum_size = Vector2(0.0, H_CASE_MENU)
	return bouton


## Fenêtre flottante (UG 2-11) : barre de titre grise au titre blanc, ^ (replier) et X (fermer), déplacée en tirant sa
## barre ; corps sombre (boîtes du thème). Rend [cadre, titre, corps].
func _creer_fenetre(nom: String, position_depart: Vector2) -> Array:
	var cadre := PanelContainer.new()
	cadre.name = nom
	cadre.theme = _theme
	cadre.visible = false
	add_child(cadre)
	cadre.position = position_depart
	_fenetres.append(cadre)
	cadre.visibility_changed.connect(func() -> void:
		if cadre.visible:
			_monter.call_deferred(cadre))          # fenêtre ouverte : au-dessus des autres
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 0)    # barre de titre collée au corps
	cadre.add_child(colonne)
	var tete := PanelContainer.new()
	tete.theme_type_variation = &"TitreFenetre"
	tete.mouse_default_cursor_shape = Control.CURSOR_MOVE
	colonne.add_child(tete)
	var ligne := HBoxContainer.new()
	tete.add_child(ligne)
	var titre := Label.new()
	titre.text = nom
	titre.theme_type_variation = &"Titre"
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var corps := VBoxContainer.new()
	var marge := MarginContainer.new()
	marge.add_child(corps)
	var replier := _bouton_menu("^")
	replier.theme_type_variation = &"BoutonTitre"
	replier.custom_minimum_size = Vector2(22.0, 0.0)
	replier.pressed.connect(func() -> void:
		marge.visible = not marge.visible
		cadre.reset_size())
	ligne.add_child(replier)
	var fermer := _bouton_menu("X")
	fermer.theme_type_variation = &"BoutonTitre"
	fermer.custom_minimum_size = Vector2(22.0, 0.0)
	fermer.pressed.connect(func() -> void:
		cadre.visible = false
		_fenetre_fermee(cadre))
	ligne.add_child(fermer)
	colonne.add_child(marge)
	# Tirée par la barre : le point pris reste sous le curseur jusqu'au relâchement, quoi que le curseur survole (la barre
	# garde la souris tant que le bouton est tenu).
	tete.gui_input.connect(func(e: InputEvent) -> void:
		var b := e as InputEventMouseButton
		if b != null and b.button_index == MOUSE_BUTTON_LEFT:
			tete.set_meta("prise", b.position if b.pressed else null)
			return
		var m := e as InputEventMouseMotion
		if m != null and tete.get_meta("prise", null) != null and (m.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
			cadre.set_meta("deplacee", true)          # déplacée : gardée à l'ouverture d'une autre fonction (UG 2-11)
			cadre.position += m.position - (tete.get_meta("prise") as Vector2)
			_borner(cadre))
	return [cadre, titre, corps]


## Fenêtre ou HUD gardé dans la zone utile (ETDEL, 15/11/2026 : un HUD posé sous l'Upper Toolbar ne se reprenait plus) :
## entier dans la largeur, sous l'Upper Toolbar ; HUD entier au-dessus de la Lower Toolbar ; fenêtre entière dans l'écran
## si elle y tient (contenu agrandi : remontée), barre de titre au-dessus de la Lower Toolbar toujours ; plus haute que
## l'écran : barre de titre sous l'Upper Toolbar.
## Borne haute (ETDEL, 15/11/2026, remarque 10 : aucune fenêtre ne montait jusqu'en haut) : le bas de l'Upper Toolbar
## seulement au droit de celle-ci (compacte, calée à droite) ; ailleurs le haut de l'écran.
func _borner(c: Control) -> void:
	var dans_carte := c.get_parent() == _zone_carte
	var conteneur := _zone_carte.size if dans_carte else size
	if conteneur.y < H_HAUT + H_BAS + H_TITRE_FENETRE:
		return                                        # écran pas encore dimensionné
	var bas := conteneur.y - H_BAS - c.size.y if dans_carte else minf(conteneur.y - c.size.y - 2.0,
			conteneur.y - H_BAS - H_TITRE_FENETRE)
	var x := clampf(c.position.x, 0.0, maxf(conteneur.x - c.size.x, 0.0))
	var x_ecran := x + (_zone_carte.position.x if dans_carte else 0.0)
	var barre := _rect_barre_haute()
	var sous_barre := x_ecran + c.size.x > barre.position.x and x_ecran < barre.end.x
	var haut := H_HAUT if sous_barre else 0.0
	c.position = Vector2(x, clampf(c.position.y, haut, maxf(bas, haut)))


## Fermer la Distance Line efface la ligne (UG 5-34) ; fermer le Chart Query efface sa sélection.
func _fenetre_fermee(cadre: PanelContainer) -> void:
	if cadre == _f_distance:
		_distance.clear()
	elif cadre == _f_requete:
		_requete_on = false
		_effacer_requete()
	elif cadre == _historique._f_mob:
		_historique.fermee()
	elif cadre == _recherche._f:
		_recherche.fermee()
	_vue_changee()
	_redessiner_barres()


func _basculer(cadre: PanelContainer) -> void:
	cadre.visible = not cadre.visible
	cadre.reset_size()
	if not cadre.visible:
		_fenetre_fermee(cadre)
	_redessiner_barres()


## Valeur affichée (verte, posée sur le fond de la fenêtre : rien à y saisir).
func _champ(largeur: float) -> Label:
	var champ := Label.new()
	champ.theme_type_variation = &"Valeur"
	champ.custom_minimum_size = Vector2(largeur, 0.0)
	return champ


## Texte de plusieurs lignes (description d'une alerte, d'un danger, d'un objet) : blanc, en creux, à la taille donnée.
func _zone_texte(taille: Vector2) -> Label:
	var zone := Label.new()
	zone.theme_type_variation = &"Zone"
	zone.custom_minimum_size = taille
	zone.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	zone.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return zone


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
	(c[2] as VBoxContainer).add_child(grille)
	_valeurs_curseur.clear()
	for i in 6:
		_valeurs_curseur.append(_champ(82.0 if i in [3, 4] else 180.0))
	for i in [0, 1, 2]:
		grille.add_child(_valeurs_curseur[i])
		grille.add_child(Control.new())
	var ligne := HBoxContainer.new()
	ligne.add_child(_valeurs_curseur[3])
	var t := Label.new()
	t.text = " T "
	t.theme_type_variation = &"Titre"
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
	colonnes.add_theme_constant_override("separation", 16)   # deux colonnes séparées d'un espace, sans cadre
	(s[2] as VBoxContainer).add_child(colonnes)
	for section: Array in [["Target Data", ["Target", "Range", "True Bearing", "CPA", "TCPA", "BCR", "BCT", "Heading",
			"COG", "SOG", "ROT"]], ["AIS Info", ["Name", "Class", "MMSI", "Call Sign", "IMO", "Vessel Type", "Length",
			"Beam", "Draught", "Destination", "ETA", "Nav Status", "Time"]]]:
		var corps := VBoxContainer.new()
		colonnes.add_child(corps)
		var titre := Label.new()
		titre.text = section[0]
		titre.theme_type_variation = &"Titre"
		corps.add_child(titre)
		var g := GridContainer.new()
		g.columns = 2
		corps.add_child(g)
		for cle: String in section[1]:
			var l := Label.new()
			l.text = cle
			l.custom_minimum_size = Vector2(90.0, 0.0)
			g.add_child(l)
			var v := _champ(170.0)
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
	r_titre.theme_type_variation = &"Titre"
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
	d_titre.theme_type_variation = &"Titre"
	cq.add_child(d_titre)
	_requete_texte = _zone_texte(Vector2(300.0, 0.0))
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
	dessin.custom_minimum_size = Vector2(240.0, H_SILHOUETTE + 60.0)
	dessin.draw.connect(func() -> void: _dessiner_docking(dessin))
	(k[2] as VBoxContainer).add_child(dessin)
	_construire_pages_cid()
	# Pavé numérique (UG 3-19) : valeur tapée, chiffres, point, Back, OK.
	var pv := _creer_fenetre("Keypad", Vector2.ZERO)
	_f_pave = pv[0]
	_pave_texte = _zone_texte(Vector2(150.0, 0.0))
	(pv[2] as VBoxContainer).add_child(_pave_texte)
	var touches := GridContainer.new()
	touches.columns = 3
	(pv[2] as VBoxContainer).add_child(touches)
	for touche_pave: String in ["7", "8", "9", "4", "5", "6", "1", "2", "3", ".", "0", "Back", "", "", "OK"]:
		if touche_pave.is_empty():
			touches.add_child(Control.new())
			continue
		var bt := _bouton_menu(touche_pave)
		bt.custom_minimum_size = Vector2(46.0, 30.0)
		bt.pressed.connect(func() -> void: _appuyer_pave(touche_pave))
		touches.add_child(bt)
	# ERBL 1 et 2 (UG 10-2, 10-7) : EBLn et VRMn (allumer, éteindre), relevés réglés à la boule, T/R.
	_f_erbl.clear()
	_erbl_ctrl.clear()
	for i in 2:
		var e := _creer_fenetre("ERBL %d" % (i + 1), Vector2.ZERO)
		_f_erbl.append(e[0])
		var g := GridContainer.new()
		g.columns = 3
		(e[2] as VBoxContainer).add_child(g)
		var ctrl := {}
		for cle: String in ["ebl", "lecture_ebl", "tr", "vrm", "lecture_vrm"]:
			var b := _bouton_menu("%s%d" % [cle.to_upper(), i + 1] if cle in ["ebl", "vrm"] else "T")
			b.toggle_mode = cle != "tr"
			b.custom_minimum_size = Vector2({"ebl": 60.0, "vrm": 60.0, "tr": 24.0}.get(cle, 150.0), 0.0)
			if cle.begins_with("lecture"):
				b.theme_type_variation = &"Releve"
				b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			var j := i
			match cle:
				"ebl", "vrm":
					b.pressed.connect(func() -> void: _basculer_ebl_vrm(j, cle == "vrm"))
				"tr":
					b.pressed.connect(func() -> void: _basculer_relatif(j))
				_:
					b.pressed.connect(func() -> void: _commencer_reglage(cle.trim_prefix("lecture_") + str(j)))
					b.gui_input.connect(func(ev: InputEvent) -> void:
						var bd := ev as InputEventMouseButton
						if bd != null and bd.pressed and bd.button_index == MOUSE_BUTTON_RIGHT and _reglage.is_empty():
							_ouvrir_pave_pour(cle.trim_prefix("lecture_") + str(j))
							b.accept_event())
			g.add_child(b)
			ctrl[cle] = b
		_erbl_ctrl.append(ctrl)
	_placer_fenetres()


func _dessiner_docking(dessin: Control) -> void:
	var cv := _cv
	var lp := _lp
	_cv = dessin
	_lp = dessin.size.x
	var zones := _zones.duplicate()
	_bloc_docking(0.0, dessin.size.y)                    # silhouette et vitesses seules (remarque 7 d'ETDEL)
	_zones = zones
	_cv = cv
	_lp = lp


## CID Page Settings (ETDEL, 15/11/2026, remarque 16 ; libellés anglais) : page choisie, ses blocs dans l'ordre (un bouton
## par bloc, le choisi enfoncé), Up, Down, Remove ; liste des blocs absents de la page et Add ; Reset rend le contenu par
## défaut de la page. Chaque changement s'applique aussitôt et se garde (ecdis.cfg, clé cid_pages).
func _construire_pages_cid() -> void:
	var f := _creer_fenetre("CID Page Settings", Vector2.ZERO)
	_f_pages = f[0]
	var corps: VBoxContainer = f[2]
	var page := OptionButton.new()
	page.focus_mode = Control.FOCUS_NONE
	page.get_popup().theme = _theme_popups
	for p: Array in PAGES:
		page.add_item(p[1])
	page.item_selected.connect(func(_i: int) -> void:
		_ui_pages["choisi"] = ""
		_maj_pages_cid())
	corps.add_child(page)
	_ui_pages["page"] = page
	var blocs := VBoxContainer.new()
	blocs.add_theme_constant_override("separation", 2)
	corps.add_child(blocs)
	_ui_pages["blocs"] = blocs
	var l := HBoxContainer.new()
	corps.add_child(l)
	for action: Array in [["Up", -1], ["Down", 1], ["Remove", 0]]:
		var b := _bouton_menu(action[0])
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var sens: int = action[1]
		b.pressed.connect(func() -> void: _modifier_page_cid(sens, action[0] == "Remove"))
		l.add_child(b)
	l = HBoxContainer.new()
	corps.add_child(l)
	var ajout := OptionButton.new()
	ajout.focus_mode = Control.FOCUS_NONE
	ajout.get_popup().theme = _theme_popups
	ajout.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_child(ajout)
	_ui_pages["ajout"] = ajout
	var ajouter := _bouton_menu("Add")
	ajouter.pressed.connect(func() -> void:
		if ajout.selected < 0 or ajout.get_item_metadata(ajout.selected) == null:
			return
		var id := str(ajout.get_item_metadata(ajout.selected))
		_blocs_page_cid().append(id)
		_ui_pages["choisi"] = id
		_pages_cid_changees())
	l.add_child(ajouter)
	var defaut := _bouton_menu("Reset")
	defaut.pressed.connect(func() -> void:
		pages_cid[_page_reglee()] = (PAGES_DEFAUT[_page_reglee()] as Array).duplicate()
		_ui_pages["choisi"] = ""
		_pages_cid_changees())
	corps.add_child(defaut)
	_ui_pages["choisi"] = ""


func _ouvrir_pages_cid() -> void:
	if not _f_pages.has_meta("placee"):           # première ouverture (le coin (0, 0) est une place atteignable)
		_f_pages.set_meta("placee", true)
		_f_pages.position = Vector2(_l_panneau + 40.0, H_HAUT + 60.0)
	for i in PAGES.size():
		if PAGES[i][0] == _page:
			(_ui_pages["page"] as OptionButton).select(i)
	_ui_pages["choisi"] = ""
	_f_pages.visible = true
	_maj_pages_cid()


## Page réglée dans CID Page Settings (identifiant de PAGES).
func _page_reglee() -> String:
	return PAGES[maxi((_ui_pages["page"] as OptionButton).selected, 0)][0]


## Blocs de la page réglée (tableau gardé dans pages_cid, modifié sur place).
func _blocs_page_cid() -> Array:
	var page := _page_reglee()
	if not pages_cid.has(page):
		pages_cid[page] = (PAGES_DEFAUT[page] as Array).duplicate()
	return pages_cid[page]


func _modifier_page_cid(sens: int, retirer: bool) -> void:
	var blocs := _blocs_page_cid()
	var i := blocs.find(str(_ui_pages["choisi"]))
	if i < 0:
		return
	if retirer:
		blocs.remove_at(i)
		_ui_pages["choisi"] = ""
	elif i + sens >= 0 and i + sens < blocs.size():
		blocs[i] = blocs[i + sens]
		blocs[i + sens] = str(_ui_pages["choisi"])
	_pages_cid_changees()


func _pages_cid_changees() -> void:
	_page = _page_reglee()                        # la page réglée se montre dans le panneau
	_maj_pages_cid()
	_redessiner_barres()
	_enregistrer()


func _maj_pages_cid() -> void:
	var blocs_ui: VBoxContainer = _ui_pages["blocs"]
	for enfant in blocs_ui.get_children():
		blocs_ui.remove_child(enfant)               # retirée aussitôt : la fenêtre reprend sa taille juste
		enfant.queue_free()
	var blocs := _blocs_page_cid()
	for id: String in blocs:
		var b := _bouton_menu(str(BLOCS[id]))
		b.toggle_mode = true
		b.button_pressed = id == _ui_pages["choisi"]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(220.0, 0.0)
		b.pressed.connect(func() -> void:
			_ui_pages["choisi"] = id
			_maj_pages_cid())
		blocs_ui.add_child(b)
	if blocs.is_empty():
		var vide := Label.new()
		vide.text = "No Data Blocks"
		blocs_ui.add_child(vide)
	var ajout: OptionButton = _ui_pages["ajout"]
	ajout.clear()
	for id: String in BLOCS:
		if not id in blocs:
			ajout.add_item(str(BLOCS[id]))
			ajout.set_item_metadata(ajout.item_count - 1, id)
	ajout.disabled = ajout.item_count == 0
	_f_pages.reset_size.call_deferred()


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
	if _routes.ouvrir(fonction) or _capteurs.ouvrir(fonction) or _lignes.ouvrir(fonction) or _historique.ouvrir(fonction) \
			or _recherche.ouvrir(fonction):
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
	titre.theme_type_variation = &"Titre"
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


func _nombre_regle(texte: String, valeur: float, mini: float, maxi: float, pas: float, changer: Callable) -> ChampBoule:
	var ligne := HBoxContainer.new()
	_corps_fenetre.add_child(ligne)
	var titre := Label.new()
	titre.text = texte
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var champ: ChampBoule = _routes._nombre(ligne, mini, maxi, pas, func(v: float) -> void:
		changer.call(v)
		_appliquer_carte())                       # enregistré à la fin du réglage (_finir_reglage) ou au pavé
	champ.custom_minimum_size.x = 96.0
	champ.set_value_no_signal(valeur)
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
	liste.get_popup().theme = _theme_popups          # liste : fenêtre à part, atténuée en Dusk et Night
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
		(champs[0] as ChampBoule).max_value = (champs[1] as ChampBoule).value
		(champs[1] as ChampBoule).min_value = (champs[0] as ChampBoule).value
		(champs[1] as ChampBoule).max_value = (champs[2] as ChampBoule).value
		(champs[2] as ChampBoule).min_value = (champs[1] as ChampBoule).value
	borner.call()
	for champ: ChampBoule in champs:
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
		label.add_theme_color_override("font_color", ThemeEcdis.ORANGE_TEXTE if invalide and not fixe and not c.is_empty() else VERT)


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
		hud.theme_menu = _theme_popups
		hud.borner = _borner
		hud.lignes = mini(_cotes_safrans().size(), 2) if genre == "rudder" else _propulseurs(genre == "bow_thruster").size()
		hud.position = Vector2(60.0 + 190.0 * (_huds.size() % 5), H_HAUT + 60.0 + 200.0 * floorf(_huds.size() / 5.0))
		_zone_carte.add_child(hud)
		_borner(hud)
		_huds[genre] = hud
		hud.visible = false
		_appliquer_carte()
	var h: Control = _huds[genre]
	h.visible = not h.visible
	_maj_huds()


## Angles de barre mesurés (phrase RSA, seule source des safrans : HUD Rudder et bloc Propulsion), bâbord d'abord :
## [valeurs (rad, NAN sans mesure), noms (« Port », « Stbd » ; vide pour un safran seul)]. Rangés comme reseau/nmea.gd :
## dans l'ordre des deux safrans du navire, sinon [bâbord, tribord] (trois safrans ou plus : RSA ne porte que ces deux
## angles).
func _barres_rsa() -> Array:
	var barre: Dictionary = _mesure.mesures.get("barre", {}) if _mesure != null else {}
	var barres: Array = barre.get("barres", [])
	var cotes := _cotes_safrans()
	if cotes.size() < 2:
		return [[float(barres[0]) if not barres.is_empty() else NAN], []]
	if cotes.size() != 2:
		cotes = PackedStringArray(["babord", "tribord"])
	var valeurs := []
	var noms := []
	for cote: String in ["babord", "tribord"]:
		var k := cotes.find(cote)
		valeurs.append(float(barres[k]) if k >= 0 and k < barres.size() else NAN)
		noms.append("Port" if cote == "babord" else "Stbd")
	return [valeurs, noms]


func _maj_huds() -> void:
	var a := _instrument(Protocole.INSTRUMENT_ANEMOMETRE)
	var genres := _genres_hud()
	for genre: String in _huds:
		var hud: HudEcdis = _huds[genre]
		if hud.visible and _description != null and not genres.get(genre, false):
			hud.visible = false                       # autre navire : HUD sans objet (safran, propulseur) refermé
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
			"rudder":
				var rsa := _barres_rsa()
				var valeurs: Array = rsa[0]
				hud.valeurs = {"barres": valeurs, "cotes": rsa[1], "absent": _mesure == null}
				if hud.lignes != valeurs.size():
					hud.regler_lignes(valeurs.size())    # description du navire reçue après l'ouverture du HUD
					_borner(hud)
			"bow_thruster", "stern_thruster":
				# Poussée réelle publiée de chaque propulseur (instruments.navire.propulseurs[].reel), lue comme le conning.
				var poussees := []
				for p in _propulseurs(genre == "bow_thruster"):
					var publie: Protocole.EtatPropulseur = _mesure.propulseur(p.nom) if _mesure != null else null
					poussees.append(publie.reel if publie != null else NAN)
				hud.valeurs = {"poussees": poussees, "absent": _mesure == null}
				if hud.lignes != poussees.size():
					hud.regler_lignes(poussees.size())    # description du navire reçue après l'ouverture du HUD
					_borner(hud)
			_:
				hud.valeurs = {"absent": true}
		hud.queue_redraw()
