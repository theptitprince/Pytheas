# ETDEL © 2026 — niveaux de rendu de la vue 3D (J8) : compatibilite, standard, eleve ; réglage gardé ; relance
#
# Trois niveaux au choix selon le PC (demande d'ETDEL, J8) :
#   compatibilite  (défaut) moteur Compatibility de Godot (OpenGL 3.3) : un PC moderne ordinaire, carte graphique
#                  intégrée comprise ; ombres simples, mer à peu de vagues, nuages simples ;
#   standard       moteur Forward+ (Vulkan ou Direct3D 12) : ombres en deux cascades, lueur (glow), mer et nuages
#                  plus riches ;
#   eleve          Forward+ : ombres en quatre cascades et plus loin, reflets à l'écran sur l'eau (SSR), occlusion
#                  ambiante (SSAO), mer et nuages les plus détaillés.
# Le moteur de rendu de Godot se choisit au démarrage (option --rendering-method avant « -- ») : Phileas lit le
# niveau demandé (option --rendu, sinon le réglage gardé dans fichier_reglages, sinon DEFAUT) et, si le moteur en
# cours n'est pas le bon, se relance lui-même avec le bon moteur (mêmes arguments, plus --relance). Pas de relance
# sans affichage (essais), pour une capture ou un essai automatique (--capture, --quitter-apres), ni après une relance :
# le niveau effectif est alors celui que permet le moteur en cours (niveau_effectif). Passer de standard à eleve (même
# moteur) s'applique sans relance.
# `Rendu.niveau` est le niveau effectif de la fenêtre, fixé au démarrage du poste : les constructions de la vue 3D
# (mer, ciel, décor, navires) s'y règlent. Constante partagée : Rendu.NIVEAUX (et COMPATIBILITE, STANDARD, ELEVE).
# Côté Python, le lanceur a les mêmes noms (pytheas.lanceur.NIVEAUX_RENDU).
class_name Rendu
extends RefCounted

const ReglagesLocaux := preload("res://socle/reglages_locaux.gd")

const COMPATIBILITE := "compatibilite"
const STANDARD := "standard"
const ELEVE := "eleve"
## Niveaux, du plus léger au plus riche.
const NIVEAUX: Array[String] = [COMPATIBILITE, STANDARD, ELEVE]
const DEFAUT := COMPATIBILITE
const LIBELLES := {COMPATIBILITE: "Compatibilité (défaut, tout PC)", STANDARD: "Standard (Forward+)",
		ELEVE: "Élevé (Forward+, ombres et reflets)"}
## Moteur de rendu de Godot (option --rendering-method) de chaque niveau.
const METHODE_COMPATIBILITE := "gl_compatibility"
const METHODE_FORWARD := "forward_plus"
const METHODES := {COMPATIBILITE: METHODE_COMPATIBILITE, STANDARD: METHODE_FORWARD, ELEVE: METHODE_FORWARD}
## Argument ajouté à la ligne de commande d'une relance (pas de seconde relance).
const OPTION_RELANCE := "--relance"

static var fichier_reglages := "user://rendu.cfg"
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
	var utilisateur := PackedStringArray()
	var args := OS.get_cmdline_user_args()
	var i := 0
	while i < args.size():
		if args[i] == "--rendu":
			i += 2
			continue
		if args[i].begins_with("--rendu="):
			i += 1
			continue
		utilisateur.append(args[i])
		i += 1
	utilisateur.append_array(["--rendu", nom])
	var projet := "" if OS.has_feature("template") else ProjectSettings.globalize_path("res://")
	var ligne := arguments_relance(methode(nom), OS.get_cmdline_args(), utilisateur, projet)
	var pid := OS.create_process(OS.get_executable_path(), ligne)
	print("PHILEAS rendu %s : relance avec le moteur %s (%s)" % [nom, methode(nom),
			"processus %d" % pid if pid > 0 else "échec"])
	return pid > 0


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
	return {"msaa": Viewport.MSAA_2X, "ombres": 1, "distance_ombres": 350.0, "vagues": 6, "details_mer": 1,
		"nuages": 4, "rayonnement": Sky.RADIANCE_SIZE_64, "lueur": false, "ssr": false, "ssao": false,
		"decor_fin": true}
