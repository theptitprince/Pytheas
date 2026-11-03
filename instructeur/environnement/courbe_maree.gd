# ETDEL © 2026 — poste instructeur (J12, 0.22.0) : courbe de marée d'un port (message marees)
#
# Hauteurs publiées par le serveur (constantes harmoniques du paquet de la zone : il calcule, le poste trace), de
# MAREES_AVANT s avant à MAREES_APRES s après l'heure de l'exercice, au pas `pas` : hauteur en m au-dessus du zéro
# hydrographique du port, heures en UTC (début de l'exercice + heure de l'exercice). Repère vertical à l'heure de
# l'exercice, pleines et basses mers publiées (heure UTC et hauteur), coefficient de la pleine mer la plus proche.
# Aucune interpolation au-delà du tracé des segments entre les hauteurs publiées.
extends Control

const Habillage := preload("res://poste/habillage.gd")
const Unites := preload("res://socle/unites.gd")

const MARGE_GAUCHE := 34.0
const MARGE_DROITE := 8.0
const MARGE_HAUTE := 8.0
const MARGE_BASSE := 20.0
const COULEUR_COURBE := Color("4aaee3")
const COULEUR_MAINTENANT := Color("f0a020")

var marees := {}                        # forme canonique du message marees ({} : aucune)
var port := 0                           # rang du port montré
var heure := 0.0                        # s de l'exercice (dernier état)
var debut_unix := NAN                   # secondes Unix du début de l'exercice (NAN : heures en temps d'exercice)


