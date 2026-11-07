# ETDEL © 2026 — niveaux de rendu de la vue 3D (J8) : compatibilite, standard, eleve ; réglage gardé ; relance
#
# Trois niveaux au choix selon le PC (demande d'ETDEL, J8) :
#   compatibilite  (défaut) moteur Compatibility de Godot (OpenGL 3.3) : un PC moderne ordinaire, carte graphique
#                  intégrée comprise ; sans ombres portées, mer à peu de vagues, nuages simples ;
#   standard      moteur Forward+ (Vulkan ou Direct3D 12) : ombres en deux cascades, lueur (glow), mer et nuages
#                  plus riches ;
#   eleve          Forward+ : ombres en quatre cascades et plus loin, reflets à l'écran sur l'eau (SSR), occlusion
#                  ambiante (SSAO), mer et nuages les plus détaillés.
# Le moteur de rendu de Godot se choisit au démarrage (option --rendering-method avant « -- ») : Phileas lit le
# niveau demandé (option --rendu, sinon le réglage gardé dans fichier_reglages, sinon DEFAUT) et, si le moteur en
# cours n'est pas le bon, se relance lui-même avec le bon moteur (mêmes arguments, plus --relance). Pas de relance
# sans affichage (essais), pour une capture ou un essai automatique (--capture, --quitter-apres), ni après une relance :
# le niveau effectif est alors celui que permet le moteur en cours (niveau_effectif). Passer de standard à eleve (même
# moteur) s'applique sans relance.
# 0.15.1 (demande d'ETDEL) : le niveau se choisit aussi dans la cabine (bouton « Réglages » du bandeau, poste.gd) ; un
# changement de moteur y relance la fenêtre au même rôle, sur le même navire, au même serveur et aux mêmes ports
# (arguments_cabine, relancer_cabine), et elle quitte avec CODE_SORTIE_RELANCE.
# `Rendu.niveau` est le niveau effectif de la fenêtre, fixé au démarrage du poste : les constructions de la vue 3D
# (mer, ciel, décor, navires) s'y règlent. Constante partagée : Rendu.NIVEAUX (et COMPATIBILITE, STANDARD, ELEVE).
# Côté Python, le lanceur a les mêmes noms (pytheas.lanceur.NIVEAUX_RENDU).
# 0.18.0 : modèles 3D tiers (dossier modeles_tiers/, navires3d/modele_tiers.gd) : réglage local de la cabine, gardé
# dans le même fichier ([navires] modeles_tiers, défaut : oui) ; l'option --modeles-tiers oui|non le force pour la
# fenêtre sans le garder. Sans modèle tiers installé, ou réglage à non : nos modèles générés.
class_name Rendu
extends RefCounted

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

const COMPATIBILITE := "compatibilite"
const STANDARD := "standard"
const ELEVE := "eleve"
## Niveaux, du plus léger au plus riche.
const NIVEAUX: Array[String] = [COMPATIBILITE, STANDARD, ELEVE]
const DEFAUT := COMPATIBILITE
const LIBELLES := {COMPATIBILITE: "Compatibilité (défaut, tout PC, sans ombres)", STANDARD: "Standard (Forward+, ombres)",
		ELEVE: "Élevé (Forward+, ombres et reflets)"}
## Moteur de rendu de Godot (option --rendering-method) de chaque niveau.
const METHODE_COMPATIBILITE := "gl_compatibility"
const METHODE_FORWARD := "forward_plus"
const METHODES := {COMPATIBILITE: METHODE_COMPATIBILITE, STANDARD: METHODE_FORWARD, ELEVE: METHODE_FORWARD}
## Argument ajouté à la ligne de commande d'une relance (pas de seconde relance).
const OPTION_RELANCE := "--relance"
## 0.15.1 : code de sortie d'une fenêtre de cabine qui s'est relancée elle-même (niveau choisi par « Réglages ») : le
## lanceur (python -m pytheas --cabine, pytheas.lanceur.CODE_POSTE_RELANCE) n'arrête pas le serveur pour autant.
const CODE_SORTIE_RELANCE := 75

