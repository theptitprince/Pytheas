# ETDEL © 2026 — protocole réseau v0 côté Phileas : constantes, messages du client, lecture contrôlée des messages du serveur
#
# Pendant GDScript de pytheas/commun/protocole.py, dont la docstring est la spécification normative
# (transport, codage, déroulement, champs et unités) : ce fichier la suit à la lettre et n'y ajoute
# aucun message. Les constantes portent les mêmes noms et valeurs (vérifié par tests/test_phileas.py).
#
# Lecture : chaque message du serveur est contrôlé champ par champ puis converti en objet typé
# (Bienvenue, Zone, Navires, Etat…). Un message incomplet ou mal typé est écarté en entier avec son
# motif, jamais appliqué à moitié. Un champ inconnu est ignoré (ajout compatible). Seuls les champs
# purement descriptifs (titres, version, type de navire, noms des terres, attributions) prennent une
# valeur par défaut s'ils manquent ; tous les autres sont exigés.
# Godot lit tous les nombres JSON en flottant : les entiers du protocole (pas, id, ports, nombres de
# safrans et d'hélices) sont vérifiés entiers, puis convertis. Une grandeur null (route fond sous
# VITESSE_ROUTE_MIN, profondeur en eau profonde) devient NAN.
# Unités inchangées : SI, radians, tr/s ; positions (n, e) du plan de calcul en m, WGS84 en degrés.
class_name Protocole
extends RefCounted

# --- Constantes (mêmes noms et valeurs que pytheas/commun/protocole.py) ----------------------
const PROTOCOLE := 0
const PORT_TCP_DEFAUT := 47300
const PORT_UDP_DEFAUT := 47301
const TAILLE_MAX_LIGNE := 65536         # octets, ligne TCP avec son "\n"
const TAILLE_MAX_DATAGRAMME := 8192     # octets
const PERIODE_ETATS := 0.1              # s d'horloge entre deux états publiés (10 Hz)
const PERIODE_ABONNEMENT := 1.0         # s, renouvellement de l'abonnement UDP par le client
const DUREE_ABONNEMENT := 5.0           # s sans renouvellement avant expiration
const VITESSE_ROUTE_MIN := 0.01         # m/s : en dessous, la route fond vaut null

## Accélération maximale acceptée par le serveur (ACCELERATION_MAX de pytheas/serveur/boucle.py).
const ACCELERATION_MAX := 20.0

const BONJOUR := "bonjour"
const BIENVENUE := "bienvenue"
const REFUS := "refus"
const ZONE := "zone"
const NAVIRES := "navires"
const ORDRES := "ordres"
const SIMULATION := "simulation"
const ACCUSE := "accuse"
const ERREUR := "erreur"
const AU_REVOIR := "au_revoir"
const FIN := "fin"
const ABONNEMENT := "abonnement"
const ETAT := "etat"

## Balisage AISM, région A (§ 7).
const GENRES_BALISES: Array[String] = [
	"laterale_babord", "laterale_tribord",
	"cardinale_nord", "cardinale_est", "cardinale_sud", "cardinale_ouest",
	"danger_isole", "eaux_saines", "speciale",
]

const A_TERRE := "a_terre"       # un point de la carène est dans un polygone de terre
const HORS_ZONE := "hors_zone"   # le milieu du navire est hors de l'emprise de la zone
const ALERTES: Array[String] = [A_TERRE, HORS_ZONE]

## Identité de ce client dans le message bonjour.
const CLIENT := "phileas"
const ROLE_POSTE := "poste"

## Plus grand entier exactement représentable en flottant double (2⁵³) : borne des entiers du protocole.
const ENTIER_MAX := 9007199254740992.0


# --- Messages lus ----------------------------------------------------------------------------

## bienvenue : ouverture de session.
class Bienvenue:
	var protocole := 0
	var serveur := ""
	var version := ""
	var session := ""              # jeton : 32 caractères hexadécimaux
	var port_udp := 0              # port UDP du serveur, qui fait foi pour l'abonnement
	var dt := 0.0                  # s, pas de la simulation
	var periode_etats := 0.0       # s d'horloge entre deux états publiés
	var scenario_nom := ""
	var scenario_titre := ""
	var navire_joue := ""


