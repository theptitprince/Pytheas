# ETDEL © 2026 — modèle 3D d'un navire construit par Navire3D : feux de navigation, fenêtres de nuit, projecteurs
#
# Nœud racine d'un navire (origine O : milieu de Lpp, plan diamétral, flottaison ; avant vers −Z local, tribord vers +X,
# haut vers +Y), à poser par Repere.transform_godot comme les autres navires. Aucune physique : les feux allumés
# viennent de l'état publié (etat.navires[].feux, bit i = feu i de la description) ; l'éclat de chaque feu suit la
# loi d'Allard (socle/feux.gd), la visibilité et la hauteur du soleil publiées ; son secteur (relatif à l'avant, sens
# des aiguilles d'une montre) est lu depuis l'œil, dans le repère du navire.
# Feu de manœuvre (RIPAM, règle 34 b) : allumé seulement pendant les sons du sifflet quand son interrupteur (bit) est
# mis : `signal_sonore(true/false)` au début et à la fin de chaque son.
# Marques de jour (RIPAM, annexe I § 6 ; 0.15.1) : `regler_marques("BLB")`, lettres de haut en bas (B boule, L losange
# ou bicône, C cylindre, H cône pointe en haut, V cône pointe en bas ; autre lettre ignorée), formes noires hissées en
# ligne verticale sur la drisse du mât avant (navire_3d.gd, _drisse_marques) : boule et cônes de 0,6 m de diamètre,
# cônes aussi hauts que larges, cylindre deux fois plus haut que large, losange de deux cônes base contre base ; 1,5 m
# entre deux marques, sauf les deux cônes de la pêche (« VH ») réunis par la pointe (règle 26) ; minimums
# réglementaires pour un navire de 20 m et plus.
extends Node3D

const Feux := preload("res://socle/feux.gd")
const Protocole := preload("res://reseau/protocole.gd")
const Coque := preload("res://navires3d/coque.gd")
const Atelier := preload("res://navires3d/atelier.gd")

const TAILLE_FEU_PX := 9.0              # px, comme les feux du décor (passerelle_3d.gd)
## m : œil plus près d'un feu que cette distance (feu de côté vu de son aileron) : point lumineux masqué.
const DISTANCE_MASQUE := 3.0
## m : portée équivalente des projecteurs de pont, pour leur point lumineux vu de loin (ESTIME : un navire éclairé au
## mouillage se voit de quelques milles par nuit claire).
const PORTEE_PROJECTEUR := 3704.0
const COULEUR_PROJECTEUR := Color(1.0, 0.88, 0.66)
const LETTRES_MARQUES := "BLCHV"
const COULEUR_MARQUES := Color(0.03, 0.03, 0.03)    # noir (RIPAM, annexe I § 6 a)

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
## Drisse des marques de jour (repère navire) : {x, y, haut (haut de la première marque), z_vergue, diametre, ecart,
## x_mat, y_mat} ; {} : pas de mât, pas de marques.
var drisse_marques := {}
## Marques hissées (chaîne publiée, lettres retenues) et leur place : {lettre, centre (Vector3, repère navire), haut, bas,
## diametre}, de haut en bas.
var marques := ""
var marques_posees: Array[Dictionary] = []
## Registre des pièces de l'atelier (option « registre » de Navire3D.construire, essais de cohérence seulement ; vide en
## service) : {nom, primitive, min, max (repère navire), materiau, detail} (atelier.gd).
var pieces: Array[Dictionary] = []
## 0.18.0 : modèle tiers porté par ce navire (modele_tiers.gd) : {dossier, fichier, manifeste (Dictionary), lod
## (Array de {noeud, triangles, debut, fin}), echelle (Vector3 de correction)} ; {} : modèle généré par Navire3D.
var tiers := {}
var _noeud_marques: Node3D = null


## Feux allumés (entier de l'état : bit i = feu i de la description).
func regler_feux(masque: int) -> void:
	masque_feux = masque


## Sifflet en train de sonner (début ou fin d'un son) : commande le feu de manœuvre.
func signal_sonore(actif: bool) -> void:
	signal_actif = actif


## Vrai si le feu i est allumé (bit de l'état) ; feu de manœuvre : pendant chaque son du sifflet, sans mise en service
## préalable, même après ALL OFF (RIPAM, règle 34 b ; docs/50_postes.md § 11.9).
func feu_allume(i: int) -> bool:
	if i < 0 or i >= feux.size():
		return false
	var feu: Protocole.FeuNavire = feux[i]["feu"]
	if feu.nom == "manoeuvre":
		return signal_actif
	return (masque_feux >> i) & 1 == 1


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
		var secteur := dans_secteur(feu, atan2(dy, dx))
		if allume and distance > DISTANCE_MASQUE and secteur:
			eclat = Feux.eclat(Feux.eclairement(float(entree["intensite"]), distance, visibilite), seuil)
		sprite.visible = eclat > 0.0
		if sprite.visible:
			(entree["materiau"] as ShaderMaterial).set_shader_parameter("eclat", eclat)
		if lentille != null:
			lentille.visible = allume and secteur       # hors de son secteur, l'écran de la lanterne la cache (annexe I 10)
	var eclairer := ponts and nuit > 0.2
	for lumiere in projecteurs:
		lumiere.visible = eclairer


