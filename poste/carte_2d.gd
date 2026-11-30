# ETDEL © 2026 — carte 2D du poste : eau, terres, balises, quadrillage, navire à l'échelle, vecteurs, sillage, curseur
#
# Carte orientée Nord grille en haut, dans le plan de calcul de la zone (§ 4.7) ; toute conversion de
# repère passe par socle/repere.gd. Exception (Nord vrai, 30/11/2026) : sur la carte S-57 (fond_externe_actif), la vue
# tourne de la convergence γ au centre de la vue (Geo.rotation_nord_vrai, la même fonction que l'ECDIS en N UP) : le
# Nord vrai est en haut ; textes et symboles du fond restent droits, les directions passent par la matrice de la vue. Vue : centre (point de la carte, m) et échelle (px par m), de
# LARGEUR_MIN à LARGEUR_MAX visibles en largeur, ou plus loin s'il le faut pour voir toute la zone (voir_zone).
#
# Dessin en deux couches, chacune redessinée seulement quand il le faut :
#   - fond : eau, hors emprise, quadrillage, terres, emprise, balises, échelle graphique, flèche du
#     Nord ; redessiné quand la vue change (zoom, déplacement, suivi du navire, taille, zone) ;
#   - dessus : sillage, autres navires, silhouettes prédites, ligne de cap, vecteurs vitesse fond (droit et
#     courbe), navire, relèvement et distance du curseur ; redessiné quand le navire, une silhouette ou le bout du
#     vecteur courbe bouge d'au moins SEUIL_REDESSIN px à l'écran, quand le curseur bouge, ou quand un état ou un
#     réglage du prédicteur apporte un changement visible.
# Les terres sont triangulées une fois, à la réception de la zone, dans un seul maillage dessiné
# d'un appel avec la transformation de la vue ; les contours de côte sont transformés en bloc.
# Les éléments qui croisent toute la vue (bords d'emprise, quadrillage) sont limités à la vue avant
# d'être dessinés : le coût ne dépend pas de l'échelle.
#
# Navire : contour à étrave pointue tiré de Lpp et B, à l'échelle ; s'il devient plus petit que
# LONGUEUR_NAVIRE_MIN px, symbole de cette longueur (proportions gardées, largeur minimale
# LARGEUR_NAVIRE_MIN px). Ligne de cap jusqu'au bord de la vue, vecteur vitesse fond de 6 min gradué
# par minute, sillage d'un point toutes les PERIODE_SILLAGE s de simulation.
# Prédicteur ECDIS (J4 ; socle/predicteur_ecdis.gd, formule fermée à vitesses fond u, v et taux de giration r
# constants) : symbole cinématique d'affichage tracé ici, comme le vecteur droit, à chaque image depuis la pose
# interpolée (n, e, cap grille) avec u, v et r du dernier état reçu. Silhouettes : pour k = 1 à ⌊durée/intervalle⌋,
# la pose à k·intervalle ; même forme et même taille minimale que le navire, contour seul, couleur
# Habillage.PREDICTION. Vecteur courbe (CEI 62388, en option, éteint par défaut) : trace du milieu du navire sur
# DUREE_VECTEUR, en trait fin à tirets longs, point à chaque minute, en plus du vecteur droit (inchangé).
# Pas de seuil de vitesse : navire stoppé, silhouettes superposées au navire (sauf giration sur place).
# Balises : symboles AISM région A dessinés à taille constante (corps et voyants), nom à côté (à
# gauche près du bord droit de la vue) quand il ne chevauche pas un nom déjà placé ; le noir est
# bordé de gris clair pour rester visible de nuit.
# Souris : molette, zoom autour du curseur (autour du navire s'il est suivi) ; glisser avec le
# bouton droit ou du milieu, déplacer la vue (le suivi s'arrête) ; pavé tactile : pincer, zoomer.
# Incrustation en bas de la carte (pupitre vu du haut, 0.5.0) : sa hauteur est réservée par le poste
# (regler_marge_basse) ; le centre de la vue, où se tient le navire suivi, passe au milieu de la partie libre.
# Bathymétrie (J5, 0.10.0 ; poste/bathymetrie_carte.gd) : teintes des tranches d'eau, isobathes, contour des chenaux
# dragués et sondes (quand la vue les sépare assez) sur la couche du fond, sous les terres ; précalculées à la
# réception de la zone. Zone sans bathymétrie : carte de la 0.9.0.
# Décor (J12a, 0.11.0 : zone.decor) sur la couche du fond, au-dessus des terres : bâtiments (aplats), quais et
# défenses (traits), amers (symbole et nom), feux (éclat magenta et caractère, comme sur les cartes marines, en
# inspiration de la symbologie S-52 sans la copier), alignements (trait discontinu de la route, du feu avant vers le
# large sur 3 milles). La même carte sert de mini-carte en incrustation sur la passerelle 3D (poste.gd) ; sous la
# passerelle, la carte principale ne se dessine plus (regler_dessin), ses incrustations restent.
# J6a : la même carte sert au poste instructeur, en vérité, sans navire joué (tous les navires sont « autres ») :
# noms des navires (etiquettes_navires), navire choisi entouré (navire_choisi), navires figés en rouge ; un clic gauche
# sans glisser émet clic_carte(n, e), position du plan de calcul (placement d'un navire de la préparation). Côté
# cabine, les autres navires portent aussi leur nom quand etiquettes_navires est vrai, et un navire figé est rouge.
# 0.15.1 (fenêtre ECDIS provisoire, règle 4) : autres_navires faux, la carte ne garde ni ne dessine aucun autre navire
# (un ECDIS ne les voit que par l'AIS ou le radar).
# 0.16.0 (J9a, fenêtres d'instruments) : les grandeurs d'un état peuvent valoir NAN (instrument hors service ou
# silencieux) : un navire sans position n'est pas dessiné ni ajouté au sillage, un vecteur ou un prédicteur sans vitesse
# ni giration finies ne l'est pas, le relèvement du curseur garde la dernière convergence connue ; oublier_pose : plus
# de navire propre sur la carte (GPS perdu).
# 0.18.0 (J10, poste instructeur : routes des PNJ) : points d'accroche, sans effet quand personne ne s'en sert (cabine) :
# ajouter_couche (couche dessinée par le poste entre le fond et le dessus, sous les navires), vue_ecran et
# ecran_depuis_plan (transformation de la vue), signal vue_changee (zoom, déplacement, taille, zone), intercepteur_souris
# (appelé avant la carte pour chaque événement de souris ; vrai : l'événement est pris, la carte ne le traite pas).
# 0.18.0 (décision d'ETDEL : carte du poste instructeur plus fine) : tous les traits antialiasés, de largeur positive
# (la largeur −1 de Godot n'est pas antialiasée) et fixe à l'écran (px logiques, sans effet du zoom), de TRAIT_FIN à
# TRAIT_FORT, TRAIT_CHOISI pour l'élément choisi ; traits horizontaux et verticaux d'un pixel (quadrillage, bord de
# l'emprise, échelle, cadres) calés au milieu des pixels (_net), nets ; pointes de flèche et aplats bordés d'un trait
# fin antialiasé de leur couleur. Même carte en cabine : le navire propre garde TRAIT_FORT (contour et vecteur).
# 0.19.0 (J11) : terres à trous (bassins enclos) : triangles reçus de la carte complète du paquet de la zone (sinon
# triangulation du contour), contours des trous tracés ; fond externe (regler_fond_externe : carte marine S-57 du poste
# instructeur, instructeur/carte_marine/) : couche sous le fond ; quand elle est active (fond_externe_actif), le fond
# ne dessine plus l'eau, la bathymétrie, le quadrillage, les terres, le décor ni les balises (la carte S-57 les porte),
# seulement l'échelle graphique et la flèche du Nord ; les noms des navires ont alors un fond d'étiquette, et la couleur
# des autres navires se règle (couleur_autres_navires : foncée sur la palette de jour).
# J11c (0.21.0, grandes zones) : carte en tuiles (regler_tuiles : chargeur poste/carte_tuiles.gd, qui demande les tuiles
# du paquet selon la vue et le navire joué) ; les tuiles prêtes se dessinent sur la vue d'ensemble (carte complète
# allégée) : eau du carré, teintes, isobathes, sondes, quadrillage, terres détaillées, trait de côte, bâtiments et
# ouvrages ; quand elles couvrent toute la vue, la vue d'ensemble n'est pas dessinée dessous. Sans chargeur ou sans
# tuile prête : dessin d'avant. Isobathes de la vue d'ensemble rangées par blocs (BLOC_ISOBATHES : seules celles de la
# vue sont tracées), balisage tracé en lot (poste/lot_dessin.gd), places des noms rangées par cases.
class_name Carte2D
extends Control

const CarteMarine := preload("res://socle/carte_s57/carte_s57.gd")
const Geo := preload("res://socle/geo.gd")

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const PredicteurEcdis := preload("res://socle/predicteur_ecdis.gd")
const BathymetrieCarte := preload("res://poste/bathymetrie_carte.gd")
const LotDessin := preload("res://poste/lot_dessin.gd")

## J6a : clic gauche sur la carte, sans glisser : point (n, e) du plan de calcul, en m.
signal clic_carte(n: float, e: float)
## 0.18.0 : la vue a changé (zoom, déplacement, taille, zone) : les couches du poste se redessinent.
signal vue_changee

