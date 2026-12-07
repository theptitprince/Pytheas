# ETDEL © 2026 — indicateur de vent et de courant dans le coin haut droit de la carte : flèches et valeurs ;
# répétiteur d'anémomètre de la fenêtre ECDIS (0.15.1)
#
# Réglages en vigueur publiés par le serveur dans l'état (vent et courant uniformes de l'exercice, J1b) :
#   VENT     du 270° · 20 nd       (direction d'où il vient, degrés vrais ; force en nœuds)
#   COURANT  vers 090° · 1,5 nd    (direction vers où il porte, degrés vrais ; vitesse en nœuds)
# Chaque flèche est dessinée dans un petit cercle dans le sens où va le fluide (le vent du 270° souffle vers
# l'Est), sur la carte orientée Nord grille en haut : direction grille = direction vraie − γ (convergence des
# méridiens au navire joué, § 4.7), conversion par socle/repere.gd. Vent calme, courant nul : un point.
# Masqué hors session ; un serveur 0.3.0, qui ne publie pas l'environnement, montre le calme (défaut de la
# spécification). Redessiné seulement si une valeur change. Ne capte pas la souris : la carte se glisse et se
# zoome au travers.
# Répétiteur d'anémomètre (fenêtre ECDIS provisoire, demande d'ETDEL : « on a souvent un répétiteur d'anémo » ;
# règle 4 : un instrument, pas la vérité ; ni courant). Deux lignes :
#   APPARENT  035° Td · 12 nd   (gisement d'où vient le vent apparent, depuis l'avant, Bd ou Td ; force en nœuds)
#   VRAI      du 270° · 10 nd   (vent vrai calculé par l'anémomètre du serveur)
# « On joue le vrai » : l'indicateur du vent et du courant de l'exercice (vérité) ne reste que là où la fenêtre reçoit
# la vérité (tout-en-un, outil d'essai ; mode labo du serveur, signalé) ; l'ECDIS provisoire d'une fenêtre d'instruments
# (flux « instruments ») prend le répétiteur d'anémomètre de la mesure de l'anémomètre du navire
# (regler_mesure_anemometre : vent apparent et vent vrai tels que le serveur les publie, rien n'est calculé ici ; flèche
# du vent apparent orientée par le cap gyro) ; sans anémomètre en service, rien ; une valeur NAN (sans gyro : pas de
# vent vrai) s'affiche « --- ».
class_name IndicateurEnvironnement
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Unites := preload("res://socle/unites.gd")
const Habillage := preload("res://poste/habillage.gd")
const Environnement := preload("res://poste/environnement.gd")

const MARGE := 12.0                    # px du bord de la carte
const LARGEUR := 252.0                 # px : « COURANT  vers 150° · 2,0 nd » en chasse fixe
const HAUTEUR_LIGNE := 32.0            # px
const RAYON := 12.0                    # px, cercle d'une flèche
const INTERIEUR := 7.0                 # px, marge intérieure

var _reglages: Protocole.ReglagesEnvironnement = null
var _gamma := 0.0                      # rad, convergence au navire joué
## Vrai : répétiteur d'anémomètre (regler_mesure_anemometre) au lieu du vent et du courant de l'exercice.
var anemometre := false
var _mesure := {}                      # mesure affichée (regler_mesure_anemometre) ; {} : pas de mesure


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	focus_mode = Control.FOCUS_NONE
	set_anchors_preset(Control.PRESET_TOP_RIGHT)
	offset_left = -MARGE - LARGEUR
	offset_right = -MARGE
	offset_top = MARGE
	offset_bottom = MARGE + 2.0 * HAUTEUR_LIGNE + 2.0 * INTERIEUR
	visible = false


## Réglages en vigueur (null : inconnus, indicateur masqué) et convergence γ (rad) au navire joué.
func regler(reglages: Protocole.ReglagesEnvironnement, gamma: float) -> void:
	anemometre = false
	if reglages == null:
		_reglages = null
		visible = false
		return
	if _reglages != null and _reglages.egal(reglages) and absf(gamma - _gamma) < 1e-6 and visible:
		return
	_reglages = reglages
	_gamma = gamma
	visible = true
	queue_redraw()


