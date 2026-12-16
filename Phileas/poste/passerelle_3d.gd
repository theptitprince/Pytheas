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
# (etat.navires[].feux), animés à chaque image depuis l'œil. Note : docs/recherches/j8_navires_3d.md.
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
# 0.16.0 (J9a, consigne § 6 : heure d'éclairage changée par l'instructeur à tout moment) : quand le numéro du changement
# publié (etat.eclairage_changement) change, la vue passe de l'ancien soleil au nouveau en etat.eclairage_transition s
# d'horloge (hauteur et azimut interpolés, Ciel.soleil_fondu ; choix d'affichage), aussi en pause ; la lune suit l'heure
# d'éclairage (décalage publié, interpolé de même) ; feux et lampes à terre s'allument selon le soleil affiché, comme
# avant. Le premier état reçu ne déclenche aucun fondu. Fichier chargé à la demande par le poste (Phileas Vue
# seulement : Phileas Instruments n'embarque aucune 3D).
# 0.17.0 (J9b, vue panoramique ; socle/panorama.gd) : `regler_panorama(ecrans)` : écrans de vue de ce PC calculés par le
# serveur depuis la cabine dessinée ({ecran, azimut, gauche, droite, bas, haut}) ; le premier est cette fenêtre (sa
# caméra en tronc décentré, réduit à la partie de l'écran où la 3D est dessinée : vue_conning), chacun des autres une
# fenêtre native sans bordure en plein écran sur son écran (à défaut : fenêtre normale décalée) qui montre le même monde
# 3D (même World3D : une seule mer, un seul décor), caméra attachée à la même tête et tournée de son azimut. Regard lié
# (la tête tourne, chaque écran garde son décalage), point de vue commun, jumelles et molette liées (grossissement
# appliqué à tous les écrans, image continue). Incrustations (mire, masque des jumelles, plan des points de vue) sur
# la fenêtre principale seulement. Sans panorama, caméra en perspective d'ouverture horizontale tenue
# (Panorama.champ_horizontal : `champ` est son champ vertical en 16:9), quel que soit le format de la fenêtre.
# 0.29.0 : balisage du monde au contrat (vue3d/decor_balisage.gd) : bouées, balises et voyants de balisage.json aux modèles de la
# banque livrée ; ses feux sont animés ici avec ceux du message « zone » (séquence jouée telle quelle, secteurs en relèvements grille).
# 0.21.0 (J11c, décor 3D réel) : décor en tuiles du paquet de la zone (vue3d/decor_tuiles.gd : terrain du MNT texturé
# par l'orthophoto, bâtiments, amers, lointain ; niveaux selon la distance au navire joué, chargement hors de
# l'image) sous `_decor3d`, placé à −marée ; index et fichiers par le client réseau (brancher_decor3d) ou lus dans un
# dossier de paquet (charger_decor3d_local, option --decor3d=DOSSIER_DU_PAQUET) ; le décor simple n'y construit plus
# ce que les tuiles remplacent (index « remplace ») ; fenêtres et feux d'obstacle des tuiles allumés la nuit.
# 0.22.0 (J12, environnement réel) : niveau de la mer qui suit la marée au navire suivi (monde.navires[].maree, m
# au-dessus du ZH de référence ; à défaut la marée fixe de la zone, zone.maree) : tout ce qui est fixe et coté au ZH
# (terres, quais, défenses, ducs-d'Albe, bâtiments, amers, supports et feux à terre : `_decor` ; décor en tuiles) est
# posé à −marée, la mer restant à 0 ; ce qui flotte (bouées, leurs feux, ressac : `_decor_flottant`) reste à la
# surface. La marée affichée rejoint la marée publiée en douceur (constante de temps DUREE_MAREE ; la première est
# prise telle quelle) ; la teinte des petits fonds suit la hauteur d'eau (cote + marée). Brume locale : visibilité
# publiée au navire suivi (monde.navires[].visibilite, zone de l'instructeur), sinon celle de l'environnement. Lune :
# celle du serveur (monde.lune, question 90) quand elle est publiée ; calcul local (socle/ciel.gd) pour un serveur
# antérieur. Étoiles (vue3d/etoiles.gd) : catalogue réel, orienté par monde.navires[].ciel du navire suivi ; aucune étoile
# si le serveur ne le publie pas.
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
const Etoiles := preload("res://poste/vue3d/etoiles.gd")
## Paramètres du ciel que les étoiles partagent (elles sont cachées par les nuages, le voile et la lune).
const CIEL_DES_ETOILES: Array[String] = ["couverture", "derive", "octaves_nuages", "voile", "altitude_nuages",
		"direction_lune"]
const Rendu := preload("res://socle/rendu.gd")
const Geometrie := preload("res://poste/vue3d/geometrie.gd")
const DecorZone := preload("res://poste/vue3d/decor_zone.gd")
const DecorTuiles := preload("res://poste/vue3d/decor_tuiles.gd")
const DecorBalisage := preload("res://poste/vue3d/decor_balisage.gd")
const DecorObjets := preload("res://poste/vue3d/decor_objets.gd")
const DecorPortes := preload("res://poste/vue3d/decor_portes.gd")
const Sillages := preload("res://poste/vue3d/sillages.gd")
const Timonerie := preload("res://poste/vue3d/timonerie.gd")
const Jumelles := preload("res://poste/vue3d/jumelles.gd")
## Préchargé (et non par son class_name) : le poste démarre aussi sans cache des classes (projet copié, exporté).
const Navire3D := preload("res://navires3d/navire_3d.gd")
const ModeleNavire3D := preload("res://navires3d/modele_navire_3d.gd")
## 0.18.0 : modèles 3D tiers (modeles_tiers/, réglage de la cabine), nos modèles générés en secours.
const ModeleTiers := preload("res://navires3d/modele_tiers.gd")
const Sons := preload("res://poste/conning/sons.gd")
const EtatMer := preload("res://poste/vue3d/etat_mer.gd")
const MerFFT := preload("res://poste/vue3d/mer_fft.gd")
const Abri := preload("res://poste/vue3d/abri.gd")
const Pluie := preload("res://poste/vue3d/pluie.gd")
const PostesVue := preload("res://socle/postes_vue.gd")
const Panorama := preload("res://socle/panorama.gd")

## Postes de vue : constantes et géométrie des postes dans socle/postes_vue.gd (0.16.0 : partagées avec Phileas
## Instruments, qui n'embarque pas la vue 3D) ; alias gardés ici.
const TIMONERIE := PostesVue.TIMONERIE
const AILERON_BABORD := PostesVue.AILERON_BABORD
const AILERON_TRIBORD := PostesVue.AILERON_TRIBORD
const ARRIERE := PostesVue.ARRIERE
const PLAGE_AVANT_BABORD := PostesVue.PLAGE_AVANT_BABORD
const PLAGE_AVANT_TRIBORD := PostesVue.PLAGE_AVANT_TRIBORD
const PLAGE_ARRIERE_BABORD := PostesVue.PLAGE_ARRIERE_BABORD
const PLAGE_ARRIERE_TRIBORD := PostesVue.PLAGE_ARRIERE_TRIBORD
const PLAGES := PostesVue.PLAGES
const PLAGE_AVANT := PostesVue.PLAGE_AVANT
const PLAGE_ARRIERE := PostesVue.PLAGE_ARRIERE
const NOMS_COURTS := PostesVue.NOMS_COURTS
const NOMS_POSTES := PostesVue.NOMS_POSTES
const POSTES := PostesVue.POSTES
const POSTES_PROTOCOLE := PostesVue.POSTES_PROTOCOLE
const RETRAIT_BORDE := PostesVue.RETRAIT_BORDE
const PENCHE_DEHORS := PostesVue.PENCHE_DEHORS
const PENCHE_BAISSE := PostesVue.PENCHE_BAISSE
const PENCHE_DEBUT := PostesVue.PENCHE_DEBUT
const PENCHE_PLEIN := PostesVue.PENCHE_PLEIN
const PLAGE_ESTIMEE_RECUL := PostesVue.PLAGE_ESTIMEE_RECUL
const HAUTEUR_YEUX := PostesVue.HAUTEUR_YEUX
const RECUL_ARRIERE := PostesVue.RECUL_ARRIERE
const REGARD_DEFAUT := PostesVue.REGARD_DEFAUT
const SITE_DEFAUT := PostesVue.SITE_DEFAUT
const CHAMP_DEFAUT := PostesVue.CHAMP_DEFAUT
const CHAMP_MIN := PostesVue.CHAMP_MIN
const CHAMP_JUMELLES := PostesVue.CHAMP_JUMELLES
const CHAMP_MAX := PostesVue.CHAMP_MAX
const SITE_MAX := PostesVue.SITE_MAX

