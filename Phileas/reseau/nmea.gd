# ETDEL © 2026 — lecteur NMEA 0183 / IEC 61162-450 du poste : datagrammes, sommes de contrôle, mesures, cibles AIS
#
# Pendant GDScript de la lecture de pytheas/commun/nmea.py (J9a) : mêmes phrases, mêmes règles, même dictionnaire
# des mesures (unités SI, angles en rad dans [0, 2π[ sauf déviation, déclinaison, gîte, assiette et barres, signés ;
# NAN : sans objet ou pas encore reçu). Trames d'exemple communes : pytheas/commun/exemples_nmea/.
#
# Datagramme : forme IEC 61162-450 (en-tête « UdPbC » + octet nul, chaque phrase précédée d'un bloc d'étiquette
# \s:<source>,n:<ligne>*hh\) ou forme 0183 brute (phrases seules). Fins de ligne CR LF ou LF seul. Une ligne dont le
# bloc d'étiquette ou la phrase a une somme de contrôle fausse est écartée ; un autre en-tête 450 (binaire…) est
# ignoré. Les deux transducteurs du sondeur se distinguent par la source : SD0002 = arrière, toute autre (ou pas
# d'étiquette) = avant. 0.31.0 (§ 6.5) : de même GP0002 = GPS 2 et HE0002 = GYRO 2, toute autre source (ou pas
# d'étiquette, forme brute) = GPS 1 et GYRO 1 ; date tenue par chaque récepteur GPS (RMC, ZDA).
#
# Usage : const Nmea := preload("res://reseau/nmea.gd") ; var lecteur := Nmea.MesuresNmea.new() ;
# lecteur.recevoir(octets) ; lecteur.dictionnaire() ; lecteur.heures["gps1"] (heure de simulation à la réception, ms) ;
# lecteur.cibles_ais[mmsi] (messages 1, 2, 3 et 5 des autres navires, VDM) ; lecteur.ais_propre (VDO).
extends RefCounted

const NOEUD := 1852.0 / 3600.0          # m/s (mille marin international)
const SOURCE_SONDEUR_ARRIERE := "SD0002"
const SOURCE_GPS2 := "GP0002"
const SOURCE_GYRO2 := "HE0002"
const LONGUEUR_ENTETE_450 := 6           # « UdPbC » + octet nul
## Clés de chaque instrument (contrat J9a, § 2 ; 0.31.0 : noms des capteurs de Protocole.INSTRUMENTS).
const CLES := {
	"gps1": ["lat", "lon", "sog", "cog", "utc", "qualite"],
	"gps2": ["lat", "lon", "sog", "cog", "utc", "qualite"],
	"gyro1": ["cap", "rot"],
	"gyro2": ["cap", "rot"],
	"magnetique": ["cap", "deviation", "declinaison"],
	"loch": ["u_eau", "v_eau_avant", "v_eau_arriere", "u_fond", "v_fond_avant", "v_fond_arriere"],
	"sondeur": ["avant", "arriere", "tirant_avant", "tirant_arriere"],
	"anemometre": ["apparent_angle", "apparent_vitesse", "vrai_angle", "vrai_vitesse", "vrai_direction"],
	"clinometre": ["gite", "assiette"],
	"barre": ["barres"],
}
## Caractères AIS 6 bits (ITU-R M.1371, valeurs 0 à 63).
const TABLE_6BITS := "@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_ !\"#$%&'()*+,-./0123456789:;<=>?"


## Somme de contrôle NMEA (OU exclusif des octets du corps), deux chiffres hexadécimaux majuscules.
static func somme_controle(corps: String) -> String:
	var x := 0
	for octet in corps.to_ascii_buffer():
		x ^= octet
	return "%02X" % x


## Phrase « $… » ou « !… » → {"adresse": "GPGGA", "champs": PackedStringArray} ; {} si la somme est fausse ou la
## phrase malformée (écartée).
static func lire_phrase(texte: String) -> Dictionary:
	var t := texte
	while t.ends_with("\r") or t.ends_with("\n"):
		t = t.left(t.length() - 1)
	var n := t.length()
	if n < 4 or not (t[0] == "$" or t[0] == "!") or t[n - 3] != "*":
		return {}
	var corps := t.substr(1, n - 4)
	if corps.contains("*") or t.right(2).to_upper() != somme_controle(corps):
		return {}
	var champs := corps.split(",")
	var adresse := champs[0]
	champs.remove_at(0)
	return {"adresse": adresse, "champs": champs}


