# ETDEL © 2026 — configurateur des cabines du poste instructeur (J9b, 0.17.0, idée d'ETDEL du 30/10/2026) : écrans
# annoncés, plan de la cabine vu de dessus, places et rôles, instruments en service, bascule, configurations enregistrées
#
# Onglet « Cabines » du poste instructeur. À gauche, les écrans annoncés (message cabines) par cabine et par PC (grand
# numéro, écran, résolution, taille, application, place, mode, absent), puis les écrans non attribués (glisser sur le
# plan, ou « Placer ») et la bascule de tous les écrans. Au centre, la cabine choisie : plan vu de dessus
# (plan_cabine.gd : œil, écrans, arc vu de l'œil de chaque écran de vue ; glisser, poignée ou molette, clic qui fait
# clignoter le numéro sur le vrai écran), hauteur de l'œil, « Raccorder les vues », bascule de la cabine, avertissement
# de la cabine. À droite, la place choisie (nom lisible, écran, rôle : vue 3D, vue et conning, onglets au choix, conning
# complet, ECDIS, radar ; pose debout ou à plat sur le pupitre (0.18.0, jamais à plat pour un écran de vue) ; distance
# à l'œil, orientation, taille de l'image, bord bas (hauteur du plan pour un écran à plat) ; identifier, retirer l'écran,
# supprimer la place, basculer l'écran ; 0.31.0 : GPS et gyro montrés, 1 ou 2, pour une place qui montre un GPS ou un
# cap), les instruments en service de la cabine, les configurations enregistrées
# (enregistrer, charger, renommer, supprimer, exporter, importer).
# Python calcule, Godot affiche : chaque geste modifie une copie de travail de la disposition, envoyée en entier au
# serveur à la fin du geste (action disposer) ; le message cabines qui suit fait foi (vues des écrans calculées par le
# serveur) et remplace la copie de travail ; un refus du serveur la ramène à son dernier état.
# Monde chargé (exercice lancé : salle.en_cours), la disposition est figée : disposer, charger et basculer ne sont
# plus proposés, le serveur les refuse ; identifier, enregistrer, renommer, supprimer, exporter et importer restent.
# Cabines créées par leur nom (« Nouvelle cabine », Créer : disposition vide envoyée au serveur) ; un clic droit sur un
# écran du plan propose de le retirer ou de supprimer sa place ; magnétisme réglable entre bords d'écrans (plan_cabine).
# Retirer un écran garde sa place (vide, réglages gardés : un écran déposé dessus les reprend) ; « Supprimer la place »
# la retire de la cabine.
extends HBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const ClientPytheas := preload("res://reseau/client_pytheas.gd")
const Habillage := preload("res://poste/habillage.gd")
const Modele := preload("res://instructeur/configurateur/modele_cabine.gd")
const PlanCabine := preload("res://instructeur/configurateur/plan_cabine.gd")

## Avertissements des cabines changés (Modele.avertissements).
signal avertissements_changes(avertissements: Array)

const MAGNETISME_DEFAUT := 5.0     # cm : écart sous lequel deux bords d'écrans se joignent (ESTIME, choix d'affichage)
const LARGEUR_LISTE := 320.0
const LARGEUR_PLACE := 330.0
const DUREE_MESSAGE := 6.0

var client: ClientPytheas
## Instruments en service appliqués au navire de la cabine pendant la préparation (poste instructeur : message
## preparation) : func(cabine: String, instruments: Array) -> int (id, ou −1).
var appliquer_instruments := Callable()
var etat := {}                     # dernier message cabines (forme canonique)
var salle: Protocole.Salle = null
const CABINE_NEUVE := "Cabine 1"        # cabine proposée sur un serveur neuf
var cabine := CABINE_NEUVE
var disposition := {}              # copie de travail de la cabine choisie
var choisi := -1                   # rang de la place choisie
var plan: PlanCabine

var _ids := {}                     # id d'un message envoyé → action
var _maj := false                  # remplissage des contrôles : leurs signaux n'envoient rien
var _fin_message_ms := 0
var _signature_listes := ""
var _avertissements: Array[Dictionary] = []
var _gestes_figes: Array[Control] = []   # contrôles inactifs pendant que la disposition est figée
var _mention_figee: Label

var _liste_ecrans: VBoxContainer
var _liste_libres: VBoxContainer
var _cabines: OptionButton
var _nouvelle_cabine: LineEdit
var _menu_place: PopupMenu
var _hauteur_oeil: SpinBox
var _avertissement: Label
var _message: Label
var _titre_place: Label
var _nom_place: LineEdit
var _ecran_place: Label
var _choix_role: OptionButton
var _pose: OptionButton
var _ecrans_joints: LineEdit          # 0.31.0 : écrans de Windows couverts en plus par la fenêtre (numéros affichés)
var _son: CheckBox                    # 0.31.0 : sortie son de la cabine
var _sens: OptionButton               # 0.31.0 : écran en paysage ou en portrait
var _plein_ecran: CheckBox            # 0.31.0 : fenêtre de la place en plein écran
var _gps: OptionButton                # 0.31.0 : GPS montré par la place (Protocole.NUMEROS_CAPTEUR)
var _gyro: OptionButton               # 0.31.0 : gyro montré par la place
var _lignes_capteurs: Array[Control] = []   # légendes et choix GPS, gyro (places qui montrent un GPS ou un cap)
var _confirmation_suppression: ConfirmationDialog
var _onglets: HFlowContainer
var _cases_onglets := {}
var _distance: SpinBox
var _orientation: SpinBox
var _largeur: SpinBox
var _hauteur: SpinBox
var _bas: SpinBox
var _image_hauteur: SpinBox           # écran de vue : hauteur d'image utile (%) et sa place
var _image_position: OptionButton
var _lignes_image: Array[Control] = []
var _legende_hauteur: Label
var _legende_bas: Label
var _boutons_place: Array[Control] = []
var _details_place: Array[Control] = []   # contrôles de la place, cachés sans place choisie
var _cases_instruments := {}
var _nom_configuration: LineEdit
var _remplacer: CheckBox
var _toutes: CheckBox
var _configurations: ItemList
var _noms_configurations: Array[String] = []
var _archive: Label
var _archives: OptionButton
var _remplacer_import: CheckBox


func _ready() -> void:
	add_theme_constant_override("separation", 0)
	_construire()
	disposition = Modele.disposition_vide()
	_rafraichir()


func _process(_delta: float) -> void:
	if _message != null and _message.visible and Time.get_ticks_msec() > _fin_message_ms:
		_message.visible = false


## Branche le configurateur sur le client du poste instructeur.
func brancher(c: ClientPytheas) -> void:
	client = c
	client.cabines_recues.connect(recevoir_cabines)
	client.salle_recue.connect(func(s: Protocole.Salle) -> void:
		salle = s
		_rafraichir())                    # la disposition se fige et se libère avec l'exercice
	client.accuse_recu.connect(_sur_accuse)
	client.erreur_recue.connect(_sur_erreur)


# --- Messages du serveur -----------------------------------------------------------------------------------

## État des écrans et des cabines reçu : il fait foi (copie de travail remplacée, sauf pendant un geste du plan).
func recevoir_cabines(nouvel: Dictionary) -> void:
	etat = nouvel
	# Poste ouvert sur un serveur qui n'a pas « Cabine 1 » (renommée ou supprimée) : sa première cabine.
	var cabines: Array = etat.get("cabines", [])
	if cabine == CABINE_NEUVE and not cabines.is_empty() \
			and not cabines.any(func(c: Dictionary) -> bool: return str(c["cabine"]) == cabine):
		var noms := cabines.map(func(c: Dictionary) -> String: return str(c["cabine"]))
		noms.sort()
		cabine = str(noms[0])
		choisi = -1
	if plan == null or not plan.geste_en_cours():
		_reprendre_disposition()
	_rafraichir()


