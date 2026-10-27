# ETDEL © 2026 — lecture JSON stricte du protocole : syntaxe RFC 8259, UTF-8 valide, nombres arrondis au plus près
#
# Pourquoi pas la classe JSON de Godot (mesuré sur Godot 4.7.2 avec 60 000 nombres écrits par repr() de Python,
# comparés au bit près au double d'origine) :
#   - elle admet plus que la RFC 8259 : virgule finale, zéros en tête (« 01 »), point final (« 1. »), caractères de
#     commande dans les chaînes ; un nombre hors des doubles (« 1e400 ») y devient un infini ;
#   - elle ne lit pas les nombres au plus près : diffèrent du double d'origine 12,7 % des positions tirées dans
#     ±20 km, 8,2 % des vitesses dans ±10 m/s, 7,8 % des angles dans [0, 2π[, 90 % des nombres sous 10⁻³ (leurs
#     derniers chiffres sont perdus), 47 % des nombres de 10⁻³⁰⁰ à 10³⁰⁰ (les sous-normaux deviennent 0, « 1e23 »
#     donne 9.999999999999999e+22) ; aucun des nombres arrondis au dixième. Les littéraux flottants de GDScript ont
#     le même défaut (9007199254740991.0 s'y lit 9007199254740990).
# La forme canonique du protocole compare les nombres au bit près (PROTOCOLE_RESEAU.md § 4.3) : ce lecteur rend,
# pour chaque nombre JSON, le double le plus proche (égalité : mantisse paire), comme float() de Python, donc
# exactement le double que le serveur a écrit (repr de Python, aller-retour exact).
#
# Méthode des nombres : chiffres significatifs D (entier décimal) et exposant E, valeur D·10^E.
#   - chemin rapide (Clinger 1990) : D ≤ 2⁵³ et |E| ≤ 22, une seule opération entre deux doubles exacts (les
#     puissances de 10 jusqu'à 10²² sont exactes ; elles sont calculées par produits, jamais écrites en littéral) ;
#   - sinon : approximation à quelques ulp près, puis correction par comparaisons exactes en entiers longs (base
#     2²⁴) de D·10^E avec les milieux entre doubles voisins, jusqu'au double le plus proche.
# Autres règles (RFC 8259, RFC 3629) : un seul élément entouré de blancs JSON ; chaînes sans caractère de commande,
# échappements connus, UTF-8 valide, paires de demi-codets UTF-16 en \uXXXX recomposées (un demi-codet isolé est
# refusé : il n'a pas de forme UTF-8) ; objets et tableaux imbriqués sur un nombre de niveaux borné (l'élément
# lu : niveau 1 ; le protocole en admet IMBRICATION_MAX). Clé répétée : la dernière l'emporte (comme Python).
# Chaînes et clés lues exactement comme Python (mesuré sur Godot 4.7.2) :
#   - PackedByteArray.get_string_from_utf8 retire une marque d'ordre des octets (EF BB BF, U+FEFF) placée en tête
#     des octets qu'on lui donne ; un U+FEFF en tête d'une chaîne JSON en fait pourtant partie. Les octets d'une
#     chaîne sont donc décodés précédés de son guillemet ouvrant, retiré ensuite ;
#   - le caractère NUL (\u0000) est refusé : une chaîne de Godot ne peut pas le contenir (String.chr(0) donne
#     U+FFFD) ; le protocole l'interdit des deux côtés (PROTOCOLE_RESEAU.md § 4.2, règle 1).
# Résultat : Dictionary, Array, String, float (tous les nombres), bool, null.
class_name JsonStrict
extends RefCounted

## Imbrication la plus profonde que ce lecteur accepte de lire (objets et tableaux, l'élément lu : niveau 1).
## L'analyse est récursive, deux appels par niveau : la pile d'appels de GDScript (1024 appels par défaut) tient
## bien au-delà. Le protocole en admet moins (Protocole.IMBRICATION_MAX, passé à lire).
const PROFONDEUR_MAX := 128

const _MASQUE := 16777215              # 2²⁴ − 1 : un chiffre des entiers longs (base 2²⁴)
const _CINQ_13 := 1220703125           # 5¹³, plus grande puissance de 5 sous 2³¹
const _MASQUE_52 := 4503599627370495   # 2⁵² − 1
const _BITS_INFINI := 9218868437227405312   # 0x7FF0000000000000
## Échappements d'un caractère (octet qui suit la barre oblique inverse → octet du caractère).
const _ECHAPPEMENTS := {34: 34, 92: 92, 47: 47, 98: 8, 102: 12, 110: 10, 114: 13, 116: 9}

