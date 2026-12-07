# ETDEL © 2026 — Phileas Radar : ARPA, acquisition manuelle et poursuite des cibles sur la vidéo brute reçue (J20)
#
# ARPA du client radar (docs/20_instruments.md § 6.3, exception de docs/00_cadre.md § 2 principe 2) : une par écran, sur
# la seule vidéo reçue (video_radar.gd), jamais sur la position vraie des navires. Comportement d'après le Sperry
# BridgeMaster E User Guide 65800010A-6 (« UG ») ch. 7 et 8 ; exigences de la résolution OMI MSC.192(79) § 5.25.
#
# À chaque passage de l'antenne sur une cible : relevé extrait de la vidéo brute dans une fenêtre autour de la position
# prédite (seuil propre au poursuiteur, indépendant du gain, de la mer et de la pluie de l'écran, UG 7.8), écho le plus
# proche de la prédiction et ses cases contiguës au-dessus du seuil, centre pondéré. Comme l'appareil, qui ne distingue
# pas une terre d'un navire, un écho plus grand que la fenêtre (terre, jetée, fouillis étendu) donne un relevé : le
# centre de sa partie comprise dans la porte, qui recale la position de la piste sans changer sa vitesse (une pointe se
# suit ; sur une côte rectiligne, la piste peut glisser le long de la côte ; un navire accolé à un quai y garde sa
# vitesse). Relevé rapporté au vrai par le cap du gyro à la réception du rayon, et à la terre par
# l'estime du navire tirée de la vitesse du mode choisi à l'écran, fond (NAV) ou eau (LOG-W, MANUAL, avec ou sans dérive
# saisie) (MSC.192(79) § 5.25.1.1 : position relative de la cible et mouvement du navire ; UG 4.5–4.8) ; filtre de
# poursuite à vitesse constante dans ce repère (Est, Nord). Point de référence commun (CCRP, MSC.192(79) § 5.9) : le
# point dont le poste reçoit la position et la vitesse (GPS en O) ; l'écart de l'antenne de l'émetteur choisi
# (navires[].radars, TX A puis TX B) y est compensé à chaque relevé, tourné par le cap du gyro du rayon : l'estime de
# l'antenne est celle de O plus ce bras de levier, sa vitesse (v_O + r × bras) est prise en compte par le cap de chaque
# relevé, sans dériver r. Sans le champ (serveur ancien) : aucune compensation. Distance, relevé, CPA, TCPA, BCR,
# symboles et vecteurs du PPI sont rapportés au CCRP (relative), comme tout l'écran (ecran_radar.gd) ; la fenêtre
# d'extraction et l'acquisition restent à l'antenne, origine de la vidéo reçue (relative_antenne). Relevé hors de la
# porte ou absent : un tour manqué ; 6 de suite : cible perdue pour de bon (UG 7.11). Deux échos proches peuvent permuter.
#
# Filtre α-β à mémoire croissante (moindres carrés d'une droite sur les n + 1 relevés : α = 2(2n+1)/((n+2)(n+1)),
# β = 6/((n+2)(n+1)) ; n = 1 : droite par les deux premiers relevés ; filtre g-h à mémoire croissante de Brookner E.,
# *Tracking and Kalman Filtering Made Easy*, Wiley 1998, chap. 1 et 6, non relu ici), plafonnée à MEMOIRE_MAX relevés,
# puis gains fixes (filtre α-β de mémoire équivalente). Méthode d'ensemble (relevés extraits de la
# vidéo, association par porte, filtre, cycle de vie, CPA et TCPA) comparable à l'ARPA de Mayara (Apache-2.0,
# docs/recherches/ressources_libres.md § 9.5), lue comme méthode seulement, sans reprise de code.
extends RefCounted

const VideoRadar := preload("res://poste/radar/video_radar.gd")

