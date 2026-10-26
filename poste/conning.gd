# ETDEL © 2026 — conning du poste : cap, route et vitesses, giration, barre, régime, position, alertes
#
# Valeurs du dernier état reçu (10 Hz) du navire joué, en unités marines (socle/unites.gd) :
# cap vrai et route fond (degrés), vitesses fond et surface (nœuds), taux de giration (°/min, Bd/Td),
# barre ordonnée et réelle (degrés, indicateur), régime ordonné et réel (tr/min, indicateur),
# position WGS84 en degrés et minutes. Chiffres en police à chasse fixe.
# Alertes publiées par le serveur (À TERRE, HORS ZONE) : bandeau clignotant, rouge ou orange.
# Les étiquettes ne sont réécrites que si leur texte change (pas de remise en page inutile).
# Plusieurs safrans ou hélices : la jauge montre le premier, le texte les donne tous (« 7,3° Td / 7,1° Td »).
class_name Conning
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Jauge := preload("res://poste/jauge.gd")

## Échelle de l'indicateur de giration (°/min) : couvre les girations d'un navire de commerce à la
## barre toute (de l'ordre de 30 °/min pour un VLCC, davantage pour un ferry) ; au-delà, flèche.
const GIRATION_ECHELLE := 60.0
const PERIODE_CLIGNOTEMENT := 0.5      # s, alertes

var _titre: Label
var _cap: Label
var _route: Label
var _vitesse_fond: Label
var _vitesse_surface: Label
var _giration: Label
var _jauge_giration: Jauge
var _barre_ordonnee: Label
var _barre_reelle: Label
var _jauge_barre: Jauge
var _regime_ordonne: Label
var _regime_reel: Label
var _jauge_regime: Jauge
var _position: Label
var _alertes: HBoxContainer
var _a_terre: PanelContainer
var _hors_zone: PanelContainer


func _ready() -> void:
	add_theme_constant_override("separation", 5)
	_titre = _etiquette("CONNING", &"Titre")
	add_child(_titre)

	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", 5)
	grille.add_theme_constant_override("v_separation", 5)
	add_child(grille)
	_cap = _case(grille, "CAP VRAI")
	_route = _case(grille, "ROUTE FOND")
	_vitesse_fond = _case(grille, "VITESSE FOND")
	_vitesse_surface = _case(grille, "VITESSE SURFACE")

	var giration := _case_large("GIRATION")
	_giration = _valeur(giration, "")
	_jauge_giration = _jauge(giration)
	_jauge_giration.regler(-GIRATION_ECHELLE, GIRATION_ECHELLE, 10.0, 30.0)

	var barre := _case_large("BARRE")
	_barre_ordonnee = _valeur(barre, "ordre")
	_barre_reelle = _valeur(barre, "réelle")
	_jauge_barre = _jauge(barre)

	var regime := _case_large("RÉGIME tr/min")
	_regime_ordonne = _valeur(regime, "ordre")
	_regime_reel = _valeur(regime, "réel")
	_jauge_regime = _jauge(regime)
	_jauge_regime.couleur_positive = Habillage.ACCENT
	_jauge_regime.regler(0.0, 80.0, 5.0, 10.0)   # échelle d'attente, remplacée par celle du navire

	_position = _valeur(_case_large("POSITION"), "")

	_alertes = HBoxContainer.new()
	_alertes.add_theme_constant_override("separation", 5)
	_alertes.visible = false
	add_child(_alertes)
	_a_terre = _alerte("À TERRE", &"AlerteRouge", &"AlerteTexte")
	_hors_zone = _alerte("HORS ZONE", &"AlerteOrange", &"AlerteTexteSombre")
	effacer()


## Description du navire joué : titre et échelles des indicateurs de barre et de régime.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_ecrire(_titre, "CONNING — " + description.titre.to_upper())
	var barre_max := rad_to_deg(description.barre_max)
	_jauge_barre.regler(-barre_max, barre_max, 5.0, 10.0 if barre_max <= 40.0 else 20.0)
	var regime_max := Unites.tours_par_minute(description.regime_max)
	var regime_min := Unites.tours_par_minute(description.regime_min)
	var etiquette := 10.0 if regime_max <= 120.0 else 50.0
	_jauge_regime.regler(regime_min, maxf(regime_max, regime_min + 1.0), etiquette / 2.0, etiquette)


## État publié du navire joué.
func afficher_etat(etat: Protocole.EtatNavire) -> void:
	_ecrire(_cap, Unites.texte_cap(etat.cap_vrai))
	_ecrire(_route, Unites.texte_cap(etat.route_fond))
	_ecrire(_vitesse_fond, Unites.texte_vitesse(etat.vitesse_fond))
	_ecrire(_vitesse_surface, Unites.texte_vitesse(etat.vitesse_surface))
	_ecrire(_giration, Unites.texte_giration(etat.r))
	_jauge_giration.valeur = Unites.degres_par_minute(etat.r)

	_ecrire(_barre_ordonnee, Unites.texte_barre(etat.barre_ordonnee))
	_ecrire(_barre_reelle, _liste(etat.barres, true))
	_jauge_barre.consigne = rad_to_deg(etat.barre_ordonnee)
	_jauge_barre.valeur = rad_to_deg(etat.barres[0]) if not etat.barres.is_empty() else NAN

	_ecrire(_regime_ordonne, Unites.nombre(Unites.tours_par_minute(etat.regime_ordonne), 1))
	_ecrire(_regime_reel, _liste(etat.regimes, false))
	_jauge_regime.consigne = Unites.tours_par_minute(etat.regime_ordonne)
	_jauge_regime.valeur = Unites.tours_par_minute(etat.regimes[0]) if not etat.regimes.is_empty() else NAN

	_ecrire(_position, Unites.texte_position(etat.lat, etat.lon))

	var a_terre := etat.alertes.has(Protocole.A_TERRE)
	var hors_zone := etat.alertes.has(Protocole.HORS_ZONE)
	_a_terre.visible = a_terre
	_hors_zone.visible = hors_zone
	_alertes.visible = a_terre or hors_zone


