# ETDEL © 2026 — onglet Sondeur du conning : profondeurs, historique du fond, alarmes réglées par l'élève
#
# J7 (0.14.0) : valeurs publiées par le serveur (PROTOCOLE_RESEAU.md, etat.navires[]) : `hsq`, hauteur sous quille
# (plus petite hauteur d'eau aux cinq points de carène moins le tirant d'eau et le squat) et `sonde`, hauteur d'eau au
# milieu du navire (profondeur sous la surface), publiées à toute profondeur dès que la zone a des fonds (0.13.2) ;
# tirant d'eau (navires[].d) et squat. Avant J15 (capteurs), ce sont des valeurs vraies, pas des mesures d'un sondeur.
# - Historique du fond défilant : sonde (fond au milieu, sous la surface) et quille (tirant d'eau + squat ; la hauteur
#   sous quille publiée, prise au point le plus haut des cinq points de carène, peut être plus petite) sur les DUREES
#   dernières minutes de simulation (2, 5 ou 10 ; défaut 5), un point par seconde de simulation, effacé quand le
#   navire change ou que l'heure recule (nouvel exercice).
# - Alarmes réglées par l'élève : hauteur sous quille minimale (défaut : 10 % du tirant d'eau, au moins 1 m, comme le
#   conning de J5, ou --seuil-hsq) et profondeur minimale (défaut : 1,5 tirant d'eau, ESTIME, coupée), chacune en
#   service ou non ; boutons − et + (0,5 m et 1 m). Alarme : voyant clignotant et bip sonore (sons.gd) jusqu'à
#   l'acquittement ; acquittée, le voyant reste allumé fixe tant que la condition dure ; une nouvelle alarme se
#   rearme quand la condition a cessé. Réglages gardés par navire de la bibliothèque dans les réglages locaux de
#   Phileas (user://sondeur.cfg).
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")
const ConningTexte := preload("res://poste/conning.gd")

const DUREES: Array[float] = [120.0, 300.0, 600.0]    # s de simulation affichées
const DUREE_DEFAUT := 300.0
const DUREE_MAX := 600.0
const PAS_HISTORIQUE := 1.0           # s de simulation entre deux points
const PAS_HSQ := 0.5                  # m, réglage de l'alarme sous quille
const PAS_PROFONDEUR := 1.0           # m, réglage de l'alarme de profondeur
const PROFONDEUR_DEFAUT := 1.5        # × tirant d'eau (ESTIME, choix d'interface)

## Fichier des réglages (les essais en prennent un autre).
static var fichier_reglages := "user://sondeur.cfg"

signal seuil_change(seuil: float)

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
var heure := 0.0
## Défaut du seuil sous quille donné par --seuil-hsq (NAN : défaut du tirant d'eau).
var seuil_option := NAN
var seuil_hsq := NAN
var alarme_hsq := true
var profondeur_min := NAN
var alarme_profondeur := false
var duree := DUREE_DEFAUT
var acquittee := false
var _historique: Array[Vector3] = []   # (heure, sonde, squat) ; squat NAN : non publié (nul)
var _modele := ""


func calculer_reference() -> void:
	reference = Vector2(1180.0, 640.0)


## Navire suivi : réglages de son modèle relus, historique effacé.
func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	description = nouvelle
	_historique.clear()
	acquittee = false
	_modele = nouvelle.modele if nouvelle != null else ""
	charger_reglages()


## État publié du navire suivi et heure de simulation.
func afficher_etat(etat_navire: Protocole.EtatNavire, heure_simulation: float) -> void:
	etat = etat_navire
	if etat_navire == null:
		return
	if not _historique.is_empty() and heure_simulation < _historique[-1].x - 1e-6:
		_historique.clear()
	heure = heure_simulation
	if _historique.is_empty() or heure_simulation - _historique[-1].x >= PAS_HISTORIQUE - 1e-6:
		_historique.append(Vector3(heure_simulation, etat_navire.sonde, etat_navire.squat))
		while not _historique.is_empty() and heure_simulation - _historique[0].x > DUREE_MAX + PAS_HISTORIQUE:
			_historique.pop_front()
	if not alarme_active():
		acquittee = false


## Points de l'historique (essais).
func historique() -> Array[Vector3]:
	return _historique


## Vrai si une alarme réglée est déclenchée.
func alarme_active() -> bool:
	return alarme_hsq_active() or alarme_profondeur_active()