## Couleurs et tailles du décor (J12a).
const COULEUR_FEU := Color("d34fd1")
const COULEUR_BATIMENT := Color("4a4535")
const COULEUR_OUVRAGE := Color("c9c2a5")
const COULEUR_AMER := Color("d8d0b0")
const LONGUEUR_ALIGNEMENT := 5556.0    # m : 3 milles de route tracés depuis le feu avant
## Largeur visible de la carte (m).
const LARGEUR_MIN := 50.0
const LARGEUR_MAX := 40000.0
## Largeur visible au premier état reçu : un VLCC de 320 m y fait une soixantaine de px.
const LARGEUR_DEFAUT := 6000.0
const FACTEUR_ZOOM := 1.25             # par cran de molette ou appui sur + et −
const DUREE_VECTEUR := 360.0           # s : vecteur vitesse fond de 6 min
const PERIODE_SILLAGE := 5.0           # s de simulation entre deux points du sillage
const POINTS_SILLAGE_MAX := 1440       # 2 h de sillage
## 0.15.2 : m entre deux états reçus au-delà desquels le navire a été déplacé par l'instructeur : sillage oublié (choix
## d'affichage : 30 nœuds à ×20 entre deux états à 10 Hz font 31 m, dix fois moins).
const SAUT_SILLAGE := 300.0
const LONGUEUR_NAVIRE_MIN := 24.0      # px
const LARGEUR_NAVIRE_MIN := 8.0        # px
const ECART_QUADRILLAGE_MIN := 90.0    # px entre deux lignes du quadrillage, au moins
## 0.31.0 : sur la carte S-57 (fond_externe_actif), colonne des cotes de latitude laissée libre au bord gauche par le
## cartouche du Nord, l'échelle graphique et la légende des champs (cotes de carte_marine.gd, _dessiner_canevas : x 2 à
## 57 px pour « 49°58,5′N » à 11 px, mesuré).
const MARGE_COTES_S57 := 62.0
const SEUIL_REDESSIN := 0.25           # px
## J11c : largeur de vue (m) au-delà de laquelle les tuiles ne sont plus dessinées (vue d'ensemble seule ; même seuil
## que le chargeur, carte_tuiles.gd) ; échelle (px par m) sous laquelle le liseré des bâtiments des tuiles est omis
## (bâtiment de 20 m sous 5 px ; ESTIME, choix d'affichage).
const LARGEUR_TUILES_MAX := 12000.0
## J11c : côté des blocs (m) où sont rangées les isobathes de la vue d'ensemble (seules celles de la vue sont tracées).
const BLOC_ISOBATHES := 2000.0
const ECHELLE_BORDS_BATIMENTS := 0.25
## Silhouettes prédites au plus : borne de sûreté (intervalle de 10 s sur la durée la plus longue du panneau
## de manœuvre, 6 min : DUREE_MAX de manoeuvre.gd, soit 36).
const SILHOUETTES_MAX := 60
const PAS_VECTEUR_COURBE := 5.0        # s entre deux points du vecteur courbe (73 points sur 6 min)
const TIRET_VECTEUR_COURBE := 14.0     # px : tirets longs (CEI 62388, vecteur courbe)
const BLANC_VECTEUR_COURBE := 7.0      # px
## 0.18.0 : largeurs des traits (px logiques, antialiasés). Mesure faite sur Godot 4.7.2 (rendu Compatibility, celui du
## poste instructeur ; MSAA 2D indisponible) : un trait antialiasé de largeur w couvre environ w + 0,2 px à l'écran ; sous
## 1 px, l'antialiasage ne joue plus (trait crénelé, voire absent) : 1 px au moins.
const TRAIT_FIN := 1.0       # quadrillage, isobathes, chenaux, tirets, sillage, silhouettes prédites, liserés, repères
const TRAIT := 1.25          # contours (côte, coques, ouvrages), routes, vecteurs, points, symboles
const TRAIT_FORT := 1.5      # route du PNJ choisi, navire propre de la cabine, échelle graphique, voyants
const TRAIT_CHOISI := 1.75   # élément choisi (cercle du navire choisi, point choisi) : moins de 2 px à l'écran

## Pas du quadrillage et de l'échelle graphique (m), du plus fin au plus large, et leur nom ; 0.15.2 (décision
## d'ETDEL) : en milles et décimales de mille, plus d'encablures (mêmes longueurs qu'avant : 0,01 M = 0,1 encablure).
const PAS_QUADRILLAGE: Array[float] = [
	0.01 * Unites.METRES_PAR_MILLE, 0.02 * Unites.METRES_PAR_MILLE, 0.05 * Unites.METRES_PAR_MILLE,
	0.1 * Unites.METRES_PAR_MILLE, 0.2 * Unites.METRES_PAR_MILLE, 0.5 * Unites.METRES_PAR_MILLE,
	Unites.METRES_PAR_MILLE, 2.0 * Unites.METRES_PAR_MILLE, 5.0 * Unites.METRES_PAR_MILLE, 10.0 * Unites.METRES_PAR_MILLE,
]
const NOMS_QUADRILLAGE: Array[String] = [
	"0,01 M", "0,02 M", "0,05 M", "0,1 M", "0,2 M", "0,5 M", "1 M", "2 M", "5 M", "10 M",
]

## Contour de coque en fractions de Lpp (x avant) et de B (y tribord), depuis l'étrave, sens horaire
## vu du dessus. Forme générique de navire de commerce (avant effilé, corps parallèle, arrière à tableau).
const FORME_COQUE: Array[Vector2] = [
	Vector2(0.50, 0.00), Vector2(0.45, 0.28), Vector2(0.38, 0.46), Vector2(0.30, 0.50),
	Vector2(-0.38, 0.50), Vector2(-0.46, 0.43), Vector2(-0.50, 0.30),
	Vector2(-0.50, -0.30), Vector2(-0.46, -0.43), Vector2(-0.38, -0.50),
	Vector2(0.30, -0.50), Vector2(0.38, -0.46), Vector2(0.45, -0.28),
]

## Touche du suivi du navire (rappel sous la flèche du Nord), posée par le poste.
var touche_suivi := "C"
## J6a : noms des autres navires écrits à côté d'eux (poste instructeur, cabines).
var etiquettes_navires := false
## Poste instructeur (§ 10.2) : échelle graphique et distance du curseur en mètres sous 0,1 mille (l'ECDIS et la
## tout-en-un restent en milles).
var metres_sous_dixieme := false
## 0.15.1 : faux : aucun autre navire n'est gardé ni dessiné (fenêtre ECDIS provisoire : navire propre seul).
var autres_navires := true:
	set(valeur):
		autres_navires = valeur
		if not valeur:
			_autres.clear()
		_dessus.queue_redraw()
## J8 : le bouton gauche glisse aussi le fond (mini-carte de la passerelle 3D), au lieu d'émettre clic_carte.
var glisser_gauche := false
## J6a : navire entouré (poste instructeur : navire choisi dans la préparation) ; "" : aucun.
var navire_choisi := "":
	set(valeur):
		navire_choisi = valeur
		_dessus.queue_redraw()
## 0.19.0 : couche de fond externe (carte marine S-57), active ou non.
var fond_externe: Control = null
var fond_externe_actif := false:
	set(valeur):
		if valeur == fond_externe_actif:
			return
		fond_externe_actif = valeur
		_changer_vue()                             # la rotation Nord vrai apparaît ou disparaît : couches du poste comprises
## 0.19.0 : couleur des autres navires (instructeur : foncée sur la carte S-57 de jour).
var couleur_autres_navires := Habillage.AUTRE_NAVIRE:
	set(valeur):
		couleur_autres_navires = valeur
		_dessus.queue_redraw()
## 0.18.0 : appelé avec chaque événement de souris avant la carte (poste instructeur : éditeur de route) ; s'il rend
## vrai, l'événement est pris et la carte ne le traite pas. Non valide (défaut) : la carte traite tout.
var intercepteur_souris := Callable()

# Vue.
var _centre := Vector2.ZERO            # point de la carte au centre de la vue (m) : voir _point_central
var _marge_basse := 0.0               # px du bas de la carte couverts par une incrustation (pupitre)
var _echelle := 0.2                    # px par m
var _suivi := true
var _cadrage_initial := true           # le premier état reçu cadre la vue sur le navire
var _cadrer_zone_au_redimensionnement := false
var _glisser := false
var _dernier_glisser := Vector2.ZERO
var _curseur := Vector2.ZERO
var _curseur_visible := false

# Données.
var _zone: Protocole.Zone = null
var _navires: Protocole.Navires = null
var _navire_joue := ""
var _etat_joue: Protocole.EtatNavire = null
var _autres: Array[Protocole.EtatNavire] = []
var _pose: Interpolateur.Pose = null
var _sillage := PackedVector2Array()   # points de la carte
var _heure_sillage := -INF
var _position_precedente := Vector2(NAN, NAN)   # 0.15.2 : (n, e) du navire joué au dernier état reçu
var _gamma := 0.0                      # 0.16.0 : dernière convergence finie du navire joué (relèvement du curseur)
var _heure := NAN                      # s de simulation de la pose affichée
var _silhouettes_actives := true
var _intervalle_prediction := 30.0     # s de simulation entre deux silhouettes
var _duree_prediction := 180.0         # s de simulation couvertes par les silhouettes
var _vecteur_courbe := false

# Précalculs de la zone.
var _maillage_terres: ArrayMesh = null
var _contours_terres: Array[PackedVector2Array] = []
var _points_balises := PackedVector2Array()
var _maillage_teintes: ArrayMesh = null           # J5 : teintes des tranches d'eau
var _isobathes := PackedVector2Array()            # J5 : segments de toutes les isobathes
var _blocs_isobathes := {}                        # J11c : les mêmes, par blocs de BLOC_ISOBATHES m (Vector2i → segments)
var _contours_chenaux: Array[PackedVector2Array] = []
var _batiments: Array[PackedVector2Array] = []   # J12a : polygones (points de la carte)
var _ouvrages: Array[PackedVector2Array] = []    # J12a : lignes
var _tuiles: Node = null                          # J11c : chargeur de la carte en tuiles (carte_tuiles.gd), ou null

# Couches et dernier dessin du navire.
var _fond := Control.new()
var _dessus := Control.new()
var _ecran_dessine := Vector2(INF, INF)
var _cap_dessine := INF
var _vecteur_dessine := Vector2(INF, INF)
var _silhouettes_dessinees := PackedVector3Array()   # (x, y à l'écran, cap grille) de chaque silhouette
var _fin_courbe_dessinee := Vector2(INF, INF)          # bout du vecteur courbe à l'écran (INF : pas dessiné)


func _ready() -> void:
	clip_contents = true
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_CROSS
	for couche: Control in [_fond, _dessus]:
		couche.mouse_filter = Control.MOUSE_FILTER_IGNORE
		couche.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(couche)
	move_child(_fond, 0)
	move_child(_dessus, 1)
	_fond.draw.connect(_dessiner_fond)
	_dessus.draw.connect(_dessiner_dessus)


# --- Interface ---------------------------------------------------------------------------------------

## Dessin de la carte (couches du fond et du dessus) affiché ou masqué (sous la passerelle 3D, J12a) ; les enfants
## ajoutés par le poste (incrustations) restent affichés.
func regler_dessin(visible_dessin: bool) -> void:
	_fond.visible = visible_dessin
	_dessus.visible = visible_dessin


## Nouvelle zone : maillage des terres, contours, balises ; la vue montre toute la zone si elle change. La même zone
## renvoyée (avec navires, à chaque changement de la préparation et du trafic en direct) garde sa préparation.
func afficher_zone(zone: Protocole.Zone) -> void:
	var meme_zone := _zone != null and _zone.nom == zone.nom
	var meme_monde := meme_zone and zone.complete == _zone.complete and _empreinte(zone) == _empreinte(_zone)
	_zone = zone
	if meme_monde:
		return
	_preparer_zone()
	if not meme_zone:
		_cadrage_initial = true
		voir_zone()
	_changer_vue()


static func _empreinte(zone: Protocole.Zone) -> String:
	return zone.paquet.empreinte if zone.paquet != null else ""


## Descriptions des navires (dimensions des coques) et nom du navire joué.
func afficher_navires(navires: Protocole.Navires, navire_joue: String) -> void:
	_navires = navires
	_navire_joue = navire_joue
	_dessus.queue_redraw()


## Nouvelle session : le sillage et les poses de la session précédente sont oubliés.
func nouvelle_session(navire_joue: String) -> void:
	_navire_joue = navire_joue
	_sillage.clear()
	_heure_sillage = -INF
	_etat_joue = null
	_autres.clear()
	_pose = null
	_heure = NAN
	_dessus.queue_redraw()


## Plus d'état publié (hors ligne) : le navire reste à sa dernière position connue, sans vecteurs ni silhouettes,
## qui ne doivent pas paraître actuels.
func oublier_etat() -> void:
	_etat_joue = null
	_autres.clear()
	_dessus.queue_redraw()


