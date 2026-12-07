# ETDEL © 2026 — Phileas Radar : écran radar à la manière du Sperry BridgeMaster E (rôle de fenêtre radar, J20)
#
# Client radar (docs/20_instruments.md § 6.3, docs/50_postes.md § 11.4) : la vidéo brute du serveur arrive en UDP
# (video_radar.gd) ; tout le traitement d'affichage est fait ici, sur la carte graphique : image polaire traitée
# (traite.gdshader : STC, FTC, AUTO, gain, 8 niveaux) et instant du dernier écho de chaque case (trainees.gdshader),
# retraitées ligne par ligne au fil des rayons reçus, puis PPI rond (ppi.gdshader). Émission, échelle et impulsion
# partent au serveur (message radar, avec port_video : le --port-radar de la fenêtre, où le serveur envoie la vidéo du
# radar propre à cette fenêtre), jamais réglées ici. ARPA (arpa.gd) sur la vidéo reçue : acquisition manuelle,
# poursuite, vecteurs T ou R, fiche cible, alarmes CPA/TCPA, LOST TARGET et TRACKS FULL, locales à la fenêtre (UG ch. 5,
# 7, 8 et 13).
# Aspect d'après les images d'ETDEL (docs/references_visuelles/radar_sperry_bridgemaster_e_ecran.png et
# radar_sperry_bridgemaster_e_pcbme.jpg) et la note docs/recherches/radar_bridgemaster_e.md (Sperry BridgeMaster E User
# Guide 65800010A-6, « UG ») ; rien n'est recopié d'une figure de la notice, sans logo. Disposition dessinée dans un
# repère de référence LARGEUR_REF × HAUTEUR_REF (proportions de l'écran du PCBME), mise à l'échelle et centrée.
# Commande à la souris comme la boule et les deux touches (UG 2.6–2.11) : clic gauche choisir ou basculer, clic droit
# liste ou annuler ; barre (GAIN, RAIN, SEA) : clic sur le libellé, déplacement horizontal de la souris ou molette, clic
# pour valider ; EBL et VRM : clic sur la valeur, la ligne ou le cercle suit le curseur dans le PPI, clic pour valider,
# ou saisis et tirés directement dans le PPI ; HL tenu : ligne de foi et synthétiques masqués (UG 3.9).
# Mesures seules (règle 4) : HDG du gyro ; vitesse selon le mode choisi, NAV (SOG et COG du GPS), LOG-W (loch) ou
# MANUAL, avec SET AND DRIFT saisi en mode eau (UG ch. 4) ; flux instruments et NMEA de la cabine ; instrument absent :
# tirets. Interswitch TX A (X) / TX B (S), TUNE et AFC/MAN envoyés au serveur (UG 3.3–3.5, 3.16). Cap en haut :
# gisements relatifs, relèvements vrais par le gyro ; nord en haut (gyro exigé) : chaque rayon est tourné du cap porté
# par le rayon.
# Alarmes (UG ch. 13) : buzzer tant qu'une alarme n'est pas acquittée, si BUZZER est sur ON (menu d'alarme au clic droit
# sur la case d'alarme, avec les alarmes acquittées) ; bip de la cabine (poste/conning/sons.gd) ; BUZZER OFF coupe tout
# son de l'écran et s'affiche en invite permanente (demande d'ETDEL, 15/11/2026). Case du curseur (UG 2.7, 9.17) :
# distance, relèvement, TTG, LAT et LON du curseur, calculés sur la position GPS reçue.
# Point de référence commun (CCRP, MSC.192(79) § 5.9 ; CEI 62388) : le point dont la cabine reçoit position et vitesse
# (GPS en O). Symbole du navire, ligne de foi, cercles, VRM, EBL, curseur, index parallèles, vecteurs et symboles de
# l'ARPA en partent ; la vidéo, reçue depuis l'antenne, est décalée du bras de levier de l'émetteur choisi
# (navires[].radars), fixe en H UP, tourné du cap de la vidéo en N UP, en mouvement relatif comme en mouvement vrai ;
# traînées rapportées au CCRP de même. Écart voulu à la notice, qui ne parle pas du CCRP, au profit de la norme (décision
# d'ETDEL, 15/11/2026). Sans le champ (serveur ancien) : bras nul, antenne au CCRP.
extends Control

const Protocole := preload("res://reseau/protocole.gd")
const Sons := preload("res://poste/conning/sons.gd")
const VideoRadar := preload("res://poste/radar/video_radar.gd")
const Arpa := preload("res://poste/radar/arpa.gd")
const SHADER_TRAITE := preload("res://poste/radar/traite.gdshader")
const SHADER_TRAINEES := preload("res://poste/radar/trainees.gdshader")
const SHADER_PPI := preload("res://poste/radar/ppi.gdshader")
const SHADER_TRAINEES_VRAIES := preload("res://poste/radar/trainees_vraies.gdshader")

const MILLE := 1852.0
const NOEUD := 1852.0 / 3600.0
## Échelles du radar du serveur (milles ; MSC.192(79) § 5.10.1, pytheas/serveur/capteurs/radar/antenne.py).
const ECHELLES: Array[float] = [0.25, 0.5, 0.75, 1.5, 3.0, 6.0, 12.0, 24.0]
const ECHELLE_DEFAUT := 6.0            # celle de l'émetteur du serveur sans réglage (NOTICE_RADAR.md)
## Cercles fixes : [pas (milles), nombre] par échelle. ESTIME : pas « rond » donnant 3 à 6 cercles, 6 dès 1,5 mille comme
## l'image d'ETDEL à 6 milles (RR 1.0 NM) ; table usuelle des radars de la CEI 62388, non relue.
const CERCLES := {0.25: [0.05, 5], 0.5: [0.1, 5], 0.75: [0.25, 3], 1.5: [0.25, 6], 3.0: [0.5, 6], 6.0: [1.0, 6],
		12.0: [2.0, 6], 24.0: [4.0, 6]}
## Traînées SHORT et LONG (s) selon l'échelle (UG 5.8–5.9, note radar_bridgemaster_e.md) : [échelle max, SHORT, LONG].
const DUREES_TRAINEES := [[0.25, 10.0, 30.0], [0.75, 15.0, 45.0], [3.0, 30.0, 90.0], [INF, 60.0, 180.0]]
const TRAINEES := ["OFF", "SHORT", "LONG", "PERM"]
## PERM : traînée sans effacement (UG 5.8) ; affichée « PERM » au-delà de 99 min.
const DUREE_PERM := 1.0e7
const PERM_AFFICHEE := 99.0 * 60.0
## Durée maximale montrée quelques secondes après un choix, avant le compteur (UG 5.9). ESTIME : 3 s.
const MONTRE_DUREE_MS := 3000
## Impulsions SP, MP, LP (UG 3.6 : SP jusqu'à 3 NM, MP de 0,5 à 24, LP dès 3) sur les six du FAR-2127 du serveur (bandes
## courte, moyenne, longue d'antenne.py) : [code, échelle min, échelle max, impulsion jusqu'au seuil, seuil (NM),
## impulsion au-delà]. ESTIME : la plus courte de la bande sur les petites échelles.
const IMPULSIONS := [["SP", 0.0, 3.0, 0.07e-6, 0.75, 0.15e-6], ["MP", 0.5, 24.0, 0.3e-6, 3.0, 0.5e-6],
		["LP", 3.0, 24.0, 0.7e-6, 6.0, 1.2e-6]]
## Couleurs mesurées sur les images d'ETDEL : écritures vertes (PCBME), échos jaunes (BridgeMaster E), fond des barres
## gris (PCBME) ; curseur, EBL et VRM blancs, données en défaut rouges (UG 2.7, 4.2, 6.2 ; rouge : ESTIME).
const VERT := Color8(95, 189, 95)
const JAUNE := Color8(255, 255, 60)
const GRIS_BARRE := Color8(128, 128, 128)
const BLANC := Color(1, 1, 1)
const ROUGE := Color8(230, 40, 40)
## Orange des données de vecteurs dont le mode diffère du mouvement (UG 5.7) : mesuré sur l'image du PCBME d'ETDEL.
const ORANGE := Color8(225, 130, 55)
const FOND := Color(0, 0, 0)
## Gain conseillé : léger chatoiement du fond (UG 3.13). 0,85 : seuil 2,5 dB, niveau 1 dès 6,25 dB au-dessus du bruit
## (traitement_radar.gdshaderinc), dépassé par 1,5 % des cases de bruit seul (puissance exponentielle : e^(−10^0,625)).
const GAIN_DEFAUT := 0.85
## FTC : longueur de la moyenne (m). ESTIME : constante de temps de 1 µs (c·τ/2 = 150 m), de l'ordre de l'impulsion
## longue, pour qu'un écho ponctuel ne s'efface pas lui-même ; de 1 à 32 cases.
const LONGUEUR_FTC := 150.0
## Réglages à la souris : déplacement (unités de référence) pour toute l'étendue. ESTIME.
const COURSE_BARRE := 200.0
## Toute valeur chiffrée se règle par un clic dessus (elle passe en jaune), puis la molette (pas fin) ou Maj + molette
## (pas gros) ; clic gauche, ou REGLAGE_VALIDE_MS sans action : validée ; clic droit : annulée (demande d'ETDEL,
## 14/11/2026 ; UG 2.8–2.11). [min, max, pas fin, pas gros] : barres de 0 à 1 ; durée des vecteurs en minutes, 1 à 60
## (UG 5.7) ; seuils CPA (milles) et TCPA (minutes) de la fiche (UG 7.21) ; durée des traînées (SHORT, LONG : OFF n'est
## pas un cran, il se met par un clic droit sur la case) et échelle (rang dans ECHELLES), par crans. Étendues des seuils et pas : ESTIME. Hors barres, valeur arrondie au pas fin.
## Commande d'accord TUNE (0 à 1, UG 3.16) comme une barre ; vitesse MANUAL de 0 à 75 nœuds (UG 4.6), pas 0,1 et 1 nœud
## (ESTIME).
const REGLAGES := {"gain": [0.0, 1.0, 0.02, 0.1], "rain": [0.0, 1.0, 0.02, 0.1], "sea": [0.0, 1.0, 0.02, 0.1],
		"vecteurs": [1.0, 60.0, 0.5, 5.0], "cpa": [0.1, 6.0, 0.1, 0.5], "tcpa": [1.0, 60.0, 0.5, 5.0],
		"trainees": [1.0, 3.0, 1.0, 1.0], "echelle": [0.0, 7.0, 1.0, 1.0], "tune": [0.0, 1.0, 0.02, 0.1],
		"vitesse": [0.0, 75.0, 0.1, 1.0]}
const BARRES := ["gain", "rain", "sea", "tune"]
## Réglages suivis aussi par le déplacement horizontal de la souris (les autres : molette seule).
const GLISSES := ["gain", "rain", "sea", "vecteurs", "cpa", "tcpa", "tune", "vitesse"]
## EBL : pas fin 0,1°, gros 1° ; VRM : pas fin selon l'échelle (centième de mille jusqu'à 3 milles, puis 0,02, 0,05 et
## 0,1 mille à 6, 12 et 24 milles, environ 1/300 de l'échelle), gros dix fois plus. ESTIME.
const PAS_EBL := [0.1, 1.0]
const PAS_VRM := {0.25: 0.01, 0.5: 0.01, 0.75: 0.01, 1.5: 0.01, 3.0: 0.01, 6.0: 0.02, 12.0: 0.05, 24.0: 0.1}
const REGLAGE_VALIDE_MS := 10000
## Pavé numérique déroulant au clic droit sur une valeur (UG 5.7, 6.2–6.7, 7.21, 11.5, 15) : bornes de la saisie, refusée
## au-delà (message dans la case du bas). EBL et relèvement d'un index : 0 à 359,9° ; VRM et distance d'un index : 0 à
## 24 NM (plus grande échelle du radar ; ESTIME) ; durée des vecteurs, seuils CPA et TCPA : étendues de REGLAGES ; TUNE
## en % (UG 3.16) ; vitesse MANUAL 0 à 75 nœuds (UG 4.6) ; SET 0 à 359,9°, DRIFT 0 à 20 nœuds (ESTIME : au-delà des
## plus forts courants de la Manche, une dizaine de nœuds au raz Blanchard).
const BORNES_PAVE := {"ebl": [0.0, 359.9], "vrm": [0.0, 24.0], "vecteurs": [1.0, 60.0], "cpa": [0.1, 6.0],
		"tcpa": [1.0, 60.0], "pi_d": [0.0, 24.0], "pi_g": [0.0, 359.9], "tune": [0.0, 100.0], "vitesse": [0.0, 75.0],
		"set": [0.0, 359.9], "derive": [0.0, 20.0]}
const TOUCHES_PAVE := [["7", "8", "9", "DEL"], ["4", "5", "6", "."], ["1", "2", "3", "0"], ["ENTER", "", "CANCEL", ""]]
## Pavé : touches de 28 × 18 unités, pas de 30 × 20 ; message d'aide montré 3 s. ESTIME.
const TOUCHE_PAVE := Vector2(28, 18)
const PAS_PAVE := Vector2(30, 20)
const AIDE_MS := 3000
## Case TRAILS : libellé (R/T TRAILS et le cran) sur les LIBELLE_TRAILS premières unités, durée à droite. ESTIME.
const LIBELLE_TRAILS := 150.0
## Vecteurs : durée par défaut 6 min (image du PCBME d'ETDEL, « 06.0 MIN »).
const DUREE_VECTEURS_DEFAUT := 6.0
## Seuils d'alarme par défaut. CPA 1,0 mille : menu LIMITS & SETTINGS de l'UG 8.11 ; TCPA : ESTIME, 12 min, deux fois la
## durée des vecteurs par défaut (la valeur du menu de l'UG n'est pas lisible).
const CPA_DEFAUT := 1.0
const TCPA_DEFAUT := 12.0
## Alarmes : [priorité (0 la plus forte), libellé] (UG 13.5 ; ordre ESTIME : capteurs d'abord, puis cibles dans l'ordre
## de leurs symboles, UG 7.11). COMPASS : défaut du compas (UG 4.2) ; NAV SPEED et LOG ERROR : source du mode de vitesse
## choisi muette (UG 4.6).
const ALARMES := {"compas": [0, "COMPASS"], "cpa": [1, "CPA/TCPA"], "perdue": [2, "LOST TARGET"],
		"nav": [3, "NAV SPEED"], "loch": [3, "LOG ERROR"], "plein": [4, "TRACKS FULL"], "tm": [5, "TM RESET"]}
## Clignotement des alarmes (ms : période, part allumée). ESTIME.
const CLIGNOTEMENT := [1000, 600]
## BUZZER (UG 13.3) : ESTIME ON, la notice ne donne pas le réglage d'usine. Menu d'alarme sous la case d'alarme : ligne
## BUZZER, puis jusqu'à ALARMES_LISTE alarmes acquittées par priorité (UG 13.3 ; ordre des deux parties : ESTIME).
const BUZZER_DEFAUT := true
const MENU_ALARMES := Vector2(757, 260)
const ALARMES_LISTE := 6
## Symboles des cibles (unités de référence). Forme d'après la CEI 62288 et OMI SN.1/Circ.243/Rev.2 (cercle de la cible
## suivie, cercle en segments pendant l'acquisition, lignes croisées de la cible perdue) et l'image du PCBME d'ETDEL
## (carré à coins de la cible de la fiche, numéro en bas à gauche, alarme rouge triangulaire) ; tailles ESTIME, mesurées
## sur cette image.
const RAYON_CIBLE := 5.0
const DEMI_CARRE := 10.0
const COIN_CARRE := 5.0
const RAYON_ALARME := 11.0
## Saisie d'une cible à la souris (unités de référence). ESTIME.
const PRISE_CIBLE := 10.0
## Mouvements (UG 5.4–5.5) : RM(T) et TM à partir de 0,5 mille, TM en présentation stabilisée (N UP) avec une vitesse
## propre valide (fond ou eau, selon le mode de vitesse) ; sinon RM(R) ou RM(T) le temps qu'il faut. Décentrage jusqu'aux 2/3 du rayon, dans tous les
## mouvements (UG 3.20) ; Max View : 2/3 du rayon à l'opposé du cap (H UP) ou de la route du mode de vitesse (N UP ; du
## cap sous 1 nœud) (UG 3.21).
const MOUVEMENTS := ["RM(R)", "RM(T)", "TM"]
const DECENTRAGE_MAX := 2.0 / 3.0
## TM RESET (UG 13.6, « picture about to reset ») levée quand le navire passe 60 % du rayon, avant le recalage aux 2/3.
## ESTIME.
const TM_ALERTE := 0.6
## Saisie du navire pour le décentrer (unités de référence). ESTIME.
const PRISE_NAVIRE := 8.0
## Écart minimal entre deux chiffres de l'échelle de relèvement (unités de référence ; largeur de « 000 »). ESTIME.
const ECART_CHIFFRES := 30.0
## Traînées vraies : image du fond de TRAINEES_VRAIES² texels et de COTE_TRAINEES rayons de côté, ancrée sur le fond ; le
## cercle vidéo (décentré au plus de 2/3 de rayon) y reste tant que l'antenne est à moins de ANCRE_MAX rayons de l'ancre ;
## au-delà, l'image est réancrée et effacée. ESTIME.
const TRAINEES_VRAIES := 2048
const COTE_TRAINEES := 6.0
const ANCRE_MAX := 4.0 / 3.0
## Bord du cercle vidéo laissé sans vidéo (part du rayon), du côté opposé à l'antenne ou au décentrage, avant de demander
## l'échelle supérieure au serveur (le protocole n'admet que ses échelles). ESTIME : 1 %, moins de 3 unités de référence ;
## l'antenne de l'E-Flexer (76 m du CCRP) ne la dépasse qu'en deçà de 6 milles.
const MARGE_COUVERTURE := 0.01
## Impulsion envoyée avec une portée de vidéo supérieure à l'échelle affichée, quand elle est laissée au serveur : celle
## qu'il prend d'office à l'échelle affichée (IMPULSION_AUTO de pytheas/serveur/capteurs/radar/antenne.py), pour que
## l'image de l'échelle ne change pas.
## shortcut: copie de la table du serveur, à resynchroniser à la main ; à remplacer si le protocole porte l'impulsion.
const IMPULSION_ECHELLE := {0.25: 0.07e-6, 0.5: 0.07e-6, 0.75: 0.07e-6, 1.5: 0.15e-6, 3.0: 0.3e-6, 6.0: 0.7e-6,
		12.0: 1.2e-6, 24.0: 1.2e-6}
## Index parallèles (UG ch. 11) : 5 lignes au plus, dès 0,25 mille ; types SOLID et tirets 1:1, 3:5, 1:4 (UG 11.6) ;
## ligne en édition magenta avec son point pivot, les autres bleu clair (UG 11.5) ; teintes et longueur du tiret (4
## unités par pas) ESTIME. Menu à la place de la fiche cible (UG 11.2) ; EDIT, LOAD, SAVE, UNLOAD hors de cette version
## (l'édition est ouverte tant que le menu l'est).
const PI_MAX := 5
const PI_TYPES := ["SOLID", "1:1", "3:5", "1:4"]
const PI_TIRETS := [[0, 0], [1, 1], [3, 5], [1, 4]]
const PAS_TIRET_PI := 4.0
const MAGENTA := Color8(255, 60, 255)
const BLEU_CLAIR := Color8(120, 200, 255)
const LIGNES_PI := ["INDEX LINES", "DISPLAY", "ADD LINE", "REMOVE LINE", "REMOVE ALL LINES", "LINE BEING EDITED:",
		"TYPE", "RANGE", "BRG"]
