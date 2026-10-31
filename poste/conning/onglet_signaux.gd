# ETDEL © 2026 — onglet Signaux du conning : sifflet et signaux sonores du RIPAM
#
# J7 (0.14.0) : le sifflet du navire propre, entendu par toutes les cabines (le serveur relaie le son avec la position
# de la source ; chaque fenêtre le joue atténué selon la distance, sons.gd) :
# - bouton SIFFLET tenu : son tenu (signal « debut » à l'appui, « fin » au relâchement) ; boutons « son bref » (1 s) et
#   « son prolongé » (5 s) ;
# - signaux manuels courants du RIPAM (règles 32 à 35), un appui pour tout le motif : son bref d'environ 1 s, son
#   prolongé de 4 à 6 s (5 s retenues), intervalles d'environ 1 s (règle 34 a ; 0,5 s pour les sons brefs et rapides
#   du signal de doute, ESTIME) ;
# - signaux de brume (règle 35) : à la demande, ou automatiques (« AUTO ») : le motif est renvoyé toutes les
#   PERIODE_BRUME s par cette fenêtre (intervalle de 2 min au plus) tant que l'automatique est en service ;
# - boutons lumineux (0.15.1, sans mot d'état) : éclairés quand la fonction est en service (AUTO, son) ;
# - son de cette fenêtre : en service ou coupé (plusieurs fenêtres d'une cabine sur un même PC jouent chacune le son :
#   n'en garder qu'une), gardé dans les réglages locaux ; dernier son entendu (navire, distance).
# Le feu de manœuvre (onglet Feux), couplé au sifflet, s'allume avec chaque son dans la vue 3D (J8).
# 0.17.0 (J9b, Android ; mode tactile, panneau_dessine.gd) : place plus étroite que le dessin paysage : sifflet, puis
# signaux sur une seule colonne à la largeur de la place (deux s'ils y tiennent) ; on glisse pour défiler.
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")
const Unites := preload("res://socle/unites.gd")
const Sons := preload("res://poste/conning/sons.gd")
const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

const BREF := 1.0                       # s, son bref (règle 32 b : environ une seconde)
const PROLONGE := 5.0                   # s, son prolongé (règle 32 c : 4 à 6 s)
const INTERVALLE := 1.0                 # s entre deux sons (règle 34 a : environ une seconde)
const INTERVALLE_RAPIDE := 0.5          # s, sons brefs et rapides du signal de doute (ESTIME)
const PERIODE_BRUME := 110.0            # s : « à des intervalles ne dépassant pas 2 minutes » (règle 35), marge de 10 s
## Signaux : [libellé court (affiché), règle (source, non affichée), notation (• bref, — prolongé), motif (s), brume].
const SIGNAUX := [
	["Tribord", "34 a", "•", [BREF], false],
	["Bâbord", "34 a", "• •", [BREF, INTERVALLE, BREF], false],
	["Arrière", "34 a", "• • •", [BREF, INTERVALLE, BREF, INTERVALLE, BREF], false],
	["Doute", "34 d", "• • • • •", [BREF, INTERVALLE_RAPIDE, BREF, INTERVALLE_RAPIDE, BREF,
			INTERVALLE_RAPIDE, BREF, INTERVALLE_RAPIDE, BREF], false],
	["Coude", "34 e", "—", [PROLONGE], false],
	["Dépassement Td", "34 c i", "— — •", [PROLONGE, INTERVALLE, PROLONGE, INTERVALLE, BREF], false],
	["Dépassement Bd", "34 c i", "— — • •", [PROLONGE, INTERVALLE, PROLONGE, INTERVALLE, BREF, INTERVALLE, BREF],
			false],
	["Accord", "34 c ii", "— • — •", [PROLONGE, INTERVALLE, BREF, INTERVALLE, PROLONGE, INTERVALLE,
			BREF], false],
	["Brume route", "35 a", "—", [PROLONGE], true],
	["Brume stoppé", "35 b", "— —", [PROLONGE, 2.0, PROLONGE], true],
	["Brume NUC RAM", "35 c", "— • •", [PROLONGE, INTERVALLE, BREF, INTERVALLE, BREF], true],
	["Mouillé", "35 g", "• — •", [BREF, INTERVALLE, PROLONGE, INTERVALLE, BREF], false],
]

