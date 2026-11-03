# ETDEL © 2026 — paquet de la zone au poste : fichiers publiés lus sur ce PC, ou reçus du serveur en morceaux
#
# 0.19.0 (J11). Le message « zone » d'une zone construite par l'atelier de zones publie les fichiers de son paquet
# (zone.paquet.fichiers : chemin relatif, rôle, taille, SHA-256) : la carte complète des postes et du décor 3D (rôle
# « affichage » : message « zone » complet, trop long pour une ligne du protocole) et les cartes S-57 du poste
# instructeur (rôle « carte_s57 »). Le poste les cherche, dans l'ordre :
#   1. dans le dossier du paquet sur le PC du serveur (zone.paquet.chemin : même PC, ou paquet copié au même endroit) ;
#   2. dans son cache (user://paquets/<zone>/<chemin>), rempli par les transferts précédents ;
# un fichier n'est pris que si son SHA-256 est celui publié. Sinon, il le demande au serveur (message fichier) et le
# reçoit en morceaux codés en base64 (fichier_morceau), qu'il assemble, vérifie et range dans son cache.
# Python calcule, Godot affiche : le poste ne fait que lire, vérifier et assembler.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")

const DOSSIER_CACHE := "user://paquets"

## Morceaux en cours d'assemblage : chemin → {nombre, taille, sha256, recus : rang → PackedByteArray}.
var _en_cours := {}
## Demandes envoyées : id du message fichier → FichierPaquet.
var attendus := {}
## Carte complète déjà lue, par empreinte du paquet (zone.paquet.empreinte → Zone).
var _completes := {}
## Fichiers déjà livrés (empreinte + chemin), pour ne pas les relire à chaque message « zone ».
var _livres := {}
## Motif du dernier fichier refusé par `recevoir` ("" : aucun).
var erreur := ""


## Chemin d'un fichier publié présent et intact sur ce PC (dossier du paquet, puis cache) ; "" s'il manque.
static func chemin_local(nom_zone: String, paquet: Protocole.PaquetZone, fichier: Protocole.FichierPaquet) -> String:
	var candidats: Array[String] = []
	if not paquet.chemin.is_empty():
		candidats.append(paquet.chemin.path_join(fichier.chemin))
	candidats.append(chemin_cache(nom_zone, fichier))
	for candidat in candidats:
		if FileAccess.file_exists(candidat) and FileAccess.get_sha256(candidat) == fichier.sha256:
			return candidat
	return ""


static func chemin_cache(nom_zone: String, fichier: Protocole.FichierPaquet) -> String:
	return DOSSIER_CACHE.path_join(nom_zone.validate_filename()).path_join(fichier.chemin.simplify_path())


## Range un fichier reçu dans le cache ; rend vrai s'il a pu être écrit.
static func enregistrer(nom_zone: String, fichier: Protocole.FichierPaquet, octets: PackedByteArray) -> bool:
	var chemin := chemin_cache(nom_zone, fichier)
	DirAccess.make_dir_recursive_absolute(chemin.get_base_dir())
	var sortie := FileAccess.open(chemin, FileAccess.WRITE)
	if sortie == null:
		return false
	sortie.store_buffer(octets)
	sortie.close()
	return true


## SHA-256 (hexadécimal minuscule) d'octets.
static func sha256(octets: PackedByteArray) -> String:
	var calcul := HashingContext.new()
	calcul.start(HashingContext.HASH_SHA256)
	calcul.update(octets)
	return calcul.finish().hex_encode()


## Morceau reçu (forme canonique de fichier_morceau) : rend le fichier entier quand le dernier morceau arrive et que
## son SHA-256 est le bon ; un tableau vide sinon (morceau rangé, ou fichier faux : `erreur` dit pourquoi).
func recevoir(morceau: Dictionary) -> PackedByteArray:
	erreur = ""
	var chemin: String = morceau["chemin"]
	var nombre := int(morceau["nombre"])
	var en_cours: Dictionary = _en_cours.get(chemin, {})
	if en_cours.is_empty() or int(en_cours["nombre"]) != nombre or str(en_cours["sha256"]) != str(morceau["sha256"]):
		en_cours = {"nombre": nombre, "taille": int(morceau["taille"]), "sha256": str(morceau["sha256"]), "recus": {}}
		_en_cours[chemin] = en_cours
	(en_cours["recus"] as Dictionary)[int(morceau["rang"])] = Marshalls.base64_to_raw(str(morceau["donnees"]))
	if (en_cours["recus"] as Dictionary).size() < nombre:
		return PackedByteArray()
	_en_cours.erase(chemin)
	var octets := PackedByteArray()
	for rang in nombre:
		if not (en_cours["recus"] as Dictionary).has(rang):
			erreur = "%s : morceau %d manquant" % [chemin, rang]
			return PackedByteArray()
		octets.append_array(en_cours["recus"][rang])
	if octets.size() != int(en_cours["taille"]) or sha256(octets) != str(en_cours["sha256"]):
		erreur = "%s : fichier reçu altéré (taille ou SHA-256)" % chemin
		return PackedByteArray()
	return octets



## Carte complète déjà lue pour ce paquet, à la marée de la zone reçue ; null sinon.
func complete_connue(zone: Protocole.Zone) -> Protocole.Zone:
	if zone.paquet == null or zone.paquet.empreinte.is_empty():
		return null
	var complete: Protocole.Zone = _completes.get(zone.paquet.empreinte)
	if complete == null or complete.nom != zone.nom:
		return null
	complete.maree = zone.maree
	complete.paquet = zone.paquet
	return complete


func retenir_complete(zone: Protocole.Zone) -> void:
	if zone.paquet != null and not zone.paquet.empreinte.is_empty():
		_completes[zone.paquet.empreinte] = zone


func deja_livre(paquet: Protocole.PaquetZone, fichier: Protocole.FichierPaquet) -> bool:
	return _livres.has(paquet.empreinte + "|" + fichier.chemin + "|" + fichier.sha256)


func noter_livre(paquet: Protocole.PaquetZone, fichier: Protocole.FichierPaquet) -> void:
	_livres[paquet.empreinte + "|" + fichier.chemin + "|" + fichier.sha256] = true
