# ETDEL © 2026 — table des touches du poste : actions, touches par défaut, réglage, mémoire dans user://touches.cfg
#
# Chaque action du clavier (barre, transmetteurs, propulseur, simulation, panneaux, carte, fenêtres) a au plus
# TOUCHES_PAR_ACTION touches, réglables dans la fenêtre des touches (entrees/fenetre_touches.gd). Le poste demande
# à la table l'action d'une touche pressée (action) et lui demande le texte des touches en vigueur pour l'aide F1
# et les rappels des panneaux (texte_action, texte_groupe).
#
# Une touche est désignée :
#   - par sa POSITION sur le clavier (physical_keycode de Godot, nommé d'après la place qu'elle occupe sur un
#     clavier QWERTY), quelle que soit la disposition : lettres, chiffres de la rangée du haut, touches sans
#     caractère (flèches, Espace, Tab, F1 à F12, pavé numérique) et toute touche réglée par l'utilisateur ;
#     elle s'affiche avec le caractère que la disposition en service y place (M de l'AZERTY sur la place du « ; »
#     du QWERTY) ;
#   - ou par le CARACTÈRE qu'elle porte (keycode ou étiquette), où qu'il soit : seulement les signes + et − du
#     zoom par défaut. « + » désigne aussi la touche « = » (sans Maj) qui le porte avec Maj en QWERTY et en AZERTY ;
#     « − » est sur la touche 6 de l'AZERTY, dont Windows ne donne le signe que dans l'étiquette de l'appui.
# Modificateurs : Maj, Ctrl et Alt font partie de la touche (Maj + ← : barre de 5°).
#
# Touches par défaut : celles de Phileas 0.4.0 pour ce qui existait, plus les commandes du bi-hélice. Les chiffres
# sont à leur position (rangée du haut, la même en AZERTY et en QWERTY : 1 à 5 sans Maj sur l'AZERTY) ; une lettre
# est placée, au chargement et à chaque changement de disposition du système, sur la position qui la porte dans la
# disposition en service (DisplayServer.keyboard_get_label_from_physical), à défaut (poste sans affichage,
# disposition inconnue) sur sa position QWERTY. Les nouvelles touches sont prises parmi celles qui ont la même place
# en AZERTY et en QWERTY (R F U J G H B) ou sans caractère (Tab, F2), libres en 0.4.0 :
#   R, F : transmetteur bâbord, un cran en avant, en arrière (main gauche pour bâbord, rangée du haut pour l'avant) ;
#   U, J : transmetteur tribord, de même (main droite pour tribord) ; ↑ ↓ gardent les deux lignes ensemble ;
#   G, H : propulseur d'étrave, 10 % vers bâbord (à gauche), vers tribord (à droite) ; B, juste dessous : zéro ;
#   Tab : pupitre vu du haut (incrustation) ; F2 : cette fenêtre de réglage (F1 reste l'aide).
# Passerelle 3D (J12a) : touches sans caractère, libres jusque-là : F3 passerelle ou carte, F4 mini-carte, F5 F6 F7
# postes de vue (aileron bâbord, timonerie, aileron tribord, de gauche à droite), Suppr et Pg suiv regard à gauche et
# à droite, Pg préc et Inser en haut et en bas, Fin regard droit devant, Maj + Fin champ par défaut (bloc de six touches
# au-dessus des flèches) ; F8 arrière de la passerelle, Ctrl + → et Ctrl + ← poste suivant et précédent (Ctrl avec les
# flèches : libre, la barre prend les flèches seules et avec Maj).
# Échelle du texte (0.6.0, socle/echelle_texte.gd) : Ctrl avec + et − (caractères, comme le zoom de la carte, qui les
# prend sans Ctrl) ou avec + et − du pavé ; Ctrl + 0 (rangée du haut ou pavé) rend celle de l'écran. Aucune autre
# action n'a Ctrl : pas de conflit, en AZERTY comme en QWERTY.
# Pas variable et barres séparées (0.6.0) : actions SANS TOUCHE PAR DÉFAUT (contrat de la 0.6.0), à régler dans la
# fenêtre : chaque safran seul (1° vers bâbord, vers tribord), mise en drapeau de chaque ligne (une touche pressée
# par mégarde débrayerait une ligne d'arbres : aucune touche par défaut, le bouton du panneau et la case du pupitre
# restent), chaque propulseur seul (10 % vers bâbord, vers tribord, zéro ; numérotés dans l'ordre du navire). G H B
# agissent sur tous les propulseurs d'étrave à la fois.
#
# Recherche de l'action d'un appui : position exacte (modificateurs compris), puis caractère (Maj ignorée, Ctrl et Alt
# comme ceux de la touche), puis position sans Maj (Maj + 1 de l'AZERTY donne l'accélération ×1). Échap n'est pas dans
# la table : le poste la garde pour fermer l'aide et les fenêtres, la fenêtre de réglage pour annuler.
#
# Fichier (ConfigFile de user://, section [touches]) : seulement les actions réglées autrement que par défaut, une
# liste de TOUCHES_PAR_ACTION places ({} : place vide), chaque touche {"genre", "touche" (nom Godot de la position
# ou du caractère), "maj", "ctrl", "alt"}. Une entrée illisible ou une action inconnue est ignorée et signalée
# (erreurs) : l'action garde ses touches par défaut.
#
# Une touche réglée par l'utilisateur prime sur les touches par défaut des autres actions : une touche par défaut
# qui tomberait sur elle (lettre replacée par un changement de disposition du clavier, fichier écrit sous une autre
# disposition ou par une version qui n'avait pas encore cette action) est laissée vide, ou, pour une lettre, prise
# sur une autre position libre qui la porte ; chaque cas est signalé en clair (cedees, console et fenêtre de
# réglage). Deux actions n'ont ainsi jamais la même touche.
class_name TableTouches
extends RefCounted

