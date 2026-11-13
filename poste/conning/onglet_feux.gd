# ETDEL © 2026 — onglet LIGHTS du conning : navire vu de dessus, mât de signalisation, feux et marques de jour
#
# Libellés de bord en anglais (docs/50_postes.md § 11.9) ; les règles du RIPAM restent en commentaire des tables.
# J7 (0.14.0) : tableau des feux de navigation du navire propre (navires[].feux, décrits par le serveur d'après
# l'annexe I du RIPAM), combinaisons du RIPAM en un appui. 0.15.1 (retour d'ETDEL : « on devrait voir la forme du
# navire et voir ce qui s'allume, et une illustration du mât de feux pour voir ce qu'on y allume. Il manque les marques
# de jour. » ; référence : tableau de feux réel, docs/references_visuelles/panneau_feux_navigation_mat.webp, inspiration
# seulement), l'onglet est refait en quatre parties :
# - navire vu de dessus (contour tiré de sa silhouette publiée, navires[].passerelle : longueur hors tout, château,
#   ailerons ; largeur exagérée si besoin, indiquée) : chaque feu à sa place (x avant, y tribord), allumé dans sa
#   couleur avec son secteur de visibilité (debut → fin, relatif à l'avant), éteint en gris ; la colonne de
#   signalisation est un repère « mât » (détail dans le schéma du mât) ; un clic sur un feu le bascule ;
# - schéma du mât de signalisation : mât, vergue et drisse, feux de la colonne (rouge 1, blanc 2, rouge 3, rouge 4, de
#   haut en bas) allumés ou non, marques de jour hissées à la drisse (de haut en bas, à l'échelle du RIPAM, annexe I
#   § 6 : boule de 0,6 m, losange et cylindre de deux diamètres de haut, cône d'un diamètre ; 1,5 m d'écart) ;
# - feu de manœuvre sans bouton ni clic : il s'allume avec chaque son du sifflet, sans mise en service (RIPAM r. 34 b,
#   docs/50_postes.md § 11.9) ; l'onglet ne reçoit pas les sons et le dessine éteint ;
# - boutons lumineux par feu (feux de route, mouillage, signalisation) : éclairés de la couleur du feu quand
#   le SERVEUR le publie allumé (etat.navires[].feux : l'état fait foi, pas l'appui), sombres avec un filet de leur
#   couleur sinon, sans mot d'état (ETDEL : « "allumé" ou "éteint", ça n'existe pas sur de vrais boutons ») ; bord qui
#   clignote vite tant qu'un ordre envoyé n'est pas publié ;
# - combinaisons du RIPAM (route, mouillage, NUC, capacité de manœuvre restreinte, tirant d'eau, échoué, aucun feu),
#   qui fixent tous les feux sauf celui de manœuvre et, DE JOUR (soleil publié au-dessus de −0,83°, lever et coucher
#   apparents), hissent aussi les marques de jour correspondantes (règles 27 à 30) ; de nuit, elles ne touchent pas aux
#   marques ;
# - marques de jour (message marques, etat.navires[].marques : lettres de haut en bas, B boule, L losange, C cylindre,
#   H cône pointe en haut, V cône pointe en bas) : composition forme par forme (ajouter en bas, retirer la dernière,
#   tout amener), ou combinaisons du RIPAM (mouillage, NUC, capacité restreinte, tirant d'eau, échoué, pêche).
# Synoptique comme sur un vrai bateau (ETDEL : « trop de texte ») : titres d'un ou deux mots (FEUX, MÂT, PROGRAMMES,
# MARQUES), noms courts sur les boutons (Route, NUC en route, RAM…), ni numéro de règle, ni légende, ni mode d'emploi ;
# les règles restent en commentaire dans les tables ci-dessous (sources).
# Aucun calcul : le serveur journalise, rejoue et publie (messages feux et marques).
# 0.17.0 (J9b, Android ; mode tactile, panneau_dessine.gd) : place plus étroite que le dessin paysage : navire et mât,
# boutons des feux, programmes et marques rangés en blocs dans la largeur (réduits au besoin) ; on glisse pour défiler.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")

