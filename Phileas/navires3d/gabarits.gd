# ETDEL © 2026 — gabarits des navires 3D : pétrolier VLCC, rouliers à passagers (E-Flexer, 100 m), chalutier de 16 m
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
const PostesVue := preload("res://socle/postes_vue.gd")

const PETROLIER := "petrolier_vlcc"
const FERRY_COTE_D_OPALE := "ferry_cote_d_opale"
const FERRY_100M := "ferry_hiroshima"
const PECHE := "peche_chalutier"       # 0.18.0 : chalutier côtier de 16 m (petit navire de pêche)
const GABARITS: Array[String] = [PETROLIER, FERRY_COTE_D_OPALE, FERRY_100M, PECHE]

## Inclinaison des vitres de façade de la timonerie (haut vers l'avant) : 15°, comme la timonerie intérieure de la
## passerelle 3D (passerelle_3d.gd, INCLINAISON_VITRES).
const INCLINAISON_VITRES := 0.2617993877991494
const HAUTEUR_YEUX := PostesVue.HAUTEUR_YEUX     # m au-dessus du plancher et du pont des plages
## m : pavois et flancs autour des plages de manœuvre (audit 0.15.1, ETDEL : « ≈ 1 à 1,2 m », un homme debout au bordé
## doit voir l'eau et le bordé en se penchant ; ESTIME, hauteur usuelle des pavois, au moins 1 m : ILLC 1966 règle 25).
const PAVOIS_PLAGES := 1.2
const ORANGE_SOLAS := Color(0.96, 0.42, 0.07)     # embarcations de sauvetage (couleur très visible, SOLAS III/LSA)
const BLANC := Color(0.93, 0.93, 0.9)
const GRIS := Color(0.55, 0.56, 0.55)
const NOIR := Color(0.07, 0.07, 0.07)
const ACIER := Color(0.42, 0.44, 0.45)
## m : épaisseur des murs de la timonerie (faces intérieures, appuis), publiée dans modele.timonerie (ESTIME).
const EPAISSEUR_MURS := 0.12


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
	## 0.18.0 : atelier qui reçoit seulement la timonerie et les ailerons (passerelle de Phileas posée sur un modèle
	## tiers, navire_3d.gd, option « seulement_passerelle ») ; null : tout va dans `a`.
	var atelier_passerelle: Atelier = null
	var niveau := 1
	var livet := PackedVector3Array()
	var mats: Array[Dictionary] = []           # {x, y, bas, haut, vergue (demi-longueur, m), z_vergue}
	var volumes: Array[Dictionary] = []        # appuis : {x0, x1, y0, y1, haut}
	var etages: Array[Dictionary] = []         # étages de superstructure : {contour (x, y), z0, z1}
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
		PECHE:
			# Chalutier côtier de 16 m (0.18.0) : coque large et profonde, sections en V arrondies (grand bouchain), talon
			# de quille sous l'hélice, étrave inversée sans bulbe (chalutier jumeau du navire type : Baird Maritime,
			# Télémaque), arrière à tableau large et incliné hors de l'eau ; pont de travail à l'arrière au franc-bord,
			# shelter fermé de l'arrière de la timonerie à l'étrave (pont relevé, `gaillard`), au pont de la plage avant
			# (navire.toml), tonture devant la timonerie, pont avant large (lignes d'eau pleines au livet).
			# Proportions : navire.toml ([postes_de_vue], [silhouette]), ESTIME.
			var x_tonture := p.chateau_avant
			var tonture := 0.6
			# Le pont du shelter est le plancher de la timonerie (yeux − HAUTEUR_YEUX) ; il commence en avant de la plage
			# arrière, dont le plancher reste sur le pont de travail.
			var shelter := maxf(p.hauteur_oeil - HAUTEUR_YEUX - fb, 0.0)
			var x_shelter := p.chateau_arriere
			if not is_nan(p.plage_arriere_x):
				x_shelter = maxf(x_shelter, p.plage_arriere_x + 1.0)
			f.merge({"rayon_bouchain": 0.3 * B, "x_epaule_av": 0.05 * Lpp, "x_epaule_ar": -0.2 * Lpp,
					"p_av_bas": 1.4, "p_av_haut": 4.0, "q_av": 0.75, "p_ar": 2.2,
					"tableau_haut": 0.86, "tableau_bas": 0.12, "h_tableau": T + 0.25,
					"etrave": PackedVector2Array([Vector2(0.0, pp_av - 0.06 * Lpp), Vector2(0.5 * T, pp_av + 0.025 * Lpp),
						Vector2(T + 0.3, av), Vector2(H + shelter + tonture + 0.2, av - 0.3)]),
					"profil_arriere": PackedVector2Array([Vector2(0.0, pp_ar + 0.02 * Lpp),
						Vector2(0.5 * T, pp_ar - 0.01 * Lpp), Vector2(T + 0.25, ar + 0.15), Vector2(H + 0.2, ar)]),
					"tonture_av": tonture, "x_tonture_av": x_tonture,
					"gaillard": {"x": x_shelter, "dh": shelter}})
		_:
			# Roulier à passagers : avant fin à fort dévers, bulbe, bouchain vif ; arrière à tableau large et
			# légèrement immergé (lignes d'arbres d'un bi-hélice).
			var e_flexer := gabarit == FERRY_COTE_D_OPALE
			var tonture := 0.012 * L
			var x_tonture := av - 0.06 * L
			if not is_nan(p.plage_avant_x):
				x_tonture = maxf(p.plage_avant_x, x_tonture)
			f.merge({"rayon_bouchain": 0.065 * B, "x_epaule_av": 0.07 * Lpp, "x_epaule_ar": -0.17 * Lpp,
					"p_av_bas": 1.55, "p_av_haut": 2.8, "q_av": 1.0, "p_ar": 2.2,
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
			if e_flexer:
				# Classe E-Flexer (docs/recherches/j8_navires_3d.md § 3.2.1, point 9 : photographies P3, P7, P9) : lignes
				# d'eau fines en bas, très pleines et évasées au livet (pont presque à pleine largeur au droit de la
				# façade, avant arrondi en V sur les 20 derniers mètres) : épaule avant à 0,18 Lpp, exposant de 1,6 à la
				# quille à 7 au livet, variant comme le carré de la hauteur. Étrave et pont avant (0.15.1, remarque
				# d'ETDEL « son étrave ne remonte pas comme ça devant » ; profil relevé sur P1 et P8) : étrave droite,
				# inclinée de ≈ 23° sur la verticale, de la perpendiculaire avant à la flottaison jusqu'au bout du
				# pont ; pont d'amarrage avant bas et plat, sans tonture (P1 : haut du pavois avant à ≈ 0,4 de la
				# hauteur du toit), au franc-bord de navire.toml.
				f.merge({"x_epaule_av": 0.18 * Lpp, "p_av_bas": 1.6, "p_av_haut": 7.0, "exposant_hauteur": 2.0,
						"tonture_av": 0.0,
						"etrave": PackedVector2Array([Vector2(0.0, pp_av - 0.065 * Lpp),
							Vector2(0.2 * T, pp_av - 0.025 * Lpp), Vector2(0.72 * T, pp_av - 0.004 * Lpp),
							Vector2(T, pp_av), Vector2(H, av)])}, true)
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
	c.a.etiquette = "etage"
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
	c.etages.append({"contour": contour, "z0": z0, "z1": z1})


## Timonerie vue du dehors : plancher HAUTEUR_YEUX sous les yeux, allège à 1,0 m, vitres de 1,45 m inclinées de 15° vers
## l'avant, toit à 2,8 m avec visière ; façade à x + 1,2 m et fond à x − 5,0 m, comme la timonerie intérieure de la
## passerelle 3D (choix d'affichage, mêmes dimensions pour que l'une remplace l'autre) ; ailerons ouverts jusqu'aux
## feux de côté (y_aileron + 0,6 m), pavois de 1,1 m, posés sur le toit de la superstructure au-dessous et tenus par
## des consoles jusqu'à son flanc là où ils le dépassent. `interieur` : faces intérieures en plus (_coque_timonerie) ;
## `sans_timonerie` : volume vitré omis, toit compris ; `sans_ailerons` : ailerons omis ; `cotes` faux : côtés omis,
## la timonerie se prolonge par des ailerons fermés (_ailerons_fermes).
## Cotes publiées dans `c.timonerie` (modele.timonerie, repère navire, m) pour la vue 3D et le mobilier
## (vue3d/timonerie.gd) : x_avant, x_arriere, plancher, allege, linteau, plafond, toit, demi_largeur, recul (avancée
## du haut des vitres de façade), epaisseur_murs, cloisons_laterales (faux : ouverte sur les ailerons), porte_laterale
## ([x du milieu, largeur, hauteur] de la porte de chaque côté, avec des cloisons latérales) ; ailerons
## fermés : allege_ailerons et fenetres_plancher ; vitrage : bas des vitres de chaque pan, [a, b (Vector2, x et y du
## navire, dehors), allege, linteau], façade, côtés et fond, puis ailerons fermés. `fond_plein` : fond en cloison
## pleine (superstructure qui continue derrière la timonerie : E-Flexer), sans vitres ni montants. `fond` (0.18.0) : m
## du fond de la timonerie en arrière des yeux (5,0 m ; petit navire de pêche : sa timonerie courte).
static func timonerie(c: Chantier, demi: float, couleur: Color, ailerons := true, cotes := true,
		fond_plein := false, fond := 5.0) -> void:
	# 0.18.0 : passerelle seule (modèle tiers) : la timonerie et les ailerons vont dans l'atelier de la passerelle.
	var atelier := c.a
	if c.atelier_passerelle != null:
		c.a = c.atelier_passerelle
	_timonerie(c, demi, couleur, ailerons, cotes, fond_plein, fond)
	c.a = atelier


static func _timonerie(c: Chantier, demi: float, couleur: Color, ailerons: bool, cotes: bool,
		fond_plein: bool, fond := 5.0) -> void:
	c.a.etiquette = "timonerie"
	var p := c.p
	var a := c.a
	var plancher := p.hauteur_oeil - HAUTEUR_YEUX
	var allege := plancher + 1.0
	var linteau := plancher + 2.45
	var plafond := plancher + 2.65
	var toit := plancher + 2.8
	var x_av := p.x + 1.2
	var x_ar := p.x - fond
	var recul := tan(INCLINAISON_VITRES) * (linteau - allege)
	c.timonerie = {"x_avant": x_av, "x_arriere": x_ar, "plancher": plancher, "allege": allege, "linteau": linteau,
			"plafond": plafond, "toit": toit, "demi_largeur": demi, "recul": recul, "epaisseur_murs": EPAISSEUR_MURS,
			"cloisons_laterales": cotes, "fond_plein": fond_plein}
	var vitrage := [[Vector2(x_av, -demi), Vector2(x_av, demi), allege, linteau]]
	if cotes:
		for cote: float in [-1.0, 1.0]:
			vitrage.append([Vector2(x_ar, cote * demi), Vector2(x_av, cote * demi), allege, linteau])
	if not fond_plein:
		vitrage.append([Vector2(x_ar, -demi), Vector2(x_ar, demi), allege, linteau])
	c.timonerie["vitrage"] = vitrage
	if cotes:
		# Porte vers chaque aileron, dans la première travée du côté (entre le poteau d'angle et le premier montant,
		# _coque_timonerie) : [x du milieu, largeur, hauteur] (audit 0.15.1 : la porte du mobilier était posée devant les
		# vitres et un montant) ; 0,9 m de large au plus, jusqu'au linteau (ESTIME).
		var pas_cote := (x_av - x_ar) / maxi(roundi((x_av - x_ar) / 1.6), 2)
		var largeur_porte := minf(0.9, pas_cote - 0.3)
		c.timonerie["porte_laterale"] = [x_ar + 0.12 + 0.5 * (pas_cote - 0.165), largeur_porte, linteau - plancher]
	c.appui(x_ar - 0.3, x_av + recul + 0.6, demi + 0.3, toit + 0.2)
	if not c.sans_timonerie:
		var vitre := Color(couleur.r, couleur.g, couleur.b, 0.3)
		var plein := Color(couleur.r, couleur.g, couleur.b, 0.0)
		a.regler(plein, "facade")
		a.uv = Vector2(3.0, plancher)
		# Façade : bas plein, vitres inclinées, bandeau.
		a.uv2 = Vector2(-demi + 0.4, demi - 0.4)
		a.etiquette = "timonerie:allege"
		a.quad(Atelier.p(x_av, -demi, plancher), Atelier.p(x_av, demi, plancher), Atelier.p(x_av, demi, allege),
				Atelier.p(x_av, -demi, allege), Atelier.v(1.0, 0.0, 0.0))
		a.etiquette = "timonerie:vitre"
		a.couleur = vitre
		a.quad(Atelier.p(x_av, -demi, allege), Atelier.p(x_av, demi, allege),
				Atelier.p(x_av + recul, demi, linteau), Atelier.p(x_av + recul, -demi, linteau),
				Atelier.v(cos(INCLINAISON_VITRES), 0.0, -sin(INCLINAISON_VITRES)))
		a.etiquette = "timonerie:linteau"
		a.couleur = plein
		a.quad(Atelier.p(x_av + recul, -demi, linteau), Atelier.p(x_av + recul, demi, linteau),
				Atelier.p(x_av + recul, demi, toit), Atelier.p(x_av + recul, -demi, toit), Atelier.v(1.0, 0.0, 0.0))
		# Fond vitré (ou plein).
		a.etiquette = "timonerie:fond"
		a.couleur = plein if fond_plein else vitre
		a.quad(Atelier.p(x_ar, -demi, plancher), Atelier.p(x_ar, demi, plancher), Atelier.p(x_ar, demi, toit),
				Atelier.p(x_ar, -demi, toit), Atelier.v(-1.0, 0.0, 0.0))
		# Côtés vitrés (polygone qui suit l'inclinaison de la façade).
		a.etiquette = "timonerie:cote"
		var profil := PackedVector2Array([Vector2(x_ar, plancher), Vector2(x_av, plancher), Vector2(x_av, allege),
				Vector2(x_av + recul, linteau), Vector2(x_av + recul, toit), Vector2(x_ar, toit)])
		a.uv2 = Vector2(-(x_av - 0.3), -(x_ar + 0.3))
		var triangles := Geometry2D.triangulate_polygon(profil)
		for cote: float in ([-1.0, 1.0] if cotes else []):
			for k in range(0, triangles.size(), 3):
				var t0 := profil[triangles[k]]
				var t1 := profil[triangles[k + 1]]
				var t2 := profil[triangles[k + 2]]
				a.tri(Atelier.p(t0.x, cote * demi, t0.y), Atelier.p(t1.x, cote * demi, t1.y),
						Atelier.p(t2.x, cote * demi, t2.y), Atelier.v(0.0, cote, 0.0))
		a.uv = Vector2.ZERO
		a.uv2 = Vector2.ZERO
		# Toit et visière, garde-corps du toit (passerelle supérieure) : sur le pourtour du toit de la timonerie ; avec
		# des ailerons fermés, le toit se prolonge sur eux (leurs garde-corps en font le tour) et seul l'avant reste ici.
		# Dessous du plancher (audit 0.15.1 : là où la timonerie déborde du pont qui la porte, façade de l'E-Flexer, on
		# voyait dedans par-dessous).
		a.etiquette = "timonerie:plancher_dessous"
		a.regler(couleur, "peinture")
		a.boite(Vector3(0.5 * (x_ar + x_av), 0.0, plancher - 0.15), Vector3(x_av - x_ar, 2.0 * demi, 0.3))
		a.etiquette = "timonerie:toit"
		a.regler(couleur, "peinture")
		a.boite(Vector3(0.5 * (x_ar - 0.3 + x_av + recul + 0.7), 0.0, toit + 0.12),
				Vector3(x_av + recul + 0.7 - x_ar + 0.3, 2.0 * demi + 0.6, 0.25))
		a.etiquette = "timonerie:garde_corps"
		a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
		var y := demi + 0.1
		if cotes:
			a.garde_corps([Vector3(x_ar, -y, toit + 0.25), Vector3(x_av + recul + 0.5, -y, toit + 0.25),
					Vector3(x_av + recul + 0.5, y, toit + 0.25), Vector3(x_ar, y, toit + 0.25)], 1.0, 1.8)
		else:
			a.garde_corps([Vector3(x_av + recul + 0.5, -y, toit + 0.25), Vector3(x_av + recul + 0.5, y, toit + 0.25)],
					1.0, 1.8)
		if c.interieur:
			_coque_timonerie(c, demi, plancher, allege, linteau, x_av, x_ar, recul, cotes, fond_plein)
	if c.sans_ailerons or not ailerons:
		return
	# Ailerons : du flanc de la timonerie au feu de côté, ouverts, pavois blanc, main courante.
	var bout := p.y_aileron + 0.6
	var x0 := p.x - 1.6
	var x1 := x_av
	for cote: float in [-1.0, 1.0]:
		var milieu := cote * 0.5 * (demi + bout)
		var largeur := bout - demi
		a.etiquette = "aileron:plancher"
		a.regler(couleur, "peinture")
		a.boite(Vector3(0.5 * (x0 + x1), milieu, plancher - 0.15), Vector3(x1 - x0, largeur, 0.3))
		a.etiquette = "aileron:pavois"
		a.regler(couleur, "facade")
		a.boite(Vector3(x1, milieu, plancher + 0.55), Vector3(0.1, largeur, 1.1))
		a.boite(Vector3(x0, milieu, plancher + 0.55), Vector3(0.1, largeur, 1.1))
		a.boite(Vector3(0.5 * (x0 + x1), cote * bout, plancher + 0.55), Vector3(x1 - x0, 0.1, 1.1))
		a.regler(Color(0.45, 0.32, 0.2), "peinture", Atelier.DETAIL_FIN)
		a.boite(Vector3(0.5 * (x0 + x1), cote * bout, plancher + 1.12), Vector3(x1 - x0 + 0.1, 0.2, 0.06))
		# Consoles sous la partie de l'aileron qui dépasse la superstructure au-dessous (audit 0.15.1 : sur le ferry de
		# 100 m, elles finissaient dans le vide devant l'avant arrondi) : du bout de l'aileron jusqu'au flanc de la
		# superstructure, 3 m sous le plancher (ESTIME, une hauteur de pont), à l'abscisse de la console.
		a.etiquette = "aileron:console"
		a.regler(couleur.darkened(0.1), "peinture", Atelier.DETAIL_MOYEN)
		for x: float in [x0 + 0.3, x1 - 0.3]:
			var z_pied := plancher - 3.0
			var flanc := demi_superstructure(c, x, z_pied)
			if flanc > 0.0 and flanc < bout - 0.6:
				a.barre(Vector3(x, cote * (bout - 0.3), plancher - 0.3), Vector3(x, cote * (flanc - 0.05), z_pied), 0.25)
		c.volumes.append({"x0": x0, "x1": x1, "y0": minf(cote * demi, cote * bout),
				"y1": maxf(cote * demi, cote * bout), "haut": plancher})


## Timonerie vue de l'intérieur (navire joué) : les murs du dehors n'ont qu'une face, tournée vers l'extérieur, et
## disparaissent vus du dedans ; on ajoute leurs faces intérieures sous l'allège et au-dessus du linteau, l'appui de
## l'allège et le dessous du linteau (épaisseur des murs : sans eux, une fente ouverte sur le dehors), le plafond
## sombre (pas d'éblouissement la nuit) à 2,65 m, le plancher, et les montants des vitres (vrais secteurs aveugles :
## 9 cm tous les 1,6 m environ, nombre impair de vitres de façade pour qu'une vitre, pas un montant, soit dans l'axe ;
## ESTIME, comme la timonerie de J12a), posés sur l'appui et montant jusqu'au linteau ; poteaux d'angle. Les vitres
## sont des ouvertures : le monde est vu sans reflet. Mobilier (pupitres, sièges) : à la vue 3D. Sans côtés (`cotes`
## faux) : faces, plafond et plancher vont jusqu'aux ailerons fermés, qui portent les montants de jonction.
static func _coque_timonerie(c: Chantier, demi: float, plancher: float, allege: float, linteau: float, x_av: float,
		x_ar: float, recul: float, cotes := true, fond_plein := false) -> void:
	var a := c.a
	var plafond := plancher + 2.65
	var e := EPAISSEUR_MURS
	var murs := Color(0.62, 0.63, 0.62)
	var montant := Color(0.12, 0.13, 0.14)
	var dedans_av := x_av - e
	var dedans_ar := x_ar + e
	var dl := demi - e
	var yi := dl if cotes else demi             # étendue des faces intérieures (jusqu'aux ailerons fermés)
	a.regler(murs, "peinture")
	# Façade : sous l'allège (verticale) et son appui, au-dessus du linteau (en retrait de l'inclinaison) et son
	# dessous.
	a.etiquette = "timonerie:allege"
	a.quad(Atelier.p(dedans_av, -yi, plancher), Atelier.p(dedans_av, yi, plancher), Atelier.p(dedans_av, yi, allege),
			Atelier.p(dedans_av, -yi, allege), Atelier.v(-1.0, 0.0, 0.0))
	a.quad(Atelier.p(dedans_av, -yi, allege), Atelier.p(x_av, -yi, allege), Atelier.p(x_av, yi, allege),
			Atelier.p(dedans_av, yi, allege), Vector3.UP)
	a.etiquette = "timonerie:linteau"
	a.quad(Atelier.p(dedans_av + recul, -yi, linteau), Atelier.p(dedans_av + recul, yi, linteau),
			Atelier.p(dedans_av + recul, yi, plafond), Atelier.p(dedans_av + recul, -yi, plafond),
			Atelier.v(-1.0, 0.0, 0.0))
	a.quad(Atelier.p(dedans_av + recul, -yi, linteau), Atelier.p(x_av + recul, -yi, linteau),
			Atelier.p(x_av + recul, yi, linteau), Atelier.p(dedans_av + recul, yi, linteau), Vector3.DOWN)
	# Fond plein : cloison du plancher au plafond.
	if fond_plein:
		a.etiquette = "timonerie:fond"
		a.quad(Atelier.p(dedans_ar, -yi, plancher), Atelier.p(dedans_ar, yi, plancher), Atelier.p(dedans_ar, yi, plafond),
				Atelier.p(dedans_ar, -yi, plafond), Atelier.v(1.0, 0.0, 0.0))
	# Fond et côtés : sous l'allège et au-dessus du linteau, appuis et dessous de linteau.
	for bande: Vector2 in [Vector2(plancher, allege), Vector2(linteau, plafond)]:
		var bas := bande.x < allege
		a.etiquette = "timonerie:allege" if bas else "timonerie:linteau"
		if not fond_plein:
			a.quad(Atelier.p(dedans_ar, -yi, bande.x), Atelier.p(dedans_ar, yi, bande.x),
					Atelier.p(dedans_ar, yi, bande.y), Atelier.p(dedans_ar, -yi, bande.y), Atelier.v(1.0, 0.0, 0.0))
			var z_fond := allege if bas else linteau
			a.quad(Atelier.p(x_ar, -yi, z_fond), Atelier.p(dedans_ar, -yi, z_fond), Atelier.p(dedans_ar, yi, z_fond),
					Atelier.p(x_ar, yi, z_fond), Vector3.UP if bas else Vector3.DOWN)
		var z_bord := allege if bas else linteau
		var avant := dedans_av if bas else dedans_av + recul
		var avant_dehors := x_av if bas else x_av + recul
		for cote: float in ([-1.0, 1.0] if cotes else []):
			a.quad(Atelier.p(dedans_ar, cote * dl, bande.x), Atelier.p(avant, cote * dl, bande.x),
					Atelier.p(avant, cote * dl, bande.y), Atelier.p(dedans_ar, cote * dl, bande.y),
					Atelier.v(0.0, -cote, 0.0))
			a.quad(Atelier.p(x_ar, cote * dl, z_bord), Atelier.p(avant_dehors, cote * dl, z_bord),
					Atelier.p(avant_dehors, cote * demi, z_bord), Atelier.p(x_ar, cote * demi, z_bord),
					Vector3.UP if bas else Vector3.DOWN)
	# Plafond et plancher.
	a.etiquette = "timonerie:plafond"
	a.regler(Color(0.16, 0.17, 0.18), "peinture")
	a.quad(Atelier.p(dedans_ar, -yi, plafond), Atelier.p(dedans_av + recul, -yi, plafond),
			Atelier.p(dedans_av + recul, yi, plafond), Atelier.p(dedans_ar, yi, plafond), Vector3.DOWN)
	a.etiquette = "timonerie:plancher"
	a.regler(Color(0.09, 0.1, 0.11), "peinture")
	a.quad(Atelier.p(dedans_ar, -yi, plancher + 0.01), Atelier.p(dedans_av, -yi, plancher + 0.01),
			Atelier.p(dedans_av, yi, plancher + 0.01), Atelier.p(dedans_ar, yi, plancher + 0.01), Vector3.UP)
	# Montants de façade (inclinés comme les vitres, posés sur l'appui de l'allège, jusqu'au linteau), des côtés et du
	# fond ; poteaux d'angle. Sans côtés, les montants des deux bouts sont ceux des ailerons fermés (jonction).
	a.etiquette = "timonerie:montant"
	a.regler(montant, "peinture")
	var hauteur_vitre := (linteau - allege) / cos(INCLINAISON_VITRES)
	var nombre := maxi(roundi(2.0 * demi / 1.6), 3)
	if nombre % 2 == 0:
		nombre += 1
	for k in nombre + 1:
		if not cotes and (k == 0 or k == nombre):
			continue
		var y := clampf(-demi + 2.0 * demi * k / nombre, -demi + 0.045, demi - 0.045)
		a.boite(Vector3(x_av + 0.5 * recul - 0.06, y, 0.5 * (allege + linteau)), Vector3(0.12, 0.09, hauteur_vitre),
				0.0, -INCLINAISON_VITRES)
	var nombre_cote := maxi(roundi((x_av - x_ar) / 1.6), 2)
	for cote: float in ([-1.0, 1.0] if cotes else []):
		for k in range(0, nombre_cote):
			var x := x_ar + 0.06 if k == 0 else x_ar + (x_av - x_ar) * k / nombre_cote
			a.boite(Vector3(x, cote * (demi - 0.06), 0.5 * (allege + linteau)),
					Vector3(0.12 if k == 0 else 0.09, 0.12, linteau - allege))
	for k in range(1, nombre if not fond_plein else 1):
		var y := -demi + 2.0 * demi * k / nombre
		a.boite(Vector3(x_ar + 0.06, y, 0.5 * (allege + linteau)), Vector3(0.12, 0.09, linteau - allege))


## m : demi-largeur de la superstructure (étages dessinés par `etage`) à l'abscisse x et à la hauteur z ; 0 s'il n'y en
## a pas.
static func demi_superstructure(c: Chantier, x: float, z: float) -> float:
	var largeur := 0.0
	for e: Dictionary in c.etages:
		if z < float(e["z0"]) - 0.01 or z > float(e["z1"]) + 0.01:
			continue
		largeur = maxf(largeur, demi_contour(e["contour"], x))
	return largeur


## Plus grande |y| des points du contour (x, y) coupé par la droite d'abscisse x ; 0 hors du contour.
static func demi_contour(contour: PackedVector2Array, x: float) -> float:
	var largeur := 0.0
	var n := contour.size()
	for i in n:
		var a := contour[i]
		var b := contour[(i + 1) % n]
		if absf(b.x - a.x) < 1e-9:
			if absf(a.x - x) < 1e-6:
				largeur = maxf(largeur, maxf(absf(a.y), absf(b.y)))
			continue
		if (a.x - x) * (b.x - x) > 0.0:
			continue
		var t := (x - a.x) / (b.x - a.x)
		largeur = maxf(largeur, absf(lerpf(a.y, b.y, t)))
	return largeur


## Cheminée : section en super-ellipse (longueur selon x, demi-largeur), inclinée vers l'arrière de `quete` (rad),
## aux couleurs de la livrée (cheminée, bande, haut), sans dessin ; tuyaux d'échappement.
static func cheminee(c: Chantier, x_centre: float, y_centre: float, longueur: float, demi: float, z0: float,
		z1: float, quete := 0.12, tuyaux := 3) -> void:
	c.a.etiquette = "cheminee"
	var a := c.a
	var l := c.livree
	a.debut_piece("cheminee:caisson")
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
	a.fin_piece()
	a.regler(Color(0.2, 0.2, 0.2), "metal", Atelier.DETAIL_MOYEN)
	for k in tuyaux:
		var px := x_centre + dz - 0.15 * longueur + 0.3 * longueur * (float(k) / maxf(tuyaux - 1, 1)) - 0.1 * longueur
		var r := clampf(0.05 * longueur, 0.25, 0.8)
		a.cylindre(Vector3(px, y_centre + (0.25 * demi if k % 2 == 0 else -0.25 * demi), z1 - 1.0),
				Vector3(px - 0.4, y_centre + (0.25 * demi if k % 2 == 0 else -0.25 * demi), z1 + 1.2), r, r, 10)
	c.appui(x_centre - 0.5 * longueur, x_centre + 0.5 * longueur, demi + absf(y_centre), z1)


## Mât de signaux : fût conique de z0 à z1, vergue, plate-forme de radar ; enregistré pour accrocher les feux.
static func mat(c: Chantier, x: float, y: float, z0: float, z1: float, rayon: float, couleur: Color,
		vergue := 0.0) -> void:
	c.a.etiquette = "mat"
	var a := c.a
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x, y, z0), Vector3(x, y, z1), rayon, rayon * 0.55, 10)
	var zv := z1 - 0.15 * (z1 - z0)
	if vergue > 0.0:
		a.barre(Vector3(x, y - vergue, zv), Vector3(x, y + vergue, zv), 0.22)
	c.mats.append({"x": x, "y": y, "bas": z0, "haut": z1, "vergue": vergue, "z_vergue": zv if vergue > 0.0 else z1})