## Touches modifiées : réglage, retour aux défauts, changement de disposition du clavier.
signal changee

const FICHIER_DEFAUT := "user://touches.cfg"
const TOUCHES_PAR_ACTION := 2
const VERSION_FICHIER := 1
const SANS_TOUCHE := "—"         # place d'une action sans touche dans texte_groupe(…, garder_vides)

## Genres de touche.
const POSITION := "position"     # place sur le clavier (physical_keycode)
const CARACTERE := "caractere"   # caractère porté (keycode ou étiquette)

## Façons de donner une touche par défaut, avant sa résolution dans la disposition en service.
const FIXE := 0                  # touche sans caractère (flèches, Espace, Tab, F1, pavé) : position
const CHIFFRE := 1               # chiffre de la rangée du haut : position, la même en AZERTY et en QWERTY
const LETTRE := 2                # lettre : position qui la porte dans la disposition en service
const SIGNE := 3                 # signe du zoom : caractère

## Groupes de la fenêtre de réglage, dans l'ordre.
const GROUPES: Array[String] = ["Barre", "Machine", "Propulseurs", "Simulation", "Panneaux et carte", "Passerelle 3D",
		"Fenêtres"]

## Actions : identifiant, intitulé (fenêtre de réglage), groupe, répétition admise (touche tenue), touches par
## défaut [façon, code, Maj, Ctrl] (Maj et Ctrl facultatifs ; aucune touche : action à régler dans la fenêtre).
const ACTIONS: Array[Dictionary] = [
	{"id": "barre_babord_1", "titre": "Barre : 1° vers bâbord", "groupe": "Barre", "repetee": true,
		"defaut": [[FIXE, KEY_LEFT]]},
	{"id": "barre_tribord_1", "titre": "Barre : 1° vers tribord", "groupe": "Barre", "repetee": true,
		"defaut": [[FIXE, KEY_RIGHT]]},
	{"id": "barre_babord_5", "titre": "Barre : 5° vers bâbord", "groupe": "Barre", "repetee": true,
		"defaut": [[FIXE, KEY_LEFT, true]]},
	{"id": "barre_tribord_5", "titre": "Barre : 5° vers tribord", "groupe": "Barre", "repetee": true,
		"defaut": [[FIXE, KEY_RIGHT, true]]},
	{"id": "barre_zero", "titre": "Barre à zéro", "groupe": "Barre", "repetee": true,
		"defaut": [[CHIFFRE, KEY_0], [FIXE, KEY_KP_0]]},
	{"id": "safran_babord_babord", "titre": "Safran bâbord seul : 1° vers bâbord", "groupe": "Barre", "repetee": true,
		"defaut": []},
	{"id": "safran_babord_tribord", "titre": "Safran bâbord seul : 1° vers tribord", "groupe": "Barre",
		"repetee": true, "defaut": []},
	{"id": "safran_tribord_babord", "titre": "Safran tribord seul : 1° vers bâbord", "groupe": "Barre",
		"repetee": true, "defaut": []},
	{"id": "safran_tribord_tribord", "titre": "Safran tribord seul : 1° vers tribord", "groupe": "Barre",
		"repetee": true, "defaut": []},
	{"id": "transmetteurs_plus", "titre": "Transmetteur, toutes les lignes : un cran en avant", "groupe": "Machine",
		"repetee": false, "defaut": [[FIXE, KEY_UP]]},
	{"id": "transmetteurs_moins", "titre": "Transmetteur, toutes les lignes : un cran en arrière",
		"groupe": "Machine", "repetee": false, "defaut": [[FIXE, KEY_DOWN]]},
	{"id": "transmetteur_babord_plus", "titre": "Transmetteur bâbord : un cran en avant", "groupe": "Machine",
		"repetee": false, "defaut": [[LETTRE, KEY_R]]},
	{"id": "transmetteur_babord_moins", "titre": "Transmetteur bâbord : un cran en arrière", "groupe": "Machine",
		"repetee": false, "defaut": [[LETTRE, KEY_F]]},
	{"id": "transmetteur_tribord_plus", "titre": "Transmetteur tribord : un cran en avant", "groupe": "Machine",
		"repetee": false, "defaut": [[LETTRE, KEY_U]]},
	{"id": "transmetteur_tribord_moins", "titre": "Transmetteur tribord : un cran en arrière", "groupe": "Machine",
		"repetee": false, "defaut": [[LETTRE, KEY_J]]},
	{"id": "drapeau_babord", "titre": "Ligne bâbord : mise en drapeau, ou embrayage", "groupe": "Machine",
		"repetee": false, "defaut": []},
	{"id": "drapeau_tribord", "titre": "Ligne tribord : mise en drapeau, ou embrayage", "groupe": "Machine",
		"repetee": false, "defaut": []},
	{"id": "propulseur_babord", "titre": "Propulseurs d'étrave, tous : 10 % vers bâbord", "groupe": "Propulseurs",
		"repetee": true, "defaut": [[LETTRE, KEY_G]]},
	{"id": "propulseur_tribord", "titre": "Propulseurs d'étrave, tous : 10 % vers tribord", "groupe": "Propulseurs",
		"repetee": true, "defaut": [[LETTRE, KEY_H]]},
	{"id": "propulseur_zero", "titre": "Propulseurs d'étrave, tous : zéro", "groupe": "Propulseurs", "repetee": false,
		"defaut": [[LETTRE, KEY_B]]},
	{"id": "propulseur_1_babord", "titre": "Propulseur 1 seul : 10 % vers bâbord", "groupe": "Propulseurs",
		"repetee": true, "defaut": []},
	{"id": "propulseur_1_tribord", "titre": "Propulseur 1 seul : 10 % vers tribord", "groupe": "Propulseurs",
		"repetee": true, "defaut": []},
	{"id": "propulseur_1_zero", "titre": "Propulseur 1 seul : zéro", "groupe": "Propulseurs", "repetee": false,
		"defaut": []},
	{"id": "propulseur_2_babord", "titre": "Propulseur 2 seul : 10 % vers bâbord", "groupe": "Propulseurs",
		"repetee": true, "defaut": []},
	{"id": "propulseur_2_tribord", "titre": "Propulseur 2 seul : 10 % vers tribord", "groupe": "Propulseurs",
		"repetee": true, "defaut": []},
	{"id": "propulseur_2_zero", "titre": "Propulseur 2 seul : zéro", "groupe": "Propulseurs", "repetee": false,
		"defaut": []},
	{"id": "propulseur_3_babord", "titre": "Propulseur 3 seul : 10 % vers bâbord", "groupe": "Propulseurs",
		"repetee": true, "defaut": []},
	{"id": "propulseur_3_tribord", "titre": "Propulseur 3 seul : 10 % vers tribord", "groupe": "Propulseurs",
		"repetee": true, "defaut": []},
	{"id": "propulseur_3_zero", "titre": "Propulseur 3 seul : zéro", "groupe": "Propulseurs", "repetee": false,
		"defaut": []},
	{"id": "pause", "titre": "Pause, reprise de la simulation", "groupe": "Simulation", "repetee": false,
		"defaut": [[LETTRE, KEY_P], [FIXE, KEY_SPACE]]},
	{"id": "acceleration_1", "titre": "Accélération ×1", "groupe": "Simulation", "repetee": false,
		"defaut": [[CHIFFRE, KEY_1], [FIXE, KEY_KP_1]]},
	{"id": "acceleration_2", "titre": "Accélération ×2", "groupe": "Simulation", "repetee": false,
		"defaut": [[CHIFFRE, KEY_2], [FIXE, KEY_KP_2]]},
	{"id": "acceleration_5", "titre": "Accélération ×5", "groupe": "Simulation", "repetee": false,
		"defaut": [[CHIFFRE, KEY_3], [FIXE, KEY_KP_3]]},
	{"id": "acceleration_10", "titre": "Accélération ×10", "groupe": "Simulation", "repetee": false,
		"defaut": [[CHIFFRE, KEY_4], [FIXE, KEY_KP_4]]},
	{"id": "acceleration_20", "titre": "Accélération ×20", "groupe": "Simulation", "repetee": false,
		"defaut": [[CHIFFRE, KEY_5], [FIXE, KEY_KP_5]]},
	{"id": "panneau_manoeuvre", "titre": "Panneau de manœuvre : ouvrir, fermer", "groupe": "Panneaux et carte",
		"repetee": false, "defaut": [[LETTRE, KEY_M]]},
	{"id": "silhouettes", "titre": "Silhouettes prédites : afficher, masquer", "groupe": "Panneaux et carte",
		"repetee": false, "defaut": [[LETTRE, KEY_V]]},
	{"id": "panneau_environnement", "titre": "Panneau d'environnement : ouvrir, fermer", "groupe": "Panneaux et carte",
		"repetee": false, "defaut": [[LETTRE, KEY_E]]},
	{"id": "pupitre", "titre": "Pupitre vu du haut : afficher, masquer", "groupe": "Panneaux et carte",
		"repetee": false, "defaut": [[FIXE, KEY_TAB]]},
	{"id": "suivre", "titre": "Suivre le navire, ou vue libre", "groupe": "Panneaux et carte", "repetee": false,
		"defaut": [[LETTRE, KEY_C]]},
	{"id": "voir_zone", "titre": "Vue de toute la zone", "groupe": "Panneaux et carte", "repetee": true,
		"defaut": [[FIXE, KEY_HOME]]},
	{"id": "zoom_plus", "titre": "Zoom avant, autour du centre de la carte", "groupe": "Panneaux et carte",
		"repetee": true, "defaut": [[SIGNE, KEY_PLUS], [FIXE, KEY_KP_ADD]]},
	{"id": "zoom_moins", "titre": "Zoom arrière, autour du centre de la carte", "groupe": "Panneaux et carte",
		"repetee": true, "defaut": [[SIGNE, KEY_MINUS], [FIXE, KEY_KP_SUBTRACT]]},
	# J12a : passerelle 3D (touches sans caractère, libres jusque-là : F3 à F7, bloc Inser Suppr Fin Pg préc Pg suiv).
	{"id": "passerelle", "titre": "Passerelle 3D ou carte", "groupe": "Passerelle 3D", "repetee": false,
		"defaut": [[FIXE, KEY_F3]]},
	{"id": "mini_carte", "titre": "Mini-carte en incrustation : ouvrir, fermer", "groupe": "Passerelle 3D",
		"repetee": false, "defaut": [[FIXE, KEY_F4]]},
	{"id": "poste_babord", "titre": "Poste de vue : aileron bâbord", "groupe": "Passerelle 3D", "repetee": false,
		"defaut": [[FIXE, KEY_F5]]},
	{"id": "poste_timonerie", "titre": "Poste de vue : timonerie", "groupe": "Passerelle 3D", "repetee": false,
		"defaut": [[FIXE, KEY_F6]]},
	{"id": "poste_tribord", "titre": "Poste de vue : aileron tribord", "groupe": "Passerelle 3D", "repetee": false,
		"defaut": [[FIXE, KEY_F7]]},
	{"id": "regard_gauche", "titre": "Regard vers la gauche", "groupe": "Passerelle 3D", "repetee": true,
		"defaut": [[FIXE, KEY_DELETE]]},
	{"id": "regard_droite", "titre": "Regard vers la droite", "groupe": "Passerelle 3D", "repetee": true,
		"defaut": [[FIXE, KEY_PAGEDOWN]]},
	{"id": "regard_haut", "titre": "Regard vers le haut", "groupe": "Passerelle 3D", "repetee": true,
		"defaut": [[FIXE, KEY_PAGEUP]]},
	{"id": "regard_bas", "titre": "Regard vers le bas", "groupe": "Passerelle 3D", "repetee": true,
		"defaut": [[FIXE, KEY_INSERT]]},
	{"id": "poste_arriere", "titre": "Poste de vue : arrière de la passerelle", "groupe": "Passerelle 3D",
		"repetee": false, "defaut": [[FIXE, KEY_F8]]},
	{"id": "poste_suivant", "titre": "Poste de vue suivant", "groupe": "Passerelle 3D", "repetee": false,
		"defaut": [[FIXE, KEY_RIGHT, false, true]]},
	{"id": "poste_precedent", "titre": "Poste de vue précédent", "groupe": "Passerelle 3D", "repetee": false,
		"defaut": [[FIXE, KEY_LEFT, false, true]]},
	{"id": "regard_defaut", "titre": "Regard droit devant", "groupe": "Passerelle 3D",
		"repetee": false, "defaut": [[FIXE, KEY_END]]},
	{"id": "champ_defaut", "titre": "Champ de vision par défaut (fin des jumelles)", "groupe": "Passerelle 3D",
		"repetee": false, "defaut": [[FIXE, KEY_END, true]]},
	{"id": "plein_ecran", "titre": "Plein écran", "groupe": "Fenêtres", "repetee": false, "defaut": [[FIXE, KEY_F11]]},
	{"id": "touches", "titre": "Réglage des touches (cette fenêtre)", "groupe": "Fenêtres", "repetee": false,
		"defaut": [[FIXE, KEY_F2]]},
	{"id": "aide", "titre": "Aide : afficher, masquer", "groupe": "Fenêtres", "repetee": false,
		"defaut": [[FIXE, KEY_F1]]},
	{"id": "texte_plus", "titre": "Échelle du texte : plus grande", "groupe": "Fenêtres", "repetee": false,
		"defaut": [[SIGNE, KEY_PLUS, false, true], [FIXE, KEY_KP_ADD, false, true]]},
	{"id": "texte_moins", "titre": "Échelle du texte : plus petite", "groupe": "Fenêtres", "repetee": false,
		"defaut": [[SIGNE, KEY_MINUS, false, true], [FIXE, KEY_KP_SUBTRACT, false, true]]},
	{"id": "texte_ecran", "titre": "Échelle du texte : celle de l'écran", "groupe": "Fenêtres", "repetee": false,
		"defaut": [[CHIFFRE, KEY_0, false, true], [FIXE, KEY_KP_0, false, true]]},
]

