# ETDEL © 2026 — bandeau du haut qui tient dans sa fenêtre : libellés souples raccourcis au besoin (points de suspension)
#
# 0.15.2 (remarque d'ETDEL : en pause ou navire figé, à 1600 px et 125 %, le bandeau débordait d'environ 35 px et
# coupait le bouton « Arrêter le serveur ») : le canevas a toujours au moins 1280 px logiques
# (EchelleTexte.TAILLE_MIN_LOGIQUE) ; le bandeau doit y tenir dans tous les états, sans texte en plus. Ses boutons et
# son heure gardent leur largeur ; les libellés souples (connexion, état de l'exercice, réception…) prennent, par
# ordre de priorité, la largeur de leur texte, tant qu'il reste de la place, sans descendre sous leur plancher : un
# texte trop long est coupé par des points de suspension (texte entier dans l'infobulle, posée par le poste). Chaque
# libellé souple a clip_text et TextServer.OVERRUN_TRIM_ELLIPSIS (`preparer`) : sa largeur minimale est alors celle
# qu'on lui donne ici. Fonction de mise en page seulement : aucun texte n'est changé.
extends RefCounted

## px ajoutés à la largeur mesurée d'un texte (arrondis du tracé des glyphes).
const MARGE_TEXTE := 2.0
## Métadonnées de la ligne : signature du dernier ajustement et largeur obtenue.
const META_SIGNATURE := &"bandeau_souple_signature"
const META_LARGEUR := &"bandeau_souple_largeur"


## Libellé souple : coupé par des points de suspension, largeur minimale donnée par `ajuster`.
static func preparer(libelle: Label) -> void:
	libelle.clip_text = true
	libelle.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	libelle.mouse_filter = Control.MOUSE_FILTER_PASS      # un Label ignore la souris : sans cela, pas d'infobulle


## Largeur (px) du texte entier du libellé, cadre de son style compris.
static func largeur_texte(libelle: Label) -> float:
	var police := libelle.get_theme_font("font")
	var taille := libelle.get_theme_font_size("font_size")
	var cadre := libelle.get_theme_stylebox("normal")
	var largeur := 0.0
	for ligne in libelle.text.split("\n"):
		largeur = maxf(largeur, police.get_string_size(ligne, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x)
	return ceilf(largeur + MARGE_TEXTE + (cadre.get_minimum_size().x if cadre != null else 0.0))


## Donne aux libellés `souples` de la ligne du bandeau (enfants de `ligne`, ou d'un conteneur enfant de `ligne` qui ne
## contient qu'eux), dans l'ordre de priorité, la largeur de leur texte tant que `largeur` (px disponibles pour la
## ligne) le permet, au moins leur plancher (`planchers`, px, même ordre) : la place qui manque est prise d'abord au
## dernier. Rend la largeur minimale de la ligne une fois ajustée (au-delà de `largeur` seulement si les parties fixes
## et les planchers n'y tiennent pas).
static func ajuster(ligne: BoxContainer, largeur: float, souples: Array, planchers: Array) -> float:
	var visibles: Array[Label] = []
	var minimums: Array[float] = []
	for i in souples.size():
		var libelle := souples[i] as Label
		if libelle != null and libelle.is_visible_in_tree():
			visibles.append(libelle)
			minimums.append(maxf(float(planchers[i]), ceilf(libelle.get_minimum_size().x)))
	var fixe := 0.0
	var enfants := 0
	for enfant in ligne.get_children():
		var controle := enfant as Control
		if controle == null or not controle.visible or controle.top_level:
			continue
		enfants += 1
		var minimum := controle.get_combined_minimum_size().x
		for libelle in visibles:
			if libelle == controle or controle.is_ancestor_of(libelle):
				minimum -= libelle.get_combined_minimum_size().x
		fixe += maxf(minimum, 0.0)
	fixe += float(ligne.get_theme_constant("separation")) * maxf(enfants - 1, 0)
	# Rien de changé depuis le dernier ajustement (largeur, parties fixes, textes et polices des libellés) : rien à
	# refaire (les textes ne sont mesurés qu'à leur changement).
	var signature := "%d|%d" % [roundi(largeur), roundi(fixe)]
	for libelle in visibles:
		signature += "|%s|%d|%s" % [libelle.text, libelle.get_theme_font_size("font_size"), libelle.theme_type_variation]
	if ligne.get_meta(META_SIGNATURE, "") == signature:
		return float(ligne.get_meta(META_LARGEUR, largeur))
	var reste := largeur - fixe
	var reserve := 0.0
	for minimum in minimums:
		reserve += minimum
	for i in visibles.size():
		reserve -= minimums[i]
		var voulu := largeur_texte(visibles[i])
		var donne := floorf(maxf(minf(voulu, reste - reserve), minf(minimums[i], voulu)))
		donne = maxf(donne, ceilf(visibles[i].get_minimum_size().x))
		if not is_equal_approx(visibles[i].custom_minimum_size.x, donne):
			visibles[i].custom_minimum_size.x = donne
		reste -= donne
	ligne.set_meta(META_SIGNATURE, signature)
	ligne.set_meta(META_LARGEUR, largeur - reste)
	return largeur - reste
