# ETDEL © 2026 — conning du poste : cap, route et vitesses, giration, barre, régime, position, alertes
#
# Valeurs du dernier état reçu (10 Hz) du navire joué, en unités marines (socle/unites.gd) :
# cap vrai et route fond (degrés), vitesses fond et surface (nœuds), taux de giration (°/min, Bd/Td),
# barre ordonnée et réelle (degrés, indicateur), régime ordonné et réel (tr/min, indicateur),
# position WGS84 en degrés et minutes. Chiffres en police à chasse fixe.
# Alertes publiées par le serveur (À TERRE, HORS ZONE) : pastilles clignotantes, rouge ou orange, à droite du titre
# (0.6.0 : plus de rangée sous la position, le panneau garde sa hauteur ; le bandeau de la carte les répète en grand).
# Les étiquettes ne sont réécrites que si leur texte change (pas de remise en page inutile).
# Plusieurs safrans ou hélices : la jauge montre le premier, le texte les donne tous (« 7,3° Td / 7,1° Td »), une
# seule fois s'ils s'écrivent de même (deux safrans d'un modèle à safran équivalent tournent du même angle).
# Hélices nommées (0.5.0, bi-hélice) : une rangée par ligne d'arbres (« Bd », « Td »), sa jauge, régimes ordonné et
# réel ; propulseurs latéraux : ordre et réel en pour cent du régime maximal (« 30 % Td » : l'étrave poussée vers
# tribord), jauge de −100 à +100 %. Un navire sans hélice nommée ni propulseur garde le conning de la 0.4.0.
# Pas variable (0.6.0) : la case « PAS % » donne par ligne le pas ordonné et réel (en % de P_D_max) et sa jauge, puis
# dessous le régime réel et la puissance absorbée, ou « EN DRAPEAU » (ligne débrayée). Safrans nommés (barres
# séparées) : une rangée par safran dans la case de la barre (jauge, ordre, réelle). J6a (demande d'ETDEL :
# propulseurs d'étrave à commande commune) : une seule case, ordre commun et réel (celui du premier propulseur,
# toujours en service), jauge, et dessous le nombre de propulseurs en service et la poussée réelle totale (somme des
# poussee_max·réel·|réel| des propulseurs, la poussée suivant ordre·|ordre|), en kN, avec son bord.
# Marche arrière (J4) : régimes et pas négatifs en arrière, jauges de regime_min (ou du pas arrière maximal) à
# regime_max (ou 100 %), côté arrière en orange. Pas variable : sous chaque ligne, régime réel et ordonné, puissance et
# mode (manœuvre, combiné). Air de lancement (navire qui le publie) : case « AIR DE LANCEMENT » (pression en bar, jauge
# de 0 à la pression de service, repère de l'alarme, « compresseurs » quand ils tournent ; orange sous l'alarme, rouge
# sous la pression minimale de lancement). Alarmes de la machine (AIR BAS, LANCEMENT REFUSÉ) : pastilles à droite du
# titre comme les alertes, répétées dans le bandeau de la carte (texte_alertes).
# Gîte (J3, 0.9.0) : à droite du taux de giration, « gîte 3,2° Td » au dixième de degré, couleur neutre ; 0,0° pour
# un navire en 3DDL (gîte non publiée). Aucune physique ici : valeur publiée par le serveur.
# Petits fonds (J5, 0.10.0) : case « FOND m », visible quand le serveur publie la sonde (zone à bathymétrie) : sonde
# (hauteur d'eau au milieu) et hauteur sous quille au décimètre, squat au centimètre (0,00 quand il n'est pas publié,
# nul) ; hauteur sous quille en orange sous le seuil d'alarme (seuil_hsq, réglable par --seuil-hsq ; défaut ESTIME
# seuil_hsq_defaut : 10 % du tirant d'eau, au moins 1 m), en rouge négative ; pastilles « SOUS QUILLE » (orange) et
# « ÉCHOUAGE » (rouge, alerte du serveur). Aucune physique ici : valeurs publiées par le serveur. 0.13.2 : le serveur
# publie la sonde à toute profondeur dès que la zone a des fonds (pour le sondeur de J7) ; la case FOND reste
# affichée seulement sous H_T_FOND tirants d'eau (sonde / tirant d'eau de navires), comme jusqu'à la 0.13.1.
# Compact (0.6.0) : polices et marges réduites (poste/habillage.gd), cases serrées ; dans une case à plusieurs rangées
# (safrans, lignes, propulseurs), seule la dernière jauge porte les étiquettes de l'échelle, commune aux rangées.
class_name Conning
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Jauge := preload("res://poste/jauge.gd")
const Commandes := preload("res://poste/commandes.gd")