func _reprendre_disposition() -> void:
	disposition = Modele.disposition_de(etat, cabine)
	if choisi >= (disposition["places"] as Array).size():
		choisi = -1


func _sur_accuse(accuse: Protocole.Accuse) -> void:
	if not _ids.has(accuse.id):
		return
	var action := str(_ids[accuse.id])
	_ids.erase(accuse.id)
	match action:
		"enregistrer":
			montrer_message("Configuration enregistrée")
		"charger":
			montrer_message("Configuration chargée")
		"importer":
			montrer_message("Configurations importées")


func _sur_erreur(erreur: Protocole.ErreurServeur) -> void:
	if not _ids.has(erreur.id):
		return
	var action := str(_ids[erreur.id])
	_ids.erase(erreur.id)
	if action == "disposer":
		_reprendre_disposition()           # la disposition du serveur fait foi
		_rafraichir()
	montrer_message("Refusé : " + erreur.message, true)


func montrer_message(texte: String, alerte := false) -> void:
	if _message == null:
		return
	_message.text = "  %s  " % texte
	_message.theme_type_variation = &"PastilleRouge" if alerte else &"Badge"
	_message.visible = true
	_fin_message_ms = Time.get_ticks_msec() + roundi(DUREE_MESSAGE * 1000.0)


# --- Actions (envoyées au serveur) -------------------------------------------------------------------------

func _envoyer(action: String, champs := {}) -> int:
	if client == null:
		return -1
	# Geste fini après le chargement du monde (glisser, molette commencés avant) : rien n'est envoyé, copie reprise.
	if disposition_figee() and action in ["disposer", "charger", "basculer", "renommer_cabine", "supprimer_cabine"]:
		if action == "disposer":
			_reprendre_disposition()
			_rafraichir()
		montrer_message("Disposition figée : monde chargé (exercice lancé)", true)
		return -1
	var id := client.configurateur(action, champs)
	if id >= 0:
		_ids[id] = action
		print("INSTRUCTEUR configurateur : %s (id %d)%s" % [action, id,
				"" if not champs.has("cabine") else " " + str(champs["cabine"])])
	return id


## Type de navire de la cabine choisie (message cabines ; "" si elle n'a pas de navire).
func type_navire() -> String:
	return str(Modele.cabine_etat(etat, cabine).get("type_navire", ""))


## Vrai pendant que le monde est chargé (exercice lancé, en pause ou non) : la disposition des cabines est figée, le
## serveur refuse disposer, charger et basculer jusqu'à l'arrêt de l'exercice.
func disposition_figee() -> bool:
	return salle != null and salle.en_cours()


## Envoie la copie de travail de la cabine choisie (action disposer) ; rend l'id, ou −1.
func envoyer_disposition() -> int:
	if Modele.vues_trop_ouvertes(disposition) > Modele.vues_trop_ouvertes(Modele.disposition_de(etat, cabine)):
		_reprendre_disposition()
		_rafraichir()
		montrer_message("Refusé : écran de vue vu à plus de 60° de sa normale (l'éloigner ou le réduire)", true)
		return -1
	return _envoyer("disposer", {"cabine": cabine, "disposition": Modele.pour_envoi(disposition, type_navire())})


## Attribue l'écran `ident` à la cabine choisie, en `position` (m, plan de la cabine ; NAN : position proposée) ;
## déposé sur une place, il en reprend les réglages. Rend l'id du message, ou −1.
func attribuer_ecran(ident: String, position := Vector2(NAN, NAN)) -> int:
	var ecran: Dictionary = Modele.ecrans_par_ident(etat).get(ident, {})
	if ecran.is_empty():
		return -1
	if is_nan(position.x):
		position = Modele.position_libre(disposition, ecran)
	var rang := Modele.attribuer(disposition, ecran, position)
	if rang < 0:
		montrer_message("Au plus %d places par cabine" % Protocole.PLACES_MAX, true)
		return -1
	choisi = rang
	_rafraichir()
	return envoyer_disposition()


## Retire l'écran de la place choisie (la place reste, vide).
func retirer_ecran() -> int:
	if not Modele.retirer_ecran(disposition, choisi):
		return -1
	_rafraichir()
	return envoyer_disposition()


## Supprime la place choisie.
func supprimer_place() -> int:
	if not Modele.supprimer_place(disposition, choisi):
		return -1
	choisi = -1
	_rafraichir()
	return envoyer_disposition()


## « Raccorder les vues » : écrans de vue jointifs autour de l'œil, à leur distance.
func raccorder_vues() -> int:
	if Modele.raccorder(disposition) == 0:
		return -1
	_rafraichir()
	return envoyer_disposition()


## Fait clignoter le grand numéro de l'écran `ident` sur le vrai écran.
func identifier(ident: String) -> int:
	if ident.is_empty():
		return -1
	return _envoyer("identifier", {"ident": ident})


## Oublie l'écran `ident`, absent et non attribué (ETDEL, 14/11/2026).
func supprimer_ecran(ident: String) -> int:
	return _envoyer("supprimer_ecran", {"ident": ident})


## Bascule en `mode` (Protocole.MODES_ECRAN) l'écran `ident`, sinon la cabine `nom_cabine`, sinon tous les écrans.
func basculer(mode: String, nom_cabine := "", ident := "") -> int:
	var champs := {"mode": mode}
	if not ident.is_empty():
		champs["ident"] = ident
	elif not nom_cabine.is_empty():
		champs["cabine"] = nom_cabine
	return _envoyer("basculer", champs)


## Rôles de la place choisie depuis le choix de la liste et les onglets cochés.
func regler_roles(choix: String, onglets: Array) -> int:
	var place := place_choisie()
	if place.is_empty():
		return -1
	var anciens := str(place.get("roles", ""))
	var roles := Modele.roles_depuis(choix, onglets)
	if roles == anciens:
		return -1
	place["roles"] = roles
	if Modele.est_vue(roles) and not Modele.est_vue(anciens):
		Modele.devenir_vue(disposition, place)
	_rafraichir()
	return envoyer_disposition()


## Réglage d'un champ de la place choisie : "nom", "distance" (m), "orientation" (degrés), "largeur", "hauteur",
## "bas" (m), "ecrans" (numéros affichés), "son", "portrait", "plein_ecran" (booléens), "gps", "gyro"
## (Protocole.NUMEROS_CAPTEUR).
func regler_place(champ: String, valeur: Variant) -> int:
	var place := place_choisie()
	if place.is_empty():
		return -1
	var oeil := Modele.position_oeil(disposition)
	match champ:
		"nom":
			var nom := str(valeur).strip_edges().left(Modele.LONGUEUR_NOM)
			if nom.is_empty() or nom == str(place.get("nom", "")):
				return -1
			place["nom"] = nom
		"distance":
			Modele.regler_distance(place, oeil, float(valeur))
		"orientation":
			place["orientation"] = atan2(sin(deg_to_rad(float(valeur))), cos(deg_to_rad(float(valeur))))
		"largeur", "hauteur", "bas":
			place[champ] = float(valeur)
		"ecrans":
			var ecrans := Modele.lire_ecrans_joints(str(valeur))
			if ecrans == place.get("ecrans", []):
				return -1
			place["ecrans"] = ecrans
		"son":
			for autre: Dictionary in disposition["places"]:      # une seule sortie son par cabine
				autre["son"] = false
			place["son"] = bool(valeur)
		"portrait":
			if bool(valeur) == bool(place.get("portrait", false)):
				return -1
			place["portrait"] = bool(valeur)
			# Écran tourné d'un quart de tour : l'image garde ses dimensions, permutées.
			if bool(valeur) != (float(place["hauteur"]) > float(place["largeur"])):
				var largeur := float(place["largeur"])
				place["largeur"] = float(place["hauteur"])
				place["hauteur"] = largeur
		"plein_ecran":
			if bool(valeur) == bool(place.get("plein_ecran", false)):
				return -1
			place["plein_ecran"] = bool(valeur)
		"image_hauteur":
			place[champ] = clampf(float(valeur) / 100.0, Protocole.IMAGE_HAUTEUR_MIN, 1.0)
		"image_position":
			place[champ] = str(valeur)
		"gps", "gyro":
			if int(valeur) == int(place.get(champ, 1.0)) or not Protocole.NUMEROS_CAPTEUR.has(int(valeur)):
				return -1
			place[champ] = float(valeur)
		_:
			return -1
	_rafraichir()
	return envoyer_disposition()