## Positions du bloc alphanumérique où chercher la lettre d'une touche par défaut (hors rangée des chiffres, gardée
## aux chiffres), dans l'ordre des rangées d'un clavier QWERTY.
const POSITIONS_DE_LETTRES: Array[Key] = [
	KEY_Q, KEY_W, KEY_E, KEY_R, KEY_T, KEY_Y, KEY_U, KEY_I, KEY_O, KEY_P, KEY_BRACKETLEFT, KEY_BRACKETRIGHT,
	KEY_A, KEY_S, KEY_D, KEY_F, KEY_G, KEY_H, KEY_J, KEY_K, KEY_L, KEY_SEMICOLON, KEY_APOSTROPHE, KEY_BACKSLASH,
	KEY_Z, KEY_X, KEY_C, KEY_V, KEY_B, KEY_N, KEY_M, KEY_COMMA, KEY_PERIOD, KEY_SLASH,
	KEY_QUOTELEFT, KEY_MINUS, KEY_EQUAL, KEY_SECTION,
]

## Touches sans caractère, nommées en français.
const NOMS: Dictionary = {
	KEY_LEFT: "←", KEY_RIGHT: "→", KEY_UP: "↑", KEY_DOWN: "↓", KEY_SPACE: "Espace", KEY_HOME: "Origine",
	KEY_END: "Fin", KEY_PAGEUP: "Page préc.", KEY_PAGEDOWN: "Page suiv.", KEY_INSERT: "Inser", KEY_DELETE: "Suppr",
	KEY_BACKSPACE: "Retour arrière", KEY_ENTER: "Entrée", KEY_KP_ENTER: "Pavé Entrée", KEY_TAB: "Tab",
	KEY_ESCAPE: "Échap", KEY_KP_ADD: "Pavé +", KEY_KP_SUBTRACT: "Pavé −", KEY_KP_MULTIPLY: "Pavé ×",
	KEY_KP_DIVIDE: "Pavé ÷", KEY_KP_PERIOD: "Pavé ,", KEY_PAUSE: "Pause", KEY_PRINT: "Impr. écran",
	KEY_SCROLLLOCK: "Arrêt défil.", KEY_CAPSLOCK: "Verr. maj.", KEY_NUMLOCK: "Verr. num.", KEY_MENU: "Menu",
	KEY_MINUS: "−",
}

