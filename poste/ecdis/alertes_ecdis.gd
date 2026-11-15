# ETDEL © 2026 — Phileas ECDIS : alertes (Alarm, Warning, Caution), indicateur, fenêtre Alerts, buzzer, sourdine
#
# À la manière du VisionMaster FT ECDIS-E (notice 65934012 rév. B, ch. 7, « UG c-p ») :
# - priorités (UG 7-1) : Alarm et Warning vus et entendus, à acquitter ; Caution vue seulement, jaune fixe, sans
#   acquittement (UG 7-3) ;
# - Alert Status Indicator (UG 7-3, 7-4), à droite de l'Upper Toolbar : l'alerte non acquittée la plus prioritaire (la
#   plus récente à priorité égale), fond clignotant rouge (Alarm) ou orangé (Warning) ; toutes acquittées mais encore
#   présentes : « Alarms Present » ou « Warnings Present » fixe ; sinon une Caution en jaune ; sinon « No Alerts ». Clic :
#   acquitte l'alerte montrée ; clic droit : fenêtre Alerts ;
# - fenêtre Alerts (UG 7-5, 7-6) : la plus récente en haut, fond clignotant rouge (Alarm non acquittée), jaune
#   (Warning, Caution), gris (passée non acquittée) ; acquittée encore présente : lettres rouges ou jaunes ; passée et
#   acquittée : retirée. Clic : acquitte ; clic droit : détails (description, date et heure). Sort by Group, Hide
#   Acknowledged ; clic sur un groupe : tout le groupe acquitté ;
# - buzzer (UG 7-7) : trois bips toutes les 8,5 s (Alarm non acquittée), deux toutes les 60 s (Warning non acquittée) ;
#   sourdine au bouton à droite de l'indicateur (barré d'un trait blanc), durée 1 à 999 min (5 par défaut) ou
#   illimitée, Long Mute Length au-delà de 5 min (UG 7-9). Son : sons.gd du poste (générateur, aucun fichier), bips de
#   FREQUENCE_BIP, durée et silence BIP_SON et BIP_SILENCE de sons.gd (ESTIME, la notice ne les donne pas).
# Acquittement tenu par le serveur pour tout le navire (docs/20_instruments.md § 6.10) : codes « ecdis:<nom> », un par
# sorte d'alerte, acquittés par les fenêtres ECDIS du navire (protocole, FENETRES_ALARMES) ; suivi des occurrences :
# poste/conning/alarmes_partagees.gd, acquittement d'une seule alerte ici (`Suivi`). Une sorte d'alerte qui trouve un
# objet nouveau (danger, cible) déjà acquittée est close puis rouverte : nouvelle occurrence, à acquitter de nouveau.
# Les Cautions ne partent pas au serveur (rien à acquitter).
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Sons := preload("res://poste/conning/sons.gd")
const ChampBoule := preload("res://poste/ecdis/champ_boule_ecdis.gd")