func alarme_hsq_active() -> bool:
	return alarme_hsq and etat != null and not is_nan(etat.hsq) and not is_nan(seuil_hsq) and etat.hsq < seuil_hsq


func alarme_profondeur_active() -> bool:
	return alarme_profondeur and etat != null and not is_nan(etat.sonde) and not is_nan(profondeur_min) \
			and etat.sonde < profondeur_min


## Alarme qui sonne (déclenchée, pas encore acquittée).
func alarme_sonore() -> bool:
	return alarme_active() and not acquittee


func acquitter() -> void:
	if alarme_active():
		acquittee = true


# --- Réglages ----------------------------------------------------------------------------------------------------

func _tirant_eau() -> float:
	return description.d if description != null else NAN


func charger_reglages() -> void:
	seuil_hsq = seuil_option if not is_nan(seuil_option) else ConningTexte.seuil_hsq_defaut(_tirant_eau())
	alarme_hsq = true
	profondeur_min = ceilf(PROFONDEUR_DEFAUT * _tirant_eau()) if not is_nan(_tirant_eau()) else 10.0
	alarme_profondeur = false
	duree = DUREE_DEFAUT
	var fichier := ConfigFile.new()
	if _modele.is_empty() or fichier.load(fichier_reglages) != OK:
		seuil_change.emit(seuil_hsq)
		return
	seuil_hsq = _nombre(fichier.get_value(_modele, "hsq_min", seuil_hsq), seuil_hsq)
	profondeur_min = _nombre(fichier.get_value(_modele, "profondeur_min", profondeur_min), profondeur_min)
	alarme_hsq = _booleen(fichier.get_value(_modele, "alarme_hsq", alarme_hsq), alarme_hsq)
	alarme_profondeur = _booleen(fichier.get_value(_modele, "alarme_profondeur", alarme_profondeur), alarme_profondeur)
	var lue := _nombre(fichier.get_value("affichage", "duree", duree), duree)
	duree = lue if DUREES.has(lue) else DUREE_DEFAUT
	seuil_change.emit(seuil_hsq)


func _enregistrer() -> void:
	seuil_change.emit(seuil_hsq)
	if not ReglagesLocaux.ecriture_permise() or _modele.is_empty():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	fichier.set_value(_modele, "hsq_min", seuil_hsq)
	fichier.set_value(_modele, "profondeur_min", profondeur_min)
	fichier.set_value(_modele, "alarme_hsq", alarme_hsq)
	fichier.set_value(_modele, "alarme_profondeur", alarme_profondeur)
	fichier.set_value("affichage", "duree", duree)
	fichier.save(fichier_reglages)


static func _nombre(valeur: Variant, defaut: float) -> float:
	if typeof(valeur) == TYPE_FLOAT or typeof(valeur) == TYPE_INT:
		return float(valeur) if is_finite(float(valeur)) else defaut
	return defaut


static func _booleen(valeur: Variant, defaut: bool) -> bool:
	return valeur if typeof(valeur) == TYPE_BOOL else defaut


func regler_seuil_hsq(valeur: float) -> void:
	seuil_hsq = clampf(snappedf(valeur, 0.1), 0.0, 50.0)
	_enregistrer()


func regler_profondeur_min(valeur: float) -> void:
	profondeur_min = clampf(snappedf(valeur, 0.1), 0.0, 500.0)
	_enregistrer()


func basculer_alarme_hsq() -> void:
	alarme_hsq = not alarme_hsq
	_enregistrer()


func basculer_alarme_profondeur() -> void:
	alarme_profondeur = not alarme_profondeur
	_enregistrer()


func regler_duree(secondes: float) -> void:
	duree = secondes
	_enregistrer()


# --- Dessin ------------------------------------------------------------------------------------------------------

