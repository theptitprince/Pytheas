# ETDEL © 2026 — panneau d'environnement du poste : vent et courant uniformes de l'exercice, réglés sur le serveur
#
# Onglet repliable du même style que le panneau de manœuvre, placé à sa droite, ouvert ou fermé par son bouton
# d'onglet ou par la touche E (traitée par le poste). Ouvert, il prend sa place dans la disposition et la carte
# se rétrécit d'autant : il ne recouvre rien. Aucun contrôle ne prend le focus : les touches commandent le navire.
# L'état ouvert ou fermé est gardé dans fichier_reglages (ConfigFile de user://) ; les valeurs de vent et de
# courant ne le sont jamais : elles appartiennent à l'exercice, donc au serveur.
#
# Réglages (J1b, § 10.2 ; protocole : message environnement, champ environnement de l'état), en convention
# marine : vent vrai à 10 m, direction d'où il vient en degrés vrais et force en nœuds ; courant, direction vers
# où il porte en degrés vrais et vitesse en nœuds. Boutons − et + : vent 10° et 5 nd, courant 10° et 0,5 nd ;
# une valeur hors de cette grille (réglage du scénario, d'un autre poste) va d'abord à la valeur ronde voisine.
# Directions sur un tour (350° + 10° → 000°) ; vitesses de 0 à la plus grande valeur de la grille sous la borne
# du serveur (Protocole.VENT_MAX et COURANT_MAX : 95 nd et 9,5 nd). Bouton « Calme » : vent et courant nuls,
# directions gardées.
#
# Le poste ne calcule rien (§ 3) : les valeurs partent au serveur, qui les applique au début du pas suivant et
# les journalise (§ 4.8) ; le navire et la prédiction de manœuvre suivent. Envoi au plus 10 fois par seconde
# (PERIODE_ENVOI), changements intermédiaires regroupés, seul le groupe changé (vent ou courant) part.
# Valeurs affichées : celles voulues ici. Elles prennent les valeurs retenues de l'accusé (bornées par le
# serveur), et reprennent les réglages publiés dans l'état à l'ouverture de session, après un refus du
# serveur, puis dès que ce poste n'a rien changé depuis DELAI_SYNCHRONISATION s et qu'un pas a été calculé
# depuis (mêmes règles que les commandes : en pause, l'état publie encore les anciens réglages, qui ne doivent
# pas effacer ceux de ce poste). Rien n'est réglable avant le premier état de la session. Un serveur 0.3.0 ne publie
# pas l'environnement (l'état se lit alors calme, défaut de la spécification) et refuse le message : le refus
# s'écrit sous les réglages.
# Rampe (serveur 0.6.0, PROTOCOLE_RESEAU.md § 8) : un réglage accepté est atteint progressivement ; l'accusé rend la
# cible, l'état publie les valeurs effectives, qui changent d'un état à l'autre pendant la rampe. Les valeurs voulues
# ne reprennent donc les réglages publiés que lorsqu'ils ne changent plus (deux états de suite, simulation en
# marche) : jamais une valeur de mi-rampe ; le texte sous les réglages dit la rampe en cours, l'indicateur de la carte
# montre les valeurs atteintes.
# Visibilité (J12a, 0.11.0) : visibilité météorologique en milles, réglée par − et + sur la grille VISIBILITES_MILLES
# (de la brume très épaisse à 50 milles), envoyée seule (champ visibilite du message) ; même rampe de 60 s sur le
# serveur ; elle ne sert qu'aux vues (passerelle 3D : brume, portée des feux).
# Météo visuelle (0.15.1) : couverture du ciel en octas (− et + d'un octa, 0 à 8/8) et pluie (aucune, faible, modérée,
# forte : 0, 0,3, 0,6, 1), envoyées ensemble (champs nuages et pluie du message environnement, 0 à 1) ; même rampe de
# 60 s ; affichage seul (ciel, mer, pluie des vues), la pluie ne réduit pas la visibilité d'elle-même.
# Rafales (0.22.0, J12) : facteur de rafale (rafale de 3 s sur vent moyen de 10 min, OMM), de 1,0 (aucune rafale) à 2,0
# par pas de PAS_RAFALES, sous le vent ; envoyé seul (champ rafales du message environnement) ; même rampe de 60 s ;
# le serveur tire les rafales de chaque navire (anémomètre et efforts du vent).
class_name Environnement
extends HBoxContainer

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Manoeuvre := preload("res://poste/manoeuvre.gd")

