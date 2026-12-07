# ETDEL © 2026 — livrée d'un navire 3D : couleurs de la coque, des superstructures, des ponts et de la cheminée
#
# L'apparence vient de la section [apparence] de navire.toml, transmise par le serveur (message navires, champ
# `apparence`, objet de chaînes et de nombres ; voir docs/recherches/j8_navires_3d.md § 4). Sans apparence, une livrée
# neutre du gabarit. Aucun nom de navire ni de compagnie, aucun port d'attache, aucun logo (0.15.1, demande d'ETDEL :
# « ça ne rend pas bien ») : seules les couleurs restent ; la cheminée est peinte aux couleurs de la livrée, sans dessin.
# Couleurs : choix de livrée, pas des données ; livrées inventées (la règle 10 allégée admettrait des livrées réelles,
# les livrées de Pytheas restent inventées, à l'inspiration générale des armements, sans copier une marque).
#
# Livrées nommées (0.18.0, « feuilles de style ») : `apparence.livrees` (objet imbriqué publié par le serveur, tables
# [apparence.livrees.<nom>] de navire.toml) ; chacune ne porte que les clés qui diffèrent de [apparence] et s'applique
# par-dessus (depuis(apparence, gabarit, nom)). Le serveur résout le nom porté par chaque navire (navires[].livree ;
# "" : livrée par défaut, jamais "hasard").
#
# Clés reconnues (toutes facultatives ; tables COULEURS, NOMBRES, VAGUES_* ci-dessous) : gabarit, couleur_coque,
# couleur_carene, couleur_haut_coque, couleur_bande, couleur_liseret, couleur_superstructure, couleur_bandeau,
# couleur_toit, couleur_pont, couleur_cheminee, couleur_cheminee_haut, couleur_cheminee_bande (« #rrggbb »),
# limite_coque_ar, limite_coque_av, ligne_carene, bande_epaisseur, liseret (filet au-dessus de l'antisalissure),
# bandeau_bas, bandeau_haut (bandeau des superstructures, vitrages compris) (m), salissure (0 à 1 : salissures légères
# des bordés et des murs ; défaut 0, aucune), vagues (1 : rubans ondulés sur les flancs, vagues_livree.gdshaderinc ; 0 : sans),
# vagues_a_debut, vagues_a_fin, vagues_a_bas, vagues_a_haut, et de même pour les groupes b et c (m), vagues_a_epaisseur,
# vagues_b_epaisseur, vagues_c_epaisseur (multiplicateurs), couleur_vague_1 à 3 (groupes a et b), couleur_vague_c_1 à 3
# (groupe c). Une clé inconnue est ignorée (les clés de la 0.15.0 — nom_peint, port_attache, compagnie,
# inscription_coque, logo, couleur_logo_*, couleur_nom, couleur_inscription — le sont donc aussi) ; une couleur
# illisible ou une valeur d'un autre type garde le défaut (ou la valeur de [apparence] pour une livrée nommée).
extends RefCounted

