# ETDEL © 2026 — gabarits des navires 3D : pétrolier VLCC, roulier à passagers classe E-Flexer, ferry de 100 m
#
# Un gabarit construit un navire dans l'atelier (atelier.gd) à l'échelle de sa description (Lpp, B, d) et de sa
# passerelle (navire.toml [postes_de_vue] et [silhouette], message navires) : la timonerie tombe sur les yeux de
# l'officier, les ailerons sur les feux de côté, les plages avant et arrière à la hauteur de leurs postes. Toutes les
# autres formes et proportions sont ESTIME, d'après la disposition générale publiée de navires réels de chaque type
# (sources et méthode : docs/recherches/j8_navires_3d.md) ; elles sont écrites en fractions des dimensions du navire
# pour qu'un gabarit s'adapte à un navire voisin (maquette, sister-ship).
#
# Repère navire de tout ce fichier : x avant depuis le milieu de Lpp, y tribord, z haut depuis la flottaison.
extends RefCounted

const Atelier := preload("res://navires3d/atelier.gd")
const Coque := preload("res://navires3d/coque.gd")
const Protocole := preload("res://reseau/protocole.gd")
const Livree := preload("res://navires3d/livree.gd")

const PETROLIER := "petrolier_vlcc"
const FERRY_EFLEXER := "ferry_eflexer"
const FERRY_100M := "ferry_hiroshima"
const GABARITS: Array[String] = [PETROLIER, FERRY_EFLEXER, FERRY_100M]

## Inclinaison des vitres de façade de la timonerie (haut vers l'avant) : 15°, comme la timonerie intérieure de la
## passerelle 3D (passerelle_3d.gd, INCLINAISON_VITRES).
const INCLINAISON_VITRES := 0.2617993877991494
const HAUTEUR_YEUX := 1.8              # m au-dessus du plancher (OMI MSC/Circ.982, comme passerelle_3d.gd)
const ORANGE_SOLAS := Color(0.96, 0.42, 0.07)     # embarcations de sauvetage (couleur très visible, SOLAS III/LSA)
const BLANC := Color(0.93, 0.93, 0.9)
const GRIS := Color(0.55, 0.56, 0.55)
const NOIR := Color(0.07, 0.07, 0.07)
const ACIER := Color(0.42, 0.44, 0.45)


## Chantier : tout ce qu'un gabarit produit, outre la géométrie de l'atelier.
class Chantier:
	var a: Atelier
	var coque: Coque
	var p: Protocole.Passerelle
	var livree: Livree
	var description: Protocole.DescriptionNavire
	var sans_timonerie := false
	var sans_ailerons := false
	var interieur := false                     # timonerie vue du dedans : faces intérieures, plafond, montants
	var niveau := 1
	var livet := PackedVector3Array()
	var etiquettes: Array[Dictionary] = []     # {texte, x, y, z, nx, ny, hauteur, couleur}
	var marques: Array[Dictionary] = []        # logos : {x, y, z, nx, ny, taille}
	var mats: Array[Dictionary] = []           # {x, y, bas, haut}
	var volumes: Array[Dictionary] = []        # appuis : {x0, x1, y0, y1, haut}
	var projecteurs: Array[Vector3] = []       # éclairage des ponts (feu « ponts »)
	var timonerie := {}                        # {x_avant, x_arriere, plancher, plafond, toit, demi_largeur}

	## Hauteur (m au-dessus de la flottaison) de la surface la plus haute sous le point (x, y, z) : pont, toit d'un
	## volume ; −INF hors du navire.
	func surface_sous(x: float, y: float, z: float) -> float:
		var haut := -INF
		if absf(y) <= coque.demi_largeur(x, coque.hauteur_pont(x)) + 0.05 and x > coque.x_ar and x < coque.x_av:
			haut = coque.hauteur_pont(x)
		for vol: Dictionary in volumes:
			var sommet: float = vol["haut"]
			if x >= float(vol["x0"]) and x <= float(vol["x1"]) and y >= float(vol["y0"]) and y <= float(vol["y1"]) \
					and sommet <= z + 0.01 and sommet > haut:
				haut = sommet
		return haut

	func appui(x0: float, x1: float, demi: float, haut: float) -> void:
		volumes.append({"x0": minf(x0, x1), "x1": maxf(x0, x1), "y0": -demi, "y1": demi, "haut": haut})


static func chantier(atelier: Atelier, coque: Coque, p: Protocole.Passerelle, livree: Livree,
		description: Protocole.DescriptionNavire) -> Chantier:
	var c := Chantier.new()
	c.a = atelier
	c.coque = coque
	c.p = p
	c.livree = livree
	c.description = description
	return c


# --- Formes de coque (ESTIME, voir l'en-tête) -------------------------------------------------------------------

## Forme de coque d'un gabarit à l'échelle de la description : dictionnaire pour Coque.new().
static func forme(gabarit: String, d: Protocole.DescriptionNavire, p: Protocole.Passerelle) -> Dictionary:
	var L := p.L_OA
	var Lpp := d.Lpp
	var B := d.B
	var T := d.d
	var fb := p.franc_bord
	var av := 0.5 * L
	var ar := -0.5 * L
	var pp_av := 0.5 * Lpp              # perpendiculaire avant
	var pp_ar := -0.5 * Lpp
	var f := {"L_OA": L, "Lpp": Lpp, "B": B, "T": T, "franc_bord": fb, "x_ar": ar, "x_av": av}
	var H := T + fb                     # creux au livet, depuis la quille
	match gabarit:
		PETROLIER:
			# VLCC : bouchain de 3,5 m pour 58 m (ordre de grandeur des VLCC, C_B 0,81), long corps parallèle, avant
			# plein à lignes d'eau elliptiques, gros bulbe ; arrière à voûte au-dessus d'un étambot (une hélice) ;
			# gaillard et dunette d'un niveau.
			f.merge({"rayon_bouchain": 0.06 * B, "x_epaule_av": 0.17 * Lpp, "x_epaule_ar": -0.25 * Lpp,
					"p_av_bas": 2.0, "p_av_haut": 2.6, "q_av": 0.5, "p_ar": 1.6,
					"tableau_haut": 0.62, "tableau_bas": 0.03, "h_tableau": T + 1.2,
					"etrave": PackedVector2Array([Vector2(0.0, pp_av - 0.04 * Lpp),
						Vector2(0.2 * T, pp_av - 0.025 * Lpp),
						Vector2(0.55 * T, pp_av - 0.012 * Lpp), Vector2(0.85 * T, pp_av - 0.008 * Lpp),
						Vector2(T, pp_av + 0.009 * Lpp), Vector2(H + 2.8, av)]),
					"profil_arriere": PackedVector2Array([Vector2(0.0, pp_ar + 0.047 * Lpp),
						Vector2(0.1 * T, pp_ar + 0.025 * Lpp), Vector2(0.3 * T, pp_ar + 0.01 * Lpp),
						Vector2(0.6 * T, pp_ar + 0.003 * Lpp), Vector2(0.85 * T, pp_ar - 0.004 * Lpp),
						Vector2(T + 1.2, ar + 0.008 * L), Vector2(H + 2.8, ar)]),
					"bulbe": {"x_base": pp_av - 0.03 * Lpp, "x_nez": pp_av + 0.016 * Lpp, "h_centre": 0.46 * T,
						"demi_hauteur": 0.36 * T, "demi_largeur": 0.085 * B}})
			# Gaillard et dunette : pont au niveau des plages de manœuvre (navire.toml), sinon un niveau de 2,8 m.
			var gaillard_dh := 2.8
			if not is_nan(p.plage_avant_hauteur):
				gaillard_dh = maxf(p.plage_avant_hauteur - HAUTEUR_YEUX - fb, 0.0)
			var dunette_dh := 2.8
			if not is_nan(p.plage_arriere_hauteur):
				dunette_dh = maxf(p.plage_arriere_hauteur - HAUTEUR_YEUX - fb, 0.0)
			f["gaillard"] = {"x": av - 0.095 * L, "dh": gaillard_dh}
			f["dunette"] = {"x": ar + 0.095 * L, "dh": dunette_dh}
		_:
			# Roulier à passagers : avant fin à fort dévers, bulbe, bouchain vif ; arrière à tableau large et
			# légèrement immergé (lignes d'arbres d'un bi-hélice).
			var e_flexer := gabarit == FERRY_EFLEXER
			var tonture := 0.012 * L
			var x_tonture := av - 0.06 * L
			if not is_nan(p.plage_avant_x):
				x_tonture = maxf(p.plage_avant_x, x_tonture)
			f.merge({"rayon_bouchain": 0.065 * B, "x_epaule_av": 0.07 * Lpp, "x_epaule_ar": -0.17 * Lpp,
					"p_av_bas": 1.55, "p_av_haut": 3.2 if e_flexer else 2.8, "q_av": 1.0, "p_ar": 2.2,
					"tableau_haut": 0.93, "tableau_bas": 0.3, "h_tableau": T - 0.09 * T,
					"etrave": PackedVector2Array([Vector2(0.0, pp_av - 0.065 * Lpp),
						Vector2(0.2 * T, pp_av - 0.025 * Lpp),
						Vector2(0.72 * T, pp_av - 0.004 * Lpp), Vector2(T, pp_av + 0.003 * Lpp),
						Vector2(T + 0.35 * fb, pp_av + 0.018 * Lpp), Vector2(H + tonture, av)]),
					"profil_arriere": PackedVector2Array([Vector2(0.0, pp_ar + 0.065 * Lpp),
						Vector2(0.4 * T, pp_ar + 0.015 * Lpp), Vector2(0.8 * T, ar + 0.014 * L),
						Vector2(0.91 * T, ar + 0.004 * L), Vector2(H, ar)]),
					"bulbe": {"x_base": pp_av - 0.045 * Lpp, "x_nez": pp_av + 0.022 * Lpp, "h_centre": 0.45 * T,
						"demi_hauteur": 0.42 * T, "demi_largeur": 0.075 * B},
					"tonture_av": tonture, "x_tonture_av": x_tonture})
	return f


