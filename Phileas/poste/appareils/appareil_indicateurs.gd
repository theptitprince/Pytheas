# ETDEL © 2026 — indicateurs d'angle de barre et de giration côte à côte, au plafond au centre de la passerelle
#
# Demande d'ETDEL du 14/11/2026 : « un écran avec seulement le renvoi de ces informations sur trois cadrans côte à
# côte ; on trouve ça souvent dans les passerelles au centre en haut ». Aspect d'après deux images d'ETDEL du
# 14/11/2026 (« vraiment comme sur l'image » ; captures/indicateurs/reference_barre_etdel.png et
# reference_rot_etdel.png) : indicateur d'angle de barre de type Marine Data Systems MD77RDI et indicateur de giration
# Sperry Marine, redessinés sans nom de marque. Cotes et couleurs : mesure sur l'image d'ETDEL (relevé des pixels,
# rapporté au côté du boîtier, carré DIN de 144 mm de la fiche MD77RDI v06r01) :
# - barre : boîtier noir à angles arrondis, face noire ; « Rudder Angle » et « Degrees » en jaune en haut,
#   « PS » rouge et « SB » vert ; zéro en bas, ±45° à ±122,5° du zéro (graduations de 10° tous les 27,2°), rayon
#   extérieur de l'échelle 56,5 mm ; bande rouge à bâbord, verte à tribord (de 0,9 à 1 rayon), rayée de jaune de degré
#   en degré, graduations de 5° et 10° prolongées vers l'intérieur, chiffres jaunes 0 à 40 ; aiguille blanche fine ;
#   moyeu gris foncé (le petit triangle gris de l'image, de rôle inconnu, est omis : ETDEL, 14/11/2026) ;
# - giration : boîtier noir, face gris très foncé ; zéro en haut, ±90 °/min à ±120° du zéro, rayon 52 mm ; graduations
#   jaunes de 2 en 2 °/min, longues tous les 10, chiffres 30, 60, 90 ; « PORT », « STBD », « RATE OF TURN » et
#   « °/min » en bas ; aiguille jaune effilée ; gros moyeu noir (0,45 rayon).
# Mesures seules : barre réelle de chaque safran (phrase RSA, ordre des safrans du navire, bâbord d'abord), giration du
# gyrocompas (phrase ROT). Disposition : un cadran de barre par safran, la giration au milieu (ETDEL) ; boîtiers
# carrés côte à côte, aussi grands que la place le permet.
# ESTIME :
# - pleines échelles fixes, ±45° et ±90 °/min, pour tous les navires (images d'ETDEL ; pas de bouton d'échelle sur les
#   appareils) ; aiguille en butée un peu au-delà (5 %) ;
# - sans signal (gyro absent ou hors service, RSA absente) : aiguille au zéro. Méthode : ces indicateurs à aiguille
#   n'ont pas de voyant (images) ; un équipage de mesure sans courant revient au zéro sous son ressort de rappel ;
# - éclairage : graduations, chiffres et aiguilles rétroéclairés, sans gradation (ETDEL, 14/11/2026 : aucun appareil
#   n'a de gradation) ;
# - police : sans empattement étroite et grasse de type DIN (Bahnschrift de Windows, sinon une police étroite du
#   système) ; profondeur du cadre du MD77RDI, cadre et vitre du Sperry, console et écart entre boîtiers.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "indicateurs"
## Boîtier carré DIN de 144 mm (fiche MD77RDI) ; écart entre boîtiers et marge (ESTIME).
const COTE := 144.0
const ECART := 4.0
## Barre (mesure sur l'image d'ETDEL, mm) : pleine échelle, angle du cadran à pleine échelle, rayon de l'échelle.
const BARRE_MAX := 45.0
const OUVERTURE_BARRE := 122.5
const RAYON_BARRE := 56.5
const RETRAIT_FACE := 9.6
## Giration (mesure sur l'image d'ETDEL, mm) : pleine échelle (°/min), angle du cadran, rayon de l'échelle.
const ROT_MAX := 90.0
const OUVERTURE_ROT := 120.0
const RAYON_ROT := 52.0
const RETRAIT_FACE_ROT := 5.5
const BUTEE := 1.05
## Couleurs de jour (mesure sur l'image d'ETDEL ; giration : peinture sous la vitre, ESTIME d'après la photo ;
## console, ESTIME).
const COULEURS := {
	"fond": Color("2b2c2f"), "cadre": Color("1c1b1d"), "biseau": Color("3d3c3e"), "creux": Color("0d0c0e"),
	"face": Color("030305"), "jaune": Color("e0e612"), "babord": Color("d6341a"), "tribord": Color("70ba33"),
	"aiguille": Color("f2f2f2"), "moyeu": Color("343334"),
	"cadre_rot": Color("121213"), "vitre_rot": Color("3a3836"), "face_rot": Color("2c2a29"),
	"jaune_rot": Color("d6b836"), "moyeu_rot": Color("0e0e0f")}

