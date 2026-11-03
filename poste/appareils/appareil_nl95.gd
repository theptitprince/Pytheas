# ETDEL © 2026 — tableau des feux de navigation à écran tactile, façon Glamox / Aqua Signal NL95 (J11b)
#
# 0.20.0 (J11b). D'après la fiche produit publique du NL95 (système de commande et de contrôle des feux à écran
# tactile TFT de 7 pouces : feux en icônes sur une maquette du navire, groupes d'allumage, bouton ALL OFF ; résumé dans
# docs/recherches/appareils_reels_references.md § 6), redessiné, sans logo ni marque d'agrément :
# - écran tactile de 7 pouces (800 × 480, 5:3) dans un cadre mince ; navire vu de dessus (étrave à droite), chaque
#   feu décrit par le serveur (navires[].feux) en icône à sa place (feux superposés, comme ceux de la colonne de
#   signalisation, rangés en pile) : remplie de sa couleur et voyant vert quand le serveur le publie allumé
#   (etat.navires[].feux : l'état fait foi, pas l'appui), éteinte sinon ; un appui bascule le feu (message feux) ;
#   l'icône clignote tant que l'ordre n'est pas publié ;
# - groupes d'allumage : les combinaisons du RIPAM de l'onglet Feux (route, mouillage, NUC stoppé ou en route,
#   capacité de manœuvre restreinte, handicapé par son tirant d'eau ou pêche, échoué ; onglet_feux.gd), qui fixent
#   tous les feux sauf celui de manœuvre (couplé au sifflet), et ALL OFF ; le groupe publié est éclairé ;
# - gradation de l'écran (jour, crépuscule, nuit) et luminosité, en touches de l'écran.
# Non simulé (n'apparaît pas) : contrôle du courant de chaque lampe, alarme de défaut et bascule sur le feu de réserve,
# double alimentation (principal et secours), feux de réserve ; marques de jour (onglet Feux).
extends "res://poste/appareils/appareil.gd"

const OngletFeux := preload("res://poste/conning/onglet_feux.gd")

const APPAREIL := "nl95"
const FEU_MANOEUVRE := "manoeuvre"
## Inscriptions courtes des icônes (choix d'affichage).
const ETIQUETTES := {"mat_avant": "MH1", "mat_arriere": "MH2", "cote_babord": "PS", "cote_tribord": "SB",
		"poupe": "ST", "mouillage_avant": "AN1", "mouillage_arriere": "AN2", "rouge_1": "R1", "blanc_2": "W2",
		"rouge_3": "R3", "rouge_4": "R4", "manoeuvre": "MAN", "ponts": "DECK", "peche_vert": "FG", "peche_rouge": "FR",
		"peche_blanc": "FW"}
## Groupes d'allumage : libellés d'écran des combinaisons de l'onglet Feux (dans le même ordre ; « Aucun » devient
## ALL OFF).
const LIBELLES_GROUPES := {"Route": "NAVIGATION", "Mouillage": "ANCHOR", "NUC stoppé": "NUC STOP",
		"NUC en route": "NUC UNDERWAY", "RAM en route": "RAM", "Tirant d'eau": "CBD", "Échoué": "AGROUND",
		"Pêche": "FISHING"}
const RAYON_ICONE := 7.0

var _voulus := {}                          # nom → vrai ou faux, ordres envoyés pas encore publiés


func taille_facade() -> Vector2:
	return Vector2(300.0, 192.0)            # ESTIME : cadre mince d'un écran de 7 pouces au format 5:3


func rect_ecran() -> Rect2:
	return Rect2(15.0, 14.0, 270.0, 162.0)


