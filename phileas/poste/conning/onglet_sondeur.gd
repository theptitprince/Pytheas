# ETDEL © 2026 — onglet Sondeur du conning : profondeur à l'avant et à l'arrière, comme un sondeur réel
#
# 0.15.1 (demande d'ETDEL : « on joue le vrai », sondeur plus simple) : l'onglet ne donne que ce que donne un sondeur de
# passerelle à deux transducteurs.
# - Profondeur à l'avant (AV) et à l'arrière (AR), au décimètre : `sondes` publiées par le serveur
#   (PROTOCOLE_RESEAU.md, etat.navires[].sondes : distance de chaque transducteur au fond, transducteurs au quart avant
#   et au quart arrière de Lpp, au ras de la quille), sous la QUILLE ou sous la SURFACE au choix (deux boutons
#   lumineux) ; sous la surface, le sondeur ajoute à chaque mesure le tirant d'eau mesuré par les capteurs de tirant
#   d'eau du navire (correction d'ETDEL : « les tirants d'eau sont connus par le bateau lui-même (il y a des sondes qui
#   les mesurent) » ; navires[].tirants, avant et arrière, affichés TE AV et TE AR, en lecture seule). Un transducteur ne
#   mesure pas de distance négative : une mesure négative (fond plus haut que la quille, navire échoué) s'affiche 0,0.
# - Un seul seuil d'alarme (SEUIL, sur la valeur affichée, la plus petite des deux), en service ou non (bouton
#   lumineux ALARME) ; sous le seuil, la valeur passe au rouge ; interface commune des onglets (alarme_active,
#   alarme_a_acquitter, acquitter_alarmes : le cadre fait clignoter le titre de l'onglet et sonner le buzzer jusqu'à
#   l'acquittement) et bouton ACQUITTER (rouge clignotant tant que l'alarme n'est pas acquittée, fixe tant qu'elle dure
#   acquittée, sombre sinon). Une alarme acquittée qui cesse puis revient est une nouvelle alarme. 0.15.2 (ETDEL) :
#   acquittement tenu par le serveur pour toutes les fenêtres du navire (alarmes_partagees.gd, code « sondeur:seuil »).
# - ALIMENTATION : appareil sous tension (bouton éclairé) ou hors tension : écran noir, rien d'autre que ce bouton,
#   pas d'alarme.
# 0.16.0 (J9a, « on joue le vrai ») : profondeurs et tirants lus dans les mesures du sondeur (etat.mesures["sondeur"] :
# avant, arriere, tirant_avant, tirant_arriere ; NAN : pas d'écho) quand elles arrivent, sinon dans etat.sondes ;
# sondeur retiré du navire (etat.instruments) : écran noir ; ALIMENTATION = interrupteur de l'afficheur publié par le
# serveur (envoyer_afficheur, posé par le conning ; etat.afficheurs) : éteint, écran noir et pas d'alarme ; l'ordre
# pas encore publié fait clignoter le bord du bouton.
# Retirés (0.14.0) : historique du fond, seconde alarme, squat, tirant d'eau vrai, sonde au milieu. Écran sobre, sans
# texte d'aide : titres d'un ou deux mots, boutons lumineux sans mot d'état.
# Réglages (marche, référence, seuil, alarme) gardés par navire de la bibliothèque dans les réglages locaux de Phileas
# (fichier_reglages, jamais écrit avec --sans-reglages ou --capture). Défauts : en marche, sous la quille, seuil de
# 10 % du tirant d'eau, au moins 1 m (ESTIME, conning.gd, comme en J5 ; ou --seuil-hsq), alarme en service.
# Essais (captures) : --sondeur-essai=quille|surface|eteint règle l'appareil au départ, sans l'enregistrer.
# 0.17.0 (J9b, Android ; mode tactile, panneau_dessine.gd) : place plus étroite que LARGEUR_BASCULE (téléphone en
# portrait) : l'écran des profondeurs, réduit à la largeur, puis les commandes de l'appareil dessous.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const ConningTexte := preload("res://poste/conning.gd")
const AlarmesPartagees := preload("res://poste/conning/alarmes_partagees.gd")
## 0.15.2 : genre du code d'alarme du sondeur (Protocole.ALARME_SONDEUR).
const GENRES_ALARMES: Array[String] = ["sondeur"]

