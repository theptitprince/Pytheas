# ETDEL © 2026 — poste instructeur (J10, 0.18.0) : panneau des PNJ (navires sans cabine) : ajout et retrait, en
# préparation et en direct, route de chacun (editeur_route.gd), routes de tous sur la carte (trace_routes.gd)
#
# Ajout : modèle de la bibliothèque (salle.bibliotheque.navires), livrée (« Au hasard » par défaut, tirée par le
# serveur, ou l'une des livrées nommées du modèle), cap vrai et vitesse ; « Placer sur la carte » enclenché, un clic
# gauche sur la carte envoie le PNJ à ce point (message pnj « ajouter », positions n, e du plan de calcul comme
# deplacer ; nom libre « modele_k » ; mode armé visible : bouton allumé et son texte, silhouette au curseur ; Échap ou
# un second appui désarme ; armé jusqu'à l'accusé, un point refusé laisse son motif sous le bouton), en préparation (la préparation change) comme pendant l'exercice, en pause ou non
# (le serveur l'ajoute au pas suivant, journalisé). Retrait : message pnj « retirer ». Liste des PNJ : préparation :
# navires de salle.preparation sans cabine ; exercice en cours : navires de l'état publié (vérité) sans cabine, PNJ
# ajoutés en direct compris, avec la phase de la route publiée (etat.navires[].route). Le PNJ choisi est aussi le
# navire choisi du poste (cercle sur la carte, déplacement en pause). Le poste n'envoie que des demandes ; la salle et
# l'état renvoyés par le serveur font foi.
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const RoutePnj := preload("res://instructeur/pnj/route_pnj.gd")
const EditeurRoute := preload("res://instructeur/pnj/editeur_route.gd")
const TraceRoutes := preload("res://instructeur/pnj/trace_routes.gd")

## PNJ choisi dans la liste (le poste en fait son navire choisi).
signal pnj_choisi(nom: String)

const NOEUD := Unites.METRES_PAR_SECONDE_PAR_NOEUD
## Vitesse proposée pour un PNJ ajouté et pour une nouvelle route (10 nœuds proposés : § 10.2).
const VITESSE_DEFAUT_NOEUDS := 10.0

var client: Node = null               # ClientPytheas
var carte: Control = null             # Carte2D
var trace: TraceRoutes
var editeur: EditeurRoute
var notifier := Callable()            # texte → notification du poste
var salle: Protocole.Salle = null
var etat: Protocole.Etat = null
var navires: Protocole.Navires = null
## PNJ choisi ("" : aucun), mode de placement d'un nouveau PNJ.
var choisi := ""
var placement := false
## Noms des PNJ de la liste, dans son ordre.
var noms: Array[String] = []

var _modeles: OptionButton
var _livrees: OptionButton
var _cap: SpinBox
var _vitesse: SpinBox
var _bouton_placer: Button
var _motif_refus: Label               # motif du dernier point refusé, gardé jusqu'au point suivant ou au désarmement
var _liste: ItemList
var _bouton_retirer: Button
var _id_ajout := -1
var _nom_ajoute := ""
var _signature_liste := ""


func _init() -> void:
	add_theme_constant_override("separation", 6)
	_construire()


