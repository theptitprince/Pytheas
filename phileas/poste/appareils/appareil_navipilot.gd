# ETDEL © 2026 — pilote automatique à l'image du Sperry Marine NAVIPILOT 4000 (J11b) : CDU et sélecteur de barre
#
# 0.20.0 (J11b). D'après la description publique du CDU (Control and Display Unit) du NAVIPILOT 4000 (notice
# d'installation et d'utilisation 5001916 Rev B, § 2.2 à 2.20, tableau 2-1 ; résumé dans
# docs/recherches/appareils_reels_references.md § 4), redessiné, sans logo ni marque d'homologation :
# - écran LCD graphique rétroéclairé : zone MODE (AUTO, ou HAND quand la barre est à la main), ACTIVE en vidéo inverse
#   si cette fenêtre a la commande du navire (message commande), source du cap (HDG GYRO ou HDG MAG), cap mesuré par la
#   source en vigueur (« **** » sans mesure), SET HEADING (cap à suivre publié par le serveur), PRESET HEADING (cap
#   pré-affiché, local), méthode de virage (RUD LIM : limite de barre ; RATE : taux en °/min ou RADIUS : rayon en NM),
#   indicateur ALARM (vidéo inverse clignotante, fixe une fois acquitté) et OFF HDG, ligne du bas au choix (ordre de
#   barre publié, barre réelle mesurée, taux de giration du gyrocompas), libellés des quatre touches programmables ;
# - touches MODE, MENU (fait défiler les menus des touches programmables), PRESET puis ACCEPT, 1/10° (le bouton
#   rotatif passe au dixième de degré), TAKE OVER (prise de commande de la fenêtre), luminosité ▲▼ (au bout de
#   l'échelle, palette suivante : jour, crépuscule, nuit) ; bouton rotatif du cap ordonné (un cran = 1°, ou 0,1°,
#   sens horaire = augmente ; sans PRESET, le cap à suivre change aussitôt) ;
# - à côté, le sélecteur de mode de barre (HAND ↔ AUTO) du panneau de commande de barre : modes du serveur
#   « manuel » et « cap » (tout ordre de barre à la main remet le serveur en manuel : le sélecteur le montre).
# Menus des touches programmables (MENU) : PARAMETER (RUDDER = gain, COUNTER RUDDER = contre-barre, RUD LIM = limite de
# barre, OFF HDG = écart d'alarme ; − et + puis EXIT), TURN (RATE ou RADIUS : méthode de virage du serveur ; RADIUS
# offert seulement avec le loch en service, comme sur l'appareil réel ; − et + sur la valeur de la méthode en vigueur),
# HDG SOURCE (GYRO, MAG), DISPLAY (ligne du bas). Alarme d'écart de cap calculée par le serveur (« pilote:ecart_cap »),
# acquittée par la touche programmable ACK, partagée avec les autres fenêtres du navire.
# Tout est calculé par le serveur (pytheas/serveur/pilote.py) : le CDU envoie les réglages (message pilote, unités du
# protocole) et montre l'état publié (etat_pilote). Rien n'est envoyé si la fenêtre n'est pas aux commandes (seul
# TAKE OVER agit) ni hors exercice.
# Non simulé (n'apparaît pas) : WAYPOINT CONTROL et NAV CONTROL (suivi de route), NFU et FU / HELM (barre de secours,
# barre à roue : la barre à main est celle du pupitre), EXTERNAL, WEATHER et ADAPTIVE (pas de houle avant J13),
# déclinaison et vitesse manuelles, chargement, clé produit, bus NAVINET, transfert de main CALL UP, deux compas,
# contraste et test d'affichage, menus de mise en service.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "navipilot"
const MILLE := 1852.0
const DELAI_ATTENTE := 3.0                           # s : au-delà, un ordre non publié n'est plus montré
## Pages des touches programmables (MENU) ; MODE ouvre la page des modes.
const PAGE_MODE := "MODE"
const PAGE_PARAMETRES := "PARAMETER"
const PAGE_VIRAGE := "TURN"
const PAGE_SOURCE := "HDG SOURCE"
const PAGE_AFFICHAGE := "DISPLAY"
const PAGES_MENU: Array[String] = [PAGE_PARAMETRES, PAGE_VIRAGE, PAGE_SOURCE, PAGE_AFFICHAGE]
## Réglages de la page PARAMETER : [champ du protocole, libellé de la touche, libellé à l'écran, pas, unité].
const PARAMETRES := [["gain", "RUDDER", "RUDDER", 0.1, ""], ["contre_barre", "C-RUDDER", "COUNTER RUDDER", 0.1, ""],
		["limite", "RUD LIM", "RUD LIM", 1.0, "°"], ["ecart_alarme", "OFF HDG", "OFF HDG LIMIT", 1.0, "°"]]