const QUILLE := "quille"
const SURFACE := "surface"
const PAS_SEUIL := 0.5                # m, réglage du seuil
const SEUIL_MAX := 100.0              # m
const OPTION_ESSAI := "--sondeur-essai="

## Fichier des réglages (les essais en prennent un autre).
static var fichier_reglages := "user://sondeur.cfg"

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
var heure := 0.0
## Défaut du seuil donné par --seuil-hsq (NAN : défaut du tirant d'eau).
var seuil_option := NAN
## Afficheur allumé (en_marche) ; l'affecter règle l'interrupteur local.
var marche: bool:
	get:
		return en_marche()
	set(valeur):
		_marche_locale = valeur
## 0.16.0 : interrupteur de l'afficheur, posé par le conning (poste) : envoyer_afficheur.call("sondeur", marche) ;
## l'afficheur ne s'éteint qu'à l'état publié (etat.afficheurs) ; éteindre l'afficheur ne coupe pas le capteur.
var envoyer_afficheur := Callable()
var _marche_locale := true
var _marche_demandee := -1                  # 0 ou 1 : ordre envoyé pas encore publié (bord qui clignote)
var _marche_demandee_ms := 0
const ATTENTE_AFFICHEUR_MS := 5000
var reference_mesure := QUILLE
var seuil := NAN
var alarme := true
var _modele := ""
## 0.15.2 : suivi des alarmes et de leur acquittement, partagé avec les autres onglets (posé par le conning).
var alarmes := AlarmesPartagees.new()


## 0.17.0 : écran et commandes du dessin paysage (px de référence), rangés en blocs sous LARGEUR_BASCULE px.
const BLOC_ECRAN := Rect2(0.0, 0.0, 668.0, 540.0)
const BLOC_COMMANDES := Rect2(700.0, 0.0, 244.0, 404.0)
const LARGEUR_BASCULE := 700.0
const LARGEUR_MIN_TACTILE := 300.0


func calculer_reference() -> void:
	if disposer_en_blocs([BLOC_ECRAN, BLOC_COMMANDES], LARGEUR_BASCULE, LARGEUR_MIN_TACTILE):
		return
	reference = Vector2(960.0, 540.0)


## Navire suivi : réglages de son modèle relus, alarme oubliée.
func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	if description != null and (nouvelle == null or nouvelle.nom != description.nom):
		alarmes.oublier_genres(GENRES_ALARMES)    # 0.15.2 : autre navire (le même navire, redonné : rien)
	description = nouvelle
	_modele = nouvelle.modele if nouvelle != null else ""
	charger_reglages()


## État publié du navire suivi et heure de simulation.
func afficher_etat(etat_navire: Protocole.EtatNavire, heure_simulation: float) -> void:
	etat = etat_navire
	heure = heure_simulation
	_relever_alarme()


# --- Mesures -----------------------------------------------------------------------------------------------------

## Mesure du transducteur (0 : avant, 1 : arrière), m sous la quille ; NAN sans mesure (appareil arrêté, pas de fond
## publié). Une distance négative (fond plus haut que la quille) se lit 0.
func mesure(transducteur: int) -> float:
	if not en_marche() or not en_service() or etat == null:
		return NAN
	var valeur := NAN
	var mesures_sondeur := _mesures_sondeur()
	if not mesures_sondeur.is_empty():
		valeur = _nombre_mesure(mesures_sondeur.get("avant" if transducteur == 0 else "arriere"))
	elif transducteur < etat.sondes.size():
		valeur = etat.sondes[transducteur]
	return NAN if is_nan(valeur) or is_inf(valeur) else maxf(valeur, 0.0)


## Tirant d'eau mesuré à l'avant (0) ou à l'arrière (1), m : celui du sondeur (mesures) s'il le donne, sinon celui des
## capteurs de tirant d'eau (navires[].tirants) ; NAN sans navire.
func tirant_eau(transducteur: int) -> float:
	var mesure_tirant := _nombre_mesure(_mesures_sondeur().get("tirant_avant" if transducteur == 0 else "tirant_arriere"))
	if not is_nan(mesure_tirant):
		return mesure_tirant
	return description.tirant_eau_mesure(transducteur) if description != null else NAN


