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
# 0.26.0 : statut de navigation au départ (« Par défaut » : en pêche pour un navire de pêche, en route sinon) envoyé à
# l'ajout ; navire choisi : livrée changée en place (message pnj « livree », préparation ou en direct) et, en
# préparation, statut au départ (signal statut_change : le poste change sa préparation) ; en cours d'exercice, le statut
# ne change qu'au passage d'un point de route (editeur_route.gd). ETDEL, 14/11/2026 : à côté, cap vrai initial du navire
# choisi, changé en place en préparation (signal cap_change) ; en cours, cap vrai publié, grisé ; vitesse du navire sans
# route à côté (signal vitesse_change : préparation, ou message deplacer sur place en cours) ; avec une route, la
# vitesse est celle de l'éditeur de route. Liste : statut en vigueur (vérité de l'état ; statut de la préparation avant le
# lancement) et livrée appliquée ; navire invalide de la préparation en rouge, motif en infobulle.
extends VBoxContainer

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const RoutePnj := preload("res://instructeur/pnj/route_pnj.gd")
const EditeurRoute := preload("res://instructeur/pnj/editeur_route.gd")
const TraceRoutes := preload("res://instructeur/pnj/trace_routes.gd")

## PNJ choisi dans la liste (le poste en fait son navire choisi).
signal pnj_choisi(nom: String)
## 0.26.0 : statut au départ du navire `nom` choisi en préparation ("" : par défaut) ; le poste change sa préparation.
signal statut_change(nom: String, statut: String)
## Cap vrai initial (rad) du navire `nom` choisi en préparation ; le poste change sa préparation.
signal cap_change(nom: String, cap: float)
signal nom_ais_change(nom: String, nom_ais: String)     # préparation : nom propre à l'exercice du navire choisi
## Vitesse (m/s) du navire `nom` choisi, sans route ; le poste la change (préparation) ou le déplace sur place (exercice).
signal vitesse_change(nom: String, vitesse: float)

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
var _nom_ais: LineEdit                # navire à placer
var _nom_ais_choisi: LineEdit         # navire choisi (préparation)
var _statut: OptionButton
var _livree_choisi: OptionButton      # navire choisi : livrée changée en place
var _statut_choisi: OptionButton      # navire choisi : statut au départ (préparation), statut en vigueur (exercice)
var _cap_choisi: SpinBox              # navire choisi : cap vrai initial (préparation), cap vrai publié (exercice)
var _vitesse_choisi: SpinBox          # navire choisi sans route : vitesse (préparation), vitesse fond publiée (exercice)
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
	_statut = _liste_statuts()
	_statut.name = "StatutPnj"
	_statut.tooltip_text = "Statut de navigation au départ (feux, marques, AIS) ; par défaut : en pêche pour un " \
			+ "navire de pêche, en route sinon"
	add_child(_statut)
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
	_nom_ais = PosteInstructeur.champ_nom_ais()
	_nom_ais.tooltip_text = "Nom du navire à placer, émis à l'AIS ; vide : celui du modèle"
	add_child(_nom_ais)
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
	_liste.custom_minimum_size = Vector2(0, 8 * 28)      # huit lignes au moins ; au-delà, la hauteur libre de la colonne
	_liste.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_liste.focus_mode = Control.FOCUS_NONE
	_liste.item_selected.connect(func(i: int) -> void: choisir(noms[i] if i >= 0 and i < noms.size() else "", true))
	add_child(_liste)
	var ligne_choisi := HBoxContainer.new()
	ligne_choisi.add_theme_constant_override("separation", 4)
	add_child(ligne_choisi)
	_livree_choisi = _liste_deroulante()
	_livree_choisi.name = "LivreeChoisi"
	_livree_choisi.tooltip_text = "Livrée du navire choisi, changée en place (préparation ou en direct)"
	_livree_choisi.item_selected.connect(func(i: int) -> void:
			changer_livree(str(_livree_choisi.get_item_metadata(i))))
	ligne_choisi.add_child(_livree_choisi)
	_statut_choisi = _liste_statuts()
	_statut_choisi.name = "StatutChoisi"
	_statut_choisi.item_selected.connect(func(i: int) -> void:
			if not choisi.is_empty():
				statut_change.emit(choisi, "" if i <= 0 else Protocole.STATUTS_TRAFIC[i - 1]))
	ligne_choisi.add_child(_statut_choisi)
	_cap_choisi = _spin(0.0, 359.0, 1.0)
	_cap_choisi.name = "CapChoisi"
	_cap_choisi.suffix = "°"
	_cap_choisi.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_cap_choisi.value_changed.connect(func(valeur: float) -> void:
			if not choisi.is_empty():
				cap_change.emit(choisi, deg_to_rad(valeur)))
	ligne_choisi.add_child(_cap_choisi)
	_vitesse_choisi = _spin(0.0, RoutePnj.VITESSE_MAX_NOEUDS, 0.5)
	_vitesse_choisi.name = "VitesseChoisi"
	_vitesse_choisi.suffix = "nd"
	_vitesse_choisi.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_vitesse_choisi.value_changed.connect(func(valeur: float) -> void:
			if not choisi.is_empty():
				vitesse_change.emit(choisi, valeur * NOEUD))
	ligne_choisi.add_child(_vitesse_choisi)
	_nom_ais_choisi = PosteInstructeur.champ_nom_ais()
	_nom_ais_choisi.name = "NomAisChoisi"
	_nom_ais_choisi.text_submitted.connect(func(_t: String) -> void: _nom_ais_choisi.release_focus())
	_nom_ais_choisi.focus_exited.connect(func() -> void:
			if not choisi.is_empty():
				nom_ais_change.emit(choisi, _nom_ais_choisi.text))
	add_child(_nom_ais_choisi)
	_bouton_retirer = _bouton("Retirer le navire", func() -> void: retirer())
	_bouton_retirer.name = "BoutonRetirerPnj"
	_bouton_retirer.tooltip_text = "Retirer le navire de trafic choisi (préparation, ou en direct)"
	add_child(_bouton_retirer)
	editeur = EditeurRoute.new()
	editeur.name = "EditeurRoute"
	editeur.vitesse_defaut = VITESSE_DEFAUT_NOEUDS * NOEUD
	editeur.change.connect(func() -> void:
			if editeur.tracer and placement:
				regler_placement(false)      # un seul mode armé : « Tracer » désarme « Placer »
			_maj_trace())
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
			print("INSTRUCTEUR TRAFIC %s ajouté (accusé)" % _nom_ajoute))      # le mode reste armé : navires de suite
	client.connect("erreur_recue", func(erreur: Protocole.ErreurServeur) -> void:
		editeur.recevoir_erreur(erreur)
		if erreur.id == _id_ajout and _id_ajout >= 0:
			_id_ajout = -1
			_nom_ajoute = ""
			_motif_refus.text = "Refusé : " + erreur.message     # le mode reste armé : un autre point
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


## 0.26.0 : statut au départ choisi ("" : par défaut, sinon l'un de Protocole.STATUTS_TRAFIC).
func statut_choisi() -> String:
	return "" if _statut.selected <= 0 else Protocole.STATUTS_TRAFIC[_statut.selected - 1]


## 0.26.0 : livrée du navire choisi changée en place (message pnj « livree » : "", une livrée du modèle ou
## LIVREE_HASARD) ; rend l'id du message, ou −1 (rien à changer).
func changer_livree(livree: String) -> int:
	if choisi.is_empty() or not envoi_possible() or (livree == livree_de(choisi) and livree != Protocole.LIVREE_HASARD):
		return -1
	var id: int = client.call("envoyer_pnj", Protocole.ACTION_LIVREE, choisi, livree)
	if id >= 0:
		print("INSTRUCTEUR TRAFIC livrée de %s : %s (id %d)" % [choisi, texte_livree(livree), id])
	return id


## Livrée d'un navire : appliquée (description publiée) pendant l'exercice, demandée par la préparation avant.
func livree_de(nom: String) -> String:
	var description := navires.navire(nom) if navires != null else null
	var prepare := salle.preparation.navire(nom) if salle != null else null
	if en_cours() and description != null:
		return description.livree
	if prepare != null:
		return prepare.livree
	return description.livree if description != null else ""


## Modèle d'un navire (préparation, sinon description publiée) ; "" s'il est inconnu.
func modele_de(nom: String) -> String:
	var prepare := salle.preparation.navire(nom) if salle != null else null
	if prepare != null:
		return prepare.modele
	var description := navires.navire(nom) if navires != null else null
	return description.modele if description != null else ""


## Statut d'un navire : en vigueur (vérité de l'état) pendant l'exercice, au départ (préparation) avant.
func statut_de(nom: String) -> String:
	var etat_navire := etat.navire(nom) if etat != null and en_cours() else null
	if etat_navire != null:
		return etat_navire.statut
	var prepare := salle.preparation.navire(nom) if salle != null and not en_cours() else null
	return prepare.statut if prepare != null else ""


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
			"vitesse": _vitesse.value * NOEUD, "livree": livree_choisie(), "route": null, "statut": statut_choisi(),
			"nom_ais": _nom_ais.text.strip_edges()}
	var id: int = client.call("envoyer_pnj", "ajouter", navire)
	if id < 0:
		return ""
	_id_ajout = id
	_nom_ajoute = nom
	_nom_ais.text = ""                         # le suivant ne reprend pas ce nom
	_motif_refus.visible = false
	print("INSTRUCTEUR TRAFIC %s (%s, livrée %s, statut %s) ajouté (id %d) en n=%.1f e=%.1f, cap %03d°, %s nd%s" % [nom,
			modele, navire["livree"], RoutePnj.texte_statut(navire["statut"]), id, n, e, roundi(_cap.value) % 360,
			Unites.nombre(_vitesse.value, 1), " en direct" if en_cours() else ""])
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


