# ETDEL © 2026 — outil hors jeu : essai de bout en bout sans affichage d'un poste connecté à un serveur qui sert une zone du monde
#
#   godot --headless --path phileas --script res://outils/verifier_monde_reseau.gd -- --serveur 127.0.0.1 --port-tcp N
#       --port-udp M --role tout_en_un --navire propre --passerelle --sans-reglages
#
# Ouvre le poste réel (poste/poste.tscn, options ci-dessus) et contrôle : zone reçue avec son plan ; navire joué dans
# l'emprise de la zone et à flot (sondeur : SOUS_QUILLE_MIN) ; position WGS84 rendue par le poste depuis (n, e)
# égale à celle du serveur, et l'inverse ; convergence du poste égale à cap vrai − cap grille ; fenêtre à vue 3D : les
# tuiles à portée du navire affichées ; balisage (0.29.0, balisage.json et banque/catalogue.json relus dans le dossier du serveur) : chaque
# objet posé, avec le modèle de la banque que nomme `modele` (triangles du catalogue, sans nœud de collision), à sa place à
# ECART_BALISAGE près (x, y moins la position du navire ; flottant au niveau de l'eau, fixe à sa cote, voyant et feu aux nœuds du
# modèle de leur support, à la hauteur qu'en donne le catalogue), chaque feu vu allumé ou éteint comme le dit sa `sequence` à
# l'heure de simulation, sur un cycle du plus long, et éteint quand l'œil est hors de son secteur ou de sa portée lumineuse. Les feux ne se voient que de nuit : serveur lancé avec --debut de nuit.
# Remarquables (0.29.0) : contrôle de verifier_tuiles_monde.gd (`remarquables`) sur les placements de l'index du dossier du serveur,
# puis tuiles retirées : seuls les placements restent affichés.
# Rôle tout_en_un : (n, e) et WGS84 sont ceux du serveur ; rôle conning : (n, e) vient
# du GPS par le plan de la zone (chemin de la cabine), le contrôle WGS84 se réduit alors à un aller et retour.
# Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const ControleTuiles := preload("res://outils/verifier_tuiles_monde.gd")

## s : délai au plus (connexion, premier état, tuiles).
const DELAI := 90.0
## m : hauteur d'eau minimale sous la quille, au plus court des transducteurs du sondeur : navire à flot.
const SOUS_QUILLE_MIN := 0.0
## m : écart admis entre la position du poste et celle du serveur (n, e publiés au centimètre, lat et lon à 1e-8°).
const ECART_POSITION := 0.02
## rad : écart admis sur la convergence (caps publiés à 1e-9 rad près).
const ECART_CONVERGENCE := 1.0e-6
## m : écart admis sur la place d'un objet du balisage.
const ECART_BALISAGE := 0.05
## s : un échantillon pris à moins de cette durée d'un changement de la séquence n'est pas compté (arrondi de l'heure).
const GARDE_SEQUENCE := 0.005

var _poste: Node
var _debut := 0
var _debut_feux := NAN                  # heure de simulation du premier échantillon des feux
## id_monde → échantillons [allumés justes, éteints par la séquence justes, éteints hors de vue justes, contraires, hors du
## secteur, hors de la portée lumineuse]
var _feux := {}
var _ecoute_finie := false


func _initialize() -> void:
	_debut = Time.get_ticks_msec()
	_poste = (load("res://poste/poste.tscn") as PackedScene).instantiate()
	root.add_child(_poste)


