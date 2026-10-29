# ETDEL © 2026 — onglet Feux du conning : tableau des feux de navigation du navire propre
#
# J7 (0.14.0) : à la manière d'un tableau de feux de navigation de passerelle (inspiration seulement) : un
# interrupteur par feu (navires[].feux, décrits par le serveur d'après l'annexe I du RIPAM), groupés : feux de route,
# mouillage (avec l'éclairage des ponts), colonne de signalisation (rouge, blanc, rouge, rouge, de haut en bas), feu
# de manœuvre couplé au sifflet. La lampe de chaque interrupteur s'allume quand le SERVEUR publie le feu allumé
# (etat.navires[].feux, bit i) : l'état fait foi, pas l'appui ; un ordre envoyé et pas encore publié est marqué
# « … ». Combinaisons du RIPAM en un appui (elles fixent tous les feux sauf celui de manœuvre) : route (règle 23),
# mouillage (30 a, c), non maître de sa manœuvre stoppé et faisant route (27 a), capacité de manœuvre restreinte
# faisant route (27 b), handicapé par son tirant d'eau (28), échoué (30 d), tout éteint. Profil du navire, de côté,
# avec les feux à leur place (allumés en couleur). Aucun calcul : le serveur journalise et publie (message feux).
extends "res://poste/conning/panneau_dessine.gd"

const Protocole := preload("res://reseau/protocole.gd")