## 0.16.0 : répétiteur d'anémomètre alimenté par la mesure de l'anémomètre (mesures["anemometre"] du flux
## « instruments » : apparent_angle, apparent_vitesse, vrai_vitesse, vrai_direction, SI) ; `cap` : cap vrai du gyro (rad ;
## NAN : flèche du vent apparent non orientée, un point) ; `gamma` : convergence. Mesure absente : masqué.
func regler_mesure_anemometre(mesure: Dictionary, cap: float, gamma: float) -> void:
	anemometre = true
	var angle := float(mesure.get("apparent_angle", NAN)) if mesure.get("apparent_angle") != null else NAN
	var vitesse := float(mesure.get("apparent_vitesse", NAN)) if mesure.get("apparent_vitesse") != null else NAN
	if not is_finite(angle) or not is_finite(vitesse):
		_mesure = {}
		visible = false
		return
	var gisement := wrapf(angle, -PI, PI)
	var vrai_vitesse := float(mesure.get("vrai_vitesse", NAN)) if mesure.get("vrai_vitesse") != null else NAN
	var vrai_de := float(mesure.get("vrai_direction", NAN)) if mesure.get("vrai_direction") != null else NAN
	var nouvelle := {"apparent_vitesse": vitesse, "apparent_gisement": gisement,
		"apparent_vers": fposmod(cap + gisement + PI, TAU) if is_finite(cap) else NAN,
		"vrai_vitesse": vrai_vitesse, "vrai_de": vrai_de}
	if visible and not _mesure.is_empty() and absf(gamma - _gamma) < 1e-6 \
			and texte_apparent(nouvelle) == texte_apparent(_mesure) and texte_vrai(nouvelle) == texte_vrai(_mesure) \
			and is_finite(float(nouvelle["apparent_vers"])) == is_finite(float(_mesure["apparent_vers"])) \
			and (not is_finite(float(nouvelle["apparent_vers"])) or absf(angle_difference(
					float(nouvelle["apparent_vers"]), float(_mesure["apparent_vers"]))) < 0.01):
		return
	_mesure = nouvelle
	_gamma = gamma if is_finite(gamma) else 0.0
	visible = true
	queue_redraw()


## Répétiteur de l'ECDIS (à bord, en anglais) : « 035° STBD · 12 kn », « 120° PORT · 8 kn », « CALM ».
static func texte_apparent(mesure: Dictionary) -> String:
	if not is_finite(float(mesure["apparent_vitesse"])) or not is_finite(float(mesure["apparent_gisement"])):
		return "---"
	var noeuds := Unites.noeuds(float(mesure["apparent_vitesse"]))
	if noeuds < 0.5:
		return "CALM"
	var gisement := rad_to_deg(float(mesure["apparent_gisement"]))
	var cote := "" if roundi(absf(gisement)) % 180 == 0 else (" STBD" if gisement > 0.0 else " PORT")
	return "%03d°%s · %d kn" % [roundi(absf(gisement)), cote, roundi(noeuds)]


## Répétiteur de l'ECDIS : « 270° · 10 kn » (direction d'où vient le vent vrai), « CALM ».
static func texte_vrai(mesure: Dictionary) -> String:
	if not is_finite(float(mesure["vrai_vitesse"])):
		return "---"                         # 0.16.0 : sans gyro (ou sans vitesse), pas de vent vrai
	var noeuds := Unites.noeuds(float(mesure["vrai_vitesse"]))
	if noeuds < 0.5:
		return "CALM"                        # vent vrai calme : sans direction (NAN)
	if not is_finite(float(mesure["vrai_de"])):
		return "---"
	return "%03d° · %d kn" % [roundi(Unites.degres_0_360(float(mesure["vrai_de"]))) % 360, roundi(noeuds)]