const MILLE := 1852.0
const N := VideoRadar.RAYONS_PAR_TOUR
const NUMERO_MAX := 60                  # UG 7.12 : numéros de 1 à 60, trous comblés seulement après le maximum
const RELEVES_VECTEUR := 16             # UG 7.12 : vecteur après 16 bons relevés
const DISTANCE_ESTIME := 0.25 * MILLE   # UG 7.8 : aucune acquisition, cibles suivies à l'estime en deçà
const DISTANCE_ABANDON := 40.0 * MILLE  # UG 8.11 : abandon d'office au-delà
const TOURS_PERTE := 6                  # UG 7.11 : LOST TARGET après 6 tours sans relevé
const TOURS_ABANDON := 60               # UG 8.11 : abandon d'office après 60 tours sans relevé
const DELAI_SANS_GYRO := 60.0           # UG 7.10 : toutes les cibles abandonnées 1 min après la perte du compas
## Mémoire du filtre (relevés). ESTIME : 40 tours (100 s à 24 tr/min), vitesse lissée à 0,1 nœud près (1 σ) pour un
## relevé à 25 m près, sous les 0,5 nœud de MSC.192(79) tableau 3 à 3 min ; mémoire ramenée à 6 relevés après deux
## résidus de plus d'une demi-porte de suite (manœuvre de la cible, § 5.25.4.4). Un relevé tronqué à la porte (écho qui
## déborde à tous les paliers) recale la position seule, ni vitesse ni manœuvre : choix de conception, son centre est
## celui de la partie de l'écho que découpe la porte posée sur la prédiction, il suit la porte et non la cible, et son
## écart ne mesure pas le mouvement (essai : vitesse reprise sur ces écarts, des terres acquises partaient à plus de
## 40 nœuds et un navire longeant une jetée prenait la vitesse du glissement le long de la côte).
const MEMOIRE_MAX := 40
const MEMOIRE_MANOEUVRE := 6
## Seuil d'extraction (dB au-dessus du bruit). ESTIME : 12 dB fixes, une case de bruit seul (puissance exponentielle) le
## dépasse avec une probabilité e^(−10^1,2) ≈ 1,3·10⁻⁷, moins d'une fausse alarme par fenêtre en 1 000 tours ; dans le
## fouillis, médiane de la fenêtre + 13,6 dB (même écart que 12 dB au-dessus de la médiane du bruit, −1,6 dB).
const SEUIL_DB := 12.0
const MARGE_MEDIANE_DB := 13.6
## Paliers du seuil (dB au-dessus du seuil de base) quand l'écho déborde de la fenêtre. ESTIME : un navire reste un pic
## de plus de 6 dB au-dessus d'un fouillis étendu, isolé à l'un des paliers ; un écho qui déborde à tous (terre, navire
## accolé à un quai) est relevé sur sa partie comprise dans la porte, au palier le plus haut qui en laisse une.
const PALIERS_DB := [0.0, 6.0, 12.0, 18.0]
## Porte d'association (rayon autour de la prédiction, m). ESTIME : 500 m pendant l'acquisition (clic de l'opérateur,
## vitesse inconnue : 150 nœuds relatifs, UG 7.8, font 193 m par tour) ; ensuite 150 m, plus 0,5° en gisement (centre
## d'un écho de 0,95° d'ouverture), plus 100 m par tour manqué.
const PORTE_ACQUISITION := 500.0
const RELEVES_ACQUISITION := 4
const PORTE_BASE := 150.0
const PORTE_ANGLE := 0.5 * PI / 180.0
const PORTE_MANQUE := 100.0
## Fenêtre d'extraction : porte plus une demi-longueur d'écho (m). ESTIME : 250 m, demi-navire de 300 m et impulsion
## longue (1,2 µs : 180 m), pour qu'un navire centré dans la porte y tienne entier ; un écho plus grand que la fenêtre
## n'est relevé que sur sa partie comprise dans la porte.
const DEMI_ECHO := 250.0
const DEMI_OUVERTURE := 3               # rayons : ouverture de 0,95° (NOTICE_RADAR.md § 2) = 5,4 rayons de 1/2048 tour
const GISEMENTS_MAX := 128              # demi-largeur de la fenêtre (rayons, 22,5°), près du navire
## Grille de lecture de la fenêtre (cases au plus) : au-delà, une case sur deux, trois…, toujours plus fine que l'écho.
const GRILLE_DISTANCE := 96
const GRILLE_GISEMENT := 64
## Poursuite reprise tous les 32 rayons reçus (1/64 de tour, 39 ms à 24 tr/min) : ESTIME, coût borné quel que soit le
## nombre d'images par seconde.
const RAYONS_PAR_ESSAI := 32


class Cible:
	var numero := 0
	var position := Vector2.ZERO        # m (Est, Nord) dans le repère de l'estime du navire, à heure_maj
	var vitesse := Vector2.ZERO         # m/s, vraie (fond ou eau, selon le mode de vitesse)
	var heure_maj := 0.0                # s de simulation du dernier relevé
	var releves := 0                    # bons relevés depuis l'acquisition
	var memoire := 0                    # n du filtre
	var manques := 0                    # tours de suite sans relevé
	var forts := 0                      # résidus forts de suite
	var heure_essai := -INF             # dernier passage de l'antenne traité
	var g_fin := -1                     # dernier rayon de la fenêtre attendue (−1 : à recalculer)
	var perdue := false


