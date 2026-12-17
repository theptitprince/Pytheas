# ETDEL © 2026 — configurateur des cabines (J9b, 0.17.0) : copie de travail d'une disposition, places, rôles, tailles,
# raccord des vues, avertissements ; fonctions pures, sans interface
#
# Forme d'une disposition : celle du message configurateur (PROTOCOLE_RESEAU.md § 5) : {oeil {x, y, hauteur}, places,
# instruments, type_navire, nom} ; place {nom, ident, roles, x, y, orientation, largeur, hauteur, bas, pose, ecrans,
# son, portrait, plein_ecran, gps, gyro}. Repère de
# la cabine vue de dessus : x vers tribord, y vers l'avant, m ; orientation : direction du regard de l'officier qui
# fait face à l'écran (rad, > 0 vers tribord) ; normale n = (sin θ, cos θ), axe horizontal de l'écran vu de face
# r = (cos θ, −sin θ). 0.18.0 (décision 3 d'ETDEL) : pose debout (image verticale, un trait sur le plan) ou à plat sur
# le pupitre (image horizontale : rectangle de largeur L le long de r et de profondeur H le long de n, haut de l'image
# du côté opposé à l'officier) ; un écran de vue est toujours debout (refus du serveur sinon).
# Python calcule, Godot affiche : la vue de chaque écran (azimut, champ) qui fait foi est calculée par le serveur et
# revient dans le message cabines ; ce qui est calculé ici sert à dessiner le plan et à proposer une disposition (place
# d'un écran déposé, raccord des vues), envoyée en entier au serveur par l'action disposer.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")
const Applications := preload("res://poste/applications.gd")

## m : diagonale d'image proposée quand l'écran ne donne pas sa taille physique (écran 24″ par défaut, demande d'ETDEL ;
## 24 × 0,0254 m), à corriger par l'instructeur.
const DIAGONALE_DEFAUT := 0.6096
## m : distance de l'œil proposée pour un écran déposé ou raccordé trop près (ESTIME : écran posé sur un bureau, à
## une longueur de bras ; même valeur que la trame d'exemple du configurateur).
const DISTANCE_DEFAUT := 0.7
## m : distance minimale de l'œil au plan d'un écran de vue (celle du serveur, pytheas/serveur/cabines.py).
const DISTANCE_MIN := 0.1
## m : un écran déposé à moins de cette distance du segment d'une place la reprend (remplacement).
const TOLERANCE_REMPLACEMENT := 0.08
## rad : un raccord centré à moins de 5° de l'avant est recentré sur l'avant.
const RECENTRAGE_AVANT := deg_to_rad(5.0)
## rad : au-delà de 15° de l'avant, une vue déposée s'appelle « vue gauche » ou « vue droite ».
const AZIMUT_VUE_LATERALE := deg_to_rad(15.0)
const LONGUEUR_NOM := 40
const OEIL_DEFAUT := {"x": 0.0, "y": 0.0, "hauteur": 1.2}
const LIBELLES_POSE := {Protocole.POSE_DEBOUT: "Debout", Protocole.POSE_PLAT: "À plat sur le pupitre"}

## Choix du rôle d'une place (liste du configurateur) et leurs libellés.
const CHOIX_VUE3D := "vue3d"
const CHOIX_VUE_CONNING := "vue_conning"
const CHOIX_ONGLETS := "onglets"
const CHOIX_CONNING := "conning"
const CHOIX_ECDIS := "ecdis"
const CHOIX_RADAR := "radar"
const CHOIX: Array[String] = [CHOIX_VUE3D, CHOIX_VUE_CONNING, CHOIX_ONGLETS, CHOIX_CONNING]
## Radar et ECDIS ne sont pas à choisir (Phileas-Radar et Phileas-ECDIS ne font que cela : la place les prend d'office,
## 11.11) ; ils restent des rôles de place, montrés à titre indicatif.
const CHOIX_FIXES: Array[String] = [CHOIX_ECDIS, CHOIX_RADAR]
const LIBELLES_CHOIX := {CHOIX_VUE3D: "Vue 3D", CHOIX_VUE_CONNING: "Vue et conning", CHOIX_ONGLETS: "Onglets au choix",
		CHOIX_CONNING: "Conning complet", CHOIX_ECDIS: "ECDIS", CHOIX_RADAR: "Radar"}
