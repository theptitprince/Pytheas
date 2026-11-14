# ETDEL © 2026 — indicateurs d'angle de barre et de giration côte à côte, au plafond au centre de la passerelle
#
# Demande d'ETDEL du 14/11/2026 : « un écran avec seulement le renvoi de ces informations sur trois cadrans côte à
# côte ; on trouve ça souvent dans les passerelles au centre en haut ». Aspect d'après les fiches techniques publiques
# de Marine Data Systems (Newport, île de Wight ; marine-data.co.uk), MD77RDI Dial Rudder Angle Indicator et MD77ROT
# Dial Rate of Turn Indicator (fiches v06r01, 2018 : texte, photo et plan coté), redessiné, sans logo ni marquage
# d'homologation :
# - un boîtier par cadran : façade carrée noire de 144 mm (RAL 9005), cadran rond de 118 mm à aiguille, fond noir,
#   graduations et chiffres blancs rétroéclairés ; aucune valeur en chiffres (les deux modèles n'en ont pas) ;
# - barre : graduée de degré en degré, chiffrée tous les 10°, secteur rouge à bâbord et vert à tribord (MD77RDI) ;
#   giration : graduée de 1 °/min en 1 °/min, chiffrée tous les 10, 30 °/min mesurés pour une pleine échelle de
#   35 °/min (MD77ROT) ; titre et unité au bas du cadran, sur le bandeau tactile (plan coté du MD77ROT) ;
# - bandeau tactile au bas de la façade : réglage et validation (TEST), voyants, éclairage ▲▼ du fond et de l'aiguille
#   (« touch panel dimmer control », les deux fiches) ;
# - perte des données valides : aiguille verticale vers le bas et éclairage du cadran clignotant (MD77ROT), voyant
#   rouge clignotant (MD77RDI ; voyant rouge d'alarme du MD77ROT). Le MD77RDI, zéro en bas, met son aiguille vers le
#   haut, hors de l'échelle ; ici le zéro est en haut (choix d'affichage, à confirmer) : l'aiguille descend hors de l'échelle, comme
#   sur le MD77ROT.
# Disposition (trois cadrans côte à côte, ETDEL ; répartition ESTIME) : un cadran de barre par safran, dans l'ordre des safrans du navire (barre réelle, phrase RSA,
# toujours publiée ; l'ordre de barre n'y figure pas), la giration au milieu (gyrocompas, phrase ROT ; gyro absent ou
# hors service : pas de données, comme une panne). Zéro en haut, bâbord à gauche. Plusieurs boîtiers sur une console de
# plafond : un réglage d'éclairage commun à tous (gradation à distance prévue par les fiches, 0-24 V).
# ESTIME (non publié) :
# - échelle de barre graduée jusqu'à la barre maximale du navire arrondie aux 5° au-dessus (choix d'affichage ; le
#   MD77RDI va jusqu'à 45°, l'E-Flexer aussi) ;
# - pleine échelle à ±130° du zéro sur le cadran, relevée sur le plan coté du MD77ROT (échelle qui s'arrête au-dessus du
#   bandeau) ;
# - échelle de giration : variante MD77ROT120 (0-120 °/min, citée par la fiche du MD77ROT) sur les navires à deux safrans
#   (ferries et rouliers, qui manœuvrent au port sans remorqueur, bien au-delà de 30 °/min) et sur ceux de moins de
#   200 m de Lpp ; MD77ROT (0-30 °/min, échelle minimale de l'OMI, A.526(13)) sur les grands navires à un safran ; pas de
#   bouton d'échelle sur l'appareil réel (deux modèles) ; graduation de la variante 120 non publiée : 5 °/min, chiffres
#   tous les 20 ;
# - touche de réglage (roue dentée) : éclairage jour, crépuscule, nuit (contenu du mode de réglage non publié) ;
#   validation et TEST sans effet (non simulés) ; voyant vert : sous tension ; voyants bleu et jaune éteints ;
# - couleurs, aiguille rouge (photo du MD77RDI), disque central gris sans logo, console et écart entre boîtiers.
# Dessin des cadrans : l'arc gradué de l'afficheur RD-50 (`_arc_bord`, ouvert à ±130°), dont ce script hérite.
extends "res://poste/appareils/appareil_rd50.gd"

const NOM := "indicateurs"
## Façade d'un boîtier, cadran et bandeau (mm, plan coté du MD77ROT) ; écart entre boîtiers (ESTIME).
const COTE := 144.0
const CENTRE_CADRAN := Vector2(72.0, 70.0)
const RAYON_CADRAN := 59.0
const RAYON_ECHELLE := 54.0                # bord extérieur des graduations (ESTIME)
const BANDEAU := Rect2(6.0, 106.0, 132.0, 32.0)
const ECART := 10.0
const OUVERTURE := 130.0                   # degrés du cadran à pleine échelle (ESTIME, voir en tête)
## Giration (°/min) : pleine échelle du MD77ROT (0-30) et de la variante MD77ROT120.
const ROT_30 := 35.0
const ROT_120 := 120.0
const LPP_ROT_120 := 200.0                 # m (ESTIME, voir en tête)