const PAS_REGARD := 2.0                # degrés par appui (touche tenue : répétée)
const SENSIBILITE_SOURIS := 0.15       # degrés par pixel, à champ normal
const PORTEE_VUE := 60000.0            # m : plan lointain de la caméra
const RAYON_MER := 60000.0             # m : la mer couvre au-delà de l'horizon des passerelles (< 25 km)
const LISSAGE_GITE := 4.0              # 1/s : la gîte publiée à 10 Hz est lissée pour la caméra
## 0.22.0 : constante de temps (s d'horloge) du lissage de la marée affichée vers la marée publiée (choix d'affichage).
const DUREE_MAREE := 2.0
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
## 0.17.0 : décalage des fenêtres de vue secondaires sans leur écran (px, par rang) : essais sur un PC à un écran.
const DECALAGE_FENETRE := Vector2i(48, 48)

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
var _fichiers_monde := {}              # 0.28.0 : monde.json et tuiles/index.json reçus du client (rôle → contenu)
var _decor3d: Node3D                   # 0.21.0 : décor en tuiles (vue3d/decor_tuiles.gd), hors du décor simple
var _decor_tuiles: DecorTuiles = null
var _decor_balisage: DecorBalisage = null   # 0.29.0 : balisage du monde au contrat (vue3d/decor_balisage.gd)
var _decor_portes: DecorPortes = null  # portes d'écluse fermées en maquette grise (vue3d/decor_portes.gd)
var _decor_objets: DecorObjets = null  # 0.25.0 : constructions posées sur le terrain (vue3d/decor_objets.gd)
var _clair_de_lune_decor := 0.0        # 0.25.0 : dernier clair de lune donné au décor
var _zone: Protocole.Zone = null
var _demandeur_paquet := Callable()
var _interieur: Timonerie
var _jumelles: Jumelles
var _mire: Jumelles.Mire               # 0.15.1 : mire et relèvement gyro des jumelles
var _masque: ColorRect
var _champ_avant_jumelles := CHAMP_MAX
var _texture_fonds: ImageTexture
# 0.29.0 : mer d'un monde (rôle « mer ») : index, pièces voulues (bloc de 3 × 3 autour du navire joué : chemin → entrée de
# l'index), codes reçus (chemin → 512 × 512 octets ; vide : pièce illisible, mer du large), pièce au centre du bloc.
var _index_mer := {}
var _empreinte_mer := ""               # empreinte du paquet de l'index ("" : reçu avant sa zone)
var _mer_voulues := {}
var _pieces_mer := {}
const BLOC_AUCUN := Vector2i(-1000000, -1000000)
var _bloc_mer := BLOC_AUCUN
var _soleil: DirectionalLight3D
var _etoiles: Etoiles
## Orientation du ciel publiée au navire suivi (x NAN : non publiée, aucune étoile).
var _ciel := Quaternion(NAN, NAN, NAN, NAN)
var _environnement: Environment
var _materiau_ciel: ShaderMaterial
var _feux: Array[Dictionary] = []      # {feu: Protocole.Feu, noeud, materiau, intensite}
var _autres := {}                      # nom → ModeleNavire3D (métas : interpolateur, dernier état)
## s d'horloge entre deux états publiés (réglée par le poste depuis bienvenue, comme celle du navire joué).
var periode_etats := Protocole.PERIODE_ETATS
var _modeles_tiers := false            # modèles téléchargés permis à la dernière construction des navires

var _description: Protocole.DescriptionNavire = null
var _descriptions := {}                # nom → DescriptionNavire
var _navire_joue := ""
## 0.26.0 : navire joué masqué (ETDEL : inspecter décor et trafic sans les montants). Aucun effet sur la simulation.
var navire_masque := false:
	set(valeur):
		navire_masque = valeur
		if _modele != null:
			_modele.visible = not valeur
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
## Soleil affiché (rad) : celui qui est publié, ou en cours de fondu vers lui (0.16.0).
var _soleil_hauteur := deg_to_rad(40.0)
var _soleil_azimut := PI
## 0.16.0 : fondu de l'heure d'éclairage : soleil publié (hauteur, azimut), décalage publié et affiché de l'heure
## d'éclairage sur l'heure de l'exercice (s), numéro du dernier changement vu (−1 : aucun état encore), départ du fondu
## (hauteur, azimut, décalage affichés), début (s d'horloge) et durée (s ; 0 : pas de fondu en cours).
var _soleil_cible := Vector2(deg_to_rad(40.0), PI)
var _decalage_cible := 0.0
var _decalage_affiche := 0.0
var _changement_eclairage := -1
var _fondu_depart := Vector3.ZERO
var _fondu_debut := 0.0
var _fondu_duree := 0.0
## 0.16.0 : horloge du fondu (s) ; les essais en posent une autre.
var horloge := func() -> float: return Time.get_ticks_msec() / 1000.0
var _pose_connue := false
## J8 : date du début de l'exercice (s Unix, NAN : inconnue) et centre de la zone (degrés) : lune.
var _debut_unix := NAN
var _centre_lat := 46.0
var _centre_lon := -6.0
var _lune := Vector2(-1.0, 0.0)        # hauteur, azimut vrai (rad)
var _fraction_lune := 0.0
## 0.22.0 : Lune publiée par le serveur (hauteur, azimut vrai en rad, fraction éclairée) ; x NAN : non publiée.
var _lune_publiee := Vector3(NAN, NAN, NAN)
## 0.22.0 : marée au navire suivi (m au-dessus du ZH) : publiée (cible) et affichée (lissée) ; NAN : pas encore connue.
var _maree_cible := NAN
var _maree_affichee := NAN
var _decor_flottant: Node3D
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
var champ := CHAMP_MAX                 # 0.25.0 : vue au plus large au départ (ETDEL, 05/11/2026)
var _glisser := false
var _regards := {}                     # poste → Vector2(lacet, site) mémorisés en le quittant
## 0.15.1 : yeux au bordé des plages avant (x) et arrière (y) tirés de la coque du modèle 3D (NAN : publiés ou inconnus).
var _plages_coque := Vector2(NAN, NAN)
## m : yeux de la timonerie en arrière (> 0) de la place de l'officier, réglé au poste (ETDEL, 16/12/2026).
var recul := 0.0
var _recul_defaut := 0.0               # m : officier debout derrière le pupitre (Timonerie.recul_debout)
var _fractions_penche := {}            # plage → fraction admise du penché (PostesVue.fractions_penche)
## 0.17.0 (J9b) : vue panoramique : écrans de vue de ce PC (vide : vue normale), et pour chaque écran après le premier,
## pivot (enfant de la tête, tourné de l'azimut grossi), fenêtre et caméra ; partie de la fenêtre principale où la 3D
## est dessinée (rectangle normalisé), écran principal réglé (tangentes grossies et recadrées).
var _panorama: Array[Dictionary] = []
var _pivots: Array[Node3D] = []
var _fenetres: Array[Window] = []
var _cameras: Array[Camera3D] = []
var _part := Rect2(0.0, 0.0, 1.0, 1.0)
var _ecran_principal := {}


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
	# 0.17.0 : vue panoramique : écran principal recadré quand la vue change de place (bande de vue_conning) ; fenêtres
	# secondaires montrées avec la vue.
	item_rect_changed.connect(_sur_place_changee)
	visibility_changed.connect(_montrer_fenetres)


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

	_etoiles = Etoiles.new()
	_vue.add_child(_etoiles)

	_soleil = DirectionalLight3D.new()
	_vue.add_child(_soleil)

	_monde = Node3D.new()
	_vue.add_child(_monde)
	_decor = Node3D.new()
	_monde.add_child(_decor)
	_decor3d = Node3D.new()
	_decor3d.name = "Decor3D"
	_monde.add_child(_decor3d)
	_decor_flottant = Node3D.new()              # 0.22.0 : bouées, feux des bouées, ressac (à la surface)
	_decor_flottant.name = "DecorFlottant"
	_monde.add_child(_decor_flottant)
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
	_regler_projection()
	_camera.current = true
	_tete.add_child(_camera)
	_pluie = Pluie.new(_vue)
	_materiaux_vagues = [_materiau_mer, _sillages.materiau]
	_lire_meteo_essai()
	_lire_decor_essai.call_deferred()


# --- Données de la session -------------------------------------------------------------------------------------

## Zone publiée : décor reconstruit si c'est un autre monde ; la même zone renvoyée (le serveur la renvoie avec navires
## à chaque changement de la préparation et du trafic en direct, § 9.4) garde le sien : pas d'à-coup de la vue.
func afficher_zone(zone: Protocole.Zone) -> void:
	if zone != null and _zone != null and zone.nom == _zone.nom and zone.complete == _zone.complete \
			and _empreinte(zone) == _empreinte(_zone):
		_zone = zone                           # marée fixe de l'exercice à jour (repli de regler_maree)
		return
	_construire_zone(zone)


static func _empreinte(zone: Protocole.Zone) -> String:
	return zone.paquet.empreinte if zone.paquet != null else ""


## Nouvelle zone : décor reconstruit (vue3d/decor_zone.gd), feux, profondeurs de la mer (petits fonds).
func _construire_zone(zone: Protocole.Zone) -> void:
	# 0.29.0 : mer d'un monde gardée pour son paquet (index reçu avant la zone : brancher_decor3d), bloc refait.
	if zone != null and not _index_mer.is_empty():
		if _empreinte_mer.is_empty():
			_empreinte_mer = _empreinte(zone)
		elif _empreinte(zone) != _empreinte_mer:
			_index_mer = {}
			_mer_voulues = {}
			_pieces_mer = {}
	_bloc_mer = BLOC_AUCUN
	for racine: Node3D in [_decor, _decor_flottant]:
		for enfant in racine.get_children():
			racine.remove_child(enfant)
			enfant.queue_free()
	_feux.clear()
	_decor_zone = null
	_materiau_mer.set_shader_parameter("avec_fonds", 0.0)
	_abri = null
	_signature_mer = PackedFloat64Array()
	if _decor_balisage != null and (zone == null or (_zone != null and _zone.nom != zone.nom)):
		_decor_balisage.vider()                    # 0.29.0 : autre zone, autre balisage
	if _decor_portes != null and (zone == null or (_zone != null and _zone.nom != zone.nom)):
		_decor_portes.vider()
	if zone == null:
		_zone = null
		if _decor_tuiles != null:
			_decor_tuiles.vider()
		if _decor_objets != null:
			_decor_objets.vider()
		return
	if _zone != null and _zone.nom != zone.nom:
		if _decor_tuiles != null:
			_decor_tuiles.vider()                  # 0.21.0 : autre zone, autre décor en tuiles
		if _decor_objets != null:
			_decor_objets.vider()
	_zone = zone
	_centre_lat = zone.centre_lat
	_centre_lon = zone.centre_lon
	_decor_zone = DecorZone.new(_decor)
	_decor_zone.parent_flottant = _decor_flottant
	if is_nan(_maree_cible):
		_maree_cible = zone.maree                  # 0.22.0 : marée fixe de la zone, en attendant la marée publiée
	if _decor_tuiles != null and not _decor_tuiles.index.is_empty():
		_decor_tuiles.regler_maree(maree_affichee())
		_decor_zone.remplace = _decor_tuiles.remplaces()
		_decor_zone.sous_tuile = _decor_tuiles.sous_tuile
		_decor_zone.emprises_scene = _decor_tuiles.emprises_scene()
	if _attend_carte_complete(zone):
		_decor_zone.remplace.append("terres")
	if not zone.du_monde():                    # 0.28.0 : zone du monde : tout le décor est dans les tuiles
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
	_appliquer_maree(true)                 # 0.22.0 : décor fixe à −marée, matériaux neufs des petits fonds


