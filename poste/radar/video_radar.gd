# ETDEL © 2026 — Phileas Radar : réception et décodage de la vidéo radar brute (UDP), image polaire des rayons
#
# Vidéo brute calculée par le serveur (PROTOCOLE_RESEAU.md § 7, « vidéo radar » ; codage de référence :
# pytheas/serveur/capteurs/radar/video.py), un rayon par datagramme, sans gain, ni STC, ni FTC : tout le traitement
# d'affichage est fait ici, sur la carte graphique (ecran_radar.gd, traitement_radar.gdshaderinc).
# Image polaire RAYONS_PAR_TOUR lignes × CASES colonnes (R8, code brut de chaque case) : une ligne par gisement à
# l'écran (cap en haut : gisement depuis l'avant ; nord en haut : gisement tourné du cap porté par le rayon), mise à jour
# rayon par rayon ; un rayon perdu garde la ligne du tour précédent. Masque des lignes reçues depuis l'image précédente
# (1 × RAYONS_PAR_TOUR) : seules ces lignes sont retraitées par les shaders. Pour l'ARPA (arpa.gd), le dernier rayon de
# chaque gisement depuis l'avant, avec son heure et le cap du gyro à sa réception.
# Le serveur envoie les rayons par lots (82 rayons d'un coup toutes les 0,1 s à 24 tr/min, 88 Ko), plus que le tampon
# de réception de Windows (64 Kio) : un fil dédié vide la prise au fil de l'eau (sans lui, environ 10 % de rayons perdus
# à l'essai, en secteurs noirs).
extends RefCounted

const MAGIQUE := "PYRV"
const VERSION := 1
const TAILLE_ENTETE := 48
const RAYONS_PAR_TOUR := 2048          # gisement en 1/2048 de tour (§ 7)
const CASES := 1024                    # cases par rayon (§ 7) ; un rayon d'un autre nombre de cases est écarté
## Datagrammes gardés en attente au plus (un tour d'antenne : au-delà, les plus anciens sont perdus).
const ATTENTE_MAX := RAYONS_PAR_TOUR
## Tampon de réception de Godot (octets) : deux tours d'antenne.
const TAMPON_RECEPTION := 2 * RAYONS_PAR_TOUR * (TAILLE_ENTETE + CASES)

var image := Image.create_empty(CASES, RAYONS_PAR_TOUR, false, Image.FORMAT_R8)
var texture := ImageTexture.create_from_image(image)
var texture_masque := ImageTexture.create_from_image(Image.create_empty(1, RAYONS_PAR_TOUR, false, Image.FORMAT_R8))
## Vrai : lignes tournées du cap porté par chaque rayon (nord en haut) ; faux : gisement depuis l'avant (cap en haut).
var nord_en_haut := false
## En-tête du dernier rayon accepté (NAN : aucun encore).
var portee := NAN                      # m, bord extérieur de la dernière case
var zero_db := NAN
var pas_db := NAN
var impulsion := NAN                   # s
var heure := NAN                       # s de simulation
var cap := NAN                         # rad, cap vrai du navire
var rayons_recus := 0
var datagrammes_ecartes := 0
## Émetteur choisi par l'écran (octet 6 : 0 TX A, 1 TX B) : les rayons d'un autre émetteur, encore en route après la
## bascule, sont ignorés. Indicateur d'accord du dernier rayon (octet 7, 0 à 255 ; NAN : aucun).
var emetteur := 0
var indicateur_accord := NAN
## Vrai quand l'image a été vidée (nouvelle échelle, autre présentation) : l'écran efface ses images traitées.
var effacee := false
var port := 0
## Pour l'ARPA (arpa.gd) : dernier rayon reçu de chaque gisement depuis l'avant (jamais tourné), son heure de
## simulation (−INF : aucun à l'échelle en cours) et le cap du gyro à sa réception (`cap_gyro`, posé par l'écran ; NAN :
## pas de gyro). Période du tour (s) estimée sur les rayons reçus ; au départ 2,5 s, 24 tr/min (NOTICE_RADAR.md § 2).
var lignes: Array[PackedByteArray] = []
var heures_lignes := PackedFloat64Array()
var caps_lignes := PackedFloat64Array()
var cap_gyro := NAN
var periode := 2.5

var _udp := PacketPeerUDP.new()
var _fil := Thread.new()
var _verrou := Mutex.new()
var _attente: Array[PackedByteArray] = []
var _ecoute := false
var _masque := PackedByteArray()
var _masque_envoye := false


func _init() -> void:
	_masque.resize(RAYONS_PAR_TOUR)
	lignes.resize(RAYONS_PAR_TOUR)
	heures_lignes.resize(RAYONS_PAR_TOUR)
	heures_lignes.fill(-INF)
	caps_lignes.resize(RAYONS_PAR_TOUR)
	caps_lignes.fill(NAN)


## Écoute la vidéo sur `port_video` (toutes les interfaces : le serveur peut être sur un autre PC) ; rend l'erreur.
func ecouter(port_video: int) -> int:
	fermer()
	port = port_video
	var erreur := _udp.bind(port_video, "*", TAMPON_RECEPTION)
	if erreur == OK:
		_ecoute = true
		_fil.start(_lire)
	return erreur