## Échelle de l'indicateur de giration (°/min) : couvre les girations d'un navire de commerce à la
## barre toute (de l'ordre de 30 °/min pour un VLCC, davantage pour un ferry) ; au-delà, flèche.
const GIRATION_ECHELLE := 60.0
const PERIODE_CLIGNOTEMENT := 0.5      # s, alertes
const LARGEUR_VALEUR_LIGNE := 50.0     # px, régime d'une ligne d'arbres (« 168,4 » en chasse fixe de 15 px)
const LARGEUR_VALEUR_LARGE := 78.0     # px, barre d'un safran ou ordre d'un propulseur (« 35,0° Td », « 100 % Td »)
const SEPARATION := 2                  # px entre deux cases
## px : la grande valeur d'une case (à droite) remonte sous sa légende (à gauche).
const RECOUVREMENT_LEGENDE := 6
const RECOUVREMENT_GIRATION := 6       # px : la jauge de giration (sans consigne) remonte sous la valeur
const ECART_TETE_JAUGE := 2            # px : sous la valeur d'une case à une jauge, le triangle de la consigne
const PASCALS_PAR_BAR := 1e5
## ESTIME (J5, choix de conception, à valider par ETDEL) : seuil d'alarme de la hauteur sous quille, fraction du tirant
## d'eau, avec un plancher en mètres (le plus grand des deux).
const SEUIL_HSQ_FRACTION := 0.10
const SEUIL_HSQ_MIN := 1.0
## 0.13.2 : la case FOND ne s'affiche que sous ce nombre de tirants d'eau (h/T < 4 : seuil des petits fonds du serveur,
## pytheas.serveur.physique.petits_fonds.H_T_PROFOND, où la sonde était seule publiée jusqu'à la 0.13.1).
const H_T_FOND := 4.0

var _titre: Label
var _cap: Label
var _route: Label
var _vitesse_fond: Label
var _vitesse_surface: Label
var _giration: Label
var _gite: Label
var _jauge_giration: Jauge
var _barre_ordonnee: Label
var _barre_reelle: Label
var _jauge_barre: Jauge
var _regime_ordonne: Label
var _regime_reel: Label
var _jauge_regime: Jauge
var _colonne_regime: VBoxContainer
## Par ligne d'arbres : {"rangee", "ordre", "reel" : Label, "jauge"} ; pas variable : aussi {"detail" : Label}.
var _lignes_regime: Array[Dictionary] = []
var _legendes_lignes: Array[Label] = []       # « ordre », « réel » en tête de la case, plusieurs lignes
var _pas_variable := false
var _colonne_barre: VBoxContainer
var _safrans: Array[Dictionary] = []          # par safran nommé : {"rangee", "ordre", "reel" : Label, "jauge"}
var _legendes_safrans: Array[Label] = []
var _cases_propulseurs: Array[PanelContainer] = []
var _propulseurs: Array[Dictionary] = []      # J6a : une case, {"noms", "poussees", "ordre", "reel", "detail", "jauge"}
var _case_position: PanelContainer
var _position: Label
var _alertes: HBoxContainer
var _a_terre: Label
var _hors_zone: Label
var _echouage: Label
var _sous_quille: Label
var _case_fond: PanelContainer
var _sonde: Label
var _hsq: Label
var _squat: Label
var _tirant_eau := NAN
## Seuil d'alarme de la hauteur sous quille (m) ; NAN : seuil_hsq_defaut du tirant d'eau du navire.
var seuil_hsq := NAN
var _air_bas: Label
var _lancement_refuse: Label
var _case_air: PanelContainer
var _air: Label
var _detail_air: Label
var _jauge_air: Jauge
var _description_air: Protocole.AirLancement = null