const PAS_TAUX := 5.0                                # °/min (comme l'onglet Pilote)
const PAS_RAYON := 0.05                              # NM (ESTIME, pas d'affichage au centième de mille)
## Ligne du bas (DISPLAY OPTIONS de la notice) : ordre de barre, barre réelle, taux de giration.
const LIGNES_BAS: Array[String] = ["ordre", "barre", "rot"]

var _page := PAGE_PARAMETRES
var _edition := ""                                   # champ de PARAMETER en cours de réglage ("" : aucun)
var _dixieme := false                                # bouton rotatif au dixième de degré
var _preset := NAN                                   # degrés, cap pré-affiché (NAN : aucun)
var _cap_demande := NAN                              # degrés, cap envoyé pas encore publié
var _instant_cap := 0.0


func taille_facade() -> Vector2:
	return Vector2(760.0, 288.0)                     # CDU 287,8 × 143,8 mm (notice) à 2 px/mm + sélecteur (ESTIME)


func rect_ecran() -> Rect2:
	return Rect2(22.0, 22.0, 352.0, 204.0)


func reglages_defaut() -> Dictionary:
	return {"ligne_bas": "ordre"}


func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("2c1d08"), "texte": Color("f0b85a"), "fort": Color("ffd890"),
					"faible": Color("8a6430"), "accent": Color("ffd890"), "alarme": Color("ffb060"),
					"grille": Color("5c4018")}
		NUIT:
			return {"fond": Color("040101"), "texte": Color("b8321e"), "fort": Color("d0402a"),
					"faible": Color("5a180e"), "accent": Color("d0402a"), "alarme": Color("e04a30"),
					"grille": Color("2a0a06")}
	return {"fond": Color("c7cfbf"), "texte": Color("1b2016"), "fort": Color("0b0e09"), "faible": Color("7f8a76"),
			"accent": Color("0b0e09"), "alarme": Color("0b0e09"), "grille": Color("98a28e")}


## L'écran de jour (LCD transflectif, fond clair) pâlit avec la luminosité au lieu de s'assombrir.
func couleur(cle: String) -> Color:
	if eclairage == JOUR and cle == "fond":
		return palette()["fond"].lerp(Color("e4eadf"), 0.3 * (1.0 - float(luminosite) / NIVEAUX_LUMINOSITE))
	return lum(palette().get(cle, Color.MAGENTA))


# --- État ----------------------------------------------------------------------------------------------------------

func afficher_pilote(nouveau: Protocole.EtatPilote) -> void:
	super(nouveau)
	if nouveau != null and not is_nan(_cap_demande) \
			and absf(angle_difference(deg_to_rad(_cap_demande), nouveau.cap)) < deg_to_rad(0.05):
		_cap_demande = NAN
	_relever_alarmes()


## Mode publié du pilote (manuel sans état reçu).
func mode() -> String:
	return Protocole.MODE_PILOTE_MANUEL if etat_pilote == null else etat_pilote.mode


func en_auto() -> bool:
	return mode() == Protocole.MODE_PILOTE_CAP


## Source du cap en vigueur (« gyro » ou « magnetique »).
func source() -> String:
	return "gyro" if etat_pilote == null else etat_pilote.source


## Cap mesuré par la source en vigueur (degrés ; NAN sans mesure).
func cap_mesure() -> float:
	var cap := mesure(source(), "cap")
	return NAN if is_nan(cap) else fposmod(rad_to_deg(cap), 360.0)


## Cap à suivre affiché (degrés) : celui envoyé tant qu'il n'est pas publié, sinon celui du serveur.
func cap_ordonne() -> float:
	if not is_nan(_cap_demande) and maintenant() - _instant_cap < DELAI_ATTENTE:
		return _cap_demande
	return NAN if etat_pilote == null else fposmod(rad_to_deg(etat_pilote.cap), 360.0)


func cap_preset() -> float:
	return _preset


func methode() -> String:
	return Protocole.METHODE_TAUX if etat_pilote == null else etat_pilote.methode