## Menus (index parallèles, cibles) à la place de la fiche et de la zone de données, au-dessus des touches ; tant
## qu'un menu est ouvert, sa touche de sortie (EXIT INDEX LINES, EXIT TARGET) remplace la rangée de touches (UG 8.2,
## 11.3).
const CADRE_MENU := Rect2(757, 272, 206, 153)
const TOUCHE_SORTIE := Rect2(740, 581, 223, 18)
## Menu TARGET réduit à ce qui sert (UG 8.2, 8.4, 8.10–8.11) : seuils CPA et TCPA, abandon de toutes les cibles,
## TARGET ID.
const LIGNES_CIBLES := ["TARGET", "LIMITS & SETTINGS", "CPA LIMIT", "TCPA LIMIT", "CANCEL TRK TARGETS", "TARGET ID"]
## TARGET ID (UG 8.4) : OFF et NUMBER ; NAME et BOTH attendent le nommage des cibles (non fait). Défaut NUMBER : ESTIME,
## la notice ne donne pas le réglage d'usine (ETDEL attend les numéros dès l'acquisition).
const IDS_CIBLES := ["OFF", "NUMBER"]
const ID_CIBLES_DEFAUT := 1
## Défaut du compas depuis ce délai (ms) : retour en cap en haut d'une présentation stabilisée (UG 4.2, 7.10).
const PERTE_CAP_MS := 60000
## Émetteurs de l'interswitch (UG 3.3–3.5) : TX A, TX B, bande X puis S, comme le serveur sans section [[radars]] dans la
## fiche (tâche radar_bandes) ; ESTIME : Phileas ne lit pas la fiche du navire. La bande ne s'affiche qu'après un premier
## choix de l'émetteur depuis la mise en marche (UG 3.4).
const EMETTEURS := [["TX A", "X"], ["TX B", "S"]]
## Accord (UG 3.16) : AFC au départ, commande manuelle à mi-course, envoyée au plus toutes les 100 ms pendant un
## réglage. ESTIME (la notice reprend le dernier mode choisi ; l'accord grossier se fait à l'installation).
const AFC_DEFAUT := true
const ACCORD_DEFAUT := 0.5
const ENVOI_ACCORD_MS := 100
## Modes de vitesse (UG 4.5–4.8) : NAV (GPS, fond), LOG-W (loch, eau), MANUAL (vitesse saisie, eau) ; ni ECHO REF, ni
## PULSE LOG, ni AUTO (ETDEL, 15/11/2026).
const MODES_VITESSE := ["NAV", "LOG-W", "MANUAL"]
## Menu des modes de vitesse sous la case de vitesse, lignes de 17 unités (même pas que la fiche).
const MENU_VITESSE := Vector2(738, 80)
## Saisie directe d'une EBL ou d'un VRM dans le PPI : distance au trait (unités de référence). ESTIME.
const PRISE := 6.0

## Repère de référence (proportions de l'écran du PCBME, image d'ETDEL, sans la barre de titre).
const LARGEUR_REF := 975.0
const HAUTEUR_REF := 652.0
const CENTRE := Vector2(338, 326)
const R_VIDEO := 286.0
const TAILLE_TEXTE := 13.0
const ZONES := {
	"range": Rect2(14, 6, 124, 44), "plus": Rect2(138, 6, 24, 22), "moins": Rect2(138, 28, 24, 22),
	"rr": Rect2(14, 50, 148, 18), "tx": Rect2(14, 78, 100, 34), "emission": Rect2(14, 118, 72, 18),
	"impulsion": Rect2(14, 142, 36, 28), "hl": Rect2(14, 502, 30, 16), "gain": Rect2(14, 566, 92, 17),
	"rain": Rect2(14, 587, 92, 17), "sea": Rect2(14, 604, 92, 17), "mode": Rect2(106, 587, 48, 34),
	# TUNE et AFC/MAN sous SEA et MAN (image du PCBME d'ETDEL).
	"tune": Rect2(14, 621, 92, 17), "afc": Rect2(106, 621, 48, 17),
	"mouvement": Rect2(657, 6, 63, 32), "presentation": Rect2(667, 46, 63, 18), "hdg": Rect2(738, 6, 225, 34),
	"sog": Rect2(738, 46, 225, 34), "vecteurs_mode": Rect2(728, 98, 127, 18), "vecteurs_duree": Rect2(855, 98, 108, 18),
	"trails": Rect2(728, 123, 235, 18), "alarme": Rect2(757, 232, 206, 28), "fiche": Rect2(757, 272, 206, 155),
	# Zone d'aide, deux lignes jaunes : invites permanentes en haut, temporaires en bas (UG 2.9).
	"aide": Rect2(600, 608, 363, 34),
	# Touches du bas à droite : seules celles qui servent, sur une ligne, aux trois dernières places de la rangée du bas
	# de l'image du PCBME d'ETDEL (tailles et espacement relevés).
	"target": Rect2(740, 581, 56, 18), "pi": Rect2(812, 581, 51, 18), "centre": Rect2(887, 581, 76, 18),
}
## Fiche cible (UG 7.20, image du PCBME d'ETDEL) : lignes de 17 unités ; valeur alignée à droite à 111 unités du bord,
## unité à 117.
const LIGNES_FICHE := ["TARGET", "RANGE", "T BRG", "CPA", "TCPA", "COG", "SOG", "BCR", "BCT"]
## Choix de la fiche (UG 7.21–7.22) : une cible, ou jusqu'à 6 cibles par CPA croissant (TCPA négatifs exclus) ou par
## distance croissante ; AIS INFORMATION et MULTI TARGET (USER) hors de cette version.
const FICHES := ["SINGLE TARGET", "MULTI TARGET BY CPA", "MULTI TARGET BY RANGE"]
const CIBLES_MULTI := 6
const HAUTEUR_LIGNE_FICHE := 17.0
## Case du curseur, curseur dans le cercle vidéo : à la place des touches du coin (UG 2.8), cinq lignes de 17 unités.
const CASE_CURSEUR := Rect2(740, 514, 223, 85)
## Tableau EBL et VRM : lignes EBL 1, VRM 1, EBL 2, VRM 2 (UG 6.2).
const TABLE_EBL := Rect2(758, 151, 205, 72)
const COLONNE_VALEUR := 108.0
const LIGNES_EBL := ["EBL 1", "VRM 1", "EBL 2", "VRM 2"]
## Défauts à la mise en service : EBL 5° et 355°, VRM 2,5 et 4,5 milles (UG 6.2–6.7).
const EBL_DEFAUT := [5.0, 355.0]
const VRM_DEFAUT := [2.5, 4.5]

## Posés par le poste avant l'ajout à l'arbre.
var client: Node = null                # ClientPytheas
var port_video := Protocole.PORT_VIDEO_DEFAUT
var essai := ""                        # --radar-essai

var video := VideoRadar.new()
var emission := false                  # démarrage toujours en veille (UG 2.2–2.11)
var echelle := ECHELLE_DEFAUT
var impulsion_choisie := 0.0           # s ; 0 : selon l'échelle (serveur)
var _sens_impulsion := 1               # cycle SP, MP, LP, MP, SP (UG 3.6) : +1 vers LP, −1 vers SP
var _liste_impulsion: PopupMenu
var _impulsion_journal := NAN
var cercles := true
var nord_en_haut := false
var automatique := false
var gain_man := GAIN_DEFAUT            # gain gardé à part en MAN et en AUTO (UG 3.13)
var gain_auto := GAIN_DEFAUT
var mer := 0.0
var pluie := 0.0
var trainees := 0                      # indice de TRAINEES
var trainees_choisies := 1             # durée reprise au clic qui rallume les traînées ; SHORT au premier usage (UG 5.9)
var _trainees_debut := NAN             # heure de simulation où les traînées ont commencé à se former
var _trainees_choix_ms := -100000      # dernier choix (horloge) : durée maximale montrée
var _liste_trainees: PopupMenu
var ebl_actif := [false, false]
var ebl_valeur := [NAN, NAN]           # rad ; vrai si ebl_vrai, sinon relatif
var ebl_vrai := [false, false]
var vrm_actif := [false, false]
var vrm_distance := [NAN, NAN]         # m
var hl_tenu := false
## Mesures (rad, m/s ; NAN : instrument absent) : cap du gyro, SOG et COG du GPS, vitesses eau du loch (avant, tribord).
var hdg := NAN
var sog := NAN
var cog := NAN
var u_eau := NAN
var v_eau := NAN
var gps_a_bord := true                 # sources présentes à bord (instruments en service du navire)
var loch_a_bord := true
## Émetteur (indice de EMETTEURS) et ceux déjà choisis depuis la mise en marche ; accord (UG 3.16).
var emetteur := 0
var _emetteurs_vus := [true, false]
var _liste_emetteur: PopupMenu
var afc := AFC_DEFAUT
var accord := ACCORD_DEFAUT
var _accord_envoye := ACCORD_DEFAUT
var _accord_ms := 0
## Mode de vitesse (indice de MODES_VITESSE), vitesse MANUAL (nœuds), SET (rad vrai, vers où porte le courant) et DRIFT
## (m/s) saisis ; NAN : tirets (UG 4.6–4.8).
var mode_vitesse := 0
var vitesse_manuelle := 0.0
var set_courant := NAN
var derive := NAN
var menu_vitesse := false
var _set_saisi := NAN                  # SET entré au pavé, en attente du DRIFT
## Défaut du compas : début (horloge, ms ; −1 : aucun) et dernier cap valide, montré en rouge (UG 4.2).
var _cap_perdu_ms := -1
var _hdg_dernier := NAN
var _panne_gyro_essai := INF           # --radar-essai : heure de simulation d'une panne du gyro (entrée de l'écran)
## ARPA (arpa.gd) : vecteurs, fiche, seuils, alarmes {clé : acquittée}.
var arpa := Arpa.new()
var vecteurs_vrais := false            # R : celui du mouvement RM(R)
var duree_vecteurs := DUREE_VECTEURS_DEFAUT    # min
var cible_fiche := 0                   # numéro de la cible de la fiche ; 0 : aucune
var cpa_limite := CPA_DEFAUT           # milles
var tcpa_limite := TCPA_DEFAUT         # min
var alarmes := {}
var buzzer := BUZZER_DEFAUT
var menu_alarmes := false
var _sons: Sons                        # bip du buzzer (même générateur que la cabine)
var _buzzer_journal := ""
## Position du GPS (degrés ; NAN : aucune), pour la position du curseur.
var lat_gps := NAN
var lon_gps := NAN
var _panne_gps_essai := INF            # --radar-essai : heure de simulation d'une panne du GPS
var fiche_multi := 0                   # indice de FICHES
## Mouvement (indice de MOUVEMENTS) et décentrage : position du navire dans le cercle vidéo (unités de référence, depuis
## CENTRE) ; en TM, il suit l'estime du navire depuis l'ancre _tm_origine (où il était en _tm_decalage).
var mouvement := 0
var decalage := Vector2.ZERO
var _tm_origine := Vector2.ZERO
var _tm_decalage := Vector2.ZERO
var _mouvement_vu := 0
var _glisse_navire := false
var _ancre := Vector2(NAN, NAN)        # centre de l'image du fond des traînées (m, estime du CCRP)
var _ancre_echelle := 0.0
var _image_vue := 0                    # _image_trainees() de l'image précédente (autre : image effacée)
var _portee_demandee := NAN            # milles : portée de vidéo demandée au serveur
## Index parallèles : {g : gisement à l'écran (rad ; vrai en N UP, relatif en H UP), d : distance signée (m, à droite de
## la ligne), type}.
var pi_lignes := []
var pi_affiche := false
var pi_menu := false
var cibles_menu := false               # menu TARGET ouvert
var cibles_affichees := true           # symboles et vecteurs de l'ARPA (clic droit sur TARGET, UG 8.2)
var _liste_cibles: PopupMenu
var id_cibles := ID_CIBLES_DEFAUT      # indice de IDS_CIBLES
var _liste_id: PopupMenu
var pi_edition := -1
var pi_retrait := false
var _glisse_pi := ""                   # distance (pivot tiré) ou releve (ligne tournée autour du pivot)
var _pivot_pi := Vector2.ZERO
var _liste_mouvement: PopupMenu
var _liste_centre: PopupMenu
var _liste_pi: PopupMenu
var _vue_vraies: SubViewport
var _reglage_essai := []               # --radar-essai : [heure (s), réglage]
var _liste_fiche: PopupMenu
var _reglage_ms := 0                   # dernière action sur le réglage en cours (horloge, ms)
var _limite_vue := ""                  # cpa, tcpa : limite montrée dans la fiche, bouton gauche tenu (UG 7.21)
var _pave := ""                        # valeur saisie au pavé (ebl0, vrm1, vecteurs, cpa, tcpa, pi_d, pi_g) ; "" : fermé
var _pave_texte := ""
var _pave_origine := Vector2.ZERO      # coin haut gauche du pavé (unités de référence)
var _aide := ""                        # message de la case du bas
var _aide_ms := -100000
var _base_reglage := 0.0               # valeur au dernier cran de molette (le glissé repart d'elle)
var _acquisitions_essai := []          # --radar-essai : [heure (s), gisement relatif (°), distance (milles)]
var _acquitter_essai := INF
var _bilan_ms := 0
var _rayons_alarmes := -1000
var _bilan_arpa := false                # --radar-essai : coût de la poursuite toutes les 20 s
var _mesures_recues := false           # un état du navire est arrivé (avant : pas de défaut du compas)
var _releves_periode := 0.0            # --radar-essai : image et repères de l'écran toutes les n s de simulation
var _releves_dossier := ""
var _releve_heure := -INF

var _vue_traite: SubViewport
var _vue_trainees: SubViewport
var _materiaux: Array[ShaderMaterial] = []
var _ppi: ColorRect
var _dessus: Control
var _police := SystemFont.new()
var _e := 1.0                          # px d'écran par unité de référence
var _origine := Vector2.ZERO
var _souris := Vector2(-1, -1)         # unités de référence
var _survol := ""
var _reglage := ""                     # "", gain, rain, sea, ebl0, ebl1, vrm0, vrm1
var _glisse := false                   # EBL ou VRM saisi dans le PPI (bouton tenu)
var _avant_reglage: Variant = null
var _depart_x := 0.0
var _navire_regle := ""                # navire auquel l'état de l'émetteur a été envoyé
var _portee_journal := NAN


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	clip_contents = true
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# ESTIME : police à chasse fixe et grasse, comme les écritures du PCBME.
	_police.font_names = PackedStringArray(["Consolas", "Lucida Console", "Courier New", "monospace"])
	_police.font_weight = 700
	var fond := ColorRect.new()
	fond.color = FOND
	fond.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fond.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(fond)
	_vue_traite = _creer_vue(SHADER_TRAITE)
	_vue_trainees = _creer_vue(SHADER_TRAINEES)
	_vue_vraies = _creer_vue(SHADER_TRAINEES_VRAIES, Vector2i(TRAINEES_VRAIES, TRAINEES_VRAIES))
	var materiau := ShaderMaterial.new()
	materiau.shader = SHADER_PPI
	materiau.set_shader_parameter("traite", _vue_traite.get_texture())
	materiau.set_shader_parameter("trainees", _vue_trainees.get_texture())
	materiau.set_shader_parameter("trainees_vraies", _vue_vraies.get_texture())
	_materiaux.append(materiau)
	_ppi = ColorRect.new()
	_ppi.material = materiau
	_ppi.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_ppi)
	_dessus = Control.new()
	_dessus.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_dessus.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_dessus.draw.connect(_dessiner)
	add_child(_dessus)
	_liste_fiche = PopupMenu.new()
	for i in FICHES.size():
		_liste_fiche.add_item(FICHES[i], i)
	_liste_fiche.id_pressed.connect(func(i: int) -> void: fiche_multi = i)
	add_child(_liste_fiche)
	_liste_mouvement = _liste(MOUVEMENTS, _choisir_mouvement)
	_liste_centre = _liste(["MAX VIEW"], func(_i: int) -> void: _max_view())
	_liste_cibles = _liste(["ACCEPT"], func(_i: int) -> void: arpa.abandonner_tout())
	_liste_trainees = _liste(["SHORT", "LONG", "PERM", "OFF", "RESET"], _choisir_trainees)
	_liste_pi = _liste(["ACCEPT"], func(_i: int) -> void:
		pi_lignes.clear()
		pi_edition = -1)
	_liste_emetteur = _liste(["", ""], _choisir_emetteur)
	_liste_impulsion = _fermer_au_clic_droit(_liste(IMPULSIONS.map(func(i: Array) -> String: return i[0]),
			_choisir_impulsion))
	_liste_id = _fermer_au_clic_droit(_liste(IDS_CIBLES, func(i: int) -> void: id_cibles = i))
	_sons = Sons.new()
	add_child(_sons)
	resized.connect(_placer)
	_placer()
	var erreur := video.ecouter(port_video)
	print("PHILEAS radar : vidéo attendue sur le port UDP %d%s" % [port_video,
			"" if erreur == OK else " — port indisponible (erreur %d)" % erreur])
	if not essai.is_empty():
		appliquer_essai(essai)


func _exit_tree() -> void:
	video.fermer()
	print("PHILEAS radar : %d rayons reçus, %d datagrammes écartés ; ARPA : %d cibles" % [video.rayons_recus,
			video.datagrammes_ecartes, arpa.cibles.size()])


func _liste(elements: Array, choix: Callable) -> PopupMenu:
	var liste := PopupMenu.new()
	for i in elements.size():
		liste.add_item(elements[i], i)
	liste.id_pressed.connect(choix)
	add_child(liste)
	return liste


## Liste fermée sans rien changer par un clic droit sur elle (UG 3.6) : fermée à l'appui, avant que le relâchement ne
## choisisse une ligne (une liste ouverte au clic droit choisit aussi au relâchement du bouton droit).
func _fermer_au_clic_droit(liste: PopupMenu) -> PopupMenu:
	liste.window_input.connect(func(e: InputEvent) -> void:
		if e is InputEventMouseButton and e.pressed and (e as InputEventMouseButton).button_index == MOUSE_BUTTON_RIGHT:
			liste.hide.call_deferred())
	return liste


func _creer_vue(shader: Shader, taille := Vector2i(VideoRadar.CASES, VideoRadar.RAYONS_PAR_TOUR)) -> SubViewport:
	var vue := SubViewport.new()
	vue.size = taille
	vue.disable_3d = true
	vue.transparent_bg = true
	vue.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vue.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	var materiau := ShaderMaterial.new()
	materiau.shader = shader
	materiau.set_shader_parameter("brut", video.texture)
	materiau.set_shader_parameter("masque", video.texture_masque)
	_materiaux.append(materiau)
	var rect := ColorRect.new()
	rect.size = Vector2(vue.size)
	rect.material = materiau
	vue.add_child(rect)
	add_child(vue)
	return vue


