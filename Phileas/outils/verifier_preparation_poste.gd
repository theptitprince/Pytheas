# ETDEL © 2026 — outil hors jeu : essai court de la préparation au poste instructeur (séance d'essai du 14/12/2026)
#
#   godot --headless --path phileas --script res://outils/verifier_preparation_poste.gd
#
# Réglages faits pendant que le serveur traite un envoi gardés, adoption de la salle à l'accusé du dernier envoi, un seul
# lancement à la fois, « Placer » au point du clic, carte S-57 préparée hors du fil d'affichage et non refaite quand le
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

	# « Placer » : le clic pose au point, une fois.
	p._modeles = OptionButton.new()
	p._modeles.add_item("kvlcc2")
	p.salle.modeles.append({"modele": "kvlcc2", "titre": "KVLCC2"})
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