## Pas des boutons − et + (contrat J1b fin, lot I).
const PAS_DIRECTION := 10.0            # degrés, vent et courant
const PAS_VENT := 5.0                  # nœuds
const PAS_COURANT := 0.5               # nœuds
const PERIODE_ENVOI := 0.1             # s : 10 envois par seconde au plus, comme les ordres
const DELAI_SYNCHRONISATION := 1.5     # s sans action locale avant de reprendre les réglages publiés
## Écart relatif à la grille en dessous duquel une valeur est sur la grille (valeurs relues du serveur en m/s
## et en radians, converties en nœuds et en degrés).
const TOLERANCE_GRILLE := 1e-6
## Écart (nœuds, degrés) au-delà duquel une valeur retenue par le serveur diffère de celle envoyée (bornage).
const TOLERANCE_BORNAGE := 1e-3
## J12a : grille des visibilités proposées (milles), dans les bornes du serveur (Protocole.VISIBILITE_MIN et MAX).
const VISIBILITES_MILLES: Array[float] = [0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0]
## 0.15.1 : intensités de pluie proposées (contrat de la 0.15.1) et leurs noms ; octas de la couverture du ciel.
const PLUIES: Array[float] = [0.0, 0.3, 0.6, 1.0]
const NOMS_PLUIES: Array[String] = ["aucune", "faible", "modérée", "forte"]
const OCTAS := 8.0
## 0.22.0 : pas du facteur de rafale (boutons − et +), de Protocole.RAFALES_MIN à Protocole.RAFALES_MAX.
const PAS_RAFALES := 0.1

## Fichier des réglages du panneau (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := "user://environnement.cfg"

## Client réseau de la session (posé par le poste).
var client: ClientPytheas = null
var ouvert := false
## Largeur du contenu ouvert (px de la fenêtre de référence) ; à régler avant l'entrée dans l'arbre.
var largeur_contenu := Manoeuvre.LARGEUR_CONTENU
## Touche du panneau (rappels de l'onglet et du titre), posée par le poste.
var touche_panneau := "E"

var _actif := false                    # session établie
var _synchronise := false              # réglages publiés repris au moins une fois dans la session
var _vent_direction := 0.0             # degrés vrais, d'où il vient, [0, 360[
var _vent_force := 0.0                 # nœuds
var _courant_direction := 0.0          # degrés vrais, vers où il porte, [0, 360[
var _courant_vitesse := 0.0            # nœuds
var _visibilite := Protocole.VISIBILITE_DEFAUT / Unites.METRES_PAR_MILLE   # milles (J12a)
var _nuages := Protocole.NUAGES_DEFAUT  # 0.15.1 : couverture du ciel (0 à 1)
var _pluie := Protocole.PLUIE_DEFAUT    # 0.15.1 : intensité de la pluie (0 à 1)
var _rafales := Protocole.RAFALES_MIN   # 0.22.0 : facteur de rafale (1 à 2)
var _rafales_a_envoyer := false
var _vent_a_envoyer := false
var _courant_a_envoyer := false
var _visibilite_a_envoyer := false
var _meteo_a_envoyer := false
var _prochain_envoi_ms := 0
var _derniere_action_ms := -1000000
var _dernier_id := -1                  # dernier message environnement envoyé
var _id_en_attente := -1               # message envoyé dont l'accusé n'est pas encore arrivé
var _dernier_pas := -1
var _pas_derniere_action := -1
var _pas_pause := -1
var _exercice := 0                    # 0.15.2 : numéro de l'exercice du dernier état publié
var _avis := ""                        # bornage ou refus du serveur, écrit sous les réglages
var _publies := PackedFloat64Array()   # environnement publié du dernier état (SI), pour reconnaître une rampe
var _en_rampe := false                 # l'environnement publié change d'un état au suivant, simulation en marche
var _erreur_signalee := false

var _onglet: Manoeuvre.Onglet
var _contenu: PanelContainer
var _aide_panneau: Label
var _texte_vent_direction: Label
var _texte_vent_force: Label
var _texte_courant_direction: Label
var _texte_courant_vitesse: Label
var _texte_visibilite: Label
var _texte_nuages: Label
var _texte_pluie: Label
var _texte_rafales: Label
var _boutons: Array[Button] = []
var _bouton_calme: Button
var _texte_statut: Label


