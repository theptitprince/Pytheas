# ETDEL © 2026 — sons de la cabine : sifflets des navires (relayés par le serveur) et bip d'alarme, générés par le code
#
# J7 (0.14.0) : aucun fichier son, aucune ressource sous licence : un AudioStreamGenerator reçoit des échantillons
# calculés ici. Sifflet : fondamentale du navire (navires[].sifflet.frequence, annexe III du RIPAM) et trois
# harmoniques (timbre de corne, choix de rendu), attaque et extinction de ATTAQUE s. Chaque son relayé (message son)
# est joué :
# - retardé du temps de parcours du son (distance / VITESSE_SON) entre la source (position publiée dans le message) et
#   le navire de la fenêtre (son dernier état) ;
# - atténué selon cette distance : gain (DISTANCE_REFERENCE / d)^EXPOSANT_ATTENUATION, borné à 1 ; ESTIME, choix de
#   rendu calé pour que le son soit encore net (−30 dB) à la portée d'audibilité de l'annexe III (`portee` du message)
#   et coupé au-delà de PORTEE_MUETTE fois cette portée (la loi en 1/r seule donnerait −42 dB à 2 milles, inaudible
#   sur des haut-parleurs de PC) ; question posée à ETDEL ;
# - motif : durées alternées son, silence (s) ; sifflet tenu : de « debut » à « fin », SIFFLET_TENU_MAX s au plus.
# Buzzer d'alarme (0.15.1 : toute alarme d'un onglet du conning pas encore acquittée, conning_onglets.gd) :
# FREQUENCE_BIP Hz, BIP_SON s de son puis BIP_SILENCE s de silence, tant qu'il est demandé.
# Le son de la fenêtre peut être coupé (onglet Signaux, réglages locaux) ; en mode sans affichage (essais), le pilote
# audio factice ne demande aucun échantillon et rien n'est calculé. Aucune physique : pur rendu.
extends Node

const Protocole := preload("res://reseau/protocole.gd")

const FREQUENCE_ECHANTILLONNAGE := 22050.0
const TAMPON := 0.12                   # s d'avance du générateur
const VITESSE_SON := 343.0             # m/s, air à 20 °C
const DISTANCE_REFERENCE := 30.0       # m : en deçà, plein volume (son de son propre navire)
const EXPOSANT_ATTENUATION := 0.73     # ESTIME : −30 dB à 2 milles depuis 30 m (voir l'en-tête)
const PORTEE_MUETTE := 1.5             # × portée d'audibilité : au-delà, rien
const ATTAQUE := 0.06                  # s
const HARMONIQUES: Array[float] = [1.0, 0.55, 0.32, 0.16]
const VOLUME_SIFFLET := 0.32
const FREQUENCE_BIP := 2000.0
const BIP_SON := 0.25
const BIP_SILENCE := 0.35
const VOLUME_BIP := 0.18
const ARRET_APRES_SILENCE := 1.0        # s d'horloge : générateur arrêté après ce silence

## Son de la fenêtre (onglet Signaux) ; coupé : rien n'est joué (les sons relayés sont oubliés).
var actif := true
## Buzzer d'alarme demandé (alarme d'un onglet du conning pas encore acquittée).
var bip := false
## Position (plan de calcul, m) du navire de la fenêtre ; NAN : inconnue (sons joués au plein volume).
var position_propre := Vector2(NAN, NAN)

var _lecteur: AudioStreamPlayer
var _temps := 0.0                      # s, temps du générateur (échantillons produits)
var _voix: Array[Dictionary] = []      # {navire, frequence, gain, plages: [[debut, fin]], tenu, phases}
var _phase_bip := 0.0
var _debut_bip := -1.0
var _silence := 0.0
## Dernier son entendu : [navire, distance (m), heure d'horloge en ms].
var dernier := []


func _ready() -> void:
	var generateur := AudioStreamGenerator.new()
	generateur.mix_rate = FREQUENCE_ECHANTILLONNAGE
	generateur.buffer_length = TAMPON * 2.0
	_lecteur = AudioStreamPlayer.new()
	_lecteur.stream = generateur
	add_child(_lecteur)


## Lecture arrêtée et lâchée en quittant l'arbre (sinon le générateur est signalé perdu à la fermeture de Godot).
func _exit_tree() -> void:
	arreter()


## Lecture arrêtée (avant de quitter Godot : un générateur encore lu à la fermeture est signalé perdu).
func arreter() -> void:
	if _lecteur != null and _lecteur.playing:
		_lecteur.stop()


## Gain d'un son entendu à `distance` m d'une source de portée d'audibilité `portee` m (voir l'en-tête).
static func gain(distance: float, portee: float) -> float:
	if is_nan(distance):
		return 1.0
	if portee > 0.0 and distance > PORTEE_MUETTE * portee:
		return 0.0
	return minf(1.0, pow(DISTANCE_REFERENCE / maxf(distance, DISTANCE_REFERENCE), EXPOSANT_ATTENUATION))


## Plages de son (s, depuis le début) d'un motif : durées alternées son, silence.
static func plages(motif: PackedFloat64Array) -> Array:
	var resultat := []
	var t := 0.0
	for i in motif.size():
		if i % 2 == 0:
			resultat.append([t, t + motif[i]])
		t += motif[i]
	return resultat