## 0.23.0 : message allégé d'une grande zone (la carte complète du paquet suit) : pas de relief de ses terres simplifiées,
## dont le maillage en pente, sur des centaines de kilomètres de côte, gèlerait la vue plusieurs minutes pour rien.
static func _attend_carte_complete(zone: Protocole.Zone) -> bool:
	if zone.complete or zone.paquet == null:
		return false
	for fichier: Protocole.FichierPaquet in zone.paquet.fichiers:
		if fichier.role == Protocole.ROLE_FICHIER_AFFICHAGE:
			return true
	return false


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


# --- Décor 3D en tuiles (0.21.0, J11c) ---------------------------------------------------------------------------

## Branche le décor en tuiles sur le client réseau (spécification J11c § 4) : index et fichiers du paquet reçus par
## signaux, fichiers demandés par demander_fichier_paquet ; index déjà reçu (index_decor3d du client) repris.
func brancher_decor3d(client: Object) -> void:
	if client.has_signal("index_paquet_recu") and not client.index_paquet_recu.is_connected(recevoir_index_paquet):
		client.index_paquet_recu.connect(recevoir_index_paquet)
	if client.has_signal("fichier_paquet_recu") and not client.fichier_paquet_recu.is_connected(recevoir_fichier_paquet):
		client.fichier_paquet_recu.connect(recevoir_fichier_paquet)
	if client.has_method("demander_fichier_paquet"):
		_demandeur_paquet = Callable(client, "demander_fichier_paquet")
	if "index_decor3d" in client and typeof(client.index_decor3d) == TYPE_DICTIONARY \
			and not (client.index_decor3d as Dictionary).is_empty():
		recevoir_index_paquet("decor3d", client.index_decor3d)
	if "index_objets3d" in client and typeof(client.index_objets3d) == TYPE_DICTIONARY \
			and not (client.index_objets3d as Dictionary).is_empty():
		recevoir_index_paquet("objets3d", client.index_objets3d)
	if "index_paquet" in client:               # 0.28.0 : monde.json et index des tuiles reçus avant le branchement
		for role: String in ["monde", "tuiles", "balisage", "banque", "mer", "plans_eau"]:
			if (client.index_paquet as Dictionary).has(role):
				recevoir_index_paquet(role, client.index_paquet[role])


## Index du paquet reçu : rôle « decor3d » (decor3d/index.json) : décor en tuiles (re)chargé, décor simple reconstruit ;
## rôle « objets3d » (objets3d/index.json, 0.25.0) : constructions posées sur le terrain.
func recevoir_index_paquet(role: String, donnees: Dictionary) -> void:
	if role == "decor3d":
		_charger_index_decor(donnees, "")
	elif role == "objets3d":
		_charger_index_objets(donnees, "")
	elif role == "mer":
		_charger_mer(donnees)
	elif role in ["monde", "tuiles", "balisage", "banque", "plans_eau"]:   # 0.28.0 : monde ; 0.29.0 : balisage, banque, portes
		_fichiers_monde[role] = donnees
		if _fichiers_monde.has("monde") and _fichiers_monde.has("plans_eau"):
			charger_portes(_fichiers_monde["monde"], _fichiers_monde["plans_eau"])
			_fichiers_monde.erase("plans_eau")
		if _fichiers_monde.has("monde") and _fichiers_monde.has("tuiles"):
			charger_monde(_fichiers_monde["monde"], _fichiers_monde["tuiles"])
			_fichiers_monde.erase("tuiles")
		if _fichiers_monde.has("monde") and _fichiers_monde.has("balisage") and _fichiers_monde.has("banque"):
			charger_balisage(_fichiers_monde["monde"], _fichiers_monde["balisage"], _fichiers_monde["banque"])
			_fichiers_monde.erase("balisage")


## Fichier du paquet reçu ou lu sur ce PC (chemin du paquet, chemin local intact).
func recevoir_fichier_paquet(chemin: String, local: String) -> void:
	if _decor_tuiles != null and (chemin.begins_with("decor3d/") or chemin.begins_with("tuiles/") or chemin.begins_with("remarquables/")):
		_decor_tuiles.recevoir_fichier(chemin, local)
	elif _decor_objets != null and chemin.begins_with("objets3d/"):
		_decor_objets.recevoir_fichier(chemin, local)
	elif _decor_balisage != null and chemin.begins_with("banque/"):
		_decor_balisage.recevoir_fichier(chemin, local)
	elif _mer_voulues.has(chemin):
		var n: int = _index_mer["cellules"]
		var octets := FileAccess.get_file_as_bytes(local).decompress(n * n, FileAccess.COMPRESSION_DEFLATE)
		_pieces_mer[chemin] = octets if octets.size() == n * n else PackedByteArray()
		_construire_mer()


# --- Mer d'un monde (0.29.0) -------------------------------------------------------------------------------------

## Index de la mer du monde (carte/mer/index.json, PROTOCOLE_RESEAU.md) : masque terre-mer et cote des fonds au pas de
## 25 m, en pièces de 12,8 km demandées autour du navire joué. Règle 4 (on joue le vrai) : ces cotes ne servent qu'à
## dessiner la mer vue par les fenêtres (abri des vagues et teinte des fonds) ; aucun instrument, aucune carte, aucun
## texte de cabine ne les lit ni ne les montre. Règle 2 : l'abri est un rendu, sans physique.
func _charger_mer(index: Dictionary) -> void:
	for cle: String in ["format", "cellules", "pas_m", "taille_m", "cote_origine", "pas_cote"]:
		if not Protocole.est_nombre(index.get(cle)):
			push_warning("PHILEAS mer du monde : index illisible (%s)" % cle)
			return
	if int(index["format"]) != 1 or typeof(index.get("pieces")) != TYPE_ARRAY or float(index["pas_cote"]) <= 0.0 \
			or int(index["cellules"]) * float(index["pas_m"]) != float(index["taille_m"]):
		push_warning("PHILEAS mer du monde : index illisible")
		return
	_index_mer = index
	_empreinte_mer = _empreinte(_zone) if _zone != null else ""
	_mer_voulues = {}
	_pieces_mer = {}
	_bloc_mer = BLOC_AUCUN


## Bloc de 3 × 3 pièces autour de la pièce du navire joué : demandé quand le navire change de pièce. Rayon : l'abri local
## des shaders remonte le vent sur 3 km et le fetch au navire est borné à une pièce (vue3d/abri.gd) ; le bloc garantit
## 12,8 km autour du navire.
func _suivre_mer() -> void:
	if _index_mer.is_empty() or not _pose_connue or not _demandeur_paquet.is_valid():
		return
	var taille: float = _index_mer["taille_m"]
	var centre := Vector2i(floori(_e / taille), floori(_n / taille))
	if centre == _bloc_mer:
		return
	_bloc_mer = centre
	_mer_voulues = {}
	for p: Variant in _index_mer["pieces"]:
		if typeof(p) == TYPE_DICTIONARY and absi(roundi(float(p["x"]) / taille) - centre.x) <= 1 \
				and absi(roundi(float(p["y"]) / taille) - centre.y) <= 1:
			_mer_voulues[str(p["chemin"])] = p
	for chemin: String in _pieces_mer.keys():
		if not _mer_voulues.has(chemin):
			_pieces_mer.erase(chemin)
	for chemin: String in _mer_voulues:
		if not _pieces_mer.has(chemin):
			_demandeur_paquet.call(chemin, str(_mer_voulues[chemin].get("sha256", "")), int(_mer_voulues[chemin].get("taille", 0)))
	_construire_mer()


