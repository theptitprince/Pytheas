# ETDEL © 2026 — rendu de la carte marine S-57 dans l'esprit S-52 : fond de la carte du poste instructeur et de l'ECDIS
#
# Commun au poste instructeur (J11, 0.19.0 : instructeur/instructeur.gd, fond de la carte 2D) et à Phileas ECDIS (J18 :
# poste/ecdis/ecran_ecdis.gd), d'où sa place dans le socle (les exports d'instruments n'emportent pas instructeur/).
# L'hôte (`carte`) donne la vue (vue_ecran : Transform2D du repère de la carte à l'écran, rotation permise, présentation
# cap en haut de l'ECDIS) et l'échelle (echelle_px_par_m). Réglages de l'ECDIS (J18, Chart Settings du VisionMaster FT,
# docs/recherches/ecdis_visionmaster_ft.md) : palette (Day Bright, Dusk, Night), catégorie d'affichage (Display Base,
# Standard, All), filtrage SCAMIN, quatre ou deux teintes, profondeur de sécurité des sondes, échelle du texte, canevas ;
# leurs défauts gardent le rendu du poste instructeur tel quel.
#
# Demande d'ETDEL du 02/11/2026 : le poste instructeur affiche les cellules S-57 de la zone, pour organiser les
# exercices sur la vraie carte. Python calcule, Godot affiche : Python lit chaque cellule et en écrit le rendu
# (pytheas/outils/rendu_s57.py : positions dans le plan de calcul de la zone, aplats triangulés, contours, symboles
# et textes) ; le poste le reçoit par le paquet de la zone (client_pytheas.carte_s57_recue) et le dessine ici, sous
# tout ce que la carte 2D dessine par dessus (navires, PNJ et leurs routes, vecteurs) : couche de fond externe de
# Carte2D (regler_fond_externe).
#
# Rendu (inspiré de la Bibliothèque de présentation S-52 de l'OHI, sans la recopier) :
#   - aplats : zones de profondeur DEPARE et chenaux dragués DRGARE en quatre teintes selon les profondeurs faible, de
#     sécurité et grande (réglables ; estran découvrant en vert), terre LNDARE, bâtiments, ouvrages ;
#   - traits fins antialiasés, largeur fixe à l'écran : isobathes (isobathe de sécurité renforcée), trait de côte,
#     ouvrages, bords des bâtiments ; tirets pour les limites réglementaires, chenaux, câbles, alignements ;
#   - sondes en chiffres fins (décimale en indice sous 31 m ; plus foncées au-dessous de la profondeur de sécurité),
#     sans chevauchement ; valeurs des isobathes sur leur ligne ;
#   - balisage à taille constante (bouées par forme et couleurs, voyants, balises fixes), feux (éclat coloré, secteurs
#     et caractère abrégé), amers, postes à quai, ducs-d'Albe ; noms sans chevauchement ;
#   - canevas de latitudes et de longitudes (minutes), mentions de la carte (dont « ne pas utiliser pour la navigation »).
# Sondes et textes s'écrivent à toute échelle où leur cellule est dessinée, comme sur un ECDIS : seuls le SCAMIN (S-52)
# et la place (ni chevauchement, ni sonde sur un symbole) les retirent ; aucun seuil d'échelle propre au poste (ETDEL,
# 14/11/2026 : les anciens seuils en px par m masquaient sondes et textes sur la vue d'ensemble de la zone d'essai).
# Informations affichées au choix de l'instructeur (CATEGORIES : sondes, isobathes, balisage, caractères des feux, noms),
# comme les catégories d'affichage d'un ECDIS ; toutes montrées au départ, choix gardé dans fichier_reglages (user://).
# Couleurs de jour seulement (ETDEL, 14/11/2026 : « QUE S57, aux couleurs jour ») : table DAY_BRIGHT de la S-52 (valeurs
# RVB lues dans s57data/chartsymbols.xml d'OpenCPN 5.14.2).
#
# J11c (0.21.0), grandes zones à plusieurs cellules (approche, port…) : comme un ECDIS, la carte choisit à chaque image
# les cellules à dessiner (choisir_cellules) : celles qui recoupent la vue et dont l'échelle de compilation convient à
# l'échelle d'affichage (dénominateur au plus FACTEUR_SOUS_ECHELLE fois celui de la cellule ; les cellules de l'usage le
# plus petit présent restent dessinées sous les autres) ; si une cellule couvre toute la vue, les cellules d'usage plus
# petit ne sont pas dessinées. Ordre : de l'usage le plus petit au plus grand (les aplats d'une cellule fine couvrent la
# cellule plus lâche dessous) ; les symboles et sondes d'une cellule lâche dans l'emprise d'une cellule fine dessinée
# sont omis. Objets masqués sous leur SCAMIN (dénominateur de l'échelle d'affichage au-delà de SCAMIN, présentation
# S-52), traits au niveau de détail du rendu (tolérances « lod ») qui reste sous un demi-pixel, traits, sondes et
# symboles rangés par blocs de BLOC m : seuls les blocs de la vue sont parcourus. Le coût d'une image dépend de ce qui
# est visible, plus de la taille de la zone. Couches : fond et aplats (chaque image) ; traits, tirets, symboles, textes et
# sondes rendus dans une image de la vue élargie (MARGE_COUCHE), seulement déplacée quand la vue se déplace, mise à
# l'échelle pendant un zoom et refaite quand il s'arrête (DELAI_ZOOM_MS) ; canevas et mentions par-dessus (chaque image).
# Symboles du balisage tracés en lot (un tableau de triangles, traits groupés par couleur).
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Habillage := preload("res://poste/habillage.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

## Informations que l'instructeur choisit d'afficher : [clé, libellé de la case, infobulle], dans l'ordre des cases.
const CATEGORIES := [
	["sondes", "Sondes", "Sondes (m au zéro hydrographique)"],
	["isobathes", "Isobathes", "Isobathes et leurs valeurs (m)"],
	["balisage", "Balisage", "Bouées, balises, voyants et feux, avec leurs noms et caractères"],
	["feux", "Feux", "Caractères abrégés des feux"],
	["noms", "Noms", "Noms des marques, amers et lieux"],
]
## Fichier des choix d'affichage (ConfigFile de user://, section « affichage »).
static var fichier_reglages := "user://carte_marine.cfg"

## Couleurs S-52 (R, V, B) : DAY_BRIGHT (table de jour du poste instructeur).
const PALETTE := {"NODTA": [163, 180, 183], "CHBLK": [7, 7, 7], "CHGRD": [125, 137, 140], "CHGRF": [163, 180, 183],
		"CHRED": [241, 84, 105], "CHGRN": [104, 228, 86], "CHYLW": [244, 218, 72], "CHMGD": [197, 69, 195],
		"CHMGF": [211, 166, 233], "CHBRN": [177, 145, 57], "CHWHT": [212, 234, 238], "LITRD": [241, 84, 105],
		"LITGN": [104, 228, 86], "LITYW": [244, 218, 72], "LANDA": [201, 185, 122], "LANDF": [139, 102, 31],
		"CSTLN": [82, 90, 92], "SNDG1": [125, 137, 140], "SNDG2": [7, 7, 7], "DEPSC": [82, 90, 92],
		"DEPCN": [125, 137, 140], "DEPDW": [212, 234, 238], "DEPMD": [186, 213, 225], "DEPMS": [152, 197, 242],
		"DEPVS": [115, 182, 239], "DEPIT": [131, 178, 149], "TRFCD": [197, 69, 195], "TRFCF": [211, 166, 233],
		"RESBL": [58, 120, 240], "NINFO": [235, 125, 54], "UINFD": [7, 7, 7],
		"SHIPS": [7, 7, 7], "PSTRK": [7, 7, 7], "SCLBR": [235, 125, 54], "CURSR": [235, 125, 54], "UIBCK": [212, 234, 238],
		"ARPAT": [63, 165, 111], "DNGHL": [241, 84, 105]}
## J18 (ECDIS) : cibles ARPAT (vert) et DNGHL (rouge, dangereuse) ajoutés aux trois tables. Tables DUSK et NIGHT, mêmes jetons, valeurs RVB lues comme DAY_BRIGHT dans s57data/chartsymbols.xml
## d'OpenCPN 5.14.2.
const PALETTE_DUSK := {"NODTA": [41, 46, 46], "CHBLK": [54, 60, 61], "CHGRD": [54, 60, 61], "CHGRF": [41, 46, 46],
		"CHRED": [80, 28, 35], "CHGRN": [35, 76, 29], "CHYLW": [81, 73, 24], "CHMGD": [74, 58, 81],
		"CHMGF": [58, 20, 57], "CHBRN": [54, 44, 17], "CHWHT": [71, 78, 79], "LITRD": [80, 28, 35],
		"LITGN": [35, 76, 29], "LITYW": [81, 73, 24], "LANDA": [44, 41, 27], "LANDF": [76, 56, 17],
		"CSTLN": [54, 60, 61], "SNDG1": [41, 46, 46], "SNDG2": [71, 78, 79], "DEPSC": [54, 60, 61],
		"DEPCN": [41, 46, 46], "DEPDW": [7, 7, 7], "DEPMD": [12, 14, 15], "DEPMS": [21, 27, 33],
		"DEPVS": [22, 35, 47], "DEPIT": [21, 37, 31], "TRFCD": [74, 58, 81], "TRFCF": [58, 20, 57],
		"RESBL": [19, 40, 80], "NINFO": [75, 38, 19], "UINFD": [71, 78, 79],
		"SHIPS": [71, 78, 79], "PSTRK": [71, 78, 79], "SCLBR": [75, 38, 19], "CURSR": [75, 38, 19], "UIBCK": [7, 7, 7],
		"ARPAT": [26, 69, 47], "DNGHL": [80, 28, 35]}
const PALETTE_NIGHT := {"NODTA": [7, 7, 7], "CHBLK": [31, 34, 35], "CHGRD": [31, 34, 35], "CHGRF": [16, 18, 18],
		"CHRED": [59, 17, 10], "CHGRN": [22, 34, 7], "CHYLW": [41, 33, 10], "CHMGD": [52, 18, 52],
		"CHMGF": [52, 18, 52], "CHBRN": [15, 13, 5], "CHWHT": [37, 41, 41], "LITRD": [59, 17, 10],
		"LITGN": [22, 34, 7], "LITYW": [41, 33, 10], "LANDA": [13, 10, 8], "LANDF": [23, 17, 5],
		"CSTLN": [37, 41, 41], "SNDG1": [31, 34, 35], "SNDG2": [43, 48, 48], "DEPSC": [37, 41, 41],
		"DEPCN": [31, 34, 35], "DEPDW": [7, 7, 7], "DEPMD": [7, 7, 7], "DEPMS": [3, 4, 19],
		"DEPVS": [3, 4, 19], "DEPIT": [8, 11, 9], "TRFCD": [58, 20, 58], "TRFCF": [52, 18, 52],
		"RESBL": [21, 29, 69], "NINFO": [52, 28, 12], "UINFD": [43, 48, 48],
		"SHIPS": [37, 41, 41], "PSTRK": [37, 41, 41], "SCLBR": [52, 28, 12], "CURSR": [52, 28, 12], "UIBCK": [7, 7, 7],
		"ARPAT": [12, 31, 21], "DNGHL": [59, 17, 10]}
const JOUR := "DAY_BRIGHT"
const PALETTES := {JOUR: PALETTE, "DUSK": PALETTE_DUSK, "NIGHT": PALETTE_NIGHT}
## J18 : catégories d'affichage S-52 (0 Display Base, 1 Standard, 2 Other) des classes du rendu : la plus visible des
## entrées de la table de présentation de chaque classe (s57data/chartsymbols.xml d'OpenCPN 5.14.2, tables Plain, Paper,
## Simplified et Lines) ; une classe absente est Standard (entrée « ###### » de la même table). Isobathe de sécurité :
## Display Base (S-52, procédure conditionnelle DEPCNT) ; sondes : Other. DRGARE et UNSARE : Display Base d'après leur
## groupe de vue (13030 et 11050 ; S-52 : groupes 1xxxx = Display Base), bien que la table d'OpenCPN les dise Standard.
const BASE := 0
const STANDARD := 1
const TOUT := 2
const CATEGORIE_CLASSES := {"DEPARE": 0, "DRGARE": 0, "UNSARE": 0, "LNDARE": 0, "SLCONS": 0, "PONTON": 0, "MORFAC": 0, "FLODOC": 0, "GATCON": 0,
		"COALNE": 0, "LOKBSN": 0, "OBSTRN": 0, "BRIDGE": 0, "DEPCNT": 2, "PIPSOL": 2, "DRYDOC": 2, "BERTHS": 2,
		"WRECKS": 2, "UWTROC": 2, "HRBFAC": 2, "SBDARE": 2, "LNDELV": 2, "RDOSTA": 2, "RADSTA": 2, "RSCSTA": 2}
## Couleurs S-57 (COLOUR) → jetons de palette.
const COULEURS_S57 := {"1": "CHWHT", "2": "CHBLK", "3": "CHRED", "4": "CHGRN", "6": "CHYLW", "5": "RESBL",
		"7": "CHGRD", "8": "CHBRN", "11": "NINFO", "12": "CHMGD"}
## Traits (px logiques, antialiasés, fixes à l'écran) : comme la carte 2D (TRAIT_FIN de Carte2D : 1 px au moins).
const TRAIT_FIN := 1.0
const TRAIT := 1.25
const TRAIT_FORT := 2.0
const TIRET := 7.0
const BLANC := 4.0
const RAYON_SECTEUR := 46.0          # px : arcs des secteurs des feux (ESTIME, choix d'affichage)
const ECART_SONDES := 30.0           # px entre deux sondes écrites, au moins
## px de ligne à l'écran entre deux valeurs d'une isobathe (ESTIME, choix d'affichage : environ 8 cm à 0,28 mm le
## pixel, une à deux valeurs par isobathe d'une île de la zone d'essai à sa vue d'ensemble).
const PAS_VALEURS_ISOBATHES := 300.0
const ECHELLE_BORDS_BATIMENTS := 0.4 # px par m au-dessus de laquelle les bords des bâtiments sont tracés
const ECART_CANEVAS := 110.0         # px entre deux lignes du canevas, au moins
const PAS_CANEVAS_MINUTES: Array[float] = [0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 30.0, 60.0]
const TAILLE_SONDE := 11
const TAILLE_TEXTE := 11
## J11c : taille d'un pixel logique pour l'échelle d'affichage (ESTIME : pixel normalisé de 0,28 mm, OGC SLD/SE ; la
## taille réelle de l'écran du poste n'est pas connue) ; dénominateur d'affichage = 1 / (px par m × TAILLE_PIXEL_M).
const TAILLE_PIXEL_M := 0.00028
## J11c : une cellule n'est plus dessinée au-delà de ce facteur de sous-échelle (dénominateur d'affichage / échelle de
## compilation), sauf celles de l'usage le plus petit présent (ESTIME, choix d'affichage).
const FACTEUR_SOUS_ECHELLE := 3.0
## J11c : côté des blocs de rangement des traits, sondes et symboles (m) au niveau de détail le plus fin ; doublé à
## chaque niveau plus grossier. Écart de simplification admis à l'écran (px).
const BLOC := 2000.0
const DEMI_PIXEL := 0.5

## Classes dont le bord se trace en tirets, et leur couleur.
const BORDS_TIRETS := {"RESARE": "CHMGD", "DMPGRD": "CHMGD", "ISTZNE": "TRFCD", "TSEZNE": "TRFCD",
		"TSSLPT": "TRFCD", "ACHARE": "CHMGD", "FAIRWY": "CHGRD", "CTNARE": "CHMGD", "DRGARE": "CHGRD",
		"LOKBSN": "CHGRD", "BERTHS": "CHGRD", "CBLARE": "CHMGD", "PIPARE": "CHMGD", "UNSARE": "CHGRD"}
const LIGNES_TIRETS := {"CBLSUB": "CHMGD", "PIPSOL": "CHMGD", "NAVLNE": "CHBLK", "RECTRC": "CHBLK",
		"TSELNE": "TRFCD", "TSSBND": "TRFCD", "FERYRT": "CHMGD"}

## Profondeurs (m, zéro hydrographique) des quatre teintes : faible, de sécurité, grande (réglages du poste ; ESTIME,
## choix d'affichage pour un ferry : isobathe de sécurité 10 m).
var profondeur_faible := 2.0:
	set(valeur):
		if maxf(valeur, 0.0) == profondeur_faible:
			return
		profondeur_faible = maxf(valeur, 0.0)
		_aplats_a_refaire = true
		queue_redraw()
var profondeur_securite := 10.0:
	set(valeur):
		if maxf(valeur, 0.0) == profondeur_securite:
			return
		profondeur_securite = maxf(valeur, 0.0)
		_aplats_a_refaire = true
		queue_redraw()
var profondeur_grande := 20.0:
	set(valeur):
		if maxf(valeur, 0.0) == profondeur_grande:
			return
		profondeur_grande = maxf(valeur, 0.0)
		_aplats_a_refaire = true
		queue_redraw()
## Isobathe de sécurité renforcée et sondes plus foncées au-dessous ; faux au poste instructeur, qui ne navigue pas
## (§ 10.2 : four shades sans profondeur de sécurité) : la teinte médiane n'y est qu'un seuil de teinte.
var securite_marquee := true:
	set(valeur):
		if valeur == securite_marquee:
			return
		securite_marquee = valeur
		_refaire()
## Carte 2D hôte (vue, échelle, conversion du plan à l'écran).
var carte: Control = null
## J18 (ECDIS) : palette (clé de PALETTES), quatre teintes (faux : deux, de part et d'autre de l'isobathe de sécurité,
## S-52), profondeur de sécurité des sondes (NAN : celle de l'isobathe de sécurité, poste instructeur), catégorie
## d'affichage la plus haute montrée (BASE, STANDARD, TOUT), SCAMIN appliqué, échelle des textes (noms, caractères des
## feux), canevas des latitudes et longitudes, choix d'affichage gardés dans fichier_reglages (faux : l'hôte les garde).
var palette := JOUR:
	set(valeur):
		if not PALETTES.has(valeur) or valeur == palette:
			return
		palette = valeur
		_teintes.clear()
		_couleurs_marques.clear()
		_aplats_a_refaire = true
		queue_redraw()
var quatre_teintes := true:
	set(valeur):
		if valeur == quatre_teintes:
			return
		quatre_teintes = valeur
		_aplats_a_refaire = true
		queue_redraw()
var profondeur_sondes := NAN:
	set(valeur):
		if valeur == profondeur_sondes or (is_nan(valeur) and is_nan(profondeur_sondes)):
			return
		profondeur_sondes = valeur
		_refaire()
var categorie_max := TOUT:
	set(valeur):
		if valeur == categorie_max:
			return
		categorie_max = valeur
		_aplats_a_refaire = true
		queue_redraw()
var scamin_actif := true:
	set(valeur):
		if valeur == scamin_actif:
			return
		scamin_actif = valeur
		_refaire()
var echelle_texte := 1.0:
	set(valeur):
		if clampf(valeur, 1.0, 2.5) == echelle_texte:
			return
		echelle_texte = clampf(valeur, 1.0, 2.5)
		_largeurs.clear()
		_refaire()
var canevas := true:
	set(valeur):
		if valeur == canevas:
			return
		canevas = valeur
		_dessus.queue_redraw()
var garder_reglages := true
## J18 (ECDIS) : mention « Ne pas utiliser pour la navigation » petite, sans fond, en bas au milieu (hors des menus).
var mention_discrete := false
## J18 (ECDIS) : px réservés en bas de la carte (Lower Toolbar toujours affichée) : la mention discrète passe au-dessus.
var marge_mention_bas := 0.0
## J18 (ECDIS) : appelée avec la couche du dessus avant les mentions (trame d'Overscale, sous la mention de la carte).
var avant_mentions := Callable()

## J11c : une cellule préparée pour le dessin (repère de la carte : socle/repere.gd point_carte).
class CelluleRendu:
	extends RefCounted
	var nom := ""
	var usage := 0
	var echelle := 0.0                       # échelle de compilation (CSCL) ; 0 : inconnue
	var emprise := Rect2()                   # repère de la carte
	var illimitee := true                    # emprise inconnue : couvre tout
	var lod := PackedFloat32Array()          # tolérances (m) des niveaux de détail 1, 2… (0 : polylignes telles quelles)
	var surfaces: Array[Dictionary] = []     # {c, sommets, indices, a}
	var aplats: ArrayMesh = null
	var aplats_faits := false                # construits (aplats reste null si la cellule n'en a aucun)
	var traits: Array = []                   # par niveau : {style → {Vector2i → PackedVector2Array (segments)}}
	var scamins := {}                        # style → SCAMIN (0 : aucun)
	var tirets: Array = []                   # par niveau : [{jeton, points, boite, scamin}]
	var isobathes: Array = []                # par niveau : [{valeur, points, boite, scamin}] (valeurs écrites)
	var sondes := {}                         # Vector2i → [PackedVector2Array, PackedFloat32Array]
	var scamin_sondes := 0.0
	var points: Array[Dictionary] = []       # {c, k, x, a, position, scamin}
	var blocs_points := {}                   # Vector2i → PackedInt32Array (indices dans points)

	## Côté des blocs (m) au niveau de détail `niveau`.
	static func bloc(niveau: int) -> float:
		return BLOC * pow(2.0, niveau)

	## Vrai si la cellule recoupe (ou couvre entièrement : `entier`) le rectangle de la carte.
	func recoupe(rect: Rect2, entier := false) -> bool:
		if illimitee:
			return true
		return emprise.encloses(rect) if entier else emprise.intersects(rect)

	## Niveau de détail pour une échelle (px par m) : le plus grossier dont la tolérance reste sous DEMI_PIXEL.
	func niveau(echelle_px: float) -> int:
		var admis := DEMI_PIXEL / maxf(echelle_px, 1e-12)
		var choisi := 0
		for k in lod.size():
			if lod[k] <= admis:
				choisi = k + 1
		return mini(choisi, traits.size() - 1)


## J11c : marge de la couche des traits et symboles autour de la vue (fraction de la vue de chaque côté) : la vue se
## déplace d'autant sans redessin (ESTIME, choix : redessin tous les demi-écrans, sur une étendue de quatre écrans) ;
## image de la couche bornée à COTE_IMAGE_MAX px de côté (la marge diminue sur un très grand écran).
const MARGE_COUCHE := 0.5
const COTE_IMAGE_MAX := 4096
## J11c : pendant un zoom (échelle qui change d'une image à l'autre), l'image de la couche est mise à l'échelle et
## refaite DELAI_ZOOM_MS après le dernier changement, ou tout de suite au-delà d'un rapport RAPPORT_ZOOM_MAX (ESTIME,
## choix d'affichage).
const DELAI_ZOOM_MS := 150
const RAPPORT_ZOOM_MAX := 2.0

var _rendus := {}                    # zone → {chemin → données}
var _zone: Protocole.Zone = null
var _actives: Array[Dictionary] = []  # rendus de la zone affichée, petite échelle d'abord
var _cellules: Array[CelluleRendu] = []   # J11c : cellules préparées de la zone affichée
var _dessinees: Array[CelluleRendu] = []  # J11c : cellules choisies au dernier dessin
var _aplats_a_refaire := true
var _cible: CanvasItem = self          # J11c : élément où dessinent les fonctions de dessin (fond, couche, dessus)
var _couche := Node2D.new()            # J11c : traits, symboles, sondes (refaits au besoin, déplacés sinon)
var _vue_couche := SubViewport.new()   # J11c : image de la couche (rendue une fois à chaque redessin)
var _image_couche := TextureRect.new() # J11c : l'image, déplacée avec la vue
var _origine_image := Vector2.ZERO
var _facteur_ref := 1.0
var _refaire_apres := 0                # J11c : instant (ms) où refaire la couche après un zoom ; 0 : rien d'attendu
var _dessus := Control.new()           # J11c : canevas et mentions (chaque image)
var _a_refaire := true
var _vue_ref := Transform2D.IDENTITY
var _echelle_ref := 0.0
var _taille_ref := Vector2.ZERO
var _rect_ref := Rect2()
var _cadre_ref := Rect2()               # J18 : vue élargie de la couche, repère de l'écran
var _affichage := {}                   # catégorie (CATEGORIES) → montrée


func _init() -> void:
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)         # fichier absent ou illisible : tout montré
	for categorie: Array in CATEGORIES:
		var valeur: Variant = fichier.get_value("affichage", categorie[0], true)
		_affichage[categorie[0]] = valeur if valeur is bool else true