static var fichier_reglages := "user://rendu.cfg"
const MODELES_TIERS_DEFAUT := true
const OPTION_MODELES_TIERS := "--modeles-tiers"
static var _modeles_tiers := -1          # −1 : pas encore lu ; 0 : non ; 1 : oui
## Niveau effectif de cette fenêtre (fixé par le poste au démarrage, ou par le choix de l'écran d'accueil).
static var niveau := DEFAUT


static func est_niveau(nom: String) -> bool:
	return METHODES.has(nom)


## Moteur de rendu de Godot d'un niveau (celui du défaut pour un nom inconnu).
static func methode(nom: String) -> String:
	return str(METHODES.get(nom, METHODES[DEFAUT]))


## Niveau que permet le moteur en cours : le niveau demandé s'il lui va ; sinon compatibilite sous Compatibility et
## standard sous Forward+ ou Mobile.
static func niveau_effectif(demande: String, methode_courante: String) -> String:
	if est_niveau(demande) and methode(demande) == methode_courante:
		return demande
	return COMPATIBILITE if methode_courante == METHODE_COMPATIBILITE else STANDARD


## Niveau gardé dans fichier_reglages ; DEFAUT s'il manque ou n'est pas valide.
static func niveau_garde() -> String:
	var fichier := ConfigFile.new()
	if fichier.load(fichier_reglages) != OK:
		return DEFAUT
	var valeur := str(fichier.get_value("rendu", "niveau", DEFAUT))
	return valeur if est_niveau(valeur) else DEFAUT


## Garde un niveau (sauf si la fenêtre n'écrit aucun réglage : --sans-reglages, --capture).
static func garder(nom: String) -> void:
	if not est_niveau(nom) or not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	fichier.set_value("rendu", "niveau", nom)
	fichier.save(fichier_reglages)


## 0.18.0 : modèles 3D tiers permis dans cette fenêtre : option --modeles-tiers (oui|non), sinon réglage gardé, sinon
## MODELES_TIERS_DEFAUT. Lu une fois.
static func modeles_tiers_permis() -> bool:
	if _modeles_tiers < 0:
		var valeur := modeles_tiers_option(OS.get_cmdline_user_args())
		if valeur.is_empty():
			var fichier := ConfigFile.new()
			var garde: Variant = MODELES_TIERS_DEFAUT
			if fichier.load(fichier_reglages) == OK:
				garde = fichier.get_value("navires", "modeles_tiers", MODELES_TIERS_DEFAUT)
			_modeles_tiers = 1 if bool(garde) else 0
		else:
			_modeles_tiers = 1 if valeur == "oui" else 0
	return _modeles_tiers == 1


## Valeur de l'option --modeles-tiers (« oui », « non ») dans `arguments` ; "" si absente ou invalide.
static func modeles_tiers_option(arguments: PackedStringArray) -> String:
	for i in arguments.size():
		var a := arguments[i]
		var valeur := ""
		if a == OPTION_MODELES_TIERS and i + 1 < arguments.size():
			valeur = arguments[i + 1]
		elif a.begins_with(OPTION_MODELES_TIERS + "="):
			valeur = a.get_slice("=", 1)
		valeur = valeur.to_lower()
		if valeur in ["oui", "non"]:
			return valeur
	return ""


## 0.18.0 : règle l'emploi des modèles tiers pour cette fenêtre et le garde (sauf --sans-reglages, --capture) ; les
## navires déjà construits ne changent qu'à leur prochaine construction (nouveau message navires).
static func regler_modeles_tiers(oui: bool, garder_reglage := true) -> void:
	_modeles_tiers = 1 if oui else 0
	if not garder_reglage or not ReglagesLocaux.ecriture_permise():
		return
	var fichier := ConfigFile.new()
	fichier.load(fichier_reglages)
	fichier.set_value("navires", "modeles_tiers", oui)
	fichier.save(fichier_reglages)


