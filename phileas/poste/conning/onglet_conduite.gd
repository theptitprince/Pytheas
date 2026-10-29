# ETDEL © 2026 — onglet Conduite du conning : rangée d'états et d'alarmes, cadrans ronds, commandes du pupitre
#
# J7 (0.14.0, cible visuelle d'ETDEL : conning à cadrans ronds de la référence wartsila_conning_cadrans_ecdis.png,
# inspiration seulement ; mélange avec le pupitre vu du haut de la 0.13.1) :
# - rangée d'états et d'alarmes (voyants) : mode de la machine (manœuvre, combiné), drapeau par ligne, propulseurs en
#   service, feux allumés, sous quille, échouage, à terre, hors zone, air bas, lancement refusé, navire figé, pause ;
#   un voyant d'alarme allumé clignote ;
# - cadrans : cap vrai sur une rose qui tourne (cap en haut, ligne de foi, repère de la route fond), taux de giration
#   (±GIRATION_ECHELLE °/min, bâbord en rouge, tribord en vert), bloc des vitesses (fond, surface, route fond, vitesses
#   transversales à l'avant et à l'arrière, sonde et hauteur sous quille), et par ligne d'arbres : régime (réel en
#   aiguille, consigne en triangle), pas pour une ligne à pas variable (réel et ordonné, de −100 à +100 %), jauge de
#   charge verticale (puissance absorbée sur la puissance maximale de la ligne, navires[].puissance_max ; un navire
#   qui ne publie pas sa puissance montre le régime en % du régime maximal, ainsi titré) ;
# - commandes : le pupitre (poste/pupitre.gd : leviers, barre ou safrans à cadran, propulseurs avec le nombre en
#   service, air de lancement), mêmes ordres et mêmes valeurs voulues que le panneau de commandes (commandes.gd).
# Disposition : alarmes, cadrans, puis le pupitre (fenêtre conning) ; sans pupitre dans l'incrustation de la tout-en-un
# (ses commandes restent dans son panneau, et le pupitre par Tab). Rien n'est calculé : valeurs publiées par le serveur.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Pupitre := preload("res://poste/pupitre.gd")
const Commandes := preload("res://poste/commandes.gd")
const ConningTexte := preload("res://poste/conning.gd")

const GIRATION_ECHELLE := 60.0         # °/min, comme le conning de la 0.6.0
const LARGEUR_PAYSAGE := 1180.0        # px, dessin de référence de la fenêtre conning
const HAUT_ALARMES := 36.0
const HAUT_CADRANS := 300.0
const KILOWATTS_PAR_WATT := 0.001

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
var commandes: Commandes = null
## Pupitre des commandes (celui du poste), placé sous les cadrans ; null : aucun (tout-en-un).
var pupitre: Pupitre = null
## Seuil de la hauteur sous quille (m) : alarme du sondeur (réglée par l'élève), NAN : défaut.
var seuil_hsq := NAN
var pause := false
var preparation := false


func calculer_reference() -> void:
	var y := _hauteur_alarmes() + 8.0
	var hauteur_pupitre := 0.0
	if pupitre != null and description != null:
		var taille := pupitre.taille_reference()
		hauteur_pupitre = taille.y * minf(1.0, LARGEUR_PAYSAGE / maxf(taille.x, 1.0))
	reference = Vector2(LARGEUR_PAYSAGE, y + HAUT_CADRANS + 10.0 + hauteur_pupitre)


func dessiner() -> void:
	var voyants := _voyants()
	_dessiner_voyants(voyants, Rect2(0.0, 0.0, LARGEUR_PAYSAGE, _hauteur_alarmes()), voyants.size())
	_dessiner_paysage(_hauteur_alarmes() + 8.0)