## Pose de l'écran de la place choisie (Protocole.POSES_ECRAN) ; à plat refusé pour un écran de vue. Rend l'id du
## message disposer, ou −1.
func regler_pose(pose: String) -> int:
	var place := place_choisie()
	if place.is_empty():
		return -1
	if pose == Protocole.POSE_PLAT and not Modele.pose_plat_admise(str(place.get("roles", ""))):
		montrer_message("Un écran de vue reste debout", true)
		_rafraichir()
		return -1
	if not Modele.regler_pose(place, pose):
		return -1
	_rafraichir()
	return envoyer_disposition()


## Hauteur de l'œil au-dessus du plancher (m).
func regler_hauteur_oeil(hauteur: float) -> int:
	if absf(float(disposition["oeil"]["hauteur"]) - hauteur) < 1e-6:
		return -1
	disposition["oeil"]["hauteur"] = hauteur
	_rafraichir()
	return envoyer_disposition()


## Instruments en service de la cabine : gardés dans la disposition ; en préparation, appliqués aussi au navire de la
## cabine (message preparation du poste instructeur). Rend l'id du message disposer, ou −1.
func regler_instruments(instruments: Array) -> int:
	var en_service := []
	for instrument: String in Protocole.INSTRUMENTS:
		if instrument in instruments:
			en_service.append(instrument)
	disposition["instruments"] = en_service
	var id := envoyer_disposition()
	if appliquer_instruments.is_valid():
		appliquer_instruments.call(cabine, en_service)
	_rafraichir()
	return id


## Bascule en `mode` l'écran de la place choisie.
func basculer_ecran_choisi(mode: String) -> int:
	var ident := str(place_choisie().get("ident", ""))
	return basculer(mode, "", ident) if not ident.is_empty() else -1


## 0.31.0 : la cabine choisie prend le nom `nom` (la préparation suit, côté serveur) ; rend l'id, ou −1.
func renommer_cabine(nom: String) -> int:
	nom = nom.strip_edges()
	if nom.is_empty() or nom == cabine:
		return -1
	if not Modele.cabine_etat(etat, nom).is_empty():
		montrer_message("La cabine « %s » existe déjà" % nom, true)
		return -1
	var id := _envoyer("renommer_cabine", {"cabine": cabine, "nouveau_nom": nom})
	if id >= 0:
		cabine = nom
	return id


## 0.31.0 : la cabine choisie est supprimée (écrans non attribués, navires sans cabine) ; rend l'id, ou −1.
func supprimer_cabine() -> int:
	var id := _envoyer("supprimer_cabine", {"cabine": cabine})
	if id >= 0:
		var autres: Array[String] = []
		for c: Dictionary in etat.get("cabines", []):
			if str(c["cabine"]) != cabine:
				autres.append(str(c["cabine"]))
		autres.sort()
		cabine = autres[0] if not autres.is_empty() else CABINE_NEUVE
		choisi = -1
	return id


## Crée la cabine `nom` (disposition vide envoyée au serveur) et la choisit ; rend l'id, ou −1.
func creer_cabine(nom: String) -> int:
	nom = nom.strip_edges()
	if nom.is_empty():
		return -1
	if not Modele.cabine_etat(etat, nom).is_empty():
		montrer_message("La cabine « %s » existe déjà" % nom, true)
		return -1
	if disposition_figee():
		montrer_message("Disposition figée : monde chargé (exercice lancé)", true)
		return -1
	cabine = nom
	choisi = -1
	disposition = Modele.disposition_vide()
	_rafraichir()
	return envoyer_disposition()


func choisir_cabine(nom: String) -> void:
	if nom == cabine:
		return
	cabine = nom
	choisi = -1
	_reprendre_disposition()
	_rafraichir()


func choisir_place(rang: int) -> void:
	choisi = rang
	_rafraichir()


func place_choisie() -> Dictionary:
	var places: Array = disposition.get("places", [])
	return places[choisi] if choisi >= 0 and choisi < places.size() else {}


# Configurations enregistrées.

func enregistrer_configuration(nom: String, remplacer: bool) -> int:
	return _envoyer("enregistrer", {"cabine": cabine, "nom": nom.strip_edges(), "remplacer": remplacer})


func charger_configuration(nom: String) -> int:
	return _envoyer("charger", {"cabine": cabine, "nom": nom})


func renommer_configuration(nom: String, nouveau: String) -> int:
	return _envoyer("renommer", {"nom": nom, "nouveau_nom": nouveau.strip_edges()})


func supprimer_configuration(nom: String) -> int:
	return _envoyer("supprimer", {"nom": nom})


## Exporte la configuration `nom` ("" : toutes) ; le nom de l'archive écrite revient dans le message cabines.
func exporter_configurations(nom := "") -> int:
	return _envoyer("exporter", {"nom": nom})


func importer_archive(archive: String, remplacer: bool) -> int:
	return _envoyer("importer", {"archive": archive, "remplacer": remplacer})


# --- Avertissements ----------------------------------------------------------------------------------------

## Cabines dont le navire est conduit par une fenêtre connectée avec son propre rôle (salle.fenetres), hors des
## places du configurateur.
func conduite_ailleurs() -> Dictionary:
	var cabines := {}
	if salle == null:
		return cabines
	for f: Dictionary in salle.fenetres:
		var nom := str(f.get("cabine", ""))
		if not nom.is_empty() and Modele.conduit(str(f.get("fenetre", ""))):
			cabines[nom] = true
	return cabines


func avertissements() -> Array[Dictionary]:
	return Modele.avertissements(etat, conduite_ailleurs())


func _publier_avertissements() -> void:
	var nouveaux := avertissements()
	if nouveaux != _avertissements:
		_avertissements = nouveaux
		avertissements_changes.emit(nouveaux)
	if _avertissement == null:
		return
	_avertissement.text = ""
	_avertissement.visible = false
	for a in nouveaux:
		if a["cabine"] == cabine:
			_avertissement.text = a["texte"]
			_avertissement.add_theme_color_override("font_color", Habillage.ALERTE if a["grave"] else
					Habillage.AVERTISSEMENT)
			_avertissement.visible = true


# --- Construction de l'interface ---------------------------------------------------------------------------