## Livet arrondi aux deux bouts des rangées (points tribord) espacés d'au moins `pas` m, entre x0 et x1.
static func points_livet(c: Chantier, x0: float, x1: float, pas: float, retrait := 0.15) -> Array:
	var points := []
	var dernier := -INF
	for q in c.livet:
		if q.x < x0 or q.x > x1:
			continue
		if q.x - dernier < pas:
			continue
		points.append(Vector3(q.x, maxf(q.y - retrait, 0.0), q.z))
		dernier = q.x
	return points


## Ordonnée y ramenée à l'intérieur du livet à l'abscisse x (marge en m) : apparaux de pont sur l'avant effilé.
static func y_dans(c: Chantier, x: float, y: float, marge := 1.2) -> float:
	var hb := c.coque.demi_largeur(x, c.coque.hauteur_pont(x) - 0.05)
	return signf(y) * minf(absf(y), maxf(hb - marge, 0.0))


static func miroir(points: Array) -> Array:
	var r := []
	for q: Vector3 in points:
		r.append(Vector3(q.x, -q.y, q.z))
	return r


# --- Superstructures --------------------------------------------------------------------------------------------

## Étage de superstructure : murs à fenêtres (facade) de z0 à z1 sur le contour (x, y), toit (couleur du toit) et
## corniche (liseré du pont qui déborde de 0,25 m). Sortes de fenêtres : facade.gdshader. `fenetres_x` borne les
## fenêtres des murs de côté ; base, pas : hauteur de référence et hauteur des ponts (fenêtres par pont).
static func etage(c: Chantier, contour: PackedVector2Array, z0: float, z1: float, sorte_cote: int, sorte_face: int,
		couleur: Color, base: float, pas: float, fenetres_x := Vector2(-INF, INF), corniche := true) -> void:
	var a := c.a
	a.regler(couleur, "facade", Atelier.DETAIL_TOUJOURS)
	var sens := Atelier._sens(contour)
	var x_min := INF
	var x_max := -INF
	var y_max := 0.0
	for q in contour:
		x_min = minf(x_min, q.x)
		x_max = maxf(x_max, q.x)
		y_max = maxf(y_max, absf(q.y))
	var fx0 := maxf(x_min, fenetres_x.x)
	var fx1 := minf(x_max, fenetres_x.y)
	var n := contour.size()
	for i in n:
		var q0 := contour[i]
		var q1 := contour[(i + 1) % n]
		var arete := q1 - q0
		if arete.length() < 1e-4:
			continue
		var normale := Vector2(arete.y, -arete.x).normalized() * sens
		var cote := absf(normale.y) > absf(normale.x)
		var sorte := sorte_cote if cote else sorte_face
		a.couleur = Color(couleur.r, couleur.g, couleur.b, sorte / 10.0)
		a.uv = Vector2(pas, base)
		# Étendue des fenêtres dans la coordonnée horizontale du shader : Z local (= −x) ou X local (= y).
		a.uv2 = Vector2(-fx1, -fx0) if cote else Vector2(-y_max + 1.0, y_max - 1.0)
		if cote and fx1 <= fx0:
			a.couleur.a = 0.0
		a.quad(Atelier.p(q0.x, q0.y, z0), Atelier.p(q1.x, q1.y, z0), Atelier.p(q1.x, q1.y, z1),
				Atelier.p(q0.x, q0.y, z1), Atelier.v(normale.x, normale.y, 0.0))
	a.uv = Vector2.ZERO
	a.uv2 = Vector2.ZERO
	a.regler(c.livree.toit, "peinture", Atelier.DETAIL_TOUJOURS)
	a.plancher(contour, z1)
	if corniche:
		var debord := Geometry2D.offset_polygon(contour, 0.25)
		if not debord.is_empty():
			a.regler(couleur.darkened(0.06), "peinture", Atelier.DETAIL_TOUJOURS)
			a.prisme(debord[0], z1 - 0.22, z1 + 0.02, false, true)
	c.volumes.append({"x0": x_min, "x1": x_max, "y0": -y_max, "y1": y_max, "haut": z1})


## Timonerie vue du dehors : plancher à hauteur d'œil − 1,80 m, allège à 1,0 m, vitres de 1,45 m inclinées de 15° vers
## l'avant, toit à 2,8 m avec visière ; façade à x + 1,2 m et fond à x − 5,0 m, comme la timonerie intérieure de la
## passerelle 3D (choix d'affichage, mêmes dimensions pour que l'une remplace l'autre) ; ailerons ouverts jusqu'aux
## feux de côté (y_aileron + 0,6 m), pavois de 1,1 m. `interieur` : faces intérieures en plus (_coque_timonerie) ;
## `sans_timonerie` : volume vitré omis, toit compris ; `sans_ailerons` : ailerons omis.
static func timonerie(c: Chantier, demi: float, couleur: Color) -> void:
	var p := c.p
	var a := c.a
	var plancher := p.hauteur_oeil - HAUTEUR_YEUX
	var allege := plancher + 1.0
	var linteau := plancher + 2.45
	var toit := plancher + 2.8
	var x_av := p.x + 1.2
	var x_ar := p.x - 5.0
	var recul := tan(INCLINAISON_VITRES) * (linteau - allege)
	c.timonerie = {"x_avant": x_av, "x_arriere": x_ar, "plancher": plancher, "plafond": plancher + 2.65,
			"toit": toit, "demi_largeur": demi}
	c.appui(x_ar - 0.3, x_av + recul + 0.6, demi + 0.3, toit + 0.2)
	if not c.sans_timonerie:
		var vitre := Color(couleur.r, couleur.g, couleur.b, 0.3)
		var plein := Color(couleur.r, couleur.g, couleur.b, 0.0)
		a.regler(plein, "facade")
		a.uv = Vector2(3.0, plancher)
		# Façade : bas plein, vitres inclinées, bandeau.
		a.uv2 = Vector2(-demi + 0.4, demi - 0.4)
		a.quad(Atelier.p(x_av, -demi, plancher), Atelier.p(x_av, demi, plancher), Atelier.p(x_av, demi, allege),
				Atelier.p(x_av, -demi, allege), Atelier.v(1.0, 0.0, 0.0))
		a.couleur = vitre
		a.quad(Atelier.p(x_av, -demi, allege), Atelier.p(x_av, demi, allege),
				Atelier.p(x_av + recul, demi, linteau), Atelier.p(x_av + recul, -demi, linteau),
				Atelier.v(cos(INCLINAISON_VITRES), 0.0, -sin(INCLINAISON_VITRES)))
		a.couleur = plein
		a.quad(Atelier.p(x_av + recul, -demi, linteau), Atelier.p(x_av + recul, demi, linteau),
				Atelier.p(x_av + recul, demi, toit), Atelier.p(x_av + recul, -demi, toit), Atelier.v(1.0, 0.0, 0.0))
		# Fond vitré.
		a.couleur = vitre
		a.quad(Atelier.p(x_ar, -demi, plancher), Atelier.p(x_ar, demi, plancher), Atelier.p(x_ar, demi, toit),
				Atelier.p(x_ar, -demi, toit), Atelier.v(-1.0, 0.0, 0.0))
		# Côtés vitrés (polygone qui suit l'inclinaison de la façade).
		var profil := PackedVector2Array([Vector2(x_ar, plancher), Vector2(x_av, plancher), Vector2(x_av, allege),
				Vector2(x_av + recul, linteau), Vector2(x_av + recul, toit), Vector2(x_ar, toit)])
		a.uv2 = Vector2(-(x_av - 0.3), -(x_ar + 0.3))
		var triangles := Geometry2D.triangulate_polygon(profil)
		for cote: float in [-1.0, 1.0]:
			for k in range(0, triangles.size(), 3):
				var t0 := profil[triangles[k]]
				var t1 := profil[triangles[k + 1]]
				var t2 := profil[triangles[k + 2]]
				a.tri(Atelier.p(t0.x, cote * demi, t0.y), Atelier.p(t1.x, cote * demi, t1.y),
						Atelier.p(t2.x, cote * demi, t2.y), Atelier.v(0.0, cote, 0.0))
		a.uv = Vector2.ZERO
		a.uv2 = Vector2.ZERO
		# Toit et visière, garde-corps du toit (passerelle supérieure).
		a.regler(couleur, "peinture")
		a.boite(Vector3(0.5 * (x_ar - 0.3 + x_av + recul + 0.7), 0.0, toit + 0.12),
				Vector3(x_av + recul + 0.7 - x_ar + 0.3, 2.0 * demi + 0.6, 0.25))
		a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
		var y := demi + 0.1
		a.garde_corps([Vector3(x_ar, -y, toit + 0.25), Vector3(x_av + recul + 0.5, -y, toit + 0.25),
				Vector3(x_av + recul + 0.5, y, toit + 0.25), Vector3(x_ar, y, toit + 0.25)], 1.0, 1.8)
		if c.interieur:
			_coque_timonerie(c, demi, plancher, allege, linteau, x_av, x_ar, recul)
	if c.sans_ailerons:
		return
	# Ailerons : du flanc de la timonerie au feu de côté, ouverts, pavois blanc, main courante.
	var bout := p.y_aileron + 0.6
	var x0 := p.x - 1.6
	var x1 := x_av
	for cote: float in [-1.0, 1.0]:
		var milieu := cote * 0.5 * (demi + bout)
		var largeur := bout - demi
		a.regler(couleur, "peinture")
		a.boite(Vector3(0.5 * (x0 + x1), milieu, plancher - 0.15), Vector3(x1 - x0, largeur, 0.3))
		a.regler(couleur, "facade")
		a.boite(Vector3(x1, milieu, plancher + 0.55), Vector3(0.1, largeur, 1.1))
		a.boite(Vector3(x0, milieu, plancher + 0.55), Vector3(0.1, largeur, 1.1))
		a.boite(Vector3(0.5 * (x0 + x1), cote * bout, plancher + 0.55), Vector3(x1 - x0, 0.1, 1.1))
		a.regler(Color(0.45, 0.32, 0.2), "peinture", Atelier.DETAIL_FIN)
		a.boite(Vector3(0.5 * (x0 + x1), cote * bout, plancher + 1.12), Vector3(x1 - x0 + 0.1, 0.2, 0.06))
		# Consoles sous l'aileron, du bout au flanc de la superstructure.
		a.regler(couleur.darkened(0.1), "peinture", Atelier.DETAIL_MOYEN)
		for x: float in [x0 + 0.3, x1 - 0.3]:
			a.barre(Vector3(x, cote * (bout - 0.3), plancher - 0.3), Vector3(x, cote * demi, plancher - 3.0), 0.25)
		c.volumes.append({"x0": x0, "x1": x1, "y0": minf(cote * demi, cote * bout),
				"y1": maxf(cote * demi, cote * bout),
				"haut": plancher + 1.1})