func _ready() -> void:
	add_theme_constant_override("separation", 0)
	var colonne_onglet := VBoxContainer.new()
	add_child(colonne_onglet)
	_onglet = Manoeuvre.Onglet.new()
	_onglet.focus_mode = Control.FOCUS_NONE
	_onglet.pressed.connect(basculer)
	colonne_onglet.add_child(_onglet)

	_contenu = PanelContainer.new()
	_contenu.theme_type_variation = &"Panneau"
	_contenu.custom_minimum_size = Vector2(largeur_contenu, 0.0)
	add_child(_contenu)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 5)
	_contenu.add_child(colonne)

	var titre_environnement := _titre("ENVIRONNEMENT", "")
	_aide_panneau = titre_environnement.get_child(1) as Label
	colonne.add_child(titre_environnement)
	colonne.add_child(_titre("VENT", ""))
	var vent := _case(colonne)
	_texte_vent_direction = _ligne_reglage(vent, "Du", vent_direction_suivante)
	_texte_vent_force = _ligne_reglage(vent, "Force", vent_force_suivante)
	_texte_rafales = _ligne_reglage(vent, "Rafales", rafales_suivantes)
	_texte_rafales.name = "Rafales"
	vent.add_child(_etiquette("Vent vrai à 10 m, direction d'où il vient", &"Legende"))
	colonne.add_child(_titre("COURANT", ""))
	var courant := _case(colonne)
	_texte_courant_direction = _ligne_reglage(courant, "Vers", courant_direction_suivante)
	_texte_courant_vitesse = _ligne_reglage(courant, "Vitesse", courant_vitesse_suivante)
	courant.add_child(_etiquette("Uniforme, direction vers où il porte", &"Legende"))
	colonne.add_child(_titre("VISIBILITÉ", ""))
	var visibilite := _case(colonne)
	_texte_visibilite = _ligne_reglage(visibilite, "Portée", visibilite_suivante)
	visibilite.add_child(_etiquette("Météorologique, brume de la passerelle 3D", &"Legende"))
	colonne.add_child(_titre("MÉTÉO", ""))
	var meteo := _case(colonne)
	_texte_nuages = _ligne_reglage(meteo, "Nuages", nuages_suivants)
	_texte_pluie = _ligne_reglage(meteo, "Pluie", pluie_suivante)
	meteo.add_child(_etiquette("Ciel et pluie des vues (affichage seul)", &"Legende"))
	_bouton_calme = _bouton("Calme : vent et courant nuls")
	_bouton_calme.pressed.connect(calme)
	colonne.add_child(_bouton_calme)
	_boutons.append(_bouton_calme)
	_texte_statut = _etiquette("", &"Legende")
	_texte_statut.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texte_statut.custom_minimum_size = Vector2(largeur_contenu - 30.0, 0.0)
	colonne.add_child(_texte_statut)

	regler_touche(touche_panneau)
	charger_reglages()
	effacer()


func _process(_delta: float) -> void:
	if _a_envoyer() and Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer()


# --- Interface du poste --------------------------------------------------------------------------------

## Touche en vigueur du panneau ("" : sans touche).
func regler_touche(panneau: String) -> void:
	touche_panneau = panneau
	if _onglet == null:
		return
	_onglet.texte = "ENVIRONNEMENT" + ("  ·  " + panneau if not panneau.is_empty() else "")
	_onglet.custom_minimum_size = Vector2(30.0, maxf(210.0, Manoeuvre.Onglet.longueur(_onglet, _onglet.texte) + 36.0))
	_onglet.tooltip_text = "Panneau d'environnement, vent et courant : ouvrir, fermer" \
			+ (" (%s)" % panneau if not panneau.is_empty() else "")
	_onglet.queue_redraw()
	var texte := (panneau + "  fermer") if not panneau.is_empty() else ""
	if _aide_panneau.text != texte:
		_aide_panneau.text = texte


## Ouvre ou ferme le panneau (bouton d'onglet, touche E) ; gardé dans les réglages.
func basculer() -> void:
	ouvert = not ouvert
	_appliquer_ouverture()
	_enregistrer()


## Session établie (true) ou non : réglages actifs ou grisés. Une nouvelle session reprend les réglages
## publiés au premier état.
func activer(actif: bool) -> void:
	_actif = actif
	_oublier_session()
	_rafraichir()


## Plus de session : valeurs effacées (tirets), rien à envoyer.
func effacer() -> void:
	_actif = false
	_oublier_session()
	_rafraichir()


## État publié : réglages en vigueur repris à l'ouverture de session, puis quand ils sont à jour des actions
## de ce poste (_reglages_publies_a_jour).
func afficher_etat(etat: Protocole.Etat) -> void:
	if etat == null:
		return
	if etat.exercice != _exercice:
		# 0.15.2 : nouvel exercice servi (préparation, arrêt, lancement) : son pas repart de 0, les pas retenus sont
		# oubliés.
		_exercice = etat.exercice
		_pas_derniere_action = -1
		_pas_pause = -1
	_dernier_pas = etat.pas
	if etat.pause:
		_pas_pause = etat.pas
	var publies := _valeurs_publiees(etat.environnement)
	if not etat.pause:
		_en_rampe = not _publies.is_empty() and publies != _publies
	_publies = publies
	if etat.environnement != null and (not _synchronise or (not _en_rampe and _reglages_publies_a_jour(etat))):
		# Réglages changés par ailleurs (autre poste, scénario) : l'avis sur le dernier envoi n'a plus d'objet ;
		# un refus reste écrit jusqu'à la prochaine action (les réglages publiés sont alors repris).
		if _synchronise and _reprendre(etat.environnement):
			_avis = ""
		else:
			_reprendre(etat.environnement)
		_synchronise = true
	_rafraichir()