## Onglets proposés aux écrans d'instruments (demande d'ETDEL : choix libre), dans l'ordre des cases ; tous dans
## Protocole.FENETRES_ONGLETS.
## 0.20.0 (J11b) : appareils à l'image des appareils réels et « mosaique » (les
## onglets côte à côte sur l'écran : pupitre d'appareils).
## Le tableau des feux NL95 n'est jamais proposé : feux et marques du navire se règlent à l'onglet Feux.
## GPS, loch, sondeur, pilote, AIS et anémomètre : leur appareil seulement ; gyro : gyrocompas et compas magnétique sur une même fenêtre.
const ONGLETS_LIBRES: Array[String] = ["conduite", "gyro", "clinometre", "feux",
		"signaux", "vue", "mouillage", "amarrage", "navipilot", "rd50", "fe700", "ds80", "gp170", "fa170", "rd33",
		"zoellner", "indicateurs", "mosaique"]
## Cases du conning complet (ses onglets ECHO SOUNDER et AUTOPILOT : celles du FE-700 et du NAVIPILOT).
const ONGLETS_CONNING: Array[String] = ["conduite", "navipilot", "fe700", "feux", "signaux", "vue", "mouillage", "amarrage"]
static var LIBELLES_ONGLETS := {"conduite": "Conduite", "gyro": "Gyro et compas", "clinometre": "Clino", "feux": "Feux",
		"signaux": "Signaux", "vue": "Vue", "mouillage": "Mouillage", "amarrage": "Amarrage",
		"mosaique": "Côte à côte (pupitre)"}.merged(Applications.LIBELLES_APPAREILS)
const LIBELLES_APPLICATIONS := {"vue": "Vue", "instruments": "Instruments", "radar": "Radar", "ecdis": "ECDIS"}
const LIBELLES_INSTRUMENTS := {"gps1": "GPS 1", "gps2": "GPS 2", "gyro1": "Gyro 1", "gyro2": "Gyro 2",
		"magnetique": "Compas", "loch": "Loch", "sondeur": "Sondeur", "anemometre": "Anémo", "clinometre": "Clino",
		"ais": "AIS"}
## 0.31.0 : rôles qui montrent un GPS (position, route et vitesse fond, heure) ou un cap (gyro : cap vrai, giration) :
## la place choisit son GPS et son gyro (1 ou 2). Relevé dans poste/ : conning (vue et conning compris), ECDIS,
## radar ; onglets conduite (cap), gyro, NAVIPILOT, RD-50, FE-700 (position et heure du GPS), GP-170,
## indicateurs (giration du gyro). AIS et anémomètre prennent le premier GPS et le premier gyro en service (§ 6.5).
const ROLES_CAPTEURS: Array[String] = ["conning", "vue_conning", "ecdis", "radar", "conduite", "gyro",
		"navipilot", "rd50", "fe700", "gp170", "indicateurs"]


# --- Géométrie (plan vu de dessus) ---------------------------------------------------------------------------

static func normale(orientation: float) -> Vector2:
	return Vector2(sin(orientation), cos(orientation))


static func axe(orientation: float) -> Vector2:
	return Vector2(cos(orientation), -sin(orientation))


static func centre(place: Dictionary) -> Vector2:
	return Vector2(float(place["x"]), float(place["y"]))


static func position_oeil(disposition: Dictionary) -> Vector2:
	var oeil: Dictionary = disposition["oeil"]
	return Vector2(float(oeil.get("x", 0.0)), float(oeil.get("y", 0.0)))


## Distance de l'œil au plan de l'écran, le long de sa normale (m ; négative : œil derrière l'écran).
static func distance_oeil(place: Dictionary, oeil: Vector2) -> float:
	return (centre(place) - oeil).dot(normale(float(place.get("orientation", 0.0))))


## Décalage latéral du centre de l'écran sur la normale passant par l'œil (m, > 0 vers la droite de l'officier).
static func decalage_oeil(place: Dictionary, oeil: Vector2) -> float:
	return (centre(place) - oeil).dot(axe(float(place.get("orientation", 0.0))))


## Place l'écran à `distance` de l'œil le long de sa normale, son décalage latéral et son orientation gardés.
static func regler_distance(place: Dictionary, oeil: Vector2, distance: float) -> void:
	var theta := float(place.get("orientation", 0.0))
	var c := oeil + normale(theta) * distance + axe(theta) * decalage_oeil(place, oeil)
	place["x"] = c.x
	place["y"] = c.y


## Orientation d'un écran centré en `position` qui fait face à l'œil (rad, dans ]−π, π]).
static func orientation_vers_oeil(position: Vector2, oeil: Vector2) -> float:
	var d := position - oeil
	return 0.0 if d.length() < 1e-9 else atan2(d.x, d.y)


## Bords gauche et droit de l'image (vus par l'officier qui fait face à l'écran), m.
static func bords(place: Dictionary) -> PackedVector2Array:
	var c := centre(place)
	var demi := axe(float(place.get("orientation", 0.0))) * 0.5 * float(place["largeur"])
	return PackedVector2Array([c - demi, c + demi])


