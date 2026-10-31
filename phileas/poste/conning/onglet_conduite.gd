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
# 0.16.0 (J9a, « on joue le vrai ») : la Conduite ne montre que ce que donnent les instruments : cap du gyrocompas,
# taux de giration (ROT du gyrocompas, arc au-dessus du navire vu de dessus, référence d'ETDEL
# conning_integre_idees_giration_entouree.png, inspiration seulement), vitesses du loch (longitudinale, transversales
# à l'avant et à l'arrière, surface) et du GPS (fond, route fond), gîte du clinomètre ; aucune position, ni vent ni
# courant ; une mesure absente (NAN) laisse le cadran sans aiguille et la valeur en « --- ». Fenêtre spectatrice (pas
# aux commandes) : le pupitre reste affiché sous un voile qui prend les clics (aucun ordre) ; ACQUITTER reste actif.
# Disposition : cadrans, puis le pupitre (fenêtre conning) ; sans pupitre dans l'incrustation de la tout-en-un (ses
# commandes restent dans son panneau, et le pupitre par Tab). Rien n'est calculé : valeurs publiées par le serveur.
# 0.16.0, bande de vue_conning (`en_bande`, remarque d'ETDEL : bande illisible à 1 600 × 900) : une seule rangée sur
# toute la largeur, cadrans à gauche (gyro, giration et navire, vitesses, machines) et pupitre à droite à la même
# hauteur (leviers, barre ou safrans, propulseurs), le tout mis à l'échelle de la bande.
# 0.17.0 (J9b, Android ; mode tactile, panneau_dessine.gd) : place plus étroite que LARGEUR_PAYSAGE (téléphone, tablette
# en portrait) : les quatre groupes (gyro, giration et navire, vitesses, machines) sont rangés en rangées dans la largeur
# (une colonne sur un téléphone en portrait), le pupitre dessous sur toute la largeur ; on glisse pour défiler.
# 0.17.0 (J9b, demande d'ETDEL : les commandes dans le langage d'OpenBridge) : le pupitre placé ici est redessiné
# (poste/pupitre.gd, poste/instruments/commandes_openbridge.gd) ; ACQUITTER devient un bouton d'OpenBridge (rouge
# clignotant tant qu'une alarme n'est pas acquittée, rouge fixe tant qu'une alarme acquittée dure, terne sinon).
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Pupitre := preload("res://poste/pupitre.gd")
const Commandes := preload("res://poste/commandes.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
const Cmd := preload("res://poste/instruments/commandes_openbridge.gd")
## 0.15.2 : genres des codes d'alarme de l'onglet (Protocole.FENETRES_ALARMES).
const GENRES_ALARMES: Array[String] = ["alerte", "machine", "fige"]

const GIRATION_ECHELLE := 60.0         # °/min, comme le conning de la 0.6.0
const LARGEUR_PAYSAGE := 1180.0        # px, dessin de référence de la fenêtre conning
const HAUT_CADRANS := 300.0
const ECART_PUPITRE_BANDE := 8.0       # px entre les cadrans et le pupitre dans la bande de vue_conning
const TAILLE_MIN_BANDE := 13           # px de référence : police au moins, dans la bande de vue_conning
## 0.16.0 : largeurs (px de référence) des groupes de la bande de vue_conning : gyro, giration et navire, vitesses ; les
## machines prennent le reste de LARGEUR_PAYSAGE (plus larges qu'en fenêtre conning : la police y est plus grande).
const LARGEUR_GYRO_BANDE := 250.0
const LARGEUR_GIRATION_BANDE := 280.0
const LARGEUR_VITESSES_BANDE := 200.0
const ECART_GROUPES := 8.0
const KILOWATTS_PAR_WATT := 0.001
## 0.17.0 : largeur de référence au moins de la disposition en blocs (groupe des machines, le plus large).
const LARGEUR_MIN_TACTILE := 346.0
## 0.17.0 : groupes du dessin paysage (px de référence), rangés en blocs dans une place étroite.
const BLOCS: Array[Rect2] = [Rect2(0.0, 0.0, 280.0, HAUT_CADRANS), Rect2(288.0, 0.0, 330.0, HAUT_CADRANS),
		Rect2(626.0, 0.0, 200.0, HAUT_CADRANS), Rect2(834.0, 0.0, LARGEUR_PAYSAGE - 834.0, HAUT_CADRANS)]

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
## 0.16.0 : bande de vue_conning : cadrans et pupitre sur une seule rangée (posé par le conning).
var en_bande := false

## 0.15.2 : suivi des alarmes et de leur acquittement, partagé avec les autres onglets (posé par le conning).
var alarmes := AlarmesPartagees.new()
## 0.16.0 : fenêtre qui peut conduire sans être aux commandes (posé par le conning) : pupitre inactif, sous un voile.
var spectatrice := false:
	set(valeur):
		spectatrice = valeur
		placer_pupitre()
var _voile: ColorRect = null
## 0.17.0 : hauteur des cadrans (px de référence) : HAUT_CADRANS, ou celle des blocs rangés.
var _haut_cadrans := HAUT_CADRANS


func _init() -> void:
	super._init()
	_voile = ColorRect.new()
	_voile.name = "VoileSpectatrice"
	_voile.mouse_filter = Control.MOUSE_FILTER_STOP
	_voile.visible = false
	add_child(_voile)


## Vrai si les commandes du pupitre sont inactives (fenêtre spectatrice) : le voile prend les clics.
func commandes_inactives() -> bool:
	return _voile.visible


func calculer_reference() -> void:
	if en_bande:
		reference = Vector2(_largeur_cadrans_bande() + _largeur_pupitre_bande(), HAUT_CADRANS)
		return
	# 0.17.0 : place étroite en mode tactile : groupes rangés en blocs, pupitre dessous sur toute la largeur.
	var largeur := LARGEUR_PAYSAGE
	_haut_cadrans = HAUT_CADRANS
	if disposer_en_blocs(BLOCS, LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE):
		largeur = reference.x
		_haut_cadrans = reference.y
	var hauteur_pupitre := 0.0
	if pupitre != null and description != null:
		var taille := pupitre.taille_reference()
		hauteur_pupitre = taille.y * minf(1.0, largeur / maxf(taille.x, 1.0))
	reference = Vector2(largeur, _haut_cadrans + 10.0 + hauteur_pupitre)


func dessiner() -> void:
	if en_bande:
		_dessiner_bande()
	elif en_blocs():
		_dessiner_blocs()
	else:
		_dessiner_paysage(0.0)


## Pupitre placé sous les cadrans, à l'échelle de l'onglet.
func placer_pupitre() -> void:
	if _voile == null:
		return
	_voile.visible = false
	if pupitre == null or not is_visible_in_tree():
		return
	pupitre.visible = description != null
	if not pupitre.visible:
		return
	calculer_reference()
	ajuster()
	var taille := pupitre.taille_reference()
	if en_bande:
		# 0.16.0 : à droite des cadrans, à leur hauteur.
		pupitre.position = decalage() + Vector2(_largeur_cadrans_bande() + ECART_PUPITRE_BANDE, 0.0) * echelle()
		pupitre.scale = Vector2.ONE * echelle() * HAUT_CADRANS / maxf(taille.y, 1.0)
	else:
		var y_haut := _haut_cadrans + 10.0
		var facteur := minf(1.0, reference.x / maxf(taille.x, 1.0))
		var x := (reference.x - taille.x * facteur) * 0.5
		pupitre.position = decalage() + Vector2(x, y_haut) * echelle()
		pupitre.scale = Vector2.ONE * echelle() * facteur
	pupitre.size = taille
	# Fenêtre spectatrice : voile sur le pupitre, au-dessus de lui (le poste peut l'avoir ajouté après).
	_voile.visible = spectatrice
	if spectatrice:
		_voile.color = Color(palette.fond, 0.45)
		_voile.position = pupitre.position
		_voile.size = taille * pupitre.scale
		if _voile.get_index() != get_child_count() - 1:
			move_child(_voile, -1)


func _process(delta: float) -> void:
	super._process(delta)
	placer_pupitre()


## 0.16.0 : largeur (px de référence) des cadrans dans la bande : LARGEUR_PAYSAGE, élargie pour que la rangée prenne
## toute la largeur de la bande quand elle est plus allongée que le dessin (navire au pupitre plus étroit, bande basse).
func _largeur_cadrans_bande() -> float:
	if size.x <= 0.0 or size.y <= 0.0:
		return LARGEUR_PAYSAGE
	return maxf(LARGEUR_PAYSAGE, HAUT_CADRANS * size.x / size.y - _largeur_pupitre_bande())


## 0.16.0 : largeur (px de référence) du pupitre et de son écart dans la bande, à la hauteur des cadrans ; 0 sans
## pupitre ou sans navire.
func _largeur_pupitre_bande() -> float:
	if pupitre == null or description == null:
		return 0.0
	var taille := pupitre.taille_reference()
	return ECART_PUPITRE_BANDE + taille.x * HAUT_CADRANS / maxf(taille.y, 1.0)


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

## 0.16.0 : gyrocompas, navire vu de dessus sous l'arc du taux de giration (vitesses transversales à l'avant et à
## l'arrière, vitesse longitudinale du loch), vitesses du GPS et du loch, machines.
func _dessiner_paysage(y: float) -> void:
	groupe(Rect2(0.0, y, 280.0, HAUT_CADRANS), "GYRO")
	_cadran_cap(Vector2(140.0, y + 168.0), 100.0)
	groupe(Rect2(288.0, y, 330.0, HAUT_CADRANS), "")
	_navire_et_giration(Rect2(288.0, y, 330.0, HAUT_CADRANS))
	_bloc_vitesses(Rect2(626.0, y, 200.0, HAUT_CADRANS))
	_machines(Rect2(834.0, y, LARGEUR_PAYSAGE - 834.0, HAUT_CADRANS))


## 0.17.0 : mêmes groupes rangés en blocs (place étroite en mode tactile), chacun dessiné comme en paysage.
func _dessiner_blocs() -> void:
	dessiner_blocs([_gyro.bind(BLOCS[0]), _giration.bind(BLOCS[1]), _bloc_vitesses.bind(BLOCS[2]),
			_machines.bind(BLOCS[3])])


func _gyro(cadre: Rect2) -> void:
	groupe(cadre, "GYRO")
	_cadran_cap(cadre.position + Vector2(140.0, 168.0), 100.0)


func _giration(cadre: Rect2) -> void:
	groupe(cadre, "")
	_navire_et_giration(cadre)


## 0.16.0 : bande de vue_conning : mêmes groupes sur LARGEUR_PAYSAGE, gyro et giration resserrés au profit des
## machines, élargis dans la même proportion si la bande est plus allongée (_largeur_cadrans_bande) ; le pupitre est
## placé à droite (placer_pupitre).
func _dessiner_bande() -> void:
	var facteur := _largeur_cadrans_bande() / LARGEUR_PAYSAGE
	var x := 0.0
	var largeur_gyro := LARGEUR_GYRO_BANDE * facteur
	groupe(Rect2(x, 0.0, largeur_gyro, HAUT_CADRANS), "GYRO")
	_cadran_cap(Vector2(x + largeur_gyro * 0.5, 168.0), 100.0)
	x += largeur_gyro + ECART_GROUPES
	var giration := Rect2(x, 0.0, LARGEUR_GIRATION_BANDE * facteur, HAUT_CADRANS)
	groupe(giration, "")
	_navire_et_giration(giration)
	x += giration.size.x + ECART_GROUPES
	var largeur_vitesses := LARGEUR_VITESSES_BANDE * facteur
	_bloc_vitesses(Rect2(x, 0.0, largeur_vitesses, HAUT_CADRANS))
	x += largeur_vitesses + ECART_GROUPES
	_machines(Rect2(x, 0.0, LARGEUR_PAYSAGE * facteur - x, HAUT_CADRANS))


# --- Cadrans ----------------------------------------------------------------------------------------------------

## Cap gyro : rose qui tourne (cap en haut, sous la ligne de foi), graduée tous les 5°, chiffrée tous les 30° (points
## cardinaux en lettres) ; cap en chiffres au centre. 0.15.1 : ni repère ni texte de la route fond (un compas ne montre
## que le cap). 0.16.0 : sans mesure du gyrocompas (NAN), rose au Nord et « ---,-° ».
func _cadran_cap(centre: Vector2, rayon: float) -> void:
	face_cadran(centre, rayon, "")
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
	texte_centre(centre.x, centre.y + 9.0, Unites.texte_cap(etat.cap_vrai if etat != null else NAN), 24,
			palette.texte_fort, true)


## Navire vu de dessus (l'avant en haut) sous l'arc du taux de giration (référence d'ETDEL
## conning_integre_idees_giration_entouree.png, inspiration seulement) : arc de ±GIRATION_ECHELLE °/min au-dessus de
## l'étrave (bâbord à gauche en rouge, tribord à droite en vert), barre du zéro à la valeur, repère et valeur du
## gyrocompas ; dans le navire, la vitesse longitudinale du loch ; de part et d'autre de l'avant et de l'arrière, les
## vitesses transversales du loch (flèche du côté où va le navire). NAN : ni barre, ni flèche, « --- ».
func _navire_et_giration(cadre: Rect2) -> void:
	var cx := cadre.get_center().x
	# Arc du taux de giration.
	var rayon_arc := 170.0
	var centre_arc := Vector2(cx, cadre.position.y + 34.0 + rayon_arc)
	var demi_ouverture := deg_to_rad(36.0)
	var milieu := -PI / 2.0
	draw_arc(centre_arc, rayon_arc, milieu - demi_ouverture, milieu, 32, Color(palette.babord, 0.75), 4.0, true)
	draw_arc(centre_arc, rayon_arc, milieu, milieu + demi_ouverture, 32, Color(palette.tribord, 0.75), 4.0, true)
	var angle_de := func(valeur: float) -> float:
		return milieu + demi_ouverture * clampf(valeur / GIRATION_ECHELLE, -1.04, 1.04)
	var pas := 10.0
	var k := -roundi(GIRATION_ECHELLE / pas)
	while k * pas <= GIRATION_ECHELLE + 1e-6:
		var valeur := k * pas
		var direction := Vector2(cos(angle_de.call(valeur)), sin(angle_de.call(valeur)))
		var grande := roundi(absf(valeur)) % 30 == 0
		draw_line(centre_arc + direction * (rayon_arc + 3.0), centre_arc + direction * (rayon_arc + (11.0 if grande
				else 7.0)), palette.texte, 2.0 if grande else 1.0, true)
		if grande:
			var ancre := centre_arc + direction * (rayon_arc + 20.0)
			texte_centre(ancre.x, ancre.y + 4.0, str(absi(roundi(valeur))), 11, palette.texte_attenue)
		k += 1
	var r := etat.r if etat != null else NAN
	if not is_nan(r):
		var giration := Unites.degres_par_minute(r)
		var couleur := palette.tribord if giration > 0.0 else palette.babord
		var debut: float = angle_de.call(0.0)
		var fin: float = angle_de.call(giration)
		if absf(fin - debut) > 1e-4:
			draw_arc(centre_arc, rayon_arc - 9.0, minf(debut, fin), maxf(debut, fin), 24, couleur, 10.0, true)
		var direction := Vector2(cos(fin), sin(fin))
		var travers := Vector2(-direction.y, direction.x)
		var pointe := centre_arc + direction * (rayon_arc - 16.0)
		var base := centre_arc + direction * (rayon_arc - 30.0)
		draw_colored_polygon(PackedVector2Array([pointe, base + travers * 7.0, base - travers * 7.0]), palette.aiguille)
	texte_centre(cx, cadre.position.y + 92.0, texte_giration(r), 20, palette.texte_fort, true)
	# Navire vu de dessus.
	var haut := cadre.position.y + 112.0
	var bas := cadre.end.y - 12.0
	var demi_largeur := 50.0
	var epaule := haut + 58.0
	var coque := PackedVector2Array([Vector2(cx, haut)])
	for i in range(1, 9):
		var t := float(i) / 8.0
		coque.append(Vector2(cx + demi_largeur * sin(t * PI / 2.0), lerpf(haut, epaule, t)))
	coque.append(Vector2(cx + demi_largeur, bas - 6.0))
	coque.append(Vector2(cx + demi_largeur - 6.0, bas))
	coque.append(Vector2(cx - demi_largeur + 6.0, bas))
	coque.append(Vector2(cx - demi_largeur, bas - 6.0))
	for i in range(8, 0, -1):
		var t := float(i) / 8.0
		coque.append(Vector2(cx - demi_largeur * sin(t * PI / 2.0), lerpf(haut, epaule, t)))
	draw_colored_polygon(coque, palette.case)
	coque.append(coque[0])
	draw_polyline(coque, palette.texte_attenue, 1.5, true)
	# Vitesse longitudinale (loch) au milieu.
	var u := etat.u if etat != null else NAN
	var y_long := (epaule + bas) * 0.5
	texte_centre(cx, y_long - 14.0, "LONG.", 10, palette.texte_attenue)
	var fleche := "" if is_nan(u) or absf(Unites.noeuds(u)) < 0.05 else ("↑ " if u > 0.0 else "↓ ")
	texte_centre(cx, y_long + 8.0, fleche + Unites.nombre(absf(Unites.noeuds(u)), 1), 18, palette.texte_fort, true)
	texte_centre(cx, y_long + 24.0, "nd", 11, palette.texte_attenue)
	# Vitesses transversales à l'avant et à l'arrière.
	_transversale(Vector2(cx, epaule - 6.0), demi_largeur, etat.v_avant if etat != null else NAN)
	_transversale(Vector2(cx, bas - 22.0), demi_largeur, etat.v_arriere if etat != null else NAN)


## Vitesse transversale (m/s, > 0 vers tribord) au droit de `point` : flèche hors du navire, du côté où il va, et
## valeur ; sans mouvement, la valeur seule à tribord ; NAN : « --- ».
func _transversale(point: Vector2, demi_largeur: float, vitesse: float) -> void:
	var noeuds := Unites.noeuds(vitesse)
	var cote := -1.0 if not is_nan(vitesse) and noeuds < -0.005 else 1.0
	var depart := point + Vector2(cote * (demi_largeur + 6.0), 0.0)
	var mouvement := not is_nan(vitesse) and absf(noeuds) >= 0.005
	if mouvement:
		var bout := depart + Vector2(cote * 30.0, 0.0)
		draw_line(depart, bout, palette.texte_fort, 3.0, true)
		draw_colored_polygon(PackedVector2Array([bout + Vector2(cote * 10.0, 0.0), bout + Vector2(0.0, -7.0),
				bout + Vector2(0.0, 7.0)]), palette.texte_fort)
	var x_texte := depart.x + cote * (44.0 if mouvement else 4.0)
	var chaine := Unites.nombre(absf(noeuds), 2)
	if cote > 0.0:
		texte(Vector2(x_texte, point.y + 6.0), chaine, 16, palette.texte_fort, true)
	else:
		texte_droite(x_texte, point.y + 6.0, chaine, 16, palette.texte_fort, true)


## Vitesses du GPS (fond, route fond) et du loch (surface), gîte du clinomètre, en champs d'instrument ; dessous, le
## bouton ACQUITTER des alarmes de conduite.
func _bloc_vitesses(cadre: Rect2) -> void:
	groupe(cadre, "VITESSES")
	var e := etat
	var lignes := [
		["FOND", Unites.nombre(Unites.noeuds(e.vitesse_fond if e != null else NAN), 1), "nd"],
		["ROUTE FOND", Unites.texte_cap(e.route_fond if e != null else NAN), ""],
		["SURFACE", Unites.nombre(Unites.noeuds(e.vitesse_surface if e != null else NAN), 1), "nd"],
		["GÎTE", texte_gite(e.gite if e != null else NAN), ""],
	]
	for i in lignes.size():
		var ligne: Array = lignes[i]
		champ_instrument(Rect2(cadre.position.x + 10.0, cadre.position.y + 30.0 + i * 52.0, cadre.size.x - 20.0, 46.0),
				str(ligne[0]), str(ligne[1]), str(ligne[2]))
	var a_acquitter := alarme_a_acquitter()
	var etat_bouton := "inactif"
	if a_acquitter:
		etat_bouton = "alerte" if allumage_clignotant() else ""
	elif alarme_active():
		etat_bouton = "alerte"
	var rect := Rect2(cadre.position.x + 10.0, cadre.end.y - 56.0, cadre.size.x - 20.0, 44.0)
	Cmd.bouton(self, police(), rect, "", 15, etat_bouton != "inactif", etat_bouton)
	texte_centre(rect.get_center().x, rect.get_center().y + 15.0 * 0.36, "ACQUITTER", 15,
			Cmd.encre_bouton(etat_bouton != "inactif", etat_bouton))
	if etat_bouton != "inactif":
		cible(rect, acquitter_alarmes)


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
	var drapeau := etat != null and ligne < etat.drapeaux.size() and etat.drapeaux[ligne]
	# 0.16.0 : dans la bande (police plus grande), « DRAPEAU » en titre du cadran, chiffres tous les 100 %.
	face_cadran(centre, rayon, "" if en_bande and drapeau else "PAS %")
	if en_bande and drapeau:
		texte_centre(centre.x, centre.y - rayon - 12.0, "DRAPEAU", 12, palette.avertissement)
	var debut := deg_to_rad(150.0)
	var fin := deg_to_rad(390.0)
	var milieu := (debut + fin) * 0.5
	draw_arc(centre, rayon - 3.0, debut, milieu, 24, Color(palette.avertissement, 0.7), 4.0, true)
	draw_arc(centre, rayon - 3.0, milieu, fin, 24, Color(palette.accent, 0.5), 4.0, true)
	graduer(centre, rayon - 6.0, debut, fin, -100.0, 100.0, 25.0, 100.0 if en_bande else 50.0,
			func(valeur: float) -> String: return str(absi(roundi(valeur))), Callable(), _taille_chiffres(rayon))
	var reel := etat.pas[ligne] * 100.0 if etat != null and ligne < etat.pas.size() else NAN
	var ordonne := etat.pas_ordonnes[ligne] * 100.0 if etat != null and ligne < etat.pas_ordonnes.size() else NAN
	if not is_nan(ordonne):
		consigne(centre, lerpf(debut, fin, clampf((ordonne + 100.0) / 200.0, 0.0, 1.0)), rayon, palette.accent)
	if not is_nan(reel):
		aiguille(centre, lerpf(debut, fin, clampf((reel + 100.0) / 200.0, 0.0, 1.0)), rayon - 12.0, palette.aiguille,
				3.0)
	texte_centre(centre.x, centre.y + rayon * 0.8, Unites.pour_cent(reel / 100.0), 15, palette.texte_fort, true)
	if drapeau and not en_bande:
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