func _ready() -> void:
	# Les traits antialiasés coûtent à chaque image même inchangés : la couche est rendue dans une image (fond
	# transparent, alpha prémultiplié) qui seule est redessinée, déplacée, tant que l'échelle et les cellules restent.
	_couche.name = "TraitsEtSymboles"
	_couche.draw.connect(_dessiner_couche)
	_vue_couche.name = "ImageTraitsEtSymboles"
	_vue_couche.transparent_bg = true
	_vue_couche.disable_3d = true
	_vue_couche.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vue_couche.add_child(_couche)
	add_child(_vue_couche)
	_image_couche.name = "TraitsEtSymboles"
	_image_couche.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_image_couche.texture = _vue_couche.get_texture()
	_image_couche.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_image_couche.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	# Image étirée à la taille affichée : pixels de l'écran (échelle du canevas) et mise à l'échelle pendant un zoom.
	_image_couche.stretch_mode = TextureRect.STRETCH_SCALE
	var materiau := CanvasItemMaterial.new()
	materiau.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	_image_couche.material = materiau
	add_child(_image_couche)
	_dessus.name = "CanevasEtMentions"
	_dessus.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_dessus)
	_dessus.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dessus.draw.connect(_dessiner_dessus)


## Pixels de l'écran par pixel logique (échelle du canevas de la fenêtre).
func _facteur_ecran() -> float:
	if not is_inside_tree():
		return 1.0
	return maxf(get_viewport().get_final_transform().get_scale().x, 0.25)