## Fichier des réglages locaux (son de la fenêtre).
static var fichier_reglages := "user://signaux.cfg"

var description: Protocole.DescriptionNavire = null
## Envoi (Callable(action: String, motif: PackedFloat64Array) -> int, posé par le conning) ; actif : session et exercice.
var envoyer := Callable()
var actif := false
var sons: Sons = null
## Clé du réglage du son de cette fenêtre dans fichier_reglages (une par rôle : « actif_conning »…), posée par le poste.
var cle_son := "actif"
var tenu := false
## Signal de brume automatique en service (indice dans SIGNAUX), −1 : aucun ; prochain envoi (horloge, ms).
var brume := -1
var _prochaine_brume := 0


## 0.17.0 : dessin paysage (px de référence) : sifflet et liste des signaux ; rangés en blocs sous LARGEUR_PAYSAGE.
const LARGEUR_PAYSAGE := 1180.0
const LARGEUR_MIN_TACTILE := 330.0
const BLOC_SIFFLET := Rect2(0.0, 0.0, 330.0, 640.0)
const BLOC_LISTE := Rect2(342.0, 0.0, 838.0, 640.0)
const HAUT_SIGNAL := 100.0

## 0.17.0 : liste des signaux rangée en blocs (place étroite) : son cadre dans le dessin paysage, ses colonnes.
var _liste := BLOC_LISTE
var _colonnes := 2


func calculer_reference() -> void:
	var largeur := largeur_tactile(LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE)
	_colonnes = 2 if largeur >= BLOC_LISTE.size.x else 1
	_liste = BLOC_LISTE
	if _colonnes == 1:
		_liste = Rect2(BLOC_LISTE.position, Vector2(largeur, 40.0 + SIGNAUX.size() * HAUT_SIGNAL))
	if disposer_en_blocs([BLOC_SIFFLET, _liste], LARGEUR_PAYSAGE, LARGEUR_MIN_TACTILE):
		return
	_liste = BLOC_LISTE
	_colonnes = 2
	reference = Vector2(LARGEUR_PAYSAGE, 640.0)


func _process(delta: float) -> void:
	super._process(delta)
	if brume >= 0 and Time.get_ticks_msec() >= _prochaine_brume:
		if actif:
			_envoyer_motif(SIGNAUX[brume][3] as Array)
		_prochaine_brume = Time.get_ticks_msec() + roundi(PERIODE_BRUME * 1000.0)


func appuyer_sifflet() -> void:
	if actif and envoyer.is_valid() and int(envoyer.call(Protocole.ACTION_DEBUT, PackedFloat64Array())) >= 0:
		tenu = true


func relacher_sifflet() -> void:
	if tenu and envoyer.is_valid():
		envoyer.call(Protocole.ACTION_FIN, PackedFloat64Array())
	tenu = false


func signal_manuel(indice: int) -> void:
	_envoyer_motif(SIGNAUX[indice][3] as Array)


func _envoyer_motif(motif: Array) -> void:
	if actif and envoyer.is_valid():
		envoyer.call(Protocole.ACTION_MOTIF, PackedFloat64Array(motif))


## Signal de brume automatique : en service (envoyé aussitôt, puis toutes les PERIODE_BRUME s) ou arrêté.
func basculer_brume(indice: int) -> void:
	if brume == indice:
		brume = -1
		return
	brume = indice
	_prochaine_brume = 0


