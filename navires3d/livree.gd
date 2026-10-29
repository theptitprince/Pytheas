# ETDEL © 2026 — livrée d'un navire 3D : couleurs de la coque, des superstructures, des ponts et de la cheminée
#
# L'apparence vient de la section [apparence] de navire.toml, transmise par le serveur (message navires, champ
# `apparence`, objet de chaînes et de nombres ; voir docs/recherches/j8_navires_3d.md § 4). Sans apparence, une livrée
# neutre du gabarit. Aucun nom de navire ni de compagnie, aucun port d'attache, aucun logo (0.15.1, demande d'ETDEL :
# « ça ne rend pas bien ») : seules les couleurs restent ; la cheminée est peinte aux couleurs de la livrée, sans dessin.
# Couleurs : choix de livrée, pas des données (règle 10 du cahier : aucune livrée de compagnie réelle).
#
# Clés reconnues (toutes facultatives) : gabarit, couleur_coque, couleur_carene, couleur_haut_coque, couleur_bande,
# couleur_liseret, couleur_superstructure, couleur_bandeau, couleur_toit, couleur_pont, couleur_cheminee,
# couleur_cheminee_haut, couleur_cheminee_bande (« #rrggbb »), limite_coque_ar, limite_coque_av, ligne_carene,
# bande_epaisseur, liseret (filet au-dessus de l'antisalissure), bandeau_bas, bandeau_haut (bandeau des superstructures,
# vitrages compris) (m), salissure (0 à 1 : salissures légères des bordés et des murs ; défaut 0,5), vagues (1 : rubans
# ondulés sur les flancs, vagues_livree.gdshaderinc), vagues_a_debut, vagues_a_fin, vagues_a_bas, vagues_a_haut, et de
# même pour les groupes b et c (m), vagues_a_epaisseur, vagues_b_epaisseur, vagues_c_epaisseur (multiplicateurs),
# couleur_vague_1 à 3 (groupes a et b), couleur_vague_c_1 à 3 (groupe c). Une clé inconnue
# est ignorée (les clés de la 0.15.0 — nom_peint, port_attache, compagnie, inscription_coque, logo, couleur_logo_*, couleur_nom,
# couleur_inscription — le sont donc aussi) ; une couleur illisible garde le défaut.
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
var salissure := 0.5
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


## Livrée neutre d'un gabarit, puis l'apparence publiée par-dessus.
## Livrées nommées (0.15.1, préparé pour les navires non joués d'un même modèle) : les clés de [apparence] forment la
## livrée par défaut ; une table [apparence.livrees.<nom>] de navire.toml ne porte que les clés qui en diffèrent, et
## nom_livree l'applique par-dessus (nom inconnu ou "" : livrée par défaut). Aucune livrée nommée n'est encore
## déclarée ; le message navires ne transmet pas encore les tables imbriquées (à ouvrir au protocole le jour où elles
## serviront).
static func depuis(apparence: Dictionary, gabarit_navire: String, nom_livree := "") -> RefCounted:
	var l: RefCounted = load("res://navires3d/livree.gd").new()
	l.gabarit = gabarit_navire
	l._defauts(gabarit_navire)
	l._appliquer(apparence)
	var livrees: Variant = apparence.get("livrees", {})
	if not nom_livree.is_empty() and livrees is Dictionary and (livrees as Dictionary).get(nom_livree) is Dictionary:
		l._appliquer((livrees as Dictionary)[nom_livree])
	return l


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
	if g.begins_with("ferry"):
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
	if a.has("gabarit") and a["gabarit"] is String:
		gabarit = a["gabarit"]
	var couleurs := {"couleur_coque": "coque", "couleur_carene": "carene", "couleur_haut_coque": "haut_coque",
			"couleur_bande": "bande", "couleur_superstructure": "superstructure", "couleur_toit": "toit",
			"couleur_pont": "pont", "couleur_cheminee": "cheminee", "couleur_cheminee_haut": "cheminee_haut",
			"couleur_cheminee_bande": "cheminee_bande", "couleur_liseret": "liseret_couleur",
			"couleur_bandeau": "bandeau", "couleur_vague_1": "couleur_vague_1",
			"couleur_vague_2": "couleur_vague_2", "couleur_vague_3": "couleur_vague_3",
			"couleur_vague_c_1": "couleur_vague_c_1", "couleur_vague_c_2": "couleur_vague_c_2",
			"couleur_vague_c_3": "couleur_vague_c_3"}
	for cle: String in couleurs:
		if a.has(cle) and a[cle] is String and Color.html_is_valid(a[cle]):
			set(couleurs[cle], Color.html(a[cle]))
	for cle: String in ["limite_coque_ar", "limite_coque_av", "ligne_carene", "bande_epaisseur", "liseret",
			"bandeau_bas", "bandeau_haut", "salissure"]:
		if a.has(cle) and (a[cle] is float or a[cle] is int):
			set(cle, float(a[cle]))
	if a.get("vagues") is float or a.get("vagues") is int:
		vagues = float(a["vagues"])
	var cles_x := ["vagues_a_debut", "vagues_a_fin", "vagues_b_debut", "vagues_b_fin"]
	var cles_z := ["vagues_a_bas", "vagues_a_haut", "vagues_b_bas", "vagues_b_haut"]
	for i in 4:
		if a.get(cles_x[i]) is float or a.get(cles_x[i]) is int:
			vagues_x[i] = float(a[cles_x[i]])
		if a.get(cles_z[i]) is float or a.get(cles_z[i]) is int:
			vagues_z[i] = float(a[cles_z[i]])
	var cles_c := ["vagues_c_debut", "vagues_c_fin", "vagues_c_bas", "vagues_c_haut"]
	for i in 4:
		if a.get(cles_c[i]) is float or a.get(cles_c[i]) is int:
			vagues_c[i] = float(a[cles_c[i]])
	var cles_e := ["vagues_a_epaisseur", "vagues_b_epaisseur", "vagues_c_epaisseur"]
	for i in 3:
		if a.get(cles_e[i]) is float or a.get(cles_e[i]) is int:
			vagues_epaisseur[i] = float(a[cles_e[i]])