## Pupitre placé sous les cadrans, à l'échelle de l'onglet.
func placer_pupitre() -> void:
	if pupitre == null or not is_visible_in_tree():
		return
	pupitre.visible = description != null
	if not pupitre.visible:
		return
	ajuster()
	var taille := pupitre.taille_reference()
	var y_haut := _hauteur_alarmes() + 8.0 + HAUT_CADRANS + 10.0
	var facteur := minf(1.0, LARGEUR_PAYSAGE / maxf(taille.x, 1.0))
	var x := (LARGEUR_PAYSAGE - taille.x * facteur) * 0.5
	pupitre.position = decalage() + Vector2(x, y_haut) * echelle()
	pupitre.scale = Vector2.ONE * echelle() * facteur
	pupitre.size = taille


func _process(delta: float) -> void:
	super._process(delta)
	placer_pupitre()


func _hauteur_alarmes() -> float:
	return HAUT_ALARMES + 6.0


# --- Voyants ----------------------------------------------------------------------------------------------------

## Voyants : [libellé, allumé, couleur, clignotant] ; ceux qui n'ont pas d'objet pour le navire sont omis.
func _voyants() -> Array:
	var liste := []
	var e := etat
	if description != null and commandes != null and commandes.modes_permis():
		var mode := e.modes[0] if e != null and not e.modes.is_empty() else ""
		liste.append(["MANŒUVRE" if mode != "combine" else "COMBINÉ", e != null, palette.accent, false])
	if description != null and commandes != null:
		for ligne in commandes.nombre_lignes():
			if commandes.drapeau_permis(ligne):
				var nom := Commandes.nom_ligne(description.helices[ligne].nom)
				var en_drapeau := e != null and ligne < e.drapeaux.size() and e.drapeaux[ligne]
				liste.append(["DRAPEAU " + nom, en_drapeau, palette.avertissement, false])
		if commandes.en_service_commande():
			var nombre := commandes.propulseurs_commandes().size()
			var en_service := e.en_service if e != null and e.en_service >= 0 else nombre
			liste.append(["PROPULS. %d/%d" % [en_service, nombre], e != null, palette.accent, false])
	if description != null and not description.feux.is_empty():
		var allumes := 0
		if e != null:
			for i in description.feux.size():
				allumes += 1 if e.feux & (1 << i) else 0
		liste.append(["FEUX %d" % allumes if allumes > 0 else "FEUX", allumes > 0, palette.succes, false])
	var niveau := ConningTexte.niveau_hsq(e.hsq if e != null else NAN, _seuil())
	liste.append(["SOUS QUILLE", niveau == 1, palette.avertissement, niveau == 1])
	var echoue := e != null and e.alertes.has(Protocole.ECHOUAGE)
	liste.append(["ÉCHOUAGE", echoue, palette.alerte, echoue])
	var a_terre := e != null and e.alertes.has(Protocole.A_TERRE)
	liste.append(["À TERRE", a_terre, palette.alerte, a_terre])
	var hors_zone := e != null and e.alertes.has(Protocole.HORS_ZONE)
	liste.append(["HORS ZONE", hors_zone, palette.avertissement, hors_zone])
	if description != null and description.air_lancement != null:
		var air_bas := e != null and e.alarmes_machine.has(Protocole.AIR_BAS)
		var refuse := e != null and e.alarmes_machine.has(Protocole.LANCEMENT_REFUSE)
		liste.append(["AIR BAS", air_bas, palette.avertissement, air_bas])
		liste.append(["LANC. REFUSÉ", refuse, palette.alerte, refuse])
	var fige := e != null and e.fige()
	liste.append(["NAVIRE FIGÉ", fige, palette.alerte, fige])
	liste.append(["PRÉPARATION" if preparation else "PAUSE", pause or preparation, palette.avertissement, false])
	return liste


func _dessiner_voyants(voyants: Array, cadre: Rect2, par_rangee: int) -> void:
	var ecart := 6.0
	var largeur_voyant := minf((cadre.size.x - (par_rangee - 1) * ecart) / maxi(par_rangee, 1), 150.0)
	var total := par_rangee * largeur_voyant + (par_rangee - 1) * ecart
	var x0 := cadre.position.x + (cadre.size.x - total) * 0.5
	for i in voyants.size():
		var v: Array = voyants[i]
		var colonne := i % par_rangee
		var rangee := floori(i / float(par_rangee))
		var rect := Rect2(x0 + colonne * (largeur_voyant + ecart), cadre.position.y + rangee * (HAUT_ALARMES + ecart),
				largeur_voyant, HAUT_ALARMES)
		voyant(rect, str(v[0]), bool(v[1]), v[2] as Color, bool(v[3]))