## Vrai si cette fenêtre a la commande du navire (ACTIVE) et que l'exercice est en cours : ses réglages partent.
func commande_active() -> bool:
	return actif and etat != null and etat.aux_commandes and envoyer_pilote.is_valid()


## Le loch est-il en service (RADIUS seulement avec un loch comme source de vitesse, notice § 2.14) ?
func loch_disponible() -> bool:
	return etat != null and etat.instruments.has(Protocole.INSTRUMENT_LOCH)


func genres_alarmes() -> Array:
	return ["pilote"]


func alarmes_presentes() -> PackedStringArray:
	if etat_pilote != null and etat_pilote.alarme:
		return PackedStringArray([Protocole.ALARME_PILOTE])
	return PackedStringArray()


func _envoyer(reglages: Dictionary) -> int:
	if not commande_active():
		return -1
	return int(envoyer_pilote.call(reglages))


# --- Touches -------------------------------------------------------------------------------------------------------

## Bouton rotatif : un cran (sens > 0 : horaire) ; 1° ou 0,1° ; PRESET engagé : cap pré-affiché seulement.
func tourner(sens: int) -> void:
	var pas := (0.1 if _dixieme else 1.0) * signf(sens)
	if not is_nan(_preset):
		_preset = fposmod(snappedf(_preset + pas, 0.1), 360.0)
		queue_redraw()
		return
	if not commande_active():
		return
	var depart := cap_ordonne()
	if is_nan(depart):
		depart = cap_mesure()
	if is_nan(depart):
		return
	var cap := fposmod(snappedf(depart + pas, 0.1), 360.0)
	if _envoyer({"cap": deg_to_rad(cap)}) >= 0:
		_cap_demande = cap
		_instant_cap = maintenant()


func touche_preset() -> void:
	if is_nan(_preset):
		var depart := cap_ordonne()
		_preset = cap_mesure() if is_nan(depart) else depart
		if is_nan(_preset):
			_preset = 0.0
	else:
		_preset = NAN
	queue_redraw()


func touche_accept() -> void:
	if is_nan(_preset):
		return
	if _envoyer({"cap": deg_to_rad(_preset)}) >= 0:
		_cap_demande = _preset
		_instant_cap = maintenant()
		_preset = NAN
	queue_redraw()


func touche_dixieme() -> void:
	_dixieme = not _dixieme
	queue_redraw()


func touche_prise() -> void:
	if etat != null and etat.aux_commandes:
		return
	if prendre_commande.is_valid():
		prendre_commande.call()


func touche_mode() -> void:
	_page = PAGE_MODE
	_edition = ""
	queue_redraw()


func touche_menu() -> void:
	_edition = ""
	var i := PAGES_MENU.find(_page)
	_page = PAGES_MENU[(i + 1) % PAGES_MENU.size()]
	queue_redraw()


## Luminosité ▲▼ ; au bout de l'échelle, palette suivante (plus claire en montant, plus sombre en descendant).
func touche_lumiere(sens: int) -> void:
	if sens > 0 and luminosite >= NIVEAUX_LUMINOSITE and eclairage > JOUR:
		eclairage -= 1
		luminosite = 1
	elif sens < 0 and luminosite <= 1 and eclairage < NUIT:
		eclairage += 1
		luminosite = NIVEAUX_LUMINOSITE
	else:
		luminosite = clampi(luminosite + sens, 1, NIVEAUX_LUMINOSITE)
	enregistrer_reglages()
	queue_redraw()


## Sélecteur de mode de barre : HAND (manuel) ou AUTO (cap).
func selecteur(nouveau: String) -> void:
	if nouveau != mode():
		_envoyer({"mode": nouveau})


## Libellés des quatre touches programmables de la page en cours ("" : touche sans fonction).
func libelles_programmables() -> PackedStringArray:
	if alarme_a_acquitter():
		var avec_ack := _libelles_page()
		avec_ack[3] = "ACK"
		return avec_ack
	return _libelles_page()


func _libelles_page() -> PackedStringArray:
	if not _edition.is_empty():
		return PackedStringArray(["−", "+", "", "EXIT"])
	match _page:
		PAGE_MODE:
			return PackedStringArray(["AUTO", "", "", ""])
		PAGE_PARAMETRES:
			return PackedStringArray([PARAMETRES[0][1], PARAMETRES[1][1], PARAMETRES[2][1], PARAMETRES[3][1]])
		PAGE_VIRAGE:
			return PackedStringArray(["RATE", "RADIUS" if loch_disponible() else "", "−", "+"])
		PAGE_SOURCE:
			return PackedStringArray(["GYRO", "MAG", "", ""])
		PAGE_AFFICHAGE:
			return PackedStringArray(["RUD ORD", "RUDDER", "ROT", ""])
	return PackedStringArray(["", "", "", ""])