## Polygone de terre simple, fermé implicitement, sens quelconque.
class Terre:
	var nom := ""
	var n := PackedFloat64Array()  # m, Nord grille
	var e := PackedFloat64Array()  # m, Est


## Marque de balisage.
class Balise:
	var nom := ""
	var genre := ""                # un de GENRES_BALISES (un genre inconnu est gardé : symbole générique)
	var n := 0.0
	var e := 0.0
	var lat := 0.0
	var lon := 0.0


## zone : géographie de l'exercice dans le plan de calcul.
class Zone:
	var nom := ""
	var titre := ""
	var synthetique := false
	var centre_lat := 0.0
	var centre_lon := 0.0
	var n_min := 0.0
	var n_max := 0.0
	var e_min := 0.0
	var e_max := 0.0
	var profondeur := NAN          # m ; NAN : eau profonde partout
	var terres: Array[Terre] = []
	var balises: Array[Balise] = []
	var attributions := PackedStringArray()


## Position du transmetteur d'ordres.
class PositionTransmetteur:
	var position := ""             # identifiant (« stop »)
	var libelle := ""              # texte affiché (« Stop »)
	var regime := 0.0              # tr/s


## Description d'un navire de l'exercice (une entrée du message navires).
class DescriptionNavire:
	var nom := ""
	var modele := ""
	var titre := ""
	var type_navire := ""
	var joue := false
	var Lpp := 0.0                 # m
	var B := 0.0                   # m
	var d := 0.0                   # m
	var nombre_safrans := 0
	var barre_max := 0.0           # rad
	var vitesse_barre := 0.0       # rad/s
	var nombre_helices := 0
	var regime_min := 0.0          # tr/s
	var regime_max := 0.0          # tr/s
	var transmetteur: Array[PositionTransmetteur] = []   # régime croissant
	var commandes := PackedStringArray()


## navires : tous les navires de l'exercice.
class Navires:
	var liste: Array[DescriptionNavire] = []

	## Description du navire `nom`, null s'il n'est pas dans l'exercice.
	func navire(nom: String) -> DescriptionNavire:
		for description in liste:
			if description.nom == nom:
				return description
		return null


## État publié d'un navire.
class EtatNavire:
	var nom := ""
	var n := 0.0                   # m
	var e := 0.0                   # m
	var lat := 0.0                 # degrés
	var lon := 0.0                 # degrés
	var cap_grille := 0.0          # rad, [0, 2π[
	var cap_vrai := 0.0            # rad, [0, 2π[
	var u := 0.0                   # m/s, vitesses fond dans le repère navire
	var v := 0.0                   # m/s
	var r := 0.0                   # rad/s, > 0 : abattée sur tribord
	var vitesse_fond := 0.0        # m/s
	var route_fond := NAN          # rad vraie ; NAN sous VITESSE_ROUTE_MIN
	var vitesse_surface := 0.0     # m/s
	var barre_ordonnee := 0.0      # rad
	var barres := PackedFloat64Array()     # rad, barre réelle de chaque safran
	var regime_ordonne := 0.0      # tr/s
	var regimes := PackedFloat64Array()    # tr/s, régime réel de chaque hélice
	var alertes := PackedStringArray()

	## Convergence des méridiens γ = cap vrai − cap grille, ramenée dans ]−π, π].
	func convergence() -> float:
		return wrapf(cap_vrai - cap_grille, -PI, PI)


## etat : état de la simulation publié en UDP.
class Etat:
	var pas := 0
	var heure := 0.0               # s de simulation (pas × dt)
	var pause := false
	var acceleration := 1.0
	var retard := 0.0              # s de simulation en retard sur l'horloge
	var navires: Array[EtatNavire] = []

	## État du navire `nom`, null s'il n'est pas publié.
	func navire(nom: String) -> EtatNavire:
		for etat in navires:
			if etat.nom == nom:
				return etat
		return null


## accuse : réponse à un message ordres ou simulation.
class Accuse:
	var id := 0
	var ordres := {}               # nom de commande → valeur retenue ; vide en réponse à simulation


