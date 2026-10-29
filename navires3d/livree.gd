# ETDEL © 2026 — livrée d'un navire 3D : couleurs, nom peint, port d'attache, compagnie et logo (dessiné par le code)
#
# L'apparence vient de la section [apparence] de navire.toml, transmise par le serveur (message navires, champ
# `apparence`, objet de chaînes et de nombres ; voir docs/recherches/j8_navires_3d.md § 4). Sans apparence, une livrée
# neutre du gabarit, sans nom ni compagnie. Compagnies et noms : inventés, sans rapport avec une marque réelle (règle 10
# du cahier) ; couleurs : choix de livrée, pas des données.
#
# Clés reconnues (toutes facultatives) : gabarit, nom_peint, port_attache, compagnie, inscription_coque, logo
# (« soleil_vagues », « anneau_iles », "" : aucun), couleur_coque, couleur_carene, couleur_haut_coque, couleur_bande,
# couleur_superstructure, couleur_toit, couleur_pont, couleur_cheminee, couleur_cheminee_haut, couleur_cheminee_bande,
# couleur_logo_fond, couleur_logo_1, couleur_logo_2, couleur_nom, couleur_inscription (« #rrggbb »), limite_coque_ar,
# limite_coque_av, ligne_carene, bande_epaisseur (m). Une clé inconnue est ignorée ; une couleur illisible garde le
# défaut.
extends RefCounted

const LOGOS: Array[String] = ["soleil_vagues", "anneau_iles"]
const TAILLE_LOGO := 256

var gabarit := ""
var nom_peint := ""
var port_attache := ""
var compagnie := ""
var inscription_coque := ""
var logo := ""
var coque := Color(0.09, 0.09, 0.1)
var carene := Color(0.48, 0.12, 0.09)
var haut_coque := Color(0.09, 0.09, 0.1)
var bande := Color(0.1, 0.55, 0.62)
var superstructure := Color(0.93, 0.93, 0.9)
var toit := Color(0.62, 0.63, 0.6)
var pont := Color(0.42, 0.44, 0.42)
var cheminee := Color(0.85, 0.85, 0.82)
var cheminee_haut := Color(0.08, 0.08, 0.08)
var cheminee_bande := Color(0.85, 0.85, 0.82)
var logo_fond := Color(0.97, 0.97, 0.95)
var logo_1 := Color(0.9, 0.45, 0.1)
var logo_2 := Color(0.1, 0.55, 0.62)
var nom := Color(0.97, 0.97, 0.95)
var inscription := Color(0.97, 0.97, 0.95)
var limite_coque_ar := 1000.0     # m au-dessus de la flottaison : haut de la couleur de coque (1000 : tout le bordé)
var limite_coque_av := 1000.0
var ligne_carene := 0.5           # m au-dessus de la flottaison : haut de l'antisalissure
var bande_epaisseur := 0.0        # m ; 0 : pas de bande


## Livrée neutre d'un gabarit (aucun nom, aucune compagnie), puis l'apparence publiée par-dessus.
static func depuis(apparence: Dictionary, gabarit_navire: String) -> RefCounted:
	var l: RefCounted = load("res://navires3d/livree.gd").new()
	l.gabarit = gabarit_navire
	l._defauts(gabarit_navire)
	l._appliquer(apparence)
	return l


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
	for cle: String in ["gabarit", "nom_peint", "port_attache", "compagnie", "inscription_coque", "logo"]:
		if a.has(cle) and a[cle] is String:
			set(cle, a[cle])
	var couleurs := {"couleur_coque": "coque", "couleur_carene": "carene", "couleur_haut_coque": "haut_coque",
			"couleur_bande": "bande", "couleur_superstructure": "superstructure", "couleur_toit": "toit",
			"couleur_pont": "pont", "couleur_cheminee": "cheminee", "couleur_cheminee_haut": "cheminee_haut",
			"couleur_cheminee_bande": "cheminee_bande", "couleur_logo_fond": "logo_fond", "couleur_logo_1": "logo_1",
			"couleur_logo_2": "logo_2", "couleur_nom": "nom", "couleur_inscription": "inscription"}
	for cle: String in couleurs:
		if a.has(cle) and a[cle] is String and Color.html_is_valid(a[cle]):
			set(couleurs[cle], Color.html(a[cle]))
	for cle: String in ["limite_coque_ar", "limite_coque_av", "ligne_carene", "bande_epaisseur"]:
		if a.has(cle) and (a[cle] is float or a[cle] is int):
			set(cle, float(a[cle]))


# --- Logos -------------------------------------------------------------------------------------------------------

## Image du logo (TAILLE_LOGO² pixels, fond transparent hors du disque) ; null sans logo connu.
func image_logo() -> Image:
	if not LOGOS.has(logo):
		return null
	var image := Image.create(TAILLE_LOGO, TAILLE_LOGO, false, Image.FORMAT_RGBA8)
	var n := TAILLE_LOGO
	for j in n:
		for i in n:
			# Suréchantillonnage 2 × 2 : bords nets sans escalier.
			var somme := Color(0.0, 0.0, 0.0, 0.0)
			for k in 4:
				var u := (i + 0.25 + 0.5 * (k % 2)) / n
				var w := (j + 0.25 + 0.5 * (k / 2)) / n
				var c := _logo_point(u, w)
				somme += Color(c.r * c.a, c.g * c.a, c.b * c.a, c.a)
			if somme.a > 0.0:
				image.set_pixel(i, j, Color(somme.r / somme.a, somme.g / somme.a, somme.b / somme.a, somme.a / 4.0))
	image.generate_mipmaps()
	return image


## Couleur du logo au point (u, w) de [0, 1]² (w vers le bas) ; alpha nul hors du disque.
func _logo_point(u: float, w: float) -> Color:
	var x := u - 0.5
	var y := w - 0.5
	var r := sqrt(x * x + y * y)
	if r > 0.48:
		return Color(0, 0, 0, 0)
	if r > 0.445:
		return logo_2                                    # liseré du disque
	match logo:
		"soleil_vagues":
			# Soleil levant (demi-disque) au-dessus de trois vagues.
			var ondulation := 0.022 * sin((u - 0.5) * TAU * 2.5)
			for k in 3:
				var centre := 0.62 + 0.095 * k + ondulation
				if absf(w - centre) < 0.028:
					return logo_2
			var sx := x
			var sy := w - 0.585
			var rs := sqrt(sx * sx + sy * sy)
			if sy < 0.0 and rs < 0.22:
				return logo_1
			# Rayons : secteurs autour du soleil.
			if sy < -0.01 and rs > 0.25 and rs < 0.34:
				var angle := atan2(-sy, sx)
				if fposmod(angle * 9.0 / PI + 0.5, 2.0) < 0.85:
					return logo_1
			return logo_fond
		"anneau_iles":
			# Anneau ouvert vers l'avant (un « C »), trois îles dans l'ouverture.
			var angle := atan2(y, x)
			if r > 0.25 and r < 0.36 and absf(angle) > 0.75:
				return logo_1
			for centre: Vector2 in [Vector2(0.16, -0.1), Vector2(0.27, 0.02), Vector2(0.15, 0.12)]:
				if Vector2(x, y).distance_to(centre) < 0.052:
					return logo_2
			return logo_fond
	return logo_fond


## Texture du logo (null sans logo).
func texture_logo() -> Texture2D:
	var image := image_logo()
	return ImageTexture.create_from_image(image) if image != null else null