## Touches qui ne font qu'un modificateur : jamais une touche à elles seules.
const MODIFICATEURS: Array[Key] = [KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META, KEY_CAPSLOCK, KEY_NUMLOCK]


## Touche du clavier : position ou caractère, avec ses modificateurs.
class Touche:
	var genre := POSITION
	var code: Key = KEY_NONE
	var maj := false
	var ctrl := false
	var alt := false

	func _init(genre_touche := POSITION, code_touche: Key = KEY_NONE, avec_maj := false, avec_ctrl := false,
			avec_alt := false) -> void:
		genre = genre_touche
		code = code_touche
		maj = avec_maj
		ctrl = avec_ctrl
		alt = avec_alt

	## Touche d'un appui : sa position (son keycode si la position manque, appui fabriqué), ses modificateurs.
	static func depuis_appui(appui: InputEventKey) -> Touche:
		var position := appui.physical_keycode if appui.physical_keycode != KEY_NONE else appui.keycode
		return Touche.new(POSITION, position, appui.shift_pressed, appui.ctrl_pressed, appui.alt_pressed)

	func egale(autre: Touche) -> bool:
		return autre != null and genre == autre.genre and code == autre.code and maj == autre.maj \
				and ctrl == autre.ctrl and alt == autre.alt

	func copie() -> Touche:
		return Touche.new(genre, code, maj, ctrl, alt)

	## Forme du fichier : {"genre", "touche" (nom Godot), "maj", "ctrl", "alt"}.
	func vers_fichier() -> Dictionary:
		return {"genre": genre, "touche": OS.get_keycode_string(code), "maj": maj, "ctrl": ctrl, "alt": alt}

	## Touche relue du fichier ; null si l'entrée est mal formée.
	static func depuis_fichier(entree: Variant) -> Touche:
		if typeof(entree) != TYPE_DICTIONARY:
			return null
		var d: Dictionary = entree
		if not d.get("genre") in [POSITION, CARACTERE] or typeof(d.get("touche")) != TYPE_STRING:
			return null
		for cle: String in ["maj", "ctrl", "alt"]:
			if typeof(d.get(cle, false)) != TYPE_BOOL:
				return null
		var code_lu := OS.find_keycode_from_string(str(d["touche"]))
		if code_lu == KEY_NONE or code_lu in MODIFICATEURS or code_lu == KEY_ESCAPE:
			return null
		return Touche.new(str(d["genre"]), code_lu, bool(d.get("maj", false)), bool(d.get("ctrl", false)),
				bool(d.get("alt", false)))


