# ETDEL © 2026 — état de la mer de la vue 3D (0.15.1) : mer du vent d'après le vent publié (affichage seul)
#
# Affichage seul (aucun effet sur le monde ; la houle physique et les mouvements du navire viendront en J13) :
# la mer du vent est tirée du vent vrai publié par le serveur (etat.environnement.vent, déjà amené par une rampe de
# 60 s), puis suivie avec un retard (la mer se lève et tombe moins vite que le vent : constante de temps TAU_MER).
# - Force de Beaufort continue : v = 0,836·B^(3/2) m/s (OMM, relation de l'échelle de Beaufort, vent à 10 m).
# - Hauteur significative Hs : « hauteur probable des vagues » de la table de Beaufort de l'OMM (haute mer, mer du vent
#   établie), interpolée selon B : 0 ; 0,1 ; 0,2 ; 0,6 ; 1 ; 2 ; 3 ; 4 ; 5,5 ; 7 ; 9 ; 11,5 ; 14 m (forces 0 à 12).
#   Fetch (distance parcourue par le vent sur l'eau) : loi de croissance limitée par le fetch du JONSWAP (Hasselmann
#   et al. 1973 ; Shore Protection Manual 1984, § 3-V) : g·Hs/U² = 1,6·10⁻³·(g·F/U²)^½, bornée par la mer établie ;
#   fetch effectif au navire joué (vue3d/abri.gd : moyenne pondérée des fetchs radiaux de ±40° ; hors de la zone,
#   haute mer) ; abri local des bassins et des jetées dans les shaders (vue3d/vagues.gdshaderinc).
# - Période de pic Tp = 4·√Hs (s, Hs en m) : milieu de la plage des mers du vent √(13·Hs) à √(30·Hs) de la
#   recommandation DNV-RP-C205 (§ 3.5.5), ESTIME ; au moins 1 s. Longueur d'onde du pic λp = g·Tp²/(2π).
# - Spectre JONSWAP (γ = 3,3) autour de ωp = 2π/Tp, étalement directionnel autour de la direction où va le vent.
# - Moutons : fraction de la surface couverte W = 3,84·10⁻⁶·U^3,41 (Monahan et O'Muircheartaigh 1980, U à 10 m en
#   m/s) : 0,1 % à 5 m/s, 1 % à 10 m/s, 4 % à 15 m/s, 11 % à 20 m/s ; premiers moutons vers la force 3 à 4.
# - Traînées d'écume dans le lit du vent : à partir de la force 7 (« l'écume des lames déferlantes est soufflée en
#   traînées dans le lit du vent »), bien marquées à 8, denses à 9 (descriptions de l'échelle de Beaufort, OMM).
# - Courant (0.15.1, remarque d'ETDEL : « l'état de la mer ne colle pas avec le courant ») : vagues de la mer du vent
#   entrant dans un courant uniforme, eau profonde (Longuet-Higgins et Stewart 1961 ; Phillips 1977, § 3.6), au pic
#   du spectre : U composante du courant dans le sens de propagation, c0 = g·Tp/2π, r = U/c0 ;
#   c/c0 = ½·(1 + √(1 + 4r)), longueur λ/λ0 = (c/c0)², hauteur H/H0 = [(c/c0)·(c/c0 + 2r)]^(−1/2). Vent contre
#   courant (r < 0) : mer plus courte et plus creuse ; même sens : plus longue et plus douce. r borné à −0,2 (le
#   blocage des vagues, r = −¼, n'est pas représenté). Moutons multipliés par le carré du rapport des cambrures
#   (choix de rendu, ESTIME : le déferlement croît avec la cambrure). La vitesse d'avance des crêtes n'est pas
#   changée (affichage seul).
# Deux rendus de la même mer (choix d'ETDEL : reprendre une eau libre existante) : FFT (océan de Tessendorf, extension
# libre phileas/addons/godot_ocean_waves, calcul sur la carte graphique, niveaux standard et élevé) ; somme de vagues
# de Gerstner tirées du même spectre (niveau compatibilité, sans calcul sur la carte graphique).
extends RefCounted

