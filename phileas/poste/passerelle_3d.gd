# ETDEL © 2026 — passerelle 3D du poste : vue depuis la timonerie et les ailerons, mer, ciel, brume, décor, feux
#
# Vue « mixte statique » (choix d'ETDEL du 27/10/2026, docs/50 § 11.2) : points de vue FIXES sur la passerelle du
# navire joué (timonerie, aileron bâbord, aileron tribord), regard orientable sur 360° et en site (souris : glisser
# avec le bouton droit ; touches de la table, réglables ; molette : champ de vision, de la vue normale aux jumelles) ;
# décor statique tiré du message « zone » (relief simple extrudé depuis le trait de côte, bâtiments, amers, quais et
# défenses, bouées AISM région A, feux) ; mer, ciel, soleil, jour, crépuscule et nuit selon la hauteur du soleil
# publiée par le serveur ; brume selon la visibilité publiée (même loi que la portée des feux, socle/feux.gd).
# Aucune physique : la pose du navire est celle de l'interpolateur du poste (position, cap grille), la gîte celle du
# dernier état (lissée) ; le tangage et le pilonnement ne sont pas encore simulés (J13).
#
# Repères (cahier § 4.7, socle/repere.gd) : X Est, Y haut, Z Sud ; un navire a l'avant vers −Z local, le tribord vers
# +X local. Origine flottante : le navire joué reste à l'origine de la scène et le monde (`_monde`) est déplacé de
# −(e, 0, −n) à chaque image : les positions proches de l'œil restent petites, la simple précision de Godot ne fait pas
# trembler la vue (écart de l'ordre du millimètre dans une zone de 24 km). Courbure de la Terre et réfraction dans
# les shaders (vue3d/courbure.gdshaderinc) : la mer s'arrête à l'horizon de la passerelle, les objets lointains
# s'enfoncent derrière lui.
# Feux : point lumineux de taille constante à l'écran, allumé selon ses phases à l'heure de simulation affichée, de la
# couleur de son secteur, avec l'éclat de l'éclairement reçu (loi d'Allard par la visibilité publiée) ; invisible sous
# le seuil de perception (jour ou nuit).
# J8 (vue 3D améliorée, demande d'ETDEL : « sans aller dans le réaliste réaliste, faire un peu mieux ») : trois niveaux
# de rendu (socle/rendu.gd : compatibilite par défaut, standard, eleve ; ombres, lueur, reflets à l'écran, occlusion
# ambiante, détail de la mer et des nuages selon le niveau) ; mer refaite (vue3d/mer.gdshader : vagues et rides,
# reflets du ciel, teinte des petits fonds d'après la bathymétrie publiée) ; écume du sillage des navires et des ondes
# de l'étrave (vue3d/sillages.gd, d'après la vitesse surface publiée) et du ressac ; ciel à nuages, lune et sa phase
# (socle/ciel.gd, d'après la date de l'exercice et l'heure de simulation), lumière de la lune la nuit ; terres en
# pente, port, bâtiments, amers et balisage AISM détaillés (vue3d/decor_zone.gd), lampadaires et feux d'obstacle la
# nuit ; timonerie un peu plus riche avec éclairage de nuit discret (vue3d/timonerie.gd) ; icône des jumelles et
# masque des oculaires (vue3d/jumelles.gd). Note : docs/recherches/j8_scene_3d.md.
# J8 (navires réalistes, 0.15.0) : les navires sont les modèles de navires3d/ (Navire3D : coque paramétrique,
# superstructures, livrée de navires[].apparence, feux de navigation publiés, niveaux de détail ; le navire joué vu de
# sa timonerie, à laquelle vue3d/timonerie.gd n'ajoute que le mobilier) ; feux des navires réglés à chaque état
# (etat.navires[].feux), animés à chaque image depuis l'œil, feu de manœuvre allumé pendant les sons du sifflet
# (message son). Note : docs/recherches/j8_navires_3d.md.
# 0.15.1 (eau et météo visuelle, remarque d'ETDEL sur la 0.15.0) : mer du vent d'après le vent publié (vagues,
# moutons, traînées d'écume, abri des bassins : vue3d/etat_mer.gd, vagues.gdshaderinc, abri.gd), océan FFT de
# l'extension libre godot_ocean_waves aux niveaux standard et élevé (vue3d/mer_fft.gd), vagues de Gerstner du même
# spectre au niveau compatibilité ; météo visuelle publiée (nuages, pluie avec la visibilité ; défauts du protocole pour
# un serveur qui ne les publie pas) : ciel couvert, lumière diffuse, mer grise, pluie dans la scène (vue3d/pluie.gd ;
# rien sur les vitres ni sur l'écran : demande d'ETDEL). Option d'essai « --meteo-essai=NUAGES,PLUIE » (captures
# seulement : remplace la météo publiée). Marques de jour publiées (Navire3D.regler_marques, 0.15.1). Note :
# docs/recherches/0151_eau_meteo.md.
# 0.15.1 (demande d'ETDEL : « les points de vue sur les côtés des plages de manœuvre plutôt qu'au centre ») : quatre
# points au bordé des plages (avant et arrière, bâbord et tribord) à la place des deux points dans l'axe : homme debout
# contre le pavois, à l'écart des apparaux (navires[].passerelle.plage_*.borde ; sinon au droit de la plage,
# RETRAIT_BORDE en dedans du livet de la coque du modèle 3D) ; en regardant vers le bas et vers l'extérieur, il se penche au-dessus du pavois
# (`penche` : jusqu'à PENCHE_DEHORS en dehors du bordé, yeux abaissés de PENCHE_BAISSE) et voit le bordé, l'eau le long
# du bord, le quai et ses défenses. Note : docs/recherches/0151_plages_adresse.md.
class_name Passerelle3D
extends SubViewportContainer

const Protocole := preload("res://reseau/protocole.gd")
const Repere := preload("res://socle/repere.gd")
const Feux := preload("res://socle/feux.gd")
const Ciel := preload("res://socle/ciel.gd")
const Interpolateur := preload("res://poste/interpolateur.gd")
const SHADER_DECOR := preload("res://poste/vue3d/decor.gdshader")
const SHADER_MER := preload("res://poste/vue3d/mer.gdshader")
const SHADER_FEU := preload("res://poste/vue3d/feu.gdshader")
const SHADER_CIEL := preload("res://poste/vue3d/ciel.gdshader")
const Rendu := preload("res://socle/rendu.gd")
const Geometrie := preload("res://poste/vue3d/geometrie.gd")
const DecorZone := preload("res://poste/vue3d/decor_zone.gd")
const Sillages := preload("res://poste/vue3d/sillages.gd")
const Timonerie := preload("res://poste/vue3d/timonerie.gd")
const Jumelles := preload("res://poste/vue3d/jumelles.gd")
## Préchargé (et non par son class_name) : le poste démarre aussi sans cache des classes (projet copié, exporté).
const Navire3D := preload("res://navires3d/navire_3d.gd")
const ModeleNavire3D := preload("res://navires3d/modele_navire_3d.gd")
const Sons := preload("res://poste/conning/sons.gd")
const EtatMer := preload("res://poste/vue3d/etat_mer.gd")
const MerFFT := preload("res://poste/vue3d/mer_fft.gd")
const Abri := preload("res://poste/vue3d/abri.gd")
const Pluie := preload("res://poste/vue3d/pluie.gd")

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
## 0.15.1 : noms courts des postes (plan des points de vue, onglet Vue, notifications).
const NOMS_COURTS := {TIMONERIE: "Timonerie", AILERON_BABORD: "Aileron Bd", AILERON_TRIBORD: "Aileron Td",
		ARRIERE: "Arrière passerelle", PLAGE_AVANT_BABORD: "Plage AV Bd", PLAGE_AVANT_TRIBORD: "Plage AV Td",
		PLAGE_ARRIERE_BABORD: "Plage AR Bd", PLAGE_ARRIERE_TRIBORD: "Plage AR Td"}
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
## J7 : plage non déclarée (ESTIME, choix d'affichage) : à 6 % de L_OA de l'étrave ou du tableau, yeux à 1,80 m
## au-dessus du pont (franc-bord).
const PLAGE_ESTIMEE_RECUL := 0.06
const HAUTEUR_YEUX := 1.8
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
const PAS_REGARD := 2.0                # degrés par appui (touche tenue : répétée)
const SENSIBILITE_SOURIS := 0.15       # degrés par pixel, à champ normal
const PORTEE_VUE := 60000.0            # m : plan lointain de la caméra
const RAYON_MER := 60000.0             # m : la mer couvre au-delà de l'horizon des passerelles (< 25 km)
const LISSAGE_GITE := 4.0              # 1/s : la gîte publiée à 10 Hz est lissée pour la caméra
const TAILLE_FEU_PX := 9.0             # px : diamètre apparent d'un feu
## J8 : couverture nuageuse (fraction du ciel) faute de donnée publiée (ESTIME ; à régler par l'instructeur avec
## l'environnement, J12) ; dérive des nuages : vent publié × FACTEUR_VENT_NUAGES (vent plus fort en altitude, ESTIME),
## au moins 3 m/s d'Ouest.
const COUVERTURE_NUAGES := 0.42
const FACTEUR_VENT_NUAGES := 1.8
## 0.15.1 : nombre de trains de Gerstner (niveau compatibilité, ou océan FFT impossible) ; cascades et taille des
## cartes de l'océan FFT par niveau (choix de rendu, réglés sur les images par seconde mesurées).
const TRAINS_COMPATIBILITE := 8
const TRAINS_FORWARD := 12
const FFT_STANDARD := [2, 256]
const FFT_ELEVE := [3, 256]
## 0.15.1 : coques des autres navires où la mer est aplanie (les plus proches), en plus du navire joué.
const COQUES_MAX := 8
## J8 : part de la lumière du ciel en lumière ambiante (choix de rendu : sans elle, les terres et le béton éclairés
## par le soleil et le ciel bleu saturent au blanc).
const FACTEUR_AMBIANT := 0.55
const PERIODE_NUAGES := 0.5            # s d'horloge entre deux déplacements des nuages (carte de rayonnement du ciel)