## Masque de l'abri et fonds des shaders tirés du bloc, une fois toutes ses pièces reçues (hors du monde : code 255).
func _construire_mer() -> void:
	if _mer_voulues.is_empty():
		return                                 # navire hors du monde : mer du large
	for chemin: String in _mer_voulues:
		if not _pieces_mer.has(chemin):
			return
	var debut := Time.get_ticks_usec()
	var n: int = _index_mer["cellules"]
	var taille: float = _index_mer["taille_m"]
	var image := Image.create(3 * n, 3 * n, false, Image.FORMAT_R8)
	image.fill(Color8(255, 0, 0))
	for chemin: String in _mer_voulues:
		var octets: PackedByteArray = _pieces_mer[chemin]
		if octets.is_empty():
			continue
		var p: Dictionary = _mer_voulues[chemin]
		var piece := Image.create_from_data(n, n, false, Image.FORMAT_R8, octets)
		image.blit_rect(piece, Rect2i(0, 0, n, n), Vector2i((roundi(float(p["x"]) / taille) - _bloc_mer.x + 1) * n,
				(roundi(float(p["y"]) / taille) - _bloc_mer.y + 1) * n))   # lignes du Sud vers le Nord, comme l'image
	if _abri == null or not _abri.mer:
		# Premier bloc : la mer, établie jusque-là avec le fetch de la haute mer, l'est de nouveau d'emblée (etat_mer.gd)
		# avec son fetch ; une pièce qui n'arrive pas laisse la mer du large.
		_etat_mer = EtatMer.new()
		_mer_annoncee = false
	_abri = Abri.new()
	_abri.construire_mer(image, Vector2(_bloc_mer - Vector2i.ONE) * taille, float(_index_mer["pas_m"]),
			float(_index_mer["cote_origine"]), float(_index_mer["pas_cote"]), taille)
	_abri.regler_maree(maree_affichee())
	_fetch_calcul = Vector3(INF, INF, INF)
	_signature_mer = PackedFloat64Array()
	print("PHILEAS mer du monde : bloc %s, %d pièces, %.1f ms" % [str(_bloc_mer), _mer_voulues.size(),
			(Time.get_ticks_usec() - debut) / 1000.0])


## Décor en tuiles lu dans un dossier de paquet de ce PC (essais, captures, mesures), avec ses constructions s'il en a ; faux si
## l'index du décor manque.
func charger_decor3d_local(dossier_paquet: String) -> bool:
	var objets: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier_paquet.path_join("objets3d/index.json")))
	if typeof(objets) == TYPE_DICTIONARY:
		_charger_index_objets(objets, dossier_paquet)
	var texte := FileAccess.get_file_as_string(dossier_paquet.path_join("decor3d/index.json"))
	var donnees: Variant = JSON.parse_string(texte)
	if typeof(donnees) != TYPE_DICTIONARY:
		return false
	return _charger_index_decor(donnees, dossier_paquet)


func _charger_index_objets(donnees: Dictionary, dossier: String) -> bool:
	if _decor_objets == null:
		_decor_objets = DecorObjets.new(_decor3d)
	_decor_objets.demandeur = _demandeur_paquet
	if _zone != null:
		_decor_objets.maree = maree_affichee()
	_decor_objets.nuit = maxf(_nuit, 0.0)
	_decor_objets.clair_de_lune = _clair_de_lune_decor
	return _decor_objets.charger_index(donnees, dossier)


## Constructions posées (essais) : null tant qu'aucun index n'est chargé.
func decor_objets() -> DecorObjets:
	return _decor_objets


func _charger_index_decor(donnees: Dictionary, dossier: String) -> bool:
	if _decor_tuiles == null:
		_decor_tuiles = DecorTuiles.new(_decor3d)
	_decor_tuiles.demandeur = _demandeur_paquet
	_decor_tuiles.clair_de_lune = _clair_de_lune_decor
	if _zone != null:
		_decor_tuiles.maree = maree_affichee()
	if not _decor_tuiles.charger_index(donnees, dossier):
		return false
	if _zone != null:
		_construire_zone(_zone)                    # décor simple sans ce que les tuiles remplacent
	return true


## 0.28.0 : monde au contrat (docs/30_monde.md § 7.12.1) : monde.json et tuiles/index.json déjà lus ; `dossier` : dossier
## local du monde, sinon ses fichiers sont demandés au client réseau. La position du navire est alors celle du plan du
## monde (Lambert Manche), la marée reste comptée au-dessus du ZH (les tuiles, cotées au niveau moyen, sont posées à
## −(marée + zh) par decor_tuiles.gd).
func charger_monde(donnees_monde: Dictionary, index_tuiles: Dictionary, dossier := "") -> bool:
	if _decor_tuiles == null:
		_decor_tuiles = DecorTuiles.new(_decor3d)
	_decor_tuiles.demandeur = _demandeur_paquet
	_decor_tuiles.maree = maree_affichee()
	return _decor_tuiles.charger_monde(donnees_monde, index_tuiles, dossier)


## Monde au contrat lu dans un dossier de ce PC ; faux s'il est illisible.
func charger_monde_local(dossier: String) -> bool:
	var donnees: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("monde.json")))
	if typeof(donnees) != TYPE_DICTIONARY:
		return false
	var chemin_index := str((donnees as Dictionary).get("tuiles", {}).get("index", "tuiles/index.json"))
	var tuiles: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join(chemin_index)))
	var balisage: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("balisage.json")))
	var banque: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("banque/catalogue.json")))
	if typeof(balisage) == TYPE_DICTIONARY and typeof(banque) == TYPE_DICTIONARY:
		charger_balisage(donnees, balisage, banque, dossier)
	var plans: Variant = JSON.parse_string(FileAccess.get_file_as_string(dossier.path_join("plans_eau.json")))
	if typeof(plans) == TYPE_DICTIONARY:
		charger_portes(donnees, plans)
	return typeof(tuiles) == TYPE_DICTIONARY and charger_monde(donnees, tuiles, dossier)


## 0.29.0 : balisage du monde au contrat (balisage.json et banque/catalogue.json déjà lus) : modèles de la banque et feux, ceux-ci
## animés avec ceux du message « zone » (_animer_feux). `dossier` : dossier local du monde, sinon les modèles sont demandés au client.
func charger_balisage(donnees_monde: Dictionary, balisage: Dictionary, catalogue: Dictionary, dossier := "") -> bool:
	if _decor_balisage == null:
		_decor_balisage = DecorBalisage.new(_decor3d)
		_decor_balisage.creer_feu = _point_lumineux
	_decor_balisage.demandeur = _demandeur_paquet
	_decor_balisage.maree = maree_affichee()
	_decor_balisage.zh = float(donnees_monde.get("niveaux", {}).get("zh", 0.0))
	return _decor_balisage.charger(balisage, catalogue, dossier)


## Portes d'écluse du monde (plans_eau.json déjà lu) : pavé gris des portes visibles en cabine, montré quand le serveur la
## donne fermée (regler_portes_fermees).
func charger_portes(donnees_monde: Dictionary, plans_eau: Dictionary) -> void:
	if _decor_portes == null:
		_decor_portes = DecorPortes.new(_decor3d)
		_decor_portes.creer_feu = _point_lumineux
	_decor_portes.maree = maree_affichee()
	_decor_portes.zh = float(donnees_monde.get("niveaux", {}).get("zh", 0.0))
	print("PHILEAS vue 3D : %d porte(s) d'écluse visible(s) en cabine" % _decor_portes.charger(plans_eau))


## Id des portes d'écluse fermées visibles en cabine (`monde.portes_fermees` du serveur).
func regler_portes_fermees(ids: Array) -> void:
	if _decor_portes != null:
		_decor_portes.regler_fermees(ids)


## Balisage du monde (essais) : null tant qu'aucun n'est chargé.
func decor_balisage() -> DecorBalisage:
	return _decor_balisage


## Décor en tuiles (essais) : null tant qu'aucun index n'est chargé.
func decor_tuiles() -> DecorTuiles:
	return _decor_tuiles


## J8 : date du début de l'exercice (ISO 8601 avec fuseau, message salle) : position et phase de la lune.
func regler_debut(debut: String) -> void:
	_debut_unix = Ciel.secondes_unix(debut)


## J8 : niveau de rendu (Rendu.niveau) appliqué à la vue : anticrénelage, ombres, effets, détail de la mer et du ciel.
func appliquer_rendu() -> void:
	var r := Rendu.parametres(Rendu.niveau)
	_vue.msaa_3d = r["msaa"]
	for fenetre in _fenetres:
		fenetre.msaa_3d = r["msaa"]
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
	_regler_ciel("octaves_nuages", int(r["nuages"]))
	_cache_ciel.clear()
	_regler_niveau_mer()


## 0.15.1 : ressources de l'océan FFT rendues à la carte graphique à la destruction de la vue.
func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_PREDELETE:
		ModeleTiers.oublier()           # gabarits gardés hors de l'arbre : navires reçus et consoles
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