## erreur : message refusé par le serveur.
class ErreurServeur:
	var id := -1                   # −1 : le message fautif n'avait pas d'id (null)
	var message := ""


# --- Lecture contrôlée -----------------------------------------------------------------------

## Lecteur des champs d'un message : retient le premier défaut rencontré, avec le chemin du champ
## (« navires[0].Lpp : nombre fini attendu ») ; après un défaut, les lectures rendent des valeurs neutres.
class Lecteur:
	var erreur := ""

	## Nombre JSON fini (les booléens n'en sont pas).
	static func est_nombre(valeur: Variant) -> bool:
		var genre := typeof(valeur)
		if genre == TYPE_INT:
			return true
		return genre == TYPE_FLOAT and is_finite(valeur)

	func valide() -> bool:
		return erreur.is_empty()

	## Consigne un défaut (seul le premier est gardé).
	func echouer(chemin: String, motif: String) -> void:
		if erreur.is_empty():
			erreur = "%s : %s" % [chemin, motif]

	## Valeur du champ `cle` de `source` ; défaut « champ absent » s'il manque.
	func _brut(source: Dictionary, cle: String, chemin: String) -> Variant:
		if not source.has(cle):
			echouer(chemin + cle, "champ absent")
			return null
		return source[cle]

	## Nombre JSON fini.
	func nombre(source: Dictionary, cle: String, chemin := "") -> float:
		var valeur: Variant = _brut(source, cle, chemin)
		if not est_nombre(valeur):
			if source.has(cle):
				echouer(chemin + cle, "nombre fini attendu")
			return 0.0
		return float(valeur)

	## Nombre JSON fini, ou null (rendu NAN) ; le champ doit être présent.
	func nombre_ou_nan(source: Dictionary, cle: String, chemin := "") -> float:
		if source.has(cle) and source[cle] == null:
			return NAN
		return nombre(source, cle, chemin)

	## Entier (nombre JSON sans partie décimale, sous 2⁵³ en valeur absolue).
	func entier(source: Dictionary, cle: String, chemin := "") -> int:
		var valeur := nombre(source, cle, chemin)
		if not valide():
			return 0
		if valeur != floorf(valeur) or absf(valeur) > ENTIER_MAX:
			echouer(chemin + cle, "entier attendu")
			return 0
		return int(valeur)

	## Chaîne.
	func texte(source: Dictionary, cle: String, chemin := "") -> String:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_STRING:
			if source.has(cle):
				echouer(chemin + cle, "chaîne attendue")
			return ""
		return valeur

	## Chaîne descriptive : `defaut` si le champ manque ou n'est pas une chaîne.
	func texte_facultatif(source: Dictionary, cle: String, defaut: String) -> String:
		var valeur: Variant = source.get(cle)
		return valeur if typeof(valeur) == TYPE_STRING else defaut

	## Booléen (true ou false).
	func booleen(source: Dictionary, cle: String, chemin := "") -> bool:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_BOOL:
			if source.has(cle):
				echouer(chemin + cle, "true ou false attendu")
			return false
		return valeur

	## Objet JSON.
	func objet(source: Dictionary, cle: String, chemin := "") -> Dictionary:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_DICTIONARY:
			if source.has(cle):
				echouer(chemin + cle, "objet attendu")
			return {}
		return valeur

	## Tableau JSON.
	func tableau(source: Dictionary, cle: String, chemin := "") -> Array:
		var valeur: Variant = _brut(source, cle, chemin)
		if typeof(valeur) != TYPE_ARRAY:
			if source.has(cle):
				echouer(chemin + cle, "tableau attendu")
			return []
		return valeur

	## Tableau de nombres finis.
	func nombres(source: Dictionary, cle: String, chemin := "") -> PackedFloat64Array:
		var resultat := PackedFloat64Array()
		var elements := tableau(source, cle, chemin)
		for i in elements.size():
			if not est_nombre(elements[i]):
				echouer("%s%s[%d]" % [chemin, cle, i], "nombre fini attendu")
				return PackedFloat64Array()
			resultat.append(float(elements[i]))
		return resultat

	## Tableau de chaînes.
	func textes(source: Dictionary, cle: String, chemin := "") -> PackedStringArray:
		var resultat := PackedStringArray()
		var elements := tableau(source, cle, chemin)
		for i in elements.size():
			if typeof(elements[i]) != TYPE_STRING:
				echouer("%s%s[%d]" % [chemin, cle, i], "chaîne attendue")
				return PackedStringArray()
			resultat.append(elements[i])
		return resultat

	## Élément `i` d'un tableau, qui doit être un objet JSON.
	func element_objet(elements: Array, i: int, chemin: String) -> Dictionary:
		if typeof(elements[i]) != TYPE_DICTIONARY:
			echouer("%s[%d]" % [chemin, i], "objet attendu")
			return {}
		return elements[i]


