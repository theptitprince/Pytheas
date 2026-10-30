# ETDEL © 2026 — onglet Pilote auto du conning : cap, cap à suivre, taux de giration, ordre de barre, réglages
#
# 0.15.1 (retour d'ETDEL : « On a oublié l'instrument pilote automatique !! » ; référence : panneau de barre d'un
# simulateur, docs/references_visuelles/radar_barre_pilote_automatique.webp, inspiration seulement, rien n'est
# recopié ; décision d'ETDEL du 29/10/2026 : « on reste basique pour le pilote » : manuel et tenue de cap seulement, le
# changement de cap toujours au plus court). Le pilote est calculé par le SERVEUR (pytheas/serveur/pilote.py : Python
# calcule, Godot affiche) ; l'onglet montre son état (message etat_pilote, accusé d'un message pilote) et l'état publié
# du navire, et envoie les réglages (message pilote) :
# - modes : MANUEL (barre à la main), CAP (tenue de cap, changement de cap au plus court à taux de giration limité),
#   touches lumineuses (celle du mode publié éclairée) ; tout ordre de barre de la fenêtre de conduite remet le pilote
#   en manuel (le serveur le fait, l'onglet le montre) ;
# - cap actuel (rose tournante, cap vrai publié) et cap à suivre : saisie au clavier de l'onglet (trois chiffres), ±1,
#   ±10, validation (ENTRÉE) ; tant qu'il n'est pas validé, le cap préparé s'affiche en couleur d'accent (retouche
#   d'ETDEL : ni voyant VIRAGE, ni flèches de virage ±10° aussitôt, doublons du taux de giration et des boutons ±10) ;
# - taux de giration publié (barre, bâbord en rouge, tribord en vert) ; ordre de barre (barre ordonnée publiée,
#   chiffres rouges à bâbord, verts à tribord) et barre réelle ;
# - alarme d'écart de cap (calculée par le serveur) : voyant clignotant ; 0.15.2 (ETDEL) : acquittement tenu par le
#   serveur pour toutes les fenêtres du navire (alarmes_partagees.gd, « pilote:ecart_cap ») ; interface commune des
#   onglets (alarme_active, alarme_a_acquitter, acquitter_alarmes : le titre de l'onglet clignote, le buzzer sonne) ;
# - réglages de gouverne : gain (barre par degré d'écart), contre-barre, limite de barre, taux de giration limite,
#   écart d'alarme (− et +, bornés par le serveur).
# Thème sombre seulement (décision d'ETDEL). Comme un vrai pilote, l'écran ne montre que valeurs, modes et commandes,
# sans phrase d'explication ni mot d'état (ETDEL : « on est des marins, on s'en doute »). Aucun calcul de physique ni
# de régulation ici.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
## 0.15.2 : genre du code d'alarme du pilote (Protocole.ALARME_PILOTE).
const GENRES_ALARMES: Array[String] = ["pilote"]

## Modes : [mode du protocole, libellé].
const MODES := [[Protocole.MODE_PILOTE_MANUEL, "MANUEL"], [Protocole.MODE_PILOTE_CAP, "CAP"]]
## Réglages : [champ du protocole, libellé, pas d'un appui (unités affichées), unité affichée].
const REGLAGES := [
	["gain", "Gain", 0.1, ""],
	["contre_barre", "Contre-barre", 0.1, ""],
	["limite", "Limite de barre", 1.0, "°"],
	["taux_max", "Taux limite", 5.0, "°/min"],
	["ecart_alarme", "Écart d'alarme", 1.0, "°"],
]
const ECHELLE_GIRATION_MIN := 30.0       # °/min, demi-échelle de la barre de giration au moins

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
## État du pilote (serveur) ; null : jamais réglé dans cette session (manuel, réglages par défaut du serveur).
var pilote: Protocole.EtatPilote = null
## Envoi des réglages (Callable(reglages: Dictionary) -> int, posé par le conning) ; actif : session, exercice.
var envoyer := Callable()
var actif := false
var _saisie := ""                        # chiffres tapés au clavier de l'onglet
var _cap_prepare := NAN                  # degrés, cap à suivre préparé (±1, ±10) et pas encore validé
## 0.15.2 : suivi des alarmes et de leur acquittement, partagé avec les autres onglets (posé par le conning).
var alarmes := AlarmesPartagees.new()