## Timonerie vue de l'intérieur (navire joué) : les murs du dehors n'ont qu'une face, tournée vers l'extérieur, et
## disparaissent vus du dedans ; on ajoute leurs faces intérieures sous l'allège et au-dessus du linteau, le plafond
## sombre (pas d'éblouissement la nuit) à 2,65 m, le plancher, et les montants des vitres (vrais secteurs aveugles :
## 9 cm tous les 1,6 m environ, nombre impair de vitres de façade pour qu'une vitre, pas un montant, soit dans l'axe ;
## ESTIME, comme la timonerie de J12a). Les vitres sont des ouvertures : le monde est vu sans reflet. Mobilier
## (pupitres, sièges) : à la vue 3D.
static func _coque_timonerie(c: Chantier, demi: float, plancher: float, allege: float, linteau: float, x_av: float,
		x_ar: float, recul: float) -> void:
	var a := c.a
	var plafond := plancher + 2.65
	var e := 0.12                                # épaisseur des murs
	var murs := Color(0.62, 0.63, 0.62)
	var montant := Color(0.12, 0.13, 0.14)
	var dedans_av := x_av - e
	var dedans_ar := x_ar + e
	var dl := demi - e
	a.regler(murs, "peinture")
	# Façade : sous l'allège (verticale), au-dessus du linteau (en retrait de l'inclinaison).
	a.quad(Atelier.p(dedans_av, -dl, plancher), Atelier.p(dedans_av, dl, plancher), Atelier.p(dedans_av, dl, allege),
			Atelier.p(dedans_av, -dl, allege), Atelier.v(-1.0, 0.0, 0.0))
	a.quad(Atelier.p(dedans_av + recul, -dl, linteau), Atelier.p(dedans_av + recul, dl, linteau),
			Atelier.p(dedans_av + recul, dl, plafond), Atelier.p(dedans_av + recul, -dl, plafond),
			Atelier.v(-1.0, 0.0, 0.0))
	# Fond et côtés : sous l'allège et au-dessus du linteau.
	for bande: Vector2 in [Vector2(plancher, allege), Vector2(linteau, plafond)]:
		a.quad(Atelier.p(dedans_ar, -dl, bande.x), Atelier.p(dedans_ar, dl, bande.x), Atelier.p(dedans_ar, dl, bande.y),
				Atelier.p(dedans_ar, -dl, bande.y), Atelier.v(1.0, 0.0, 0.0))
		var avant := dedans_av if bande.x < allege else dedans_av + recul
		for cote: float in [-1.0, 1.0]:
			a.quad(Atelier.p(dedans_ar, cote * dl, bande.x), Atelier.p(avant, cote * dl, bande.x),
					Atelier.p(avant, cote * dl, bande.y), Atelier.p(dedans_ar, cote * dl, bande.y),
					Atelier.v(0.0, -cote, 0.0))
	# Plafond et plancher.
	a.regler(Color(0.16, 0.17, 0.18), "peinture")
	a.quad(Atelier.p(dedans_ar, -dl, plafond), Atelier.p(dedans_av + recul, -dl, plafond),
			Atelier.p(dedans_av + recul, dl, plafond), Atelier.p(dedans_ar, dl, plafond), Vector3.DOWN)
	a.regler(Color(0.09, 0.1, 0.11), "peinture")
	a.quad(Atelier.p(dedans_ar, -dl, plancher + 0.01), Atelier.p(dedans_av, -dl, plancher + 0.01),
			Atelier.p(dedans_av, dl, plancher + 0.01), Atelier.p(dedans_ar, dl, plancher + 0.01), Vector3.UP)
	# Montants de façade (inclinés comme les vitres), des côtés et du fond.
	a.regler(montant, "peinture")
	var hauteur_vitre := (linteau - allege) / cos(INCLINAISON_VITRES)
	var nombre := maxi(roundi(2.0 * demi / 1.6), 3)
	if nombre % 2 == 0:
		nombre += 1
	for k in nombre + 1:
		var y := -demi + 2.0 * demi * k / nombre
		a.boite(Vector3(x_av + 0.5 * recul - 0.06, y, 0.5 * (allege + linteau)), Vector3(0.12, 0.09, hauteur_vitre),
				0.0, -INCLINAISON_VITRES)
	var nombre_cote := maxi(roundi((x_av - x_ar) / 1.6), 2)
	for cote: float in [-1.0, 1.0]:
		for k in range(1, nombre_cote):
			var x := x_ar + (x_av - x_ar) * k / nombre_cote
			a.boite(Vector3(x, cote * (demi - 0.06), 0.5 * (allege + linteau)), Vector3(0.09, 0.12, linteau - allege))
	for k in range(1, nombre):
		var y := -demi + 2.0 * demi * k / nombre
		a.boite(Vector3(x_ar + 0.06, y, 0.5 * (allege + linteau)), Vector3(0.12, 0.09, linteau - allege))


