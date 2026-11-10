# ETDEL © 2026 — alarmes des onglets du conning, acquittées par le serveur pour toutes les fenêtres du navire
#
# 0.15.2 (ETDEL : « il n'est pas réellement possible d'acquitter une alarme ; l'alarme acquittée sur une fenêtre
# devrait l'être sur toutes les fenêtres et stopper le buzzer ; là il faut stopper le buzzer dans chaque fenêtre ») :
# l'acquittement est tenu par le serveur, par navire et par alarme (PROTOCOLE_RESEAU.md, messages acquitter et
# etat_acquittements). Chaque fenêtre suit les occurrences des alarmes qu'elle affiche (codes « genre:nom » :
# alerte:…, machine:…, fige:… de l'onglet Conduite, sondeur:seuil, pilote:ecart_cap) :
# - une occurrence commence au pas du premier état où l'alarme est présente (`pas_courant`) ; elle dure tant qu'elle
#   n'est pas à la fois passée et acquittée (une alarme passée sans avoir été acquittée reste à acquitter) ;
# - elle est acquittée si le pas du dernier acquittement de son code (serveur, ou cette fenêtre en attendant l'écho
#   du serveur) n'est pas inférieur à son début : acquittée dans une fenêtre, elle l'est dans toutes ; une alarme qui
#   cesse puis revient après l'acquittement est une nouvelle occurrence, à acquitter ;
# - une alarme déjà présente au premier relevé de son genre (fenêtre qui arrive) a un début inconnu (−1) : tout
#   acquittement de son code la couvre ;
# - l'acquittement qui a couvert une occurrence finie ne couvre pas la suivante, même au même pas (alarme qui cesse et
#   revient en pause, ou entre deux états) : il en faut un plus récent, ou celui de cette fenêtre ;
# - un autre navire ou un nouvel exercice (etat.exercice) repart de rien (le serveur aussi) ;
# - une alarme est présente tant qu'un onglet ou un appareil de la fenêtre la donne : deux afficheurs d'un même
#   instrument (onglet Sondeur et FE-700, aux seuils réglés chacun de son côté) suivent la même occurrence, acquittée
#   une fois pour les deux (docs/20_instruments.md § 6.10).
# Les onglets donnent leurs alarmes présentes par genres (`relever`) ; le conning donne le pas et l'exercice
# (`regler_pas`) et les acquittements du serveur (`recevoir`) ; ACQUITTER (`acquitter`) acquitte localement et envoie
# un message acquitter par alarme (`envoyer`, posé par le poste ; sans session, l'acquittement reste local).
extends RefCounted

## Envoi d'un acquittement au serveur : Callable(alarme: String) -> int (id du message, −1 s'il n'est pas parti).
var envoyer := Callable()
## Pas du dernier état publié du navire suivi (−1 : aucun).
var pas_courant := -1
var _exercice := -1
var _acquittements := {}               # code → pas du dernier acquittement connu
var _debuts := {}                      # code → pas du début de l'occurrence suivie (−1 : début inconnu)
var _presentes := {}                   # code → sources (identifiants) qui le donnent présent à leur dernier relevé
var _genres_releves := {}              # genres déjà relevés par chaque source (le premier relevé : début inconnu)
var _consommes := {}                   # code → pas de l'acquittement qui a couvert l'occurrence précédente, finie
var _locales := {}                     # codes dont l'occurrence suivie a été acquittée dans cette fenêtre


## Genre d'un code « genre:nom ».
static func genre(code: String) -> String:
	return code.get_slice(":", 0)


## Tout oublié (autre navire, fin de session).
func oublier() -> void:
	_acquittements.clear()
	_debuts.clear()
	_presentes.clear()
	_genres_releves.clear()
	_consommes.clear()
	_locales.clear()


## Pas et numéro d'exercice du dernier état publié ; un nouvel exercice repart de rien.
func regler_pas(exercice: int, pas: int) -> void:
	if exercice != _exercice:
		if _exercice >= 0:
			oublier()
		_exercice = exercice
	pas_courant = pas