## Statistiques des images par seconde (mesure de --mesure-ips).
var images := 0

var _vue: SubViewport
var _monde: Node3D                     # décor, autres navires, feux : déplacé de −position du navire joué
var _decor: Node3D
var _navire: Node3D                    # navire joué, à l'origine
var _modele: ModeleNavire3D            # modèle du navire joué (navires3d/, vu de sa timonerie)
var _tete: Node3D                      # yeux de l'officier (poste de vue), enfant du navire
var _camera: Camera3D
var _mer: MeshInstance3D
var _materiau_mer: ShaderMaterial
var _sillages: Sillages
var _decor_zone: DecorZone
var _interieur: Timonerie
var _jumelles: Jumelles
var _mire: Jumelles.Mire               # 0.15.1 : mire et relèvement gyro des jumelles
var _masque: ColorRect
var _champ_avant_jumelles := CHAMP_DEFAUT
var _texture_fonds: ImageTexture
var _soleil: DirectionalLight3D
var _environnement: Environment
var _materiau_ciel: ShaderMaterial
var _feux: Array[Dictionary] = []      # {feu: Protocole.Feu, noeud, materiau, intensite}
var _autres := {}                      # nom → ModeleNavire3D
## Sifflets en cours (message son, J7) : nom du navire → plages [début, fin] en s d'horloge ; le feu de manœuvre
## s'allume pendant chaque son (Navire3D.signal_sonore).
var _sifflets := {}
var _sifflet_actif := {}               # nom → bool, dernier état donné au modèle

var _description: Protocole.DescriptionNavire = null
var _descriptions := {}                # nom → DescriptionNavire
var _navire_joue := ""
var _passerelle_estimee := false
var _n := 0.0
var _e := 0.0
var _cap_grille := 0.0
var _gite_cible := 0.0
var _gite := 0.0
var _vitesse := 0.0
var _convergence := 0.0
var _heure := 0.0
var _visibilite := Protocole.VISIBILITE_DEFAUT
var _soleil_hauteur := deg_to_rad(40.0)
var _soleil_azimut := PI
var _pose_connue := false
## J8 : date du début de l'exercice (s Unix, NAN : inconnue) et centre de la zone (degrés) : lune.
var _debut_unix := NAN
var _centre_lat := 46.0
var _centre_lon := -6.0
var _lune := Vector2(-1.0, 0.0)        # hauteur, azimut vrai (rad)
var _fraction_lune := 0.0
var _vent := Vector2(0.0, 3.0)         # m/s vers (e, n) : dérive des nuages
var _derive := Vector2.ZERO
var _prochaine_derive := 0.0
var _cache_ciel := {}
var _nuit := 0.0
## 0.15.1 : mer du vent, océan FFT, masque des terres (abri), pluie ; météo visuelle publiée.
var _etat_mer := EtatMer.new()
var _mer_fft := MerFFT.new()
var _abri: Abri
var _pluie: Pluie
var _materiaux_vagues: Array[ShaderMaterial] = []   # mer, écume des sillages, ressac
var _niveau_mer := ""
var _vent_vrai := Vector2.ZERO          # m/s, direction vraie d'où il vient (rad)
var _vent_connu := false
var _courant_vrai := Vector2.ZERO       # 0.15.1 : m/s, direction vraie vers où il porte (rad) ; mer (vue3d/etat_mer.gd)
var _heure_mer := NAN
var _signature_mer := PackedFloat64Array()
var _nuages := Ciel.NUAGES_DEFAUT
var _pluie_intensite := Ciel.PLUIE_DEFAUT
var _meteo_essai := Vector2(NAN, NAN)
var _brassage := 0.0                   # remous des hélices du navire joué (-1 à 1)
var _vitesse_fond := Vector2.ZERO      # m/s, vitesse fond du navire joué dans son repère (u avant, v tribord)
var _fetch := INF                      # m, fetch effectif au navire joué (abri.gd)
var _mer_annoncee := false
var _fetch_calcul := Vector3(INF, INF, INF)   # (e, n, direction) du dernier calcul du fetch

var poste := TIMONERIE
var lacet := 0.0                       # degrés, relèvement relatif du regard (> 0 sur tribord)
var site := 0.0                        # degrés (> 0 vers le haut)
var champ := CHAMP_DEFAUT
var _glisser := false
var _regards := {}                     # poste → Vector2(lacet, site) mémorisés en le quittant
## 0.15.1 : yeux au bordé des plages avant (x) et arrière (y) tirés de la coque du modèle 3D (NAN : publiés ou inconnus).
var _plages_coque := Vector2(NAN, NAN)


func _ready() -> void:
	stretch = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	_vue = SubViewport.new()
	_vue.positional_shadow_atlas_size = 0
	_vue.handle_input_locally = false
	add_child(_vue)
	_construire_scene()
	appliquer_rendu()
	_appliquer_eclairage()
	lacet = REGARD_DEFAUT[poste]
	_masque = Jumelles.creer_masque()
	add_child(_masque)
	_masque.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_mire = Jumelles.Mire.new()
	add_child(_mire)
	_mire.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_jumelles = Jumelles.new()
	_jumelles.name = "Jumelles"
	add_child(_jumelles)
	_jumelles.basculee.connect(basculer_jumelles)
	resized.connect(placer_jumelles)
	placer_jumelles()


func _construire_scene() -> void:
	_environnement = Environment.new()
	_environnement.background_mode = Environment.BG_SKY
	var ciel := Sky.new()
	_materiau_ciel = ShaderMaterial.new()
	_materiau_ciel.shader = SHADER_CIEL
	ciel.sky_material = _materiau_ciel
	_environnement.sky = ciel
	_environnement.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_environnement.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	# J8 : ACES (contraste et couleurs plus francs que Filmic), lumière ambiante du ciel modérée (FACTEUR_AMBIANT).
	_environnement.tonemap_mode = Environment.TONE_MAPPER_ACES
	_environnement.tonemap_exposure = 1.0
	_environnement.fog_enabled = true
	_environnement.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	var monde_env := WorldEnvironment.new()
	monde_env.environment = _environnement
	_vue.add_child(monde_env)

	_soleil = DirectionalLight3D.new()
	_vue.add_child(_soleil)

	_monde = Node3D.new()
	_vue.add_child(_monde)
	_decor = Node3D.new()
	_monde.add_child(_decor)
	_sillages = Sillages.new(_monde)

	_mer = MeshInstance3D.new()
	_materiau_mer = ShaderMaterial.new()
	_materiau_mer.shader = SHADER_MER
	_mer.material_override = _materiau_mer
	_mer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_vue.add_child(_mer)

	_navire = Node3D.new()
	_vue.add_child(_navire)
	_tete = Node3D.new()
	_navire.add_child(_tete)
	_camera = Camera3D.new()
	_camera.near = 0.2
	_camera.far = PORTEE_VUE
	_camera.fov = champ
	_camera.current = true
	_tete.add_child(_camera)
	_pluie = Pluie.new(_vue)
	_materiaux_vagues = [_materiau_mer, _sillages.materiau]
	_lire_meteo_essai()


# --- Données de la session -------------------------------------------------------------------------------------