## Groupes de boutons : [titre, noms des feux].
const GROUPES := [
	["NAVIGATION", ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe"]],
	["ANCHOR", ["mouillage_avant", "mouillage_arriere", "ponts"]],
	["SIGNAL", ["rouge_1", "blanc_2", "rouge_3", "rouge_4"]],
	# 0.18.0 : feux de pêche (règle 26) d'un navire de pêche, sur la ligne du mouillage (il n'a pas de feu de manœuvre).
	["FISHING", ["peche_vert", "peche_rouge", "peche_blanc"]],
]
## Feux de la colonne de signalisation, de haut en bas.
const COLONNE := ["rouge_1", "blanc_2", "rouge_3", "rouge_4"]
## Combinaisons du RIPAM : [libellé court (seul affiché), règle (source), feux allumés, marques de jour hissées de
## jour] ; les autres feux (sauf « manoeuvre ») sont éteints.
const COMBINAISONS := [
	["UNDERWAY", "règle 23", ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe"], ""],
	["ANCHORED", "règle 30", ["mouillage_avant", "mouillage_arriere", "ponts"], "B"],
	["NUC\nSTOPPED", "règle 27 a", ["rouge_1", "rouge_3"], "BB"],
	["NUC\nUNDERWAY", "règle 27 a", ["rouge_1", "rouge_3", "cote_babord", "cote_tribord", "poupe"], "BB"],
	["RAM\nUNDERWAY", "règle 27 b", ["rouge_1", "blanc_2", "rouge_3", "mat_avant", "mat_arriere",
			"cote_babord", "cote_tribord", "poupe"], "BLB"],
	["CBD", "règle 28", ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe", "rouge_1",
			"rouge_3", "rouge_4"], "C"],
	["AGROUND", "règle 30 d", ["mouillage_avant", "mouillage_arriere", "rouge_1", "rouge_3"], "BBB"],
	["ALL OFF", "", [], ""],
]
## 0.18.0 : combinaison de la pêche (règle 26 : vert ou rouge sur blanc, feux de côté et de poupe ; deux cônes pointes
## réunies de jour), à la place de « Tirant d'eau » (règle 28) pour un navire de pêche (feu « peche_blanc » décrit).
const COMBINAISON_PECHE := ["FISHING", "règle 26", ["peche_vert", "peche_rouge", "peche_blanc", "cote_babord",
		"cote_tribord", "poupe"], "VH"]
const RANG_TIRANT_EAU := 5
## Marques de jour du RIPAM : [libellé court (seul affiché), règle (source), lettres de haut en bas].
const MARQUES_RIPAM := [
	["NONE", "", ""],
	["ANCHORED", "30 a", "B"],
	["NUC", "27 a", "BB"],
	["RAM", "27 b", "BLB"],
	["CBD", "28", "C"],
	["AGROUND", "30 d", "BBB"],
	["FISHING", "26", "VH"],
]
## Formes proposées à la composition : [lettre, nom] (le bouton ne montre que la forme).
const FORMES := [["B", "Ball"], ["L", "Diamond"], ["C", "Cylinder"], ["H", "Cone ▲"], ["V", "Cone ▼"]]
const FEU_MANOEUVRE := "manoeuvre"
## Hauteur apparente du soleil au lever et au coucher (rad, −0,833° : réfraction et demi-diamètre) : au-dessus, il
## fait jour au sens du RIPAM (marques de jour).
const HAUTEUR_JOUR := -0.01454
## Dimensions des marques (m, RIPAM, annexe I § 6 a, navire de 20 m et plus) et écart entre elles (1,5 m, § 6 a iv).
const DIAMETRE_MARQUE := 0.6
const ECART_MARQUES := 1.5

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
## Hauteur du soleil publiée (rad ; NAN : inconnue) : de jour, les combinaisons hissent aussi les marques.
var soleil_hauteur := NAN
## Envoi des ordres de feux (Callable(feux: Dictionary) -> int, posé par le conning) ; actif : session et exercice.
var envoyer := Callable()
## 0.15.1 : envoi des marques de jour (Callable(lettres: String) -> int, posé par le conning).
var envoyer_marques := Callable()
var actif := false
var _voulus := {}                       # nom → vrai ou faux, ordres envoyés pas encore publiés
var _marques_voulues: Variant = null    # lettres envoyées pas encore publiées (null : aucune attente)


## 0.17.0 : dessin paysage (px de référence) : navire vu de dessus et mât, boutons des feux, combinaisons, marques ;
## rangés en blocs sous LARGEUR_PAYSAGE (mode tactile, place étroite : téléphone en portrait).
const LARGEUR_PAYSAGE := 1200.0
const LARGEUR_MIN_TACTILE := 300.0
const BLOCS: Array[Rect2] = [Rect2(0.0, 0.0, 570.0, 700.0), Rect2(578.0, 0.0, 622.0, 300.0),
		Rect2(578.0, 308.0, 622.0, 182.0), Rect2(578.0, 498.0, 622.0, 202.0)]


func calculer_reference() -> void:
	if description != null and not description.feux.is_empty() 			and disposer_en_blocs(BLOCS, LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE):
		return
	reference = Vector2(LARGEUR_PAYSAGE, 700.0)


func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	description = nouvelle
	_voulus.clear()
	_marques_voulues = null


func afficher_etat(etat_navire: Protocole.EtatNavire, hauteur_soleil := NAN) -> void:
	etat = etat_navire
	soleil_hauteur = hauteur_soleil
	if etat_navire == null or description == null:
		return
	for nom: String in _voulus.keys():
		if allume(nom) == bool(_voulus[nom]):
			_voulus.erase(nom)
	if _marques_voulues != null and str(_marques_voulues) == etat_navire.marques:
		_marques_voulues = null


## Vrai si le serveur publie le feu `nom` allumé.
func allume(nom: String) -> bool:
	if etat == null or description == null:
		return false
	var indice := description.indice_feu(nom)
	return indice >= 0 and (etat.feux & (1 << indice)) != 0


## Ordre en attente de publication pour ce feu.
func en_attente(nom: String) -> bool:
	return _voulus.has(nom)


## Marques de jour publiées ("" : aucune).
func marques_publiees() -> String:
	return etat.marques if etat != null else ""


## Marques envoyées pas encore publiées.
func marques_en_attente() -> bool:
	return _marques_voulues != null


## Marques de référence de la composition : celles envoyées en attente, sinon celles publiées.
func marques_courantes() -> String:
	return str(_marques_voulues) if _marques_voulues != null else marques_publiees()


## Vrai s'il fait jour au sens du RIPAM (soleil publié au-dessus de HAUTEUR_JOUR).
func de_jour() -> bool:
	return not is_nan(soleil_hauteur) and soleil_hauteur > HAUTEUR_JOUR


## Bascule un feu (ordre au serveur).
func basculer(nom: String) -> void:
	var voulu := not (bool(_voulus[nom]) if _voulus.has(nom) else allume(nom))
	_ordonner({nom: 1 if voulu else 0})


## Combinaison du RIPAM : les feux nommés allumés, tous les autres éteints, sauf le feu de manœuvre ; `marques`
## (lettres, ou null) : marques hissées en même temps.
func combiner(noms: Array, marques: Variant = null) -> void:
	if description == null:
		return
	var ordre := {}
	for feu in description.feux:
		if feu.nom != FEU_MANOEUVRE:
			ordre[feu.nom] = 1 if noms.has(feu.nom) else 0
	_ordonner(ordre)
	if marques != null:
		hisser(str(marques))


## Combinaison du RIPAM d'indice `indice` : feux, et marques de jour s'il fait jour.
func appliquer_combinaison(indice: int) -> void:
	var combinaison: Array = combinaisons()[indice]
	combiner(combinaison[2], combinaison[3] if de_jour() else null)


## 0.18.0 : combinaisons du RIPAM du navire : celle de la pêche à la place de « Tirant d'eau » pour un navire de pêche.
func combinaisons() -> Array:
	var liste := COMBINAISONS.duplicate()
	if description != null and description.indice_feu("peche_blanc") >= 0:
		liste[RANG_TIRANT_EAU] = COMBINAISON_PECHE
	return liste


## Marques de jour hissées (lettres de haut en bas ; "" : amenées), ordre au serveur.
func hisser(lettres: String) -> void:
	if not actif or not envoyer_marques.is_valid() or not Protocole.marques_valides(lettres):
		return
	if int(envoyer_marques.call(lettres)) < 0:
		return
	_marques_voulues = lettres


## Composition : une forme ajoutée en bas des marques (MARQUES_MAX au plus).
func ajouter_forme(lettre: String) -> void:
	var lettres := marques_courantes()
	if lettres.length() < Protocole.MARQUES_MAX:
		hisser(lettres + lettre)


## Composition : la forme du bas retirée.
func retirer_forme() -> void:
	var lettres := marques_courantes()
	if not lettres.is_empty():
		hisser(lettres.substr(0, lettres.length() - 1))


func _ordonner(ordre: Dictionary) -> void:
	if not actif or not envoyer.is_valid() or ordre.is_empty():
		return
	if int(envoyer.call(ordre)) < 0:
		return
	for nom: String in ordre:
		_voulus[nom] = int(ordre[nom]) == 1


## Combinaison publiée en ce moment (libellé), "" si aucune ne correspond.
func combinaison_publiee() -> String:
	if description == null or etat == null:
		return ""
	for combinaison: Array in combinaisons():
		var noms: Array = combinaison[2]
		var egale := true
		for feu in description.feux:
			if feu.nom != FEU_MANOEUVRE and allume(feu.nom) != noms.has(feu.nom):
				egale = false
				break
		if egale:
			return str(combinaison[0]).replace("\n", " ")
	return ""


## Marques du RIPAM publiées en ce moment (libellé), "" si aucune ne correspond.
func marques_ripam_publiees() -> String:
	for marque: Array in MARQUES_RIPAM:
		if str(marque[2]) == marques_publiees():
			return str(marque[0]).replace("\n", " ")
	return ""


func dessiner() -> void:
	if description == null or description.feux.is_empty():
		groupe(Rect2(0.0, 0.0, reference.x, reference.y), "LIGHTS")
		texte_centre(reference.x * 0.5, reference.y * 0.5, "NO LIGHTS" if description != null else "OFFLINE", 18,
				palette.texte_attenue)
		return
	if en_blocs():
		dessiner_blocs([_navire_et_mat, _boutons_feux.bind(BLOCS[1]), _combinaisons.bind(BLOCS[2]),
				_marques.bind(BLOCS[3])])          # 0.17.0 : place étroite
		return
	_navire_et_mat()
	_boutons_feux(Rect2(578.0, 0.0, 622.0, 300.0))
	_combinaisons(Rect2(578.0, 308.0, 622.0, 182.0))
	_marques(Rect2(578.0, 498.0, 622.0, 202.0))


## Navire vu de dessus et mât de signalisation, côte à côte (BLOCS[0]).
func _navire_et_mat() -> void:
	_vue_de_dessus(Rect2(0.0, 0.0, 300.0, 700.0))
	_mat(Rect2(308.0, 0.0, 262.0, 700.0))


# --- Navire vu de dessus --------------------------------------------------------------------------------------

func _vue_de_dessus(cadre: Rect2) -> void:
	var p := description.passerelle
	var longueur := p.L_OA if p != null else description.Lpp
	var echelle := (cadre.size.y - 150.0) / maxf(longueur, 1.0)
	# Largeur exagérée (au plus 2,5 fois) pour que les feux de côté et le château se lisent.
	var exageration := clampf(120.0 / maxf(description.B * echelle, 1.0), 1.0, 2.5)
	groupe(cadre, "LIGHTS")
	var centre := Vector2(cadre.get_center().x, cadre.position.y + 70.0 + longueur * echelle * 0.5)
	var point := func(x: float, y: float) -> Vector2:
		return centre + Vector2(y * echelle * exageration, -x * echelle)
	var demi := longueur * 0.5
	var b := description.B * 0.5
	var contour := PackedVector2Array()
	for xy: Vector2 in [Vector2(-demi, 0.42 * b), Vector2(-0.35 * longueur, b), Vector2(0.2 * longueur, b),
			Vector2(0.32 * longueur, 0.93 * b), Vector2(0.41 * longueur, 0.7 * b), Vector2(0.47 * longueur, 0.38 * b),
			Vector2(demi, 0.0), Vector2(0.47 * longueur, -0.38 * b), Vector2(0.41 * longueur, -0.7 * b),
			Vector2(0.32 * longueur, -0.93 * b), Vector2(0.2 * longueur, -b), Vector2(-0.35 * longueur, -b),
			Vector2(-demi, -0.42 * b)]:
		contour.append(point.call(xy.x, xy.y))
	draw_colored_polygon(contour, Color(palette.texte_attenue, 0.18))
	var ferme := contour.duplicate()
	ferme.append(contour[0])
	draw_polyline(ferme, palette.texte_attenue, 2.0, true)
	if p != null:
		var chateau := Rect2(point.call(p.chateau_avant, -0.84 * b), Vector2.ZERO)
		chateau = chateau.expand(point.call(p.chateau_arriere, 0.84 * b))
		draw_rect(chateau, Color(palette.texte_attenue, 0.3))
		draw_rect(chateau, palette.texte_attenue, false, 1.0)
		var aile_b: Vector2 = point.call(p.x, -p.y_aileron)
		var aile_t: Vector2 = point.call(p.x, p.y_aileron)
		draw_line(aile_b, aile_t, palette.texte_attenue, 5.0)
	# Feux : secteur de visibilité et lampe ; colonne de signalisation : un repère « mât ».
	var colonne_allumee := false
	var colonne_x := 0.0
	for feu in description.feux:
		if COLONNE.has(feu.nom):
			colonne_allumee = colonne_allumee or allume(feu.nom)
			colonne_x = feu.x
			continue
		var ou: Vector2 = point.call(feu.x, feu.y)
		if feu.nom == FEU_MANOEUVRE:
			ou += Vector2(12.0, 0.0)
		var lumiere := allume(feu.nom) and feu.nom != FEU_MANOEUVRE   # bit publié sans objet pour ce feu
		var couleur := couleur_feu(feu.couleur)
		if feu.couleur == "projecteur":
			if lumiere:
				draw_circle(ou, 46.0, Color(couleur, 0.18))
			draw_rect(Rect2(ou - Vector2(5.0, 5.0), Vector2(10.0, 10.0)), couleur if lumiere else palette.lampe_eteinte)
		else:
			if lumiere:
				_secteur(ou, feu.debut, feu.fin, 40.0, Color(couleur, 0.22))
				draw_circle(ou, 10.0, Color(couleur, 0.4))
				draw_circle(ou, 6.0, couleur)
			else:
				draw_circle(ou, 5.0, palette.lampe_eteinte)
				draw_arc(ou, 6.0, 0.0, TAU, 20, Color(couleur, 0.8), 1.5, true)
		if en_attente(feu.nom) and clignotement_rapide():
			draw_arc(ou, 12.0, 0.0, TAU, 24, palette.accent, 2.0, true)
		if actif and feu.nom != FEU_MANOEUVRE:
			cible(Rect2(ou - Vector2(12.0, 12.0), Vector2(24.0, 24.0)), basculer.bind(feu.nom))
	if description.indice_feu(COLONNE[0]) >= 0:
		var mat: Vector2 = point.call(colonne_x, 0.0) - Vector2(16.0, 0.0)
		draw_circle(mat, 7.0, palette.babord if colonne_allumee else palette.lampe_eteinte)
		draw_arc(mat, 7.0, 0.0, TAU, 20, palette.texte, 1.0, true)


## Secteur de visibilité (relèvements relatifs à l'avant, rad, dans le sens des aiguilles d'une montre ; debut = fin :
## tout l'horizon) : éventail de rayon `rayon` autour de `centre`, l'avant vers le haut.
func _secteur(centre: Vector2, debut: float, fin: float, rayon: float, couleur: Color) -> void:
	var etendue := fposmod(fin - debut, TAU)
	if etendue < 1e-6:
		draw_circle(centre, rayon, couleur)
		return
	var points := PackedVector2Array([centre])
	var pas := maxi(8, ceili(etendue / 0.1))
	for k in pas + 1:
		var angle := debut + etendue * k / pas
		points.append(centre + Vector2(sin(angle), -cos(angle)) * rayon)
	draw_colored_polygon(points, couleur)


# --- Mât de signalisation -------------------------------------------------------------------------------------

func _mat(cadre: Rect2) -> void:
	groupe(cadre, "MAST")
	var x_mat := cadre.position.x + 96.0
	var haut := cadre.position.y + 70.0
	var bas := cadre.end.y - 40.0
	draw_line(Vector2(x_mat, haut - 14.0), Vector2(x_mat, bas), palette.texte, 4.0)
	draw_line(Vector2(x_mat - 40.0, bas), Vector2(x_mat + 40.0, bas), palette.texte_attenue, 3.0)
	# Vergue en tête de mât ; la drisse des marques part de son bout tribord.
	var bout := Vector2(x_mat + 92.0, haut + 6.0)
	draw_line(Vector2(x_mat - 70.0, haut + 6.0), bout, palette.texte, 3.0)
	# Feux de la colonne : de haut en bas, 2 m d'écart (annexe I 2 i ii), à l'échelle du schéma.
	var y_feu := haut + 52.0
	for nom: String in COLONNE:
		if description.indice_feu(nom) < 0:
			continue
		var feu := description.feux[description.indice_feu(nom)]
		var centre := Vector2(x_mat, y_feu)
		var lumiere := allume(nom)
		var couleur := couleur_feu(feu.couleur)
		draw_line(centre, centre - Vector2(18.0, 0.0), palette.texte, 2.0)
		if lumiere:
			draw_circle(centre - Vector2(28.0, 0.0), 17.0, Color(couleur, 0.35))
			draw_circle(centre - Vector2(28.0, 0.0), 11.0, couleur)
		else:
			draw_circle(centre - Vector2(28.0, 0.0), 11.0, palette.lampe_eteinte)
			draw_arc(centre - Vector2(28.0, 0.0), 11.0, 0.0, TAU, 24, Color(couleur, 0.8), 2.0, true)
		if en_attente(nom) and clignotement_rapide():
			draw_arc(centre - Vector2(28.0, 0.0), 15.0, 0.0, TAU, 24, palette.accent, 2.0, true)
		texte_droite(centre.x - 46.0, centre.y + 4.0, _libelle_mat(nom), 12, palette.texte_fort)
		if actif:
			cible(Rect2(centre - Vector2(44.0, 16.0), Vector2(32.0, 32.0)), basculer.bind(nom))
		y_feu += 62.0
	# Marques de jour à la drisse, de haut en bas, à l'échelle du RIPAM (0,6 m de diamètre, 1,5 m d'écart).
	var lettres := marques_courantes()
	var pixels_par_metre := 34.0
	var d := DIAMETRE_MARQUE * pixels_par_metre
	var y := bout.y + 22.0
	var fin_drisse := y
	for lettre in lettres:
		var hauteur := hauteur_marque(lettre) * pixels_par_metre
		dessiner_marque(Vector2(bout.x, y + hauteur * 0.5), lettre, d)
		y += hauteur + ECART_MARQUES * pixels_par_metre * 0.5
		fin_drisse = y
	draw_line(bout, Vector2(bout.x, maxf(fin_drisse, bout.y + 30.0)), palette.texte_attenue, 1.0)
	if marques_en_attente() and clignotement_rapide():
		# Marques envoyées pas encore publiées : drisse bordée d'un trait qui clignote vite (signe non textuel).
		draw_line(bout + Vector2(5.0, 0.0), Vector2(bout.x + 5.0, maxf(fin_drisse, bout.y + 30.0)), palette.accent, 3.0)


static func _libelle_mat(nom: String) -> String:
	match nom:
		"rouge_1":
			return "R1"
		"blanc_2":
			return "W2"
		"rouge_3":
			return "R3"
		"rouge_4":
			return "R4"
	return nom


## Marques `lettres` empilées de haut en bas (diamètre `d` px, `ecart` px entre deux), la pile centrée sur (x, centre_y).
func pile_marques(x: float, centre_y: float, lettres: String, d: float, ecart: float) -> void:
	var hauteur := -ecart
	for lettre in lettres:
		hauteur += (2.0 * d if lettre == "L" or lettre == "C" else d) + ecart
	var y := centre_y - hauteur * 0.5
	for lettre in lettres:
		var h := 2.0 * d if lettre == "L" or lettre == "C" else d
		dessiner_marque(Vector2(x, y + h * 0.5), lettre, d)
		y += h + ecart


## Hauteur d'une marque en diamètres (RIPAM, annexe I § 6 a : boule 1, losange et cylindre 2, cône 1).
static func hauteur_marque(lettre: String) -> float:
	return DIAMETRE_MARQUE * (2.0 if lettre == "L" or lettre == "C" else 1.0)


## Marque de jour noire (bordée de la couleur du texte, lisible sur le fond sombre), centrée en `centre`, de
## diamètre `d` px.
func dessiner_marque(centre: Vector2, lettre: String, d: float) -> void:
	var noir := Color("101418")
	var bord := palette.texte_fort
	var r := d * 0.5
	var points := PackedVector2Array()
	match lettre:
		"B":
			draw_circle(centre, r, noir)
			draw_arc(centre, r, 0.0, TAU, 32, bord, 1.5, true)
			return
		"L":
			points = PackedVector2Array([centre + Vector2(0.0, -d), centre + Vector2(r, 0.0), centre + Vector2(0.0, d),
					centre - Vector2(r, 0.0)])
		"C":
			points = PackedVector2Array([centre + Vector2(-r, -d), centre + Vector2(r, -d), centre + Vector2(r, d),
					centre + Vector2(-r, d)])
		"H":
			points = PackedVector2Array([centre + Vector2(0.0, -r), centre + Vector2(r, r), centre + Vector2(-r, r)])
		"V":
			points = PackedVector2Array([centre + Vector2(-r, -r), centre + Vector2(r, -r), centre + Vector2(0.0, r)])
	if points.is_empty():
		return
	draw_colored_polygon(points, noir)
	points.append(points[0])
	draw_polyline(points, bord, 1.5, true)


# --- Boutons lumineux -------------------------------------------------------------------------------------------

func _boutons_feux(cadre: Rect2) -> void:
	var y := cadre.position.y
	var ligne := 0
	var x := cadre.position.x
	for groupe_feux: Array in GROUPES:
		var presents := []
		for nom: String in groupe_feux[1]:
			if description.indice_feu(nom) >= 0:
				presents.append(nom)
		if presents.is_empty():
			continue
		var largeur_groupe := 16.0 + presents.size() * 100.0
		if groupe_feux[0] == "FISHING":
			# Sur la ligne du mouillage.
			x = cadre.position.x + 16.0 + 3.0 * 100.0 + 12.0
			y -= 100.0
		else:
			x = cadre.position.x
		groupe(Rect2(x, y, largeur_groupe, 92.0), str(groupe_feux[0]))
		for i in presents.size():
			_bouton_lumineux(Rect2(x + 8.0 + i * 100.0, y + 28.0, 94.0, 58.0), presents[i])
		y += 100.0
		ligne += 1
	if not actif:
		texte(Vector2(cadre.position.x + 330.0, cadre.position.y + 290.0), "STANDBY", 12, palette.texte_attenue)


## Bouton lumineux d'un feu : éclairé de la couleur du feu s'il est publié allumé, sombre (filet de sa couleur) sinon ;
## bord qui clignote vite tant qu'un ordre envoyé n'est pas publié. Aucun mot d'état.
func _bouton_lumineux(rect: Rect2, nom: String) -> void:
	var feu := description.feux[description.indice_feu(nom)]
	bouton_lumineux(rect, _libelle_court(nom), basculer.bind(nom), allume(nom), couleur_feu(feu.couleur), en_attente(nom),
			13, actif)


# --- Combinaisons et marques ------------------------------------------------------------------------------------

func _combinaisons(cadre: Rect2) -> void:
	groupe(cadre, "PROGRAMS")
	var publiee := combinaison_publiee()
	var liste := combinaisons()
	for i in liste.size():
		var combinaison: Array = liste[i]
		var rect := Rect2(cadre.position.x + 8.0 + (i % 4) * 152.0, cadre.position.y + 28.0 + floori(i / 4.0) * 76.0,
				146.0, 70.0)
		var libelle := str(combinaison[0])
		var choisi := publiee == libelle.replace("\n", " ")
		var etat_bouton := "choisi" if choisi else ("" if actif else "inactif")
		var avec_marques := de_jour() and not str(combinaison[3]).is_empty()
		bouton(rect, "", appliquer_combinaison.bind(i), etat_bouton, 12)
		# Libellé centré dans la place laissée à gauche de la colonne des marques (hissées de jour).
		var centre_texte := rect.get_center().x - (9.0 if avec_marques else 0.0)
		var lignes := libelle.split("\n")
		var y_texte := rect.get_center().y - (lignes.size() - 1) * 7.5 + 13.0 * 0.35
		for k in lignes.size():
			texte_centre(centre_texte, y_texte + k * 15.0, lignes[k], 13,
					palette.texte_attenue if etat_bouton == "inactif" else palette.texte_fort)
		if avec_marques:
			pile_marques(rect.end.x - 12.0, rect.get_center().y, str(combinaison[3]), 6.0, 3.0)


func _marques(cadre: Rect2) -> void:
	groupe(cadre, "SHAPES")
	var etat_bouton := "" if actif else "inactif"
	# Composition forme par forme.
	for i in FORMES.size():
		var rect := Rect2(cadre.position.x + 8.0 + i * 82.0, cadre.position.y + 26.0, 76.0, 66.0)
		var forme: Array = FORMES[i]
		var plein := marques_courantes().length() >= Protocole.MARQUES_MAX
		bouton(rect, "", ajouter_forme.bind(str(forme[0])), "inactif" if plein else etat_bouton, 12)
		dessiner_marque(rect.get_center(), str(forme[0]), 18.0)
	bouton(Rect2(cadre.position.x + 422.0, cadre.position.y + 26.0, 92.0, 66.0), "REMOVE", retirer_forme,
			etat_bouton, 12)
	bouton(Rect2(cadre.position.x + 520.0, cadre.position.y + 26.0, 94.0, 66.0), "LOWER ALL", hisser.bind(""),
			etat_bouton, 12)
	# Marques du RIPAM.
	var publiees := marques_publiees()
	for i in MARQUES_RIPAM.size():
		var marque: Array = MARQUES_RIPAM[i]
		var rect := Rect2(cadre.position.x + 8.0 + i * 87.0, cadre.position.y + 98.0, 82.0, 98.0)
		var choisi := str(marque[2]) == publiees
		bouton(rect, "", hisser.bind(str(marque[2])), "choisi" if choisi else etat_bouton, 11)
		texte_centre(rect.get_center().x, rect.position.y + 18.0, str(marque[0]), 12, palette.texte_fort)
		# Formes centrées dans la place sous le nom.
		pile_marques(rect.get_center().x, (rect.position.y + 26.0 + rect.end.y) * 0.5, str(marque[2]), 8.0, 4.0)


func couleur_feu(couleur: String) -> Color:
	match couleur:
		"rouge":
			return palette.babord
		"vert":
			return palette.tribord
		"projecteur":
			return Color("f2d36b")
	return Color("f4f1e6")


static func _libelle_court(nom: String) -> String:
	match nom:
		"mat_avant":
			return "MAST\nFWD"
		"mat_arriere":
			return "MAST\nAFT"
		"cote_babord":
			return "SIDE\nPORT"
		"cote_tribord":
			return "SIDE\nSTBD"
		"poupe":
			return "STERN"
		"mouillage_avant":
			return "ANCHOR\nFWD"
		"mouillage_arriere":
			return "ANCHOR\nAFT"
		"ponts":
			return "DECK\nLIGHTS"
		"rouge_1":
			return "RED 1"
		"blanc_2":
			return "WHITE 2"
		"rouge_3":
			return "RED 3"
		"rouge_4":
			return "RED 4"
		"peche_vert":
			return "FISHING\nGREEN"
		"peche_rouge":
			return "FISHING\nRED"
		"peche_blanc":
			return "FISHING\nWHITE"
	return nom
