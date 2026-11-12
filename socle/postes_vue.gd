# ETDEL © 2026 — postes de vue d'un navire (noms, regards par défaut, position des yeux) : sans la vue 3D
#
# 0.16.0 (J9a) : tirés de poste/passerelle_3d.gd pour être partagés par Phileas Instruments (onglet Vue du conning,
# plan des points de vue), qui n'embarque pas la vue 3D ; la passerelle 3D en garde des alias. Python calcule, Godot
# affiche : ces positions ne servent qu'à l'affichage (caméra, plan).
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")

## Postes de vue.
const TIMONERIE := "timonerie"
const AILERON_BABORD := "babord"
const AILERON_TRIBORD := "tribord"
const ARRIERE := "arriere"
## J7 : plages de manœuvre avant et arrière (navire.toml [postes_de_vue], sinon estimées : PLAGE_ESTIMEE_*) ;
## 0.15.1 : un point au bordé de chaque côté (demande d'ETDEL), à la place du point dans l'axe.
const PLAGE_AVANT_BABORD := "plage_avant_babord"
const PLAGE_AVANT_TRIBORD := "plage_avant_tribord"
const PLAGE_ARRIERE_BABORD := "plage_arriere_babord"
const PLAGE_ARRIERE_TRIBORD := "plage_arriere_tribord"
const PLAGES: Array[String] = [PLAGE_AVANT_BABORD, PLAGE_AVANT_TRIBORD, PLAGE_ARRIERE_BABORD, PLAGE_ARRIERE_TRIBORD]
## Points dans l'axe des plages (0.14.0 à 0.15.0) : plus des postes de vue ; noms gardés pour les scripts qui les
## nomment encore (le message vue les donne au bordé tribord : poste_du_protocole).
const PLAGE_AVANT := "plage_avant"
const PLAGE_ARRIERE := "plage_arriere"
## 0.15.1 : noms courts des postes (plan des points de vue, onglet VIEW), en anglais comme à bord.
const NOMS_COURTS := {TIMONERIE: "WHEELHOUSE", AILERON_BABORD: "PORT WING", AILERON_TRIBORD: "STBD WING",
		ARRIERE: "AFT BRIDGE", PLAGE_AVANT_BABORD: "FCLE PORT", PLAGE_AVANT_TRIBORD: "FCLE STBD",
		PLAGE_ARRIERE_BABORD: "AFT DECK PORT", PLAGE_ARRIERE_TRIBORD: "AFT DECK STBD"}
## 0.15.1 : noms en clair des postes (notifications de la passerelle 3D).
const NOMS_POSTES := {TIMONERIE: "timonerie", AILERON_BABORD: "aileron bâbord", AILERON_TRIBORD: "aileron tribord",
		ARRIERE: "arrière de la passerelle", PLAGE_AVANT_BABORD: "plage avant, bordé bâbord",
		PLAGE_AVANT_TRIBORD: "plage avant, bordé tribord", PLAGE_ARRIERE_BABORD: "plage arrière, bordé bâbord",
		PLAGE_ARRIERE_TRIBORD: "plage arrière, bordé tribord"}
## Postes de vue, dans l'ordre du passage au suivant : ceux de la passerelle dans le sens des aiguilles d'une montre
## (vu du dessus), puis les plages de manœuvre, de même (avant tribord, arrière tribord, arrière bâbord, avant bâbord).
const POSTES: Array[String] = [TIMONERIE, AILERON_TRIBORD, ARRIERE, AILERON_BABORD, PLAGE_AVANT_TRIBORD,
		PLAGE_ARRIERE_TRIBORD, PLAGE_ARRIERE_BABORD, PLAGE_AVANT_BABORD]
## J7 : noms des postes dans le protocole (message vue, POSTES_VUE) : les ailerons y sont « aileron_babord » et
## « aileron_tribord » ; les plages y ont le même nom.
const POSTES_PROTOCOLE := {TIMONERIE: "timonerie", AILERON_BABORD: "aileron_babord", AILERON_TRIBORD: "aileron_tribord",
		ARRIERE: "arriere", PLAGE_AVANT_BABORD: PLAGE_AVANT_BABORD, PLAGE_AVANT_TRIBORD: PLAGE_AVANT_TRIBORD,
		PLAGE_ARRIERE_BABORD: PLAGE_ARRIERE_BABORD, PLAGE_ARRIERE_TRIBORD: PLAGE_ARRIERE_TRIBORD}