## Son relayé par le serveur : programmé avec son retard et son gain.
func jouer(son: Protocole.Son) -> void:
	if not actif:
		return
	var distance := NAN
	if not is_nan(position_propre.x):
		distance = position_propre.distance_to(Vector2(son.n, son.e))
	var g := gain(distance, son.portee)
	dernier = [son.navire, distance, Time.get_ticks_msec()]
	var retard := 0.0 if is_nan(distance) else distance / VITESSE_SON
	var debut := _temps + TAMPON + retard
	match son.action:
		Protocole.ACTION_MOTIF:
			var voix := _nouvelle_voix(son, g)
			for plage: Array in plages(son.motif):
				(voix["plages"] as Array).append([debut + float(plage[0]), debut + float(plage[1])])
			_voix.append(voix)
		Protocole.ACTION_DEBUT:
			var voix := _nouvelle_voix(son, g)
			voix["tenu"] = true
			(voix["plages"] as Array).append([debut, debut + Protocole.SIFFLET_TENU_MAX])
			_voix.append(voix)
		Protocole.ACTION_FIN:
			for voix in _voix:
				if voix["navire"] == son.navire and bool(voix["tenu"]):
					var plage: Array = (voix["plages"] as Array)[-1]
					plage[1] = minf(float(plage[1]), maxf(debut, float(plage[0])))
					voix["tenu"] = false


func _nouvelle_voix(son: Protocole.Son, g: float) -> Dictionary:
	return {"navire": son.navire, "frequence": son.frequence, "gain": g, "plages": [], "tenu": false,
			"phase": 0.0}


## Voix en cours ou à venir (essais).
func voix() -> Array[Dictionary]:
	return _voix


func _process(delta: float) -> void:
	if _lecteur == null:
		return
	# Le générateur ne tourne que s'il y a quelque chose à jouer (rien en temps normal, ni dans les essais) ; le temps
	# du générateur reprend où il s'était arrêté, les sons programmés gardent leur place.
	var a_jouer := (actif and not _voix.is_empty()) or bip
	if a_jouer:
		_silence = 0.0
		if not _lecteur.playing:
			_lecteur.play()
	elif _lecteur.playing:
		_silence += delta
		if _silence > ARRET_APRES_SILENCE:
			_lecteur.stop()
			return
	if not _lecteur.playing:
		_oublier_finies()
		return
	# Lecture demandée à chaque image, jamais gardée : un générateur retenu ici serait signalé perdu à la fermeture.
	var lecture := _lecteur.get_stream_playback() as AudioStreamGeneratorPlayback
	if lecture == null:
		return
	var nombre := lecture.get_frames_available()
	if nombre <= 0:
		return
	var tampon := PackedVector2Array()
	tampon.resize(nombre)
	var pas := 1.0 / FREQUENCE_ECHANTILLONNAGE
	var silencieux := (_voix.is_empty() or not actif) and not bip
	if not silencieux:
		for i in nombre:
			var t := _temps + i * pas
			var echantillon := 0.0
			for voix in _voix:
				echantillon += _echantillon_voix(voix, t, pas)
			if bip:
				echantillon += _echantillon_bip(t, pas)
			echantillon = tanh(echantillon)
			tampon[i] = Vector2(echantillon, echantillon)
	_temps += nombre * pas
	lecture.push_buffer(tampon)
	_oublier_finies()
	if not bip:
		_debut_bip = -1.0


func _echantillon_voix(voix: Dictionary, t: float, pas: float) -> float:
	var enveloppe := 0.0
	for plage: Array in voix["plages"]:
		var debut := float(plage[0])
		var fin := float(plage[1])
		if t >= debut - ATTAQUE and t <= fin + ATTAQUE:
			enveloppe = maxf(enveloppe, clampf((t - debut) / ATTAQUE, 0.0, 1.0) * clampf((fin - t) / ATTAQUE, 0.0, 1.0))
	var phase := float(voix["phase"]) + TAU * float(voix["frequence"]) * pas
	voix["phase"] = fmod(phase, TAU * 1000.0)
	if enveloppe <= 0.0:
		return 0.0
	var somme := 0.0
	for k in HARMONIQUES.size():
		somme += HARMONIQUES[k] * sin(phase * (k + 1))
	return VOLUME_SIFFLET * float(voix["gain"]) * enveloppe * somme / 2.03


func _echantillon_bip(t: float, pas: float) -> float:
	if _debut_bip < 0.0:
		_debut_bip = t
	var dans := fmod(t - _debut_bip, BIP_SON + BIP_SILENCE)
	_phase_bip = fmod(_phase_bip + TAU * FREQUENCE_BIP * pas, TAU)
	return VOLUME_BIP * sin(_phase_bip) if dans < BIP_SON else 0.0


## Voix dont toutes les plages sont passées : oubliées.
func _oublier_finies() -> void:
	for i in range(_voix.size() - 1, -1, -1):
		var finie := true
		for plage: Array in _voix[i]["plages"]:
			if float(plage[1]) + ATTAQUE >= _temps:
				finie = false
		if finie:
			_voix.remove_at(i)