func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("0e1724"), "texte": Color("b8c4d2"), "fort": Color("e6edf4"),
					"faible": Color("5c6a7a"), "accent": Color("3c78c0"), "alarme": Color("d84838"),
					"grille": Color("26344a"), "bouton": Color("18263a"), "coque": Color("1c2a3c")}
		NUIT:
			return {"fond": Color("000000"), "texte": Color("7a6a50"), "fort": Color("a08a64"),
					"faible": Color("3a3226"), "accent": Color("5a4a30"), "alarme": Color("8a2418"),
					"grille": Color("1a160f"), "bouton": Color("0c0a07"), "coque": Color("120f0a")}
	return {"fond": Color("dfe4ea"), "texte": Color("26303a"), "fort": Color("0a1018"), "faible": Color("7c8894"),
			"accent": Color("2c64ac"), "alarme": Color("c0302a"), "grille": Color("b4bec8"), "bouton": Color("c8d0d8"),
			"coque": Color("aab4c0")}


## Couleur d'un feu allumé sur l'écran (de nuit, atténuée avec l'écran).
func couleur_feu(feu: String) -> Color:
	var c := Color("f2f2ea")
	match feu:
		"rouge":
			c = Color("e83a2c")
		"vert":
			c = Color("2ec05a")
		"projecteur":
			c = Color("f0c050")
	if eclairage == NUIT:
		c = c.darkened(0.3)
	return lum(c) if eclairage != JOUR else c


# --- État des feux -------------------------------------------------------------------------------------------------

func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	_voulus.clear()
	super(nouvelle)


func apres_etat() -> void:
	for nom: String in _voulus.keys():
		if allume_feu(nom) == bool(_voulus[nom]):
			_voulus.erase(nom)


## Vrai si le serveur publie le feu `nom` allumé.
func allume_feu(nom: String) -> bool:
	if etat == null or description == null:
		return false
	var indice := description.indice_feu(nom)
	return indice >= 0 and (etat.feux & (1 << indice)) != 0


func en_attente(nom: String) -> bool:
	return _voulus.has(nom)


## Appui sur l'icône d'un feu : bascule (ordre au serveur).
func basculer_feu(nom: String) -> void:
	var voulu := not (bool(_voulus[nom]) if _voulus.has(nom) else allume_feu(nom))
	_ordonner({nom: 1 if voulu else 0})


## Groupe d'allumage d'indice `indice` (combinaisons de l'onglet Feux) : ses feux allumés, les autres éteints, sauf
## le feu de manœuvre.
func appliquer_groupe(indice: int) -> void:
	var liste := groupes()
	if indice < 0 or indice >= liste.size() or description == null:
		return
	var noms: Array = liste[indice][2]
	var ordre := {}
	for feu in description.feux:
		if feu.nom != FEU_MANOEUVRE:
			ordre[feu.nom] = 1 if noms.has(feu.nom) else 0
	_ordonner(ordre)


## ALL OFF : tous les feux éteints (feu de manœuvre compris).
func tout_eteindre() -> void:
	if description == null:
		return
	var ordre := {}
	for feu in description.feux:
		ordre[feu.nom] = 0
	_ordonner(ordre)


## Groupes d'allumage du navire : combinaisons du RIPAM de l'onglet Feux sans « Aucun » (ALL OFF à la place), celle
## de la pêche pour un navire de pêche.
func groupes() -> Array:
	var liste := []
	for combinaison: Array in OngletFeux.COMBINAISONS:
		if (combinaison[2] as Array).is_empty():
			continue
		liste.append(combinaison)
	if description != null and description.indice_feu("peche_blanc") >= 0:
		liste[OngletFeux.RANG_TIRANT_EAU] = OngletFeux.COMBINAISON_PECHE
	return liste


## Indice du groupe publié en ce moment (feux hors manœuvre exactement ceux du groupe) ; −1 : aucun.
func groupe_publie() -> int:
	if description == null or etat == null:
		return -1
	var liste := groupes()
	for i in liste.size():
		var noms: Array = liste[i][2]
		var egal := true
		for feu in description.feux:
			if feu.nom != FEU_MANOEUVRE and allume_feu(feu.nom) != noms.has(feu.nom):
				egal = false
				break
		if egal:
			return i
	return -1


