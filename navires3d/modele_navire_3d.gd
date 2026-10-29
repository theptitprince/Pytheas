# ETDEL © 2026 — modèle 3D d'un navire construit par Navire3D : feux de navigation, fenêtres de nuit, projecteurs
#
# Nœud racine d'un navire (origine O : milieu de Lpp, plan diamétral, flottaison ; avant vers −Z local, tribord vers +X,
# haut vers +Y), à poser par Repere.transform_godot comme les autres navires. Aucune physique : les feux allumés
# viennent de l'état publié (etat.navires[].feux, bit i = feu i de la description) ; l'éclat de chaque feu suit la
# loi d'Allard (socle/feux.gd), la visibilité et la hauteur du soleil publiées ; son secteur (relatif à l'avant, sens
# des aiguilles d'une montre) est lu depuis l'œil, dans le repère du navire.
# Feu de manœuvre (RIPAM, règle 34 b) : allumé seulement pendant les sons du sifflet quand son interrupteur (bit) est
# mis : `signal_sonore(true/false)` au début et à la fin de chaque son.
extends Node3D

const Feux := preload("res://socle/feux.gd")
const Protocole := preload("res://reseau/protocole.gd")
const Coque := preload("res://navires3d/coque.gd")

const TAILLE_FEU_PX := 9.0              # px, comme les feux du décor (passerelle_3d.gd)
## m : œil plus près d'un feu que cette distance (feu de côté vu de son aileron) : point lumineux masqué.
const DISTANCE_MASQUE := 3.0
## m : portée équivalente des projecteurs de pont, pour leur point lumineux vu de loin (ESTIME : un navire éclairé au
## mouillage se voit de quelques milles par nuit claire).
const PORTEE_PROJECTEUR := 3704.0
const COULEUR_PROJECTEUR := Color(1.0, 0.88, 0.66)

var gabarit := ""
var description: Protocole.DescriptionNavire = null
var passerelle: Protocole.Passerelle = null
var coque: Coque = null
## Timonerie du modèle (repère navire, m) : {x_avant, x_arriere, plancher, plafond, toit, demi_largeur} ; mêmes
## dimensions que la timonerie intérieure de la passerelle 3D.
var timonerie := {}
var niveau_rendu := 1
var masque_feux := 0
var signal_actif := false
var nuit := 0.0
## Un feu par entrée de description.feux : {feu, sprite, materiau, lentille, intensite, position (repère navire, où le
## feu est dessiné), releve (vrai si le feu a été remonté au-dessus d'un pont qui le cachait)}.
var feux: Array[Dictionary] = []
var materiaux := {}
var projecteurs: Array[OmniLight3D] = []
var triangles := 0


## Feux allumés (entier de l'état : bit i = feu i de la description).
func regler_feux(masque: int) -> void:
	masque_feux = masque


## Sifflet en train de sonner (début ou fin d'un son) : commande le feu de manœuvre.
func signal_sonore(actif: bool) -> void:
	signal_actif = actif


## Vrai si le feu i est allumé (bit de l'état ; feu de manœuvre : seulement pendant un son).
func feu_allume(i: int) -> bool:
	if i < 0 or i >= feux.size() or (masque_feux >> i) & 1 == 0:
		return false
	var feu: Protocole.FeuNavire = feux[i]["feu"]
	if feu.nom == "manoeuvre":
		return signal_actif
	return true


## Vrai si un observateur au relèvement relatif `relevement` (rad, depuis l'avant, > 0 vers tribord) est dans le
## secteur du feu (debut = fin : tout l'horizon).
static func dans_secteur(feu: Protocole.FeuNavire, relevement: float) -> bool:
	var largeur := fposmod(feu.fin - feu.debut, TAU)
	if largeur < 1e-6:
		return true
	return fposmod(relevement - feu.debut, TAU) <= largeur


## Une image : feux vus depuis `oeil` (position globale de la caméra), fenêtres et projecteurs selon la nuit.
func animer(oeil: Vector3, soleil_hauteur: float, visibilite: float) -> void:
	var degres := rad_to_deg(soleil_hauteur) if not is_nan(soleil_hauteur) else 40.0
	var n := clampf((2.0 - degres) / 8.0, 0.0, 1.0)
	if absf(n - nuit) > 0.001:
		nuit = n
		var facade: ShaderMaterial = materiaux.get("facade")
		if facade != null:
			facade.set_shader_parameter("nuit", nuit)
	var seuil := Feux.seuil(soleil_hauteur if not is_nan(soleil_hauteur) else deg_to_rad(40.0))
	var local := global_transform.affine_inverse() * oeil
	var ox := -local.z
	var oy := local.x
	var oz := local.y
	var ponts := false
	for i in feux.size():
		var entree := feux[i]
		var feu: Protocole.FeuNavire = entree["feu"]
		var sprite: MeshInstance3D = entree["sprite"]
		var lentille: MeshInstance3D = entree["lentille"]
		var allume := feu_allume(i)
		if feu.couleur == "projecteur" and allume:
			ponts = true
		var q: Vector3 = entree["position"]
		var dx := ox - q.x
		var dy := oy - q.y
		var dz := oz - q.z
		var distance := sqrt(dx * dx + dy * dy + dz * dz)
		var eclat := 0.0
		if allume and distance > DISTANCE_MASQUE and dans_secteur(feu, atan2(dy, dx)):
			eclat = Feux.eclat(Feux.eclairement(float(entree["intensite"]), distance, visibilite), seuil)
		sprite.visible = eclat > 0.0
		if sprite.visible:
			(entree["materiau"] as ShaderMaterial).set_shader_parameter("eclat", eclat)
		if lentille != null:
			lentille.visible = allume
	var eclairer := ponts and nuit > 0.2
	for lumiere in projecteurs:
		lumiere.visible = eclairer


## Position (repère navire : x avant, y tribord, z au-dessus de la flottaison) où le feu i est dessiné.
func position_feu(i: int) -> Vector3:
	return feux[i]["position"]


## Position locale Godot (repère du modèle) du feu i.
func position_locale_feu(i: int) -> Vector3:
	var q := position_feu(i)
	return Vector3(q.y, q.z, -q.x)


## m au-dessus de la flottaison : pont exposé à l'abscisse x (livet, gaillard et dunette compris).
func hauteur_pont(x: float) -> float:
	return coque.hauteur_pont(x) if coque != null else 0.0