## Nouvelle zone : décor reconstruit (vue3d/decor_zone.gd), feux, profondeurs de la mer (petits fonds).
func afficher_zone(zone: Protocole.Zone) -> void:
	for enfant in _decor.get_children():
		_decor.remove_child(enfant)
		enfant.queue_free()
	_feux.clear()
	_decor_zone = null
	_materiau_mer.set_shader_parameter("avec_fonds", 0.0)
	_abri = null
	_signature_mer = PackedFloat64Array()
	if zone == null:
		return
	_centre_lat = zone.centre_lat
	_centre_lon = zone.centre_lon
	_decor_zone = DecorZone.new(_decor)
	_decor_zone.construire(zone)
	_materiaux_vagues = [_materiau_mer, _sillages.materiau]
	_materiaux_vagues.append_array(_decor_zone.materiaux_ecume)
	# 0.15.1 : masque des terres pour l'abri des vagues (fetch).
	_abri = Abri.new()
	if not _abri.construire(zone.terres):
		_abri = null
	_fetch_calcul = Vector3(INF, INF, INF)
	_signature_mer = PackedFloat64Array()
	if zone.decor != null:
		for feu in zone.decor.feux:
			_ajouter_feu(feu)
	_regler_fonds(zone.bathymetrie)
	_nuit = -1.0                           # fenêtres et lampes réglées à la prochaine image


## J8 : texture des profondeurs de la mer (cotes de la grille publiée, m) pour la teinte des petits fonds.
func _regler_fonds(b: Protocole.Bathymetrie) -> void:
	if b == null or b.lignes < 2 or b.colonnes < 2 or b.cotes.size() != b.lignes * b.colonnes:
		return
	var image := Image.create(b.colonnes, b.lignes, false, Image.FORMAT_RF)
	for i in b.lignes:
		for j in b.colonnes:
			image.set_pixel(j, i, Color(b.cotes[i * b.colonnes + j], 0.0, 0.0))
	_texture_fonds = ImageTexture.create_from_image(image)
	_materiau_mer.set_shader_parameter("profondeurs", _texture_fonds)
	_materiau_mer.set_shader_parameter("origine_fonds", Vector2(b.e_min - 0.5 * b.pas, b.n_min - 0.5 * b.pas))
	_materiau_mer.set_shader_parameter("taille_fonds", Vector2(b.colonnes * b.pas, b.lignes * b.pas))
	_materiau_mer.set_shader_parameter("avec_fonds", 1.0)


## J8 : date du début de l'exercice (ISO 8601 avec fuseau, message salle) : position et phase de la lune.
func regler_debut(debut: String) -> void:
	_debut_unix = Ciel.secondes_unix(debut)


## J8 : niveau de rendu (Rendu.niveau) appliqué à la vue : anticrénelage, ombres, effets, détail de la mer et du ciel.
func appliquer_rendu() -> void:
	var r := Rendu.parametres(Rendu.niveau)
	_vue.msaa_3d = r["msaa"]
	var cascades: int = r["ombres"]
	_soleil.shadow_enabled = cascades > 0
	_soleil.directional_shadow_max_distance = float(r["distance_ombres"])
	_soleil.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL if cascades <= 1 else (
			DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if cascades == 2 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS)
	_soleil.shadow_blur = 1.5 if Rendu.niveau == Rendu.ELEVE else 1.0
	var ciel := _environnement.sky
	ciel.radiance_size = r["rayonnement"]
	ciel.process_mode = Sky.PROCESS_MODE_AUTOMATIC if Rendu.niveau == Rendu.COMPATIBILITE \
			else Sky.PROCESS_MODE_INCREMENTAL
	# Effets de Forward+ seulement sous ce moteur (Compatibility signale une erreur pour SSR ; le projet y est par
	# défaut depuis la 0.15.0 : un niveau imposé sans relance, essais compris, ne les demande pas).
	var forward := RenderingServer.get_current_rendering_method() == Rendu.METHODE_FORWARD
	_environnement.glow_enabled = r["lueur"]
	_environnement.glow_intensity = 0.35
	_environnement.glow_bloom = 0.02
	_environnement.glow_hdr_threshold = 1.2
	_environnement.ssr_enabled = r["ssr"] and forward
	_environnement.ssr_max_steps = 48
	_environnement.ssr_fade_in = 0.1
	_environnement.ssr_fade_out = 3.0
	_environnement.ssr_depth_tolerance = 0.5
	_environnement.ssao_enabled = r["ssao"] and forward
	_environnement.ssao_radius = 1.5
	_environnement.ssao_intensity = 1.2
	_materiau_mer.set_shader_parameter("nombre_vagues", int(r["vagues"]))
	_materiau_mer.set_shader_parameter("nombre_rides", int(r["vagues"]) if int(r["details_mer"]) > 1 else
			int(r["vagues"]) / 2 + 2)
	_materiau_mer.set_shader_parameter("octaves_clapot", int(r["details_mer"]))
	_materiau_ciel.set_shader_parameter("octaves_nuages", int(r["nuages"]))
	_cache_ciel.clear()
	_regler_niveau_mer()


## 0.15.1 : ressources de l'océan FFT rendues à la carte graphique à la destruction de la vue.
func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_PREDELETE and _mer_fft != null:
		_mer_fft.arreter()


## 0.15.1 : mer du niveau de rendu : maillage plus fin en Forward+, océan FFT aux niveaux standard et élevé (si le
## moteur permet le calcul sur la carte graphique), sinon vagues de Gerstner.
func _regler_niveau_mer() -> void:
	if _niveau_mer == Rendu.niveau:
		return
	_niveau_mer = Rendu.niveau
	_mer.mesh = _maillage_mer(Rendu.niveau != Rendu.COMPATIBILITE)
	_mer.extra_cull_margin = 64.0
	var fft := false
	if Rendu.niveau == Rendu.STANDARD:
		fft = _mer_fft.demarrer(FFT_STANDARD[0], FFT_STANDARD[1])
	elif Rendu.niveau == Rendu.ELEVE:
		fft = _mer_fft.demarrer(FFT_ELEVE[0], FFT_ELEVE[1])
	else:
		_mer_fft.arreter()
	if Rendu.niveau != Rendu.COMPATIBILITE and not fft:
		print("PHILEAS mer : océan FFT indisponible (%s), vagues de Gerstner" % RenderingServer.get_current_rendering_method())
	_signature_mer = PackedFloat64Array()


## Navires de l'exercice : navire joué reconstruit à l'échelle de sa description, autres navires de même.
func afficher_navires(navires: Protocole.Navires, navire_joue: String) -> void:
	_navire_joue = navire_joue
	_descriptions.clear()
	for nom: String in _autres:
		(_autres[nom] as Node3D).queue_free()
	_autres.clear()
	if navires == null:
		return
	for description in navires.liste:
		_descriptions[description.nom] = description
	_description = navires.navire(navire_joue)
	if _modele != null:
		_modele.queue_free()
		_modele = null
	if _description != null:
		_passerelle_estimee = _description.passerelle == null
		# J8 : modèle réaliste (navires3d/), vu de sa timonerie (faces intérieures, plafond, montants, ailerons) ;
		# le mobilier de la timonerie est ajouté aux cotes de la timonerie du modèle (vue3d/timonerie.gd).
		_modele = Navire3D.construire(_description, Navire3D.niveau_rendu(Rendu.niveau), _description.apparence,
				{"interieur": true})
		_navire.add_child(_modele)
		_interieur = Timonerie.new(_modele.timonerie)
		_modele.add_child(_interieur.racine)
		_interieur.regler_nuit(maxf(_nuit, 0.0))
		_plages_coque = plages_de_la_coque(passerelle_de(_description), _modele)
		_placer_tete()                      # poste et regard gardés (nouveau navire, même session)