func _process(_delta: float) -> void:
	if _refaire_apres > 0 and Time.get_ticks_msec() >= _refaire_apres:
		_refaire_apres = 0
		_refaire()


## J11c : la couche des traits et symboles est refaite à la prochaine image (données, profondeurs).
func _refaire() -> void:
	_a_refaire = true
	queue_redraw()


# --- Interface ---------------------------------------------------------------------------------------------------

## Rendu S-57 reçu (fichier publié du paquet, données lues) pour la zone `nom_zone`.
func ajouter_rendu(nom_zone: String, chemin: String, donnees: Dictionary) -> void:
	if not _rendus.has(nom_zone):
		_rendus[nom_zone] = {}
	_rendus[nom_zone][chemin] = donnees
	var cle := nom_zone + "|" + chemin
	_preparees.erase(cle)
	_attendre(cle)
	_taches[cle] = WorkerThreadPool.add_task(_preparer_en_fond.bind(donnees, _cellule_prete.bind(nom_zone, chemin)))
	if _zone != null and _zone.nom == nom_zone:
		_preparer()
		queue_redraw()


## Zone affichée : ses rendus deviennent le fond de la carte. La même zone redécrite par le serveur (à chaque changement
## de la préparation) ne refait rien : ses rendus arrivent par ajouter_rendu.
func afficher_zone(zone: Protocole.Zone) -> void:
	var meme := _zone != null and _zone.nom == zone.nom
	_zone = zone
	if meme:
		return
	_aplats_a_refaire = true   # les cellules en cache d'une autre zone ont des aplats faits avec d'anciens réglages
	_preparer()
	queue_redraw()


## Vrai si la zone affichée a au moins une carte S-57.
func a_une_carte() -> bool:
	return not _actives.is_empty()


## Vrai si la catégorie d'informations (CATEGORIES) est affichée.
func montre(categorie: String) -> bool:
	return _affichage.get(categorie, true)


## Montre ou masque une catégorie d'informations ; le choix est gardé (sauf --sans-reglages, --capture).
func montrer(categorie: String, oui: bool) -> void:
	if montre(categorie) == oui:
		return
	_affichage[categorie] = oui
	if garder_reglages and ReglagesLocaux.ecriture_permise():
		var fichier := ConfigFile.new()
		fichier.load(fichier_reglages)
		fichier.set_value("affichage", categorie, oui)
		fichier.save(fichier_reglages)
	_refaire()


func cellules() -> PackedStringArray:
	var noms := PackedStringArray()
	for rendu in _actives:
		noms.append(str(rendu.get("cellule", "")))
	return noms


static func couleur(jeton: String, nom_palette := JOUR) -> Color:
	var rvb: Array = (PALETTES.get(nom_palette, PALETTE) as Dictionary).get(jeton, [255, 0, 255])
	return Color8(int(rvb[0]), int(rvb[1]), int(rvb[2]))


func c(jeton: String) -> Color:
	if not _teintes.has(jeton):            # J11c : couleurs de la palette en cache
		_teintes[jeton] = couleur(jeton, palette)
	return _teintes[jeton]


var _teintes := {}


## Jeton de teinte d'une zone de profondeur (DRVAL1, DRVAL2 en m) selon les profondeurs faible, de sécurité et grande
## (S-52, procédure conditionnelle des zones de profondeur, en quatre teintes).
static func jeton_profondeur(drval1: float, drval2: float, faible: float, securite: float, grande: float) -> String:
	if drval1 < 0.0 and drval2 <= 0.0:
		return "DEPIT"
	if drval1 < 0.0 or drval1 < faible:
		return "DEPVS"
	if drval1 < securite:
		return "DEPMS"
	if drval1 < grande:
		return "DEPMD"
	return "DEPDW"


## J18 : catégorie d'affichage S-52 d'une classe (CATEGORIE_CLASSES ; Standard par défaut).
static func categorie(classe: String) -> int:
	return CATEGORIE_CLASSES.get(classe, STANDARD)


## J18 : vrai si un objet de SCAMIN `scamin` est masqué au dénominateur d'affichage `d` (filtrage SCAMIN en vigueur).
func _sous_scamin(scamin: float, d: float) -> bool:
	return scamin_actif and scamin > 0.0 and d > scamin


## Texte d'une sonde : partie entière et décimale en indice sous 31 m (comme la S-52), "" pour une cote négative.
static func texte_sonde(cote: float) -> PackedStringArray:
	if cote < 0.0:
		return PackedStringArray()
	if cote >= 31.0:
		return PackedStringArray([str(int(floorf(cote))), ""])
	var dixiemes := int(floorf(cote * 10.0 + 1e-6))
	var entier := dixiemes / 10
	var decimale := dixiemes % 10
	return PackedStringArray([str(entier), "" if decimale == 0 else str(decimale)])


## Pas du canevas (minutes) pour une échelle (px par minute de latitude).
static func pas_canevas(px_par_minute: float) -> float:
	for pas in PAS_CANEVAS_MINUTES:
		if pas * px_par_minute >= ECART_CANEVAS:
			return pas
	return PAS_CANEVAS_MINUTES[-1]


## Texte d'une latitude ou d'une longitude en degrés et minutes décimales (« 50°58,5′N »).
static func texte_angle(valeur: float, latitude: bool, decimales: int) -> String:
	var hemisphere := ("N" if valeur >= 0.0 else "S") if latitude else ("E" if valeur >= 0.0 else "W")
	var absolu := absf(valeur)
	var degres := int(floorf(absolu + 1e-9))
	var minutes := (absolu - degres) * 60.0
	if minutes >= 59.9995:
		degres += 1
		minutes = 0.0
	return "%d°%s′%s" % [degres, String.num(minutes, decimales).replace(".", ","), hemisphere]


# --- Préparation (à la réception d'un rendu ou d'une zone) ------------------------------------------------------------

func _preparer() -> void:
	_actives.clear()
	_cellules.clear()
	_dessinees.clear()
	_valeurs_isobathes = []
	if _zone == null or not _rendus.has(_zone.nom):
		return
	for rendu: Dictionary in _rendus[_zone.nom].values():
		_actives.append(rendu)
	_actives.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a.get("echelle", 0.0)) > float(b.get("echelle", 0.0)))
	var valeurs_isobathes := {}
	for chemin: String in _rendus[_zone.nom]:
		# J11c : une cellule n'est préparée qu'une fois (cache par zone et fichier, refait si le rendu change), en tâche
		# de fond (_preparer_en_fond) : dessinée dès qu'elle est prête.
		var cle := _zone.nom + "|" + chemin
		if not _preparees.has(cle):
			continue
		_cellules.append(_preparees[cle][0])
		valeurs_isobathes.merge(_preparees[cle][1])
	var valeurs := valeurs_isobathes.keys()
	valeurs.sort()
	_valeurs_isobathes = valeurs


var _valeurs_isobathes: Array = []
var _preparees := {}                  # J11c : zone|chemin → [CelluleRendu, valeurs des isobathes]
var _taches := {}                     # zone|chemin → tâche de préparation en cours (WorkerThreadPool)


## Hors du fil d'affichage : `rendu` n'y est que lu ; statique, pour que la carte puisse être libérée pendant ce temps.
static func _preparer_en_fond(rendu: Dictionary, retour: Callable) -> void:
	var valeurs := {}
	var cellule := preparer_cellule(rendu, valeurs)
	retour.call_deferred(rendu, cellule, valeurs)


func _cellule_prete(rendu: Dictionary, cellule: CelluleRendu, valeurs: Dictionary, nom_zone: String, chemin: String) -> void:
	if not is_same(_rendus[nom_zone][chemin], rendu):
		return                             # rendu remplacé entre-temps
	var cle := nom_zone + "|" + chemin
	_attendre(cle)
	_preparees[cle] = [cellule, valeurs]
	if _zone != null and _zone.nom == nom_zone:
		_preparer()
		queue_redraw()


func _attendre(cle: String) -> void:
	if _taches.has(cle):
		WorkerThreadPool.wait_for_task_completion(_taches[cle])
		_taches.erase(cle)


func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_PREDELETE:
		for cle: String in _taches.keys():
			_attendre(cle)


## J11c : cellule préparée depuis son rendu (rendu_s57.py) : surfaces, traits par niveau de détail et par bloc, tirets,
## sondes et symboles par bloc, SCAMIN ; `isobathes` reçoit les valeurs des isobathes (VALDCO).
static func preparer_cellule(rendu: Dictionary, isobathes: Dictionary) -> CelluleRendu:
	var cellule := CelluleRendu.new()
	cellule.nom = str(rendu.get("cellule", ""))
	cellule.usage = int(rendu.get("usage", 0))
	cellule.echelle = float(rendu.get("echelle", 0.0))
	var emprise: Dictionary = rendu.get("emprise", {})
	if not emprise.is_empty() and float(emprise.get("n_max", 0.0)) > float(emprise.get("n_min", 0.0)):
		var coin := Repere.point_carte(float(emprise["n_max"]), float(emprise["e_min"]))
		var oppose := Repere.point_carte(float(emprise["n_min"]), float(emprise["e_max"]))
		cellule.emprise = Rect2(coin, oppose - coin)
		cellule.illimitee = false
	for tolerance: Variant in rendu.get("lod", []):
		cellule.lod.append(float(tolerance))
	var niveaux := cellule.lod.size() + 1
	for k in niveaux:
		cellule.traits.append({})
		cellule.tirets.append([])
		cellule.isobathes.append([])
	for s: Dictionary in rendu.get("surfaces", []):
		var indices := PackedInt32Array()
		for i: Variant in s["t"]:
			indices.append(int(i))
		cellule.surfaces.append({"c": str(s["c"]), "sommets": _points_carte(s["s"]), "indices": indices,
				"a": s.get("a", {})})
	for o: Dictionary in rendu.get("contours", []):
		_ajouter_ligne(cellule, o, true)
	for o: Dictionary in rendu.get("lignes", []):
		_ajouter_ligne(cellule, o, false)
		if str(o["c"]) == "DEPCNT" and o.get("a", {}).has("VALDCO"):
			isobathes[float(o["a"]["VALDCO"])] = true
	cellule.scamin_sondes = float(rendu.get("scamin_sondes", 0))
	var s: Array = rendu.get("sondes", [])
	for k in range(0, s.size() - 2, 3):
		var position := Repere.point_carte(float(s[k]), float(s[k + 1]))
		var cle := _cle_bloc(position, BLOC)
		var bloc: Array = cellule.sondes.get(cle, [PackedVector2Array(), PackedFloat32Array()])
		var positions: PackedVector2Array = bloc[0]
		var cotes: PackedFloat32Array = bloc[1]
		positions.append(position)
		cotes.append(float(s[k + 2]))
		cellule.sondes[cle] = [positions, cotes]
	for cle: Vector2i in cellule.sondes:
		cellule.sondes[cle] = _au_plus_faible(cellule.sondes[cle])
	for p: Dictionary in rendu.get("points", []):
		var a: Dictionary = p.get("a", {})
		var position := Repere.point_carte(float(p["n"]), float(p["e"]))
		cellule.points.append({"c": str(p["c"]), "k": str(p.get("k", "point")), "x": str(p.get("x", "")), "a": a,
				"position": position, "scamin": float(a.get("SCAMIN", "0")), "cat": categorie(str(p["c"]))})
		var cle := _cle_bloc(position, BLOC)
		var indices: PackedInt32Array = cellule.blocs_points.get(cle, PackedInt32Array())
		indices.append(cellule.points.size() - 1)
		cellule.blocs_points[cle] = indices
	return cellule