func _process(_delta: float) -> bool:
	var ecoule := (Time.get_ticks_msec() - _debut) / 1000.0
	var client: Node = _poste.get("_client")
	var passerelle: Variant = _poste.get("_passerelle")
	var decor: Variant = passerelle.decor_tuiles() if passerelle != null else null
	if decor != null:
		decor.simultanes = 1                     # rendu factice de --headless : un seul fil de chargement
	var navire: Variant = null
	if client.zone != null and client.dernier_etat != null:
		navire = client.dernier_etat.navire(client.navire_conduit)
	var pret: bool = navire != null and is_finite(navire.n) and is_finite(navire.cap_grille) \
			and (passerelle == null or decor != null)
	# Fenêtre à vue 3D : attend les tuiles à portée et les fichiers demandés (modèles des remarquables), jusqu'au délai.
	if ecoule < DELAI and (not pret or (decor != null and (_affichees(decor) == 0 or not decor.au_repos()
			or not decor.get("_demandes").is_empty()))):
		return false
	# Balisage : attend les modèles de la banque, puis écoute les feux sur un cycle du plus long (_ecouter).
	var balisage: Variant = passerelle.decor_balisage() if passerelle != null else null
	if pret and passerelle != null and not _ecoute_finie:
		if ecoule < DELAI and (balisage == null or not _ecouter(balisage, passerelle)):
			return false
		if not _ecoute_finie:
			print("verifier_monde_reseau : écoute des feux inachevée après %d s ; ECHEC" % DELAI)
	var juste := pret and _verifier(client.zone, navire, decor)
	if pret and passerelle != null:
		juste = _verifier_balisage(client.zone, passerelle) and _ecoute_finie and juste
		juste = _verifier_remarquables(client.zone, passerelle, decor) and juste
		print("verifier_monde_reseau : %s" % ("conforme" if juste else "ECHEC"))
	if not pret:
		print("verifier_monde_reseau : rien après %d s (zone %s, état %s, tuiles %s) ; ECHEC" % [DELAI,
				client.zone != null, client.dernier_etat != null, decor != null])
	client.deconnecter()
	quit(0 if juste else 1)
	return true


static func _affichees(decor: Variant) -> int:
	var total := 0
	for nombre: int in decor.bilan().values():
		total += nombre
	return total


func _verifier(zone: Variant, navire: Variant, decor: Variant) -> bool:
	var juste: bool = zone.du_monde() and not zone.plan_proj.is_empty()
	print("verifier_monde_reseau : zone %s, plan « %s » ; emprise n %d à %d, e %d à %d" % [zone.nom, zone.plan_nom,
			zone.n_min, zone.n_max, zone.e_min, zone.e_max])
	# Fond sous le navire : sondeur (sondes des transducteurs, calculées par le serveur sur ses fonds les plus fins), non la
	# grille du message « zone », faite pour l'affichage (pas doublé jusqu'à COTES_MESSAGE_MAX : 5 120 m sur manche).
	var sous_quille := INF
	for sonde: float in navire.sondes:
		sous_quille = minf(sous_quille, sonde)
	var a_flot: bool = zone.bathymetrie != null and not navire.sondes.is_empty() and sous_quille >= SOUS_QUILLE_MIN
	var dans: bool = navire.n > zone.n_min and navire.n < zone.n_max and navire.e > zone.e_min and navire.e < zone.e_max
	juste = juste and dans and a_flot
	print("verifier_monde_reseau : navire %s n = %.2f, e = %.2f ; dans l'emprise : %s ; sous la quille au sondeur %.2f m%s" % [
			navire.nom, navire.n, navire.e, dans, sous_quille, "" if dans and a_flot else " ; ECHEC"])
	# Position : (n, e) → WGS84 par le poste contre le WGS84 reçu, et retour ; écarts en mètres dans le plan.
	var geo: PackedFloat64Array = zone.wgs84_depuis_plan(navire.n, navire.e)
	var plan: PackedFloat64Array = zone.plan_depuis_wgs84(navire.lat, navire.lon)
	var ecart := maxf(absf(plan[0] - navire.n), absf(plan[1] - navire.e))
	var gamma: float = zone.convergence(navire.lat, navire.lon)
	var ecart_gamma := absf(wrapf(navire.cap_vrai - navire.cap_grille - gamma, -PI, PI))
	juste = juste and ecart < ECART_POSITION and ecart_gamma < ECART_CONVERGENCE
	print("verifier_monde_reseau : reçu %.8f, %.8f ; rendu par le poste %.8f, %.8f ; écart %.4f m" % [navire.lat,
			navire.lon, geo[0], geo[1], ecart])
	print("verifier_monde_reseau : cap vrai %.3f°, cap grille %.3f°, convergence du poste %+.4f° (écart %s rad)" % [
			rad_to_deg(navire.cap_vrai), rad_to_deg(navire.cap_grille), rad_to_deg(gamma), String.num_scientific(ecart_gamma)])
	if decor != null:
		var affichees := _affichees(decor)
		juste = juste and affichees > 0 and decor.au_repos()
		print("verifier_monde_reseau : %d tuiles affichées sur %d à l'index" % [affichees, decor.tuiles.size()])
	else:
		print("verifier_monde_reseau : %s" % ("conforme" if juste else "ECHEC"))
	return juste


