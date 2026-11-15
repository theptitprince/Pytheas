# ETDEL © 2026 — onglet AUTOPILOT du conning : cap, cap à suivre, taux de giration, ordre de barre, réglages
#
# Libellés de bord en anglais (docs/50_postes.md § 11.9) : HAND, AUTO, SET HDG, OFF HDG, ACK… ; point décimal. Gain et
# contre-barre se règlent à la création du navire, pas à bord (docs/20_instruments.md § 6.9) : réglages de l'onglet
# réduits à la limite de barre, au taux limite et à l'écart d'alarme.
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
# - alarmes d'écart de cap (OFF HDG) et de source du cap absente (HDG FAIL), calculées par le serveur : voyant
#   clignotant ; 0.15.2 (ETDEL) : acquittement tenu par le serveur pour toutes les fenêtres du navire
#   (alarmes_partagees.gd, « pilote:ecart_cap », « pilote:source ») ; interface commune des
#   onglets (alarme_active, alarme_a_acquitter, acquitter_alarmes : le titre de l'onglet clignote, le buzzer sonne) ;
# - réglages de gouverne : gain (barre par degré d'écart), contre-barre, limite de barre, taux de giration limite,
#   écart d'alarme (− et +, bornés par le serveur).
# 0.16.0 (corrections d'ETDEL en essai de la 0.15.x) : le pilote ne gère que le cap (c'est l'ECDIS qui calcule la
# route fond avec la dérive) : la rose ne porte que la ligne de foi et le cap, aucun repère (ni route fond, ni triangle
# du cap à suivre, lu en chiffres) ; cap à suivre au dixième de degré (pavé avec virgule, clavier : chiffres, virgule
# ou point, Entrée, Retour arrière ; ±0,1, ±1, ±10 ; « 095,3° » ; ordre en radians, sans arrondi au degré) ; source du
# cap au choix, GYRO1, GYRO2 ou MAG (boutons lumineux, réglage source du message pilote) : la rose montre le cap de la source
# en vigueur (mesures du gyrocompas ou du compas magnétique, NAN : « ---,-° »). « On joue le vrai » : toute mesure
# absente (NAN) laisse la rose sans aiguille ni valeur. Fenêtre spectatrice (pas aux commandes, posé par le conning) :
# commandes affichées mais inactives ; l'acquittement reste possible.
# Thème sombre seulement (décision d'ETDEL). Comme un vrai pilote, l'écran ne montre que valeurs, modes et commandes,
# sans phrase d'explication ni mot d'état (ETDEL : « on est des marins, on s'en doute »). Aucun calcul de physique ni
# de régulation ici.
# 0.17.0 (J9b, Android ; mode tactile, panneau_dessine.gd) : place plus étroite que LARGEUR_PAYSAGE : touches de mode,
# de source et d'alarme rangées sur plusieurs rangées, puis rose du cap, cap à suivre et barre rangés en blocs dans la
# largeur (une colonne sur un téléphone en portrait) ; on glisse pour défiler.
# 0.17.0 (J9b, demande d'ETDEL : les commandes dans le langage d'OpenBridge) : touches de mode et de source en boutons
# lumineux de commande (poste/instruments/commandes_openbridge.gd : éclairé selon l'état publié, ordre en attente : bord
# qui clignote), pavé du cap à suivre, ±0,1, ±1, ±10, ENTRÉE et réglages en boutons ordinaires d'OpenBridge (v1.0.1,
# Apache-2.0, esprit et formes seulement), afficheur du cap à suivre en consigne (cadre et chiffres de la consigne tant
# qu'il n'est pas validé) ; mêmes places, mêmes cibles tactiles (40 px au moins), mêmes ordres.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
const Cmd := preload("res://poste/instruments/commandes_openbridge.gd")
## 0.15.2 : genre des codes d'alarme du pilote (Protocole.ALARME_PILOTE, ALARME_PILOTE_SOURCE).
const GENRES_ALARMES: Array[String] = ["pilote"]

## Modes : [mode du protocole, libellé].
const MODES := [[Protocole.MODE_PILOTE_MANUEL, "HAND"], [Protocole.MODE_PILOTE_CAP, "AUTO"]]
## 0.16.0 : sources du cap (Protocole.SOURCES_CAP) : [source, libellé] (0.31.0 : GYRO 1, GYRO 2, comme au NAVIPILOT).
const SOURCES := [[Protocole.INSTRUMENT_GYRO1, "GYRO1"], [Protocole.INSTRUMENT_GYRO2, "GYRO2"],
		[Protocole.INSTRUMENT_MAGNETIQUE, "MAG"]]