## Découpe du flux TCP en lignes (un message par ligne, "\n" final, TAILLE_MAX_LIGNE octets au plus).
class TamponLignes:
	var erreur := ""               # renseignée si une ligne dépasse la taille maximale
	var _octets := PackedByteArray()

	## Ajoute des octets reçus.
	func ajouter(donnees: PackedByteArray) -> void:
		_octets.append_array(donnees)

	## Lignes complètes reçues, sans leur "\n". Une ligne trop longue vide le tampon et renseigne
	## `erreur` : le découpage du flux n'est plus sûr, la session doit être fermée.
	func extraire() -> Array[PackedByteArray]:
		var lignes: Array[PackedByteArray] = []
		var debut := 0
		var fin := _octets.find(10, debut)
		while fin != -1:
			if fin - debut + 1 > TAILLE_MAX_LIGNE:
				return _rejeter(fin - debut + 1)
			lignes.append(_octets.slice(debut, fin))
			debut = fin + 1
			fin = _octets.find(10, debut)
		_octets = _octets.slice(debut)
		if _octets.size() >= TAILLE_MAX_LIGNE:
			return _rejeter(_octets.size())
		return lignes

	## Octets en attente d'une fin de ligne.
	func en_attente() -> int:
		return _octets.size()

	## Oublie tout (nouvelle session).
	func vider() -> void:
		_octets.clear()
		erreur = ""

	func _rejeter(taille: int) -> Array[PackedByteArray]:
		erreur = "ligne TCP de plus de %d octets (au moins %d)" % [TAILLE_MAX_LIGNE, taille]
		_octets.clear()
		return []


# --- Fonctions --------------------------------------------------------------------------------

## Nombre JSON fini (les booléens n'en sont pas).
static func est_nombre(valeur: Variant) -> bool:
	return Lecteur.est_nombre(valeur)


## Message → JSON UTF-8 compact, sans fin de ligne ; tableau vide si une valeur n'est pas codable
## (NaN et infinis interdits, comme protocole.encoder).
static func encoder(message: Dictionary) -> PackedByteArray:
	if typeof(message.get("type")) != TYPE_STRING or not _codable(message):
		return PackedByteArray()
	return JSON.stringify(message, "", false, true).to_utf8_buffer()


## Message TCP : JSON suivi de "\n", TAILLE_MAX_LIGNE octets au plus ; tableau vide sinon.
static func encoder_ligne(message: Dictionary) -> PackedByteArray:
	var octets := encoder(message)
	if octets.is_empty() or octets.size() + 1 > TAILLE_MAX_LIGNE:
		return PackedByteArray()
	octets.append(10)
	return octets


## Message UDP : JSON seul, TAILLE_MAX_DATAGRAMME octets au plus ; tableau vide sinon.
static func encoder_datagramme(message: Dictionary) -> PackedByteArray:
	var octets := encoder(message)
	if octets.size() > TAILLE_MAX_DATAGRAMME:
		return PackedByteArray()
	return octets


## Ligne TCP (sans son "\n") ou datagramme → message : objet JSON qui a un "type" chaîne.
## En cas de défaut, le lecteur le consigne et le message rendu est vide.
static func decoder(octets: PackedByteArray, lecteur: Lecteur) -> Dictionary:
	var json := JSON.new()
	if json.parse(octets.get_string_from_utf8()) != OK:
		lecteur.echouer("JSON", "invalide : " + json.get_error_message())
		return {}
	if typeof(json.data) != TYPE_DICTIONARY:
		lecteur.echouer("message", "un message est un objet JSON")
		return {}
	var message: Dictionary = json.data
	if typeof(message.get("type")) != TYPE_STRING:
		lecteur.echouer("type", "message sans champ « type »")
		return {}
	return message