## Un échantillon de chaque feu posé à l'heure de simulation affichée, une fois reçus tous les modèles de la banque (un
## objet que la vue ne sait pas poser reste « non posé » au contrôle) ; vrai quand un cycle du plus long est écoulé et
## que chaque feu vu a été vu allumé, et éteint si sa séquence a des 0 (un éclat court peut tomber entre deux images).
## Attendu allumé : allumé par sa séquence (et de nuit, ou feu de jour), l'œil dans son secteur et dans sa portée
## lumineuse à la visibilité publiée (docs/50_postes.md § 11.2, « Balisage et feux ») ; la portée géographique
## (courbure) n'est pas jouée par `visible` et n'est pas contrôlée ici.
func _ecouter(balisage: Variant, passerelle: Variant) -> bool:
	if balisage.get("_gabarits").size() < balisage.get("_chemins").size():
		return false
	var heure: float = passerelle.get("_heure")
	var oeil: Vector3 = (passerelle.get("_tete") as Node3D).global_position
	var n_oeil: float = passerelle.get("_n") - oeil.z
	var e_oeil: float = passerelle.get("_e") + oeil.x
	var visibilite: float = passerelle.get("_visibilite")
	var soleil: float = passerelle.get("_soleil_hauteur")
	var seuil := Feux.seuil(soleil)
	if is_nan(_debut_feux):
		_debut_feux = heure
	var cycle := 0.0
	var manque := false
	for f: Dictionary in balisage.feux:
		var noeud: Node3D = f["noeud"]
		var sequence: String = f["sequence"]
		cycle = maxf(cycle, sequence.length() * Feux.PAS_SEQUENCE)
		if not noeud.is_inside_tree():
			continue
		var rang := fposmod(heure, sequence.length() * Feux.PAS_SEQUENCE) / Feux.PAS_SEQUENCE
		if minf(rang - floorf(rang), ceilf(rang) - rang) * Feux.PAS_SEQUENCE < GARDE_SEQUENCE:
			continue
		var feu: Protocole.Feu = f["feu"]
		var compte: Array = _feux.get_or_add(feu.nom, [0, 0, 0, 0, 0, 0])
		var dans_secteur := not Feux.couleur_vue(feu.couleur, feu.secteurs, atan2(feu.e - e_oeil, feu.n - n_oeil)).is_empty()
		var a_portee := (noeud.global_position - oeil).length() < Feux.portee_lumineuse(feu.portee, visibilite, seuil)
		compte[4] += int(not dans_secteur)
		compte[5] += int(not a_portee)
		var allume := sequence[int(rang)] == "1" and Feux.balisage_allume(f.get("exhibition"), soleil)
		var attendu := allume and dans_secteur and a_portee
		compte[(0 if attendu else (1 if dans_secteur and a_portee else 2)) if noeud.visible == attendu else 3] += 1
		manque = manque or compte[0] + compte[1] > 0 and (compte[0] == 0 or compte[1] == 0 and "0" in sequence)
	_ecoute_finie = heure - _debut_feux >= cycle + 1.0 and not manque
	return _ecoute_finie