## Accusé du serveur : les valeurs retenues (bornées) du dernier envoi remplacent les valeurs voulues, sauf
## pour le groupe que ce poste a changé depuis.
func recevoir_accuse(accuse: Protocole.Accuse) -> void:
	if accuse.id != _dernier_id or accuse.environnement == null:
		return
	if accuse.id == _id_en_attente:
		_id_en_attente = -1
	var retenu := accuse.environnement
	var borne := false
	if retenu.vent != null and not _vent_a_envoyer:
		var direction := Unites.degres_0_360(retenu.vent.direction)
		var force := Unites.noeuds(retenu.vent.vitesse)
		borne = borne or _ecart_angle(direction, _vent_direction) > TOLERANCE_BORNAGE \
				or absf(force - _vent_force) > TOLERANCE_BORNAGE
		_vent_direction = direction
		_vent_force = force
	if retenu.courant != null and not _courant_a_envoyer:
		var direction := Unites.degres_0_360(retenu.courant.direction)
		var vitesse := Unites.noeuds(retenu.courant.vitesse)
		borne = borne or _ecart_angle(direction, _courant_direction) > TOLERANCE_BORNAGE \
				or absf(vitesse - _courant_vitesse) > TOLERANCE_BORNAGE
		_courant_direction = direction
		_courant_vitesse = vitesse
	if not is_nan(retenu.visibilite) and not _visibilite_a_envoyer:
		var milles := retenu.visibilite / Unites.METRES_PAR_MILLE
		borne = borne or absf(milles - _visibilite) > TOLERANCE_BORNAGE
		_visibilite = milles
	if not _meteo_a_envoyer:
		_nuages = retenu.nuages
		_pluie = retenu.pluie
	if not _rafales_a_envoyer and not is_nan(retenu.rafales):
		borne = borne or absf(retenu.rafales - _rafales) > TOLERANCE_BORNAGE
		_rafales = retenu.rafales
	_avis = "Valeurs bornées par le serveur." if borne else ""
	_rafraichir()


## Erreur du serveur : si elle répond au dernier envoi, les réglages publiés seront repris au prochain état.
func recevoir_erreur(erreur: Protocole.ErreurServeur) -> void:
	if erreur.id < 0 or erreur.id != _dernier_id:
		return
	_id_en_attente = -1
	_synchronise = false
	_avis = "Refusé par le serveur : " + erreur.message
	_rafraichir()


## Direction du vent : 10° de plus (sens > 0) ou de moins (sens < 0), sur un tour.
func vent_direction_suivante(sens: int) -> void:
	if not reglable():
		return
	_vent_direction = direction_voisine(_vent_direction, PAS_DIRECTION, sens)
	_vent_a_envoyer = true
	_action()


## Force du vent : 5 nd de plus ou de moins, de 0 à vent_force_max().
func vent_force_suivante(sens: int) -> void:
	if not reglable():
		return
	var nouvelle := vitesse_voisine(_vent_force, PAS_VENT, sens, vent_force_max())
	if nouvelle == _vent_force:
		return
	_vent_force = nouvelle
	_vent_a_envoyer = true
	_action()


## Direction du courant : 10° de plus ou de moins, sur un tour.
func courant_direction_suivante(sens: int) -> void:
	if not reglable():
		return
	_courant_direction = direction_voisine(_courant_direction, PAS_DIRECTION, sens)
	_courant_a_envoyer = true
	_action()


## Vitesse du courant : 0,5 nd de plus ou de moins, de 0 à courant_vitesse_max().
func courant_vitesse_suivante(sens: int) -> void:
	if not reglable():
		return
	var nouvelle := vitesse_voisine(_courant_vitesse, PAS_COURANT, sens, courant_vitesse_max())
	if nouvelle == _courant_vitesse:
		return
	_courant_vitesse = nouvelle
	_courant_a_envoyer = true
	_action()


## Visibilité : valeur suivante (sens > 0) ou précédente (sens < 0) de VISIBILITES_MILLES (J12a).
func visibilite_suivante(sens: int) -> void:
	if not reglable():
		return
	var nouvelle := visibilite_voisine(_visibilite, sens)
	if nouvelle == _visibilite:
		return
	_visibilite = nouvelle
	_visibilite_a_envoyer = true
	_action()


## 0.15.1 : couverture du ciel, un octa de plus (sens > 0) ou de moins, de 0 à 8/8.
func nuages_suivants(sens: int) -> void:
	if not reglable():
		return
	var octas := clampf(valeur_voisine(_nuages * OCTAS, 1.0, sens), 0.0, OCTAS)
	if octas / OCTAS == _nuages:
		return
	_nuages = octas / OCTAS
	_meteo_a_envoyer = true
	_action()


