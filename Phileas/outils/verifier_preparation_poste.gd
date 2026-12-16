# ETDEL © 2026 — outil hors jeu : essai court de la préparation au poste instructeur (séance d'essai du 14/12/2026)
#
#   godot --headless --path phileas --script res://outils/verifier_preparation_poste.gd
#
# Réglages faits pendant que le serveur traite un envoi gardés, adoption de la salle à l'accusé du dernier envoi, un seul
# lancement à la fois, heure de l'exercice, « Placer » au point du clic, nom AIS et doublons, carte S-57 préparée hors du fil d'affichage et non refaite quand le
# serveur redécrit la même zone. Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const CarteMarine := preload("res://socle/carte_s57/carte_s57.gd")

var _echecs := 0


class ClientBidon extends ClientPytheas:
	var envois := 0

	func session_etablie() -> bool:
		return true

	func envoyer_preparation(_p: Dictionary) -> int:
		envois += 1
		return envois

	var heures: Array[String] = []

	func regler_eclairage(heure: String, _transition := 5.0) -> int:
		heures.append(heure)
		envois += 1
		return envois

	func commander_exercice(_action: String) -> int:
		envois += 1
		return envois


class CarteBidon extends Carte2D:
	func plan_depuis_ecran(px: Vector2) -> Vector2:
		return px * 10.0


class PosteBidon extends PosteInstructeur:
	func _rafraichir() -> void:
		pass

	func notifier(_texte: String) -> void:
		pass


func _verifier(condition: bool, titre: String) -> void:
	print(("ok   " if condition else "ECHEC ") + titre)
	if not condition:
		_echecs += 1


func _salle(cap: float) -> Protocole.Salle:
	var salle := Protocole.Salle.new()
	salle.preparation = Protocole.Preparation.new()
	var nv := Protocole.NavirePrepare.new()
	nv.nom = "A"
	nv.cabine = "Cabine 1"
	nv.cap = cap
	salle.preparation.navires.append(nv)
	return salle


func _accuse(id: int) -> Protocole.Accuse:
	var accuse := Protocole.Accuse.new()
	accuse.id = id
	return accuse