func _placer() -> void:
	if _ppi == null:
		return                          # pas encore prêt
	_e = minf(size.x / LARGEUR_REF, size.y / HAUTEUR_REF)
	_origine = (size - Vector2(LARGEUR_REF, HAUTEUR_REF) * _e) / 2.0
	_ppi.position = _p(CENTRE - Vector2(R_VIDEO, R_VIDEO))
	_ppi.size = Vector2.ONE * 2.0 * R_VIDEO * _e
	_regler("pas_r", 1.0 / maxf(R_VIDEO * _e, 1.0))


func _process(_delta: float) -> void:
	_regler_emetteur()
	if not _reglage.is_empty() and not _glisse and Time.get_ticks_msec() - _reglage_ms > REGLAGE_VALIDE_MS:
		_reglage = ""                   # validé sans action pendant 10 s
	video.cap_gyro = hdg
	video.recevoir()
	if not emission and is_finite(video.portee):
		video.vider()                   # veille : plus aucun rayon, PPI vide
		video.portee = NAN
	_poursuivre()
	_sonner()
	_suivre_mouvement()
	if video.effacee:
		video.effacee = false
		_trainees_debut = video.heure   # traînées effacées avec l'image : le compteur repart
		_vue_traite.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
		_vue_trainees.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	if is_finite(video.portee) and (video.portee != _portee_journal or video.impulsion != _impulsion_journal):
		print("PHILEAS radar : vidéo reçue à %s NM (impulsion %s µs, %s, heure %.2f s)" % [
				str(snappedf(video.portee / MILLE, 0.001)), str(snappedf(video.impulsion * 1e6, 0.01)),
				EMETTEURS[emetteur][0], video.heure])
	_portee_journal = video.portee
	_impulsion_journal = video.impulsion
	if nord_en_haut and _cap_perdu_ms >= 0 and Time.get_ticks_msec() - _cap_perdu_ms > PERTE_CAP_MS:
		_presenter(false)               # défaut du compas depuis 1 min : cap en haut (UG 4.2)
		if mouvement == 2:
			mouvement = 1
		print("PHILEAS radar : défaut du compas depuis %.1f s, retour en H UP" % [
				(Time.get_ticks_msec() - _cap_perdu_ms) / 1000.0])
	if accord != _accord_envoye and Time.get_ticks_msec() - _accord_ms >= ENVOI_ACCORD_MS:
		_accord_envoye = accord
		_accord_ms = Time.get_ticks_msec()
		_envoyer(null, null, null, null, null, accord)
	_ppi.visible = emission
	if is_finite(video.portee):
		_regler("zero_db", video.zero_db)
		_regler("pas_db", video.pas_db)
		var case := video.portee / VideoRadar.CASES
		_regler("taille_case", case)
		_regler("fenetre_ftc", clampi(roundi(LONGUEUR_FTC / case), 1, 32))
		_regler("maintenant_cs", fmod(roundf(video.heure * 100.0), 16777216.0))
	_regler("gain", gain_auto if automatique else gain_man)
	_regler("mer", mer)
	_regler("pluie", pluie)
	_regler("automatique", automatique)
	_regler("couleur_echo", Vector3(JAUNE.r, JAUNE.g, JAUNE.b))
	_regler("duree_trainees_cs", duree_trainees(_echelle_affichee(), trainees) * 100.0)
	if trainees > 0 and is_nan(_trainees_debut) and is_finite(video.heure):
		_trainees_debut = video.heure
	var vraies := _image_trainees() != 0 and is_finite(_ancre.x)
	_vue_vraies.render_target_update_mode = SubViewport.UPDATE_ALWAYS if vraies else SubViewport.UPDATE_DISABLED
	_regler("vraies", vraies)
	_regler("decalage", (decalage + _levier_ecran()) / R_VIDEO)   # origine de la vidéo : l'antenne
	_regler("rapport", echelle * MILLE / video.portee if is_finite(video.portee) else 1.0)
	_regler("echelle_m", echelle * MILLE)
	_regler("portee_m", video.portee if is_finite(video.portee) else 1.0)
	_regler("cote", COTE_TRAINEES * _ancre_echelle * MILLE)
	_regler("ancre_rel", arpa.propre + _levier_monde() - _ancre if is_finite(_ancre.x) else Vector2.ZERO)
	_regler("rotation", 0.0 if nord_en_haut or not is_finite(hdg) else hdg)
	_dessus.queue_redraw()
	if _releves_periode > 0.0 and emission and is_finite(video.heure) and video.heure - _releve_heure >= _releves_periode:
		_releve_heure = video.heure
		_releve_ecran()


## Essais (releves_ecran) : image de la fenêtre et repères de l'écran en pixels de l'image (navire, antenne, échelle,
## estime ; par cible de l'ARPA : symbole, heure du rayon de son gisement, case du curseur posé sur le symbole).
func _releve_ecran() -> void:
	get_viewport().get_texture().get_image().save_png(_releves_dossier.path_join("ecran_%07.2f.png" % video.heure))
	var px := get_viewport().get_final_transform() * get_global_transform_with_canvas()
	var navire := px * _p(_navire_ecran())
	var antenne := px * _p(_navire_ecran() + _levier_ecran())
	var ligne := "ECRAN;%.2f;%.6f;%.6f;%d;%d;%s;%.2f;%.2f;%.2f;%.2f;%.6f;%.2f;%.2f" % [video.heure, hdg, _cap_video(),
			int(nord_en_haut), _mouvement_effectif(), echelle, navire.x, navire.y, antenne.x, antenne.y,
			(px * _p(CENTRE + Vector2(R_VIDEO, 0))).distance_to(px * _p(CENTRE)) / (echelle * MILLE), arpa.propre.x,
			arpa.propre.y]
	var souris := _souris
	for c in arpa.cibles:
		var rel := arpa.relative_antenne(c, video.heure)
		var centre := _vers_ecran(arpa.relative(c, video.heure))
		var g := int(fposmod(atan2(rel.x, rel.y) - hdg, TAU) / TAU * VideoRadar.RAYONS_PAR_TOUR) % VideoRadar.RAYONS_PAR_TOUR
		_souris = centre
		ligne += ";%d;%.2f;%.2f;%.3f;%s" % [c.numero, (px * _p(centre)).x, (px * _p(centre)).y, video.heures_lignes[g],
				" | ".join(_lignes_curseur().slice(1))]
	_souris = souris
	print(ligne)


## Mouvement effectif : RM(R) sous 0,5 mille ou sans gyro ; TM en N UP avec une vitesse propre valide (fond ou eau),
## sinon RM(T) (UG 5.4–5.5).
func _mouvement_effectif() -> int:
	if mouvement == 0 or echelle < 0.5 or not is_finite(hdg):
		return 0
	if mouvement == 2 and (not nord_en_haut or not _vitesse_valide()):
		return 1
	return mouvement


## Vitesse propre (m/s, Est, Nord) du mode de vitesse (UG 4.5–4.8) : NAV, SOG et COG du GPS ; LOG-W, vitesses eau du loch
## sur ses deux axes ; MANUAL, vitesse saisie sur le cap ; dérive saisie ajoutée en mode eau. (NAN, NAN) : source non
## valide.
func _vitesse_propre() -> Vector2:
	var avant := Vector2(sin(hdg), cos(hdg))
	var v := Vector2(NAN, NAN)
	match mode_vitesse:
		0:
			if is_finite(sog):
				v = Vector2(sin(cog), cos(cog)) * sog if is_finite(cog) else Vector2.ZERO   # COG absente à l'arrêt
			return v
		1:
			if is_finite(u_eau) and is_finite(hdg):
				v = avant * u_eau + Vector2(avant.y, -avant.x) * (v_eau if is_finite(v_eau) else 0.0)
		2:
			if is_finite(hdg):
				v = avant * vitesse_manuelle * NOEUD
	if _derive_appliquee():
		v += Vector2(sin(set_courant), cos(set_courant)) * derive
	return v


func _vitesse_valide() -> bool:
	return is_finite(_vitesse_propre().x)


## Dérive saisie appliquée : en mode eau seulement (UG 4.8).
func _derive_appliquee() -> bool:
	return mode_vitesse != 0 and is_finite(set_courant) and is_finite(derive)


## Vitesse rapportée au fond (SOG : NAV, ou eau avec dérive), sinon à l'eau (STW).
func _au_fond() -> bool:
	return mode_vitesse == 0 or _derive_appliquee()


## Route propre (rad vrai) de la vitesse du mode, rapportée au fond ou à l'eau ; NAN sous 1 nœud ou sans source.
func _route_propre() -> float:
	var v := _vitesse_propre()
	return atan2(v.x, v.y) if is_finite(v.x) and v.length() >= NOEUD else NAN


## Mode de vitesse choisi (UG 4.6) ; NAV, rapporté au fond, efface SET et DRIFT (UG 4.8).
func _choisir_mode_vitesse(i: int) -> void:
	mode_vitesse = i
	if i == 0:
		set_courant = NAN
		derive = NAN


## Interswitch (UG 3.3–3.5) : l'écran passe sur l'autre émetteur, qui repart sur l'échelle et l'impulsion en cours
## (serveur) ; vidéo et traînées effacées comme à un changement d'échelle ; pistes ARPA abandonnées (la notice ne dit
## rien de leur sort : choix de l'agent, les relevés changent d'antenne).
func _choisir_emetteur(i: int) -> void:
	if i == emetteur:
		return
	emetteur = i
	_emetteurs_vus[i] = true
	video.changer_emetteur(i)
	_effacer_trainees()
	arpa.abandonner_tout()
	_envoyer(null, null, null, emetteur)


## Liste de l'interswitch au clic gauche sur TX (UG 3.3–3.4) : l'émetteur de l'écran coché ; bande d'un émetteur montrée
## s'il a été choisi depuis la mise en marche.
func _ouvrir_liste_emetteur() -> void:
	for i in EMETTEURS.size():
		_liste_emetteur.set_item_text(i, _nom_emetteur(i) + "  MASTER")
		_liste_emetteur.set_item_as_radio_checkable(i, true)
		_liste_emetteur.set_item_checked(i, i == emetteur)
	var case: Rect2 = ZONES["tx"]
	_liste_emetteur.position = Vector2i(get_screen_position() + _p(Vector2(case.position.x, case.end.y)))
	_liste_emetteur.popup()


func _nom_emetteur(i: int) -> String:
	return EMETTEURS[i][0] + (" (%s)" % EMETTEURS[i][1] if _emetteurs_vus[i] else "")


## Lignes du menu de vitesse (UG 4.5–4.8), sources présentes à bord seulement : [mode (indice, −1 : SET AND DRIFT,
## −2 : titre), libellé, valeur, valide].
func _lignes_vitesse() -> Array:
	var lignes := [[2, "MANUAL", "%.1f KT" % vitesse_manuelle, true]]
	if gps_a_bord:
		lignes.append([0, "NAV", ("%05.1f° " % fposmod(rad_to_deg(cog), 360.0) if is_finite(cog) else "---.-° ")
				+ _noeuds(sog), is_finite(sog)])
	if loch_a_bord:
		lignes.append([1, "LOG-W FWD", _noeuds(u_eau), is_finite(u_eau)])
		lignes.append([1, "(2-Axis)STBD", _noeuds(v_eau), is_finite(v_eau)])
	lignes.append([-2, "SET AND DRIFT:", "", true])
	lignes.append([-1, "MANUAL", ("%05.1f° " % rad_to_deg(set_courant) if is_finite(set_courant) else "---.-° ")
			+ _noeuds(derive), true])
	return lignes


static func _noeuds(metres_seconde: float) -> String:
	return "%.1f KT" % (metres_seconde / NOEUD) if is_finite(metres_seconde) else "--.- KT"


func _rect_menu_vitesse() -> Rect2:
	return Rect2(MENU_VITESSE, Vector2((ZONES["sog"] as Rect2).size.x, _lignes_vitesse().size() * HAUTEUR_LIGNE_FICHE))


## Ligne du menu de vitesse cliquée : mode choisi ; SET AND DRIFT MANUAL : pavé du SET puis du DRIFT, CANCEL pour les
## effacer (UG 4.8).
func _clic_menu_vitesse() -> void:
	var lignes := _lignes_vitesse()
	var k := int((_souris.y - MENU_VITESSE.y) / HAUTEUR_LIGNE_FICHE)
	if k < 0 or k >= lignes.size():
		return
	var mode: int = lignes[k][0]
	if mode >= 0:
		_choisir_mode_vitesse(mode)
	elif mode == -1:
		_ouvrir_pave("set", Rect2(MENU_VITESSE.x, MENU_VITESSE.y + k * HAUTEUR_LIGNE_FICHE, _rect_menu_vitesse().size.x,
				HAUTEUR_LIGNE_FICHE))


## Menu des modes de vitesse déroulé sous la case de vitesse : valeur de chaque source, rouge si elle n'est pas valide
## (UG 4.6) ; ligne survolée en jaune (UG 2.8).
func _dessiner_menu_vitesse() -> void:
	if not menu_vitesse:
		return
	var cadre := _rect_menu_vitesse()
	_dessus.draw_rect(_rect(cadre), FOND)
	_cadre(cadre)
	var lignes := _lignes_vitesse()
	var survolee := int((_souris.y - MENU_VITESSE.y) / HAUTEUR_LIGNE_FICHE) if cadre.has_point(_souris) else -1
	for k in lignes.size():
		var rect := Rect2(MENU_VITESSE.x, MENU_VITESSE.y + k * HAUTEUR_LIGNE_FICHE, cadre.size.x, HAUTEUR_LIGNE_FICHE)
		_texte(rect, lignes[k][1], JAUNE if k == survolee and lignes[k][0] != -2 else VERT, -1)
		_texte(rect, lignes[k][2], VERT if lignes[k][3] else ROUGE, 1)


## Position du navire en TM, recalage aux 2/3 du rayon, ancre des traînées vraies, portée de vidéo demandée (le cercle
## décentré doit rester couvert : l'échelle supérieure du radar, au besoin).
func _suivre_mouvement() -> void:
	var effectif := _mouvement_effectif()
	if effectif == 2 and _mouvement_vu != 2:
		_ancrer_tm()
	_mouvement_vu = effectif
	if effectif == 2 and not _glisse_navire:
		decalage = _tm_decalage + _monde_vers_ecran(arpa.propre - _tm_origine)
		if decalage.length() >= DECENTRAGE_MAX * R_VIDEO:
			var route := _route_propre() if is_finite(_route_propre()) else hdg
			decalage = -Vector2(sin(route), -cos(route)) * DECENTRAGE_MAX * R_VIDEO * 0.999
			_ancrer_tm()                # recalage : le navire repart à l'opposé de sa route
	var rayon := echelle * MILLE
	var image := _image_trainees()
	if image != 0 and (image != _image_vue or not is_finite(_ancre.x) or _ancre_echelle != echelle
			or (image == 1 and arpa.propre.distance_to(_ancre) > ANCRE_MAX * rayon)):
		_ancre = arpa.propre
		_ancre_echelle = echelle
		_vue_vraies.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	if image == 2:
		_ancre = arpa.propre            # image centrée sur le CCRP : un texel garde la position de son écho par rapport à lui
	_image_vue = image
	# Cercle vidéo couvert depuis l'antenne (CCRP décentré, plus le bras de levier), à MARGE_COUVERTURE près.
	var besoin := echelle * (1.0 + (decalage + _levier_ecran()).length() / R_VIDEO - MARGE_COUVERTURE)
	var portee: float = ECHELLES[-1]
	for e: float in ECHELLES:
		if e >= besoin - 1e-6:
			portee = e
			break
	if portee != _portee_demandee and not _navire().is_empty():
		_portee_demandee = portee
		# Durée de l'impulsion gardée à cette échelle : celle choisie, sinon celle que le serveur prend à l'échelle affichée.
		_envoyer(null, portee * MILLE, impulsion_choisie if impulsion_choisie > 0.0 or portee == echelle
				else float(IMPULSION_ECHELLE.get(echelle, 0.0)))


## Image du fond des traînées (trainees_vraies.gdshader) : 0 aucune (traînées relatives sur l'image polaire, en H UP, où
## l'antenne est fixe par rapport au CCRP) ; 1 traînées vraies (RM(T), TM), image ancrée sur le fond ; 2 traînées
## relatives en N UP (RM(R)), image centrée sur le CCRP qu'elle suit : chaque écho y est rapporté au CCRP par le bras de
## levier tourné du cap de son rayon, comme la vidéo.
func _image_trainees() -> int:
	if trainees == 0:
		return 0
	if _mouvement_effectif() != 0:
		return 1
	return 2 if nord_en_haut else 0


## Antenne de l'émetteur choisi vue du CCRP (m, Est, Nord vrais), au cap qui oriente la vidéo (cap porté par les rayons
## en N UP, gyro en H UP) ; nulle sans cap.
func _levier_monde() -> Vector2:
	return arpa.levier(_cap_video() if nord_en_haut else hdg)


## Antenne de l'émetteur choisi vue du CCRP dans le repère de référence : origine de la vidéo en _navire_ecran() + ce
## décalage ; fixe en H UP (bras de levier sur l'avant et sur tribord), tourné du cap de la vidéo en N UP.
func _levier_ecran() -> Vector2:
	var cap := _cap_video() if nord_en_haut else 0.0
	return Vector2(arpa.bras.y, -arpa.bras.x).rotated(cap if is_finite(cap) else 0.0) * R_VIDEO \
			/ (_echelle_affichee() * MILLE)


func _ancrer_tm() -> void:
	_tm_origine = arpa.propre
	_tm_decalage = decalage


## Vecteur du fond (m, Est, Nord) → vecteur à l'écran (unités de référence).
func _monde_vers_ecran(v: Vector2) -> Vector2:
	var a := atan2(v.x, v.y) - (0.0 if nord_en_haut else hdg)
	return Vector2(sin(a), -cos(a)) * v.length() / (echelle * MILLE) * R_VIDEO


func _choisir_mouvement(i: int) -> void:
	if i > 0 and not is_finite(hdg):
		return                          # sans gyro, mouvement relatif seul
	if i == 2 and (not nord_en_haut or not _vitesse_valide()):
		return                          # TM : présentation stabilisée et vitesse propre (UG 5.5)
	mouvement = i


func _max_view() -> void:
	var a := 0.0
	if nord_en_haut:
		a = _route_propre() if is_finite(_route_propre()) else _cap_video()
	decalage = -Vector2(sin(a), -cos(a)) * DECENTRAGE_MAX * R_VIDEO
	_ancrer_tm()