func _construire() -> void:
	# Colonne de gauche : écrans annoncés.
	var gauche := _panneau(LARGEUR_LISTE)
	gauche.add_child(_titre("ÉCRANS DES CABINES"))
	_liste_ecrans = VBoxContainer.new()
	_liste_ecrans.name = "ListeEcrans"
	_liste_ecrans.add_theme_constant_override("separation", 1)
	gauche.add_child(_liste_ecrans)
	gauche.add_child(_titre("ÉCRANS NON ATTRIBUÉS"))
	_liste_libres = VBoxContainer.new()
	_liste_libres.name = "ListeNonAttribues"
	_liste_libres.add_theme_constant_override("separation", 2)
	gauche.add_child(_liste_libres)
	gauche.add_child(_titre("TOUS LES ÉCRANS"))
	var tous := HBoxContainer.new()
	tous.add_child(_bouton_fige("Simulation", func() -> void: basculer(Protocole.MODE_SIMULATION),
			"BoutonTousSimulation"))
	tous.add_child(_bouton_fige("Configuration", func() -> void: basculer(Protocole.MODE_CONFIGURATION),
			"BoutonTousConfiguration"))
	gauche.add_child(tous)

	# Centre : la cabine choisie et son plan.
	var centre := VBoxContainer.new()
	centre.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	centre.add_theme_constant_override("separation", 4)
	add_child(centre)
	var outils := HFlowContainer.new()        # passe à la ligne dans une fenêtre étroite
	outils.add_theme_constant_override("h_separation", 6)
	outils.add_theme_constant_override("v_separation", 4)
	centre.add_child(outils)
	_cabines = OptionButton.new()
	_cabines.name = "Cabines"
	_cabines.focus_mode = Control.FOCUS_NONE
	_cabines.item_selected.connect(func(i: int) -> void:
		if not _maj:
			choisir_cabine(_cabines.get_item_text(i).get_slice(" — ", 0)))
	outils.add_child(_cabines)
	var creation := HBoxContainer.new()
	_nouvelle_cabine = LineEdit.new()
	_nouvelle_cabine.name = "NouvelleCabine"
	_nouvelle_cabine.placeholder_text = "Nouvelle cabine"
	_nouvelle_cabine.custom_minimum_size = Vector2(120.0, 0.0)
	_nouvelle_cabine.text_submitted.connect(func(_t: String) -> void: _sur_creer_cabine())
	creation.add_child(_nouvelle_cabine)
	creation.add_child(_bouton_fige("Créer", _sur_creer_cabine, "BoutonCreerCabine"))
	var renommer := _bouton_fige("Renommer", func() -> void:
			if renommer_cabine(_nouvelle_cabine.text) >= 0:
				_nouvelle_cabine.clear(), "BoutonRenommerCabine")
	renommer.tooltip_text = "Donner à la cabine choisie le nom saisi (les navires de la préparation suivent)"
	creation.add_child(renommer)
	creation.add_child(_bouton_fige("Supprimer", func() -> void:
			_confirmation_suppression.dialog_text = ("Supprimer la cabine « %s » ?
Ses écrans redeviennent non " +
					"attribués, ses navires n'ont plus de cabine.") % cabine
			_confirmation_suppression.popup_centered(), "BoutonSupprimerCabine"))
	outils.add_child(creation)
	_confirmation_suppression = ConfirmationDialog.new()
	_confirmation_suppression.title = "Supprimer la cabine"
	_confirmation_suppression.ok_button_text = "Supprimer"
	_confirmation_suppression.cancel_button_text = "Annuler"
	_confirmation_suppression.confirmed.connect(func() -> void: supprimer_cabine())
	add_child(_confirmation_suppression)
	outils.add_child(_legende("Œil (m)"))
	_hauteur_oeil = _spin(0.5, 2.5, 0.01, "HauteurOeil")
	_hauteur_oeil.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_gestes_figes.append(_hauteur_oeil)
	_hauteur_oeil.value_changed.connect(func(v: float) -> void:
		if not _maj:
			regler_hauteur_oeil(v))
	outils.add_child(_hauteur_oeil)
	outils.add_child(_bouton_fige("Raccorder les vues", raccorder_vues, "BoutonRaccorder"))
	outils.add_child(_legende("Magnétisme (cm)"))
	var magnetisme := _spin(0.0, 30.0, 1.0, "Magnetisme")
	magnetisme.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	magnetisme.value = MAGNETISME_DEFAUT
	magnetisme.tooltip_text = "Écart sous lequel le bord d'un écran déplacé rejoint celui d'un autre (0 : aucun)"
	magnetisme.value_changed.connect(func(v: float) -> void: plan.magnetisme = v / 100.0)
	outils.add_child(magnetisme)
	var bascule_cabine := HBoxContainer.new()      # légende et boutons passent à la ligne ensemble
	bascule_cabine.add_child(_legende("  Cabine"))
	bascule_cabine.add_child(_bouton_fige("Simulation", func() -> void: basculer(Protocole.MODE_SIMULATION, cabine),
			"BoutonCabineSimulation"))
	bascule_cabine.add_child(_bouton_fige("Configuration",
			func() -> void: basculer(Protocole.MODE_CONFIGURATION, cabine), "BoutonCabineConfiguration"))
	outils.add_child(bascule_cabine)
	_mention_figee = _legende("Disposition figée : monde chargé (exercice lancé).")
	_mention_figee.name = "MentionFigee"
	_mention_figee.add_theme_color_override("font_color", Habillage.AVERTISSEMENT)
	_mention_figee.visible = false
	centre.add_child(_mention_figee)
	_avertissement = Label.new()
	_avertissement.name = "Avertissement"
	_avertissement.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_avertissement.visible = false
	centre.add_child(_avertissement)
	plan = PlanCabine.new()
	plan.name = "Plan"
	plan.size_flags_vertical = Control.SIZE_EXPAND_FILL
	plan.custom_minimum_size = Vector2(360.0, 300.0)
	plan.place_choisie.connect(choisir_place)
	plan.place_cliquee.connect(func(rang: int) -> void:
		choisir_place(rang)
		var ident := str(disposition["places"][rang].get("ident", ""))
		if bool((Modele.ecrans_par_ident(etat).get(ident, {}) as Dictionary).get("present", false)):
			identifier(ident))
	plan.geste_termine.connect(func() -> void:
		_rafraichir()
		envoyer_disposition())
	plan.ecran_depose.connect(func(ident: String, position: Vector2) -> void: attribuer_ecran(ident, position))
	plan.magnetisme = MAGNETISME_DEFAUT / 100.0
	centre.add_child(plan)
	# Clic droit sur un écran du plan : le retirer ou supprimer sa place.
	_menu_place = PopupMenu.new()
	_menu_place.name = "MenuPlace"
	_menu_place.add_item("Retirer l'écran", 0)
	_menu_place.add_item("Supprimer la place", 1)
	_menu_place.id_pressed.connect(func(id: int) -> void:
		if id == 0:
			retirer_ecran()
		else:
			supprimer_place())
	add_child(_menu_place)
	plan.menu_demande.connect(func(rang: int, position_ecran: Vector2) -> void:
		if disposition_figee():
			return
		choisir_place(rang)
		_menu_place.set_item_disabled(0, str(place_choisie().get("ident", "")).is_empty())
		_menu_place.popup(Rect2i(Vector2i(position_ecran), Vector2i.ZERO)))
	_message = Label.new()
	_message.name = "Message"
	_message.theme_type_variation = &"Badge"
	_message.visible = false
	plan.add_child(_message)
	_message.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_message.position.y -= 40.0

	# Colonne de droite : place choisie, instruments, configurations.
	var droite := _panneau(LARGEUR_PLACE)
	_titre_place = _titre("PLACE")
	droite.add_child(_titre_place)
	var grille := GridContainer.new()
	grille.columns = 2
	grille.add_theme_constant_override("h_separation", 6)
	droite.add_child(grille)
	_details_place.append(grille)
	grille.add_child(_legende("Nom"))
	_nom_place = LineEdit.new()
	_nom_place.name = "NomPlace"
	_nom_place.max_length = Modele.LONGUEUR_NOM
	_nom_place.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_nom_place.text_submitted.connect(func(t: String) -> void:
		_nom_place.release_focus()
		regler_place("nom", t))
	_nom_place.focus_exited.connect(func() -> void:
		if not _maj:
			regler_place("nom", _nom_place.text))
	grille.add_child(_nom_place)
	grille.add_child(_legende("Écran"))
	_ecran_place = Label.new()
	_ecran_place.name = "EcranPlace"
	_ecran_place.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_ecran_place.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grille.add_child(_ecran_place)
	grille.add_child(_legende("Rôle"))
	_choix_role = OptionButton.new()
	_choix_role.name = "ChoixRole"
	_choix_role.focus_mode = Control.FOCUS_NONE
	_choix_role.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for choix in Modele.CHOIX:
		_choix_role.add_item(str(Modele.LIBELLES_CHOIX[choix]))
	_choix_role.item_selected.connect(func(_i: int) -> void:
		if not _maj:
			_roles_depuis_controles())
	grille.add_child(_choix_role)
	grille.add_child(_legende("Pose"))
	_pose = OptionButton.new()
	_pose.name = "Pose"
	_pose.focus_mode = Control.FOCUS_NONE
	_pose.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for pose: String in Protocole.POSES_ECRAN:
		_pose.add_item(str(Modele.LIBELLES_POSE[pose]))
	_pose.item_selected.connect(func(i: int) -> void:
		if not _maj:
			regler_pose(Protocole.POSES_ECRAN[i]))
	grille.add_child(_pose)
	grille.add_child(_legende("Sens"))
	_sens = OptionButton.new()
	_sens.name = "Sens"
	_sens.focus_mode = Control.FOCUS_NONE
	_sens.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sens.tooltip_text = "Écran d'un PC (Windows réglé de même) ; un téléphone ou une tablette s'oriente seul"
	_sens.add_item("Paysage")
	_sens.add_item("Portrait")
	_sens.item_selected.connect(func(i: int) -> void:
		if not _maj:
			regler_place("portrait", i == 1))
	grille.add_child(_sens)
	grille.add_child(_legende("Écrans joints"))
	_ecrans_joints = LineEdit.new()
	_ecrans_joints.name = "EcransJoints"
	_ecrans_joints.placeholder_text = "aucun"
	_ecrans_joints.tooltip_text = ("Autres écrans du même PC couverts par la fenêtre (numéros de Windows, séparés par " +
			"des virgules) : une copie de Phileas par fenêtre, une fenêtre sur plusieurs écrans")
	_ecrans_joints.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ecrans_joints.text_submitted.connect(func(t: String) -> void:
		_ecrans_joints.release_focus()
		regler_place("ecrans", t))
	_ecrans_joints.focus_exited.connect(func() -> void:
		if not _maj:
			regler_place("ecrans", _ecrans_joints.text))
	grille.add_child(_ecrans_joints)
	grille.add_child(_legende("Son"))
	_son = _case("sortie son de la cabine", "Son")
	_son.toggled.connect(func(b: bool) -> void:
		if not _maj:
			regler_place("son", b))
	grille.add_child(_son)
	grille.add_child(_legende("Fenêtre"))
	_plein_ecran = _case("plein écran", "PleinEcran")
	_plein_ecran.tooltip_text = ("Fenêtre de la place en plein écran, sinon en fenêtre ; sans effet sur un téléphone " +
			"ou une tablette (toujours plein écran) ni avec des écrans joints (la fenêtre couvre ses écrans)")
	_plein_ecran.toggled.connect(func(b: bool) -> void:
		if not _maj:
			regler_place("plein_ecran", b))
	grille.add_child(_plein_ecran)
	_gps = _choix_capteur(grille, "GPS", "gps")
	_gyro = _choix_capteur(grille, "Gyro", "gyro")
	_onglets = HFlowContainer.new()
	_onglets.name = "Onglets"
	_onglets.add_theme_constant_override("h_separation", 2)
	droite.add_child(_onglets)
	_details_place.append(_onglets)
	for onglet in Modele.ONGLETS_LIBRES:
		var case := _case(str(Modele.LIBELLES_ONGLETS[onglet]), "Onglet_" + onglet)
		case.toggled.connect(func(_b: bool) -> void:
			if not _maj:
				_choix_role.select(Modele.CHOIX.find(Modele.CHOIX_ONGLETS))     # le conning complet se compose aussi
				_roles_depuis_controles())
		_onglets.add_child(case)
		_cases_onglets[onglet] = case
	var reglages := GridContainer.new()
	reglages.columns = 2
	reglages.add_theme_constant_override("h_separation", 6)
	droite.add_child(reglages)
	_details_place.append(reglages)
	_distance = _reglage(reglages, "Distance à l'œil (m)", 0.1, 5.0, 0.01, "distance", "Distance")
	_orientation = _reglage(reglages, "Orientation (°)", -180.0, 180.0, 0.5, "orientation", "Orientation")
	_largeur = _reglage(reglages, "Largeur image (m)", 0.05, 4.0, 0.001, "largeur", "Largeur")
	_hauteur = _reglage(reglages, "Hauteur image (m)", 0.05, 3.0, 0.001, "hauteur", "Hauteur")
	_legende_hauteur = reglages.get_child(reglages.get_child_count() - 2) as Label
	_bas = _reglage(reglages, "Bord bas (m)", 0.0, 3.0, 0.01, "bas", "Bas")
	_legende_bas = reglages.get_child(reglages.get_child_count() - 2) as Label
	_image_hauteur = _reglage(reglages, "Hauteur utile (%)", 100.0 * Protocole.IMAGE_HAUTEUR_MIN, 100.0, 5.0,
			"image_hauteur", "ImageHauteur")
	_image_hauteur.tooltip_text = ("Part de la hauteur de l'écran où la vue est montrée, le reste est noir " +
			"(bande panoramique, vidéoprojecteur) ; l'horizon reste dans l'image")
	reglages.add_child(_legende("Place de l'image"))
	_image_position = OptionButton.new()
	_image_position.name = "ImagePosition"
	_image_position.focus_mode = Control.FOCUS_NONE
	for libelle: String in ["Centrée", "En haut", "En bas"]:       # ordre de Protocole.IMAGE_POSITIONS
		_image_position.add_item(libelle)
	_image_position.item_selected.connect(func(i: int) -> void:
		if not _maj:
			regler_place("image_position", Protocole.IMAGE_POSITIONS[i]))
	reglages.add_child(_image_position)
	for k in range(reglages.get_child_count() - 4, reglages.get_child_count()):
		_lignes_image.append(reglages.get_child(k) as Control)
	var actions := HFlowContainer.new()
	droite.add_child(actions)
	_details_place.append(actions)
	_boutons_place.append(_bouton("Identifier", func() -> void: identifier(str(place_choisie().get("ident", ""))),
			"BoutonIdentifier"))
	_boutons_place.append(_bouton("Retirer l'écran", retirer_ecran, "BoutonRetirer"))
	_boutons_place.append(_bouton("Supprimer la place", supprimer_place, "BoutonSupprimerPlace"))
	for bouton in _boutons_place:
		actions.add_child(bouton)
	var bascule_ecran := HBoxContainer.new()
	droite.add_child(bascule_ecran)
	_details_place.append(bascule_ecran)
	bascule_ecran.add_child(_legende("Écran"))
	for mode: String in [Protocole.MODE_SIMULATION, Protocole.MODE_CONFIGURATION]:
		var bouton := _bouton(mode.capitalize(), basculer_ecran_choisi.bind(mode), "BoutonEcran_" + mode)
		bascule_ecran.add_child(bouton)
		_boutons_place.append(bouton)

	droite.add_child(_titre("INSTRUMENTS EN SERVICE"))
	var instruments := GridContainer.new()
	instruments.name = "InstrumentsCabine"
	instruments.columns = 4
	instruments.add_theme_constant_override("h_separation", 2)
	droite.add_child(instruments)
	for instrument: String in Protocole.INSTRUMENTS:
		var case := _case(str(Modele.LIBELLES_INSTRUMENTS[instrument]), "Instrument_" + instrument)
		case.toggled.connect(func(_b: bool) -> void:
			if not _maj:
				regler_instruments(instruments_coches()))
		instruments.add_child(case)
		_cases_instruments[instrument] = case

	droite.add_child(_titre("CONFIGURATIONS"))
	var ligne_nom := HBoxContainer.new()
	droite.add_child(ligne_nom)
	_nom_configuration = LineEdit.new()
	_nom_configuration.name = "NomConfiguration"
	_nom_configuration.placeholder_text = "nom_de_configuration"
	_nom_configuration.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne_nom.add_child(_nom_configuration)
	_remplacer = _case("remplacer", "Remplacer")
	ligne_nom.add_child(_remplacer)
	var ligne_enregistrer := HFlowContainer.new()
	droite.add_child(ligne_enregistrer)
	ligne_enregistrer.add_child(_bouton("Enregistrer", _sur_enregistrer, "BoutonEnregistrer"))
	ligne_enregistrer.add_child(_bouton("Renommer", _sur_renommer, "BoutonRenommer"))
	_toutes = _case("tous les navires", "Toutes")
	_toutes.toggled.connect(func(_b: bool) -> void: _rafraichir())
	ligne_enregistrer.add_child(_toutes)
	_configurations = ItemList.new()
	_configurations.name = "Configurations"
	_configurations.custom_minimum_size = Vector2(0.0, 96.0)
	_configurations.focus_mode = Control.FOCUS_NONE
	_configurations.item_selected.connect(_sur_configuration_choisie)
	_configurations.item_activated.connect(func(_i: int) -> void: _sur_charger())
	droite.add_child(_configurations)
	var ligne_configuration := HFlowContainer.new()
	droite.add_child(ligne_configuration)
	ligne_configuration.add_child(_bouton_fige("Charger", _sur_charger, "BoutonCharger"))
	ligne_configuration.add_child(_bouton("Supprimer", _sur_supprimer, "BoutonSupprimer"))
	ligne_configuration.add_child(_bouton("Exporter", _sur_exporter, "BoutonExporter"))
	ligne_configuration.add_child(_bouton("Tout exporter", func() -> void: exporter_configurations(""),
			"BoutonToutExporter"))
	_archive = Label.new()
	_archive.name = "Archive"
	_archive.theme_type_variation = &"Legende"
	_archive.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	droite.add_child(_archive)
	var ligne_import := HBoxContainer.new()
	droite.add_child(ligne_import)
	_archives = OptionButton.new()
	_archives.name = "Archives"
	_archives.focus_mode = Control.FOCUS_NONE
	_archives.clip_text = true
	_archives.fit_to_longest_item = false
	_archives.custom_minimum_size = Vector2(80.0, 0.0)
	_archives.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ligne_import.add_child(_archives)
	_remplacer_import = _case("remplacer", "RemplacerImport")
	ligne_import.add_child(_remplacer_import)
	ligne_import.add_child(_bouton("Importer", _sur_importer, "BoutonImporter"))