## 0.16.0 : mesures du sondeur reçues (etat.mesures["sondeur"], § 2 des interfaces) ; vide : rien reçu.
func _mesures_sondeur() -> Dictionary:
	if etat == null:
		return {}
	var lues: Variant = etat.mesures.get(Protocole.INSTRUMENT_SONDEUR)
	return lues if lues is Dictionary else {}


static func _nombre_mesure(valeur: Variant) -> float:
	return float(valeur) if valeur is float or valeur is int else NAN


## 0.16.0 : sondeur en service sur le navire (l'instructeur peut le retirer) : sinon écran noir.
func en_service() -> bool:
	return etat == null or etat.instruments.has(Protocole.INSTRUMENT_SONDEUR)


## Afficheur allumé : état publié (etat.afficheurs, absent : allumé) quand le poste a donné envoyer_afficheur, sinon
## l'interrupteur local (essais, poste sans afficheurs).
func en_marche() -> bool:
	if envoyer_afficheur.is_valid() and etat != null:
		return bool(etat.afficheurs.get(Protocole.INSTRUMENT_SONDEUR, true))
	return _marche_locale


## Valeur affichée du transducteur : sous la quille, ou sous la surface avec le tirant d'eau mesuré.
func valeur_affichee(transducteur: int) -> float:
	var valeur := mesure(transducteur)
	if is_nan(valeur) or reference_mesure == QUILLE:
		return valeur
	var tirant := tirant_eau(transducteur)
	return valeur + (0.0 if is_nan(tirant) else tirant)


## Plus petite valeur affichée (celle que surveille l'alarme) ; NAN sans mesure.
func valeur_surveillee() -> float:
	var avant := valeur_affichee(0)
	var arriere := valeur_affichee(1)
	if is_nan(avant):
		return arriere
	return avant if is_nan(arriere) else minf(avant, arriere)


# --- Alarme (interface commune des onglets, 0.15.1) ---------------------------------------------------------------

## Vrai si l'alarme est présente : appareil en marche, alarme en service, valeur affichée sous le seuil.
func alarme_active() -> bool:
	var valeur := valeur_surveillee()
	return en_marche() and en_service() and alarme and not is_nan(valeur) and not is_nan(seuil) and valeur < seuil


## Vrai si l'alarme, présente ou passée, n'a pas été acquittée (ici ou dans une autre fenêtre du navire).
func alarme_a_acquitter() -> bool:
	return alarmes.a_acquitter(GENRES_ALARMES)


## Acquitte l'alarme (bouton ACQUITTER) : dans toutes les fenêtres du navire, par le serveur ; elle reste acquittée
## tant qu'elle dure ; une alarme passée est oubliée.
func acquitter_alarmes() -> void:
	alarmes.acquitter(GENRES_ALARMES)


func _relever_alarme() -> void:
	if not en_marche() or not en_service():
		alarmes.oublier_genres(GENRES_ALARMES)     # appareil hors tension ou hors service : plus d'alarme
		return
	alarmes.relever(GENRES_ALARMES, PackedStringArray([Protocole.ALARME_SONDEUR]) if alarme_active()
			else PackedStringArray())


# --- Réglages ----------------------------------------------------------------------------------------------------

func _tirant_eau() -> float:
	return description.d if description != null else NAN


func charger_reglages() -> void:
	var tirant := _tirant_eau()
	marche = true
	reference_mesure = QUILLE
	seuil = seuil_option if not is_nan(seuil_option) else ConningTexte.seuil_hsq_defaut(tirant)
	alarme = true
	var fichier := ConfigFile.new()
	if not _modele.is_empty() and fichier.load(fichier_reglages) == OK:
		marche = _booleen(fichier.get_value(_modele, "marche", marche), marche)
		var lue := str(fichier.get_value(_modele, "reference", reference_mesure))
		reference_mesure = lue if lue in [QUILLE, SURFACE] else QUILLE
		seuil = _nombre(fichier.get_value(_modele, "seuil", seuil), seuil)
		alarme = _booleen(fichier.get_value(_modele, "alarme", alarme), alarme)
	_appliquer_essai()
	_relever_alarme()