func _seuil() -> float:
	if not is_nan(seuil_hsq):
		return seuil_hsq
	return ConningTexte.seuil_hsq_defaut(description.d if description != null else NAN)


# --- Dispositions -----------------------------------------------------------------------------------------------

func _dessiner_paysage(y: float) -> void:
	groupe(Rect2(0.0, y, 540.0, HAUT_CADRANS), "NAVIGATION")
	_cadran_cap(Vector2(145.0, y + 166.0), 108.0)
	_cadran_giration(Vector2(395.0, y + 160.0), 88.0)
	_bloc_vitesses(Rect2(550.0, y, 210.0, HAUT_CADRANS))
	_machines(Rect2(770.0, y, LARGEUR_PAYSAGE - 770.0, HAUT_CADRANS))


# --- Cadrans ----------------------------------------------------------------------------------------------------

## Cap vrai : rose qui tourne (cap en haut, sous la ligne de foi), graduée tous les 5°, chiffrée tous les 30° (points
## cardinaux en lettres) ; repère de la route fond (accent) ; cap en chiffres au centre.
func _cadran_cap(centre: Vector2, rayon: float) -> void:
	face_cadran(centre, rayon, "")
	texte(Vector2(centre.x - rayon - 2.0, centre.y - rayon + 2.0), "CAP VRAI", 12, palette.texte_attenue)
	var cap := rad_to_deg(etat.cap_vrai) if etat != null else NAN
	var origine := 0.0 if is_nan(cap) else cap
	for k in 72:
		var degres := k * 5.0
		var angle := deg_to_rad(degres - origine) - PI / 2.0
		var direction := Vector2(cos(angle), sin(angle))
		var grande := k % 2 == 0
		draw_line(centre + direction * (rayon - (12.0 if grande else 6.0)), centre + direction * rayon, palette.texte,
				2.0 if k % 6 == 0 else 1.0, true)
		if k % 6 == 0:
			var lettres := {0: "N", 90: "E", 180: "S", 270: "W"}
			var chaine: String = lettres.get(roundi(degres), "%02d" % roundi(degres / 10.0))
			var ancre := centre + direction * (rayon - 25.0)
			var cardinal := lettres.has(roundi(degres))
			texte_centre(ancre.x, ancre.y + 6.0, chaine, 15 if cardinal else 12,
					palette.babord if chaine == "N" else (palette.texte_fort if cardinal else palette.texte))
	# Ligne de foi : triangle fixe en haut.
	var haut := centre + Vector2(0.0, -rayon - 2.0)
	draw_colored_polygon(PackedVector2Array([haut, haut + Vector2(-9.0, -14.0), haut + Vector2(9.0, -14.0)]),
			palette.avertissement)
	if etat != null and not is_nan(etat.route_fond) and not is_nan(cap):
		consigne(centre, deg_to_rad(rad_to_deg(etat.route_fond) - cap) - PI / 2.0, rayon, palette.accent)
	boite(Rect2(centre.x - 58.0, centre.y - 22.0, 116.0, 40.0), palette.case, palette.bordure, 1.0, 4.0)
	texte_centre(centre.x, centre.y + 9.0, Unites.texte_cap(etat.cap_vrai) if etat != null else "---,-°", 24,
			palette.texte_fort, true)
	if etat != null:
		texte_centre(centre.x, centre.y + 42.0, "route fond " + Unites.texte_cap(etat.route_fond), 12, palette.accent)