## État publié : autres navires, gîte, vitesse, visibilité, soleil, convergence.
func recevoir_etat(etat: Protocole.Etat) -> void:
	if etat == null:
		return
	_visibilite = etat.environnement.visibilite if etat.environnement != null else Protocole.VISIBILITE_DEFAUT
	if etat.environnement != null and etat.environnement.vent != null:
		# Le vent publié vient de `direction` : les nuages vont vers l'opposé.
		var vent := etat.environnement.vent
		_vent = -Vector2(sin(vent.direction), cos(vent.direction)) * vent.vitesse * FACTEUR_VENT_NUAGES
		if _vent.length() < 3.0:
			_vent = Vector2(3.0, 0.0)
		_vent_vrai = Vector2(vent.vitesse, vent.direction)
		_vent_connu = true
	if etat.environnement != null and etat.environnement.courant != null:
		_courant_vrai = Vector2(etat.environnement.courant.vitesse, etat.environnement.courant.direction)
	# 0.15.1 : météo visuelle (nuages, pluie) publiée avec la visibilité (réglages lus par le protocole, défauts
	# NUAGES_DEFAUT et PLUIE_DEFAUT pour un serveur qui ne les publie pas).
	if etat.environnement != null:
		_nuages = clampf(etat.environnement.nuages, 0.0, 1.0)
		_pluie_intensite = clampf(etat.environnement.pluie, 0.0, 1.0)
	if not is_nan(_meteo_essai.x):
		_nuages = _meteo_essai.x
		_pluie_intensite = _meteo_essai.y
	if not is_nan(etat.soleil_hauteur):
		_soleil_hauteur = etat.soleil_hauteur
		_soleil_azimut = etat.soleil_azimut
	for navire in etat.navires:
		if navire.nom == _navire_joue:
			_gite_cible = navire.gite
			_vitesse = navire.vitesse_surface
			_convergence = navire.convergence()
			_brassage = brassage_helices(navire)
			_vitesse_fond = Vector2(navire.u, navire.v)
			if _modele != null:
				Navire3D.regler_feux(_modele, navire.feux)
				Navire3D.regler_marques(_modele, navire.marques)
			continue
		_poser_autre(navire)
		if _autres.has(navire.nom):
			Navire3D.regler_feux(_autres[navire.nom], navire.feux)
			Navire3D.regler_marques(_autres[navire.nom], navire.marques)
		var description: Protocole.DescriptionNavire = _descriptions.get(navire.nom)
		if description != null:
			_sillages.suivre(navire.nom, navire.n, navire.e, navire.cap_grille, navire.vitesse_surface, etat.heure,
					passerelle_de(description).L_OA, description.B, brassage_helices(navire))
	_appliquer_eclairage()


## Pose interpolée du navire joué et heure de simulation affichée (s).
func poser(pose: Interpolateur.Pose, heure: float) -> void:
	if pose == null:
		return
	_n = pose.n
	_e = pose.e
	_cap_grille = pose.cap_grille
	_pose_connue = true
	_regler_mire()
	if not is_nan(heure):
		_heure = heure


func nouvelle_session() -> void:
	_pose_connue = false
	for nom: String in _autres:
		(_autres[nom] as Node3D).queue_free()
	_autres.clear()
	_sillages.vider()
	_sifflets.clear()
	_sifflet_actif.clear()


## J8 : signal sonore relayé par le serveur (message son) : le feu de manœuvre du navire qui siffle s'allume pendant
## chaque son (s'il est en service), à l'arrivée du message (la lumière n'attend pas le son) ; sifflet tenu : de
## « debut » à « fin » (SIFFLET_TENU_MAX s au plus).
func recevoir_son(son: Protocole.Son) -> void:
	if son == null:
		return
	var maintenant := Time.get_ticks_msec() / 1000.0
	match son.action:
		Protocole.ACTION_MOTIF:
			var plages := []
			for plage: Array in Sons.plages(son.motif):
				plages.append([maintenant + float(plage[0]), maintenant + float(plage[1])])
			_sifflets[son.navire] = plages
		Protocole.ACTION_DEBUT:
			_sifflets[son.navire] = [[maintenant, maintenant + Protocole.SIFFLET_TENU_MAX]]
		Protocole.ACTION_FIN:
			_sifflets.erase(son.navire)
	_regler_sifflets()


## Feu de manœuvre de chaque navire selon ses plages de son en cours (début et fin de chaque son).
func _regler_sifflets() -> void:
	var maintenant := Time.get_ticks_msec() / 1000.0
	for nom: String in _sifflets.keys():
		var actif := false
		var fini := true
		for plage: Array in _sifflets[nom]:
			if maintenant < float(plage[1]):
				fini = false
				if maintenant >= float(plage[0]):
					actif = true
		if fini:
			_sifflets.erase(nom)
		_donner_sifflet(nom, actif)
	for nom: String in _sifflet_actif.keys():
		if not _sifflets.has(nom):
			_donner_sifflet(nom, false)
			_sifflet_actif.erase(nom)


func _donner_sifflet(nom: String, actif: bool) -> void:
	if _sifflet_actif.has(nom) and bool(_sifflet_actif[nom]) == actif:
		return
	_sifflet_actif[nom] = actif
	var modele := modele_navire(nom)
	if modele != null:
		Navire3D.signal_sonore(modele, actif)


## J8 : modèle 3D d'un navire de l'exercice (le navire joué ou un autre déjà posé) ; null s'il n'y en a pas.
func modele_navire(nom: String) -> ModeleNavire3D:
	if nom == _navire_joue:
		return _modele
	return _autres.get(nom) as ModeleNavire3D


# --- Regard ---------------------------------------------------------------------------------------------------

## Poste de vue : timonerie, aileron bâbord ou tribord, arrière de la passerelle. Le regard de chaque poste est
## mémorisé (relatif au navire : il tourne avec lui) : en revenant à un poste, on regarde où l'on regardait en le
## quittant ; à la première visite, la direction par défaut du poste (REGARD_DEFAUT).
func choisir_poste(nom: String) -> void:
	if not POSTES.has(nom):
		return
	_regards[poste] = Vector2(lacet, site)
	poste = nom
	var memoire: Vector2 = _regards.get(nom, Vector2(REGARD_DEFAUT[nom], SITE_DEFAUT.get(nom, 0.0)))
	lacet = memoire.x
	site = memoire.y
	_placer_tete()


## Poste suivant (sens > 0) ou précédent (sens < 0) dans l'ordre de POSTES.
func poste_suivant(sens: int) -> void:
	var indice := POSTES.find(poste)
	choisir_poste(POSTES[posmod(indice + (1 if sens > 0 else -1), POSTES.size())])


func tourner(d_lacet: float, d_site: float) -> void:
	lacet = wrapf(lacet + d_lacet, -180.0, 180.0)
	site = clampf(site + d_site, -SITE_MAX, SITE_MAX)
	_orienter_camera()


## Regard droit devant (relèvement relatif 0, site 0).
func regard_defaut() -> void:
	lacet = 0.0
	site = 0.0
	_orienter_camera()


## Champ de vision par défaut (fin des jumelles).
func champ_defaut() -> void:
	champ = CHAMP_DEFAUT
	_camera.fov = champ
	_regler_masque()


func regler_regard(relevement_relatif: float, site_regard: float) -> void:
	lacet = wrapf(relevement_relatif, -180.0, 180.0)
	site = clampf(site_regard, -SITE_MAX, SITE_MAX)
	_orienter_camera()


func zoomer(facteur: float) -> void:
	champ = clampf(champ / facteur, CHAMP_MIN, CHAMP_MAX)
	_camera.fov = champ
	_regler_masque()


## J8 : jumelles (icône) : champ des jumelles, ou retour au champ d'avant.
func basculer_jumelles() -> void:
	if champ > CHAMP_JUMELLES:
		_champ_avant_jumelles = champ
		regler_champ(CHAMP_MIN)
	else:
		regler_champ(_champ_avant_jumelles if _champ_avant_jumelles > CHAMP_JUMELLES else CHAMP_DEFAUT)


func jumelles_actives() -> bool:
	return champ <= CHAMP_JUMELLES


func _regler_masque() -> void:
	if _masque == null:
		return
	_masque.visible = jumelles_actives()
	if _masque.visible:
		(_masque.material as ShaderMaterial).set_shader_parameter("taille", size)
	if _jumelles != null:
		_jumelles.actif = jumelles_actives()
	if _mire != null:
		_mire.visible = jumelles_actives()
		_regler_mire()


## 0.15.1 : mire des jumelles : échelle (millièmes du champ vertical) et relèvement gyro de l'axe de visée (cap du
## gyro, ici le cap vrai publié — mesure parfaite jusqu'aux capteurs de J16 —, plus le relèvement relatif du regard).
func _regler_mire() -> void:
	if _mire == null or not _mire.visible:
		return
	_mire.pixels_par_millieme = size.y / maxf(deg_to_rad(champ) * 1000.0, 1e-3)
	_mire.releve = releve_jumelles()


## Relèvement gyro (degrés, 0 à 360) de l'axe de visée : cap gyro (cap vrai = cap grille + convergence) + lacet.
func releve_jumelles() -> float:
	return fposmod(rad_to_deg(_cap_grille + _convergence) + lacet, 360.0)


## Icône des jumelles : à gauche, au-dessus du plan des points de vue.
func placer_jumelles() -> void:
	if _jumelles == null:
		return
	var plan := get_node_or_null("PlanPostes") as Control
	var y := (plan.position.y if plan != null else size.y - 260.0) - Jumelles.TAILLE.y - 8.0
	_jumelles.position = Vector2(12.0, maxf(y, 40.0))
	_regler_masque()


