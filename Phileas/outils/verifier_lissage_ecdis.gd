# ETDEL © 2026 — outil hors jeu : contrôle du lissage du navire propre de l'ECDIS (poste/ecdis/lissage_ecdis.gd)
#
#   godot --headless --path phileas --script res://outils/verifier_lissage_ecdis.gd
#
# Vérité synthétique intégrée finement (RK4 au 1/600 s) ; états à 10 Hz, heure simulée = horloge (accélération 1) :
# position = vérité au dernier fix entier (GPS à 1 Hz), cap et ROT de la vérité à l'heure de l'état, SOG et COG tenus du
# dernier fix et rapportés au cap comme dans CapteursEcdis.etat_carte (u = SOG·cos(COG − cap), v = SOG·sin(COG − cap)).
# Chaîne réelle : LissageEcdis → Interpolateur (periode_etats 0,1 s) → poses à 60 images/s ; la même chaîne sans
# lissage (position reçue brute) sert de témoin. Mesures, après DEBUT s : plus grand écart image à image entre le pas
# dessiné et le pas de la vérité (saut, m) ; plus grand écart à la vérité prise à l'heure affichée (m) ; stoppé :
# déplacement total. Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const LissageEcdis := preload("res://poste/ecdis/lissage_ecdis.gd")

const NOEUD := 1852.0 / 3600.0
## m : départ au milieu du Lambert Manche (origine du plan, verifier_geo.gd) : n, e de l'ordre de 5·10⁵ m comme en jeu.
const ORIGINE := Vector2(500000.0, 500000.0)
## Pas de la vérité : 1/600 s, multiple commun des états (10 Hz) et des images (60 /s) : indices entiers partout.
const SOUS_PAS := 600
const IMAGES := 60
const ETATS := 10
const DUREE := 60
## s : mise en route de l'interpolateur et du premier fix écartée des mesures.
const DEBUT := 3.0
## m : pixel de la carte à la plus grande échelle de l'ECDIS (1:500, ECHELLES[0]) : 0,28 mm (CarteS57.TAILLE_PIXEL_M,
## pixel S-52) × 500 = 0,14 m.
const PIXEL_500 := 0.00028 * 500.0
## m : saut image à image toléré. ESTIME : un demi-pixel à 1:500, sous ce qui se voit à la plus grande échelle.
const SEUIL_SAUT := 0.5 * PIXEL_500
## m : écart à la vérité toléré. ESTIME : un pixel à 1:500 ; l'erreur attendue est celle de la prédiction sur 1 s
## (a·t²/2 = 0,025 m à 0,05 m/s²), recalée en 1 s.
const SEUIL_ECART := PIXEL_500


func _init() -> void:
	var cas := [
		{"nom": "route droite 15 kn", "u": func(_t: float) -> float: return 15.0 * NOEUD,
				"r": func(_t: float) -> float: return 0.0},
		{"nom": "giration 15 kn, 0,5 °/s", "u": func(_t: float) -> float: return 15.0 * NOEUD,
				"r": func(_t: float) -> float: return deg_to_rad(0.5)},
		{"nom": "vitesse +0,05 m/s², ROT en rampe 0 à 1 °/s", "u": func(t: float) -> float: return 3.0 + 0.05 * t,
				"r": func(t: float) -> float: return deg_to_rad(t / DUREE)},
		{"nom": "stoppé", "immobile": true, "u": func(_t: float) -> float: return 0.0,
				"r": func(_t: float) -> float: return 0.0},
		{"nom": "giration sur place 0,5 °/s", "immobile": true, "u": func(_t: float) -> float: return 0.0,
				"r": func(_t: float) -> float: return deg_to_rad(0.5)},
		# Arrêt net à 20 s ; SOG du GPS moyenné sur la seconde passée (7,7 m/s au fix de 20 s), position figée ensuite :
		# plus aucun fix nouveau, le dessin doit rejoindre la position reçue (fix par vitesses nulles reçues).
		{"nom": "arrêt net, position figée", "fige": 20.0, "moyenne": true,
				"u": func(t: float) -> float: return 15.0 * NOEUD if t < 20.0 else 0.0,
				"r": func(_t: float) -> float: return 0.0},
		# Position du GPS figée à 20 s, SOG tenue à 15 kn (source défaillante) : fix par attente (RECALAGE_MAX) ; le
		# dessin reste à distance bornée de la position reçue au lieu d'extrapoler sans fin.
		{"nom": "position GPS figée, SOG tenue", "gps_fige": 20, "u": func(_t: float) -> float: return 15.0 * NOEUD,
				"r": func(_t: float) -> float: return 0.0},
	]
	var juste := _pause()
	for c: Dictionary in cas:
		juste = _jouer(c) and juste
	print("verifier_lissage_ecdis : seuils saut %.3f m, écart %.3f m ; %s" % [SEUIL_SAUT, SEUIL_ECART,
			"conforme" if juste else "ECHEC"])
	quit(0 if juste else 1)