func _sur_creer_cabine() -> void:
	if creer_cabine(_nouvelle_cabine.text) >= 0:
		_nouvelle_cabine.clear()


func _sur_enregistrer() -> void:
	enregistrer_configuration(_nom_configuration.text, _remplacer.button_pressed)


func _sur_renommer() -> void:
	var nom := configuration_choisie()
	if not nom.is_empty():
		renommer_configuration(nom, _nom_configuration.text)


func _sur_configuration_choisie(rang: int) -> void:
	if rang >= 0 and rang < _noms_configurations.size():
		_nom_configuration.text = _noms_configurations[rang]


func _sur_charger() -> void:
	var nom := configuration_choisie()
	if not nom.is_empty() and not disposition_figee():      # le double-clic sur la liste passe aussi par ici
		charger_configuration(nom)


func _sur_supprimer() -> void:
	var nom := configuration_choisie()
	if not nom.is_empty():
		supprimer_configuration(nom)


func _sur_exporter() -> void:
	var nom := configuration_choisie()
	if not nom.is_empty():
		exporter_configurations(nom)


func _sur_importer() -> void:
	if _archives.selected >= 0:
		importer_archive(_archives.get_item_text(_archives.selected), _remplacer_import.button_pressed)


## Nom de la configuration choisie dans la liste ("" : aucune).
func configuration_choisie() -> String:
	var choisis := _configurations.get_selected_items()
	if choisis.is_empty() or choisis[0] >= _noms_configurations.size():
		return ""
	return _noms_configurations[choisis[0]]