## Navires de l'exercice, mis à jour en place (§ 9.4 : le serveur renvoie ce message à chaque changement du trafic en
## direct) : un navire de même nom et de même modèle garde son nœud (navire joué : timonerie, poste et regard compris),
## repeint si sa livrée a changé ; les autres sont reconstruits, les absents libérés ; les nouveaux autres navires sont
## construits au premier état (_poser_autre).
func afficher_navires(navires: Protocole.Navires, navire_joue: String) -> void:
	_descriptions.clear()
	if navires != null:
		for description in navires.liste:
			_descriptions[description.nom] = description
	# Modèles téléchargés permis ou non (poste.choisir_modeles_tiers, qui rappelle cette fonction) : tout est refait.
	var refaire := Rendu.modeles_tiers_permis() != _modeles_tiers
	_modeles_tiers = Rendu.modeles_tiers_permis()
	for nom: String in _autres.keys():
		if refaire or nom == navire_joue or not _garder(_autres[nom], _descriptions.get(nom)):
			(_autres[nom] as Node3D).queue_free()
			_autres.erase(nom)
		if not _descriptions.has(nom):
			_sillages.oublier(nom)              # navire retiré : son sillage resterait figé à sa dernière place
	_description = _descriptions.get(navire_joue)
	if _modele != null and (refaire or navire_joue != _navire_joue or not _garder(_modele, _description)):
		_modele.queue_free()
		_modele = null
		_interieur = null
	_navire_joue = navire_joue
	if _description == null or _modele != null:
		return
	_passerelle_estimee = _description.passerelle == null
	# J8 : modèle réaliste (navires3d/), vu de sa timonerie (faces intérieures, plafond, montants, ailerons) ;
	# le mobilier de la timonerie est ajouté aux cotes de la timonerie du modèle (vue3d/timonerie.gd).
	# 0.18.0 : modèle tiers s'il est installé et permis (passerelle de Phileas posée dessus), sinon le nôtre ;
	# livrée nommée publiée.
	_modele = ModeleTiers.construire_navire(_description, Navire3D.niveau_rendu(Rendu.niveau),
			_description.apparence, {"interieur": true})
	_modele.visible = not navire_masque
	_navire.add_child(_modele)
	_interieur = Timonerie.new(_modele.timonerie)
	_modele.add_child(_interieur.racine)
	_interieur.regler_nuit(maxf(_nuit, 0.0))
	_recul_defaut = _interieur.recul_debout(passerelle_de(_description).x)
	regler_recul(recul)
	_plages_coque = plages_de_la_coque(passerelle_de(_description), _modele)
	_fractions_penche = PostesVue.fractions_penche(passerelle_de(_description), _modele, _plages_coque)
	_placer_tete()                      # poste et regard gardés (nouveau navire, même session)


## Vrai si le modèle d'un navire redécrit reste : même modèle physique, même niveau de rendu ; repeint en place si sa
## livrée a changé (Navire3D.repeindre : nœud, pose, feux, marques et timonerie gardés).
static func _garder(modele: ModeleNavire3D, description: Protocole.DescriptionNavire) -> bool:
	if description == null or description.modele != modele.description.modele \
			or modele.niveau_rendu != Navire3D.niveau_rendu(Rendu.niveau):
		return false
	if description.livree != modele.description.livree:
		Navire3D.repeindre(modele, description)
	return true


## État publié : autres navires, gîte, vitesse, visibilité, soleil, convergence.
func recevoir_etat(etat: Protocole.Etat) -> void:
	if etat == null:
		return
	_visibilite = etat.environnement.visibilite if etat.environnement != null else Protocole.VISIBILITE_DEFAUT
	# 0.22.0 : Lune publiée par le serveur (NAN : serveur antérieur, calcul local).
	_lune_publiee = Vector3(etat.lune_hauteur, etat.lune_azimut, etat.lune_fraction)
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
	recevoir_eclairage(etat)
	for navire in etat.navires:
		if navire.nom == _navire_joue:
			_gite_cible = navire.gite
			_vitesse = navire.vitesse_surface
			_convergence = navire.convergence()
			_ciel = navire.ciel
			_brassage = brassage_helices(navire)
			_vitesse_fond = Vector2(navire.u, navire.v)
			# 0.22.0 : marée au navire suivi (sinon marée fixe de la zone) ; brume locale d'une zone de l'instructeur.
			regler_maree(navire.maree if is_finite(navire.maree) else (_zone.maree if _zone != null else NAN))
			if is_finite(navire.visibilite):
				_visibilite = navire.visibilite
			if _modele != null:
				Navire3D.regler_feux(_modele, navire.feux)
				Navire3D.regler_marques(_modele, navire.marques)
			continue
		_poser_autre(navire, etat)
		if _autres.has(navire.nom):
			Navire3D.regler_feux(_autres[navire.nom], navire.feux)
			Navire3D.regler_marques(_autres[navire.nom], navire.marques)
	_appliquer_eclairage()


## 0.16.0 : soleil et heure d'éclairage publiés ; un nouveau changement de l'heure d'éclairage par l'instructeur (numéro
## publié) part en fondu du soleil affiché vers le soleil publié, en eclairage_transition s d'horloge.
func recevoir_eclairage(etat: Protocole.Etat) -> void:
	var maintenant: float = horloge.call()
	if _changement_eclairage >= 0 and etat.eclairage_changement != _changement_eclairage \
			and etat.eclairage_transition > 0.0:
		_fondu_depart = Vector3(_soleil_hauteur, _soleil_azimut, _decalage_affiche)
		_fondu_debut = maintenant
		_fondu_duree = etat.eclairage_transition
	_changement_eclairage = etat.eclairage_changement
	if not is_nan(etat.soleil_hauteur) and not is_nan(etat.soleil_azimut):
		_soleil_cible = Vector2(etat.soleil_hauteur, etat.soleil_azimut)
	if is_finite(etat.eclairage_decalage):
		_decalage_cible = etat.eclairage_decalage
	avancer_fondu(maintenant)


## 0.16.0 : soleil et décalage affichés à l'instant `maintenant` (s d'horloge) : publiés, ou interpolés pendant le fondu ;
## vrai si un fondu est en cours.
func avancer_fondu(maintenant: float) -> bool:
	var fraction := 1.0
	if _fondu_duree > 0.0:
		fraction = clampf((maintenant - _fondu_debut) / _fondu_duree, 0.0, 1.0)
	if fraction >= 1.0:
		_fondu_duree = 0.0
		_soleil_hauteur = _soleil_cible.x
		_soleil_azimut = _soleil_cible.y
		_decalage_affiche = _decalage_cible
		return false
	var soleil := Ciel.soleil_fondu(Vector2(_fondu_depart.x, _fondu_depart.y), _soleil_cible, fraction)
	_soleil_hauteur = soleil.x
	_soleil_azimut = soleil.y
	_decalage_affiche = lerpf(_fondu_depart.z, _decalage_cible, smoothstep(0.0, 1.0, fraction))
	return true


## 0.16.0 : soleil affiché (hauteur, azimut vrai ; rad).
func soleil_affiche() -> Vector2:
	return Vector2(_soleil_hauteur, _soleil_azimut)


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
	champ = CHAMP_MAX
	_regler_projection()
	_regler_masque()


## Recul réglé, borné à la timonerie du navire (Timonerie.limites_recul).
func regler_recul(metres: float) -> void:
	var limites := Vector2.ZERO if _interieur == null else _interieur.limites_recul(passerelle_de(_description).x)
	recul = snappedf(clampf(metres, limites.x - _recul_defaut, limites.y - _recul_defaut), 0.01)
	_placer_tete()


func regler_regard(relevement_relatif: float, site_regard: float) -> void:
	lacet = wrapf(relevement_relatif, -180.0, 180.0)
	site = clampf(site_regard, -SITE_MAX, SITE_MAX)
	_orienter_camera()


func zoomer(facteur: float) -> void:
	champ = clampf(champ / facteur, CHAMP_MIN, CHAMP_MAX)
	_regler_projection()
	_regler_masque()


## J8 : jumelles (icône) : champ des jumelles, ou retour au champ d'avant.
func basculer_jumelles() -> void:
	if champ > CHAMP_JUMELLES:
		_champ_avant_jumelles = champ
		regler_champ(CHAMP_MIN)
	else:
		regler_champ(_champ_avant_jumelles if _champ_avant_jumelles > CHAMP_JUMELLES else CHAMP_MAX)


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


## 0.15.1 : mire des jumelles : échelle (millièmes) et relèvement gyro de l'axe de visée (cap du
## gyro, ici le cap vrai publié — mesure parfaite jusqu'aux capteurs de J16 —, plus le relèvement relatif du regard).
func _regler_mire() -> void:
	if _mire == null or not _mire.visible:
		return
	# Largeur de la vue en tangentes ; au centre de l'écran, un millième vaut un millième de tangente (au second ordre
	# près).
	var largeur := 2.0 * tan(deg_to_rad(Panorama.champ_horizontal(champ)) * 0.5)
	if not _ecran_principal.is_empty():
		largeur = float(_ecran_principal["droite"]) - float(_ecran_principal["gauche"])
	_mire.pixels_par_millieme = size.x / maxf(largeur * 1000.0, 1e-3)
	_mire.releve = releve_jumelles()


## Relèvement gyro (degrés, 0 à 360) de l'axe de visée : cap gyro (cap vrai = cap grille + convergence) + lacet.
## 0.17.0 : en vue panoramique, l'axe de visée est le centre de la fenêtre principale (azimut de son écran, grossi).
func releve_jumelles() -> float:
	var axe := 0.0
	if not _ecran_principal.is_empty():
		axe = rad_to_deg(Panorama.azimut_centre(_ecran_principal))
	return fposmod(rad_to_deg(_cap_grille + _convergence) + lacet + axe, 360.0)


## Icône des jumelles : à gauche, au-dessus du plan des points de vue.
func placer_jumelles() -> void:
	if _jumelles == null:
		return
	var plan := get_node_or_null("PlanPostes") as Control
	var y := (plan.position.y if plan != null else size.y - 260.0) - Jumelles.TAILLE.y - 8.0
	_jumelles.position = Vector2(12.0, maxf(y, 40.0))
	if y < 40.0 and plan != null:            # image en bande : pas la place au-dessus du plan, à côté
		_jumelles.position = Vector2(plan.position.x + plan.size.x + 12.0, size.y - Jumelles.TAILLE.y - 12.0)
	_regler_masque()


## Position des yeux (repère navire : x avant, y tribord, hauteur au-dessus de la flottaison), selon le poste.
func position_oeil() -> Vector3:
	var p := passerelle_de(_description)
	if p == null:
		return Vector3(0.0, 0.0, 20.0)
	return PostesVue.position_poste(p, poste, _plages_coque, _recul_defaut + recul)