## 0.16.0 : pas du cap à suivre (degrés) et leurs libellés.
const PAS_CAP := [[-10.0, "−10"], [-1.0, "−1"], [-0.1, "−0.1"], [0.1, "+0.1"], [1.0, "+1"], [10.0, "+10"]]
const SEPARATEUR := "."
const CHIFFRES_ENTIERS := 3
## Ordre de source envoyé pas encore publié : bord qui clignote au plus ce temps (ms).
const ATTENTE_SOURCE_MS := 5000
## Réglages : [champ du protocole, libellé, pas d'un appui (unités affichées), unité affichée].
const REGLAGES := [
	["limite", "RUDDER LIMIT", 1.0, "°"],
	["taux_max", "RATE LIMIT", 5.0, "°/min"],
	["ecart_alarme", "OFF HDG", 1.0, "°"],
]
const ECHELLE_GIRATION_MIN := 30.0       # °/min, demi-échelle de la barre de giration au moins
## 0.17.0 : dessin paysage (px de référence) ; rose du cap, cap à suivre et barre, rangés en blocs sous cette largeur ;
## largeur au moins (bloc de la barre) ; touches de la rangée des modes : groupes [largeur], hauteur d'une rangée.
const LARGEUR_PAYSAGE := 1180.0
const LARGEUR_MIN_TACTILE := 420.0
const BLOCS: Array[Rect2] = [Rect2(0.0, 78.0, 372.0, 562.0), Rect2(380.0, 78.0, 372.0, 562.0),
		Rect2(760.0, 78.0, 420.0, 562.0)]
const LARGEURS_GROUPES_MODES: Array[float] = [376.0, 264.0, 300.0, 212.0]
const HAUT_RANGEE_MODES := 62.0

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
## État du pilote (serveur) ; null : jamais réglé dans cette session (manuel, réglages par défaut du serveur).
var pilote: Protocole.EtatPilote = null
## Envoi des réglages (Callable(reglages: Dictionary) -> int, posé par le conning) ; actif : session, exercice.
var envoyer := Callable()
var actif := false
## 0.16.0 : fenêtre qui peut conduire sans être aux commandes (posé par le conning) : commandes inactives. 07/11/2026 : le
## pilote commande tous les safrans : spectatrice tant que la fenêtre ne les tient pas tous ; bouton TAKE COMMAND (prise_visible,
## posé par le conning, comme la touche TAKE OVER du NAVIPILOT) : un appui les prend, allumé quand elle les tient.
var spectatrice := false
var prise_visible := false
## Prise de commande des safrans (Callable() -> int, posée par le conning).
var prendre_commande := Callable()
var _saisie := ""                        # saisie au pavé ou au clavier (« 95,3 »)
var _cap_prepare := NAN                  # degrés, cap à suivre préparé (saisie, ±0,1, ±1, ±10) et pas encore validé
var _source_demandee := ""
var _source_demandee_ms := 0
## 0.15.2 : suivi des alarmes et de leur acquittement, partagé avec les autres onglets (posé par le conning).
var alarmes := AlarmesPartagees.new()


func calculer_reference() -> void:
	# 0.17.0 : place étroite en mode tactile : rangée des modes repliée, puis les trois blocs.
	var largeur := largeur_tactile(LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE)
	var modes := Rect2(0.0, 0.0, largeur, hauteur_modes(largeur))
	var blocs: Array[Rect2] = [modes]
	blocs.append_array(BLOCS)
	if disposer_en_blocs(blocs, LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE):
		return
	reference = Vector2(LARGEUR_PAYSAGE, 640.0)


## 0.17.0 : groupes de la rangée des modes (modes, sources, alarme) rangés dans `largeur` : leurs positions relatives
## (px de référence) ; à la largeur du dessin paysage, une seule rangée comme avant.
static func places_modes(largeur: float) -> Array[Vector2]:
	var places: Array[Vector2] = []
	var x := 0.0
	var y := 0.0
	for l in LARGEURS_GROUPES_MODES:
		if x > 0.0 and x + l > largeur:
			x = 0.0
			y += HAUT_RANGEE_MODES
		places.append(Vector2(x, y))
		x += l + 16.0
	return places