## Taux de giration : arc de 240° (bâbord à gauche en rouge, tribord à droite en vert), aiguille, valeur et gîte.
func _cadran_giration(centre: Vector2, rayon: float) -> void:
	face_cadran(centre, rayon, "GIRATION °/min")
	var debut := deg_to_rad(-210.0)
	var fin := deg_to_rad(30.0)
	var milieu := (debut + fin) * 0.5
	draw_arc(centre, rayon - 3.0, debut, milieu, 32, Color(palette.babord, 0.8), 5.0, true)
	draw_arc(centre, rayon - 3.0, milieu, fin, 32, Color(palette.tribord, 0.8), 5.0, true)
	graduer(centre, rayon - 6.0, debut, fin, -GIRATION_ECHELLE, GIRATION_ECHELLE, 5.0, 30.0,
			func(valeur: float) -> String: return str(absi(roundi(valeur))))
	var giration := Unites.degres_par_minute(etat.r) if etat != null else NAN
	if not is_nan(giration):
		var borne := clampf(giration, -GIRATION_ECHELLE * 1.04, GIRATION_ECHELLE * 1.04)
		aiguille(centre, lerpf(debut, fin, (borne + GIRATION_ECHELLE) / (2.0 * GIRATION_ECHELLE)), rayon - 14.0,
				palette.aiguille, 4.0)
	texte_centre(centre.x, centre.y + rayon * 0.55, Unites.texte_giration(etat.r) if etat != null else "---", 15,
			palette.texte_fort, true)
	if etat != null:
		texte_centre(centre.x, centre.y + rayon * 0.55 + 20.0, "gîte " + Unites.texte_gite(etat.gite), 12,
				palette.texte_attenue)


## Vitesses et fond : grandes valeurs en chasse fixe, flèches des vitesses transversales.
func _bloc_vitesses(cadre: Rect2) -> void:
	groupe(cadre, "VITESSES ET FOND")
	var e := etat
	var lignes := [
		["FOND", Unites.texte_vitesse(e.vitesse_fond) if e != null else "--- nd", palette.texte_fort],
		["SURFACE", Unites.texte_vitesse(e.vitesse_surface) if e != null else "--- nd", palette.texte_fort],
		["TRANSV. AV", _texte_transversal(e.v_avant if e != null else NAN), palette.texte],
		["TRANSV. AR", _texte_transversal(e.v_arriere if e != null else NAN), palette.texte],
		["SOUS QUILLE", Unites.nombre(e.hsq, 1) + " m" if e != null and not is_nan(e.hsq) else "--- m",
				_couleur_hsq()],
		["SONDE", Unites.nombre(e.sonde, 1) + " m" if e != null and not is_nan(e.sonde) else "--- m", palette.texte],
	]
	var largeur_colonne := cadre.size.x - 24.0
	for i in lignes.size():
		var ligne: Array = lignes[i]
		var x := cadre.position.x + 12.0
		var y := cadre.position.y + 40.0 + i * 43.0
		texte(Vector2(x, y), str(ligne[0]), 11, palette.texte_attenue)
		texte_droite(x + largeur_colonne - 4.0, y + 22.0, str(ligne[1]), 20, ligne[2] as Color, true)


func _texte_transversal(vitesse: float) -> String:
	if is_nan(vitesse):
		return "--- nd"
	var noeuds := Unites.noeuds(vitesse)
	var fleche := "→ " if noeuds > 0.05 else ("← " if noeuds < -0.05 else "")
	return fleche + Unites.nombre(absf(noeuds), 2) + " nd"


func _couleur_hsq() -> Color:
	var niveau := ConningTexte.niveau_hsq(etat.hsq if etat != null else NAN, _seuil())
	return palette.alerte if niveau == 2 else (palette.avertissement if niveau == 1 else palette.texte_fort)