## Cheminée : section en super-ellipse (longueur selon x, demi-largeur), inclinée vers l'arrière de `quete` (rad),
## couleur de cheminée, bande de compagnie (avec le logo des deux bords) et haut noir ; tuyaux d'échappement.
static func cheminee(c: Chantier, x_centre: float, y_centre: float, longueur: float, demi: float, z0: float,
		z1: float, quete := 0.12, tuyaux := 3, logo := true) -> void:
	var a := c.a
	var l := c.livree
	var contour := PackedVector2Array()
	var n := maxi(roundi(28 * a.finesse), 12)
	for i in n:
		var t := TAU * i / n
		var cx := cos(t)
		var sy := sin(t)
		var ex := 4.0
		# Avant arrondi (x > 0), arrière plus carré (silhouette usuelle des cheminées de navires de commerce).
		var px := signf(cx) * pow(absf(cx), 2.0 / (ex if cx < 0.0 else 2.4)) * 0.5 * longueur
		var py := signf(sy) * pow(absf(sy), 2.0 / ex) * demi
		contour.append(Vector2(px, py))
	var hauteur := z1 - z0
	var bandes := [[z0, z0 + 0.58 * hauteur, l.cheminee], [z0 + 0.58 * hauteur, z0 + 0.84 * hauteur, l.cheminee_bande],
			[z0 + 0.84 * hauteur, z1, l.cheminee_haut]]
	for bande: Array in bandes:
		var b0: float = bande[0]
		var b1: float = bande[1]
		a.regler(bande[2], "peinture")
		for i in n:
			var q0 := contour[i]
			var q1 := contour[(i + 1) % n]
			var d0 := -(b0 - z0) * tan(quete)
			var d1 := -(b1 - z0) * tan(quete)
			var p00 := Atelier.p(x_centre + q0.x + d0, y_centre + q0.y, b0)
			var p01 := Atelier.p(x_centre + q1.x + d0, y_centre + q1.y, b0)
			var p11 := Atelier.p(x_centre + q1.x + d1, y_centre + q1.y, b1)
			var p10 := Atelier.p(x_centre + q0.x + d1, y_centre + q0.y, b1)
			var arete := q1 - q0
			var nn := Vector2(arete.y, -arete.x).normalized() * Atelier._sens(contour)
			a.quad(p00, p01, p11, p10, Atelier.v(nn.x, nn.y, 0.0))
	# Dessus sombre, tuyaux d'échappement.
	var dessus := PackedVector2Array()
	var dz := -hauteur * tan(quete)
	for q in contour:
		dessus.append(Vector2(x_centre + q.x * 0.98 + dz, y_centre + q.y * 0.98))
	a.regler(NOIR, "peinture")
	a.plancher(dessus, z1 - 0.3)
	a.regler(Color(0.2, 0.2, 0.2), "metal", Atelier.DETAIL_MOYEN)
	for k in tuyaux:
		var px := x_centre + dz - 0.15 * longueur + 0.3 * longueur * (float(k) / maxf(tuyaux - 1, 1)) - 0.1 * longueur
		var r := clampf(0.05 * longueur, 0.25, 0.8)
		a.cylindre(Vector3(px, y_centre + (0.25 * demi if k % 2 == 0 else -0.25 * demi), z1 - 1.0),
				Vector3(px - 0.4, y_centre + (0.25 * demi if k % 2 == 0 else -0.25 * demi), z1 + 1.2), r, r, 10)
	c.appui(x_centre - 0.5 * longueur, x_centre + 0.5 * longueur, demi + absf(y_centre), z1)
	if logo:
		var zl := z0 + 0.71 * hauteur
		var xl := x_centre - (zl - z0) * tan(quete) - 0.05 * longueur
		for cote: float in [-1.0, 1.0]:
			c.marques.append({"x": xl, "y": y_centre + cote * (demi + 0.04), "z": zl, "nx": 0.0, "ny": cote,
					"taille": minf(0.24 * hauteur, 0.8 * longueur)})


## Mât de signaux : fût conique de z0 à z1, vergue, plate-forme de radar ; enregistré pour accrocher les feux.
static func mat(c: Chantier, x: float, y: float, z0: float, z1: float, rayon: float, couleur: Color,
		vergue := 0.0) -> void:
	var a := c.a
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x, y, z0), Vector3(x, y, z1), rayon, rayon * 0.55, 10)
	if vergue > 0.0:
		var zv := z1 - 0.15 * (z1 - z0)
		a.barre(Vector3(x, y - vergue, zv), Vector3(x, y + vergue, zv), 0.22)
	c.mats.append({"x": x, "y": y, "bas": z0, "haut": z1})


## Antenne radar (barre tournante sur son socle), longueur `longueur` m, au point (x, y, z).
static func radar(c: Chantier, x: float, y: float, z: float, longueur: float, cap := 0.0) -> void:
	var a := c.a
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x, y, z + 0.3), Vector3(0.8, 0.8, 0.6))
	a.boite(Vector3(x, y, z + 0.8), Vector3(0.35, longueur, 0.35), cap)


## Embarcation de sauvetage fermée (orange) au point (x, y, z) (bas de la coque), longueur L, avant vers l'avant.
static func embarcation(c: Chantier, x: float, y: float, z: float, longueur: float, assiette := 0.0,
		couleur := ORANGE_SOLAS) -> void:
	var a := c.a
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	var h := 0.11 * longueur
	a.ellipsoide(Vector3(x, y, z + h), Vector3(0.5 * longueur, 0.17 * longueur, h), 14, 6, assiette, -h)
	a.regler(couleur.lightened(0.08), "peinture", Atelier.DETAIL_MOYEN)
	a.ellipsoide(Vector3(x, y, z + h + 0.02 * longueur * cos(assiette)),
			Vector3(0.42 * longueur, 0.15 * longueur, 0.13 * longueur), 14, 6, assiette)


## Bossoirs d'une embarcation (deux bras qui surplombent le bordé).
static func bossoirs(c: Chantier, x: float, y_pont: float, y_embarcation: float, z_pont: float, z_haut: float,
		longueur: float) -> void:
	var a := c.a
	a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	for dx: float in [-0.32 * longueur, 0.32 * longueur]:
		a.barre(Vector3(x + dx, y_pont, z_pont), Vector3(x + dx, y_pont, z_haut), 0.3)
		a.barre(Vector3(x + dx, y_pont, z_haut), Vector3(x + dx, y_embarcation, z_haut + 0.4), 0.25)
		a.barre(Vector3(x + dx, y_embarcation, z_haut + 0.4), Vector3(x + dx, y_embarcation, z_haut - 1.5), 0.05)


## Radeaux de sauvetage en conteneurs (cylindres blancs) sur leur ber, de x0 vers l'avant.
static func radeaux(c: Chantier, x0: float, y: float, z: float, nombre: int) -> void:
	var a := c.a
	a.regler(BLANC, "peinture", Atelier.DETAIL_FIN)
	for k in nombre:
		var x := x0 + 1.9 * k
		a.cylindre(Vector3(x - 0.75, y, z + 0.45), Vector3(x + 0.75, y, z + 0.45), 0.42, 0.42, 10)
	a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	a.boite(Vector3(x0 + 0.95 * (nombre - 1), y, z + 0.08), Vector3(1.9 * nombre, 1.0, 0.16))


## Bitte double (deux fûts sur une semelle).
static func bitte(c: Chantier, x: float, y: float, z: float, cap := 0.0, r := 0.3) -> void:
	var a := c.a
	a.regler(NOIR, "peinture", Atelier.DETAIL_FIN)
	var d := Vector3(cos(cap), sin(cap), 0.0) * 2.2 * r
	a.boite(Vector3(x, y, z + 0.05), Vector3(4.6 * r, 2.4 * r, 0.1), cap)
	for s: float in [-1.0, 1.0]:
		var q := Vector3(x, y, z) + d * s
		a.cylindre(q, q + Vector3(0.0, 0.0, 2.6 * r), r, r, 8)
		a.cylindre(q + Vector3(0.0, 0.0, 2.6 * r), q + Vector3(0.0, 0.0, 2.9 * r), 1.25 * r, 1.25 * r, 8)


## Guindeau ou treuil d'amarrage : semelle, tambour transversal, poupée, frein ; `largeur` m.
static func treuil(c: Chantier, x: float, y: float, z: float, largeur: float, couleur: Color) -> void:
	var a := c.a
	var r := 0.22 * largeur
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x, y, z + 0.25 * r), Vector3(1.6 * r * 2.0, largeur, 0.5 * r))
	a.cylindre(Vector3(x, y - 0.45 * largeur, z + 1.3 * r), Vector3(x, y + 0.45 * largeur, z + 1.3 * r), r, r, 12)
	a.regler(NOIR, "peinture", Atelier.DETAIL_FIN)
	a.cylindre(Vector3(x, y - 0.2 * largeur, z + 1.3 * r), Vector3(x, y + 0.2 * largeur, z + 1.3 * r),
			1.15 * r, 1.15 * r, 12)
	a.regler(couleur.darkened(0.2), "peinture", Atelier.DETAIL_FIN)
	for s: float in [-0.48, 0.48]:
		a.boite(Vector3(x, y + s * largeur, z + 1.1 * r), Vector3(1.8 * r, 0.12, 2.2 * r))


## Manche à air (champignon) de hauteur h.
static func manche(c: Chantier, x: float, y: float, z: float, h: float, r := 0.35) -> void:
	var a := c.a
	a.regler(BLANC, "peinture", Atelier.DETAIL_FIN)
	a.cylindre(Vector3(x, y, z), Vector3(x, y, z + h), r, r, 8)
	a.cylindre(Vector3(x, y, z + h), Vector3(x, y, z + h + 0.5 * r), 2.0 * r, 1.0 * r, 8)