func calculer_reference() -> void:
	reference = Vector2(1180.0, 640.0)


func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	if description != null and (nouvelle == null or nouvelle.nom != description.nom):
		alarmes.oublier_genres(GENRES_ALARMES)    # 0.15.2 : autre navire (le même navire, redonné : rien)
	description = nouvelle
	pilote = null
	_annuler_saisie()


func afficher_etat(etat_navire: Protocole.EtatNavire) -> void:
	etat = etat_navire


## État du pilote reçu du serveur (etat_pilote, ou accusé d'un message pilote) pour le navire suivi.
func afficher_pilote(nouveau: Protocole.EtatPilote) -> void:
	if nouveau == null:
		return
	pilote = nouveau
	alarmes.relever(GENRES_ALARMES, PackedStringArray([Protocole.ALARME_PILOTE]) if alarme_active()
			else PackedStringArray())


## Mode du pilote ("manuel" tant qu'il n'est pas connu).
func mode() -> String:
	return pilote.mode if pilote != null else Protocole.MODE_PILOTE_MANUEL


## Choisit un mode (manuel, cap).
func choisir_mode(nouveau: String) -> void:
	if not Protocole.MODES_PILOTE.has(nouveau):
		return
	_envoyer({"mode": nouveau})


## Cap à suivre préparé : ±`pas` degrés depuis le cap préparé, sinon le cap à suivre, sinon le cap actuel.
func cap_de(pas: float) -> void:
	var depart := _cap_prepare
	if is_nan(depart):
		depart = _cap_de_depart()
	if is_nan(depart):
		return
	_saisie = ""
	_cap_prepare = fposmod(roundf(depart) + pas, 360.0)


## Clavier : un chiffre de plus (trois au plus).
func taper(chiffre: String) -> void:
	if _saisie.length() >= 3:
		_saisie = ""
	_saisie += chiffre
	_cap_prepare = fposmod(float(_saisie.to_int()), 360.0)


## Clavier : saisie effacée.
func effacer_saisie() -> void:
	_annuler_saisie()


## Validation (ENTRÉE) : le cap préparé devient le cap à suivre (en manuel, il attend l'engagement du pilote).
func valider() -> void:
	if is_nan(_cap_prepare):
		return
	if _envoyer({"cap": deg_to_rad(_cap_prepare)}) >= 0:
		_annuler_saisie()


## Réglage `champ` changé d'un pas (sens > 0 : plus), dans les unités du protocole.
func regler(champ: String, sens: int) -> void:
	if pilote == null:
		return
	for reglage: Array in REGLAGES:
		if reglage[0] != champ:
			continue
		var affiche := valeur_affichee(champ) + float(reglage[2]) * sens
		_envoyer({champ: valeur_protocole(champ, affiche)})


# --- Alarme (interface commune des onglets, 0.15.1 : le conning fait clignoter le titre et sonner le buzzer) -----

## Vrai si l'alarme d'écart de cap (calculée par le serveur) est présente.
func alarme_active() -> bool:
	return pilote != null and pilote.alarme


## Vrai si l'alarme, présente ou passée, n'a pas été acquittée (ici ou dans une autre fenêtre du navire).
func alarme_a_acquitter() -> bool:
	return alarmes.a_acquitter(GENRES_ALARMES)


## Acquitte l'alarme (bouton ACQUITTER) : dans toutes les fenêtres du navire, par le serveur ; voyant fixe tant qu'elle
## dure ; une alarme passée est oubliée.
func acquitter_alarmes() -> void:
	alarmes.acquitter(GENRES_ALARMES)


## Valeur affichée d'un réglage (gain, contre-barre ; degrés ; °/min).
func valeur_affichee(champ: String) -> float:
	if pilote == null:
		return NAN
	match champ:
		"gain":
			return pilote.gain
		"contre_barre":
			return pilote.contre_barre
		"limite":
			return rad_to_deg(pilote.limite)
		"ecart_alarme":
			return rad_to_deg(pilote.ecart_alarme)
		"taux_max":
			return Unites.degres_par_minute(pilote.taux_max)
	return NAN


## Valeur du protocole d'un réglage affiché (arrondie au pas de l'affichage).
static func valeur_protocole(champ: String, affiche: float) -> float:
	match champ:
		"gain", "contre_barre":
			return snappedf(affiche, 0.1)
		"limite", "ecart_alarme":
			return deg_to_rad(roundf(affiche))
		"taux_max":
			return deg_to_rad(roundf(affiche)) / 60.0
	return affiche