## Touche programmable `indice` (0 à 3, de gauche à droite).
func touche_programmable(indice: int) -> void:
	if alarme_a_acquitter() and indice == 3:
		acquitter_alarmes()
		return
	if not _edition.is_empty():
		match indice:
			0:
				regler(_edition, -1)
			1:
				regler(_edition, 1)
			3:
				_edition = ""
		queue_redraw()
		return
	match _page:
		PAGE_MODE:
			if indice == 0:
				selecteur(Protocole.MODE_PILOTE_CAP)
		PAGE_PARAMETRES:
			_edition = str(PARAMETRES[indice][0])
		PAGE_VIRAGE:
			match indice:
				0:
					if methode() != Protocole.METHODE_TAUX:
						_envoyer({"methode": Protocole.METHODE_TAUX})
				1:
					if loch_disponible() and methode() != Protocole.METHODE_RAYON:
						_envoyer({"methode": Protocole.METHODE_RAYON})
				2:
					regler("rayon" if methode() == Protocole.METHODE_RAYON else "taux_max", -1)
				3:
					regler("rayon" if methode() == Protocole.METHODE_RAYON else "taux_max", 1)
		PAGE_SOURCE:
			if indice < 2:
				var nouvelle: String = Protocole.SOURCES_CAP[indice]
				if nouvelle != source():
					_envoyer({"source": nouvelle})
		PAGE_AFFICHAGE:
			if indice < 3:
				poser_reglage("ligne_bas", LIGNES_BAS[indice])
	queue_redraw()


## Réglage `champ` changé d'un pas (sens > 0 : plus), envoyé dans les unités du protocole (bornes : serveur).
func regler(champ: String, sens: int) -> void:
	var affiche := valeur_affichee(champ)
	if is_nan(affiche):
		return
	var pas := PAS_RAYON if champ == "rayon" else (PAS_TAUX if champ == "taux_max" else 0.1)
	for p: Array in PARAMETRES:
		if p[0] == champ:
			pas = float(p[3])
	_envoyer({champ: valeur_protocole(champ, affiche + pas * sens)})


## Valeur affichée d'un réglage publié (sans dimension ; degrés ; °/min ; NM).
func valeur_affichee(champ: String) -> float:
	if etat_pilote == null:
		return NAN
	match champ:
		"gain":
			return etat_pilote.gain
		"contre_barre":
			return etat_pilote.contre_barre
		"limite":
			return rad_to_deg(etat_pilote.limite)
		"ecart_alarme":
			return rad_to_deg(etat_pilote.ecart_alarme)
		"taux_max":
			return rad_to_deg(etat_pilote.taux_max) * 60.0
		"rayon":
			return etat_pilote.rayon / MILLE
	return NAN


## Valeur du protocole d'un réglage affiché (arrondie au pas de l'affichage).
static func valeur_protocole(champ: String, affiche: float) -> float:
	match champ:
		"gain", "contre_barre":
			return maxf(snappedf(affiche, 0.1), 0.0)
		"limite", "ecart_alarme":
			return deg_to_rad(roundf(affiche))
		"taux_max":
			return deg_to_rad(roundf(affiche)) / 60.0
		"rayon":
			return snappedf(affiche, 0.01) * MILLE
	return affiche


# --- Dessin --------------------------------------------------------------------------------------------------------

const GRIS_CDU := Color("3a3e44")
const TOUCHE_CDU := {"couleur": Color("50555c")}