## Antenne radar (barre tournante sur son socle), longueur `longueur` m, au point (x, y, z).
static func radar(c: Chantier, x: float, y: float, z: float, longueur: float, cap := 0.0) -> void:
	c.a.etiquette = "radar"
	var a := c.a
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x, y, z + 0.3), Vector3(0.8, 0.8, 0.6))
	a.boite(Vector3(x, y, z + 0.8), Vector3(0.35, longueur, 0.35), cap)


## m au-dessus du bas d'une embarcation de longueur `longueur` (embarcation()) : haut de son toit aux points de
## levage, à ± 0,32 de sa longueur du milieu (garants des bossoirs).
static func haut_embarcation(longueur: float) -> float:
	return 0.21 * longueur


## Embarcation de sauvetage fermée (orange) au point (x, y, z) (bas de la coque), longueur L, avant vers l'avant.
static func embarcation(c: Chantier, x: float, y: float, z: float, longueur: float, assiette := 0.0,
		couleur := ORANGE_SOLAS) -> void:
	c.a.etiquette = "embarcation"
	var a := c.a
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	var h := 0.11 * longueur
	a.ellipsoide(Vector3(x, y, z + h), Vector3(0.5 * longueur, 0.17 * longueur, h), 14, 6, assiette, -h)
	a.regler(couleur.lightened(0.08), "peinture", Atelier.DETAIL_MOYEN)
	a.ellipsoide(Vector3(x, y, z + h + 0.02 * longueur * cos(assiette)),
			Vector3(0.42 * longueur, 0.15 * longueur, 0.13 * longueur), 14, 6, assiette)