var cibles: Array[Cible] = []
var dernier_numero := 0
## Estime du navire (m, Est, Nord) à heure_propre, tirée de la vitesse du mode de vitesse ; nulle sans source valide.
var propre := Vector2.ZERO
var heure_propre := NAN
var vitesse_propre := Vector2.ZERO
var hdg := NAN                          # cap du gyro (rad ; NAN : absent)
## Bras de levier de l'antenne de l'émetteur choisi (m depuis O, x avant, y tribord : navires[].radars) ; nul : aucune
## compensation.
var bras := Vector2.ZERO
var journal := false                    # essais : une ligne par relevé
var cout_us := 0                        # temps d'extraction cumulé (µs)
var extractions := 0
var _sans_gyro_depuis := NAN
var _rayons_vus := -1
var _reference := ""


## Mesures du navire : cap du gyro (rad ; NAN : absent) et vitesse propre (m/s, Est, Nord) du mode de vitesse de
## l'écran, rapportée au fond ou à l'eau (UG 4.5–4.8) ; `reference` change avec le mode, la vitesse manuelle ou la
## dérive saisie. À ce changement, les cibles passent dans le nouveau repère sans saut de leur mouvement relatif :
## leur vitesse prend l'écart des vitesses propres (vecteurs vrais, COG/SOG ou CSE/STW, rapportés au fond ou à l'eau),
## leur position l'écart d'estime depuis leur dernier relevé ; CPA et TCPA, relatifs, ne changent pas.
func mesures(cap: float, vitesse: Vector2, reference: String) -> void:
	hdg = cap
	if reference != _reference and is_finite(heure_propre):
		var ecart := vitesse - vitesse_propre
		for c in cibles:
			c.position -= ecart * (heure_propre - c.heure_maj)
			c.vitesse += ecart
	_reference = reference
	vitesse_propre = vitesse


func propre_a(t: float) -> Vector2:
	return propre + vitesse_propre * (t - heure_propre)


## Écart de l'antenne au CCRP (m, Est, Nord vrais) au cap donné ; nul sans cap.
func levier(cap: float) -> Vector2:
	if not is_finite(cap):
		return Vector2.ZERO
	return Vector2(bras.x * sin(cap) + bras.y * cos(cap), bras.x * cos(cap) - bras.y * sin(cap))


## Position relative au CCRP (m, Est, Nord vrais) à l'heure t, prédite à vitesse constante (cible perdue comprise,
## jusqu'à l'acquittement de LOST TARGET : décision d'ETDEL).
func relative(c: Cible, t: float) -> Vector2:
	return c.position + c.vitesse * (t - c.heure_maj) - propre_a(t)


## Position relative à l'antenne, origine de la vidéo reçue (fenêtre d'extraction), au cap du gyro.
func relative_antenne(c: Cible, t: float) -> Vector2:
	return relative(c, t) - levier(hdg)


func vitesse_relative(c: Cible) -> Vector2:
	return c.vitesse - vitesse_propre


func vecteur_pret(c: Cible) -> bool:
	return c.releves >= RELEVES_VECTEUR and not c.perdue


## [CPA (m), TCPA (s)] ; TCPA infini sans mouvement relatif.
func cpa_tcpa(c: Cible, t: float) -> Vector2:
	var p := relative(c, t)
	var w := vitesse_relative(c)
	var w2 := w.length_squared()
	if w2 < 1e-6:
		return Vector2(p.length(), INF)
	var tcpa := -p.dot(w) / w2
	return Vector2((p + w * tcpa).length(), tcpa)


## [BCR (m), BCT (s)] : passage de la cible sur la ligne de foi prolongée sur l'avant ; NAN si elle n'y passe pas.
func bcr_bct(c: Cible, t: float) -> Vector2:
	var p := relative(c, t)
	var w := vitesse_relative(c)
	var axe := Vector2(sin(hdg), cos(hdg))
	var croise := axe.cross(w)
	if not is_finite(hdg) or absf(croise) < 1e-9:
		return Vector2(NAN, NAN)
	var temps := -axe.cross(p) / croise
	var point := p + w * temps
	if temps < 0.0 or point.dot(axe) < 0.0:
		return Vector2(NAN, NAN)
	return Vector2(point.dot(axe), temps)