## ARPA : poursuite sur les rayons reçus, cibles abandonnées en veille (UG 7.8), alarmes ; essais (--radar-essai).
func _poursuivre() -> void:
	var bras := _bras_antenne()
	if bras != arpa.bras:
		print("PHILEAS radar : antenne %s à x %.2f m, y %.2f m du CCRP" % [EMETTEURS[emetteur][0], bras.x, bras.y])
		arpa.bras = bras
	var vitesse := _vitesse_propre()
	arpa.mesures(hdg, vitesse if is_finite(vitesse.x) else Vector2.ZERO, "%d %s %s %s %s" % [mode_vitesse,
			is_finite(vitesse.x), vitesse_manuelle, set_courant, derive])
	if not emission:
		arpa.abandonner_tout()
	elif is_finite(video.portee):
		while not _acquisitions_essai.is_empty() and video.heure >= float(_acquisitions_essai[0][0]) and is_finite(hdg):
			var a: Array = _acquisitions_essai.pop_front()
			var rel := deg_to_rad(float(a[1])) + hdg
			_acquerir_vrai(Vector2(sin(rel), cos(rel)) * float(a[2]) * MILLE)
		arpa.mettre_a_jour(video)
	if arpa.cible(cible_fiche) == null:
		cible_fiche = 0
	while not _reglage_essai.is_empty() and video.heure >= float(_reglage_essai[0][0]):
		var nom: String = _reglage_essai.pop_front()[1]
		if nom == "maxview":
			_max_view()
			continue
		if nom.begins_with("pave:"):
			_ouvrir_pave(nom.get_slice(":", 1), TABLE_EBL)
			_pave_texte = nom.get_slice(":", 2)
			continue
		if nom.begins_with("essai:"):
			appliquer_essai(nom.get_slice(":", 1) + "=" + nom.get_slice(":", 2))   # « essai:cle:valeur » à l'heure dite
			continue
		if nom.begins_with("glisser:"):
			_glisser_essai(Vector2(nom.get_slice(":", 1).to_float(), nom.get_slice(":", 2).to_float()),
					Vector2(nom.get_slice(":", 3).to_float(), nom.get_slice(":", 4).to_float()))
			continue
		if nom.begins_with("clic_droit:"):
			_souris = Vector2(nom.get_slice(":", 1).to_float(), nom.get_slice(":", 2).to_float())
			_clic_droit(Vector2.ZERO)
			if _dans_ppi(_souris):
				print("PHILEAS radar : curseur %s | GPS %.7f %.7f, SOG %.2f KT, heure %.1f s" % [
						" | ".join(_lignes_curseur()), lat_gps, lon_gps, sog / NOEUD, video.heure])
			continue
		if nom.begins_with("clic:"):
			_souris = Vector2(nom.get_slice(":", 1).to_float(), nom.get_slice(":", 2).to_float())
			_clic_gauche()              # essais : clic gauche simulé au point de référence donné
			continue
		if nom.begins_with("pi_") and pi_lignes.is_empty():
			continue
		_commencer_reglage(nom)
		_reglage_ms = Time.get_ticks_msec() + 3600000   # essais : réglage tenu ouvert pour la capture
	# Alarmes réévaluées avec la poursuite (tous les RAYONS_PAR_ESSAI rayons), pas à chaque image.
	if not emission or video.rayons_recus - _rayons_alarmes >= Arpa.RAYONS_PAR_ESSAI or video.rayons_recus < _rayons_alarmes:
		_rayons_alarmes = video.rayons_recus
		var presentes := {}
		for c in arpa.cibles:
			if c.perdue:
				presentes["perdue:%d" % c.numero] = true
			elif _dangereuse(c):
				presentes["cpa:%d" % c.numero] = true
		if arpa.cibles.size() >= Arpa.NUMERO_MAX:
			presentes["plein"] = true
		if _cap_perdu_ms >= 0:
			presentes["compas"] = true
		if _mesures_recues and mode_vitesse == 0 and not is_finite(sog):
			presentes["nav"] = true
		if _mesures_recues and mode_vitesse == 1 and not is_finite(u_eau):
			presentes["loch"] = true
		if emission and _mouvement_effectif() == 2 and decalage.length() > TM_ALERTE * R_VIDEO \
				and decalage.dot(_monde_vers_ecran(arpa.vitesse_propre)) > 0.0:
			presentes["tm"] = true          # navire qui s'éloigne du centre, recalage proche
		for cle: String in alarmes.keys():
			if not presentes.has(cle):
				alarmes.erase(cle)          # condition disparue : alarme effacée (UG 13.2)
		for cle: String in presentes:
			if not alarmes.has(cle):
				alarmes[cle] = false
	if video.heure >= _acquitter_essai:
		for cle: String in alarmes.keys():
			_acquitter(cle)
	if _bilan_arpa and Time.get_ticks_msec() - _bilan_ms >= 20000:
		_bilan_ms = Time.get_ticks_msec()
		var tours := 20.0 / video.periode
		print("ARPA bilan : %d cibles, %d extractions, %.2f ms par tour d'antenne" % [arpa.cibles.size(),
				arpa.extractions, arpa.cout_us / 1000.0 / tours])
		arpa.cout_us = 0
		arpa.extractions = 0


## Buzzer (UG 13.2–13.3) : bip tant qu'une alarme n'est pas acquittée, BUZZER sur ON ; chaque changement au journal.
func _sonner() -> void:
	var affichee := _alarme_affichee()
	_sons.bip = buzzer and not affichee.is_empty()
	var etat := "alarme %s, buzzer %s (BUZZER %s" % ["aucune" if affichee.is_empty() else affichee,
			"marche" if _sons.bip else "arrêt", "ON" if buzzer else "OFF"]
	if etat != _buzzer_journal:
		_buzzer_journal = etat
		print("PHILEAS radar : %s, heure %.1f s)" % [etat, video.heure])


## Écran masqué (_process arrêté) : buzzer coupé.
func _notification(quoi: int) -> void:
	if quoi == NOTIFICATION_VISIBILITY_CHANGED and _sons != null and not is_visible_in_tree():
		_sons.bip = false
		_buzzer_journal = ""


## Alarmes acquittées, par priorité, ALARMES_LISTE au plus (UG 13.3).
func _alarmes_acquittees() -> Array:
	var liste := alarmes.keys().filter(func(cle: String) -> bool: return alarmes[cle])
	liste.sort_custom(func(a: String, b: String) -> bool:
		return ALARMES[a.get_slice(":", 0)][0] < ALARMES[b.get_slice(":", 0)][0])
	return liste.slice(0, ALARMES_LISTE)


func _rect_menu_alarmes() -> Rect2:
	return Rect2(MENU_ALARMES, Vector2((ZONES["alarme"] as Rect2).size.x,
			(1 + _alarmes_acquittees().size()) * HAUTEUR_LIGNE_FICHE))


## Alarme acquittée ; LOST TARGET acquittée : la cible est abandonnée, son numéro n'est pas repris avant le maximum
## (UG 7.12 ; la notice ne dit rien de l'acquittement d'une cible perdue : décision d'ETDEL, 14/11/2026).
func _acquitter(cle: String) -> void:
	if cle.begins_with("perdue:"):
		arpa.abandonner(int(cle.get_slice(":", 1)))
		alarmes.erase(cle)
	else:
		alarmes[cle] = true


## Essais : glisser à la souris de a à b (unités de référence) par les mêmes événements que la souris réelle.
func _glisser_essai(a: Vector2, b: Vector2) -> void:
	var bouton := InputEventMouseButton.new()
	bouton.button_index = MOUSE_BUTTON_LEFT
	bouton.pressed = true
	bouton.position = _origine + a * _e
	_gui_input(bouton)
	for k in range(1, 11):
		var mouvement_souris := InputEventMouseMotion.new()
		mouvement_souris.position = _origine + a.lerp(b, k / 10.0) * _e
		_gui_input(mouvement_souris)
	var relache := bouton.duplicate() as InputEventMouseButton
	relache.pressed = false
	relache.position = _origine + b * _e
	_gui_input(relache)


func _dangereuse(c: Arpa.Cible) -> bool:
	if not arpa.vecteur_pret(c):
		return false
	var cpa := arpa.cpa_tcpa(c, video.heure)
	return cpa.x < cpa_limite * MILLE and cpa.y > 0.0 and cpa.y < tcpa_limite * 60.0


## Acquisition manuelle sur un point relatif à l'antenne (m, Est, Nord vrais ; arpa.acquerir) : en émission, avec le
## gyro, sur les échelles de 0,5 mille et plus, à 0,25 mille et plus de l'antenne (UG 7.8, 7.12).
func _acquerir_vrai(point: Vector2) -> void:
	if not emission or not is_finite(hdg) or not is_finite(video.portee) or _echelle_affichee() < 0.5 \
			or point.length() < Arpa.DISTANCE_ESTIME:
		return
	var numero := arpa.acquerir(point, video.heure)
	if numero > 0 and cible_fiche == 0:
		cible_fiche = numero            # ESTIME : la première cible acquise va dans la fiche vide


## Alarme affichée : la plus forte non acquittée (UG 13.3) ; "" : aucune.
func _alarme_affichee() -> String:
	var choisie := ""
	for cle: String in alarmes:
		if not alarmes[cle] and (choisie.is_empty() or ALARMES[cle.get_slice(":", 0)][0]
				< ALARMES[choisie.get_slice(":", 0)][0]):
			choisie = cle
	return choisie


func _clignote() -> bool:
	return Time.get_ticks_msec() % CLIGNOTEMENT[0] < CLIGNOTEMENT[1]


func _regler(nom: String, valeur: Variant) -> void:
	for materiau in _materiaux:
		materiau.set_shader_parameter(nom, valeur)


## État de l'émetteur envoyé au serveur dès que la fenêtre suit un navire (et à chaque reconnexion).
func _regler_emetteur() -> void:
	var navire := _navire()
	if navire != _navire_regle:
		_navire_regle = navire
		if not navire.is_empty():
			_envoyer(emission, null, impulsion_choisie, emetteur, afc, accord)
			_portee_demandee = NAN          # portée envoyée par _suivre_mouvement


## Bras de levier (x avant, y tribord, m depuis O) de l'antenne de l'émetteur choisi (navires[].radars : TX A, TX B) ;
## nul sans le champ (serveur ancien) : l'ARPA ne compense rien.
func _bras_antenne() -> Vector2:
	if _navire().is_empty() or client.navires == null:
		return Vector2.ZERO
	var description: Protocole.DescriptionNavire = client.navires.navire(_navire())
	if description == null or emetteur >= description.radars.size():
		return Vector2.ZERO
	return Vector2(description.radars[emetteur]["x"], description.radars[emetteur]["y"])


func _navire() -> String:
	if client == null or not client.session_etablie():
		return ""
	return client.navire_conduit


func _envoyer(emission_v: Variant, portee_v: Variant, impulsion_v: Variant, emetteur_v: Variant = null,
		afc_v: Variant = null, accord_v: Variant = null) -> void:
	if not _navire().is_empty():
		client.envoyer_radar(_navire(), emission_v, portee_v, impulsion_v, emetteur_v, afc_v, accord_v, port_video)


## Mesures du navire de la cabine (flux instruments et NMEA ; null : aucune) : cap du gyro, SOG et COG du GPS, vitesses
## eau du loch (VBW : avant, et tribord au milieu, moyenne de l'avant et de l'arrière quand il donne les deux) ; sources
## présentes à bord.
func afficher_navire(navire: Protocole.EtatNavire) -> void:
	_mesures_recues = _mesures_recues or navire != null
	hdg = navire.cap_vrai if navire != null else NAN
	if video.heure >= _panne_gyro_essai:
		hdg = NAN                       # essais : panne du gyro simulée à l'entrée de l'écran
	if is_finite(hdg):
		_hdg_dernier = hdg
		_cap_perdu_ms = -1
	elif _mesures_recues and _cap_perdu_ms < 0:
		_cap_perdu_ms = Time.get_ticks_msec()   # défaut du compas (UG 4.2)
	sog = navire.vitesse_fond if navire != null else NAN
	cog = navire.route_fond if navire != null else NAN
	lat_gps = navire.lat if navire != null else NAN
	lon_gps = navire.lon if navire != null else NAN
	if video.heure >= _panne_gps_essai:
		sog = NAN                       # essais : panne du GPS simulée à l'entrée de l'écran
		cog = NAN
		lat_gps = NAN
		lon_gps = NAN
	var loch: Dictionary = navire.mesures.get(Protocole.INSTRUMENT_LOCH, {}) if navire != null else {}
	u_eau = _grandeur(loch, "u_eau")
	var travers := [_grandeur(loch, "v_eau_avant"), _grandeur(loch, "v_eau_arriere")].filter(
			func(x: float) -> bool: return is_finite(x))
	v_eau = (travers[0] + travers[-1]) / 2.0 if not travers.is_empty() else NAN
	if navire != null:
		gps_a_bord = navire.instruments.has(Protocole.INSTRUMENT_GPS)
		loch_a_bord = navire.instruments.has(Protocole.INSTRUMENT_LOCH)


static func _grandeur(mesures: Dictionary, cle: String) -> float:
	var valeur: Variant = mesures.get(cle)
	return float(valeur) if typeof(valeur) in [TYPE_FLOAT, TYPE_INT] else NAN


## Durée des traînées (s) à l'échelle `milles` (indice de TRAINEES ; 0 : aucune).
static func duree_trainees(milles: float, indice: int) -> float:
	if indice == 3:
		return DUREE_PERM
	if indice == 0:
		return 0.0
	for ligne: Array in DUREES_TRAINEES:
		if milles <= float(ligne[0]) + 1e-6:
			return float(ligne[indice])
	return 0.0


## Code SP, MP ou LP d'une impulsion (s) ; "" : inconnue.
static func code_impulsion(duree: float) -> String:
	if not is_finite(duree) or duree <= 0.0:
		return ""
	return "SP" if duree < 0.2e-6 else ("MP" if duree < 0.6e-6 else "LP")


## Impulsions permises à l'échelle `milles` : [[code, durée (s)]].
static func impulsions_permises(milles: float) -> Array:
	var permises := []
	for i: Array in IMPULSIONS:
		if milles >= float(i[1]) - 1e-6 and milles <= float(i[2]) + 1e-6:
			permises.append([i[0], float(i[3]) if milles <= float(i[4]) + 1e-6 else float(i[5])])
	return permises


## Échelle affichée (milles) : celle choisie ; le PPI rapporte la vidéo reçue, de portée égale ou supérieure, à cette
## échelle (ppi.gdshader, `rapport`).
func _echelle_affichee() -> float:
	return echelle


# --- Repères ---------------------------------------------------------------------------------------------------------

func _p(v: Vector2) -> Vector2:
	return _origine + v * _e


func _rect(r: Rect2) -> Rect2:
	return Rect2(_p(r.position), r.size * _e)


## Cap entre l'écran et le nord en nord en haut : cap porté par la vidéo, à défaut le gyro.
func _cap_video() -> float:
	return video.cap if is_finite(video.cap) else hdg


## Relèvement vrai d'un gisement à l'écran (rad ; NAN sans cap).
func _vrai(ecran: float) -> float:
	return fposmod(ecran, TAU) if nord_en_haut else fposmod(ecran + hdg, TAU)


func _relatif(ecran: float) -> float:
	return fposmod(ecran - _cap_video(), TAU) if nord_en_haut else fposmod(ecran, TAU)


func _ecran_ebl(i: int) -> float:
	var v: float = ebl_valeur[i]
	if ebl_vrai[i]:
		return v if nord_en_haut else v - hdg
	return v + _cap_video() if nord_en_haut else v


func _poser_ebl(i: int, ecran: float) -> void:
	ebl_vrai[i] = is_finite(_vrai(ecran))
	ebl_valeur[i] = _vrai(ecran) if ebl_vrai[i] else _relatif(ecran)


## Gisement à l'écran (rad, 0 en haut, sens horaire) et distance (m) d'un point de référence.
func _polaire(point: Vector2) -> Vector2:
	var d := point - _navire_ecran()
	return Vector2(fposmod(atan2(d.x, -d.y), TAU), d.length() / R_VIDEO * _echelle_affichee() * MILLE)


func _dans_ppi(point: Vector2) -> bool:
	return point.distance_to(CENTRE) <= R_VIDEO


# --- Commande à la souris --------------------------------------------------------------------------------------------

func _gui_input(evenement: InputEvent) -> void:
	if evenement is InputEventMouseMotion:
		_souris = ((evenement as InputEventMouseMotion).position - _origine) / _e
		if not _reglage.is_empty():
			_reglage_ms = Time.get_ticks_msec()
		if _glisse_navire:
			decalage = (_souris - CENTRE).limit_length(DECENTRAGE_MAX * R_VIDEO)
			_ancrer_tm()
		if not _glisse_pi.is_empty():
			_tirer_pi()
		_survol = _zone(_souris)
		mouse_default_cursor_shape = Control.CURSOR_CROSS if _dans_ppi(_souris) else Control.CURSOR_ARROW
		_suivre_reglage()
	elif evenement is InputEventMouseButton:
		var bouton := evenement as InputEventMouseButton
		_souris = (bouton.position - _origine) / _e
		if bouton.button_index == MOUSE_BUTTON_WHEEL_UP or bouton.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			if bouton.pressed and not _reglage.is_empty():
				_molette(1.0 if bouton.button_index == MOUSE_BUTTON_WHEEL_UP else -1.0, bouton.shift_pressed)
		elif bouton.button_index == MOUSE_BUTTON_LEFT and bouton.pressed and not _pave.is_empty():
			_clic_pave()
		elif bouton.button_index == MOUSE_BUTTON_LEFT:
			if bouton.pressed:
				_clic_gauche()
			else:
				hl_tenu = false
				_glisse_navire = false
				_glisse_pi = ""
				_limite_vue = ""
				if _glisse:
					_glisse = false
					_reglage = ""
		elif bouton.button_index == MOUSE_BUTTON_RIGHT and bouton.pressed:
			_clic_droit(bouton.global_position)
	accept_event()


func _zone(point: Vector2) -> String:
	if menu_vitesse and _rect_menu_vitesse().has_point(point):
		return "menu_vitesse"
	if menu_alarmes and _rect_menu_alarmes().has_point(point):
		return "menu_alarmes"
	if pi_menu and CADRE_MENU.has_point(point):
		return "menu_pi"
	if cibles_menu and CADRE_MENU.has_point(point):
		return "menu_cibles"
	if (pi_menu or cibles_menu) and TOUCHE_SORTIE.has_point(point):
		return "sortie"
	for nom: String in ZONES:
		if (ZONES[nom] as Rect2).has_point(point):
			return nom
	if TABLE_EBL.has_point(point):
		var ligne := clampi(int((point.y - TABLE_EBL.position.y) / (TABLE_EBL.size.y / 4.0)), 0, 3)
		var partie := "valeur" if point.x >= TABLE_EBL.position.x + COLONNE_VALEUR else "nom"
		return "%s%d_%s" % ["ebl" if ligne % 2 == 0 else "vrm", ligne / 2, partie]
	return "ppi" if _dans_ppi(point) else ""