## Bossoirs d'une embarcation (deux bras qui surplombent le bordé) : fût du pont `z_pont` à `z_haut`, bras jusqu'à
## l'aplomb de l'embarcation, garant jusqu'au toit de l'embarcation `z_croc` (audit 0.15.1 : il s'arrêtait 0,2 m
## au-dessus). Apparaux moyens, comme l'embarcation qu'ils portent (au niveau de rendu compatibilité et au-delà de
## 900 m, l'embarcation ne doit pas flotter seule).
static func bossoirs(c: Chantier, x: float, y_pont: float, y_embarcation: float, z_pont: float, z_haut: float,
		longueur: float, z_croc: float) -> void:
	c.a.etiquette = "bossoirs"
	var a := c.a
	a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
	for dx: float in [-0.32 * longueur, 0.32 * longueur]:
		a.barre(Vector3(x + dx, y_pont, z_pont), Vector3(x + dx, y_pont, z_haut + 0.15), 0.3)
		a.barre(Vector3(x + dx, y_pont, z_haut), Vector3(x + dx, y_embarcation, z_haut + 0.4), 0.25)
		a.barre(Vector3(x + dx, y_embarcation, z_haut + 0.5), Vector3(x + dx, y_embarcation, z_croc - 0.05), 0.05)


## Radeaux de sauvetage en conteneurs (cylindres blancs) sur leur ber, de x0 vers l'avant.
static func radeaux(c: Chantier, x0: float, y: float, z: float, nombre: int) -> void:
	c.a.etiquette = "radeaux"
	var a := c.a
	a.regler(BLANC, "peinture", Atelier.DETAIL_FIN)
	for k in nombre:
		var x := x0 + 1.9 * k
		a.cylindre(Vector3(x - 0.75, y, z + 0.45), Vector3(x + 0.75, y, z + 0.45), 0.42, 0.42, 10)
	a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	a.boite(Vector3(x0 + 0.95 * (nombre - 1), y, z + 0.08), Vector3(1.9 * nombre, 1.0, 0.16))


## Bitte double (deux fûts sur une semelle).
static func bitte(c: Chantier, x: float, y: float, z: float, cap := 0.0, r := 0.3) -> void:
	c.a.etiquette = "bitte"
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
	c.a.etiquette = "treuil"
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
	c.a.etiquette = "manche"
	var a := c.a
	a.regler(BLANC, "peinture", Atelier.DETAIL_FIN)
	a.cylindre(Vector3(x, y, z), Vector3(x, y, z + h), r, r, 8)
	a.cylindre(Vector3(x, y, z + h), Vector3(x, y, z + h + 0.5 * r), 2.0 * r, 1.0 * r, 8)


## Grue : fût, cabine, flèche de `portee` m orientée selon `cap` (rad), relevée de `relevage` (rad).
static func grue(c: Chantier, x: float, y: float, z: float, fut: float, portee: float, cap: float,
		relevage: float, couleur: Color) -> void:
	c.a.etiquette = "grue"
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
	c.a.etiquette = "garde_corps_livet"
	var pts := points_livet(c, x0, x1, 2.5)
	if pts.size() < 2:
		return
	c.a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	c.a.garde_corps(pts, 1.0, 1.6)
	c.a.garde_corps(miroir(pts), 1.0, 1.6)


## Pavois (muraille au-dessus du livet) de x0 à x1, hauteur h : face extérieure dans la livrée de la coque, face
## intérieure blanche, lisse de couronnement.
static func pavois(c: Chantier, x0: float, x1: float, h: float) -> void:
	c.a.etiquette = "pavois"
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
	a.etiquette = "plateforme_radar"
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat + 1.0, 0.0, toit + 3.2), Vector3(3.0, 5.0, 0.2))
	radar(c, x_mat + 1.5, -1.6, toit + 3.3, 4.0)
	radar(c, x_mat + 1.5, 1.6, toit + 3.3, 6.0)
	# Pont : tuyautages, passerelle de circulation, manifold, grues, trous d'homme.
	var x_av_pont := x_gaillard - 1.0
	var x_ar_pont := x1 + 1.0
	# Tuyautages : aux deux bouts, coude vers le pont (audit 0.15.1 : tubes ouverts finissant en l'air).
	a.etiquette = "tuyautages"
	for ligne: Array in [[-2.4, 0.9, 0.38, Color(0.62, 0.63, 0.6)], [-1.2, 0.9, 0.38, Color(0.62, 0.63, 0.6)],
			[0.0, 0.9, 0.38, Color(0.62, 0.63, 0.6)], [1.2, 0.9, 0.38, Color(0.62, 0.63, 0.6)],
			[3.0, 0.7, 0.18, Color(0.75, 0.2, 0.15)], [-3.6, 0.6, 0.15, Color(0.85, 0.85, 0.82)]]:
		var y: float = ligne[0]
		var zt: float = fb + float(ligne[1])
		var r: float = ligne[2]
		a.regler(ligne[3], "peinture", Atelier.DETAIL_MOYEN)
		a.tube([Vector3(x_ar_pont, y, fb), Vector3(x_ar_pont, y, zt), Vector3(x_av_pont, y, zt), Vector3(x_av_pont, y, fb)],
				r, 8 if r > 0.2 else 6)
	var x := x_ar_pont
	# Supports (audit 0.15.1 : petits apparaux, ils disparaissaient au-delà de 900 m et laissaient les tuyaux flotter ;
	# la ligne blanche à −3,6 m les dépassait) : sous les cinq lignes, jusqu'au bas des tuyaux.
	a.etiquette = "supports_tuyautages"
	a.regler(ACIER, "peinture", Atelier.DETAIL_MOYEN)
	while x < x_av_pont:
		a.boite(Vector3(x, -0.3, fb + 0.28), Vector3(0.3, 7.4, 0.56))
		x += 6.0
	# Passerelle de circulation (catwalk) sur poteaux, au-dessus des tuyautages, garde-corps : de la façade du château
	# à la cloison du gaillard (audit 0.15.1 : elle s'arrêtait à 1 m de l'un et de l'autre, en l'air ; poteaux en
	# apparaux moyens comme elle).
	var zc := fb + 2.4
	a.etiquette = "passerelle_circulation"
	a.regler(Color(0.8, 0.8, 0.78), "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(0.5 * (x1 + x_gaillard + 0.2), -0.5, zc), Vector3(x_gaillard + 0.2 - x1, 1.4, 0.15))
	a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
	x = x_ar_pont
	while x < x_av_pont:
		a.barre(Vector3(x, -0.5, fb), Vector3(x, -0.5, zc), 0.18)
		x += 12.0
	a.barre(Vector3(x_av_pont, -0.5, fb), Vector3(x_av_pont, -0.5, zc), 0.18)
	a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	a.garde_corps([Vector3(x1, -1.2, zc), Vector3(x_gaillard, -1.2, zc)], 1.0, 3.0)
	a.garde_corps([Vector3(x1, 0.2, zc), Vector3(x_gaillard, 0.2, zc)], 1.0, 3.0)
	# Manifold au milieu (un peu en arrière de la perpendiculaire du milieu, disposition usuelle), deux bords.
	var xm := -0.01 * L
	a.etiquette = "manifold"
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
		# Poteaux de la plate-forme (audit 0.15.1 : elle flottait à 2,5 m du pont).
		for dx: float in [-6.2, -2.0, 2.0, 6.2]:
			for dy: float in [-0.6, 0.6]:
				a.barre(Vector3(xm + dx, cote * (demi - 4.6) + dy, fb), Vector3(xm + dx, cote * (demi - 4.6) + dy,
						fb + 2.55), 0.14)
	for cote: float in [-1.0, 1.0]:
		grue(c, xm - 9.0, cote * (demi - 6.0), fb, 5.5, 0.075 * L, PI if cote < 0.0 else PI, 0.12, BLANC)
	# Trous d'homme et soupapes des citernes (cinq citernes en long, trois en large : disposition des VLCC).
	a.etiquette = "trous_homme"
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
	pavois(c, x_gaillard - 0.3, k.x_av, PAVOIS_PLAGES)
	garde_corps_livet(c, k.x_ar + 0.5, x_dunette - 0.5)
	# Garde-corps du tableau sur la dunette (intégration 0.15.0 : vu de la plage arrière, rien au bord du tableau).
	var x_tableau := k.x_ar + 0.4
	var z_tableau := k.hauteur_pont(x_tableau)
	var y_tableau := maxf(k.demi_largeur(x_tableau, z_tableau - 0.05) - 0.2, 0.5)
	a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
	a.garde_corps([Vector3(x_tableau, -y_tableau, z_tableau), Vector3(x_tableau, y_tableau, z_tableau)], 1.0, 1.6)
	# Gaillard : guindeaux, treuils, bittes, mât avant (feu de mât avant, mouillage).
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
	mat(c, x_mat_av, 0.0, z_gaillard, haut_mat_av, 0.6, BLANC, 2.5)
	a.etiquette = "plateforme_mat_avant"
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat_av, 0.0, z_gaillard + 0.05 * L), Vector3(2.4, 2.4, 0.15))
	# Ancres dans leurs écubiers (sous le gaillard, des deux bords).
	for cote: float in [-1.0, 1.0]:
		var xa := k.x_av - 0.035 * L
		var za := z_gaillard - 2.4
		var ya := k.demi_largeur(xa, za)
		a.etiquette = "ancre"
		a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
		a.boite(Vector3(xa, cote * (ya + 0.15), za), Vector3(3.2, 0.5, 2.4), cote * 0.2)
	# Dunette : treuils, bittes, mât de pavillon ; embarcation à chute libre sur sa rampe, canot de secours.
	for cote: float in [-1.0, 1.0]:
		treuil(c, k.x_ar + 0.035 * L, cote * 0.2 * B, z_dunette, 4.0, Color(0.25, 0.35, 0.5))
		treuil(c, x_dunette - 0.03 * L, cote * 0.28 * B, z_dunette, 3.5, Color(0.25, 0.35, 0.5))
		bitte(c, k.x_ar + 0.015 * L, cote * 0.33 * B, z_dunette)
	a.etiquette = "mat_pavillon"
	a.regler(BLANC, "peinture", Atelier.DETAIL_FIN)
	a.cylindre(Vector3(k.x_ar + 1.2, 0.0, z_dunette), Vector3(k.x_ar + 1.2, 0.0, z_dunette + 6.0), 0.08, 0.05, 6)
	var x_cl := x_cheminee - 0.03 * L - 6.0
	var z_cl := fb + 2.0 * pas
	a.etiquette = "rampe_chute_libre"
	a.regler(ACIER, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_cl, 0.0, z_cl - 0.6), Vector3(10.0, 4.4, 0.4), 0.0, 0.5)
	# Poteaux jusqu'au dessous de la rampe inclinée (audit 0.15.1 : le poteau avant s'arrêtait 0,4 m dessous).
	for yy: float in [-2.0, 2.0]:
		for dx: float in [4.0, -4.0]:
			var dessous_rampe := z_cl - 0.6 + dx * tan(0.5) - 0.2 / cos(0.5)
			a.barre(Vector3(x_cl + dx, yy, z_dunette), Vector3(x_cl + dx, yy, dessous_rampe + 0.1), 0.4)
	embarcation(c, x_cl, 0.0, z_cl - 0.2, 9.0, 0.5)
	for cote: float in [-1.0, 1.0]:
		var yb := cote * (demi_chateau + 1.8)
		embarcation(c, x0 + 6.0, yb, fb + pas * 1.4, 6.5)
		# Bossoirs du pont principal le long du château (audit 0.15.1 : fûts partant du haut du premier niveau, dans le
		# vide).
		bossoirs(c, x0 + 6.0, cote * (demi_chateau + 0.25), yb, fb, fb + pas * 2.6, 6.5,
				fb + pas * 1.4 + haut_embarcation(6.5))
		radeaux(c, x0 + 12.0, cote * (demi_chateau + 1.5), fb, 3)
		# Grues de vivres sur le toit du tambour des machines, flèche vers le bord (audit 0.15.1 : posées 2 m en dehors
		# du tambour, à 11 m au-dessus du pont).
		grue(c, x0 - 2.0, cote * (demi_tambour - 1.0), fb + 4.0 * pas, 2.5, 9.0, PI * 0.5 * cote, 0.3, BLANC)
	# Projecteurs de pont.
	c.projecteurs.append_array([Vector3(x_mat_av, 0.0, z_gaillard + 0.05 * L), Vector3(xm, 0.0, fb + 12.0),
			Vector3(x1 + 0.5, 0.0, fb + 4.0 * pas), Vector3(0.3 * L, 0.0, fb + 10.0),
			Vector3(-0.2 * L, 0.0, fb + 10.0)])


# --- Chalutier côtier de 16 m (0.18.0) ---------------------------------------------------------------------------