## Ligne de commande d'une relance avec le moteur `methode_voulue` : arguments du moteur (OS.get_cmdline_args(),
## sans --rendering-method ni --path), projet (`projet` : chemin absolu du projet hors exécutable exporté, "" sinon),
## puis « -- » et les arguments de Phileas, plus OPTION_RELANCE.
static func arguments_relance(methode_voulue: String, moteur: PackedStringArray, utilisateur: PackedStringArray,
		projet: String) -> PackedStringArray:
	var resultat := PackedStringArray()
	if not projet.is_empty():
		resultat.append_array(["--path", projet])
	var i := 0
	while i < moteur.size():
		var a := moteur[i]
		if a == "--rendering-method" or a == "--path":
			i += 2
			continue
		if a.begins_with("--rendering-method=") or a.begins_with("--path="):
			i += 1
			continue
		resultat.append(a)
		i += 1
	resultat.append_array(["--rendering-method", methode_voulue, "--"])
	for a in utilisateur:
		if a != OPTION_RELANCE:
			resultat.append(a)
	resultat.append(OPTION_RELANCE)
	return resultat


## Relance permise : fenêtre affichée, ni capture ni essai automatique, pas déjà relancée.
static func relance_permise(utilisateur: PackedStringArray) -> bool:
	if DisplayServer.get_name() == "headless":
		return false
	for a in utilisateur:
		if a == OPTION_RELANCE or a.begins_with("--capture") or a.begins_with("--quitter-apres"):
			return false
	return true


## Relance Phileas avec le moteur du niveau `nom` et les mêmes arguments (le niveau est passé par --rendu) ; vrai si le
## nouveau processus est parti (l'appelant quitte alors).
static func relancer(nom: String) -> bool:
	var utilisateur := sans_options(OS.get_cmdline_user_args(), ["--rendu"], [])
	utilisateur.append_array(["--rendu", nom])
	return _lancer(nom, utilisateur)


## 0.15.1 : `arguments` sans les options `a_valeur` (« --option valeur » ou « --option=valeur ») ni les options
## `sans_valeur` (« --option » ou « --option=valeur »).
static func sans_options(arguments: PackedStringArray, a_valeur: Array, sans_valeur: Array) -> PackedStringArray:
	var resultat := PackedStringArray()
	var i := 0
	while i < arguments.size():
		var option := arguments[i].get_slice("=", 0) if arguments[i].begins_with("--") else arguments[i]
		if a_valeur.has(option):
			i += 1 if arguments[i].contains("=") else 2
			continue
		if sans_valeur.has(option):
			i += 1
			continue
		resultat.append(arguments[i])
		i += 1
	return resultat


## 0.15.1 (demande d'ETDEL : le niveau de rendu se règle aussi dans la cabine, bouton « Réglages » du bandeau) :
## arguments de Phileas pour relancer une fenêtre de cabine au niveau `nom`, au même rôle, sur le même navire, au même
## serveur et aux mêmes ports : ceux de la ligne de commande `utilisateur` sans --serveur, --port-tcp, --port-udp,
## --navire, --role, --rendu, --accueil, --relance ni --reglages-essai, puis ceux de la fenêtre en cours ; `navire`
## vide : aucun navire encore suivi (--accueil si `accueil` : l'écran d'accueil se rouvre, connecté à ce serveur).
## OPTION_RELANCE est ajoutée par arguments_relance.
static func arguments_cabine(utilisateur: PackedStringArray, nom: String, serveur: String, port_tcp: int,
		port_udp: int, navire: String, role: String, accueil := false) -> PackedStringArray:
	var resultat := sans_options(utilisateur, ["--serveur", "--port-tcp", "--port-udp", "--navire", "--role", "--rendu"],
			["--accueil", OPTION_RELANCE, "--reglages-essai"])
	resultat.append_array(["--serveur", serveur, "--port-tcp", str(port_tcp), "--port-udp", str(port_udp)])
	if not navire.is_empty():
		resultat.append_array(["--navire", navire])
	elif accueil:
		resultat.append("--accueil")
	resultat.append_array(["--role", role, "--rendu", nom])
	return resultat


