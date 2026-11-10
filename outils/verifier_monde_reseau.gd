# ETDEL © 2026 — outil hors jeu : essai de bout en bout sans affichage d'un poste connecté à un serveur qui sert une zone du monde
#
#   godot --headless --path phileas --script res://outils/verifier_monde_reseau.gd -- --serveur 127.0.0.1 --port-tcp N
#       --port-udp M --role tout_en_un --navire propre --passerelle --sans-reglages
#
# Ouvre le poste réel (poste/poste.tscn, options ci-dessus) et contrôle : zone reçue avec son plan ; navire joué dans
# l'emprise de la zone et sur un fond de la grille d'au moins FOND_MIN ; position WGS84 rendue par le poste depuis (n, e)
# égale à celle du serveur, et l'inverse ; convergence du poste égale à cap vrai − cap grille ; fenêtre à vue 3D : toutes
# les tuiles de l'index affichées. Rôle tout_en_un : (n, e) et WGS84 sont ceux du serveur ; rôle conning : (n, e) vient
# du GPS par le plan de la zone (chemin de la cabine), le contrôle WGS84 se réduit alors à un aller et retour.
# Code de sortie : 0 si tout passe, 1 sinon.
extends SceneTree

## s : délai au plus (connexion, premier état, tuiles).
const DELAI := 90.0
## m : cote minimale du fond sous le navire (bassin dragué à 10 m de la zone d'essai, scénario essai_eflexer_monde).
const FOND_MIN := 9.0
## m : écart admis entre la position du poste et celle du serveur (n, e publiés au centimètre, lat et lon à 1e-8°).
const ECART_POSITION := 0.02
## rad : écart admis sur la convergence (caps publiés à 1e-9 rad près).
const ECART_CONVERGENCE := 1.0e-6

var _poste: Node
var _debut := 0


func _initialize() -> void:
	_debut = Time.get_ticks_msec()
	_poste = (load("res://poste/poste.tscn") as PackedScene).instantiate()
	root.add_child(_poste)


func _process(_delta: float) -> bool:
	var ecoule := (Time.get_ticks_msec() - _debut) / 1000.0
	var client: Node = _poste.get("_client")
	var passerelle: Variant = _poste.get("_passerelle")
	var decor: Variant = passerelle.decor_tuiles() if passerelle != null else null
	if decor != null:
		decor.simultanes = 1                     # rendu factice de --headless : un seul fil de chargement
	var navire: Variant = null
	if client.zone != null and client.dernier_etat != null:
		navire = client.dernier_etat.navire(client.navire_conduit)
	var pret: bool = navire != null and is_finite(navire.n) and is_finite(navire.cap_grille) \
			and (passerelle == null or decor != null)
	# Fenêtre à vue 3D : attend toutes les tuiles, jusqu'au délai (le contrôle dit alors combien manquent).
	if ecoule < DELAI and (not pret or (decor != null and _affichees(decor) < maxi(decor.tuiles.size(), 1))):
		return false
	var juste := pret and _verifier(client.zone, navire, decor)
	if not pret:
		print("verifier_monde_reseau : rien après %d s (zone %s, état %s, tuiles %s) ; ECHEC" % [DELAI,
				client.zone != null, client.dernier_etat != null, decor != null])
	client.deconnecter()
	quit(0 if juste else 1)
	return true


static func _affichees(decor: Variant) -> int:
	var total := 0
	for nombre: int in decor.bilan().values():
		total += nombre
	return total


func _verifier(zone: Variant, navire: Variant, decor: Variant) -> bool:
	var juste: bool = not zone.plan_proj.is_empty()
	print("verifier_monde_reseau : zone %s, plan « %s » ; emprise n %d à %d, e %d à %d" % [zone.nom, zone.plan_nom,
			zone.n_min, zone.n_max, zone.e_min, zone.e_max])
	var b: Variant = zone.bathymetrie
	var fond := NAN
	if b != null:
		var i := clampi(roundi((navire.n - b.n_min) / b.pas), 0, b.lignes - 1)
		var j := clampi(roundi((navire.e - b.e_min) / b.pas), 0, b.colonnes - 1)
		fond = b.cote(i, j)
	var dans: bool = navire.n > zone.n_min and navire.n < zone.n_max and navire.e > zone.e_min and navire.e < zone.e_max
	juste = juste and dans and fond >= FOND_MIN
	print("verifier_monde_reseau : navire %s n = %.2f, e = %.2f ; dans l'emprise : %s ; fond de la grille %.1f m" % [
			navire.nom, navire.n, navire.e, dans, fond])
	# Position : (n, e) → WGS84 par le poste contre le WGS84 reçu, et retour ; écarts en mètres dans le plan.
	var geo: PackedFloat64Array = zone.wgs84_depuis_plan(navire.n, navire.e)
	var plan: PackedFloat64Array = zone.plan_depuis_wgs84(navire.lat, navire.lon)
	var ecart := maxf(absf(plan[0] - navire.n), absf(plan[1] - navire.e))
	var gamma: float = zone.convergence(navire.lat, navire.lon)
	var ecart_gamma := absf(wrapf(navire.cap_vrai - navire.cap_grille - gamma, -PI, PI))
	juste = juste and ecart < ECART_POSITION and ecart_gamma < ECART_CONVERGENCE
	print("verifier_monde_reseau : reçu %.8f, %.8f ; rendu par le poste %.8f, %.8f ; écart %.4f m" % [navire.lat,
			navire.lon, geo[0], geo[1], ecart])
	print("verifier_monde_reseau : cap vrai %.3f°, cap grille %.3f°, convergence du poste %+.4f° (écart %s rad)" % [
			rad_to_deg(navire.cap_vrai), rad_to_deg(navire.cap_grille), rad_to_deg(gamma), String.num_scientific(ecart_gamma)])
	if decor != null:
		var affichees := _affichees(decor)
		juste = juste and affichees == decor.tuiles.size() and affichees > 0
		print("verifier_monde_reseau : %d tuiles affichées sur %d" % [affichees, decor.tuiles.size()])
	print("verifier_monde_reseau : %s" % ("conforme" if juste else "ECHEC"))
	return juste