const GENRE := "ecdis"
const ALARM := 0
const WARNING := 1
const CAUTION := 2
const NOMS_PRIORITES := ["Alarm", "Warning", "Caution"]
## Cadence du buzzer (UG 7-7) : [bips, période s] par priorité.
const CADENCES := [[3, 8.5], [2, 60.0]]
## Sourdine (UG 7-9) : 1 à 999 min, 5 par défaut.
const SOURDINE_DEFAUT := 5.0
const SOURDINE_MAX := 999.0
## Early Course Change : Warning porté à Alarm 30 s après sans acquittement (UG 8-34).
const ESCALADE := 30.0
## Fenêtre qui arrive (s) : alertes trouvées pendant ce temps tenues pour antérieures (ESTIME : un message AIS de classe A
## toutes les 10 s jusqu'à 14 nœuds, ITU-R M.1371-5 ; première position et première recherche en 1 à 2 s).
const ARRIVEE := 15.0
const PERIODE_CLIGNOTEMENT := 0.5
## Alertes (libellés et priorités de la liste UG 7-10 à 7-24 ; « Alarm or Warning depending on configuration » : choix
## noté ; Crossing Safety Contour : liste de la notice 65900012, note de lecture, priorité ESTIME). Descriptions écrites
## ici, courtes, sans reprise du texte de la notice. [libellé, priorité, groupe, description]
const CATALOGUE := {
	"position_unusable": ["Position Unusable", ALARM, "Sensors", "Position data from the selected sensor is unusable."],
	"true_heading_unusable": ["True Heading Unusable", ALARM, "Sensors", "True heading data is unusable."],
	"speed_over_ground_unusable": ["Speed Over Ground Unusable", ALARM, "Sensors", "SOG data is unusable."],
	"course_over_ground_unusable": ["Course Over Ground Unusable", ALARM, "Sensors", "COG data is unusable."],
	"crossing_safety_contour": ["Crossing Safety Contour", ALARM, "Charts", "Own ship is crossing the safety contour."],
	"chart_dangers": ["Chart Dangers", ALARM, "Charts", "Dangers in own ship's safety region."],
	"chart_cautions": ["Chart Cautions", ALARM, "Charts", "Cautions in own ship's safety region."],
	"minimal_safety_region": ["Minimal Safety Region", CAUTION, "Charts", "Look-ahead too short for safety checking."],
	"cpa_tcpa_limit": ["CPA/TCPA Limit", ALARM, "Targets", "Target inside CPA and TCPA limits."],
	"lost_target": ["Lost Target", WARNING, "Targets", "Activated target is lost."],
	"off_track": ["Off Track", ALARM, "Routes", "Cross track distance outside the XTD limits."],
	"early_course_change": ["Early Course Change", WARNING, "Routes", "Wheelover ahead."],
	"approaching_route_end": ["Approaching Route End", WARNING, "Routes", "End of the monitored route ahead."],
	"course_difference": ["Course Difference", WARNING, "Routes", "Heading differs from the leg bearing."],
	"route_monitoring_stopped": ["Route Monitoring Stopped", ALARM, "Routes", "Own ship no longer meets the route criteria."],
	"critical_point_approach": ["Critical Point Approach", WARNING, "Routes", "Critical point within trigger."],
	"wheelover_notifications_off": ["Wheelover Notifications Off", WARNING, "Routes", "No course change alerts."],
	"long_mute_length": ["Long Mute Length", WARNING, "System", "Mute length above default or unlimited."],
	# Étape 5 (UG 7-11, 7-17, 7-20, 7-21) : écart des capteurs, estime, homme à la mer.
	"position_uncorroborated": ["Position Uncorroborated", WARNING, "Sensors", "Position sensors disagree."],
	"heading_uncorroborated": ["Heading Uncorroborated", WARNING, "Sensors", "Heading sensors disagree."],
	"ais_degraded": ["AIS Degraded", WARNING, "Targets", "AIS degraded: own position dead reckoned."],
	"no_set_and_drift_for_mob": ["No Set and Drift for MOB", WARNING, "Sensors",
			"MOB position not adjusted for set and drift."],
}
const ORDRE_GROUPES := ["System", "Sensors", "Charts", "Targets", "Routes"]


## Suivi partagé des alarmes, acquittement d'une seule alerte (les autres de la fenêtre restent à acquitter).
class Suivi extends "res://poste/conning/alarmes_partagees.gd":
	func acquitter_codes(codes: PackedStringArray) -> PackedStringArray:
		var faits := PackedStringArray()
		for code in codes:
			if not _debuts.has(code) or acquittee(code):
				continue
			_acquittements[code] = maxi(maxi(int(_acquittements.get(code, -1)), pas_courant), int(_debuts[code]))
			_locales[code] = true
			faits.append(code)
			if envoyer.is_valid():
				envoyer.call(code)
		_nettoyer()
		return faits

	func debut_inconnu(code: String) -> void:
		if _debuts.has(code):
			_debuts[code] = -1
			_nettoyer()

	func suivie(code: String) -> bool:
		return _debuts.has(code)

	func presente(code: String) -> bool:
		return _presentes.has(code)


## Écran ECDIS (non typé : pas de préchargement circulaire).
var e
var suivi := Suivi.new()
## Réglages (gardés) : sourdine.
var duree_sourdine := SOURDINE_DEFAUT          # min
var sourdine_illimitee := false
var trier_groupes := false
var cacher_acquittees := false