func _clic_gauche() -> void:
	if not _reglage.is_empty():
		_reglage = ""                   # valider
		return
	var zone := _zone(_souris)
	if menu_vitesse:
		menu_vitesse = false            # menu fermé par tout clic ; une ligne choisie s'applique
		if zone == "menu_vitesse":
			_clic_menu_vitesse()
		return
	if menu_alarmes:
		# Ligne BUZZER : bascule, le menu reste ouvert (fermé au clic droit, UG 13.3) ; ailleurs : menu fermé.
		if zone == "menu_alarmes" and _souris.y < MENU_ALARMES.y + HAUTEUR_LIGNE_FICHE:
			buzzer = not buzzer
		elif zone != "menu_alarmes":
			menu_alarmes = false
		return
	match zone:
		"tx":
			_ouvrir_liste_emetteur()
		"tune":
			if emission and not afc:
				_commencer_reglage("tune")   # barre du haut : commande ; du bas : indicateur (UG 3.16)
		"afc":
			afc = not afc
			_envoyer(null, null, null, null, afc, accord)
		"sog":
			var x := _souris.x - (ZONES["sog"] as Rect2).position.x
			if x >= 167.0:
				menu_vitesse = true     # menu des modes de vitesse (UG 4.6)
			elif x >= 52.0 and mode_vitesse == 2:
				_commencer_reglage("vitesse")   # vitesse MANUAL (UG 4.7)
		"plus", "moins":
			_changer_echelle(ECHELLES.find(echelle) + (1 if zone == "plus" else -1))
		"range":
			_commencer_reglage("echelle")
		"rr":
			cercles = not cercles
		"emission":
			emission = not emission
			pi_affiche = false              # UG 11.2
			_envoyer(emission, null, null)
		"impulsion":
			if emission:                    # touche absente en veille (UG 3.6)
				_impulsion_suivante()
		"presentation":
			if nord_en_haut or is_finite(hdg):
				_presenter(not nord_en_haut)
				if not nord_en_haut and mouvement == 2:
					mouvement = 1           # en H UP, mouvement relatif seul (UG 5.5)
		"trails":
			# Éteintes : un clic les rallume à la dernière durée ; allumées : clic sur la durée (à droite), réglage à la
			# molette ; clic droit sur la case : OFF (demande d'ETDEL).
			if trainees == 0:
				_choisir_trainees(trainees_choisies - 1)
			elif _souris.x >= (ZONES["trails"] as Rect2).position.x + LIBELLE_TRAILS:
				_commencer_reglage("trainees")
		"gain":
			_commencer_reglage(zone)
		"rain", "sea":
			if not automatique:
				_commencer_reglage(zone)
		"mode":
			automatique = not automatique
		"hl":
			hl_tenu = true
		"ppi":
			# Cible sous le curseur : dans la fiche (UG 7.20) ; sinon EBL ou VRM saisi ; sinon acquisition (UG 7.12).
			var numero := _cible_proche(_souris)
			if numero > 0:
				cible_fiche = numero
				fiche_multi = 0
			elif _souris.distance_to(_navire_ecran()) <= PRISE_NAVIRE:
				_glisse_navire = true       # décentrage à la souris (UG 3.20)
			elif pi_menu and pi_affiche and _saisir_pi():
				pass
			elif not _saisir_dans_ppi() and emission and is_finite(hdg):
				var polaire := _polaire(_souris)    # depuis le CCRP, rapporté à l'antenne
				var vrai := polaire.x + hdg - (_cap_video() if nord_en_haut else 0.0)
				_acquerir_vrai(Vector2(sin(vrai), cos(vrai)) * polaire.y - arpa.levier(hdg))
		"alarme":
			var cle := _alarme_affichee()
			if not cle.is_empty():
				_acquitter(cle)             # la suivante prend sa place (UG 13.3)
		"vecteurs_mode":
			if emission:
				vecteurs_vrais = not vecteurs_vrais
		"mouvement":
			_choisir_mouvement(1 if mouvement != 1 else 2)   # RM(R) → RM(T) ; puis RM(T) ↔ TM (UG 5.5)
		"centre":
			decalage = Vector2.ZERO
			_ancrer_tm()
		"pi":
			pi_menu = true
			cibles_menu = false
		"target":
			cibles_menu = true
			pi_menu = false
		"sortie":
			pi_menu = false                 # EXIT INDEX LINES, EXIT TARGET
			cibles_menu = false
			pi_retrait = false
		"menu_pi":
			_clic_menu_pi()
		"menu_cibles":
			_clic_menu_cibles()
		"vecteurs_duree":
			if emission:
				_commencer_reglage("vecteurs")
		"fiche":
			_clic_fiche()
		_:
			if zone.ends_with("_nom"):
				_basculer_synthetique(zone)
			elif zone.ends_with("_valeur") and _synthetique_actif(zone.left(4)):
				_commencer_reglage(zone.left(4))


## Pavé ouvert : chiffres, point, effacement, Entrée et Échap du clavier aussi.
func _input(evenement: InputEvent) -> void:
	if _pave.is_empty() or not evenement is InputEventKey or not (evenement as InputEventKey).pressed:
		return
	var touche := evenement as InputEventKey
	var code := touche.keycode
	if code >= KEY_0 and code <= KEY_9:
		_touche_pave(str(code - KEY_0))
	elif code >= KEY_KP_0 and code <= KEY_KP_9:
		_touche_pave(str(code - KEY_KP_0))
	elif code in [KEY_PERIOD, KEY_KP_PERIOD, KEY_COMMA]:
		_touche_pave(".")
	elif code == KEY_BACKSPACE:
		_touche_pave("DEL")
	elif code in [KEY_ENTER, KEY_KP_ENTER]:
		_touche_pave("ENTER")
	elif code == KEY_ESCAPE:
		_touche_pave("CANCEL")
	else:
		return
	get_viewport().set_input_as_handled()


## Ouvre le pavé pour la valeur `nom`, sous la case `case` (unités de référence), dans l'écran.
func _ouvrir_pave(nom: String, case: Rect2) -> void:
	_pave = nom
	_pave_texte = ""
	var taille := Vector2(4 * PAS_PAVE.x + 4, 5 * PAS_PAVE.y + 4)
	var y := case.end.y if case.end.y + taille.y <= HAUTEUR_REF else case.position.y - taille.y
	_pave_origine = Vector2(clampf(case.end.x - taille.x, 0.0, LARGEUR_REF - taille.x), y)


func _rect_touche(ligne: int, colonne: int) -> Rect2:
	var largeur := TOUCHE_PAVE.x + (PAS_PAVE.x if TOUCHES_PAVE[ligne][colonne] in ["ENTER", "CANCEL"] else 0.0)
	return Rect2(_pave_origine + Vector2(2, 2) + Vector2(colonne, ligne + 1) * PAS_PAVE, Vector2(largeur, TOUCHE_PAVE.y))


func _clic_pave() -> void:
	for ligne in TOUCHES_PAVE.size():
		for colonne in 4:
			if TOUCHES_PAVE[ligne][colonne] != "" and _rect_touche(ligne, colonne).has_point(_souris):
				_touche_pave(TOUCHES_PAVE[ligne][colonne])
				return
	if not Rect2(_pave_origine, Vector2(4 * PAS_PAVE.x + 4, 5 * PAS_PAVE.y + 4)).has_point(_souris):
		_pave = ""                      # clic hors du pavé : fermé sans rien changer


func _touche_pave(touche: String) -> void:
	match touche:
		"DEL":
			_pave_texte = _pave_texte.left(-1)
		"CANCEL":
			if _pave in ["set", "derive"]:
				set_courant = NAN       # SET et DRIFT remis en tirets (UG 4.8)
				derive = NAN
			_pave = ""
		"ENTER":
			_valider_pave()
		".":
			if not "." in _pave_texte:
				_pave_texte += "."
		_:
			if _pave_texte.length() < 6:
				_pave_texte += touche


## Saisie bornée : hors de l'étendue, refusée avec un message ; sinon appliquée et le pavé fermé.
func _valider_pave() -> void:
	var cle := _pave.left(3) if _pave.left(3) in ["ebl", "vrm"] else _pave
	var bornes: Array = BORNES_PAVE[cle]
	var v := _pave_texte.to_float()
	if _pave_texte.is_empty() or _pave_texte == "." or v < float(bornes[0]) or v > float(bornes[1]):
		_aide = "ENTRY OUT OF RANGE %s - %s" % [str(bornes[0]), str(bornes[1])]
		_aide_ms = Time.get_ticks_msec()
		_pave_texte = ""
		return
	var i := int(_pave.right(1))
	match cle:
		"ebl":
			ebl_valeur[i] = deg_to_rad(v)
		"vrm":
			vrm_distance[i] = v * MILLE
		"vecteurs":
			duree_vecteurs = v
		"cpa":
			cpa_limite = v
		"tcpa":
			tcpa_limite = v
		"tune":
			accord = v / 100.0
		"vitesse":
			vitesse_manuelle = v
		"set":
			_set_saisi = deg_to_rad(v)
			_pave = "derive"            # puis le DRIFT, au même pavé
			_pave_texte = ""
			return
		"derive":
			set_courant = _set_saisi
			derive = v * NOEUD
		"pi_d", "pi_g":
			if pi_edition >= 0 and pi_edition < pi_lignes.size():
				var ligne: Dictionary = pi_lignes[pi_edition]
				if cle == "pi_d":
					ligne["d"] = (-1.0 if float(ligne["d"]) < 0.0 else 1.0) * v * MILLE
				else:
					ligne["g"] = deg_to_rad(v)
	_pave = ""


func _dessiner_pave() -> void:
	if _pave.is_empty():
		return
	var cadre := Rect2(_pave_origine, Vector2(4 * PAS_PAVE.x + 4, 5 * PAS_PAVE.y + 4))
	_dessus.draw_rect(_rect(cadre), FOND)
	_dessus.draw_rect(_rect(cadre), VERT, false, maxf(1.0, _e))
	var ligne_saisie := Rect2(_pave_origine + Vector2(2, 2), Vector2(4 * PAS_PAVE.x, TOUCHE_PAVE.y))
	if _pave in ["set", "derive"]:
		_texte(ligne_saisie, "SET" if _pave == "set" else "DRIFT", VERT, -1)   # deux valeurs au même pavé
	_texte(ligne_saisie, _pave_texte + "_", JAUNE, 1)
	for ligne in TOUCHES_PAVE.size():
		for colonne in 4:
			var touche: String = TOUCHES_PAVE[ligne][colonne]
			if touche != "":
				var rect := _rect_touche(ligne, colonne)
				_dessus.draw_rect(_rect(rect), BLANC if rect.has_point(_souris) else VERT, false, maxf(1.0, _e))
				_texte(rect, touche, VERT)


func _clic_droit(position_ecran: Vector2) -> void:
	var zone := _zone(_souris)
	if not _pave.is_empty():
		_pave = ""                      # clic droit : pavé fermé sans rien changer
	elif not _reglage.is_empty():
		_annuler_reglage()
	elif menu_vitesse:
		menu_vitesse = false
	elif menu_alarmes:
		menu_alarmes = false            # UG 13.3
	elif zone == "alarme":
		menu_alarmes = true             # Alarm Facilities (UG 13.3)
	elif zone == "tune" and emission and not afc:
		_ouvrir_pave("tune", ZONES["tune"])
	elif zone == "sog" and mode_vitesse == 2 and _souris.x - (ZONES["sog"] as Rect2).position.x < 167.0:
		_ouvrir_pave("vitesse", ZONES["sog"])
	elif zone.ends_with("_valeur") and _synthetique_actif(zone.left(4)):
		var ligne := 2 * int(zone.substr(3, 1)) + (0 if zone.begins_with("ebl") else 1)
		var hauteur := TABLE_EBL.size.y / 4.0
		_ouvrir_pave(zone.left(4), Rect2(TABLE_EBL.position.x + COLONNE_VALEUR, TABLE_EBL.position.y + ligne * hauteur,
				TABLE_EBL.size.x - COLONNE_VALEUR, hauteur))
	elif zone == "vecteurs_duree" and emission:
		_ouvrir_pave("vecteurs", ZONES["vecteurs_duree"])
	elif zone == "trails" and trainees > 0 and _souris.x >= (ZONES["trails"] as Rect2).position.x + LIBELLE_TRAILS:
		_liste_trainees.position = Vector2i(position_ecran)   # SHORT, LONG, PERM, OFF, RESET (UG 5.9)
		_liste_trainees.popup()
	elif zone == "trails":
		trainees = 0                    # OFF ; la durée est gardée pour le prochain clic gauche
	elif zone == "ppi" and _cible_proche(_souris) > 0:
		arpa.abandonner(_cible_proche(_souris))   # UG 7.12
	elif zone == "mouvement":
		_liste_mouvement.position = Vector2i(position_ecran)
		_liste_mouvement.popup()
	elif zone == "centre":
		_liste_centre.position = Vector2i(position_ecran)
		_liste_centre.popup()
	elif zone == "pi":
		pi_affiche = not pi_affiche and not pi_lignes.is_empty()
	elif zone == "target":
		cibles_affichees = not cibles_affichees   # TARGET DISPLAY (UG 8.2)
	elif zone == "impulsion" and emission:
		_ouvrir_liste_impulsion()
	elif zone == "menu_cibles" and _ligne_menu() == 5:
		for i in IDS_CIBLES.size():
			_liste_id.set_item_as_radio_checkable(i, true)
			_liste_id.set_item_checked(i, i == id_cibles)
		_liste_id.position = Vector2i(get_screen_position() + _p(_ligne_cadre(6).position))
		_liste_id.popup()
	elif zone == "menu_cibles" and _ligne_menu() in [2, 3]:
		_ouvrir_pave("cpa" if _ligne_menu() == 2 else "tcpa", _ligne_cadre(_ligne_menu()))
	elif zone == "menu_pi" and pi_edition >= 0 and _ligne_menu_pi() in [7, 8]:
		_ouvrir_pave("pi_d" if _ligne_menu_pi() == 7 else "pi_g", _ligne_cadre(_ligne_menu_pi()))
	elif zone == "fiche" and emission and _ligne_fiche() == 0:
		_liste_fiche.position = Vector2i(position_ecran)
		_liste_fiche.popup()
	elif zone == "fiche" and emission and fiche_multi == 0 and _ligne_fiche() in [3, 4]:
		_ouvrir_pave("cpa" if _ligne_fiche() == 3 else "tcpa", _ligne_cadre(_ligne_fiche()))   # UG 7.21


## Ligne k de la fiche ou d'un menu (même cadre), en unités de référence.
func _ligne_cadre(k: int) -> Rect2:
	return Rect2(CADRE_MENU.position.x, CADRE_MENU.position.y + k * HAUTEUR_LIGNE_FICHE, CADRE_MENU.size.x,
			HAUTEUR_LIGNE_FICHE)


## Clic gauche dans la fiche : en-tête, affichage suivant (SINGLE, BY CPA, BY RANGE ; la liste au clic droit ; ETDEL) ;
## ligne CPA ou TCPA : la limite en jaune tant que le bouton est tenu, rien ne se règle (pavé au clic droit ; molette dans
## TARGET > LIMITS & SETTINGS) ; ligne d'une multicible : fiche de cette cible (UG 7.22).
func _clic_fiche() -> void:
	if not emission:
		return
	var ligne := _ligne_fiche()
	if ligne == 0:
		fiche_multi = (fiche_multi + 1) % FICHES.size()   # affichage suivant ; la liste au clic droit (ETDEL)
	elif fiche_multi == 0 and ligne in [3, 4]:
		_limite_vue = "cpa" if ligne == 3 else "tcpa"   # limite montrée tant que le bouton est tenu (UG 7.21)
	elif fiche_multi > 0:
		var liste := _cibles_multi()
		if ligne >= 2 and ligne - 2 < liste.size():
			cible_fiche = (liste[ligne - 2] as Arpa.Cible).numero
			fiche_multi = 0


## Menu des index parallèles (UG 11.3–11.7), ligne cliquée.
func _clic_menu_pi() -> void:
	match _ligne_menu_pi():
		1:
			pi_affiche = not pi_affiche and not pi_lignes.is_empty()
		2:
			if pi_lignes.size() < PI_MAX:
				# Nouvelle ligne par le navire, verticale ou au gisement d'une autre (UG 11.7).
				var g: float = pi_lignes[-1]["g"] if not pi_lignes.is_empty() else 0.0
				pi_lignes.append({"g": g, "d": 0.0, "type": 0})
				pi_edition = pi_lignes.size() - 1
				pi_affiche = true
		3:
			pi_retrait = not pi_retrait     # REMOVE LINE en jaune : clic sur une ligne pour l'ôter
		4:
			if not pi_lignes.is_empty():
				var r: Rect2 = _rect(CADRE_MENU)
				_liste_pi.position = Vector2i(get_screen_position() + r.position + Vector2(0, 5 * HAUTEUR_LIGNE_FICHE * _e))
				_liste_pi.popup()
		5:
			if not pi_lignes.is_empty():
				pi_edition = (pi_edition + 1) % pi_lignes.size()
		6:
			if pi_edition >= 0:
				pi_lignes[pi_edition]["type"] = (int(pi_lignes[pi_edition]["type"]) + 1) % PI_TYPES.size()
		7, 8:
			if pi_edition >= 0:
				_commencer_reglage("pi_d" if _ligne_menu_pi() == 7 else "pi_g")


func _ligne_menu_pi() -> int:
	return _ligne_menu()


func _ligne_menu() -> int:
	return int((_souris.y - CADRE_MENU.position.y) / HAUTEUR_LIGNE_FICHE)


## Menu TARGET : seuils CPA et TCPA à la molette ; CANCEL TRK TARGETS après ACCEPT ; TARGET ID au choix suivant, la
## liste au clic droit (UG 8.4).
func _clic_menu_cibles() -> void:
	match _ligne_menu():
		5:
			id_cibles = (id_cibles + 1) % IDS_CIBLES.size()
		2, 3:
			_commencer_reglage("cpa" if _ligne_menu() == 2 else "tcpa")
		4:
			if not arpa.cibles.is_empty():
				var r: Rect2 = _rect(CADRE_MENU)
				_liste_cibles.position = Vector2i(get_screen_position() + r.position + Vector2(0, 5 * HAUTEUR_LIGNE_FICHE * _e))
				_liste_cibles.popup()


## Pivot (pied de la perpendiculaire depuis le navire) et direction d'un index parallèle, dans le repère de référence.
func _geometrie_pi(ligne: Dictionary) -> Array:
	var g: float = ligne["g"]
	var normale := Vector2(cos(g), sin(g))
	var pivot := _navire_ecran() + normale * float(ligne["d"]) / (echelle * MILLE) * R_VIDEO
	return [pivot, Vector2(sin(g), -cos(g)), normale]


## Ligne d'index sous le curseur : ôtée (REMOVE LINE), ou choisie et tirée (pivot) ou tournée (ailleurs) (UG 11.5).
func _saisir_pi() -> bool:
	for k in pi_lignes.size():
		var geo := _geometrie_pi(pi_lignes[k])
		var pivot: Vector2 = geo[0]
		if absf((_souris - pivot).dot(geo[2])) > PRISE:
			continue
		if pi_retrait:
			pi_lignes.remove_at(k)
			pi_edition = mini(pi_edition, pi_lignes.size() - 1)
			return true
		pi_edition = k
		_pivot_pi = pivot
		_glisse_pi = "distance" if _souris.distance_to(pivot) <= PRISE else "releve"
		return true
	return false