func _ready() -> void:
	add_theme_constant_override("separation", SEPARATION)
	_titre = _etiquette("CONNING", &"Titre")
	# Un titre de navire long (« Ferry bi-hélice de 100 m (étude de l'université d'Hiroshima) ») est coupé, pas la
	# largeur du panneau élargie ; le titre entier est dans la bulle d'aide.
	_titre.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_titre.mouse_filter = Control.MOUSE_FILTER_PASS
	_titre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_titre.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var tete := HBoxContainer.new()
	tete.add_theme_constant_override("separation", 6)
	add_child(tete)
	tete.add_child(_titre)
	_alertes = HBoxContainer.new()
	_alertes.add_theme_constant_override("separation", 4)
	_alertes.visible = false
	tete.add_child(_alertes)
	_a_terre = _alerte("À TERRE", &"PastilleRouge")
	_hors_zone = _alerte("HORS ZONE", &"PastilleOrange")
	_echouage = _alerte("ÉCHOUAGE", &"PastilleRouge")
	_sous_quille = _alerte("SOUS QUILLE", &"PastilleOrange")
	_air_bas = _alerte("AIR BAS", &"PastilleOrange")
	_lancement_refuse = _alerte("LANCEMENT REFUSÉ", &"PastilleRouge")

	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", SEPARATION)
	grille.add_theme_constant_override("v_separation", SEPARATION)
	add_child(grille)
	_cap = _case(grille, "CAP VRAI")
	_route = _case(grille, "ROUTE FOND")
	_vitesse_fond = _case(grille, "VITESSE FOND")
	_vitesse_surface = _case(grille, "VITESSE SURFACE")

	var giration := _case_large("GIRATION")
	# Pas de consigne de giration : la jauge remonte dans la place de son triangle, sous la rangée de la valeur.
	giration.add_theme_constant_override("separation", -RECOUVREMENT_GIRATION)
	_giration = _valeur(giration, "")
	_gite = _valeur(giration, "gîte")
	_jauge_giration = _jauge(giration)
	_jauge_giration.regler(-GIRATION_ECHELLE, GIRATION_ECHELLE, 10.0, 30.0)

	var barre := _case_large("BARRE")
	barre.add_theme_constant_override("separation", ECART_TETE_JAUGE)
	_colonne_barre = barre
	_barre_ordonnee = _valeur(barre, "ordre")
	_barre_reelle = _valeur(barre, "réelle")
	_jauge_barre = _jauge(barre)

	var regime := _case_large("RÉGIME tr/min")
	regime.add_theme_constant_override("separation", ECART_TETE_JAUGE)
	_colonne_regime = regime
	_regime_ordonne = _valeur(regime, "ordre")
	_regime_reel = _valeur(regime, "réel")
	_jauge_regime = _jauge(regime)
	_jauge_regime.couleur_positive = Habillage.ACCENT
	_jauge_regime.couleur_negative = Habillage.AVERTISSEMENT
	_jauge_regime.regler(0.0, 80.0, 5.0, 10.0)   # échelle d'attente, remplacée par celle du navire

	var air := _case_large("AIR DE LANCEMENT")
	air.add_theme_constant_override("separation", ECART_TETE_JAUGE)
	_case_air = air.get_parent() as PanelContainer
	_detail_air = _etiquette("", &"Legende")
	_detail_air.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	(air.get_child(0) as HBoxContainer).add_child(_detail_air)
	_air = _valeur(air, "")
	_jauge_air = _jauge(air)
	_jauge_air.couleur_positive = Habillage.ACCENT
	_jauge_air.etiquettes = false   # panneau compact : graduations seules (pression écrite à côté)
	_case_air.visible = false

	var fond := _case_large("FOND m")
	_case_fond = fond.get_parent() as PanelContainer
	_sonde = _valeur(fond, "sonde")
	_hsq = _valeur(fond, "sous quille")
	_squat = _valeur(fond, "squat")
	_case_fond.visible = false

	var position := _case_large("POSITION")
	_case_position = position.get_parent() as PanelContainer
	_position = _valeur(position, "")
	effacer()


## Description du navire joué : titre et échelles des indicateurs de barre et de régime.
func afficher_navire(description: Protocole.DescriptionNavire) -> void:
	_ecrire(_titre, "CONNING — " + description.titre.to_upper())
	_tirant_eau = description.d
	_titre.tooltip_text = description.titre
	var barre_max := rad_to_deg(description.barre_max)
	_jauge_barre.regler(-barre_max, barre_max, 5.0, 10.0 if barre_max <= 40.0 else 20.0)
	var regime_max := Unites.tours_par_minute(description.regime_max)
	var regime_min := Unites.tours_par_minute(description.regime_min)
	var etiquette := 10.0 if regime_max <= 120.0 else 50.0
	_jauge_regime.regler(regime_min, maxf(regime_max, regime_min + 1.0), etiquette / 2.0, etiquette)
	_pas_variable = Commandes.a_pas_variable(description)
	_description_air = description.air_lancement
	_case_air.visible = _description_air != null
	if _description_air != null:
		var maximum := _description_air.pression_max / PASCALS_PAR_BAR
		_jauge_air.regler(0.0, maximum, 1.0 if maximum <= 40.0 else 5.0, 5.0 if maximum <= 40.0 else 10.0)
	if _pas_variable:
		var pas_min := 0.0
		for helice in description.helices:
			if not is_nan(helice.pas_min):
				pas_min = minf(pas_min, helice.pas_min)
		_construire_lignes(description, pas_min * 100.0, Protocole.ORDRE_PAS_MAX * 100.0, 10.0, 50.0)
	else:
		_construire_lignes(description, regime_min, maxf(regime_max, regime_min + 1.0), etiquette / 2.0, etiquette)
	_construire_safrans(description, barre_max)
	_construire_propulseurs(description)
	effacer()