## 0.16.0 : position du navire propre inconnue (fenêtre d'instruments sans GPS) : plus de navire propre sur la carte
## (ni coque, ni vecteur, ni prédicteur) ; le sillage déjà tracé reste.
func oublier_pose() -> void:
	if _pose == null and _etat_joue == null:
		return
	_pose = null
	_etat_joue = null
	_heure = NAN
	_dessus.queue_redraw()


## 0.16.0 : vrai si l'état d'un navire a une position finie.
static func position_connue(etat: Protocole.EtatNavire) -> bool:
	return etat != null and is_finite(etat.n) and is_finite(etat.e)


## 0.16.0 : vrai si l'état a des vitesses (u, v) et une giration finies (vecteur, prédicteur).
static func cinematique_connue(etat: Protocole.EtatNavire) -> bool:
	return etat != null and is_finite(etat.u) and is_finite(etat.v) and is_finite(etat.r)


## Réglages du prédicteur (panneau de manœuvre) : silhouettes montrées, intervalle et durée (s de simulation),
## vecteur courbe ; redessin seulement si l'un d'eux change.
func regler_predicteur(silhouettes_actives: bool, intervalle: float, duree: float, vecteur_courbe: bool) -> void:
	if silhouettes_actives == _silhouettes_actives and intervalle == _intervalle_prediction \
			and duree == _duree_prediction and vecteur_courbe == _vecteur_courbe:
		return
	_silhouettes_actives = silhouettes_actives
	_intervalle_prediction = intervalle
	_duree_prediction = duree
	_vecteur_courbe = vecteur_courbe
	_dessus.queue_redraw()


## 0.15.1 : nombre d'autres navires dessinés (0 si autres_navires est faux).
func nombre_autres_navires() -> int:
	return _autres.size()


## Vrai si le vecteur courbe est montré.
func vecteur_courbe_actif() -> bool:
	return _vecteur_courbe


## Poses des silhouettes prédites depuis la pose affichée (vide : silhouettes masquées, ou sans pose ni état).
func silhouettes() -> Array[Interpolateur.Pose]:
	if not _silhouettes_actives:
		var aucune: Array[Interpolateur.Pose] = []
		return aucune
	return poses_silhouettes(_pose, _etat_joue, _intervalle_prediction, _duree_prediction)


## Trace du vecteur courbe depuis la pose affichée, points (n, e) du plan dans des Vector2 (x = n, y = e) ; vide si
## le vecteur courbe est éteint, ou sans pose ni état.
func trace_vecteur_courbe() -> PackedVector2Array:
	if not _vecteur_courbe or _pose == null or not cinematique_connue(_etat_joue):
		return PackedVector2Array()
	return PredicteurEcdis.trace(_pose.n, _pose.e, _pose.cap_grille, _etat_joue.u, _etat_joue.v, _etat_joue.r,
			DUREE_VECTEUR, PAS_VECTEUR_COURBE)


## État reçu : sillage, autres navires, vecteur vitesse fond et convergence du navire joué.
func recevoir_etat(etat: Protocole.Etat) -> void:
	var redessiner := not _autres.is_empty()
	_autres.clear()
	_etat_joue = null
	for etat_navire in etat.navires:
		if etat_navire.nom == _navire_joue:
			_etat_joue = etat_navire if position_connue(etat_navire) else null
		elif autres_navires and position_connue(etat_navire):
			_autres.append(etat_navire)
	redessiner = redessiner or not _autres.is_empty()
	if _etat_joue != null:
		if is_finite(_etat_joue.cap_vrai) and is_finite(_etat_joue.cap_grille):
			_gamma = _etat_joue.convergence()
		var position := Vector2(_etat_joue.n, _etat_joue.e)
		if etat.heure < _heure_sillage or position.distance_to(_position_precedente) > SAUT_SILLAGE:
			_sillage.clear()                     # 0.15.2 : nouvel exercice, ou navire déplacé par l'instructeur
			_heure_sillage = -INF
		_position_precedente = position
		if _sillage.is_empty() or floorf(etat.heure / PERIODE_SILLAGE) > floorf(_heure_sillage / PERIODE_SILLAGE):
			_sillage.append(Repere.point_carte(_etat_joue.n, _etat_joue.e))
			if _sillage.size() > POINTS_SILLAGE_MAX:
				_sillage.remove_at(0)
			_heure_sillage = etat.heure
			redessiner = true
		var vecteur := _vecteur_fond_ecran(_etat_joue, _etat_joue.cap_grille)
		redessiner = redessiner or vecteur.distance_to(_vecteur_dessine) >= SEUIL_REDESSIN \
				or _predicteur_deplace()
	if redessiner:
		_dessus.queue_redraw()


## Pose interpolée du navire joué et son heure de simulation (s), à chaque image : la vue suit le navire
## si demandé ; rien n'est redessiné si le navire et les silhouettes bougent de moins de SEUIL_REDESSIN px.
func poser_navire(pose: Interpolateur.Pose, heure := NAN) -> void:
	if pose == null or not is_finite(pose.n) or not is_finite(pose.e) or not is_finite(pose.cap_grille):
		return                                 # 0.16.0 : pose inconnue (instruments) : rien de posé
	_pose = pose
	_heure = heure
	var point := Repere.point_carte(pose.n, pose.e)
	if _cadrage_initial:
		_cadrage_initial = false
		_cadrer_zone_au_redimensionnement = false   # le navire l'emporte sur la vue de la zone
		_suivi = true
		_regler_echelle(_largeur_vue() / LARGEUR_DEFAUT)
		_centre = point
		_changer_vue()
		return
	if _suivi and (point - _centre).length() * _echelle >= SEUIL_REDESSIN:
		_centre = point
		_changer_vue()
		return
	var ecran := _vue() * point
	var rotation_ecran := absf(angle_difference(_cap_dessine, pose.cap_grille)) * maxf(_longueur_ecran() * 0.5, 12.0) \
			if is_finite(_cap_dessine) else INF
	if ecran.distance_to(_ecran_dessine) >= SEUIL_REDESSIN or rotation_ecran >= SEUIL_REDESSIN \
			or _predicteur_deplace():
		_dessus.queue_redraw()


## J6a : point (n, e) du plan de calcul au centre de la vue, en m (rendu dans un Vector2 : x = n, y = e).
func centre_plan() -> Vector2:
	return Repere.plan_depuis_carte(_centre)


## J6a : point (n, e) du plan sous un point de l'écran (px du contrôle), rendu dans un Vector2 (x = n, y = e).
func plan_depuis_ecran(ecran: Vector2) -> Vector2:
	return Repere.plan_depuis_carte(_carte_depuis_ecran(ecran))


## 0.18.0 : transformation carte (Repere.point_carte, m) → écran (px du contrôle) de la vue en cours.
func vue_ecran() -> Transform2D:
	return _vue()


## 0.18.0 : point de l'écran (px du contrôle) d'un point (n, e) du plan de calcul.
func ecran_depuis_plan(n: float, e: float) -> Vector2:
	return _vue() * Repere.point_carte(n, e)


## 0.19.0 : échelle de la vue (px par m).
func echelle_px_par_m() -> float:
	return _echelle


## J11c : chargeur de la carte en tuiles (poste/carte_tuiles.gd) dont les tuiles prêtes se dessinent sur le fond ; ses
## changements redessinent le fond. null : vue d'ensemble seule (comportement d'avant).
func regler_tuiles(chargeur: Node) -> void:
	if _tuiles != null and _tuiles.is_connected("tuiles_changees", _fond.queue_redraw):
		_tuiles.disconnect("tuiles_changees", _fond.queue_redraw)
	_tuiles = chargeur
	if chargeur != null:
		chargeur.connect("tuiles_changees", _fond.queue_redraw)
	_fond.queue_redraw()


## J11c : rectangle de la vue dans le repère de la carte (point_carte, m).
func rect_vue_carte() -> Rect2:
	var boite := Rect2(_carte_depuis_ecran(Vector2.ZERO), Vector2.ZERO)    # vue tournée : boîte des quatre coins
	for coin: Vector2 in [Vector2(size.x, 0.0), size, Vector2(0.0, size.y)]:
		boite = boite.expand(_carte_depuis_ecran(coin))
	return boite


## J11c : position (n, e) du navire joué dans un Vector2 (x = n, y = e) ; NAN sans pose connue.
func position_navire_plan() -> Vector2:
	return Vector2(_pose.n, _pose.e) if _pose != null else Vector2(NAN, NAN)


## J11c : vrai si la carte dessine son fond (eau, terres) : ni masquée sous la passerelle 3D, ni sous la carte S-57.
func dessine_le_fond() -> bool:
	return _fond.visible and not fond_externe_actif


## 0.19.0 : couche de fond externe (carte marine S-57 du poste instructeur), sous le fond de la carte.
func regler_fond_externe(couche: Control) -> void:
	fond_externe = couche
	couche.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(couche)
	couche.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	move_child(couche, 0)


## 0.18.0 : couche dessinée par le poste (plein cadre, souris ignorée), entre le fond et le dessus : sous les navires,
## au-dessus des terres et des balises.
func ajouter_couche(couche: Control) -> void:
	couche.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(couche)
	couche.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	move_child(couche, _dessus.get_index())


## Vrai si la vue suit le navire.
func est_suivi() -> bool:
	return _suivi


## Touche du suivi en vigueur (table des touches du poste) : rappel sous la flèche du Nord.
func regler_touche_suivi(touche: String) -> void:
	if touche != touche_suivi:
		touche_suivi = touche
		_fond.queue_redraw()


## Suivi du navire : basculé (touche C) ; en l'activant, la vue se recentre sur le navire.
func basculer_suivi() -> void:
	_suivi = not _suivi
	if _suivi and _pose != null:
		_centre = Repere.point_carte(_pose.n, _pose.e)
	_changer_vue()


## Vue de toute l'emprise de la zone, dans la partie libre de la carte (au-dessus d'une incrustation : voir
## regler_marge_basse) ; le suivi s'arrête.
func voir_zone() -> void:
	if _zone == null:
		return
	if size.x < 10.0 or size.y < 10.0:
		_cadrer_zone_au_redimensionnement = true
		return
	_suivi = false
	_regler_echelle(_echelle_zone())
	_centre = Repere.point_carte(0.5 * (_zone.n_min + _zone.n_max), 0.5 * (_zone.e_min + _zone.e_max))
	_changer_vue()


## Échelle (px par m) où toute l'emprise de la zone tient dans la partie libre de la carte, avec 3 % de marge de
## chaque côté ; INF sans zone ou carte encore sans taille.
func _echelle_zone() -> float:
	if _zone == null or size.x < 10.0 or size.y - _marge_basse < 10.0:
		return INF
	var largeur := _zone.e_max - _zone.e_min
	var hauteur := _zone.n_max - _zone.n_min
	return 0.94 * minf(size.x / largeur, (size.y - _marge_basse) / hauteur)


## Zoom d'un facteur (> 1 : rapproche) autour du centre de la vue (du navire s'il est suivi).
func zoomer(facteur: float) -> void:
	_zoomer_autour(facteur, _point_central())


## Largeur visible de la carte (m).
func largeur_visible() -> float:
	return _largeur_vue() / _echelle