## Position (repère navire : x avant, y tribord, z au-dessus de la flottaison) où le feu i est dessiné.
func position_feu(i: int) -> Vector3:
	return feux[i]["position"]


## 0.18.0 : le feu i est dessiné au point q (repère navire) : point lumineux et lentille déplacés (modèle tiers :
## points repérés par la chaîne d'import, la position publiée par le serveur restant celle de la description).
func deplacer_feu(i: int, q: Vector3, releve := false) -> void:
	var entree := feux[i]
	entree["position"] = q
	entree["releve"] = releve
	var local := Vector3(q.y, q.z, -q.x)
	for cle: String in ["sprite", "lentille"]:
		var noeud := entree.get(cle) as Node3D
		if noeud != null:
			noeud.position = local


## Position locale Godot (repère du modèle) du feu i.
func position_locale_feu(i: int) -> Vector3:
	var q := position_feu(i)
	return Vector3(q.y, q.z, -q.x)


## m au-dessus de la flottaison : pont exposé à l'abscisse x (livet, gaillard et dunette compris).
func hauteur_pont(x: float) -> float:
	return coque.hauteur_pont(x) if coque != null else 0.0


## Marques de jour hissées (chaîne publiée ; "" : aucune). Reconstruit les formes seulement si la chaîne change.
func regler_marques(chaine: String) -> void:
	var retenues := ""
	for lettre in chaine.to_upper():
		if LETTRES_MARQUES.contains(lettre):
			retenues += lettre
	if retenues == marques and (_noeud_marques != null or retenues.is_empty()):
		return
	marques = retenues
	marques_posees.clear()
	if _noeud_marques != null:
		remove_child(_noeud_marques)
		_noeud_marques.free()
		_noeud_marques = null
	if marques.is_empty() or drisse_marques.is_empty():
		return
	var d := float(drisse_marques["diametre"])
	var r := 0.5 * d
	var x := float(drisse_marques["x"])
	var y := float(drisse_marques["y"])
	var z := float(drisse_marques["haut"])
	var a := Atelier.new()
	a.finesse = [0.5, 1.0, 1.5][clampi(niveau_rendu, 0, 2)]
	a.regler(COULEUR_MARQUES, "peinture", Atelier.DETAIL_MOYEN)
	var precedente := ""
	for lettre in marques:
		if not precedente.is_empty():
			# Deux cônes de la pêche réunis par la pointe (règle 26) ; sinon 1,5 m entre deux marques.
			z -= 0.0 if (precedente == "V" and lettre == "H") else float(drisse_marques["ecart"])
		var h := 2.0 * d if lettre in ["C", "L"] else d
		var haut := z
		var bas := z - h
		match lettre:
			"B":
				a.ellipsoide(Vector3(x, y, bas + r), Vector3(r, r, r), 16, 8)
			"C":
				a.cylindre(Vector3(x, y, bas), Vector3(x, y, haut), r, r, 16)
			"H":
				a.cylindre(Vector3(x, y, bas), Vector3(x, y, haut), r, 0.0, 16)
			"V":
				a.cylindre(Vector3(x, y, haut), Vector3(x, y, bas), r, 0.0, 16)
			"L":
				a.cylindre(Vector3(x, y, bas + d), Vector3(x, y, haut), r, 0.0, 16)
				a.cylindre(Vector3(x, y, bas + d), Vector3(x, y, bas), r, 0.0, 16)
		marques_posees.append({"lettre": lettre, "centre": Vector3(x, y, 0.5 * (haut + bas)), "haut": haut, "bas": bas,
				"diametre": d})
		z = bas
		precedente = lettre
	# Drisse : de la vergue à la dernière marque ; bras jusqu'au mât : sur un modèle reçu, la drisse ne pend pas dans le vide à côté de lui.
	a.regler(Color(0.2, 0.2, 0.2), "peinture", Atelier.DETAIL_MOYEN)
	var z_vergue := float(drisse_marques["z_vergue"])
	a.barre(Vector3(x, y, z_vergue), Vector3(x, y, z), 0.025 * d / 0.6)
	a.barre(Vector3(float(drisse_marques["x_mat"]), float(drisse_marques["y_mat"]), z_vergue), Vector3(x, y, z_vergue), 0.025 * d / 0.6)
	_noeud_marques = Node3D.new()
	_noeud_marques.name = "Marques"
	add_child(_noeud_marques)
	a.construire(_noeud_marques, {"peinture": materiaux.get("peinture")}, niveau_rendu != 0)