## 0.17.0 : hauteur de la rangée des modes dans `largeur` (70 px de référence sur une rangée).
static func hauteur_modes(largeur: float) -> float:
	return places_modes(largeur)[-1].y + 70.0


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
	if pilote.source == _source_demandee:
		_source_demandee = ""
	alarmes.relever(GENRES_ALARMES, codes_presents(), self)


## Mode du pilote ("manuel" tant qu'il n'est pas connu).
func mode() -> String:
	return pilote.mode if pilote != null else Protocole.MODE_PILOTE_MANUEL


## Choisit un mode (manuel, cap).
func choisir_mode(nouveau: String) -> void:
	if not Protocole.MODES_PILOTE.has(nouveau):
		return
	_envoyer({"mode": nouveau})


## Source du cap publiée par le serveur (la première de SOURCES_CAP tant qu'elle n'est pas connue).
func source() -> String:
	return pilote.source if pilote != null and Protocole.SOURCES_CAP.has(pilote.source) else Protocole.SOURCES_CAP[0]


## 0.16.0 : choisit la source du cap (Protocole.SOURCES_CAP) : réglage source du message pilote.
func choisir_source(nouvelle: String) -> void:
	if not Protocole.SOURCES_CAP.has(nouvelle):
		return
	if _envoyer({"source": nouvelle}) >= 0 and nouvelle != source():
		_source_demandee = nouvelle
		_source_demandee_ms = Time.get_ticks_msec()


## Vrai si la source `nom` a été demandée et n'est pas encore publiée (bord du bouton qui clignote).
func source_en_attente(nom: String) -> bool:
	return _source_demandee == nom and Time.get_ticks_msec() - _source_demandee_ms < ATTENTE_SOURCE_MS


## Cap de la source en vigueur (rad) : mesure du gyrocompas ou du compas magnétique (cap compas) ; NAN sans mesure.
## Gyro sans aucune mesure reçue (vérité de la tout-en-un) : cap_vrai.
func cap_source() -> float:
	if etat == null:
		return NAN
	var nom := source()
	var mesure: Variant = etat.mesures.get(nom)
	if mesure is Dictionary and (mesure as Dictionary).has("cap"):
		var valeur: Variant = (mesure as Dictionary)["cap"]
		return float(valeur) if valeur is float or valeur is int else NAN
	return etat.cap_vrai if nom != Protocole.INSTRUMENT_MAGNETIQUE and etat.mesures.is_empty() else NAN


## 0.31.0 : giration du gyro de la source (gyro de la place si la source est le magnétique), comme le NAVIPILOT ;
## vérité de la tout-en-un (aucune mesure reçue) : r.
func giration_source() -> float:
	if etat == null:
		return NAN
	if etat.mesures.is_empty():
		return etat.r
	var nom := source()
	var gyro := etat.capteur(Protocole.INSTRUMENT_GYRO) if nom == Protocole.INSTRUMENT_MAGNETIQUE else nom
	var rot: Variant = (etat.mesures.get(gyro, {}) as Dictionary).get("rot")
	return float(rot) if rot is float or rot is int else NAN


## Vrai si les commandes du pilote agissent : session, exercice en cours, fenêtre aux commandes (ou qui ne conduit pas).
func commande_active() -> bool:
	return actif and not spectatrice


## Bouton TAKE COMMAND : tous les safrans ; sans effet si la fenêtre les tient déjà.
func _prendre_safrans() -> void:
	if spectatrice and prendre_commande.is_valid():
		prendre_commande.call()


## Cap à suivre préparé : ±`pas` degrés (0,1, 1, 10) depuis le cap préparé, sinon le cap à suivre, sinon le cap
## actuel ; au dixième de degré.
func cap_de(pas: float) -> void:
	var depart := _cap_prepare
	if is_nan(depart):
		depart = _cap_de_depart()
	if is_nan(depart):
		return
	_saisie = ""
	_cap_prepare = dixieme(fposmod(dixieme(depart) + pas, 360.0))
	if _cap_prepare >= 360.0:
		_cap_prepare = 0.0


## Angle (degrés) arrondi au dixième, sans résidu binaire (953 / 10 donne le double le plus proche de 95,3).
static func dixieme(degres: float) -> float:
	return roundf(degres * 10.0) / 10.0