## Hauteur (px) du bas de la carte couverte par une incrustation (pupitre vu du haut ; 0 : aucune), posée par le
## poste : le centre de la vue monte au milieu de la partie libre, où le navire suivi reste visible avec ses
## silhouettes. En vue libre, la carte ne bouge pas à l'écran.
func regler_marge_basse(hauteur: float) -> void:
	hauteur = clampf(hauteur, 0.0, maxf(size.y - 1.0, 0.0))
	if absf(hauteur - _marge_basse) < 0.5:
		return
	var avant := _point_central()
	_marge_basse = hauteur
	if not _suivi:
		_centre += (_point_central() - avant).rotated(-_rotation_nord()) / _echelle
	elif _pose != null:
		_centre = Repere.point_carte(_pose.n, _pose.e)
	_changer_vue()


# --- Souris ------------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouse and intercepteur_souris.is_valid() and intercepteur_souris.call(event):
		accept_event()                             # 0.18.0 : pris par le poste (éditeur de route)
		return
	if event is InputEventMouseButton:
		var bouton := event as InputEventMouseButton
		match bouton.button_index:
			MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
				if bouton.pressed:
					var crans := bouton.factor if bouton.factor > 0.0 else 1.0
					var sens := 1.0 if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0
					_zoomer_autour(pow(FACTEUR_ZOOM, sens * crans), bouton.position)
			MOUSE_BUTTON_LEFT when glisser_gauche:
				_glisser = bouton.pressed
				_dernier_glisser = bouton.position
				mouse_default_cursor_shape = Control.CURSOR_DRAG if _glisser else Control.CURSOR_CROSS
			MOUSE_BUTTON_LEFT:
				if bouton.pressed:
					var point := Repere.plan_depuis_carte(_carte_depuis_ecran(bouton.position))
					clic_carte.emit(point.x, point.y)
			MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE:
				_glisser = bouton.pressed
				_dernier_glisser = bouton.position
				mouse_default_cursor_shape = Control.CURSOR_DRAG if _glisser else Control.CURSOR_CROSS
			_:
				return
		accept_event()
	elif event is InputEventMouseMotion:
		var mouvement := event as InputEventMouseMotion
		if _glisser:
			_centre -= (mouvement.position - _dernier_glisser).rotated(-_rotation_nord()) / _echelle
			_dernier_glisser = mouvement.position
			_suivi = false
			_changer_vue()
		_curseur = mouvement.position
		_curseur_visible = true
		_dessus.queue_redraw()
		accept_event()
	elif event is InputEventMagnifyGesture:
		var pincement := event as InputEventMagnifyGesture
		_zoomer_autour(pincement.factor, pincement.position)
		accept_event()


func _notification(quoi: int) -> void:
	match quoi:
		NOTIFICATION_MOUSE_EXIT:
			_curseur_visible = false
			_dessus.queue_redraw()
		NOTIFICATION_RESIZED:
			if _cadrer_zone_au_redimensionnement and size.x >= 10.0 and size.y >= 10.0:
				_cadrer_zone_au_redimensionnement = false
				voir_zone()
			_changer_vue()


# --- Vue ---------------------------------------------------------------------------------------------

## Rotation de la vue (rad) : γ au centre de la vue, arrondi à 0,05° (Geo.rotation_nord_vrai, seule source, comme
## l'ECDIS) sur la carte S-57 ; nulle sur la carte de situation (Nord grille en haut, fond hérité inchangé). Le centre est
## (e, −n) dans le plan de calcul, donc (x, y) du Lambert Manche = (centre.x, −centre.y).
func _rotation_nord() -> float:
	return Geo.rotation_nord_vrai(_centre.x, -_centre.y) if fond_externe_actif else 0.0


## Transformation carte (m) → écran (px du contrôle).
func _vue() -> Transform2D:
	return Transform2D(_rotation_nord(), Vector2(_echelle, _echelle), 0.0, _point_central()) * Transform2D(0.0, -_centre)


## Point de l'écran (px du contrôle) où se dessine le centre de la vue : milieu de la partie libre de la carte.
func _point_central() -> Vector2:
	return Vector2(size.x * 0.5, (size.y - _marge_basse) * 0.5)


func _carte_depuis_ecran(ecran: Vector2) -> Vector2:
	return (ecran - _point_central()).rotated(-_rotation_nord()) / _echelle + _centre


func _largeur_vue() -> float:
	return size.x if size.x >= 10.0 else 1200.0


## Échelle bornée : de LARGEUR_MIN à LARGEUR_MAX visibles en largeur, et toujours assez loin pour voir toute la zone
## (voir_zone : une emprise plus grande que LARGEUR_MAX, ou une partie libre réduite par le pupitre).
func _regler_echelle(echelle: float) -> void:
	var largeur := _largeur_vue()
	_echelle = clampf(echelle, minf(largeur / LARGEUR_MAX, _echelle_zone()), largeur / LARGEUR_MIN)


func _zoomer_autour(facteur: float, ecran: Vector2) -> void:
	if facteur <= 0.0:
		return
	if _suivi and _pose != null:
		ecran = _vue() * Repere.point_carte(_pose.n, _pose.e)
	var point := _carte_depuis_ecran(ecran)
	_regler_echelle(_echelle * facteur)
	_centre = point - (ecran - _point_central()).rotated(-_rotation_nord()) / _echelle
	_changer_vue()


func _changer_vue() -> void:
	_fond.queue_redraw()
	_dessus.queue_redraw()
	vue_changee.emit()


func _preparer_zone() -> void:
	_contours_terres.clear()
	_maillage_terres = null
	var sommets := PackedVector2Array()
	var indices := PackedInt32Array()
	for terre in _zone.terres:
		var contour := PackedVector2Array()
		for i in terre.n.size():
			contour.append(Repere.point_carte(terre.n[i], terre.e[i]))
		if not terre.triangles.is_empty():         # 0.19.0 : terre à trous, triangles de l'atelier de zones
			var base_trous := sommets.size()
			sommets.append_array(contour)
			for k in terre.trous_n.size():
				var trou := PackedVector2Array()
				for i in terre.trous_n[k].size():
					trou.append(Repere.point_carte(terre.trous_n[k][i], terre.trous_e[k][i]))
				sommets.append_array(trou)
				trou.append(trou[0])
				_contours_terres.append(trou)
			for indice in terre.triangles:
				indices.append(base_trous + indice)
			contour.append(contour[0])
			_contours_terres.append(contour)
			continue
		var triangles := Geometry2D.triangulate_polygon(contour)
		if triangles.is_empty():
			print("PHILEAS terre « %s » : polygone non triangulable (côtés croisés ?), seul son contour est dessiné"
					% terre.nom)
		else:
			var base := sommets.size()
			sommets.append_array(contour)
			for indice in triangles:
				indices.append(base + indice)
		contour.append(contour[0])
		_contours_terres.append(contour)
	if not indices.is_empty():
		var tableaux := []
		tableaux.resize(Mesh.ARRAY_MAX)
		tableaux[Mesh.ARRAY_VERTEX] = sommets
		tableaux[Mesh.ARRAY_INDEX] = indices
		_maillage_terres = ArrayMesh.new()
		_maillage_terres.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	_points_balises.clear()
	for balise in _zone.balises:
		_points_balises.append(Repere.point_carte(balise.n, balise.e))
	_batiments.clear()
	_ouvrages.clear()
	if _zone.decor != null:
		for volume in _zone.decor.batiments:
			var polygone := PackedVector2Array()
			for i in volume.n.size():
				polygone.append(Repere.point_carte(volume.n[i], volume.e[i]))
			_batiments.append(polygone)
		for volume in _zone.decor.ouvrages:
			var ligne := PackedVector2Array()
			for i in volume.n.size():
				ligne.append(Repere.point_carte(volume.n[i], volume.e[i]))
			_ouvrages.append(ligne)
	_maillage_teintes = null
	_isobathes = PackedVector2Array()
	_blocs_isobathes.clear()
	_contours_chenaux.clear()
	var b := _zone.bathymetrie
	if b != null:
		_maillage_teintes = BathymetrieCarte.maillage_teintes(b)
		for niveau in b.isobathes:
			_isobathes.append_array(BathymetrieCarte.isobathe(b, niveau))
		_blocs_isobathes.clear()
		for k in range(0, _isobathes.size() - 1, 2):
			var milieu := (_isobathes[k] + _isobathes[k + 1]) * 0.5
			var cle := Vector2i(floori(milieu.x / BLOC_ISOBATHES), floori(milieu.y / BLOC_ISOBATHES))
			var bloc: PackedVector2Array = _blocs_isobathes.get(cle, PackedVector2Array())
			bloc.append(_isobathes[k])
			bloc.append(_isobathes[k + 1])
			_blocs_isobathes[cle] = bloc
		for chenal in b.chenaux:
			_contours_chenaux.append(BathymetrieCarte.contour_chenal(chenal))


# --- Couche du fond ----------------------------------------------------------------------------------

func _dessiner_fond() -> void:
	var c := _fond
	var ecran := Rect2(Vector2.ZERO, size)
	var vue := _vue()
	if fond_externe_actif:                         # 0.19.0 : la carte S-57 porte l'eau, les terres et le balisage
		_dessiner_echelle(c)
		_dessiner_nord(c)
		return
	if _zone == null:
		c.draw_rect(ecran, Habillage.EAU)
		_dessiner_quadrillage(c, vue)
		return
	c.draw_rect(ecran, Habillage.HORS_EMPRISE)
	var coin := vue * Repere.point_carte(_zone.n_max, _zone.e_min)
	var oppose := vue * Repere.point_carte(_zone.n_min, _zone.e_max)
	var emprise := Rect2(coin, oppose - coin)
	var eau := emprise.intersection(ecran.grow(2.0))
	if eau.has_area():
		c.draw_rect(eau, Habillage.EAU)
	# J11c : tuiles prêtes dans la vue ; si elles la couvrent, la vue d'ensemble n'est pas dessinée dessous.
	var vue_carte := rect_vue_carte()
	var tuiles: Array = []
	var couvert := false
	if _tuiles != null and _tuiles.call("actif") and largeur_visible() <= LARGEUR_TUILES_MAX:
		tuiles = _tuiles.call("tuiles_dans", vue_carte)
		couvert = not tuiles.is_empty() and bool(_tuiles.call("couvre", vue_carte))
	if not couvert:
		_dessiner_bathymetrie(c, vue, tuiles)
		_dessiner_quadrillage(c, vue)
		if _maillage_terres != null:
			c.draw_mesh(_maillage_terres, null, vue, Habillage.TERRE)
		for contour in _contours_terres:
			c.draw_polyline(vue * contour, Habillage.COTE, TRAIT, true)
	if not tuiles.is_empty() and largeur_visible() <= LARGEUR_TUILES_MAX:
		_dessiner_tuiles(c, vue, tuiles)
	_dessiner_bord_emprise(c, emprise)
	_dessiner_decor(c, vue)
	_dessiner_balises(c, vue)
	_dessiner_echelle(c)
	_dessiner_nord(c)