## Sondes d'un bloc [positions, cotes] rangées de la plus faible à la plus forte : là où la place manque, la plus faible
## est écrite (sondes généralisées au plus faible, comme sur une carte marine).
static func _au_plus_faible(bloc: Array) -> Array:
	var positions: PackedVector2Array = bloc[0]
	var cotes: PackedFloat32Array = bloc[1]
	var ordre := range(cotes.size())
	ordre.sort_custom(func(i: int, j: int) -> bool: return cotes[i] < cotes[j])
	var rangees := PackedVector2Array()
	var rangees_cotes := PackedFloat32Array()
	for i: int in ordre:
		rangees.append(positions[i])
		rangees_cotes.append(cotes[i])
	return [rangees, rangees_cotes]


static func _cle_bloc(point: Vector2, cote: float) -> Vector2i:
	return Vector2i(floori(point.x / cote), floori(point.y / cote))


static func _points_carte(plats: Array) -> PackedVector2Array:
	var points := PackedVector2Array()
	points.resize(plats.size() / 2)
	for k in points.size():
		points[k] = Repere.point_carte(float(plats[2 * k]), float(plats[2 * k + 1]))
	return points


## Ligne (contour de surface ou objet linéaire) rangée à chaque niveau de détail : style de trait (ou tirets) et SCAMIN.
static func _ajouter_ligne(cellule: CelluleRendu, o: Dictionary, contour: bool) -> void:
	var classe := str(o["c"])
	var attributs: Dictionary = o.get("a", {})
	var scamin := float(attributs.get("SCAMIN", "0"))
	var generalisees: Array = o.get("g", [])
	var jeton := ""
	if contour and BORDS_TIRETS.has(classe):
		jeton = BORDS_TIRETS[classe]
	elif not contour and LIGNES_TIRETS.has(classe):
		jeton = LIGNES_TIRETS[classe]
	var style := "divers"
	match classe:
		"DEPCNT":
			style = "isobathe:%s" % str(attributs.get("VALDCO", ""))
		"COALNE", "SLCONS", "PONTON":
			style = "cote"
		"BUISGL", "SILTNK":
			style = "batiment"
		"MORFAC", "CAUSWY", "DRYDOC", "FLODOC", "GATCON":
			style = "ouvrage"
	var cat := categorie(classe)
	if cat != STANDARD:
		style += "#%d" % cat                 # J18 : catégorie d'affichage (Standard sans suffixe)
	if scamin > 0.0:
		style += "@%d" % int(scamin)
	cellule.scamins[style] = scamin
	var precedent: PackedVector2Array
	for niveau in cellule.traits.size():
		var points: PackedVector2Array
		if niveau == 0 or generalisees.is_empty():
			points = precedent if niveau > 0 else _points_carte(o["p"])
		elif niveau - 1 < generalisees.size():
			points = _points_carte(generalisees[niveau - 1])
		else:
			points = precedent
		precedent = points
		if points.size() < 2:
			continue
		var boite := Rect2(points[0], Vector2.ZERO)
		if not jeton.is_empty() or classe == "DEPCNT":
			for point in points:
				boite = boite.expand(point)
		if not jeton.is_empty():
			cellule.tirets[niveau].append({"jeton": jeton, "points": points, "boite": boite, "scamin": scamin,
					"cat": cat})
			continue
		if classe == "DEPCNT" and attributs.has("VALDCO"):
			cellule.isobathes[niveau].append({"valeur": float(attributs["VALDCO"]), "points": points, "boite": boite,
					"scamin": scamin})
		var blocs: Dictionary = cellule.traits[niveau].get(style, {})
		var cote := CelluleRendu.bloc(niveau)
		for k in points.size() - 1:
			var a := points[k]
			var b := points[k + 1]
			var morceaux := maxi(1, ceili(a.distance_to(b) / cote))   # morceaux d'au plus un bloc
			for m in morceaux:
				var debut := a.lerp(b, float(m) / morceaux)
				var fin := a.lerp(b, float(m + 1) / morceaux)
				var cle := _cle_bloc((debut + fin) * 0.5, cote)
				if not blocs.has(cle):
					blocs[cle] = PackedVector2Array()
				var segments: PackedVector2Array = blocs[cle]
				segments.append(debut)
				segments.append(fin)
				blocs[cle] = segments
		cellule.traits[niveau][style] = blocs


## Isobathe de sécurité : la plus petite isobathe tracée au moins égale à la profondeur de sécurité.
func isobathe_securite() -> float:
	for valeur: Variant in _valeurs_isobathes:
		if float(valeur) >= profondeur_securite - 1e-6:
			return float(valeur)
	return NAN


func _jeton_surface(s: Dictionary) -> String:
	var a: Dictionary = s["a"]
	match str(s["c"]):
		"DEPARE", "DRGARE":
			var d1 := float(a.get("DRVAL1", "0"))
			var d2 := float(a.get("DRVAL2", str(d1)))
			if not quatre_teintes:              # J18 : deux teintes de part et d'autre de la profondeur de sécurité
				return jeton_profondeur(d1, d2, profondeur_securite, profondeur_securite, profondeur_securite)
			return jeton_profondeur(d1, d2, profondeur_faible, profondeur_securite, profondeur_grande)
		"UNSARE":
			return "NODTA"
		"LNDARE":
			return "LANDA"
		"BUISGL", "SILTNK":
			return "CHBRN"
		"SLCONS", "PONTON", "MORFAC", "CAUSWY", "DRYDOC", "FLODOC":
			return "CHGRF"
		"TSEZNE":
			return "TRFCF"
	return ""


## Aplats d'une cellule en un maillage (couleurs des profondeurs en vigueur).
func _construire_aplats(cellule: CelluleRendu) -> void:
	var sommets := PackedVector2Array()
	var couleurs := PackedColorArray()
	var indices := PackedInt32Array()
	for s in cellule.surfaces:
		var jeton := _jeton_surface(s)
		if jeton.is_empty() or categorie(str(s["c"])) > categorie_max:
			continue
		var teinte := c(jeton)
		if str(s["c"]) == "TSEZNE":
			teinte.a = 0.35
		var base := sommets.size()
		var points: PackedVector2Array = s["sommets"]
		sommets.append_array(points)
		var bloc := PackedColorArray()
		bloc.resize(points.size())
		bloc.fill(teinte)
		couleurs.append_array(bloc)
		for i: int in s["indices"]:
			indices.append(base + i)
	cellule.aplats = null
	cellule.aplats_faits = true
	if indices.is_empty():
		return
	var tableaux := []
	tableaux.resize(Mesh.ARRAY_MAX)
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	tableaux[Mesh.ARRAY_COLOR] = couleurs
	tableaux[Mesh.ARRAY_INDEX] = indices
	cellule.aplats = ArrayMesh.new()
	cellule.aplats.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)


# --- Choix des cellules (J11c) -------------------------------------------------------------------------------------

## Dénominateur de l'échelle d'affichage (1:N) pour une échelle de px par m.
static func denominateur(echelle_px: float) -> float:
	return 1.0 / maxf(echelle_px * TAILLE_PIXEL_M, 1e-12)


## Cellules à dessiner pour la vue `vue` (repère de la carte) au dénominateur d'affichage `d`, de l'usage le plus petit
## au plus grand (voir l'en-tête).
static func choisir_cellules(cellules_zone: Array, vue: Rect2, d: float) -> Array[CelluleRendu]:
	var visibles: Array[CelluleRendu] = []
	var usage_min := 1 << 30
	for cellule: CelluleRendu in cellules_zone:
		if cellule.recoupe(vue):
			visibles.append(cellule)
			usage_min = mini(usage_min, cellule.usage)
	var choisies: Array[CelluleRendu] = []
	var usage_couvrant := -1
	for cellule in visibles:
		if cellule.usage == usage_min or cellule.echelle <= 0.0 or d <= FACTEUR_SOUS_ECHELLE * cellule.echelle:
			choisies.append(cellule)
			if cellule.recoupe(vue, true):
				usage_couvrant = maxi(usage_couvrant, cellule.usage)
	if usage_couvrant >= 0:
		choisies = choisies.filter(func(cellule: CelluleRendu) -> bool: return cellule.usage >= usage_couvrant)
	choisies.sort_custom(func(a: CelluleRendu, b: CelluleRendu) -> bool:
		return a.usage < b.usage if a.usage != b.usage else a.echelle > b.echelle)
	return choisies


## Noms des cellules dessinées à la dernière image (essais, mentions).
func cellules_dessinees() -> PackedStringArray:
	var noms := PackedStringArray()
	for cellule in _dessinees:
		noms.append(cellule.nom)
	return noms


## J18 (ECDIS) : cellules dessinées à la dernière image (emprise, échelle de compilation : mention Overscale).
func cellules_rendu_dessinees() -> Array[CelluleRendu]:
	return _dessinees


## J18 (Chart Query de l'ECDIS) : données de rendu des cellules de la zone affichée (petite échelle d'abord).
func rendus_zone() -> Array[Dictionary]:
	return _actives


## J18 (ECDIS, échelle automatique) : échelle de compilation de la cellule d'usage le plus grand qui contient le point
## (repère de la carte) ; 0 : aucune.
func echelle_au_point(point: Vector2) -> float:
	var choisie: CelluleRendu = null
	for cellule in _cellules:
		if cellule.echelle > 0.0 and (cellule.illimitee or cellule.emprise.has_point(point)) \
				and (choisie == null or cellule.usage > choisie.usage):
			choisie = cellule
	return choisie.echelle if choisie != null else 0.0


# --- Dessin ------------------------------------------------------------------------------------------------------

func _vue() -> Transform2D:
	return carte.call("vue_ecran") if carte != null else Transform2D.IDENTITY


func _echelle() -> float:
	return float(carte.call("echelle_px_par_m")) if carte != null else 1.0


## Rectangle (boîte englobante) de l'écran, ou du rectangle `ecran` de l'écran, dans le repère de la carte ; J18 : par
## ses quatre coins (vue tournée, cap en haut).
func _vue_carte(vue: Transform2D, ecran := Rect2()) -> Rect2:
	var r := ecran if ecran.has_area() else Rect2(Vector2.ZERO, size)
	var inverse := vue.affine_inverse()
	var boite := Rect2(inverse * r.position, Vector2.ZERO)
	for coin: Vector2 in [Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]:
		boite = boite.expand(inverse * coin)
	return boite