const G := 9.81
## Hauteur probable des vagues (m) pour les forces 0 à 12 (OMM, table de l'échelle de Beaufort, haute mer).
const HAUTEURS_PROBABLES: Array[float] = [0.0, 0.1, 0.2, 0.6, 1.0, 2.0, 3.0, 4.0, 5.5, 7.0, 9.0, 11.5, 14.0]
## Constante de temps (s de simulation) de la mer qui suit le vent (ESTIME : la mer du vent met quelques minutes à
## s'établir ; plus court ici pour qu'un réglage de l'instructeur se voie dans la minute).
const TAU_MER := 30.0
const TAU_DIRECTION := 20.0
## Facteur de raideur des vagues de Gerstner (crêtes pointues) : de CALME à FORT selon la force (ESTIME).
const RAIDEUR_CALME := 0.25
const RAIDEUR_FORTE := 0.8
## Écarts des directions des trains de Gerstner autour de la direction moyenne (degrés) et longueurs relatives
## (λ/λp) : choix de rendu (spectre échantillonné autour du pic, étalement de ±45°).
const ECARTS_DIRECTION: Array[float] = [0.0, 24.0, -31.0, 11.0, -17.0, 38.0, -45.0, 6.0, -8.0, 29.0, -23.0, 15.0]
const LONGUEURS_RELATIVES: Array[float] = [1.25, 1.0, 0.8, 0.62, 0.48, 0.36, 0.27, 0.2, 1.6, 0.15, 0.12, 0.09]
## Période des motifs de la mer (m) : la position du navire est prise modulo cette période (vue3d/mer.gdshader).
const PERIODE := 1000.0
## Cascades de l'océan FFT : côté de la tuile (m, diviseur de PERIODE) et bande de longueurs d'onde (m).
const CASCADES := [
	{"tuile": 500.0, "lambda_max": 500.0, "lambda_min": 20.0},
	{"tuile": 100.0, "lambda_max": 20.0, "lambda_min": 4.0},
	{"tuile": 25.0, "lambda_max": 4.0, "lambda_min": 0.4},
]

## Vent suivi (m/s) et direction d'où il vient (rad, grille) ; état de la mer qui en découle (hs : hauteur
## significative vue, courant compris).
var vent := 0.0
var direction := 0.0
var hs := 0.0
## 0.15.1 : effet du courant, suivi comme la mer : hauteur et longueur d'onde rapportées à la mer sans courant.
var facteur_hauteur := 1.0
var facteur_longueur := 1.0
var _connu := false
## r = U/c0 minimal (vent contre courant) : en deçà, la mer approche du blocage (r = −¼), non représenté.
const RAPPORT_COURANT_MIN := -0.2


## Force de Beaufort continue d'un vent (m/s à 10 m) : v = 0,836·B^1,5 (OMM).
static func beaufort(vitesse: float) -> float:
	return pow(maxf(vitesse, 0.0) / 0.836, 2.0 / 3.0)


## Vitesse (m/s) d'une force de Beaufort continue.
static func vitesse_beaufort(force: float) -> float:
	return 0.836 * pow(maxf(force, 0.0), 1.5)


## Hauteur significative de la mer du vent établie (m) pour un vent (m/s) : table de l'OMM interpolée selon B.
static func hauteur_significative(vitesse: float) -> float:
	var b := clampf(beaufort(vitesse), 0.0, 12.0)
	var i := mini(int(floor(b)), 11)
	return lerpf(HAUTEURS_PROBABLES[i], HAUTEURS_PROBABLES[i + 1], b - i)


## Hauteur significative (m) d'une mer du vent limitée par le fetch `fetch` (m) : JONSWAP, bornée par la mer établie.
static func hauteur_fetch(vitesse: float, fetch: float) -> float:
	var etablie := hauteur_significative(vitesse)
	if vitesse <= 0.0 or is_inf(fetch) or is_nan(fetch):
		return etablie
	return minf(etablie, 1.6e-3 * vitesse * sqrt(maxf(fetch, 0.0) / G))


