# ETDEL © 2026 — loch Doppler bi-axe de la cabine (J9a, langage OpenBridge, palette nuit)
#
# Loch Doppler à deux transducteurs (référence docs/references_visuelles/loch_doppler.png, inspiration seulement) :
# navire vu de dessus avec la vitesse longitudinale au centre (flèche en avant ou en arrière) et les vitesses
# transversales à l'avant et à l'arrière (flèches vers bâbord en rouge, vers tribord en vert), en nœuds au dixième ;
# deux touches lumineuses SURFACE (vitesses par rapport à l'eau) et FOND (par rapport au fond), qui montrent aussi la
# vitesse longitudinale de chaque référence ; la touche éclairée choisit la référence du schéma (réglage de
# l'afficheur, local à la fenêtre ; FOND au départ). Mesures etat.mesures["loch"] : u_eau, v_eau_avant, v_eau_arriere,
# u_fond, v_fond_avant, v_fond_arriere (m/s ; u > 0 en avant, v > 0 vers tribord).
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "loch"
const SURFACE := "eau"
const FOND := "fond"

## Référence du schéma : SURFACE ou FOND.
var piste := FOND


func titre() -> String:
	return "LOG"


func choisir_piste(choix: String) -> void:
	if choix in [SURFACE, FOND]:
		piste = choix
		queue_redraw()


## Vitesse en nœuds de la composante `axe` ("u", "v_avant", "v_arriere") pour la référence `reference_piste`.
func vitesse(axe: String, reference_piste := "") -> float:
	var p := piste if reference_piste.is_empty() else reference_piste
	return Unites.noeuds(mesure(axe + "_" + p) if axe == "u" else mesure(axe.replace("v_", "v_" + p + "_")))


## Texte d'une vitesse en nœuds au dixième, sans signe (le sens est donné par la flèche).
static func texte_vitesse(noeuds: float) -> String:
	return Style.chiffres(absf(noeuds), 1)


func dessiner(zone: Rect2) -> void:
	var parts := decouper(zone, 0.62)
	_schema(parts[0])
	var cases := grille(parts[1], 2, 2.2, 150.0)
	_touche(cases[0], "WATER", SURFACE)
	_touche(cases[1], "GROUND", FOND)


## Touche lumineuse d'une référence, avec sa vitesse longitudinale.
func _touche(rect: Rect2, libelle: String, choix: String) -> void:
	var choisie := piste == choix
	if choisie:
		Style.boite(self, rect.grow(3.0), Color(Style.ACCENT, 0.18), Color(Style.ACCENT, 0.0), 0.0, 9.0)
		Style.boite(self, rect, Style.ACCENT.darkened(0.6), Style.ACCENT, 2.0)
	else:
		Style.boite(self, rect, Style.SECTION, Style.BORDURE, 1.0)
	var u := vitesse("u", choix)
	Style.champ(self, _e, rect.grow(-2.0), libelle, [[texte_vitesse(u), "kn"]], Style.TAILLE_VALEUR,
			Color(0.0, 0.0, 0.0, 0.0))
	if not is_nan(u) and Style.chiffres(absf(u), 1) != "0.0":      # flèche avant (u > 0) ou arrière (u < 0)
		var bas := u < 0.0
		Style.fleche_triangle(self, Vector2(rect.end.x - 18.0, rect.get_center().y + (10.0 if bas else -10.0)),
				Vector2.DOWN if bas else Vector2.UP, 16.0, 12.0, Style.TEXTE)
	cible(rect, choisir_piste.bind(choix))


## Schéma : navire vu de dessus, vitesses et flèches.
func _schema(rect: Rect2) -> void:
	var longueur := minf(rect.size.y * 0.97, rect.size.x * 2.6)
	var largeur_navire := minf(rect.size.x * 0.4, longueur * 0.32)
	var centre := rect.get_center()
	Style.navire_dessus(self, centre, longueur, largeur_navire, -PI * 0.5, Style.CADRE, Style.SECTION, 2.0)
	var boite := Vector2(minf(maxf(largeur_navire * 0.86, 96.0), rect.size.x * 0.5), clampf(longueur * 0.1, 30.0, 64.0))
	var haut := centre.y - longueur * 0.5
	_valeur(Vector2(centre.x, haut + longueur * 0.24), boite, vitesse("v_avant"), true, largeur_navire)
	_valeur(Vector2(centre.x, haut + longueur * 0.55), boite, vitesse("u"), false, largeur_navire)
	_valeur(Vector2(centre.x, haut + longueur * 0.87), boite, vitesse("v_arriere"), true, largeur_navire)


## Une vitesse dans sa case sur le schéma ; transversale : flèche hors du bordé du côté du mouvement ; longitudinale :
## flèche au-dessus (en avant) ou au-dessous (en arrière) de la case.
func _valeur(centre: Vector2, taille_case: Vector2, noeuds: float, transversale: bool, largeur_navire: float) -> void:
	var rect := Rect2(centre - taille_case * 0.5, taille_case)
	Style.boite(self, rect, Style.FOND, Style.BORDURE, 1.0)
	var texte := texte_vitesse(noeuds)
	var couleur := Style.couleur_bord(noeuds, 1) if transversale else Style.TEXTE_FORT
	var taille := Style.taille_ajustee(self, _e, texte + " kn", taille_case.y * 0.62, taille_case.x - 10.0)
	var l_valeur := Style.largeur(self, _e, texte, taille)
	var l_unite := Style.largeur(self, _e, " kn", taille * 0.45)
	var x := centre.x - (l_valeur + l_unite) * 0.5
	Style.texte_milieu(self, _e, Vector2(x, centre.y), texte, taille, couleur, -1)
	Style.texte(self, _e, Vector2(x + l_valeur + taille * 0.1, centre.y + taille * 0.36), "kn", taille * 0.45,
			Style.TEXTE_SECONDAIRE)
	if is_nan(noeuds) or texte == "0.0":
		return
	var l := clampf(taille_case.y * 0.5, 12.0, 30.0)
	if transversale:
		var sens := 1.0 if noeuds > 0.0 else -1.0
		var depart := Vector2(centre.x + sens * (maxf(largeur_navire, taille_case.x) * 0.5 + 8.0), centre.y)
		Style.fleche(self, depart, depart + Vector2(sens * l * 2.2, 0.0), l * 0.55, couleur)
	else:
		var sens_u := -1.0 if noeuds > 0.0 else 1.0
		var depart_u := Vector2(centre.x, centre.y + sens_u * (taille_case.y * 0.5 + 6.0))
		Style.fleche(self, depart_u, depart_u + Vector2(0.0, sens_u * l * 1.8), l * 0.55, Style.TEXTE)