## Bathymétrie (J5) : teintes, isobathes, chenaux, sondes ; rien pour une zone sans bathymétrie. J11c : les sondes
## de la vue d'ensemble ne sont pas écrites dans les tuiles prêtes `tuiles` (celles des tuiles le sont).
func _dessiner_bathymetrie(c: CanvasItem, vue: Transform2D, tuiles: Array = []) -> void:
	var b := _zone.bathymetrie
	if b == null:
		return
	if _maillage_teintes != null:
		c.draw_mesh(_maillage_teintes, null, vue)
	if not _isobathes.is_empty():
		# J11c : blocs de la vue seulement (grandes zones).
		var vue_carte := rect_vue_carte().grow(BLOC_ISOBATHES * 0.5)
		var segments := PackedVector2Array()
		for i in range(floori(vue_carte.position.x / BLOC_ISOBATHES), floori(vue_carte.end.x / BLOC_ISOBATHES) + 1):
			for j in range(floori(vue_carte.position.y / BLOC_ISOBATHES), floori(vue_carte.end.y / BLOC_ISOBATHES) + 1):
				segments.append_array(_blocs_isobathes.get(Vector2i(i, j), PackedVector2Array()))
		if not segments.is_empty():
			c.draw_multiline(vue * segments, BathymetrieCarte.COULEUR_ISOBATHE, TRAIT_FIN, true)
	if tuiles.is_empty():
		for contour in _contours_chenaux:
			c.draw_polyline(vue * contour, BathymetrieCarte.COULEUR_CHENAL, TRAIT_FIN, true)
	_dessiner_sondes(c, vue, b, tuiles)


## J11c : tuiles prêtes de la carte (carte_tuiles.gd), sur la vue d'ensemble : eau du carré de la tuile, teintes,
## isobathes, sondes, quadrillage borné au carré, terres, trait de côte ; bâtiments et ouvrages des tuiles quand la vue
## d'ensemble n'en a pas (allégée) ; contours des chenaux de la vue d'ensemble par-dessus.
func _dessiner_tuiles(c: CanvasItem, vue: Transform2D, tuiles: Array) -> void:
	var ecran := Rect2(Vector2.ZERO, size)
	for t: Variant in tuiles:
		var carre := Rect2(vue * t.rect.position, t.rect.size * _echelle).intersection(ecran.grow(2.0))
		if carre.has_area():
			c.draw_rect(carre, Habillage.EAU)
		if t.teintes != null:
			c.draw_mesh(t.teintes, null, vue)
	var isobathes := PackedVector2Array()
	for t: Variant in tuiles:
		isobathes.append_array(t.isobathes)
	if not isobathes.is_empty():
		c.draw_multiline(vue * isobathes, BathymetrieCarte.COULEUR_ISOBATHE, TRAIT_FIN, true)
	for t: Variant in tuiles:
		if t.bathymetrie != null:
			_dessiner_sondes_tuile(c, vue, t)
		_dessiner_quadrillage(c, vue, Rect2(vue * t.rect.position, t.rect.size * _echelle))
	for t: Variant in tuiles:
		if t.terres != null:
			c.draw_mesh(t.terres, null, vue, Habillage.TERRE)
	var cotes := PackedVector2Array()
	for t: Variant in tuiles:
		cotes.append_array(t.cotes)
	if not cotes.is_empty():
		c.draw_multiline(vue * cotes, Habillage.COTE, TRAIT, true)
	var decor := _zone.decor
	if decor == null or decor.batiments.is_empty():
		var bords := PackedVector2Array()
		for t: Variant in tuiles:
			if t.batiments != null:
				c.draw_mesh(t.batiments, null, vue, COULEUR_BATIMENT)
			bords.append_array(t.bords_batiments)
		if not bords.is_empty() and _echelle >= ECHELLE_BORDS_BATIMENTS:   # liseré antialiasé, comme bordure()
			c.draw_multiline(vue * bords, COULEUR_BATIMENT, TRAIT_FIN, true)
	if decor == null or decor.ouvrages.is_empty():
		var proche := largeur_visible() <= 8000.0
		for t: Variant in tuiles:
			for ligne: PackedVector2Array in t.ouvrages:
				c.draw_polyline(vue * ligne, COULEUR_OUVRAGE, TRAIT if proche else TRAIT_FIN, true)
	for contour in _contours_chenaux:
		c.draw_polyline(vue * contour, BathymetrieCarte.COULEUR_CHENAL, TRAIT_FIN, true)


## J11c : sondes de la grille d'une tuile, alignées sur la grille de toute la zone (rang global multiple du pas des
## sondes) ; la rangée et la colonne du bord haut et droit appartiennent à la tuile voisine.
func _dessiner_sondes_tuile(c: CanvasItem, vue: Transform2D, t: Variant) -> void:
	var b: Protocole.Bathymetrie = t.bathymetrie
	var pas := BathymetrieCarte.pas_sondes(b, _echelle)
	var haut_gauche := _carte_depuis_ecran(Vector2.ZERO)
	var bas_droite := _carte_depuis_ecran(size)
	var i_min := maxi(0, floori((-bas_droite.y - b.n_min) / b.pas))
	var i_max := mini(b.lignes - 2, ceili((-haut_gauche.y - b.n_min) / b.pas))
	var j_min := maxi(0, floori((haut_gauche.x - b.e_min) / b.pas))
	var j_max := mini(b.colonnes - 2, ceili((bas_droite.x - b.e_min) / b.pas))
	if i_max < i_min or j_max < j_min or float(i_max - i_min) / pas * float(j_max - j_min) / pas > 2000.0:
		return
	var police := get_theme_default_font()
	var taille := Habillage.TAILLE_CARTE - 1
	var i0 := i_min + posmod(-(t.rang_n + i_min), pas)
	var j0 := j_min + posmod(-(t.rang_e + j_min), pas)
	for i in range(i0, i_max + 1, pas):
		for j in range(j0, j_max + 1, pas):
			var texte := BathymetrieCarte.texte_sonde(b.cote(i, j))
			var p := vue * Repere.point_carte(b.n_min + i * b.pas, b.e_min + j * b.pas)
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
			c.draw_string(police, Vector2(p.x - largeur * 0.5, p.y + taille * 0.35), texte, HORIZONTAL_ALIGNMENT_LEFT,
					-1, taille, BathymetrieCarte.COULEUR_SONDE)


## Sondes de la grille visibles, une toutes les `pas_sondes` mailles (au moins ECART_SONDES px d'écart) ; J11c : pas
## dans les tuiles prêtes `tuiles`.
func _dessiner_sondes(c: CanvasItem, vue: Transform2D, b: Protocole.Bathymetrie, tuiles: Array = []) -> void:
	var pas := BathymetrieCarte.pas_sondes(b, _echelle)
	var haut_gauche := _carte_depuis_ecran(Vector2.ZERO)     # (e, −n) du coin haut gauche
	var bas_droite := _carte_depuis_ecran(size)
	var i_min := maxi(0, floori((-bas_droite.y - b.n_min) / b.pas))
	var i_max := mini(b.lignes - 1, ceili((-haut_gauche.y - b.n_min) / b.pas))
	var j_min := maxi(0, floori((haut_gauche.x - b.e_min) / b.pas))
	var j_max := mini(b.colonnes - 1, ceili((bas_droite.x - b.e_min) / b.pas))
	if (i_max - i_min) / pas * (j_max - j_min) / pas > 2000:
		return   # trop de sondes pour la vue (sécurité ; ECART_SONDES l'empêche déjà)
	var police := get_theme_default_font()
	var taille := Habillage.TAILLE_CARTE - 1
	for i in range(i_min - i_min % pas, i_max + 1, pas):
		for j in range(j_min - j_min % pas, j_max + 1, pas):
			if i < 0 or j < 0:
				continue
			var point := Repere.point_carte(b.n_min + i * b.pas, b.e_min + j * b.pas)
			if not tuiles.is_empty() and tuiles.any(func(t: Variant) -> bool: return t.rect.has_point(point)):
				continue                                 # J11c : sonde de la tuile
			var texte := BathymetrieCarte.texte_sonde(b.cote(i, j))
			var p := vue * point
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
			c.draw_string(police, Vector2(p.x - largeur * 0.5, p.y + taille * 0.35), texte, HORIZONTAL_ALIGNMENT_LEFT,
					-1, taille, BathymetrieCarte.COULEUR_SONDE)


func _pas_quadrillage() -> int:
	for i in PAS_QUADRILLAGE.size():
		if PAS_QUADRILLAGE[i] * _echelle >= ECART_QUADRILLAGE_MIN:
			return i
	return PAS_QUADRILLAGE.size() - 1


## Quadrillage de la vue ; J11c : borné au rectangle `cadre` de l'écran s'il en a un (carré d'une tuile).
func _dessiner_quadrillage(c: CanvasItem, vue: Transform2D, cadre := Rect2()) -> void:
	var pas := PAS_QUADRILLAGE[_pas_quadrillage()]
	var borne := Rect2(Vector2.ZERO, size)
	if cadre.has_area():
		borne = borne.intersection(cadre)
		if not borne.has_area():
			return
	var haut_gauche := _carte_depuis_ecran(borne.position)
	var bas_droite := _carte_depuis_ecran(borne.end)
	var segments := PackedVector2Array()
	var k := ceili(haut_gauche.x / pas)
	while k * pas <= bas_droite.x:
		var x := _net((vue * Vector2(k * pas, 0.0)).x)
		segments.append(Vector2(x, borne.position.y))
		segments.append(Vector2(x, borne.end.y))
		k += 1
	k = ceili(haut_gauche.y / pas)
	while k * pas <= bas_droite.y:
		var y := _net((vue * Vector2(0.0, k * pas)).y)
		segments.append(Vector2(borne.position.x, y))
		segments.append(Vector2(borne.end.x, y))
		k += 1
	if not segments.is_empty():
		c.draw_multiline(segments, Habillage.QUADRILLAGE, TRAIT_FIN, true)


## Bord de l'emprise en tirets, limité à la vue (le rectangle peut être bien plus grand que l'écran).
func _dessiner_bord_emprise(c: CanvasItem, emprise: Rect2) -> void:
	var marge := 4.0
	var gauche := maxf(emprise.position.x, -marge)
	var droite := minf(emprise.end.x, size.x + marge)
	var haut := maxf(emprise.position.y, -marge)
	var bas := minf(emprise.end.y, size.y + marge)
	if gauche > droite or haut > bas:
		return
	for y: float in [emprise.position.y, emprise.end.y]:
		if y >= -marge and y <= size.y + marge:
			c.draw_dashed_line(Vector2(gauche, _net(y)), Vector2(droite, _net(y)), Habillage.BORD_EMPRISE, TRAIT_FIN, 6.0,
					true, true)
	for x: float in [emprise.position.x, emprise.end.x]:
		if x >= -marge and x <= size.x + marge:
			c.draw_dashed_line(Vector2(_net(x), haut), Vector2(_net(x), bas), Habillage.BORD_EMPRISE, TRAIT_FIN, 6.0,
					true, true)