## --sondeur-essai=quille|surface|eteint (captures) : réglages du départ, jamais enregistrés.
func _appliquer_essai() -> void:
	for argument in OS.get_cmdline_user_args():
		if not argument.begins_with(OPTION_ESSAI):
			continue
		var parties := argument.substr(OPTION_ESSAI.length()).split(":")
		match parties[0]:
			"eteint":
				marche = false
			QUILLE, SURFACE:
				marche = true
				reference_mesure = parties[0]


func _enregistrer() -> void:
	_relever_alarme()
	if not ReglagesLocaux.ecriture_permise() or _modele.is_empty():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	fichier.set_value(_modele, "marche", marche)
	fichier.set_value(_modele, "reference", reference_mesure)
	fichier.set_value(_modele, "seuil", seuil)
	fichier.set_value(_modele, "alarme", alarme)
	fichier.save(fichier_reglages)


static func _nombre(valeur: Variant, defaut: float) -> float:
	if typeof(valeur) == TYPE_FLOAT or typeof(valeur) == TYPE_INT:
		return float(valeur) if is_finite(float(valeur)) else defaut
	return defaut


static func _booleen(valeur: Variant, defaut: bool) -> bool:
	return valeur if typeof(valeur) == TYPE_BOOL else defaut


## Interrupteur ALIMENTATION : par le poste (afficheur publié, toutes les fenêtres du navire), sinon local.
func basculer_marche() -> void:
	if envoyer_afficheur.is_valid() and etat != null:
		var voulu := not en_marche()
		envoyer_afficheur.call(Protocole.INSTRUMENT_SONDEUR, voulu)
		_marche_demandee = 1 if voulu else 0
		_marche_demandee_ms = Time.get_ticks_msec()
		return
	_marche_locale = not _marche_locale
	_enregistrer()


## Vrai si un ordre de l'interrupteur n'est pas encore publié.
func marche_en_attente() -> bool:
	if _marche_demandee < 0 or Time.get_ticks_msec() - _marche_demandee_ms >= ATTENTE_AFFICHEUR_MS:
		return false
	return (_marche_demandee == 1) != en_marche()


func choisir_reference(choix: String) -> void:
	if choix in [QUILLE, SURFACE]:
		reference_mesure = choix
		_enregistrer()


func regler_seuil(valeur: float) -> void:
	seuil = clampf(snappedf(valeur, 0.1), 0.0, SEUIL_MAX)
	_enregistrer()


func basculer_alarme() -> void:
	alarme = not alarme
	_enregistrer()


# --- Dessin ------------------------------------------------------------------------------------------------------

func dessiner() -> void:
	var allume := en_marche()
	if not allume or not en_service():
		# Hors tension, ou sondeur retiré du navire : écran noir, rien que l'interrupteur.
		boite(Rect2(Vector2.ZERO, reference), Color.BLACK, Color.BLACK, 0.0, 8.0)
		if en_blocs():
			dessiner_blocs([_rien, _interrupteur.bind(allume)])
		else:
			_interrupteur(allume)
		return
	if en_blocs():
		dessiner_blocs([_ecran, _commandes])     # 0.17.0 : place étroite
		return
	_ecran()
	_commandes()


func _rien() -> void:
	pass


func _interrupteur(allume: bool) -> void:
	bouton_lumineux(Rect2(700.0, 16.0, 244.0, 52.0), "ALIMENTATION", basculer_marche, allume, palette.succes,
			marche_en_attente(), 16)


## Écran : les deux profondeurs (BLOC_ECRAN).
func _ecran() -> void:
	var ecran := BLOC_ECRAN
	boite(ecran, palette.cadran, palette.cadran_bord, 1.0, 8.0)
	texte_centre(ecran.get_center().x, 34.0, "QUILLE" if reference_mesure == QUILLE else "SURFACE", 16,
			palette.texte_attenue)
	_profondeur(Rect2(16.0, 52.0, 636.0, 228.0), "AV", 0)
	_profondeur(Rect2(16.0, 296.0, 636.0, 228.0), "AR", 1)