## Motif du premier défaut, "" si la lecture a réussi.
var erreur := ""

var _o := PackedByteArray()
var _i := 0
var _taille := 0
var _imbrication_max := PROFONDEUR_MAX

static var _puissances_10 := PackedFloat64Array()


## Texte JSON (UTF-8) → valeur ; null et `erreur` renseignée s'il n'est pas conforme, ou si des objets et tableaux
## sont imbriqués sur plus de `imbrication_max` niveaux (PROFONDEUR_MAX au plus).
func lire(octets: PackedByteArray, imbrication_max := PROFONDEUR_MAX) -> Variant:
	_o = octets
	_taille = octets.size()
	_i = 0
	_imbrication_max = mini(imbrication_max, PROFONDEUR_MAX)
	erreur = ""
	_blancs()
	var valeur: Variant = _valeur(0)
	if not erreur.is_empty():
		return null
	_blancs()
	if _i < _taille:
		_echouer("texte après l'élément JSON")
		return null
	return valeur


# --- Analyse ---------------------------------------------------------------------------------------------

func _echouer(motif: String) -> Variant:
	if erreur.is_empty():
		erreur = "%s (octet %d)" % [motif, _i + 1]
	return null


func _blancs() -> void:
	while _i < _taille:
		var c := _o[_i]
		if c != 32 and c != 9 and c != 10 and c != 13:
			return
		_i += 1


func _valeur(profondeur: int) -> Variant:
	if _i >= _taille:
		return _echouer("texte JSON incomplet")
	var c := _o[_i]
	if c == 123:
		return _objet(profondeur + 1)
	if c == 91:
		return _tableau(profondeur + 1)
	if c == 34:
		return _chaine()
	if c == 45 or (c >= 48 and c <= 57):
		return _nombre()
	if _mot("true"):
		return true
	if _mot("false"):
		return false
	if _mot("null"):
		return null
	return _echouer("valeur JSON attendue")


func _mot(mot: String) -> bool:
	if _i + mot.length() > _taille:
		return false
	for k in mot.length():
		if _o[_i + k] != mot.unicode_at(k):
			return false
	_i += mot.length()
	return true


func _objet(profondeur: int) -> Variant:
	if profondeur > _imbrication_max:
		return _echouer("plus de %d niveaux d'objets et de tableaux" % _imbrication_max)
	_i += 1
	var resultat := {}
	_blancs()
	if _i < _taille and _o[_i] == 125:
		_i += 1
		return resultat
	while true:
		if _i >= _taille or _o[_i] != 34:
			return _echouer("clé entre guillemets attendue")
		var cle: Variant = _chaine()
		if not erreur.is_empty():
			return null
		_blancs()
		if _i >= _taille or _o[_i] != 58:
			return _echouer("« : » attendu")
		_i += 1
		_blancs()
		var valeur: Variant = _valeur(profondeur)
		if not erreur.is_empty():
			return null
		resultat[cle] = valeur
		_blancs()
		if _i < _taille and _o[_i] == 44:
			_i += 1
			_blancs()
		elif _i < _taille and _o[_i] == 125:
			_i += 1
			return resultat
		else:
			return _echouer("« , » ou « } » attendu")
	return null


func _tableau(profondeur: int) -> Variant:
	if profondeur > _imbrication_max:
		return _echouer("plus de %d niveaux d'objets et de tableaux" % _imbrication_max)
	_i += 1
	var resultat := []
	_blancs()
	if _i < _taille and _o[_i] == 93:
		_i += 1
		return resultat
	while true:
		var valeur: Variant = _valeur(profondeur)
		if not erreur.is_empty():
			return null
		resultat.append(valeur)
		_blancs()
		if _i < _taille and _o[_i] == 44:
			_i += 1
			_blancs()
		elif _i < _taille and _o[_i] == 93:
			_i += 1
			return resultat
		else:
			return _echouer("« , » ou « ] » attendu")
	return null