func _tirer_pi() -> void:
	if pi_edition < 0 or pi_edition >= pi_lignes.size():
		return
	var ligne: Dictionary = pi_lignes[pi_edition]
	var metres := echelle * MILLE / R_VIDEO
	if _glisse_pi == "distance":
		ligne["d"] = (_souris - _navire_ecran()).dot(_geometrie_pi(ligne)[2]) * metres
		return
	var v := _souris - _pivot_pi
	if v.length() < 2.0:
		return
	var a := atan2(v.x, -v.y)
	if absf(angle_difference(a, ligne["g"])) > PI / 2.0:
		a += PI
	ligne["g"] = fposmod(a, TAU)
	ligne["d"] = (_pivot_pi - _navire_ecran()).dot(Vector2(cos(a), sin(a))) * metres


## Cibles de la fiche multicible : jusqu'à 6, par CPA croissant (vecteur établi, TCPA positif) ou par distance.
func _cibles_multi() -> Array:
	var t := video.heure
	var liste := []
	for c in arpa.cibles:
		if fiche_multi == 2 or (arpa.vecteur_pret(c) and arpa.cpa_tcpa(c, t).y >= 0.0):
			liste.append(c)
	var cle := func(c: Arpa.Cible) -> float:
		return arpa.cpa_tcpa(c, t).x if fiche_multi == 1 else arpa.relative(c, t).length()
	liste.sort_custom(func(a: Arpa.Cible, b: Arpa.Cible) -> bool: return cle.call(a) < cle.call(b))
	return liste.slice(0, CIBLES_MULTI)


## Liste des traînées (indice de SHORT, LONG, PERM, OFF, RESET) : SHORT à PERM gardent les traînées formées et montrent
## la durée maximale quelques secondes ; RESET garde le mode, efface les traînées et remet le compteur à zéro (UG 5.9).
func _choisir_trainees(i: int) -> void:
	if i == 3:
		trainees = 0
		return
	if i == 4 or trainees == 0:
		_effacer_trainees()
	if i < 3:
		trainees = i + 1
		trainees_choisies = trainees
	_trainees_choix_ms = Time.get_ticks_msec()


func _effacer_trainees() -> void:
	_vue_trainees.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	_vue_vraies.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
	_trainees_debut = video.heure


func _changer_echelle(i: int) -> void:
	i = clampi(i, 0, ECHELLES.size() - 1)
	if ECHELLES[i] != echelle:
		echelle = ECHELLES[i]
		# Impulsion gardée si elle est permise à la nouvelle échelle, sans retour automatique ; sinon celle de l'échelle,
		# choisie par le serveur (UG 3.6, note ; la notice ne dit pas laquelle prend la place).
		var code := _code_impulsion_courante()
		impulsion_choisie = 0.0
		for p: Array in impulsions_permises(echelle):
			if p[0] == code:
				impulsion_choisie = float(p[1])
		_portee_demandee = NAN          # portée et impulsion renvoyées par _suivre_mouvement
		_ancrer_tm()


## Cran de molette sur le réglage en cours (sens +1 ou −1 ; gros : Maj tenue).
func _molette(sens: float, gros: bool) -> void:
	_reglage_ms = Time.get_ticks_msec()
	var i := int(_reglage.right(1))
	if _reglage in REGLAGES:
		_regler_barre(_valeur_barre(_reglage) + sens * float(REGLAGES[_reglage][3 if gros else 2]))
		_base_reglage = _valeur_barre(_reglage)
		_depart_x = _souris.x
	elif _reglage.begins_with("ebl"):
		ebl_valeur[i] = fposmod(snappedf(rad_to_deg(ebl_valeur[i]) + sens * float(PAS_EBL[1 if gros else 0]),
				float(PAS_EBL[0])), 360.0) * PI / 180.0
	elif _reglage.begins_with("pi_"):
		if pi_edition < 0 or pi_edition >= pi_lignes.size():
			return
		var ligne: Dictionary = pi_lignes[pi_edition]
		if _reglage == "pi_g":
			ligne["g"] = fposmod(snappedf(rad_to_deg(ligne["g"]) + sens * float(PAS_EBL[1 if gros else 0]),
					float(PAS_EBL[0])), 360.0) * PI / 180.0
		else:
			var pas: float = PAS_VRM.get(_echelle_affichee(), 0.01)
			ligne["d"] = snappedf(float(ligne["d"]) / MILLE + sens * pas * (10.0 if gros else 1.0), pas) * MILLE
	elif _reglage.begins_with("vrm"):
		var fin: float = PAS_VRM.get(_echelle_affichee(), 0.01)
		vrm_distance[i] = maxf(snappedf(vrm_distance[i] / MILLE + sens * fin * (10.0 if gros else 1.0), fin), 0.0) * MILLE


func _ligne_fiche() -> int:
	return int((_souris.y - (ZONES["fiche"] as Rect2).position.y) / HAUTEUR_LIGNE_FICHE)


## Numéro de la cible dont le symbole est sous le point (référence) ; 0 : aucune.
func _cible_proche(point: Vector2) -> int:
	if not emission or not is_finite(hdg):
		return 0
	var meilleure := PRISE_CIBLE
	var numero := 0
	for c in arpa.cibles:
		var d := _vers_ecran(arpa.relative(c, video.heure)).distance_to(point)
		if d <= meilleure:
			meilleure = d
			numero = c.numero
	return numero


## Code de l'impulsion en cours : celle choisie, sinon celle de la vidéo reçue.
func _code_impulsion_courante() -> String:
	return code_impulsion(video.impulsion if impulsion_choisie == 0.0 else impulsion_choisie)


## Clic gauche (UG 3.6) : SP, MP, LP, MP, SP… parmi les impulsions permises à l'échelle.
func _impulsion_suivante() -> void:
	var permises := impulsions_permises(echelle)
	if permises.is_empty():
		return
	var k := permises.map(func(p: Array) -> String: return p[0]).find(_code_impulsion_courante())
	if k >= 0 and permises.size() > 1:
		if not (k + _sens_impulsion) in range(permises.size()):
			_sens_impulsion = -_sens_impulsion
		k += _sens_impulsion
	impulsion_choisie = float(permises[maxi(k, 0)][1])
	_envoyer(null, null, impulsion_choisie)


## Liste au clic droit (UG 3.6) : SP, MP, LP, l'impulsion en cours cochée.
func _ouvrir_liste_impulsion() -> void:
	var actuel := _code_impulsion_courante()
	for i in IMPULSIONS.size():
		_liste_impulsion.set_item_as_radio_checkable(i, true)
		_liste_impulsion.set_item_checked(i, IMPULSIONS[i][0] == actuel)
	var case: Rect2 = ZONES["impulsion"]
	_liste_impulsion.position = Vector2i(get_screen_position() + _p(Vector2(case.position.x, case.end.y)))
	_liste_impulsion.popup()


## Impulsion choisie dans la liste (indice de IMPULSIONS) ; non permise à l'échelle : refusée avec le message de la
## notice (UG 3.6), rien ne change.
func _choisir_impulsion(i: int) -> void:
	for p: Array in impulsions_permises(echelle):
		if p[0] == IMPULSIONS[i][0]:
			impulsion_choisie = float(p[1])
			_envoyer(null, null, impulsion_choisie)
			return
	_aide = "Invalid Range for Pulse Length"
	_aide_ms = Time.get_ticks_msec()


func _presenter(nord: bool) -> void:
	if nord != nord_en_haut:
		pi_affiche = false              # changement de présentation : index parallèles éteints (UG 11.2)
	nord_en_haut = nord
	video.nord_en_haut = nord
	video.vider()


func _synthetique_actif(nom: String) -> bool:
	var i := int(nom.right(1))
	return ebl_actif[i] if nom.begins_with("ebl") else vrm_actif[i]


func _basculer_synthetique(zone: String) -> void:
	var i := int(zone.substr(3, 1))
	if zone.begins_with("ebl"):
		ebl_actif[i] = not ebl_actif[i]
		if ebl_actif[i] and is_nan(ebl_valeur[i]):
			_poser_ebl(i, deg_to_rad(EBL_DEFAUT[i]))
	else:
		vrm_actif[i] = not vrm_actif[i]
		if vrm_actif[i] and is_nan(vrm_distance[i]):
			vrm_distance[i] = VRM_DEFAUT[i] * MILLE


## EBL ou VRM saisi sous le curseur ; faux : aucun.
func _saisir_dans_ppi() -> bool:
	var polaire := _polaire(_souris)
	var par_metre := R_VIDEO / (_echelle_affichee() * MILLE)
	for i in 2:
		if vrm_actif[i] and absf(polaire.y - vrm_distance[i]) * par_metre <= PRISE:
			_commencer_reglage("vrm%d" % i)
			_glisse = true
			return true
		if ebl_actif[i]:
			var ecart := absf(angle_difference(polaire.x, _ecran_ebl(i)))
			if ecart < PI / 2.0 and sin(ecart) * polaire.y * par_metre <= PRISE:
				_commencer_reglage("ebl%d" % i)
				_glisse = true
				return true
	return false


func _commencer_reglage(nom: String) -> void:
	_reglage = nom
	_reglage_ms = Time.get_ticks_msec()
	_depart_x = _souris.x
	var i := int(nom.right(1))
	_avant_reglage = _valeur_barre(nom) if nom in REGLAGES else (
			[ebl_valeur[i], ebl_vrai[i]] if nom.begins_with("ebl") else (
			(pi_lignes[pi_edition] as Dictionary).duplicate() if nom.begins_with("pi_") else vrm_distance[i]))
	_base_reglage = _valeur_barre(nom) if nom in REGLAGES else 0.0


func _annuler_reglage() -> void:
	var i := int(_reglage.right(1))
	if _reglage in REGLAGES:
		_regler_barre(float(_avant_reglage))
	elif _reglage.begins_with("ebl"):
		ebl_valeur[i] = _avant_reglage[0]
		ebl_vrai[i] = _avant_reglage[1]
	elif _reglage.begins_with("pi_"):
		if pi_edition >= 0 and pi_edition < pi_lignes.size():
			pi_lignes[pi_edition] = _avant_reglage
	else:
		vrm_distance[i] = _avant_reglage
	_reglage = ""
	_glisse = false


func _suivre_reglage() -> void:
	if _reglage in GLISSES:
		var etendue: float = REGLAGES[_reglage][1] - REGLAGES[_reglage][0]
		_regler_barre(_base_reglage + (_souris.x - _depart_x) / COURSE_BARRE * etendue)
	elif _reglage in REGLAGES or _reglage.begins_with("pi_"):
		pass                            # par crans, à la molette seulement
	elif not _reglage.is_empty() and _dans_ppi(_souris):
		var polaire := _polaire(_souris)
		var i := int(_reglage.right(1))
		if _reglage.begins_with("ebl"):
			_poser_ebl(i, polaire.x)
		else:
			vrm_distance[i] = polaire.y


func _valeur_barre(nom: String) -> float:
	match nom:
		"gain":
			return gain_auto if automatique else gain_man
		"rain":
			return pluie
		"vecteurs":
			return duree_vecteurs
		"cpa":
			return cpa_limite
		"tcpa":
			return tcpa_limite
		"trainees":
			return trainees
		"echelle":
			return ECHELLES.find(echelle)
		"tune":
			return accord
		"vitesse":
			return vitesse_manuelle
	return mer


func _regler_barre(valeur: float) -> void:
	var regle: Array = REGLAGES[_reglage]
	valeur = clampf(valeur if _reglage in BARRES else snappedf(valeur, regle[2]), regle[0], regle[1])
	match _reglage:
		"vecteurs":
			duree_vecteurs = valeur
		"cpa":
			cpa_limite = valeur
		"tcpa":
			tcpa_limite = valeur
		"trainees":
			if int(valeur) != trainees:
				_choisir_trainees(int(valeur) - 1)
		"echelle":
			_changer_echelle(int(valeur))
		"gain":
			if automatique:
				gain_auto = valeur
			else:
				gain_man = valeur
		"rain":
			pluie = valeur
		"sea":
			mer = valeur
		"tune":
			accord = valeur
		"vitesse":
			vitesse_manuelle = valeur


## Essais et captures (--radar-essai) : « cle=valeur » séparés par « , ».
func appliquer_essai(spec: String) -> void:
	for morceau in spec.split(",", false):
		var cle := morceau.get_slice("=", 0).strip_edges()
		var valeur := morceau.get_slice("=", 1).strip_edges()
		match cle:
			"emission":
				emission = valeur == "1"
			"portee":
				echelle = valeur.to_float() if ECHELLES.has(valeur.to_float()) else echelle
			"gain":
				gain_man = clampf(valeur.to_float(), 0.0, 1.0)
				gain_auto = gain_man
			"mer":
				mer = clampf(valeur.to_float(), 0.0, 1.0)
			"pluie":
				pluie = clampf(valeur.to_float(), 0.0, 1.0)
			"auto":
				automatique = valeur == "1"
			"trainees":
				trainees = maxi(TRAINEES.find(valeur.to_upper()), 0)
				_trainees_choix_ms = Time.get_ticks_msec()
				trainees_choisies = maxi(trainees, 1)
			"nup":
				_presenter(valeur == "1")
			"rr":
				cercles = valeur == "1"
			"ebl1", "ebl2":
				var i := int(cle.right(1)) - 1
				ebl_actif[i] = true
				_poser_ebl(i, deg_to_rad(valeur.to_float()))
			"vrm1", "vrm2":
				var i := int(cle.right(1)) - 1
				vrm_actif[i] = true
				vrm_distance[i] = valeur.to_float() * MILLE
			"vecteurs":
				vecteurs_vrais = valeur.to_upper() == "T"
			"duree_vecteurs":
				duree_vecteurs = clampf(valeur.to_float(), 1.0, 60.0)
			"cpa":
				cpa_limite = valeur.to_float()
			"tcpa":
				tcpa_limite = valeur.to_float()
			"journal_arpa":
				arpa.journal = valeur == "1"
			"bilan_arpa":
				_bilan_arpa = valeur == "1"
			"acquitter":
				_acquitter_essai = valeur.to_float()
			"mouvement":
				mouvement = maxi(MOUVEMENTS.find(valeur.to_upper()), 0)
			"decalage":
				decalage = Vector2(valeur.get_slice("/", 0).to_float(), valeur.get_slice("/", 1).to_float()) * R_VIDEO
			"fiche":
				fiche_multi = clampi(valeur.to_int(), 0, FICHES.size() - 1)
			"pi":
				# « gisement/distance/type » (degrés à l'écran, milles signés) joints par « + ».
				for l in valeur.split("+", false):
					pi_lignes.append({"g": deg_to_rad(l.get_slice("/", 0).to_float()),
							"d": l.get_slice("/", 1).to_float() * MILLE, "type": l.get_slice("/", 2).to_int()})
				pi_affiche = true
				pi_edition = 0
			"pi_menu":
				pi_menu = valeur == "1"
			"emetteur":
				_choisir_emetteur(clampi(valeur.to_int(), 0, EMETTEURS.size() - 1))
			"afc":
				afc = valeur == "1"
				_envoyer(null, null, null, null, afc, accord)
			"accord":
				accord = clampf(valeur.to_float(), 0.0, 1.0)
			"impulsion":
				# Choix dans la liste de l'impulsion (SP, MP, LP), comme une ligne cliquée.
				_choisir_impulsion(maxi(IMPULSIONS.map(func(i: Array) -> String: return i[0]).find(valeur.to_upper()), 0))
			"vitesse":
				_choisir_mode_vitesse(maxi(MODES_VITESSE.find(valeur.to_upper()), 0))
			"manuelle":
				vitesse_manuelle = clampf(valeur.to_float(), 0.0, 75.0)
			"derive":
				# « set;drift » (degrés vrais, nœuds)
				set_courant = deg_to_rad(valeur.get_slice(";", 0).to_float())
				derive = valeur.get_slice(";", 1).to_float() * NOEUD
			"panne_gyro":
				_panne_gyro_essai = valeur.to_float()
			"panne_gps":
				_panne_gps_essai = valeur.to_float()
			"vrm_cible":
				# VRM 1, EBL 1 et curseur posés sur la cible de la fiche (contrôle de l'écho sous le VRM, l'EBL et le curseur).
				var c := arpa.cible(cible_fiche)
				if c != null:
					var rel := arpa.relative(c, video.heure)
					vrm_actif[0] = true
					vrm_distance[0] = rel.length()
					ebl_actif[0] = true
					_poser_ebl(0, _polaire(_vers_ecran(rel)).x)
					_souris = _vers_ecran(rel)
			"hl":
				hl_tenu = valeur == "1"     # HL tenu : synthétiques masqués (mesure des échos sur l'image)
			"releves_ecran":
				# « période@dossier » : image et repères de l'écran toutes les n s de simulation (mesures sur l'image).
				_releves_periode = valeur.get_slice("@", 0).to_float()
				_releves_dossier = valeur.get_slice("@", 1)
			"reglage":
				_reglage_essai.append([valeur.get_slice("/", 0).to_float(), valeur.get_slice("/", 1)])
			"maxview":
				_reglage_essai.append([valeur.to_float(), "maxview"])
			"acquerir":
				# Acquisitions : « heure/gisement/distance » (s de simulation, degrés depuis l'avant, milles, depuis l'antenne
				# comme arpa.acquerir) joints par « + ».
				for a in valeur.split("+", false):
					_acquisitions_essai.append([a.get_slice("/", 0).to_float(), a.get_slice("/", 1).to_float(),
							a.get_slice("/", 2).to_float()])
				_acquisitions_essai.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
			_:
				print("PHILEAS radar : --radar-essai, clé inconnue « %s »" % cle)


# --- Dessin ----------------------------------------------------------------------------------------------------------

func _taille(facteur := 1.0) -> int:
	return maxi(roundi(TAILLE_TEXTE * facteur * _e), 6)


## Texte centré dans un rectangle de référence (alignement 0 : centré, −1 : à gauche, 1 : à droite).
func _texte(r: Rect2, texte: String, couleur: Color, alignement := 0, facteur := 1.0) -> void:
	var taille := _taille(facteur)
	var rect := _rect(r)
	var largeur := _police.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille).x
	var marge := 4.0 * _e
	var x := rect.position.x + (rect.size.x - largeur) / 2.0
	if alignement < 0:
		x = rect.position.x + marge
	elif alignement > 0:
		x = rect.end.x - marge - largeur
	var y := rect.position.y + (rect.size.y + _police.get_ascent(taille) - _police.get_descent(taille)) / 2.0
	_dessus.draw_string(_police, Vector2(x, y), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille, couleur)


func _cadre(r: Rect2, nom := "") -> void:
	var couleur := BLANC if not nom.is_empty() and nom == _survol and _reglage.is_empty() else VERT
	_dessus.draw_rect(_rect(r), couleur, false, maxf(1.0, _e))


func _trait(a: Vector2, b: Vector2, couleur: Color, epaisseur := 1.0) -> void:
	_dessus.draw_line(_p(a), _p(b), couleur, maxf(1.0, epaisseur * _e))


func _point_ppi(gisement: float, rayon: float) -> Vector2:
	return CENTRE + Vector2(sin(gisement), -cos(gisement)) * rayon


## Angle, vu du centre du cercle vidéo, du point où la demi-droite partie du navire au gisement `gisement` coupe le bord.
func _angle_bord(gisement: float) -> float:
	if decalage == Vector2.ZERO:
		return gisement
	var bord := _couper(_navire_ecran(), _point_navire(gisement, 3.0 * R_VIDEO)) - CENTRE
	return atan2(bord.x, -bord.y)