## _input : Échap désarme même si un champ numérique a le focus (il garde son texte, appliqué au clic suivant).
func _input(event: InputEvent) -> void:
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


## Ligne de la liste : « kvlcc2_2 — KVLCC2 · vers le point 2 · En route · 4 points, boucler · Ligne bleue » (phase
## publiée pendant l'exercice seulement ; statut en vigueur, ou au départ s'il est donné en préparation).
func texte_ligne(nom: String) -> String:
	var morceaux := PackedStringArray([nom])
	var description := navires.navire(nom) if navires != null else null
	var prepare := salle.preparation.navire(nom) if salle != null else null
	var titre := description.titre if description != null and not description.titre.is_empty() \
			else (prepare.titre if prepare != null else "")
	if not titre.is_empty() and titre != nom:
		morceaux[0] = "%s — %s" % [nom, titre]
	var statut := statut_de(nom)
	if not statut.is_empty():
		morceaux.append(RoutePnj.texte_statut(statut))
	var vitesse := vitesse_de(nom) if not en_cours() else NAN      # exercice : la liste ne suit pas la vitesse (10 Hz)
	if is_finite(vitesse):
		morceaux.append(Unites.nombre(vitesse / NOEUD, 1) + " nd")
	morceaux.append(RoutePnj.resume(route_en_vigueur(nom)))
	var livree := livree_de(nom)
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
	var motifs := PackedStringArray()
	for nom in noms:
		var prepare := salle.preparation.navire(nom) if salle != null and not en_cours() else null
		motifs.append(prepare.motif if prepare != null else "")
	var signature := "\n".join(lignes) + "|" + "\n".join(motifs) + "|" + choisi
	if signature != _signature_liste:
		_signature_liste = signature
		_liste.clear()
		for i in lignes.size():
			_liste.add_item(lignes[i])
			_liste.set_item_tooltip(i, lignes[i])
			if not motifs[i].is_empty():          # 0.31.0 : navire invalide de la préparation, gardé sans être construit
				# choisi : rouge éclairci, lisible sur la surbrillance
				_liste.set_item_custom_fg_color(i, Habillage.ALERTE.lightened(0.55) if noms[i] == choisi else Habillage.ALERTE)
				_liste.set_item_tooltip(i, "Invalide, non chargé : " + motifs[i])
			if noms[i] == choisi:
				_liste.select(i)
				_liste.ensure_current_is_visible()
	var possible := envoi_possible()
	_bouton_placer.disabled = not possible or modele_choisi().is_empty()
	_bouton_placer.theme_type_variation = &"BoutonActif" if placement else &""
	_bouton_placer.text = "Clic sur la carte — Échap : annuler" if placement else "Placer sur la carte"
	_bouton_retirer.disabled = not possible or choisi.is_empty()
	_afficher_choisi(possible)