## Corps d'un bloc d'étiquette (entre les barres obliques inverses) → paramètres ; null si la somme est fausse.
static func lire_etiquette(texte: String) -> Variant:
	var n := texte.length()
	if n < 3 or texte[n - 3] != "*" or texte.right(2).to_upper() != somme_controle(texte.left(n - 3)):
		return null
	var parametres := {}
	for element in texte.left(n - 3).split(","):
		var deux_points := element.find(":")
		if deux_points < 0:
			parametres[element] = ""
		else:
			parametres[element.left(deux_points)] = element.substr(deux_points + 1)
	return parametres


## Datagramme → {"valides": [[étiquette: Dictionary, phrase: String], …], "ecartees": int}.
static func lire_datagramme(octets: PackedByteArray) -> Dictionary:
	var resultat := {"valides": [], "ecartees": 0}
	var debut := 0
	if octets.size() >= LONGUEUR_ENTETE_450 and octets[5] == 0:
		if octets.slice(0, 5).get_string_from_ascii() != "UdPbC":
			return resultat          # autre en-tête IEC 61162-450 : ignoré
		debut = LONGUEUR_ENTETE_450
	var texte := octets.slice(debut).get_string_from_ascii()
	for brute in texte.split("\n"):
		var ligne := brute.trim_suffix("\r")
		if ligne.is_empty():
			continue
		var etiquette := {}
		if ligne.begins_with("\\"):
			var fin := ligne.find("\\", 1)
			var lue: Variant = lire_etiquette(ligne.substr(1, fin - 1)) if fin > 0 else null
			if lue == null:
				resultat["ecartees"] += 1
				continue
			etiquette = lue
			ligne = ligne.substr(fin + 1)
		if lire_phrase(ligne).is_empty():
			resultat["ecartees"] += 1
			continue
		resultat["valides"].append([etiquette, ligne])
	return resultat


# --- Champs ---

static func flottant(champ: String) -> float:
	if champ.is_empty() or not champ.is_valid_float():
		return NAN
	return champ.to_float()


static func _rad(champ: String) -> float:
	var x := flottant(champ)
	return NAN if is_nan(x) else fposmod(deg_to_rad(x), TAU)


static func _rad_signe(champ: String, sens: String, negatif: String) -> float:
	var x := flottant(champ)
	if is_nan(x):
		return NAN
	return deg_to_rad(-x if sens == negatif else x)


static func _ms(champ: String) -> float:
	var x := flottant(champ)
	return NAN if is_nan(x) else x * NOEUD


static func _coordonnee(champ: String, hemisphere: String, negatif: String) -> float:
	var point := champ.find(".")
	if point < 0:
		point = champ.length()
	if point < 3:
		return NAN
	var degres := flottant(champ.left(point - 2))
	var minutes := flottant(champ.substr(point - 2))
	if is_nan(degres) or is_nan(minutes):
		return NAN
	var valeur := degres + minutes / 60.0
	return -valeur if hemisphere == negatif else valeur


static func _secondes_du_jour(champ: String) -> float:
	if champ.length() < 6:
		return NAN
	var h := flottant(champ.substr(0, 2))
	var m := flottant(champ.substr(2, 2))
	var s := flottant(champ.substr(4))
	if is_nan(h) or is_nan(m) or is_nan(s):
		return NAN
	return h * 3600.0 + m * 60.0 + s


static func _utc(date: Array, heure: String) -> float:
	var secondes := _secondes_du_jour(heure)
	if date.is_empty() or is_nan(secondes):
		return NAN
	var jour := Time.get_unix_time_from_datetime_dict({"year": date[0], "month": date[1], "day": date[2],
		"hour": 0, "minute": 0, "second": 0})
	return float(jour) + secondes


# --- AIS (ITU-R M.1371-5) ---

## Charge utile armurée → bits (un octet 0 ou 1 par bit, sans les bits de remplissage) ; vide si un caractère est
## hors table.
static func desarmurer(charge: String, remplissage: int) -> PackedByteArray:
	var bits := PackedByteArray()
	for i in charge.length():
		var c := charge.unicode_at(i)
		if not ((c >= 48 and c <= 87) or (c >= 96 and c <= 119)):
			return PackedByteArray()
		var v := c - 48
		if v > 40:
			v -= 8
		for k in range(5, -1, -1):
			bits.append((v >> k) & 1)
	if remplissage > 0:
		bits.resize(maxi(0, bits.size() - remplissage))
	return bits


static func _entier(bits: PackedByteArray, debut: int, longueur: int, signe := false) -> int:
	var valeur := 0
	for i in range(debut, debut + longueur):
		valeur = (valeur << 1) | bits[i]
	if signe and valeur >= (1 << (longueur - 1)):
		valeur -= 1 << longueur
	return valeur