func dessiner_facade(taille: Vector2) -> void:
	# CDU : boîtier gris foncé, écran à gauche, touches et bouton rotatif à droite, touches programmables dessous.
	var cdu := Rect2(0.0, 0.0, 576.0, taille.y)
	boitier(cdu, GRIS_CDU, 14.0)
	draw_rect(rect_ecran().grow(6.0), Color("15171a"))
	var ecran := rect_ecran()
	var l := (ecran.size.x - 3.0 * 8.0) / 4.0
	for i in 4:
		touche(Rect2(ecran.position.x + i * (l + 8.0), 238.0, l, 30.0), "", touche_programmable.bind(i), TOUCHE_CDU)
	var x0 := 392.0
	touche(Rect2(x0, 22.0, 80.0, 32.0), "MODE", touche_mode, TOUCHE_CDU)
	touche(Rect2(x0 + 92.0, 22.0, 80.0, 32.0), "MENU", touche_menu, TOUCHE_CDU)
	touche(Rect2(x0, 64.0, 80.0, 32.0), "PRESET", touche_preset,
			{"couleur": TOUCHE_CDU["couleur"], "voyant": Color("40c060") if not is_nan(_preset) else Color("1c2a1c")})
	touche(Rect2(x0 + 92.0, 64.0, 80.0, 32.0), "ACCEPT", touche_accept, TOUCHE_CDU)
	touche(Rect2(x0, 106.0, 80.0, 32.0), "1/10°", touche_dixieme,
			{"couleur": TOUCHE_CDU["couleur"], "voyant": Color("40c060") if _dixieme else Color("1c2a1c")})
	var aux := etat != null and etat.aux_commandes
	touche(Rect2(x0 + 92.0, 106.0, 80.0, 32.0), "TAKE\nOVER", touche_prise,
			{"couleur": Color("5a4a2a"), "taille": 10.0, "voyant": Color("40c060") if aux else Color("1c2a1c")})
	touche(Rect2(x0, 160.0, 38.0, 30.0), "@haut", touche_lumiere.bind(1), TOUCHE_CDU)
	touche(Rect2(x0, 200.0, 38.0, 30.0), "@bas", touche_lumiere.bind(-1), TOUCHE_CDU)
	var soleil := Vector2(x0 + 19.0, 248.0)
	var gris_soleil := Color("c8ccd0") if eclairage != NUIT else Color("d89a3a")
	draw_circle(soleil, 3.5, gris_soleil)
	for i in 8:
		var a := TAU * i / 8.0
		draw_line(soleil + Vector2.from_angle(a) * 5.5, soleil + Vector2.from_angle(a) * 8.0, gris_soleil, 1.2)
	molette(Vector2(500.0, 210.0), 52.0, tourner, Color("26292d"))
	texte_milieu(Vector2(500.0, 146.0), "SET HDG", 9.0, Color("b8bcc0") if eclairage != NUIT else Color("d89a3a"), 0,
			police_facade())
	# Sélecteur de mode de barre (panneau de commande de barre), à droite du CDU.
	_selecteur(Rect2(590.0, 0.0, 170.0, taille.y))


## Panneau du sélecteur de mode de barre : commutateur rotatif à deux positions, HAND à gauche, AUTO à droite.
func _selecteur(panneau: Rect2) -> void:
	boitier(panneau, Color("2f3237"), 12.0)
	var c := panneau.get_center() + Vector2(0.0, 18.0)
	var gris := Color("c8ccd0") if eclairage != NUIT else Color("d89a3a")
	texte_milieu(Vector2(c.x, panneau.position.y + 30.0), "STEERING MODE", 10.0, gris, 0, police_facade())
	var positions := {Protocole.MODE_PILOTE_MANUEL: [-0.75, "HAND"], Protocole.MODE_PILOTE_CAP: [0.75, "AUTO"]}
	for m: String in positions:
		var a: float = -PI / 2.0 + float(positions[m][0])
		var p := c + Vector2.from_angle(a) * 74.0
		texte_milieu(p, positions[m][1], 13.0, gris, 0, police_facade())
		draw_line(c + Vector2.from_angle(a) * 52.0, c + Vector2.from_angle(a) * 60.0, gris, 2.0)
		cible(Rect2(p - Vector2(32.0, 18.0), Vector2(64.0, 36.0)), selecteur.bind(m))
	draw_circle(c, 46.0, Color("1c1e21"))
	draw_circle(c, 40.0, Color("43474d"))
	var angle: float = -PI / 2.0 + float(positions[mode()][0])
	var axe := Vector2.from_angle(angle)
	var cote := Vector2(-axe.y, axe.x)
	draw_colored_polygon(PackedVector2Array([c - axe * 38.0 + cote * 9.0, c + axe * 38.0 + cote * 9.0,
			c + axe * 38.0 - cote * 9.0, c - axe * 38.0 - cote * 9.0]), Color("202226"))
	draw_line(c + axe * 12.0, c + axe * 36.0, Color("e8eaec"), 3.0)
	cible(Rect2(c - Vector2(40.0, 40.0), Vector2(80.0, 80.0)),
			selecteur.bind(Protocole.MODE_PILOTE_MANUEL if en_auto() else Protocole.MODE_PILOTE_CAP))