func _initialize() -> void:
	var p := PosteBidon.new()
	p.client = ClientBidon.new()
	p.environnement = PosteInstructeur.Environnement.new()
	p.panneau_pnj = PosteInstructeur.PanneauPnj.new()
	p.panneau_environnement = PosteInstructeur.PanneauEnvironnement.new()
	p.configurateur = PosteInstructeur.Configurateur.new()
	p.carte = CarteBidon.new()
	p._bouton_ajouter = Button.new()
	p.salle = _salle(0.0)
	p._adopter_preparation()

	# Deux réglages de suite : la salle du premier n'efface pas le second.
	p.navire_prepare("A")["cap"] = 1.0
	var premier := p.envoyer_preparation()
	p.navire_prepare("A")["cap"] = 2.0
	var second := p.envoyer_preparation()
	p.salle = _salle(1.0)
	p._adopter_si_a_jour()
	p._sur_accuse(_accuse(premier))
	_verifier(p.navire_prepare("A")["cap"] == 2.0, "réponse du premier envoi : le second réglage reste")
	p.salle = _salle(2.5)
	p._adopter_si_a_jour()
	_verifier(p.navire_prepare("A")["cap"] == 2.0, "salle avant l'accusé du dernier envoi : copie gardée")
	p._sur_accuse(_accuse(second))
	_verifier(p.navire_prepare("A")["cap"] == 2.5, "accusé du dernier envoi : la préparation du serveur fait foi")

	# Un seul lancement à la fois ; préparation figée jusqu'à la réponse.
	var lancement := p.lancer()
	_verifier(lancement > 0 and p.lancer() == -1, "second clic sur Lancer : rien n'est envoyé")
	_verifier(not p.preparation_modifiable(), "lancement en cours : préparation figée")
	p._sur_accuse(_accuse(lancement))
	_verifier(p.preparation_modifiable(), "réponse au lancement : poste libéré")

	# Une seule horloge : début en préparation, changement à chaud ensuite.
	_verifier(PosteInstructeur.lire_instant("2026-06-21 10:00") == 1782036000.0
			and PosteInstructeur.lire_instant("2026-06-21T10:00:00Z") == 1782036000.0
			and PosteInstructeur.lire_instant(" 2026-06-21 10:00:30 ") == 1782036030.0, "date et heure lues, avec ou sans secondes")
	_verifier(is_nan(PosteInstructeur.lire_instant("10:00")) and is_nan(PosteInstructeur.lire_instant("")), "saisie sans date refusée")
	_verifier(PosteInstructeur.texte_instant(1782036000.0) == "2026-06-21 10:00:00", "date et heure écrites")
	p._saisie_heure = LineEdit.new()
	p.preparation["debut"] = "2026-06-21T10:00:00Z"
	p.regler_heure(1782036000.0 + 3600.0)
	_verifier(p.preparation["debut"] == "2026-06-21T11:00:00Z" and not p._heure_en_attente, "en préparation : l'heure est celle du début")
	p.decaler_heure(3600.0)
	_verifier(p.preparation["debut"] == "2026-06-21T12:00:00Z", "deux clics de suite : deux heures")
	p.salle.etat = Protocole.EXERCICE_EN_COURS
	p.salle.preparation.debut = "2026-06-21T10:00:00Z"
	p.dernier_etat = Protocole.Etat.new()
	p.dernier_etat.heure = 60.0
	p.dernier_etat.eclairage_decalage = 7200.0
	_verifier(p.heure_exercice_unix() == 1782036000.0 + 7260.0, "exercice : début, temps écoulé et changement d'heure")
	p.regler_heure(1782036000.0)
	_verifier((p.client as ClientBidon).heures == ["2026-06-21T10:00:00Z"], "exercice : l'heure part au serveur")
	p.salle.etat = Protocole.EXERCICE_PREPARATION
	p._id_preparation = -1

	# « Placer » : le clic pose au point, une fois.
	p._modeles = OptionButton.new()
	p._modeles.add_item("kvlcc2")
	p.salle.modeles.append({"modele": "kvlcc2", "titre": "VLCC 320 m"})
	var clic := InputEventMouseButton.new()
	clic.button_index = MOUSE_BUTTON_LEFT
	clic.pressed = true
	clic.position = Vector2(30.0, 40.0)
	_verifier(not p._poser_au_clic(clic), "« Placer » non armé : clic laissé à la carte")
	p.armer_pose(true)
	var pris := p._poser_au_clic(clic)
	var pose: Dictionary = (p.preparation["navires"] as Array)[-1]
	_verifier(pris and pose["n"] == 300.0 and pose["e"] == 400.0, "navire posé au point du clic")
	_verifier(not p._poser_au_clic(clic) and (p.preparation["navires"] as Array).size() == 2, "un clic, un navire")

	# Nom propre à l'exercice, émis à l'AIS ; doublons signalés, admis.
	p._id_preparation = -1
	p._changer_nom_ais("A", "  Navire école ")
	_verifier(p.navire_prepare("A")["nom_ais"] == "Navire école" and p._id_preparation > 0, "nom donné au navire, envoyé")
	var avant := (p.client as ClientBidon).envois
	p._changer_nom_ais("A", "Navire école")
	_verifier((p.client as ClientBidon).envois == avant, "nom inchangé : rien n'est envoyé")
	var navires := Protocole.Navires.new()
	for couple: Array in [["a", "NAVIRE ECOLE"], ["b", "VLCC 320 m"], ["c", "NAVIRE ECOLE"], ["d", ""], ["e", ""]]:
		var d := Protocole.DescriptionNavire.new()
		d.nom = couple[0]
		d.nom_ais = couple[1]
		navires.liste.append(d)
	_verifier(PosteInstructeur.doublons_ais(navires) == PackedStringArray(["NAVIRE ECOLE : a, c"]), "même nom AIS signalé, avec ses navires")
	navires.liste.remove_at(2)
	_verifier(PosteInstructeur.doublons_ais(navires).is_empty(), "noms distincts : rien à signaler")

	# Carte marine.
	var carte := CarteMarine.new()
	var zone := Protocole.Zone.new()
	zone.nom = "manche"
	carte.afficher_zone(zone)
	var rendu := {"cellule": "XX1", "usage": 3, "echelle": 180000, "surfaces": [], "points": []}
	carte.ajouter_rendu("manche", "a.json", rendu)
	_verifier(carte.a_une_carte() and carte._cellules.is_empty(), "rendu reçu : préparé hors du fil d'affichage")
	for k in 600:
		await process_frame
		if not carte._cellules.is_empty():
			break
	_verifier(carte._cellules.size() == 1 and carte._taches.is_empty(), "cellule prête ensuite")
	carte._aplats_a_refaire = false
	var redecrite := Protocole.Zone.new()
	redecrite.nom = "manche"
	carte.afficher_zone(redecrite)
	_verifier(not carte._aplats_a_refaire and carte._cellules.size() == 1, "même zone redécrite : aplats gardés")
	carte.ajouter_rendu("manche", "b.json", rendu.duplicate())
	carte.free()                               # tâche en cours : attendue, pas d'accès à un objet libéré
	await process_frame
	quit(1 if _echecs > 0 else 0)
