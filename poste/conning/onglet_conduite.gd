# ETDEL © 2026 — onglet Conduite du conning : cadrans ronds, vitesses, machines, commandes du pupitre, alarmes
#
# J7 (0.14.0, cible visuelle d'ETDEL : conning à cadrans ronds de la référence wartsila_conning_cadrans_ecdis.png,
# inspiration seulement ; mélange avec le pupitre vu du haut de la 0.13.1) :
# - cadrans : cap vrai sur une rose qui tourne (cap en haut, sous la ligne de foi), taux de giration
#   (±GIRATION_ECHELLE °/min, bâbord en rouge, tribord en vert), bloc des vitesses (fond, surface, route fond du GPS,
#   vitesses transversales à l'avant et à l'arrière), et par ligne d'arbres : régime (réel en aiguille, consigne en
#   triangle), pas pour une ligne à pas variable (réel et ordonné, de −100 à +100 %), jauge de charge verticale
#   (puissance absorbée sur la puissance maximale de la ligne, navires[].puissance_max ; un navire qui ne publie pas sa
#   puissance montre le régime en % du régime maximal, ainsi titré) ;
# - commandes : le pupitre (poste/pupitre.gd : leviers et mode de la machine, drapeaux, barre ou safrans à cadran,
#   propulseurs et leurs boutons lumineux sur le plan de l'avant, air de lancement), mêmes ordres et mêmes valeurs
#   voulues que le panneau de commandes (commandes.gd).
# 0.15.1 (demandes d'ETDEL) : la rangée de voyants (mode, drapeaux, propulseurs, feux, sous quille, échouage, à terre,
# hors zone, navire figé, pause) est supprimée (« pas pertinente, elle se supprime totalement ») : le mode et les
# drapeaux se voient sur les leviers qui les commandent, la pause au bandeau du poste ; « un compas ne montre jamais
# la route fond, juste le cap » : le cadran du cap n'a plus que la ligne de foi et le cap, la route fond est une valeur
# du GPS dans le bloc des vitesses ; la hauteur sous quille et la sonde (vérités sans instrument) sont retirées des
# vitesses (le sondeur a son onglet). Alarmes de conduite publiées par le serveur (alertes : échouage, à terre, hors
# zone ; alarmes de la machine : air bas, lancement refusé ; navire figé) : interface commune des onglets
# (alarme_active, alarme_a_acquitter, acquitter_alarmes : le cadre fait clignoter le titre de l'onglet et sonner le
# buzzer jusqu'à l'acquittement) et bouton lumineux ACQUITTER sous les vitesses (rouge clignotant tant qu'une alarme
# n'est pas acquittée, fixe tant qu'une alarme acquittée dure, sombre sinon). Une alarme acquittée qui cesse puis
# revient est une nouvelle alarme. 0.15.2 (ETDEL) : acquittement tenu par le serveur pour toutes les fenêtres du navire
# (alarmes_partagees.gd, partagé avec le conning ; genres alerte, machine, fige).
# Disposition : cadrans, puis le pupitre (fenêtre conning) ; sans pupitre dans l'incrustation de la tout-en-un (ses
# commandes restent dans son panneau, et le pupitre par Tab). Rien n'est calculé : valeurs publiées par le serveur.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Pupitre := preload("res://poste/pupitre.gd")
const Commandes := preload("res://poste/commandes.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
## 0.15.2 : genres des codes d'alarme de l'onglet (Protocole.FENETRES_ALARMES).
const GENRES_ALARMES: Array[String] = ["alerte", "machine", "fige"]

const GIRATION_ECHELLE := 60.0         # °/min, comme le conning de la 0.6.0
const LARGEUR_PAYSAGE := 1180.0        # px, dessin de référence de la fenêtre conning
const HAUT_CADRANS := 300.0
const KILOWATTS_PAR_WATT := 0.001

## Navire suivi ; un autre navire (ou aucun) oublie les alarmes du précédent (0.15.2 : pas un onglet refait pour le
## même navire, ni le premier navire de l'onglet : le suivi est partagé avec le conning, qui oublie aussi).
var description: Protocole.DescriptionNavire = null:
	set(valeur):
		if description != null and (valeur == null or valeur.nom != description.nom):
			alarmes.oublier_genres(GENRES_ALARMES)
		description = valeur
## État publié du navire suivi : les alarmes apparues y sont relevées (alarme_a_acquitter).
var etat: Protocole.EtatNavire = null:
	set(valeur):
		etat = valeur
		_relever_alarmes()
var commandes: Commandes = null
## Pupitre des commandes (celui du poste), placé sous les cadrans ; null : aucun (tout-en-un).
var pupitre: Pupitre = null

## 0.15.2 : suivi des alarmes et de leur acquittement, partagé avec les autres onglets (posé par le conning).
var alarmes := AlarmesPartagees.new()


func calculer_reference() -> void:
	var hauteur_pupitre := 0.0
	if pupitre != null and description != null:
		var taille := pupitre.taille_reference()
		hauteur_pupitre = taille.y * minf(1.0, LARGEUR_PAYSAGE / maxf(taille.x, 1.0))
	reference = Vector2(LARGEUR_PAYSAGE, HAUT_CADRANS + 10.0 + hauteur_pupitre)


func dessiner() -> void:
	_dessiner_paysage(0.0)


## Pupitre placé sous les cadrans, à l'échelle de l'onglet.
func placer_pupitre() -> void:
	if pupitre == null or not is_visible_in_tree():
		return
	pupitre.visible = description != null
	if not pupitre.visible:
		return
	ajuster()
	var taille := pupitre.taille_reference()
	var y_haut := HAUT_CADRANS + 10.0
	var facteur := minf(1.0, LARGEUR_PAYSAGE / maxf(taille.x, 1.0))
	var x := (LARGEUR_PAYSAGE - taille.x * facteur) * 0.5
	pupitre.position = decalage() + Vector2(x, y_haut) * echelle()
	pupitre.scale = Vector2.ONE * echelle() * facteur
	pupitre.size = taille


func _process(delta: float) -> void:
	super._process(delta)
	placer_pupitre()


# --- Alarmes (interface commune des onglets, 0.15.1) ----------------------------------------------------------------

## Alarmes de conduite présentes dans l'état publié : alertes du serveur (échouage, à terre, hors zone), alarmes de la
## machine (air bas, lancement refusé), navire figé ; codes « genre:nom ».
func codes_alarmes() -> PackedStringArray:
	var codes := PackedStringArray()
	if etat == null:
		return codes
	for alerte in etat.alertes:
		codes.append("alerte:" + alerte)
	for alarme in etat.alarmes_machine:
		codes.append("machine:" + alarme)
	if etat.fige():
		codes.append("fige:" + etat.fige_cause)
	return codes


## Vrai si une alarme de conduite est présente.
func alarme_active() -> bool:
	return not codes_alarmes().is_empty()


## Vrai si une alarme, présente ou passée, n'a pas été acquittée (ici ou dans une autre fenêtre du navire).
func alarme_a_acquitter() -> bool:
	return alarmes.a_acquitter(GENRES_ALARMES)


## Acquitte les alarmes (bouton ACQUITTER) : dans toutes les fenêtres du navire, par le serveur ; celles qui durent
## restent acquittées tant qu'elles durent, les passées sont oubliées.
func acquitter_alarmes() -> void:
	alarmes.acquitter(GENRES_ALARMES)


func _relever_alarmes() -> void:
	alarmes.relever(GENRES_ALARMES, codes_alarmes())


# --- Dispositions -----------------------------------------------------------------------------------------------

func _dessiner_paysage(y: float) -> void:
	groupe(Rect2(0.0, y, 540.0, HAUT_CADRANS), "NAVIGATION")
	_cadran_cap(Vector2(145.0, y + 166.0), 108.0)
	_cadran_giration(Vector2(395.0, y + 160.0), 88.0)
	_bloc_vitesses(Rect2(550.0, y, 210.0, HAUT_CADRANS))
	_machines(Rect2(770.0, y, LARGEUR_PAYSAGE - 770.0, HAUT_CADRANS))


# --- Cadrans ----------------------------------------------------------------------------------------------------

## Cap vrai : rose qui tourne (cap en haut, sous la ligne de foi), graduée tous les 5°, chiffrée tous les 30° (points
## cardinaux en lettres) ; cap en chiffres au centre. 0.15.1 : ni repère ni texte de la route fond (un compas ne montre
## que le cap).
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
	boite(Rect2(centre.x - 58.0, centre.y - 22.0, 116.0, 40.0), palette.case, palette.bordure, 1.0, 4.0)
	texte_centre(centre.x, centre.y + 9.0, Unites.texte_cap(etat.cap_vrai) if etat != null else "---,-°", 24,
			palette.texte_fort, true)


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


## Vitesses : grandes valeurs en chasse fixe, route fond du GPS, flèches des vitesses transversales ; dessous, le
## bouton lumineux ACQUITTER des alarmes de conduite.
func _bloc_vitesses(cadre: Rect2) -> void:
	groupe(cadre, "VITESSES")
	var e := etat
	var lignes := [
		["FOND", Unites.texte_vitesse(e.vitesse_fond) if e != null else "--- nd", palette.texte_fort],
		["SURFACE", Unites.texte_vitesse(e.vitesse_surface) if e != null else "--- nd", palette.texte_fort],
		["ROUTE FOND", Unites.texte_cap(e.route_fond) if e != null else "---,-°", palette.texte_fort],
		["TRANSV. AV", _texte_transversal(e.v_avant if e != null else NAN), palette.texte],
		["TRANSV. AR", _texte_transversal(e.v_arriere if e != null else NAN), palette.texte],
	]
	var largeur_colonne := cadre.size.x - 24.0
	for i in lignes.size():
		var ligne: Array = lignes[i]
		var x := cadre.position.x + 12.0
		var y := cadre.position.y + 40.0 + i * 43.0
		texte(Vector2(x, y), str(ligne[0]), 11, palette.texte_attenue)
		texte_droite(x + largeur_colonne - 4.0, y + 22.0, str(ligne[1]), 20, ligne[2] as Color, true)
	var a_acquitter := alarme_a_acquitter()
	var etat_bouton := "inactif"
	if a_acquitter:
		etat_bouton = "alerte" if allumage_clignotant() else ""
	elif alarme_active():
		etat_bouton = "alerte"
	bouton(Rect2(cadre.position.x + 12.0, cadre.end.y - 56.0, cadre.size.x - 24.0, 44.0), "ACQUITTER",
			acquitter_alarmes, etat_bouton, 15)


func _texte_transversal(vitesse: float) -> String:
	if is_nan(vitesse):
		return "--- nd"
	var noeuds := Unites.noeuds(vitesse)
	var fleche := "→ " if noeuds > 0.05 else ("← " if noeuds < -0.05 else "")
	return fleche + Unites.nombre(absf(noeuds), 2) + " nd"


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