var _entrees := {}                             # nom → {active, details, priorite, debut_ms, date}
var _presentes_avant := {}
var _arrivee_ms := -1                          # premier relevé de la fenêtre (horloge du PC) ; −1 : à venir
var _sourdine_ms := 0                          # fin de la sourdine (horloge du PC, ms) ; 0 : pas de sourdine
var _sourdine_toujours := false
var _sons: Node
var _prochain_bip := 0.0
var _priorite_sonnee := -1
var _f: PanelContainer
var _arbre: Tree
var _details: Label
var _detail := ""
var _phase := false
var _maj_ms := 0
var _f_sourdine: PanelContainer
var _corps_sourdine: VBoxContainer
var _cases := {}
var bips_joues := 0                            # essais : motifs joués
var essai_details := false                     # --ecdis-essai alerte_details : détails de la plus récente montrés


func construire() -> void:
	_sons = Sons.new()
	_sons.name = "BuzzerEcdis"
	_sons.actif = true
	e.add_child(_sons)
	var f: Array = e._creer_fenetre("Alerts", Vector2.ZERO)
	_f = f[0]
	var corps: VBoxContainer = f[2]
	_arbre = Tree.new()
	_arbre.hide_root = true
	_arbre.custom_minimum_size = Vector2(250.0, 150.0)
	_arbre.allow_rmb_select = true
	_arbre.focus_mode = Control.FOCUS_NONE
	_arbre.item_mouse_selected.connect(_cliquer_ligne)
	corps.add_child(_arbre)
	var titre := Label.new()
	titre.text = "Description:"
	corps.add_child(titre)
	_details = e._zone_texte(Vector2(250.0, 90.0))
	corps.add_child(_details)
	var ligne := HBoxContainer.new()
	corps.add_child(ligne)
	for c: Array in [["Sort by Group", "trier_groupes"], ["Hide Acknowledged", "cacher_acquittees"]]:
		var case := CheckBox.new()
		case.text = c[0]
		case.focus_mode = Control.FOCUS_NONE
		case.button_pressed = get(c[1])
		var cle: String = c[1]
		case.toggled.connect(func(oui: bool) -> void:
			set(cle, oui)
			maj_fenetre(true)
			e._enregistrer())
		ligne.add_child(case)
		_cases[cle] = case
	f = e._creer_fenetre("Mute Settings", Vector2.ZERO)
	_f_sourdine = f[0]
	_corps_sourdine = f[2]


# --- Relevé ----------------------------------------------------------------------------------------------------------

## Alertes présentes de la fenêtre (nom → {details: texte, priorite: entier (facultatif), nouveau: vrai si un objet
## nouveau rouvre l'alerte}), à chaque état reçu, après `suivi.regler_pas`.
func relever(actives: Dictionary) -> void:
	var codes := PackedStringArray()
	var maintenant := Time.get_ticks_msec()
	if _arrivee_ms < 0:
		_arrivee_ms = maintenant
	var arrivee := maintenant - _arrivee_ms < int(ARRIVEE * 1000.0)
	for nom: String in actives:
		var d: Dictionary = actives[nom]
		var code := GENRE + ":" + nom
		var entree: Dictionary = _entrees.get(nom, {})
		var neuve := entree.is_empty() or not bool(entree.get("active", false)) \
				or (bool(d.get("nouveau", false)) and suivi.suivie(code) and suivi.acquittee(code))
		if neuve:
			entree = {"debut_ms": maintenant, "date": e._date_heure(e._instrument("heure"))}
		entree["active"] = true
		entree["details"] = str(d.get("details", ""))
		entree["priorite"] = int(d.get("priorite", CATALOGUE[nom][1]))
		_entrees[nom] = entree
		if int(entree["priorite"]) == CAUTION:
			continue
		# Objet nouveau sur une alerte déjà acquittée : close à ce relevé, rouverte au suivant.
		if bool(d.get("nouveau", false)) and suivi.suivie(code) and suivi.acquittee(code) and not arrivee:
			continue
		codes.append(code)
	for nom: String in _entrees.keys():
		if not actives.has(nom):
			_entrees[nom]["active"] = false
	var nouvelles := PackedStringArray()
	for code in codes:
		if not suivi.suivie(code):
			nouvelles.append(code)
	suivi.relever([GENRE], codes, self)
	if arrivee:
		# Fenêtre qui arrive : une alerte vue pendant ses premières secondes (première position, premier message AIS)
		# a un début inconnu ; l'acquittement déjà reçu du serveur la couvre (comme au premier relevé, alarmes_partagees).
		for code in nouvelles:
			suivi.debut_inconnu(code)
	for nom: String in _entrees.keys():
		if not bool(_entrees[nom]["active"]) and not suivi.suivie(GENRE + ":" + nom):
			_entrees.erase(nom)                  # passée et acquittée (ou Caution passée) : retirée (UG 7-5)
	if _f != null and _f.visible:
		maj_fenetre(true)


