# ETDEL © 2026 — océan FFT de la vue 3D (0.15.1) : pilote de l'extension libre godot_ocean_waves (niveaux standard, élevé)
#
# Extension phileas/addons/godot_ocean_waves (Ethan Truong, « GodotOceanWaves », licence MIT) : spectre JONSWAP
# directionnel (Hasselmann, Horvath 2015), propagé dans le temps et inversé par FFT sur la carte graphique (méthode de
# Tessendorf 2001) en cartes de déplacement, de pentes et d'écume par cascade. Le calcul sur la carte graphique demande
# le moteur Forward+ (RenderingDevice) : au niveau compatibilité, la mer prend les vagues de Gerstner du même spectre
# (vue3d/etat_mer.gd). Paramètres tirés de l'état de la mer (vent publié) ; le temps des vagues avance avec l'heure de
# simulation (la mer s'arrête quand l'exercice est en pause). Affichage seul.
extends RefCounted

const WaveGenerator := preload("res://addons/godot_ocean_waves/wave_generator.gd")
const EtatMer := preload("res://poste/vue3d/etat_mer.gd")

## Portée (m) des déplacements de chaque cascade (au-delà, les pentes seules : le maillage s'espace au loin).
const PORTEES: Array[float] = [7000.0, 450.0, 80.0]

var generateur: WaveGenerator
var deplacements := Texture2DArrayRD.new()
var pentes := Texture2DArrayRD.new()
var nombre := 2
var taille := 256
var actif := false
var _cascades: Array = []
var _signature := PackedFloat64Array()


## Démarre l'océan FFT (`nombre_cascades` cascades, cartes de `taille_carte` texels) ; faux si le moteur ne permet pas
## le calcul sur la carte graphique (Compatibility, sans affichage) : la mer reste aux vagues de Gerstner.
func demarrer(nombre_cascades: int, taille_carte: int) -> bool:
	arreter()
	if not WaveGenerator.available():
		return false
	nombre = clampi(nombre_cascades, 1, EtatMer.CASCADES.size())
	taille = taille_carte
	generateur = WaveGenerator.new()
	if not generateur.init_gpu(taille, nombre):
		generateur.release()
		generateur = null
		return false
	deplacements.texture_rd_rid = generateur.displacement_rid()
	pentes.texture_rd_rid = generateur.normal_rid()
	actif = true
	_cascades.clear()
	_signature = PackedFloat64Array()
	return true


func arreter() -> void:
	actif = false
	deplacements.texture_rd_rid = RID()
	pentes.texture_rd_rid = RID()
	if generateur != null:
		generateur.release()
		generateur = null


## Avance la mer de `dt` s de simulation avec l'état de mer `mer` (spectre recalculé quand l'état a changé).
func mettre_a_jour(mer: EtatMer, dt: float) -> void:
	if not actif:
		return
	var signature := PackedFloat64Array([snappedf(mer.hs, 0.005), snappedf(mer.direction, 0.005),
			snappedf(mer.vent, 0.05), snappedf(mer.facteur_longueur, 0.005)])
	var regenerer := signature != _signature
	if regenerer:
		_signature = signature
		var nouvelles := mer.cascades_fft(nombre, taille)
		for i in nouvelles.size():
			var c: Dictionary = nouvelles[i]
			# Temps propre à chaque cascade (décalé : pas d'interférence entre cascades, comme l'original).
			c["time"] = float(_cascades[i]["time"]) if i < _cascades.size() else 120.0 + PI * i
			c["regenerate"] = true
		_cascades = nouvelles
	if dt <= 0.0 and not regenerer:
		return
	# Écume accumulée (extension : croissance linéaire, décroissance exponentielle), d'autant plus que le vent est fort.
	var quantite := lerpf(0.0, 8.0, smoothstep(2.5, 9.0, mer.force()))
	var pas_temps := maxf(dt, 1.0 / 60.0) if dt > 0.0 else 0.0
	for c: Dictionary in _cascades:
		c["foam_grow_rate"] = pas_temps * quantite * 7.5
		c["foam_decay_rate"] = pas_temps * maxf(0.5, 10.0 - quantite) * 1.15
	generateur.update(dt, _cascades)


## Échelles des cascades pour les shaders (vagues.gdshaderinc) : (1/tuile, déplacement, pentes, portée).
func echelles() -> PackedVector4Array:
	var resultat := PackedVector4Array()
	for i in 3:
		if i < nombre:
			resultat.append(Vector4(1.0 / float(EtatMer.CASCADES[i]["tuile"]), 1.0, 1.0, PORTEES[i]))
		else:
			resultat.append(Vector4.ZERO)
	return resultat