# --- Messages du client ------------------------------------------------------------------------

## bonjour : premier message de la session.
static func bonjour(version: String) -> Dictionary:
	return {"type": BONJOUR, "protocole": PROTOCOLE, "client": CLIENT, "version": version, "role": ROLE_POSTE}


## ordres : seules les commandes présentes changent (valeurs SI : barre en rad, régime en tr/s).
static func ordres(id: int, navire: String, valeurs: Dictionary) -> Dictionary:
	return {"type": ORDRES, "id": id, "navire": navire, "ordres": valeurs}


## simulation : pause et accélération, champs facultatifs (null : absent du message).
static func simulation(id: int, pause: Variant, acceleration: Variant) -> Dictionary:
	var message := {"type": SIMULATION, "id": id}
	if pause != null:
		message["pause"] = bool(pause)
	if acceleration != null:
		message["acceleration"] = float(acceleration)
	return message


## au_revoir : fin de session demandée par le client.
static func au_revoir() -> Dictionary:
	return {"type": AU_REVOIR}


## abonnement : datagramme UDP qui porte le jeton de session.
static func abonnement(session: String) -> Dictionary:
	return {"type": ABONNEMENT, "session": session}


# --- Messages du serveur -------------------------------------------------------------------------

## bienvenue → Bienvenue ; défaut consigné dans le lecteur.
static func lire_bienvenue(m: Dictionary, l: Lecteur) -> Bienvenue:
	var b := Bienvenue.new()
	b.protocole = l.entier(m, "protocole")
	b.serveur = l.texte_facultatif(m, "serveur", "")
	b.version = l.texte_facultatif(m, "version", "")
	b.session = l.texte(m, "session")
	b.port_udp = l.entier(m, "port_udp")
	b.dt = l.nombre(m, "dt")
	b.periode_etats = l.nombre(m, "periode_etats")
	var scenario := l.objet(m, "scenario")
	b.scenario_nom = l.texte(scenario, "nom", "scenario.")
	b.scenario_titre = l.texte_facultatif(scenario, "titre", b.scenario_nom)
	b.navire_joue = l.texte(m, "navire_joue")
	if not l.valide():
		return b
	if b.protocole != PROTOCOLE:
		l.echouer("protocole", "protocole %d non pris en charge (Phileas : protocole %d)" % [b.protocole, PROTOCOLE])
	elif b.session.length() != 32 or not b.session.is_valid_hex_number(false):
		l.echouer("session", "jeton de 32 caractères hexadécimaux attendu")
	elif b.port_udp < 1 or b.port_udp > 65535:
		l.echouer("port_udp", "port %d hors de [1, 65535]" % b.port_udp)
	elif b.dt <= 0.0 or b.periode_etats <= 0.0:
		l.echouer("dt", "pas et période des états doivent être positifs")
	return b