func _construire() -> void:
	add_child(_titre("AJOUTER UN NAVIRE DE TRAFIC"))
	var ligne_modele := HBoxContainer.new()
	ligne_modele.add_theme_constant_override("separation", 4)
	add_child(ligne_modele)
	_modeles = _liste_deroulante()
	_modeles.name = "ModelesPnj"
	_modeles.tooltip_text = "Modèle de la bibliothèque"
	_modeles.item_selected.connect(func(_i: int) -> void: _remplir_livrees())
	ligne_modele.add_child(_modeles)
	_livrees = _liste_deroulante()
	_livrees.name = "LivreesPnj"
	_livrees.tooltip_text = "Livrée : au hasard (tirée par le serveur) ou l'une des livrées du modèle"
	ligne_modele.add_child(_livrees)
	var ligne_cap := HBoxContainer.new()
	ligne_cap.add_theme_constant_override("separation", 4)
	add_child(ligne_cap)
	_cap = _spin(0.0, 359.0, 1.0)
	_cap.name = "CapPnj"
	_cap.prefix = "Cap vrai"
	_cap.suffix = "°"
	_cap.value_changed.connect(func(_v: float) -> void: _maj_trace())
	ligne_cap.add_child(_cap)
	_vitesse = _spin(0.0, RoutePnj.VITESSE_MAX_NOEUDS, 0.5)
	_vitesse.name = "VitessePnj"
	_vitesse.prefix = "Vitesse"
	_vitesse.suffix = "nd"
	_vitesse.value = VITESSE_DEFAUT_NOEUDS
	ligne_cap.add_child(_vitesse)
	_bouton_placer = _bouton("Placer sur la carte", func() -> void: regler_placement(not placement))
	_bouton_placer.name = "BoutonPlacerPnj"
	_bouton_placer.tooltip_text = "Un clic gauche sur la carte ajoute le navire de trafic à ce point (préparation ou en direct)"
	add_child(_bouton_placer)
	_motif_refus = _etiquette("")
	_motif_refus.name = "MotifRefusPnj"
	_motif_refus.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_motif_refus.add_theme_color_override("font_color", Habillage.ALERTE)
	_motif_refus.visible = false
	add_child(_motif_refus)
	add_child(_titre("TRAFIC"))
	_liste = ItemList.new()
	_liste.name = "ListePnj"
	_liste.custom_minimum_size = Vector2(0, 88)
	_liste.focus_mode = Control.FOCUS_NONE
	_liste.item_selected.connect(func(i: int) -> void: choisir(noms[i] if i >= 0 and i < noms.size() else "", true))
	add_child(_liste)
	_bouton_retirer = _bouton("Retirer le navire", func() -> void: retirer())
	_bouton_retirer.name = "BoutonRetirerPnj"
	_bouton_retirer.tooltip_text = "Retirer le navire de trafic choisi (préparation, ou en direct)"
	add_child(_bouton_retirer)
	editeur = EditeurRoute.new()
	editeur.name = "EditeurRoute"
	editeur.vitesse_defaut = VITESSE_DEFAUT_NOEUDS * NOEUD
	editeur.change.connect(_maj_trace)
	add_child(editeur)
	_afficher()


## Branche le panneau sur le client (messages, accusés) et la carte (couche des routes, gestes).
func brancher(client_pytheas: Node, carte_2d: Control) -> void:
	client = client_pytheas
	carte = carte_2d
	editeur.client = client
	editeur.carte = carte
	trace = TraceRoutes.new()
	trace.name = "TraceRoutes"
	trace.carte = carte
	carte.call("ajouter_couche", trace)
	carte.connect("vue_changee", trace.queue_redraw)
	carte.set("intercepteur_souris", souris)
	client.connect("accuse_recu", func(accuse: Protocole.Accuse) -> void:
		editeur.recevoir_accuse(accuse.id)
		if accuse.id == _id_ajout and _id_ajout >= 0:
			_id_ajout = -1
			print("INSTRUCTEUR TRAFIC %s ajouté (accusé)" % _nom_ajoute)
			regler_placement(false))
	client.connect("erreur_recue", func(erreur: Protocole.ErreurServeur) -> void:
		editeur.recevoir_erreur(erreur.id)
		if erreur.id == _id_ajout and _id_ajout >= 0:
			_id_ajout = -1
			_nom_ajoute = ""
			_motif_refus.text = "Point refusé : " + erreur.message     # le mode reste armé : un autre point
			_motif_refus.visible = true)


# --- Données reçues ----------------------------------------------------------------------------------------

func actualiser_salle(nouvelle: Protocole.Salle) -> void:
	salle = nouvelle
	_remplir_modeles()
	_actualiser()


func actualiser_etat(nouvel: Protocole.Etat) -> void:
	etat = nouvel
	_actualiser()


func actualiser_navires(description: Protocole.Navires) -> void:
	navires = description
	_actualiser()


## Plus de session : rien n'est envoyé, modes coupés.
func oublier() -> void:
	salle = null
	etat = null
	regler_placement(false)
	editeur.regler_tracer(false)
	_actualiser()


## Vrai si un PNJ peut être ajouté, retiré ou routé : session établie, salle reçue (préparation ou exercice en cours,
## en pause ou non).
func envoi_possible() -> bool:
	return client != null and client.call("session_etablie") and salle != null


## Vrai pendant l'exercice (lancé, en pause ou non) ; faux en préparation.
func en_cours() -> bool:
	return salle != null and salle.en_cours()


## Noms des navires attribués à une cabine (jamais des PNJ).
func _noms_cabines() -> Dictionary:
	var pris := {}
	if salle == null:
		return pris
	for c in salle.cabines:
		pris[c.navire] = true
	for nv in salle.preparation.navires:
		if not nv.cabine.is_empty():
			pris[nv.nom] = true
	return pris