## Période de pic (s) d'une mer du vent de hauteur significative `h` (m) : 4·√Hs, au moins 1 s (ESTIME, DNV-RP-C205).
static func periode_pic(h: float) -> float:
	return maxf(4.0 * sqrt(maxf(h, 0.0)), 1.0)


## Longueur d'onde (m) en eau profonde d'une période (s) : g·T²/(2π).
static func longueur_onde(periode: float) -> float:
	return G * periode * periode / TAU


## Fraction de la surface couverte de moutons (Monahan et O'Muircheartaigh 1980), 0 à 1.
static func moutons(vitesse: float) -> float:
	return clampf(3.84e-6 * pow(maxf(vitesse, 0.0), 3.41), 0.0, 1.0)


## Traînées d'écume dans le lit du vent : 0 sous la force 6,5, 1 à la force 9 (descriptions de Beaufort).
static func trainees(vitesse: float) -> float:
	return smoothstep(6.5, 9.0, beaufort(vitesse))


## État de la mer de Douglas (code 3700 de l'OMM) d'une hauteur significative (m) : 0 calme (sans rides) à 9.
static func douglas(h: float) -> int:
	var bornes := [0.0, 0.1, 0.5, 1.25, 2.5, 4.0, 6.0, 9.0, 14.0]
	if h <= 0.0:
		return 0
	for k in bornes.size():
		if h <= bornes[k]:
			return maxi(k, 1)
	return 9


## Spectre JONSWAP S(ω) (m²·s), γ = 3,3, σ = 0,07 ou 0,09 (Hasselmann et al. 1973), forme de l'extension FFT.
static func jonswap(omega: float, omega_pic: float, alpha: float) -> float:
	if omega <= 0.0:
		return 0.0
	var sigma := 0.07 if omega <= omega_pic else 0.09
	var r := exp(-(omega - omega_pic) * (omega - omega_pic) / (2.0 * sigma * sigma * omega_pic * omega_pic))
	return alpha * G * G / pow(omega, 5.0) * exp(-1.25 * pow(omega_pic / omega, 4.0)) * pow(3.3, r)


## Moment d'ordre 0 du spectre (alpha = 1) entre deux pulsations (rad/s), intégré numériquement.
static func moment(omega_pic: float, omega_min: float, omega_max: float) -> float:
	var n := 400
	var a := maxf(omega_min, 0.05 * omega_pic)
	var b := maxf(omega_max, a)
	if b <= a:
		return 0.0
	# Pas logarithmique : le spectre est étroit autour du pic et décroît en ω⁻⁵.
	var la := log(a)
	var lb := log(b)
	var somme := 0.0
	for i in n:
		var w := exp(la + (lb - la) * (i + 0.5) / n)
		somme += jonswap(w, omega_pic, 1.0) * w
	return somme * (lb - la) / n


## Effet d'un courant uniforme sur des vagues de période `periode_vagues` (s) allant dans le sens unitaire `sens`
## (plan de la scène) : Vector2(H/H0, λ/λ0) (Longuet-Higgins et Stewart 1961, eau profonde). `courant` : vecteur du
## courant dans le plan de la scène (X Est, Z Sud), m/s, vers où il porte.
static func effet_courant(courant: Vector2, sens: Vector2, periode_vagues: float) -> Vector2:
	var c0 := G * maxf(periode_vagues, 0.5) / TAU
	var r := maxf(courant.dot(sens) / c0, RAPPORT_COURANT_MIN)
	var c := 0.5 * (1.0 + sqrt(1.0 + 4.0 * r))
	return Vector2(1.0 / sqrt(c * (c + 2.0 * r)), c * c)