## Plus d'état : tirets partout, alertes masquées.
func effacer() -> void:
	for etiquette: Label in [_cap, _route]:
		_ecrire(etiquette, "---,-°")
	for etiquette: Label in [_vitesse_fond, _vitesse_surface]:
		_ecrire(etiquette, "--,- nd")
	_ecrire(_giration, "--,- °/min")
	for etiquette: Label in [_barre_ordonnee, _barre_reelle]:
		_ecrire(etiquette, "--,-°")
	for etiquette: Label in [_regime_ordonne, _regime_reel]:
		_ecrire(etiquette, "--,-")
	_ecrire(_position, "--°--,---'- ---°--,---'-")
	for jauge: Jauge in [_jauge_giration, _jauge_barre, _jauge_regime]:
		jauge.valeur = NAN
		jauge.consigne = NAN
	_alertes.visible = false


## Texte des alertes présentes, pour le bandeau d'alerte de la carte ("" : aucune).
static func texte_alertes(etat: Protocole.EtatNavire) -> String:
	var textes := PackedStringArray()
	if etat.alertes.has(Protocole.A_TERRE):
		textes.append("À TERRE")
	if etat.alertes.has(Protocole.HORS_ZONE):
		textes.append("HORS ZONE")
	return "   ·   ".join(textes)


## Opacité des alertes à cet instant : clignotement de période 2 × PERIODE_CLIGNOTEMENT, en phase sur
## le conning et sur le bandeau d'alerte de la carte.
static func opacite_alertes() -> float:
	var allume := fmod(Time.get_ticks_msec() / 1000.0, 2.0 * PERIODE_CLIGNOTEMENT) < PERIODE_CLIGNOTEMENT
	return 1.0 if allume else 0.45


func _process(_delta: float) -> void:
	if not _alertes.visible:
		return
	var opacite := opacite_alertes()
	if _alertes.modulate.a != opacite:
		_alertes.modulate.a = opacite


# --- Construction --------------------------------------------------------------------------------

func _etiquette(texte: String, variation: StringName) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = variation
	return etiquette


## Case à grande valeur dans la grille ; rend l'étiquette de la valeur.
func _case(grille: GridContainer, legende: String) -> Label:
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	boite.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grille.add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", -2)
	boite.add_child(colonne)
	colonne.add_child(_etiquette(legende, &"Legende"))
	var valeur := _etiquette("", &"Valeur")
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	colonne.add_child(valeur)
	return valeur


## Case sur toute la largeur, dont la première ligne porte la légende puis les valeurs ; rend sa colonne.
func _case_large(legende: String) -> VBoxContainer:
	var boite := PanelContainer.new()
	boite.theme_type_variation = &"Case"
	add_child(boite)
	var colonne := VBoxContainer.new()
	colonne.add_theme_constant_override("separation", 0)
	boite.add_child(colonne)
	var tete := HBoxContainer.new()
	tete.add_theme_constant_override("separation", 6)
	colonne.add_child(tete)
	var titre := _etiquette(legende, &"Legende")
	titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	titre.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	tete.add_child(titre)
	return colonne


## Valeur ajoutée à droite de la première ligne d'une case large, précédée d'une petite légende.
func _valeur(colonne: VBoxContainer, legende: String) -> Label:
	var tete := colonne.get_child(0) as HBoxContainer
	if not legende.is_empty():
		var petite := _etiquette(legende, &"Legende")
		petite.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		tete.add_child(petite)
	var valeur := _etiquette("", &"ValeurMoyenne")
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	tete.add_child(valeur)
	return valeur


func _jauge(colonne: VBoxContainer) -> Jauge:
	var jauge := Jauge.new()
	colonne.add_child(jauge)
	return jauge


func _alerte(texte: String, panneau: StringName, variation: StringName) -> PanelContainer:
	var boite := PanelContainer.new()
	boite.theme_type_variation = panneau
	boite.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var etiquette := _etiquette(texte, variation)
	etiquette.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	boite.add_child(etiquette)
	_alertes.add_child(boite)
	return boite


# --- Aides -----------------------------------------------------------------------------------------

static func _ecrire(etiquette: Label, texte: String) -> void:
	if etiquette.text != texte:
		etiquette.text = texte


## Barres (rad, « 7,3° Td ») de chaque safran, ou régimes (tr/s, affichés en tr/min) de chaque hélice,
## séparés par « / » ; tirets s'il n'y en a aucun.
static func _liste(valeurs: PackedFloat64Array, barres: bool) -> String:
	if valeurs.is_empty():
		return "---"
	var textes := PackedStringArray()
	for valeur in valeurs:
		textes.append(Unites.texte_barre(valeur) if barres else Unites.nombre(Unites.tours_par_minute(valeur), 1))
	return " / ".join(textes)