## Vrai si l'écran de la place est posé à plat sur le pupitre.
static func est_plat(place: Dictionary) -> bool:
	return str(place.get("pose", Protocole.POSE_DEBOUT)) == Protocole.POSE_PLAT


## Contour de l'image vue de dessus (m) : ses deux bords pour un écran debout ; pour un écran à plat, les quatre coins
## (bord proche de l'officier à gauche puis à droite, bord éloigné à droite puis à gauche).
static func contour(place: Dictionary) -> PackedVector2Array:
	var b := bords(place)
	if not est_plat(place):
		return b
	var profondeur := normale(float(place.get("orientation", 0.0))) * 0.5 * float(place["hauteur"])
	return PackedVector2Array([b[0] - profondeur, b[1] - profondeur, b[1] + profondeur, b[0] + profondeur])


## Distance du point `p` à l'image d'une place vue de dessus (m) : au segment d'un écran debout ; 0 dans le rectangle
## d'un écran à plat, sinon à son bord.
static func distance_au_segment(place: Dictionary, p: Vector2) -> float:
	var c := contour(place)
	if c.size() == 2:
		return p.distance_to(Geometry2D.get_closest_point_to_segment(p, c[0], c[1]))
	if Geometry2D.is_point_in_polygon(p, c):
		return 0.0
	var d := INF
	for i in c.size():
		d = minf(d, p.distance_to(Geometry2D.get_closest_point_to_segment(p, c[i], c[(i + 1) % c.size()])))
	return d


## Champ horizontal d'un écran vu de l'œil (rad ; 0 si l'œil n'est pas devant), pour l'affichage.
static func champ(place: Dictionary, oeil: Vector2) -> float:
	var d := distance_oeil(place, oeil)
	if d < DISTANCE_MIN:
		return 0.0
	var s := decalage_oeil(place, oeil)
	var demi := 0.5 * float(place["largeur"])
	return atan((s + demi) / d) - atan((s - demi) / d)


## Ouverture au plus d'un écran de vue, de part et d'autre de sa normale (rad) : au-delà de 60°, la projection plane
## étire plus de 4 fois les bords en largeur (1/cos²), 2 fois plus qu'en hauteur (ESTIME, docs/50_postes.md, question 26).
const DEMI_OUVERTURE_MAX := PI / 3.0


## Nombre d'écrans de vue trop ouverts d'une disposition (ceux d'une cabine déjà enregistrée ne bloquent pas ses réglages).
static func vues_trop_ouvertes(disposition: Dictionary) -> int:
	var oeil := position_oeil(disposition)
	return (disposition["places"] as Array).filter(func(p: Dictionary) -> bool: return trop_ouvert(p, oeil)).size()


## Vrai si un bord de l'écran de vue est vu à plus de DEMI_OUVERTURE_MAX de sa normale.
static func trop_ouvert(place: Dictionary, oeil: Vector2) -> bool:
	return est_vue(str(place.get("roles", ""))) and atan((absf(decalage_oeil(place, oeil))
			+ 0.5 * float(place["largeur"])) / maxf(distance_oeil(place, oeil), DISTANCE_MIN)) > DEMI_OUVERTURE_MAX + 1e-6


# --- Rôles --------------------------------------------------------------------------------------------------

## Vrai si les rôles d'une place affichent la vue extérieure (vue 3D, vue et conning) : écran de vue.
static func est_vue(roles: String) -> bool:
	if roles.is_empty():
		return false
	for role in Protocole.roles_fenetre(roles):
		if Protocole.FENETRES_MONDE.has(role):
			return true
	return false


## Vrai si la place peut être posée à plat : jamais un écran de vue (la vue extérieure se regarde devant soi).
static func pose_plat_admise(roles: String) -> bool:
	return not est_vue(roles)


## Pose de la place : `pose` parmi Protocole.POSES_ECRAN, à plat seulement hors écran de vue. Rend vrai si elle change.
static func regler_pose(place: Dictionary, pose: String) -> bool:
	if not Protocole.POSES_ECRAN.has(pose) or str(place.get("pose", Protocole.POSE_DEBOUT)) == pose:
		return false
	if pose == Protocole.POSE_PLAT and not pose_plat_admise(str(place.get("roles", ""))):
		return false
	place["pose"] = pose
	return true


## 0.31.0 : vrai si les rôles d'une place montrent un GPS ou un cap (ROLES_CAPTEURS).
static func montre_capteurs(roles: String) -> bool:
	return not roles.is_empty() and Array(Protocole.roles_fenetre(roles)).any(func(r: String) -> bool:
		return ROLES_CAPTEURS.has(r))


## Vrai si les rôles d'une place donnent des ordres (écran de conduite).
static func conduit(roles: String) -> bool:
	if roles.is_empty():
		return false
	for role in Protocole.roles_fenetre(roles):
		if Protocole.FENETRES_CONDUITE.has(role):
			return true
	return false