## État publié du navire joué.
func afficher_etat(etat: Protocole.EtatNavire) -> void:
	_ecrire(_cap, Unites.texte_cap(etat.cap_vrai))
	_ecrire(_route, Unites.texte_cap(etat.route_fond))
	_ecrire(_vitesse_fond, Unites.texte_vitesse(etat.vitesse_fond))
	_ecrire(_vitesse_surface, Unites.texte_vitesse(etat.vitesse_surface))
	_ecrire(_giration, Unites.texte_giration(etat.r))
	_ecrire(_gite, Unites.texte_gite(etat.gite))
	_jauge_giration.valeur = Unites.degres_par_minute(etat.r)

	_ecrire(_barre_ordonnee, Unites.texte_barre(etat.barre_ordonnee))
	_ecrire(_barre_reelle, _liste(etat.barres, true))
	_jauge_barre.consigne = rad_to_deg(etat.barre_ordonnee)
	_jauge_barre.valeur = rad_to_deg(etat.barres[0]) if not etat.barres.is_empty() else NAN

	_ecrire(_regime_ordonne, Unites.nombre(Unites.tours_par_minute(etat.regime_ordonne), 1))
	_ecrire(_regime_reel, _liste(etat.regimes, false))
	_jauge_regime.consigne = Unites.tours_par_minute(etat.regime_ordonne)
	_jauge_regime.valeur = Unites.tours_par_minute(etat.regimes[0]) if not etat.regimes.is_empty() else NAN
	for i in _lignes_regime.size():
		var ligne := _lignes_regime[i]
		if _pas_variable:
			_afficher_pas(ligne, etat, i)
			continue
		var ordre := etat.regimes_ordonnes[i] if i < etat.regimes_ordonnes.size() else NAN
		var reel := etat.regimes[i] if i < etat.regimes.size() else NAN
		_ecrire(ligne["ordre"], Unites.nombre(Unites.tours_par_minute(ordre), 1))
		_ecrire(ligne["reel"], Unites.nombre(Unites.tours_par_minute(reel), 1))
		(ligne["jauge"] as Jauge).consigne = Unites.tours_par_minute(ordre)
		(ligne["jauge"] as Jauge).valeur = Unites.tours_par_minute(reel)
	for i in _safrans.size():
		var ordre := etat.barres_ordonnees[i] if i < etat.barres_ordonnees.size() else NAN
		var reelle := etat.barres[i] if i < etat.barres.size() else NAN
		_ecrire(_safrans[i]["ordre"], Unites.texte_barre(ordre) if not is_nan(ordre) else "--°")
		_ecrire(_safrans[i]["reel"], Unites.texte_barre(reelle) if not is_nan(reelle) else "--°")
		(_safrans[i]["jauge"] as Jauge).consigne = rad_to_deg(ordre)
		(_safrans[i]["jauge"] as Jauge).valeur = rad_to_deg(reelle)
	for propulseur in _propulseurs:
		var noms: PackedStringArray = propulseur["noms"]
		var premier := etat.propulseur(noms[0])
		var ordre := premier.ordre if premier != null else NAN
		var reel := premier.reel if premier != null else NAN
		_ecrire(propulseur["ordre"], Unites.texte_propulseur(ordre) if not is_nan(ordre) else "--- %")
		_ecrire(propulseur["reel"], Unites.texte_propulseur(reel) if not is_nan(reel) else "--- %")
		(propulseur["jauge"] as Jauge).consigne = ordre * 100.0
		(propulseur["jauge"] as Jauge).valeur = reel * 100.0
		_ecrire(propulseur["detail"], texte_propulseurs(etat, noms, propulseur["poussees"]))

	_ecrire(_position, Unites.texte_position(etat.lat, etat.lon))
	if _description_air != null:
		_afficher_air(etat)

	var niveau := _afficher_fond(etat)

	var a_terre := etat.alertes.has(Protocole.A_TERRE)
	var hors_zone := etat.alertes.has(Protocole.HORS_ZONE)
	var echouage := etat.alertes.has(Protocole.ECHOUAGE)
	var sous_quille := niveau == 1 and not echouage
	var air_bas := etat.alarmes_machine.has(Protocole.AIR_BAS)
	var refuse := etat.alarmes_machine.has(Protocole.LANCEMENT_REFUSE)
	_a_terre.visible = a_terre
	_hors_zone.visible = hors_zone
	_echouage.visible = echouage
	_sous_quille.visible = sous_quille
	_air_bas.visible = air_bas
	_lancement_refuse.visible = refuse
	_alertes.visible = a_terre or hors_zone or echouage or sous_quille or air_bas or refuse