func _ready() -> void:
	custom_minimum_size = Vector2(0.0, 190.0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Données du port montré : {nom, hauteurs (m), heures (s de l'exercice), extremes} ; {} sans courbe.
func donnees_port() -> Dictionary:
	var ports: Array = marees.get("ports", [])
	if port < 0 or port >= ports.size():
		return {}
	var p: Dictionary = ports[port]
	var hauteurs := PackedFloat64Array()
	var heures := PackedFloat64Array()
	for k in (p["hauteurs"] as Array).size():
		hauteurs.append(float(p["hauteurs"][k]) * 0.01)
		heures.append(float(marees["heure_debut"]) + k * float(marees["pas"]))
	return {"nom": p["nom"], "hauteurs": hauteurs, "heures": heures, "extremes": p.get("extremes", [])}


## Hauteur publiée à l'heure `t` (s de l'exercice), interpolée entre deux hauteurs voisines ; NAN hors de la courbe.
func hauteur_a(t: float) -> float:
	var d := donnees_port()
	if d.is_empty() or (d["heures"] as PackedFloat64Array).size() < 2:
		return NAN
	var heures: PackedFloat64Array = d["heures"]
	var hauteurs: PackedFloat64Array = d["hauteurs"]
	if t < heures[0] or t > heures[heures.size() - 1]:
		return NAN
	var k := mini(int((t - heures[0]) / float(marees["pas"])), heures.size() - 2)
	return lerpf(hauteurs[k], hauteurs[k + 1], (t - heures[k]) / (heures[k + 1] - heures[k]))


## Pleines et basses mers de la courbe : [{heure (s de l'exercice), hauteur (m), pleine}], dans l'ordre.
func extremes() -> Array:
	var d := donnees_port()
	return d.get("extremes", []) if not d.is_empty() else []


## Coefficient de la pleine mer publiée la plus proche de l'heure de l'exercice (NAN : aucun).
func coefficient() -> float:
	var meilleur := NAN
	var ecart := INF
	for c: Dictionary in marees.get("coefficients", []):
		if absf(float(c["heure"]) - heure) < ecart:
			ecart = absf(float(c["heure"]) - heure)
			meilleur = float(c["coefficient"])
	return meilleur


## Heure en clair (UTC si le début est connu) : « 12:47 » ; en temps de l'exercice sinon (« +02:47 »).
func texte_heure(t: float) -> String:
	if is_finite(debut_unix):
		var d := Time.get_datetime_dict_from_unix_time(floori(debut_unix + t + 30.0))
		return "%02d:%02d" % [d["hour"], d["minute"]]
	var minutes := roundi(t / 60.0)
	return "%s%02d:%02d" % ["−" if minutes < 0 else "+", absi(minutes) / 60, absi(minutes) % 60]


## Lignes des pleines et basses mers à venir et de la dernière passée : « PM 12:47 UTC · 7,14 m ».
func lignes_extremes() -> PackedStringArray:
	var lignes := PackedStringArray()
	var suffixe := " UTC" if is_finite(debut_unix) else ""
	for x: Dictionary in extremes():
		lignes.append("%s %s%s · %s m" % ["PM" if bool(x["pleine"]) else "BM", texte_heure(float(x["heure"])), suffixe,
				Unites.nombre(float(x["hauteur"]), 2)])
	return lignes


func _draw() -> void:
	var police := get_theme_default_font()
	var cadre := Rect2(MARGE_GAUCHE, MARGE_HAUTE, size.x - MARGE_GAUCHE - MARGE_DROITE,
			size.y - MARGE_HAUTE - MARGE_BASSE)
	draw_rect(Rect2(Vector2.ZERO, size), Habillage.CASE)
	draw_rect(cadre, Habillage.BORDURE, false, 1.0)
	var d := donnees_port()
	if d.is_empty() or (d["heures"] as PackedFloat64Array).size() < 2:
		return
	var heures: PackedFloat64Array = d["heures"]
	var hauteurs: PackedFloat64Array = d["hauteurs"]
	var t0 := heures[0]
	var t1 := heures[heures.size() - 1]
	var bas := floorf(minf(_min(hauteurs), 0.0))
	var haut := ceilf(_max(hauteurs) + 0.3)
	var vers_ecran := func(t: float, h: float) -> Vector2:
		return Vector2(cadre.position.x + cadre.size.x * (t - t0) / (t1 - t0),
				cadre.end.y - cadre.size.y * (h - bas) / maxf(haut - bas, 1e-6))
	# Graduations des hauteurs (chaque mètre, ou tous les deux au-delà de 8 m d'étendue).
	var pas_h := 1.0 if haut - bas <= 8.0 else 2.0
	var h := bas
	while h <= haut + 1e-6:
		var y: float = (vers_ecran.call(t0, h) as Vector2).y
		draw_line(Vector2(cadre.position.x, y), Vector2(cadre.end.x, y), Habillage.QUADRILLAGE, 1.0)
		draw_string(police, Vector2(2.0, y + 4.0), "%s m" % Unites.nombre(h, 0), HORIZONTAL_ALIGNMENT_LEFT, -1,
				Habillage.TAILLE_LEGENDE - 1, Habillage.TEXTE_ATTENUE)
		h += pas_h
	# Graduations des heures : toutes les 3 h, alignées sur l'heure ronde (UTC si le début est connu).
	var origine := debut_unix if is_finite(debut_unix) else 0.0
	var t := ceilf((origine + t0) / 10800.0) * 10800.0 - origine
	while t <= t1:
		var x: float = (vers_ecran.call(t, bas) as Vector2).x
		draw_line(Vector2(x, cadre.position.y), Vector2(x, cadre.end.y), Habillage.QUADRILLAGE, 1.0)
		var texte := texte_heure(t)
		var largeur := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE - 1).x
		draw_string(police, Vector2(x - largeur * 0.5, size.y - 5.0), texte, HORIZONTAL_ALIGNMENT_LEFT, -1,
				Habillage.TAILLE_LEGENDE - 1, Habillage.TEXTE_ATTENUE)
		t += 10800.0
	# Courbe.
	var points := PackedVector2Array()
	for k in heures.size():
		points.append(vers_ecran.call(heures[k], hauteurs[k]))
	draw_polyline(points, COULEUR_COURBE, 2.0, true)
	# Heure de l'exercice : repère et hauteur, écrite en haut ou en bas du cadre, où la courbe laisse la place.
	var occupes: Array[Rect2] = []
	var points_courbe := points
	if heure >= t0 and heure <= t1:
		var hauteur_maintenant := hauteur_a(heure)
		var x: float = (vers_ecran.call(heure, bas) as Vector2).x
		draw_line(Vector2(x, cadre.position.y), Vector2(x, cadre.end.y), COULEUR_MAINTENANT, 1.5)
		if is_finite(hauteur_maintenant):
			var p: Vector2 = vers_ecran.call(heure, hauteur_maintenant)
			draw_circle(p, 4.5, COULEUR_MAINTENANT)
			var texte := "%s · %s m" % [texte_heure(heure), Unites.nombre(hauteur_maintenant, 2)]
			var taille := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE)
			var gauche := x + 6.0 if x + 6.0 + taille.x < cadre.end.x else x - 6.0 - taille.x
			var ligne := cadre.position.y + 14.0
			for essai: float in [cadre.position.y + 14.0, cadre.end.y - 6.0]:
				var place := Rect2(gauche - 2.0, essai - taille.y, taille.x + 4.0, taille.y + 6.0)
				var libre := true
				for q in points_courbe:
					libre = libre and not place.has_point(q)
				if libre:
					ligne = essai
					break
			draw_string(police, Vector2(gauche, ligne), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE,
					COULEUR_MAINTENANT)
			occupes.append(Rect2(gauche, ligne - taille.y + 3.0, taille.x, taille.y))
	# Pleines et basses mers : point, et heure tant qu'elle ne chevauche pas une autre écriture.
	for x: Dictionary in extremes():
		var tx := float(x["heure"])
		if tx < t0 or tx > t1:
			continue
		var p: Vector2 = vers_ecran.call(tx, float(x["hauteur"]))
		draw_circle(p, 3.5, Habillage.TEXTE_FORT)
		var texte := "%s %s" % ["PM" if bool(x["pleine"]) else "BM", texte_heure(tx)]
		var taille := police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE - 1)
		var y_texte := p.y - 7.0 if bool(x["pleine"]) else p.y + 15.0
		var gauche := clampf(p.x - taille.x * 0.5, cadre.position.x, cadre.end.x - taille.x)
		var place := Rect2(gauche - 2.0, y_texte - taille.y + 3.0, taille.x + 4.0, taille.y)
		var libre := true
		for autre in occupes:
			libre = libre and not autre.intersects(place)
		if not libre:
			continue
		occupes.append(place)
		draw_string(police, Vector2(gauche, y_texte), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_LEGENDE - 1,
				Habillage.TEXTE)


static func _min(valeurs: PackedFloat64Array) -> float:
	var m := INF
	for v in valeurs:
		m = minf(m, v)
	return m


static func _max(valeurs: PackedFloat64Array) -> float:
	var m := -INF
	for v in valeurs:
		m = maxf(m, v)
	return m