## Rôles d'une place depuis le choix de la liste et les onglets cochés (« onglets » : dans l'ordre de ONGLETS_LIBRES).
static func roles_depuis(choix: String, onglets: Array) -> String:
	if choix != CHOIX_ONGLETS:
		return choix if CHOIX.has(choix) or CHOIX_FIXES.has(choix) else ""
	var retenus := PackedStringArray()
	for onglet in ONGLETS_LIBRES:
		if onglets.has(onglet):
			retenus.append(onglet)
	return Protocole.SEPARATEUR_FENETRES.join(retenus)


## Choix de la liste et onglets cochés d'après les rôles d'une place : {"choix", "onglets"}.
static func choix_de(roles: String) -> Dictionary:
	var liste := Protocole.roles_fenetre(roles) if not roles.is_empty() else PackedStringArray()
	if liste.has(CHOIX_CONNING):
		return {"choix": CHOIX_CONNING, "onglets": ONGLETS_CONNING}
	if liste.size() == 1 and (CHOIX.has(liste[0]) or CHOIX_FIXES.has(liste[0])) and liste[0] != CHOIX_ONGLETS:
		return {"choix": liste[0], "onglets": []}
	var onglets := []
	for onglet in ONGLETS_LIBRES:
		if liste.has(onglet):
			onglets.append(onglet)
	return {"choix": CHOIX_ONGLETS, "onglets": onglets}


## Rôles en clair (« conduite,gyro » → « Conduite, Gyro et compas »).
static func texte_roles(roles: String) -> String:
	var choix := choix_de(roles)
	if choix["choix"] != CHOIX_ONGLETS:
		return str(LIBELLES_CHOIX[choix["choix"]])
	var noms := PackedStringArray()
	for onglet: String in choix["onglets"]:
		noms.append(str(LIBELLES_ONGLETS[onglet]))
	return ", ".join(noms) if not noms.is_empty() else "aucun rôle"


## Place qui devient écran de vue : debout, face à l'œil, centrée à hauteur de l'œil (le serveur refuse une vue à plat).
static func devenir_vue(disposition: Dictionary, place: Dictionary) -> void:
	place["pose"] = Protocole.POSE_DEBOUT
	place["orientation"] = orientation_vers_oeil(centre(place), position_oeil(disposition))
	place["bas"] = maxf(float(disposition["oeil"]["hauteur"]) - 0.5 * float(place["hauteur"]), 0.0)


## Vrai si les rôles de la place sont radar ou ECDIS (type fixé par l'application, pas à choisir).
static func est_fixe(roles: String) -> bool:
	return CHOIX_FIXES.has(roles)


## Rôles proposés à un écran déposé : radar ou ECDIS pour leur application, vue 3D pour Phileas Vue, conning complet
## sinon.
static func roles_par_defaut(ecran: Dictionary) -> String:
	var application := str(ecran.get("application", ""))
	if CHOIX_FIXES.has(application):
		return application
	return CHOIX_VUE3D if application == "vue" else CHOIX_CONNING


# --- Écrans annoncés (message cabines) ------------------------------------------------------------------------

## Taille d'image proposée (m) : taille physique annoncée, sinon diagonale de DIAGONALE_DEFAUT à la proportion de la
## résolution (16:9 si elle est inconnue).
static func taille_proposee(ecran: Dictionary) -> Vector2:
	var mm := Vector2(float(ecran.get("largeur_mm", 0.0)), float(ecran.get("hauteur_mm", 0.0)))
	if mm.x > 0.0 and mm.y > 0.0:
		return mm / 1000.0
	var px := Vector2(float(ecran.get("largeur", 0.0)), float(ecran.get("hauteur", 0.0)))
	if px.x <= 0.0 or px.y <= 0.0:
		px = Vector2(16.0, 9.0)
	return px * (DIAGONALE_DEFAUT / px.length())


## Écrans du message cabines par identifiant.
static func ecrans_par_ident(etat: Dictionary) -> Dictionary:
	var index := {}
	for ecran: Dictionary in etat.get("ecrans", []):
		index[str(ecran["ident"])] = ecran
	return index


## Écrans non attribués (sans cabine), par grand numéro.
static func non_attribues(etat: Dictionary) -> Array[Dictionary]:
	var liste: Array[Dictionary] = []
	for ecran: Dictionary in etat.get("ecrans", []):
		if str(ecran.get("cabine", "")).is_empty():
			liste.append(ecran)
	return liste