## Hauteurs des pavois du chalutier : x pont de travail, y pont du shelter. 1,1 m (appui d'un homme debout, comme
## PAVOIS_PLAGES : ESTIME), réduits pour que l'œil de la timonerie dépasse le haut du pavois de l'étrave et l'œil de la plage
## arrière celui du pont de travail d'au moins 0,5 m (ESTIME : hauteur d'appui d'un pavois de chalutier, vue dégagée dessus).
static func pavois_peche(p: Protocole.Passerelle, k: Coque) -> Vector2:
	var travail := 1.1
	if not is_nan(p.plage_arriere_hauteur):
		travail = minf(travail, p.plage_arriere_hauteur - 0.5 - k.hauteur_pont(p.plage_arriere_x))
	return Vector2(maxf(travail, 0.3), maxf(minf(1.1, p.hauteur_oeil - 0.5 - k.hauteur_pont(k.x_av)), 0.3))


## Chalutier côtier de 16 m (chalutier coquillier de la Manche, navire.toml peche_chalutier) : pont de travail à
## l'arrière entre deux pavois, shelter fermé à l'avant, timonerie courte posée sur le shelter (vitres tout autour, sans
## aileron : postes de côté contre les vitres latérales), mât sur le toit (feux de mât, de pêche, de mouillage et colonne
## de signalisation ; vergue de la drisse des marques), radar et radeau sur le toit, échappement derrière la timonerie,
## deux treuils de chalut au pied du shelter, enrouleur de filet, portique arrière (poulies, panneaux de chalut
## accrochés, mât de feux sur la traverse : feu de poupe et éclairage du pont de travail). Disposition courante des
## chalutiers côtiers de 16 m (pas de plan publié du navire type ; Baird Maritime : treuils de chalut, enrouleurs) :
## ESTIME.
static func peche(c: Chantier) -> void:
	var pavois_h := pavois_peche(c.p, c.coque)
	var a := c.a
	var p := c.p
	var k := c.coque
	var l := c.livree
	var B := c.description.B
	var fb := p.franc_bord
	var blanc := l.superstructure
	var plancher := p.hauteur_oeil - HAUTEUR_YEUX
	var toit := plancher + 2.8
	var demi_timo := 0.3 * B
	# Timonerie : façade 1,2 m devant les yeux (comme les autres gabarits), fond 0,2 m en avant de l'arrière du shelter.
	var fond := clampf(p.x - (k.gaillard["x"] + 0.2), 1.5, 5.0)
	timonerie(c, demi_timo, blanc, false, true, false, fond)
	var x_mat := p.x - 0.6
	# Mât sur le toit de la timonerie (feux : pytheas/serveur/feux_navire.py, petit navire), vergue au-dessus du feu de
	# mât (drisse des marques de jour au bout tribord de la vergue) ; radar en avant du mât, radeau sur l'arrière du toit.
	mat(c, x_mat, 0.0, toit + 0.25, toit + 4.2, 0.13, BLANC, 0.8)
	radar(c, p.x + 0.8, 0.0, toit + 0.245, 1.6)
	radeaux(c, p.x - fond + 0.9, -(demi_timo - 0.6), toit + 0.245, 1)
	# Échappement : tuyau au coin tribord arrière de la timonerie, du bord du shelter au-dessus du toit, haut noir (hors
	# de l'axe de la vue vers l'arrière, en arrière des treuils de chalut).
	var x_echappement := p.x - fond - 0.18
	var y_echappement := demi_timo - 0.25
	var z_shelter := k.hauteur_pont(x_echappement)
	a.etiquette = "cheminee"
	a.regler(l.cheminee, "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x_echappement, y_echappement, z_shelter), Vector3(x_echappement, y_echappement, toit + 0.6),
			0.16, 0.16, 10)
	a.etiquette = "cheminee:haut"
	a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x_echappement, y_echappement, toit + 0.6), Vector3(x_echappement, y_echappement, toit + 1.0),
			0.16, 0.14, 10)
	# Shelter : porte dans sa cloison arrière, garde-corps de son pont au-dessus du pont de travail.
	var x_cloison: float = k.gaillard["x"]
	a.etiquette = "porte_shelter"
	a.regler(Color(0.3, 0.32, 0.33), "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_cloison - 0.12, -0.35 * B, fb + 0.95), Vector3(0.24, 0.7, 1.9))
	# Garde-corps au bord arrière du pont du shelter, de chaque côté de la timonerie.
	var x_rail := x_cloison + 0.45
	var pont_rail := k.hauteur_pont(x_rail)
	var y_shelter := k.demi_largeur(x_rail, pont_rail - 0.05) - 0.4
	if y_shelter > demi_timo + 0.8:
		a.etiquette = "garde_corps_shelter"
		a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
		for cote: float in [-1.0, 1.0]:
			a.garde_corps([Vector3(x_rail, cote * (demi_timo + 0.3), pont_rail), Vector3(x_rail, cote * y_shelter, pont_rail)],
					1.0, 1.2)
	# Manches à air sur le pont du shelter, devant la timonerie.
	var x_manche := 0.5 * (p.x + 1.2 + k.x_av)
	for cote: float in [-1.0, 1.0]:
		manche(c, x_manche, cote * 0.12 * B, k.hauteur_pont(x_manche), 0.7, 0.12)
	# Pavois (1,1 m au plus, voir pavois_peche) : pont de travail et pont du shelter ; lisse du tableau.
	pavois(c, k.x_ar, x_cloison + 0.2, pavois_h.x)
	pavois(c, x_cloison + 0.2, k.x_av, pavois_h.y)
	garde_corps_tableau(c)
	# Flanc du shelter à sa cloison arrière : le livet y monte d'un coup et les pavois, posés sur des points du livet
	# espacés de 0,8 m, laissent un vide triangulaire ; tôle verticale au bordé, du pont de travail au haut du pavois du
	# shelter (dehors aux couleurs de la coque, dedans blanc).
	a.etiquette = "flanc_shelter"
	var x0_flanc := x_cloison - 0.9
	var x1_flanc := x_cloison + 0.9
	var haut_flanc := k.hauteur_pont(x1_flanc) + pavois_h.y
	for cote: float in [-1.0, 1.0]:
		var y0 := cote * k.demi_largeur(x0_flanc, fb - 0.05)
		var y1 := cote * k.demi_largeur(x1_flanc, fb - 0.05)
		var dehors := Atelier.v(0.0, cote, 0.0)
		var b0 := Atelier.p(x0_flanc, y0, fb - 0.05)
		var b1 := Atelier.p(x1_flanc, y1, fb - 0.05)
		var h0 := Atelier.p(x0_flanc, y0, fb + pavois_h.x)
		var h1 := Atelier.p(x1_flanc, y1, haut_flanc)
		a.regler(Color.WHITE, "coque")
		a.quad(b0, b1, h1, h0, dehors)
		a.regler(BLANC, "peinture")
		a.quad(b0, b1, h1, h0, -dehors)
	# Treuils de chalut au pied du shelter, enrouleur de filet au milieu du pont de travail.
	for cote: float in [-1.0, 1.0]:
		treuil(c, x_cloison - 0.75, cote * 0.21 * B, fb, 1.3, Color(0.15, 0.3, 0.5))
	var x_enrouleur := x_cloison - 0.42 * (x_cloison - k.x_ar)
	var demi_enrouleur := 0.23 * B
	a.etiquette = "enrouleur"
	a.regler(Color(0.15, 0.3, 0.5), "peinture", Atelier.DETAIL_MOYEN)
	for cote: float in [-1.0, 1.0]:
		a.boite(Vector3(x_enrouleur, cote * demi_enrouleur, fb + 0.7), Vector3(1.0, 0.12, 1.4))
	a.cylindre(Vector3(x_enrouleur, -demi_enrouleur, fb + 0.85), Vector3(x_enrouleur, demi_enrouleur, fb + 0.85), 0.3,
			0.3, 12)
	a.etiquette = "enrouleur:filet"
	a.regler(Color(0.12, 0.35, 0.22), "peinture", Atelier.DETAIL_MOYEN)
	a.cylindre(Vector3(x_enrouleur, -demi_enrouleur + 0.08, fb + 0.85),
			Vector3(x_enrouleur, demi_enrouleur - 0.08, fb + 0.85), 0.55, 0.55, 14)
	# Portique arrière : deux montants au pont, traverse, poulies, panneaux de chalut accrochés, mât de feux sur la
	# traverse (feux de poupe et du pont de travail, aux positions publiées).
	var x_portique := k.x_ar + 0.7
	var z_pied := k.hauteur_pont(x_portique)
	var y_montant := absf(y_dans(c, x_portique, 0.47 * B, 0.3))
	var z_traverse := fb + 4.5
	a.etiquette = "portique"
	a.regler(Color(0.85, 0.55, 0.12), "peinture")
	for cote: float in [-1.0, 1.0]:
		a.barre(Vector3(x_portique, cote * y_montant, z_pied), Vector3(x_portique, cote * y_montant, z_traverse), 0.25)
	a.barre(Vector3(x_portique, -y_montant - 0.12, z_traverse), Vector3(x_portique, y_montant + 0.12, z_traverse), 0.3)
	a.etiquette = "poulies"
	a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
	for cote: float in [-1.0, 1.0]:
		a.cylindre(Vector3(x_portique - 0.08, cote * (y_montant - 0.5), z_traverse - 0.4),
				Vector3(x_portique + 0.08, cote * (y_montant - 0.5), z_traverse - 0.4), 0.25, 0.25, 10)
	a.etiquette = "panneaux_chalut"
	a.regler(Color(0.25, 0.27, 0.28), "metal", Atelier.DETAIL_MOYEN)
	for cote: float in [-1.0, 1.0]:
		a.boite(Vector3(x_portique, cote * (y_montant + 0.2), fb + 3.0), Vector3(1.4, 0.15, 0.9))
	mat(c, x_portique, 0.0, z_traverse + 0.14, fb + 5.75, 0.07, BLANC)
	# Bittes à l'avant et à l'arrière.
	for cote: float in [-1.0, 1.0]:
		var x_bitte_av := k.x_av - 1.6
		bitte(c, x_bitte_av, y_dans(c, x_bitte_av, cote * 0.5 * B, 0.45), k.hauteur_pont(x_bitte_av), 0.0, 0.12)
		var x_bitte_ar := k.x_ar + 1.6
		bitte(c, x_bitte_ar, y_dans(c, x_bitte_ar, cote * 0.5 * B, 0.45), k.hauteur_pont(x_bitte_ar), 0.0, 0.12)
	# Projecteurs du pont de travail (feu « ponts ») : sous la traverse du portique, en haut de la cloison arrière de la
	# timonerie.
	c.projecteurs.append_array([Vector3(x_portique + 0.3, 0.0, z_traverse - 0.5),
			Vector3(p.x - fond - 0.25, 0.0, toit - 0.3)])


# --- Ferry de 100 m ---------------------------------------------------------------------------------------------

## Ferry de 100 m (étude de l'université d'Hiroshima) : coque fermée jusqu'au pont garage, superstructures blanches
## (salons à grandes baies au premier pont, cabines au-dessus), timonerie à l'avant, ailerons au bordé ; une
## embarcation de chaque bord sous le surplomb ; deux cheminées côte à côte et mât arrière entre elles (disposition
## courante des ferries japonais de cette taille) ; pont découvert à l'arrière (treuils d'amarrage) ; porte arrière au
## tableau. Proportions : navire.toml, ESTIME. (Le roulier classe E-Flexer a son propre gabarit depuis la 0.15.1 :
## eflexer.)
static func ferry(c: Chantier) -> void:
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
	var rentre := 2.0                     # ESTIME : largeur de l'embarcation (0,34 L) moins son débord sous les bossoirs
	var etages := []                      # [arrière, avant, demi-largeur, bas, haut] de chaque pont
	# Arrondi de l'avant des ponts (0,42 B, ESTIME) réduit juste assez pour que la timonerie repose entière sur le pont
	# du dessous (0,3 m de marge à sa façade) ; le même pour tous les ponts, qui restent l'un sur l'autre (audit 0.15.1,
	# remarque d'ETDEL sur le ferry de 100 m : timonerie en porte-à-faux sur l'avant arrondi, ailerons sur des consoles
	# dans le vide).
	var n_haut := niveaux - 1
	var av_haut := x1 - (0.25 * n_haut if n_haut > 1 else 0.0)
	var ar_haut := x1 - 0.55 * longueur if niveaux >= 4 else x0
	var dl_haut := demi - 1.2 if niveaux >= 4 else demi
	var rayon_avant := 0.42 * B
	while rayon_avant > 1.0 and demi_contour(Atelier.contour_arrondi(ar_haut, av_haut, dl_haut, rayon_avant, 1.0, 2.3,
			10), p.x + 1.2) < demi - 1.6 + 0.3:
		rayon_avant -= 0.25
	for n in niveaux:
		var z0 := fb + n * pas
		var z1 := fb + (n + 1) * pas
		var av := x1 - (0.25 * n if n > 1 else 0.0)
		var ar := x0
		var dl := demi
		var rayon := rayon_avant
		if niveaux >= 4 and n == niveaux - 1:
			ar = x1 - 0.55 * longueur          # dernier pont sous la timonerie : plus court (officiers, équipage)
			dl = demi - 1.2
		elif niveaux >= 4 and n == niveaux - 2:
			ar = x0 + 0.1 * longueur
		var sorte := 2 if n == 0 else 1
		var fenetres := Vector2(x0 + 2.0, av - 1.0)
		var contour := Atelier.contour_arrondi(ar, av, dl, rayon, 1.0, 2.3, 10)
		if n < 2 and n < niveaux - 1:
			# Rentrée des embarcations : le flanc rentre entre x_emb0 et x_emb1.
			contour = _contour_rentre(ar, av, dl, rayon, x_emb0, x_emb1, rentre)
		etage(c, contour, z0, z1, sorte, 2 if n <= 1 else 1, blanc, fb, pas, fenetres)
		etages.append([ar, av, dl, z0, z1])
	# Embarcations sous le surplomb, bossoirs, radeaux.
	var z_emb := fb + pas * (0.6 if niveaux > 2 else 0.3)
	var l_emb := 8.0
	for cote: float in [-1.0, 1.0]:
		var xe := 0.5 * (x_emb0 + x_emb1)
		# Embarcation à 0,2 m du flanc rentré (audit 0.15.1 : elle entrait de 0,7 m dans la superstructure), débordant
		# du bordé comme sous ses bossoirs.
		var ye := demi - rentre + 0.2 + 0.17 * l_emb
		embarcation(c, xe, cote * ye, z_emb, l_emb)
		bossoirs(c, xe, cote * (demi - rentre), cote * ye, fb, z_emb + 2.6, l_emb,
				z_emb + haut_embarcation(l_emb))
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
		radeaux(c, x_emb1 + 2.0, cote * (demi - 1.0), fb + 2.0 * pas if niveaux > 2 else zs, 2)
		if xs1 - xs0 > 14.0:
			radeaux(c, xs0 + 2.0, cote * (ds - 1.2), zs, 3)
	# Timonerie, ailerons, mât radar (colonne de signalisation, feux de mât avant et de manœuvre).
	timonerie(c, demi - 1.6, blanc)
	var x_mat := p.x - 2.0
	mat(c, x_mat, 0.0, toit_timo + 0.25, toit_timo + 11.0, 0.3, BLANC, 2.5)
	a.etiquette = "plateforme_radar"
	a.regler(blanc, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat + 0.8, 0.0, toit_timo + 2.6), Vector3(2.4, 4.2, 0.2))
	radar(c, x_mat + 1.2, -1.3, toit_timo + 2.7, 4.0)
	radar(c, x_mat + 1.2, 1.3, toit_timo + 2.7, 2.6)
	# Cheminées et mât arrière : le feu de mât arrière (navire.toml → feux) est à x_mat − min(L/2, 100 m).
	var x_feu_ar := feu_mat_arriere_x(c, p.chateau_avant - 3.0 - minf(0.5 * L, 100.0))
	for cote: float in [-1.0, 1.0]:
		cheminee(c, x_feu_ar, cote * 0.24 * B, 0.07 * L, 0.06 * B, fb + niveaux * pas, toit_timo + 5.5, 0.14, 2)
	mat(c, x_feu_ar, 0.0, fb + niveaux * pas, toit_timo + 9.5, 0.25, BLANC, 1.8)
	# Avant : pavois, guindeaux, bittes ; pont découvert de l'arrière : garde-corps, treuils, bittes.
	var x_pavois := maxf(x1 + 2.0, k.x_av - 0.13 * L)
	pavois(c, x_pavois, k.x_av, PAVOIS_PLAGES)
	apparaux_avant(c, k.x_av - 0.07 * L, x1 + 0.03 * L, k.x_av - 0.04 * L, x1 + 0.06 * L)
	apparaux_arriere(c)
	pavois(c, k.x_ar, x0 - 0.5, 1.2)
	# Garde-corps du tableau, d'un pavois à l'autre (intégration 0.15.0 : vu de la plage arrière, le pont finissait
	# sans rien au bord du tableau ; au-dessus de la porte arrière, ESTIME).
	garde_corps_tableau(c)
	garde_corps_livet(c, x1 + 0.5, x_pavois - 0.5)
	portes_arrieres(c, 0.55 * B, [[0.0, 5.6]])
	c.projecteurs.append_array([Vector3(x1 + 3.0, 0.0, toit_timo - 3.0), Vector3(k.x_ar + 0.1 * L, 0.0, fb + 8.0),
			Vector3(x0 - 0.1 * L, 0.0, fb + 8.0)])