## Grue : fût, cabine, flèche de `portee` m orientée selon `cap` (rad), relevée de `relevage` (rad).
static func grue(c: Chantier, x: float, y: float, z: float, fut: float, portee: float, cap: float,
		relevage: float, couleur: Color) -> void:
	var a := c.a
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x, y, z), Vector3(x, y, z + fut), 0.7, 0.6, 12)
	a.boite(Vector3(x, y, z + fut + 0.8), Vector3(2.2, 2.0, 1.6), cap)
	var depart := Vector3(x, y, z + fut + 1.2)
	var bout := depart + Vector3(cos(cap) * cos(relevage), sin(cap) * cos(relevage), sin(relevage)) * portee
	a.barre(depart, bout, 0.55)
	a.regler(NOIR, "peinture", Atelier.DETAIL_FIN)
	a.barre(bout, bout - Vector3(0.0, 0.0, 3.0), 0.06)


## Garde-corps le long du livet (bordé), de x0 à x1, des deux bords.
static func garde_corps_livet(c: Chantier, x0: float, x1: float) -> void:
	var pts := points_livet(c, x0, x1, 2.5)
	if pts.size() < 2:
		return
	c.a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	c.a.garde_corps(pts, 1.0, 1.6)
	c.a.garde_corps(miroir(pts), 1.0, 1.6)


## Pavois (muraille au-dessus du livet) de x0 à x1, hauteur h : face extérieure dans la livrée de la coque, face
## intérieure blanche, lisse de couronnement.
static func pavois(c: Chantier, x0: float, x1: float, h: float) -> void:
	var a := c.a
	var pts := points_livet(c, x0, x1, 0.8, 0.0)
	# Pointe d'étrave : les deux bords se rejoignent.
	if x1 >= c.coque.x_av - 0.5:
		var bout: Vector3 = c.livet[c.livet.size() - 1]
		pts.append(Vector3(bout.x, 0.0, bout.z))
	for i in range(pts.size() - 1):
		var q0: Vector3 = pts[i]
		var q1: Vector3 = pts[i + 1]
		for cote: float in [-1.0, 1.0]:
			var b0 := Atelier.p(q0.x, cote * q0.y, q0.z)
			var b1 := Atelier.p(q1.x, cote * q1.y, q1.z)
			var h0 := Atelier.p(q0.x, cote * q0.y, q0.z + h)
			var h1 := Atelier.p(q1.x, cote * q1.y, q1.z + h)
			var dehors := Atelier.v(0.0, cote, 0.0)
			a.regler(Color.WHITE, "coque")
			a.quad(b0, b1, h1, h0, dehors)
			a.regler(BLANC, "peinture")
			a.quad(b0, b1, h1, h0, -dehors)
			a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
			var e := Atelier.v(0.0, -cote * 0.2, 0.0)
			a.quad(h0, h1, h1 + e, h0 + e, Vector3.UP)


## Inscription peinte (nom, port, compagnie) : centre (x, y, z), normale (nx, ny) dans le plan horizontal.
static func inscription(c: Chantier, texte: String, x: float, y: float, z: float, nx: float, ny: float,
		hauteur: float, couleur: Color) -> void:
	if texte.strip_edges().is_empty():
		return
	c.etiquettes.append({"texte": texte, "x": x, "y": y, "z": z, "nx": nx, "ny": ny, "hauteur": hauteur,
			"couleur": couleur})


## Inscription peinte sur le bordé des deux bords, centrée en (x, z) : plan vertical tangent au bordé (cap de la
## corde des lettres), écarté de 5 cm de la saillie la plus forte du bordé sous les lettres (dévers et façons
## compris), pour qu'aucune lettre ne rentre dans la coque.
static func inscription_bordee(c: Chantier, texte: String, x: float, z: float, hauteur: float, couleur: Color) -> void:
	if texte.strip_edges().is_empty():
		return
	var k := c.coque
	# Largeur moyenne d'une capitale ≈ 0,86 de sa hauteur (police par défaut de Godot ; ESTIME, mesuré sur les
	# captures).
	var demi := 0.43 * hauteur * texte.length()
	var pente := (k.demi_largeur(x + demi, z) - k.demi_largeur(x - demi, z)) / (2.0 * demi)
	var y0 := -INF
	for i in 9:
		var xs := x - demi + 2.0 * demi * i / 8.0
		for dz: float in [-0.6, 0.0, 0.6]:
			y0 = maxf(y0, k.demi_largeur(xs, z + dz * hauteur) - (xs - x) * pente)
	var angle := atan(pente)
	for cote: float in [-1.0, 1.0]:
		inscription(c, texte, x, cote * (y0 + 0.05), z, -sin(angle), cote * cos(angle), hauteur, couleur)


## Noms de l'étrave (deux bords) et du tableau (nom et port d'attache), d'après la forme de la coque.
static func noms(c: Chantier, x_etrave: float, z_nom: float, h_nom: float, z_arriere: float, h_arriere: float) -> void:
	var l := c.livree
	if String(l.nom_peint).is_empty():
		return
	inscription_bordee(c, l.nom_peint, x_etrave, z_nom, h_nom, l.nom)
	# Tableau : plan en arrière du tableau sur toute la hauteur des lettres (tableau incliné).
	var x_t := INF
	for dz: float in [-2.2, -1.0, 0.0, 0.6]:
		x_t = minf(x_t, c.coque.x_arriere(z_arriere + dz * h_arriere + c.coque.T))
	inscription(c, l.nom_peint, x_t - 0.05, 0.0, z_arriere, -1.0, 0.0, h_arriere, l.nom)
	if not String(l.port_attache).is_empty():
		inscription(c, l.port_attache, x_t - 0.05, 0.0, z_arriere - 1.35 * h_arriere, -1.0, 0.0, 0.7 * h_arriere, l.nom)


# --- Pétrolier VLCC ---------------------------------------------------------------------------------------------