## Écrans attribués groupés par cabine puis par PC : [{"cabine", "postes": [{"poste", "ecrans": [...]}]}], cabines par
## nom, PC dans l'ordre du premier grand numéro.
static func ecrans_par_cabine(etat: Dictionary) -> Array[Dictionary]:
	var groupes: Array[Dictionary] = []
	var index := {}
	for ecran: Dictionary in etat.get("ecrans", []):
		var cabine := str(ecran.get("cabine", ""))
		if cabine.is_empty():
			continue
		if not index.has(cabine):
			index[cabine] = groupes.size()
			groupes.append({"cabine": cabine, "postes": []})
		var postes: Array = groupes[index[cabine]]["postes"]
		var poste := str(ecran.get("poste", ""))
		var groupe := {}
		for p: Dictionary in postes:
			if p["poste"] == poste:
				groupe = p
		if groupe.is_empty():
			groupe = {"poste": poste, "ecrans": []}
			postes.append(groupe)
		(groupe["ecrans"] as Array).append(ecran)
	groupes.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a["cabine"]) < str(b["cabine"]))
	return groupes


## Diagonale en pouces d'après la taille physique (0 si elle est inconnue).
static func diagonale_pouces(ecran: Dictionary) -> float:
	var mm := Vector2(float(ecran.get("largeur_mm", 0.0)), float(ecran.get("hauteur_mm", 0.0)))
	return mm.length() / 25.4 if mm.x > 0.0 and mm.y > 0.0 else 0.0


## Description d'un écran : « Vue · écran 1 · 1920×1080 · 27″ » (application en tête : on lit le type avant de placer) ; numéro d'écran compté à partir de 1, comme sur
## l'écran de configuration (le message ecran le compte à partir de 0). 0.31.0 : taille de la fenêtre si elle diffère.
static func texte_ecran(ecran: Dictionary) -> String:
	var morceaux := PackedStringArray([str(LIBELLES_APPLICATIONS.get(str(ecran.get("application", "")), "Phileas")),
			"écran %d" % (int(ecran.get("ecran", 0)) + 1),
			"%d×%d" % [int(ecran.get("largeur", 0)), int(ecran.get("hauteur", 0))]])
	var fenetre := Vector2i(int(ecran.get("fenetre_largeur", 0)), int(ecran.get("fenetre_hauteur", 0)))
	if fenetre.x > 0 and fenetre.y > 0 and fenetre != Vector2i(int(ecran.get("largeur", 0)), int(ecran.get("hauteur", 0))):
		morceaux.append("fenêtre %d×%d" % [fenetre.x, fenetre.y])
	var pouces := diagonale_pouces(ecran)
	if pouces > 0.0:
		morceaux.append("%d″" % roundi(pouces))
	if bool(ecran.get("libre", false)):
		morceaux.append("libre")
	return " · ".join(morceaux)


## 0.31.0 : écart entre le sens choisi pour la place (`portrait`) et celui que donne Windows (résolution annoncée) :
## « \n… », "" sans écart, ou pour un appareil Android (il s'oriente seul) ou une résolution inconnue.
static func ecart_sens(ecran: Dictionary, portrait: bool) -> String:
	var taille := Vector2i(int(ecran.get("largeur", 0)), int(ecran.get("hauteur", 0)))
	if str(ecran.get("plateforme", "")) == "android" or taille.x <= 0 or taille.y <= 0 or (taille.y > taille.x) == portrait:
		return ""
	return "\nWindows le donne en %s : le régler de même (Paramètres, Affichage)" % ("paysage" if portrait else "portrait")


## 0.31.0 : écrans joints d'une place saisis comme affichés (« 2, 3 » : numéros comptés à partir de 1) → numéros du
## protocole (à partir de 0), triés, sans doublon.
static func lire_ecrans_joints(texte: String) -> Array:
	var ecrans := []
	for morceau in texte.replace(";", ",").replace(" ", ",").split(",", false):
		if morceau.is_valid_int() and int(morceau) >= 1 and not ecrans.has(float(int(morceau) - 1)):
			ecrans.append(float(int(morceau) - 1))
	ecrans.sort()
	return ecrans.slice(0, Protocole.ECRANS_JOINTS_MAX)


## 0.31.0 : écrans joints d'une place tels qu'affichés (« 2, 3 »).
static func texte_ecrans_joints(ecrans: Array) -> String:
	var textes := PackedStringArray()
	for numero: Variant in ecrans:
		textes.append(str(int(numero) + 1))
	return ", ".join(textes)


# --- Disposition --------------------------------------------------------------------------------------------

static func disposition_vide(type_navire := "") -> Dictionary:
	var instruments := []
	for instrument: String in Protocole.INSTRUMENTS:
		instruments.append(instrument)
	return {"oeil": OEIL_DEFAUT.duplicate(), "places": [], "instruments": instruments, "type_navire": type_navire,
			"nom": ""}


## Cabine du message cabines par son nom ({} si elle n'y est pas).
static func cabine_etat(etat: Dictionary, cabine: String) -> Dictionary:
	for c: Dictionary in etat.get("cabines", []):
		if str(c["cabine"]) == cabine:
			return c
	return {}