## 0.15.1 : relance choisie dans la cabine permise : fenêtre affichée, ni capture ni essai automatique (une fenêtre
## déjà relancée peut l'être de nouveau : c'est l'utilisateur qui le demande).
static func relance_cabine_permise(utilisateur: PackedStringArray) -> bool:
	if DisplayServer.get_name() == "headless":
		return false
	for a in utilisateur:
		if a.begins_with("--capture") or a.begins_with("--quitter-apres"):
			return false
	return true


## 0.15.1 : relance une fenêtre de cabine au niveau `nom` avec les arguments de Phileas `utilisateur`
## (arguments_cabine) ; vrai si le nouveau processus est parti (la fenêtre quitte alors avec CODE_SORTIE_RELANCE).
static func relancer_cabine(nom: String, utilisateur: PackedStringArray) -> bool:
	return _lancer(nom, utilisateur)


## Ligne de commande complète d'une relance au niveau `nom` (moteur, projet, « -- », arguments de Phileas).
static func ligne_relance(nom: String, utilisateur: PackedStringArray) -> PackedStringArray:
	var projet := "" if OS.has_feature("template") else ProjectSettings.globalize_path("res://")
	return arguments_relance(methode(nom), OS.get_cmdline_args(), utilisateur, projet)


static func _lancer(nom: String, utilisateur: PackedStringArray) -> bool:
	var pid := OS.create_process(OS.get_executable_path(), ligne_relance(nom, utilisateur))
	print("PHILEAS rendu %s : relance avec le moteur %s (%s)" % [nom, methode(nom),
			"processus %d" % pid if pid > 0 else "échec"])
	return pid > 0


## 0.15.1 : nom du moteur de rendu de Godot d'un niveau, pour l'utilisateur.
static func texte_moteur(nom: String) -> String:
	return "Compatibility (OpenGL 3.3)" if methode(nom) == METHODE_COMPATIBILITE else "Forward+ (Vulkan, Direct3D 12)"


## Réglages d'affichage d'un niveau (choix de rendu, ESTIME : réglés sur les captures et les images par seconde
## mesurées, docs/recherches/j8_scene_3d.md) :
##   msaa : anticrénelage de la vue ; ombres : cascades du soleil (0 : sans ombres) ; distance_ombres (m) ;
##   vagues : nombre de trains de vagues de la mer ; details_mer : octaves de rides ; nuages : octaves des nuages ;
##   rayonnement : taille de la carte de rayonnement du ciel ; lueur, ssr, ssao : effets de Forward+ ;
##   decor_fin : petits objets du décor (bittes, lampadaires, fenêtres) construits.
static func parametres(nom: String) -> Dictionary:
	match nom:
		ELEVE:
			return {"msaa": Viewport.MSAA_4X, "ombres": 4, "distance_ombres": 1500.0, "vagues": 12, "details_mer": 3,
				"nuages": 6, "rayonnement": Sky.RADIANCE_SIZE_256, "lueur": true, "ssr": true, "ssao": true,
				"decor_fin": true}
		STANDARD:
			return {"msaa": Viewport.MSAA_4X, "ombres": 2, "distance_ombres": 700.0, "vagues": 8, "details_mer": 2,
				"nuages": 5, "rayonnement": Sky.RADIANCE_SIZE_128, "lueur": true, "ssr": false, "ssao": false,
				"decor_fin": true}
	# 0.26.0 (ETDEL, 07/11/2026 : artefacts sur l'étrave du chalutier vue de la passerelle) : pas d'ombres portées sous Compatibility. Leur décalage s'y calcule
	# au sommet : stries sur les faces vues de dos d'un modèle à double face ; et le soleil à ombres passe dans une passe additive qui surexpose les couleurs.
	return {"msaa": Viewport.MSAA_2X, "ombres": 0, "distance_ombres": 350.0, "vagues": 6, "details_mer": 1,
		"nuages": 4, "rayonnement": Sky.RADIANCE_SIZE_64, "lueur": false, "ssr": false, "ssao": false,
		"decor_fin": true}