## Cap (degrés) au dixième : « 095,3 » (sans unité) ; NAN : « ---,- ».
static func texte_dixieme(degres: float) -> String:
	if is_nan(degres) or is_inf(degres):
		return "---.-"
	var dixiemes := posmod(roundi(degres * 10.0), 3600)
	return "%03d.%d" % [int(dixiemes / 10.0), dixiemes % 10]


## Pavé ou clavier : un chiffre, ou le séparateur décimal (« , » ou « . ») ; trois chiffres entiers et un décimal au
## plus : au-delà, la saisie repart de ce chiffre.
func taper(caractere: String) -> void:
	var separe := _saisie.contains(SEPARATEUR)
	if caractere == SEPARATEUR or caractere == ".":
		if separe:
			return
		_saisie = ("0" if _saisie.is_empty() else _saisie) + SEPARATEUR
	elif caractere.length() == 1 and caractere.is_valid_int():
		var complet := _saisie.get_slice(SEPARATEUR, 1).length() >= 1 if separe \
				else _saisie.length() >= CHIFFRES_ENTIERS
		if complet:
			_saisie = ""
		_saisie += caractere
	else:
		return
	_cap_prepare = valeur_saisie(_saisie)


## Valeur (degrés, dans [0, 360[) d'une saisie « 95,3 » ; NAN si elle est vide.
static func valeur_saisie(texte_saisi: String) -> float:
	if texte_saisi.is_empty():
		return NAN
	var nombre := texte_saisi.replace(SEPARATEUR, ".").trim_suffix(".")
	var valeur := nombre.to_float()
	return valeur if valeur < 360.0 else fposmod(valeur, 360.0)


## Clavier : dernier caractère retiré.
func retirer_caractere() -> void:
	if _saisie.is_empty():
		return
	_saisie = _saisie.substr(0, _saisie.length() - 1)
	_cap_prepare = valeur_saisie(_saisie)


## Pavé : saisie effacée.
func effacer_saisie() -> void:
	_annuler_saisie()


## Saisie en cours (« 95,3 » ; "" : aucune).
func saisie() -> String:
	return _saisie


## Cap à suivre préparé (degrés ; NAN : aucun).
func cap_prepare() -> float:
	return _cap_prepare


## Validation (ENTRÉE) : le cap préparé devient le cap à suivre (en manuel, il attend l'engagement du pilote) ; envoyé
## en radians tel quel (au dixième de degré près, sans arrondi au degré).
func valider() -> void:
	if is_nan(_cap_prepare):
		return
	if _envoyer({"cap": deg_to_rad(_cap_prepare)}) >= 0:
		_annuler_saisie()


## Clavier de la fenêtre, onglet ouvert : chiffres (rangée du haut ou pavé), virgule ou point, Entrée, Retour arrière,
## Échap ; les autres touches restent au poste.
func _unhandled_key_input(event: InputEvent) -> void:
	var touche := event as InputEventKey
	if touche == null or not touche.pressed or touche.echo or not is_visible_in_tree() or not commande_active() \
			or description == null:
		return
	var pris := true
	var caractere := char(touche.unicode) if touche.unicode > 0 else ""
	if touche.keycode >= KEY_KP_0 and touche.keycode <= KEY_KP_9:
		taper(str(touche.keycode - KEY_KP_0))
	elif touche.keycode == KEY_KP_PERIOD:
		taper(SEPARATEUR)
	elif caractere.length() == 1 and (caractere.is_valid_int() or caractere in [",", "."]):
		taper(caractere)
	elif touche.keycode in [KEY_ENTER, KEY_KP_ENTER] and not is_nan(_cap_prepare):
		valider()
	elif touche.keycode == KEY_BACKSPACE and not _saisie.is_empty():
		retirer_caractere()
	elif touche.keycode == KEY_ESCAPE and not is_nan(_cap_prepare):
		effacer_saisie()
	else:
		pris = false
	if pris:
		get_viewport().set_input_as_handled()
		queue_redraw()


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

## Codes des alarmes du pilote présentes (calculées par le serveur) : écart de cap, source du cap absente.
func codes_presents() -> PackedStringArray:
	var codes := PackedStringArray()
	if pilote != null and pilote.alarme:
		codes.append(Protocole.ALARME_PILOTE)
	if pilote != null and pilote.source_absente:
		codes.append(Protocole.ALARME_PILOTE_SOURCE)
	return codes