## PNJ de la liste : préparation : navires de la préparation sans cabine ; exercice : navires publiés sans cabine.
func lister_pnj() -> Array[String]:
	var liste: Array[String] = []
	if salle == null:
		return liste
	var cabines := _noms_cabines()
	if en_cours() and etat != null:
		for nv in etat.navires:
			if not cabines.has(nv.nom):
				liste.append(nv.nom)
	else:
		for nv in salle.preparation.navires:
			if nv.cabine.is_empty():
				liste.append(nv.nom)
	return liste


## Route en vigueur d'un PNJ (forme canonique ; {} : sans route).
func route_en_vigueur(nom: String) -> Dictionary:
	if salle == null:
		return {}
	if en_cours():
		return RoutePnj.copie(salle.routes.get(nom))
	var nv := salle.preparation.navire(nom)
	return RoutePnj.copie(nv.route) if nv != null else {}


## Position (n, e) publiée d'un navire (état, sinon préparation) ; NAN si inconnue.
func position(nom: String) -> Vector2:
	var etat_navire := etat.navire(nom) if etat != null else null
	if etat_navire != null and is_finite(etat_navire.n) and is_finite(etat_navire.e):
		return Vector2(etat_navire.n, etat_navire.e)
	var nv := salle.preparation.navire(nom) if salle != null and not en_cours() else null
	return Vector2(nv.n, nv.e) if nv != null else Vector2(NAN, NAN)


## Convergence publiée (cap vrai − cap grille), celle du premier navire de l'état (0 sans état).
func convergence() -> float:
	if etat != null:
		for nv in etat.navires:
			if is_finite(nv.cap_vrai) and is_finite(nv.cap_grille):
				return nv.convergence()
	return 0.0


func _actualiser() -> void:
	noms = lister_pnj()
	if not choisi.is_empty() and not choisi in noms and choisi != _nom_ajoute:
		choisi = ""
	editeur.envoi_possible = envoi_possible()
	editeur.position_navire = position(choisi) if not choisi.is_empty() else Vector2(NAN, NAN)
	editeur.gamma = convergence()
	editeur.editer(choisi if choisi in noms else "", route_en_vigueur(choisi))
	_afficher()
	_maj_trace()


## Choisit le PNJ `nom` ("" : aucun, ou navire qui n'est pas un PNJ) ; `depuis_liste` : le poste en est prévenu.
func choisir(nom: String, depuis_liste := false) -> void:
	if not nom in noms and (nom != _nom_ajoute or nom.is_empty()):
		nom = ""                                   # pas un PNJ (ni un PNJ dont l'ajout attend sa publication)
	var change := nom != choisi
	choisi = nom
	if change:
		editeur.regler_tracer(false)
		editeur.position_navire = position(choisi) if not choisi.is_empty() else Vector2(NAN, NAN)
		editeur.editer(choisi if choisi in noms else "", route_en_vigueur(choisi))
		_afficher()
		_maj_trace()
	if depuis_liste and not nom.is_empty():
		pnj_choisi.emit(nom)


# --- Ajout et retrait ----------------------------------------------------------------------------------------

func regler_placement(actif: bool) -> void:
	placement = actif and envoi_possible()
	if not placement:
		_motif_refus.visible = false
	if placement:
		editeur.regler_tracer(false)
	_afficher()
	_maj_trace()


## Nom libre pour un PNJ du modèle `modele` : « modele_1 », « modele_2 »… (aucun navire de la préparation, de l'état
## ni de la description des navires ne le porte).
func nom_libre(modele: String) -> String:
	var pris := {}
	if salle != null:
		for nv in salle.preparation.navires:
			pris[nv.nom] = true
	if etat != null:
		for nv in etat.navires:
			pris[nv.nom] = true
	if navires != null:
		for d in navires.liste:
			pris[d.nom] = true
	if not _nom_ajoute.is_empty():
		pris[_nom_ajoute] = true                   # ajout envoyé, pas encore publié
	var k := 1
	while pris.has("%s_%d" % [modele, k]):
		k += 1
	return "%s_%d" % [modele, k]


## Modèle choisi dans la liste ("" : aucun).
func modele_choisi() -> String:
	if salle == null or _modeles.selected < 0 or _modeles.selected >= salle.modeles.size():
		return ""
	return str(salle.modeles[_modeles.selected]["modele"])


## Livrée choisie : Protocole.LIVREE_HASARD (premier élément) ou le nom d'une livrée du modèle.
func livree_choisie() -> String:
	if _livrees.selected <= 0:
		return Protocole.LIVREE_HASARD
	return str(_livrees.get_item_metadata(_livrees.selected))