## 0.22.0 : facteur de rafale, PAS_RAFALES de plus (sens > 0) ou de moins, de RAFALES_MIN à RAFALES_MAX.
func rafales_suivantes(sens: int) -> void:
	if not reglable():
		return
	var nouveau := clampf(valeur_voisine(_rafales, PAS_RAFALES, sens), Protocole.RAFALES_MIN, Protocole.RAFALES_MAX)
	nouveau = snappedf(nouveau, 0.001)
	if nouveau == _rafales:
		return
	_rafales = nouveau
	_rafales_a_envoyer = true
	_action()


## 0.22.0 : facteur de rafale en clair : « aucune » (1), « ×1,40 ».
static func texte_rafales(facteur: float) -> String:
	if facteur <= Protocole.RAFALES_MIN + TOLERANCE_GRILLE:
		return "aucune"
	return "×" + Unites.nombre(facteur, 2)


## 0.15.1 : pluie, intensité suivante (sens > 0) ou précédente de PLUIES.
func pluie_suivante(sens: int) -> void:
	if not reglable():
		return
	var nouvelle := _pluie
	if sens > 0:
		for valeur in PLUIES:
			if valeur > _pluie + TOLERANCE_GRILLE:
				nouvelle = valeur
				break
	elif sens < 0:
		for k in range(PLUIES.size() - 1, -1, -1):
			if PLUIES[k] < _pluie - TOLERANCE_GRILLE:
				nouvelle = PLUIES[k]
				break
	if nouvelle == _pluie:
		return
	_pluie = nouvelle
	_meteo_a_envoyer = true
	_action()


## 0.15.1 : couverture du ciel en clair : « 3/8 », « 3,2/8 » hors de la grille des octas.
static func texte_nuages(nuages: float) -> String:
	var octas := nuages * OCTAS
	return "%s/8" % Unites.nombre(octas, 0 if is_equal_approx(octas, roundf(octas)) else 1)


## 0.15.1 : pluie en clair : nom de l'intensité la plus proche de PLUIES.
static func texte_pluie(pluie: float) -> String:
	var meilleur := 0
	for k in PLUIES.size():
		if absf(PLUIES[k] - pluie) < absf(PLUIES[meilleur] - pluie):
			meilleur = k
	return NOMS_PLUIES[meilleur]


## Visibilité voisine (milles) sur la grille VISIBILITES_MILLES ; une valeur hors grille va à la voisine dans ce sens.
static func visibilite_voisine(milles: float, sens: int) -> float:
	if sens > 0:
		for valeur in VISIBILITES_MILLES:
			if valeur > milles * (1.0 + TOLERANCE_GRILLE):
				return valeur
		return milles
	if sens < 0:
		for k in range(VISIBILITES_MILLES.size() - 1, -1, -1):
			if VISIBILITES_MILLES[k] < milles * (1.0 - TOLERANCE_GRILLE):
				return VISIBILITES_MILLES[k]
		return milles
	return milles


## Visibilité (milles) en clair : « 10 M », « 0,5 M (926 m) » sous 1 mille.
static func texte_visibilite(milles: float) -> String:
	if milles >= 1.0:
		return "%s M" % Unites.nombre(milles, 0 if is_equal_approx(milles, roundf(milles)) else 1)
	return "%s M (%d m)" % [Unites.nombre(milles, 2), roundi(milles * Unites.METRES_PAR_MILLE)]


## Vent et courant nuls (directions gardées).
func calme() -> void:
	if not reglable():
		return
	_vent_a_envoyer = _vent_a_envoyer or _vent_force != 0.0
	_courant_a_envoyer = _courant_a_envoyer or _courant_vitesse != 0.0
	_vent_force = 0.0
	_courant_vitesse = 0.0
	_action()


## Vrai si les réglages peuvent être changés : session établie et réglages publiés connus.
func reglable() -> bool:
	return _actif and _synchronise and client != null


## Relit l'état ouvert ou fermé de fichier_reglages ; un fichier absent ou une valeur invalide laisse fermé.
func charger_reglages() -> void:
	ouvert = false
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) == OK and fichier.has_section_key("panneau", "ouvert"):
		var valeur: Variant = fichier.get_value("panneau", "ouvert")
		if typeof(valeur) == TYPE_BOOL:
			ouvert = valeur
	_appliquer_ouverture()


## Valeurs voulues (degrés, nœuds, milles, 0 à 1) : [direction du vent, force du vent, direction du courant, vitesse
## du courant, visibilité, nuages, pluie, facteur de rafale (0.22.0)].
func valeurs() -> PackedFloat64Array:
	return PackedFloat64Array([_vent_direction, _vent_force, _courant_direction, _courant_vitesse, _visibilite,
			_nuages, _pluie, _rafales])