## Abscisse du feu de mât arrière publié (navire.toml → feux), sinon `defaut`.
static func feu_mat_arriere_x(c: Chantier, defaut: float) -> float:
	var i_ar := c.description.indice_feu("mat_arriere")
	return c.description.feux[i_ar].x if i_ar >= 0 else defaut


## Guindeaux (xt1), treuils (xt2) et bittes (xb1, xb2) du pont d'amarrage avant d'un roulier.
static func apparaux_avant(c: Chantier, xt1: float, xt2: float, xb1: float, xb2: float) -> void:
	var k := c.coque
	var B := c.description.B
	for cote: float in [-1.0, 1.0]:
		treuil(c, xt1, y_dans(c, xt1, cote * 0.12 * B, 2.2), k.hauteur_pont(xt1), 3.2, Color(0.2, 0.3, 0.45))
		treuil(c, xt2, y_dans(c, xt2, cote * 0.25 * B, 2.2), k.hauteur_pont(xt2), 2.6, Color(0.2, 0.3, 0.45))
		bitte(c, xb1, y_dans(c, xb1, cote * 0.5 * B, 1.1), k.hauteur_pont(xb1), 0.3, 0.25)
		bitte(c, xb2, y_dans(c, xb2, cote * 0.5 * B, 1.1), k.hauteur_pont(xb2), 0.0, 0.25)


## Treuils et bittes du pont d'amarrage arrière d'un roulier.
static func apparaux_arriere(c: Chantier) -> void:
	var k := c.coque
	var L := c.p.L_OA
	var B := c.description.B
	var fb := c.p.franc_bord
	for cote: float in [-1.0, 1.0]:
		treuil(c, k.x_ar + 0.045 * L, cote * 0.28 * B, fb, 3.0, Color(0.2, 0.3, 0.45))
		bitte(c, k.x_ar + 0.02 * L, y_dans(c, k.x_ar + 0.02 * L, cote * 0.5 * B, 1.3), fb, 0.0, 0.25)
		bitte(c, k.x_ar + 0.11 * L, y_dans(c, k.x_ar + 0.11 * L, cote * 0.5 * B, 1.3), fb, 0.0, 0.25)


## Garde-corps du tableau, d'un bord à l'autre, au niveau du pont arrière.
static func garde_corps_tableau(c: Chantier) -> void:
	c.a.etiquette = "garde_corps_tableau"
	var k := c.coque
	var x_tableau := k.x_ar + 0.3
	var z := k.hauteur_pont(x_tableau)
	var y_tableau := maxf(k.demi_largeur(x_tableau, z - 0.05) - 0.2, 0.5)
	c.a.regler(GRIS, "peinture", Atelier.DETAIL_MOYEN)
	c.a.garde_corps([Vector3(x_tableau, -y_tableau, z), Vector3(x_tableau, y_tableau, z)], 1.0, 1.6)


## Portes arrière dessinées sur le tableau (panneaux un peu saillants, joints sombres), de largeur `largeur` ; chaque
## porte [bas, haut] en m au-dessus du bas du tableau + 0,8 m (pont garage principal, puis supérieur), coupée 0,6 m
## sous le pont arrière. Panneaux posés sur le tableau, qui est incliné (audit 0.15.1 : panneaux verticaux au bout de
## la coque, jusqu'à 0,8 m en arrière du tableau au bas des portes) : abscisse du tableau à chaque hauteur
## (Coque.x_arriere), 6 cm en saillie.
static func portes_arrieres(c: Chantier, largeur: float, portes: Array) -> void:
	c.a.etiquette = "portes_arrieres"
	var a := c.a
	var k := c.coque
	var bas := maxf(k.h_tableau - k.T + 0.8, 0.8)
	var tableau := func(z: float) -> float:
		return k.x_arriere(z + k.T)
	var w := 0.5 * largeur
	for porte: Array in portes:
		var z0: float = bas + float(porte[0])
		var z1: float = minf(bas + float(porte[1]), c.p.franc_bord - 0.6)
		var x0: float = tableau.call(z0)
		var x1: float = tableau.call(z1)
		a.regler(Color.WHITE, "coque")
		a.debut_piece("portes_arrieres")
		var dehors := Atelier.v(-(z1 - z0), 0.0, -(x0 - x1)).normalized()
		a.quad(Atelier.p(x0 - 0.06, -w, z0), Atelier.p(x0 - 0.06, w, z0), Atelier.p(x1 - 0.06, w, z1),
				Atelier.p(x1 - 0.06, -w, z1), dehors)
		for yy: float in [-w, w]:
			a.quad(Atelier.p(x0, yy, z0), Atelier.p(x0 - 0.06, yy, z0), Atelier.p(x1 - 0.06, yy, z1), Atelier.p(x1, yy, z1),
					Atelier.v(0.0, signf(yy), 0.0))
		for zz: Vector2 in [Vector2(z0, x0), Vector2(z1, x1)]:
			a.quad(Atelier.p(zz.y, -w, zz.x), Atelier.p(zz.y - 0.06, -w, zz.x), Atelier.p(zz.y - 0.06, w, zz.x),
					Atelier.p(zz.y, w, zz.x), Atelier.v(0.0, 0.0, -1.0 if zz.x == z0 else 1.0))
		a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
		for zz: Vector2 in [Vector2(z0, x0), Vector2(z1, x1)]:
			a.barre(Vector3(zz.y - 0.06, -w - 0.05, zz.x), Vector3(zz.y - 0.06, w + 0.05, zz.x), 0.08)
		for yy: float in [-w, w]:
			a.barre(Vector3(x0 - 0.06, yy, z0), Vector3(x1 - 0.06, yy, z1), 0.08)
		a.fin_piece()


# --- Roulier à passagers classe E-Flexer ------------------------------------------------------------------------

## Haut du flanc dans la courbe arrière de la classe E-Flexer, relevé sur la photographie P1 (Stena Edda de profil ;
## docs/recherches/j8_navires_3d.md § 3.2.1, point 2) : (distance au tableau / L_OA, hauteur réelle en m au-dessus de
## la flottaison). Mis à l'échelle de navire.toml par _courbe_arriere (toit réel 26,6 m, tableau réel 13,5 m).
const COURBE_ARRIERE_EFLEXER: Array[Vector2] = [Vector2(0.205, 26.6), Vector2(0.198, 25.5), Vector2(0.17, 20.3),
		Vector2(0.128, 18.8), Vector2(0.086, 15.0), Vector2(0.072, 14.2), Vector2(0.0, 13.5)]
const TOIT_REEL_EFLEXER := 26.6
const TABLEAU_REEL_EFLEXER := 13.5