## Priorité en vigueur d'une alerte (Early Course Change portée à Alarm 30 s après sans acquittement, UG 8-34).
func priorite(nom: String) -> int:
	var entree: Dictionary = _entrees.get(nom, {})
	var p := int(entree.get("priorite", CATALOGUE[nom][1]))
	if nom == "early_course_change" and p == WARNING and not acquittee(nom) \
			and Time.get_ticks_msec() - int(entree.get("debut_ms", 0)) >= ESCALADE * 1000.0:
		return ALARM
	return p


func acquittee(nom: String) -> bool:
	return priorite_brute(nom) == CAUTION or suivi.acquittee(GENRE + ":" + nom)


func priorite_brute(nom: String) -> int:
	return int((_entrees.get(nom, {}) as Dictionary).get("priorite", CATALOGUE[nom][1]))


func active(nom: String) -> bool:
	return bool((_entrees.get(nom, {}) as Dictionary).get("active", false))


## Alertes listées, la plus récente d'abord : [{nom, libelle, priorite, active, acquittee, groupe}].
func liste() -> Array[Dictionary]:
	var l: Array[Dictionary] = []
	for nom: String in _entrees:
		l.append({"nom": nom, "libelle": CATALOGUE[nom][0], "priorite": priorite(nom), "active": active(nom),
				"acquittee": acquittee(nom), "groupe": CATALOGUE[nom][2], "debut_ms": int(_entrees[nom]["debut_ms"])})
	l.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["debut_ms"]) > int(b["debut_ms"]))
	return l


## Contenu de l'Alert Status Indicator (UG 7-3, 7-4) pour la liste `l` (voir `liste`, la plus récente d'abord) : {texte,
## nom (alerte montrée, "" sinon), priorite (−1 : No Alerts), clignote, acquittee}. Fonction pure.
static func indicateur(l: Array) -> Dictionary:
	for p in [ALARM, WARNING]:
		for a: Dictionary in l:
			if int(a["priorite"]) == p and not bool(a["acquittee"]):
				return {"texte": a["libelle"], "nom": a["nom"], "priorite": p, "clignote": true, "acquittee": false}
	for p in [ALARM, WARNING]:
		for a: Dictionary in l:
			if int(a["priorite"]) == p and bool(a["active"]):
				return {"texte": "Alarms Present" if p == ALARM else "Warnings Present", "nom": "", "priorite": p,
						"clignote": false, "acquittee": true}
	for a: Dictionary in l:
		if int(a["priorite"]) == CAUTION and bool(a["active"]):
			return {"texte": a["libelle"], "nom": a["nom"], "priorite": CAUTION, "clignote": false, "acquittee": true}
	return {"texte": "No Alerts", "nom": "", "priorite": -1, "clignote": false, "acquittee": true}


func etat_indicateur() -> Dictionary:
	return indicateur(liste())


## Couleurs (UG 7-3, 7-5) : rouge (Alarm), orangé (Warning), jaune (Caution), gris (passée).
func couleur(p: int) -> Color:
	match p:
		ALARM:
			return Color8(230, 30, 20)
		WARNING:
			return Color8(245, 160, 20)
		CAUTION:
			return Color8(240, 230, 40)
	return Color8(150, 150, 150)


## Phase du clignotement (horloge du PC).
static func clignote() -> bool:
	return fmod(Time.get_ticks_msec() / 1000.0, 2.0 * PERIODE_CLIGNOTEMENT) < PERIODE_CLIGNOTEMENT


