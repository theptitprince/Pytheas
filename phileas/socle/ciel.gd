# ETDEL © 2026 — éclairage de la vue 3D selon la hauteur du soleil : jour, crépuscule, nuit ; brume ; horizon
#
# Logique d'affichage pure (aucun calcul du monde) : la hauteur et l'azimut vrais du soleil et la visibilité
# météorologique sont publiés par le serveur (état). Seuils des périodes : crépuscule civil jusqu'à −6°, nautique
# jusqu'à −12° (définitions astronomiques usuelles, Bureau des longitudes) ; « jour » à partir de 0°.
# Couleurs et énergies : ESTIME, choix de rendu (réglés à l'œil sur les captures, docs/recherches/j12a_passerelle_3d.md),
# sans prétention photométrique : seule la visibilité des feux (socle/feux.gd) suit une loi physique.
# Brume : densité de brouillard exponentiel de Godot (quantité 1 − exp(−densité·distance)) prise égale au coefficient
# d'extinction de Koschmieder σ = −ln 0,05 / V : à la distance V, le contraste d'un objet tombe à 5 % (OMM).
# Courbure de la Terre : un point à la distance horizontale d est abaissé de d²/(2·R_e), R_e = R/(1 − k) le rayon
# apparent de la Terre avec la réfraction terrestre (k = 0,13 : coefficient de réfraction usuel du rayon lumineux
# en atmosphère standard) ; l'horizon d'une passerelle de hauteur h est alors à √(2·R_e·h) (≈ 2,07·√h milles, proche
# de la formule usuelle 2,08·√h des tables). Même formule dans les shaders (poste/vue3d/courbure.gdshaderinc).
class_name Ciel
extends RefCounted

const RAYON_TERRE := 6371000.0         # m, rayon moyen (UGGI)
const REFRACTION := 0.13               # coefficient de réfraction terrestre (atmosphère standard)
const KOSCHMIEDER := 2.995732273553991 # −ln 0,05

## Périodes de la journée.
const JOUR := "jour"
const CREPUSCULE := "crepuscule"
const NUIT := "nuit"


## m : rayon apparent de la Terre (réfraction comprise).
static func rayon_apparent() -> float:
	return RAYON_TERRE / (1.0 - REFRACTION)


## m : abaissement apparent d'un point à `distance` m (horizontale) de l'observateur.
static func abaissement(distance: float) -> float:
	return distance * distance / (2.0 * rayon_apparent())


## m : distance de l'horizon de la mer pour un œil à `hauteur` m.
static func horizon(hauteur: float) -> float:
	return sqrt(2.0 * rayon_apparent() * maxf(hauteur, 0.0))


## Période de la journée pour une hauteur du soleil (rad).
static func periode(hauteur_soleil: float) -> String:
	var degres := rad_to_deg(hauteur_soleil)
	if degres >= 0.0:
		return JOUR
	if degres >= -12.0:
		return CREPUSCULE
	return NUIT


## Densité du brouillard exponentiel (1/m) pour une visibilité `visibilite` m.
static func densite_brume(visibilite: float) -> float:
	return KOSCHMIEDER / maxf(visibilite, 1.0)


## Direction du soleil (vecteur unitaire vers le soleil) dans le repère d'affichage Godot (X Est, Y haut, Z Sud),
## pour une hauteur et un azimut grille (rad).
static func direction_soleil(hauteur: float, azimut_grille: float) -> Vector3:
	var horizontal := cos(hauteur)
	return Vector3(horizontal * sin(azimut_grille), sin(hauteur), -horizontal * cos(azimut_grille))


## Paramètres d'éclairage pour une hauteur du soleil (rad) : énergie du soleil et du ciel, couleurs du zénith, de
## l'horizon, de l'horizon côté soleil, du soleil et de la mer profonde. Interpolés entre des états repères.
static func eclairage(hauteur_soleil: float) -> Dictionary:
	var h := rad_to_deg(hauteur_soleil)
	# États repères (degrés de hauteur du soleil) ; ESTIME, choix de rendu.
	var reperes := [
		{"h": -18.0, "soleil": 0.0, "ciel": 0.035, "zenith": Color(0.004, 0.006, 0.016), "horizon": Color(0.012, 0.016, 0.03),
			"lueur": Color(0.012, 0.016, 0.03), "couleur_soleil": Color(1.0, 0.5, 0.3), "mer": Color(0.003, 0.006, 0.01)},
		{"h": -9.0, "soleil": 0.0, "ciel": 0.08, "zenith": Color(0.02, 0.035, 0.09), "horizon": Color(0.06, 0.07, 0.12),
			"lueur": Color(0.25, 0.14, 0.12), "couleur_soleil": Color(1.0, 0.45, 0.25), "mer": Color(0.01, 0.02, 0.035)},
		{"h": -3.0, "soleil": 0.0, "ciel": 0.25, "zenith": Color(0.08, 0.14, 0.3), "horizon": Color(0.42, 0.33, 0.35),
			"lueur": Color(0.95, 0.5, 0.25), "couleur_soleil": Color(1.0, 0.5, 0.25), "mer": Color(0.02, 0.05, 0.08)},
		{"h": 3.0, "soleil": 0.6, "ciel": 0.55, "zenith": Color(0.2, 0.36, 0.62), "horizon": Color(0.75, 0.65, 0.6),
			"lueur": Color(1.0, 0.68, 0.4), "couleur_soleil": Color(1.0, 0.7, 0.45), "mer": Color(0.03, 0.09, 0.13)},
		{"h": 15.0, "soleil": 1.0, "ciel": 0.9, "zenith": Color(0.2, 0.42, 0.78), "horizon": Color(0.7, 0.8, 0.9),
			"lueur": Color(0.95, 0.92, 0.85), "couleur_soleil": Color(1.0, 0.94, 0.85), "mer": Color(0.03, 0.12, 0.17)},
		{"h": 60.0, "soleil": 1.0, "ciel": 1.0, "zenith": Color(0.16, 0.38, 0.76), "horizon": Color(0.68, 0.79, 0.9),
			"lueur": Color(0.9, 0.92, 0.95), "couleur_soleil": Color(1.0, 0.98, 0.94), "mer": Color(0.03, 0.13, 0.18)},
	]
	if h <= float(reperes[0]["h"]):
		return (reperes[0] as Dictionary).duplicate()
	for k in range(1, reperes.size()):
		var b: Dictionary = reperes[k]
		if h <= float(b["h"]):
			var a: Dictionary = reperes[k - 1]
			var f := (h - float(a["h"])) / (float(b["h"]) - float(a["h"]))
			var resultat := {}
			for cle: String in a:
				if cle == "h":
					continue
				if a[cle] is Color:
					resultat[cle] = (a[cle] as Color).lerp(b[cle], f)
				else:
					resultat[cle] = lerpf(float(a[cle]), float(b[cle]), f)
			return resultat
	return (reperes[-1] as Dictionary).duplicate()
