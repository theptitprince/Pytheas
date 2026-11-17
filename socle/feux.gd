# ETDEL © 2026 — feux de navigation de la vue 3D : rythme, secteurs, portée et visibilité (logique d'affichage pure)
#
# Rien n'est calculé ici sur le monde : le caractère de chaque feu (phases, couleur, secteurs, portée nominale) vient
# du message « zone » (decor.feux), l'heure de simulation, la visibilité et la hauteur du soleil de l'état publié par
# le serveur. Ces fonctions disent seulement, pour l'affichage, si un feu est allumé à l'instant t, de quelle couleur
# il est vu depuis un relèvement donné et avec quel éclat il parvient à l'observateur.
#
# Rythme : phases = durées alternées lumière, obscurité, … (s), nombre pair ; le cycle commence par la lumière à
# l'heure 0 de la simulation (tous les feux d'un même caractère sont donc en phase : choix d'affichage). Aucune phase :
# feu fixe.
# Secteurs : relèvements vrais du feu depuis le large (ceux du Livre des feux), [debut, fin] dans le sens des aiguilles
# d'une montre ; hors de tout secteur, le feu n'est pas vu ; sans secteur, il est vu sur tout l'horizon.
# Portée (AISM, recommandation E-200-2 et loi d'Allard) : éclairement de l'observateur E = I·T^D / D², D distance en
# milles, T transmissivité de l'atmosphère par mille ; la portée nominale est la distance où E vaut le seuil de nuit
# E_NUIT par visibilité météorologique de 10 milles (T = 0,05^(1/10) ≈ 0,74, seuil de contraste de 5 % de l'OMM) :
# I = E_NUIT·D_n²·T^(−D_n) (en mètres : I = E_NUIT·d_n²·exp(σ₁₀·d_n), σ₁₀ = −ln 0,05 / 18 520 m). Par visibilité V :
# E(d) = I·exp(−σ·d)/d², σ = −ln 0,05 / V (Koschmieder). Le feu est vu si E dépasse le seuil de l'éclairage ambiant.
class_name Feux
extends RefCounted

## lux : seuil d'éclairement de nuit retenu par l'AISM pour la portée nominale (0,2 µlx, E-200-2).
const E_NUIT := 2.0e-7
## lux : seuil de jour. ESTIME (ordre de grandeur des seuils de jour cités par l'AISM pour les feux de jour, 1e-3 lx ;
## à vérifier) : un feu de bouée n'est pas vu de jour au-delà de quelques centaines de mètres.
const E_JOUR := 1.0e-3
## Coefficient de Koschmieder pour un seuil de contraste de 5 % (OMM) : σ·V = −ln 0,05.
const KOSCHMIEDER := 2.995732273553991
const METRES_PAR_MILLE := 1852.0
## s : pas de la séquence d'un feu de balisage.json (docs/30_monde.md § 7.8.5).
const PAS_SEQUENCE := 0.1
const VISIBILITE_NOMINALE := 18520.0     # m : 10 milles
## Hauteurs du soleil (rad) entre lesquelles le seuil passe de celui de jour à celui de nuit (−6° : fin du
## crépuscule civil ; +2° : soleil levé). Seuil interpolé en logarithme entre les deux.
const SOLEIL_NUIT := -0.10471975511965977
## rad : hauteur du soleil sous laquelle les feux de balisage s'allument (−6°) ; décision ETDEL du 17/11/2026, même valeur que
## `feux_navire.HAUTEUR_COUCHER` du serveur ; écart voulu à l'usage de l'AISM (allumage vers le coucher).
const SOLEIL_ALLUMAGE := -0.10471975511965977
const SOLEIL_JOUR := 0.03490658503988659

## Couleurs d'affichage des feux, par nom de COULEURS_FEUX du protocole (un nom inconnu : blanc).
const COULEURS := {
	"blanc": Color(1.0, 0.96, 0.88),
	"rouge": Color(1.0, 0.12, 0.08),
	"vert": Color(0.15, 1.0, 0.45),
	"jaune": Color(1.0, 0.8, 0.15),
	"violet": Color(0.62, 0.32, 0.95),
}


## Durée du cycle (s) ; 0 pour un feu fixe.
static func periode(phases: PackedFloat64Array) -> float:
	var total := 0.0
	for duree in phases:
		total += duree
	return total