## 0.16.0 : géométrie des postes de vue (socle/postes_vue.gd).
static func position_poste(p: Protocole.Passerelle, nom: String, plages_coque := Vector2(NAN, NAN)) -> Vector3:
	return PostesVue.position_poste(p, nom, plages_coque)


static func _oeil_plage(p: Protocole.Passerelle, avant: bool) -> Vector3:
	return PostesVue.oeil_plage(p, avant)


static func penche(nom: String, lacet_regard: float, site_regard: float, retrait := RETRAIT_BORDE) -> Vector3:
	return PostesVue.penche(nom, lacet_regard, site_regard, retrait)


static func poste_du_protocole(nom: String) -> String:
	return PostesVue.poste_du_protocole(nom)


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


## J7 : champ de vision (degrés) borné à celui de la passerelle (jumelles à CHAMP_MIN).
func regler_champ(degres: float) -> void:
	champ = clampf(degres, CHAMP_MIN, CHAMP_MAX)
	_regler_projection()
	_regler_masque()


func passerelle_estimee() -> bool:
	return _passerelle_estimee


func _gui_input(event: InputEvent) -> void:
	if _traiter_souris(event):
		accept_event()


## Souris sur la vue (fenêtre principale ou, 0.17.0, fenêtre de vue secondaire) : vrai si l'événement est pris.
func _traiter_souris(event: InputEvent) -> bool:
	var bouton := event as InputEventMouseButton
	if bouton != null:
		# Bouton droit ou du milieu tenu : le bouton gauche reste aux clics des incrustations.
		if bouton.button_index == MOUSE_BUTTON_RIGHT or bouton.button_index == MOUSE_BUTTON_MIDDLE:
			_glisser = bouton.pressed
			return true
		elif bouton.pressed and bouton.button_index == MOUSE_BUTTON_WHEEL_UP:
			zoomer(1.15)
			return true
		elif bouton.pressed and bouton.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			zoomer(1.0 / 1.15)
			return true
		return false
	var mouvement := event as InputEventMouseMotion
	if mouvement != null and _glisser:
		var gain := SENSIBILITE_SOURIS * champ / CHAMP_DEFAUT
		tourner(-mouvement.relative.x * gain, mouvement.relative.y * gain)
		return true
	return false


func _placer_tete() -> void:
	_orienter_camera()


## Regard et yeux : 0.15.1, aux plages au bordé, l'homme se penche au-dessus du pavois selon son regard (`penche`).
func _orienter_camera() -> void:
	if _tete == null:
		return
	var oeil := position_oeil() + penche(poste, lacet, site) * float(_fractions_penche.get(poste, 1.0))
	_tete.position = Vector3(oeil.y, oeil.z, -oeil.x)
	_tete.rotation = Vector3(deg_to_rad(site), -deg_to_rad(lacet), 0.0)
	_regler_mire()
	_synchroniser_panorama()


# --- Vue panoramique (0.17.0, J9b ; socle/panorama.gd) -----------------------------------------------------------

## Écrans de vue de ce PC ({ecran, azimut (rad), gauche, droite, bas, haut (tangentes)}, poste/arguments.gd) : le
## premier est cette fenêtre, chacun des autres une fenêtre de vue secondaire ouverte sur l'écran `ecran` du PC. Un
## tableau vide revient à la vue normale (caméra en perspective). Écrans mal formés ignorés.
func regler_panorama(ecrans: Array) -> void:
	_fermer_fenetres()
	_panorama.clear()
	for e: Variant in ecrans:
		if e is Dictionary and _ecran_valide(e):
			_panorama.append((e as Dictionary).duplicate())
	if _panorama.is_empty():
		_ecran_principal = {}
		_camera.projection = Camera3D.PROJECTION_PERSPECTIVE
		_camera.frustum_offset = Vector2.ZERO
		_camera.rotation = Vector3.ZERO
		_regler_projection()
		_regler_mire()
		return
	for rang in range(1, _panorama.size()):
		_ouvrir_fenetre(rang)
	_part = part_de_la_fenetre()
	_regler_projection()
	_montrer_fenetres()
	print("PHILEAS vue panoramique : %d écran(s) de vue sur ce PC (%s)" % [_panorama.size(), ", ".join(
			_panorama.map(func(e: Dictionary) -> String: return "écran %d à %+.1f°" % [int(e["ecran"]),
					rad_to_deg(float(e["azimut"]))]))])


## Vrai en vue panoramique.
func panorama_actif() -> bool:
	return not _panorama.is_empty()


## Grossissement en vigueur (1 : géométrie de la cabine ; jumelles : ≈ 5,9).
func grossissement() -> float:
	return Panorama.grossissement(champ, CHAMP_DEFAUT)


## Caméras de la vue, dans l'ordre des écrans (la principale d'abord).
func cameras_vue() -> Array[Camera3D]:
	var resultat: Array[Camera3D] = [_camera]
	resultat.append_array(_cameras)
	return resultat


## Fenêtres de vue secondaires (dans l'ordre des écrans après le premier).
func fenetres_vue() -> Array[Window]:
	return _fenetres.duplicate()


## Écran de vue réglé (grossi, et recadré pour la fenêtre principale) de rang `rang` ({} hors panorama).
func ecran_regle(rang: int) -> Dictionary:
	if rang < 0 or rang >= _panorama.size():
		return {}
	if rang == 0:
		return _ecran_principal.duplicate()
	return Panorama.grossir(_panorama[rang], grossissement())


## Partie de sa fenêtre où cette vue est dessinée (rectangle normalisé, y vers le bas ; la fenêtre entière si la vue
## la déborde, cas des essais sans écran).
func part_de_la_fenetre() -> Rect2:
	var fenetre := get_viewport()
	if fenetre == null or not is_inside_tree():
		return Rect2(0.0, 0.0, 1.0, 1.0)
	var visible_rect := fenetre.get_visible_rect()
	var place := get_global_rect().intersection(visible_rect)
	if visible_rect.size.x <= 0.0 or visible_rect.size.y <= 0.0 or place.size.x <= 0.0 or place.size.y <= 0.0:
		return Rect2(0.0, 0.0, 1.0, 1.0)
	return Rect2((place.position - visible_rect.position) / visible_rect.size, place.size / visible_rect.size)


## Images des fenêtres de vue (la principale, `image_principale`, déjà écrite dans `chemin`) : FICHIER_2.png… pour
## les fenêtres secondaires, et FICHIER_assemble.png, les écrans côte à côte de bâbord à tribord. Appelée par la
## capture du poste (--capture) après le dessin de l'image : toutes les fenêtres montrent la même image du monde.
func capturer_panorama(chemin: String, image_principale: Image) -> void:
	if _fenetres.is_empty():
		return
	var base := chemin.get_basename()
	var images := {0: image_principale}
	for k in _fenetres.size():
		var image := _fenetres[k].get_texture().get_image()
		images[k + 1] = image
		var fichier := "%s_%d.png" % [base, k + 2]
		var erreur := image.save_png(fichier)
		print("PHILEAS capture %s : %s (%d × %d)" % ["écrite" if erreur == OK else "non écrite (erreur %d)" % erreur,
				fichier, image.get_width(), image.get_height()])
	var ordre: Array = range(_panorama.size())
	ordre.sort_custom(func(a: int, b: int) -> bool:
		return float(_panorama[a]["azimut"]) < float(_panorama[b]["azimut"]))
	var assemble := Panorama.assembler(ordre.map(func(rang: int) -> Image: return images[rang]))
	var fichier_assemble := base + "_assemble.png"
	var erreur_assemble := assemble.save_png(fichier_assemble)
	print("PHILEAS capture %s : %s (%d × %d)" % ["écrite" if erreur_assemble == OK else "non écrite (erreur %d)"
			% erreur_assemble, fichier_assemble, assemble.get_width(), assemble.get_height()])


static func _ecran_valide(e: Dictionary) -> bool:
	for cle: String in ["azimut", "gauche", "droite", "bas", "haut"]:
		if not e.has(cle) or not is_finite(float(e[cle])):
			return false
	return float(e["gauche"]) < float(e["droite"]) and float(e["bas"]) < float(e["haut"])


## Projection des caméras : vue normale, perspective d'ouverture horizontale tenue ; vue panoramique, chaque écran grossi
## (champ → grossissement) en tronc décentré, l'écran principal recadré sur la partie 3D de sa fenêtre.
func _regler_projection() -> void:
	if _panorama.is_empty():
		_camera.keep_aspect = Camera3D.KEEP_WIDTH
		_camera.fov = Panorama.champ_horizontal(champ)
		return
	# Panorama : pas de dézoom au-delà de la géométrie de la cabine (k >= 1), sinon les bords vus à plus de 90° font un tronc
	# invalide (diagnostic du 27/11/2026) ; le champ lui-même est borné, la molette ne s'accumule pas.
	champ = minf(champ, CHAMP_DEFAUT)
	var k := grossissement()
	_ecran_principal = Panorama.recadrer(Panorama.grossir(_panorama[0], k), _part)
	Panorama.regler_camera(_camera, _ecran_principal, Panorama.format_de(size))
	for rang in range(1, _panorama.size()):
		var e := Panorama.grossir(_panorama[rang], k)
		_pivots[rang - 1].rotation = Vector3(0.0, -float(e["azimut"]), 0.0)
		Panorama.regler_projection(_cameras[rang - 1], e, Panorama.format_de(Vector2(_fenetres[rang - 1].size)))
	_synchroniser_panorama()
	_regler_mire()