## Fichier des tables créées ensuite (les essais en prennent un autre avant de monter le poste).
static var fichier_reglages := FICHIER_DEFAUT

## Fichier de cette table.
var fichier := fichier_reglages
## Disposition du clavier imposée par les essais : position → étiquette (une position absente porte son propre
## nom, comme en QWERTY) ; vide : celle du système, QWERTY sur un poste sans affichage.
var disposition := {}
## Défauts du dernier chargement du fichier (entrées ignorées), en clair.
var erreurs := PackedStringArray()
## Touches par défaut laissées aux réglages de l'utilisateur à la dernière résolution (voir l'en-tête), en clair.
var cedees := PackedStringArray()

var _touches := {}                     # id → Array (TOUCHES_PAR_ACTION places : Touche ou null)
var _defauts := {}                     # id → Array, résolues dans la disposition en service
var _modifiees := {}                   # id → true : réglée par l'utilisateur, gardée dans le fichier
var _repetees := {}                    # id → bool
var _disposition_systeme := -2         # disposition du système lors de la dernière résolution
var _erreur_signalee := false


func _init() -> void:
	for action in ACTIONS:
		_repetees[action["id"]] = action["repetee"]
	charger()


# --- Interface --------------------------------------------------------------------------------------

## Relit le fichier ; les actions absentes ou illisibles prennent leurs touches par défaut.
func charger() -> void:
	erreurs.clear()
	_modifiees.clear()
	var lu := ConfigFile.new()
	if FileAccess.file_exists(fichier):
		var etat := lu.load(fichier)
		if etat != OK:
			erreurs.append("%s illisible (erreur %d) : touches par défaut" % [fichier, etat])
		elif lu.has_section("touches"):
			for id in lu.get_section_keys("touches"):
				if not _repetees.has(id):
					erreurs.append("action inconnue ignorée : %s" % id)
					continue
				var touches := _lire_places(lu.get_value("touches", id))
				if touches.is_empty():
					erreurs.append("touches de « %s » illisibles : touches par défaut" % id)
					continue
				_touches[id] = touches
				_modifiees[id] = true
	_appliquer_defauts()
	for erreur in erreurs:
		print("PHILEAS touches : " + erreur)
	_signaler_cedees()


## Si la disposition du clavier du système a changé (Windows : Alt + Maj, Windows + Espace), replace les lettres
## par défaut sur les positions qui les portent ; rend vrai si la table a changé.
func verifier_disposition() -> bool:
	if not disposition.is_empty() or not _systeme() \
			or DisplayServer.keyboard_get_current_layout() == _disposition_systeme:
		return false
	_appliquer_defauts()
	_signaler_cedees()
	changee.emit()
	return true


## Disposition imposée (essais) : position → étiquette ; les touches par défaut y sont replacées.
func imposer_disposition(table: Dictionary) -> void:
	disposition = table
	_appliquer_defauts()
	changee.emit()


## Action d'un appui ("" : aucune) ; voir l'en-tête pour l'ordre de recherche. Échap n'en a jamais.
func action(appui: InputEventKey) -> String:
	var trouvee := _place_de_l_appui(appui, true)
	return trouvee[0] if not trouvee.is_empty() else ""