## Case du fond (J5) : rend le niveau d'alarme de la hauteur sous quille (niveau_hsq) ; case masquée en eau profonde
## (sonde non publiée, ou 0.13.2 : à H_T_FOND tirants d'eau ou plus).
func _afficher_fond(etat: Protocole.EtatNavire) -> int:
	if not fond_affiche(etat.sonde, _tirant_eau):
		_case_fond.visible = false
		return 0
	_case_fond.visible = true
	_ecrire(_sonde, Unites.nombre(etat.sonde, 1))
	_ecrire(_hsq, Unites.nombre(etat.hsq, 1))
	_ecrire(_squat, Unites.nombre(0.0 if is_nan(etat.squat) else etat.squat, 2))
	var seuil := seuil_hsq if not is_nan(seuil_hsq) else seuil_hsq_defaut(_tirant_eau)
	var niveau := niveau_hsq(etat.hsq, seuil)
	_colorer(_hsq, [Habillage.TEXTE_FORT, Habillage.AVERTISSEMENT, Habillage.ALERTE][niveau])
	return niveau


## 0.13.2 : vrai si la case FOND s'affiche : sonde publiée et, tirant d'eau connu, sous H_T_FOND tirants d'eau.
static func fond_affiche(sonde: float, tirant_eau: float) -> bool:
	if is_nan(sonde):
		return false
	return is_nan(tirant_eau) or tirant_eau <= 0.0 or sonde < H_T_FOND * tirant_eau


## Seuil d'alarme par défaut de la hauteur sous quille (m) : SEUIL_HSQ_FRACTION du tirant d'eau, au moins
## SEUIL_HSQ_MIN (tirant d'eau inconnu : SEUIL_HSQ_MIN).
static func seuil_hsq_defaut(tirant_eau: float) -> float:
	if is_nan(tirant_eau):
		return SEUIL_HSQ_MIN
	return maxf(SEUIL_HSQ_FRACTION * tirant_eau, SEUIL_HSQ_MIN)


## Niveau d'alarme de la hauteur sous quille : 0 normal (ou inconnue), 1 sous le seuil, 2 négative (échoué).
static func niveau_hsq(hsq: float, seuil: float) -> int:
	if is_nan(hsq):
		return 0
	if hsq < 0.0:
		return 2
	return 1 if hsq < seuil else 0


## Air de lancement : pression (bar), jauge (repère de l'alarme en consigne), compresseurs ; orange sous l'alarme,
## rouge sous la pression minimale de lancement.
func _afficher_air(etat: Protocole.EtatNavire) -> void:
	var pression := etat.pression_air / PASCALS_PAR_BAR
	_ecrire(_air, Unites.nombre(pression, 1) + " bar")
	_jauge_air.valeur = pression
	_jauge_air.consigne = _description_air.pression_alarme / PASCALS_PAR_BAR
	var couleur := Habillage.TEXTE_FORT
	if not is_nan(etat.pression_air) and etat.pression_air < _description_air.pression_alarme:
		couleur = Habillage.ALERTE if etat.pression_air < _description_air.pression_min else Habillage.AVERTISSEMENT
	_colorer(_air, couleur)
	_ecrire(_detail_air, "compresseurs" if etat.compresseurs_air else "")


## Plus d'état : tirets partout, alertes masquées.
func effacer() -> void:
	for etiquette: Label in [_cap, _route]:
		_ecrire(etiquette, "---,-°")
	for etiquette: Label in [_vitesse_fond, _vitesse_surface]:
		_ecrire(etiquette, "--,- nd")
	_ecrire(_giration, "--,- °/min")
	_ecrire(_gite, "--,-°")
	for etiquette: Label in [_barre_ordonnee, _barre_reelle]:
		_ecrire(etiquette, "--°")
	for etiquette: Label in [_regime_ordonne, _regime_reel]:
		_ecrire(etiquette, "--,-")
	_ecrire(_position, "--°--,---'- ---°--,---'-")
	_case_fond.visible = false
	_ecrire(_air, "--,- bar")
	_colorer(_air, Habillage.TEXTE_FORT)
	_ecrire(_detail_air, "")
	for jauge: Jauge in [_jauge_giration, _jauge_barre, _jauge_regime, _jauge_air]:
		jauge.valeur = NAN
		jauge.consigne = NAN
	for ligne in _lignes_regime:
		_ecrire(ligne["ordre"], "---" if _pas_variable else "--,-")
		_ecrire(ligne["reel"], "---" if _pas_variable else "--,-")
		(ligne["jauge"] as Jauge).valeur = NAN
		(ligne["jauge"] as Jauge).consigne = NAN
		if ligne.has("detail"):
			_ecrire(ligne["detail"], "--,- tr/min   --- kW")
			_colorer(ligne["detail"], Habillage.TEXTE_ATTENUE)
	for safran in _safrans:
		_ecrire(safran["ordre"], "--°")
		_ecrire(safran["reel"], "--°")
		(safran["jauge"] as Jauge).valeur = NAN
		(safran["jauge"] as Jauge).consigne = NAN
	for propulseur in _propulseurs:
		_ecrire(propulseur["ordre"], "--- %")
		_ecrire(propulseur["reel"], "--- %")
		_ecrire(propulseur["detail"], "")
		(propulseur["jauge"] as Jauge).valeur = NAN
		(propulseur["jauge"] as Jauge).consigne = NAN
	_alertes.visible = false