func cap_actuel_degres() -> float:
	return rad_to_deg(etat.cap_vrai) if etat != null else NAN


func _cap_de_depart() -> float:
	return rad_to_deg(pilote.cap) if pilote != null and pilote.en_tenue() else cap_actuel_degres()


func _envoyer(reglages: Dictionary) -> int:
	if not actif or not envoyer.is_valid():
		return -1
	return int(envoyer.call(reglages))


func _annuler_saisie() -> void:
	_saisie = ""
	_cap_prepare = NAN


# --- Dessin ---------------------------------------------------------------------------------------------------

func dessiner() -> void:
	if description == null:
		groupe(Rect2(Vector2.ZERO, reference), "PILOTE")
		texte_centre(reference.x * 0.5, reference.y * 0.5, "Hors session", 18, palette.texte_attenue)
		return
	_modes(Rect2(0.0, 0.0, reference.x, 70.0))
	_cap(Rect2(0.0, 78.0, 372.0, 562.0))
	_cap_a_suivre(Rect2(380.0, 78.0, 372.0, 562.0))
	_barre_et_reglages(Rect2(760.0, 78.0, 420.0, 562.0))


func _modes(cadre: Rect2) -> void:
	groupe(cadre, "")
	var courant := mode()
	# Touches de mode lumineuses : celle du mode publié éclairée, l'autre sombre.
	for i in MODES.size():
		var m: Array = MODES[i]
		var rect := Rect2(cadre.position.x + 8.0 + i * 188.0, cadre.position.y + 8.0, 180.0, 54.0)
		bouton_lumineux(rect, str(m[1]), choisir_mode.bind(str(m[0])), m[0] == courant, palette.accent, false, 16,
				actif)
	var a_acquitter := alarme_a_acquitter()
	voyant(Rect2(cadre.end.x - 300.0, cadre.position.y + 12.0, 150.0, 46.0), "ALARME CAP",
			alarme_active() or a_acquitter, palette.alerte, a_acquitter)
	bouton(Rect2(cadre.end.x - 142.0, cadre.position.y + 8.0, 134.0, 54.0), "ACQUITTER", acquitter_alarmes,
			"" if a_acquitter else "inactif", 13)


func _cap(cadre: Rect2) -> void:
	groupe(cadre, "GYRO")
	var centre := cadre.position + Vector2(cadre.size.x * 0.5, 250.0)
	var rayon := 150.0
	face_cadran(centre, rayon, "")
	var cap := cap_actuel_degres()
	var origine := 0.0 if is_nan(cap) else cap
	for k in 72:
		var degres := k * 5.0
		var angle := deg_to_rad(degres - origine) - PI / 2.0
		var direction := Vector2(cos(angle), sin(angle))
		draw_line(centre + direction * (rayon - (12.0 if k % 2 == 0 else 6.0)), centre + direction * rayon,
				palette.texte, 2.0 if k % 6 == 0 else 1.0, true)
		if k % 6 == 0:
			var lettres := {0: "N", 90: "E", 180: "S", 270: "W"}
			var chaine: String = lettres.get(roundi(degres), "%02d" % roundi(degres / 10.0))
			var ancre := centre + direction * (rayon - 26.0)
			texte_centre(ancre.x, ancre.y + 6.0, chaine, 15 if lettres.has(roundi(degres)) else 12,
					palette.babord if chaine == "N" else palette.texte)
	var haut := centre + Vector2(0.0, -rayon - 2.0)
	draw_colored_polygon(PackedVector2Array([haut, haut + Vector2(-9.0, -14.0), haut + Vector2(9.0, -14.0)]),
			palette.avertissement)
	if pilote != null and pilote.en_tenue() and not is_nan(cap):
		consigne(centre, deg_to_rad(rad_to_deg(pilote.cap) - cap) - PI / 2.0, rayon, palette.accent)
	if not is_nan(_cap_prepare) and not is_nan(cap):
		consigne(centre, deg_to_rad(_cap_prepare - cap) - PI / 2.0, rayon, Color(palette.accent, 0.45))
	boite(Rect2(centre.x - 80.0, centre.y - 28.0, 160.0, 52.0), palette.case, palette.bordure, 1.0, 4.0)
	texte_centre(centre.x, centre.y + 12.0, Unites.texte_cap(etat.cap_vrai) if etat != null else "---,-°", 32,
			palette.texte_fort, true)
	_giration(Rect2(cadre.position.x + 12.0, cadre.position.y + 440.0, cadre.size.x - 24.0, 108.0))


