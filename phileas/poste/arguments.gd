# ETDEL © 2026 — arguments du poste, après « -- » sur la ligne de commande de Godot (contrat J1b § 3.6)
#
#   --serveur ADRESSE      adresse du serveur de simulation (127.0.0.1)
#   --port-tcp N           port TCP du serveur (47300)
#   --port-udp N           port UDP attendu (47301) ; le port_udp du message bienvenue fait foi
#   --plein-ecran          démarre en plein écran
#   --quitter-apres S      essais automatiques : quitte après S s d'horloge, avec une ligne de bilan
#   --ordres-essai         essais automatiques : envoie une barre et un régime fixes à l'ouverture de session
#   --environnement-essai  essais automatiques : envoie un vent et un courant fixes à l'ouverture de session
#   --seuil-hsq M          seuil d'alarme de la hauteur sous quille, en mètres (J5 ; défaut : 10 % du tirant d'eau,
#                          au moins 1 m, conning.gd)
# Forme « --option=valeur » acceptée. Une option inconnue ou mal formée est signalée et ignorée : le
# poste démarre toujours, avec les valeurs par défaut pour ce qui n'a pas pu être lu.
class_name ArgumentsPoste
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")

var serveur := "127.0.0.1"
var port_tcp := Protocole.PORT_TCP_DEFAUT
var port_udp := Protocole.PORT_UDP_DEFAUT
var plein_ecran := false
var quitter_apres := 0.0               # s d'horloge ; 0 : jamais
var ordres_essai := false
var environnement_essai := false
var seuil_hsq := NAN                   # m ; NAN : seuil par défaut du conning
## Défauts rencontrés, en clair.
var erreurs := PackedStringArray()


## Lit les arguments utilisateur (OS.get_cmdline_user_args()).
func lire(arguments: PackedStringArray) -> void:
	var i := 0
	while i < arguments.size():
		var option := arguments[i]
		var valeur := ""
		var valeur_jointe := false
		var egal := option.find("=")
		if option.begins_with("--") and egal > 2:
			valeur = option.substr(egal + 1)
			option = option.substr(0, egal)
			valeur_jointe = true
		i += 1
		match option:
			"--plein-ecran":
				plein_ecran = true
			"--ordres-essai":
				ordres_essai = true
			"--environnement-essai":
				environnement_essai = true
			"--serveur", "--port-tcp", "--port-udp", "--quitter-apres", "--seuil-hsq":
				if not valeur_jointe:
					if i >= arguments.size() or arguments[i].begins_with("--"):
						erreurs.append("%s : valeur manquante" % option)
						continue
					valeur = arguments[i]
					i += 1
				_appliquer(option, valeur.strip_edges())
			_:
				erreurs.append("option inconnue : %s" % option)


func _appliquer(option: String, valeur: String) -> void:
	match option:
		"--serveur":
			if valeur.is_empty():
				erreurs.append("--serveur : adresse vide")
			else:
				serveur = valeur
		"--port-tcp", "--port-udp":
			if not valeur.is_valid_int() or valeur.to_int() < 1 or valeur.to_int() > 65535:
				erreurs.append("%s : port entier de 1 à 65535 attendu (reçu « %s »)" % [option, valeur])
			elif option == "--port-tcp":
				port_tcp = valeur.to_int()
			else:
				port_udp = valeur.to_int()
		"--seuil-hsq":
			if not valeur.is_valid_float() or valeur.to_float() <= 0.0:
				erreurs.append("--seuil-hsq : hauteur positive en mètres attendue (reçu « %s »)" % valeur)
			else:
				seuil_hsq = valeur.to_float()
		"--quitter-apres":
			if not valeur.is_valid_float() or valeur.to_float() <= 0.0:
				erreurs.append("--quitter-apres : durée positive en secondes attendue (reçu « %s »)" % valeur)
			else:
				quitter_apres = valeur.to_float()