## Fenêtre de vue secondaire du rang `rang` : même monde 3D, caméra posée à chaque image sur son pivot (enfant de la
## tête) ; plein écran sans bordure sur son écran, ou, faute de cet écran (ou fenêtre principale en fenêtre), fenêtre
## de la taille de la principale, décalée.
func _ouvrir_fenetre(rang: int) -> void:
	var e: Dictionary = _panorama[rang]
	var pivot := Node3D.new()
	pivot.name = "PivotVue%d" % (rang + 1)
	_tete.add_child(pivot)
	_pivots.append(pivot)
	var fenetre := Window.new()
	fenetre.visible = false                 # avant force_native (refusé sur une fenêtre affichée)
	fenetre.name = "FenetreVue%d" % (rang + 1)
	fenetre.title = "Phileas — vue %d" % (rang + 1)
	if DisplayServer.get_name() != "headless":
		fenetre.force_native = true
	fenetre.borderless = true
	fenetre.unfocusable = true              # le clavier reste à la fenêtre principale
	fenetre.transient = false
	fenetre.world_3d = _vue.find_world_3d()  # même monde : une seule mer, un seul décor
	fenetre.positional_shadow_atlas_size = 0
	fenetre.msaa_3d = _vue.msaa_3d
	var camera := Camera3D.new()
	camera.near = _camera.near
	camera.far = _camera.far
	fenetre.add_child(camera)
	camera.current = true
	var principale := get_window()
	var ecran := int(e.get("ecran", -1))
	var plein_ecran := principale != null and principale.mode in [Window.MODE_FULLSCREEN,
			Window.MODE_EXCLUSIVE_FULLSCREEN]
	if ecran >= 0 and ecran < DisplayServer.get_screen_count() and plein_ecran:
		fenetre.initial_position = Window.WINDOW_INITIAL_POSITION_CENTER_OTHER_SCREEN
		fenetre.current_screen = ecran
		fenetre.mode = Window.MODE_FULLSCREEN
	else:
		var taille := principale.size if principale != null else Vector2i(1600, 900)
		fenetre.size = taille
		fenetre.initial_position = Window.WINDOW_INITIAL_POSITION_ABSOLUTE
		if ecran >= 0 and ecran < DisplayServer.get_screen_count():
			fenetre.position = DisplayServer.screen_get_position(ecran) + DECALAGE_FENETRE * rang
		else:
			fenetre.position = (principale.position if principale != null else Vector2i.ZERO) + DECALAGE_FENETRE * rang
	fenetre.window_input.connect(func(evenement: InputEvent) -> void: _traiter_souris(evenement))
	fenetre.size_changed.connect(_regler_projection)
	fenetre.close_requested.connect(func() -> void:
		get_tree().root.propagate_notification(NOTIFICATION_WM_CLOSE_REQUEST))
	add_child(fenetre)
	_fenetres.append(fenetre)
	_cameras.append(camera)


func _fermer_fenetres() -> void:
	for fenetre in _fenetres:
		fenetre.queue_free()
	for pivot in _pivots:
		pivot.queue_free()
	_fenetres.clear()
	_cameras.clear()
	_pivots.clear()


## Fenêtres secondaires montrées avec la vue (tout-en-un : carte 2D ou passerelle 3D).
func _montrer_fenetres() -> void:
	var montrer := is_visible_in_tree()
	for fenetre in _fenetres:
		if fenetre.visible != montrer:
			fenetre.visible = montrer
		# Synchronisation verticale de la fenêtre principale (coupée par --mesure-ips) : sinon une fenêtre secondaire
		# synchronisée cadencerait toute la boucle.
		var id := fenetre.get_window_id()
		if montrer and id != DisplayServer.INVALID_WINDOW_ID and id != DisplayServer.MAIN_WINDOW_ID:
			DisplayServer.window_set_vsync_mode(DisplayServer.window_get_vsync_mode(), id)


## La vue a changé de place ou de taille (bande de vue_conning, fenêtre) : écran principal recadré, format des troncs.
func _sur_place_changee() -> void:
	if _panorama.is_empty():
		return
	_part = part_de_la_fenetre()
	_regler_projection()


## Caméras des fenêtres secondaires posées sur leur pivot (même œil, même regard, décalage de leur écran).
func _synchroniser_panorama() -> void:
	for k in _cameras.size():
		if _pivots[k].is_inside_tree() and _cameras[k].is_inside_tree():
			_cameras[k].global_transform = _pivots[k].global_transform


# --- Image -------------------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	images += 1
	if not is_visible_in_tree():
		return
	_poser_trafic()
	_gite = lerpf(_gite, _gite_cible, 1.0 - exp(-LISSAGE_GITE * delta))
	if _fondu_duree > 0.0:
		avancer_fondu(horloge.call())          # 0.16.0 : fondu de l'heure d'éclairage, à chaque image
		_appliquer_eclairage()
	# Origine flottante : le navire joué reste à l'origine ; le monde est déplacé (calcul en double précision).
	_monde.position = Vector3(-_e, 0.0, _n)
	_avancer_maree(delta)
	if _decor_tuiles != null:
		_decor_tuiles.mettre_a_jour(_n, _e, horloge.call())
	if _decor_objets != null:
		_decor_objets.mettre_a_jour(_n, _e, horloge.call())
	if _decor_balisage != null:
		_decor_balisage.mettre_a_jour(_n, _e)
	if _decor_portes != null:
		_decor_portes.mettre_a_jour(_n, _e)
	_navire.basis = Repere.basis_godot(_cap_grille, 0.0, _gite)
	var decalage := Vector2(fposmod(_e, 1000.0), fposmod(-_n, 1000.0))
	# Sillages : trace du navire joué et des autres (poses interpolées), rubans reconstruits.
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
	_animer_feux()
	_animer_lampes()
	_deriver_nuages(delta)
	_synchroniser_panorama()


## Feux : allumé ou éteint selon les phases, couleur du secteur où se trouve l'œil, éclat selon l'éclairement.
func _animer_feux() -> void:
	var seuil := Feux.seuil(_soleil_hauteur)
	var oeil := _tete.global_position     # repère de la scène (origine au navire joué)
	var n_oeil := _n - oeil.z
	var e_oeil := _e + oeil.x
	var tous: Array = _feux + (_decor_balisage.feux if _decor_balisage != null else []) + (_decor_portes.feux if _decor_portes != null else [])
	for entree in tous:
		var feu: Protocole.Feu = entree["feu"]
		var noeud: MeshInstance3D = entree["noeud"]
		# 0.29.0 : feu de balisage.json : séquence jouée telle quelle, secteur en relèvements grille, distance prise à son nœud.
		var du_monde: bool = entree.has("sequence")
		if du_monde and not noeud.is_inside_tree():
			continue                           # le modèle de son support n'est pas encore lu
		var dn := feu.n - n_oeil
		var de := feu.e - e_oeil
		# 0.22.0 : un feu fixe est coté au ZH (à −marée dans la scène) ; un feu de bouée flotte.
		var hauteur := feu.hauteur - (0.0 if not feu.balise.is_empty() or is_nan(_maree_affichee) else _maree_affichee)
		var distance := sqrt(dn * dn + de * de + (hauteur - oeil.y) * (hauteur - oeil.y))
		var allume := Feux.allume(feu.phases, _heure)
		if du_monde:
			distance = (noeud.global_position - oeil).length()
			allume = Feux.allume_sequence(entree["sequence"], _heure)
		allume = allume and Feux.balisage_allume(entree.get("exhibition"), _soleil_hauteur)   # éteint le jour (décision ETDEL 17/11/2026)
		var couleur := ""
		if allume:
			# Relèvement vrai du feu depuis l'œil : relèvement grille + convergence (ψ = ψ_g + γ, § 4.7).
			couleur = Feux.couleur_vue(feu.couleur, feu.secteurs, atan2(de, dn) + (0.0 if du_monde else _convergence))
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
		if _decor_tuiles != null:
			_decor_tuiles.nuit = nuit
			for m in _decor_tuiles.materiaux_fenetres:
				m.set_shader_parameter("nuit", nuit)
		if _decor_objets != null:
			_decor_objets.regler_nuit(nuit)
		ModeleTiers.regler_nuit(nuit)
		if _interieur != null:
			_interieur.regler_nuit(nuit)
	var toutes: Array[Dictionary] = []
	if _decor_zone != null:
		toutes.append_array(_decor_zone.lampes)
	if _decor_tuiles != null:
		toutes.append_array(_decor_tuiles.lampes)
	if toutes.is_empty():
		return
	var oeil := _tete.global_position
	var attenuation := Ciel.densite_brume(_visibilite)
	for lampe in toutes:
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