func cible(numero: int) -> Cible:
	for c in cibles:
		if c.numero == numero:
			return c
	return null


## Acquisition sur un point relatif à l'antenne (m, Est, Nord vrais) à l'heure t (le clic de l'écran, posé depuis le
## CCRP, y est ramené par levier) ; rend le numéro, 0 si toutes les places sont prises (TRACKS FULL, UG 7.8).
func acquerir(point: Vector2, t: float) -> int:
	if cibles.size() >= NUMERO_MAX or not is_finite(t):
		return 0
	if not is_finite(heure_propre):
		heure_propre = t
	var numero := dernier_numero
	for i in NUMERO_MAX:
		numero = numero % NUMERO_MAX + 1
		if cible(numero) == null:
			break
	dernier_numero = numero
	var c := Cible.new()
	c.numero = numero
	c.position = propre_a(t) + levier(hdg) + point
	c.heure_maj = t
	cibles.append(c)
	return numero


func abandonner(numero: int) -> void:
	cibles.erase(cible(numero))


func abandonner_tout() -> void:
	cibles.clear()


## Avance l'estime du navire et poursuit les cibles sur les rayons reçus (une fois par image).
func mettre_a_jour(video: VideoRadar) -> void:
	var t := video.heure
	if not is_finite(t):
		return
	if not is_finite(heure_propre) or t < heure_propre or t - heure_propre > 30.0:
		heure_propre = t                # reprise après la veille : l'estime repart d'ici
	propre = propre_a(t)
	heure_propre = t
	if not is_finite(hdg):
		if is_nan(_sans_gyro_depuis):
			_sans_gyro_depuis = t
		elif t - _sans_gyro_depuis >= DELAI_SANS_GYRO:
			abandonner_tout()
		return                          # sans gyro, aucun relevé rapporté au vrai
	_sans_gyro_depuis = NAN
	if video.rayons_recus - _rayons_vus < RAYONS_PAR_ESSAI and video.rayons_recus >= _rayons_vus:
		return
	_rayons_vus = video.rayons_recus
	var debut := Time.get_ticks_usec()
	for c in cibles.duplicate():
		if c.perdue:
			if t - c.heure_maj >= TOURS_ABANDON * video.periode:
				cibles.erase(c)
			continue
		if c.g_fin >= 0 and video.heures_lignes[c.g_fin] <= c.heure_essai + 0.5 * video.periode:
			continue                    # l'antenne n'a pas encore passé la fenêtre
		_poursuivre(c, video, t)
	cout_us += Time.get_ticks_usec() - debut


func _porte(c: Cible, distance: float) -> float:
	if c.releves < RELEVES_ACQUISITION:
		return PORTE_ACQUISITION
	return PORTE_BASE + PORTE_ANGLE * distance + PORTE_MANQUE * c.manques


func _poursuivre(c: Cible, video: VideoRadar, t: float) -> void:
	var prevue := relative_antenne(c, t)
	var distance := prevue.length()
	var porte := _porte(c, distance)
	c.g_fin = -1
	if distance > DISTANCE_ABANDON:
		cibles.erase(c)
		return
	if distance < DISTANCE_ESTIME or distance + porte + DEMI_ECHO > video.portee:
		c.heure_essai = t               # à l'estime (trop près, ou hors de la vidéo) : ni relevé, ni manque
		return
	var gisement := fposmod(atan2(prevue.x, prevue.y) - hdg, TAU) / TAU * N
	var dg := mini(ceili((porte + DEMI_ECHO) / distance * N / TAU) + DEMI_OUVERTURE, GISEMENTS_MAX)
	var g0 := floori(gisement) - dg
	var g1 := floori(gisement) + dg
	c.g_fin = posmod(g1, N)
	# Antenne passée sur toute la fenêtre depuis le dernier tour traité.
	var limite := c.heure_essai + 0.5 * video.periode
	if video.heures_lignes[posmod(g0, N)] <= limite or video.heures_lignes[posmod(g1, N)] <= limite:
		return
	c.heure_essai = video.heures_lignes[posmod(g1, N)]
	extractions += 1
	var releve: Variant = _extraire(c, video, g0, g1, gisement, distance, porte)
	if releve == null:
		c.manques += 1
		if c.manques >= TOURS_PERTE:
			c.perdue = true
			if journal:
				print("ARPA perdue;%.2f;%d" % [t, c.numero])
		return
	c.manques = 0
	_filtrer(c, Vector2(releve.x, releve.y), releve.z, porte, releve.w > 0.0)