## Acquittements du serveur pour le navire suivi (code → pas) : chacun garde le plus récent connu.
func recevoir(acquittements: Dictionary) -> void:
	for code: String in acquittements:
		_acquittements[code] = maxi(int(_acquittements.get(code, -1)), int(acquittements[code]))
	_nettoyer()


## Alarmes présentes des `genres` (codes « genre:nom ») selon `source`, l'onglet ou l'appareil qui relève : début des
## nouvelles occurrences, fin de celles que plus aucune source ne donne.
func relever(genres: Array, presentes: PackedStringArray, source: Object) -> void:
	var id := source.get_instance_id()
	var premier := false
	for g: String in genres:
		var cle := "%s|%d" % [g, id]
		if not _genres_releves.has(cle):
			premier = true
			_genres_releves[cle] = true
	for code in presentes:
		if not _presentes.has(code):
			_presentes[code] = {}
			if not _debuts.has(code):
				_debuts[code] = -1 if premier else pas_courant
		_presentes[code][id] = true
	for code: String in _presentes.keys():
		if not genres.has(genre(code)):
			continue
		var sources: Dictionary = _presentes[code]
		if not presentes.has(code):
			sources.erase(id)
		for autre: int in sources.keys():
			if not is_instance_id_valid(autre):
				sources.erase(autre)        # onglet refait (la fenêtre a changé de rôle)
		if sources.is_empty():
			_presentes.erase(code)
	_nettoyer()


## Oublie les alarmes des `genres` (appareil arrêté : plus rien à acquitter).
func oublier_genres(genres: Array) -> void:
	for code: String in _debuts.keys():
		if genres.has(genre(code)):
			_debuts.erase(code)
			_locales.erase(code)
	for code: String in _presentes.keys():
		if genres.has(genre(code)):
			_presentes.erase(code)


## Vrai si l'occurrence suivie de `code` est acquittée (faux s'il n'y en a pas).
func acquittee(code: String) -> bool:
	if not _debuts.has(code):
		return false
	if _locales.has(code):
		return true
	var pas := int(_acquittements.get(code, -2))
	return pas >= int(_debuts[code]) and pas > int(_consommes.get(code, -2))


## Vrai si une alarme des `genres` est présente.
func active(genres: Array) -> bool:
	for code: String in _presentes:
		if genres.has(genre(code)):
			return true
	return false


## Vrai si une alarme des `genres`, présente ou passée, n'est pas acquittée (titre clignotant, buzzer).
func a_acquitter(genres: Array) -> bool:
	return not codes_a_acquitter(genres).is_empty()


## Codes des alarmes des `genres` à acquitter, triés.
func codes_a_acquitter(genres: Array) -> PackedStringArray:
	var codes := PackedStringArray()
	for code: String in _debuts:
		if genres.has(genre(code)) and not acquittee(code):
			codes.append(code)
	codes.sort()
	return codes


## Acquitte les alarmes des `genres` à acquitter : aussitôt dans cette fenêtre, et au serveur (toutes les fenêtres du
## navire). Rend les codes acquittés.
func acquitter(genres: Array) -> PackedStringArray:
	var codes := codes_a_acquitter(genres)
	for code in codes:
		_acquittements[code] = maxi(maxi(int(_acquittements.get(code, -1)), pas_courant), int(_debuts[code]))
		_locales[code] = true
		if envoyer.is_valid():
			envoyer.call(code)
	_nettoyer()
	return codes


## Occurrences passées et acquittées oubliées ; leur acquittement ne couvrira pas la suivante.
func _nettoyer() -> void:
	for code: String in _debuts.keys():
		if not _presentes.has(code) and acquittee(code):
			_consommes[code] = int(_acquittements.get(code, -1))
			_debuts.erase(code)
			_locales.erase(code)