# --- Acquittement ----------------------------------------------------------------------------------------------------

func acquitter(nom: String) -> void:
	if nom.is_empty() or not _entrees.has(nom):
		return
	suivi.acquitter_codes(PackedStringArray([GENRE + ":" + nom]))
	_retirer_passees()
	maj_fenetre(true)
	e._redessiner_barres()


## Clic sur l'indicateur : l'alerte montrée (UG 7-3).
func acquitter_indicateur() -> void:
	acquitter(str(etat_indicateur()["nom"]))


func _retirer_passees() -> void:
	for nom: String in _entrees.keys():
		if not bool(_entrees[nom]["active"]) and not suivi.suivie(GENRE + ":" + nom):
			_entrees.erase(nom)


## Autre navire : tout oublié, acquittements compris.
func oublier() -> void:
	suivi.oublier()
	oublier_entrees()


## Nouvel exercice, nouvelle session : alertes listées oubliées ; les acquittements restent au suivi (il oublie de
## lui-même un exercice qui change ; ceux reçus à l'embarquement valent pour les alertes déjà acquittées).
func oublier_entrees() -> void:
	_entrees.clear()
	_arrivee_ms = -1
	_prochain_bip = 0.0
	_priorite_sonnee = -1


# --- Buzzer et sourdine (UG 7-7, 7-9) -----------------------------------------------------------------------------------

func en_sourdine() -> bool:
	return _sourdine_toujours or Time.get_ticks_msec() < _sourdine_ms


func basculer_sourdine() -> void:
	if en_sourdine():
		_sourdine_ms = 0
		_sourdine_toujours = false
	elif sourdine_illimitee:
		_sourdine_toujours = true
	else:
		_sourdine_ms = Time.get_ticks_msec() + int(duree_sourdine * 60000.0)
	e._redessiner_barres()


## Plus haute priorité non acquittée qui fait sonner (Alarm, Warning ; −1 : aucune).
func priorite_sonore() -> int:
	var p := -1
	for nom: String in _entrees:
		var q := priorite(nom)
		if q != CAUTION and not acquittee(nom) and (p < 0 or q < p):
			p = q
	return p


## Instants (s, depuis le début) des bips pour `p` pendant `duree` s : fonction pure (contrôle).
static func bips(p: int, duree: float) -> PackedFloat64Array:
	var t := PackedFloat64Array()
	if p < 0 or p >= CADENCES.size():
		return t
	var k := 0.0
	while k < duree:
		for i in int(CADENCES[p][0]):
			t.append(k + i * (Sons.BIP_SON + Sons.BIP_SILENCE))
		k += float(CADENCES[p][1])
	return t


## À chaque image : buzzer, clignotement de la fenêtre.
func maj() -> void:
	var p := priorite_sonore()
	var maintenant := Time.get_ticks_msec() / 1000.0
	if p < 0 or en_sourdine():
		_priorite_sonnee = -1
		_prochain_bip = 0.0
	else:
		if p != _priorite_sonnee:
			_priorite_sonnee = p
			_prochain_bip = 0.0                   # nouvelle priorité : bips aussitôt
		if maintenant >= _prochain_bip:
			_prochain_bip = maintenant + float(CADENCES[p][1])
			_jouer(int(CADENCES[p][0]))
	if not _sourdine_toujours and _sourdine_ms > 0 and Time.get_ticks_msec() >= _sourdine_ms:
		_sourdine_ms = 0                          # sourdine finie : buzzer rendu (UG 7-7)
		e._redessiner_barres()
	if _f != null and _f.visible and Time.get_ticks_msec() - _maj_ms >= int(PERIODE_CLIGNOTEMENT * 1000.0):
		maj_fenetre(false)


func _jouer(nombre: int) -> void:
	var son := Protocole.Son.new()
	son.navire = "ecdis"
	son.action = Protocole.ACTION_MOTIF
	son.frequence = Sons.FREQUENCE_BIP
	var motif := PackedFloat64Array()
	for i in nombre:
		motif.append(Sons.BIP_SON)
		if i < nombre - 1:
			motif.append(Sons.BIP_SILENCE)
	son.motif = motif
	_sons.jouer(son)
	bips_joues += 1
	print("PHILEAS ECDIS buzzer : %d bips (%s)" % [nombre, NOMS_PRIORITES[_priorite_sonnee]])