## Copie de travail de la disposition de la cabine (celle du serveur, sinon vide).
static func disposition_de(etat: Dictionary, cabine: String) -> Dictionary:
	var c := cabine_etat(etat, cabine)
	if c.is_empty():
		return disposition_vide()
	var copie: Dictionary = (c["disposition"] as Dictionary).duplicate(true)
	if str(copie.get("type_navire", "")).is_empty():
		copie["type_navire"] = str(c.get("type_navire", ""))
	return copie


## Disposition sous la forme envoyée (message configurateur, action disposer) : champs du protocole seulement, vues
## omises (calculées par le serveur), instruments dans l'ordre de Protocole.INSTRUMENTS.
static func pour_envoi(disposition: Dictionary, type_navire := "") -> Dictionary:
	var oeil: Dictionary = disposition["oeil"]
	var places := []
	for place: Dictionary in disposition.get("places", []):
		var ident := str(place.get("ident", ""))
		# 0.31.0 : écrans joints, son, sens, plein écran et capteurs gardés ; écrans joints seulement à une place qui a
		# son écran.
		places.append({"nom": str(place.get("nom", "")), "ident": ident,
				"roles": str(place.get("roles", "")), "x": float(place["x"]), "y": float(place["y"]),
				"orientation": float(place.get("orientation", 0.0)), "largeur": float(place["largeur"]),
				"hauteur": float(place["hauteur"]), "bas": float(place.get("bas", Protocole.BAS_ECRAN_DEFAUT)),
				"pose": str(place.get("pose", Protocole.POSE_DEBOUT)),
				"ecrans": (place.get("ecrans", []) as Array).duplicate() if not ident.is_empty() else [],
				"son": bool(place.get("son", false)),
				"portrait": bool(place.get("portrait", false)),
				"plein_ecran": bool(place.get("plein_ecran", false)),
				"image_hauteur": float(place.get("image_hauteur", 1.0)),
				"image_position": str(place.get("image_position", Protocole.IMAGE_POSITIONS[0])), "gps": float(place.get("gps", 1.0)),
				"gyro": float(place.get("gyro", 1.0))})
	var instruments := []
	for instrument: String in Protocole.INSTRUMENTS:
		if instrument in disposition.get("instruments", Protocole.INSTRUMENTS):
			instruments.append(instrument)
	var type := type_navire if not type_navire.is_empty() else str(disposition.get("type_navire", ""))
	return {"oeil": {"x": float(oeil.get("x", 0.0)), "y": float(oeil.get("y", 0.0)), "hauteur": float(oeil["hauteur"])},
			"places": places, "instruments": instruments, "type_navire": type, "nom": str(disposition.get("nom", ""))}


## Nom libre dans la disposition : `base`, sinon « base 2 », « base 3 »…
static func nom_libre(disposition: Dictionary, base: String) -> String:
	var pris := {}
	for place: Dictionary in disposition.get("places", []):
		pris[str(place.get("nom", ""))] = true
	if not pris.has(base):
		return base
	var k := 2
	while pris.has("%s %d" % [base, k]):
		k += 1
	return "%s %d" % [base, k]


## Nom proposé à une nouvelle place : « vue centre », « vue gauche », « vue droite » selon l'azimut vu de l'œil, sinon
## le rôle (« conning »).
static func nom_propose(disposition: Dictionary, roles: String, position: Vector2) -> String:
	if est_vue(roles):
		var azimut := orientation_vers_oeil(position, position_oeil(disposition))
		var cote := "centre"
		if azimut < -AZIMUT_VUE_LATERALE:
			cote = "gauche"
		elif azimut > AZIMUT_VUE_LATERALE:
			cote = "droite"
		return nom_libre(disposition, "vue " + cote)
	return nom_libre(disposition, texte_roles(roles).to_lower())


## Position proposée pour un écran placé par bouton (sans glisser) : vue à la suite des vues déjà placées (à droite),
## instruments sous l'œil, à droite des autres.
static func position_libre(disposition: Dictionary, ecran: Dictionary) -> Vector2:
	var oeil := position_oeil(disposition)
	var largeur := taille_proposee(ecran).x
	if roles_par_defaut(ecran) == CHOIX_VUE3D:
		var droite := -INF                     # azimut du bord droit de la vue la plus à droite
		for place: Dictionary in disposition.get("places", []):
			if est_vue(str(place.get("roles", ""))):
				var bord := bords(place)[1] - oeil
				droite = maxf(droite, atan2(bord.x, bord.y))
		var azimut := 0.0 if droite == -INF else droite + atan(0.5 * largeur / DISTANCE_DEFAUT)
		return oeil + normale(azimut) * DISTANCE_DEFAUT
	var bord_droit := -INF                     # x du bord droit de l'écran d'instruments le plus à droite
	for place: Dictionary in disposition.get("places", []):
		if not est_vue(str(place.get("roles", ""))):
			bord_droit = maxf(bord_droit, float(place["x"]) + 0.5 * float(place["largeur"]))
	var x := oeil.x if bord_droit == -INF else bord_droit + 0.05 + 0.5 * largeur
	return Vector2(x, oeil.y + 0.45)