## Texte des alertes et des alarmes de la machine présentes, pour le bandeau d'alerte de la carte ("" : aucune).
static func texte_alertes(etat: Protocole.EtatNavire) -> String:
	var textes := PackedStringArray()
	if etat.alertes.has(Protocole.A_TERRE):
		textes.append("À TERRE")
	if etat.alertes.has(Protocole.HORS_ZONE):
		textes.append("HORS ZONE")
	if etat.alertes.has(Protocole.ECHOUAGE):
		textes.append("ÉCHOUAGE")
	for alarme in etat.alarmes_machine:
		textes.append(texte_alarme(alarme))
	return "   ·   ".join(textes)


## Texte d'une alarme de la machine (J4) ; une alarme inconnue (version future du protocole) : son code en majuscules.
static func texte_alarme(alarme: String) -> String:
	match alarme:
		Protocole.AIR_BAS:
			return "AIR BAS"
		Protocole.LANCEMENT_REFUSE:
			return "LANCEMENT REFUSÉ"
	return alarme.replace("_", " ").to_upper()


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


# --- Construction selon le navire --------------------------------------------------------------------

## Hélices nommées (au moins deux), ou pas variable : une rangée par ligne d'arbres dans la case du régime (nom,
## jauge, ordre, réel ; « ordre » et « réel » écrits une fois en tête) ; les valeurs d'ensemble de la 0.4.0 (ordre,
## réels séparés par « / ») et leur jauge sont alors masquées. Pas variable : la case s'intitule « PAS % », chaque
## rangée donne le pas ordonné et réel, et dessous le régime réel et la puissance de la ligne.
func _construire_lignes(description: Protocole.DescriptionNavire, bas: float, haut: float, graduation: float,
		etiquette: float) -> void:
	for ligne in _lignes_regime:
		(ligne["rangee"] as Control).queue_free()
		if ligne.has("detail"):
			(ligne["detail"] as Control).queue_free()
	_lignes_regime.clear()
	for legende in _legendes_lignes:
		legende.queue_free()
	_legendes_lignes.clear()
	var plusieurs := description.helices.size() >= 2 or _pas_variable
	var tete := _colonne_regime.get_child(0) as HBoxContainer
	_ecrire(tete.get_child(0) as Label, "PAS %" if _pas_variable else "RÉGIME tr/min")
	for i in range(1, tete.get_child_count()):
		(tete.get_child(i) as Control).visible = not plusieurs
	_jauge_regime.visible = not plusieurs
	_colonne_regime.add_theme_constant_override("separation", 0 if plusieurs else ECART_TETE_JAUGE)
	if not plusieurs:
		return
	_legendes(tete, ["ordre", "réel"], LARGEUR_VALEUR_LIGNE, _legendes_lignes)
	var noms := PackedStringArray()
	for helice in description.helices:
		noms.append(helice.nom)
	if noms.is_empty():
		noms.append("")
	for nom_helice in noms:
		var ligne := _rangee(_colonne_regime, nom_helice, bas, haut, graduation, etiquette, LARGEUR_VALEUR_LIGNE)
		(ligne["jauge"] as Jauge).couleur_positive = Habillage.ACCENT
		(ligne["jauge"] as Jauge).couleur_negative = Habillage.AVERTISSEMENT
		if _pas_variable:
			var detail := _etiquette("", &"Legende")
			detail.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			_colonne_regime.add_child(detail)
			ligne["detail"] = detail
		_lignes_regime.append(ligne)
	_etiqueter_derniere(_lignes_regime)