## Vrai si une alarme du pilote (écart de cap, source absente) est présente.
func alarme_active() -> bool:
	return not codes_presents().is_empty()


## Vrai si l'alarme, présente ou passée, n'a pas été acquittée (ici ou dans une autre fenêtre du navire).
func alarme_a_acquitter() -> bool:
	return alarmes.a_acquitter(GENRES_ALARMES)


## Acquitte l'alarme (bouton ACQUITTER) : dans toutes les fenêtres du navire, par le serveur ; voyant fixe tant qu'elle
## dure ; une alarme passée est oubliée.
func acquitter_alarmes() -> void:
	alarmes.acquitter(GENRES_ALARMES)


## Valeur affichée d'un réglage (degrés ; °/min).
func valeur_affichee(champ: String) -> float:
	if pilote == null:
		return NAN
	match champ:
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
		"limite", "ecart_alarme":
			return deg_to_rad(roundf(affiche))
		"taux_max":
			return deg_to_rad(roundf(affiche)) / 60.0
	return affiche


## Cap de la source en vigueur (degrés ; NAN sans mesure).
func cap_actuel_degres() -> float:
	return rad_to_deg(cap_source())


func _cap_de_depart() -> float:
	return rad_to_deg(pilote.cap) if pilote != null and pilote.en_tenue() else cap_actuel_degres()


func _envoyer(reglages: Dictionary) -> int:
	if not commande_active() or not envoyer.is_valid():
		return -1
	return int(envoyer.call(reglages))


func _annuler_saisie() -> void:
	_saisie = ""
	_cap_prepare = NAN


# --- Dessin ---------------------------------------------------------------------------------------------------

func dessiner() -> void:
	if description == null:
		groupe(Rect2(Vector2.ZERO, reference), "AUTOPILOT")
		texte_centre(reference.x * 0.5, reference.y * 0.5, "OFFLINE", 18, palette.texte_attenue)
		return
	if en_blocs():
		dessiner_blocs([_modes.bind(Rect2(Vector2.ZERO, Vector2(reference.x, hauteur_modes(reference.x)))),
				_cap.bind(BLOCS[0]), _cap_a_suivre.bind(BLOCS[1]), _barre_et_reglages.bind(BLOCS[2])])
		return
	_modes(Rect2(0.0, 0.0, reference.x, 70.0))
	_cap(Rect2(0.0, 78.0, 372.0, 562.0))
	_cap_a_suivre(Rect2(380.0, 78.0, 372.0, 562.0))
	_barre_et_reglages(Rect2(760.0, 78.0, 420.0, 562.0))


func _modes(cadre: Rect2) -> void:
	groupe(cadre, "")
	var courant := mode()
	var commande := commande_active()
	# 0.17.0 : place étroite : groupes repliés en rangées (places_modes) ; à la largeur paysage, positions d'avant.
	var replie := cadre.size.x < LARGEUR_PAYSAGE - 0.5
	var places := places_modes(cadre.size.x)
	var origine_modes := cadre.position + (places[0] if replie else Vector2.ZERO)
	var origine_sources := cadre.position + (places[1] if replie else Vector2(392.0, 0.0))
	var origine_alarme := cadre.position + (places[2] if replie else Vector2(cadre.size.x - 308.0, 0.0))
	if prise_visible:
		var origine_prise := cadre.position + (places[3] if replie else Vector2(656.0, 0.0))
		_touche_lumineuse(Rect2(origine_prise.x + 8.0, origine_prise.y + 8.0, 196.0, 54.0), "TAKE COMMAND", _prendre_safrans,
				not spectatrice, false, 16, actif)
	# Touches de mode lumineuses : celle du mode publié éclairée, l'autre sombre.
	for i in MODES.size():
		var m: Array = MODES[i]
		var rect := Rect2(origine_modes.x + 8.0 + i * 188.0, origine_modes.y + 8.0, 180.0, 54.0)
		_touche_lumineuse(rect, str(m[1]), choisir_mode.bind(str(m[0])), m[0] == courant, false, 16, commande)
	# 0.16.0 : source du cap, GYRO1, GYRO2 ou MAG (celle publiée éclairée).
	var en_vigueur := source()
	for i in SOURCES.size():
		var s: Array = SOURCES[i]
		var rect := Rect2(origine_sources.x + 8.0 + i * 85.0, origine_sources.y + 8.0, 77.0, 54.0)
		_touche_lumineuse(rect, str(s[1]), choisir_source.bind(str(s[0])), s[0] == en_vigueur,
				source_en_attente(str(s[0])), 16, commande)
	var a_acquitter := alarme_a_acquitter()
	voyant(Rect2(origine_alarme.x + 8.0, origine_alarme.y + 12.0, 150.0, 46.0),
			"HDG FAIL" if pilote != null and pilote.source_absente else "OFF HDG",
			alarme_active() or a_acquitter, palette.alerte, a_acquitter)
	_touche(Rect2(origine_alarme.x + 166.0, origine_alarme.y + 8.0, 134.0, 54.0), "ACK", acquitter_alarmes,
			a_acquitter, 13)