## Action et place ([id, place]) que l'appui déclenche déjà, hors `sauf_id` ; [] si aucune (fenêtre de réglage :
## conflit). Même recherche qu'action() par la position exacte puis par le caractère que l'appui porte (keycode ou
## étiquette : le « − » de la touche 6 de l'AZERTY sous Windows), sans la recherche sans Maj : Maj + une touche
## prise sans Maj reste libre. Un appui qui déclenche déjà `sauf_id` n'est pas un conflit.
func prise_par(appui: InputEventKey, sauf_id := "") -> Array:
	var trouvee := _place_de_l_appui(appui, false)
	return [] if trouvee.is_empty() or trouvee[0] == sauf_id else trouvee


## Vrai si l'action admet la répétition d'une touche tenue (écho).
func repetee(id: String) -> bool:
	return bool(_repetees.get(id, false))


## Touches de l'action (TOUCHES_PAR_ACTION places, null pour une place vide), copies.
func touches(id: String) -> Array:
	return _copie_places(_touches.get(id, []))


## Touches par défaut de l'action dans la disposition en service, copies.
func touches_par_defaut(id: String) -> Array:
	return _copie_places(_defauts.get(id, []))


## Vrai si l'action a été réglée autrement que par défaut.
func modifiee(id: String) -> bool:
	return _modifiees.has(id)


## Action et place qui ont déjà `touche` ([id, place]), hors `sauf_id` ; [] si elle est libre.
func utilisee_par(touche: Touche, sauf_id := "") -> Array:
	for action_table in ACTIONS:
		var id: String = action_table["id"]
		if id == sauf_id:
			continue
		var places: Array = _touches[id]
		for place in places.size():
			if places[place] != null and meme_touche(places[place], touche):
				return [id, place]
	return []


## Donne `touche` à l'action, à la place `place` (null : la vide) ; la retire d'une autre place de la même action ;
## enregistre et signale le changement. Le conflit avec une autre action est réglé avant par l'appelant
## (fenêtre de réglage : retirer(...) de l'autre action).
func affecter(id: String, place: int, touche: Touche) -> void:
	if not _touches.has(id) or place < 0 or place >= TOUCHES_PAR_ACTION:
		return
	var places: Array = _touches[id]
	if touche != null:
		for autre in places.size():
			if autre != place and places[autre] != null and meme_touche(places[autre], touche):
				places[autre] = null
	places[place] = touche.copie() if touche != null else null
	_marquer(id)
	_appliquer_defauts()   # une touche par défaut cédée à un réglage revient quand ce réglage la libère
	enregistrer()
	changee.emit()


## Vide la place `place` de l'action (conflit réglé en faveur d'une autre action).
func retirer(id: String, place: int) -> void:
	affecter(id, place, null)


## Toutes les actions reprennent leurs touches par défaut ; le fichier est vidé.
func retour_aux_defauts() -> void:
	_modifiees.clear()
	_appliquer_defauts()
	enregistrer()
	changee.emit()


## Écrit les actions réglées autrement que par défaut dans le fichier.
func enregistrer() -> void:
	var sortie := ConfigFile.new()
	sortie.set_value("fichier", "version", VERSION_FICHIER)
	for action_table in ACTIONS:
		var id: String = action_table["id"]
		if not _modifiees.has(id):
			continue
		var places := []
		for t: Variant in _touches[id]:
			places.append((t as Touche).vers_fichier() if t != null else {})
		sortie.set_value("touches", id, places)
	var etat := sortie.save(fichier)
	if etat != OK and not _erreur_signalee:
		_erreur_signalee = true
		print("PHILEAS touches non enregistrées dans %s (erreur %d)" % [fichier, etat])


## Vrai si deux touches se confondent au clavier : même position et mêmes modificateurs, même caractère avec les mêmes
## Ctrl et Alt (Maj ignorée), ou une position qui porte ce caractère dans la disposition en service, avec les mêmes Ctrl
## et Alt.
func meme_touche(a: Touche, b: Touche) -> bool:
	if a == null or b == null:
		return false
	if a.genre == POSITION and b.genre == POSITION:
		return a.egale(b)
	if a.ctrl != b.ctrl or a.alt != b.alt:
		return false
	if a.genre == CARACTERE and b.genre == CARACTERE:
		return _porte(a.code, b.code) or _porte(b.code, a.code)
	var position := a if a.genre == POSITION else b
	var caractere := b if a.genre == POSITION else a
	return alphanumerique(position.code) and _porte(etiquette(position.code), caractere.code)


## Caractère (Key) que la disposition en service place à la position `position` (son nom QWERTY à défaut).
func etiquette(position: Key) -> Key:
	if not disposition.is_empty():
		var imposee: int = disposition.get(position, position)
		return imposee as Key
	if _systeme():
		var lue := DisplayServer.keyboard_get_label_from_physical(position)
		return lue if lue != KEY_NONE else position
	return position


## Nom de la disposition du clavier en service (« Français (AZERTY) »), "" si inconnu.
func nom_disposition() -> String:
	if not disposition.is_empty():
		return str(disposition.get("nom", "disposition d'essai"))
	if not _systeme():
		return ""
	var courante := DisplayServer.keyboard_get_current_layout()
	return DisplayServer.keyboard_get_layout_name(courante) if courante >= 0 else ""


# --- Textes ------------------------------------------------------------------------------------------