## Couche du fond (chaque image) : fond sans donnée et aplats des cellules choisies ; la couche des traits et symboles
## n'est refaite qu'au besoin (_doit_refaire), sinon seulement déplacée ; la couche du dessus (canevas, mentions) suit.
func _draw() -> void:
	if _actives.is_empty():
		_image_couche.visible = false
		_dessus.queue_redraw()
		return
	_image_couche.visible = true
	var ecran := Rect2(Vector2.ZERO, size)
	_cible.draw_rect(ecran, c("NODTA"))
	# Une cellule reçue n'est construite qu'une fois (cache _preparees) : les aplats déjà faits ne sont refaits que si
	# les réglages de couleur ou de catégorie ont changé (_aplats_a_refaire). Au chargement, une cellule neuve par image.
	var _construit := false
	for cellule in _cellules:
		if _aplats_a_refaire or not cellule.aplats_faits:
			if _construit and not _aplats_a_refaire:
				queue_redraw.call_deferred()
				break
			_construire_aplats(cellule)
			_construit = true
	_aplats_a_refaire = false
	if _construit:
		_a_refaire = true
	var vue := _vue()
	var echelle := _echelle()
	var vue_carte := _vue_carte(vue)
	var choisies := choisir_cellules(_cellules, vue_carte, denominateur(echelle))
	for cellule in choisies:
		if cellule.aplats != null:
			_cible.draw_mesh(cellule.aplats, null, vue)
	var rapport := echelle / maxf(_echelle_ref, 1e-12)
	var facteur := _facteur_ecran()
	var meme_contenu := not _a_refaire and choisies == _dessinees and size == _taille_ref and facteur == _facteur_ref \
			and is_equal_approx(vue.get_rotation(), _vue_ref.get_rotation())
	# J18 : la vue doit rester dans l'image déplacée (repère de l'écran : vaut aussi pour une vue tournée).
	if meme_contenu and echelle == _echelle_ref and Rect2(_cadre_ref.position + vue.origin - _vue_ref.origin,
			_cadre_ref.size).encloses(Rect2(Vector2.ZERO, size)):
		_image_couche.position = _origine_image + (vue.origin - _vue_ref.origin)        # déplacement seul
		_image_couche.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	elif meme_contenu and rapport > 1.0 / RAPPORT_ZOOM_MAX and rapport < RAPPORT_ZOOM_MAX:
		# Zoom en cours : l'image est agrandie ou réduite autour de la vue, refaite quand le zoom s'arrête.
		_image_couche.position = vue.origin + (_origine_image - _vue_ref.origin) * rapport
		_image_couche.size = Vector2(_vue_couche.size) * rapport / facteur
		_image_couche.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		_refaire_apres = Time.get_ticks_msec() + DELAI_ZOOM_MS
	else:
		_refaire_apres = 0
		_a_refaire = false
		_dessinees = choisies
		_vue_ref = vue
		_echelle_ref = echelle
		_taille_ref = size
		_facteur_ref = facteur
		var marge := minf(MARGE_COUCHE, maxf(0.0, (COTE_IMAGE_MAX / (maxf(size.x, size.y) * facteur) - 1.0) * 0.5))
		var cadre := Rect2(-size * marge, size * (1.0 + 2.0 * marge))      # vue élargie, repère de l'écran
		_cadre_ref = cadre
		_rect_ref = _vue_carte(vue, cadre)
		_origine_image = cadre.position.floor()
		# Image aux pixels de l'écran (échelle du texte du poste : content_scale_factor), affichée à la taille logique.
		_vue_couche.size = Vector2i(clampi(ceili((cadre.end.x - _origine_image.x) * facteur), 1, COTE_IMAGE_MAX),
				clampi(ceili((cadre.end.y - _origine_image.y) * facteur), 1, COTE_IMAGE_MAX))
		_couche.scale = Vector2(facteur, facteur)
		_couche.position = -_origine_image * facteur
		_couche.queue_redraw()
		_vue_couche.render_target_update_mode = SubViewport.UPDATE_ONCE
		_image_couche.position = _origine_image
		_image_couche.size = Vector2(_vue_couche.size) / facteur
		_image_couche.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_dessus.queue_redraw()


## J11c : couche des traits, tirets, symboles, textes et sondes, dessinée pour la vue de référence élargie de
## MARGE_COUCHE de chaque côté ; un déplacement de la vue ne fait que la déplacer (positions à l'écran inchangées à la
## même échelle).
func _dessiner_couche() -> void:
	_cible = _couche
	var vue := _vue_ref
	var echelle := _echelle_ref
	var d := denominateur(echelle)
	var rect := _rect_ref
	var ecran := _cadre_ref
	var securite := isobathe_securite() if securite_marquee else NAN
	for rang in _dessinees.size():
		var cellule := _dessinees[rang]
		var exclusions: Array[Rect2] = []
		for k in range(rang + 1, _dessinees.size()):
			if _dessinees[k].usage > cellule.usage and not _dessinees[k].illimitee:
				exclusions.append(_dessinees[k].emprise)
		var niveau := cellule.niveau(echelle)
		_dessiner_traits(cellule, niveau, vue, rect, d, echelle, securite, exclusions)
		_dessiner_tirets(cellule.tirets[niveau], vue, rect, d, ecran, exclusions)
	var occupation := {}
	# Symboles et textes d'abord (leurs places réservées), puis les valeurs des isobathes et les sondes là où il reste de
	# la place ; cellules fines d'abord, objets d'une cellule lâche omis dans l'emprise d'une cellule plus fine dessinée.
	var liste := []
	var marge := rect.grow(60.0 / maxf(echelle, 1e-9))
	for rang in range(_dessinees.size() - 1, -1, -1):
		var cellule := _dessinees[rang]
		for cle: Vector2i in _blocs(marge, BLOC, cellule.blocs_points):
			for indice: int in cellule.blocs_points[cle]:
				var p: Dictionary = cellule.points[indice]
				if _sous_scamin(p["scamin"], d) or int(p["cat"]) > categorie_max:
					continue
				if not montre("balisage") and est_balisage(p):
					continue
				if _dans_plus_fine(p["position"], rang):
					continue
				var position: Vector2 = vue * (p["position"] as Vector2)
				if ecran.grow(60.0).has_point(position):
					liste.append([p, position])
	_dessiner_points(liste, occupation)
	if montre("isobathes") and categorie_max >= TOUT:
		_dessiner_valeurs_isobathes(vue, rect, d, ecran, occupation)
	if montre("sondes") and categorie_max >= TOUT:
		var seuil := securite if is_finite(securite) or not securite_marquee else profondeur_securite
		_dessiner_sondes(vue, rect, d, profondeur_sondes if is_finite(profondeur_sondes) else seuil, occupation, ecran)
	_cible = self


## Couche du dessus (chaque image) : canevas et mentions.
func _dessiner_dessus() -> void:
	if _actives.is_empty():
		return
	_cible = _dessus
	if canevas:
		_dessiner_canevas()
	if avant_mentions.is_valid():
		avant_mentions.call(_dessus)
	_dessiner_mentions()
	_cible = self


## Vrai si le point (repère de la carte) est dans l'emprise d'une cellule dessinée d'usage plus grand que celle de
## rang `rang`.
func _dans_plus_fine(point: Vector2, rang: int) -> bool:
	var usage := _dessinees[rang].usage
	for k in range(rang + 1, _dessinees.size()):
		var autre := _dessinees[k]
		if autre.usage > usage and (autre.illimitee or autre.emprise.has_point(point)):
			return true
	return false


## Clés des blocs (côté `cote`) qui recoupent le rectangle ; toutes les clés de `blocs` si la plage est plus longue.
static func _blocs(rect: Rect2, cote: float, blocs: Dictionary) -> Array:
	var i0 := floori(rect.position.x / cote)
	var i1 := floori(rect.end.x / cote)
	var j0 := floori(rect.position.y / cote)
	var j1 := floori(rect.end.y / cote)
	if (i1 - i0 + 1) * (j1 - j0 + 1) > blocs.size():
		return blocs.keys().filter(func(cle: Vector2i) -> bool:
			return cle.x >= i0 and cle.x <= i1 and cle.y >= j0 and cle.y <= j1)
	var cles := []
	for i in range(i0, i1 + 1):
		for j in range(j0, j1 + 1):
			var cle := Vector2i(i, j)
			if blocs.has(cle):
				cles.append(cle)
	return cles


## Traits d'une cellule au niveau de détail `niveau` : blocs de la vue seulement (débord d'un demi-bloc), styles sous
## leur SCAMIN omis ; parties dans les `exclusions` (emprises des cellules plus fines dessinées par-dessus) retirées.
func _dessiner_traits(cellule: CelluleRendu, niveau: int, vue: Transform2D, vue_carte: Rect2, d: float,
		echelle: float, securite: float, exclusions: Array[Rect2] = []) -> void:
	var cote := CelluleRendu.bloc(niveau)
	var rect := vue_carte.grow(cote * 0.5)
	for style: String in cellule.traits[niveau]:
		var scamin: float = cellule.scamins.get(style, 0.0)
		if _sous_scamin(scamin, d):
			continue
		var base := style.get_slice("@", 0).get_slice("#", 0)
		var cat := style.get_slice("@", 0).get_slice("#", 1).to_int() if "#" in style else STANDARD
		if base == "batiment" and echelle < ECHELLE_BORDS_BATIMENTS:
			continue
		var isobathe := base.begins_with("isobathe:")
		var valeur := float(base.trim_prefix("isobathe:")) if isobathe else NAN
		var de_securite := is_finite(securite) and absf(valeur - securite) < 1e-6
		if isobathe and not de_securite and (not montre("isobathes") or categorie_max < TOUT):
			continue                                     # l'isobathe de sécurité reste, comme sur un ECDIS
		if not isobathe and cat > categorie_max:
			continue                                     # J18 : catégorie d'affichage non montrée
		var blocs: Dictionary = cellule.traits[niveau][style]
		var segments := PackedVector2Array()
		for cle: Vector2i in _blocs(rect, cote, blocs):
			var boite := Rect2(Vector2(cle) * cote, Vector2(cote, cote)).grow(cote * 0.5)
			var touchees := exclusions.filter(func(e: Rect2) -> bool: return e.intersects(boite))
			if touchees.is_empty():
				segments.append_array(blocs[cle])
			elif not touchees.any(func(e: Rect2) -> bool: return e.encloses(boite)):
				segments.append_array(_hors_de(blocs[cle], touchees))
		if segments.is_empty():
			continue
		segments = vue * segments
		var jeton := "CHGRD"
		var largeur := TRAIT_FIN
		if isobathe:
			jeton = "DEPCN"
			if de_securite:
				jeton = "DEPSC"
				largeur = TRAIT_FORT
		elif base == "cote":
			jeton = "CSTLN"
			largeur = TRAIT
		elif base == "batiment":
			_cible.draw_multiline(segments, c("CHBRN").darkened(0.35), TRAIT_FIN, true)
			continue
		elif base == "ouvrage":
			jeton = "CHBLK"
		_cible.draw_multiline(segments, c(jeton), largeur, true)


func _dessiner_tirets(tirets: Array, vue: Transform2D, vue_carte: Rect2, d: float, cadre: Rect2,
		exclusions: Array[Rect2] = []) -> void:
	var par_jeton := {}
	var ecran := cadre.grow(20.0)
	for ligne: Dictionary in tirets:
		var boite_ligne := (ligne["boite"] as Rect2).grow(1.0)
		if not boite_ligne.intersects(vue_carte):
			continue
		if _sous_scamin(ligne["scamin"], d) or int(ligne["cat"]) > categorie_max:
			continue
		if exclusions.any(func(e: Rect2) -> bool: return e.encloses(boite_ligne)):
			continue                                     # sous une cellule plus fine
		var points := vue * (ligne["points"] as PackedVector2Array)
		var segments: PackedVector2Array = par_jeton.get(ligne["jeton"], PackedVector2Array())
		var reste := 0.0                                  # position dans le motif (tiret puis blanc)
		for k in points.size() - 1:
			var a := points[k]
			var b := points[k + 1]
			if not ecran.has_point(a) and not ecran.has_point(b) and not ecran.intersects(Rect2(a, Vector2.ZERO).expand(b)):
				reste = fmod(reste + a.distance_to(b), TIRET + BLANC)
				continue
			var longueur := a.distance_to(b)
			if longueur <= 0.0:
				continue
			var direction := (b - a) / longueur
			var s := 0.0
			while s < longueur:
				var phase := fmod(reste + s, TIRET + BLANC)
				if phase < TIRET:
					var fin := minf(longueur, s + TIRET - phase)
					segments.append(a + direction * s)
					segments.append(a + direction * fin)
					s = fin
				else:
					s += TIRET + BLANC - phase
			reste = fmod(reste + longueur, TIRET + BLANC)
		par_jeton[ligne["jeton"]] = segments
	for jeton: String in par_jeton:
		var segments: PackedVector2Array = par_jeton[jeton]
		if not segments.is_empty():
			_cible.draw_multiline(segments, c(jeton), TRAIT_FIN, true)