## Commandes de l'appareil (BLOC_COMMANDES).
func _commandes() -> void:
	var x := 700.0
	var largeur := 244.0
	bouton_lumineux(Rect2(x, 16.0, largeur, 52.0), "ALIMENTATION", basculer_marche, true, palette.succes,
			marche_en_attente(), 16)
	var demi := (largeur - 8.0) * 0.5
	bouton_lumineux(Rect2(x, 84.0, demi, 52.0), "QUILLE", choisir_reference.bind(QUILLE),
			reference_mesure == QUILLE, palette.accent, false, 15)
	bouton_lumineux(Rect2(x + demi + 8.0, 84.0, demi, 52.0), "SURFACE", choisir_reference.bind(SURFACE),
			reference_mesure == SURFACE, palette.accent, false, 15)
	_valeur(Rect2(x, 152.0, demi, 84.0), "TE AV", tirant_eau(0))
	_valeur(Rect2(x + demi + 8.0, 152.0, demi, 84.0), "TE AR", tirant_eau(1))
	_reglage(Rect2(x, 252.0, largeur, 84.0), "SEUIL", seuil, PAS_SEUIL, regler_seuil)
	var bas := 352.0
	bouton_lumineux(Rect2(x, bas, demi, 52.0), "ALARME", basculer_alarme, alarme, palette.avertissement, false, 14)
	var etat_bouton := "inactif"
	if alarme_a_acquitter():
		etat_bouton = "alerte" if allumage_clignotant() else ""
	elif alarme_active():
		etat_bouton = "alerte"
	bouton(Rect2(x + demi + 8.0, bas, demi, 52.0), "ACQUITTER", acquitter_alarmes, etat_bouton, 14)


## Une profondeur : titre (AV, AR), grande valeur au décimètre, rouge sous le seuil d'une alarme en service.
func _profondeur(cadre: Rect2, titre: String, transducteur: int) -> void:
	boite(cadre, Color(palette.fond, 0.6), palette.cadran_bord, 1.0, 6.0)
	texte(cadre.position + Vector2(16.0, 36.0), titre, 26, palette.texte_attenue)
	var valeur := valeur_affichee(transducteur)
	var sous_seuil := alarme and not is_nan(valeur) and not is_nan(seuil) and valeur < seuil
	var couleur := palette.alerte if sous_seuil else palette.texte_fort
	texte_droite(cadre.end.x - 70.0, cadre.end.y - 46.0, Unites.nombre(valeur, 1), 132, couleur, true)
	texte(Vector2(cadre.end.x - 56.0, cadre.end.y - 50.0), "m", 30, palette.texte_attenue)


## Valeur mesurée, en lecture seule : titre et valeur (m, au décimètre).
func _valeur(cadre: Rect2, titre: String, valeur: float) -> void:
	champ_instrument(cadre, titre, Unites.nombre(valeur, 1), "m")      # 0.16.0 : champ d'instrument (OpenBridge)


## Réglage d'une valeur : titre, − et + de part et d'autre de la valeur (m, au décimètre).
func _reglage(cadre: Rect2, titre: String, valeur: float, pas: float, regler: Callable) -> void:
	boite(cadre, palette.case, palette.bordure, 1.0, 6.0)
	texte(cadre.position + Vector2(10.0, 20.0), titre, 13, palette.texte_attenue)
	var y := cadre.position.y + 28.0
	bouton(Rect2(cadre.position.x + 8.0, y, 48.0, 48.0), "−", func() -> void: regler.call(valeur - pas), "", 26)
	texte_centre(cadre.get_center().x, y + 34.0, _metres(valeur), 24, palette.texte_fort, true)
	bouton(Rect2(cadre.end.x - 56.0, y, 48.0, 48.0), "+", func() -> void: regler.call(valeur + pas), "", 26)


static func _metres(valeur: float) -> String:
	return Unites.nombre(valeur, 1) + " m"