## Ajoute un PNJ au point (n, e) du plan de calcul, au cap et à la vitesse du panneau, sans route (message pnj
## « ajouter ») ; rend son nom ("" si rien n'est envoyé). Le PNJ devient le PNJ choisi.
func ajouter_au_point(n: float, e: float) -> String:
	var modele := modele_choisi()
	if not envoi_possible() or modele.is_empty():
		return ""
	var titre := modele
	for m: Dictionary in salle.modeles:
		if m["modele"] == modele:
			titre = str(m.get("titre", modele))
	var nom := nom_libre(modele)
	var navire := {"nom": nom, "modele": modele, "titre": titre, "n": n, "e": e, "cap": deg_to_rad(_cap.value),
			"vitesse": _vitesse.value * NOEUD, "livree": livree_choisie(), "route": null}
	var id: int = client.call("envoyer_pnj", "ajouter", navire)
	if id < 0:
		return ""
	_id_ajout = id
	_nom_ajoute = nom
	_motif_refus.visible = false
	print("INSTRUCTEUR TRAFIC %s (%s, livrée %s) ajouté (id %d) en n=%.1f e=%.1f, cap %03d°, %s nd%s" % [nom, modele,
			navire["livree"], id, n, e, roundi(_cap.value) % 360, Unites.nombre(_vitesse.value, 1),
			" en direct" if en_cours() else ""])
	choisi = nom
	pnj_choisi.emit(nom)
	_actualiser()
	return nom


## Retire le PNJ `nom` (défaut : le PNJ choisi) ; rend l'id du message, ou −1.
func retirer(nom := "") -> int:
	if nom.is_empty():
		nom = choisi
	if nom.is_empty() or not envoi_possible() or not nom in noms:
		return -1
	var id: int = client.call("envoyer_pnj", "retirer", nom)
	if id >= 0:
		print("INSTRUCTEUR TRAFIC %s retiré (id %d)%s" % [nom, id, " en direct" if en_cours() else ""])
	return id


# --- Gestes sur la carte (Carte2D.intercepteur_souris) ----------------------------------------------------------

## Événement de souris sur la carte ; vrai s'il est pris par le panneau (placement d'un PNJ, éditeur de route).
func souris(event: InputEventMouse) -> bool:
	if event is InputEventMouseMotion and trace != null:
		var plan: Vector2 = carte.call("plan_depuis_ecran", event.position)
		trace.curseur = plan
		if placement or editeur.tracer:
			trace.queue_redraw()
	if not is_visible_in_tree():
		return false
	if placement:
		if event is InputEventMouseButton and (event as InputEventMouseButton).button_index == MOUSE_BUTTON_LEFT:
			if (event as InputEventMouseButton).pressed and _id_ajout < 0:     # un ajout à la fois
				var point: Vector2 = carte.call("plan_depuis_ecran", event.position)
				ajouter_au_point(point.x, point.y)
			return true
		return false
	return editeur.souris(event)


func _unhandled_key_input(event: InputEvent) -> void:
	if placement and event is InputEventKey and event.pressed and (event as InputEventKey).keycode == KEY_ESCAPE:
		regler_placement(false)
		get_viewport().set_input_as_handled()


# --- Affichage -----------------------------------------------------------------------------------------------

func _remplir_modeles() -> void:
	if salle == null:
		return
	var avant := modele_choisi()
	var signature := var_to_str(salle.modeles)
	if _modeles.get_meta("signature", "") == signature:
		return
	_modeles.set_meta("signature", signature)
	_modeles.clear()
	for m: Dictionary in salle.modeles:
		var titre := str(m.get("titre", m["modele"]))
		_modeles.add_item(titre if titre == str(m["modele"]) else "%s (%s)" % [titre, m["modele"]])
		if str(m["modele"]) == avant:
			_modeles.select(_modeles.item_count - 1)
	if _modeles.selected < 0 and _modeles.item_count > 0:
		_modeles.select(0)
	_remplir_livrees()


## Livrées du modèle choisi : « Au hasard » d'abord (défaut), puis les livrées nommées (salle.modeles[i].livrees).
func _remplir_livrees() -> void:
	var avant := livree_choisie() if _livrees.item_count > 0 else Protocole.LIVREE_HASARD
	_livrees.clear()
	_livrees.add_item("Au hasard")
	_livrees.set_item_metadata(0, Protocole.LIVREE_HASARD)
	if salle != null and _modeles.selected >= 0 and _modeles.selected < salle.modeles.size():
		for livree: Variant in salle.modeles[_modeles.selected].get("livrees", PackedStringArray()):
			_livrees.add_item(texte_livree(str(livree)))
			_livrees.set_item_metadata(_livrees.item_count - 1, str(livree))
			if str(livree) == avant:
				_livrees.select(_livrees.item_count - 1)
	if _livrees.selected < 0:
		_livrees.select(0)