## Vrai si le feu est allumé à l'heure de simulation t (s).
static func allume(phases: PackedFloat64Array, t: float) -> bool:
	var total := periode(phases)
	if total <= 0.0:
		return true
	var instant := fposmod(t, total)
	var cumul := 0.0
	for i in phases.size():
		cumul += phases[i]
		if instant < cumul:
			return i % 2 == 0
	return false


## Vrai si un feu de balisage.json est allumé à l'heure de simulation t (s) : sa séquence précalculée (« 1 » allumé,
## « 0 » éteint, un caractère par PAS_SEQUENCE) jouée telle quelle, en boucle depuis l'heure 0.
static func allume_sequence(sequence: String, t: float) -> bool:
	var pas := sequence.length()
	return pas == 0 or sequence[int(fposmod(t, pas * PAS_SEQUENCE) / PAS_SEQUENCE) % pas] == "1"


## Couleur (nom) du feu vu depuis un observateur qui le relève au relèvement vrai `relevement` (rad) ; "" : pas vu
## (hors de ses secteurs). `secteurs` : tableaux [debut, fin, couleur] (rad, rad, nom).
static func couleur_vue(couleur: String, secteurs: Array, relevement: float) -> String:
	if secteurs.is_empty():
		return couleur
	var r := fposmod(relevement, TAU)
	for secteur: Array in secteurs:
		var debut := fposmod(float(secteur[0]), TAU)
		var largeur := fposmod(float(secteur[1]) - debut, TAU)
		if fposmod(r - debut, TAU) <= largeur:
			return str(secteur[2])
	return ""


## Couleur d'affichage d'un nom de couleur de feu.
static func couleur_affichage(nom: String) -> Color:
	return COULEURS.get(nom, COULEURS["blanc"])


## cd : intensité lumineuse d'un feu de portée nominale `portee` (m).
static func intensite(portee: float) -> float:
	var sigma := KOSCHMIEDER / VISIBILITE_NOMINALE
	return E_NUIT * portee * portee * exp(sigma * portee)


## lux : éclairement de l'observateur à `distance` m d'un feu d'intensité `i` cd, par visibilité `visibilite` m.
static func eclairement(i: float, distance: float, visibilite: float) -> float:
	var d := maxf(distance, 1.0)
	return i * exp(-KOSCHMIEDER / maxf(visibilite, 1.0) * d) / (d * d)


## Vrai si un feu de balisage est allumé à cette hauteur du soleil (rad) : sous le seuil, ou feu de jour / sans changement
## de caractère (EXCLIT S-57 1 ou 2, allumé jour et nuit) ; autre valeur ou absente : feu de nuit.
static func balisage_allume(exhibition: Variant, hauteur_soleil: float) -> bool:
	return hauteur_soleil < SOLEIL_ALLUMAGE or int(exhibition if exhibition != null else 0) in [1, 2]


## lux : seuil de perception selon la hauteur du soleil (rad) : E_NUIT la nuit, E_JOUR le jour, interpolé en
## logarithme pendant le crépuscule.
static func seuil(hauteur_soleil: float) -> float:
	var f := clampf((hauteur_soleil - SOLEIL_NUIT) / (SOLEIL_JOUR - SOLEIL_NUIT), 0.0, 1.0)
	return exp(lerpf(log(E_NUIT), log(E_JOUR), f))


## m : portée lumineuse (distance où l'éclairement tombe au seuil) d'un feu de portée nominale `portee`, par
## visibilité `visibilite` et sous le seuil `seuil_lux` ; par dichotomie (l'éclairement décroît avec la distance).
static func portee_lumineuse(portee: float, visibilite: float, seuil_lux: float) -> float:
	var i := intensite(portee)
	var bas := 1.0
	var haut := 200000.0
	if eclairement(i, bas, visibilite) < seuil_lux:
		return 0.0
	for _k in 60:
		var milieu := 0.5 * (bas + haut)
		if eclairement(i, milieu, visibilite) >= seuil_lux:
			bas = milieu
		else:
			haut = milieu
	return bas


## Éclat d'affichage de 0 à 1 d'un feu vu sous l'éclairement `e` avec le seuil `seuil_lux` : 0 sous le seuil, puis
## croissant avec le logarithme du rapport (3 décades jusqu'au plein éclat).
static func eclat(e: float, seuil_lux: float) -> float:
	if e < seuil_lux or seuil_lux <= 0.0:
		return 0.0
	return clampf(0.25 + log(e / seuil_lux) / log(10.0) / 3.0 * 0.75, 0.0, 1.0)