static func _texte(bits: PackedByteArray, debut: int, longueur: int) -> String:
	var texte := ""
	for i in longueur:
		texte += TABLE_6BITS[_entier(bits, debut + 6 * i, 6)]
	var arobase := texte.find("@")
	if arobase >= 0:
		texte = texte.left(arobase)
	return texte.strip_edges(false, true)


## 0.20.0 : champ ETA du message 5 en « MMJJhhmm » ; "" : non disponible (mois 0, jour 0, heure 24 ou minute 60).
static func _eta(mois: int, jour: int, heure: int, minute: int) -> String:
	if mois == 0 or jour == 0 or heure >= 24 or minute >= 60:
		return ""
	return "%02d%02d%02d%02d" % [mois, jour, heure, minute]


## Messages 1, 2, 3 (position) et 5 (statique) en SI (NAN : non disponible ; seconde −1 : non disponible) ; {} pour
## un autre type ou une charge trop courte.
static func lire_charge_ais(charge: String, remplissage: int) -> Dictionary:
	var bits := desarmurer(charge, remplissage)
	if bits.size() < 38:
		return {}
	var type_message := _entier(bits, 0, 6)
	var mmsi := _entier(bits, 8, 30)
	if type_message in [1, 2, 3] and bits.size() >= 168:
		var rot := _entier(bits, 42, 8, true)
		var sog := _entier(bits, 50, 10)
		var lon := _entier(bits, 61, 28, true)
		var lat := _entier(bits, 89, 27, true)
		var cog := _entier(bits, 116, 12)
		var cap := _entier(bits, 128, 9)
		var seconde := _entier(bits, 137, 6)
		var rot_si := NAN
		if rot == 0:
			rot_si = 0.0
		elif absi(rot) <= 126:
			rot_si = signf(rot) * deg_to_rad(pow(absf(rot) / 4.733, 2.0)) / 60.0
		return {"type": type_message, "mmsi": mmsi, "statut": _entier(bits, 38, 4), "rot": rot_si,
			"sog": NAN if sog == 1023 else sog / 10.0 * NOEUD,
			"lon": NAN if lon == 108600000 else lon / 600000.0,
			"lat": NAN if lat == 54600000 else lat / 600000.0,
			"cog": NAN if cog >= 3600 else deg_to_rad(cog / 10.0),
			"cap": NAN if cap == 511 else deg_to_rad(float(cap)),
			"seconde": -1 if seconde >= 60 else seconde}
	if type_message == 5 and bits.size() >= 420:
		var tirant := _entier(bits, 294, 8)
		return {"type": 5, "mmsi": mmsi, "imo": _entier(bits, 40, 30), "indicatif": _texte(bits, 70, 7),
			"nom": _texte(bits, 112, 20), "type_navire": _entier(bits, 232, 8), "a": _entier(bits, 240, 9),
			"b": _entier(bits, 249, 9), "c": _entier(bits, 258, 6), "d": _entier(bits, 264, 6),
			"tirant": NAN if tirant == 0 else tirant / 10.0, "destination": _texte(bits, 302, 20),
			# 0.20.0 (J11b) : heure d'arrivée prévue « MMJJhhmm » (UTC ; "" : non disponible, mois 0 ou heure 24).
			"eta": _eta(_entier(bits, 274, 4), _entier(bits, 278, 5), _entier(bits, 283, 5), _entier(bits, 288, 6))}
	return {}