## VLCC à château arrière : pont vert, tuyautages longitudinaux sous une passerelle de circulation, manifold au
## milieu entre deux grues de manutention des flexibles, trous d'homme des citernes, gaillard (guindeaux, mât avant),
## château de sept niveaux, cheminée sur le tambour des machines, embarcation à chute libre à l'arrière, canot de
## secours, dunette (treuils). Proportions : disposition générale d'un VLCC de 320 m (SNU, cours ISOD ; plans publiés de
## VLCC coréens et japonais), ESTIME.
static func petrolier(c: Chantier) -> void:
	var a := c.a
	var p := c.p
	var k := c.coque
	var l := c.livree
	var L := p.L_OA
	var B := c.description.B
	var fb := p.franc_bord
	var demi := 0.5 * B
	var x_gaillard := float(k.gaillard["x"]) if not k.gaillard.is_empty() else k.x_av - 0.095 * L
	var x_dunette := float(k.dunette["x"]) if not k.dunette.is_empty() else k.x_ar + 0.095 * L
	var z_gaillard := k.hauteur_pont(k.x_av - 2.0)
	var z_dunette := k.hauteur_pont(k.x_ar + 2.0)
	# Château : sept niveaux de chateau_hauteur / 7 (navire.toml), le dernier étant la timonerie.
	var niveaux := 7
	var pas := p.chateau_hauteur / niveaux
	var plancher_timo := p.hauteur_oeil - HAUTEUR_YEUX
	var demi_chateau := minf(0.38 * B, demi - 4.0)
	var x0 := p.chateau_arriere
	var x1 := p.chateau_avant
	for n in niveaux - 1:
		var z0 := fb + n * pas
		var z1 := minf(fb + (n + 1) * pas, plancher_timo)
		if z1 <= z0 + 0.1:
			continue
		var retrait := 0.0 if n < 4 else 1.2 * (n - 3)
		var contour := Atelier.contour_arrondi(x0 + retrait, x1, demi_chateau - 0.4 * retrait, 0.8, 0.8, 8.0, 4)
		etage(c, contour, z0, z1, 1 if n > 0 else 4, 5 if n > 0 else 0, l.superstructure, fb, pas)
	# Tambour des machines et cheminée, en arrière du château.
	var x_cheminee := x0 - 0.035 * L
	var demi_tambour := 0.17 * B
	etage(c, Atelier.contour_arrondi(x_cheminee - 0.03 * L, x0 + 0.5, demi_tambour, 0.5, 0.5, 8.0, 3), fb,
			fb + 4.0 * pas, 0, 0, l.superstructure, fb, pas)
	# Haut de la cheminée : 9 m au-dessus du toit de la timonerie (ESTIME : silhouettes publiées des VLCC, cheminée
	# un peu plus basse que le mât radar).
	cheminee(c, x_cheminee, 0.0, 0.045 * L, 0.065 * B, fb + 4.0 * pas, plancher_timo + 2.8 + 9.0, 0.15, 3)
	timonerie(c, demi_chateau - 0.4 * 3.6, l.superstructure)
	# Mât radar sur la timonerie (colonne des feux de signalisation, feu de mât arrière), antennes radar.
	var toit := float(c.timonerie["toit"]) + 0.25
	var x_mat := p.x - 2.0
	mat(c, x_mat, 0.0, toit, toit + 0.45 * p.chateau_hauteur + 4.0, 0.35, BLANC, 3.0)
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat + 1.0, 0.0, toit + 3.2), Vector3(3.0, 5.0, 0.2))
	radar(c, x_mat + 1.5, -1.6, toit + 3.3, 4.0)
	radar(c, x_mat + 1.5, 1.6, toit + 3.3, 6.0)
	# Pont : tuyautages, passerelle de circulation, manifold, grues, trous d'homme.
	var x_av_pont := x_gaillard - 1.0
	var x_ar_pont := x1 + 1.0
	a.regler(Color(0.62, 0.63, 0.6), "peinture", Atelier.DETAIL_MOYEN)
	for y: float in [-2.4, -1.2, 0.0, 1.2]:
		a.cylindre(Vector3(x_ar_pont, y, fb + 0.9), Vector3(x_av_pont, y, fb + 0.9), 0.38, 0.38, 8, false)
	a.regler(Color(0.75, 0.2, 0.15), "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x_ar_pont, 3.0, fb + 0.7), Vector3(x_av_pont, 3.0, fb + 0.7), 0.18, 0.18, 6, false)
	a.regler(Color(0.85, 0.85, 0.82), "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x_ar_pont, -3.6, fb + 0.6), Vector3(x_av_pont, -3.6, fb + 0.6), 0.15, 0.15, 6, false)
	var x := x_ar_pont
	a.regler(ACIER, "peinture", Atelier.DETAIL_FIN)
	while x < x_av_pont:
		a.boite(Vector3(x, -0.6, fb + 0.25), Vector3(0.3, 7.0, 0.5))
		x += 6.0
	# Passerelle de circulation (catwalk) sur poteaux, au-dessus des tuyautages, garde-corps.
	var zc := fb + 2.4
	a.regler(Color(0.8, 0.8, 0.78), "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(0.5 * (x_ar_pont + x_av_pont), -0.5, zc), Vector3(x_av_pont - x_ar_pont, 1.4, 0.15))
	a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	x = x_ar_pont
	while x < x_av_pont:
		a.barre(Vector3(x, -0.5, fb), Vector3(x, -0.5, zc), 0.18)
		x += 12.0
	a.garde_corps([Vector3(x_ar_pont, -1.2, zc), Vector3(x_av_pont, -1.2, zc)], 1.0, 3.0)
	a.garde_corps([Vector3(x_ar_pont, 0.2, zc), Vector3(x_av_pont, 0.2, zc)], 1.0, 3.0)
	# Manifold au milieu (un peu en arrière de la perpendiculaire du milieu, disposition usuelle), deux bords.
	var xm := -0.01 * L
	a.regler(Color(0.62, 0.63, 0.6), "peinture", Atelier.DETAIL_MOYEN)
	for j in 4:
		var xj := xm - 4.5 + 3.0 * j
		a.cylindre(Vector3(xj, -demi + 3.5, fb + 1.6), Vector3(xj, demi - 3.5, fb + 1.6), 0.3, 0.3, 8)
		for cote: float in [-1.0, 1.0]:
			a.cylindre(Vector3(xj, cote * (demi - 3.5), fb + 1.6), Vector3(xj, cote * (demi - 3.5), fb + 0.2),
					0.3, 0.3, 8)
			a.cylindre(Vector3(xj, cote * (demi - 3.5), fb + 1.6), Vector3(xj, cote * (demi - 2.0), fb + 1.6),
					0.32, 0.32, 8)
	a.regler(ACIER, "peinture", Atelier.DETAIL_MOYEN)
	for cote: float in [-1.0, 1.0]:
		a.boite(Vector3(xm, cote * (demi - 2.6), fb + 0.15), Vector3(14.0, 2.5, 0.3))     # bac d'égouttures
		a.boite(Vector3(xm, cote * (demi - 4.6), fb + 2.6), Vector3(13.0, 1.6, 0.15))     # plate-forme
	for cote: float in [-1.0, 1.0]:
		grue(c, xm - 9.0, cote * (demi - 6.0), fb, 5.5, 0.075 * L, PI if cote < 0.0 else PI, 0.12, BLANC)
	# Trous d'homme et soupapes des citernes (cinq citernes en long, trois en large : disposition des VLCC).
	a.regler(Color(0.33, 0.48, 0.36), "peinture", Atelier.DETAIL_FIN)
	var nombre := 5
	for i in nombre:
		var xi := lerpf(x_ar_pont + 0.04 * L, x_av_pont - 0.04 * L, (i + 0.5) / nombre)
		for y: float in [-0.36 * B, -0.16 * B, 0.16 * B, 0.36 * B]:
			a.cylindre(Vector3(xi, y, fb), Vector3(xi, y, fb + 0.6), 0.55, 0.55, 8)
		a.regler(Color(0.7, 0.2, 0.15), "peinture", Atelier.DETAIL_FIN)
		a.cylindre(Vector3(xi + 6.0, 0.24 * B, fb), Vector3(xi + 6.0, 0.24 * B, fb + 2.5), 0.15, 0.15, 6)
		a.regler(Color(0.33, 0.48, 0.36), "peinture", Atelier.DETAIL_FIN)
	# Garde-corps du pont principal, pavois du gaillard.
	garde_corps_livet(c, x_dunette + 0.5, x_gaillard - 0.5)
	pavois(c, x_gaillard - 0.3, k.x_av, 1.3)
	garde_corps_livet(c, k.x_ar + 0.5, x_dunette - 0.5)
	# Garde-corps du tableau sur la dunette (intégration 0.15.0 : vu de la plage arrière, rien au bord du tableau).
	var x_tableau := k.x_ar + 0.4
	var z_tableau := k.hauteur_pont(x_tableau)
	var y_tableau := maxf(k.demi_largeur(x_tableau, z_tableau - 0.05) - 0.2, 0.5)
	a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
	a.garde_corps([Vector3(x_tableau, -y_tableau, z_tableau), Vector3(x_tableau, y_tableau, z_tableau)], 1.0, 1.6)
	# Gaillard : guindeaux, treuils, bittes, mât avant (feu de mât avant, mouillage, manœuvre).
	for cote: float in [-1.0, 1.0]:
		treuil(c, k.x_av - 0.04 * L, y_dans(c, k.x_av - 0.04 * L, cote * 0.1 * B, 3.0), z_gaillard, 4.5,
				Color(0.25, 0.35, 0.5))
		treuil(c, x_gaillard + 0.02 * L, y_dans(c, x_gaillard + 0.02 * L, cote * 0.22 * B, 3.0), z_gaillard, 3.5,
				Color(0.25, 0.35, 0.5))
		for xb: float in [x_gaillard + 3.0, k.x_av - 0.02 * L]:
			bitte(c, xb, y_dans(c, xb, cote * demi, 1.5), z_gaillard)
	# Mât avant au feu de mât avant (navire.toml → feux), 2,5 m au-dessus du plus haut de ses feux.
	var x_mat_av := k.x_av - 0.08 * L
	var haut_mat_av := z_gaillard + 0.08 * L
	var i_mat := c.description.indice_feu("mat_avant")
	if i_mat >= 0:
		x_mat_av = c.description.feux[i_mat].x
		haut_mat_av = c.description.feux[i_mat].z + 2.5
	var i_man := c.description.indice_feu("manoeuvre")
	if i_man >= 0:
		haut_mat_av = maxf(haut_mat_av, c.description.feux[i_man].z + 2.5)
	mat(c, x_mat_av, 0.0, z_gaillard, haut_mat_av, 0.6, BLANC, 2.5)
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat_av, 0.0, z_gaillard + 0.05 * L), Vector3(2.4, 2.4, 0.15))
	# Ancres dans leurs écubiers (sous le gaillard, des deux bords).
	for cote: float in [-1.0, 1.0]:
		var xa := k.x_av - 0.035 * L
		var za := z_gaillard - 2.4
		var ya := k.demi_largeur(xa, za)
		a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
		a.boite(Vector3(xa, cote * (ya + 0.15), za), Vector3(3.2, 0.5, 2.4), cote * 0.2)
	# Dunette : treuils, bittes, mât de pavillon ; embarcation à chute libre sur sa rampe, canot de secours.
	for cote: float in [-1.0, 1.0]:
		treuil(c, k.x_ar + 0.035 * L, cote * 0.2 * B, z_dunette, 4.0, Color(0.25, 0.35, 0.5))
		treuil(c, x_dunette - 0.03 * L, cote * 0.28 * B, z_dunette, 3.5, Color(0.25, 0.35, 0.5))
		bitte(c, k.x_ar + 0.015 * L, cote * 0.33 * B, z_dunette)
	a.regler(BLANC, "peinture", Atelier.DETAIL_FIN)
	a.cylindre(Vector3(k.x_ar + 1.2, 0.0, z_dunette), Vector3(k.x_ar + 1.2, 0.0, z_dunette + 6.0), 0.08, 0.05, 6)
	var x_cl := x_cheminee - 0.03 * L - 6.0
	var z_cl := fb + 2.0 * pas
	a.regler(ACIER, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_cl, 0.0, z_cl - 0.6), Vector3(10.0, 4.4, 0.4), 0.0, 0.5)
	for yy: float in [-2.0, 2.0]:
		a.barre(Vector3(x_cl + 4.0, yy, z_dunette), Vector3(x_cl + 4.0, yy, z_cl + 1.0), 0.4)
		a.barre(Vector3(x_cl - 4.0, yy, z_dunette), Vector3(x_cl - 4.0, yy, z_cl - 3.0), 0.4)
	embarcation(c, x_cl, 0.0, z_cl - 0.2, 9.0, 0.5)
	for cote: float in [-1.0, 1.0]:
		var yb := cote * (demi_chateau + 1.8)
		embarcation(c, x0 + 6.0, yb, fb + pas * 1.4, 6.5)
		bossoirs(c, x0 + 6.0, cote * (demi_chateau + 0.2), yb, fb + pas, fb + pas * 2.6, 6.5)
		radeaux(c, x0 + 12.0, cote * (demi_chateau + 1.5), fb, 3)
		grue(c, x0 - 2.0, cote * (demi_tambour + 2.0), fb + 4.0 * pas, 2.5, 9.0, PI * 0.5 * cote, 0.3, BLANC)
	# Noms, logo de compagnie, projecteurs de pont.
	noms(c, k.x_av - 0.06 * L, fb - 1.2, 2.6, z_dunette - 3.0, 1.8)
	c.projecteurs.append_array([Vector3(x_mat_av, 0.0, z_gaillard + 0.05 * L), Vector3(xm, 0.0, fb + 12.0),
			Vector3(x1 + 0.5, 0.0, fb + 4.0 * pas), Vector3(0.3 * L, 0.0, fb + 10.0),
			Vector3(-0.2 * L, 0.0, fb + 10.0)])