## Machines : par ligne d'arbres, cadran du régime, cadran du pas (pas variable), jauge de charge.
func _machines(cadre: Rect2) -> void:
	var lignes := 1
	if commandes != null and description != null:
		lignes = maxi(commandes.nombre_lignes(), 1)
	var pas_variable := commandes != null and description != null and commandes.pas_variable()
	groupe(cadre, "MACHINES")
	var largeur_ligne := (cadre.size.x - 12.0) / lignes
	for ligne in lignes:
		var x := cadre.position.x + 6.0 + ligne * largeur_ligne
		var nom := ""
		if description != null and ligne < description.helices.size():
			nom = Commandes.nom_ligne(description.helices[ligne].nom)
		var largeur_cadrans := largeur_ligne - 40.0
		var cx := x + largeur_cadrans * 0.5 + 4.0
		if lignes > 1:
			texte_centre(cx, cadre.position.y + 38.0, "LIGNE " + nom.to_upper(), 13,
					palette.babord if ligne == 0 else palette.tribord)
		var rayon := minf(largeur_cadrans * 0.5 - 12.0, (cadre.size.y - 92.0) / (4.3 if pas_variable else 2.4))
		rayon = maxf(rayon, 30.0)
		if pas_variable:
			_cadran_regime(Vector2(cx, cadre.position.y + 64.0 + rayon), rayon, ligne)
			_cadran_pas(Vector2(cx, cadre.position.y + cadre.size.y - rayon - 14.0), rayon, ligne)
		else:
			_cadran_regime(Vector2(cx, cadre.position.y + 32.0 + cadre.size.y * 0.5), rayon * 1.0, ligne)
		_jauge_charge(Rect2(x + largeur_cadrans + 8.0, cadre.position.y + 60.0, 22.0, cadre.size.y - 84.0), ligne)


## Régime (tr/min) : arc de 270° de regime_min à regime_max (côté arrière en orange), aiguille au réel, triangle à la
## consigne de la machine.
func _cadran_regime(centre: Vector2, rayon: float, ligne: int) -> void:
	face_cadran(centre, rayon, "RÉGIME tr/min")
	var bas := Unites.tours_par_minute(description.regime_min) if description != null else 0.0
	var haut := Unites.tours_par_minute(description.regime_max) if description != null else 100.0
	if description != null and ligne < description.helices.size() and not is_nan(description.helices[ligne].regime):
		bas = minf(bas, 0.0)
		haut = maxf(haut, Unites.tours_par_minute(description.helices[ligne].regime))
	if haut <= bas:
		haut = bas + 1.0
	var debut := deg_to_rad(135.0)
	var fin := deg_to_rad(405.0)
	if bas < 0.0:
		var zero := lerpf(debut, fin, -bas / (haut - bas))
		draw_arc(centre, rayon - 3.0, debut, zero, 24, Color(palette.avertissement, 0.7), 4.0, true)
	var pas_grand := _pas_graduation(haut - bas)
	graduer(centre, rayon - 6.0, debut, fin, bas, haut, pas_grand / 2.0, pas_grand,
			func(valeur: float) -> String: return str(absi(roundi(valeur))), Callable(), _taille_chiffres(rayon))
	var reel := NAN
	var vise := NAN
	if etat != null and ligne < etat.regimes.size():
		reel = Unites.tours_par_minute(etat.regimes[ligne])
	if etat != null and ligne < etat.regimes_ordonnes.size():
		vise = Unites.tours_par_minute(etat.regimes_ordonnes[ligne])
	if not is_nan(vise):
		consigne(centre, lerpf(debut, fin, clampf((vise - bas) / (haut - bas), 0.0, 1.0)), rayon, palette.accent)
	if not is_nan(reel):
		aiguille(centre, lerpf(debut, fin, clampf((reel - bas) / (haut - bas), 0.0, 1.0)), rayon - 12.0,
				palette.aiguille, 3.0)
	texte_centre(centre.x, centre.y + rayon * 0.8, Unites.nombre(reel, 0), 15, palette.texte_fort, true)