## Position des yeux (repère navire : x avant, y tribord, hauteur au-dessus de la flottaison), selon le poste.
func position_oeil() -> Vector3:
	var p := passerelle_de(_description)
	if p == null:
		return Vector3(0.0, 0.0, 20.0)
	return position_poste(p, poste, _plages_coque)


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
			var oeil := _oeil_plage(p, avant)
			var borde_x := p.plage_avant_borde_x if avant else p.plage_arriere_borde_x
			return Vector3(oeil.x if is_nan(borde_x) else borde_x, cote * _y_plage(p, avant, plages_coque), oeil.z)
	return Vector3(p.x, 0.0, p.hauteur_oeil)


## Yeux sur la plage avant (ou arrière), dans l'axe : x et hauteur (y nul).
static func _oeil_plage(p: Protocole.Passerelle, avant: bool) -> Vector3:
	var x := p.plage_avant_x if avant else p.plage_arriere_x
	if not is_nan(x):
		return Vector3(x, 0.0, p.plage_avant_hauteur if avant else p.plage_arriere_hauteur)
	var recul := p.L_OA * (0.5 - PLAGE_ESTIMEE_RECUL)
	return Vector3(recul if avant else -recul, 0.0, p.franc_bord + HAUTEUR_YEUX)


## Distance des yeux au plan diamétral sur la plage avant (ou arrière), ≥ 0.
static func _y_plage(p: Protocole.Passerelle, avant: bool, plages_coque: Vector2) -> float:
	var publie := p.plage_avant_borde_y if avant else p.plage_arriere_borde_y
	if not is_nan(publie):
		return publie
	var coque := plages_coque.x if avant else plages_coque.y
	if not is_nan(coque):
		return coque
	return p.y_aileron * (0.6 if avant else 0.85)


## 0.15.1 : yeux au bordé des plages avant (x) et arrière (y) tirés de la coque du modèle 3D, RETRAIT_BORDE en dedans
## du livet au droit de la plage, pour celles dont les points au bordé ne sont pas publiés (NAN sinon, ou sans modèle).
static func plages_de_la_coque(p: Protocole.Passerelle, modele: ModeleNavire3D) -> Vector2:
	var resultat := Vector2(NAN, NAN)
	if p == null or modele == null or modele.coque == null:
		return resultat
	for avant: bool in [true, false]:
		if not is_nan(p.plage_avant_borde_y if avant else p.plage_arriere_borde_y):
			continue
		var x := _oeil_plage(p, avant).x
		var livet := modele.coque.demi_largeur(x, modele.coque.hauteur_pont(x) - 0.05)
		var y := maxf(livet - RETRAIT_BORDE, 0.0)
		if avant:
			resultat.x = y
		else:
			resultat.y = y
	return resultat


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


## J7 : champ de vision (degrés) borné à celui de la passerelle (jumelles à CHAMP_MIN).
func regler_champ(degres: float) -> void:
	champ = clampf(degres, CHAMP_MIN, CHAMP_MAX)
	_camera.fov = champ
	_regler_masque()


func passerelle_estimee() -> bool:
	return _passerelle_estimee


func _gui_input(event: InputEvent) -> void:
	var bouton := event as InputEventMouseButton
	if bouton != null:
		# Bouton droit ou du milieu tenu : le bouton gauche reste aux clics des incrustations.
		if bouton.button_index == MOUSE_BUTTON_RIGHT or bouton.button_index == MOUSE_BUTTON_MIDDLE:
			_glisser = bouton.pressed
			accept_event()
		elif bouton.pressed and bouton.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoomer(1.15)
			accept_event()
		elif bouton.pressed and bouton.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoomer(1.0 / 1.15)
			accept_event()
		return
	var mouvement := event as InputEventMouseMotion
	if mouvement != null and _glisser:
		var gain := SENSIBILITE_SOURIS * champ / CHAMP_DEFAUT
		tourner(-mouvement.relative.x * gain, mouvement.relative.y * gain)
		accept_event()


func _placer_tete() -> void:
	_orienter_camera()


## Regard et yeux : 0.15.1, aux plages au bordé, l'homme se penche au-dessus du pavois selon son regard (`penche`).
func _orienter_camera() -> void:
	if _tete == null:
		return
	var oeil := position_oeil() + penche(poste, lacet, site)
	_tete.position = Vector3(oeil.y, oeil.z, -oeil.x)
	_tete.rotation = Vector3(deg_to_rad(site), -deg_to_rad(lacet), 0.0)
	_regler_mire()


# --- Image -------------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	images += 1
	if not is_visible_in_tree():
		return
	_gite = lerpf(_gite, _gite_cible, 1.0 - exp(-LISSAGE_GITE * delta))
	# Origine flottante : le navire joué reste à l'origine ; le monde est déplacé (calcul en double précision).
	_monde.position = Vector3(-_e, 0.0, _n)
	_navire.basis = Repere.basis_godot(_cap_grille, 0.0, _gite)
	var decalage := Vector2(fposmod(_e, 1000.0), fposmod(-_n, 1000.0))
	# Sillages : trace du navire joué (pose interpolée) et des autres (états publiés), rubans reconstruits.
	if _description != null and _pose_connue:
		_sillages.suivre(_navire_joue, _n, _e, _cap_grille, _vitesse, _heure, passerelle_de(_description).L_OA,
				_description.B, _brassage)
	var lumiere := clampf(float(Ciel.meteo(Ciel.eclairage(_soleil_hauteur), _nuages, _pluie_intensite)["ciel"]) * 1.2
			+ 0.1, 0.1, 1.0)
	_animer_mer(decalage)
	_sillages.hs = _etat_mer.hs
	_sillages.construire(fposmod(_heure, 100000.0), lumiere)
	if _decor_zone != null:
		for m in _decor_zone.materiaux_ecume:
			m.set_shader_parameter("lumiere", lumiere)
	_animer_pluie(lumiere)
	# J8 : feux de navigation des navires (secteurs vus depuis l'œil, éclat), fenêtres de nuit, projecteurs.
	var oeil := _camera.global_position
	if _modele != null:
		Navire3D.animer(_modele, oeil, _soleil_hauteur, _visibilite)
	for nom: String in _autres:
		Navire3D.animer(_autres[nom], oeil, _soleil_hauteur, _visibilite)
	if not _sifflets.is_empty() or not _sifflet_actif.is_empty():
		_regler_sifflets()
	_animer_feux()
	_animer_lampes()
	_deriver_nuages(delta)


## Feux : allumé ou éteint selon les phases, couleur du secteur où se trouve l'œil, éclat selon l'éclairement.
func _animer_feux() -> void:
	var seuil := Feux.seuil(_soleil_hauteur)
	var oeil := _tete.global_position     # repère de la scène (origine au navire joué)
	var n_oeil := _n - oeil.z
	var e_oeil := _e + oeil.x
	for entree in _feux:
		var feu: Protocole.Feu = entree["feu"]
		var noeud: MeshInstance3D = entree["noeud"]
		var dn := feu.n - n_oeil
		var de := feu.e - e_oeil
		var distance := sqrt(dn * dn + de * de + (feu.hauteur - oeil.y) * (feu.hauteur - oeil.y))
		var allume := Feux.allume(feu.phases, _heure)
		var couleur := ""
		if allume:
			# Relèvement vrai du feu depuis l'œil : relèvement grille + convergence (ψ = ψ_g + γ, § 4.7).
			couleur = Feux.couleur_vue(feu.couleur, feu.secteurs, atan2(de, dn) + _convergence)
		var eclat := 0.0
		if not couleur.is_empty():
			eclat = Feux.eclat(Feux.eclairement(float(entree["intensite"]), distance, _visibilite), seuil)
		noeud.visible = eclat > 0.0
		if noeud.visible:
			var materiau: ShaderMaterial = entree["materiau"]
			materiau.set_shader_parameter("couleur", Feux.couleur_affichage(couleur))
			materiau.set_shader_parameter("eclat", eclat)


## Points lumineux du décor (lampadaires, feux d'obstacle) : la nuit seulement, éclat décroissant avec la distance
## jusqu'à leur portée et avec la visibilité (choix de rendu ; ce ne sont pas des feux de navigation).
func _animer_lampes() -> void:
	var nuit := clampf((-rad_to_deg(_soleil_hauteur) - 1.0) / 6.0, 0.0, 1.0)
	if absf(nuit - _nuit) > 0.01:
		_nuit = nuit
		if _decor_zone != null:
			for m in _decor_zone.materiaux_fenetres:
				m.set_shader_parameter("nuit", nuit)
		if _interieur != null:
			_interieur.regler_nuit(nuit)
	if _decor_zone == null:
		return
	var oeil := _tete.global_position
	var attenuation := Ciel.densite_brume(_visibilite)
	for lampe in _decor_zone.lampes:
		var noeud: MeshInstance3D = lampe["noeud"]
		if nuit <= 0.0:
			noeud.visible = false
			continue
		var distance := (noeud.global_position - oeil).length()
		var portee: float = lampe["portee"]
		var eclat := nuit * clampf(1.0 - distance / portee, 0.0, 1.0) * exp(-attenuation * distance)
		noeud.visible = eclat > 0.02
		if noeud.visible:
			(lampe["materiau"] as ShaderMaterial).set_shader_parameter("eclat", eclat)