## Texte d'une touche : « M », « Maj + ← », « Pavé 0 », « Espace » ; une position du bloc alphanumérique s'écrit
## avec le caractère de la disposition en service, les autres touches par leur nom (« Pavé − », que Windows
## étiquette « - »).
func texte_touche(touche: Touche) -> String:
	if touche == null:
		return ""
	var prefixe := ("Ctrl + " if touche.ctrl else "") + ("Alt + " if touche.alt else "") + ("Maj + " if touche.maj else "")
	var code := touche.code
	if touche.genre == POSITION and alphanumerique(code):
		code = etiquette(code)
	return prefixe + nom_caractere(code)


## Vrai pour une position du bloc alphanumérique (lettres, signes, rangée des chiffres) : son caractère dépend de
## la disposition du clavier.
static func alphanumerique(position: Key) -> bool:
	return position in POSITIONS_DE_LETTRES or (position >= KEY_0 and position <= KEY_9)


## Nom affiché d'un caractère ou d'une touche sans caractère.
static func nom_caractere(code: Key) -> String:
	if NOMS.has(code):
		return NOMS[code]
	if code >= KEY_F1 and code <= KEY_F35:
		return "F%d" % (code - KEY_F1 + 1)
	if code >= KEY_KP_0 and code <= KEY_KP_9:
		return "Pavé %d" % (code - KEY_KP_0)
	if code > 32 and code < 0x110000 and (code & KEY_SPECIAL) == 0:
		return String.chr(code).to_upper()
	return OS.get_keycode_string(code)


## Touches de l'action, « P  ou  Espace » (séparateur au choix) ; "" si elle n'en a pas.
func texte_action(id: String, separateur := "  ou  ") -> String:
	var textes := PackedStringArray()
	for t: Variant in _touches.get(id, []):
		if t != null:
			textes.append(texte_touche(t))
	return separateur.join(textes)


## Première touche de chaque action du groupe, séparées par deux espaces (ou `separateur`) ; un modificateur commun
## à toutes est écrit une fois (« Maj + ←  → »). Une action sans touche est sautée ; avec `garder_vides`, elle est
## écrite « — » à sa place, pour que la place de chaque touche désigne toujours la même action (aide F1 des actions
## sans touche par défaut), et chaque touche garde alors ses modificateurs. "" si aucune action n'a de touche.
func texte_groupe(ids: Array, separateur := "  ", garder_vides := false) -> String:
	var premieres: Array[Touche] = []
	var trous := 0
	for id: String in ids:
		var t := premiere(id)
		if t != null:
			premieres.append(t)
		elif garder_vides:
			premieres.append(null)
			trous += 1
	if premieres.size() == trous:
		return ""
	if trous > 0:
		var places := PackedStringArray()
		for t in premieres:
			places.append(SANS_TOUCHE if t == null else texte_touche(t))
		return separateur.join(places)
	var commun := premieres[0].copie()
	for t in premieres:
		commun.maj = commun.maj and t.maj
		commun.ctrl = commun.ctrl and t.ctrl
		commun.alt = commun.alt and t.alt
	var textes := PackedStringArray()
	for t in premieres:
		var sans := t.copie()
		sans.maj = t.maj and not commun.maj
		sans.ctrl = t.ctrl and not commun.ctrl
		sans.alt = t.alt and not commun.alt
		textes.append(texte_touche(sans))
	var prefixe := ("Ctrl + " if commun.ctrl else "") + ("Alt + " if commun.alt else "") + ("Maj + " if commun.maj else "")
	return prefixe + separateur.join(textes)


## Première touche de l'action (null si elle n'en a aucune).
func premiere(id: String) -> Touche:
	for t: Variant in _touches.get(id, []):
		if t != null:
			return t
	return null


# --- Interne -----------------------------------------------------------------------------------------

## Vrai si le système donne la disposition du clavier (jamais sans affichage, où Godot le refuse en erreur).
static func _systeme() -> bool:
	return DisplayServer.get_name() != "headless"


## Le caractère `code` (keycode ou étiquette d'un appui) est-il le caractère `caractere` d'une touche ? « + » est
## aussi sur la touche « = » (avec Maj, en QWERTY et en AZERTY).
static func _porte(code: Key, caractere: Key) -> bool:
	if code == KEY_NONE:
		return false
	if code == caractere:
		return true
	return caractere == KEY_PLUS and code == KEY_EQUAL


## [id, place] de la touche qui répond à l'appui (ordre de l'en-tête ; la recherche sans Maj si `sans_maj`) ; [] si
## aucune. Échap n'en a jamais.
func _place_de_l_appui(appui: InputEventKey, sans_maj: bool) -> Array:
	var touche := Touche.depuis_appui(appui)
	if touche.code == KEY_ESCAPE or appui.keycode == KEY_ESCAPE:
		return []
	for action_table in ACTIONS:
		var places: Array = _touches[action_table["id"]]
		for place in places.size():
			var t: Touche = places[place]
			if t != null and t.genre == POSITION and t.egale(touche):
				return [action_table["id"], place]
	for action_table in ACTIONS:
		var places: Array = _touches[action_table["id"]]
		for place in places.size():
			var t: Touche = places[place]
			if t != null and t.genre == CARACTERE and t.ctrl == appui.ctrl_pressed and t.alt == appui.alt_pressed \
					and (_porte(appui.keycode, t.code) or _porte(appui.key_label, t.code)):
				return [action_table["id"], place]
	if sans_maj and touche.maj:
		touche.maj = false
		for action_table in ACTIONS:
			var places: Array = _touches[action_table["id"]]
			for place in places.size():
				var t: Touche = places[place]
				if t != null and t.genre == POSITION and t.egale(touche):
					return [action_table["id"], place]
	return []