## 0.26.0 : livrée et statut du navire choisi ; le statut ne se change qu'en préparation.
func _afficher_choisi(possible: bool) -> void:
	var modele := modele_de(choisi) if not choisi.is_empty() else ""
	var livrees: Variant = PackedStringArray()
	if salle != null:
		for m: Dictionary in salle.modeles:
			if m["modele"] == modele:
				livrees = m.get("livrees", PackedStringArray())
	var signature := modele + "|" + var_to_str(livrees)
	if _livree_choisi.get_meta("signature", "") != signature:
		_livree_choisi.set_meta("signature", signature)
		_livree_choisi.clear()
		_livree_choisi.add_item("Livrée du modèle")
		_livree_choisi.set_item_metadata(0, "")
		_livree_choisi.add_item("Au hasard")
		_livree_choisi.set_item_metadata(1, Protocole.LIVREE_HASARD)
		for livree: Variant in livrees:
			_livree_choisi.add_item(texte_livree(str(livree)))
			_livree_choisi.set_item_metadata(_livree_choisi.item_count - 1, str(livree))
	var actuelle := livree_de(choisi) if not choisi.is_empty() else ""
	var rang := 0
	for i in _livree_choisi.item_count:
		if str(_livree_choisi.get_item_metadata(i)) == actuelle:
			rang = i
	_livree_choisi.select(rang)
	_livree_choisi.disabled = not possible or choisi.is_empty()
	_statut_choisi.select(Protocole.STATUTS_TRAFIC.find(statut_de(choisi)) + 1 if not choisi.is_empty() else 0)
	_statut_choisi.disabled = not possible or choisi.is_empty() or en_cours()
	_statut_choisi.tooltip_text = ("Statut en vigueur (vérité) ; il change au passage d'un point de route" if en_cours()
			else "Statut de navigation au départ du navire choisi (préparation)")
	var cap := cap_de(choisi) if not choisi.is_empty() else NAN
	if is_finite(cap) and not _cap_choisi.get_line_edit().has_focus():
		_cap_choisi.set_value_no_signal(fposmod(roundf(rad_to_deg(cap)), 360.0))
	_cap_choisi.editable = possible and not choisi.is_empty() and not en_cours()
	_cap_choisi.tooltip_text = ("Cap vrai en vigueur (vérité)" if en_cours()
			else "Cap vrai initial du navire choisi (préparation)")
	var prepare := salle.preparation.navire(choisi) if salle != null else null
	if not _nom_ais_choisi.has_focus():
		_nom_ais_choisi.text = prepare.nom_ais if prepare != null else ""
	_nom_ais_choisi.editable = possible and not en_cours() and not choisi.is_empty()
	var vitesse := vitesse_de(choisi) if not choisi.is_empty() else NAN
	if is_finite(vitesse) and not _vitesse_choisi.get_line_edit().has_focus():
		_vitesse_choisi.set_value_no_signal(roundf(vitesse / NOEUD * 10.0) / 10.0)
	# Sans route seulement : avec une route, la vitesse est celle de ses segments (éditeur de route).
	_vitesse_choisi.editable = possible and not choisi.is_empty() and RoutePnj.nombre_points(route_en_vigueur(choisi)) == 0
	_vitesse_choisi.tooltip_text = ("Vitesse du navire choisi sans route (exercice : il est déplacé sur place à cette vitesse)"
			if en_cours() else "Vitesse au départ du navire choisi sans route (préparation)")