## Chaîne JSON (guillemet en _i) → String ; échappements décodés, UTF-8 vérifié.
func _chaine() -> Variant:
	var guillemet := _i
	_i += 1
	var simple := true                 # aucun échappement : la tranche d'octets suffit
	var octets := PackedByteArray()
	while _i < _taille:
		var c := _o[_i]
		if c == 34:
			# Octets précédés du guillemet ouvrant, ôté après le décodage : get_string_from_utf8 garde alors un U+FEFF
			# qui ouvre la chaîne (voir l'en-tête).
			var texte := (_o.slice(guillemet, _i) if simple else octets).get_string_from_utf8().substr(1)
			_i += 1
			return texte
		if c < 32:
			return _echouer("caractère de commande dans une chaîne")
		if c == 92:
			if simple:
				simple = false
				octets = _o.slice(guillemet, _i)
			if not _echappement(octets):
				return null
		elif c < 128:
			if not simple:
				octets.append(c)
			_i += 1
		else:
			var fin := _utf8(_o, _i)
			if fin < 0:
				return _echouer("UTF-8 invalide")
			if not simple:
				octets.append_array(_o.slice(_i, fin))
			_i = fin
	return _echouer("chaîne non fermée")


## Échappement en _i (barre oblique inverse) ajouté à `octets` en UTF-8 ; faux après un défaut.
func _echappement(octets: PackedByteArray) -> bool:
	if _i + 1 >= _taille:
		_echouer("échappement incomplet")
		return false
	var e := _o[_i + 1]
	if _ECHAPPEMENTS.has(e):
		octets.append(_ECHAPPEMENTS[e])
		_i += 2
		return true
	if e != 117:
		_echouer("échappement inconnu")
		return false
	var code := _hexa4(_i + 2)
	if code < 0:
		_echouer("\\u suivi de quatre chiffres hexadécimaux attendu")
		return false
	if code == 0:
		_echouer("caractère NUL (\\u0000) dans une chaîne")
		return false
	_i += 6
	if code >= 0xD800 and code <= 0xDBFF:
		var bas := _hexa4(_i + 2) if _i + 1 < _taille and _o[_i] == 92 and _o[_i + 1] == 117 else -1
		if bas < 0xDC00 or bas > 0xDFFF:
			_echouer("demi-codet UTF-16 isolé")
			return false
		code = 0x10000 + ((code - 0xD800) << 10) + (bas - 0xDC00)
		_i += 6
	elif code >= 0xDC00 and code <= 0xDFFF:
		_echouer("demi-codet UTF-16 isolé")
		return false
	octets.append_array(String.chr(code).to_utf8_buffer())
	return true


func _hexa4(debut: int) -> int:
	if debut + 4 > _taille:
		return -1
	var valeur := 0
	for k in 4:
		var c := _o[debut + k]
		var chiffre := -1
		if c >= 48 and c <= 57:
			chiffre = c - 48
		elif c >= 97 and c <= 102:
			chiffre = c - 87
		elif c >= 65 and c <= 70:
			chiffre = c - 55
		if chiffre < 0:
			return -1
		valeur = valeur * 16 + chiffre
	return valeur


## Caractère UTF-8 de plusieurs octets en `i` (RFC 3629, § 4) : indice qui le suit, −1 s'il est invalide (octet de
## tête interdit, suite tronquée, forme trop longue, demi-codet UTF-16, au-delà de U+10FFFF).
static func _utf8(o: PackedByteArray, i: int) -> int:
	var c := o[i]
	var suite := 0
	var bas := 0x80
	var haut := 0xBF
	if c >= 0xC2 and c <= 0xDF:
		suite = 1
	elif c >= 0xE0 and c <= 0xEF:
		suite = 2
		if c == 0xE0:
			bas = 0xA0
		elif c == 0xED:
			haut = 0x9F
	elif c >= 0xF0 and c <= 0xF4:
		suite = 3
		if c == 0xF0:
			bas = 0x90
		elif c == 0xF4:
			haut = 0x8F
	else:
		return -1
	if i + suite >= o.size():
		return -1
	if o[i + 1] < bas or o[i + 1] > haut:
		return -1
	for k in range(2, suite + 1):
		if o[i + k] < 0x80 or o[i + k] > 0xBF:
			return -1
	return i + suite + 1