## Navire (CCRP) dans le repère de référence : centre du cercle vidéo, ou décentré ; origine des cercles, de la ligne de
## foi, de l'EBL, du VRM, du curseur, des index parallèles et des vecteurs.
func _navire_ecran() -> Vector2:
	return CENTRE + decalage


func _point_navire(gisement: float, rayon: float) -> Vector2:
	return _navire_ecran() + Vector2(sin(gisement), -cos(gisement)) * rayon


## Point b ramené au bord du cercle vidéo sur le segment a → b (a dedans).
func _couper(a: Vector2, b: Vector2) -> Vector2:
	var pa := a - CENTRE
	if (b - CENTRE).length() <= R_VIDEO:
		return b
	var d := b - a
	var aa := d.dot(d)
	var bb := 2.0 * pa.dot(d)
	var cc := pa.dot(pa) - R_VIDEO * R_VIDEO
	return a + d * (-bb + sqrt(maxf(bb * bb - 4.0 * aa * cc, 0.0))) / (2.0 * aa)


## Cercle autour du navire, gardé dans le cercle vidéo (cercles fixes, VRM).
func _cercle_navire(rayon: float, couleur: Color, tirete: bool) -> void:
	if not tirete and decalage.length() + rayon <= R_VIDEO:
		_dessus.draw_arc(_p(_navire_ecran()), rayon * _e, 0.0, TAU, 128, couleur, 1.0)
		return                          # tout entier dans le cercle vidéo : un seul arc
	var segments := maxi(int(TAU * rayon / 4.0), 16)
	var morceau := PackedVector2Array()
	for k in range(0, segments + 1, 2 if tirete else 1):
		var a := _point_navire(TAU * k / segments, rayon)
		if tirete:
			var b := _point_navire(TAU * (k + 1) / segments, rayon)
			if _dans_ppi(a) and _dans_ppi(b):
				_trait(a, b, couleur)
		elif _dans_ppi(a):
			morceau.append(_p(a))
		else:
			_tracer(morceau, couleur)
			morceau = PackedVector2Array()
	_tracer(morceau, couleur)


func _tracer(points: PackedVector2Array, couleur: Color) -> void:
	if points.size() >= 2:
		_dessus.draw_polyline(points, couleur, 1.0)


func _dessiner() -> void:
	_dessiner_ppi()
	_dessiner_haut_gauche()
	_dessiner_bas_gauche()
	_dessiner_colonne()
	_dessiner_menu_vitesse()
	_dessiner_menu_alarmes()
	_dessiner_pave()


func _dessiner_ppi() -> void:
	# Échelle des relèvements fixe : relatifs en cap en haut (ligne de foi sur 000), vrais en nord en haut ; cercle du bord
	# de la vidéo (images d'ETDEL).
	_dessus.draw_arc(_p(CENTRE), (R_VIDEO + 1.0) * _e, 0.0, TAU, 256, VERT, 1.0)
	# Navire décentré : chaque graduation θ là où la demi-droite partie du navire au relèvement θ coupe le bord ; chiffres
	# de 10 en 10°, sautés s'ils chevauchent le précédent (ETDEL, 14/11/2026). Navire centré : échelle régulière.
	var dernier_chiffre := Vector2(INF, INF)
	var premier_chiffre := Vector2(INF, INF)
	for degre in 360:
		var a := _angle_bord(deg_to_rad(degre))
		var longueur := 9.0 if degre % 10 == 0 else (6.0 if degre % 5 == 0 else 3.0)
		_trait(_point_ppi(a, R_VIDEO + 2.0), _point_ppi(a, R_VIDEO + 2.0 + longueur), VERT)
		if degre % 10 == 0:
			var centre_texte := _point_ppi(a, R_VIDEO + 24.0)
			if centre_texte.distance_to(dernier_chiffre) < ECART_CHIFFRES \
					or (degre > 300 and centre_texte.distance_to(premier_chiffre) < ECART_CHIFFRES):
				continue
			dernier_chiffre = centre_texte
			if degre == 0:
				premier_chiffre = centre_texte
			_texte(Rect2(centre_texte - Vector2(20, 8), Vector2(40, 16)), "%03d" % degre, VERT, 0, 0.9)
	if not emission:
		_texte(Rect2(CENTRE - Vector2(100, 12), Vector2(200, 24)), "STANDBY", VERT, 0, 1.6)
		return
	var portee := _echelle_affichee() * MILLE
	if hl_tenu:
		return                          # HL tenu : ligne de foi et synthétiques masqués (UG 3.9)
	var navire := _navire_ecran()
	var cap_foi := _cap_video() if nord_en_haut else 0.0
	if is_finite(cap_foi):
		_trait(navire, _couper(navire, _point_navire(cap_foi, 3.0 * R_VIDEO)), VERT)
	if cercles:
		var cercle: Array = CERCLES.get(_echelle_affichee(), [])
		# Au pas RR, du navire au bord le plus éloigné du cercle vidéo (navire décentré : jusqu'à 5/3 du rayon).
		var nombre := 0 if cercle.is_empty() else maxi(int(cercle[1]), floori((R_VIDEO + decalage.length()) /
				(float(cercle[0]) * MILLE / portee * R_VIDEO) + 1e-6))
		for k in range(1, nombre + 1):
			_cercle_navire(float(cercle[0]) * k * MILLE / portee * R_VIDEO, VERT, false)
	for i in 2:
		if ebl_actif[i] and is_finite(_ecran_ebl(i)):
			_tirets(navire, _couper(navire, _point_navire(_ecran_ebl(i), 3.0 * R_VIDEO)))
		if vrm_actif[i] and vrm_distance[i] <= 2.0 * portee:
			_cercle_navire(float(vrm_distance[i]) / portee * R_VIDEO, BLANC, true)
	if pi_affiche:
		_dessiner_pi()
	if is_finite(hdg) and _echelle_affichee() > 0.25 and cibles_affichees:
		_dessiner_cibles()              # pas de symboles de poursuite à 0,25 mille (UG 7.2)


## Point relatif (m, Est, Nord vrais) → repère de référence : tourné du gyro en cap en haut, du cap de la vidéo en nord
## en haut (le symbole reste sur l'écho, comme la vidéo).
func _vers_ecran(point: Vector2) -> Vector2:
	var angle := atan2(point.x, point.y) - hdg + (_cap_video() if nord_en_haut else 0.0)
	return _point_navire(angle, point.length() / (_echelle_affichee() * MILLE) * R_VIDEO)


## Segment de référence coupé au bord du PPI ; rien si son origine est dehors.
func _segment_ppi(a: Vector2, b: Vector2, couleur: Color) -> void:
	if _dans_ppi(a):
		_trait(a, _couper(a, b), couleur)


## Index parallèles : lignes d'un bord à l'autre du cercle vidéo ; en édition (menu ouvert), la ligne choisie en magenta
## avec son pivot, les autres bleu clair (UG 11.5–11.6).
func _dessiner_pi() -> void:
	for k in pi_lignes.size():
		var ligne: Dictionary = pi_lignes[k]
		var geo := _geometrie_pi(ligne)
		var pivot: Vector2 = geo[0]
		var u: Vector2 = geo[1]
		var o := pivot - CENTRE
		var b := o.dot(u)
		var disc := b * b - (o.dot(o) - R_VIDEO * R_VIDEO)
		if disc <= 0.0:
			continue
		var a0 := pivot + u * (-b - sqrt(disc))
		var a1 := pivot + u * (-b + sqrt(disc))
		var edition := pi_menu and k == pi_edition
		var couleur := MAGENTA if edition else BLEU_CLAIR
		var motif: Array = PI_TIRETS[int(ligne["type"])]
		if int(motif[0]) == 0:
			_trait(a0, a1, couleur)
		else:
			var longueur := a0.distance_to(a1)
			var periode := (int(motif[0]) + int(motif[1])) * PAS_TIRET_PI
			var x := 0.0
			while x < longueur:
				_trait(a0 + u * x, a0 + u * minf(x + int(motif[0]) * PAS_TIRET_PI, longueur), couleur)
				x += periode
		if edition and _dans_ppi(pivot):
			_dessus.draw_circle(_p(pivot), 2.5 * _e, couleur)


## Cibles de l'ARPA : symbole, vecteur T ou R (UG 5.5–5.7), carré de la fiche (UG 7.20), numéros (TARGET ID, UG 8.4), alarmes rouges
## clignotantes jusqu'à l'acquittement (UG 7.11) ; vecteur vrai du navire en vecteurs T (UG 5.6).
func _dessiner_cibles() -> void:
	var t := video.heure
	var minutes := duree_vecteurs * 60.0
	if vecteurs_vrais:
		_segment_ppi(_navire_ecran(), _vers_ecran(arpa.vitesse_propre * minutes), VERT)
	var marquees := [cible_fiche]
	if fiche_multi > 0:
		marquees = _cibles_multi().map(func(c: Arpa.Cible) -> int: return c.numero)
	for c in arpa.cibles:
		var rel := arpa.relative(c, t)      # au CCRP, comme la vidéo décalée du bras de levier
		var centre := _vers_ecran(rel)
		if centre.distance_to(CENTRE) > R_VIDEO:
			continue
		var cle := ("perdue:%d" if c.perdue else "cpa:%d") % c.numero
		var allume: bool = not alarmes.has(cle) or alarmes[cle] or _clignote()
		var sens := Vector2.ZERO            # vecteur à l'écran ; nul : aucun
		if c.perdue:
			if allume:
				_dessus.draw_arc(_p(centre), RAYON_CIBLE * _e, 0.0, TAU, 24, ROUGE, maxf(1.0, _e))
				_trait(centre + Vector2(-1, -1) * RAYON_ALARME * 0.7, centre + Vector2(1, 1) * RAYON_ALARME * 0.7, ROUGE)
				_trait(centre + Vector2(-1, 1) * RAYON_ALARME * 0.7, centre + Vector2(1, -1) * RAYON_ALARME * 0.7, ROUGE)
		elif arpa.vecteur_pret(c):
			_dessus.draw_arc(_p(centre), RAYON_CIBLE * _e, 0.0, TAU, 24, VERT, maxf(1.0, _e))
			var vecteur := c.vitesse if vecteurs_vrais else arpa.vitesse_relative(c)
			var bout := _vers_ecran(rel + vecteur * minutes)
			var depart := centre + (bout - centre).limit_length(RAYON_CIBLE)
			if bout.distance_to(centre) > RAYON_CIBLE:
				_segment_ppi(depart, bout, VERT)
				sens = bout - centre
			if alarmes.has(cle) and allume:
				var sommets := PackedVector2Array()
				for k in 4:
					sommets.append(_p(centre + Vector2(sin(TAU * k / 3.0), -cos(TAU * k / 3.0)) * RAYON_ALARME))
				_dessus.draw_polyline(sommets, ROUGE, maxf(1.5, 1.5 * _e))
		else:
			for k in 4:                 # acquisition : cercle en quatre segments
				_dessus.draw_arc(_p(centre), RAYON_CIBLE * _e, TAU * k / 4.0 + 0.3, TAU * (k + 1) / 4.0 - 0.3, 6,
						VERT, maxf(1.0, _e))
		if c.numero in marquees:
			for sx in [-1.0, 1.0]:
				for sy in [-1.0, 1.0]:
					var coin := centre + Vector2(sx, sy) * DEMI_CARRE
					_trait(coin, coin - Vector2(sx * COIN_CARRE, 0), VERT)
					_trait(coin, coin - Vector2(0, sy * COIN_CARRE), VERT)
		if IDS_CIBLES[id_cibles] == "NUMBER":
			# Numéro de chaque cible (UG 8.4), hors du carré de la fiche, dans le quart opposé au vecteur (les axes
			# séparent les deux : aucun chevauchement) ; sans vecteur, en bas à gauche (image du PCBME d'ETDEL).
			var gauche := sens.x >= 0.0
			var haut := sens.y > 0.0
			_texte(Rect2(centre + Vector2(-DEMI_CARRE - 12 if gauche else DEMI_CARRE - 2,
					-DEMI_CARRE - 12 if haut else DEMI_CARRE - 2), Vector2(14, 14)), str(c.numero), VERT,
					1 if gauche else -1)


func _tirets(a: Vector2, b: Vector2) -> void:
	_dessus.draw_dashed_line(_p(a), _p(b), BLANC, maxf(1.0, _e), 8.0 * _e)


func _dessiner_haut_gauche() -> void:
	var r: Rect2 = ZONES["range"]
	_cadre(r)
	_texte(Rect2(r.position, Vector2(r.size.x, 18)), "RANGE", VERT)
	_texte(Rect2(r.position + Vector2(0, 20), Vector2(r.size.x, 22)), "%s NM" % (str(int(echelle)) if echelle == floorf(echelle)
			else str(echelle)), JAUNE if _reglage == "echelle" else VERT)
	_cadre(ZONES["plus"], "plus")
	_texte(ZONES["plus"], "+", VERT)
	_cadre(ZONES["moins"], "moins")
	_texte(ZONES["moins"], "-", VERT)
	_cadre(ZONES["rr"], "rr")
	var cercle: Array = CERCLES.get(echelle, [0.0, 0])
	_texte(ZONES["rr"], "RR %s NM" % _milles(float(cercle[0])) if cercles else "RINGS OFF", VERT)
	r = ZONES["tx"]
	_cadre(r, "tx")
	_texte(Rect2(r.position, Vector2(r.size.x, r.size.y / 2.0)), _nom_emetteur(emetteur), VERT)
	_texte(Rect2(r.position + Vector2(0, r.size.y / 2.0), Vector2(r.size.x, r.size.y / 2.0)), "MASTER", VERT)
	_cadre(ZONES["emission"], "emission")
	_texte(ZONES["emission"], "STBY" if emission else "TRANSMIT", VERT)
	_cadre(ZONES["impulsion"], "impulsion")
	_texte(ZONES["impulsion"], code_impulsion(video.impulsion) if emission else "", VERT)


func _dessiner_bas_gauche() -> void:
	_cadre(ZONES["hl"], "hl")
	_texte(ZONES["hl"], "HL", BLANC if hl_tenu else VERT)
	for nom: String in ["gain", "rain", "sea"]:
		var r: Rect2 = ZONES[nom]
		var actif := nom == "gain" or not automatique
		if actif:
			_dessus.draw_rect(_rect(Rect2(r.position, Vector2(r.size.x * _valeur_barre(nom), r.size.y))),
					GRIS_BARRE)
		_cadre(r, nom)
		_texte(r, nom.to_upper(), JAUNE if _reglage == nom else (VERT if actif else Color(VERT, 0.4)))
	_cadre(ZONES["mode"], "mode")
	_texte(ZONES["mode"], "AUTO" if automatique else "MAN", VERT)
	# TUNE (UG 3.16) : indicateur d'accord (octet 7 de la vidéo) en barre grise, en émission seulement ; pendant le réglage
	# manuel, deux barres jaunes : commande en haut, indicateur en bas.
	var r: Rect2 = ZONES["tune"]
	var indicateur := video.indicateur_accord / 255.0 if emission and is_finite(video.indicateur_accord) else 0.0
	if _reglage == "tune":
		var demi := r.size.y / 2.0
		_dessus.draw_rect(_rect(Rect2(r.position, Vector2(r.size.x * accord, demi))), JAUNE)
		_dessus.draw_rect(_rect(Rect2(r.position + Vector2(0, demi), Vector2(r.size.x * indicateur, demi))), JAUNE)
	elif indicateur > 0.0:
		_dessus.draw_rect(_rect(Rect2(r.position, Vector2(r.size.x * indicateur, r.size.y))), GRIS_BARRE)
	_cadre(r, "tune")
	_texte(r, "TUNE", VERT)
	_cadre(ZONES["afc"], "afc")
	_texte(ZONES["afc"], "AFC" if afc else "MAN", VERT)