## 0.15.1 : yeux au bordé d'une plage dont les points au bordé ne sont pas publiés (serveur antérieur) : au droit de la
## plage, RETRAIT_BORDE en dedans du livet de la coque du modèle 3D (ESTIME, comme y_borde_plage_* des navire.toml :
## homme contre le pavois).
const RETRAIT_BORDE := 0.3
## 0.15.1 : homme qui se penche au-dessus du pavois en regardant vers le bas et vers l'extérieur (ESTIME, choix
## d'affichage : torse d'environ 0,6 m basculé au-dessus d'un pavois de 1,0 à 1,2 m) : yeux portés jusqu'à
## PENCHE_DEHORS en dehors du bordé et abaissés de PENCHE_BAISSE, progressivement du site PENCHE_DEBUT au site
## PENCHE_PLEIN (degrés), d'autant plus que le regard est tourné vers l'extérieur.
const PENCHE_DEHORS := 0.35
const PENCHE_BAISSE := 0.25
const PENCHE_DEBUT := -10.0
const PENCHE_PLEIN := -40.0
## J7 : plage non déclarée (ESTIME, choix d'affichage) : à 6 % de L_OA de l'étrave ou du tableau, yeux à HAUTEUR_YEUX
## au-dessus du pont (franc-bord).
const PLAGE_ESTIMEE_RECUL := 0.06
## m : yeux de l'officier debout au-dessus du plancher ou du pont, ESTIME (décision d'ETDEL du 12/11/2026) ; seule
## définition de Phileas (timonerie et plages des modèles générés : navires3d/gabarits.gd ; chaîne d'import : Pytheas,
## importer_modele.py).
const HAUTEUR_YEUX := 1.7
## Arrière de la passerelle : yeux 4 m en arrière de ceux de la timonerie, dans l'axe (ESTIME).
const RECUL_ARRIERE := 4.0
## Regard par défaut de chaque poste (relèvement relatif, degrés) : droit devant ; des ailerons, le long du bord
## vers l'arrière n'est qu'un choix parmi d'autres : vers l'extérieur, perpendiculaire à l'axe (accostage).
## 0.15.1 : des plages au bordé, le long du bord vers le milieu du navire (de l'avant vers l'arrière, de l'arrière vers
## l'avant), penché vers le bas (SITE_DEFAUT) : bordé, eau le long du bord, quai et défenses (choix d'affichage).
const REGARD_DEFAUT := {TIMONERIE: 0.0, AILERON_BABORD: -90.0, AILERON_TRIBORD: 90.0, ARRIERE: 180.0,
		PLAGE_AVANT_BABORD: -150.0, PLAGE_AVANT_TRIBORD: 150.0, PLAGE_ARRIERE_BABORD: -30.0, PLAGE_ARRIERE_TRIBORD: 30.0}
## 0.15.1 : site du regard par défaut (degrés) ; 0 pour les postes absents.
const SITE_DEFAUT := {PLAGE_AVANT_BABORD: -35.0, PLAGE_AVANT_TRIBORD: -35.0, PLAGE_ARRIERE_BABORD: -35.0,
		PLAGE_ARRIERE_TRIBORD: -35.0}
const CHAMP_DEFAUT := 40.0             # degrés, champ vertical de la vue normale (choix d'affichage, proche de la vue
                                       # naturelle sur un écran de bureau : question ouverte à ETDEL)
const CHAMP_MIN := 7.0                 # degrés : jumelles 7 × 50 environ (champ de 7° à 7,5°)
const CHAMP_JUMELLES := 7.5            # degrés : à ce champ ou en dessous, masque des oculaires (J8)
const CHAMP_MAX := 75.0
const SITE_MAX := 80.0                 # degrés