func _dessiner_balises(c: CanvasItem, vue: Transform2D) -> void:
	var visible := Rect2(Vector2.ZERO, size).grow(24.0)
	var police := get_theme_default_font()
	var places := {}                              # J11c : places prises, rangées par cases de CASE_PLACES px
	var a_nommer: Array[int] = []
	var lot := LotDessin.new()                     # J11c : symboles tracés en quelques appels
	for i in _points_balises.size():
		var p := vue * _points_balises[i]
		if visible.has_point(p):
			_dessiner_balise(lot, p.round(), _zone.balises[i].genre)   # 0.18.0 : symbole calé sur les pixels (net)
			_prendre_place(places, Rect2(p.x - 6.0, p.y - 28.0, 12.0, 30.0))
			a_nommer.append(i)
	lot.vider(c)
	for i in a_nommer:
		var p := vue * _points_balises[i]
		var nom := _zone.balises[i].nom
		var taille := police.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE)
		var d := maxf(9.0, CarteMarine.cadre_symbole(_zone.balises[i].genre, Vector2.ZERO).end.x + 2.0)   # comme la carte S-57
		var cadre := Rect2(p.x + d, p.y - 12.0 - taille.y * 0.5, taille.x, taille.y)
		if cadre.end.x > size.x - 4.0:
			cadre.position.x = p.x - d - taille.x   # près du bord droit : nom à gauche du symbole
		if not _place_prise(places, cadre):
			c.draw_string(police, Vector2(cadre.position.x, cadre.position.y + taille.y * 0.8), nom,
					HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE, Habillage.TEXTE_CARTE)
			_prendre_place(places, cadre)


## J11c : places prises par les symboles et les noms, rangées par cases (le test ne parcourt que les cases voisines).
const CASE_PLACES := 32.0


static func _cases(cadre: Rect2) -> Array[Vector2i]:
	var cases: Array[Vector2i] = []
	for i in range(floori(cadre.position.x / CASE_PLACES), floori(cadre.end.x / CASE_PLACES) + 1):
		for j in range(floori(cadre.position.y / CASE_PLACES), floori(cadre.end.y / CASE_PLACES) + 1):
			cases.append(Vector2i(i, j))
	return cases


static func _prendre_place(places: Dictionary, cadre: Rect2) -> void:
	for cle in _cases(cadre):
		if not places.has(cle):
			places[cle] = []
		places[cle].append(cadre)


static func _place_prise(places: Dictionary, cadre: Rect2) -> bool:
	for cle in _cases(cadre):
		for autre: Rect2 in places.get(cle, []):
			if autre.intersects(cadre):
				return true
	return false


## Décor (J12a) : bâtiments, ouvrages, alignements, amers, feux (éclat et caractère quand la vue est assez proche).
func _dessiner_decor(c: CanvasItem, vue: Transform2D) -> void:
	var decor := _zone.decor
	if decor == null:
		return
	var proche := largeur_visible() <= 8000.0
	for polygone in _batiments:
		var points := vue * polygone
		if Geometry2D.triangulate_polygon(points).size() > 0:
			c.draw_colored_polygon(points, COULEUR_BATIMENT)
			bordure(c, points, COULEUR_BATIMENT)
	for ligne in _ouvrages:
		if ligne.size() >= 2:
			c.draw_polyline(vue * ligne, COULEUR_OUVRAGE, TRAIT if proche else TRAIT_FIN, true)
	for alignement in decor.alignements:
		var avant := decor.feu(alignement.avant)
		if avant == null:
			continue
		# Route vers les feux au relèvement vrai `direction` : on trace vers le large (direction opposée), en grille.
		var grille := alignement.direction - _gamma
		var depart := Repere.point_carte(avant.n, avant.e)
		var bout := Repere.point_carte(avant.n - LONGUEUR_ALIGNEMENT * cos(grille), avant.e - LONGUEUR_ALIGNEMENT * sin(grille))
		c.draw_dashed_line(vue * depart, vue * bout, COULEUR_FEU, TRAIT_FIN, 10.0, true, true)
	var police := get_theme_default_font()
	for amer in decor.amers:
		var p := vue * Repere.point_carte(amer.n, amer.e)
		c.draw_circle(p, 3.5, COULEUR_AMER, false, TRAIT, true)
		c.draw_circle(p, 1.2, COULEUR_AMER, true, -1.0, true)
		if proche:
			c.draw_string(police, p + Vector2(6.0, -4.0), amer.nom, HORIZONTAL_ALIGNMENT_LEFT, -1,
					Habillage.TAILLE_CARTE - 1, COULEUR_AMER)
	for feu in decor.feux:
		var p := vue * Repere.point_carte(feu.n, feu.e)
		# Éclat : goutte magenta issue du feu, inclinée comme sur les cartes marines.
		var pointe := p + Vector2(10.0, -14.0)
		var eclat := PackedVector2Array([p, p + Vector2(7.0, -15.0), pointe, p + Vector2(12.0, -8.0)])
		c.draw_colored_polygon(eclat, Color(COULEUR_FEU, 0.85))
		bordure(c, eclat, Color(COULEUR_FEU, 0.85))
		if proche and feu.balise.is_empty() and not feu.caractere.is_empty():
			c.draw_string(police, p + Vector2(14.0, 6.0), feu.caractere, HORIZONTAL_ALIGNMENT_LEFT, -1,
					Habillage.TAILLE_CARTE - 1, COULEUR_FEU)


## Symbole AISM (région A) d'une balise dont le pied est en `p` (px).
func _dessiner_balise(c: Object, p: Vector2, genre: String) -> void:
	var haut_corps := p.y - 15.0
	match genre:
		"laterale_babord":         # cylindre rouge
			var corps := Rect2(p.x - 4.5, p.y - 13.0, 9.0, 11.0)
			c.draw_rect(corps, Habillage.BALISE_ROUGE)
			c.draw_rect(corps, Habillage.BALISE_LISERE, false, TRAIT_FIN, true)
		"laterale_tribord":        # cône vert
			var cone := PackedVector2Array([Vector2(p.x, p.y - 15.0), Vector2(p.x + 5.5, p.y - 2.0), Vector2(p.x - 5.5, p.y - 2.0)])
			c.draw_colored_polygon(cone, Habillage.BALISE_VERTE)
			cone.append(cone[0])
			c.draw_polyline(cone, Habillage.BALISE_LISERE, TRAIT_FIN, true)
		"cardinale_nord":          # noir sur jaune ; deux cônes pointe en haut
			_pilier(c, p, [Habillage.BALISE_NOIRE, Habillage.BALISE_JAUNE])
			_voyant_cone(c, p.x, haut_corps - 12.0, true)
			_voyant_cone(c, p.x, haut_corps - 6.0, true)
		"cardinale_sud":           # jaune sur noir ; deux cônes pointe en bas
			_pilier(c, p, [Habillage.BALISE_JAUNE, Habillage.BALISE_NOIRE])
			_voyant_cone(c, p.x, haut_corps - 12.0, false)
			_voyant_cone(c, p.x, haut_corps - 6.0, false)
		"cardinale_est":           # noir, jaune, noir ; cônes opposés par la base
			_pilier(c, p, [Habillage.BALISE_NOIRE, Habillage.BALISE_JAUNE, Habillage.BALISE_NOIRE])
			_voyant_cone(c, p.x, haut_corps - 12.0, true)
			_voyant_cone(c, p.x, haut_corps - 6.0, false)
		"cardinale_ouest":         # jaune, noir, jaune ; cônes opposés par la pointe
			_pilier(c, p, [Habillage.BALISE_JAUNE, Habillage.BALISE_NOIRE, Habillage.BALISE_JAUNE])
			_voyant_cone(c, p.x, haut_corps - 12.0, false)
			_voyant_cone(c, p.x, haut_corps - 6.0, true)
		"danger_isole":            # noir, rouge, noir ; deux sphères noires
			_pilier(c, p, [Habillage.BALISE_NOIRE, Habillage.BALISE_ROUGE, Habillage.BALISE_NOIRE])
			_voyant_sphere(c, Vector2(p.x, haut_corps - 9.5), Habillage.BALISE_NOIRE)
			_voyant_sphere(c, Vector2(p.x, haut_corps - 3.5), Habillage.BALISE_NOIRE)
		"eaux_saines":             # bandes verticales rouges et blanches ; sphère rouge
			var corps := Rect2(p.x - 3.5, haut_corps, 7.0, 13.0)
			c.draw_rect(Rect2(corps.position, Vector2(3.5, corps.size.y)), Habillage.BALISE_ROUGE)
			c.draw_rect(Rect2(corps.position + Vector2(3.5, 0.0), Vector2(3.5, corps.size.y)), Habillage.BALISE_BLANCHE)
			c.draw_rect(corps, Habillage.BALISE_LISERE, false, TRAIT_FIN, true)
			_voyant_sphere(c, Vector2(p.x, haut_corps - 3.5), Habillage.BALISE_ROUGE)
		"speciale":                # jaune ; croix de Saint-André jaune
			_pilier(c, p, [Habillage.BALISE_JAUNE])
			var centre := Vector2(p.x, haut_corps - 5.0)
			c.draw_line(centre + Vector2(-3.5, -3.5), centre + Vector2(3.5, 3.5), Habillage.BALISE_JAUNE, TRAIT_FORT, true)
			c.draw_line(centre + Vector2(-3.5, 3.5), centre + Vector2(3.5, -3.5), Habillage.BALISE_JAUNE, TRAIT_FORT, true)
		"bateau_feu":              # coque rouge et mât (NGA Pub 114 : « Red hull, light tower amidships »)
			var coque := PackedVector2Array([Vector2(p.x - 7.0, p.y - 2.0), Vector2(p.x - 10.0, p.y - 7.0),
					Vector2(p.x + 10.0, p.y - 7.0), Vector2(p.x + 7.0, p.y - 2.0)])
			c.draw_colored_polygon(coque, Habillage.BALISE_ROUGE)
			c.draw_polyline(coque + PackedVector2Array([coque[0]]), Habillage.BALISE_LISERE, TRAIT_FIN, true)
			c.draw_line(Vector2(p.x, p.y - 7.0), Vector2(p.x, p.y - 15.0), Habillage.BALISE_LISERE, TRAIT, true)
		_:                         # genre inconnu (version future du protocole) : cercle neutre
			c.draw_arc(Vector2(p.x, p.y - 8.0), 5.0, 0.0, TAU, 24, Habillage.BALISE_LISERE, TRAIT, true)
	c.draw_circle(p, 2.0, Habillage.BALISE_LISERE, true, -1.0, true)


## Corps de balise en bandes horizontales (de haut en bas), au-dessus du pied `p`.
func _pilier(c: Object, p: Vector2, bandes: Array[Color]) -> void:
	var corps := Rect2(p.x - 3.5, p.y - 15.0, 7.0, 13.0)
	var hauteur := corps.size.y / bandes.size()
	for i in bandes.size():
		c.draw_rect(Rect2(corps.position.x, corps.position.y + i * hauteur, corps.size.x, hauteur), bandes[i])
	c.draw_rect(corps, Habillage.BALISE_LISERE, false, TRAIT_FIN, true)


## Voyant conique noir (bordé de gris clair) entre y_haut et y_haut + 5 px.
func _voyant_cone(c: Object, x: float, y_haut: float, pointe_en_haut: bool) -> void:
	var y_bas := y_haut + 5.0
	var cone := PackedVector2Array([Vector2(x, y_haut), Vector2(x + 3.5, y_bas), Vector2(x - 3.5, y_bas)]) \
			if pointe_en_haut else PackedVector2Array([Vector2(x - 3.5, y_haut), Vector2(x + 3.5, y_haut), Vector2(x, y_bas)])
	c.draw_colored_polygon(cone, Habillage.BALISE_NOIRE)
	cone.append(cone[0])
	c.draw_polyline(cone, Habillage.BALISE_LISERE, TRAIT_FIN, true)