func dessiner_ecran(zone: Rect2) -> void:
	var fort := couleur("fort")
	var texte_c := couleur("texte")
	var faible := couleur("faible")
	var fond := couleur("fond")
	var p := zone.grow(-6.0)
	# Bandeau du haut : mode, ACTIVE, source, alarme.
	var haut := Rect2(p.position, Vector2(p.size.x, 28.0))
	texte_milieu(Vector2(p.position.x + 4.0, haut.get_center().y), "AUTO" if en_auto() else "HAND", 18.0, fort, -1)
	if etat != null and etat.aux_commandes:
		var r := Rect2(p.position.x + 72.0, haut.position.y + 4.0, 64.0, 20.0)
		draw_rect(r, fort)
		texte_milieu(r.get_center(), "ACTIVE", 12.0, fond)
	texte_milieu(Vector2(p.position.x + 196.0, haut.get_center().y), "HDG " + ("MAG" if source() == "magnetique"
			else "GYRO"), 12.0, texte_c)
	var alarme := alarme_active()
	if alarme or alarme_a_acquitter():
		var r := Rect2(p.end.x - 70.0, haut.position.y + 4.0, 70.0, 20.0)
		# Non acquittée : vidéo inverse clignotante ; acquittée et toujours présente : vidéo inverse fixe.
		var inverse := clignote() if alarme_a_acquitter() else alarme
		if inverse:
			draw_rect(r, couleur("alarme"))
			texte_milieu(r.get_center(), "ALARM", 12.0, fond)
		else:
			draw_rect(r, couleur("alarme"), false, 1.5)
			texte_milieu(r.get_center(), "ALARM", 12.0, couleur("alarme"))
	draw_line(Vector2(p.position.x, haut.end.y + 2.0), Vector2(p.end.x, haut.end.y + 2.0), couleur("grille"), 1.0)
	# Cap mesuré (grand) à gauche ; cap à suivre et cap pré-affiché à droite.
	var y := haut.end.y + 8.0
	texte(Vector2(p.position.x, y + 10.0), "HEADING", 9.0, faible)
	var cap := cap_mesure()
	# Cap mesuré en grands caractères de l'écran graphique ; « **** » sans mesure (notice, tableau 2-1).
	texte(Vector2(p.position.x + 2.0, y + 66.0), "****" if is_nan(cap) else "%05.1f°" % cap, 44.0, fort)
	var xd := p.position.x + 200.0
	texte(Vector2(xd, y + 10.0), "SET HEADING", 9.0, faible)
	var ordonne := cap_ordonne()
	texte(Vector2(p.end.x, y + 38.0), "---.-°" if is_nan(ordonne) else "%05.1f°" % ordonne, 24.0, fort, 1)
	texte(Vector2(xd, y + 56.0), "PRESET HEADING", 9.0, faible)
	if not is_nan(_preset):
		texte(Vector2(p.end.x, y + 78.0), "%05.1f°" % _preset, 18.0, texte_c, 1)
	if _dixieme:
		texte(Vector2(p.position.x + 4.0, y + 80.0), "1/10°", 10.0, texte_c)
	y += 90.0
	draw_line(Vector2(p.position.x, y), Vector2(p.end.x, y), couleur("grille"), 1.0)
	# Méthode de virage, ou réglage en cours d'édition.
	if not _edition.is_empty():
		var libelle := ""
		var unite := ""
		for prm: Array in PARAMETRES:
			if prm[0] == _edition:
				libelle = prm[2]
				unite = prm[4]
		var v := valeur_affichee(_edition)
		var format := "%.1f" if _edition in ["gain", "contre_barre"] else "%.0f"
		texte(Vector2(p.position.x + 4.0, y + 18.0), libelle, 13.0, fort)
		texte(Vector2(p.end.x, y + 18.0), "--" if is_nan(v) else (format % v) + unite, 16.0, fort, 1)
	else:
		var limite := valeur_affichee("limite")
		texte(Vector2(p.position.x + 4.0, y + 16.0), "RUD LIM %s" % ("--" if is_nan(limite) else "%.0f°" % limite),
				12.0, texte_c)
		if methode() == Protocole.METHODE_RAYON:
			var rayon := valeur_affichee("rayon")
			texte(Vector2(p.end.x, y + 16.0), "RADIUS %s" % ("--" if is_nan(rayon) else "%.2f NM" % rayon), 12.0,
					texte_c, 1)
		else:
			var taux := valeur_affichee("taux_max")
			texte(Vector2(p.end.x, y + 16.0), "RATE %s" % ("--" if is_nan(taux) else "%.0f°/min" % taux), 12.0,
					texte_c, 1)
	if alarme:
		texte(Vector2(p.position.x + 4.0, y + 33.0), "OFF HDG", 12.0, couleur("alarme"))
	texte(Vector2(p.end.x, y + 33.0), _ligne_bas(), 12.0, texte_c, 1)
	# Libellés des touches programmables, au bas de l'écran, au-dessus des touches.
	var bas := zone.end.y - 20.0
	draw_line(Vector2(zone.position.x, bas), Vector2(zone.end.x, bas), couleur("grille"), 1.0)
	var libelles := libelles_programmables()
	var l := zone.size.x / 4.0
	var titre_page := "MODE" if _page == PAGE_MODE else _page
	texte(Vector2(p.position.x + 4.0, bas - 3.0), titre_page, 8.0, faible)
	for i in 4:
		if i > 0:
			draw_line(Vector2(zone.position.x + i * l, bas), Vector2(zone.position.x + i * l, zone.end.y), couleur("grille"),
					1.0)
		var actuelle := _libelle_en_vigueur(i)
		var centre := Vector2(zone.position.x + (i + 0.5) * l, bas + 10.0)
		if actuelle and not libelles[i].is_empty():
			draw_rect(Rect2(zone.position.x + i * l + 2.0, bas + 2.0, l - 4.0, 16.0), fort)
			texte_milieu(centre, libelles[i], 10.0, fond)
		else:
			texte_milieu(centre, libelles[i], 10.0, texte_c)