## Safrans nommés (au moins deux, barres séparées) : une rangée par safran dans la case de la barre (nom, jauge de
## ±barre_max, ordre, réelle) ; les valeurs d'ensemble et leur jauge sont alors masquées.
func _construire_safrans(description: Protocole.DescriptionNavire, barre_max: float) -> void:
	for safran in _safrans:
		(safran["rangee"] as Control).queue_free()
	_safrans.clear()
	for legende in _legendes_safrans:
		legende.queue_free()
	_legendes_safrans.clear()
	var plusieurs := description.safrans.size() >= 2
	var tete := _colonne_barre.get_child(0) as HBoxContainer
	for i in range(1, tete.get_child_count()):
		(tete.get_child(i) as Control).visible = not plusieurs
	_jauge_barre.visible = not plusieurs
	_colonne_barre.add_theme_constant_override("separation", 0 if plusieurs else ECART_TETE_JAUGE)
	if not plusieurs:
		return
	_legendes(tete, ["ordre", "réelle"], LARGEUR_VALEUR_LARGE, _legendes_safrans)
	for safran in description.safrans:
		_safrans.append(_rangee(_colonne_barre, safran.nom, -barre_max, barre_max, 5.0,
				10.0 if barre_max <= 40.0 else 20.0, LARGEUR_VALEUR_LARGE))
	_etiqueter_derniere(_safrans)


## Propulseurs latéraux (J6a : commande commune), entre le régime et la position : une case, ordre commun, réel,
## jauge de −100 à +100 %, et dessous le nombre en service et la poussée réelle totale.
func _construire_propulseurs(description: Protocole.DescriptionNavire) -> void:
	for boite in _cases_propulseurs:
		boite.queue_free()
	_cases_propulseurs.clear()
	_propulseurs.clear()
	if description.propulseurs.is_empty():
		return
	var plusieurs := description.propulseurs.size() > 1
	var tous_d_etrave := true
	var noms := PackedStringArray()
	var poussees := PackedFloat64Array()
	for propulseur in description.propulseurs:
		tous_d_etrave = tous_d_etrave and propulseur.x > 0.0
		noms.append(propulseur.nom)
		poussees.append(propulseur.poussee_max)
	var titre := ("PROPULSEURS D'ÉTRAVE" if tous_d_etrave else "PROPULSEURS") if plusieurs \
			else "PROPULSEUR " + Commandes.nom_propulseur(description.propulseurs[0].nom).to_upper()
	var colonne := _case_large(titre)
	colonne.add_theme_constant_override("separation", ECART_TETE_JAUGE)
	var boite := colonne.get_parent() as PanelContainer
	move_child(boite, _case_position.get_index())
	_cases_propulseurs.append(boite)
	var ordre := _valeur(colonne, "ordre")
	var reel := _valeur(colonne, "réel")
	var jauge := _jauge(colonne)
	jauge.regler(-100.0, 100.0, 10.0, 50.0)
	var detail := _etiquette("", &"Legende")
	colonne.add_child(detail)
	_propulseurs.append({"noms": noms, "poussees": poussees, "ordre": ordre, "reel": reel, "jauge": jauge,
			"detail": detail})


## J6a : « 2 en service sur 3 — poussée 310 kN Td » ; un seul propulseur : « 1 en service — poussée … ». Poussée
## réelle : somme des poussee_max·réel·|réel| (N), bord de l'étrave poussée.
static func texte_propulseurs(etat: Protocole.EtatNavire, noms: PackedStringArray, poussees: PackedFloat64Array) -> String:
	var total := 0.0
	for i in noms.size():
		var publie := etat.propulseur(noms[i])
		if publie != null:
			total += poussees[i] * publie.reel * absf(publie.reel)
	var en_service := etat.en_service if etat.en_service >= 1 else noms.size()
	var texte := "%d en service" % en_service + (" sur %d" % noms.size() if noms.size() > 1 else "")
	var kilonewtons := absf(total) / 1000.0
	var bord := "" if kilonewtons < 0.5 else (" Td" if total > 0.0 else " Bd")
	return "%s — poussée %s kN%s" % [texte, Unites.nombre(kilonewtons, 0), bord]


## Pas ordonné et réel d'une ligne (en % de P_D_max), puis régime réel et ordonné, puissance et mode, ou « EN DRAPEAU ».
func _afficher_pas(ligne: Dictionary, etat: Protocole.EtatNavire, i: int) -> void:
	var ordre := etat.pas_ordonnes[i] if i < etat.pas_ordonnes.size() else NAN
	var reel := etat.pas[i] if i < etat.pas.size() else NAN
	_ecrire(ligne["ordre"], Unites.pour_cent(ordre))
	_ecrire(ligne["reel"], Unites.pour_cent(reel))
	(ligne["jauge"] as Jauge).consigne = ordre * 100.0
	(ligne["jauge"] as Jauge).valeur = reel * 100.0
	var regime := etat.regimes[i] if i < etat.regimes.size() else NAN
	var regime_ordonne := etat.regimes_ordonnes[i] if i < etat.regimes_ordonnes.size() else NAN
	var puissance := etat.puissances[i] if i < etat.puissances.size() else NAN
	var texte := Unites.texte_regime(regime)
	if not is_nan(regime_ordonne) and absf(Unites.tours_par_minute(regime_ordonne - regime)) >= 0.05:
		texte += " (ordre %s)" % Unites.nombre(Unites.tours_par_minute(regime_ordonne), 1)
	texte += "   " + Unites.texte_puissance(puissance)
	if i < etat.modes.size():
		texte += "   " + ("combiné" if Commandes.mode_de(etat.modes[i]) == Protocole.MODE_COMBINE else "manœuvre")
	var en_drapeau := i < etat.drapeaux.size() and etat.drapeaux[i]
	_ecrire(ligne["detail"], ("EN DRAPEAU (débrayée)   " if en_drapeau else "") + texte)
	_colorer(ligne["detail"], Habillage.AVERTISSEMENT if en_drapeau else Habillage.TEXTE_ATTENUE)