func _voyant_sphere(c: Object, centre: Vector2, couleur: Color) -> void:
	c.draw_circle(centre, 2.6, couleur, true, -1.0, true)
	c.draw_arc(centre, 2.6, 0.0, TAU, 16, Habillage.BALISE_LISERE, TRAIT_FIN, true)


## Échelle graphique (en bas à gauche), du pas du quadrillage. Sa longueur reste sous 2,5 fois
## ECART_QUADRILLAGE_MIN (rapport des pas voisins), son fond sous 16 + 225 + 8 = 249 px de large : les mentions
## de source (Attributions de poste.tscn, en bas à droite) commencent à 264 px du bord gauche de la carte et
## passent à la ligne plutôt que de la chevaucher quand la carte est étroite (deux panneaux ouverts) ; plus étroite
## encore (0.6.0, petite fenêtre), le poste les place sur toute la largeur au-dessus d'elle (Poste._placer_attributions).
func _dessiner_echelle(c: CanvasItem) -> void:
	var indice := _pas_quadrillage()
	var pas := PAS_QUADRILLAGE[indice]
	var texte := NOMS_QUADRILLAGE[indice]
	if metres_sous_dixieme and pas < 0.1 * Unites.METRES_PAR_MILLE:
		for metres: float in [10.0, 20.0, 50.0, 100.0]:      # longueur ronde en mètres, assez longue pour se lire
			pas = metres
			if metres * _echelle >= ECART_QUADRILLAGE_MIN:
				break
		texte = "%d m" % roundi(pas)
	var longueur := pas * _echelle
	var origine := Vector2(16.5 + (MARGE_COTES_S57 if fond_externe_actif else 0.0), _net(size.y - 16.0))
	var fin := origine + Vector2(roundf(longueur), 0.0)
	c.draw_rect(Rect2(origine - Vector2(8.5, 28.5), Vector2(longueur + 16.0, 36.0)), Habillage.FOND_ETIQUETTE)
	c.draw_line(origine, fin, Habillage.TEXTE_CARTE, TRAIT_FORT, true)
	c.draw_line(origine + Vector2(0.0, -6.0), origine + Vector2(0.0, 2.0), Habillage.TEXTE_CARTE, TRAIT_FIN, true)
	c.draw_line(fin + Vector2(0.0, -6.0), fin + Vector2(0.0, 2.0), Habillage.TEXTE_CARTE, TRAIT_FIN, true)
	var police := get_theme_default_font()
	var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE).x
	c.draw_string(police, Vector2(origine.x + (longueur - largeur) * 0.5, origine.y - 10.0), texte,
			HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE, Habillage.TEXTE_CARTE)


## Flèche du Nord (en haut à gauche), convergence des méridiens et mode de la vue : Nord grille sur la carte de situation,
## Nord vrai (rotation γ) sur la carte S-57, où la flèche est droite (l'arrondi à 0,05° et l'écart au centre ≤ 0,15° sous 24 M).
func _dessiner_nord(c: CanvasItem) -> void:
	c.draw_set_transform(Vector2(MARGE_COTES_S57 if fond_externe_actif else 0.0, 0.0))
	var pointe := Vector2(26.0, 14.0)
	c.draw_colored_polygon(PackedVector2Array([pointe, Vector2(19.0, 38.0), Vector2(26.0, 32.0)]), Habillage.TEXTE_CARTE)
	c.draw_polyline(PackedVector2Array([pointe, Vector2(33.0, 38.0), Vector2(26.0, 32.0), Vector2(19.0, 38.0), pointe]),
			Habillage.TEXTE_CARTE, TRAIT_FIN, true)
	var police := get_theme_default_font()
	var lignes := PackedStringArray(["N vrai" if fond_externe_actif else "N grille"])
	if _etat_joue != null:
		var gamma := rad_to_deg(_gamma)
		lignes.append("γ %s%s°" % ["+" if gamma > 0.0005 else "", Unites.nombre(gamma, 3)])
	if touche_suivi.is_empty():
		lignes.append("Suivi du navire" if _suivi else "Vue libre")
	else:
		lignes.append("Suivi du navire (%s)" % touche_suivi if _suivi else "Vue libre — %s : suivre" % touche_suivi)
	if fond_externe_actif:                         # 0.19.0 : lisible sur la carte S-57
		var largeur := 0.0
		for ligne in lignes:
			largeur = maxf(largeur, police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1,
					Habillage.TAILLE_CARTE).x)
		c.draw_rect(Rect2(Vector2(14.0, 10.0), Vector2(largeur + 34.0, 15.0 * lignes.size() + 18.0)),
				Habillage.FOND_ETIQUETTE)
		c.draw_colored_polygon(PackedVector2Array([pointe, Vector2(19.0, 38.0), Vector2(26.0, 32.0)]),
				Habillage.TEXTE_CARTE)
		c.draw_polyline(PackedVector2Array([pointe, Vector2(33.0, 38.0), Vector2(26.0, 32.0), Vector2(19.0, 38.0),
				pointe]), Habillage.TEXTE_CARTE, TRAIT_FIN, true)
	for i in lignes.size():
		c.draw_string(police, Vector2(42.0, 24.0 + i * 15.0), lignes[i], HORIZONTAL_ALIGNMENT_LEFT, -1,
				Habillage.TAILLE_CARTE, Habillage.TEXTE_CARTE)
	c.draw_set_transform(Vector2.ZERO)


# --- Couche du dessus ---------------------------------------------------------------------------------

func _dessiner_dessus() -> void:
	var c := _dessus
	var vue := _vue()
	for autre in _autres:
		var couleur := Habillage.ALERTE if autre.fige() else couleur_autres_navires
		var description_autre := _navires.navire(autre.nom) if _navires != null else null
		_dessiner_coque(c, vue, description_autre, autre.n, autre.e, autre.cap_grille, couleur, Color(couleur, 0.15))
		_dessiner_marques(c, vue, autre, description_autre)
	_silhouettes_dessinees.clear()
	_fin_courbe_dessinee = Vector2(INF, INF)
	if _pose == null:
		_ecran_dessine = Vector2(INF, INF)
		_cap_dessine = INF
		return
	var o := vue * Repere.point_carte(_pose.n, _pose.e)
	_dessiner_sillage(c, vue, o)
	var description := _navires.navire(_navire_joue) if _navires != null else null
	_dessiner_silhouettes(c, vue, description)
	# Ligne de cap jusqu'au bord de la vue.
	var direction := vue.basis_xform(Repere.point_carte(cos(_pose.cap_grille), sin(_pose.cap_grille))).normalized()
	c.draw_line(o, o + direction * (size.length() + o.distance_to(size * 0.5)), Habillage.LIGNE_CAP, TRAIT_FIN, true)
	if _etat_joue != null:
		_vecteur_dessine = _vecteur_fond_ecran(_etat_joue, _pose.cap_grille)
		_dessiner_vecteur(c, o, _vecteur_dessine, TRAIT_FORT)
		_dessiner_vecteur_courbe(c, vue)
	_dessiner_coque(c, vue, description, _pose.n, _pose.e, _pose.cap_grille, Habillage.NAVIRE, Habillage.NAVIRE_REMPLISSAGE,
			TRAIT_FORT)
	c.draw_circle(o, 1.8, Habillage.NAVIRE, true, -1.0, true)
	_ecran_dessine = o
	_cap_dessine = _pose.cap_grille
	if _curseur_visible:
		_dessiner_curseur(c, vue, o)


func _dessiner_sillage(c: CanvasItem, vue: Transform2D, o: Vector2) -> void:
	if _sillage.is_empty():
		return
	var points := vue * _sillage
	var trace := points.duplicate()
	trace.append(o)
	c.draw_polyline(trace, Color(Habillage.SILLAGE, 0.45), TRAIT_FIN, true)
	var visible := Rect2(Vector2.ZERO, size).grow(4.0)
	var precedent := Vector2(INF, INF)
	for p in points:
		if visible.has_point(p) and p.distance_to(precedent) >= 5.0:
			c.draw_circle(p, 1.5, Habillage.SILLAGE, true, -1.0, true)
			precedent = p


## Vecteur vitesse fond de DUREE_VECTEUR s, à l'écran (px), pour le cap grille dessiné.
func _vecteur_fond_ecran(etat: Protocole.EtatNavire, cap_grille: float) -> Vector2:
	if not is_finite(etat.u) or not is_finite(etat.v) or not is_finite(cap_grille):
		return Vector2.ZERO                    # 0.16.0 : vitesses inconnues : pas de vecteur
	var vitesse := Repere.vecteur_plan(etat.u, etat.v, cap_grille)
	return _vue().basis_xform(Repere.point_carte(vitesse.x, vitesse.y)) * DUREE_VECTEUR      # px : la matrice porte échelle et rotation


## Point écran à plus de 10 000 px de la vue (invisible) : Godot ne triangule plus un polygone de quelques px à ces coordonnées
## (« triangulation failed », constaté dès 4·10⁴ px) ; une coque ou une pointe visible reste à moins de 10 000 px de la vue.
func _loin_de_la_vue(p: Vector2) -> bool:
	return not Rect2(Vector2.ZERO, size).grow(10000.0).has_point(p)


## Vecteur vitesse fond gradué par minute, trait de `largeur` px (0.18.0 : TRAIT pour les autres navires, TRAIT_FORT
## pour le navire propre de la cabine), pointe pleine bordée d'un trait fin.
func _dessiner_vecteur(c: CanvasItem, o: Vector2, vecteur: Vector2, largeur := TRAIT) -> void:
	var longueur := vecteur.length()
	if longueur < 3.0:
		return
	var direction := vecteur / longueur
	var travers := Vector2(-direction.y, direction.x)
	var fin := o + vecteur
	c.draw_line(o, fin - direction * minf(4.0, longueur), Habillage.VECTEUR, largeur, true)
	if longueur >= 30.0:
		for minute in range(1, 6):
			var repere_minute := o + vecteur * (minute / 6.0)
			c.draw_line(repere_minute - travers * 3.0, repere_minute + travers * 3.0, Habillage.VECTEUR, TRAIT_FIN, true)
	if _loin_de_la_vue(fin):
		return
	var pointe := PackedVector2Array([fin, fin - direction * 8.0 + travers * 3.5, fin - direction * 8.0 - travers * 3.5])
	c.draw_colored_polygon(pointe, Habillage.VECTEUR)
	bordure(c, pointe, Habillage.VECTEUR)