func dessiner() -> void:
	var e := etat
	# Colonne des valeurs.
	groupe(Rect2(0.0, 0.0, 360.0, 300.0), "PROFONDEURS")
	var hsq := e.hsq if e != null else NAN
	var niveau := ConningTexte.niveau_hsq(hsq, seuil_hsq)
	var couleur_hsq := palette.alerte if niveau == 2 else (palette.avertissement if niveau == 1 else palette.texte_fort)
	texte(Vector2(16.0, 52.0), "SOUS LA QUILLE", 13, palette.texte_attenue)
	texte_droite(344.0, 104.0, _metres(hsq), 46, couleur_hsq, true)
	texte(Vector2(16.0, 140.0), "SOUS LA SURFACE (SONDE)", 13, palette.texte_attenue)
	texte_droite(344.0, 184.0, _metres(e.sonde if e != null else NAN), 36, palette.texte_fort, true)
	texte(Vector2(16.0, 222.0), "TIRANT D'EAU", 12, palette.texte_attenue)
	texte_droite(344.0, 222.0, _metres(_tirant_eau()), 16, palette.texte, true)
	texte(Vector2(16.0, 248.0), "SQUAT", 12, palette.texte_attenue)
	texte_droite(344.0, 248.0, Unites.nombre(e.squat if e != null and not is_nan(e.squat) else 0.0, 2) + " m"
			if e != null and not is_nan(e.hsq) else "--- m", 16, palette.texte, true)
	if e != null and is_nan(e.sonde):
		texte(Vector2(16.0, 282.0), "Zone sans fonds publiés", 12, palette.texte_attenue)
	elif e == null:
		texte(Vector2(16.0, 282.0), "Aucun état reçu", 12, palette.texte_attenue)
	# Alarmes.
	groupe(Rect2(0.0, 312.0, 360.0, 328.0), "ALARMES (RÉGLÉES PAR L'ÉLÈVE)")
	_reglage(Rect2(12.0, 346.0, 336.0, 96.0), "Hauteur sous quille mini", seuil_hsq, PAS_HSQ, alarme_hsq,
			regler_seuil_hsq, basculer_alarme_hsq, alarme_hsq_active())
	_reglage(Rect2(12.0, 452.0, 336.0, 96.0), "Profondeur mini (sous la surface)", profondeur_min, PAS_PROFONDEUR,
			alarme_profondeur, regler_profondeur_min, basculer_alarme_profondeur, alarme_profondeur_active())
	var sonne := alarme_sonore()
	var etat_bouton := "alerte" if sonne and allumage_clignotant() else ("" if alarme_active() else "inactif")
	bouton(Rect2(12.0, 566.0, 336.0, 58.0), "ACQUITTER" if alarme_active() else "Aucune alarme", acquitter,
			etat_bouton, 18)
	# Historique.
	_historique_dessin(Rect2(372.0, 0.0, 808.0, 640.0))


## Réglage d'une alarme : libellé, valeur, − et +, bouton « EN SERVICE » / « COUPÉE », voyant de déclenchement.
func _reglage(rect: Rect2, libelle: String, valeur: float, pas: float, en_service: bool, regler: Callable,
		basculer: Callable, declenchee: bool) -> void:
	boite(rect, palette.case, palette.alerte if declenchee else palette.bordure, 2.0 if declenchee else 1.0, 6.0)
	texte(rect.position + Vector2(10.0, 20.0), libelle, 13, palette.texte_attenue)
	var y := rect.position.y + 32.0
	bouton(Rect2(rect.position.x + 8.0, y, 52.0, 52.0), "−", regler.bind(valeur - pas), "", 26)
	texte_centre(rect.position.x + 120.0, y + 36.0, _metres(valeur), 26, palette.texte_fort, true)
	bouton(Rect2(rect.position.x + 180.0, y, 52.0, 52.0), "+", regler.bind(valeur + pas), "", 26)
	bouton(Rect2(rect.position.x + 242.0, y, 86.0, 52.0), "EN\nSERVICE" if en_service else "COUPÉE", basculer,
			"choisi" if en_service else "", 12)