static var _police: Font = null


## Cadrans de gauche à droite : indice du safran (ordre des safrans du navire, bâbord d'abord), −1 pour la giration,
## au milieu.
func cadrans() -> Array[int]:
	var liste: Array[int] = []
	for i in maxi(description.safrans.size() if description != null else 0, 1):
		liste.append(i)
	liste.insert(ceili(liste.size() / 2.0), -1)
	return liste


## Barre réelle du safran `i` (rad, > 0 tribord ; phrase RSA) ; NAN sans donnée valide.
func barre_safran(i: int) -> float:
	var barre: Variant = etat.mesures.get("barre") if etat != null else null
	var barres: Variant = (barre as Dictionary).get("barres") if barre is Dictionary else null
	if not (barres is Array or barres is PackedFloat64Array) or i >= barres.size():
		return NAN
	var b: Variant = barres[i]
	return float(b) if (b is float or b is int) else NAN


func taille_facade() -> Vector2:
	return Vector2(ECART + cadrans().size() * (COTE + ECART), COTE + 2.0 * ECART)


## Toute la façade : la console et les boîtiers se dessinent avec les cadrans.
func rect_ecran() -> Rect2:
	return Rect2(Vector2.ZERO, taille_facade())


## Pas de vitre commune : chaque boîtier a la sienne, sans reflet dessiné.
func _vitre(_zone: Rect2) -> void:
	pass


func palette() -> Dictionary:
	return COULEURS


func couleur(cle: String) -> Color:
	return COULEURS.get(cle, Color.MAGENTA)


## Sérigraphie des cadrans : sans empattement étroite et grasse de type DIN (ESTIME, voir en tête).
func police_ecran() -> Font:
	if _police == null:
		var systeme := SystemFont.new()
		systeme.font_names = PackedStringArray(["Bahnschrift", "Roboto Condensed", "sans-serif-condensed",
				"Arial Narrow", "DejaVu Sans Condensed", "Liberation Sans Narrow"])
		systeme.font_weight = 700
		systeme.font_stretch = 75
		var variation := FontVariation.new()
		variation.base_font = systeme
		var serveur := TextServerManager.get_primary_interface()
		variation.variation_opentype = {serveur.name_to_tag("wdth"): 75, serveur.name_to_tag("wght"): 700}
		_police = variation
	return _police


# --- Dessin --------------------------------------------------------------------------------------------------------

func dessiner_ecran(_zone: Rect2) -> void:
	var liste := cadrans()
	for k in liste.size():
		var o := Vector2(ECART + k * (COTE + ECART), ECART)
		if liste[k] < 0:
			_giration(o)
		else:
			_barre(o, rad_to_deg(barre_safran(liste[k])))


## Rectangle plein à angles arrondis.
func _plaque(r: Rect2, c: Color, rayon: float) -> void:
	var boite := StyleBoxFlat.new()
	boite.bg_color = c
	boite.set_corner_radius_all(int(rayon))
	boite.corner_detail = 12
	boite.anti_aliasing = true
	boite.anti_aliasing_size = 0.6 / echelle()
	draw_style_box(boite, r)


## Trait radial de `r0` à `r1` (mm du centre `c`) à l'angle `a` (rad, repère de l'écran).
func _trait(c: Vector2, a: float, r0: float, r1: float, largeur: float, couleur_: Color) -> void:
	var d := Vector2.from_angle(a)
	draw_line(c + d * r0, c + d * r1, couleur_, largeur, true)