## J6a : nom d'un autre navire (etiquettes_navires), cercle autour du navire choisi, vecteur vitesse fond des autres
## navires sur la carte de l'instructeur (navire choisi ou étiquettes).
func _dessiner_marques(c: CanvasItem, vue: Transform2D, etat: Protocole.EtatNavire,
		description: Protocole.DescriptionNavire) -> void:
	var o := vue * Repere.point_carte(etat.n, etat.e)
	if etat.nom == navire_choisi:
		var rayon := maxf(16.0, 0.6 * (description.Lpp if description != null else 100.0) * _echelle)
		c.draw_arc(o, rayon, 0.0, TAU, segments_cercle(rayon), Habillage.AVERTISSEMENT, TRAIT_CHOISI, true)
	if etiquettes_navires:
		_dessiner_vecteur(c, o, _vecteur_fond_ecran(etat, etat.cap_grille))
		var police := get_theme_default_font()
		var texte := etat.nom
		if description != null and not description.titre.is_empty() and description.titre != etat.nom:
			texte += " — " + description.titre
		if etat.fige():
			texte += "  (FIGÉ : %s)" % etat.fige_cause
		if fond_externe_actif:                     # 0.19.0 : lisible sur la carte S-57 (jour, crépuscule, nuit)
			var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
			c.draw_rect(Rect2(o + Vector2(11.0, -24.0), Vector2(largeur + 6.0, 18.0)), Habillage.FOND_ETIQUETTE)
		c.draw_string(police, o + Vector2(14.0, -10.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, 13,
				Habillage.ALERTE if etat.fige() else Habillage.TEXTE_CARTE)


## Coque à l'échelle (ou symbole de taille minimale) ; sans description, symbole d'un navire de 100 × 20 m.
func _dessiner_coque(c: CanvasItem, vue: Transform2D, description: Protocole.DescriptionNavire,
		n: float, e: float, cap_grille: float, contour: Color, remplissage: Color, largeur := TRAIT) -> void:
	var points := _points_coque(vue, description, n, e, cap_grille)
	if _loin_de_la_vue(points[0]):
		return
	c.draw_colored_polygon(points, remplissage)
	points.append(points[0])
	c.draw_polyline(points, contour, largeur, true)


## Sommets à l'écran du contour de coque d'un navire en (n, e) au cap grille donné : à l'échelle, ou symbole
## de LONGUEUR_NAVIRE_MIN px de long (largeur LARGEUR_NAVIRE_MIN px au moins) quand il serait plus petit.
func _points_coque(vue: Transform2D, description: Protocole.DescriptionNavire, n: float, e: float,
		cap_grille: float) -> PackedVector2Array:
	var lpp := description.Lpp if description != null else 100.0
	var largeur := description.B if description != null else 20.0
	var k_longueur := maxf(1.0, LONGUEUR_NAVIRE_MIN / (lpp * _echelle))
	var k_largeur := maxf(k_longueur, LARGEUR_NAVIRE_MIN / (largeur * _echelle))
	var transformation := vue * Repere.transform_carte(n, e, cap_grille)
	var points := PackedVector2Array()
	for sommet in FORME_COQUE:
		points.append(transformation * Repere.point_navire_carte(sommet.x * lpp * k_longueur, sommet.y * largeur * k_largeur))
	return points


# --- Prédicteur ECDIS --------------------------------------------------------------------------------------

## Poses des silhouettes k = 1 à ⌊duree/intervalle⌋ (SILHOUETTES_MAX au plus), aux instants k·intervalle après la
## pose `pose`, à u, v et r de l'état `etat` tenus constants (socle/predicteur_ecdis.gd) ; vide sans pose ni état.
static func poses_silhouettes(pose: Interpolateur.Pose, etat: Protocole.EtatNavire, intervalle: float,
		duree: float) -> Array[Interpolateur.Pose]:
	var poses: Array[Interpolateur.Pose] = []
	if pose == null or not cinematique_connue(etat):
		return poses
	for p in PredicteurEcdis.silhouettes(pose.n, pose.e, pose.cap_grille, etat.u, etat.v, etat.r, intervalle,
			duree, SILHOUETTES_MAX):
		var resultat := Interpolateur.Pose.new()
		resultat.n = p.x
		resultat.e = p.y
		resultat.cap_grille = p.z
		poses.append(resultat)
	return poses


func _dessiner_silhouettes(c: CanvasItem, vue: Transform2D, description: Protocole.DescriptionNavire) -> void:
	for pose in silhouettes():
		var points := _points_coque(vue, description, pose.n, pose.e, pose.cap_grille)
		points.append(points[0])
		c.draw_polyline(points, Habillage.PREDICTION, TRAIT_FIN, true)
		var centre := vue * Repere.point_carte(pose.n, pose.e)
		_silhouettes_dessinees.append(Vector3(centre.x, centre.y, pose.cap_grille))


## Vecteur courbe : trace du milieu du navire sur DUREE_VECTEUR, trait fin à tirets longs, point à chaque minute ;
## rien sous 3 px de long, comme le vecteur droit.
func _dessiner_vecteur_courbe(c: CanvasItem, vue: Transform2D) -> void:
	var trace := trace_vecteur_courbe()
	if trace.size() < 2:
		return
	var ecran := PackedVector2Array()
	for point in trace:
		ecran.append(vue * Repere.point_carte(point.x, point.y))
	_fin_courbe_dessinee = ecran[ecran.size() - 1]
	var longueur := 0.0
	for i in range(1, ecran.size()):
		longueur += ecran[i].distance_to(ecran[i - 1])
	if longueur < 3.0:
		return
	_polyligne_tiretee(c, ecran, Habillage.VECTEUR, TRAIT_FIN, TIRET_VECTEUR_COURBE, BLANC_VECTEUR_COURBE)
	if longueur >= 30.0:
		var par_minute := roundi(60.0 / PAS_VECTEUR_COURBE)
		for i in range(par_minute, ecran.size(), par_minute):
			c.draw_circle(ecran[i], 1.75, Habillage.VECTEUR, true, -1.0, true)


## Polyligne en tirets de `tiret` px séparés de `blanc` px, le motif continuant d'un segment à l'autre.
static func _polyligne_tiretee(c: CanvasItem, points: PackedVector2Array, couleur: Color, largeur: float,
		tiret: float, blanc: float) -> void:
	var periode := tiret + blanc
	var phase := 0.0                       # px du motif déjà parcourus au début du segment
	var segments := PackedVector2Array()
	for i in range(1, points.size()):
		var a := points[i - 1]
		var b := points[i]
		var longueur := a.distance_to(b)
		if longueur <= 0.0:
			continue
		var direction := (b - a) / longueur
		var parcouru := 0.0
		while parcouru < longueur:
			var dans_motif := fmod(phase + parcouru, periode)
			var reste := (tiret - dans_motif) if dans_motif < tiret else (periode - dans_motif)
			var fin := minf(parcouru + maxf(reste, 1e-6), longueur)
			if dans_motif < tiret:
				segments.append(a + direction * parcouru)
				segments.append(a + direction * fin)
			parcouru = fin
		phase = fmod(phase + longueur, periode)
	if not segments.is_empty():
		c.draw_multiline(segments, couleur, largeur, true)


## Vrai si le prédicteur à montrer diffère de celui dessiné : silhouettes (nombre, ou déplacement d'au moins
## SEUIL_REDESSIN px à l'écran, rotation comprise) ou bout du vecteur courbe.
func _predicteur_deplace() -> bool:
	var trace := trace_vecteur_courbe()
	if trace.size() < 2:
		if not is_inf(_fin_courbe_dessinee.x):
			return true
	else:
		var fin := trace[trace.size() - 1]
		if (_vue() * Repere.point_carte(fin.x, fin.y)).distance_to(_fin_courbe_dessinee) >= SEUIL_REDESSIN:
			return true
	var poses := silhouettes()
	if poses.size() != _silhouettes_dessinees.size():
		return true
	var vue := _vue()
	var rayon := maxf(_longueur_ecran() * 0.5, 12.0)
	for i in poses.size():
		var ecran := vue * Repere.point_carte(poses[i].n, poses[i].e)
		var dessinee := _silhouettes_dessinees[i]
		if ecran.distance_to(Vector2(dessinee.x, dessinee.y)) >= SEUIL_REDESSIN \
				or absf(angle_difference(dessinee.z, poses[i].cap_grille)) * rayon >= SEUIL_REDESSIN:
			return true
	return false


## Longueur du navire joué à l'écran (px), symbole minimal compris.
func _longueur_ecran() -> float:
	var description := _navires.navire(_navire_joue) if _navires != null else null
	var lpp := description.Lpp if description != null else 100.0
	return maxf(lpp * _echelle, LONGUEUR_NAVIRE_MIN)


## Relèvement vrai et distance du curseur depuis le navire (γ = cap vrai − cap grille), ligne en tirets.
func _dessiner_curseur(c: CanvasItem, vue: Transform2D, o: Vector2) -> void:
	var cible := _carte_depuis_ecran(_curseur)
	var ecart := Repere.plan_depuis_carte(cible) - Vector2(_pose.n, _pose.e)
	var distance := ecart.length()
	if distance * _echelle < 4.0:
		return
	c.draw_dashed_line(o, vue * cible, Color(Habillage.CURSEUR, 0.55), TRAIT_FIN, 5.0, true, true)
	var gamma := _gamma                    # 0.16.0 : dernière convergence finie (instruments sans gyro)
	var relevement := atan2(ecart.y, ecart.x) + gamma
	var lignes := PackedStringArray([
		"BRG " + Unites.texte_cap(relevement) + " T",
		"RNG " + (Unites.texte_distance_instructeur(distance) if metres_sous_dixieme else Unites.texte_distance(distance)),
	])
	var police := Habillage.police_chasse_fixe()
	var taille := Habillage.TAILLE_CARTE + 1
	var largeur := 0.0
	for ligne in lignes:
		largeur = maxf(largeur, police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x)
	var cadre := Rect2((_curseur + Vector2(16.0, 14.0)).floor() + Vector2(0.5, 0.5),
			Vector2(ceilf(largeur) + 14.0, lignes.size() * (taille + 4.0) + 8.0))
	if cadre.end.x > size.x - 4.0:
		cadre.position.x = _curseur.x - 16.0 - cadre.size.x
	if cadre.end.y > size.y - 4.0:
		cadre.position.y = _curseur.y - 14.0 - cadre.size.y
	c.draw_rect(cadre, Habillage.FOND_ETIQUETTE)
	c.draw_rect(cadre, Color(Habillage.CURSEUR, 0.4), false, TRAIT_FIN, true)
	for i in lignes.size():
		c.draw_string(police, cadre.position + Vector2(7.0, 4.0 + (i + 1) * (taille + 4.0) - 4.0), lignes[i],
				HORIZONTAL_ALIGNMENT_LEFT, -1, taille, Habillage.CURSEUR)


## 0.18.0 : abscisse ou ordonnée d'un trait horizontal ou vertical d'un pixel, calée au milieu d'un pixel (trait net).
static func _net(x: float) -> float:
	return floorf(x) + 0.5


## 0.18.0 : nombre de segments d'un cercle de `rayon` px, côtés de 4 px environ (rond à toute échelle, sans excès).
static func segments_cercle(rayon: float) -> int:
	return clampi(ceili(TAU * rayon / 4.0), 24, 256)


## 0.18.0 : bord antialiasé d'un aplat (pointe de flèche, éclat, bâtiment) : trait fin de sa couleur, sans quoi le bord
## du polygone (que Godot n'antialiase pas) reste crénelé.
static func bordure(c: CanvasItem, points: PackedVector2Array, couleur: Color) -> void:
	if points.size() < 3:
		return
	var contour := points.duplicate()
	contour.append(points[0])
	c.draw_polyline(contour, couleur, TRAIT_FIN, true)