## 0.15.1 : option d'essai « --meteo-essai=NUAGES,PLUIE » (captures : remplace la météo publiée).
func _lire_meteo_essai() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--meteo-essai="):
			var valeurs := a.substr(14).split(",")
			if valeurs.size() == 2 and valeurs[0].is_valid_float() and valeurs[1].is_valid_float():
				_meteo_essai = Vector2(clampf(valeurs[0].to_float(), 0.0, 1.0), clampf(valeurs[1].to_float(), 0.0, 1.0))
				_nuages = _meteo_essai.x
				_pluie_intensite = _meteo_essai.y
				print("PHILEAS météo d'essai : nuages %.2f, pluie %.2f" % [_nuages, _pluie_intensite])


## 0.15.1 : météo d'essai (essais automatiques) : nuages et pluie de 0 à 1 ; NAN : météo publiée.
func regler_meteo_essai(nuages: float, pluie: float) -> void:
	_meteo_essai = Vector2(nuages, pluie)
	if not is_nan(nuages):
		_nuages = clampf(nuages, 0.0, 1.0)
		_pluie_intensite = clampf(pluie, 0.0, 1.0)
	_appliquer_eclairage()


## 0.15.1 : couverture nuageuse et pluie affichées (essais).
func meteo_affichee() -> Vector2:
	return Vector2(_nuages, _pluie_intensite)


## 0.15.1 : état de la mer affiché (essais).
func etat_mer() -> EtatMer:
	return _etat_mer


## 0.15.1 : vrai si la mer est l'océan FFT (niveaux standard et élevé, calcul sur la carte graphique).
func mer_fft() -> bool:
	return _mer_fft.actif


## 0.15.1 : remous des hélices d'un navire (−1 à 1) pour le sillage : régime réel rapporté au régime maximal, fois la
## fraction de pas pour une hélice à pas variable (signe : sens de la poussée) ; moyenne des hélices. Affichage seul.
func brassage_helices(navire: Protocole.EtatNavire) -> float:
	var description: Protocole.DescriptionNavire = _descriptions.get(navire.nom)
	if description == null or navire.regimes.is_empty():
		return 0.0
	var maximum := description.regime_max
	if maximum <= 0.0:
		return 0.0
	var somme := 0.0
	for i in navire.regimes.size():
		var part := navire.regimes[i] / maximum
		if i < navire.pas.size() and not is_nan(navire.pas[i]):
			part = absf(part) * navire.pas[i]
		somme += part
	return clampf(somme / navire.regimes.size(), -1.0, 1.0)


## 0.15.1 : mer du vent : état de la mer suivi d'après le vent publié (temps de simulation), océan FFT avancé,
## paramètres des vagues donnés à la mer, à l'écume des sillages et au ressac.
func _animer_mer(decalage: Vector2) -> void:
	var dt := 0.0
	if not is_nan(_heure_mer):
		dt = clampf(_heure - _heure_mer, 0.0, 1.0)
	_heure_mer = _heure
	# La mer attend la position du navire joué (le fetch se mesure depuis lui) : avant, elle serait établie d'emblée
	# avec le fetch d'un autre point (origine de la zone) et ne s'en remettrait qu'en TAU_MER.
	if _vent_connu and _pose_connue:
		var direction := _vent_vrai.y - _convergence
		# Fetch effectif au navire, recalculé quand le navire a fait 200 m ou que le vent a tourné de 3°.
		if _abri == null:
			_fetch = INF
		elif Vector2(_e - _fetch_calcul.x, _n - _fetch_calcul.y).length() > 200.0 				or absf(wrapf(direction - _fetch_calcul.z, -PI, PI)) > deg_to_rad(3.0):
			_fetch = _abri.fetch_effectif(_e, _n, direction)
			_fetch_calcul = Vector3(_e, _n, direction)
		var premier := not _mer_annoncee
		var vers_courant := _courant_vrai.y - _convergence
		_etat_mer.suivre(_vent_vrai.x, direction, dt, _fetch,
				Vector2(sin(vers_courant), -cos(vers_courant)) * _courant_vrai.x)
		if premier:
			_mer_annoncee = true
			print("PHILEAS mer : force %.1f, Hs %.2f m, Tp %.1f s, λp %.0f m, fetch %s, %s ; nuages %.2f, pluie %.2f" % [
					_etat_mer.force(), _etat_mer.hs, _etat_mer.periode(), _etat_mer.longueur_pic(),
					"haute mer" if _fetch >= Abri.FETCH_LARGE * 0.5 else "%.0f m" % _fetch,
					"océan FFT" if _mer_fft.actif else "vagues de Gerstner", _nuages, _pluie_intensite])
	_mer_fft.mettre_a_jour(_etat_mer, dt)
	var temps := fposmod(_heure, 100000.0)
	var signature := PackedFloat64Array([snappedf(_etat_mer.hs, 0.002), snappedf(_etat_mer.direction, 0.002),
			snappedf(_etat_mer.vent, 0.02), 1.0 if _mer_fft.actif else 0.0, _materiaux_vagues.size(),
			snappedf(_etat_mer.facteur_longueur, 0.002)])
	var statiques := signature != _signature_mer
	_signature_mer = signature
	var coques := _coques()
	for m in _materiaux_vagues:
		m.set_shader_parameter("temps", temps)
		m.set_shader_parameter("decalage", decalage)
		m.set_shader_parameter("position_navire", Vector2(_e, _n))
		m.set_shader_parameter("coques", coques[0])
		m.set_shader_parameter("dims_coques", coques[1])
		m.set_shader_parameter("nombre_coques", coques[0].size())
		if statiques:
			_regler_vagues(m)


## Paramètres de la mer du vent qui ne changent qu'avec l'état de la mer (vagues.gdshaderinc, mer.gdshader).
func _regler_vagues(m: ShaderMaterial) -> void:
	var mer := _etat_mer
	m.set_shader_parameter("hs", mer.hs)
	m.set_shader_parameter("mer_fft", _mer_fft.actif)
	if _mer_fft.actif:
		m.set_shader_parameter("deplacements_fft", _mer_fft.deplacements)
		m.set_shader_parameter("pentes_fft", _mer_fft.pentes)
		m.set_shader_parameter("echelles_fft", _mer_fft.echelles())
		m.set_shader_parameter("cascades_fft", _mer_fft.nombre)
		m.set_shader_parameter("nombre_trains", 0)
	else:
		var trains := mer.trains_gerstner(TRAINS_COMPATIBILITE if Rendu.niveau == Rendu.COMPATIBILITE else TRAINS_FORWARD)
		while trains.size() < 12:
			trains.append(Vector4.ZERO)
		m.set_shader_parameter("trains", trains)
		m.set_shader_parameter("nombre_trains", TRAINS_COMPATIBILITE if Rendu.niveau == Rendu.COMPATIBILITE
				else TRAINS_FORWARD)
		m.set_shader_parameter("cascades_fft", 0)
	# Abri : masque des terres, sens d'où vient le vent (e, n), vent et mer établie.
	if _abri != null:
		m.set_shader_parameter("masque_terre", _abri.texture)
		m.set_shader_parameter("origine_masque", _abri.origine)
		m.set_shader_parameter("taille_masque", _abri.taille)
		m.set_shader_parameter("avec_masque", 1.0)
	else:
		m.set_shader_parameter("avec_masque", 0.0)
	m.set_shader_parameter("amont", Vector2(sin(mer.direction), cos(mer.direction)))
	m.set_shader_parameter("vent_mer", mer.vent)
	m.set_shader_parameter("hs_large", mer.hs)
	if _texture_fonds != null and m != _materiau_mer:
		m.set_shader_parameter("profondeurs", _texture_fonds)
		for nom: String in ["origine_fonds", "taille_fonds", "avec_fonds"]:
			m.set_shader_parameter(nom, _materiau_mer.get_shader_parameter(nom))
	if m == _materiau_mer:
		var force := mer.force()
		m.set_shader_parameter("longueur_pic", mer.longueur_pic())
		m.set_shader_parameter("moutons", mer.moutons_vus())
		m.set_shader_parameter("trainees", EtatMer.trainees(mer.vent))
		m.set_shader_parameter("sens_vent", mer.sens_propagation())
		# Rides : mer d'huile par calme, ridée dès la force 1, clapot complet vers la force 3, plus creusé au-delà.
		m.set_shader_parameter("rides", lerpf(0.06, 1.0, smoothstep(0.3, 3.0, force))
				* (1.0 + 1.2 * smoothstep(3.0, 8.0, force)))
		m.set_shader_parameter("rugosite_vent", 0.12 * smoothstep(3.0, 9.0, force))
		m.set_shader_parameter("detail_mer", _texture_detail_mer())
		m.set_shader_parameter("avec_detail", 1.0)