func basculer_son() -> void:
	if sons == null:
		return
	sons.actif = not sons.actif
	if ReglagesLocaux.ecriture_permise():
		var fichier := ConfigFile.new()
		fichier.load(fichier_reglages)
		fichier.set_value("son", cle_son, sons.actif)
		fichier.save(fichier_reglages)


func dessiner() -> void:
	if en_blocs():
		dessiner_blocs([_sifflet, _signaux.bind(_liste, _colonnes)])      # 0.17.0 : place étroite
		return
	_sifflet()
	_signaux(BLOC_LISTE, 2)


## Sifflet, sons bref et prolongé, haut-parleur, dernier son (BLOC_SIFFLET).
func _sifflet() -> void:
	groupe(BLOC_SIFFLET, "SIFFLET")
	var etat_sifflet := "tenu" if tenu else ("" if actif else "inactif")
	bouton(Rect2(20.0, 40.0, 290.0, 200.0), "SIFFLET", appuyer_sifflet, etat_sifflet, 26, relacher_sifflet)
	bouton(Rect2(20.0, 256.0, 140.0, 64.0), "BREF\n•", _envoyer_motif.bind([BREF]), "" if actif else "inactif",
			14)
	bouton(Rect2(170.0, 256.0, 140.0, 64.0), "PROLONGÉ\n—", _envoyer_motif.bind([PROLONGE]),
			"" if actif else "inactif", 14)
	var son_actif := sons != null and sons.actif
	bouton_lumineux(Rect2(20.0, 380.0, 290.0, 56.0), "HAUT-PARLEUR", basculer_son, son_actif, palette.accent,
			false, 14)
	texte(Vector2(20.0, 470.0), "DERNIER SON", 12, palette.texte_attenue)
	if sons != null and not sons.dernier.is_empty():
		var distance := float(sons.dernier[1])
		var age := (Time.get_ticks_msec() - int(sons.dernier[2])) / 1000.0
		var ou := "ici" if is_nan(distance) or distance < 100.0 else "à %s M" % Unites.nombre(
				distance / Unites.METRES_PAR_MILLE, 2)
		texte(Vector2(20.0, 496.0), "%s, %s" % [str(sons.dernier[0]), ou], 15, palette.texte_fort)
		texte(Vector2(20.0, 518.0), "%d s" % roundi(age), 12, palette.texte_attenue)
	else:
		texte(Vector2(20.0, 496.0), "—", 15, palette.texte_attenue)
	if not actif:
		texte(Vector2(20.0, 620.0), "Hors exercice", 12, palette.texte_attenue)


## Signaux du RIPAM dans `cadre`, sur `colonnes` colonnes (2 : dessin paysage ; 1 : à la largeur du cadre).
func _signaux(cadre: Rect2, colonnes: int) -> void:
	groupe(cadre, "SIGNAUX")
	var largeur_signal := 402.0 if colonnes == 2 else cadre.size.x - 24.0
	for i in SIGNAUX.size():
		var signal_ripam: Array = SIGNAUX[i]
		var colonne := i % colonnes
		var rangee := floori(float(i) / colonnes)
		var rect := Rect2(cadre.position.x + 12.0 + colonne * 410.0, cadre.position.y + 34.0 + rangee * HAUT_SIGNAL,
				largeur_signal if not bool(signal_ripam[4]) else largeur_signal - 90.0, 90.0)
		var etat_bouton := "" if actif else "inactif"
		boite(rect, palette.case, palette.bordure, 1.0, 6.0)
		texte(rect.position + Vector2(12.0, 30.0), str(signal_ripam[0]), 16, palette.texte_fort)
		texte(rect.position + Vector2(12.0, 74.0), str(signal_ripam[2]), 26, palette.accent, true)
		if actif:
			cible(rect, signal_manuel.bind(i))
		if bool(signal_ripam[4]):
			var auto := Rect2(rect.end.x + 6.0, rect.position.y, 84.0, 90.0)
			bouton_lumineux(auto, "AUTO", basculer_brume.bind(i), brume == i, palette.accent, false, 13, actif)
