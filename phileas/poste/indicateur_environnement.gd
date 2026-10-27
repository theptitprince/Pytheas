# ETDEL © 2026 — indicateur de vent et de courant dans le coin haut droit de la carte : flèches et valeurs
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