func _giration(rect: Rect2) -> void:
	texte(rect.position + Vector2(0.0, 12.0), "GIRATION", 12, palette.texte_attenue)
	var echelle := ECHELLE_GIRATION_MIN
	if pilote != null:
		echelle = maxf(echelle, ceilf(Unites.degres_par_minute(pilote.taux_max) * 1.5 / 30.0) * 30.0)
	var barre := Rect2(rect.position.x + 10.0, rect.position.y + 30.0, rect.size.x - 20.0, 22.0)
	boite(barre, palette.cadran, palette.cadran_bord, 1.0, 3.0)
	var milieu := barre.get_center().x
	draw_rect(Rect2(barre.position.x, barre.end.y - 4.0, barre.size.x * 0.5, 4.0), Color(palette.babord, 0.8))
	draw_rect(Rect2(milieu, barre.end.y - 4.0, barre.size.x * 0.5, 4.0), Color(palette.tribord, 0.8))
	for k in range(-3, 4):
		var x := milieu + barre.size.x * 0.5 * k / 3.0
		draw_line(Vector2(x, barre.position.y), Vector2(x, barre.position.y + 6.0), palette.texte, 1.0)
		texte_centre(x, barre.end.y + 16.0, "%d" % absi(roundi(echelle * k / 3.0)), 11, palette.texte_attenue)
	if pilote != null and pilote.en_tenue():
		# Taux limite du pilote, de part et d'autre.
		for signe: float in [-1.0, 1.0]:
			var x_limite := milieu + barre.size.x * 0.5 * clampf(signe * Unites.degres_par_minute(pilote.taux_max)
					/ echelle, -1.0, 1.0)
			draw_line(Vector2(x_limite, barre.position.y - 3.0), Vector2(x_limite, barre.end.y + 3.0),
					Color(palette.accent, 0.8), 2.0)
	if etat != null:
		var taux := Unites.degres_par_minute(etat.r)
		var x := milieu + barre.size.x * 0.5 * clampf(taux / echelle, -1.0, 1.0)
		draw_rect(Rect2(x - 3.0, barre.position.y - 4.0, 6.0, barre.size.y + 8.0), palette.avertissement)
		texte_centre(rect.get_center().x, rect.end.y - 6.0, Unites.texte_giration(etat.r), 18, palette.texte_fort, true)


func _cap_a_suivre(cadre: Rect2) -> void:
	groupe(cadre, "CAP À SUIVRE")
	var prepare := not is_nan(_cap_prepare)
	var affiche := "---"
	if prepare:
		affiche = "%03d" % posmod(roundi(_cap_prepare), 360) if _saisie.is_empty() else _saisie.lpad(3, "_")
	elif pilote != null:
		affiche = "%03d" % posmod(roundi(rad_to_deg(pilote.cap)), 360)
	var ecran := Rect2(cadre.position.x + 40.0, cadre.position.y + 32.0, 200.0, 70.0)
	boite(ecran, palette.cadran, palette.accent if prepare else palette.cadran_bord, 2.0 if prepare else 1.0, 4.0)
	texte_centre(ecran.get_center().x, ecran.end.y - 16.0, affiche + "°", 44,
			palette.accent if prepare else palette.texte_fort, true)
	var etat_bouton := "" if actif else "inactif"
	bouton(Rect2(ecran.end.x + 8.0, ecran.position.y, 84.0, 70.0), "ENTRÉE", valider,
			etat_bouton if prepare else "inactif", 15)
	# ±1 et ±10.
	var pas := [[-10.0, "−10"], [-1.0, "−1"], [1.0, "+1"], [10.0, "+10"]]
	for i in pas.size():
		bouton(Rect2(cadre.position.x + 12.0 + i * 88.0, cadre.position.y + 112.0, 82.0, 48.0), str(pas[i][1]),
				cap_de.bind(float(pas[i][0])), etat_bouton, 16)
	# Clavier.
	var touches := ["7", "8", "9", "4", "5", "6", "1", "2", "3", "C", "0", ""]
	for i in touches.size():
		var t := str(touches[i])
		if t.is_empty():
			continue
		var rect := Rect2(cadre.position.x + 60.0 + (i % 3) * 86.0, cadre.position.y + 172.0 + floori(i / 3.0) * 54.0,
				80.0, 48.0)
		if t == "C":
			bouton(rect, "Effacer", effacer_saisie, etat_bouton, 13)
		else:
			bouton(rect, t, taper.bind(t), etat_bouton, 20)