# --- Grille et textes ---------------------------------------------------------------------------------------

## Force du vent la plus grande proposée (nœuds) : multiple de PAS_VENT sous la borne du serveur.
static func vent_force_max() -> float:
	return floorf(Unites.noeuds(Protocole.VENT_MAX) / PAS_VENT + TOLERANCE_GRILLE) * PAS_VENT


## Vitesse du courant la plus grande proposée (nœuds) : multiple de PAS_COURANT sous la borne du serveur.
static func courant_vitesse_max() -> float:
	return floorf(Unites.noeuds(Protocole.COURANT_MAX) / PAS_COURANT + TOLERANCE_GRILLE) * PAS_COURANT


## Valeur suivante (sens > 0) ou précédente (sens < 0) de la grille de pas `pas` ; une valeur hors de la grille va
## à la valeur ronde voisine dans ce sens.
static func valeur_voisine(valeur: float, pas: float, sens: int) -> float:
	var rang := valeur / pas
	if sens > 0:
		return (floorf(rang + TOLERANCE_GRILLE) + 1.0) * pas
	if sens < 0:
		return (ceilf(rang - TOLERANCE_GRILLE) - 1.0) * pas
	return valeur


## Direction voisine (degrés), ramenée dans [0, 360[.
static func direction_voisine(degres: float, pas: float, sens: int) -> float:
	var resultat := fposmod(valeur_voisine(degres, pas, sens), 360.0)
	return 0.0 if resultat >= 360.0 - TOLERANCE_GRILLE else resultat


## Vitesse voisine (nœuds) dans [0, maximum] ; au maximum ou au-delà (réglage du scénario), + ne change rien.
static func vitesse_voisine(noeuds: float, pas: float, sens: int, maximum: float) -> float:
	if sens > 0:
		if noeuds >= maximum - TOLERANCE_GRILLE:
			return noeuds
		return minf(valeur_voisine(noeuds, pas, sens), maximum)
	if sens < 0:
		return clampf(valeur_voisine(noeuds, pas, sens), 0.0, maximum)
	return noeuds


## Direction (degrés) sur trois chiffres, au degré : « 270° », « 005° » ; NAN : « ---° ».
static func texte_direction(degres: float) -> String:
	if is_nan(degres) or is_inf(degres):
		return "---°"
	return "%03d°" % posmod(roundi(degres), 360)


## Vitesse (nœuds) : `decimales` chiffres après la virgule ; NAN : « --- nd ».
static func texte_noeuds(noeuds: float, decimales: int) -> String:
	return Unites.nombre(noeuds, decimales) + " nd"


## Vent publié (m/s, rad) : « du 270° · 20 nd », « calme » (force affichée nulle).
static func texte_vent(vent: Protocole.Fluide) -> String:
	var noeuds := Unites.noeuds(vent.vitesse)
	if absf(noeuds) < 0.5:
		return "calme"
	return "du %s · %s" % [texte_direction(Unites.degres_0_360(vent.direction)), texte_noeuds(noeuds, 0)]


## Courant publié (m/s, rad) : « vers 090° · 1,5 nd », « nul » (vitesse affichée nulle).
static func texte_courant(courant: Protocole.Fluide) -> String:
	var noeuds := Unites.noeuds(courant.vitesse)
	if absf(noeuds) < 0.05:
		return "nul"
	return "vers %s · %s" % [texte_direction(Unites.degres_0_360(courant.direction)), texte_noeuds(noeuds, 1)]


# --- Interne ----------------------------------------------------------------------------------------------

func _action() -> void:
	_derniere_action_ms = Time.get_ticks_msec()
	_pas_derniere_action = _dernier_pas
	_avis = ""
	if Time.get_ticks_msec() >= _prochain_envoi_ms:
		_envoyer()
	_rafraichir()


func _envoyer() -> void:
	var vent: Protocole.Fluide = null
	var courant: Protocole.Fluide = null
	if _vent_a_envoyer:
		vent = Protocole.Fluide.new(_vent_force * Unites.METRES_PAR_SECONDE_PAR_NOEUD, deg_to_rad(_vent_direction))
	if _courant_a_envoyer:
		courant = Protocole.Fluide.new(_courant_vitesse * Unites.METRES_PAR_SECONDE_PAR_NOEUD,
				deg_to_rad(_courant_direction))
	var visibilite := _visibilite * Unites.METRES_PAR_MILLE if _visibilite_a_envoyer else NAN
	var nuages := _nuages if _meteo_a_envoyer else NAN
	var pluie := _pluie if _meteo_a_envoyer else NAN
	var rafales := _rafales if _rafales_a_envoyer else NAN
	_vent_a_envoyer = false
	_courant_a_envoyer = false
	_visibilite_a_envoyer = false
	_meteo_a_envoyer = false
	_rafales_a_envoyer = false
	if client == null:
		return
	var id := client.regler_environnement(vent, courant, visibilite, nuages, pluie, rafales)
	if id >= 0:
		_dernier_id = id
		_id_en_attente = id
		_prochain_envoi_ms = Time.get_ticks_msec() + roundi(PERIODE_ENVOI * 1000.0)
	_rafraichir()