## Vitesse fond (m/s) d'un navire : publiée (vérité de l'état) pendant l'exercice, de départ (préparation) avant ; NAN inconnue.
func vitesse_de(nom: String) -> float:
	var etat_navire := etat.navire(nom) if etat != null and en_cours() else null
	if etat_navire != null:
		return etat_navire.vitesse_fond
	var prepare := salle.preparation.navire(nom) if salle != null and not en_cours() else null
	return prepare.vitesse if prepare != null else NAN


## Cap vrai (rad) d'un navire : publié (vérité de l'état) pendant l'exercice, initial (préparation) avant ; NAN inconnu.
func cap_de(nom: String) -> float:
	var etat_navire := etat.navire(nom) if etat != null and en_cours() else null
	if etat_navire != null:
		return etat_navire.cap_vrai
	var prepare := salle.preparation.navire(nom) if salle != null and not en_cours() else null
	return prepare.cap if prepare != null else NAN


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


## Liste des statuts : « Par défaut », puis Protocole.STATUTS_TRAFIC en clair.
func _liste_statuts() -> OptionButton:
	var liste := _liste_deroulante()
	liste.add_item(RoutePnj.texte_statut(""))
	for statut: String in Protocole.STATUTS_TRAFIC:
		liste.add_item(RoutePnj.texte_statut(statut))
	return liste