## 0.15.1 : carte de normales du clapot (bruit fractal périodique de Godot, générée une fois).
static var _detail_mer: NoiseTexture2D


static func _texture_detail_mer() -> NoiseTexture2D:
	if _detail_mer == null:
		var bruit := FastNoiseLite.new()
		bruit.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		bruit.seed = 20261029
		bruit.frequency = 0.012
		bruit.fractal_type = FastNoiseLite.FRACTAL_FBM
		bruit.fractal_octaves = 4
		_detail_mer = NoiseTexture2D.new()
		_detail_mer.width = 256
		_detail_mer.height = 256
		_detail_mer.seamless = true
		_detail_mer.as_normal_map = true
		_detail_mer.bump_strength = 8.0
		_detail_mer.generate_mipmaps = true
		_detail_mer.noise = bruit
	return _detail_mer


## Coques où la mer est aplanie : navire joué (à l'origine) et les COQUES_MAX autres navires les plus proches :
## [PackedVector4Array (x, z, cos ψ, sin ψ), PackedVector4Array (demi-longueur, demi-largeur, marge, 0)].
func _coques() -> Array:
	var centres := PackedVector4Array()
	var dims := PackedVector4Array()
	var marge := clampf(_etat_mer.hs + 4.0, 4.0, 20.0)
	if _description != null and _pose_connue:
		var p := passerelle_de(_description)
		centres.append(Vector4(0.0, 0.0, cos(_cap_grille), sin(_cap_grille)))
		dims.append(Vector4(0.5 * p.L_OA, 0.5 * _description.B, marge, 0.0))
	var proches := []
	for nom: String in _autres:
		var description: Protocole.DescriptionNavire = _descriptions.get(nom)
		if description == null:
			continue
		var noeud: Node3D = _autres[nom]
		var x := noeud.position.x - _e
		var z := noeud.position.z + _n
		proches.append([x * x + z * z, x, z, noeud.rotation.y, description])
	proches.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for i in mini(proches.size(), COQUES_MAX):
		var entree: Array = proches[i]
		var cap := -float(entree[3])
		var description: Protocole.DescriptionNavire = entree[4]
		centres.append(Vector4(entree[1], entree[2], cos(cap), sin(cap)))
		dims.append(Vector4(0.5 * passerelle_de(description).L_OA, 0.5 * description.B, marge, 0.0))
	return [centres, dims]


## 0.15.1 : pluie autour de l'œil (vent apparent : vent vrai moins la vitesse du navire), au-delà des vitres depuis
## la timonerie.
func _animer_pluie(lumiere: float) -> void:
	if _pluie == null:
		return
	_pluie.regler(_pluie_intensite, poste == TIMONERIE or poste == ARRIERE)
	if _pluie_intensite <= 0.01:
		return
	_pluie.animer(_camera.global_position, vent_apparent(), lumiere, Time.get_ticks_msec() / 1000.0)


## 0.15.1 : vent apparent au navire joué (m/s, plan de la scène X Est, Z Sud : vers où il souffle) : vent vrai publié
## (repère du monde, d'où il vient) moins la vitesse fond du navire (u, v publiés). La mer et la pluie sont dans le
## repère du monde : seule l'inclinaison des traits de pluie suit le vent apparent (elle change quand le navire vient
## au vent, fuit, ou prend de l'erre).
func vent_apparent() -> Vector2:
	var vers := _vent_vrai.y + PI - _convergence
	var vent := Vector2(sin(vers), -cos(vers)) * _vent_vrai.x
	var c := cos(_cap_grille)
	var s := sin(_cap_grille)
	# Vitesse fond : Nord = u·cos ψ − v·sin ψ, Est = u·sin ψ + v·cos ψ (ψ cap grille) ; scène (Est, −Nord).
	var nord := _vitesse_fond.x * c - _vitesse_fond.y * s
	var est := _vitesse_fond.x * s + _vitesse_fond.y * c
	return vent - Vector2(est, -nord)


## Dérive des nuages (vent publié), appliquée au ciel toutes les PERIODE_NUAGES s (la carte de rayonnement suit).
func _deriver_nuages(delta: float) -> void:
	_derive += _vent * delta
	_prochaine_derive -= delta
	if _prochaine_derive <= 0.0:
		_prochaine_derive = PERIODE_NUAGES
		# Nuages vers l'Est : X ; vers le Nord : −Z (repère Godot).
		_regler_ciel("derive", Vector2(fposmod(-_derive.x, 100000.0), fposmod(_derive.y, 100000.0)))


## Paramètre du ciel changé seulement s'il diffère (chaque changement recalcule la carte de rayonnement).
func _regler_ciel(nom: String, valeur: Variant) -> void:
	if _cache_ciel.has(nom) and _cache_ciel[nom] == valeur:
		return
	_cache_ciel[nom] = valeur
	_materiau_ciel.set_shader_parameter(nom, valeur)


## Lune (J8) : hauteur, azimut et fraction éclairée à la date de l'exercice plus l'heure de simulation affichée.
func _calculer_lune() -> void:
	if is_nan(_debut_unix):
		_lune = Vector2(-1.0, 0.0)
		_fraction_lune = 0.0
		return
	var jd := Ciel.jour_julien(_debut_unix + _heure)
	_lune = Ciel.position_lune(jd, _centre_lat, _centre_lon)
	_fraction_lune = Ciel.fraction_eclairee_lune(jd)


## Ciel, soleil (ou lune la nuit), lumière ambiante, nuages et brume selon la hauteur du soleil et la visibilité
## publiées, et la lune calculée (J8).
func _appliquer_eclairage() -> void:
	var lumiere := Ciel.meteo(Ciel.eclairage(_soleil_hauteur), _nuages, _pluie_intensite)
	var voile := float(lumiere["voile"])
	var direction := Ciel.direction_soleil(_soleil_hauteur, _soleil_azimut - _convergence)
	_calculer_lune()
	var direction_lune := Ciel.direction_soleil(_lune.x, _lune.y - _convergence)
	var clair_de_lune := Ciel.lumiere_lune(_lune.x, _fraction_lune) * (1.0 - 0.9 * voile)
	var energie_soleil := float(lumiere["soleil"])
	var nuit := clampf(-rad_to_deg(_soleil_hauteur) / 12.0, 0.0, 1.0)
	if energie_soleil > 0.001:
		_soleil.light_energy = energie_soleil
		_soleil.light_color = lumiere["couleur_soleil"]
		_soleil.visible = true
		_orienter_lumiere(direction)
	elif clair_de_lune > 0.001 and nuit > 0.5:
		# Nuit : la lumière directionnelle devient celle de la lune (bleutée, faible ; ESTIME, choix de rendu).
		_soleil.light_energy = 0.22 * clair_de_lune * nuit
		_soleil.light_color = Color(0.72, 0.8, 1.0)
		_soleil.visible = true
		_orienter_lumiere(direction_lune)
	else:
		_soleil.visible = false
	_regler_ciel("zenith", lumiere["zenith"])
	_regler_ciel("horizon", lumiere["horizon"])
	_regler_ciel("lueur", lumiere["lueur"])
	_regler_ciel("couleur_soleil", lumiere["couleur_soleil"])
	_regler_ciel("direction_soleil", direction)
	_regler_ciel("etoiles", clampf(-rad_to_deg(_soleil_hauteur) / 12.0 - 0.3, 0.0, 1.0) * (1.0 - 0.6 * clair_de_lune)
			* (1.0 - voile))
	_regler_ciel("direction_lune", direction_lune)
	# Disque de la lune : plein la nuit, pâle de jour (le ciel clair le noie), invisible sous l'horizon.
	var lune_visible := 0.0
	if _lune.x > -0.01:
		lune_visible = lerpf(0.35, 1.0, clampf(-rad_to_deg(_soleil_hauteur) / 6.0 + 0.3, 0.0, 1.0))
	_regler_ciel("lune", snappedf(lune_visible, 0.01))
	_regler_ciel("couverture", snappedf(_nuages, 0.01))
	_regler_ciel("voile", snappedf(voile, 0.01))
	_regler_ciel("couleur_voile", (lumiere["horizon"] as Color) * 0.95)
	_regler_ciel("altitude_nuages", snappedf(lerpf(1500.0, 700.0, voile), 10.0))
	# Nuages : blancs le jour, rosés au crépuscule (couleur du soleil), gris sombre la nuit (un peu de lune).
	var zenith: Color = lumiere["zenith"]
	var clair := Color(1.0, 1.0, 1.0).lerp(lumiere["couleur_soleil"], 0.35) * clampf(energie_soleil * 0.9 + 0.1, 0.0, 1.0)
	# Sous un ciel bas et couvert, les nuages restent gris même quand le soleil est haut.
	clair = clair.lerp(Color(0.62, 0.64, 0.67) * (1.0 - 0.35 * _pluie_intensite)
			* clampf(float(Ciel.eclairage(_soleil_hauteur)["soleil"]) * 0.9 + 0.1, 0.0, 1.0), voile)
	clair = clair.lerp(zenith * 2.2 + Color(0.03, 0.03, 0.04) * clair_de_lune, nuit)
	_regler_ciel("nuages_clair", clair)
	_regler_ciel("nuages_sombre", (clair * 0.58).lerp(zenith * 1.4, nuit))
	_regler_ciel("pollution", nuit)
	_environnement.ambient_light_energy = FACTEUR_AMBIANT * float(lumiere["ciel"]) + 0.1 * clair_de_lune * nuit
	_environnement.background_energy_multiplier = 1.0
	var mer: Color = lumiere["mer"]
	_materiau_mer.set_shader_parameter("couleur_profonde", mer)
	var eclairement := clampf(float(lumiere["ciel"]), 0.03, 1.0)
	_materiau_mer.set_shader_parameter("couleur_peu_profonde", Color(0.04, 0.2, 0.2) * eclairement)
	_materiau_mer.set_shader_parameter("couleur_sable", Color(0.25, 0.27, 0.2) * eclairement)
	# Brume : extinction de Koschmieder ; couleur de l'horizon, grisée par la brume épaisse.
	var densite := Ciel.densite_brume(_visibilite)
	_environnement.fog_density = densite
	var horizon: Color = lumiere["horizon"]
	var gris := Color(horizon.get_luminance(), horizon.get_luminance(), horizon.get_luminance())
	var epaisseur := clampf((5000.0 - _visibilite) / 4500.0, 0.0, 1.0)
	_environnement.fog_light_color = horizon.lerp(gris * 0.85, epaisseur)
	_environnement.fog_sky_affect = epaisseur
	_environnement.fog_light_energy = 1.0