func _barre_et_reglages(cadre: Rect2) -> void:
	groupe(cadre, "BARRE")
	# Barre ordonnée : chiffres rouges à bâbord, verts à tribord.
	var ordre := rad_to_deg(etat.barre_ordonnee) if etat != null else NAN
	var ecran := Rect2(cadre.position.x + 20.0, cadre.position.y + 40.0, 230.0, 56.0)
	boite(ecran, palette.cadran, palette.cadran_bord, 1.0, 4.0)
	var babord := not is_nan(ordre) and ordre < -0.05
	var tribord := not is_nan(ordre) and ordre > 0.05
	texte_centre(ecran.position.x + 57.0, ecran.end.y - 15.0, "%02d" % roundi(absf(ordre)) if babord else "00", 38,
			palette.babord if babord else Color(palette.babord, 0.3), true)
	texte_centre(ecran.position.x + 173.0, ecran.end.y - 15.0, "%02d" % roundi(absf(ordre)) if tribord else "00", 38,
			palette.tribord if tribord else Color(palette.tribord, 0.3), true)
	texte_centre(ecran.position.x + 57.0, ecran.position.y - 3.0, "BÂBORD", 10, palette.babord)
	texte_centre(ecran.position.x + 173.0, ecran.position.y - 3.0, "TRIBORD", 10, palette.tribord)
	# Barre réelle (moyenne des safrans).
	if etat != null and not etat.barres.is_empty() and description != null and description.barre_max > 0.0:
		var reelle := 0.0
		for b in etat.barres:
			reelle += b
		reelle /= etat.barres.size()
		var piste := Rect2(ecran.end.x + 14.0, ecran.position.y + 18.0, 150.0, 16.0)
		boite(piste, palette.cadran, palette.cadran_bord, 1.0, 3.0)
		var x := piste.get_center().x + piste.size.x * 0.5 * clampf(reelle / description.barre_max, -1.0, 1.0)
		draw_rect(Rect2(minf(x, piste.get_center().x), piste.position.y + 3.0, absf(x - piste.get_center().x),
				piste.size.y - 6.0), palette.tribord if reelle > 0.0 else palette.babord)
		texte_centre(piste.get_center().x, piste.position.y - 6.0, "RÉELLE", 10, palette.texte_attenue)
		texte_centre(piste.get_center().x, piste.end.y + 18.0, Unites.texte_barre(reelle), 14, palette.texte_fort, true)
	# Réglages de gouverne.
	var y := cadre.position.y + 124.0
	draw_line(Vector2(cadre.position.x + 8.0, y - 8.0), Vector2(cadre.end.x - 8.0, y - 8.0), palette.bordure, 1.0)
	texte(Vector2(cadre.position.x + 12.0, y + 8.0), "RÉGLAGES", 12, palette.texte_attenue)
	y += 22.0
	var etat_reglage := "" if actif and pilote != null else "inactif"
	for reglage: Array in REGLAGES:
		var champ := str(reglage[0])
		texte(Vector2(cadre.position.x + 14.0, y + 30.0), str(reglage[1]), 14, palette.texte)
		bouton(Rect2(cadre.position.x + 214.0, y + 4.0, 44.0, 44.0), "−", regler.bind(champ, -1), etat_reglage, 18)
		var valeur := valeur_affichee(champ)
		var decimales := 1 if champ == "gain" or champ == "contre_barre" else 0
		var chaine := "—" if is_nan(valeur) else Unites.nombre(valeur, decimales) + " " + str(reglage[3])
		texte_centre(cadre.position.x + 312.0, y + 32.0, chaine.strip_edges(), 15, palette.texte_fort, true)
		bouton(Rect2(cadre.position.x + 366.0, y + 4.0, 44.0, 44.0), "+", regler.bind(champ, 1), etat_reglage, 18)
		y += 62.0