var _veilleuse := false                    # cadran sans données : éclairage éteint (phase du clignotement)


func _init() -> void:
	super()
	sous_tension = true                    # ni afficheur ni interrupteur : toujours sous tension


func nom_appareil() -> String:
	return NOM


func reglages_defaut() -> Dictionary:
	return {}


func apres_etat() -> void:
	pass                                   # rien de l'afficheur RD-50 (moyenne du vent)


## Cadrans de gauche à droite : indice du safran (barres RSA, ordre des safrans du navire), −1 pour la giration, au
## milieu.
func cadrans() -> Array[int]:
	var liste: Array[int] = []
	for i in maxi(description.safrans.size() if description != null else 0, 1):
		liste.append(i)
	liste.insert(ceili(liste.size() / 2.0), -1)
	return liste


func titre_safran(i: int) -> String:
	if description == null or description.safrans.size() < 2 or i >= description.safrans.size():
		return "RUDDER"
	var y := description.safrans[i].y
	return "PORT RUDDER" if y < 0.0 else ("STBD RUDDER" if y > 0.0 else "RUDDER")


## Barre réelle du safran `i` (rad, > 0 tribord ; phrase RSA) ; NAN sans donnée valide.
func barre_safran(i: int) -> float:
	var barre: Variant = etat.mesures.get("barre") if etat != null else null
	var barres: Variant = (barre as Dictionary).get("barres") if barre is Dictionary else null
	if not (barres is Array or barres is PackedFloat64Array) or i >= barres.size():
		return NAN
	var b: Variant = barres[i]
	return float(b) if (b is float or b is int) else NAN


## Pleine échelle du cadran de barre (degrés) : barre maximale arrondie aux 5° au-dessus ; 45° (MD77RDI) sans navire.
func echelle_barre() -> float:
	if description == null or description.barre_max <= 0.0:
		return 45.0
	return ceilf(snappedf(rad_to_deg(description.barre_max), 0.01) / 5.0) * 5.0


## Pleine échelle du cadran de giration (°/min) : variante du navire (voir en tête).
func echelle_rot() -> float:
	if description != null and (description.safrans.size() >= 2 or description.Lpp < LPP_ROT_120):
		return ROT_120
	return ROT_30


func taille_facade() -> Vector2:
	return Vector2(ECART + cadrans().size() * (COTE + ECART), COTE + 2.0 * ECART)


## Toute la façade : la console et les boîtiers se dessinent avec les cadrans.
func rect_ecran() -> Rect2:
	return Rect2(Vector2.ZERO, taille_facade())


func dessiner_facade(_taille: Vector2) -> void:
	pass


## Pas de vitre commune sur la console : chaque boîtier a la sienne, sans reflet dessiné.
func _vitre(_zone: Rect2) -> void:
	pass


## Chiffres et inscriptions des cadrans : sérigraphie, pas un écran à caractères.
func police_ecran() -> Font:
	return police_facade()


## Cadrans noirs rétroéclairés de blanc (MD77RDI, MD77ROT) ; la gradation agit sur l'éclairage, pas sur les boîtiers.
func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("1d1f22"), "boitier": Color("0d0d0e"), "cadran": Color("030303"),
					"disque": Color("1c1d1f"), "texte": Color("b4b6b8"), "fort": Color("b8341a"),
					"babord": Color("a01e1e"), "tribord": Color("167a34"), "alarme": Color("c81c1c"),
					"voyant": Color("2a9a44")}
		NUIT:
			return {"fond": Color("141517"), "boitier": Color("0a0a0b"), "cadran": Color("020202"),
					"disque": Color("111213"), "texte": Color("6c6e70"), "fort": Color("8a2814"),
					"babord": Color("6a1414"), "tribord": Color("0e5224"), "alarme": Color("a01616"),
					"voyant": Color("1c6a30")}
	return {"fond": Color("26282b"), "boitier": Color("0e0e0f"), "cadran": Color("050505"), "disque": Color("3a3c3f"),
			"texte": Color("f0f0f0"), "fort": Color("e8401c"), "babord": Color("d42a2a"), "tribord": Color("1fa045"),
			"alarme": Color("e02020"), "voyant": Color("30c050")}


func couleur(cle: String) -> Color:
	var c: Color = palette().get(cle, Color.MAGENTA)
	if cle in ["fond", "boitier", "cadran"]:
		return c
	return lum(c.darkened(0.75) if _veilleuse and eclairage != JOUR else c)


# --- Dessin --------------------------------------------------------------------------------------------------------

func dessiner_ecran(_zone: Rect2) -> void:
	var liste := cadrans()
	for k in liste.size():
		_indicateur(Vector2(ECART + k * (COTE + ECART), ECART), liste[k])