## Nouvelle place pour l'écran `ecran` en `position` : face à l'œil, taille proposée, rôles par défaut, debout ; une
## vue est centrée à hauteur de l'œil, un écran d'instruments posé au bord bas par défaut.
static func nouvelle_place(disposition: Dictionary, ecran: Dictionary, position: Vector2) -> Dictionary:
	var taille := taille_proposee(ecran)
	var roles := roles_par_defaut(ecran)
	var hauteur_oeil := float(disposition["oeil"]["hauteur"])
	var bas := maxf(hauteur_oeil - 0.5 * taille.y, 0.0) if est_vue(roles) else Protocole.BAS_ECRAN_DEFAUT
	return {"nom": nom_propose(disposition, roles, position), "ident": str(ecran.get("ident", "")), "roles": roles,
			"x": position.x, "y": position.y, "orientation": orientation_vers_oeil(position, position_oeil(disposition)),
			"largeur": taille.x, "hauteur": taille.y, "bas": bas, "pose": Protocole.POSE_DEBOUT}


## Rang de la place dont l'image passe à moins de TOLERANCE_REMPLACEMENT de `position`, −1 sinon.
static func place_sous(disposition: Dictionary, position: Vector2) -> int:
	var meilleur := -1
	var ecart := TOLERANCE_REMPLACEMENT
	var places: Array = disposition.get("places", [])
	for rang in places.size():
		var d := distance_au_segment(places[rang], position)
		if d <= ecart:
			meilleur = rang
			ecart = d
	return meilleur


## Attribue l'écran `ecran` à la cabine en `position` : déposé sur une place, il la reprend avec tous ses réglages
## (remplacement : seul l'écran change) ; ailleurs, nouvelle place. Un écran déjà placé dans cette cabine quitte sa
## place (gardée vide). Rend le rang de la place, ou −1 (PLACES_MAX atteint).
static func attribuer(disposition: Dictionary, ecran: Dictionary, position: Vector2) -> int:
	var ident := str(ecran.get("ident", ""))
	var places: Array = disposition["places"]
	var rang := place_sous(disposition, position)
	if rang < 0 and places.size() >= Protocole.PLACES_MAX:
		return -1
	for place: Dictionary in places:
		if not ident.is_empty() and str(place.get("ident", "")) == ident:
			place["ident"] = ""
	if rang >= 0:
		places[rang]["ident"] = ident
		# Radar et ECDIS : le rôle suit l'application de l'écran, dans les deux sens.
		var roles := str(places[rang].get("roles", ""))
		if est_fixe(roles_par_defaut(ecran)) or est_fixe(roles):
			places[rang]["roles"] = roles_par_defaut(ecran)
			if est_vue(places[rang]["roles"]) and not est_vue(roles):
				devenir_vue(disposition, places[rang])
		return rang
	places.append(nouvelle_place(disposition, ecran, position))
	return places.size() - 1


## Retire l'écran de sa place : la place reste (vide, ses réglages gardés pour un écran qu'on y déposera).
static func retirer_ecran(disposition: Dictionary, rang: int) -> bool:
	var places: Array = disposition["places"]
	if rang < 0 or rang >= places.size() or str(places[rang].get("ident", "")).is_empty():
		return false
	places[rang]["ident"] = ""
	return true


## Supprime la place (son écran redevient non attribué).
static func supprimer_place(disposition: Dictionary, rang: int) -> bool:
	var places: Array = disposition["places"]
	if rang < 0 or rang >= places.size():
		return false
	places.remove_at(rang)
	return true