## Touches par défaut résolues (voir _resoudre_defauts), données aux actions que l'utilisateur n'a pas réglées.
func _appliquer_defauts() -> void:
	_resoudre_defauts()
	for action_table in ACTIONS:
		if not _modifiees.has(action_table["id"]):
			_touches[action_table["id"]] = _copie_places(_defauts[action_table["id"]])


## Touches par défaut dans la disposition en service : positions fixes et chiffres d'abord, puis chaque lettre sur
## la première position libre qui la porte (sa position QWERTY si aucune), puis les signes. Une touche réglée par
## l'utilisateur sur une autre action prime : la touche par défaut qui la rencontre est laissée vide (une lettre
## prend d'abord une autre position libre qui la porte) et le cas est écrit dans cedees.
func _resoudre_defauts() -> void:
	_disposition_systeme = DisplayServer.keyboard_get_current_layout() if _systeme() and disposition.is_empty() else -2
	cedees.clear()
	var reglees := []                  # [id, Touche] des actions réglées par l'utilisateur
	for id: String in _modifiees:
		for t: Variant in _touches.get(id, []):
			if t != null:
				reglees.append([id, t])
	var prises := {}
	for action_table in ACTIONS:
		_defauts[action_table["id"]] = _places_vides()
	for passe: Array in [[FIXE, CHIFFRE], [LETTRE], [SIGNE]]:
		for action_table in ACTIONS:
			var id: String = action_table["id"]
			var defauts: Array = action_table["defaut"]
			for place in defauts.size():
				var spec: Array = defauts[place]
				var facon: int = spec[0]
				if not facon in passe:
					continue
				var code: Key = spec[1]
				var maj: bool = spec.size() > 2 and spec[2]
				var ctrl: bool = spec.size() > 3 and spec[3]
				var touche: Touche = null
				match facon:
					FIXE, CHIFFRE:
						touche = Touche.new(POSITION, code, maj, ctrl)
					LETTRE:
						var position := _position_de(code, prises, reglees, id)
						if position == KEY_NONE:
							position = _position_de(code, prises)   # prise par un réglage : cédée ci-dessous
						if position != KEY_NONE:
							touche = Touche.new(POSITION, position, maj, ctrl)
					SIGNE:
						touche = Touche.new(CARACTERE, code, maj, ctrl)
				var reglage := _reglage_sur(touche, reglees, id)
				if not reglage.is_empty():
					if not _modifiees.has(id):   # (défaut d'une action réglée : hors d'usage, rien à dire)
						cedees.append("touche par défaut « %s » de « %s » laissée à « %s »"
								% [texte_touche(touche), _titre(id), _titre(reglage)])
					touche = null
				if touche != null and touche.genre == POSITION and (facon == LETTRE or not maj) and not ctrl:
					prises[touche.code] = true
				(_defauts[id] as Array)[place] = touche


## Position libre qui porte la lettre `lettre` dans la disposition en service ; sa position QWERTY si aucune ne la
## porte et qu'elle est libre ; KEY_NONE sinon. Une position que l'utilisateur a réglée sur une autre action que `id`
## (reglees : [id, Touche]) n'est pas libre, et la lettre qu'elle porte n'est pas reportée sur sa place QWERTY.
func _position_de(lettre: Key, prises: Dictionary, reglees: Array = [], id := "") -> Key:
	var portee_par_un_reglage := false
	for position in POSITIONS_DE_LETTRES:
		if prises.has(position) or etiquette(position) != lettre:
			continue
		if _reglage_sur(Touche.new(POSITION, position), reglees, id).is_empty():
			return position
		portee_par_un_reglage = true
	if portee_par_un_reglage or prises.has(lettre) \
			or not _reglage_sur(Touche.new(POSITION, lettre), reglees, id).is_empty():
		return KEY_NONE
	return lettre


## Action réglée par l'utilisateur, autre que `sauf_id`, qui a déjà `touche` (reglees : [id, Touche]) ; "" sinon.
func _reglage_sur(touche: Touche, reglees: Array, sauf_id: String) -> String:
	if touche == null:
		return ""
	for paire: Array in reglees:
		if paire[0] != sauf_id and meme_touche(paire[1], touche):
			return paire[0]
	return ""


func _signaler_cedees() -> void:
	for ligne in cedees:
		print("PHILEAS touches : " + ligne)


static func _titre(id: String) -> String:
	for action_table in ACTIONS:
		if action_table["id"] == id:
			return str(action_table["titre"])
	return id


func _marquer(id: String) -> void:
	var places: Array = _touches[id]
	var defauts: Array = _defauts[id]
	var egales := true
	for place in TOUCHES_PAR_ACTION:
		var a: Variant = places[place]
		var b: Variant = defauts[place]
		if (a == null) != (b == null) or (a != null and not (a as Touche).egale(b)):
			egales = false
	if egales:
		_modifiees.erase(id)
	else:
		_modifiees[id] = true


## Places relues du fichier : liste de TOUCHES_PAR_ACTION entrées ({} : place vide) ; [] si mal formée.
func _lire_places(valeur: Variant) -> Array:
	if typeof(valeur) != TYPE_ARRAY or (valeur as Array).size() != TOUCHES_PAR_ACTION:
		return []
	var places := []
	for entree: Variant in valeur:
		if typeof(entree) == TYPE_DICTIONARY and (entree as Dictionary).is_empty():
			places.append(null)
			continue
		var touche := Touche.depuis_fichier(entree)
		if touche == null:
			return []
		places.append(touche)
	return places


static func _places_vides() -> Array:
	var places := []
	places.resize(TOUCHES_PAR_ACTION)
	return places


static func _copie_places(places: Array) -> Array:
	var copie := []
	for t: Variant in places:
		copie.append((t as Touche).copie() if t != null else null)
	return copie