## Un boîtier, coin haut gauche `o` : cadran du safran `safran` (−1 : giration) et bandeau tactile.
func _indicateur(o: Vector2, safran: int) -> void:
	boitier(Rect2(o, Vector2(COTE, COTE)), couleur("boitier"), 6.0)
	var centre := o + CENTRE_CADRAN
	var giration := safran < 0
	var echelle := echelle_rot() if giration else echelle_barre()
	var valeur := rad_to_deg(mesure("gyro", "rot")) * 60.0 if giration else rad_to_deg(barre_safran(safran))
	var panne := not is_finite(valeur)
	_veilleuse = panne and giration and clignote()
	draw_circle(centre, RAYON_CADRAN + 1.5, Color("2a2b2d"))
	draw_circle(centre, RAYON_CADRAN, couleur("cadran"))
	var cote := RAYON_ECHELLE / 0.46           # carré où `_arc_bord` inscrit un cadran rond de ce rayon
	_arc_bord(Rect2(centre - Vector2(cote, cote) * 0.5, Vector2(cote, cote)), valeur, NAN, echelle,
			10.0 if echelle > 60.0 else 5.0, OUVERTURE, 5.0 if echelle > 60.0 else 1.0)
	if panne:
		draw_line(centre, centre + Vector2(0.0, RAYON_ECHELLE * 0.95), couleur("fort"),
				maxf(RAYON_ECHELLE * 0.035, 1.5), true)
	draw_circle(centre, RAYON_ECHELLE * 0.32, couleur("disque"))
	texte_milieu(centre + Vector2(-RAYON_ECHELLE * 0.22, -RAYON_ECHELLE * 0.42), "PORT", 5.0, couleur("texte"))
	texte_milieu(centre + Vector2(RAYON_ECHELLE * 0.22, -RAYON_ECHELLE * 0.42), "STBD", 5.0, couleur("texte"))
	_veilleuse = false                       # le bandeau et son voyant ne s'éteignent pas avec le cadran
	_bandeau(Rect2(o + BANDEAU.position, BANDEAU.size), "RATE OF TURN" if giration else titre_safran(safran),
			"Deg/Min" if giration else "DEGREES", panne)


## Bandeau tactile : titre et unité au milieu ; réglage et validation (TEST) à gauche, voyants dessous ; éclairage ▲▼
## à droite.
func _bandeau(r: Rect2, titre: String, unite: String, panne: bool) -> void:
	draw_rect(r, Color("070708"))
	draw_rect(r, Color("3a3c3f"), false, 0.8)
	texte_milieu(Vector2(r.get_center().x, r.position.y + 9.0), titre, 6.0, couleur("texte"), 0, police_facade())
	texte_milieu(Vector2(r.get_center().x, r.position.y + 17.0), unite, 4.0, couleur("texte"), 0, police_facade())
	var options := {"couleur": Color("151618"), "texte": couleur("texte"), "eclairee": false}
	var reglage_ := Rect2(r.position + Vector2(3.0, 2.5), Vector2(12.0, 11.0))
	var test := Rect2(r.position + Vector2(3.0, 15.5), Vector2(12.0, 11.0))
	touche(reglage_, "", changer_eclairage, options)
	touche(test, "", Callable(), options)               # validation, TEST : non simulés
	var c := reglage_.get_center()
	for i in 8:
		var d := Vector2.from_angle(TAU * i / 8.0)
		draw_line(c + d * 2.4, c + d * 3.8, couleur("texte"), 1.2)
	draw_arc(c, 2.4, 0.0, TAU, 16, couleur("texte"), 1.0, true)
	c = test.get_center()
	draw_polyline(PackedVector2Array([c + Vector2(-2.6, 0.2), c + Vector2(-0.8, 2.2), c + Vector2(2.8, -2.4)]),
			couleur("texte"), 1.1, true)
	texte(r.position + Vector2(17.0, 16.5), "TEST", 3.2, couleur("texte"), -1, police_facade())
	voyant(r.position + Vector2(21.0, 26.5), 1.4, couleur("voyant"))
	voyant(r.position + Vector2(28.0, 26.5), 1.4, couleur("alarme"), panne and clignote())
	var haut := Rect2(r.end.x - 15.0, r.position.y + 2.5, 12.0, 11.0)
	var bas := Rect2(r.end.x - 15.0, r.position.y + 15.5, 12.0, 11.0)
	touche(haut, "@haut", regler_luminosite.bind(1), options)
	touche(bas, "@bas", regler_luminosite.bind(-1), options)
	c = Vector2(r.end.x - 21.0, r.position.y + 9.0)
	for i in 8:
		var d := Vector2.from_angle(TAU * i / 8.0)
		draw_line(c + d * 2.2, c + d * 3.4, couleur("texte"), 0.8)
	draw_circle(c, 1.5, couleur("texte"))
	voyant(Vector2(r.end.x - 26.0, r.position.y + 26.5), 1.4, Color("2850c8"), false)
	voyant(Vector2(r.end.x - 19.0, r.position.y + 26.5), 1.4, Color("d0b020"), false)