## zone → Zone ; défaut consigné dans le lecteur.
static func lire_zone(m: Dictionary, l: Lecteur) -> Zone:
	var z := Zone.new()
	z.nom = l.texte(m, "nom")
	z.titre = l.texte_facultatif(m, "titre", z.nom)
	z.synthetique = l.booleen(m, "synthetique")
	var centre := l.objet(m, "centre")
	z.centre_lat = l.nombre(centre, "lat", "centre.")
	z.centre_lon = l.nombre(centre, "lon", "centre.")
	var emprise := l.objet(m, "emprise")
	z.n_min = l.nombre(emprise, "n_min", "emprise.")
	z.n_max = l.nombre(emprise, "n_max", "emprise.")
	z.e_min = l.nombre(emprise, "e_min", "emprise.")
	z.e_max = l.nombre(emprise, "e_max", "emprise.")
	if l.valide() and (z.n_min >= z.n_max or z.e_min >= z.e_max):
		l.echouer("emprise", "rectangle vide (n_min < n_max et e_min < e_max attendus)")
	z.profondeur = l.nombre_ou_nan(m, "profondeur")

	var terres := l.tableau(m, "terres")
	for i in terres.size():
		var chemin := "terres[%d]" % i
		var t := l.element_objet(terres, i, "terres")
		var terre := Terre.new()
		terre.nom = l.texte_facultatif(t, "nom", "")
		var points := l.tableau(t, "points", chemin + ".")
		if l.valide() and points.size() < 3:
			l.echouer(chemin + ".points", "au moins 3 sommets attendus")
		for j in points.size():
			var point: Variant = points[j]
			if typeof(point) != TYPE_ARRAY or (point as Array).size() != 2 \
					or not est_nombre(point[0]) or not est_nombre(point[1]):
				l.echouer("%s.points[%d]" % [chemin, j], "[n, e] attendu (deux nombres finis)")
				break
			terre.n.append(float(point[0]))
			terre.e.append(float(point[1]))
		if not l.valide():
			return z
		z.terres.append(terre)

	var balises := l.tableau(m, "balises")
	for i in balises.size():
		var chemin := "balises[%d]." % i
		var b := l.element_objet(balises, i, "balises")
		var balise := Balise.new()
		balise.nom = l.texte(b, "nom", chemin)
		balise.genre = l.texte(b, "genre", chemin)
		balise.n = l.nombre(b, "n", chemin)
		balise.e = l.nombre(b, "e", chemin)
		balise.lat = l.nombre(b, "lat", chemin)
		balise.lon = l.nombre(b, "lon", chemin)
		if not l.valide():
			return z
		z.balises.append(balise)

	if m.has("attributions"):
		z.attributions = l.textes(m, "attributions")
	return z


## navires → Navires ; défaut consigné dans le lecteur.
static func lire_navires(m: Dictionary, l: Lecteur) -> Navires:
	var resultat := Navires.new()
	var elements := l.tableau(m, "navires")
	for i in elements.size():
		var chemin := "navires[%d]." % i
		var o := l.element_objet(elements, i, "navires")
		var nv := DescriptionNavire.new()
		nv.nom = l.texte(o, "nom", chemin)
		nv.modele = l.texte_facultatif(o, "modele", "")
		nv.titre = l.texte_facultatif(o, "titre", nv.nom)
		nv.type_navire = l.texte_facultatif(o, "type_navire", "")
		nv.joue = l.booleen(o, "joue", chemin)
		nv.Lpp = l.nombre(o, "Lpp", chemin)
		nv.B = l.nombre(o, "B", chemin)
		nv.d = l.nombre(o, "d", chemin)
		nv.nombre_safrans = l.entier(o, "nombre_safrans", chemin)
		nv.barre_max = l.nombre(o, "barre_max", chemin)
		nv.vitesse_barre = l.nombre(o, "vitesse_barre", chemin)
		nv.nombre_helices = l.entier(o, "nombre_helices", chemin)
		nv.regime_min = l.nombre(o, "regime_min", chemin)
		nv.regime_max = l.nombre(o, "regime_max", chemin)
		var positions := l.tableau(o, "transmetteur", chemin)
		for j in positions.size():
			var chemin_position := "%stransmetteur[%d]." % [chemin, j]
			var p := l.element_objet(positions, j, chemin + "transmetteur")
			var position := PositionTransmetteur.new()
			position.position = l.texte(p, "position", chemin_position)
			position.libelle = l.texte_facultatif(p, "libelle", position.position)
			position.regime = l.nombre(p, "regime", chemin_position)
			if not l.valide():
				return resultat
			if not nv.transmetteur.is_empty() and position.regime < nv.transmetteur[-1].regime:
				l.echouer(chemin + "transmetteur", "positions attendues par régime croissant")
				return resultat
			nv.transmetteur.append(position)
		nv.commandes = l.textes(o, "commandes", chemin)
		if l.valide() and (nv.Lpp <= 0.0 or nv.B <= 0.0):
			l.echouer(chemin + "Lpp", "dimensions positives attendues")
		if l.valide() and (nv.barre_max < 0.0 or nv.regime_min > nv.regime_max):
			l.echouer(chemin + "barre_max", "limites des commandes incohérentes")
		if not l.valide():
			return resultat
		resultat.liste.append(nv)
	return resultat