## Rangée d'une pièce nommée dans une case : nom (Bd, Td colorés), jauge, ordre, réel ; rend
## {"rangee", "ordre", "reel" : Label, "jauge"}.
func _rangee(colonne: VBoxContainer, nom_piece: String, bas: float, haut: float, graduation: float,
		etiquette: float, largeur: float) -> Dictionary:
	var rangee := HBoxContainer.new()
	rangee.add_theme_constant_override("separation", 6)
	colonne.add_child(rangee)
	var nom := _etiquette(Commandes.nom_ligne(nom_piece) if not nom_piece.is_empty() else "", &"Legende")
	nom.custom_minimum_size = Vector2(22.0, 0.0)
	nom.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	if nom_piece == "babord" or nom_piece == "tribord":
		nom.add_theme_color_override("font_color", Habillage.BABORD if nom_piece == "babord" else Habillage.TRIBORD)
	rangee.add_child(nom)
	var jauge := Jauge.new()
	jauge.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	jauge.regler(bas, haut, graduation, etiquette)
	jauge.etiquettes = false
	rangee.add_child(jauge)
	var ordre := _petite_valeur(rangee, largeur)
	var reel := _petite_valeur(rangee, largeur)
	return {"rangee": rangee, "ordre": ordre, "reel": reel, "jauge": jauge}


## Rangées d'une case (même échelle) : étiquettes de l'échelle sur la dernière jauge seulement.
static func _etiqueter_derniere(rangees: Array[Dictionary]) -> void:
	for i in rangees.size():
		(rangees[i]["jauge"] as Jauge).etiquettes = i == rangees.size() - 1


## Légendes « ordre », « réel » ajoutées à la tête d'une case, alignées sur les valeurs des rangées.
func _legendes(tete: HBoxContainer, textes: Array, largeur: float, gardees: Array) -> void:
	for texte: String in textes:
		var petite := _etiquette(texte, &"Legende")
		petite.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		petite.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		petite.custom_minimum_size = Vector2(largeur, 0.0)
		tete.add_child(petite)
		gardees.append(petite)


## Valeur d'une rangée de ligne d'arbres, alignée sous sa légende de tête.
func _petite_valeur(rangee: HBoxContainer, largeur := LARGEUR_VALEUR_LIGNE) -> Label:
	var valeur := _etiquette("", &"ValeurMoyenne")
	valeur.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	valeur.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	valeur.custom_minimum_size = Vector2(largeur, 0.0)
	rangee.add_child(valeur)
	return valeur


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
	colonne.add_theme_constant_override("separation", -RECOUVREMENT_LEGENDE)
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


func _alerte(texte: String, variation: StringName) -> Label:
	var pastille := _etiquette(texte, variation)
	pastille.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_alertes.add_child(pastille)
	return pastille


# --- Aides -----------------------------------------------------------------------------------------

static func _ecrire(etiquette: Label, texte: String) -> void:
	if etiquette.text != texte:
		etiquette.text = texte


## Barres (rad, « 7,3° Td ») de chaque safran, ou régimes (tr/s, affichés en tr/min) de chaque hélice,
## séparés par « / », chaque texte une fois (« 7,3° Td » pour deux safrans au même angle) ; tirets s'il n'y en a
## aucun.
static func _liste(valeurs: PackedFloat64Array, barres: bool) -> String:
	if valeurs.is_empty():
		return "---"
	var textes := PackedStringArray()
	for valeur in valeurs:
		var texte := Unites.texte_barre(valeur) if barres else Unites.nombre(Unites.tours_par_minute(valeur), 1)
		if textes.is_empty() or not textes.has(texte):
			textes.append(texte)
	return " / ".join(textes) if textes.size() > 1 else textes[0]


## Couleur du texte d'une étiquette, changée seulement si elle diffère (chaque changement la redessine).
static func _colorer(etiquette: Label, couleur: Color) -> void:
	if etiquette.get_theme_color("font_color") != couleur:
		etiquette.add_theme_color_override("font_color", couleur)