func _ordonner(ordre: Dictionary) -> void:
	if not actif or not envoyer_feux.is_valid() or ordre.is_empty():
		return
	if int(envoyer_feux.call(ordre)) < 0:
		return
	for nom: String in ordre:
		_voulus[nom] = int(ordre[nom]) == 1
	queue_redraw()


func eclairage_suivant() -> void:
	changer_eclairage()


func plus_lumineux() -> void:
	regler_luminosite(1)


func moins_lumineux() -> void:
	regler_luminosite(-1)


# --- Dessin --------------------------------------------------------------------------------------------------------

func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), Color("1b1d20"), 9.0)
	draw_rect(rect_ecran().grow(3.0), Color("080909"))


func dessiner_ecran(zone: Rect2) -> void:
	var p := zone.grow(-3.0)
	# Bandeau : titre, groupe publié, gradation.
	var bandeau := Rect2(p.position, Vector2(p.size.x, 13.0))
	draw_rect(bandeau, couleur("bouton"))
	texte(bandeau.position + Vector2(3.0, 9.5), "NAVIGATION LIGHTS", 7.0, couleur("fort"))
	var publie := groupe_publie()
	if publie >= 0:
		var libelle: String = LIBELLES_GROUPES.get(str(groupes()[publie][0]), str(groupes()[publie][0]).to_upper())
		texte(Vector2(p.position.x + p.size.x * 0.48, bandeau.position.y + 9.5), libelle, 7.0, couleur("accent"), 0)
	var b_moins := Rect2(bandeau.end.x - 74.0, bandeau.position.y + 1.0, 16.0, 11.0)
	var b_plus := Rect2(bandeau.end.x - 56.0, bandeau.position.y + 1.0, 16.0, 11.0)
	var b_jour := Rect2(bandeau.end.x - 38.0, bandeau.position.y + 1.0, 37.0, 11.0)
	for r: Rect2 in [b_moins, b_plus, b_jour]:
		draw_rect(r, couleur("grille"))
	symbole(b_moins.get_center(), 4.0, "moins", couleur("texte"))
	symbole(b_plus.get_center(), 4.0, "plus", couleur("texte"))
	texte_milieu(b_jour.get_center(), ["DAY", "DUSK", "NIGHT"][eclairage], 6.0, couleur("texte"))
	cible(b_moins, moins_lumineux)
	cible(b_plus, plus_lumineux)
	cible(b_jour, eclairage_suivant)
	var corps := Rect2(p.position.x, bandeau.end.y + 3.0, p.size.x, p.end.y - bandeau.end.y - 3.0)
	if description == null or description.feux.is_empty():
		texte_milieu(corps.get_center(), "NO LIGHTS", 9.0, couleur("faible"))
		return
	var maquette := Rect2(corps.position, Vector2(corps.size.x * 0.62, corps.size.y))
	var boutons := Rect2(maquette.end.x + 4.0, corps.position.y, corps.end.x - maquette.end.x - 4.0, corps.size.y)
	_maquette(maquette)
	_groupes(boutons)