## Roulier à passagers classe E-Flexer (Stena RoRo, Deltamarin ; chantier CMJL de Weihai), refait en 0.15.1 d'après
## photographies (docs/recherches/j8_navires_3d.md § 3.2) : long bloc à flancs affleurant le bordé de la façade jusqu'à
## la courbe arrière ; bordé plein jusqu'à mi-hauteur, ponts 8 et 9 à grands hublots ronds sur l'avant et cabines sur
## l'arrière, pont 10 à fenêtres carrées tout du long au niveau de la timonerie ; façade plate à grands arrondis et
## quadrillage de fenêtres ; timonerie sur toute la largeur, ailerons fermés ; niche des embarcations au milieu ;
## cheminée longue et basse dans le tiers arrière, mât arrière à son pied ; flanc qui descend en courbe vers le pont
## d'amarrage arrière, terrasses en gradins derrière ; pont d'amarrage avant dans un pavois haut ; portes arrière à deux
## niveaux. Points de vue, franc-bord et feux : navire.toml ; le reste en fractions de L_OA, B et des hauteurs, ESTIME.
static func eflexer(c: Chantier) -> void:
	var a := c.a
	var p := c.p
	var k := c.coque
	var l := c.livree
	var L := p.L_OA
	var B := c.description.B
	var fb := p.franc_bord
	var blanc := l.superstructure
	var plancher := p.hauteur_oeil - HAUTEUR_YEUX
	var toit := plancher + 2.8
	# Étages (§ 3.2.1, point 3) : ponts 8 et 9 de 3,4 m (P1 : rangées de hublots à 3,1 m l'une de l'autre, ESTIME)
	# sous le pont 10 (niveau de la timonerie) ; entre le pont garage et le pont 8, bordé plein (sur le navire réel, le
	# pont 8 est au ras du bordé : la hauteur du bordé plein suit ici celle des yeux de navire.toml).
	var z8 := maxf(fb, plancher - 2.0 * 3.4)
	var pas := 0.5 * (plancher - z8)
	var z9 := z8 + pas
	var x_facade := p.x + 1.0
	var x_timo_ar := p.x - 5.0                     # fond de la timonerie (timonerie())
	# Courbe arrière (point 2) : fins des ponts en gradins, là où la courbe passe sous leur toit.
	var fin10 := k.x_ar + COURBE_ARRIERE_EFLEXER[0].x * L
	var fin9 := _x_courbe(c, plancher, toit)
	var fin8 := _x_courbe(c, z9, toit)
	var fin_dalle := _x_courbe(c, z8, toit)
	# Niche des embarcations (point 8 : de 77 à 98 m de l'étrave sur 214,5 m).
	var x_niche0 := k.x_av - 0.457 * L
	var x_niche1 := k.x_av - 0.357 * L
	var rentre := 3.6                     # ESTIME : embarcation de 9,5 m (3,2 m de large) dans la niche, à 0,15 m du fond
	# Façade (point 4) : plate au milieu, grands arrondis aux angles (ESTIME, P3 et P4).
	var rx := 5.0
	var ry := 6.0
	# Bordé plein (pont 7, garages) : quelques fenêtres sur l'avant seulement (restaurant du pont 7).
	etage(c, _plan(c, fin_dalle, x_facade - 0.5, 0.0, rx, ry), fb, z8, 5, 0, blanc, fb, z8 - fb,
			Vector2(x_facade - 0.09 * L, x_facade - 3.0), false)
	# Pont 8 : hublots sur l'avant, niche, flanc presque aveugle sur l'arrière.
	etage(c, _plan(c, x_niche1, x_facade, 0.0, rx, ry), z8, z9, 8, 7, blanc, z8, pas,
			Vector2(x_niche1 + 1.0, x_facade - 3.0), false)
	etage(c, _plan(c, x_niche0, x_niche1, rentre, 0.0, 0.0), z8, z9, 0, 0, blanc.darkened(0.12), z8, pas,
			Vector2(-INF, INF), false)
	etage(c, _plan(c, fin8, x_niche0, 0.0, 0.0, 0.0), z8, z9, 0, 2, blanc, z8, pas, Vector2(-INF, INF), false)
	# Pont 9 : hublots sur l'avant, niche (sur deux ponts : P3, référence d'ETDEL « trois quarts avant »), cabines en
	# arrière.
	etage(c, _plan(c, x_niche1, x_facade, 0.0, rx, ry), z9, plancher, 8, 7, blanc, z8, pas,
			Vector2(x_niche1 + 1.0, x_facade - 3.0), false)
	etage(c, _plan(c, x_niche0, x_niche1, rentre, 0.0, 0.0), z9, plancher, 0, 0, blanc.darkened(0.12), z8, pas,
			Vector2(-INF, INF), false)
	etage(c, _plan(c, fin9, x_niche0, 0.0, 0.0, 0.0), z9, plancher, 1, 2, blanc, z8, pas,
			Vector2(fin9 + 2.0, x_niche0 - 0.5), false)
	# Pont 10 (niveau de la timonerie) : fenêtres carrées tout du long.
	etage(c, _plan(c, fin10, x_timo_ar, 0.0, 0.0, 0.0), plancher, toit, 1, 6, blanc, plancher, toit - plancher,
			Vector2(fin10 + 2.0, x_timo_ar - 1.0), false)
	# Plafond de la niche (dessous du pont 10).
	a.etiquette = "plafond_niche"
	a.regler(blanc.darkened(0.2), "peinture")
	for cote: float in [-1.0, 1.0]:
		var pts := []
		for x: float in [x_niche0, x_niche1]:
			var hb := _bord(c, x)
			pts.append(Vector3(x, cote * (hb - rentre), plancher - 0.01))
			pts.append(Vector3(x, cote * hb, plancher - 0.01))
		a.quad(Atelier.p(pts[0].x, pts[0].y, pts[0].z), Atelier.p(pts[2].x, pts[2].y, pts[2].z),
				Atelier.p(pts[3].x, pts[3].y, pts[3].z), Atelier.p(pts[1].x, pts[1].y, pts[1].z), Vector3.DOWN)
	# Façade du pont 7 : grilles d'aération et ouverture au-dessus du pont d'amarrage (point 4).
	var xg := x_facade - 0.5 + 0.03
	var largeur_plate := _bord(c, x_facade - rx) - ry
	a.etiquette = "grilles_facade"
	a.regler(Color(0.2, 0.22, 0.24), "peinture", Atelier.DETAIL_MOYEN)
	var yg := -largeur_plate + 0.8
	while yg < largeur_plate - 0.7:
		if absf(yg) > 3.6:
			a.boite(Vector3(xg, yg, z8 - 1.7), Vector3(0.06, 1.1, 1.5))
		yg += 1.6
	a.regler(Color(0.1, 0.11, 0.12), "peinture")
	a.boite(Vector3(xg, 0.0, fb + 1.9), Vector3(0.06, 6.4, 2.6))
	# Timonerie sur toute la largeur, ailerons fermés jusqu'aux feux de côté (point 5).
	var demi_timo := _bord(c, p.x) - 1.3
	# Côtés de la timonerie omis : les ailerons fermés la prolongent (une seule pièce, comme sur les navires réels).
	timonerie(c, demi_timo, blanc, false, false, true)
	_ailerons_fermes(c, demi_timo, x_timo_ar, blanc)
	# Mât radar en treillis sur le pont compas (point 6) : tour de 7,3 m, mât de flèche (colonne des feux, vergue),
	# plate-forme et antenne basses à l'avant, antenne haute sur la tour.
	var x_mat := p.x - 2.0
	mat(c, x_mat, 0.0, toit + 0.25, toit + 12.0, 0.22, BLANC, 2.5)
	_treillis(c, x_mat, toit + 0.25, toit + 7.5, Vector2(2.6, 3.0), Vector2(1.0, 1.2), blanc)
	a.etiquette = "plateforme_radar"
	a.regler(blanc, "peinture", Atelier.DETAIL_MOYEN)
	a.boite(Vector3(x_mat + 1.4, 0.0, toit + 2.6), Vector3(2.4, 4.2, 0.2))
	a.boite(Vector3(x_mat, 0.0, toit + 7.55), Vector3(1.6, 1.8, 0.15))
	radar(c, x_mat + 1.8, -1.3, toit + 2.7, 4.0)
	radar(c, x_mat + 0.2, 0.0, toit + 7.6, 2.6)
	# Toit (pont 10) : garde-corps, aire d'hélitreuillage (vue de dessus, référence d'ETDEL : cercle vert au tiers
	# avant), radômes, rouf devant le mât arrière, radeaux.
	_aire_helicoptere(c, k.x_av - 0.33 * L, toit, 7.5)
	_garde_corps_bord(c, fin10 + 0.5, x_timo_ar - 0.1, toit, 0.4)
	var x_feu_ar := feu_mat_arriere_x(c, k.x_ar + 0.39 * L)
	etage(c, Atelier.contour_arrondi(x_feu_ar + 3.0, x_feu_ar + 15.0, 4.5, 1.5, 0.5, 3.0, 4), toit, toit + 2.6, 5, 5,
			blanc, toit, 2.6, Vector2(-INF, INF), false)
	a.etiquette = "radome"
	a.regler(BLANC, "peinture", Atelier.DETAIL_MOYEN)
	for radome: Vector3 in [Vector3(p.x - 14.0, -3.5, toit), Vector3(p.x - 14.0, 3.5, toit),
			Vector3(x_feu_ar + 9.0, 0.0, toit + 2.6)]:
		a.cylindre(radome, radome + Vector3(0.0, 0.0, 1.6), 0.2, 0.2, 8)
		a.ellipsoide(radome + Vector3(0.0, 0.0, 2.6), Vector3(1.1, 1.1, 1.1), 12, 6)
	for cote: float in [-1.0, 1.0]:
		radeaux(c, fin10 + 4.0, cote * (_bord(c, fin10 + 8.0) - 1.6), toit, 4)
		radeaux(c, x_niche1 + 2.0, cote * (_bord(c, x_niche1 + 6.0) - 1.6), toit, 3)
	# Cheminée longue et basse dans le tiers arrière, mât arrière à son pied (point 7) ; le feu de mât arrière publié
	# (navire.toml → feux, −23 m) est au pied avant de la cheminée, comme le mât arrière de P1.
	_cheminee_longue(c, k.x_ar + 0.224 * L, x_feu_ar - 1.5, 0.21 * B, toit, toit + 7.0)
	var haut_mat_ar := toit + 12.0
	var i_ar := c.description.indice_feu("mat_arriere")
	if i_ar >= 0:
		haut_mat_ar = c.description.feux[i_ar].z + 2.3
	mat(c, x_feu_ar, 0.0, toit, haut_mat_ar, 0.25, BLANC, 1.5)
	# Embarcations dans la niche (point 8) : deux par bord, bossoirs.
	var l_emb := 9.5
	for cote: float in [-1.0, 1.0]:
		for i in 2:
			var xe := lerpf(x_niche0, x_niche1, 0.27 + 0.46 * i)
			var hb := _bord(c, xe)
			# Embarcation à 0,15 m du fond de la niche (audit 0.15.1 : elle y entrait de 0,2 m).
			var ye := hb - rentre + 0.15 + 0.17 * l_emb
			embarcation(c, xe, cote * ye, z8 + 1.2, l_emb)
			bossoirs(c, xe, cote * (hb - rentre), cote * ye, z8, z9 + 1.4, l_emb, z8 + 1.2 + haut_embarcation(l_emb))
	# Courbe arrière du flanc (point 2), terrasses en gradins derrière elle.
	_flanc_arriere(c, [[fin9, fin10, plancher], [fin8, fin9, z9], [fin_dalle, fin8, z8], [k.x_ar, fin_dalle, fb]],
			toit, blanc)
	for terrasse: Array in [[fin9, fin10, plancher], [fin8, fin9, z9], [fin_dalle, fin8, z8]]:
		var xa: float = terrasse[0]
		var xb: float = terrasse[1]
		var z: float = terrasse[2]
		var ya := _bord(c, xa + 0.3) - 0.35
		var yb := _bord(c, xb) - 0.35
		a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
		a.garde_corps([Vector3(xb, -yb, z), Vector3(xa + 0.3, -ya, z), Vector3(xa + 0.3, ya, z), Vector3(xb, yb, z)],
				1.1, 1.6)
	# Arrière du pont 7 sur le pont d'amarrage arrière : garage ouvert (P5).
	a.etiquette = "garage_arriere"
	a.regler(Color(0.12, 0.13, 0.14), "peinture", Atelier.DETAIL_TOUJOURS)
	var hb_dalle := _bord(c, fin_dalle)
	a.boite(Vector3(fin_dalle - 0.03, 0.0, fb + 0.45 * (z8 - fb)), Vector3(0.06, 1.3 * hb_dalle, 0.8 * (z8 - fb)))
	# Avant (point 9 ; profils de la classe, référence d'ETDEL) : pont d'amarrage bas et plat, enfermé par le bordé
	# qui monte en pente du bout de l'étrave jusqu'au pont 9 contre la façade ; guindeaux, treuils, bittes, écubiers.
	_flanc_avant(c, x_facade - rx, plancher, fb + PAVOIS_PLAGES, k.x_av - 0.08 * L, blanc)
	apparaux_avant(c, k.x_av - 0.07 * L, x_facade + 3.5, k.x_av - 0.04 * L, x_facade + 6.0)
	for cote: float in [-1.0, 1.0]:
		var xa := k.x_av - 0.05 * L
		var za := fb - 3.0
		a.etiquette = "ecubier"
		a.regler(NOIR, "peinture", Atelier.DETAIL_MOYEN)
		a.boite(Vector3(xa, cote * (k.demi_largeur(xa, za) + 0.1), za), Vector3(3.0, 0.4, 2.2), cote * 0.35)
	# Arrière : pont d'amarrage, garde-corps du tableau, portes arrière à deux niveaux (point 10).
	apparaux_arriere(c)
	garde_corps_tableau(c)
	portes_arrieres(c, 0.6 * B, [[0.0, 5.4], [6.4, 12.4]])
	c.projecteurs.append_array([Vector3(x_facade + 4.0, 0.0, fb + 6.0), Vector3(k.x_ar + 0.06 * L, 0.0, fb + 8.0),
			Vector3(fin_dalle + 5.0, 0.0, z8 + 4.0)])


## Bordé de l'avant de la classe E-Flexer (profils de la classe et P1, superposés à la capture : planche_etrave) : tôle
## de 0,25 m affleurant la coque, du pont d'amarrage au haut du flanc ; pavois plat à z_bas du bout de l'étrave jusqu'à
## x_plat (P1 : ≈ 17 m de l'étrave ; 1,5 m de haut sur P1, ramené à PAVOIS_PLAGES à l'audit 0.15.1 : plage avant de
## navire.toml, où un homme debout au bordé doit voir l'eau), puis montée inclinée (≈ 40°, devant de château incliné de P1) jusqu'à z_haut
## contre la façade (x0) ; le pont d'amarrage reste ouvert vers le ciel (P3) ; chaumards sombres près du pont.
static func _flanc_avant(c: Chantier, x0: float, z_haut: float, z_bas: float, x_plat: float, couleur: Color) -> void:
	c.a.etiquette = "flanc_avant"
	var a := c.a
	var k := c.coque
	var mur := Color(couleur.r, couleur.g, couleur.b, 0.0)
	var x1 := k.x_av - 0.05
	var n := maxi(ceili((x1 - x0) / 0.7), 2)
	var haut := func(x: float) -> float:
		return z_bas + (z_haut - z_bas) * pow(clampf((x_plat - x) / (x_plat - x0), 0.0, 1.0), 0.85)
	for i in n:
		var xa := lerpf(x0, x1, float(i) / n)
		var xb := lerpf(x0, x1, float(i + 1) / n)
		var za: float = haut.call(xa)
		var zb: float = haut.call(xb)
		var pa := k.hauteur_pont(xa)
		var pb := k.hauteur_pont(xb)
		var ya := _bord(c, xa)
		var yb := _bord(c, xb)
		var e := 0.25
		var yai := maxf(ya - e, 0.0)
		var ybi := maxf(yb - e, 0.0)
		for cote: float in [-1.0, 1.0]:
			a.regler(mur, "facade")
			a.quad(Atelier.p(xa, cote * ya, pa), Atelier.p(xb, cote * yb, pb), Atelier.p(xb, cote * yb, zb),
					Atelier.p(xa, cote * ya, za), Atelier.v(-(yb - ya), cote * (xb - xa), 0.0))
			a.regler(couleur.darkened(0.06), "peinture")
			a.quad(Atelier.p(xa, cote * yai, pa), Atelier.p(xb, cote * ybi, pb), Atelier.p(xb, cote * ybi, zb),
					Atelier.p(xa, cote * yai, za), Atelier.v(yb - ya, -cote * (xb - xa), 0.0))
			a.quad(Atelier.p(xa, cote * yai, za), Atelier.p(xb, cote * ybi, zb), Atelier.p(xb, cote * yb, zb),
					Atelier.p(xa, cote * ya, za), Vector3.UP)
	# Chaumards (ouvertures des aussières) au ras du pont, des deux bords, sous le haut du pavois.
	a.etiquette = "chaumard"
	a.regler(Color(0.08, 0.09, 0.1), "peinture", Atelier.DETAIL_MOYEN)
	for f: float in [0.3, 0.62, 0.85]:
		var x := lerpf(x0, x1, f)
		var y := _bord(c, x)
		var pente := (_bord(c, x + 0.5) - _bord(c, x - 0.5))
		for cote: float in [-1.0, 1.0]:
			a.boite(Vector3(x, cote * (y + 0.03), k.hauteur_pont(x) + 0.6), Vector3(1.8, 0.06, 0.8), -cote * atan(pente))


## Aire d'hélitreuillage peinte sur le toit (vue de dessus, référence d'ETDEL) : disque vert de rayon r, cercle et « H »
## blancs (marquage d'aire de treuillage usuel, ESTIME).
static func _aire_helicoptere(c: Chantier, x: float, z: float, r: float) -> void:
	c.a.etiquette = "aire_helicoptere"
	var a := c.a
	var disque := PackedVector2Array()
	var anneau := PackedVector2Array()
	for i in 40:
		var t := TAU * i / 40.0
		disque.append(Vector2(x + r * cos(t), r * sin(t)))
	for i in 40:
		var t := TAU * i / 40.0
		anneau.append(Vector2(x + (r + 0.6) * cos(t), (r + 0.6) * sin(t)))
	a.regler(Color(0.94, 0.94, 0.92), "peinture")
	a.plancher(anneau, z + 0.02)
	a.regler(Color(0.25, 0.58, 0.3), "peinture")
	a.plancher(disque, z + 0.04)
	a.regler(Color(0.94, 0.94, 0.92), "peinture")
	var h := 0.45 * r
	for y: float in [-0.35 * h, 0.35 * h]:
		a.plancher(PackedVector2Array([Vector2(x - h, y - 0.4), Vector2(x + h, y - 0.4), Vector2(x + h, y + 0.4),
				Vector2(x - h, y + 0.4)]), z + 0.06)
	a.plancher(PackedVector2Array([Vector2(x - 0.4, -0.35 * h), Vector2(x + 0.4, -0.35 * h),
			Vector2(x + 0.4, 0.35 * h), Vector2(x - 0.4, 0.35 * h)]), z + 0.06)


## Tour en treillis (mât radar) centrée en x sur l'axe, de z0 à z1 : quatre montants de la base « bas » (longueur selon
## x, largeur selon y) au sommet « haut », ceintures tous les 1,8 m environ et une diagonale par panneau.
static func _treillis(c: Chantier, x: float, z0: float, z1: float, bas: Vector2, haut: Vector2, couleur: Color) -> void:
	c.a.etiquette = "treillis"
	var a := c.a
	a.regler(couleur, "peinture", Atelier.DETAIL_MOYEN)
	var n := maxi(roundi((z1 - z0) / 1.8), 1)
	var coins := [Vector2(1.0, 1.0), Vector2(1.0, -1.0), Vector2(-1.0, -1.0), Vector2(-1.0, 1.0)]
	for i in n + 1:
		var t := float(i) / n
		var z := lerpf(z0, z1, t)
		var demi := bas.lerp(haut, t) * 0.5
		for k in 4:
			var q0: Vector2 = coins[k] * demi
			var q1: Vector2 = coins[(k + 1) % 4] * demi
			a.barre(Vector3(x + q0.x, q0.y, z), Vector3(x + q1.x, q1.y, z), 0.1)
			if i < n:
				var suivant := bas.lerp(haut, float(i + 1) / n) * 0.5
				var zs := lerpf(z0, z1, float(i + 1) / n)
				var r0: Vector2 = coins[k] * suivant
				var r1: Vector2 = coins[(k + 1) % 4] * suivant
				a.barre(Vector3(x + q0.x, q0.y, z), Vector3(x + r0.x, r0.y, zs), 0.16)
				a.barre(Vector3(x + q0.x, q0.y, z), Vector3(x + r1.x, r1.y, zs), 0.07)