## Segments (paires de points) privés de leurs parties dans les rectangles `exclusions`.
static func _hors_de(segments: PackedVector2Array, exclusions: Array) -> PackedVector2Array:
	var sortie := PackedVector2Array()
	for k in range(0, segments.size() - 1, 2):
		var morceaux: Array[Vector2] = [segments[k], segments[k + 1]]
		for e: Rect2 in exclusions:
			var restants: Array[Vector2] = []
			for m in range(0, morceaux.size(), 2):
				restants.append_array(_moins_rect(morceaux[m], morceaux[m + 1], e))
			morceaux = restants
		for point in morceaux:
			sortie.append(point)
	return sortie


## Parties (paires de points) du segment [a, b] hors du rectangle `r` (Liang-Barsky).
static func _moins_rect(a: Vector2, b: Vector2, r: Rect2) -> Array[Vector2]:
	var d := b - a
	var t0 := 0.0
	var t1 := 1.0
	for bord: Array in [[-d.x, a.x - r.position.x], [d.x, r.end.x - a.x], [-d.y, a.y - r.position.y],
			[d.y, r.end.y - a.y]]:
		var pente: float = bord[0]
		var ecart: float = bord[1]
		if pente == 0.0:
			if ecart < 0.0:
				return [a, b]                          # parallèle et dehors
			continue
		var t := ecart / pente
		if pente < 0.0:
			t0 = maxf(t0, t)
		else:
			t1 = minf(t1, t)
	if t0 >= t1:
		return [a, b]                                  # ne traverse pas le rectangle
	var sortie: Array[Vector2] = []
	if t0 > 0.0:
		sortie.append_array([a, a + d * t0])
	if t1 < 1.0:
		sortie.append_array([a + d * t1, b])
	return sortie


## Vrai si le cadre (px) recoupe une place prise ; sinon il est pris (`_reserver`).
func _occupe(occupation: Dictionary, cadre: Rect2) -> bool:
	for i in range(floori(cadre.position.x / CASE_OCCUPATION), floori(cadre.end.x / CASE_OCCUPATION) + 1):
		for j in range(floori(cadre.position.y / CASE_OCCUPATION), floori(cadre.end.y / CASE_OCCUPATION) + 1):
			for autre: Rect2 in occupation.get(Vector2i(i, j), []):
				if autre.intersects(cadre):
					return true
	_reserver(occupation, cadre)
	return false


## Cadre (px) pris sans condition (symboles : ni texte ni sonde par-dessus).
func _reserver(occupation: Dictionary, cadre: Rect2) -> void:
	for i in range(floori(cadre.position.x / CASE_OCCUPATION), floori(cadre.end.x / CASE_OCCUPATION) + 1):
		for j in range(floori(cadre.position.y / CASE_OCCUPATION), floori(cadre.end.y / CASE_OCCUPATION) + 1):
			var cle := Vector2i(i, j)
			if not occupation.has(cle):
				occupation[cle] = []
			occupation[cle].append(cadre)


const CASE_OCCUPATION := 24.0          # px : côté des cases de rangement des places prises


## Sondes des cellules dessinées (blocs de la vue), cellules fines d'abord, à ECART_SONDES px au moins les unes des
## autres et hors des places prises.
func _dessiner_sondes(vue: Transform2D, vue_carte: Rect2, d: float, securite: float, occupation: Dictionary,
		ecran: Rect2) -> void:
	var police := get_theme_default_font()
	var dernieres := {}
	for rang in range(_dessinees.size() - 1, -1, -1):
		var cellule := _dessinees[rang]
		if _sous_scamin(cellule.scamin_sondes, d):
			continue
		for cle: Vector2i in _blocs(vue_carte, BLOC, cellule.sondes):
			var positions: PackedVector2Array = cellule.sondes[cle][0]
			var cotes: PackedFloat32Array = cellule.sondes[cle][1]
			var ecrans := vue * positions
			for k in ecrans.size():
				var p := ecrans[k]
				if not ecran.has_point(p):
					continue
				var case := Vector2i(floori(p.x / ECART_SONDES), floori(p.y / ECART_SONDES))
				var morceaux := texte_sonde(cotes[k])
				if morceaux.is_empty() or dernieres.has(case) or _dans_plus_fine(positions[k], rang):
					continue                      # cote découvrante (non écrite) : la case reste à une autre sonde
				dernieres[case] = true
				var teinte := c("SNDG2") if cotes[k] < securite else c("SNDG1")      # NAN : aucune sonde marquée
				_ecrire_cote(police, p, morceaux, teinte, occupation)


## Cote (sonde ou valeur d'isobathe : partie entière, décimale en indice) centrée sur `p` (px), si sa place est libre.
func _ecrire_cote(police: Font, p: Vector2, morceaux: PackedStringArray, teinte: Color, occupation: Dictionary) -> void:
	if morceaux.is_empty():
		return
	var largeur := _largeur(police, morceaux[0], TAILLE_SONDE)
	var largeur_decimale := 0.0
	if not morceaux[1].is_empty():
		largeur_decimale = _largeur(police, morceaux[1], TAILLE_SONDE - 3)
	var origine := Vector2(p.x - (largeur + largeur_decimale) * 0.5, p.y + TAILLE_SONDE * 0.35)
	if _occupe(occupation, Rect2(origine - Vector2(0.0, TAILLE_SONDE), Vector2(largeur + largeur_decimale,
			TAILLE_SONDE + 3.0))):
		return
	_cible.draw_string(police, origine, morceaux[0], HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_SONDE, teinte)
	if not morceaux[1].is_empty():
		_cible.draw_string(police, origine + Vector2(largeur, 3.0), morceaux[1], HORIZONTAL_ALIGNMENT_LEFT, -1,
				TAILLE_SONDE - 3, teinte)


## Valeurs des isobathes (VALDCO) sur leur ligne, tous les PAS_VALEURS_ISOBATHES px à l'écran, là où il reste de la
## place ; parties dans l'emprise d'une cellule plus fine dessinée omises.
func _dessiner_valeurs_isobathes(vue: Transform2D, vue_carte: Rect2, d: float, ecran: Rect2,
		occupation: Dictionary) -> void:
	var police := get_theme_default_font()
	var teinte := c("DEPCN")
	for rang in range(_dessinees.size() - 1, -1, -1):
		var cellule := _dessinees[rang]
		for ligne: Dictionary in cellule.isobathes[cellule.niveau(_echelle_ref)]:
			if _sous_scamin(ligne["scamin"], d):
				continue
			if not (ligne["boite"] as Rect2).grow(1.0).intersects(vue_carte):
				continue
			var morceaux := texte_sonde(ligne["valeur"])
			var points: PackedVector2Array = ligne["points"]
			var ecrans := vue * points
			var prochaine := PAS_VALEURS_ISOBATHES * 0.5        # abscisse curviligne (px) de la prochaine valeur
			var parcouru := 0.0
			for k in ecrans.size() - 1:
				var longueur := ecrans[k].distance_to(ecrans[k + 1])
				while prochaine <= parcouru + longueur:
					var t := (prochaine - parcouru) / longueur
					var p := ecrans[k].lerp(ecrans[k + 1], t)
					if ecran.has_point(p) and not _dans_plus_fine(points[k].lerp(points[k + 1], t), rang):
						_ecrire_cote(police, p, morceaux, teinte, occupation)
					prochaine += PAS_VALEURS_ISOBATHES
				parcouru += longueur


var _largeurs := {}                   # J11c : largeur des textes (taille|texte → px)


func _largeur(police: Font, texte: String, taille: int) -> float:
	var cle := "%d|%s" % [taille, texte]
	if not _largeurs.has(cle):
		if _largeurs.size() > 4096:
			_largeurs.clear()
		_largeurs[cle] = police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	return _largeurs[cle]


## Couleurs d'une marque (attribut COLOUR) en couleurs de la palette ; au moins une.
func _couleurs_marque(a: Dictionary) -> Array[Color]:
	var cle := str(a.get("COLOUR", ""))     # J11c : en cache par couleurs
	if _couleurs_marques.has(cle):
		return _couleurs_marques[cle]
	var couleurs: Array[Color] = []
	for code in str(a.get("COLOUR", "")).split(",", false):
		couleurs.append(c(COULEURS_S57.get(code.strip_edges(), "CHGRD")))
	if couleurs.is_empty():
		couleurs.append(c("CHGRD"))
	_couleurs_marques[cle] = couleurs
	return couleurs


var _couleurs_marques := {}


## Vrai pour une aide à la navigation (case « Balisage ») : bouée, balise, bateau-feu, voyant, feu.
static func est_balisage(p: Dictionary) -> bool:
	var k: String = p["k"]
	return p["c"] == "LIGHTS" or k.begins_with("bouee:") or k.begins_with("balise:") or k == "voyant" or k == "bateau_feu"


## Place (px) d'un symbole dessiné à `o`, prise avant les textes et les sondes ; vide pour un nom seul, un voyant ou un
## feu (éclat et secteurs laissés libres : le caractère du feu s'écrit à côté de l'éclat).
static func cadre_symbole(k: String, o: Vector2) -> Rect2:
	if k == "nom" or k == "voyant" or k == "feu":
		return Rect2()
	if k.begins_with("bouee:") or k.begins_with("balise:"):
		return Rect2(o + Vector2(-7.0, -22.0), Vector2(14.0, 23.0))     # corps, voyant et flottaison
	if k == "bateau_feu":
		return Rect2(o + Vector2(-12.0, -6.0), Vector2(24.0, 12.0))      # coque et mât (LITVES02, LITFLT02)
	return Rect2(o - Vector2(6.0, 6.0), Vector2(12.0, 12.0))             # amers, postes et petits symboles (rayon 6 au plus)


## Symboles et textes des objets ponctuels visibles (`liste` : [objet, position à l'écran]).
func _dessiner_points(liste: Array, occupation: Dictionary) -> void:
	var police := get_theme_default_font()
	# Secteurs et éclats des feux d'abord, symboles ensuite (leur place prise), textes à la fin.
	for element: Array in liste:
		var p: Dictionary = element[0]
		if p["c"] == "LIGHTS":
			_dessiner_feu(p, element[1])
	for element: Array in liste:
		var p: Dictionary = element[0]
		if p["c"] != "LIGHTS":
			_dessiner_symbole(p, element[1])
			var cadre := cadre_symbole(p["k"], element[1])
			if cadre.has_area():
				_reserver(occupation, cadre)
	_vider_lot()
	# 0.23.0 : textes par priorité (noms de plans d'eau, grands feux, autres feux, le reste) ; chacun essaie plusieurs
	# places autour de son objet, sans jamais en recouvrir un autre : il disparaît s'il n'y en a plus.
	var feux := montre("feux")
	var noms := montre("noms")
	var textes := []
	for element: Array in liste:
		var p: Dictionary = element[0]
		var texte: String = p["x"]
		if texte.is_empty() or p["c"] in ["TOPMAR", "DAYMAR"] or not (feux if p["c"] == "LIGHTS" else noms):
			continue
		textes.append([_priorite_texte(p), element])
	textes.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for rang: Array in textes:
		var p: Dictionary = rang[1][0]
		var o: Vector2 = rang[1][1]
		var texte: String = p["x"]
		var est_feu: bool = p["c"] == "LIGHTS"
		var taille := roundi(TAILLE_TEXTE * echelle_texte)          # J18 : Text Scale de l'ECDIS (1 au poste instructeur)
		var largeur := _largeur(police, texte, taille)
		var places: Array[Vector2]
		if p["k"] == "nom":
			places = [Vector2(-0.5 * largeur, 4.0), Vector2(-0.5 * largeur, 18.0), Vector2(-0.5 * largeur, -10.0)]
		elif est_feu:
			places = [Vector2(10.0, 14.0), Vector2(10.0, -6.0), Vector2(-10.0 - largeur, 14.0),
					Vector2(-10.0 - largeur, -6.0), Vector2(10.0, 28.0), Vector2(10.0, -20.0)]
		else:
			# À 2 px du cadre du symbole (symétrique), 9 px au moins : bouées et petits symboles inchangés, le nom
			# d'un bateau-feu (cadre de ±12 px) hors de son symbole.
			var d := maxf(9.0, cadre_symbole(p["k"], Vector2.ZERO).end.x + 2.0)
			places = [Vector2(d, -6.0), Vector2(d, 14.0), Vector2(-d - largeur, -6.0), Vector2(-d - largeur, 14.0)]
		for place: Vector2 in places:
			var position := o + place
			if not _occupe(occupation, Rect2(position - Vector2(0.0, taille), Vector2(largeur, taille + 3.0))):
				_cible.draw_string(police, position, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, couleur_texte(est_feu))
				break