## Rose du cap de la source en vigueur : ligne de foi et cap, rien d'autre (0.16.0 : ni route fond, ni repère du cap à
## suivre) ; sans mesure, rose au Nord, sans valeur.
func _cap(cadre: Rect2) -> void:
	groupe(cadre, str(SOURCES[maxi(0, Protocole.SOURCES_CAP.find(source()))][1]))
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
	boite(Rect2(centre.x - 80.0, centre.y - 28.0, 160.0, 52.0), palette.case, palette.bordure, 1.0, 4.0)
	texte_centre(centre.x, centre.y + 12.0, texte_dixieme(cap) + "°", 32, palette.texte_fort, true)
	_giration(Rect2(cadre.position.x + 12.0, cadre.position.y + 440.0, cadre.size.x - 24.0, 108.0))


func _giration(rect: Rect2) -> void:
	texte(rect.position + Vector2(0.0, 12.0), "ROT", 12, palette.texte_attenue)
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
	var r := giration_source()
	if not is_nan(r):
		var taux := Unites.degres_par_minute(r)
		var x := milieu + barre.size.x * 0.5 * clampf(taux / echelle, -1.0, 1.0)
		draw_rect(Rect2(x - 3.0, barre.position.y - 4.0, 6.0, barre.size.y + 8.0), palette.avertissement)
	texte_centre(rect.get_center().x, rect.end.y - 6.0, texte_giration(r), 18, palette.texte_fort, true)


func _cap_a_suivre(cadre: Rect2) -> void:
	groupe(cadre, "SET HDG")
	var prepare := not is_nan(_cap_prepare)
	var affiche := "---.-"
	if prepare:
		affiche = texte_dixieme(_cap_prepare) if _saisie.is_empty() else _saisie
	elif pilote != null:
		affiche = texte_dixieme(rad_to_deg(pilote.cap))
	var ecran := Rect2(cadre.position.x + 12.0, cadre.position.y + 32.0, 252.0, 70.0)
	# Consigne (OpenBridge) : afficheur enfoncé ; en cours de préparation, cadre et chiffres de la consigne.
	boite(ecran, Cmd.PISTE if not prepare else Cmd.CHOISI, Cmd.CONSIGNE if prepare else Cmd.PISTE_BORD,
			2.0 if prepare else 1.0, 4.0)
	texte_centre(ecran.get_center().x, ecran.end.y - 16.0, affiche + "°", 44,
			Cmd.CONSIGNE if prepare else palette.texte_fort, true)
	var commande := commande_active()
	_touche(Rect2(ecran.end.x + 8.0, ecran.position.y, 88.0, 70.0), "ENTER", valider, commande and prepare, 15,
			"choisi")
	# ±0,1, ±1 et ±10.
	for i in PAS_CAP.size():
		_touche(Rect2(cadre.position.x + 12.0 + i * 58.0, cadre.position.y + 112.0, 54.0, 48.0), str(PAS_CAP[i][1]),
				cap_de.bind(float(PAS_CAP[i][0])), commande, 15)
	# Pavé : chiffres, effacement et virgule.
	var touches := ["7", "8", "9", "4", "5", "6", "1", "2", "3", "C", "0", SEPARATEUR]
	for i in touches.size():
		var t := str(touches[i])
		var rect := Rect2(cadre.position.x + 60.0 + (i % 3) * 86.0, cadre.position.y + 172.0 + floori(i / 3.0) * 54.0,
				80.0, 48.0)
		if t == "C":
			_touche(rect, "CLR", effacer_saisie, commande, 13)
		else:
			_touche(rect, t, taper.bind(t), commande, 20)