## etat → Etat ; défaut consigné dans le lecteur.
static func lire_etat(m: Dictionary, l: Lecteur) -> Etat:
	var etat := Etat.new()
	etat.pas = l.entier(m, "pas")
	etat.heure = l.nombre(m, "heure")
	etat.pause = l.booleen(m, "pause")
	etat.acceleration = l.nombre(m, "acceleration")
	etat.retard = l.nombre(m, "retard")
	var elements := l.tableau(m, "navires")
	for i in elements.size():
		var chemin := "navires[%d]." % i
		var o := l.element_objet(elements, i, "navires")
		var en := EtatNavire.new()
		en.nom = l.texte(o, "nom", chemin)
		en.n = l.nombre(o, "n", chemin)
		en.e = l.nombre(o, "e", chemin)
		en.lat = l.nombre(o, "lat", chemin)
		en.lon = l.nombre(o, "lon", chemin)
		en.cap_grille = l.nombre(o, "cap_grille", chemin)
		en.cap_vrai = l.nombre(o, "cap_vrai", chemin)
		en.u = l.nombre(o, "u", chemin)
		en.v = l.nombre(o, "v", chemin)
		en.r = l.nombre(o, "r", chemin)
		en.vitesse_fond = l.nombre(o, "vitesse_fond", chemin)
		en.route_fond = l.nombre_ou_nan(o, "route_fond", chemin)
		en.vitesse_surface = l.nombre(o, "vitesse_surface", chemin)
		en.barre_ordonnee = l.nombre(o, "barre_ordonnee", chemin)
		en.barres = l.nombres(o, "barres", chemin)
		en.regime_ordonne = l.nombre(o, "regime_ordonne", chemin)
		en.regimes = l.nombres(o, "regimes", chemin)
		en.alertes = l.textes(o, "alertes", chemin)
		if not l.valide():
			return etat
		etat.navires.append(en)
	if l.valide() and etat.pas < 0:
		l.echouer("pas", "entier positif ou nul attendu")
	return etat


## accuse → Accuse ; défaut consigné dans le lecteur.
static func lire_accuse(m: Dictionary, l: Lecteur) -> Accuse:
	var accuse := Accuse.new()
	accuse.id = l.entier(m, "id")
	if m.has("ordres"):
		var valeurs := l.objet(m, "ordres")
		for nom: Variant in valeurs:
			if typeof(nom) != TYPE_STRING or not est_nombre(valeurs[nom]):
				l.echouer("ordres.%s" % str(nom), "nombre fini attendu")
				break
			accuse.ordres[nom] = float(valeurs[nom])
	return accuse


## erreur → ErreurServeur ; défaut consigné dans le lecteur.
static func lire_erreur(m: Dictionary, l: Lecteur) -> ErreurServeur:
	var resultat := ErreurServeur.new()
	resultat.message = l.texte(m, "message")
	if m.get("id") != null:
		resultat.id = l.entier(m, "id")
	return resultat


## Texte d'un message refus ou fin (champ « message », facultatif pour fin).
static func lire_message(m: Dictionary, l: Lecteur) -> String:
	return l.texte_facultatif(m, "message", "")


# --- Aides ---------------------------------------------------------------------------------------

## Vrai si toutes les valeurs (récursivement) sont codables en JSON strict : pas de NaN ni d'infini.
static func _codable(valeur: Variant) -> bool:
	match typeof(valeur):
		TYPE_FLOAT:
			return is_finite(valeur)
		TYPE_DICTIONARY:
			var dictionnaire: Dictionary = valeur
			for cle: Variant in dictionnaire:
				if typeof(cle) != TYPE_STRING or not _codable(dictionnaire[cle]):
					return false
			return true
		TYPE_ARRAY:
			for element: Variant in valeur:
				if not _codable(element):
					return false
			return true
		TYPE_NIL, TYPE_BOOL, TYPE_INT, TYPE_STRING:
			return true
	return false