## Vrai si les réglages publiés peuvent remplacer les valeurs voulues ici : rien à envoyer ni d'accusé attendu,
## aucune action locale depuis DELAI_SYNCHRONISATION s, simulation en marche, et au moins un pas calculé depuis
## la dernière action et depuis la dernière pause (les réglages reçus entre-temps sont alors appliqués).
func _reglages_publies_a_jour(etat: Protocole.Etat) -> bool:
	return not _a_envoyer() and _id_en_attente < 0 \
			and Time.get_ticks_msec() - _derniere_action_ms > DELAI_SYNCHRONISATION * 1000.0 \
			and not etat.pause and etat.pas > _pas_derniere_action and etat.pas > _pas_pause


## Vent et courant publiés (vitesses en m/s, directions en rad) ; vide sans environnement publié.
static func _valeurs_publiees(reglages: Protocole.ReglagesEnvironnement) -> PackedFloat64Array:
	if reglages == null:
		return PackedFloat64Array()
	var valeurs := PackedFloat64Array()
	for fluide: Protocole.Fluide in [reglages.vent, reglages.courant]:
		valeurs.append_array([fluide.vitesse, fluide.direction] if fluide != null else [NAN, NAN])
	valeurs.append(reglages.visibilite)
	valeurs.append_array([reglages.nuages, reglages.pluie, reglages.rafales])
	return valeurs


## Valeurs voulues remplacées par les réglages publiés ; vrai si l'une a changé de plus de TOLERANCE_BORNAGE (nœuds,
## degrés : les conversions des m/s et des radians laissent des écarts de l'ordre de 10⁻¹³).
func _reprendre(reglages: Protocole.ReglagesEnvironnement) -> bool:
	var avant := valeurs()
	if reglages.vent != null:
		_vent_direction = Unites.degres_0_360(reglages.vent.direction)
		_vent_force = Unites.noeuds(reglages.vent.vitesse)
	if reglages.courant != null:
		_courant_direction = Unites.degres_0_360(reglages.courant.direction)
		_courant_vitesse = Unites.noeuds(reglages.courant.vitesse)
	if not is_nan(reglages.visibilite):
		_visibilite = reglages.visibilite / Unites.METRES_PAR_MILLE
	if not is_nan(reglages.nuages):
		_nuages = reglages.nuages
	if not is_nan(reglages.pluie):
		_pluie = reglages.pluie
	if not is_nan(reglages.rafales):
		_rafales = reglages.rafales
	var apres := valeurs()
	return _ecart_angle(apres[0], avant[0]) > TOLERANCE_BORNAGE or absf(apres[1] - avant[1]) > TOLERANCE_BORNAGE \
			or _ecart_angle(apres[2], avant[2]) > TOLERANCE_BORNAGE or absf(apres[3] - avant[3]) > TOLERANCE_BORNAGE \
			or absf(apres[4] - avant[4]) > TOLERANCE_BORNAGE or absf(apres[5] - avant[5]) > TOLERANCE_BORNAGE \
			or absf(apres[6] - avant[6]) > TOLERANCE_BORNAGE or absf(apres[7] - avant[7]) > TOLERANCE_BORNAGE


## 0.15.1 : un réglage attend d'être envoyé.
func _a_envoyer() -> bool:
	return _vent_a_envoyer or _courant_a_envoyer or _visibilite_a_envoyer or _meteo_a_envoyer or _rafales_a_envoyer


## Nouvelle session ou fin de session : rien à envoyer, réglages publiés repris au premier état ; les pas
## retenus, propres à la session, sont oubliés.
func _oublier_session() -> void:
	_synchronise = false
	_vent_a_envoyer = false
	_courant_a_envoyer = false
	_visibilite_a_envoyer = false
	_meteo_a_envoyer = false
	_rafales_a_envoyer = false
	_dernier_id = -1
	_id_en_attente = -1
	_dernier_pas = -1
	_pas_derniere_action = -1
	_pas_pause = -1
	_avis = ""
	_publies = PackedFloat64Array()
	_en_rampe = false


static func _ecart_angle(a: float, b: float) -> float:
	return absf(fposmod(a - b + 180.0, 360.0) - 180.0)


func _appliquer_ouverture() -> void:
	if _contenu == null:
		return
	_contenu.visible = ouvert
	_onglet.theme_type_variation = &"BoutonActif" if ouvert else &""
	_onglet.queue_redraw()