# --- Rouliers à passagers ---------------------------------------------------------------------------------------

## Roulier à passagers classe E-Flexer (214,5 m, Stena RoRo et Deltamarin) et ferry de 100 m : coque fermée jusqu'au
## pont garage supérieur, superstructures blanches sur la moitié avant (pont 7 : salons à l'avant, pont 8 tout
## passagers à grandes baies, ponts 9 et 10 cabines), timonerie à l'avant, ailerons au bordé ; embarcations sous le
## surplomb des ponts supérieurs ; cheminée à l'arrière des superstructures, mât arrière ; pont découvert à l'arrière
## (garage supérieur, treuils d'amarrage) ; portes arrière au tableau. Le ferry de 100 m a deux cheminées côte à côte
## (disposition courante des ferries japonais de cette taille). Proportions : E-Flexer (Wikipédia, NIF, Baird
## Maritime ; photographies publiées) et navire.toml, ESTIME.
static func ferry(c: Chantier, e_flexer: bool) -> void:
	var a := c.a
	var p := c.p
	var k := c.coque
	var l := c.livree
	var L := p.L_OA
	var B := c.description.B
	var fb := p.franc_bord
	var demi := 0.5 * B
	var plancher_timo := p.hauteur_oeil - HAUTEUR_YEUX
	var toit_timo := plancher_timo + 2.8
	# Ponts de superstructure, du pont garage supérieur à la timonerie, d'égale hauteur (≈ 2,9 m).
	var niveaux := maxi(roundi((plancher_timo - fb) / 2.9), 1)
	var pas := (plancher_timo - fb) / niveaux
	var x0 := p.chateau_arriere
	var x1 := p.chateau_avant
	var longueur := x1 - x0
	var blanc := l.superstructure
	# Zone des embarcations : premiers ponts rentrés sous le surplomb des ponts supérieurs.
	var x_emb0 := x1 - 0.62 * longueur
	var x_emb1 := x1 - 0.3 * longueur
	var rentre := 2.4 if e_flexer else 1.6
	var etages := []                      # [arrière, avant, demi-largeur, bas, haut] de chaque pont
	for n in niveaux:
		var z0 := fb + n * pas
		var z1 := fb + (n + 1) * pas
		var av := x1 - (0.25 * n if n > 1 else 0.0)
		var ar := x0
		var dl := demi
		var rayon := 0.42 * B
		if niveaux >= 4 and n == niveaux - 1:
			ar = x1 - 0.55 * longueur          # dernier pont sous la timonerie : plus court (officiers, équipage)
			dl = demi - 1.2
		elif niveaux >= 4 and n == niveaux - 2:
			ar = x0 + 0.1 * longueur
		var sorte := 2 if n <= 1 else 1
		if not e_flexer:
			sorte = 2 if n == 0 else 1
		var fenetres := Vector2(x0 + 2.0, av - 1.0)
		if n == 0 and e_flexer:
			fenetres = Vector2(x1 - 0.45 * longueur, av - 1.0)     # pont 7 : salons à l'avant, garage à l'arrière
		var contour := Atelier.contour_arrondi(ar, av, dl, rayon, 1.0, 2.3, 10)
		if n < 2 and n < niveaux - 1:
			# Rentrée des embarcations : le flanc rentre entre x_emb0 et x_emb1.
			contour = _contour_rentre(ar, av, dl, rayon, x_emb0, x_emb1, rentre)
		etage(c, contour, z0, z1, sorte, 2 if n <= 1 else 1, blanc, fb, pas, fenetres)
		etages.append([ar, av, dl, z0, z1])
	if e_flexer:
		# Pont 7 : garage fermé en arrière des superstructures, jusqu'au pont découvert d'amarrage arrière (classe
		# E-Flexer : « car garage aft » du pont 7, Wikipédia) ; ouvertures de ventilation sur les flancs.
		var xg0 := k.x_ar + 0.1 * L
		if not is_nan(p.plage_arriere_x):
			xg0 = maxf(xg0, p.plage_arriere_x + 8.0)
		var garage := Atelier.contour_arrondi(xg0, x0 + 1.0, demi, 0.0, 0.0)
		etage(c, garage, fb, fb + pas, 0, 0, blanc, fb, pas)
		a.regler(Color(0.16, 0.18, 0.2), "peinture", Atelier.DETAIL_MOYEN)
		var xo := xg0 + 4.0
		while xo < x0 - 4.0:
			for cote: float in [-1.0, 1.0]:
				a.boite(Vector3(xo, cote * (demi + 0.01), fb + 0.55 * pas), Vector3(4.2, 0.04, 1.3))
			xo += 7.0
		garde_corps_toit(c, xg0 + 0.4, x0 - 0.5, demi - 0.3, fb + pas)
		# Toit du garage : gaines de ventilation des ponts garages, manches à air.
		a.regler(blanc.darkened(0.04), "peinture", Atelier.DETAIL_MOYEN)
		for xv: float in [xg0 + 10.0, xg0 + 0.45 * (x0 - xg0), x0 - 12.0]:
			for cote: float in [-1.0, 1.0]:
				a.boite(Vector3(xv, cote * (demi - 3.5), fb + pas + 1.1), Vector3(5.0, 3.0, 2.2))
				a.regler(Color(0.2, 0.22, 0.24), "peinture", Atelier.DETAIL_FIN)
				a.boite(Vector3(xv, cote * (demi - 1.98), fb + pas + 1.1), Vector3(4.0, 0.05, 1.4))
				a.regler(blanc.darkened(0.04), "peinture", Atelier.DETAIL_MOYEN)
		var xm := xg0 + 5.0
		while xm < x0 - 3.0:
			manche(c, xm, 0.0, fb + pas, 1.0, 0.3)
			xm += 9.0
	# Embarcations sous le surplomb, bossoirs, radeaux.
	var z_emb := fb + pas * (0.6 if niveaux > 2 else 0.3)
	var nombre_emb := 2 if e_flexer else 1
	var l_emb := 10.5 if e_flexer else 8.0
	for cote: float in [-1.0, 1.0]:
		for i in nombre_emb:
			var xe := lerpf(x_emb0 + 0.6 * l_emb, x_emb1 - 0.6 * l_emb, (i + 0.5) / nombre_emb)
			embarcation(c, xe, cote * (demi - 0.5 * rentre - 0.1), z_emb, l_emb)
			bossoirs(c, xe, cote * (demi - rentre), cote * (demi - 0.5 * rentre), fb, z_emb + 2.6, l_emb)
	# Pont soleil : toit du plus haut pont pleine longueur, en arrière du pont supérieur ; garde-corps, manches,
	# radeaux.
	var haut_plein: Array = etages[maxi(niveaux - 2, 0)] if niveaux >= 4 else etages[niveaux - 1]
	var suivant: Array = etages[niveaux - 1] if niveaux >= 4 else [p.x - 3.0, x1, 0.0, 0.0, 0.0]
	var xs0: float = haut_plein[0]
	var xs1: float = suivant[0]
	var zs: float = haut_plein[4]
	var ds: float = haut_plein[2]
	garde_corps_toit(c, xs0 + 0.4, xs1 - 0.5, ds - 0.4, zs)
	var nombre_manches := clampi(int((xs1 - xs0 - 4.0) / 5.0), 0, 8)
	for i in nombre_manches:
		manche(c, xs0 + 3.0 + 5.0 * i, -ds + 2.0, zs, 1.2)
		manche(c, xs0 + 3.0 + 5.0 * i, ds - 2.0, zs, 1.2)
	for cote: float in [-1.0, 1.0]:
		radeaux(c, x_emb1 + 2.0, cote * (demi - 1.0), fb + 2.0 * pas if niveaux > 2 else zs,
				4 if e_flexer else 2)
		if xs1 - xs0 > 14.0:
			radeaux(c, xs0 + 2.0, cote * (ds - 1.2), zs, 3)
	# Timonerie, ailerons, mât radar (colonne de signalisation, feux de mât avant et de manœuvre).
	var demi_timo := demi - (2.6 if e_flexer else 1.6)
	timonerie(c, demi_timo, blanc)
	var x_mat := p.x - 2.0
	var haut_mat := toit_timo + (12.0 if e_flexer else 11.0)
	mat(c, x_mat, 0.0, toit_timo + 0.25, haut_mat, 0.3, blanc, 2.5)
	a.regler(blanc, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat + 0.8, 0.0, toit_timo + 2.6), Vector3(2.4, 4.2, 0.2))
	radar(c, x_mat + 1.2, -1.3, toit_timo + 2.7, 4.0)
	radar(c, x_mat + 1.2, 1.3, toit_timo + 2.7, 2.6)
	# Cheminée(s) et mât arrière : le feu de mât arrière (navire.toml → feux) est à x_mat − min(L/2, 100 m).
	var x_feu_ar := p.chateau_avant - 3.0 - minf(0.5 * L, 100.0)
	if not c.description.feux.is_empty():
		var i_ar := c.description.indice_feu("mat_arriere")
		if i_ar >= 0:
			x_feu_ar = c.description.feux[i_ar].x
	var z_casing := fb + (niveaux - 2) * pas
	if e_flexer:
		var xc := x_feu_ar + 0.035 * L
		etage(c, Atelier.contour_arrondi(xc - 0.05 * L, x0 + 1.0, 0.25 * B, 1.0, 1.0, 6.0, 4), fb, z_casing,
				0, 0, blanc, fb, pas)
		cheminee(c, xc, 0.0, 0.055 * L, 0.16 * B, z_casing, toit_timo + 5.5, 0.12, 4)
		mat(c, x_feu_ar, 0.0, z_casing, toit_timo + 11.0, 0.3, blanc, 2.0)
	else:
		var xc := x_feu_ar
		for cote: float in [-1.0, 1.0]:
			cheminee(c, xc, cote * 0.24 * B, 0.07 * L, 0.06 * B, fb + (niveaux) * pas, toit_timo + 5.5, 0.14, 2)
		mat(c, x_feu_ar, 0.0, fb + niveaux * pas, toit_timo + 9.5, 0.25, blanc, 1.8)
	# Avant : pavois, guindeaux, bittes ; pont découvert de l'arrière : garde-corps, treuils, bittes.
	var x_pavois := maxf(x1 + 2.0, k.x_av - 0.13 * L)
	pavois(c, x_pavois, k.x_av, 1.4)
	for cote: float in [-1.0, 1.0]:
		var xt1 := k.x_av - 0.07 * L
		var xt2 := x1 + 0.03 * L
		treuil(c, xt1, y_dans(c, xt1, cote * 0.12 * B, 2.2), k.hauteur_pont(xt1), 3.2, Color(0.2, 0.3, 0.45))
		treuil(c, xt2, y_dans(c, xt2, cote * 0.25 * B, 2.2), k.hauteur_pont(xt2), 2.6, Color(0.2, 0.3, 0.45))
		var xb1 := k.x_av - 0.04 * L
		var xb2 := x1 + 0.06 * L
		bitte(c, xb1, y_dans(c, xb1, cote * demi, 1.1), k.hauteur_pont(xb1), 0.3, 0.25)
		bitte(c, xb2, y_dans(c, xb2, cote * demi, 1.1), k.hauteur_pont(xb2), 0.0, 0.25)
		treuil(c, k.x_ar + 0.045 * L, cote * 0.28 * B, fb, 3.0, Color(0.2, 0.3, 0.45))
		bitte(c, k.x_ar + 0.02 * L, cote * (demi - 1.3), fb, 0.0, 0.25)
		bitte(c, k.x_ar + 0.11 * L, cote * (demi - 1.3), fb, 0.0, 0.25)
	pavois(c, k.x_ar, x0 - 0.5, 1.2)
	# Garde-corps du tableau, d'un pavois à l'autre (intégration 0.15.0 : vu de la plage arrière, le pont finissait
	# sans rien au bord du tableau ; au-dessus des portes arrière, ESTIME).
	var x_tableau := k.x_ar + 0.3
	var y_tableau := maxf(k.demi_largeur(x_tableau, fb - 0.05) - 0.2, 0.5)
	a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
	a.garde_corps([Vector3(x_tableau, -y_tableau, fb), Vector3(x_tableau, y_tableau, fb)], 1.0, 1.6)
	garde_corps_livet(c, x1 + 0.5, x_pavois - 0.5)
	# Portes arrière (pont garage principal et supérieur) : panneaux un peu saillants, joints sombres.
	var xt := k.x_ar - 0.05
	var largeur_porte := 0.6 * B if e_flexer else 0.55 * B
	var bas := maxf(k.h_tableau - k.T + 0.8, 0.8)
	var portes := [[bas, bas + 5.6]] if not e_flexer else [[bas, bas + 5.4], [bas + 6.4, fb - 1.4]]
	for porte: Array in portes:
		var z0: float = porte[0]
		var z1: float = porte[1]
		a.regler(Color.WHITE, "coque")
		a.boite(Vector3(xt, 0.0, 0.5 * (z0 + z1)), Vector3(0.12, largeur_porte, z1 - z0))
		a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
		for zz: float in [z0, z1]:
			a.boite(Vector3(xt - 0.07, 0.0, zz), Vector3(0.05, largeur_porte + 0.1, 0.1))
		for yy: float in [-0.5 * largeur_porte, 0.5 * largeur_porte]:
			a.boite(Vector3(xt - 0.07, yy, 0.5 * (z0 + z1)), Vector3(0.05, 0.1, z1 - z0))
	# Inscription de la compagnie sur le haut du bordé, noms, projecteurs.
	if not String(l.inscription_coque).is_empty():
		var hi := minf(0.72 * (fb - float(l.limite_coque_ar) - 0.3), 3.2)
		var zi := 0.5 * (fb + float(l.limite_coque_ar))
		# Au corps parallèle, un peu sur l'arrière du milieu (place habituelle du nom de compagnie des ferries).
		var xi := lerpf(k.x_epaule_ar, k.x_epaule_av, 0.3)
		inscription_bordee(c, l.inscription_coque, xi, zi, hi, l.inscription)
	var h_nom := 1.9 if e_flexer else 1.3
	noms(c, k.x_av - 0.085 * L, 0.5 * (float(l.limite_coque_av) + fb) + (0.0 if e_flexer else 0.2), h_nom,
			fb - 1.0 - 0.5 * h_nom, 1.3 if e_flexer else 1.0)
	c.projecteurs.append_array([Vector3(x1 + 3.0, 0.0, toit_timo - 3.0), Vector3(k.x_ar + 0.1 * L, 0.0, fb + 8.0),
			Vector3(x0 - 0.1 * L, 0.0, fb + 8.0)])