## Instruments cochés, dans l'ordre de Protocole.INSTRUMENTS.
func instruments_coches() -> Array:
	var liste := []
	for instrument: String in Protocole.INSTRUMENTS:
		if (_cases_instruments[instrument] as CheckBox).button_pressed:
			liste.append(instrument)
	return liste


func _roles_depuis_controles() -> void:
	var onglets := []
	for onglet in Modele.ONGLETS_LIBRES:
		if (_cases_onglets[onglet] as CheckBox).button_pressed:
			onglets.append(onglet)
	if _choix_role.selected >= Modele.CHOIX.size():     # radar ou ECDIS : rien à réécrire
		return
	regler_roles(Modele.CHOIX[maxi(_choix_role.selected, 0)], onglets)


func _panneau(largeur: float) -> VBoxContainer:
	var panneau := PanelContainer.new()
	panneau.theme_type_variation = &"Panneau"
	panneau.custom_minimum_size = Vector2(largeur, 0.0)
	add_child(panneau)
	var defilement := ScrollContainer.new()
	defilement.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	panneau.add_child(defilement)
	var colonne := VBoxContainer.new()
	colonne.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	colonne.add_theme_constant_override("separation", 5)
	defilement.add_child(colonne)
	return colonne


func _titre(texte: String) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.add_theme_color_override("font_color", Habillage.ACCENT)
	return etiquette


func _legende(texte: String) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	etiquette.theme_type_variation = &"Legende"
	return etiquette


func _bouton(texte: String, action: Callable, nom := "") -> Button:
	var bouton := Button.new()
	bouton.text = texte
	if not nom.is_empty():
		bouton.name = nom
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.pressed.connect(action)
	return bouton


## Bouton inactif pendant que la disposition est figée (_rafraichir).
func _bouton_fige(texte: String, action: Callable, nom: String) -> Button:
	var bouton := _bouton(texte, action, nom)
	_gestes_figes.append(bouton)
	return bouton


func _case(texte: String, nom: String) -> CheckBox:
	var case := CheckBox.new()
	case.text = texte
	case.name = nom
	case.focus_mode = Control.FOCUS_NONE
	case.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return case


func _spin(minimum: float, maximum: float, pas: float, nom: String) -> SpinBox:
	var spin := SpinBox.new()
	spin.name = nom
	spin.min_value = minimum
	spin.max_value = maximum
	spin.step = pas
	spin.custom_arrow_step = pas
	spin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return spin


## 0.31.0 : légende et choix du capteur `champ` ("gps", "gyro") de la place : « GPS 1 », « GPS 2 »…
func _choix_capteur(grille: GridContainer, texte: String, champ: String) -> OptionButton:
	var legende := _legende(texte)
	grille.add_child(legende)
	var choix := OptionButton.new()
	choix.name = "Choix_" + champ
	choix.focus_mode = Control.FOCUS_NONE
	choix.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for numero in Protocole.NUMEROS_CAPTEUR:
		choix.add_item("%s %d" % [texte, numero])
	choix.item_selected.connect(func(i: int) -> void:
		if not _maj:
			regler_place(champ, Protocole.NUMEROS_CAPTEUR[i]))
	grille.add_child(choix)
	_lignes_capteurs.append_array([legende, choix])
	return choix