func _enregistrer() -> void:
	if not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.set_value("panneau", "ouvert", ouvert)
	var erreur := fichier.save(fichier_reglages)
	if erreur != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS réglages du panneau d'environnement non enregistrés dans %s (erreur %d)" % [fichier_reglages, erreur])


func _rafraichir() -> void:
	if _texte_statut == null:
		return
	var connu := _actif and _synchronise
	_ecrire(_texte_vent_direction, texte_direction(_vent_direction) if connu else "---°")
	_ecrire(_texte_vent_force, texte_noeuds(_vent_force, 0 if _sur_grille(_vent_force, 1.0) else 1) if connu
			else "--- nd")
	_ecrire(_texte_courant_direction, texte_direction(_courant_direction) if connu else "---°")
	_ecrire(_texte_courant_vitesse, texte_noeuds(_courant_vitesse, 1) if connu else "--- nd")
	_ecrire(_texte_visibilite, texte_visibilite(_visibilite) if connu else "--- M")
	_ecrire(_texte_nuages, texte_nuages(_nuages) if connu else "---")
	_ecrire(_texte_pluie, texte_pluie(_pluie) if connu else "---")
	_ecrire(_texte_rafales, texte_rafales(_rafales) if connu else "---")
	for etiquette: Label in [_texte_vent_direction, _texte_vent_force, _texte_courant_direction, _texte_courant_vitesse,
			_texte_visibilite, _texte_nuages, _texte_pluie, _texte_rafales]:
		_colorer(etiquette, Habillage.TEXTE_FORT if connu else Habillage.TEXTE_ATTENUE)
	var permis := reglable()
	for bouton in _boutons:
		bouton.disabled = not permis
	var texte := ""
	var couleur := Habillage.TEXTE_ATTENUE
	if not _actif:
		texte = "Hors session."
	elif _a_envoyer() or _id_en_attente >= 0:
		texte = "Envoi au serveur…"
	elif not _avis.is_empty():
		texte = _avis
		couleur = Habillage.AVERTISSEMENT
	elif not _synchronise:
		texte = "En attente de l'état du serveur…"
	elif _en_rampe:
		texte = "Rampe en cours sur le serveur : l'indicateur de la carte montre le vent et le courant atteints."
	else:
		texte = "En vigueur sur le serveur."
	_ecrire(_texte_statut, texte)
	_colorer(_texte_statut, couleur)


static func _sur_grille(valeur: float, pas: float) -> bool:
	var rang := valeur / pas
	return absf(rang - roundf(rang)) < TOLERANCE_GRILLE * maxf(1.0, absf(rang))


# --- Construction ------------------------------------------------------------------------------------------

func _titre(texte: String, touches: String) -> HBoxContainer:
	var ligne := HBoxContainer.new()
	ligne.add_child(_etiquette(texte, &"Titre"))
	var aide := _etiquette(touches, &"Legende")
	aide.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	aide.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	ligne.add_child(aide)
	return ligne


func _case(parent: VBoxContainer) -> VBoxContainer:
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	parent.add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 5)
	boite.add_child(colonne)
	return colonne


## Ligne « légende   −   valeur   + » ; les boutons appellent `action` avec −1 et +1 ; rend l'étiquette de la valeur.
func _ligne_reglage(parent: VBoxContainer, legende: String, action: Callable) -> Label:
	var ligne := HBoxContainer.new()
	ligne.add_theme_constant_override("separation", 4)
	parent.add_child(ligne)
	var titre := _etiquette(legende, &"")
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne.add_child(titre)
	var moins := _bouton("−")
	moins.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	moins.custom_minimum_size = Vector2(34.0, 0.0)
	moins.pressed.connect(action.bind(-1))
	ligne.add_child(moins)
	_boutons.append(moins)
	var valeur := _etiquette("", &"ValeurMoyenne")
	valeur.custom_minimum_size = Vector2(92.0, 0.0)
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ligne.add_child(valeur)
	var plus := _bouton("+")
	plus.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	plus.custom_minimum_size = Vector2(34.0, 0.0)
	plus.pressed.connect(action.bind(1))
	ligne.add_child(plus)
	_boutons.append(plus)
	return valeur


func _etiquette(texte: String, variation: StringName) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = variation
	return etiquette


func _bouton(texte: String) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return bouton


## Couleur du texte d'une étiquette, changée seulement si elle diffère (chaque changement la redessine).
static func _colorer(etiquette: Label, couleur: Color) -> void:
	if etiquette.get_theme_color("font_color") != couleur:
		etiquette.add_theme_color_override("font_color", couleur)


static func _ecrire(etiquette: Label, texte: String) -> void:
	if etiquette.text != texte:
		etiquette.text = texte