## Ordre d'écriture des textes : les premiers prennent les meilleures places.
func _priorite_texte(p: Dictionary) -> float:
	if p["c"] == "SEAARE":
		return 0.0
	if p["c"] == "LIGHTS":
		return 1.0 + 1.0 / (1.0 + float(p["a"].get("VALNMR", "0")))    # grands feux d'abord
	return 3.0 if p["c"] == "LNDRGN" else 2.5


## Couleur des noms et des caractères des feux : celle de la S-52 de jour.
func couleur_texte(feu: bool) -> Color:
	return c("CHMGD") if feu else c("CHBLK")


func _jeton_feu(a: Dictionary) -> String:
	var couleurs := str(a.get("COLOUR", "1")).split(",", false)
	match couleurs[0] if not couleurs.is_empty() else "1":
		"3":
			return "LITRD"
		"4":
			return "LITGN"
	return "LITYW"


func _dessiner_feu(p: Dictionary, o: Vector2) -> void:
	var a: Dictionary = p["a"]
	var teinte := c(_jeton_feu(a))
	if a.has("SECTR1") and a.has("SECTR2"):
		# Secteur : relèvements vrais depuis le large ; à l'écran, angle depuis le feu = relèvement + 180°.
		var debut := deg_to_rad(float(a["SECTR1"]) + 180.0)
		var fin := deg_to_rad(float(a["SECTR2"]) + 180.0)
		while fin <= debut:
			fin += TAU
		var gamma := _convergence(p["position"])
		var a0 := debut - gamma - PI * 0.5 + _vue_ref.get_rotation()      # J18 : vue tournée (cap en haut)
		var a1 := fin - gamma - PI * 0.5 + _vue_ref.get_rotation()
		_cible.draw_arc(o, RAYON_SECTEUR, a0, a1, maxi(8, int((a1 - a0) * 24.0)), teinte, 3.0, true)
		for angle: float in [a0, a1]:
			var bout := o + Vector2.from_angle(angle) * RAYON_SECTEUR * 1.25
			_tirets_ecran(o, bout, c("CHBLK"))
		return
	# Éclat (S-52 : « light flare »), pointe vers le feu, orienté à 135°.
	var axe := Vector2.from_angle(deg_to_rad(135.0 - 90.0))
	var normale := Vector2(-axe.y, axe.x)
	var forme := PackedVector2Array([o, o + axe * 14.0 + normale * 3.5, o + axe * 17.0, o + axe * 14.0 - normale * 3.5])
	_lot_polygone(forme, teinte)
	_lot_contour(forme, c("CHBLK"), TRAIT_FIN, true)


func _tirets_ecran(a: Vector2, b: Vector2, teinte: Color) -> void:
	var longueur := a.distance_to(b)
	var direction := (b - a) / maxf(longueur, 1e-6)
	var segments := PackedVector2Array()
	var s := 0.0
	while s < longueur:
		segments.append(a + direction * s)
		segments.append(a + direction * minf(s + 4.0, longueur))
		s += 7.0
	_cible.draw_multiline(segments, teinte, TRAIT_FIN, true)


func _convergence(point_carte: Vector2) -> float:
	if _zone == null:
		return 0.0
	var plan := Repere.plan_depuis_carte(point_carte)
	return _zone.convergence_plan(plan.x, plan.y)


func _dessiner_symbole(p: Dictionary, o: Vector2) -> void:
	var k: String = p["k"]
	if k == "nom":          # 0.23.0 : plan d'eau, quai, ouvrage : leur nom seul
		return
	var a: Dictionary = p["a"]
	var encre := c("CHBLK")
	if k.begins_with("bouee:") or k.begins_with("balise:"):
		_dessiner_marque(k, a, o, encre)
		return
	match k:
		"amer":
			_lot_contour(_cercle(o, 5.0), encre, TRAIT, true)
			_lot_polygone(_cercle(o, 1.5), encre)
		"poste":
			_lot_contour(_cercle(o, 6.0), c("CHMGD"), TRAIT_FIN, true)
		"amarrage":
			_lot_contour(PackedVector2Array([o + Vector2(-2.5, -2.5), o + Vector2(2.5, -2.5), o + Vector2(2.5, 2.5),
					o + Vector2(-2.5, 2.5)]), encre, TRAIT_FIN, true)
		"grue", "signaux", "sauvetage", "pilote", "port", "radar", "porte", "pieu", "reservoir", "radio":
			_lot_contour(_cercle(o, 3.0), c("CHMGD"), TRAIT_FIN, true)
		"epave", "obstruction", "roche":
			_lot_contour(_cercle(o, 5.0), encre, TRAIT_FIN, true)
		"voyant", "feu":
			pass
		"bateau_feu":
			_dessiner_bateau_feu(p["c"] == "LITVES", o, encre)
		_:
			_lot_polygone(_cercle(o, 2.0), encre)


## Bateau-feu (LITVES02 : coque pleine et mât) ou feu flottant (LITFLT02 : coque pleine et rouf), symboles simplifiés de
## la S-52 (bibliothèque de présentation, chartsymbols.xml d'OpenCPN) ; HPGL en 0,01 mm autour du pivot, 0,32 mm par px.
func _dessiner_bateau_feu(navire: bool, o: Vector2, encre: Color) -> void:
	if navire:
		_lot_polygone(PackedVector2Array([o + Vector2(-7.8, 5.7), o + Vector2(-11.6, -0.7), o + Vector2(11.7, -0.7),
				o + Vector2(7.5, 5.7)]), encre)
		_lot_contour(PackedVector2Array([o + Vector2(0.0, -0.7), o + Vector2(0.0, -5.7)]), encre, TRAIT_FIN, false)
	else:
		_lot_polygone(PackedVector2Array([o + Vector2(-9.6, -2.0), o + Vector2(-6.6, 3.5), o + Vector2(6.9, 3.5),
				o + Vector2(9.5, -2.0)]), encre)
		_lot_contour(PackedVector2Array([o + Vector2(-3.3, -2.0), o + Vector2(-3.3, -3.5), o + Vector2(3.3, -3.5),
				o + Vector2(3.3, -2.0)]), encre, TRAIT_FIN, false)


## Marque de balisage : bouée (charpente, cylindrique, conique, sphérique, espar, tonne) ou balise fixe (tourelle,
## pieu, perche), bandes de couleurs (COLPAT 1 horizontales, 2 verticales), voyant selon la famille, à taille constante.
func _dessiner_marque(k: String, a: Dictionary, position: Vector2, encre: Color) -> void:
	var o := Vector2.ZERO                  # J11c : corps autour de l'origine (bandes en cache), puis déplacé
	var morceaux := k.split(":")
	var forme := morceaux[1] if morceaux.size() > 1 else ""
	var famille := morceaux[2] if morceaux.size() > 2 else ""
	var couleurs := _couleurs_marque(a)
	var corps := PackedVector2Array()
	match forme:
		"cylindrique":
			corps = PackedVector2Array([o + Vector2(-4.5, 0.0), o + Vector2(4.5, 0.0), o + Vector2(4.5, -9.0),
					o + Vector2(-4.5, -9.0)])
		"conique":
			corps = PackedVector2Array([o + Vector2(-5.0, 0.0), o + Vector2(5.0, 0.0), o + Vector2(0.0, -11.0)])
		"spherique":
			corps = PackedVector2Array()
			for i in 12:
				corps.append(o + Vector2(0.0, -5.0) + Vector2.from_angle(TAU * i / 12.0) * 5.0)
		"espar", "perche", "pieu":
			corps = PackedVector2Array([o + Vector2(-1.5, 0.0), o + Vector2(1.5, 0.0), o + Vector2(1.5, -13.0),
					o + Vector2(-1.5, -13.0)])
		"tourelle", "treillis":
			corps = PackedVector2Array([o + Vector2(-4.0, 0.0), o + Vector2(4.0, 0.0), o + Vector2(2.5, -12.0),
					o + Vector2(-2.5, -12.0)])
		_:   # charpente, tonne, super-bouée : corps élancé
			corps = PackedVector2Array([o + Vector2(-5.0, 0.0), o + Vector2(5.0, 0.0), o + Vector2(2.5, -12.0),
					o + Vector2(-2.5, -12.0)])
	_remplir_bandes(corps, couleurs, str(a.get("COLPAT", "")), forme, position)
	var deplacement := Transform2D(0.0, position)
	_lot_contour(deplacement * corps, encre, TRAIT_FIN, true)
	if k.begins_with("bouee:"):
		_lot_contour(PackedVector2Array([position + Vector2(-7.0, 0.5), position + Vector2(7.0, 0.5)]), encre,
				TRAIT_FIN, false)                                                              # flottaison
	else:
		_lot_contour(PackedVector2Array([position + Vector2(-6.0, 0.5), position + Vector2(6.0, 0.5)]), encre, TRAIT,
				false)                                                                         # base
	var haut := position + Vector2(0.0, -14.0 if forme not in ["conique", "spherique", "cylindrique"] else -11.0)
	_dessiner_voyant(famille, haut, couleurs, encre)


## Corps d'une marque (autour de l'origine) rempli de ses bandes de couleurs ; J11c : découpe des bandes en cache par
## forme, motif et nombre de couleurs.
func _remplir_bandes(corps: PackedVector2Array, couleurs: Array[Color], motif: String, forme: String,
		position: Vector2) -> void:
	var deplacement := Transform2D(0.0, position)
	if couleurs.size() <= 1 or (motif != "1" and motif != "2"):
		_lot_polygone(deplacement * corps, couleurs[0])
		return
	var cle := "%s|%s|%d" % [forme, motif, couleurs.size()]
	if not _bandes.has(cle):
		_bandes[cle] = _decouper_bandes(corps, couleurs.size(), motif)
	for morceau: Array in _bandes[cle]:
		_lot_polygone(deplacement * (morceau[1] as PackedVector2Array), couleurs[morceau[0]])


var _bandes := {}                     # J11c : forme|motif|nombre → [[rang de la couleur, polygone]]


static func _decouper_bandes(corps: PackedVector2Array, nombre: int, motif: String) -> Array:
	var sortie := []
	var boite := Rect2(corps[0], Vector2.ZERO)
	for point in corps:
		boite = boite.expand(point)
	for i in nombre:
		var bande: Rect2
		if motif == "1":                 # horizontales, de haut en bas
			var h := boite.size.y / nombre
			bande = Rect2(Vector2(boite.position.x - 1.0, boite.position.y + i * h), Vector2(boite.size.x + 2.0, h))
		else:
			var l := boite.size.x / nombre
			bande = Rect2(Vector2(boite.position.x + i * l, boite.position.y - 1.0), Vector2(l, boite.size.y + 2.0))
		var morceau := Geometry2D.intersect_polygons(corps, PackedVector2Array([bande.position,
				Vector2(bande.end.x, bande.position.y), bande.end, Vector2(bande.position.x, bande.end.y)]))
		for polygone in morceau:
			sortie.append([i, polygone])
	return sortie


# --- Lot des symboles (J11c) : aplats en un seul tableau de triangles, traits groupés par couleur et largeur ----------
var _lot_sommets := PackedVector2Array()
var _lot_couleurs := PackedColorArray()
var _lot_indices := PackedInt32Array()
var _lot_traits := {}                 # largeur → {couleur → segments}
const _CERCLE := 12                   # côtés d'un petit cercle de symbole