## Agrégateur des phrases reçues : dernières valeurs de chaque instrument (mêmes clés que le dictionnaire des
## mesures du serveur, SI, NAN : sans objet ou pas encore reçu), heure de réception, cibles AIS.
class MesuresNmea:
	extends RefCounted

	const Nmea := preload("res://reseau/nmea.gd")
	const Horloge := preload("res://socle/horloge.gd")

	## instrument → Dictionary (clés de Nmea.CLES ; « barre » : {"barres": Array de float}).
	var mesures := {}
	## instrument → heure de simulation (ms, socle/horloge.gd) de la dernière phrase lue de cet instrument.
	var heures := {}
	## MMSI → Dictionary (messages 1, 2, 3, 5 des autres navires, !AIVDM).
	var cibles_ais := {}
	## Navire propre (!AIVDO).
	var ais_propre := {}
	## Côté de chaque safran dans l'ordre de [[safrans]] (« tribord », « babord », « axe ») ; vide : un safran, ou
	## (bâbord, tribord) pour deux.
	var cotes_safrans := PackedStringArray()
	var phrases_lues := 0
	var phrases_ecartees := 0
	var _dates := {}                     # 0.31.0 : capteur GPS → date [année, mois, jour] (RMC, ZDA)
	var _fragments := {}

	## Lit un datagramme ; rend le nombre de phrases acceptées.
	func recevoir(octets: PackedByteArray) -> int:
		var lu := Nmea.lire_datagramme(octets)
		phrases_ecartees += int(lu["ecartees"])
		var acceptees := 0
		for paire: Array in lu["valides"]:
			if lire(paire[1], paire[0]):
				acceptees += 1
		phrases_lues += acceptees
		return acceptees

	## Copie du dictionnaire des mesures.
	func dictionnaire() -> Dictionary:
		return mesures.duplicate(true)

	func _instrument(nom: String) -> Dictionary:
		if not mesures.has(nom):
			var valeurs := {}
			for cle: String in Nmea.CLES[nom]:
				valeurs[cle] = NAN
			if nom == "barre":
				valeurs["barres"] = []
			mesures[nom] = valeurs
		heures[nom] = Horloge.ms()
		return mesures[nom]

	## Lit une phrase (somme vérifiée) ; faux si elle est écartée ou d'un type inconnu.
	func lire(texte: String, etiquette := {}) -> bool:
		var lue := Nmea.lire_phrase(texte)
		if lue.is_empty():
			return false
		var adresse: String = lue["adresse"]
		var f: PackedStringArray = lue["champs"]
		var type_phrase := adresse.substr(2)
		var source: String = etiquette.get("s", "")
		var nom_gps := "gps2" if source == Nmea.SOURCE_GPS2 else "gps1"
		var nom_gyro := "gyro2" if source == Nmea.SOURCE_GYRO2 else "gyro1"
		match type_phrase:
			"GGA":
				if f.size() < 6:
					return false
				var gps := _instrument(nom_gps)
				var qualite := f[5].to_int() if f[5].is_valid_int() else 0
				gps["qualite"] = float(qualite) if qualite > 0 else NAN
				if qualite > 0:
					gps["lat"] = Nmea._coordonnee(f[1], f[2], "S")
					gps["lon"] = Nmea._coordonnee(f[3], f[4], "W")
				var utc := Nmea._utc(_dates.get(nom_gps, []), f[0])
				if not is_nan(utc):
					gps["utc"] = utc
			"RMC":
				if f.size() < 9:
					return false
				var gps := _instrument(nom_gps)
				if f[8].length() == 6 and f[8].is_valid_int():
					var aa := f[8].substr(4, 2).to_int()
					_dates[nom_gps] = [2000 + aa if aa < 80 else 1900 + aa, f[8].substr(2, 2).to_int(),
							f[8].substr(0, 2).to_int()]
				gps["utc"] = Nmea._utc(_dates.get(nom_gps, []), f[0])
				if f[1] == "A":
					gps["lat"] = Nmea._coordonnee(f[2], f[3], "S")
					gps["lon"] = Nmea._coordonnee(f[4], f[5], "W")
					gps["sog"] = Nmea._ms(f[6])
					gps["cog"] = Nmea._rad(f[7])
			"VTG":
				if f.size() < 5:
					return false
				var gps := _instrument(nom_gps)
				gps["cog"] = Nmea._rad(f[0])
				gps["sog"] = Nmea._ms(f[4])
			"ZDA":
				if f.size() < 4:
					return false
				var gps := _instrument(nom_gps)
				if f[1].is_valid_int() and f[2].is_valid_int() and f[3].is_valid_int():
					_dates[nom_gps] = [f[3].to_int(), f[2].to_int(), f[1].to_int()]
				gps["utc"] = Nmea._utc(_dates.get(nom_gps, []), f[0])
			"HDT":
				_instrument(nom_gyro)["cap"] = Nmea._rad(f[0])
			"ROT":
				if f.size() < 2:
					return false
				var x := Nmea.flottant(f[0]) if f[1] == "A" else NAN
				_instrument(nom_gyro)["rot"] = NAN if is_nan(x) else deg_to_rad(x) / 60.0
			"HDG":
				if f.size() < 5:
					return false
				var m := _instrument("magnetique")
				m["cap"] = Nmea._rad(f[0])
				m["deviation"] = Nmea._rad_signe(f[1], f[2], "W")
				m["declinaison"] = Nmea._rad_signe(f[3], f[4], "W")
			"VBW":
				if f.size() < 6:
					return false
				var lo := _instrument("loch")
				var eau := f[2] == "A"
				var fond := f[5] == "A"
				lo["u_eau"] = Nmea._ms(f[0]) if eau else NAN
				lo["v_eau_avant"] = Nmea._ms(f[1]) if eau else NAN
				lo["u_fond"] = Nmea._ms(f[3]) if fond else NAN
				lo["v_fond_avant"] = Nmea._ms(f[4]) if fond else NAN
				lo["v_eau_arriere"] = Nmea._ms(f[6]) if f.size() > 7 and f[7] == "A" else NAN
				lo["v_fond_arriere"] = Nmea._ms(f[8]) if f.size() > 9 and f[9] == "A" else NAN
			"DPT", "DBT":
				var s := _instrument("sondeur")
				var cote := "arriere" if source == Nmea.SOURCE_SONDEUR_ARRIERE else "avant"
				if type_phrase == "DPT":
					if f.size() < 2:
						return false
					s[cote] = Nmea.flottant(f[0])
					s["tirant_" + cote] = Nmea.flottant(f[1])
				else:
					if f.size() < 3:
						return false
					s[cote] = Nmea.flottant(f[2])
			"MWV":
				if f.size() < 5 or f[4] != "A" or not (f[1] == "R" or f[1] == "T"):
					return false
				var a := _instrument("anemometre")
				var prefixe := "apparent" if f[1] == "R" else "vrai"
				var facteurs := {"N": NOEUD, "M": 1.0, "K": 1.0 / 3.6, "S": 1609.344 / 3600.0}
				var vitesse := Nmea.flottant(f[2])
				a[prefixe + "_angle"] = Nmea._rad(f[0])
				a[prefixe + "_vitesse"] = vitesse * float(facteurs[f[3]]) if facteurs.has(f[3]) else NAN
			"MWD":
				_instrument("anemometre")["vrai_direction"] = Nmea._rad(f[0])
			"RSA":
				if f.size() < 4:
					return false
				var tribord := deg_to_rad(Nmea.flottant(f[0])) if f[1] == "A" else NAN
				var babord := deg_to_rad(Nmea.flottant(f[2])) if f[3] == "A" else NAN
				var barres := []
				if is_nan(babord):
					if not is_nan(tribord):
						barres = [tribord]
				else:
					var cotes := cotes_safrans if cotes_safrans.size() == 2 else PackedStringArray(["babord", "tribord"])
					for cote in cotes:
						barres.append(babord if cote == "babord" else tribord)
				_instrument("barre")["barres"] = barres
			"XDR":
				var c := _instrument("clinometre")
				var i := 0
				while i + 3 < f.size():
					if f[i] == "A" and f[i + 2] == "D":
						var x := Nmea.flottant(f[i + 1])
						if f[i + 3] == "PTCH":
							c["assiette"] = NAN if is_nan(x) else deg_to_rad(x)
						elif f[i + 3] == "ROLL":
							c["gite"] = NAN if is_nan(x) else deg_to_rad(x)
					i += 4
			"VDM", "VDO":
				return _lire_ais(type_phrase, f)
			_:
				return false
		return true

	func _lire_ais(type_phrase: String, f: PackedStringArray) -> bool:
		if f.size() < 6 or not f[0].is_valid_int() or not f[1].is_valid_int() or not f[5].is_valid_int():
			return false
		var total := f[0].to_int()
		var rang := f[1].to_int()
		if rang < 1 or rang > total:
			return false
		var charge := ""
		if total == 1:
			charge = f[4]
		else:
			var cle := "%s|%s|%s" % [type_phrase, f[2], f[3]]
			if rang == 1 or not _fragments.has(cle) or _fragments[cle].size() != total:
				var vides := []
				vides.resize(total)
				_fragments[cle] = vides
			_fragments[cle][rang - 1] = f[4]
			for morceau: Variant in _fragments[cle]:
				if morceau == null:
					return true
			for morceau: Variant in _fragments[cle]:
				charge += morceau
			_fragments.erase(cle)
		var message := Nmea.lire_charge_ais(charge, f[5].to_int())
		if message.is_empty():
			return false
		message.erase("type")
		# Heure de simulation à la réception du dernier message de position (« recu_ms ») et du dernier message
		# statique (« recu_statique_ms ») : âge et perte des cibles au moniteur AIS.
		message["recu_statique_ms" if message.has("nom") else "recu_ms"] = Horloge.ms()
		if type_phrase == "VDO":
			ais_propre.merge(message, true)
		else:
			var mmsi: int = message["mmsi"]
			if not cibles_ais.has(mmsi):
				cibles_ais[mmsi] = {}
			cibles_ais[mmsi].merge(message, true)
		return true