var gabarit := ""
var coque := Color(0.09, 0.09, 0.1)
var carene := Color(0.48, 0.12, 0.09)
var haut_coque := Color(0.09, 0.09, 0.1)
var bande := Color(0.1, 0.55, 0.62)
var liseret_couleur := Color(0.95, 0.95, 0.93)
var bandeau := Color(0.09, 0.15, 0.29)
var superstructure := Color(0.93, 0.93, 0.9)
var toit := Color(0.62, 0.63, 0.6)
var pont := Color(0.42, 0.44, 0.42)
var cheminee := Color(0.85, 0.85, 0.82)
var cheminee_haut := Color(0.08, 0.08, 0.08)
var cheminee_bande := Color(0.85, 0.85, 0.82)
var limite_coque_ar := 1000.0     # m au-dessus de la flottaison : haut de la couleur de coque (1000 : tout le bordé)
var limite_coque_av := 1000.0
var ligne_carene := 0.5           # m au-dessus de la flottaison : haut de l'antisalissure
var bande_epaisseur := 0.0        # m ; 0 : pas de bande
var liseret := 0.0                # m ; 0 : pas de filet au-dessus de l'antisalissure
var bandeau_bas := -1.0           # m au-dessus de la flottaison ; bandeau_haut <= bandeau_bas : pas de bandeau
var bandeau_haut := -1.0
var salissure := 0.0              # 0.26.0 (ETDEL, 102) : aucune salissure peinte
var vagues := 0.0
var vagues_x := Vector4.ZERO      # début et fin du groupe A, puis du groupe B (m, x navire)
var vagues_z := Vector4.ZERO      # bas et haut du groupe A, puis du groupe B (m au-dessus de la flottaison)
var couleur_vague_1 := Color(0.36, 0.72, 0.28)
var couleur_vague_2 := Color(0.18, 0.55, 0.24)
var couleur_vague_3 := Color(0.62, 0.8, 0.35)
var vagues_c := Vector4.ZERO      # groupe C : début, fin, bas, haut (m)
var vagues_epaisseur := Vector3.ONE
var couleur_vague_c_1 := Color(0.1, 0.24, 0.6)
var couleur_vague_c_2 := Color(0.06, 0.15, 0.4)
var couleur_vague_c_3 := Color(0.2, 0.42, 0.78)


## Clés de couleur (« #rrggbb ») → propriété.
const COULEURS := {"couleur_coque": "coque", "couleur_carene": "carene", "couleur_haut_coque": "haut_coque",
		"couleur_bande": "bande", "couleur_superstructure": "superstructure", "couleur_toit": "toit",
		"couleur_pont": "pont", "couleur_cheminee": "cheminee", "couleur_cheminee_haut": "cheminee_haut",
		"couleur_cheminee_bande": "cheminee_bande", "couleur_liseret": "liseret_couleur",
		"couleur_bandeau": "bandeau", "couleur_vague_1": "couleur_vague_1",
		"couleur_vague_2": "couleur_vague_2", "couleur_vague_3": "couleur_vague_3",
		"couleur_vague_c_1": "couleur_vague_c_1", "couleur_vague_c_2": "couleur_vague_c_2",
		"couleur_vague_c_3": "couleur_vague_c_3"}
## Clés numériques portées telles quelles par la propriété du même nom.
const NOMBRES := ["limite_coque_ar", "limite_coque_av", "ligne_carene", "bande_epaisseur", "liseret",
		"bandeau_bas", "bandeau_haut", "salissure", "vagues"]
## Bandes ondulées : composantes de vagues_x, vagues_z, vagues_c et vagues_epaisseur.
const VAGUES_X := ["vagues_a_debut", "vagues_a_fin", "vagues_b_debut", "vagues_b_fin"]
const VAGUES_Z := ["vagues_a_bas", "vagues_a_haut", "vagues_b_bas", "vagues_b_haut"]
const VAGUES_C := ["vagues_c_debut", "vagues_c_fin", "vagues_c_bas", "vagues_c_haut"]
const VAGUES_E := ["vagues_a_epaisseur", "vagues_b_epaisseur", "vagues_c_epaisseur"]


## Livrée neutre d'un gabarit, puis l'apparence publiée par-dessus, puis la livrée nommée `nom_livree` (table
## apparence.livrees[nom_livree]) s'il y en a une de ce nom ; nom inconnu ou "" : livrée par défaut ([apparence]).
static func depuis(apparence: Dictionary, gabarit_navire: String, nom_livree := "") -> RefCounted:
	var l: RefCounted = load("res://navires3d/livree.gd").new()
	l.gabarit = gabarit_navire
	l._defauts(gabarit_navire)
	l._appliquer(apparence)
	var livrees: Variant = apparence.get("livrees", {})
	if not nom_livree.is_empty() and livrees is Dictionary and (livrees as Dictionary).get(nom_livree) is Dictionary:
		# Une livrée habille le modèle sans en changer la forme : son éventuel `gabarit` est ignoré.
		var forme: String = l.gabarit
		l._appliquer((livrees as Dictionary)[nom_livree])
		l.gabarit = forme
	return l