## 0.21.0 : option « --decor3d=DOSSIER_DU_PAQUET » (essais, mesures) : décor en tuiles lu sur ce PC ; « --monde=DOSSIER » :
## monde au contrat.
func _lire_decor_essai() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--decor3d="):
			var dossier := a.substr(10)
			print("PHILEAS décor 3D lu dans %s : %s" % [dossier, "oui" if charger_decor3d_local(dossier) else "non"])
		elif a.begins_with("--monde="):            # 0.28.0 : monde au contrat lu sur ce PC
			print("PHILEAS monde lu dans %s : %s" % [a.substr(8), "oui" if charger_monde_local(a.substr(8)) else "non"])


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
	_suivre_mer()
	if _vent_connu and _pose_connue:
		var direction := _vent_vrai.y - _convergence
		# Fetch effectif au navire, recalculé quand le navire a fait 200 m, que le vent a tourné de 3° ou (mer d'un
		# monde) que la marée a couvert ou découvert des mailles.
		if _abri == null:
			_fetch = INF
		elif _abri.regler_maree(maree_affichee()) or Vector2(_e - _fetch_calcul.x, _n - _fetch_calcul.y).length() > 200.0 				or absf(wrapf(direction - _fetch_calcul.z, -PI, PI)) > deg_to_rad(3.0):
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
	m.set_shader_parameter("codes_fonds", Vector2(1.0, 0.0))
	if _abri != null and _abri.mer:
		# 0.29.0 : mer d'un monde : les codes du bloc (vue3d/abri.gd) font le masque et les fonds (vagues.gdshaderinc) ;
		# hors du bloc, eau profonde (la grille publiée au pas de 5 120 m n'est plus lue).
		m.set_shader_parameter("profondeurs", _abri.texture)
		m.set_shader_parameter("origine_fonds", _abri.origine)
		m.set_shader_parameter("taille_fonds", _abri.taille)
		m.set_shader_parameter("avec_fonds", 1.0)
		m.set_shader_parameter("codes_fonds", Vector2(255.0 * _abri.pas_cote, _abri.cote_origine - _abri.pas_cote))
		m.set_shader_parameter("avec_masque", 2.0)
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
	if nom in CIEL_DES_ETOILES:
		_etoiles.materiau.set_shader_parameter(nom, valeur)


# --- Marée (0.22.0) ---------------------------------------------------------------------------------------------

## Marée publiée au navire suivi (m au-dessus du ZH de référence) : la marée affichée la rejoint en douceur ; la
## première valeur connue est prise telle quelle.
func regler_maree(hauteur: float) -> void:
	if not is_finite(hauteur):
		return
	_maree_cible = hauteur
	if is_nan(_maree_affichee):
		_maree_affichee = hauteur
		_appliquer_maree()
		print("PHILEAS vue 3D : marée au navire %.2f m au-dessus du ZH" % hauteur)


## Marée affichée (m au-dessus du ZH) ; 0 tant qu'aucune n'est connue.
func maree_affichee() -> float:
	return _maree_affichee if is_finite(_maree_affichee) else (_maree_cible if is_finite(_maree_cible) else 0.0)


## Marée affichée rapprochée de la marée publiée (lissage exponentiel de constante DUREE_MAREE s d'horloge).
func _avancer_maree(delta: float) -> void:
	if not is_finite(_maree_cible):
		return
	if is_nan(_maree_affichee):
		_maree_affichee = _maree_cible
	elif absf(_maree_affichee - _maree_cible) > 1e-4:
		_maree_affichee = lerpf(_maree_affichee, _maree_cible, 1.0 - exp(-delta / DUREE_MAREE))
	else:
		_maree_affichee = _maree_cible
	_appliquer_maree()


## Décor fixe à −marée (décor simple et décor en tuiles), petits fonds à la hauteur d'eau.
func _appliquer_maree(forcer := false) -> void:
	var hauteur := maree_affichee()
	if absf(_decor.position.y + hauteur) < 1e-5 and not forcer:
		return
	_decor.position.y = -hauteur
	if _decor_tuiles != null:
		_decor_tuiles.regler_maree(hauteur)
	if _decor_objets != null:
		_decor_objets.regler_maree(hauteur)
	if _decor_balisage != null:
		_decor_balisage.regler_maree(hauteur)
	if _decor_portes != null:
		_decor_portes.regler_maree(hauteur)
	for m in _materiaux_vagues:
		m.set_shader_parameter("maree_fonds", hauteur)


## Lune (J8) : hauteur, azimut et fraction éclairée à la date de l'exercice plus l'heure de simulation affichée.
func _calculer_lune() -> void:
	if is_finite(_lune_publiee.x) and is_finite(_lune_publiee.y):
		_lune = Vector2(_lune_publiee.x, _lune_publiee.y)       # 0.22.0 : Lune du serveur
		_fraction_lune = _lune_publiee.z if is_finite(_lune_publiee.z) else 0.0
		return
	if is_nan(_debut_unix):
		_lune = Vector2(-1.0, 0.0)
		_fraction_lune = 0.0
		return
	var jd := Ciel.jour_julien(_debut_unix + _heure + _decalage_affiche)      # 0.16.0 : heure d'éclairage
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
	# 0.25.0 : scènes et constructions n'ont pas la lumière du moteur : la lune leur est donnée à part.
	if absf(clair_de_lune - _clair_de_lune_decor) > 0.005:
		_clair_de_lune_decor = clair_de_lune
		if _decor_tuiles != null:
			_decor_tuiles.regler_lune(clair_de_lune)
		if _decor_objets != null:
			_decor_objets.regler_lune(clair_de_lune)
	var energie_soleil := float(lumiere["soleil"])
	var nuit := clampf(-rad_to_deg(_soleil_hauteur) / 12.0, 0.0, 1.0)
	# 0.25.0 : ciel, horizon et mer s'éclaircissent au clair de lune (ESTIME, à juger à l'écran) ; une nuit sans lune reste noire.
	var lune_nuit := clair_de_lune * nuit
	lumiere["zenith"] = (lumiere["zenith"] as Color) + Color(0.012, 0.02, 0.05) * lune_nuit
	lumiere["horizon"] = (lumiere["horizon"] as Color) + Color(0.05, 0.065, 0.1) * lune_nuit
	lumiere["lueur"] = (lumiere["lueur"] as Color) + Color(0.05, 0.065, 0.1) * lune_nuit
	lumiere["mer"] = (lumiere["mer"] as Color) + Color(0.01, 0.018, 0.03) * lune_nuit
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
	# Étoiles : clarté du ciel, clair de lune et brume épaisse (qui cache le ciel comme fog_sky_affect) ; le voile et les
	# nuages sont dans leur shader.
	_etoiles.visible = is_finite(_ciel.x) and _soleil_hauteur < 0.0
	if _etoiles.visible:
		_etoiles.materiau.set_shader_parameter("orientation", Etoiles.orientation(_ciel, _convergence))
		_etoiles.materiau.set_shader_parameter("etoiles", clampf(-rad_to_deg(_soleil_hauteur) / 12.0 - 0.3, 0.0, 1.0)
				* (1.0 - 0.6 * clair_de_lune) * (1.0 - epaisseur))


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
	var noeud := _point_lumineux()
	var materiau_feu: ShaderMaterial = noeud.material_override
	noeud.position = point_scene(feu.n, feu.e, feu.hauteur)
	# 0.22.0 : feu d'une bouée à la surface (flotte avec la marée), feu fixe coté au ZH avec le décor.
	(_decor if feu.balise.is_empty() else _decor_flottant).add_child(noeud)
	_feux.append({"feu": feu, "noeud": noeud, "materiau": materiau_feu, "intensite": Feux.intensite(feu.portee)})


## Point lumineux d'un feu, éteint : celui des feux du message « zone » et du balisage du monde (vue3d/decor_balisage.gd).
static func _point_lumineux() -> MeshInstance3D:
	var quad := QuadMesh.new()
	quad.size = Vector2(1.0, 1.0)
	var noeud := MeshInstance3D.new()
	noeud.mesh = quad
	var materiau_feu := ShaderMaterial.new()
	materiau_feu.shader = SHADER_FEU
	materiau_feu.set_shader_parameter("taille_px", TAILLE_FEU_PX)
	noeud.material_override = materiau_feu
	noeud.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	noeud.extra_cull_margin = 16384.0
	noeud.visible = false
	return noeud


## Trafic : état reçu ajouté à l'interpolateur du navire (même retard que le navire joué, _poser_trafic) ; le modèle
## est créé au premier état.
func _poser_autre(etat: Protocole.EtatNavire, message: Protocole.Etat) -> void:
	if not _autres.has(etat.nom):
		var description: Protocole.DescriptionNavire = _descriptions.get(etat.nom)
		if description == null:
			return
		var modele := ModeleTiers.construire_navire(description, Navire3D.niveau_rendu(Rendu.niveau),
				description.apparence)
		_monde.add_child(modele)
		_autres[etat.nom] = modele
	var noeud: Node3D = _autres[etat.nom]
	if not noeud.has_meta("interpolateur"):
		noeud.set_meta("interpolateur", Interpolateur.new())   # meurt avec le nœud
	var interpolateur: Interpolateur = noeud.get_meta("interpolateur")
	interpolateur.periode_etats = periode_etats
	interpolateur.ajouter(etat, message.heure, message.pause, message.acceleration, Time.get_ticks_usec() / 1e6)
	noeud.set_meta("etat", etat)    # dernier état : pilonnement, tangage, gîte, vitesse, hélices


## Trafic, à chaque image : pose interpolée (position, cap) ; 0.18.0 : tangage et pilonnement illustratifs d'un PNJ
## (0 pour un navire de cabine), pris au dernier état reçu, d = −pilonnement. Sillages sur la pose et l'heure affichées.
func _poser_trafic() -> void:
	var horloge_s := Time.get_ticks_usec() / 1e6
	for nom: String in _autres:
		var noeud: Node3D = _autres[nom]
		var interpolateur: Interpolateur = noeud.get_meta("interpolateur")
		var pose := interpolateur.pose(horloge_s)
		var etat: Protocole.EtatNavire = noeud.get_meta("etat")
		noeud.transform = Repere.transform_godot(pose.n, pose.e, -etat.pilonnement, pose.cap_grille, etat.tangage,
				etat.gite)
		var description: Protocole.DescriptionNavire = _descriptions.get(nom)
		if description != null:
			_sillages.suivre(nom, pose.n, pose.e, pose.cap_grille, etat.vitesse_surface,
					interpolateur.heure_affichee(), passerelle_de(description).L_OA, description.B,
					brassage_helices(etat))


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