func _orienter_lumiere(direction: Vector3) -> void:
	var haut := Vector3.UP if absf(direction.y) < 0.999 else Vector3.FORWARD
	_soleil.basis = Basis.looking_at(-direction, haut)


# --- Construction du décor -----------------------------------------------------------------------------------------

static func materiau(couleur: Color, rugosite := 0.9) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER_DECOR
	m.set_shader_parameter("couleur", couleur)
	m.set_shader_parameter("rugosite", rugosite)
	return m


## Point de la scène d'un point (n, e) à la hauteur h (m au-dessus du zéro hydrographique), repère du monde.
static func point_scene(n: float, e: float, h: float) -> Vector3:
	return Repere.position_godot(n, e, -h)


## Feu (point lumineux animé par _animer_feux) ; son support (phare, tourelle, mât) est construit par le décor.
func _ajouter_feu(feu: Protocole.Feu) -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(1.0, 1.0)
	var noeud := MeshInstance3D.new()
	noeud.mesh = quad
	var materiau_feu := ShaderMaterial.new()
	materiau_feu.shader = SHADER_FEU
	materiau_feu.set_shader_parameter("taille_px", TAILLE_FEU_PX)
	noeud.material_override = materiau_feu
	noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	noeud.position = point_scene(feu.n, feu.e, feu.hauteur)
	noeud.extra_cull_margin = 16384.0
	_decor.add_child(noeud)
	_feux.append({"feu": feu, "noeud": noeud, "materiau": materiau_feu, "intensite": Feux.intensite(feu.portee)})


func _poser_autre(etat: Protocole.EtatNavire) -> void:
	if not _autres.has(etat.nom):
		var description: Protocole.DescriptionNavire = _descriptions.get(etat.nom)
		if description == null:
			return
		var modele := Navire3D.construire(description, Navire3D.niveau_rendu(Rendu.niveau), description.apparence)
		_monde.add_child(modele)
		_autres[etat.nom] = modele
	var noeud: Node3D = _autres[etat.nom]
	noeud.transform = Repere.transform_godot(etat.n, etat.e, 0.0, etat.cap_grille, 0.0, etat.gite)


# --- Navires ---------------------------------------------------------------------------------------------------

## Passerelle d'une description ; celle du modèle 3D si le navire n'en déclare pas (Navire3D.passerelle_de : passerelle
## du navire réel de son gabarit, à l'échelle de Lpp pour une maquette) : les postes de vue tombent dans la timonerie
## et sur les plages dessinées.
static func passerelle_de(description: Protocole.DescriptionNavire) -> Protocole.Passerelle:
	if description == null:
		return null
	return Navire3D.passerelle_de(description, description.apparence)


# --- Géométrie --------------------------------------------------------------------------------------------------

## Prisme droit d'un polygone simple du plan horizontal (points (X, Z) de la scène), de `bas` à `haut` (Y) : dessus
## triangulé et parois ; null si le polygone n'est pas triangulable (vue3d/geometrie.gd).
static func prisme(contour: PackedVector2Array, bas: float, haut: float) -> ArrayMesh:
	return Geometrie.prisme(contour, bas, haut)


## Tronc de cône vertical (rayons en bas et en haut), de `bas` à `haut`.
static func cylindre(rayon_bas: float, rayon_haut: float, bas: float, haut: float, segments := 12) -> ArrayMesh:
	return Geometrie.cylindre(rayon_bas, rayon_haut, bas, haut, segments)


static func boite(x: float, z: float, y: float) -> BoxMesh:
	return Geometrie.boite(x, z, y)


static func sphere(rayon: float) -> SphereMesh:
	return Geometrie.sphere(rayon)


## Mer : disque de RAYON_MER m en anneaux de plus en plus larges (la courbure abaisse chaque sommet). 0.15.1 : les
## vagues déplacent les sommets : maillage fin près du navire (anneaux à partir de 2 m, croissance de 6 % en
## compatibilité et 192 secteurs, 4 % et 320 secteurs en Forward+) ; sommets partagés, construit une fois par finesse.
static var _maillages_mer := {}


static func _maillage_mer(fin := false) -> ArrayMesh:
	if _maillages_mer.has(fin):
		return _maillages_mer[fin]
	var secteurs := 320 if fin else 192
	var croissance := 1.04 if fin else 1.06
	var rayons := PackedFloat64Array([0.0])
	var r := 2.0
	while r < RAYON_MER:
		rayons.append(r)
		r = maxf(r * croissance, r + 1.0)
	rayons.append(RAYON_MER)
	var sommets := PackedVector3Array()
	var normales := PackedVector3Array()
	var indices := PackedInt32Array()
	sommets.append(Vector3.ZERO)
	normales.append(Vector3.UP)
	var cosinus := PackedFloat64Array()
	var sinus := PackedFloat64Array()
	for s in secteurs:
		cosinus.append(cos(TAU * s / secteurs))
		sinus.append(sin(TAU * s / secteurs))
	for k in range(1, rayons.size()):
		for s in secteurs:
			sommets.append(Vector3(rayons[k] * cosinus[s], 0.0, rayons[k] * sinus[s]))
			normales.append(Vector3.UP)
	# Anneau k (k ≥ 1) : sommets 1 + (k − 1)·secteurs + s.
	for s in secteurs:
		var s1 := (s + 1) % secteurs
		indices.append_array([0, 1 + s, 1 + s1])
	for k in range(1, rayons.size() - 1):
		var a := 1 + (k - 1) * secteurs
		var b := 1 + k * secteurs
		for s in secteurs:
			var s1 := (s + 1) % secteurs
			indices.append_array([a + s, b + s1, a + s1, a + s, b + s, b + s1])
	var tableaux := []
	tableaux.resize(Mesh.ARRAY_MAX)
	tableaux[Mesh.ARRAY_VERTEX] = sommets
	tableaux[Mesh.ARRAY_NORMAL] = normales
	tableaux[Mesh.ARRAY_INDEX] = indices
	var maillage := ArrayMesh.new()
	maillage.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, tableaux)
	_maillages_mer[fin] = maillage
	return maillage