## Yeux au poste `nom` d'une passerelle (repère navire : x avant, y tribord, hauteur au-dessus de la flottaison), droit
## (sans se pencher : `penche`). Plages au bordé : points publiés (borde), sinon au droit de la plage à `plages_coque`
## du plan diamétral (tirée de la coque du modèle 3D, avant en x, arrière en y), sinon ESTIME grossière sur les
## ailerons (plan des points de vue sans modèle seulement).
static func position_poste(p: Protocole.Passerelle, nom: String, plages_coque := Vector2(NAN, NAN)) -> Vector3:
	match nom:
		AILERON_BABORD:
			return Vector3(p.x, -p.y_aileron, p.hauteur_oeil)
		AILERON_TRIBORD:
			return Vector3(p.x, p.y_aileron, p.hauteur_oeil)
		ARRIERE:
			return Vector3(p.x - RECUL_ARRIERE, 0.0, p.hauteur_oeil)
		PLAGE_AVANT_BABORD, PLAGE_AVANT_TRIBORD, PLAGE_ARRIERE_BABORD, PLAGE_ARRIERE_TRIBORD:
			var cote := 1.0 if nom.ends_with("tribord") else -1.0
			var avant := nom.begins_with("plage_avant")
			var oeil := oeil_plage(p, avant)
			var borde_x := p.plage_avant_borde_x if avant else p.plage_arriere_borde_x
			return Vector3(oeil.x if is_nan(borde_x) else borde_x, cote * y_plage(p, avant, plages_coque), oeil.z)
	return Vector3(p.x, 0.0, p.hauteur_oeil)

## Yeux sur la plage avant (ou arrière), dans l'axe : x et hauteur (y nul).
static func oeil_plage(p: Protocole.Passerelle, avant: bool) -> Vector3:
	var x := p.plage_avant_x if avant else p.plage_arriere_x
	if not is_nan(x):
		return Vector3(x, 0.0, p.plage_avant_hauteur if avant else p.plage_arriere_hauteur)
	var recul := p.L_OA * (0.5 - PLAGE_ESTIMEE_RECUL)
	return Vector3(recul if avant else -recul, 0.0, p.franc_bord + HAUTEUR_YEUX)

## Distance des yeux au plan diamétral sur la plage avant (ou arrière), ≥ 0.
static func y_plage(p: Protocole.Passerelle, avant: bool, plages_coque: Vector2) -> float:
	var publie := p.plage_avant_borde_y if avant else p.plage_arriere_borde_y
	if not is_nan(publie):
		return publie
	var coque := plages_coque.x if avant else plages_coque.y
	if not is_nan(coque):
		return coque
	return p.y_aileron * (0.6 if avant else 0.85)

## 0.15.1 : déplacement des yeux (repère navire : x avant, y tribord, z haut) d'un homme au bordé d'une plage qui se
## penche au-dessus du pavois, selon son regard (lacet relatif et site en degrés) ; nul ailleurs qu'au bordé, en
## regardant vers l'intérieur ou au-dessus de PENCHE_DEBUT. `retrait` : distance des yeux droits au bordé.
static func penche(nom: String, lacet_regard: float, site_regard: float, retrait := RETRAIT_BORDE) -> Vector3:
	if not PLAGES.has(nom):
		return Vector3.ZERO
	var cote := 1.0 if nom.ends_with("tribord") else -1.0
	var vers_dehors := clampf(sin(deg_to_rad(lacet_regard)) * cote / 0.5, 0.0, 1.0)
	var bas := smoothstep(PENCHE_DEBUT, PENCHE_PLEIN, site_regard) if site_regard < PENCHE_DEBUT else 0.0
	var part := vers_dehors * bas
	return Vector3(0.0, cote * (retrait + PENCHE_DEHORS) * part, -PENCHE_BAISSE * part)

## J7 : poste de la passerelle 3D d'un nom du protocole (message vue) ; "" s'il est inconnu. 0.15.1 : les anciens noms
## des plages dans l'axe (POSTES_VUE_ANCIENS) donnent le point au bordé tribord.
static func poste_du_protocole(nom: String) -> String:
	var nom_lu: String = Protocole.POSTES_VUE_ANCIENS.get(nom, nom)
	for poste_vue: String in POSTES_PROTOCOLE:
		if POSTES_PROTOCOLE[poste_vue] == nom_lu:
			return poste_vue
	return ""


## Passerelle d'une description ; celle du modèle 3D si le navire n'en déclare pas (Navire3D.passerelle_de, chargé à la
## demande : Phileas Instruments, sans vue 3D, n'a que la passerelle publiée) ; null sans description.
static func passerelle_de(description: Protocole.DescriptionNavire) -> Protocole.Passerelle:
	if description == null:
		return null
	var chemin := "res://navires3d/navire_3d.gd"
	if not ResourceLoader.exists(chemin):
		return description.passerelle
	var navire_3d: Script = load(chemin)
	return navire_3d.call("passerelle_de", description, description.apparence)