## Relevé (Est, Nord vrais dans le repère de l'estime, heure, 1 s'il est tronqué à la porte, sinon 0) de l'écho le
## plus proche de la prédiction, ou null.
## Fenêtre lue sur une grille d'au plus GRILLE_DISTANCE × GRILLE_GISEMENT cases ; survol à pas double (fond et cases
## candidates : un écho de navire couvre toujours plus de deux cases et deux rayons, ouverture de 5,4 rayons), puis
## écho complet par proximité à pleine grille.
func _extraire(c: Cible, video: VideoRadar, g0: int, g1: int, gisement: float, distance: float, porte: float) -> Variant:
	var case := video.portee / VideoRadar.CASES
	var demi := porte + DEMI_ECHO
	var c0 := clampi(floori((distance - demi) / case), 0, VideoRadar.CASES - 1)
	var c1 := clampi(ceili((distance + demi) / case), 0, VideoRadar.CASES - 1)
	var pas_c := maxi(1, ceili(float(c1 - c0 + 1) / GRILLE_DISTANCE))
	var pas_g := maxi(1, ceili(float(g1 - g0 + 1) / GRILLE_GISEMENT))
	var nc := (c1 - c0) / pas_c + 1
	var ng := (g1 - g0) / pas_g + 1
	var rangs: Array[PackedByteArray] = []
	for k in ng:
		rangs.append(video.lignes[posmod(g0 + k * pas_g, N)])
	var seuil_fixe := ceili((SEUIL_DB - video.zero_db) / video.pas_db)
	var histogramme := PackedInt32Array()
	histogramme.resize(256)
	var lues := 0
	var candidats := PackedInt32Array()
	for k in range(0, ng, 2):
		var rang := rangs[k]
		if rang.size() < VideoRadar.CASES:
			continue
		for j in range(0, nc, 2):
			var code := rang[c0 + j * pas_c]
			histogramme[code] += 1
			if code >= seuil_fixe:
				candidats.append(k * nc + j)
		lues += (nc + 1) / 2
	if candidats.is_empty():
		return null
	var mediane := 0
	var cumul := 0
	for code in 256:
		cumul += histogramme[code]
		if cumul * 2 > lues:
			mediane = code
			break
	var seuil := maxi(seuil_fixe, mediane + ceili(MARGE_MEDIANE_DB / video.pas_db))
	# Écho le plus proche de la prédiction ; s'il déborde de la fenêtre (écho noyé dans un fouillis plus étendu, ou
	# terre), seuil relevé par paliers ; débordant à tous les paliers, sa partie comprise dans la porte, au palier le
	# plus haut qui en laisse une (le pic qui ressort, s'il y en a un).
	var kp := (gisement - g0) / pas_g
	var jp := (distance / case - 0.5 - c0) / pas_c
	var metre_k := pas_g * TAU / N * distance
	var metre_j := pas_c * case
	var centre := Vector2(NAN, NAN)
	var tronque := false
	var seuils := PackedInt32Array()
	for palier in PALIERS_DB:
		var seuil_palier := seuil + ceili(palier / video.pas_db)
		var echo := _echo(rangs, candidats, nc, ng, c0, pas_c, seuil_palier, kp, jp, metre_k, metre_j)
		if echo.is_empty():
			break                       # plus aucune case candidate
		if echo.size() == 2:
			centre = Vector2(echo[0], echo[1])
			break
		seuils.append(seuil_palier)
	if is_nan(centre.x):
		for i in range(seuils.size() - 1, -1, -1):
			var echo := _echo(rangs, candidats, nc, ng, c0, pas_c, seuils[i], kp, jp, metre_k, metre_j, porte)
			if echo.size() == 2:
				centre = Vector2(echo[0], echo[1])
				tronque = true
				break
	if is_nan(centre.x):
		return null
	var g := g0 + centre.x * pas_g
	var rayon := posmod(roundi(g), N)
	var heure := video.heures_lignes[rayon]
	var cap := video.caps_lignes[rayon] if is_finite(video.caps_lignes[rayon]) else hdg
	var releve_distance := (c0 + centre.y * pas_c + 0.5) * case
	var releve_vrai := (g + 0.5) / N * TAU + cap
	var z := propre_a(heure) + levier(cap) + Vector2(sin(releve_vrai), cos(releve_vrai)) * releve_distance
	var prediction := c.position + c.vitesse * (heure - c.heure_maj)
	if z.distance_to(prediction) > porte:
		return null
	return Vector4(z.x, z.y, heure, 1.0 if tronque else 0.0)