## Nombre JSON en _i : -?(0|[1-9][0-9]*)(.[0-9]+)?([eE][+-]?[0-9]+)? → double le plus proche.
func _nombre() -> Variant:
	var negatif := false
	if _o[_i] == 45:
		negatif = true
		_i += 1
	if _i >= _taille or not _chiffre(_o[_i]):
		return _echouer("nombre JSON invalide")
	var chiffres := PackedByteArray()          # chiffres significatifs (0 à 9), sans zéros en tête
	var decalage := 0                          # exposant décimal apporté par la partie fractionnaire
	if _o[_i] == 48:
		_i += 1
	else:
		while _i < _taille and _chiffre(_o[_i]):
			chiffres.append(_o[_i] - 48)
			_i += 1
	if _i < _taille and _o[_i] == 46:
		_i += 1
		if _i >= _taille or not _chiffre(_o[_i]):
			return _echouer("chiffre attendu après le point décimal")
		while _i < _taille and _chiffre(_o[_i]):
			if not chiffres.is_empty() or _o[_i] != 48:
				chiffres.append(_o[_i] - 48)
			decalage -= 1
			_i += 1
	var exposant := 0
	if _i < _taille and (_o[_i] == 101 or _o[_i] == 69):
		_i += 1
		var signe := 1
		if _i < _taille and (_o[_i] == 43 or _o[_i] == 45):
			signe = -1 if _o[_i] == 45 else 1
			_i += 1
		if _i >= _taille or not _chiffre(_o[_i]):
			return _echouer("chiffre attendu dans l'exposant")
		while _i < _taille and _chiffre(_o[_i]):
			exposant = mini(exposant * 10 + _o[_i] - 48, 100000000)   # saturé : bien au-delà des doubles
			_i += 1
		exposant *= signe
	var valeur := _decimal_vers_double(chiffres, exposant + decalage)
	if is_inf(valeur):
		return _echouer("nombre hors des flottants doubles")
	return -valeur if negatif else valeur


static func _chiffre(c: int) -> bool:
	return c >= 48 and c <= 57


# --- Conversion décimal → double, arrondie au plus près ----------------------------------------------

## Valeur positive D·10^E (D : chiffres significatifs) → double le plus proche ; INF au-delà de la plus grande.
static func _decimal_vers_double(chiffres: PackedByteArray, exposant: int) -> float:
	var n := chiffres.size()
	while n > 0 and chiffres[n - 1] == 0:     # zéros de queue : dans l'exposant
		n -= 1
		exposant += 1
	if n == 0:
		return 0.0
	if n + exposant > 310:                    # ≥ 10³⁰⁹ : au-delà de la plus grande valeur finie (1,8·10³⁰⁸)
		return INF
	if n + exposant < -324:                   # < 10⁻³²⁵ : sous la moitié du plus petit sous-normal (4,9·10⁻³²⁴)
		return 0.0
	_preparer_puissances()
	if n <= 16:
		var entier := 0
		for k in n:
			entier = entier * 10 + chiffres[k]
		if entier <= 9007199254740992 and absi(exposant) <= 22:
			var m := float(entier)
			return m * _puissances_10[exposant] if exposant >= 0 else m / _puissances_10[-exposant]
	# Approximation (17 premiers chiffres, mises à l'échelle successives), puis correction exacte.
	var tete := 0
	var pris := mini(n, 17)
	for k in pris:
		tete = tete * 10 + chiffres[k]
	var approche := _echelle(float(tete), exposant + n - pris)
	return _corriger(chiffres.slice(0, n), exposant, approche)


static func _preparer_puissances() -> void:
	if not _puissances_10.is_empty():
		return
	var p := 1.0
	for k in 23:
		_puissances_10.append(p)              # 10^k exact jusqu'à 10²² (5²² < 2⁵³)
		p *= 10.0


static func _echelle(x: float, e: int) -> float:
	while e > 22:
		x *= _puissances_10[22]
		e -= 22
	while e < -22:
		x /= _puissances_10[22]
		e += 22
	return x * _puissances_10[e] if e >= 0 else x / _puissances_10[-e]


## Double le plus proche de D·10^E, à partir d'une approximation à quelques ulp : on avance d'un double tant que
## D·10^E dépasse le milieu avec le suivant (ou l'atteint, mantisse impaire), on recule de même.
static func _corriger(chiffres: PackedByteArray, exposant: int, approche: float) -> float:
	var grand_d := _grand_depuis_chiffres(chiffres)
	var gauche := grand_d.duplicate() if exposant < 0 else _grand_fois_puissance_5(grand_d, exposant)
	var bits := 0 if approche <= 0.0 else _BITS_INFINI - 1 if is_inf(approche) else _bits(approche)
	for _essai in 4096:
		var champ := bits >> 52
		var fraction := bits & _MASQUE_52
		var mantisse := fraction if champ == 0 else fraction | (1 << 52)
		var e2 := -1074 if champ == 0 else champ - 1075
		var haut := _comparer_milieu(gauche, exposant, 2 * mantisse + 1, e2 - 1)
		if haut > 0 or (haut == 0 and (mantisse & 1) == 1):
			bits += 1
			if bits >= _BITS_INFINI:
				return INF
			continue
		if bits > 0:
			var bas := 0
			if fraction == 0 and champ >= 2:  # puissance de 2 : le double précédent a un ulp moitié moindre
				bas = _comparer_milieu(gauche, exposant, 4 * mantisse - 1, e2 - 2)
			else:
				bas = _comparer_milieu(gauche, exposant, 2 * mantisse - 1, e2 - 1)
			if bas < 0 or (bas == 0 and (mantisse & 1) == 1):
				bits -= 1
				continue
		break
	return _double(bits)