func _dessiner_colonne() -> void:
	_cadre(ZONES["mouvement"], "mouvement")
	_texte(ZONES["mouvement"], MOUVEMENTS[_mouvement_effectif()], VERT)
	_cadre(ZONES["presentation"], "presentation")
	_texte(ZONES["presentation"], "N UP" if nord_en_haut else "H UP", VERT)
	# HDG du gyro, cap vrai, sans action au clic ; défaut du compas : dernier cap en rouge (UG 4.2). COG en SOG seulement,
	# en tirets sous 1 nœud, case vide en STW (UG 4.3).
	var r: Rect2 = ZONES["hdg"]
	_cadre(r)
	_trait(r.position + Vector2(52, 0), r.position + Vector2(52, r.size.y), VERT)
	_trait(r.position + Vector2(167, 0), r.position + Vector2(167, r.size.y), VERT)
	_texte(Rect2(r.position, Vector2(52, r.size.y)), "HDG", VERT)
	var cap_lu := hdg if is_finite(hdg) else _hdg_dernier
	_texte(Rect2(r.position + Vector2(52, 0), Vector2(115, r.size.y)),
			"%05.1f°" % fposmod(rad_to_deg(cap_lu), 360.0) if is_finite(cap_lu) else "---.-°",
			VERT if is_finite(hdg) else ROUGE)
	if _au_fond():
		var route := _route_propre()
		_texte(Rect2(r.position + Vector2(167, 0), Vector2(58, r.size.y / 2.0)), "COG", VERT)
		_texte(Rect2(r.position + Vector2(167, r.size.y / 2.0), Vector2(58, r.size.y / 2.0)),
				"%03d°" % (roundi(rad_to_deg(route)) % 360) if is_finite(route) else "---°", VERT)
	# Vitesse (UG 4.5–4.8) : STW (eau) ou SOG (fond, ou eau avec dérive saisie) ; en LOG-W sans dérive, la composante
	# avant seule ; avec dérive, la résultante ; « DRIFT » orange sous le mode ; menu des modes au clic sur le mode.
	r = ZONES["sog"]
	_cadre(r)
	if _survol == "sog" and _reglage.is_empty():
		var x := 52.0 if _souris.x - r.position.x < 167.0 else 167.0
		if x == 167.0 or mode_vitesse == 2:
			_cadre(Rect2(r.position + Vector2(x, 0), Vector2(115.0 if x == 52.0 else 58.0, r.size.y)), "sog")
	_trait(r.position + Vector2(52, 0), r.position + Vector2(52, r.size.y), VERT)
	_trait(r.position + Vector2(167, 0), r.position + Vector2(167, r.size.y), VERT)
	_texte(Rect2(r.position, Vector2(52, r.size.y)), "SOG" if _au_fond() else "STW", VERT)
	var vitesse := _vitesse_propre()
	var lue := vitesse.length() if is_finite(vitesse.x) else NAN
	if mode_vitesse == 1 and not _derive_appliquee():
		lue = u_eau
	elif mode_vitesse == 0:
		lue = sog
	_texte(Rect2(r.position + Vector2(52, 0), Vector2(115, r.size.y)), _noeuds(lue),
			JAUNE if _reglage == "vitesse" else (VERT if is_finite(lue) else ROUGE))
	var mode_case := Rect2(r.position + Vector2(167, 0), Vector2(58, r.size.y))
	if _derive_appliquee():
		_texte(Rect2(mode_case.position, Vector2(58, r.size.y / 2.0)), MODES_VITESSE[mode_vitesse], VERT)
		_texte(Rect2(mode_case.position + Vector2(0, r.size.y / 2.0), Vector2(58, r.size.y / 2.0)), "DRIFT", ORANGE)
	else:
		_texte(mode_case, MODES_VITESSE[mode_vitesse], VERT)
	r = ZONES["trails"]
	_cadre(r, "trails")
	var couleur_trainees := JAUNE if _reglage == "trainees" else VERT
	if trainees == 0:
		_texte(r, "TRAILS OFF", couleur_trainees)
	else:
		# T : traînées vraies en RM(T) et TM, R sinon (UG 5.8).
		_texte(r, "%s TRAILS %s" % ["R" if _mouvement_effectif() == 0 else "T", TRAINEES[trainees]], couleur_trainees, -1)
		_texte(r, _texte_trainees(), couleur_trainees, 1)
	# EBL et VRM (UG 6.2) : valeur, ou OFF.
	var hauteur := TABLE_EBL.size.y / 4.0
	_cadre(TABLE_EBL)
	_trait(TABLE_EBL.position + Vector2(COLONNE_VALEUR, 0), TABLE_EBL.position + Vector2(COLONNE_VALEUR,
			TABLE_EBL.size.y), VERT)
	for ligne in 4:
		var y := TABLE_EBL.position.y + ligne * hauteur
		if ligne > 0:
			_trait(Vector2(TABLE_EBL.position.x, y), Vector2(TABLE_EBL.end.x, y), VERT)
		var i := ligne / 2
		var nom := "%s%d" % ["ebl" if ligne % 2 == 0 else "vrm", i]
		var case_nom := Rect2(TABLE_EBL.position.x, y, COLONNE_VALEUR, hauteur)
		var case_valeur := Rect2(TABLE_EBL.position.x + COLONNE_VALEUR, y, TABLE_EBL.size.x - COLONNE_VALEUR, hauteur)
		if _survol == nom + "_nom" and _reglage.is_empty():
			_cadre(case_nom, _survol)
		if _survol == nom + "_valeur" and _reglage.is_empty():
			_cadre(case_valeur, _survol)
		_texte(case_nom, LIGNES_EBL[ligne], VERT, -1)
		var texte := "OFF"
		if ligne % 2 == 0 and ebl_actif[i]:
			texte = "%05.1f° %s" % [fposmod(rad_to_deg(ebl_valeur[i]), 360.0), "T" if ebl_vrai[i] else "R"]
		elif ligne % 2 == 1 and vrm_actif[i]:
			texte = "%s NM" % _distance(vrm_distance[i])
		_texte(case_valeur, texte, JAUNE if _reglage == nom else VERT, 1)
	# Alarmes (UG 13.2–13.3) : la plus forte non acquittée en rouge clignotant, ALARMS rouge fixe une fois toutes
	# acquittées, NO ALARMS vert.
	_cadre(ZONES["alarme"], "alarme")
	var affichee := _alarme_affichee()
	if not affichee.is_empty():
		if _clignote():
			_texte(ZONES["alarme"], ALARMES[affichee.get_slice(":", 0)][1], ROUGE)
	else:
		_texte(ZONES["alarme"], "ALARMS" if not alarmes.is_empty() else "NO ALARMS", ROUGE if not alarmes.is_empty() else VERT)
	if pi_menu:
		_dessiner_menu_pi()
	elif cibles_menu:
		_dessiner_menu_cibles()
	elif emission:
		_dessiner_fiche()
	if emission:
		_dessiner_vecteurs()
	if _dans_ppi(_souris):
		# Case du curseur à la place des touches du coin (UG 2.8).
		_dessus.draw_rect(_rect(CASE_CURSEUR), FOND)
		_cadre(CASE_CURSEUR)
		var lignes := _lignes_curseur()
		for k in lignes.size():
			_texte(Rect2(CASE_CURSEUR.position + Vector2(0, k * HAUTEUR_LIGNE_FICHE),
					Vector2(CASE_CURSEUR.size.x, HAUTEUR_LIGNE_FICHE)), lignes[k], VERT, 0 if k == 0 else -1)
	elif pi_menu or cibles_menu:
		_cadre(TOUCHE_SORTIE, "sortie")
		_texte(TOUCHE_SORTIE, "EXIT INDEX LINES" if pi_menu else "EXIT TARGET", VERT)
	else:
		for nom: String in ["target", "pi", "centre"]:
			_cadre(ZONES[nom], nom)
			_texte(ZONES[nom], nom.to_upper(), VERT)
	# Zone d'aide (UG 2.9) : invite permanente BUZZER OFF en haut (ESTIME : la notice ne dit pas comment l'appareil montre
	# un buzzer coupé ; demande d'ETDEL), invite temporaire en bas.
	r = ZONES["aide"]
	var demi := Vector2(r.size.x, r.size.y / 2.0)
	if not buzzer:
		_texte(Rect2(r.position, demi), "BUZZER OFF", JAUNE)
	if Time.get_ticks_msec() - _aide_ms < AIDE_MS:
		_texte(Rect2(r.position + Vector2(0, demi.y), demi), _aide, JAUNE)


## Case du curseur (UG 2.7, 9.17) : distance et relèvement depuis le navire, depuis le centre du cercle vidéo en veille ;
## TTG à la SOG du GPS ; LAT et LON du curseur depuis la position GPS reçue, tirets sans position, gyro absent ou défaut
## du compas (UG 2.7). CURSOR DISP sur BOTH, fixe (pas de menu NAV à l'écran).
func _lignes_curseur() -> PackedStringArray:
	var d := _souris - (_navire_ecran() if emission else CENTRE)
	var ecran := fposmod(atan2(d.x, -d.y), TAU)
	var vrai := _vrai(ecran)
	var releve := vrai if is_finite(vrai) else _relatif(ecran)
	var polaire := _polaire(_souris)    # depuis le navire
	var ttg := polaire.y / sog / 60.0 if is_finite(sog) and sog > 0.0 else INF
	var lat := "LAT --°--.--- -"
	var lon := "LON ---°--.--- -"
	var b := _vrai(polaire.x)
	if is_finite(lat_gps) and is_finite(lon_gps) and is_finite(hdg) and is_finite(b):
		# Navigation plane depuis le GPS (calcul de l'appareil, sans le plan du simulateur) : un mille par minute de
		# latitude, l'écart en longitude à la latitude moyenne.
		var lat_c := lat_gps + polaire.y * cos(b) / MILLE / 60.0
		var lon_c := lon_gps + polaire.y * sin(b) / MILLE / 60.0 / cos(deg_to_rad(0.5 * (lat_gps + lat_c)))
		lat = "LAT " + _sexagesimal(lat_c, 2, "N", "S")
		lon = "LON " + _sexagesimal(wrapf(lon_c, -180.0, 180.0), 3, "E", "W")
	return PackedStringArray(["CURSOR POSITION",
			"%s NM  %05.1f° %s" % [_distance(d.length() / R_VIDEO * _echelle_affichee() * MILLE),
					fposmod(rad_to_deg(releve), 360.0), "T" if is_finite(vrai) else "R"],
			"TTG  %s MIN" % ("%.1f" % ttg if ttg < 999.95 else "---"), lat, lon])


## Degrés décimaux → « 52°24.297 N » (minutes au millième, UG 2.7).
static func _sexagesimal(degres: float, chiffres: int, positif: String, negatif: String) -> String:
	var milliemes := roundi(absf(degres) * 60000.0)
	return "%s°%06.3f %s" % [str(milliemes / 60000).pad_zeros(chiffres), (milliemes % 60000) / 1000.0,
			positif if degres >= 0.0 else negatif]


## Menu d'alarme sous la case d'alarme (UG 13.3) : ligne BUZZER (jaune au survol, UG 2.8), puis les alarmes acquittées
## en rouge.
func _dessiner_menu_alarmes() -> void:
	if not menu_alarmes:
		return
	var cadre := _rect_menu_alarmes()
	_dessus.draw_rect(_rect(cadre), FOND)
	_cadre(cadre)
	var ligne := Rect2(MENU_ALARMES, Vector2(cadre.size.x, HAUTEUR_LIGNE_FICHE))
	var couleur := JAUNE if ligne.has_point(_souris) else VERT
	_texte(ligne, "BUZZER", couleur, -1)
	_texte(ligne, "ON" if buzzer else "OFF", couleur, 1)
	var liste := _alarmes_acquittees()
	for k in liste.size():
		var rect := Rect2(MENU_ALARMES + Vector2(0, (k + 1) * HAUTEUR_LIGNE_FICHE), ligne.size)
		if k == 0:
			_trait(rect.position, rect.position + Vector2(rect.size.x, 0), VERT)
		_texte(rect, ALARMES[(liste[k] as String).get_slice(":", 0)][1], ROUGE, -1)


## T/R VECTORS et leur durée (UG 5.6–5.7), en émission seulement ; données orange si leur mode diffère du mouvement
## (UG 8.11) : vecteurs vrais en RM(R), relatifs en RM(T) et TM (image du PCBME d'ETDEL : R VECTORS orange en RM(T)).
func _dessiner_vecteurs() -> void:
	_cadre(ZONES["vecteurs_mode"], "vecteurs_mode")
	var discordant := vecteurs_vrais != (_mouvement_effectif() != 0)
	_texte(ZONES["vecteurs_mode"], "T VECTORS" if vecteurs_vrais else "R VECTORS", ORANGE if discordant else VERT, -1)
	_cadre(ZONES["vecteurs_duree"], "vecteurs_duree")
	_texte(ZONES["vecteurs_duree"], "%04.1f MIN" % duree_vecteurs, JAUNE if _reglage == "vecteurs" else VERT)


## Fiche multicible (UG 7.22) : numéro, CPA et TCPA de 6 cibles au plus.
func _dessiner_fiche_multi() -> void:
	var r: Rect2 = ZONES["fiche"]
	_texte(Rect2(r.position, Vector2(r.size.x, HAUTEUR_LIGNE_FICHE)), FICHES[fiche_multi], VERT)
	var y := r.position.y + HAUTEUR_LIGNE_FICHE
	_texte(Rect2(r.position.x, y, 60, HAUTEUR_LIGNE_FICHE), "TARGET", VERT, -1)
	_texte(Rect2(r.position.x, y, 120, HAUTEUR_LIGNE_FICHE), "CPA NM", VERT, 1)
	_texte(Rect2(r.position.x, y, r.size.x, HAUTEUR_LIGNE_FICHE), "TCPA MIN", VERT, 1)
	var t := video.heure
	var liste := _cibles_multi()
	for k in liste.size():
		var c: Arpa.Cible = liste[k]
		y = r.position.y + (k + 2) * HAUTEUR_LIGNE_FICHE
		_texte(Rect2(r.position.x, y, 60, HAUTEUR_LIGNE_FICHE), "%02d" % c.numero, VERT, -1)
		var cpa := arpa.cpa_tcpa(c, t) if arpa.vecteur_pret(c) else Vector2(NAN, NAN)
		var couleur := ROUGE if alarmes.has("cpa:%d" % c.numero) else VERT
		_texte(Rect2(r.position.x, y, 120, HAUTEUR_LIGNE_FICHE), _distance_fiche(cpa.x) if is_finite(cpa.x) else "--.-",
				couleur, 1)
		_texte(Rect2(r.position.x, y, r.size.x, HAUTEUR_LIGNE_FICHE),
				"%.1f" % (cpa.y / 60.0) if is_finite(cpa.y) and absf(cpa.y) < 6000.0 else "--.-", couleur, 1)


## Menu des index parallèles à la place de la fiche (UG 11.3) : DISPLAY, ADD, REMOVE, REMOVE ALL, ligne en édition,
## TYPE, RANGE, BRG (T en N UP, R en H UP, réciproque entre parenthèses) ; valeur réglée en jaune ; sortie par la
## touche EXIT INDEX LINES.
func _dessiner_menu_pi() -> void:
	_cadre(CADRE_MENU)
	var ligne: Dictionary = pi_lignes[pi_edition] if pi_edition >= 0 and pi_edition < pi_lignes.size() else {}
	for k in LIGNES_PI.size():
		var rect := Rect2(CADRE_MENU.position.x, CADRE_MENU.position.y + k * HAUTEUR_LIGNE_FICHE, CADRE_MENU.size.x,
				HAUTEUR_LIGNE_FICHE)
		var libelle: String = LIGNES_PI[k]
		var valeur := ""
		var couleur := VERT
		match k:
			0:
				_texte(rect, libelle, VERT)
				continue
			1:
				valeur = "ON" if pi_affiche else "OFF"
			3:
				couleur = JAUNE if pi_retrait else VERT
			5:
				valeur = str(pi_edition + 1) if not ligne.is_empty() else "-"
			6:
				valeur = PI_TYPES[int(ligne["type"])] if not ligne.is_empty() else ""
			7:
				valeur = "%.2f NM" % (absf(float(ligne["d"])) / MILLE) if not ligne.is_empty() else ""
			8:
				var g := rad_to_deg(float(ligne.get("g", 0.0)))
				libelle = "%s BRG (%05.1f°)" % ["T" if nord_en_haut else "R", fposmod(g + 180.0, 360.0)] \
						if not ligne.is_empty() else "%s BRG" % ("T" if nord_en_haut else "R")
				valeur = "%05.1f°" % fposmod(g, 360.0) if not ligne.is_empty() else ""
		_texte(rect, libelle, couleur, -1)
		var reglee := (k == 7 and _reglage == "pi_d") or (k == 8 and _reglage == "pi_g")
		_texte(rect, valeur, JAUNE if reglee else VERT, 1)


## Menu TARGET à la place de la fiche (UG 8.2, 8.10–8.11) : seuils en jaune pendant leur réglage.
func _dessiner_menu_cibles() -> void:
	_cadre(CADRE_MENU)
	for k in LIGNES_CIBLES.size():
		var rect := Rect2(CADRE_MENU.position.x, CADRE_MENU.position.y + k * HAUTEUR_LIGNE_FICHE, CADRE_MENU.size.x,
				HAUTEUR_LIGNE_FICHE)
		_texte(rect, LIGNES_CIBLES[k], VERT, 0 if k == 0 else -1)
		if k == 2:
			_texte(rect, "%.1f NM" % cpa_limite, JAUNE if _reglage == "cpa" else VERT, 1)
		elif k == 3:
			_texte(rect, "%.1f MIN" % tcpa_limite, JAUNE if _reglage == "tcpa" else VERT, 1)
		elif k == 5:
			_texte(rect, IDS_CIBLES[id_cibles], VERT, 1)


## Fiche cible (UG 7.20) : données de la cible choisie ; tirets avant le vecteur (16 relevés) ; données douteuses en
## rouge (gyro absent ; COG et SOG sans GPS) ; limite CPA ou TCPA en jaune, bouton tenu (UG 7.21) ; ou fiche
## multicible.
func _dessiner_fiche() -> void:
	var r: Rect2 = ZONES["fiche"]
	_cadre(r)
	if fiche_multi > 0:
		_dessiner_fiche_multi()
		return
	var c := arpa.cible(cible_fiche)
	var titre := "TARGET %02d" % cible_fiche if c != null else "TARGET --"
	_texte(Rect2(r.position, Vector2(r.size.x - 20, HAUTEUR_LIGNE_FICHE)), titre, VERT)
	var valeurs := ["--.-", "--.-", "--.-", "--.-", "--.-", "--.-", "--.-", "--.-"]
	var unites := ["NM", "°", "NM", "MIN", "°", "KT", "NM", "MIN"]
	if c != null:
		var t := video.heure
		var rel := arpa.relative(c, t)
		valeurs[0] = _distance_fiche(rel.length())
		valeurs[1] = "%05.1f" % fposmod(rad_to_deg(atan2(rel.x, rel.y)), 360.0)
		if arpa.vecteur_pret(c):
			var cpa := arpa.cpa_tcpa(c, t)
			valeurs[2] = _distance_fiche(cpa.x)
			valeurs[3] = "%.1f" % (cpa.y / 60.0) if absf(cpa.y) < 6000.0 else "--.-"
			valeurs[4] = "%05.1f" % fposmod(rad_to_deg(atan2(c.vitesse.x, c.vitesse.y)), 360.0)
			valeurs[5] = "%.1f" % (c.vitesse.length() / NOEUD)
			var bc := arpa.bcr_bct(c, t)
			if is_finite(bc.x):
				valeurs[6] = _distance_fiche(bc.x)
				valeurs[7] = "%.1f" % (bc.y / 60.0)
	if _limite_vue == "cpa":
		valeurs[2] = "%.1f" % cpa_limite
	if _limite_vue == "tcpa":
		valeurs[3] = "%.1f" % tcpa_limite
	var sans_vitesse := not _vitesse_valide()
	for i in 8:
		var y := r.position.y + (i + 1) * HAUTEUR_LIGNE_FICHE
		var couleur := VERT
		if (i == 2 and _limite_vue == "cpa") or (i == 3 and _limite_vue == "tcpa"):
			couleur = JAUNE
		elif c != null and i >= 1 and (not is_finite(hdg) or (i in [4, 5] and sans_vitesse)):
			couleur = ROUGE
		var libelle: String = LIGNES_FICHE[i + 1]
		if i in [4, 5] and not _au_fond():
			libelle = "CSE" if i == 4 else "STW"   # route et vitesse de la cible sur l'eau (UG 7.20)
		_texte(Rect2(r.position.x, y, 80, HAUTEUR_LIGNE_FICHE), libelle, VERT, -1)
		_texte(Rect2(r.position.x, y, 111, HAUTEUR_LIGNE_FICHE), valeurs[i], couleur, 1)
		_texte(Rect2(r.position.x + 117, y, 60, HAUTEUR_LIGNE_FICHE), unites[i], VERT, -1)


static func _distance_fiche(metres: float) -> String:
	return "%.2f" % (metres / MILLE) if metres < MILLE else "%.1f" % (metres / MILLE)


static func _milles(valeur: float) -> String:
	return String.num(valeur, 2) if valeur < 1.0 else "%.1f" % valeur


static func _distance(metres: float) -> String:
	return "%.2f" % (metres / MILLE) if metres < 10.0 * MILLE else "%.1f" % (metres / MILLE)


## Durée de la case TRAILS : maximale quelques secondes après un choix, puis compteur de montée jusqu'à la durée
## maximale ; PERM au-delà de 99 min (UG 5.9).
func _texte_trainees() -> String:
	var maximum := duree_trainees(echelle, trainees)
	var age := video.heure - _trainees_debut if is_finite(video.heure) and is_finite(_trainees_debut) else 0.0
	if trainees == 3:
		return "PERM" if age > PERM_AFFICHEE else _compteur(age)
	if Time.get_ticks_msec() - _trainees_choix_ms < MONTRE_DUREE_MS or age >= maximum:
		return _duree(maximum)
	return _compteur(age)


static func _compteur(secondes: float) -> String:
	return "%d S" % floori(secondes) if secondes < 120.0 else "%d MIN" % floori(secondes / 60.0)


static func _duree(secondes: float) -> String:
	return "%d MIN" % roundi(secondes / 60.0) if fmod(secondes, 60.0) == 0.0 else "%d S" % roundi(secondes)