func fermer() -> void:
	if _ecoute:
		_ecoute = false
		var reveil := PacketPeerUDP.new()     # débloque l'attente du fil
		reveil.set_dest_address("127.0.0.1", port)
		reveil.put_packet(PackedByteArray([0]))
		_fil.wait_to_finish()
	_udp.close()


## Fil de réception : attend les datagrammes et les met en file pour recevoir().
func _lire() -> void:
	while _ecoute:
		if _udp.wait() != OK:
			return
		while _udp.get_available_packet_count() > 0:
			var paquet := _udp.get_packet()
			_verrou.lock()
			_attente.append(paquet)
			if _attente.size() > ATTENTE_MAX:
				_attente.pop_front()
			_verrou.unlock()


## Lit les datagrammes arrivés, place leurs rayons, envoie l'image et le masque à la carte graphique ; rend le nombre de
## rayons placés.
func recevoir() -> int:
	_masque.fill(0)
	var places := 0
	_verrou.lock()
	var paquets := _attente
	_attente = []
	_verrou.unlock()
	for paquet in paquets:
		var rayons := decoder(paquet)
		if rayons.is_empty() or int(rayons["cases"]) != CASES:
			datagrammes_ecartes += 1
			continue
		if int(rayons["radar"]) != emetteur:
			continue
		indicateur_accord = rayons["accord"]
		places += _placer(rayons)
	if places > 0:
		texture.update(image)
	if places > 0 or _masque_envoye:
		texture_masque.update(Image.create_from_data(1, RAYONS_PAR_TOUR, false, Image.FORMAT_R8, _masque))
		_masque_envoye = places > 0
	rayons_recus += places
	return places


## Image vidée : écran vide jusqu'au passage de l'antenne.
func vider() -> void:
	image.fill(Color(0, 0, 0, 0))
	texture.update(image)
	effacee = true


## Autre émetteur : tout repart comme à un changement d'échelle (image vidée, rayons de l'ARPA oubliés).
func changer_emetteur(i: int) -> void:
	emetteur = i
	vider()
	portee = NAN
	indicateur_accord = NAN
	heures_lignes.fill(-INF)


func _placer(rayons: Dictionary) -> int:
	if not is_finite(portee) or absf(float(rayons["portee"]) - portee) > 0.5:
		vider()                         # autre échelle : les rayons de l'ancienne ne valent plus
		heures_lignes.fill(-INF)
	portee = rayons["portee"]
	zero_db = rayons["zero"]
	pas_db = rayons["pas_db"]
	impulsion = rayons["impulsion"]
	heure = rayons["heure"]
	cap = rayons["cap"]
	var donnees: PackedByteArray = rayons["donnees"]
	var decalage := roundi(cap / TAU * RAYONS_PAR_TOUR) if nord_en_haut else 0
	for k in int(rayons["rayons"]):
		var ligne := posmod(int(rayons["gisement"]) + k + decalage, RAYONS_PAR_TOUR)
		var octets := donnees.slice(k * CASES, (k + 1) * CASES)
		var rayon := Image.create_from_data(CASES, 1, false, Image.FORMAT_R8, octets)
		image.blit_rect(rayon, Rect2i(0, 0, CASES, 1), Vector2i(0, ligne))
		_masque[ligne] = 255
		var g := posmod(int(rayons["gisement"]) + k, RAYONS_PAR_TOUR)
		var ecart := heure - heures_lignes[g]
		if ecart > 0.5 and ecart < 30.0:
			periode += 0.05 * (ecart - periode)   # moyenne glissante sur une vingtaine de rayons
		lignes[g] = octets
		heures_lignes[g] = heure
		caps_lignes[g] = cap_gyro
	return int(rayons["rayons"])


## Datagramme de la vidéo radar (§ 7, petit-boutiste) → {balayage, pas, heure, gisement, rayons, cap, portee, cases,
## impulsion (s), zero, pas_db, radar (émetteur), accord (indicateur, 0 à 255), donnees (rayons × cases octets)} ; {} s'il n'est pas de ce format (magique,
## version, 8 bits, longueur), comme video.decoder.
static func decoder(octets: PackedByteArray) -> Dictionary:
	if octets.size() < TAILLE_ENTETE or octets.slice(0, 4).get_string_from_ascii() != MAGIQUE \
			or octets.decode_u8(4) != VERSION or octets.decode_u8(5) != 8:
		return {}
	var rayons := octets.decode_u16(26)
	var cases := octets.decode_u16(36)
	if octets.size() != TAILLE_ENTETE + rayons * cases:
		return {}
	return {"radar": octets.decode_u8(6), "accord": octets.decode_u8(7), "balayage": octets.decode_u32(8), "pas": octets.decode_u32(12),
			"heure": octets.decode_double(16), "gisement": octets.decode_u16(24), "rayons": rayons,
			"cap": octets.decode_float(28), "portee": octets.decode_float(32), "cases": cases,
			"impulsion": octets.decode_u16(38) * 1e-9, "zero": octets.decode_float(40),
			"pas_db": octets.decode_float(44), "donnees": octets.slice(TAILLE_ENTETE)}