## Groupes d'interrupteurs : [titre, noms des feux].
const GROUPES := [
	["FEUX DE ROUTE", ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe"]],
	["MOUILLAGE", ["mouillage_avant", "mouillage_arriere", "ponts"]],
	["SIGNALISATION (MÂT)", ["rouge_1", "blanc_2", "rouge_3", "rouge_4"]],
	["MANŒUVRE", ["manoeuvre"]],
]
## Combinaisons du RIPAM : [libellé, règle, feux allumés] ; les autres (sauf « manoeuvre ») sont éteints.
const COMBINAISONS := [
	["Route", "règle 23", ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe"]],
	["Mouillage", "règle 30", ["mouillage_avant", "mouillage_arriere", "ponts"]],
	["NUC stoppé", "règle 27 a", ["rouge_1", "rouge_3"]],
	["NUC faisant route", "règle 27 a", ["rouge_1", "rouge_3", "cote_babord", "cote_tribord", "poupe"]],
	["Manœuvre restreinte\nfaisant route", "règle 27 b", ["rouge_1", "blanc_2", "rouge_3", "mat_avant", "mat_arriere",
			"cote_babord", "cote_tribord", "poupe"]],
	["Tirant d'eau", "règle 28", ["mat_avant", "mat_arriere", "cote_babord", "cote_tribord", "poupe", "rouge_1",
			"rouge_3", "rouge_4"]],
	["Échoué", "règle 30 d", ["mouillage_avant", "mouillage_arriere", "rouge_1", "rouge_3"]],
	["Tout éteint", "", []],
]
const FEU_MANOEUVRE := "manoeuvre"
const EXAGERATION := 3.0               # exagération maximale des hauteurs du profil

var description: Protocole.DescriptionNavire = null
var etat: Protocole.EtatNavire = null
## Envoi des ordres de feux (Callable(feux: Dictionary) -> int, posé par le conning) ; actif : session et exercice.
var envoyer := Callable()
var actif := false
var _voulus := {}                       # nom → vrai ou faux, ordres envoyés pas encore publiés


func calculer_reference() -> void:
	reference = Vector2(1180.0, 640.0)


func afficher_navire(nouvelle: Protocole.DescriptionNavire) -> void:
	description = nouvelle
	_voulus.clear()


func afficher_etat(etat_navire: Protocole.EtatNavire) -> void:
	etat = etat_navire
	if etat_navire == null or description == null:
		return
	for nom: String in _voulus.keys():
		if allume(nom) == bool(_voulus[nom]):
			_voulus.erase(nom)


## Vrai si le serveur publie le feu `nom` allumé.
func allume(nom: String) -> bool:
	if etat == null or description == null:
		return false
	var indice := description.indice_feu(nom)
	return indice >= 0 and (etat.feux & (1 << indice)) != 0


## Ordre en attente de publication pour ce feu.
func en_attente(nom: String) -> bool:
	return _voulus.has(nom)


## Bascule un feu (ordre au serveur).
func basculer(nom: String) -> void:
	var voulu := not (bool(_voulus[nom]) if _voulus.has(nom) else allume(nom))
	_ordonner({nom: 1 if voulu else 0})


## Combinaison du RIPAM : les feux nommés allumés, tous les autres éteints, sauf le feu de manœuvre.
func combiner(noms: Array) -> void:
	if description == null:
		return
	var ordre := {}
	for feu in description.feux:
		if feu.nom != FEU_MANOEUVRE:
			ordre[feu.nom] = 1 if noms.has(feu.nom) else 0
	_ordonner(ordre)


func _ordonner(ordre: Dictionary) -> void:
	if not actif or not envoyer.is_valid() or ordre.is_empty():
		return
	if int(envoyer.call(ordre)) < 0:
		return
	for nom: String in ordre:
		_voulus[nom] = int(ordre[nom]) == 1


## Combinaison publiée en ce moment (libellé), "" si aucune ne correspond.
func combinaison_publiee() -> String:
	if description == null or etat == null:
		return ""
	for combinaison: Array in COMBINAISONS:
		var noms: Array = combinaison[2]
		var egale := true
		for feu in description.feux:
			if feu.nom != FEU_MANOEUVRE and allume(feu.nom) != noms.has(feu.nom):
				egale = false
				break
		if egale:
			return str(combinaison[0]).replace("\n", " ")
	return ""


func dessiner() -> void:
	if description == null or description.feux.is_empty():
		groupe(Rect2(0.0, 0.0, reference.x, reference.y), "FEUX DE NAVIGATION")
		texte_centre(reference.x * 0.5, reference.y * 0.5, "Navire sans feux décrits par le serveur" if description != null
				else "Hors session", 18, palette.texte_attenue)
		return
	# Interrupteurs, par groupe.
	var y := 0.0
	for groupe_feux: Array in GROUPES:
		var noms: Array = groupe_feux[1]
		var presents := []
		for nom: String in noms:
			if description.indice_feu(nom) >= 0:
				presents.append(nom)
		if presents.is_empty():
			continue
		var hauteur := 44.0 + 64.0
		groupe(Rect2(0.0, y, 700.0, hauteur), str(groupe_feux[0]))
		for i in presents.size():
			_interrupteur(Rect2(12.0 + i * 136.0, y + 32.0, 128.0, 64.0), presents[i])
		y += hauteur + 8.0
	# Combinaisons.
	groupe(Rect2(712.0, 0.0, 468.0, 360.0), "COMBINAISONS DU RIPAM")
	var publiee := combinaison_publiee()
	for i in COMBINAISONS.size():
		var combinaison: Array = COMBINAISONS[i]
		var rect := Rect2(724.0 + (i % 2) * 226.0, 32.0 + floori(i / 2.0) * 80.0, 218.0, 72.0)
		var libelle := str(combinaison[0])
		var choisi := publiee == libelle.replace("\n", " ")
		bouton(rect, libelle + ("\n" + str(combinaison[1]) if not str(combinaison[1]).is_empty() else ""),
				combiner.bind(combinaison[2]), "choisi" if choisi else ("" if actif else "inactif"), 13)
	# Profil.
	_profil(Rect2(712.0, 372.0, 468.0, 268.0))
	if not actif:
		texte(Vector2(12.0, reference.y - 12.0), "Feux commandés exercice en cours seulement", 13,
				palette.texte_attenue)


## Interrupteur d'un feu : lampe (couleur du feu, allumée selon l'état publié), libellé, état.
func _interrupteur(rect: Rect2, nom: String) -> void:
	var feu := description.feux[description.indice_feu(nom)]
	var lumiere := allume(nom)
	var attente := en_attente(nom)
	boite(rect, palette.case, palette.accent if attente else (palette.texte_attenue if lumiere else palette.bordure),
			2.0 if attente else 1.0, 6.0)
	var centre := rect.position + Vector2(24.0, rect.size.y * 0.5)
	var couleur := _couleur_feu(feu.couleur)
	if lumiere:
		draw_circle(centre, 16.0, Color(couleur, 0.35))
		draw_circle(centre, 11.0, couleur)
	else:
		draw_circle(centre, 11.0, palette.lampe_eteinte)
		draw_arc(centre, 11.0, 0.0, TAU, 24, Color(couleur, 0.7), 2.0, true)
	var lignes := _libelle_court(nom).split("\n")
	for i in lignes.size():
		texte(rect.position + Vector2(44.0, 24.0 + i * 15.0), lignes[i], 12, palette.texte_fort)
	texte(rect.position + Vector2(44.0, rect.size.y - 8.0), ("ALLUMÉ" if lumiere else "ÉTEINT") + ("  …" if attente else ""),
			11, couleur if lumiere and feu.couleur != "blanc" else (palette.texte if lumiere else palette.texte_attenue))
	if actif:
		cible(rect, basculer.bind(nom))


## Profil du navire, de côté (avant à droite) : coque, château, feux à leur hauteur.
func _profil(cadre: Rect2) -> void:
	var p := description.passerelle
	if p == null:
		groupe(cadre, "PROFIL")
		return
	var hauteur_max := 0.0
	for feu in description.feux:
		hauteur_max = maxf(hauteur_max, feu.z)
	# Hauteurs exagérées (au plus EXAGERATION fois) pour que les feux de la colonne se distinguent.
	var echelle := (cadre.size.x - 40.0) / p.L_OA
	var echelle_z := minf((cadre.size.y - 70.0) / maxf(hauteur_max + description.d + 4.0, 1.0), EXAGERATION * echelle)
	echelle_z = maxf(echelle_z, echelle)
	var exageration := echelle_z / echelle
	groupe(cadre, "PROFIL (AVANT À DROITE%s)" % (", HAUTEURS × %s" % String.num(exageration, 1).replace(".", ",")
			if exageration > 1.05 else ""))
	var flottaison := cadre.end.y - 16.0 - description.d * echelle_z
	var milieu := cadre.position.x + cadre.size.x * 0.5
	var point := func(x: float, z: float) -> Vector2: return Vector2(milieu + x * echelle, flottaison - z * echelle_z)
	draw_line(Vector2(cadre.position.x + 8.0, flottaison), Vector2(cadre.end.x - 8.0, flottaison),
			Color(palette.accent, 0.6), 1.0)
	var demi := p.L_OA * 0.5
	var coque := PackedVector2Array([point.call(-demi, -description.d), point.call(demi - 0.06 * p.L_OA, -description.d),
			point.call(demi, p.franc_bord), point.call(-demi, p.franc_bord)])
	draw_colored_polygon(coque, Color(palette.texte_attenue, 0.35))
	var chateau := PackedVector2Array([point.call(p.chateau_arriere, p.franc_bord),
			point.call(p.chateau_avant, p.franc_bord), point.call(p.chateau_avant, p.franc_bord + p.chateau_hauteur),
			point.call(p.chateau_arriere, p.franc_bord + p.chateau_hauteur)])
	draw_colored_polygon(chateau, Color(palette.texte_attenue, 0.55))
	for feu in description.feux:
		var ou: Vector2 = point.call(feu.x, feu.z)
		if feu.couleur != "projecteur":
			draw_line(ou, Vector2(ou.x, maxf(ou.y, flottaison - (p.franc_bord + p.chateau_hauteur) * echelle_z)),
					Color(palette.texte_attenue, 0.5), 1.0)
		var lumiere := allume(feu.nom)
		var couleur := _couleur_feu(feu.couleur)
		if lumiere:
			draw_circle(ou, 7.0, Color(couleur, 0.35))
			draw_circle(ou, 4.0, couleur)
		else:
			draw_circle(ou, 3.0, palette.lampe_eteinte)


func _couleur_feu(couleur: String) -> Color:
	match couleur:
		"rouge":
			return palette.babord
		"vert":
			return palette.tribord
		"projecteur":
			return Color("f2d36b")
	return Color("f4f1e6") if not palette.clair else Color("8a7400")


static func _libelle_court(nom: String) -> String:
	match nom:
		"mat_avant":
			return "Mât\navant"
		"mat_arriere":
			return "Mât\narrière"
		"cote_babord":
			return "Côté\nbâbord"
		"cote_tribord":
			return "Côté\ntribord"
		"poupe":
			return "Poupe"
		"mouillage_avant":
			return "Mouillage\navant"
		"mouillage_arriere":
			return "Mouillage\narrière"
		"ponts":
			return "Éclairage\ndes ponts"
		"rouge_1":
			return "Rouge 1\n(haut)"
		"blanc_2":
			return "Blanc 2"
		"rouge_3":
			return "Rouge 3"
		"rouge_4":
			return "Rouge 4\n(bas)"
		"manoeuvre":
			return "Manœuvre\n(sifflet)"
	return nom