## Pas (% du pas maximal) : arc de −100 à +100 % (zéro en haut, arrière en orange), aiguille au pas réel, triangle au
## pas ordonné ; « DRAPEAU » sous la valeur d'une ligne débrayée.
func _cadran_pas(centre: Vector2, rayon: float, ligne: int) -> void:
	face_cadran(centre, rayon, "PAS %")
	var debut := deg_to_rad(150.0)
	var fin := deg_to_rad(390.0)
	var milieu := (debut + fin) * 0.5
	draw_arc(centre, rayon - 3.0, debut, milieu, 24, Color(palette.avertissement, 0.7), 4.0, true)
	draw_arc(centre, rayon - 3.0, milieu, fin, 24, Color(palette.accent, 0.5), 4.0, true)
	graduer(centre, rayon - 6.0, debut, fin, -100.0, 100.0, 25.0, 50.0,
			func(valeur: float) -> String: return str(absi(roundi(valeur))), Callable(), _taille_chiffres(rayon))
	var reel := etat.pas[ligne] * 100.0 if etat != null and ligne < etat.pas.size() else NAN
	var ordonne := etat.pas_ordonnes[ligne] * 100.0 if etat != null and ligne < etat.pas_ordonnes.size() else NAN
	if not is_nan(ordonne):
		consigne(centre, lerpf(debut, fin, clampf((ordonne + 100.0) / 200.0, 0.0, 1.0)), rayon, palette.accent)
	if not is_nan(reel):
		aiguille(centre, lerpf(debut, fin, clampf((reel + 100.0) / 200.0, 0.0, 1.0)), rayon - 12.0, palette.aiguille,
				3.0)
	texte_centre(centre.x, centre.y + rayon * 0.8, Unites.pour_cent(reel / 100.0), 15, palette.texte_fort, true)
	if etat != null and ligne < etat.drapeaux.size() and etat.drapeaux[ligne]:
		texte_centre(centre.x, centre.y + rayon * 0.42, "DRAPEAU", 11, palette.avertissement)


## Jauge de charge verticale : puissance absorbée / puissance maximale de la ligne (navires[].puissance_max), en
## orange au-delà de 85 %, rouge au-delà de 100 % ; sans puissance publiée : régime réel / régime maximal (« RÉG. »).
func _jauge_charge(rect: Rect2, ligne: int) -> void:
	var fraction := NAN
	var titre := "CHARGE"
	if etat != null and description != null:
		if ligne < etat.puissances.size() and not is_nan(description.puissance_max) and description.puissance_max > 0.0:
			fraction = absf(etat.puissances[ligne]) / description.puissance_max
		elif ligne < etat.regimes.size() and description.regime_max > 0.0:
			fraction = absf(etat.regimes[ligne]) / description.regime_max
			titre = "RÉG."
	boite(rect, palette.cadran, palette.cadran_bord, 1.0, 3.0)
	if not is_nan(fraction):
		var hauteur := rect.size.y * clampf(fraction, 0.0, 1.0)
		var couleur := palette.succes if fraction < 0.85 else (palette.avertissement if fraction <= 1.0 else palette.alerte)
		draw_rect(Rect2(rect.position.x + 3.0, rect.end.y - hauteur, rect.size.x - 6.0, hauteur), couleur)
	for k in range(1, 4):
		var y := rect.end.y - rect.size.y * k / 4.0
		draw_line(Vector2(rect.position.x, y), Vector2(rect.position.x + 6.0, y), palette.texte_attenue, 1.0)
	texte_centre(rect.get_center().x, rect.position.y - 6.0, titre, 10, palette.texte_attenue)
	texte_centre(rect.get_center().x, rect.end.y + 15.0, Unites.pour_cent(fraction) + "%", 11, palette.texte)


## Pas des grandes graduations (chiffrées) d'une échelle d'étendue `etendue` : 4 ou 5 chiffres au plus.
static func _pas_graduation(etendue: float) -> float:
	for pas: float in [10.0, 20.0, 25.0, 50.0, 100.0]:
		if etendue / pas <= 4.0:
			return pas
	return 200.0


## Taille des chiffres d'un cadran selon son rayon (px).
static func _taille_chiffres(rayon: float) -> int:
	return 12 if rayon >= 80.0 else (11 if rayon >= 60.0 else 10)