# --- Fenêtres -----------------------------------------------------------------------------------------------------------

func ouvrir() -> void:
	for cle: String in _cases:
		(_cases[cle] as CheckBox).set_pressed_no_signal(get(cle))
	_f.visible = true
	maj_fenetre(true)


func visible() -> bool:
	return _f != null and _f.visible


## Liste des alertes (UG 7-5) : refaite à chaque demi-période du clignotement.
func maj_fenetre(_force := true) -> void:
	if _f == null or not _f.visible:
		return
	_maj_ms = Time.get_ticks_msec()
	_phase = clignote()
	_arbre.clear()
	var racine := _arbre.create_item()
	var l := liste()
	if essai_details and _detail.is_empty() and not l.is_empty():
		_detail = str(l[0]["nom"])
	var groupes := {}
	for a in l:
		if cacher_acquittees and bool(a["acquittee"]) and int(a["priorite"]) != CAUTION:
			continue
		var parent := racine
		if trier_groupes:
			var g := str(a["groupe"])
			if not groupes.has(g):
				var it := racine.create_child()
				it.set_text(0, g)
				it.set_metadata(0, "groupe:" + g)
				it.set_custom_color(0, e.BLANC)
				groupes[g] = it
			parent = groupes[g]
		var item := parent.create_child()
		item.set_text(0, ("  " if trier_groupes else "") + str(a["libelle"]))
		item.set_metadata(0, a["nom"])
		var p := int(a["priorite"])
		var presente := bool(a["active"])
		# Non acquittée : fond clignotant rouge (Alarm), jaune (Warning), gris (passée) ; acquittée présente et Caution :
		# lettres rouges ou jaunes (UG 7-5).
		var encre: Color = couleur(ALARM) if p == ALARM else couleur(CAUTION)
		if not bool(a["acquittee"]):
			var fond := couleur(-1) if not presente else (couleur(ALARM) if p == ALARM else couleur(CAUTION))
			if _phase:
				item.set_custom_bg_color(0, fond)
				encre = e.BLANC if fond == couleur(ALARM) else Color.BLACK
			elif not presente:
				encre = e.LIBELLE
		item.set_custom_color(0, encre)
	_details.text = _texte_details(_detail)


func _texte_details(nom: String) -> String:
	if nom.is_empty() or not _entrees.has(nom):
		return ""
	var entree: Dictionary = _entrees[nom]
	var texte := "%s\n\n%s" % [CATALOGUE[nom][0], CATALOGUE[nom][3]]
	if not str(entree.get("details", "")).is_empty():
		texte += "\n" + str(entree["details"])
	return texte + "\n\nOccurred: %s\nPriority: %s" % [entree["date"], NOMS_PRIORITES[priorite(nom)]]


## Clic sur une ligne : acquittement (gauche ; titre de groupe : tout le groupe), détails (droit) (UG 7-5, 7-6).
func _cliquer_ligne(_position: Vector2, bouton: int) -> void:
	var item := _arbre.get_selected()
	if item == null:
		return
	var nom := str(item.get_metadata(0))
	if bouton == MOUSE_BUTTON_RIGHT:
		_detail = nom
		_details.text = _texte_details(nom)
		return
	if nom.begins_with("groupe:"):
		var g := nom.trim_prefix("groupe:")
		for a in liste():
			if str(a["groupe"]) == g:
				acquitter(str(a["nom"]))
		return
	_detail = nom
	acquitter(nom)