## Signe de D·10^E − m·2^k (gauche = D·5^E si E ≥ 0, D sinon), en entiers exacts.
static func _comparer_milieu(gauche: PackedInt64Array, exposant: int, m: int, k: int) -> int:
	var a := gauche
	var deux_a := maxi(exposant, 0)
	var b := _grand_depuis_entier(m)
	var deux_b := k
	if exposant < 0:
		b = _grand_fois_puissance_5(b, -exposant)
		deux_b = k - exposant
	if deux_a >= deux_b:
		a = _grand_decale(a, deux_a - deux_b)
	else:
		b = _grand_decale(b, deux_b - deux_a)
	return _grand_comparer(a, b)


static func _bits(x: float) -> int:
	var o := PackedByteArray()
	o.resize(8)
	o.encode_double(0, x)
	return o.decode_s64(0)


static func _double(bits: int) -> float:
	var o := PackedByteArray()
	o.resize(8)
	o.encode_s64(0, bits)
	return o.decode_double(0)


# --- Entiers longs positifs : chiffres de base 2²⁴, poids faibles d'abord -------------------------------

static func _grand_depuis_chiffres(chiffres: PackedByteArray) -> PackedInt64Array:
	var g := PackedInt64Array([0])
	var k := 0
	while k < chiffres.size():
		var paquet := 0
		var facteur := 1
		var fin := mini(k + 7, chiffres.size())   # 10⁷ < 2²⁴
		while k < fin:
			paquet = paquet * 10 + chiffres[k]
			facteur *= 10
			k += 1
		g = _grand_fois_petit(g, facteur, paquet)
	return g


static func _grand_depuis_entier(valeur: int) -> PackedInt64Array:
	var g := PackedInt64Array()
	while valeur > 0:
		g.append(valeur & _MASQUE)
		valeur >>= 24
	if g.is_empty():
		g.append(0)
	return g


## g·f + ajout, avec f < 2³¹ et ajout < 2²⁴ (produits sous 2⁵⁶ : pas de dépassement des entiers de 64 bits).
static func _grand_fois_petit(g: PackedInt64Array, f: int, ajout := 0) -> PackedInt64Array:
	var resultat := PackedInt64Array()
	resultat.resize(g.size())
	var retenue := ajout
	for k in g.size():
		var produit := g[k] * f + retenue
		resultat[k] = produit & _MASQUE
		retenue = produit >> 24
	while retenue > 0:
		resultat.append(retenue & _MASQUE)
		retenue >>= 24
	return resultat


static func _grand_fois_puissance_5(g: PackedInt64Array, p: int) -> PackedInt64Array:
	var resultat := g
	while p >= 13:
		resultat = _grand_fois_petit(resultat, _CINQ_13)
		p -= 13
	var reste := 1
	for _k in p:
		reste *= 5
	return _grand_fois_petit(resultat, reste) if reste > 1 else resultat


static func _grand_decale(g: PackedInt64Array, bits: int) -> PackedInt64Array:
	if bits <= 0:
		return g
	var resultat := PackedInt64Array()
	resultat.resize(floori(bits / 24.0))
	resultat.fill(0)
	var dans_le_chiffre := bits % 24
	var retenue := 0
	for k in g.size():
		var valeur := (g[k] << dans_le_chiffre) | retenue
		resultat.append(valeur & _MASQUE)
		retenue = valeur >> 24
	if retenue > 0:
		resultat.append(retenue)
	return resultat


static func _grand_comparer(a: PackedInt64Array, b: PackedInt64Array) -> int:
	var na := a.size()
	while na > 1 and a[na - 1] == 0:
		na -= 1
	var nb := b.size()
	while nb > 1 and b[nb - 1] == 0:
		nb -= 1
	if na != nb:
		return 1 if na > nb else -1
	for k in range(na - 1, -1, -1):
		if a[k] != b[k]:
			return 1 if a[k] > b[k] else -1
	return 0