## Mer suivie : vent publié (m/s, direction d'où il vient, rad, grille), `dt` s de simulation depuis l'appel
## précédent (le premier appel fixe la mer d'emblée), fetch effectif au navire (m ; INF : haute mer) ; 0.15.1 :
## courant publié dans le plan de la scène (m/s, vers où il porte ; X Est, Z Sud).
func suivre(vitesse: float, direction_grille: float, dt: float, fetch := INF, courant := Vector2.ZERO) -> void:
	var v := maxf(vitesse, 0.0)
	var sans_courant := hauteur_fetch(v, fetch)
	var vers := direction_grille + PI
	var effet := effet_courant(courant, Vector2(sin(vers), -cos(vers)), periode_pic(sans_courant))
	if not _connu:
		_connu = true
		vent = v
		direction = direction_grille
		facteur_hauteur = effet.x
		facteur_longueur = effet.y
		hs = sans_courant * effet.x
		return
	var f := 1.0 - exp(-maxf(dt, 0.0) / TAU_MER)
	vent = lerpf(vent, v, f)
	facteur_hauteur = lerpf(facteur_hauteur, effet.x, f)
	facteur_longueur = lerpf(facteur_longueur, effet.y, f)
	hs = lerpf(hs, sans_courant * effet.x, f)
	var fd := 1.0 - exp(-maxf(dt, 0.0) / TAU_DIRECTION)
	direction += wrapf(direction_grille - direction, -PI, PI) * fd


## Mer fixée d'emblée (essais, nouvelle session).
func fixer(vitesse: float, direction_grille: float, fetch := INF, courant := Vector2.ZERO) -> void:
	_connu = false
	suivre(vitesse, direction_grille, 0.0, fetch, courant)


func force() -> float:
	return beaufort(vent)


## Période de pic (s) : celle de la mer du vent sans courant ; avec un courant, période propre de la vague
## raccourcie ou allongée (λ = λ0·facteur_longueur, en eau profonde T ∝ √λ).
func periode() -> float:
	return periode_pic(hs / maxf(facteur_hauteur, 1e-3)) * sqrt(maxf(facteur_longueur, 1e-3))


func longueur_pic() -> float:
	return longueur_onde(periode())


## Fraction de la surface couverte de moutons vue : Monahan, multipliée par le carré du rapport des cambrures dû au
## courant (ESTIME, choix de rendu), au plus 1.
func moutons_vus() -> float:
	var cambrure := facteur_hauteur / maxf(facteur_longueur, 1e-3)
	return clampf(moutons(vent) * cambrure * cambrure, 0.0, 1.0)


## Direction où vont les vagues, vecteur unitaire du plan de la scène (X Est, Z Sud).
func sens_propagation() -> Vector2:
	var vers := direction + PI
	return Vector2(sin(vers), -cos(vers))


## Raideur des crêtes (facteur Q de Gerstner, 0 à 1) : crêtes plus pointues par vent fort.
func raideur() -> float:
	return lerpf(RAIDEUR_CALME, RAIDEUR_FORTE, smoothstep(2.0, 8.0, force()))