## Vrai si la touche programmable `i` montre la valeur en vigueur (vidéo inverse).
func _libelle_en_vigueur(i: int) -> bool:
	if not _edition.is_empty() or (alarme_a_acquitter() and i == 3):
		return false
	match _page:
		PAGE_MODE:
			return i == 0 and en_auto()
		PAGE_VIRAGE:
			return (i == 0 and methode() == Protocole.METHODE_TAUX) or (i == 1 and methode() == Protocole.METHODE_RAYON)
		PAGE_SOURCE:
			return i < 2 and Protocole.SOURCES_CAP[i] == source()
		PAGE_AFFICHAGE:
			return i < 3 and LIGNES_BAS[i] == str(reglage("ligne_bas"))
	return false


## Ligne du bas : ordre de barre publié, barre réelle mesurée ou taux de giration du gyrocompas.
func _ligne_bas() -> String:
	match str(reglage("ligne_bas")):
		"barre":
			var barres: Variant = null if etat == null else (etat.mesures.get("barre", {}) as Dictionary).get("barres")
			if barres is Array and not (barres as Array).is_empty():
				var somme := 0.0
				for b: Variant in barres:
					somme += float(b)
				return "RUDDER " + _barre(somme / (barres as Array).size())
			return "RUDDER --"
		"rot":
			var rot := mesure(Protocole.INSTRUMENT_GYRO, "rot")
			return "ROT --" if is_nan(rot) else "ROT %+.0f°/min" % (rad_to_deg(rot) * 60.0)
	return "RUD ORDER --" if etat == null else "RUD ORDER " + _barre(etat.barre_ordonnee)


## Angle de barre « P 5.0° » (bâbord) ou « S 5.0° » (tribord).
static func _barre(angle: float) -> String:
	if is_nan(angle):
		return "--"
	var d := rad_to_deg(angle)
	return "%s %.1f°" % ["P" if d < -0.05 else ("S" if d > 0.05 else " "), absf(d)]


# --- Essais --------------------------------------------------------------------------------------------------------

func preparer_essai() -> void:
	if etat != null:
		etat.aux_commandes = true


func ouvrir_menu_essai() -> void:
	_page = PAGE_VIRAGE
	_edition = ""
	_preset = 92.0
	queue_redraw()


func alarme_essai() -> void:
	_preset = NAN
	_page = PAGE_PARAMETRES
	if etat_pilote != null:
		etat_pilote.alarme = true
	_relever_alarmes()
	queue_redraw()