## Polygone convexe (aplat d'un symbole) ajouté au lot, en éventail.
func _lot_polygone(points: PackedVector2Array, couleur: Color) -> void:
	if points.size() < 3:
		return
	var base := _lot_sommets.size()
	_lot_sommets.append_array(points)
	var bloc := PackedColorArray()
	bloc.resize(points.size())
	bloc.fill(couleur)
	_lot_couleurs.append_array(bloc)
	for r in range(1, points.size() - 1):
		_lot_indices.append(base)
		_lot_indices.append(base + r)
		_lot_indices.append(base + r + 1)


## Polyligne (fermée ou non) ajoutée au lot des traits de sa couleur et de sa largeur.
func _lot_contour(points: PackedVector2Array, couleur: Color, largeur: float, ferme: bool) -> void:
	if not _lot_traits.has(largeur):
		_lot_traits[largeur] = {}
	var par_couleur: Dictionary = _lot_traits[largeur]
	var segments: PackedVector2Array = par_couleur.get(couleur, PackedVector2Array())
	var bornes := points.size() if ferme else points.size() - 1
	for k in bornes:
		segments.append(points[k])
		segments.append(points[(k + 1) % points.size()])
	par_couleur[couleur] = segments


## Dessine le lot (un appel pour les aplats, un par couleur et largeur de trait) et le vide.
func _vider_lot() -> void:
	if not _lot_indices.is_empty():
		RenderingServer.canvas_item_add_triangle_array(_cible.get_canvas_item(), _lot_indices, _lot_sommets, _lot_couleurs)
	for largeur: float in _lot_traits:
		for couleur: Color in _lot_traits[largeur]:
			_cible.draw_multiline(_lot_traits[largeur][couleur], couleur, largeur, true)
	_lot_sommets = PackedVector2Array()
	_lot_couleurs = PackedColorArray()
	_lot_indices = PackedInt32Array()
	_lot_traits = {}


## Petit cercle (polygone de _CERCLE côtés).
static func _cercle(centre: Vector2, rayon: float) -> PackedVector2Array:
	var points := PackedVector2Array()
	points.resize(_CERCLE)
	for i in _CERCLE:
		points[i] = centre + Vector2.from_angle(TAU * i / _CERCLE) * rayon
	return points


## Cône d'un voyant (base à `base_y` sous `haut`), pointe en haut ou en bas.
static func _cone(haut: Vector2, base_y: float, pointe_haut: bool) -> PackedVector2Array:
	if pointe_haut:
		return PackedVector2Array([haut + Vector2(-3.5, base_y), haut + Vector2(3.5, base_y),
				haut + Vector2(0.0, base_y - 5.0)])
	return PackedVector2Array([haut + Vector2(-3.5, base_y - 5.0), haut + Vector2(3.5, base_y - 5.0),
			haut + Vector2(0.0, base_y)])


func _dessiner_voyant(famille: String, haut: Vector2, couleurs: Array[Color], encre: Color) -> void:
	var teinte := encre if famille.begins_with("cardinale") else couleurs[0]
	match famille:
		"cardinale_nord":
			_lot_polygone(_cone(haut, -1.0, true), teinte)
			_lot_polygone(_cone(haut, -7.0, true), teinte)
		"cardinale_sud":
			_lot_polygone(_cone(haut, -1.0, false), teinte)
			_lot_polygone(_cone(haut, -7.0, false), teinte)
		"cardinale_est":
			_lot_polygone(_cone(haut, -1.0, false), teinte)
			_lot_polygone(_cone(haut, -7.0, true), teinte)
		"cardinale_ouest":
			_lot_polygone(_cone(haut, -1.0, true), teinte)
			_lot_polygone(_cone(haut, -7.0, false), teinte)
		"laterale_babord":
			_lot_polygone(PackedVector2Array([haut + Vector2(-3.0, -6.0), haut + Vector2(3.0, -6.0),
					haut + Vector2(3.0, -1.0), haut + Vector2(-3.0, -1.0)]), teinte)
		"laterale_tribord":
			_lot_polygone(_cone(haut, -1.0, true), teinte)
		"eaux_saines":
			_lot_polygone(_cercle(haut + Vector2(0.0, -4.0), 3.0), teinte)
		"danger_isole":
			_lot_polygone(_cercle(haut + Vector2(0.0, -3.0), 2.2), encre)
			_lot_polygone(_cercle(haut + Vector2(0.0, -8.0), 2.2), encre)
		"speciale":
			_lot_contour(PackedVector2Array([haut + Vector2(-3.0, -7.0), haut + Vector2(3.0, -1.0)]), teinte, TRAIT,
					false)
			_lot_contour(PackedVector2Array([haut + Vector2(-3.0, -1.0), haut + Vector2(3.0, -7.0)]), teinte, TRAIT,
					false)


## Canevas de latitudes et de longitudes (minutes), cotes sur les bords de la carte. J11c : lignes calculées (repère de
## la carte) sur une étendue de trois vues de côté et gardées tant que la vue y reste au même pas ; à chaque image,
## seulement transformées à l'écran.
func _dessiner_canevas() -> void:
	if _zone == null or carte == null:
		return
	var vue := _vue()
	var bornes := _bornes_wgs84(vue.affine_inverse(), Rect2(Vector2.ZERO, size))
	var px_par_minute := _echelle() * 1852.0
	var pas := pas_canevas(px_par_minute) / 60.0
	var decimales := 1 if pas * 60.0 < 1.0 else 0
	var etendue: Rect2 = _canevas.get("etendue", Rect2())
	var vue_wgs := Rect2(bornes[1], bornes[0], 0.0, 0.0).expand(Vector2(bornes[3], bornes[2]))
	if _canevas.get("pas", 0.0) != pas or _canevas.get("zone", "") != _zone.nom or not etendue.encloses(vue_wgs):
		var large := _bornes_wgs84(vue.affine_inverse(), Rect2(-size, size * 3.0))
		_canevas = {"pas": pas, "zone": _zone.nom, "lignes": _lignes_canevas(large, pas),
				"etendue": Rect2(large[1], large[0], 0.0, 0.0).expand(Vector2(large[3], large[2]))}
	var teinte := c("CHGRD")
	teinte.a = 0.8
	var police := get_theme_default_font()
	var segments := PackedVector2Array()
	var ecran := Rect2(Vector2.ZERO, size)
	for ligne: Array in _canevas["lignes"]:
		var points := vue * (ligne[2] as PackedVector2Array)
		var boite := Rect2(points[0], Vector2.ZERO)
		for point in points:
			boite = boite.expand(point)
		if not boite.grow(1.0).intersects(ecran):
			continue
		for i in points.size() - 1:
			segments.append(points[i])
			segments.append(points[i + 1])
		var latitude: bool = ligne[0]
		var bord := _intersection_bord(points, latitude)
		if latitude and is_finite(bord.y):
			_etiquette(police, Vector2(4.0, bord.y - 3.0), texte_angle(ligne[1], true, decimales))
		elif not latitude and is_finite(bord.x):
			_etiquette(police, Vector2(bord.x + 3.0, size.y - 52.0), texte_angle(ligne[1], false, decimales))
	if not segments.is_empty():
		_cible.draw_multiline(segments, teinte, TRAIT_FIN, true)


var _canevas := {}                    # J11c : pas, zone, étendue (lon, lat), lignes [latitude ?, valeur, points]


## [lat_min, lon_min, lat_max, lon_max] des coins d'un rectangle de l'écran.
func _bornes_wgs84(inverse: Transform2D, rect: Rect2) -> Array[float]:
	var bornes: Array[float] = [INF, INF, -INF, -INF]
	for coin: Vector2 in [rect.position, Vector2(rect.end.x, rect.position.y), rect.end,
			Vector2(rect.position.x, rect.end.y)]:
		var plan := Repere.plan_depuis_carte(inverse * coin)
		var wgs := _zone.wgs84_depuis_plan(plan.x, plan.y)
		bornes[0] = minf(bornes[0], wgs[0])
		bornes[1] = minf(bornes[1], wgs[1])
		bornes[2] = maxf(bornes[2], wgs[0])
		bornes[3] = maxf(bornes[3], wgs[1])
	return bornes


## Parallèles et méridiens au pas `pas` (degrés) dans les bornes, en points du repère de la carte.
func _lignes_canevas(bornes: Array[float], pas: float) -> Array:
	var lignes := []
	var lat := ceilf(bornes[0] / pas) * pas
	while lat <= bornes[2]:
		var points := PackedVector2Array()
		for i in 41:
			var lon := bornes[1] + (bornes[3] - bornes[1]) * i / 40.0
			var plan := _zone.plan_depuis_wgs84(lat, lon)
			points.append(Repere.point_carte(plan[0], plan[1]))
		lignes.append([true, lat, points])
		lat += pas
	var lon := ceilf(bornes[1] / pas) * pas
	while lon <= bornes[3]:
		var points := PackedVector2Array()
		for i in 41:
			var la := bornes[0] + (bornes[2] - bornes[0]) * i / 40.0
			var plan := _zone.plan_depuis_wgs84(la, lon)
			points.append(Repere.point_carte(plan[0], plan[1]))
		lignes.append([false, lon, points])
		lon += pas
	return lignes


## Point d'une ligne du canevas sur le bord gauche (parallèle) ou bas (méridien) de la carte ; NAN sinon.
func _intersection_bord(points: PackedVector2Array, parallele: bool) -> Vector2:
	for i in points.size() - 1:
		var a := points[i]
		var b := points[i + 1]
		if parallele and (a.x - 0.0) * (b.x - 0.0) <= 0.0 and a.x != b.x:
			return a.lerp(b, (0.0 - a.x) / (b.x - a.x))
		if not parallele and (a.y - size.y) * (b.y - size.y) <= 0.0 and a.y != b.y:
			return a.lerp(b, (size.y - a.y) / (b.y - a.y))
	return Vector2(NAN, NAN)


func _etiquette(police: Font, position: Vector2, texte: String) -> void:
	var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE).x
	_cible.draw_rect(Rect2(position - Vector2(2.0, TAILLE_TEXTE), Vector2(largeur + 4.0, TAILLE_TEXTE + 4.0)),
			Habillage.FOND_ETIQUETTE)
	_cible.draw_string(police, position, texte, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE, Habillage.TEXTE_CARTE)


## Mention de la carte, courte, en bas à droite (0.25.0, ETDEL : sources et droits hors des cartes).
func _dessiner_mentions() -> void:
	var police := get_theme_default_font()
	var lignes := PackedStringArray(["Ne pas utiliser pour la navigation"])
	if mention_discrete:
		var taille := TAILLE_TEXTE - 2
		var l := police.get_string_size(lignes[0], HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
		_cible.draw_string(police, Vector2((size.x - l) * 0.5, size.y - 6.0 - marge_mention_bas), lignes[0], HORIZONTAL_ALIGNMENT_LEFT, -1,
				taille, Color(c("CHGRD"), 0.8))
		return
	var hauteur := TAILLE_TEXTE + 3.0
	var largeur := 0.0
	for ligne in lignes:
		largeur = maxf(largeur, police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, TAILLE_TEXTE - 1).x)
	largeur = minf(largeur, size.x * 0.6)
	var origine := Vector2(size.x - largeur - 12.0, size.y - lignes.size() * hauteur - 8.0)
	# J18 : hors du jour, fond et texte de la palette (Dusk, Night : pas de blanc vif à la passerelle de nuit).
	var jour := palette == JOUR
	_cible.draw_rect(Rect2(origine - Vector2(6.0, 4.0), Vector2(largeur + 12.0, lignes.size() * hauteur + 8.0)),
			Habillage.FOND_ETIQUETTE if jour else Color(c("UIBCK"), 0.8))
	for i in lignes.size():
		_cible.draw_string(police, origine + Vector2(0.0, (i + 1) * hauteur - 3.0), lignes[i], HORIZONTAL_ALIGNMENT_LEFT,
				largeur, TAILLE_TEXTE - 1, (Habillage.AVERTISSEMENT if i == 0 else Habillage.TEXTE_CARTE) if jour
				else c("CHRED"))