## Texte de la ligne du vent ou du courant (« du 270° · 20 nd », « calme ») ; "" sans réglages.
func texte_vent() -> String:
	return Environnement.texte_vent(_reglages.vent) if _reglages != null and _reglages.vent != null else ""


func texte_courant() -> String:
	return Environnement.texte_courant(_reglages.courant) if _reglages != null and _reglages.courant != null else ""


## Vecteur unitaire à l'écran (x à droite, y vers le bas) de la flèche d'un fluide qui va vers la direction
## vraie `vers` (rad) : sur la carte Nord grille en haut, direction grille vers − γ.
static func direction_ecran(vers: float, gamma: float) -> Vector2:
	return Repere.point_carte(cos(vers - gamma), sin(vers - gamma))


func _draw() -> void:
	if anemometre:
		if _mesure.is_empty():
			return
		draw_rect(Rect2(Vector2.ZERO, size), Habillage.FOND_ETIQUETTE)
		draw_rect(Rect2(Vector2.ZERO, size), Habillage.BORDURE, false, 1.0)
		_ligne(0, "APPARENT", texte_apparent(_mesure), float(_mesure["apparent_vers"]),
				Unites.noeuds(float(_mesure["apparent_vitesse"])) >= 0.5 and is_finite(float(_mesure["apparent_vers"])),
				Habillage.VENT)
		_ligne(1, "TRUE", texte_vrai(_mesure), float(_mesure["vrai_de"]) + PI,
				Unites.noeuds(float(_mesure["vrai_vitesse"])) >= 0.5 and is_finite(float(_mesure["vrai_de"])),
				Habillage.VENT)
		return
	if _reglages == null:
		return
	var cadre := Rect2(Vector2.ZERO, size)
	draw_rect(cadre, Habillage.FOND_ETIQUETTE)
	draw_rect(cadre, Habillage.BORDURE, false, 1.0)
	if _reglages.vent != null:
		_ligne(0, "VENT", texte_vent(), _reglages.vent.direction + PI,
				Unites.noeuds(_reglages.vent.vitesse) >= 0.5, Habillage.VENT)
	if _reglages.courant != null:
		_ligne(1, "COURANT", texte_courant(), _reglages.courant.direction,
				Unites.noeuds(_reglages.courant.vitesse) >= 0.05, Habillage.COURANT)


## Ligne `rang` : cercle et flèche vers la direction vraie `vers` (point si `fleche` est faux), titre et valeur.
func _ligne(rang: int, titre: String, texte: String, vers: float, fleche: bool, couleur: Color) -> void:
	var centre := Vector2(INTERIEUR + RAYON + 2.0, INTERIEUR + (rang + 0.5) * HAUTEUR_LIGNE)
	draw_arc(centre, RAYON, 0.0, TAU, 32, Color(Habillage.TEXTE_CARTE, 0.5), 1.0, true)
	if fleche:
		var direction := direction_ecran(vers, _gamma)
		var travers := Vector2(-direction.y, direction.x)
		var pointe := centre + direction * (RAYON - 1.5)
		var queue := centre - direction * (RAYON - 3.0)
		draw_line(queue, pointe - direction * 5.0, couleur, 2.0, true)
		draw_colored_polygon(PackedVector2Array([pointe, pointe - direction * 7.0 + travers * 4.0,
				pointe - direction * 7.0 - travers * 4.0]), couleur)
	else:
		draw_circle(centre, 2.5, couleur)
	var police := get_theme_default_font()
	var x := centre.x + RAYON + 9.0
	var ligne_base := centre.y + Habillage.TAILLE_CARTE * 0.35
	draw_string(police, Vector2(x, ligne_base), titre, HORIZONTAL_ALIGNMENT_LEFT, -1, Habillage.TAILLE_CARTE - 1,
			Habillage.TEXTE_CARTE)
	var police_fixe := Habillage.police_chasse_fixe()
	draw_string(police_fixe, Vector2(x + 62.0, ligne_base), texte, HORIZONTAL_ALIGNMENT_LEFT,
			size.x - x - 62.0 - INTERIEUR, Habillage.TAILLE_CARTE + 1, couleur)