func _jouer(c: Dictionary) -> bool:
	var fu: Callable = c["u"]
	var fr: Callable = c["r"]
	# Vérité : (n, e, ψ) intégrés au RK4, v = 0.
	var total := DUREE * SOUS_PAS
	var dt := 1.0 / SOUS_PAS
	var vn := PackedFloat64Array()
	var ve := PackedFloat64Array()
	var vpsi := PackedFloat64Array()
	# Doubles (PackedFloat64Array) : un Vector3, en simple précision, arrondirait n, e à 0,03-0,06 m près.
	var y := PackedFloat64Array([ORIGINE.x, ORIGINE.y, deg_to_rad(30.0)])
	for i in total + 1:
		vn.append(y[0])
		ve.append(y[1])
		vpsi.append(y[2])
		var t := i * dt
		var k1 := _derivee(fu, fr, t, y)
		var k2 := _derivee(fu, fr, t + 0.5 * dt, _plus(y, k1, 0.5 * dt))
		var k3 := _derivee(fu, fr, t + 0.5 * dt, _plus(y, k2, 0.5 * dt))
		var k4 := _derivee(fu, fr, t + dt, _plus(y, k3, dt))
		for q in 3:
			y[q] += dt / 6.0 * (k1[q] + 2.0 * k2[q] + 2.0 * k3[q] + k4[q])
	var lissage := LissageEcdis.new()
	var lisse := Interpolateur.new()
	var brut := Interpolateur.new()
	lisse.periode_etats = 1.0 / ETATS
	brut.periode_etats = 1.0 / ETATS
	var j := 0
	var mesures := {"lisse": [0.0, 0.0, 0.0], "brut": [0.0, 0.0, 0.0]}   # saut, écart, déplacement
	var avant := {}
	var depart := {}
	var fin_ecart := 0.0
	for k in DUREE * IMAGES + 1:
		var horloge := float(k) / IMAGES
		while j <= DUREE * ETATS and j * (IMAGES / ETATS) <= k:
			var heure := float(j) / ETATS
			var i_etat := j * (SOUS_PAS / ETATS)
			var seconde := j / ETATS
			var i_fix := mini(seconde, int(c.get("gps_fige", DUREE))) * SOUS_PAS
			var sog: float = fu.call(float(seconde))
			var cog := vpsi[i_fix]
			if c.get("moyenne", false) and seconde > 0:
				var d := Vector2(vn[i_fix] - vn[i_fix - SOUS_PAS], ve[i_fix] - ve[i_fix - SOUS_PAS])
				sog = d.length()
				cog = d.angle() if sog > 0.0 else cog
			var recu := Protocole.EtatNavire.new()
			recu.n = vn[i_fix]
			recu.e = ve[i_fix]
			recu.cap_grille = fposmod(vpsi[i_etat], TAU)
			recu.u = sog * cos(cog - vpsi[i_etat])
			recu.v = sog * sin(cog - vpsi[i_etat])
			recu.r = fr.call(heure)
			var p := lissage.lisser(recu.n, recu.e, recu.cap_grille, recu.u, recu.v, recu.r, heure)
			var dessin := Protocole.EtatNavire.new()
			dessin.n = p[0]
			dessin.e = p[1]
			dessin.cap_grille = recu.cap_grille
			dessin.u = recu.u
			dessin.v = recu.v
			dessin.r = recu.r
			lisse.ajouter(dessin, heure, false, 1.0, heure)
			brut.ajouter(recu, heure, false, 1.0, heure)
			j += 1
		for genre: String in ["lisse", "brut"]:
			var interp: Interpolateur = lisse if genre == "lisse" else brut
			var pose := interp.pose(horloge)
			var h := interp.heure_affichee()
			var dessine := Vector2(pose.n - ORIGINE.x, pose.e - ORIGINE.y)   # relatif, en double avant arrondi
			var vrai := _verite(vn, ve, h)
			if horloge >= DEBUT:
				var m: Array = mesures[genre]
				if avant.has(genre):
					var pas_dessine: Vector2 = dessine - avant[genre][0]
					var pas_vrai: Vector2 = vrai - avant[genre][1]
					m[0] = maxf(m[0], (pas_dessine - pas_vrai).length())
				m[1] = maxf(m[1], (dessine - vrai).length())
				if not depart.has(genre):
					depart[genre] = dessine
				m[2] = maxf(m[2], (dessine - depart[genre]).length())
				if genre == "lisse" and c.has("fige") and h >= float(c["fige"]) + 7.0:
					fin_ecart = maxf(fin_ecart, (dessine - vrai).length())
				if genre == "lisse" and c.has("gps_fige") and h >= float(c["gps_fige"]) + 3.0:
					var recue := Vector2(vn[int(c["gps_fige"]) * SOUS_PAS] - ORIGINE.x, ve[int(c["gps_fige"]) * SOUS_PAS] - ORIGINE.y)
					fin_ecart = maxf(fin_ecart, (dessine - recue).length())
			avant[genre] = [dessine, vrai]
	var l: Array = mesures["lisse"]
	var b: Array = mesures["brut"]
	var bon := true
	var verdict := ""
	if c.get("immobile", false):
		bon = l[2] < 1e-9
		verdict = "déplacement dessiné %.5f m (brut %.5f m)" % [l[2], b[2]]
	elif c.has("gps_fige"):
		var borne := 2.0 * LissageEcdis.RECALAGE_MAX * float(fu.call(0.0))
		bon = fin_ecart < borne
		verdict = "écart à la position reçue figée %.2f m (borne 2·RECALAGE_MAX·SOG = %.2f m)" % [fin_ecart, borne]
	elif c.has("fige"):
		bon = fin_ecart < SEUIL_ECART
		verdict = "dépassement %.2f m, écart après %.0f s %.5f m" % [l[1], float(c["fige"]) + 7.0, fin_ecart]
	else:
		bon = l[0] < SEUIL_SAUT and l[1] < SEUIL_ECART and b[0] > SEUIL_SAUT
		verdict = "lissé : saut %.5f m, écart %.5f m ; brut : saut %.3f m, écart %.3f m" % [l[0], l[1], b[0], b[1]]
	print("verifier_lissage_ecdis : %-45s %s ; %s" % [c["nom"], verdict, "conforme" if bon else "ECHEC"])
	return bon