func _verifier_balisage(zone: Variant, passerelle: Variant) -> bool:
	var balisage: Variant = passerelle.decor_balisage()
	var dossier: String = zone.paquet.chemin if zone.paquet != null else ""
	var livre: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("balisage.json")))
	var banque: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("banque/catalogue.json")))
	var monde: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("monde.json")))
	if balisage == null or typeof(livre) != TYPE_DICTIONARY or typeof(banque) != TYPE_DICTIONARY or typeof(monde) != TYPE_DICTIONARY:
		print("verifier_monde_reseau : balisage non chargé, ou fichiers du monde illisibles dans « %s »" % dossier)
		return false
	var objets: Dictionary = livre["objets"]
	var niveau: float = passerelle.maree_affichee() + float(monde["niveaux"]["zh"])
	var juste: bool = balisage.objets.size() == objets.size()
	var poses := 0
	var modeles := 0
	var pire := 0.0
	for id: String in objets:
		var e: Dictionary = objets[id]
		var o: Dictionary = balisage.objets.get(id, {})
		if o.is_empty() or not (o["noeud"] as Node).is_inside_tree():
			print("verifier_monde_reseau : %s non posé ; ECHEC" % id)
			juste = false
			continue
		poses += 1
		# Hauteur attendue : niveau de l'eau, cote, ou nœud du modèle du support d'après le catalogue.
		var y := 0.0 if e["flottant"] else NAN
		var support: Dictionary = objets.get(e["support"], {}) if e["support"] != null else {}
		if support.get("modele") != null:
			y = (0.0 if support["flottant"] else float(support["cote"]) - niveau) \
					+ float(banque["modeles"][support["modele"]]["noeuds"]["feu" if e.has("feu") else "voyant"])
		elif not e["flottant"]:
			y = float(e["feu"]["cote_foyer"] if e.has("feu") else e["cote"]) - niveau
		var attendu := Vector3(float(e["x"]) - balisage.e, y, -(float(e["y"]) - balisage.n))
		var ecart := ((o["noeud"] as Node3D).global_position - attendu).length()
		pire = maxf(pire, ecart)
		var conforme := ecart < ECART_BALISAGE
		if e["modele"] != null:
			var triangles := 0
			var collisions := 0
			if o["modele"] != null:
				collisions = (o["modele"] as Node).find_children("*colonly*", "", true, false).size()
				for instance: MeshInstance3D in (o["modele"] as Node).find_children("*", "MeshInstance3D", true, false):
					if _modele_de(instance, balisage) == o["modele"]:     # sans le voyant ni le feu qu'il porte
						for s in instance.mesh.get_surface_count():
							triangles += instance.mesh.surface_get_array_index_len(s) / 3
			var bon := triangles == int(banque["modeles"][e["modele"]]["triangles"]) and collisions == 0
			modeles += int(bon)
			conforme = conforme and bon
			print("verifier_monde_reseau : %s : %s, %d triangles, écart %.3f m, Y = %.2f m%s" % [id, e["modele"], triangles,
					ecart, (o["noeud"] as Node3D).global_position.y, "" if conforme else " ; ECHEC"])
		elif not conforme:
			print("verifier_monde_reseau : %s : écart %.3f m ; ECHEC" % [id, ecart])
		juste = juste and conforme
	print("verifier_monde_reseau : balisage : %d objets posés sur %d, %d modèles conformes au catalogue, écart maximal %.3f m" % [
			poses, objets.size(), modeles, pire])
	# Un feu vu doit avoir joué sa séquence (allumé, et éteint si elle a des 0) ; un feu jamais vu, être resté éteint.
	var vus := 0
	var hors_vue := 0
	for id: String in objets:
		if objets[id].has("feu"):
			var compte: Array = _feux.get(id, [0, 0, 0, 0, 0, 0])
			var vu: bool = compte[0] + compte[1] > 0
			var bon: bool = compte[3] == 0 and (compte[0] > 0 and (compte[1] > 0 or not "0" in str(objets[id]["feu"]["sequence"]))
					if vu else compte[2] > 0)
			vus += int(vu)
			hors_vue += int(not vu and compte[2] > 0)
			juste = juste and bon
			print("verifier_monde_reseau : %s : %d échantillons allumés et %d éteints conformes à la séquence, %d éteints hors de vue " \
					% [id, compte[0], compte[1], compte[2]] + "(%d hors du secteur, %d hors de portée), %d contraires%s" % [compte[4],
					compte[5], compte[3], "" if bon else " ; ECHEC"])
	print("verifier_monde_reseau : feux : %d vus, %d jamais vus et restés éteints, sur %d" % [vus, hors_vue, balisage.feux.size()])
	return juste


## Remarquables : placements du monde, navire à la place qu'en garde le balisage (même image) ; puis tuiles retirées : sous la racine
## du décor, il ne reste affiché que le nœud des placements.
func _verifier_remarquables(zone: Variant, passerelle: Variant, decor: Variant) -> bool:
	var balisage: Variant = passerelle.decor_balisage()
	var dossier: String = zone.paquet.chemin if zone.paquet != null else ""
	var index: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("tuiles/index.json")))
	var juste: bool = balisage != null and typeof(index) == TYPE_DICTIONARY \
			and ControleTuiles.remarquables(decor, index, balisage.n, balisage.e, passerelle.maree_affichee() + decor.zh)
	for cle: String in decor.tuiles:
		decor._retirer(cle)
	var restants: int = ControleTuiles.restes(decor)
	print("verifier_monde_reseau : tuiles retirées : %d nœuds encore affichés sous la racine du décor (1 attendu : placements)" % restants)
	return juste and restants == 1


## Modèle de l'objet du balisage auquel appartient ce nœud (l'objet le plus proche en remontant) ; null : aucun (feu).
static func _modele_de(noeud: Node, balisage: Variant) -> Node:
	while noeud != null:
		for o: Dictionary in balisage.objets.values():
			if o["noeud"] == noeud:
				return o["modele"]
		noeud = noeud.get_parent()
	return null