## Navire vu de dessus, étrave à droite, et icônes des feux à leur place : feux de côté hors de la coque de leur bord,
## feux de l'axe sur la coque (poussés vers le milieu s'ils se recouvrent, ceux des extrémités placés d'abord) ; feux
## de la colonne de signalisation en pile au-dessus de la coque, au droit du mât (rouge 1 en haut), le feu de manœuvre
## à côté du haut de la pile.
func _maquette(r: Rect2) -> void:
	var longueur := description.Lpp if description.Lpp > 0.0 else 100.0
	if description.passerelle != null and description.passerelle.L_OA > 0.0:
		longueur = description.passerelle.L_OA
	var largeur := description.B if description.B > 0.0 else longueur * 0.15
	var echelle := (r.size.x - 2.0 * RAYON_ICONE - 8.0) / longueur
	var demi_l := longueur * 0.5 * echelle
	var demi_b := clampf(largeur * 0.5 * echelle, 8.0, r.size.y * 0.1)   # largeur exagérée au besoin (lisibilité)
	var pas := RAYON_ICONE * 2.0 + 5.0
	var centre := Vector2(r.get_center().x, r.end.y - demi_b - pas - 4.0)
	var coque := PackedVector2Array([centre + Vector2(demi_l, 0.0), centre + Vector2(demi_l * 0.72, -demi_b),
			centre + Vector2(-demi_l, -demi_b), centre + Vector2(-demi_l, demi_b), centre + Vector2(demi_l * 0.72, demi_b)])
	draw_colored_polygon(coque, couleur("coque"))
	var contour := coque.duplicate()
	contour.append(coque[0])
	draw_polyline(contour, couleur("faible"), 1.0, true)
	var rang_bord := demi_b + RAYON_ICONE + 3.0
	# Colonne de signalisation : pile au-dessus de la coque (et du rang des feux de bâbord).
	var colonne: Array = []
	for nom: String in OngletFeux.COLONNE:
		if description.indice_feu(nom) >= 0:
			colonne.append(nom)
	var x_mat := centre.x
	for feu in description.feux:
		if feu.nom == "rouge_1" or (colonne.has(feu.nom) and x_mat == centre.x):
			x_mat = centre.x + clampf(feu.x * echelle, -demi_l, demi_l)
	var bas_pile := centre.y - rang_bord - pas
	if not colonne.is_empty():
		draw_line(Vector2(x_mat, bas_pile - pas * (colonne.size() - 1) - RAYON_ICONE), Vector2(x_mat, centre.y),
				couleur("faible"), 1.5)
	var poses: Array[Vector2] = []
	var places := {}
	for k in colonne.size():
		places[colonne[k]] = Vector2(x_mat, bas_pile - pas * (colonne.size() - 1 - k))
	if description.indice_feu(FEU_MANOEUVRE) >= 0:
		var haut: float = bas_pile - pas * maxi(colonne.size() - 1, 0)
		places[FEU_MANOEUVRE] = Vector2(x_mat - pas - 4.0, haut)
	for nom: String in places:
		poses.append(places[nom])
	# Feux de l'axe et de côté : les extrémités d'abord, puis les autres poussés vers le milieu s'ils se recouvrent.
	var ordre: Array = []
	for nom: String in ["poupe", "mouillage_avant", "mouillage_arriere"]:
		if description.indice_feu(nom) >= 0:
			ordre.append(nom)
	for feu in description.feux:
		if not ordre.has(feu.nom) and not places.has(feu.nom):
			ordre.append(feu.nom)
	for nom: String in ordre:
		var feu: Protocole.FeuNavire = description.feux[description.indice_feu(nom)]
		var y := 0.0
		if feu.y > 0.5:
			y = rang_bord
		elif feu.y < -0.5:
			y = -rang_bord
		var x := clampf(feu.x * echelle, -demi_l + RAYON_ICONE, demi_l - RAYON_ICONE)
		var point := centre + Vector2(x, y)
		var essais := 0
		while essais < 10 and _occupe(point, poses):
			point.x += (-1.0 if x > 0.0 else 1.0) * (RAYON_ICONE * 2.0 + 2.0)
			essais += 1
		places[nom] = point
		poses.append(point)
	for feu in description.feux:
		if places.has(feu.nom):
			_icone(places[feu.nom], feu, colonne.has(feu.nom))


func _occupe(point: Vector2, poses: Array[Vector2]) -> bool:
	for autre in poses:
		if autre.distance_to(point) < RAYON_ICONE * 2.0:
			return true
	return false