## Contour d'un étage rentré sur ses deux flancs entre xr0 et xr1 (niche des embarcations).
static func _contour_rentre(ar: float, av: float, dl: float, rayon: float, xr0: float, xr1: float,
		rentre: float) -> PackedVector2Array:
	var base := Atelier.contour_arrondi(ar, av, dl, rayon, 1.0, 2.3, 10)
	var resultat := PackedVector2Array()
	for q in base:
		resultat.append(q)
	# Remplacement des flancs : on retire la niche par différence de polygones.
	var niche_t := PackedVector2Array([Vector2(xr0, dl - rentre), Vector2(xr1, dl - rentre), Vector2(xr1, dl + 1.0),
			Vector2(xr0, dl + 1.0)])
	var niche_b := PackedVector2Array([Vector2(xr0, -dl - 1.0), Vector2(xr1, -dl - 1.0), Vector2(xr1, -dl + rentre),
			Vector2(xr0, -dl + rentre)])
	var r1 := Geometry2D.clip_polygons(resultat, niche_t)
	if r1.is_empty():
		return base
	var r2 := Geometry2D.clip_polygons(r1[0], niche_b)
	if r2.is_empty():
		return r1[0]
	return r2[0]


## Garde-corps du toit d'un étage (pont soleil) : rectangle de x0 à x1, demi-largeur `demi`, au niveau z.
static func garde_corps_toit(c: Chantier, x0: float, x1: float, demi: float, z: float) -> void:
	if x1 <= x0:
		return
	c.a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	c.a.garde_corps([Vector3(x1, -demi, z), Vector3(x0, -demi, z), Vector3(x0, demi, z), Vector3(x1, demi, z)],
			1.1, 1.6)