## Indicateur d'angle de barre, coin haut gauche `o`, barre `valeur` (degrés, > 0 tribord ; NAN : sans signal).
func _barre(o: Vector2, valeur: float) -> void:
	_plaque(Rect2(o, Vector2(COTE, COTE)), couleur("cadre"), 3.0)
	_plaque(Rect2(o + Vector2(3.5, 3.5), Vector2(COTE - 7.0, COTE - 7.0)), couleur("biseau"), 4.0)
	_plaque(Rect2(o + Vector2(4.5, 4.5), Vector2(COTE - 9.0, COTE - 9.0)), couleur("creux"), 5.0)
	_plaque(Rect2(o + Vector2(RETRAIT_FACE, RETRAIT_FACE), Vector2.ONE * (COTE - 2.0 * RETRAIT_FACE)),
			couleur("face"), 6.0)
	var c := o + Vector2(COTE, COTE) * 0.5
	var r := RAYON_BARRE
	var jaune := couleur("jaune")
	# Bande colorée de 0,9 à 1 rayon, de part et d'autre du trait du zéro, arrêtée avant celui de 45°.
	draw_arc(c, r * 0.95, _angle_barre(-0.7), _angle_barre(0.8 - BARRE_MAX), 64, couleur("babord"), r * 0.1, true)
	draw_arc(c, r * 0.95, _angle_barre(0.7), _angle_barre(BARRE_MAX - 0.8), 64, couleur("tribord"), r * 0.1, true)
	for i in range(-int(BARRE_MAX), int(BARRE_MAX) + 1):
		var debut := 0.76 if i % 10 == 0 else (0.84 if i % 5 == 0 else 0.9)
		var fin := 1.0
		if absi(i) == int(BARRE_MAX):                                    # trait de 45°, après la fin de la bande
			debut = 0.86
			fin = 1.01
		_trait(c, _angle_barre(i), r * debut, r * fin, r * (0.024 if i % 5 == 0 else 0.014), jaune)
		if i % 10 == 0:
			texte_milieu(c + Vector2.from_angle(_angle_barre(i)) * r * 0.68, str(absi(i)), 12.2, jaune)
	texte_milieu(c + Vector2(0.0, -42.6), "Rudder Angle", 12.5, jaune)
	texte_milieu(c + Vector2(0.0, -34.0), "Degrees", 7.6, jaune)
	texte_milieu(c + Vector2(-39.3, -33.0), "PS", 9.0, couleur("babord"))
	texte_milieu(c + Vector2(39.3, -33.0), "SB", 9.0, couleur("tribord"))
	# Sans signal : aiguille au zéro (ESTIME, voir en tête).
	var b := clampf(valeur, -BUTEE * BARRE_MAX, BUTEE * BARRE_MAX) if is_finite(valeur) else 0.0
	_trait(c, _angle_barre(b), 0.0, r * 0.97, r * 0.022, couleur("aiguille"))
	draw_circle(c, r * 0.156, couleur("moyeu"))


## Angle du cadran de barre (rad, repère de l'écran) pour la barre `b` (degrés) : zéro en bas, tribord à droite.
func _angle_barre(b: float) -> float:
	return PI / 2.0 - deg_to_rad(OUVERTURE_BARRE) * b / BARRE_MAX


## Indicateur de giration, coin haut gauche `o` (gyrocompas ; sans signal : aiguille au zéro, ESTIME).
func _giration(o: Vector2) -> void:
	_plaque(Rect2(o, Vector2(COTE, COTE)), couleur("cadre_rot"), 3.0)
	_plaque(Rect2(o + Vector2(RETRAIT_FACE_ROT, RETRAIT_FACE_ROT) - Vector2.ONE,
			Vector2.ONE * (COTE - 2.0 * RETRAIT_FACE_ROT + 2.0)), couleur("vitre_rot"), 3.0)          # bord de la vitre
	_plaque(Rect2(o + Vector2(RETRAIT_FACE_ROT, RETRAIT_FACE_ROT), Vector2.ONE * (COTE - 2.0 * RETRAIT_FACE_ROT)),
			couleur("face_rot"), 2.0)
	var c := o + Vector2(COTE, COTE) * 0.5
	var r := RAYON_ROT
	var k := deg_to_rad(OUVERTURE_ROT) / ROT_MAX
	var jaune := couleur("jaune_rot")
	for v in range(-int(ROT_MAX), int(ROT_MAX) + 1, 2):
		var a := -PI / 2.0 + k * v                                        # zéro en haut, tribord à droite
		var longue := v % 10 == 0
		_trait(c, a, r * (0.78 if longue else 0.9), r, r * (0.02 if longue else 0.014), jaune)
		if v != 0 and v % 30 == 0:
			texte_milieu(c + Vector2.from_angle(a) * r * 0.65, str(absi(v)), 12.0, jaune)
	texte_milieu(c + Vector2(-40.7, 41.3), "PORT", 8.5, jaune)
	texte_milieu(c + Vector2(40.7, 41.3), "STBD", 8.5, jaune)
	texte_milieu(c + Vector2(0.0, 45.6), "RATE OF TURN", 8.9, jaune)
	texte_milieu(c + Vector2(0.0, 54.0), "°/min", 5.6, jaune)
	var rot := rad_to_deg(mesure("gyro", "rot")) * 60.0
	rot = clampf(rot, -BUTEE * ROT_MAX, BUTEE * ROT_MAX) if is_finite(rot) else 0.0
	var d := Vector2.from_angle(-PI / 2.0 + k * rot)
	var n := Vector2(-d.y, d.x)
	draw_colored_polygon(PackedVector2Array([c + d * r * 0.3 + n * r * 0.04, c + d * r * 0.98 + n * r * 0.016,
			c + d * r * 0.98 - n * r * 0.016, c + d * r * 0.3 - n * r * 0.04]), jaune)
	draw_circle(c, r * 0.45, couleur("moyeu_rot"))