## Icône d'un feu : disque de sa couleur s'il est publié allumé, cerclé sinon ; voyant vert ; clignote en attente.
func _icone(centre: Vector2, feu: Protocole.FeuNavire, etiquette_a_droite := false) -> void:
	var allume_ := allume_feu(feu.nom)
	var attente := en_attente(feu.nom)
	var c := couleur_feu(feu.couleur)
	draw_circle(centre, RAYON_ICONE, couleur("bouton"))
	if allume_ and not (attente and clignote(0.15)):
		draw_circle(centre, RAYON_ICONE - 2.0, c)
		draw_circle(centre, RAYON_ICONE + 3.0, Color(c.r, c.g, c.b, 0.18))
	var filet := c.darkened(0.5) if eclairage != JOUR else c
	if eclairage == JOUR and feu.couleur == "blanc":
		filet = c.darkened(0.35)
	draw_arc(centre, RAYON_ICONE - 1.0, 0.0, TAU, 24, filet if not allume_ else couleur("fort"), 1.2, true)
	if attente and clignote(0.15):
		draw_arc(centre, RAYON_ICONE + 1.5, 0.0, TAU, 24, couleur("accent"), 1.5, true)
	voyant(centre + Vector2(RAYON_ICONE * 0.8, -RAYON_ICONE * 0.8), 1.6, Color("38d058"), allume_)
	var etiquette: String = ETIQUETTES.get(feu.nom, feu.nom.left(3).to_upper())
	if etiquette_a_droite:
		texte_milieu(centre + Vector2(RAYON_ICONE + 3.0, 0.0), etiquette, 4.6, couleur("texte"), -1)
	else:
		texte_milieu(centre + Vector2(0.0, RAYON_ICONE + 4.0), etiquette, 4.6, couleur("texte"))
	cible(Rect2(centre - Vector2(RAYON_ICONE, RAYON_ICONE), Vector2(RAYON_ICONE, RAYON_ICONE) * 2.0),
			basculer_feu.bind(feu.nom))


## Boutons des groupes d'allumage (deux colonnes) et ALL OFF.
func _groupes(r: Rect2) -> void:
	var liste := groupes()
	var publie := groupe_publie()
	var n := liste.size() + 1
	@warning_ignore("integer_division")
	var lignes := (n + 1) / 2
	var h := (r.size.y - (lignes - 1) * 3.0) / lignes
	var l := (r.size.x - 3.0) * 0.5
	for i in n:
		@warning_ignore("integer_division")
		var case := Rect2(r.position.x + (i % 2) * (l + 3.0), r.position.y + (i / 2) * (h + 3.0), l, h)
		if i < liste.size():
			var libelle: String = LIBELLES_GROUPES.get(str(liste[i][0]), str(liste[i][0]).to_upper())
			var eclaire := i == publie
			draw_rect(case, couleur("accent") if eclaire else couleur("bouton"))
			draw_rect(case, couleur("grille"), false, 1.0)
			var taille := clampf(h * 0.24, 4.5, 7.0)
			taille = minf(taille, taille * (l - 4.0) / maxf(largeur_texte(libelle, taille), 1.0))
			texte_milieu(case.get_center(), libelle, taille, couleur("fond") if eclaire else couleur("texte"))
			cible(case, appliquer_groupe.bind(i))
		else:
			draw_rect(case, couleur("alarme"))
			texte_milieu(case.get_center(), "ALL OFF", clampf(h * 0.26, 4.5, 7.5), Color("f4f4f0"))
			cible(case, tout_eteindre)


# --- Essais --------------------------------------------------------------------------------------------------------

## Le tableau n'a pas de menu : l'écran des groupes en tient lieu ; pour la capture, le groupe « NUC en route » publié.
func ouvrir_menu_essai() -> void:
	if etat == null or description == null:
		return
	var noms: Array = groupes()[3][2]
	var masque := 0
	for nom: String in noms:
		masque |= 1 << description.indice_feu(nom)
	etat.feux = masque
	queue_redraw()