## Nom de livrée en clair : « ligne_bleue » → « Ligne bleue » ; hasard → « au hasard » ; "" → « du modèle ».
static func texte_livree(livree: String) -> String:
	if livree == Protocole.LIVREE_HASARD:
		return "au hasard"
	if livree.is_empty():
		return "du modèle"
	var texte := livree.replace("_", " ")
	return texte.substr(0, 1).to_upper() + texte.substr(1)


## Ligne de la liste : « kvlcc2_2 — KVLCC2 · vers le point 2 · 4 points, boucler · Ligne bleue » (phase publiée
## pendant l'exercice seulement).
func texte_ligne(nom: String) -> String:
	var morceaux := PackedStringArray([nom])
	var description := navires.navire(nom) if navires != null else null
	var prepare := salle.preparation.navire(nom) if salle != null else null
	var titre := description.titre if description != null and not description.titre.is_empty() \
			else (prepare.titre if prepare != null else "")
	if not titre.is_empty() and titre != nom:
		morceaux[0] = "%s — %s" % [nom, titre]
	var livree := ""
	if en_cours() and description != null:
		livree = description.livree
	elif prepare != null:
		livree = prepare.livree
	elif description != null:
		livree = description.livree
	morceaux.append(RoutePnj.resume(route_en_vigueur(nom)))
	if not livree.is_empty():
		morceaux.append(texte_livree(livree))
	var etat_navire := etat.navire(nom) if etat != null and en_cours() else null
	if etat_navire != null:                    # exercice : phase publiée d'abord
		var phase := RoutePnj.texte_phase(etat_navire.route)
		if not phase.is_empty():
			morceaux.insert(1, phase)
	return "  ·  ".join(morceaux)


func _afficher() -> void:
	if _liste == null:
		return
	var lignes := PackedStringArray()
	for nom in noms:
		lignes.append(texte_ligne(nom))
	var signature := "\n".join(lignes) + "|" + choisi
	if signature != _signature_liste:
		_signature_liste = signature
		_liste.clear()
		for i in lignes.size():
			_liste.add_item(lignes[i])
			_liste.set_item_tooltip(i, lignes[i])
			if noms[i] == choisi:
				_liste.select(i)
	var possible := envoi_possible()
	_bouton_placer.disabled = not possible or modele_choisi().is_empty()
	_bouton_placer.theme_type_variation = &"BoutonActif" if placement else &""
	_bouton_placer.text = "Clic sur la carte — Échap : annuler" if placement else "Placer sur la carte"
	_bouton_retirer.disabled = not possible or choisi.is_empty()


## Données du tracé : routes de tous les PNJ (brouillon de l'éditeur pour le PNJ choisi), point visé publié.
func _maj_trace() -> void:
	if trace == null:
		return
	var routes: Array[Dictionary] = []
	for nom in noms:
		var route := editeur.route if nom == choisi and editeur.nom == nom else route_en_vigueur(nom)
		var vise := -1
		var etat_navire := etat.navire(nom) if etat != null and en_cours() else null
		if etat_navire != null and not etat_navire.route.is_empty():
			vise = int(etat_navire.route.get("point", -1))
		routes.append({"nom": nom, "route": route, "depart": position(nom), "point": vise, "en_cours": en_cours()})
	trace.routes = routes
	trace.choisi = choisi
	trace.point_choisi = editeur.point_choisi
	trace.insertion = editeur.rang_insertion()
	trace.gamma = convergence()
	trace.placement = placement
	trace.cap_fantome = deg_to_rad(_cap.value)
	trace.queue_redraw()


# --- Éléments ----------------------------------------------------------------------------------------------

func _titre(texte: String) -> Label:
	var etiquette := _etiquette(texte)
	etiquette.add_theme_color_override("font_color", Habillage.ACCENT)
	return etiquette


func _etiquette(texte: String) -> Label:
	var etiquette := Label.new()
	etiquette.text = texte
	return etiquette


func _bouton(texte: String, action: Callable) -> Button:
	var bouton := Button.new()
	bouton.text = texte
	bouton.focus_mode = Control.FOCUS_NONE
	bouton.pressed.connect(action)
	return bouton


func _spin(minimum: float, maximum: float, pas: float) -> SpinBox:
	var spin := SpinBox.new()
	spin.min_value = minimum
	spin.max_value = maximum
	spin.step = pas
	spin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return spin


func _liste_deroulante() -> OptionButton:
	var liste := OptionButton.new()
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	liste.clip_text = true
	liste.fit_to_longest_item = false
	liste.custom_minimum_size = Vector2(80.0, 0.0)
	return liste