## Centre (k, j) de l'écho au-dessus du seuil né de la case candidate la plus proche de (kp, jp) (cases contiguës,
## 8 voisines, pondérées par l'excès sur le seuil) ; [false] s'il touche le bord de la fenêtre ; [] sans candidate.
## Avec une porte (m) : centre de la seule partie de l'écho comprise dans la porte autour de (kp, jp), jamais [false] ;
## [] si la candidate la plus proche est hors de la porte.
func _echo(rangs: Array[PackedByteArray], candidats: PackedInt32Array, nc: int, ng: int, c0: int, pas_c: int,
		seuil: int, kp: float, jp: float, metre_k: float, metre_j: float, porte := INF) -> Array:
	var tronque := is_finite(porte)
	var porte2 := porte * porte
	var graine := -1
	var meilleure := INF
	for i in candidats:
		var k := i / nc
		var j := i % nc
		if rangs[k][c0 + j * pas_c] >= seuil:
			var d := pow((k - kp) * metre_k, 2) + pow((j - jp) * metre_j, 2)
			if d < meilleure:
				meilleure = d
				graine = i
	if graine < 0 or (tronque and meilleure > porte2):
		return []
	var vues := PackedByteArray()
	vues.resize(nc * ng)
	vues[graine] = 1
	var pile := PackedInt32Array([graine])
	var poids := 0.0
	var somme_k := 0.0
	var somme_j := 0.0
	while not pile.is_empty():
		var i := pile[pile.size() - 1]
		pile.remove_at(pile.size() - 1)
		var k := i / nc
		var j := i % nc
		var w := float(rangs[k][c0 + j * pas_c] - seuil + 1)
		poids += w
		somme_k += w * k
		somme_j += w * j
		if k == 0 or j == 0 or k == ng - 1 or j == nc - 1:
			if not tronque:
				return [false]
			continue                        # porte qui touche le bord de la fenêtre : case comptée, sans voisines
		for dk in 3:
			var rang := rangs[k + dk - 1]
			if rang.size() < VideoRadar.CASES:
				continue
			for dj in 3:
				var v := i + (dk - 1) * nc + dj - 1
				if vues[v] == 0 and rang[c0 + (j + dj - 1) * pas_c] >= seuil and (not tronque
						or pow((k + dk - 1 - kp) * metre_k, 2) + pow((j + dj - 1 - jp) * metre_j, 2) <= porte2):
					vues[v] = 1
					pile.append(v)
	return [somme_k / poids, somme_j / poids]


func _filtrer(c: Cible, z: Vector2, t: float, porte: float, tronque: bool) -> void:
	if c.releves == 0:
		c.position = z
		c.vitesse = Vector2.ZERO
		c.heure_maj = t
		c.releves = 1
		c.memoire = 1
	else:
		var dt := t - c.heure_maj
		if dt <= 0.0:
			return
		var prediction := c.position + c.vitesse * dt
		var residu := z - prediction
		if c.releves >= RELEVES_VECTEUR and residu.length() > 0.5 * porte and not tronque:
			c.forts += 1
			if c.forts >= 2:
				if journal:
					print("ARPA manoeuvre;%.2f;%d;%d;%.1f" % [t, c.numero, c.memoire, residu.length()])
				c.memoire = mini(c.memoire, MEMOIRE_MANOEUVRE)
		else:
			c.forts = 0
		var n := float(c.memoire)
		var alpha := 2.0 * (2.0 * n + 1.0) / ((n + 2.0) * (n + 1.0))
		var beta := 6.0 / ((n + 2.0) * (n + 1.0))
		c.position = prediction + residu * alpha
		if not tronque:
			c.vitesse += residu * (beta / dt)
		c.heure_maj = t
		c.releves += 1
		c.memoire = mini(c.memoire + 1, MEMOIRE_MAX)
	if journal:
		var p := relative(c, t)
		var w := vitesse_relative(c)
		var cpa := cpa_tcpa(c, t)
		print("ARPA;%.2f;%d;%d;%.1f;%.1f;%.3f;%.3f;%.3f;%.3f;%.1f;%.1f" % [t, c.numero, c.releves, p.x, p.y, c.vitesse.x,
				c.vitesse.y, w.x, w.y, cpa.x, cpa.y if is_finite(cpa.y) else 1e9])
