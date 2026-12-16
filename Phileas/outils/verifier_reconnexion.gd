# ETDEL © 2026 — outil hors jeu : essai du retour d'un poste au serveur, contre un faux serveur tenu par l'outil
#
#   godot --headless --path phileas --script res://outils/verifier_reconnexion.gd
#
# Trames de bienvenue, zone et navires lues dans Pytheas/pytheas/commun/exemples_protocole (à côté de phileas). Serveur muet :
# l'écran est réannoncé ; réponse : la session tient ; plus de réponse : session perdue, reprise seule avec le même navire, et
# fichiers de la zone redemandés. Navire renommé : celui de la cabine suivie. Dure environ 40 s. Sortie 0 si tout passe.
extends SceneTree

const Client := preload("res://reseau/client_pytheas.gd")
const Protocole := preload("res://reseau/protocole.gd")
const Poste := preload("res://poste/poste.gd")

var _echecs := 0


func _verifier(condition: bool, titre: String) -> void:
	print(("ok   " if condition else "ECHEC ") + titre)
	if not condition:
		_echecs += 1


func _initialize() -> void:
	_navire_automatique()
	_fichiers_redemandes()
	_essayer()


func _navire_automatique() -> void:
	var salle := Protocole.Salle.new()
	for paire: Array in [["autre", "Cabine 2"], ["nouveau", "Cabine 1"]]:
		var c := Protocole.CabineSalle.new()
		c.navire = paire[0]
		c.cabine = paire[1]
		salle.cabines.append(c)
	_verifier(Poste.navire_automatique(salle, "autre", "Cabine 1") == "autre", "navire demandé présent : lui")
	_verifier(Poste.navire_automatique(salle, "ancien", "Cabine 1") == "nouveau", "navire renommé : celui de la cabine")
	_verifier(Poste.navire_automatique(salle, "ancien") == "", "navire inconnu, aucune cabine suivie : attente")


## Sans réseau : seul le fichier demandé à la session coupée (id 1) est redemandé, pas celui de la présentation en cours.
func _fichiers_redemandes() -> void:
	var client := Client.new()
	client.etat_connexion = Client.PRESENTATION
	client.bienvenue = Protocole.Bienvenue.new()
	client.zone = Protocole.Zone.new()
	client.navires = Protocole.Navires.new()
	client._premier_id = 5
	client._prochain_id = 6
	for id: int in [1, 5]:
		client.paquet_zone.attendus[id] = Protocole.FichierPaquet.new()
	client._verifier_session()
	_verifier(client.session_etablie() and client.paquet_zone.attendus.keys() == [5, 6], "fichiers perdus redemandés une seule fois")
	client.free()


static func _trame(nom: String) -> String:
	var dossier := ProjectSettings.globalize_path("res://").path_join("../Pytheas/pytheas/commun/exemples_protocole")
	return str((JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join(nom + ".json"))) as Dictionary)["trame"])


## Accepte le poste et le présente ; rend [pair, bonjour].
func _accueillir(ecoute: TCPServer, delai: float) -> Array:
	var fin := Time.get_ticks_msec() + roundi(delai * 1000.0)
	while not ecoute.is_connection_available():
		if Time.get_ticks_msec() > fin:
			return [null, {}]
		await process_frame
	var pair := ecoute.take_connection()
	var bonjour: Dictionary = (await _lire(pair, "bonjour", 5.0))[0]
	for nom: String in ["bienvenue", "zone_reduite", "navires"]:
		pair.put_data((_trame(nom).replace("0.4.0", "0.29.0") + "\n").to_utf8_buffer())   # serveur qui connaît les écrans
	return [pair, bonjour]


## Messages de type `nature` reçus du poste pendant au plus `delai` s (rend dès le premier) ; [{}] : aucun.
func _lire(pair: StreamPeerTCP, nature: String, delai: float) -> Array:
	var fin := Time.get_ticks_msec() + roundi(delai * 1000.0)
	while Time.get_ticks_msec() < fin:
		pair.poll()
		if pair.get_available_bytes() > 0:
			for ligne in pair.get_utf8_string(pair.get_available_bytes()).split("\n", false):
				var message: Dictionary = JSON.parse_string(ligne)
				if message["type"] == nature:
					return [message]
		await process_frame
	return [{}]


func _essayer() -> void:
	var ecoute := TCPServer.new()
	ecoute.listen(0, "127.0.0.1")
	var client := Client.new()
	client.navire_demande = "propre"
	client.annonce_ecran = {"poste": "PC", "appareil": "a1b2c3d4e5f60718", "largeur": 1920, "hauteur": 1080, "libre": true}
	root.add_child(client)
	client.connecter("127.0.0.1", ecoute.get_local_port())
	var accueil: Array = await _accueillir(ecoute, 5.0)
	var pair: StreamPeerTCP = accueil[0]
	_verifier(not (await _lire(pair, "ecran", 3.0))[0].is_empty() and client.session_etablie(), "session établie, écran annoncé")
	var fichier := Protocole.FichierPaquet.new()
	fichier.chemin = "carte/a.json"
	client.paquet_zone.attendus[0] = fichier

	var sonde: Dictionary = (await _lire(pair, "ecran", Client.SILENCE_SONDE + 2.0))[0]
	_verifier(not sonde.is_empty(), "serveur muet : le poste lui écrit")
	pair.put_data(('{"type":"accuse","id":%d}\n' % int(sonde.get("id", 0))).to_utf8_buffer())
	_verifier(not (await _lire(pair, "ecran", Client.SILENCE_SONDE + 2.0))[0].is_empty() and client.session_etablie(),
			"réponse du serveur : la session tient")

	accueil = await _accueillir(ecoute, Client.DELAI_SONDE + Client.DELAI_RECONNEXION + 3.0)
	_verifier(accueil[0] != null and accueil[1].get("navire") == "propre", "plus de réponse : le poste revient seul, même navire")
	if accueil[0] != null:
		_verifier((await _lire(accueil[0], "fichier", 3.0))[0].get("chemin") == "carte/a.json", "fichier attendu redemandé")
	client.deconnecter()
	print("verifier_reconnexion : %s" % ("conforme" if _echecs == 0 else "%d ECHEC" % _echecs))
	quit(0 if _echecs == 0 else 1)