func _reglage(grille: GridContainer, texte: String, minimum: float, maximum: float, pas: float, champ: String,
		nom: String) -> SpinBox:
	grille.add_child(_legende(texte))
	var spin := _spin(minimum, maximum, pas, nom)
	spin.value_changed.connect(func(v: float) -> void:
		if not _maj:
			regler_place(champ, v))
	grille.add_child(spin)
	return spin


# --- Affichage ---------------------------------------------------------------------------------------------

func _rafraichir() -> void:
	if _liste_ecrans == null:
		return
	_maj = true
	var ecrans := Modele.ecrans_par_ident(etat)
	_rafraichir_cabines()
	_rafraichir_listes()
	var figee := disposition_figee()
	_hauteur_oeil.set_value_no_signal(float(disposition["oeil"]["hauteur"]))
	plan.figee = figee
	plan.montrer(disposition, ecrans, choisi)
	_rafraichir_place(ecrans)
	var en_service: Array = disposition.get("instruments", Protocole.INSTRUMENTS)
	for instrument: String in Protocole.INSTRUMENTS:
		var case: CheckBox = _cases_instruments[instrument]
		case.set_pressed_no_signal(instrument in en_service)
		case.disabled = figee
	for controle in _gestes_figes:
		_activer(controle, not figee)
	_mention_figee.visible = figee
	_rafraichir_configurations()
	_maj = false
	_publier_avertissements()


func _rafraichir_cabines() -> void:
	var noms: Array[String] = []
	for c: Dictionary in etat.get("cabines", []):
		if not noms.has(str(c["cabine"])):
			noms.append(str(c["cabine"]))
	if not noms.has(cabine):
		noms.append(cabine)
	noms.sort()
	_cabines.clear()
	for nom in noms:
		var c := Modele.cabine_etat(etat, nom)
		var navire := str(c.get("navire", ""))
		_cabines.add_item(nom + (" — " + navire if not navire.is_empty() else ""))
		if nom == cabine:
			_cabines.select(_cabines.item_count - 1)


## Listes des écrans (reconstruites seulement quand elles changent).
func _rafraichir_listes() -> void:
	var signature := var_to_str([etat.get("ecrans", []), cabine, disposition_figee(),
			etat.get("cabines", []).map(func(c: Dictionary) -> Array: return c.get("a_relancer", []))])
	if signature == _signature_listes:
		return
	_signature_listes = signature
	for liste: VBoxContainer in [_liste_ecrans, _liste_libres]:
		for enfant in liste.get_children():
			liste.remove_child(enfant)
			enfant.queue_free()
	var groupes := Modele.ecrans_par_cabine(etat)
	if groupes.is_empty():
		_liste_ecrans.add_child(_legende("Aucun écran attribué."))
	for groupe in groupes:
		var entete := Label.new()
		entete.text = str(groupe["cabine"])
		entete.add_theme_color_override("font_color", Habillage.TEXTE_FORT)
		_liste_ecrans.add_child(entete)
		for p: Dictionary in groupe["postes"]:
			var pc := Label.new()
			pc.text = "  PC " + (str(p["poste"]) if not str(p["poste"]).is_empty() else "inconnu")
			pc.add_theme_color_override("font_color", Habillage.ACCENT)
			_liste_ecrans.add_child(pc)
			for ecran: Dictionary in p["ecrans"]:
				_liste_ecrans.add_child(_ligne_attribuee(ecran))
	var libres := Modele.non_attribues(etat)
	if libres.is_empty():
		_liste_libres.add_child(_legende("Aucun."))
	for ecran in libres:
		_liste_libres.add_child(_ligne_libre(ecran))


func _ligne_attribuee(ecran: Dictionary) -> Button:
	var present := bool(ecran.get("present", false))
	var ligne := Button.new()
	ligne.name = "Ecran_%d" % int(ecran["numero"])
	ligne.flat = true
	ligne.focus_mode = Control.FOCUS_NONE
	ligne.alignment = HORIZONTAL_ALIGNMENT_LEFT
	ligne.clip_text = true
	# Écran présent qui ne montre pas le rôle de sa place : signalé comme un écran absent, les deux noms en infobulle.
	var relance := Modele.a_relancer(etat, str(ecran.get("cabine", "")), str(ecran.get("place", "")))
	ligne.text = "%d · %s · %s%s\n    %s" % [int(ecran["numero"]), str(ecran.get("place", "")), texte_mode(ecran),
			" · absent" if not present else ("" if relance.is_empty() else " · à relancer"), Modele.texte_ecran(ecran)]
	ligne.tooltip_text = str(ecran["ident"]) + ("" if relance.is_empty() else "\n" + Modele.texte_relance(relance))
	if not present or not relance.is_empty():
		ligne.add_theme_color_override("font_color", Habillage.TEXTE_ATTENUE)
	var ident := str(ecran["ident"])
	var nom_cabine := str(ecran.get("cabine", ""))
	ligne.pressed.connect(func() -> void:
		choisir_cabine(nom_cabine)
		var places: Array = disposition.get("places", [])
		for rang in places.size():
			if str(places[rang].get("ident", "")) == ident:
				choisir_place(rang)
		if present:
			identifier(ident))
	return ligne


## Mode d'un écran en clair.
static func texte_mode(ecran: Dictionary) -> String:
	return "simulation" if str(ecran.get("mode", "")) == Protocole.MODE_SIMULATION else "configuration"


## Écran non attribué : glissé sur le plan, ou « Placer » (position proposée) ; « Identifier », ou « Supprimer » s'il
## est absent.
func _ligne_libre(ecran: Dictionary) -> PanelContainer:
	var ident := str(ecran["ident"])
	var figee := disposition_figee()
	var cadre := PanelContainer.new()
	cadre.name = "Libre_%d" % int(ecran["numero"])
	cadre.mouse_filter = Control.MOUSE_FILTER_STOP
	cadre.mouse_default_cursor_shape = Control.CURSOR_ARROW if figee else Control.CURSOR_DRAG
	cadre.tooltip_text = ident
	var ligne := HBoxContainer.new()
	cadre.add_child(ligne)
	var numero := Label.new()
	numero.text = "%d" % int(ecran["numero"])
	numero.add_theme_font_size_override("font_size", 22)
	numero.add_theme_color_override("font_color", Habillage.TEXTE_FORT if bool(ecran.get("present", false))
			else Habillage.TEXTE_ATTENUE)
	numero.custom_minimum_size = Vector2(30.0, 0.0)
	numero.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ligne.add_child(numero)
	var texte := Label.new()
	texte.text = "%s\n%s%s" % [str(ecran.get("poste", "")), Modele.texte_ecran(ecran),
			"" if bool(ecran.get("present", false)) else " · absent"]
	texte.theme_type_variation = &"Legende"
	texte.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	texte.clip_text = true
	ligne.add_child(texte)
	var boutons := VBoxContainer.new()
	boutons.add_theme_constant_override("separation", 1)
	ligne.add_child(boutons)
	var placer := _bouton("Placer", func() -> void: attribuer_ecran(ident), "Placer")
	placer.disabled = figee
	boutons.add_child(placer)
	if bool(ecran.get("present", false)):
		boutons.add_child(_bouton("Identifier", func() -> void: identifier(ident), "Identifier"))
	else:
		boutons.add_child(_bouton("Supprimer", func() -> void: supprimer_ecran(ident), "Supprimer"))
	if not figee:
		cadre.set_drag_forwarding(_donnees_glisser.bind(ecran), Callable(), Callable())
	return cadre