## Mute Settings (UG 7-9).
func ouvrir_sourdine() -> void:
	var corps := _corps_sourdine
	for enfant in corps.get_children():
		enfant.queue_free()
	var ligne := HBoxContainer.new()
	corps.add_child(ligne)
	var titre := Label.new()
	titre.text = "Mute Length:"
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var champ := ChampBoule.new()                # réglé à la boule (UG 7-9) ou au pavé ; enregistré à la fin du réglage
	champ.ecran = e
	champ.min_value = 1.0
	champ.max_value = SOURDINE_MAX
	champ.step = 1.0
	champ.suffix = "min"
	champ.set_value_no_signal(duree_sourdine)
	champ.editable = not sourdine_illimitee
	champ.custom_minimum_size.x = 96.0
	champ.value_changed.connect(func(v: float) -> void: duree_sourdine = v)
	ligne.add_child(champ)
	var illimitee := Label.new()                 # « Unlimited » en lecture seule à la place du champ (UG 7-9)
	illimitee.text = "Unlimited"
	illimitee.theme_type_variation = &"Valeur"
	illimitee.custom_minimum_size = champ.custom_minimum_size
	ligne.add_child(illimitee)
	champ.visible = not sourdine_illimitee
	illimitee.visible = sourdine_illimitee
	var case := CheckBox.new()
	case.text = "Mute length unlimited"
	case.focus_mode = Control.FOCUS_NONE
	case.button_pressed = sourdine_illimitee
	case.toggled.connect(func(oui: bool) -> void:
		sourdine_illimitee = oui
		champ.editable = not oui
		champ.visible = not oui
		illimitee.visible = oui
		e._enregistrer())
	corps.add_child(case)
	_f_sourdine.visible = true
	_f_sourdine.reset_size()


## Long Mute Length (UG 7-9, 7-19) : durée au-dessus du défaut, ou illimitée.
func sourdine_longue() -> bool:
	return sourdine_illimitee or duree_sourdine > SOURDINE_DEFAUT


func reglages() -> Dictionary:
	return {"sourdine": duree_sourdine, "sourdine_illimitee": sourdine_illimitee, "alertes_groupes": trier_groupes,
			"alertes_cacher": cacher_acquittees}


func lire_reglages(f: ConfigFile) -> void:
	duree_sourdine = clampf(e._lire(f, "sourdine", duree_sourdine), 1.0, SOURDINE_MAX)
	sourdine_illimitee = e._lire(f, "sourdine_illimitee", sourdine_illimitee)
	trier_groupes = e._lire(f, "alertes_groupes", trier_groupes)
	cacher_acquittees = e._lire(f, "alertes_cacher", cacher_acquittees)


# --- Contrôle ----------------------------------------------------------------------------------------------------------

## Contrôle par assertions (version de débogage) : ordre et textes de l'indicateur, cadences du buzzer.
static func controler() -> void:
	var a := func(nom: String, p: int, acq: bool, act := true) -> Dictionary:
		return {"nom": nom, "libelle": nom, "priorite": p, "acquittee": acq, "active": act}
	assert(indicateur([])["texte"] == "No Alerts", "aucune alerte")
	assert(indicateur([a.call("c", CAUTION, true)])["texte"] == "c", "Caution en jaune fixe")
	var l := [a.call("w2", WARNING, false), a.call("a1", ALARM, true), a.call("w1", WARNING, false)]
	assert(indicateur(l)["nom"] == "w2" and bool(indicateur(l)["clignote"]), "Warning la plus récente non acquittée")
	l.push_front(a.call("a2", ALARM, false))
	assert(indicateur(l)["nom"] == "a2" and int(indicateur(l)["priorite"]) == ALARM, "Alarm d'abord")
	l = [a.call("w", WARNING, true), a.call("a", ALARM, true), a.call("c", CAUTION, true)]
	assert(indicateur(l)["texte"] == "Alarms Present" and not bool(indicateur(l)["clignote"]), "acquittées présentes")
	l = [a.call("w", WARNING, true), a.call("c", CAUTION, true)]
	assert(indicateur(l)["texte"] == "Warnings Present", "Warnings Present avant une Caution")
	l = [a.call("a", ALARM, true, false), a.call("w", WARNING, false, false)]
	assert(indicateur(l)["nom"] == "w", "passée non acquittée encore montrée")
	var t := bips(ALARM, 17.1)
	assert(t.size() == 9 and is_equal_approx(t[3], 8.5), "trois bips toutes les 8,5 s")
	t = bips(WARNING, 120.0)
	assert(t.size() == 4 and is_equal_approx(t[2], 60.0), "deux bips toutes les 60 s")
	assert(bips(CAUTION, 60.0).is_empty(), "Caution muette")