## Demi-largeur du livet (bord du pont exposé) à l'abscisse x : flanc des superstructures affleurantes.
static func _bord(c: Chantier, x: float) -> float:
	return c.coque.demi_largeur(x, c.coque.hauteur_pont(x) - 0.05)


## Plan d'un étage affleurant le bordé (classe E-Flexer, § 3.2.1 point 1) : flancs sur le livet (moins `retrait`),
## arrière droit, avant droit ou à arrondis (rx selon x, ry selon y, quart de super-ellipse).
static func _plan(c: Chantier, x_ar: float, x_av: float, retrait: float, rx: float, ry: float) -> PackedVector2Array:
	var tribord := PackedVector2Array()
	var arrondi := rx > 0.01 and ry > 0.01
	var x_flanc := x_av - rx if arrondi else x_av
	var n := maxi(ceili((x_flanc - x_ar) / 3.0), 1)
	for i in n + 1:
		var x := lerpf(x_ar, x_flanc, float(i) / n)
		tribord.append(Vector2(x, _bord(c, x) - retrait))
	if arrondi:
		var hb0 := tribord[tribord.size() - 1].y
		var m := 8
		for i in range(1, m + 1):
			var t := 0.5 * PI * i / m
			tribord.append(Vector2(x_flanc + rx * pow(sin(t), 2.0 / 2.6), hb0 - ry + ry * pow(cos(t), 2.0 / 2.6)))
	var contour := PackedVector2Array(tribord)
	for i in range(tribord.size() - 1, -1, -1):
		contour.append(Vector2(tribord[i].x, -tribord[i].y))
	return contour


## m au-dessus de la flottaison : haut du flanc à l'abscisse x (courbe arrière à l'échelle du navire : du toit `toit`
## au pavois arrière, franc-bord + PAVOIS_PLAGES) ; lissée sur ± 0,8 % de L_OA. Audit 0.15.1 : le pavois arrière
## (1,5 m au tableau, 2,1 m à la plage arrière de navire.toml, la courbe montant dès le tableau) masquait la vue d'un
## homme debout au bordé ; il reste plat à PAVOIS_PLAGES jusqu'à 3 m en avant de la plage, d'où part la courbe de P1.
static func _courbe_arriere(c: Chantier, x: float, toit: float) -> float:
	var L := c.p.L_OA
	var bas := c.p.franc_bord + PAVOIS_PLAGES
	var u_plat := 0.0
	if not is_nan(c.p.plage_arriere_x):
		u_plat = clampf((c.p.plage_arriere_x + 3.0 - c.coque.x_ar) / L, 0.0, COURBE_ARRIERE_EFLEXER[0].x - 0.05)
	var reel_plat := _courbe_reelle(u_plat)
	var somme := 0.0
	for j in 9:
		var u := (x - c.coque.x_ar) / L + 0.002 * (j - 4)
		somme += maxf(_courbe_reelle(u), reel_plat)
	var reel := somme / 9.0
	if (x - c.coque.x_ar) / L >= COURBE_ARRIERE_EFLEXER[0].x:
		return toit
	return minf(bas + (reel - reel_plat) * (toit - bas) / (TOIT_REEL_EFLEXER - reel_plat), toit)


static func _courbe_reelle(u: float) -> float:
	var pts := COURBE_ARRIERE_EFLEXER
	if u >= pts[0].x:
		return pts[0].y
	for i in range(pts.size() - 1):
		var haut := pts[i]
		var bas := pts[i + 1]
		if u >= bas.x:
			return lerpf(bas.y, haut.y, (u - bas.x) / (haut.x - bas.x))
	return pts[pts.size() - 1].y


## Abscisse (en arrière du début de la courbe) où le haut du flanc descend sous z.
static func _x_courbe(c: Chantier, z: float, toit: float) -> float:
	var x := c.coque.x_ar + COURBE_ARRIERE_EFLEXER[0].x * c.p.L_OA
	while x > c.coque.x_ar and _courbe_arriere(c, x, toit) > z:
		x -= 0.1
	return x


## Flanc de la courbe arrière : tôle de 0,25 m affleurant le bordé, du haut du pont en gradin de chaque tranche
## [x_ar, x_av, bas] jusqu'à la courbe ; faces extérieure et intérieure, lisse de couronnement.
static func _flanc_arriere(c: Chantier, tranches: Array, toit: float, couleur: Color) -> void:
	c.a.etiquette = "flanc_arriere"
	var a := c.a
	var mur := Color(couleur.r, couleur.g, couleur.b, 0.0)
	for tranche: Array in tranches:
		var x0: float = tranche[0]
		var x1: float = tranche[1]
		var bas: float = tranche[2]
		var n := maxi(ceili((x1 - x0) / 0.8), 1)
		for i in n:
			var xa := lerpf(x0, x1, float(i) / n)
			var xb := lerpf(x0, x1, float(i + 1) / n)
			var za := _courbe_arriere(c, xa, toit)
			var zb := _courbe_arriere(c, xb, toit)
			var ya := _bord(c, xa)
			var yb := _bord(c, xb)
			for cote: float in [-1.0, 1.0]:
				a.regler(mur, "facade")
				a.quad(Atelier.p(xa, cote * ya, bas), Atelier.p(xb, cote * yb, bas), Atelier.p(xb, cote * yb, zb),
						Atelier.p(xa, cote * ya, za), Atelier.v(0.0, cote, 0.0))
				a.regler(couleur.darkened(0.05), "peinture")
				var e := 0.25
				a.quad(Atelier.p(xa, cote * (ya - e), bas), Atelier.p(xb, cote * (yb - e), bas),
						Atelier.p(xb, cote * (yb - e), zb), Atelier.p(xa, cote * (ya - e), za), Atelier.v(0.0, -cote, 0.0))
				a.quad(Atelier.p(xa, cote * (ya - e), za), Atelier.p(xb, cote * (yb - e), zb),
						Atelier.p(xb, cote * yb, zb), Atelier.p(xa, cote * ya, za), Vector3.UP)


## Ailerons fermés et couverts de la classe E-Flexer (§ 3.2.1, point 5 ; référence d'ETDEL « trois quarts avant » et
## remarque « sur Stena E-Flexer, les ailerons sont couverts ») : prolongement de la timonerie de son fond (x0) jusqu'à
## sa façade (audit 0.15.1 : bandeau vitré continu, comme sur la référence ; la façade de l'aileron était 0,3 m en
## retrait, avec un retour vitré de 0,3 m), du flanc de la timonerie à 0,35 m au-delà des yeux et du feu de côté
## (largeur hors tout du navire 28,43 m, NIF), angle extérieur avant abattu ;
## vitrage presque jusqu'au sol (remarque d'ETDEL : « fais descendre le vitrage des ailerons quasiment jusqu'au sol ») :
## plinthe de 0,2 m (ESTIME), vitres jusqu'au linteau de la timonerie, inclinées vers l'extérieur de façon que leur haut
## suive celui de la façade (même avancée `recul` : linteau, bandeau et toit continus ; ≈ 10° au lieu de 15°, la
## vitre étant plus haute), bandeau, toit à 2,8 m débordant, sur l'avant, l'angle abattu et le bout, vitrage droit
## sur l'arrière ; le côté contre la timonerie reste ouvert sur elle ; montants de 10 cm environ tous les 1,6 m, posés
## sur l'appui de la plinthe et montant jusqu'au linteau ; à la jonction avec la timonerie (allège de 1,0 m), un pilier
## de 16 cm et une joue qui ferme le bout de l'allège haute. Arrière : cloison pleine là où la superstructure continue
## derrière l'aileron (pont 10 : audit 0.15.1, les vitres donnaient sur sa façade, à quelques centimètres), vitré
## au-delà de son flanc.
## Plancher et toit débordent du bordé. Vu du dedans (navire joué, `c.interieur`) : faces intérieures de l'allège et du
## bandeau, appui de la plinthe et dessous du linteau, plafond, montants ; les vitres sont des ouvertures (l'officier
## voit le bordé et l'arrière au travers).
## Fenêtre au plancher (confirmation d'ETDEL : « il y a un petit vitrage sous les pieds aussi ») : 1,2 × 0,7 m environ,
## côté extérieur, en dehors du bordé, juste en arrière des yeux : on y voit l'eau et le bordé ; vitre tournée vers le
## bas (vue de dessous comme un vitrage sombre, transparente vue du dedans), cadre. Les ouvertures sont rangées dans
## `c.timonerie["fenetres_plancher"]` ([x0, x1, y0, y1] par bord, repère navire), la hauteur de la plinthe dans
## `c.timonerie["allege_ailerons"]`.
static func _ailerons_fermes(c: Chantier, demi_timo: float, x0: float, couleur: Color) -> void:
	var atelier := c.a
	if c.atelier_passerelle != null:
		c.a = c.atelier_passerelle
	_ailerons_fermes_corps(c, demi_timo, x0, couleur)
	c.a = atelier