## Trains de Gerstner tirés du spectre : `n` vecteurs (kx, kz, amplitude, raideur Q) dans le plan de la scène,
## vecteurs d'onde multiples de 2π/PERIODE (la mer reste périodique de PERIODE m), amplitudes telles que
## Σ a²/2 = (Hs/4)² (variance de la mer de hauteur significative Hs).
func trains_gerstner(n: int) -> PackedVector4Array:
	var resultat := PackedVector4Array()
	var lambda_p := longueur_pic()
	var omega_p := TAU / periode()
	var sens := sens_propagation()
	var poids := PackedFloat64Array()
	var vecteurs: Array[Vector2] = []
	var total := 0.0
	n = clampi(n, 0, ECARTS_DIRECTION.size())
	for i in n:
		var lam := maxf(lambda_p * LONGUEURS_RELATIVES[i], 0.5)
		var ecart := deg_to_rad(ECARTS_DIRECTION[i])
		var d := sens.rotated(ecart)
		var k := TAU / lam
		# Vecteur d'onde arrondi aux multiples de 2π/PERIODE (au moins un).
		var m := (d * k / (TAU / PERIODE)).round()
		if m == Vector2.ZERO:
			m = (d * 1.5).round() if (d * 1.5).round() != Vector2.ZERO else Vector2(1.0, 0.0)
		var kv := m * (TAU / PERIODE)
		vecteurs.append(kv)
		var omega := sqrt(G * kv.length())
		# Poids : énergie du spectre autour de la pulsation du train (bande relative constante), étalement en cos².
		var p := jonswap(omega, omega_p, 1.0) * omega * pow(cos(ecart * 0.5 * PI / deg_to_rad(50.0)), 2.0)
		p = maxf(p, 0.0)
		poids.append(p)
		total += p
	var variance := (hs / 4.0) * (hs / 4.0)
	var q := raideur()
	var amplitudes := PackedFloat64Array()
	var somme_qka := 0.0
	for i in n:
		var a := sqrt(2.0 * variance * poids[i] / total) if total > 0.0 else 0.0
		amplitudes.append(a)
		somme_qka += vecteurs[i].length() * a
	# Raideur répartie sans boucle des crêtes : Σ Q_i·k_i·a_i ≤ q (Finch 2004, GPU Gems, chap. 1).
	for i in n:
		var qi := 0.0
		if somme_qka > 0.0:
			qi = q / somme_qka
		var kv := vecteurs[i]
		resultat.append(Vector4(kv.x, kv.y, amplitudes[i], qi))
	return resultat


## Cascades de l'océan FFT (`nombre` premières de CASCADES, la dernière prolongée jusqu'à la résolution de la carte
## `taille`) : dictionnaires de l'extension (wave_generator.gd) ; alpha du spectre tel que la variance de la mer
## (somme des cascades) vaille (Hs/4)². Facteur 8 de la variance des cartes de l'extension (h0 de variance 4·Ψ·Δk²,
## compté pour k et −k) : vérifié par relecture des cartes (docs/recherches/0151_eau_meteo.md).
const FACTEUR_VARIANCE_FFT := 8.0


func cascades_fft(nombre: int, taille: int) -> Array:
	var resultat := []
	var omega_p := TAU / periode()
	var m0 := 0.0
	var bandes := []
	nombre = clampi(nombre, 1, CASCADES.size())
	for i in nombre:
		var c: Dictionary = CASCADES[i]
		var tuile: float = c["tuile"]
		var k_min := TAU / float(c["lambda_max"])
		var k_max := TAU / float(c["lambda_min"])
		if i == nombre - 1:
			k_max = PI * taille / tuile        # Nyquist de la carte
		bandes.append([tuile, k_min, k_max])
		m0 += moment(omega_p, sqrt(G * k_min), sqrt(G * k_max))
	var variance := (hs / 4.0) * (hs / 4.0)
	var alpha := variance / (FACTEUR_VARIANCE_FFT * m0) if m0 > 0.0 else 0.0
	var f := force()
	for i in nombre:
		var b: Array = bandes[i]
		resultat.append({
			"tile_length": b[0], "k_min": b[1], "k_max": b[2], "alpha": alpha, "peak_frequency": omega_p,
			"wind_speed": maxf(vent, 0.5), "angle": angle_fft(), "swell": 0.0, "detail": 1.0,
			"spread": lerpf(0.5, 0.15, smoothstep(2.0, 7.0, f)),
			# Seuil du jacobien sous lequel l'écume naît (extension : jacobien − whitecap < 0) : jamais par calme,
			# de plus en plus tôt par vent fort (choix de rendu réglé sur les captures, ESTIME).
			"whitecap": lerpf(-1.0, 0.75, smoothstep(2.5, 9.0, f)),
			"seed": Vector2i(1234 + 7919 * i, -4321 + 104729 * i),
		})
	return resultat


## Angle de la direction du vent dans la convention de l'extension FFT : compté de +X (Est) vers +Z (Sud) dans le plan
## de la scène, les vagues allant à l'opposé (convention de Tessendorf : h0(k)·exp(iωt) va vers −k) ; les vagues vont
## donc vers direction + π (vent d'où il vient).
func angle_fft() -> float:
	return direction - PI * 0.5