## Toutes les clés reconnues (essais, outils).
static func cles_connues() -> PackedStringArray:
	var cles := PackedStringArray(["gabarit"])
	cles.append_array(PackedStringArray(COULEURS.keys()))
	for liste: Array in [NOMBRES, VAGUES_X, VAGUES_Z, VAGUES_C, VAGUES_E]:
		cles.append_array(PackedStringArray(liste))
	return cles


## Noms des livrées nommées de l'apparence (sans la livrée par défaut).
static func noms_livrees(apparence: Dictionary) -> PackedStringArray:
	var noms := PackedStringArray()
	var livrees: Variant = apparence.get("livrees", {})
	if livrees is Dictionary:
		for nom: Variant in (livrees as Dictionary):
			if (livrees as Dictionary)[nom] is Dictionary:
				noms.append(str(nom))
	return noms


func _defauts(g: String) -> void:
	if g.begins_with("peche"):
		# 0.18.0, navire de pêche : coque de couleur franche jusqu'au liston blanc, antisalissure rouge, timonerie
		# blanche, pont de travail gris (couleurs courantes des chalutiers de la Manche) ; limites de la couleur de coque
		# fixées par le gabarit d'après le franc-bord.
		coque = Color(0.11, 0.31, 0.57)
		haut_coque = Color(0.95, 0.95, 0.93)
		limite_coque_ar = -1.0
		limite_coque_av = -1.0
		ligne_carene = 0.3
		pont = Color(0.42, 0.45, 0.47)
		toit = Color(0.79, 0.8, 0.8)
		cheminee = Color(0.11, 0.31, 0.57)
	elif g.begins_with("ferry"):
		# Ferry : coque sombre, superstructures blanches (disposition courante des rouliers à passagers).
		coque = Color(0.1, 0.14, 0.24)
		haut_coque = Color(0.94, 0.94, 0.92)
		limite_coque_ar = -1.0          # −1 : fixée par le gabarit d'après le franc-bord
		limite_coque_av = -1.0
		ligne_carene = 0.4
		pont = Color(0.36, 0.4, 0.42)
		cheminee = Color(0.94, 0.94, 0.92)
	else:
		# Pétrolier : coque noire, carène rouge, pont vert, château blanc (livrée la plus courante des VLCC).
		coque = Color(0.08, 0.08, 0.09)
		haut_coque = coque
		ligne_carene = 0.6
		pont = Color(0.27, 0.42, 0.3)
		toit = Color(0.27, 0.42, 0.3)


func _appliquer(a: Dictionary) -> void:
	if a.get("gabarit") is String:
		gabarit = a["gabarit"]
	for cle: String in COULEURS:
		if a.get(cle) is String and Color.html_is_valid(a[cle]):
			set(COULEURS[cle], Color.html(a[cle]))
	for cle: String in NOMBRES:
		if _nombre(a, cle):
			set(cle, float(a[cle]))
	for i in 4:
		if _nombre(a, VAGUES_X[i]):
			vagues_x[i] = float(a[VAGUES_X[i]])
		if _nombre(a, VAGUES_Z[i]):
			vagues_z[i] = float(a[VAGUES_Z[i]])
		if _nombre(a, VAGUES_C[i]):
			vagues_c[i] = float(a[VAGUES_C[i]])
	for i in 3:
		if _nombre(a, VAGUES_E[i]):
			vagues_epaisseur[i] = float(a[VAGUES_E[i]])


static func _nombre(a: Dictionary, cle: String) -> bool:
	var v: Variant = a.get(cle)
	return (v is float and is_finite(v)) or v is int