func _barre_et_reglages(cadre: Rect2) -> void:
	groupe(cadre, "RUDDER")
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
	texte_centre(ecran.position.x + 57.0, ecran.position.y - 3.0, "PORT", 10, palette.babord)
	texte_centre(ecran.position.x + 173.0, ecran.position.y - 3.0, "STBD", 10, palette.tribord)
	# Barre réelle (moyenne des safrans).
	var reelle := NAN
	if etat != null and not etat.barres.is_empty():
		reelle = 0.0
		for b in etat.barres:
			reelle += b
		reelle /= etat.barres.size()
	if not is_nan(reelle) and description != null and description.barre_max > 0.0:
		var piste := Rect2(ecran.end.x + 14.0, ecran.position.y + 18.0, 150.0, 16.0)
		boite(piste, palette.cadran, palette.cadran_bord, 1.0, 3.0)
		var x := piste.get_center().x + piste.size.x * 0.5 * clampf(reelle / description.barre_max, -1.0, 1.0)
		draw_rect(Rect2(minf(x, piste.get_center().x), piste.position.y + 3.0, absf(x - piste.get_center().x),
				piste.size.y - 6.0), palette.tribord if reelle > 0.0 else palette.babord)
		texte_centre(piste.get_center().x, piste.position.y - 6.0, "ACTUAL", 10, palette.texte_attenue)
		texte_centre(piste.get_center().x, piste.end.y + 18.0, Unites.texte_barre(reelle), 14, palette.texte_fort, true)
	# Réglages de gouverne.
	var y := cadre.position.y + 124.0
	draw_line(Vector2(cadre.position.x + 8.0, y - 8.0), Vector2(cadre.end.x - 8.0, y - 8.0), palette.bordure, 1.0)
	texte(Vector2(cadre.position.x + 12.0, y + 8.0), "SETTINGS", 12, palette.texte_attenue)
	y += 22.0
	var reglable := commande_active() and pilote != null
	for reglage: Array in REGLAGES:
		var champ := str(reglage[0])
		texte(Vector2(cadre.position.x + 14.0, y + 30.0), str(reglage[1]), 14, palette.texte)
		_touche(Rect2(cadre.position.x + 214.0, y + 4.0, 44.0, 44.0), "−", regler.bind(champ, -1), reglable, 18)
		var valeur := valeur_affichee(champ)
		var chaine := "—" if is_nan(valeur) else Unites.nombre(valeur, 0) + " " + str(reglage[3])
		texte_centre(cadre.position.x + 312.0, y + 32.0, chaine.strip_edges(), 15, palette.texte_fort, true)
		_touche(Rect2(cadre.position.x + 366.0, y + 4.0, 44.0, 44.0), "+", regler.bind(champ, 1), reglable, 18)
		y += 62.0


## 0.17.0 : bouton ordinaire d'OpenBridge (commandes_openbridge.gd) ; `actif` faux : terne et sans effet ; `etat`
## "choisi" : bouton de validation (ENTRÉE).
func _touche(rect: Rect2, libelle: String, action: Callable, actif := true, taille := 15, etat := "") -> void:
	Cmd.bouton(self, police(), rect, "", taille, actif, etat)
	_libelle(rect, libelle, taille, Cmd.encre_bouton(actif, etat))
	if actif:
		cible(rect, action)


## 0.17.0 : bouton lumineux de commande (mode, source) : éclairé selon l'état publié, bord qui clignote tant que
## l'ordre n'est pas publié ; `actif` faux : sans effet.
func _touche_lumineuse(rect: Rect2, libelle: String, action: Callable, allume: bool, attente: bool, taille: int,
		actif: bool) -> void:
	Cmd.bouton_lumineux(self, police(), rect, "", taille, allume, palette.accent, attente, clignotement_rapide(), actif)
	_libelle(rect, libelle, taille, Cmd.encre_lumineux(allume, actif))
	if actif:
		cible(rect, action)


## Libellé centré d'une touche, écrit par texte() du panneau (taille réduite s'il ne tient pas).
func _libelle(rect: Rect2, libelle: String, taille: int, couleur: Color) -> void:
	var t := taille
	while t > 8 and largeur(libelle, t) > rect.size.x - 10.0:
		t -= 1
	texte_centre(rect.get_center().x, rect.get_center().y + t * 0.36, libelle, t, couleur)