## Pause : navire déplacé de 30 m sans que l'heure avance : pris tel quel, sans recalage (qui ne pourrait courir).
static func _pause() -> bool:
	var l := LissageEcdis.new()
	l.lisser(1000.0, 0.0, 0.0, 5.0, 0.0, 0.0, 10.0)
	var avant := l.lisser(1000.0, 0.0, 0.0, 5.0, 0.0, 0.0, 10.5)
	var apres := l.lisser(1030.0, 0.0, 0.0, 5.0, 0.0, 0.0, 10.5)
	var bon := absf(avant[0] - 1002.5) < 1e-9 and absf(apres[0] - 1030.0) < 1e-9 and absf(apres[1]) < 1e-9
	print("verifier_lissage_ecdis : %-45s avant %.3f m, après %.3f m (attendu 1002.500, 1030.000) ; %s" % [
			"navire déplacé en pause", avant[0], apres[0], "conforme" if bon else "ECHEC"])
	return bon


static func _derivee(fu: Callable, fr: Callable, t: float, y: PackedFloat64Array) -> PackedFloat64Array:
	var u: float = fu.call(t)
	return PackedFloat64Array([u * cos(y[2]), u * sin(y[2]), fr.call(t)])


static func _plus(y: PackedFloat64Array, k: PackedFloat64Array, h: float) -> PackedFloat64Array:
	return PackedFloat64Array([y[0] + h * k[0], y[1] + h * k[1], y[2] + h * k[2]])


## Vérité à l'heure h, relative à ORIGINE (interpolée sur le pas de 1/600 s : flèche d'une corde de 1/600 s sous 1e-7 m ici).
static func _verite(vn: PackedFloat64Array, ve: PackedFloat64Array, h: float) -> Vector2:
	var x := clampf(h * SOUS_PAS, 0.0, vn.size() - 1.0)
	var i := mini(floori(x), vn.size() - 2)
	var f := x - i
	return Vector2(lerpf(vn[i], vn[i + 1], f) - ORIGINE.x, lerpf(ve[i], ve[i + 1], f) - ORIGINE.y)