## Glisser d'un écran non attribué vers le plan : aperçu sous la souris, identifiant de l'écran.
func _donnees_glisser(_position: Vector2, ecran: Dictionary) -> Variant:
	var apercu := Label.new()
	apercu.text = "  %d · %s  " % [int(ecran["numero"]), str(ecran.get("poste", ""))]
	apercu.theme_type_variation = &"Badge"
	set_drag_preview(apercu)
	return {"ident_ecran": str(ecran["ident"])}


func _rafraichir_place(ecrans: Dictionary) -> void:
	var place := place_choisie()
	var active := not place.is_empty()
	var modifiable := active and not disposition_figee()
	_titre_place.text = "PLACE" if not active else "PLACE — %s" % str(place.get("nom", ""))
	for controle in _details_place:
		controle.visible = active
	for controle: Control in [_nom_place, _choix_role, _pose, _distance, _orientation, _largeur, _hauteur, _bas, _son, _sens,
			_plein_ecran, _gps, _gyro, _image_hauteur, _image_position]:
		_activer(controle, modifiable)
	_activer(_ecrans_joints, modifiable and not str(place.get("ident", "")).is_empty())
	var avec_ecran := not str(place.get("ident", "")).is_empty()
	for bouton in _boutons_place:
		_activer(bouton, modifiable and avec_ecran)
	_activer(_boutons_place[0], active and avec_ecran)   # identifier : jamais figé
	_activer(_boutons_place[2], modifiable)              # supprimer la place, même vide
	if not active:
		_nom_place.text = ""
		_ecran_place.text = "—"
		for case: CheckBox in _cases_onglets.values():
			_activer(case, false)
		return
	if not _nom_place.has_focus():
		_nom_place.text = str(place.get("nom", ""))
	var ident := str(place.get("ident", ""))
	var application := ""                    # application de l'écran présent : rôles qu'elle ne montre pas grisés
	if ident.is_empty():
		_ecran_place.text = "aucun (place libre)"
	elif ecrans.has(ident):
		var ecran: Dictionary = ecrans[ident]
		if bool(ecran.get("present", false)):
			application = str(ecran.get("application", ""))
		var relance := Modele.a_relancer(etat, cabine, str(place.get("nom", "")))
		_ecran_place.text = "%d · PC %s\n%s\n%s%s%s%s" % [int(ecran["numero"]), str(ecran.get("poste", "")),
				Modele.texte_ecran(ecran), texte_mode(ecran), "" if bool(ecran.get("present", false)) else " · absent",
				"" if relance.is_empty() else "\n" + Modele.texte_relance(relance),
				Modele.ecart_sens(ecran, bool(place.get("portrait", false)))]
	else:
		_ecran_place.text = ident + " · absent"
	var choix := Modele.choix_de(str(place.get("roles", "")))
	# Radar et ECDIS : élément indicatif ajouté pour cette place seulement (la liste inactive l'affiche).
	_choix_role.item_count = Modele.CHOIX.size()
	for i in Modele.CHOIX.size():                 # rôle réglé gardé même grisé : jamais changé tout seul
		_choix_role.set_item_disabled(i, not Modele.choix_admis(Modele.CHOIX[i], application))
	if Modele.est_fixe(str(choix["choix"])):
		_choix_role.add_item(str(Modele.LIBELLES_CHOIX[choix["choix"]]))
	_choix_role.select(Modele.CHOIX.size() if Modele.est_fixe(str(choix["choix"])) else Modele.CHOIX.find(str(choix["choix"])))
	_activer(_choix_role, modifiable and not Modele.est_fixe(str(choix["choix"])))
	var plat := Modele.est_plat(place)
	_pose.select(Protocole.POSES_ECRAN.find(Protocole.POSE_PLAT if plat else Protocole.POSE_DEBOUT))
	_pose.set_item_disabled(Protocole.POSES_ECRAN.find(Protocole.POSE_PLAT),
			not Modele.pose_plat_admise(str(place.get("roles", ""))))
	_legende_hauteur.text = "Profondeur image (m)" if plat else "Hauteur image (m)"
	_legende_bas.text = "Hauteur du plan (m)" if plat else "Bord bas (m)"
	for onglet in Modele.ONGLETS_LIBRES:
		var case: CheckBox = _cases_onglets[onglet]
		case.set_pressed_no_signal(onglet in choix["onglets"])
		_activer(case, modifiable and choix["choix"] in [Modele.CHOIX_ONGLETS, Modele.CHOIX_CONNING]
				and Modele.choix_admis(onglet, application))
	var oeil := Modele.position_oeil(disposition)
	_distance.set_value_no_signal(Modele.distance_oeil(place, oeil))
	_orientation.set_value_no_signal(rad_to_deg(float(place.get("orientation", 0.0))))
	_largeur.set_value_no_signal(float(place["largeur"]))
	_hauteur.set_value_no_signal(float(place["hauteur"]))
	_bas.set_value_no_signal(float(place.get("bas", Protocole.BAS_ECRAN_DEFAUT)))
	if not _ecrans_joints.has_focus():
		_ecrans_joints.text = Modele.texte_ecrans_joints(place.get("ecrans", []))
	_son.set_pressed_no_signal(bool(place.get("son", false)))
	_sens.select(1 if bool(place.get("portrait", false)) else 0)
	_plein_ecran.set_pressed_no_signal(bool(place.get("plein_ecran", false)))
	for controle in _lignes_image:
		controle.visible = Modele.est_vue(str(place.get("roles", "")))
	_image_hauteur.set_value_no_signal(100.0 * float(place.get("image_hauteur", 1.0)))
	_image_position.select(Protocole.IMAGE_POSITIONS.find(str(place.get("image_position", Protocole.IMAGE_POSITIONS[0]))))
	for controle in _lignes_capteurs:
		controle.visible = Modele.montre_capteurs(str(place.get("roles", "")))
	_gps.select(Protocole.NUMEROS_CAPTEUR.find(int(place.get("gps", 1.0))))
	_gyro.select(Protocole.NUMEROS_CAPTEUR.find(int(place.get("gyro", 1.0))))


func _rafraichir_configurations() -> void:
	var choisie := configuration_choisie()
	_configurations.clear()
	_noms_configurations.clear()
	for e in Modele.configurations_proposees(etat, type_navire(), _toutes.button_pressed):
		var type := str(e.get("type_navire", ""))
		_configurations.add_item("%s — %s · %d place%s%s" % [str(e["nom"]), type if not type.is_empty() else "tout navire",
				int(e.get("places", 0)), "s" if int(e.get("places", 0)) > 1 else "",
				"" if str(e.get("cabine", "")).is_empty() else " · " + str(e["cabine"])])
		_noms_configurations.append(str(e["nom"]))
		if str(e["nom"]) == choisie:
			_configurations.select(_configurations.item_count - 1)
	var archive := str(etat.get("archive", ""))
	_archive.text = "Archive écrite : " + archive if not archive.is_empty() else ""
	_archive.visible = not archive.is_empty()
	var archive_choisie := _archives.get_item_text(_archives.selected) if _archives.selected >= 0 else ""
	_archives.clear()
	for nom: String in etat.get("archives", []):
		_archives.add_item(nom)
		if nom == archive_choisie:
			_archives.select(_archives.item_count - 1)


static func _activer(controle: Control, actif: bool) -> void:
	if controle is BaseButton:
		(controle as BaseButton).disabled = not actif
	elif controle is LineEdit:
		(controle as LineEdit).editable = actif
	elif controle is SpinBox:
		(controle as SpinBox).editable = actif