## Raccorde les écrans de vue autour de l'œil : dans l'ordre de leur azimut, chacun face à l'œil à sa distance, bords
## communs dans la même direction (panoramique jointif ; écrans jointifs aussi sur le plan s'ils sont à la même
## distance). L'écran du milieu (nombre impair), ou le bord commun du milieu (nombre pair), est mis à l'azimut moyen des
## vues, sur l'avant s'il en est à moins de 5°. Rend le nombre d'écrans de vue placés.
static func raccorder(disposition: Dictionary) -> int:
	var oeil := position_oeil(disposition)
	var vues: Array[Dictionary] = []
	for place: Dictionary in disposition.get("places", []):
		if est_vue(str(place.get("roles", ""))):
			var d := distance_oeil(place, oeil)
			vues.append({"place": place, "azimut": orientation_vers_oeil(centre(place), oeil),
					"distance": d if d >= DISTANCE_MIN else DISTANCE_DEFAUT})
	if vues.is_empty():
		return 0
	vues.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["azimut"]) < float(b["azimut"]))
	var cible := 0.0
	for v in vues:
		cible += float(v["azimut"]) / vues.size()
	if absf(cible) < RECENTRAGE_AVANT:
		cible = 0.0
	# Azimuts des centres, le bord gauche du premier écran à 0, puis décalés sur la cible.
	var azimuts: Array[float] = []
	var bord := 0.0
	var milieu := 0.0
	var rang_milieu := vues.size() >> 1
	for i in vues.size():
		var demi := atan(0.5 * float(vues[i]["place"]["largeur"]) / float(vues[i]["distance"]))
		if vues.size() % 2 == 0 and i == rang_milieu:
			milieu = bord
		azimuts.append(bord + demi)
		if vues.size() % 2 == 1 and i == rang_milieu:
			milieu = bord + demi
		bord += 2.0 * demi
	for i in vues.size():
		var azimut := azimuts[i] - milieu + cible
		var place: Dictionary = vues[i]["place"]
		var c := oeil + normale(azimut) * float(vues[i]["distance"])
		place["x"] = c.x
		place["y"] = c.y
		place["orientation"] = azimut
	return vues.size()


# --- Avertissements -----------------------------------------------------------------------------------------

## Place de la cabine dont l'écran présent fait tourner une autre application que celle de ses rôles (a_relancer du
## message cabines) : {"place", "application", "attendue"} ; {} sinon.
static func a_relancer(etat: Dictionary, cabine: String, place: String) -> Dictionary:
	for r: Dictionary in cabine_etat(etat, cabine).get("a_relancer", []):
		if str(r.get("place", "")) == place:
			return r
	return {}


## « Phileas Instruments lancé, Phileas Vue attendu » d'une entrée de a_relancer.
static func texte_relance(r: Dictionary) -> String:
	return "%s lancé, %s attendu" % [Applications.NOMS.get(str(r.get("application", "")), "Phileas"),
			Applications.NOMS.get(str(r.get("attendue", "")), "Phileas")]


## Vrai si l'application `application` d'un écran peut montrer le choix `choix` de la liste des rôles ou l'onglet
## `choix` (« onglets au choix » : Phileas Instruments) ; application vide (projet ouvert dans l'éditeur) : tout.
static func choix_admis(choix: String, application: String) -> bool:
	if application.is_empty():
		return true
	if choix == CHOIX_ONGLETS:
		return application == Applications.INSTRUMENTS
	return Applications.role_admis(choix, application)


## Avertissements des cabines (message cabines) : [{"cabine", "texte", "grave"}] ; grave (rouge) : aucun écran de
## conduite présent (elle ne pourra pas manœuvrer). `conduite_ailleurs` : cabine → vrai si une fenêtre qui conduit son
## navire est connectée hors du configurateur (fenêtre lancée avec son propre rôle, salle.fenetres).
static func avertissements(etat: Dictionary, conduite_ailleurs := {}) -> Array[Dictionary]:
	var liste: Array[Dictionary] = []
	for c: Dictionary in etat.get("cabines", []):
		var cabine := str(c["cabine"])
		var morceaux := PackedStringArray()
		var absents := PackedStringArray(c.get("absents", []))
		if not absents.is_empty():
			var pluriel := "s" if absents.size() > 1 else ""
			morceaux.append("%d écran%s absent%s : %s" % [absents.size(), pluriel, pluriel, ", ".join(absents)])
		for r: Dictionary in c.get("a_relancer", []):
			morceaux.append("%s : %s" % [str(r["place"]), texte_relance(r)])
		var grave := not bool(c.get("conduite", false)) and not bool(conduite_ailleurs.get(cabine, false))
		if grave:
			morceaux.append("aucun écran de conduite présent")
		if not morceaux.is_empty():
			liste.append({"cabine": cabine, "texte": "%s : %s" % [cabine, " ; ".join(morceaux)], "grave": grave})
	return liste


## Configurations enregistrées proposées à une cabine : celles de son type de navire et celles de tout navire (toutes
## si `toutes`, ou si la cabine n'a pas de type), par nom.
static func configurations_proposees(etat: Dictionary, type_navire: String, toutes: bool) -> Array[Dictionary]:
	var liste: Array[Dictionary] = []
	for e: Dictionary in etat.get("enregistrees", []):
		var type := str(e.get("type_navire", ""))
		if toutes or type_navire.is_empty() or type.is_empty() or type == type_navire:
			liste.append(e)
	liste.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a["nom"]) < str(b["nom"]))
	return liste