static func _ailerons_fermes_corps(c: Chantier, demi_timo: float, x0: float, couleur: Color) -> void:
	c.a.etiquette = "aileron"
	var a := c.a
	var p := c.p
	var plancher := p.hauteur_oeil - HAUTEUR_YEUX
	var allege := plancher + 0.2                   # plinthe basse : vitrage presque jusqu'au sol (ETDEL), ESTIME
	# Fenêtres au plancher (rangées même sans ailerons dessinés : cotes de la timonerie, comme le reste).
	var fx0 := p.x - 1.3
	var fx1 := p.x - 0.1
	var bord_ext := minf(p.y_aileron + 0.35, _bord(c, 0.5 * (fx0 + fx1)) + 0.8)
	var fenetres := []
	for cote: float in [-1.0, 1.0]:
		fenetres.append([fx0, fx1, minf(cote * (bord_ext - 0.75), cote * bord_ext),
				maxf(cote * (bord_ext - 0.75), cote * bord_ext)])
	c.timonerie["fenetres_plancher"] = fenetres
	c.timonerie["allege_ailerons"] = allege
	var allege_timo := float(c.timonerie.get("allege", plancher + 1.0))
	var linteau := float(c.timonerie.get("linteau", plancher + 2.45))
	var plafond := float(c.timonerie.get("plafond", plancher + 2.65))
	var toit := float(c.timonerie.get("toit", plancher + 2.8))
	var recul := float(c.timonerie.get("recul", tan(INCLINAISON_VITRES) * (linteau - allege_timo)))
	var e := EPAISSEUR_MURS
	var bout := p.y_aileron + 0.35                  # vitre du bout à 0,35 m des yeux (montants hors de leur ligne)
	var x1 := float(c.timonerie.get("x_avant", p.x + 1.2))
	var pan := 0.6                                  # angle extérieur avant abattu (façade arrondie)
	# Pourtours (dehors) des deux ailerons, de la façade de la timonerie à son fond, par le bout (repère navire, y
	# signé) : avant, angle abattu, bout, arrière ; seul l'arrière est droit, plein devant la superstructure qui suit
	# (de la timonerie à son flanc), vitré au-delà. Pans vitrés publiés (vitrage), même sans ailerons dessinés.
	var y_plein := minf(demi_superstructure(c, x0 - 0.3, allege + 1.0), bout - 0.5)
	var pourtours := []
	for cote: float in [-1.0, 1.0]:
		var pts := PackedVector2Array([Vector2(x1, cote * demi_timo), Vector2(x1, cote * (bout - pan)),
				Vector2(x1 - pan, cote * bout), Vector2(x0, cote * bout)])
		var plein := -1                             # indice du côté plein (−1 : aucun)
		if y_plein > demi_timo + 0.3:
			pts.append(Vector2(x0, cote * y_plein))
			plein = pts.size() - 1
		pts.append(Vector2(x0, cote * demi_timo))
		pourtours.append([pts, plein])
		for i in pts.size() - 1:
			if i != plein:
				(c.timonerie["vitrage"] as Array).append([pts[i], pts[i + 1], allege, linteau])
	if c.sans_ailerons:
		return
	var vitre := Color(0.05, 0.07, 0.09)
	var montant := Color(0.12, 0.13, 0.14)             # comme les montants de la timonerie (audit 0.15.1)
	for cote: float in [-1.0, 1.0]:
		var pts: PackedVector2Array = pourtours[0 if cote < 0.0 else 1][0]
		var plein: int = pourtours[0 if cote < 0.0 else 1][1]
		var centre := Vector2(0.5 * (x0 + x1), cote * 0.5 * (demi_timo + bout))
		var n := pts.size()
		var normales: Array[Vector2] = []
		for i in n - 1:
			var d := (pts[i + 1] - pts[i]).normalized()
			var nn := Vector2(d.y, -d.x)
			if nn.dot(0.5 * (pts[i] + pts[i + 1]) - centre) < 0.0:
				nn = -nn
			normales.append(nn)
		# Haut des vitres (pourtour décalé vers le dehors de `recul` sur les côtés inclinés) et pourtour intérieur
		# (décalé vers le dedans de l'épaisseur des murs), en onglet aux sommets.
		var haut := _decaler(pts, normales, recul, 3)
		var dedans := _decaler(pts, normales, -e, n - 1)
		var haut_dedans := _decaler(haut, normales, -e, n - 1)
		for i in n - 1:
			var q0 := pts[i]
			var q1 := pts[i + 1]
			var h0 := haut[i]
			var h1 := haut[i + 1]
			var nn: Vector2 = normales[i]
			var dehors := Atelier.v(nn.x, nn.y, 0.0)
			if i == plein:
				# Cloison pleine, du plancher au toit (dehors) et au plafond (dedans).
				a.etiquette = "aileron:cloison"
				a.regler(Color(couleur.r, couleur.g, couleur.b, 0.0), "facade")
				a.quad(Atelier.p(q0.x, q0.y, plancher), Atelier.p(q1.x, q1.y, plancher), Atelier.p(q1.x, q1.y, toit),
						Atelier.p(q0.x, q0.y, toit), dehors)
				if c.interieur:
					a.regler(Color(0.62, 0.63, 0.62), "peinture")
					var c0 := dedans[i]
					var c1 := dedans[i + 1]
					a.quad(Atelier.p(c0.x, c0.y, plancher), Atelier.p(c1.x, c1.y, plancher), Atelier.p(c1.x, c1.y, plafond),
							Atelier.p(c0.x, c0.y, plafond), Atelier.v(-nn.x, -nn.y, 0.0))
				continue
			# Allège (plinthe), vitre inclinée, bandeau.
			a.etiquette = "aileron:allege"
			a.regler(Color(couleur.r, couleur.g, couleur.b, 0.0), "facade")
			a.quad(Atelier.p(q0.x, q0.y, plancher), Atelier.p(q1.x, q1.y, plancher), Atelier.p(q1.x, q1.y, allege),
					Atelier.p(q0.x, q0.y, allege), dehors)
			a.etiquette = "aileron:linteau"
			a.quad(Atelier.p(h0.x, h0.y, linteau), Atelier.p(h1.x, h1.y, linteau), Atelier.p(h1.x, h1.y, toit),
					Atelier.p(h0.x, h0.y, toit), dehors)
			a.etiquette = "aileron:vitre"
			a.regler(vitre, "metal")
			a.quad(Atelier.p(q0.x, q0.y, allege), Atelier.p(q1.x, q1.y, allege), Atelier.p(h1.x, h1.y, linteau),
					Atelier.p(h0.x, h0.y, linteau), dehors)
			# Montants : aux sommets et tous les 1,6 m au plus, dans l'épaisseur du mur, de l'appui au linteau (prolongés
			# de 3 cm aux deux bouts : leurs bouts sont coupés d'équerre sur leur axe incliné) ; aux deux jonctions avec
			# la timonerie, pilier de 16 cm.
			a.etiquette = "aileron:montant"
			a.regler(montant, "peinture", Atelier.DETAIL_TOUJOURS)
			var nombre := maxi(ceili(q0.distance_to(q1) / 1.6), 1)
			for k in nombre + 1:
				if k == nombre and i < n - 2 and i + 1 != plein:
					continue
				var t := float(k) / nombre
				var pilier := (i == 0 and k == 0) or (i == n - 2 and k == nombre)
				var b := q0.lerp(q1, t).lerp(dedans[i].lerp(dedans[i + 1], t), 0.5)
				var h := h0.lerp(h1, t).lerp(haut_dedans[i].lerp(haut_dedans[i + 1], t), 0.5)
				var pied := Vector3(b.x, b.y, allege)
				var tete := Vector3(h.x, h.y, linteau)
				var axe := (tete - pied).normalized()
				a.etiquette = "aileron:pilier" if pilier else "aileron:montant"
				a.barre(pied - axe * 0.03, tete + axe * 0.03, 0.16 if pilier else 0.1)
			if c.interieur:
				# Dedans : faces intérieures de l'allège et du bandeau, appui de la plinthe, dessous du linteau.
				a.regler(Color(0.62, 0.63, 0.62), "peinture")
				var d0 := dedans[i]
				var d1 := dedans[i + 1]
				var g0 := haut_dedans[i]
				var g1 := haut_dedans[i + 1]
				var vers_dedans := Atelier.v(-nn.x, -nn.y, 0.0)
				a.etiquette = "aileron:allege"
				a.quad(Atelier.p(d0.x, d0.y, plancher), Atelier.p(d1.x, d1.y, plancher), Atelier.p(d1.x, d1.y, allege),
						Atelier.p(d0.x, d0.y, allege), vers_dedans)
				a.quad(Atelier.p(d0.x, d0.y, allege), Atelier.p(d1.x, d1.y, allege), Atelier.p(q1.x, q1.y, allege),
						Atelier.p(q0.x, q0.y, allege), Vector3.UP)
				a.etiquette = "aileron:linteau"
				a.quad(Atelier.p(g0.x, g0.y, linteau), Atelier.p(g1.x, g1.y, linteau), Atelier.p(g1.x, g1.y, plafond),
						Atelier.p(g0.x, g0.y, plafond), vers_dedans)
				a.quad(Atelier.p(g0.x, g0.y, linteau), Atelier.p(g1.x, g1.y, linteau), Atelier.p(h1.x, h1.y, linteau),
						Atelier.p(h0.x, h0.y, linteau), Vector3.DOWN)
		# Joue : bout de l'allège haute de la timonerie (façade), fermé de la plinthe de l'aileron à l'appui de la
		# timonerie.
		if allege_timo > allege + 0.01:
			a.etiquette = "aileron:joue"
			a.regler(Color(0.62, 0.63, 0.62), "peinture")
			a.boite(Vector3(x1 - 0.5 * e, cote * demi_timo, 0.5 * (allege + allege_timo)),
					Vector3(e, 0.16, allege_timo - allege))
		# Plancher (débordant du bordé), toit et visière, plafond vu du dedans.
		var ymin := minf(cote * demi_timo, cote * bout)
		var ymax := maxf(cote * demi_timo, cote * bout)
		# Plancher en quatre dalles autour de la fenêtre, vitrage, cadre.
		var fy0: float = fenetres[0 if cote < 0.0 else 1][2]
		var fy1: float = fenetres[0 if cote < 0.0 else 1][3]
		a.etiquette = "aileron:plancher"
		a.regler(couleur, "peinture")
		var zc := plancher - 0.15
		a.boite(Vector3(0.5 * (x0 + fx0), 0.5 * (ymin + ymax), zc), Vector3(fx0 - x0, ymax - ymin, 0.3))
		a.boite(Vector3(0.5 * (fx1 + x1), 0.5 * (ymin + ymax), zc), Vector3(x1 - fx1, ymax - ymin, 0.3))
		a.boite(Vector3(0.5 * (fx0 + fx1), 0.5 * (ymin + fy0), zc), Vector3(fx1 - fx0, fy0 - ymin, 0.3))
		a.boite(Vector3(0.5 * (fx0 + fx1), 0.5 * (fy1 + ymax), zc), Vector3(fx1 - fx0, ymax - fy1, 0.3))
		a.etiquette = "aileron:fenetre"
		a.regler(vitre, "metal")
		a.quad(Atelier.p(fx0, fy0, plancher - 0.3), Atelier.p(fx1, fy0, plancher - 0.3), Atelier.p(fx1, fy1, plancher - 0.3),
				Atelier.p(fx0, fy1, plancher - 0.3), Vector3.DOWN)
		if c.interieur:
			# Plancher sombre vu du dedans (comme celui de la timonerie), autour de la fenêtre.
			a.etiquette = "aileron:plancher"
			a.regler(Color(0.09, 0.1, 0.11), "peinture")
			var zp := plancher + 0.01
			for dalle: Array in [[x0, fx0, ymin, ymax], [fx1, x1, ymin, ymax], [fx0, fx1, ymin, fy0], [fx0, fx1, fy1, ymax]]:
				a.quad(Atelier.p(dalle[0], dalle[2], zp), Atelier.p(dalle[1], dalle[2], zp), Atelier.p(dalle[1], dalle[3], zp),
						Atelier.p(dalle[0], dalle[3], zp), Vector3.UP)
		a.etiquette = "aileron:fenetre"
		a.regler(Color(0.2, 0.21, 0.22), "peinture", Atelier.DETAIL_MOYEN)
		a.debut_piece("aileron:fenetre")
		for cadre: Array in [[Vector3(fx0, fy0, plancher + 0.02), Vector3(fx1, fy0, plancher + 0.02)],
				[Vector3(fx0, fy1, plancher + 0.02), Vector3(fx1, fy1, plancher + 0.02)],
				[Vector3(fx0, fy0, plancher + 0.02), Vector3(fx0, fy1, plancher + 0.02)],
				[Vector3(fx1, fy0, plancher + 0.02), Vector3(fx1, fy1, plancher + 0.02)]]:
			a.barre(cadre[0], cadre[1], 0.06)
		a.fin_piece()
		# Toit : jusqu'à la visière de la timonerie (même avant), au-delà du haut des vitres du bout.
		a.etiquette = "aileron:toit"
		a.regler(couleur, "peinture")
		var x_visiere := x1 + recul + 0.7
		var y_toit := cote * (bout + recul + 0.1)
		a.boite(Vector3(0.5 * (x0 - 0.1 + x_visiere), 0.5 * (cote * demi_timo + y_toit), toit + 0.12),
				Vector3(x_visiere - x0 + 0.1, absf(y_toit - cote * demi_timo), 0.25))
		if c.interieur:
			a.etiquette = "aileron:plafond"
			a.regler(Color(0.16, 0.17, 0.18), "peinture")
			var plafond_contour := PackedVector2Array()
			for q in haut_dedans:
				plafond_contour.append(q)
			a.plancher(plafond_contour, plafond, false)
		# Garde-corps du toit : avant, bout et arrière de l'aileron (le toit de la timonerie et du pont 10 a les siens).
		a.etiquette = "aileron:garde_corps"
		a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
		var yg := cote * (bout + recul - 0.1)
		var x_garde_av := x1 + recul + 0.5
		var y_pont := cote * (_bord(c, x0 - 0.1) - 0.4)
		a.garde_corps([Vector3(x_garde_av, cote * (demi_timo + 0.1), toit + 0.25), Vector3(x_garde_av, yg, toit + 0.25),
				Vector3(x0 - 0.1, yg, toit + 0.25), Vector3(x0 - 0.1, y_pont, toit + 0.25)], 1.0, 1.8)
		c.volumes.append({"x0": x0, "x1": x1, "y0": ymin, "y1": ymax, "haut": plancher})


## Pourtour `pts` décalé de `distance` le long des normales extérieures de ses côtés (en onglet aux sommets) ; seuls
## les côtés d'indice < `cotes_decales` sont décalés (les autres restent en place, leurs sommets ne suivent que leurs
## voisins décalés).
static func _decaler(pts: PackedVector2Array, normales: Array[Vector2], distance: float,
		cotes_decales: int) -> PackedVector2Array:
	var resultat := PackedVector2Array()
	var n := pts.size()
	for i in n:
		var decalage := Vector2.ZERO
		var na := normales[i - 1] if i > 0 and i - 1 < cotes_decales else Vector2.ZERO
		var nb := normales[i] if i < n - 1 and i < cotes_decales else Vector2.ZERO
		var m := na + nb
		if m.length() > 1e-4:
			var unitaire := m.normalized()
			var reference := nb if nb != Vector2.ZERO else na
			decalage = unitaire * distance / maxf(unitaire.dot(reference), 0.5)
		resultat.append(pts[i] + decalage)
	return resultat


## Cheminée longue et basse de la classe E-Flexer (§ 3.2.1, point 7) : caisson de x_ar à x_av, demi-largeur `demi`,
## de z0 à z1 ; profil : avant vertical en bas puis incliné vers l'arrière jusqu'au dessus, arrière presque vertical ;
## trois bandes aux couleurs de la livrée (cheminée, bande, haut), sans dessin ; deux groupes de tuyaux
## d'échappement inclinés.
static func _cheminee_longue(c: Chantier, x_ar: float, x_av: float, demi: float, z0: float, z1: float) -> void:
	c.a.etiquette = "cheminee"
	var a := c.a
	var l := c.livree
	a.debut_piece("cheminee:caisson")
	var h := z1 - z0
	var x_haut_av := x_av - 1.2 * h
	var x_haut_ar := x_ar + 0.15 * h
	var profil := PackedVector2Array([Vector2(x_ar, z0), Vector2(x_av, z0), Vector2(x_av, z0 + 0.17 * h),
			Vector2(x_haut_av, z1), Vector2(x_haut_ar, z1)])
	var bandes := [[z0, z0 + 0.55 * h, l.cheminee], [z0 + 0.55 * h, z0 + 0.82 * h, l.cheminee_bande],
			[z0 + 0.82 * h, z1, l.cheminee_haut]]
	for bande: Array in bandes:
		var b0: float = bande[0]
		var b1: float = bande[1]
		var rectangle := PackedVector2Array([Vector2(x_ar - 1.0, b0), Vector2(x_av + 1.0, b0), Vector2(x_av + 1.0, b1),
				Vector2(x_ar - 1.0, b1)])
		a.regler(bande[2], "peinture")
		for morceau: PackedVector2Array in Geometry2D.intersect_polygons(profil, rectangle):
			var triangles := Geometry2D.triangulate_polygon(morceau)
			for cote: float in [-1.0, 1.0]:
				for t in range(0, triangles.size(), 3):
					var q0 := morceau[triangles[t]]
					var q1 := morceau[triangles[t + 1]]
					var q2 := morceau[triangles[t + 2]]
					a.tri(Atelier.p(q0.x, cote * demi, q0.y), Atelier.p(q1.x, cote * demi, q1.y),
							Atelier.p(q2.x, cote * demi, q2.y), Atelier.v(0.0, cote, 0.0))
			var sens := Atelier._sens(morceau)
			for i in morceau.size():
				var q0 := morceau[i]
				var q1 := morceau[(i + 1) % morceau.size()]
				var horizontale := absf(q0.y - q1.y) < 1e-3
				if horizontale and absf(q0.y - z1) > 1e-3:
					continue                     # coupe entre deux bandes, ou pied sur le toit
				var arete := q1 - q0
				var n := Vector2(arete.y, -arete.x).normalized() * sens
				a.quad(Atelier.p(q0.x, -demi, q0.y), Atelier.p(q1.x, -demi, q1.y), Atelier.p(q1.x, demi, q1.y),
						Atelier.p(q0.x, demi, q0.y), Atelier.v(n.x, 0.0, n.y))
	a.fin_piece()
	# Tuyaux d'échappement : deux groupes de trois, inclinés vers l'arrière, dépassant de 1,6 m.
	a.regler(Color(0.18, 0.18, 0.18), "metal", Atelier.DETAIL_MOYEN)
	for xt: float in [x_haut_av - 2.5, x_haut_ar + 3.0]:
		for yt: float in [-1.7, 0.0, 1.7]:
			a.cylindre(Vector3(xt, yt, z1 - 0.6), Vector3(xt - 0.7, yt, z1 + 2.2), 0.5, 0.5, 10)
	c.appui(x_ar, x_av, demi, z1)


## Garde-corps le long du bord d'un toit affleurant (des deux bords), de x0 à x1, au niveau z, `retrait` m en dedans.
static func _garde_corps_bord(c: Chantier, x0: float, x1: float, z: float, retrait: float) -> void:
	c.a.etiquette = "garde_corps_bord"
	if x1 <= x0:
		return
	var pts := []
	var n := maxi(ceili((x1 - x0) / 4.0), 1)
	for i in n + 1:
		var x := lerpf(x0, x1, float(i) / n)
		pts.append(Vector3(x, _bord(c, x) - retrait, z))
	c.a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	c.a.garde_corps(pts, 1.1, 1.6)
	c.a.garde_corps(miroir(pts), 1.1, 1.6)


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
	c.a.etiquette = "garde_corps_toit"
	if x1 <= x0:
		return
	c.a.regler(GRIS, "peinture", Atelier.DETAIL_FIN)
	c.a.garde_corps([Vector3(x1, -demi, z), Vector3(x0, -demi, z), Vector3(x0, demi, z), Vector3(x1, demi, z)],
			1.1, 1.6)