## Historique du fond : profondeur vers le bas, temps vers la droite (maintenant au bord droit).
func _historique_dessin(cadre: Rect2) -> void:
	groupe(cadre, "HISTORIQUE DU FOND")
	for i in DUREES.size():
		var minutes := roundi(DUREES[i] / 60.0)
		bouton(Rect2(cadre.end.x - 3.0 * 76.0 + i * 76.0 - 8.0, cadre.position.y + 6.0, 70.0, 40.0),
				"%d min" % minutes, regler_duree.bind(DUREES[i]), "choisi" if is_equal_approx(duree, DUREES[i]) else "")
	var trace := Rect2(cadre.position.x + 64.0, cadre.position.y + 58.0, cadre.size.x - 84.0, cadre.size.y - 96.0)
	boite(trace, palette.cadran, palette.cadran_bord, 1.0, 2.0)
	var tirant := _tirant_eau()
	var profondeur_max := maxf(tirant * 2.0 if not is_nan(tirant) else 10.0, 10.0)
	for point in _historique:
		if heure - point.x <= duree and not is_nan(point.y):
			profondeur_max = maxf(profondeur_max, point.y * 1.15)
	if alarme_profondeur and not is_nan(profondeur_min):
		profondeur_max = maxf(profondeur_max, profondeur_min * 1.15)
	if alarme_hsq and not is_nan(seuil_hsq) and not is_nan(tirant):
		profondeur_max = maxf(profondeur_max, (tirant + seuil_hsq) * 1.15)
	var pas := _pas_axe(profondeur_max)
	profondeur_max = ceilf(profondeur_max / pas) * pas
	var y_de := func(profondeur: float) -> float:
		return trace.position.y + trace.size.y * clampf(profondeur / profondeur_max, 0.0, 1.0)
	var x_de := func(instant: float) -> float:
		return trace.end.x - trace.size.x * clampf((heure - instant) / duree, 0.0, 1.0)
	# Graduations de profondeur et de temps.
	var k := 0
	while k * pas <= profondeur_max + 1e-6:
		var y: float = y_de.call(k * pas)
		draw_line(Vector2(trace.position.x, y), Vector2(trace.end.x, y), Color(palette.bordure, 0.6), 1.0)
		texte_droite(trace.position.x - 8.0, y + 5.0, "%d m" % roundi(k * pas), 12, palette.texte_attenue)
		k += 1
	var minute := 0.0
	while minute <= duree + 1e-6:
		var x: float = x_de.call(heure - minute)
		draw_line(Vector2(x, trace.position.y), Vector2(x, trace.end.y), Color(palette.bordure, 0.4), 1.0)
		texte_centre(x, trace.end.y + 18.0, "−%d min" % roundi(minute / 60.0) if minute > 0.0 else "maintenant", 11,
				palette.texte_attenue)
		minute += 60.0 if duree <= 300.0 else 120.0
	# Fond : surface pleine sous la sonde.
	var fond := PackedVector2Array()
	var quille := PackedVector2Array()
	for point in _historique:
		if heure - point.x > duree or is_nan(point.y):
			continue
		var x: float = x_de.call(point.x)
		fond.append(Vector2(x, y_de.call(point.y)))
		if not is_nan(tirant):
			quille.append(Vector2(x, y_de.call(tirant + (0.0 if is_nan(point.z) else point.z))))
	if fond.size() >= 2:
		var surface := fond.duplicate()
		surface.append(Vector2(fond[-1].x, trace.end.y))
		surface.append(Vector2(fond[0].x, trace.end.y))
		draw_colored_polygon(surface, Color("8a7a4a") if not palette.clair else Color("c9b88a"))
		draw_polyline(fond, Color("d9c27a") if not palette.clair else Color("6b5a2a"), 2.0, true)
	if quille.size() >= 2:
		draw_polyline(quille, palette.accent, 2.0, true)
	# Lignes d'alarme.
	if alarme_profondeur and not is_nan(profondeur_min):
		var y: float = y_de.call(profondeur_min)
		_tirets(Vector2(trace.position.x, y), Vector2(trace.end.x, y), palette.alerte)
		texte(Vector2(trace.position.x + 6.0, y - 4.0), "profondeur mini", 11, palette.alerte)
	if alarme_hsq and not is_nan(seuil_hsq) and not is_nan(tirant):
		var squat := etat.squat if etat != null and not is_nan(etat.squat) else 0.0
		var y: float = y_de.call(tirant + squat + seuil_hsq)
		_tirets(Vector2(trace.position.x, y), Vector2(trace.end.x, y), palette.avertissement)
		texte(Vector2(trace.position.x + 6.0, y - 4.0), "quille + sous quille mini", 11, palette.avertissement)
	texte(Vector2(trace.position.x, trace.end.y + 36.0), "Fond (sonde)", 11, Color("d9c27a") if not palette.clair
			else Color("6b5a2a"))
	texte(Vector2(trace.position.x + 110.0, trace.end.y + 36.0), "Quille (tirant d'eau + squat)", 11, palette.accent)
	if _historique.is_empty() or is_nan(_historique[-1].y):
		texte_centre(trace.get_center().x, trace.get_center().y, "Pas de fond publié", 16, palette.texte_attenue)


func _tirets(a: Vector2, b: Vector2, couleur: Color) -> void:
	draw_dashed_line(a, b, couleur, 2.0, 10.0, true, true)


static func _pas_axe(maximum: float) -> float:
	for pas: float in [2.0, 5.0, 10.0, 20.0, 50.0, 100.0]:
		if maximum / pas <= 8.0:
			return pas
	return 200.0


static func _metres(valeur: float) -> String:
	return Unites.nombre(valeur, 1) + " m"
