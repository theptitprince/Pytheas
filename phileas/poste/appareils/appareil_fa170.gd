# ETDEL © 2026 — moniteur AIS à l'image du Furuno FA-170 (J11b) : traceur, listes, CPA/TCPA, voyage, alertes
#
# 0.20.0 (J11b). D'après la description publique du moniteur du transpondeur de classe A FA-170 (notice OME-44900-G :
# § 1.1 touches, § 1.4 écran, § 1.6 données de voyage, § 1.7 et annexe 2 alertes, § 1.8 écrans ; résumé dans
# docs/recherches/appareils_reels_references.md § 1), redessiné, sans logo ni marque d'homologation :
# - façade (0.21.0, d'après la photo d'ETDEL) : écran couleur en haut, touches en deux rangées dessous (BRILL, DISP,
#   MENU/ESC ; POWER, NAV STATUS, ENT/ACK), grille du haut-parleur, pavé rond à quatre flèches à droite ;
# - écran : barre d'état en haut (indicateur tournant de l'appareil vivant, CLASS A, TX/RX, alerte, MMSI propre),
#   écran courant au centre, bandeau des touches utiles en bas ;
# - boucle DISP : traceur nord en haut (portées 0,125 à 24 NM, cibles en triangles creux, cible choisie encadrée,
#   fiche rapide), liste des cibles (triée par distance), liste des cibles dangereuses (CPA, TCPA), propre navire
#   (capteurs, voyage, identité, dimensions), alertes ; ENT : fiche de la cible (capteurs, voyage, identité,
#   dimensions ; DANGER, LOST) ;
# - NAV STATUS : statut de navigation (message ais) ; MENU : données de voyage (destination, heure d'arrivée, tirant
#   d'eau, personnes à bord ; message ais, contrôlé par le serveur) et réglages de l'utilisateur (seuils CPA et TCPA de
#   l'alerte de collision, alerte en service) gardés côté cabine ;
# - BRILL : fenêtre de luminosité (BRILL : niveau suivant ; DISP pendant la fenêtre : jour, crépuscule, nuit) ;
#   MENU/ESC appui long : écran des alertes ; ENT/ACK : acquitte les alertes ; POWER : afficheur « ais » (message
#   afficheur, partagé avec l'onglet AIS ; le transpondeur continue d'émettre).
# « On joue le vrai » : le moniteur ne connaît que les messages AIS reçus (etat.cibles_ais : VDM des autres navires ;
# etat.ais_propre : VDO de son transpondeur) ; distance, relèvement, CPA et TCPA sont calculés ici, sur les dernières
# positions, routes et vitesses fond reçues, jamais sur la vérité du serveur (règle 4). Calcul : plan local
# équirectangulaire centré sur la position propre (x = Δλ·cos φ₀·60, y = Δφ·60, milles ; erreur négligeable aux
# portées du traceur), mouvement rectiligne uniforme : p position relative de la cible, v = v_cible − v_propre (nœuds),
# TCPA = −p·v / |v|² (h), CPA = |p + v·TCPA| ; mouvement relatif nul : CPA = distance, TCPA indéfini ; TCPA négatif :
# cibles qui s'éloignent (CPA passé). Positions non extrapolées depuis le dernier message (âge affiché).
# Alertes calculées par le moniteur (genre « ais », acquittées pour toutes les fenêtres du navire) :
# - « ais:cpa » : une cible non perdue a CPA ≤ seuil et 0 ≤ TCPA ≤ seuil (alerte de collision, notice § 1.7) ;
# - « ais:perdue » : une cible qui était dangereuse n'est plus reçue (délais de perte de la notice selon sa vitesse et
#   son statut ; effacée de l'écran à 7 min) ;
# - « ais:statut » : statut de navigation propre au mouillage ou amarré alors que la vitesse fond reçue dépasse 3 nœuds
#   (alerte « état de navigation incohérent » de la notice, annexe 2 ; seuil ESTIME, celui des cadences ITU-R M.1371).
# Non simulé (n'apparaît pas) : messages adressés et diffusés, dispositifs de localisation (SART, MOB, EPIRB), canaux
# régionaux, mode longue portée, diagnostics, mode INLAND, menus d'installation, onglet « qualité » d'une cible, tri
# automatique différé (la liste est toujours triée par distance), extrapolation des positions.
# Écrans en anglais, comme l'appareil réel (termes de la notice ; question 205), point décimal.
extends "res://poste/appareils/appareil.gd"

const APPAREIL := "fa170"
const INSTRUMENT := "ais"
const NOEUD := 1852.0 / 3600.0
const MINUTES_PAR_DEGRE := 60.0
## Portées du traceur (NM, notice § 1.8.1).
const PORTEES: Array[float] = [0.125, 0.25, 0.5, 0.75, 1.5, 3.0, 6.0, 12.0, 24.0]
## Écrans de la boucle DISP.
const TRACEUR := 0
const LISTE := 1
const DANGEREUSES := 2
const PROPRE := 3
const ALERTES := 4
const TITRES_ECRANS: Array[String] = ["PLOTTER", "TARGET LIST", "DANGEROUS TARGET LIST", "OWN SHIP DATA",
		"ALERT LIST"]
## Onglets de la fiche et du propre navire (notice § 1.8.4 : Sensor, Voyage, Identity, Scale).
const ONGLETS: Array[String] = ["SENSOR", "VOYAGE", "IDENTITY", "SCALE"]
## Gradation affichée dans la fenêtre BRILL (jour, crépuscule, nuit).
const NOMS_ECLAIRAGE_ECRAN: Array[String] = ["DAY", "DUSK", "NIGHT"]
## Statuts de navigation (ITU-R M.1371-5, message 1), libellés de l'écran (Protocole.STATUTS_AIS reste celui de
## l'interface en français).
const STATUTS_ECRAN: Array[String] = ["UNDER WAY USING ENGINE", "AT ANCHOR", "NOT UNDER COMMAND",
		"RESTRICTED MANOEUVRABILITY", "CONSTRAINED BY DRAUGHT", "MOORED", "AGROUND", "ENGAGED IN FISHING",
		"UNDER WAY SAILING", "RESERVED (9)", "RESERVED (10)", "TOWING ASTERN", "PUSHING AHEAD/TOWING ALONGSIDE",
		"RESERVED (13)", "AIS-SART ACTIVE", "UNDEFINED"]
## Perte d'une cible (s sans message de position, notice § 1.8.4) : au mouillage ou amarrée à 3 nœuds au plus, 0 à
## 14 nœuds, 14 à 23 nœuds, au-delà ; effacement de l'écran.
const PERTE_MOUILLAGE := 420.0
const PERTE_LENTE := 50.0
const PERTE_MOYENNE := 30.0
const PERTE_RAPIDE := 10.0
const EFFACEMENT := 420.0
const STATUTS_MOUILLE: Array[int] = [1, 5]
const VITESSE_STATUT_MAX := 3.0           # nœuds (ESTIME : seuil des cadences ITU-R M.1371-5 au mouillage)
## Statuts proposés par NAV STATUS (ceux qu'un transpondeur de classe A laisse choisir, comme instrument_ais.gd).
const STATUTS_CHOISIS: Array[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 15]
## Seuils de l'alerte de collision proposés (ESTIME : pas de la notice non relevés ; 6,0 NM et 60 min : exemple de
## la notice).
const SEUILS_CPA: Array[float] = [0.1, 0.2, 0.3, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0]
const SEUILS_TCPA: Array[int] = [1, 2, 3, 5, 6, 10, 12, 15, 20, 30, 40, 50, 60]
## Caractères de la destination (table AIS à 6 bits, ceux qu'on saisit à la croix ; espace en tête).
const CARACTERES_DESTINATION := " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-./"
const CHIFFRES := "0123456789"
## Menus.
const MENU_FERME := ""
const MENU_RACINE := "racine"
const MENU_VOYAGE := "voyage"
const MENU_REGLAGES := "reglages"
const MENU_STATUT := "statut"
const ENTREES_RACINE: Array[String] = ["VOYAGE DATA", "USER SETTINGS"]
const CHAMPS_VOYAGE: Array[String] = ["destination", "eta", "tirant", "personnes"]
const LIBELLES_VOYAGE: Array[String] = ["DESTINATION", "ETA (UTC)", "DRAUGHT", "PERSONS ON BOARD (POB)"]
const ENTREES_REGLAGES: Array[String] = ["COLLISION ALERT", "CPA", "TCPA"]
const DUREE_FENETRE_BRILL := 4.0          # s, fenêtre de luminosité (ESTIME)
const DELAI_ATTENTE := 3.0                # s, ordre envoyé montré en attente

## Horloge des essais (ms) ; −1 : Time.get_ticks_msec.
var horloge_ms := -1

var ecran := TRACEUR
var fiche := false                        # fiche de la cible choisie ouverte
var onglet_fiche := 0
var onglet_propre := 0
var choisie := 0                          # MMSI de la cible choisie (0 : aucune)
var menu := MENU_FERME
var ligne_menu := 0
var edition := {}                          # {champ, texte, curseur} : saisie en cours
var _fenetre_brill := -100.0
var _analyse: Array[Dictionary] = []       # cibles analysées (triées par distance)
var _etaient_dangereuses := {}             # MMSI → vrai : cibles vues dangereuses (perte surveillée)
var _demande := {}                         # ordre envoyé pas encore publié : {cle: valeur, "instant": s}


func taille_facade() -> Vector2:
	return Vector2(520.0, 600.0)            # ESTIME : proportions relevées sur la photo d'ETDEL (0.21.0)


func rect_ecran() -> Rect2:
	return Rect2(60.0, 60.0, 400.0, 276.0)


func reglages_defaut() -> Dictionary:
	# ESTIME : seuils par défaut d'un ferry en Manche (1 NM, 12 min), à régler par l'officier.
	return {"portee": 6, "alerte_collision": true, "cpa": 1.0, "tcpa": 12}


func palette() -> Dictionary:
	match eclairage:
		CREPUSCULE:
			return {"fond": Color("0b1a2c"), "texte": Color("b8c7d6"), "fort": Color("e6eef5"),
					"faible": Color("5c7088"), "accent": Color("4fc3e8"), "alarme": Color("ff4a3d"),
					"grille": Color("27405c"), "propre": Color("e6eef5"), "barre": Color("17304d"),
					"cible": Color("7fe07f"), "choix": Color("ffd84a")}
		NUIT:
			return {"fond": Color("000000"), "texte": Color("b0602a"), "fort": Color("d47a30"),
					"faible": Color("5a2e12"), "accent": Color("c85a28"), "alarme": Color("d02818"),
					"grille": Color("2a1408"), "propre": Color("d47a30"), "barre": Color("140a04"),
					"cible": Color("b0602a"), "choix": Color("e09040")}
	return {"fond": Color("eef2f5"), "texte": Color("1e2a36"), "fort": Color("000000"), "faible": Color("7a8896"),
			"accent": Color("1560a8"), "alarme": Color("d01c10"), "grille": Color("b8c4ce"),
			"propre": Color("000000"), "barre": Color("1c1c1c"), "cible": Color("0a7a20"), "choix": Color("c06000")}


## Écran de jour (fond clair) : la luminosité le pâlit au lieu de l'assombrir.
func couleur(cle: String) -> Color:
	var c: Color = palette().get(cle, Color.MAGENTA)
	if eclairage == JOUR:
		return c.lerp(Color("c8ced3"), 0.4 * (1.0 - float(luminosite) / NIVEAUX_LUMINOSITE)) if cle == "fond" else c
	return lum(c)


func _maintenant_ms() -> int:
	return Time.get_ticks_msec() if horloge_ms < 0 else horloge_ms


# --- Calculs du moniteur -------------------------------------------------------------------------------------------

## Position relative (milles : x vers l'Est, y vers le Nord) du point (lat, lon) vu de (lat0, lon0), plan local
## équirectangulaire.
static func vecteur_nm(lat0: float, lon0: float, lat: float, lon: float) -> Vector2:
	return Vector2(wrapf(lon - lon0, -180.0, 180.0) * MINUTES_PAR_DEGRE * cos(deg_to_rad(lat0)),
			(lat - lat0) * MINUTES_PAR_DEGRE)


## Vitesse (nœuds, x vers l'Est, y vers le Nord) d'une vitesse fond (m/s) et d'une route fond (rad) ; nulle si
## l'une manque.
static func vitesse_kn(sog: float, cog: float) -> Vector2:
	if not is_finite(sog) or not is_finite(cog):
		return Vector2.ZERO
	return Vector2(sin(cog), cos(cog)) * (sog / NOEUD)


## [CPA (NM), TCPA (min ; NAN : mouvement relatif nul)] d'une cible en position relative `p` (NM) et vitesse relative
## `v` (nœuds).
static func cpa_tcpa(p: Vector2, v: Vector2) -> Array[float]:
	var v2 := v.length_squared()
	if v2 < 1e-9:
		return [p.length(), NAN]
	var t := -p.dot(v) / v2
	return [(p + v * t).length(), t * 60.0]


## Délai de perte (s) d'une cible selon sa vitesse fond (m/s) et son statut (notice § 1.8.4).
static func delai_perte(sog: float, statut: int) -> float:
	var kn := sog / NOEUD if is_finite(sog) else 0.0
	if STATUTS_MOUILLE.has(statut) and kn <= 3.0:
		return PERTE_MOUILLAGE
	if kn <= 14.0:
		return PERTE_LENTE
	if kn <= 23.0:
		return PERTE_MOYENNE
	return PERTE_RAPIDE


static func _nombre(d: Dictionary, cle: String) -> float:
	var v: Variant = d.get(cle)
	return float(v) if typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT else NAN


## Position propre reçue (VDO) : [lat, lon] ; vide sans position.
func position_propre() -> Array:
	if etat == null:
		return []
	var lat := _nombre(etat.ais_propre, "lat")
	var lon := _nombre(etat.ais_propre, "lon")
	return [lat, lon] if is_finite(lat) and is_finite(lon) else []


## Cibles reçues analysées, triées par distance : {mmsi, nom, donnees, dist, rlv, cpa, tcpa, age, perdue, dangereuse,
## position (Vector2, NM)} ; distance et relèvement NAN sans position propre.
func analyser() -> Array[Dictionary]:
	var resultat: Array[Dictionary] = []
	if etat == null:
		_analyse = resultat
		return resultat
	var propre := position_propre()
	var v_propre := vitesse_kn(_nombre(etat.ais_propre, "sog"), _nombre(etat.ais_propre, "cog"))
	var maintenant_ms := _maintenant_ms()
	var seuil_cpa := float(reglage("cpa"))
	var seuil_tcpa := float(int(reglage("tcpa")))
	for mmsi: Variant in etat.cibles_ais:
		var d: Dictionary = etat.cibles_ais[mmsi]
		var age := (maintenant_ms - int(d.get("recu_ms", d.get("recu_statique_ms", maintenant_ms)))) / 1000.0
		if age >= EFFACEMENT or not d.has("recu_ms"):
			continue            # effacée (7 min), ou seulement des données statiques
		var c := {"mmsi": int(mmsi), "nom": str(d.get("nom", "")).strip_edges(), "donnees": d, "age": age,
				"dist": NAN, "rlv": NAN, "cpa": NAN, "tcpa": NAN, "position": Vector2(NAN, NAN), "dangereuse": false}
		c["perdue"] = age > delai_perte(_nombre(d, "sog"), int(d.get("statut", 15)))
		var lat := _nombre(d, "lat")
		var lon := _nombre(d, "lon")
		if not propre.is_empty() and is_finite(lat) and is_finite(lon):
			var p := vecteur_nm(propre[0], propre[1], lat, lon)
			c["position"] = p
			c["dist"] = p.length()
			c["rlv"] = fposmod(atan2(p.x, p.y), TAU)
			var r := cpa_tcpa(p, vitesse_kn(_nombre(d, "sog"), _nombre(d, "cog")) - v_propre)
			c["cpa"] = r[0]
			c["tcpa"] = r[1]
			c["dangereuse"] = bool(reglage("alerte_collision")) and not bool(c["perdue"]) and r[0] <= seuil_cpa \
					and is_finite(r[1]) and r[1] >= 0.0 and r[1] <= seuil_tcpa
		resultat.append(c)
	resultat.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var da: float = a["dist"]
		var db: float = b["dist"]
		if is_nan(da) != is_nan(db):
			return is_nan(db)
		return da < db if not is_nan(da) else int(a["mmsi"]) < int(b["mmsi"]))
	_analyse = resultat
	return resultat


func apres_etat() -> void:
	var presentes := {}
	for c in analyser():
		presentes[int(c["mmsi"])] = c
		if bool(c["dangereuse"]):
			_etaient_dangereuses[int(c["mmsi"])] = true
	for mmsi: int in _etaient_dangereuses.keys():
		var c: Dictionary = presentes.get(mmsi, {})
		if c.is_empty() or (not bool(c["perdue"]) and not bool(c["dangereuse"])):
			_etaient_dangereuses.erase(mmsi)     # effacée, ou reçue de nouveau sans danger
	if not _demande.is_empty() and (_demande_publiee() or maintenant() - float(_demande["instant"]) > DELAI_ATTENTE):
		_demande = {}


func cibles() -> Array[Dictionary]:
	return _analyse


func dangereuses() -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for c in _analyse:
		if bool(c["dangereuse"]):
			r.append(c)
	return r


## Cibles perdues qui étaient dangereuses (alerte de perte).
func perdues() -> Array[Dictionary]:
	var r: Array[Dictionary] = []
	for c in _analyse:
		if bool(c["perdue"]) and _etaient_dangereuses.has(int(c["mmsi"])):
			r.append(c)
	return r


## Statut propre incohérent : au mouillage ou amarré, vitesse fond reçue au-delà de VITESSE_STATUT_MAX.
func statut_incoherent() -> bool:
	if etat == null:
		return false
	var sog := _nombre(etat.ais_propre, "sog")
	return STATUTS_MOUILLE.has(statut()) and is_finite(sog) and sog / NOEUD > VITESSE_STATUT_MAX


func genres_alarmes() -> Array:
	return ["ais"]


func alarmes_presentes() -> PackedStringArray:
	var codes := PackedStringArray()
	if not allume():
		return codes
	if not dangereuses().is_empty():
		codes.append(Protocole.ALARME_AIS_CPA)
	if not perdues().is_empty():
		codes.append(Protocole.ALARME_AIS_PERDUE)
	if statut_incoherent():
		codes.append(Protocole.ALARME_AIS_STATUT)
	return codes


# --- Transpondeur : état publié et ordres ----------------------------------------------------------------------------

func emission() -> bool:
	return etat == null or etat.ais_en_service


func statut() -> int:
	return 0 if etat == null else etat.ais_statut


## Données de voyage publiées : destination, eta, tirant (m), personnes.
func voyage_publie(champ: String) -> Variant:
	if etat == null:
		return {"destination": "", "eta": "", "tirant": 0.0, "personnes": 0}[champ]
	match champ:
		"destination":
			return etat.ais_destination
		"eta":
			return etat.ais_eta
		"tirant":
			return etat.ais_tirant
	return etat.ais_personnes


func _demande_publiee() -> bool:
	for cle: String in _demande:
		if cle == "instant":
			continue
		var publie: Variant = statut() if cle == "statut" else voyage_publie(cle)
		if cle == "tirant":
			if not is_equal_approx(float(publie), float(_demande[cle])):
				return false
		elif str(publie) != str(_demande[cle]):
			return false
	return true


## Vrai si un ordre sur `cle` est envoyé et pas encore publié.
func en_attente(cle: String) -> bool:
	return _demande.has(cle) and maintenant() - float(_demande["instant"]) < DELAI_ATTENTE


func envoyer_statut(nouveau: int) -> void:
	if not envoyer_ais.is_valid() or nouveau < 0 or nouveau > Protocole.STATUT_AIS_MAX:
		return
	_demande = {"statut": nouveau, "instant": maintenant()}
	envoyer_ais.call(emission(), nouveau)


func envoyer_voyage(champ: String, valeur: Variant) -> void:
	if not envoyer_voyage_ais.is_valid():
		return
	_demande = {champ: valeur, "instant": maintenant()}
	envoyer_voyage_ais.call({champ: valeur})


## MMSI du navire propre : message VDO reçu, sinon la description (comme instrument_ais.gd) ; "" : inconnu.
func mmsi_propre() -> String:
	if etat != null and etat.ais_propre.has("mmsi"):
		return str(int(etat.ais_propre["mmsi"]))
	if description == null:
		return ""
	var valeur: Variant = description.get("mmsi")
	if valeur == null:
		valeur = description.apparence.get("mmsi")
	if valeur == null:
		return ""
	return str(int(valeur)) if typeof(valeur) == TYPE_FLOAT else str(valeur)


func nom_propre() -> String:
	if etat != null and str(etat.ais_propre.get("nom", "")).strip_edges() != "":
		return str(etat.ais_propre["nom"]).strip_edges()
	if description == null:
		return ""
	var nom := str(description.apparence.get("nom", "")).strip_edges()
	return (nom if not nom.is_empty() else description.titre).to_upper().left(20)


# --- Touches ---------------------------------------------------------------------------------------------------------

func fenetre_brill_ouverte() -> bool:
	return maintenant() - _fenetre_brill < DUREE_FENETRE_BRILL


func touche_brill() -> void:
	if fenetre_brill_ouverte():
		luminosite = luminosite % NIVEAUX_LUMINOSITE + 1
		enregistrer_reglages()
	_fenetre_brill = maintenant()
	queue_redraw()


func touche_disp() -> void:
	if fenetre_brill_ouverte():
		changer_eclairage()               # DISP dans la fenêtre de luminosité : jour, crépuscule, nuit
		_fenetre_brill = maintenant()
		return
	if menu != MENU_FERME:
		return
	fiche = false
	ecran = (ecran + 1) % TITRES_ECRANS.size()
	queue_redraw()


func touche_menu() -> void:
	if not edition.is_empty():
		edition = {}
	elif fiche:
		fiche = false
	elif menu == MENU_FERME:
		menu = MENU_RACINE
		ligne_menu = 0
	elif menu == MENU_RACINE or menu == MENU_STATUT:
		menu = MENU_FERME
	else:
		ligne_menu = 0 if menu == MENU_VOYAGE else 1
		menu = MENU_RACINE
	queue_redraw()


## Appui long sur MENU/ESC : écran des alertes.
func touche_menu_long() -> void:
	menu = MENU_FERME
	edition = {}
	fiche = false
	ecran = ALERTES
	queue_redraw()


func touche_nav_status() -> void:
	edition = {}
	fiche = false
	menu = MENU_STATUT
	ligne_menu = maxi(STATUTS_CHOISIS.find(statut()), 0)
	queue_redraw()


func touche_ent() -> void:
	if alarme_a_acquitter():
		acquitter_alarmes()
		return
	match menu:
		MENU_RACINE:
			menu = MENU_VOYAGE if ligne_menu == 0 else MENU_REGLAGES
			ligne_menu = 0
		MENU_STATUT:
			envoyer_statut(STATUTS_CHOISIS[ligne_menu])
			menu = MENU_FERME
		MENU_VOYAGE:
			if edition.is_empty():
				commencer_edition(CHAMPS_VOYAGE[ligne_menu])
			else:
				valider_edition()
		MENU_REGLAGES:
			_changer_reglage(ligne_menu, 1)
		_:
			if ecran == TRACEUR or ecran == LISTE or ecran == DANGEREUSES:
				if choisie != 0 and _cible(choisie) != {}:
					fiche = not fiche
					onglet_fiche = 0
	queue_redraw()


func touche_haut() -> void:
	_croix(0, -1)


func touche_bas() -> void:
	_croix(0, 1)


func touche_gauche() -> void:
	_croix(-1, 0)


func touche_droite() -> void:
	_croix(1, 0)


func _croix(dx: int, dy: int) -> void:
	if not edition.is_empty():
		var jeu := _jeu(str(edition["champ"]))
		var texte_edite: String = edition["texte"]
		var curseur: int = edition["curseur"]
		if dx != 0:
			edition["curseur"] = clampi(curseur + dx, 0, texte_edite.length() - 1)
		else:
			var i := jeu.find(texte_edite[curseur])
			var nouveau := jeu[posmod(i - dy, jeu.length())]
			edition["texte"] = texte_edite.left(curseur) + nouveau + texte_edite.substr(curseur + 1)
		queue_redraw()
		return
	match menu:
		MENU_RACINE, MENU_VOYAGE, MENU_STATUT:
			var n := {MENU_RACINE: ENTREES_RACINE.size(), MENU_VOYAGE: CHAMPS_VOYAGE.size(),
					MENU_STATUT: STATUTS_CHOISIS.size()}[menu] as int
			if dy != 0:
				ligne_menu = posmod(ligne_menu + dy, n)
		MENU_REGLAGES:
			if dy != 0:
				ligne_menu = posmod(ligne_menu + dy, ENTREES_REGLAGES.size())
			else:
				_changer_reglage(ligne_menu, dx)
		_:
			if fiche:
				if dx != 0:
					onglet_fiche = posmod(onglet_fiche + dx, ONGLETS.size())
			elif ecran == TRACEUR:
				if dy != 0:
					poser_reglage("portee", clampi(int(reglage("portee")) + dy, 0, PORTEES.size() - 1))
				else:
					_choisir_voisine(dx)
			elif ecran == LISTE or ecran == DANGEREUSES:
				if dy != 0:
					_choisir_voisine(dy)
			elif ecran == PROPRE and dx != 0:
				onglet_propre = posmod(onglet_propre + dx, ONGLETS.size())
	queue_redraw()


## Cible voisine de la cible choisie dans l'ordre de l'écran (liste, ou dangereuses).
func _choisir_voisine(sens: int) -> void:
	var liste := dangereuses() if ecran == DANGEREUSES else cibles()
	if liste.is_empty():
		choisie = 0
		return
	var i := -1
	for j in liste.size():
		if int(liste[j]["mmsi"]) == choisie:
			i = j
	choisie = int(liste[posmod(i + sens, liste.size()) if i >= 0 else 0]["mmsi"])


func choisir_cible(mmsi: int) -> void:
	choisie = mmsi
	queue_redraw()


func _cible(mmsi: int) -> Dictionary:
	for c in _analyse:
		if int(c["mmsi"]) == mmsi:
			return c
	return {}


func _changer_reglage(ligne: int, sens: int) -> void:
	if sens == 0:
		return
	match ligne:
		0:
			poser_reglage("alerte_collision", not bool(reglage("alerte_collision")))
		1:
			var i := SEUILS_CPA.find(float(reglage("cpa")))
			poser_reglage("cpa", SEUILS_CPA[clampi((i if i >= 0 else 4) + sens, 0, SEUILS_CPA.size() - 1)])
		2:
			var i := SEUILS_TCPA.find(int(reglage("tcpa")))
			poser_reglage("tcpa", SEUILS_TCPA[clampi((i if i >= 0 else 6) + sens, 0, SEUILS_TCPA.size() - 1)])
	apres_etat()


# --- Saisie des données de voyage -------------------------------------------------------------------------------------

func _jeu(champ: String) -> String:
	return CARACTERES_DESTINATION if champ == "destination" else CHIFFRES


## Texte de saisie d'un champ depuis la valeur publiée : destination sur 20 caractères, ETA « MMJJhhmm », tirant
## « DDd » (décimètres), personnes « DDDD ».
func texte_initial(champ: String) -> String:
	match champ:
		"destination":
			return str(voyage_publie("destination")).to_upper().rpad(Protocole.DESTINATION_AIS_MAX).left(
					Protocole.DESTINATION_AIS_MAX)
		"eta":
			var eta := str(voyage_publie("eta"))
			return eta if eta.length() == 8 else "00000000"
		"tirant":
			return "%03d" % roundi(float(voyage_publie("tirant")) * 10.0)
	return "%04d" % int(voyage_publie("personnes"))


func commencer_edition(champ: String) -> void:
	edition = {"champ": champ, "texte": texte_initial(champ), "curseur": 0}
	queue_redraw()


## Valeur du protocole d'un texte saisi (bornée comme le serveur l'exige).
static func valeur_saisie(champ: String, texte_saisi: String) -> Variant:
	match champ:
		"destination":
			return texte_saisi.strip_edges(false, true)
		"eta":
			if texte_saisi == "00000000":
				return ""
			var mois := mini(texte_saisi.substr(0, 2).to_int(), 12)
			var jour := mini(texte_saisi.substr(2, 2).to_int(), 31)
			var heure := mini(texte_saisi.substr(4, 2).to_int(), 24)
			var minute := mini(texte_saisi.substr(6, 2).to_int(), 60)
			return "%02d%02d%02d%02d" % [mois, jour, heure, minute]
		"tirant":
			return minf(texte_saisi.to_int() / 10.0, Protocole.TIRANT_AIS_MAX)
	return mini(texte_saisi.to_int(), Protocole.PERSONNES_AIS_MAX)


func valider_edition() -> void:
	if edition.is_empty():
		return
	var champ: String = edition["champ"]
	envoyer_voyage(champ, valeur_saisie(champ, edition["texte"]))
	edition = {}
	queue_redraw()


## Texte affiché d'une donnée de voyage publiée.
func texte_voyage(champ: String) -> String:
	match champ:
		"destination":
			var d := str(voyage_publie("destination"))
			return d if not d.is_empty() else "---"
		"eta":
			return texte_eta(str(voyage_publie("eta")))
		"tirant":
			var t := float(voyage_publie("tirant"))
			return "%.1f m" % t if t > 0.0 else "---"
	var n := int(voyage_publie("personnes"))
	return str(n) if n > 0 else "---"


static func texte_eta(eta: String) -> String:
	if eta.length() != 8:
		return "---"
	return "%s/%s %s:%s" % [eta.substr(0, 2), eta.substr(2, 2), eta.substr(4, 2), eta.substr(6, 2)]


# --- Mise en forme -----------------------------------------------------------------------------------------------------

static func texte_position(valeur: float, positif: String, negatif: String, chiffres_degres: int) -> String:
	if not is_finite(valeur):
		return "---°--.---'"
	var a := absf(valeur)
	var degres := floori(a)
	var minutes := (a - degres) * 60.0
	if minutes >= 59.9995:
		degres += 1
		minutes = 0.0
	return ("%0" + str(chiffres_degres) + "d°%06.3f'%s") % [degres, minutes, positif if valeur >= 0.0 else negatif]


static func texte_angle(a: float) -> String:
	return "%05.1f°" % rad_to_deg(fposmod(a, TAU)) if is_finite(a) else "---.-°"


static func texte_nm(d: float, decimales := 2) -> String:
	return ("%." + str(decimales) + "f NM") % d if is_finite(d) else "--.-- NM"


static func texte_tcpa(t: float) -> String:
	if not is_finite(t):
		return "---.- min"
	return "%.1f min" % t if t >= 0.0 else "---.- min"


static func texte_age(age: float) -> String:
	if age < 60.0:
		return "%ds" % int(age)
	return "%dm" % int(age / 60.0)


static func texte_sog(sog: float) -> String:
	return "%.1f kn" % (sog / NOEUD) if is_finite(sog) else "--.- kn"


## Type de navire (ITU-R M.1371-5, tableau 53), libellé court.
static func texte_type(code: int) -> String:
	if code >= 60 and code <= 69:
		return "PASSENGER"
	if code >= 70 and code <= 79:
		return "CARGO"
	if code >= 80 and code <= 89:
		return "TANKER"
	match code:
		30:
			return "FISHING"
		31, 32:
			return "TOWING"
		35:
			return "MILITARY"
		36:
			return "SAILING"
		37:
			return "PLEASURE CRAFT"
		50:
			return "PILOT VESSEL"
		52:
			return "TUG"
	return "---" if code == 0 else str(code)


func _libelle_statut(s: int) -> String:
	return STATUTS_ECRAN[s] if s >= 0 and s < STATUTS_ECRAN.size() else str(s)


# --- Dessin : façade -------------------------------------------------------------------------------------------------

func dessiner_facade(taille: Vector2) -> void:
	boitier(Rect2(Vector2.ZERO, taille), Color("3a3d41"), 44.0, Color(1, 1, 1, 0.07))
	draw_rect(Rect2(50.0, 50.0, 420.0, 296.0), Color("1b1c1e"))      # cadre de l'écran
	draw_rect(Rect2(205.0, 24.0, 110.0, 16.0), Color("303236"))      # plaque (sans logo)
	var gris := {"couleur": Color("2a2c2f"), "taille": 13.0, "forme": "ronde"}
	var petit := gris.merged({"taille": 11.0}, true)
	touche(Rect2(31.0, 392.0, 78.0, 56.0), "BRILL", touche_brill, gris)
	touche(Rect2(133.0, 392.0, 78.0, 56.0), "DISP", touche_disp, gris)
	var menu_options := petit.duplicate()
	menu_options["long"] = touche_menu_long
	touche(Rect2(223.0, 395.0, 78.0, 56.0), "MENU
ESC", touche_menu, menu_options)
	touche(Rect2(37.0, 467.0, 56.0, 56.0), "@marche", basculer_marche,
			{"couleur": Color("2a2c2f"), "forme": "ronde", "voyant": Color("40c060") if en_marche() else Color("203020")})
	touche(Rect2(121.0, 467.0, 78.0, 56.0), "NAV
STATUS", touche_nav_status, petit)
	touche(Rect2(223.0, 467.0, 78.0, 56.0), "ENT
ACK", touche_ent, petit)
	# Grille du haut-parleur.
	for ligne in 5:
		for colonne in 5:
			var point := Vector2(321.0 + colonne * 8.0, 441.0 + ligne * 8.0)
			if point.distance_to(Vector2(337.0, 457.0)) <= 18.0:
				draw_circle(point, 2.2, Color("1e1f22"))
	# Pavé rond à quatre flèches.
	var c := Vector2(435.0, 457.0)
	draw_circle(c, 76.0, Color("1e1f22"))
	draw_circle(c, 70.0, Color("2a2c2f"))
	var pave := {"couleur": Color("2a2c2f")}
	touche(Rect2(c.x - 20.0, c.y - 64.0, 40.0, 36.0), "@haut", touche_haut, pave)
	touche(Rect2(c.x - 20.0, c.y + 28.0, 40.0, 36.0), "@bas", touche_bas, pave)
	touche(Rect2(c.x - 64.0, c.y - 20.0, 36.0, 40.0), "@gauche", touche_gauche, pave)
	touche(Rect2(c.x + 28.0, c.y - 20.0, 36.0, 40.0), "@droite", touche_droite, pave)
	texte(Vector2(40.0, 566.0), "AIS", 13.0, Color("c8ccd0"), -1, police_facade())
	texte(Vector2(78.0, 566.0), "FA-170", 15.0, Color("c8ccd0"), -1, police_facade())


# --- Dessin : écran ----------------------------------------------------------------------------------------------------

const H_BARRE := 15.0
const H_GUIDE := 13.0
const T := 9.5                             # taille du texte courant (px de référence)


func dessiner_ecran(zone: Rect2) -> void:
	var barre := Rect2(zone.position, Vector2(zone.size.x, H_BARRE))
	var guide := Rect2(zone.position.x, zone.end.y - H_GUIDE, zone.size.x, H_GUIDE)
	var centre := Rect2(zone.position.x + 3.0, barre.end.y + 3.0, zone.size.x - 6.0, guide.position.y - barre.end.y - 6.0)
	_barre_etat(barre)
	if menu != MENU_FERME:
		_menu(centre)
	elif fiche and _cible(choisie) != {}:
		_fiche(centre, _cible(choisie))
	else:
		match ecran:
			TRACEUR:
				_traceur(centre)
			LISTE, DANGEREUSES:
				_liste(centre, ecran == DANGEREUSES)
			PROPRE:
				_propre(centre)
			ALERTES:
				_alertes(centre)
	_guide(guide)
	if fenetre_brill_ouverte():
		_fenetre_luminosite(zone)


## Barre d'état claire (sur le fond de l'écran, comme l'appareil réel), filet dessous.
func _barre_etat(barre: Rect2) -> void:
	draw_rect(barre, couleur("fond"))
	draw_line(Vector2(barre.position.x, barre.end.y), barre.end, couleur("fort"), 1.0)
	var clair := couleur("fort")
	var y := barre.position.y + 11.0
	# Indicateur tournant : l'appareil est vivant.
	var c := barre.position + Vector2(8.0, H_BARRE * 0.5)
	var a := fmod(maintenant() * 4.0, TAU)
	draw_line(c - Vector2.from_angle(a) * 4.5, c + Vector2.from_angle(a) * 4.5, clair, 1.5)
	texte(Vector2(barre.position.x + 17.0, y), "CLASS A", 8.0, clair)
	var tx := emission()
	texte(Vector2(barre.position.x + 64.0, y), "TX", 8.0, Color("1a9a3a") if tx and eclairage != NUIT else
			(couleur("fort") if tx else couleur("faible")))
	texte(Vector2(barre.position.x + 80.0, y), "RX", 8.0, Color("1a9a3a") if eclairage != NUIT else couleur("fort"))
	if alarme_active():
		var r := Rect2(barre.position.x + 100.0, barre.position.y + 2.0, 22.0, H_BARRE - 4.0)
		if not alarme_a_acquitter() or clignote():
			draw_rect(r, couleur("alarme"))
			texte_milieu(r.get_center(), "!", 9.0, Color.WHITE if eclairage != NUIT else Color.BLACK)
	texte(Vector2(barre.end.x - 4.0, y), "MMSI " + (mmsi_propre() if not mmsi_propre().is_empty() else "---------"),
			8.0, clair, 1)


## Bandeau des touches utiles de l'écran courant.
func _guide(guide: Rect2) -> void:
	draw_rect(guide, couleur("barre"))
	var clair := Color("c8d4e0") if eclairage != NUIT else couleur("texte")
	var elements: Array = []
	if not edition.is_empty():
		elements = [["@haut", "CHAR"], ["@droite", "CURSOR"], ["ENT", "CONFIRM"], ["ESC", "CANCEL"]]
	elif menu != MENU_FERME:
		elements = [["@haut", "SELECT"], ["ENT", "CONFIRM"], ["ESC", "BACK"]]
	elif fiche:
		elements = [["@droite", "TAB"], ["ESC", "BACK"]]
	else:
		match ecran:
			TRACEUR:
				elements = [["@haut", "RANGE"], ["@droite", "TARGET"], ["ENT", "DETAIL"], ["DISP", "SCREEN"]]
			LISTE, DANGEREUSES:
				elements = [["@haut", "TARGET"], ["ENT", "DETAIL"], ["DISP", "SCREEN"]]
			PROPRE:
				elements = [["@droite", "TAB"], ["DISP", "SCREEN"]]
			_:
				elements = [["ENT", "ACK"], ["DISP", "SCREEN"]]
	var x := guide.position.x + 4.0
	var y := guide.position.y + 10.0
	for e: Array in elements:
		var cle: String = e[0]
		if cle.begins_with("@"):
			symbole(Vector2(x + 4.0, guide.position.y + H_GUIDE * 0.5), 4.0, cle.substr(1), clair)
			x += 10.0
		else:
			texte(Vector2(x, y), cle, 7.5, clair)
			x += largeur_texte(cle, 7.5) + 3.0
		texte(Vector2(x, y), ":" + str(e[1]), 7.5, clair)
		x += largeur_texte(":" + str(e[1]), 7.5) + 10.0


func _fenetre_luminosite(zone: Rect2) -> void:
	var r := Rect2(zone.get_center() - Vector2(90.0, 26.0), Vector2(180.0, 52.0))
	draw_rect(r, couleur("barre"))
	draw_rect(r, couleur("fort"), false, 1.0)
	var clair := Color("e6eef5") if eclairage != NUIT else couleur("fort")
	texte(r.position + Vector2(8.0, 14.0), "BRILL", 9.0, clair)
	texte(r.position + Vector2(r.size.x - 8.0, 14.0), NOMS_ECLAIRAGE_ECRAN[eclairage], 9.0, clair, 1)
	for i in NIVEAUX_LUMINOSITE:
		var b := Rect2(r.position.x + 10.0 + i * 20.5, r.position.y + 24.0, 16.0, 16.0)
		draw_rect(b, clair if i < luminosite else Color(clair, 0.2))


func _titre(centre: Rect2, chaine: String) -> float:
	texte(centre.position + Vector2(2.0, 10.0), chaine, 10.0, couleur("accent"))
	draw_line(Vector2(centre.position.x, centre.position.y + 14.0), Vector2(centre.end.x, centre.position.y + 14.0),
			couleur("grille"), 1.0)
	return centre.position.y + 16.0


func _traceur(centre: Rect2) -> void:
	var cote := minf(centre.size.y, centre.size.x * 0.62)
	var carre := Rect2(centre.position, Vector2(cote, cote))
	var info := Rect2(carre.end.x + 4.0, centre.position.y, centre.end.x - carre.end.x - 4.0, centre.size.y)
	var danger := not dangereuses().is_empty()
	if danger and (not alarme_a_acquitter() or clignote()):
		draw_rect(carre.grow(-1.0), couleur("alarme"), false, 2.5)
	var c := carre.get_center()
	var rayon := cote * 0.5 - 6.0
	var portee: float = PORTEES[clampi(int(reglage("portee")), 0, PORTEES.size() - 1)]
	draw_arc(c, rayon, 0.0, TAU, 72, couleur("grille"), 1.0)
	draw_arc(c, rayon * 0.5, 0.0, TAU, 48, couleur("grille"), 1.0)
	draw_line(c - Vector2(0.0, rayon), c + Vector2(0.0, rayon), Color(couleur("grille"), 0.6), 1.0)
	draw_line(c - Vector2(rayon, 0.0), c + Vector2(rayon, 0.0), Color(couleur("grille"), 0.6), 1.0)
	texte(Vector2(c.x, carre.position.y + 9.0), "N", 8.0, couleur("faible"), 0)
	texte(carre.position + Vector2(3.0, carre.size.y - 3.0), texte_portee(portee), 8.5, couleur("fort"))
	# Navire propre : au centre, orienté selon son cap reçu (sinon sa route).
	var cap_propre := _nombre(etat.ais_propre, "cap") if etat != null else NAN
	if not is_finite(cap_propre) and etat != null:
		cap_propre = _nombre(etat.ais_propre, "cog")
	_symbole_navire(c, cap_propre if is_finite(cap_propre) else 0.0, 7.0, couleur("propre"), true)
	for cible_ in _analyse:
		var p: Vector2 = cible_["position"]
		if is_nan(p.x) or (danger and not bool(cible_["dangereuse"]) and int(cible_["mmsi"]) != choisie):
			continue        # cibles non dangereuses masquées tant qu'il y a un danger (notice § 1.8.3)
		if p.length() > portee:
			continue
		var ecran_ := c + Vector2(p.x, -p.y) / portee * rayon
		var d: Dictionary = cible_["donnees"]
		var cap := _nombre(d, "cap")
		if not is_finite(cap):
			cap = _nombre(d, "cog")
		var couleur_cible := couleur("alarme") if bool(cible_["dangereuse"]) else couleur("cible")
		_symbole_navire(ecran_, cap if is_finite(cap) else 0.0, 6.0, couleur_cible, false)
		if bool(cible_["perdue"]):
			draw_line(ecran_ - Vector2(5, 5), ecran_ + Vector2(5, 5), couleur_cible, 1.2)
			draw_line(ecran_ + Vector2(-5, 5), ecran_ + Vector2(5, -5), couleur_cible, 1.2)
		if int(cible_["mmsi"]) == choisie:
			draw_rect(Rect2(ecran_ - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), couleur("choix"), false, 1.2)
		cible(Rect2(ecran_ - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), choisir_cible.bind(int(cible_["mmsi"])))
	_fiche_rapide(info)


## Triangle creux (cible) ou plein (propre navire), pointe vers le cap.
func _symbole_navire(c: Vector2, cap: float, r: float, couleur_: Color, plein: bool) -> void:
	var avant := Vector2(sin(cap), -cos(cap))
	var cote := Vector2(-avant.y, avant.x)
	var points := PackedVector2Array([c + avant * r * 1.3, c - avant * r * 0.8 + cote * r * 0.7,
			c - avant * r * 0.8 - cote * r * 0.7])
	if plein:
		draw_colored_polygon(points, couleur_)
	else:
		points.append(points[0])
		draw_polyline(points, couleur_, 1.3, true)


func _fiche_rapide(info: Rect2) -> void:
	var c := _cible(choisie)
	draw_rect(info, couleur("grille"), false, 1.0)       # cadre de la fiche (comme l'appareil réel)
	var pas := clampf(info.size.y / 12.0, 12.0, 22.0)   # 11 lignes dans la hauteur de l'écran
	var y := info.position.y + pas * 0.85
	var faible := couleur("faible")
	var fort := couleur("fort")
	if c.is_empty():
		texte(Vector2(info.position.x + 2.0, y), "NO TARGET", 8.0, faible)
		return
	var d: Dictionary = c["donnees"]
	var lignes: Array = [["MMSI", str(c["mmsi"])], ["NAME", str(c["nom"]) if str(c["nom"]) != "" else "---"],
			["LAT", texte_position(_nombre(d, "lat"), "N", "S", 2)], ["LON", texte_position(_nombre(d, "lon"), "E", "W", 3)],
			["HDG", texte_angle(_nombre(d, "cap")).replace(".0°", "°")], ["SOG", texte_sog(_nombre(d, "sog"))],
			["COG", texte_angle(_nombre(d, "cog"))], ["RNG", texte_nm(c["dist"])], ["BRG", texte_angle(c["rlv"])],
			["CPA", texte_nm(c["cpa"])], ["TCPA", texte_tcpa(c["tcpa"])]]
	for ligne: Array in lignes:
		texte(Vector2(info.position.x + 3.0, y), str(ligne[0]), pas * 0.48, faible)
		texte(Vector2(info.end.x - 3.0, y), str(ligne[1]), pas * 0.6, fort, 1)
		y += pas
	if bool(c["dangereuse"]):
		texte(Vector2(info.position.x + 2.0, y), "DANGER", 9.0, couleur("alarme"))
	elif bool(c["perdue"]):
		texte(Vector2(info.position.x + 2.0, y), "LOST", 9.0, couleur("alarme"))


func _liste(centre: Rect2, seulement_dangereuses: bool) -> void:
	var y := _titre(centre, TITRES_ECRANS[DANGEREUSES if seulement_dangereuses else LISTE])
	var faible := couleur("faible")
	var colonnes: Array[float] = [centre.position.x + 2.0, centre.position.x + 182.0, centre.position.x + 240.0,
			centre.end.x - 2.0]
	var entetes := ["NAME / MMSI", "CPA", "TCPA", "AGE"] if seulement_dangereuses else ["NAME / MMSI", "RNG", "BRG", "AGE"]
	y += 10.0
	texte(Vector2(colonnes[0], y), entetes[0], 7.5, faible)
	texte(Vector2(colonnes[1] + 40.0, y), entetes[1], 7.5, faible, 1)
	texte(Vector2(colonnes[2] + 46.0, y), entetes[2], 7.5, faible, 1)
	texte(Vector2(colonnes[3], y), entetes[3], 7.5, faible, 1)
	y += 4.0
	var liste := dangereuses() if seulement_dangereuses else cibles()
	if liste.is_empty():
		texte(Vector2(colonnes[0], y + 16.0), "NO TARGET", 9.0, faible)
	var h := 17.0
	var lignes_max := int((centre.end.y - y) / h)
	for i in mini(liste.size(), lignes_max):
		var c: Dictionary = liste[i]
		var haut := y + i * h
		var choisie_ici := int(c["mmsi"]) == choisie
		var fort := couleur("fond") if choisie_ici else (couleur("alarme") if bool(c["dangereuse"]) else couleur("fort"))
		if choisie_ici:
			draw_rect(Rect2(centre.position.x, haut + 1.0, centre.size.x, h - 1.0), couleur("accent"))
		var base := haut + 12.0
		var nom := str(c["nom"]) if str(c["nom"]) != "" else str(c["mmsi"])
		texte(Vector2(colonnes[0], base), nom.left(20), 9.0, fort)
		if seulement_dangereuses:
			texte(Vector2(colonnes[1] + 40.0, base), "%.2f" % float(c["cpa"]), 9.0, fort, 1)
			texte(Vector2(colonnes[2] + 46.0, base), texte_tcpa(c["tcpa"]).trim_suffix(" min"), 9.0, fort, 1)
		else:
			texte(Vector2(colonnes[1] + 40.0, base), "%.2f" % float(c["dist"]) if is_finite(c["dist"]) else "--.--", 9.0,
					fort, 1)
			texte(Vector2(colonnes[2] + 46.0, base), texte_angle(c["rlv"]), 9.0, fort, 1)
		texte(Vector2(colonnes[3], base), "LOST" if bool(c["perdue"]) else texte_age(c["age"]), 8.0, fort, 1)
		cible(Rect2(centre.position.x, haut, centre.size.x, h), choisir_cible.bind(int(c["mmsi"])))


func _onglets(centre: Rect2, actif_: int) -> float:
	var l := centre.size.x / ONGLETS.size()
	for i in ONGLETS.size():
		var r := Rect2(centre.position.x + i * l, centre.position.y, l - 2.0, 15.0)
		draw_rect(r, couleur("accent") if i == actif_ else couleur("grille"))
		texte_milieu(r.get_center(), ONGLETS[i], 7.5, couleur("fond") if i == actif_ else couleur("texte"))
		cible(r, _choisir_onglet.bind(i))
	return centre.position.y + 20.0


func _choisir_onglet(i: int) -> void:
	if fiche:
		onglet_fiche = i
	else:
		onglet_propre = i
	queue_redraw()


func _champs(rect_: Rect2, y: float, lignes: Array) -> void:
	for ligne: Array in lignes:
		texte(Vector2(rect_.position.x + 4.0, y + 11.0), str(ligne[0]), 8.0, couleur("faible"))
		var c := couleur("alarme") if ligne.size() > 2 and bool(ligne[2]) else couleur("fort")
		texte(Vector2(rect_.end.x - 4.0, y + 11.0), str(ligne[1]), 9.5, c, 1)
		y += 19.0


func _fiche(centre: Rect2, c: Dictionary) -> void:
	var d: Dictionary = c["donnees"]
	var nom := str(c["nom"]) if str(c["nom"]) != "" else str(c["mmsi"])
	texte(centre.position + Vector2(2.0, 10.0), nom, 10.0, couleur("accent"))
	if bool(c["dangereuse"]) or bool(c["perdue"]):
		var etiquette := "DANGER" if bool(c["dangereuse"]) else "LOST"
		var r := Rect2(centre.end.x - 52.0, centre.position.y, 50.0, 13.0)
		draw_rect(r, couleur("alarme"))
		texte_milieu(r.get_center(), etiquette, 8.0, Color.WHITE)
	var y := _onglets(Rect2(centre.position.x, centre.position.y + 15.0, centre.size.x, centre.size.y), onglet_fiche)
	var lignes: Array = []
	match onglet_fiche:
		0:
			lignes = [["LAT", texte_position(_nombre(d, "lat"), "N", "S", 2)],
					["LON", texte_position(_nombre(d, "lon"), "E", "W", 3)],
					["ROT", ("%+.0f°/min" % rad_to_deg(_nombre(d, "rot") * 60.0)) if is_finite(_nombre(d, "rot")) else "---"],
					["SOG", texte_sog(_nombre(d, "sog"))], ["COG", texte_angle(_nombre(d, "cog"))],
					["HDG", texte_angle(_nombre(d, "cap"))], ["RNG / BRG", "%s  %s" % [texte_nm(c["dist"]),
					texte_angle(c["rlv"])]], ["CPA", texte_nm(c["cpa"]), c["dangereuse"]],
					["TCPA", texte_tcpa(c["tcpa"]), c["dangereuse"]]]
		1:
			lignes = [["NAV STATUS", _libelle_statut(int(d.get("statut", 15)))],
					["DESTINATION", str(d.get("destination", "")) if str(d.get("destination", "")) != "" else "---"],
					["ETA (UTC)", texte_eta(str(d.get("eta", "")))],
					["DRAUGHT", "%.1f m" % _nombre(d, "tirant") if is_finite(_nombre(d, "tirant")) else "---"]]
		2:
			lignes = [["MMSI", str(c["mmsi"])], ["NAME", nom], ["CALL SIGN", str(d.get("indicatif", "---"))],
					["IMO", str(int(d.get("imo", 0))) if int(d.get("imo", 0)) > 0 else "---"],
					["TYPE", texte_type(int(d.get("type_navire", 0)))]]
		_:
			lignes = _dimensions(d)
	_champs(centre, y, lignes)


func _dimensions(d: Dictionary) -> Array:
	var a := _nombre(d, "a")
	var b := _nombre(d, "b")
	var gauche := _nombre(d, "c")
	var droite := _nombre(d, "d")
	var lignes: Array = [["A (BOW)", "%d m" % int(a) if is_finite(a) else "---"],
			["B (STERN)", "%d m" % int(b) if is_finite(b) else "---"],
			["C (PORT)", "%d m" % int(gauche) if is_finite(gauche) else "---"],
			["D (STBD)", "%d m" % int(droite) if is_finite(droite) else "---"]]
	if is_finite(a) and is_finite(b) and is_finite(gauche) and is_finite(droite):
		lignes.append(["LENGTH × BEAM", "%d × %d m" % [int(a + b), int(gauche + droite)]])
	return lignes


func _propre(centre: Rect2) -> void:
	var y := _titre(centre, TITRES_ECRANS[PROPRE])
	y = _onglets(Rect2(centre.position.x, y + 2.0, centre.size.x, centre.size.y), onglet_propre)
	var d: Dictionary = etat.ais_propre if etat != null else {}
	var lignes: Array = []
	match onglet_propre:
		0:
			lignes = [["LAT", texte_position(_nombre(d, "lat"), "N", "S", 2)],
					["LON", texte_position(_nombre(d, "lon"), "E", "W", 3)],
					["SOG", texte_sog(_nombre(d, "sog"))], ["COG", texte_angle(_nombre(d, "cog"))],
					["HDG", texte_angle(_nombre(d, "cap"))],
					["ROT", ("%+.0f°/min" % rad_to_deg(_nombre(d, "rot") * 60.0)) if is_finite(_nombre(d, "rot")) else "---"]]
		1:
			lignes = [["NAV STATUS", _libelle_statut(statut()), statut_incoherent()],
					["DESTINATION", texte_voyage("destination")], ["ETA (UTC)", texte_voyage("eta")],
					["DRAUGHT", texte_voyage("tirant")], ["PERSONS ON BOARD (POB)", texte_voyage("personnes")]]
		2:
			lignes = [["MMSI", mmsi_propre() if not mmsi_propre().is_empty() else "---"],
					["NAME", nom_propre() if not nom_propre().is_empty() else "---"],
					["CALL SIGN", str(d.get("indicatif", "---"))],
					["TYPE", texte_type(int(d.get("type_navire", 0)))]]
		_:
			lignes = _dimensions(d)
	_champs(centre, y, lignes)


func _alertes(centre: Rect2) -> void:
	var y := _titre(centre, TITRES_ECRANS[ALERTES])
	var lignes: Array = []
	for c in dangereuses():
		lignes.append(["COLLISION ALERT", "%s  CPA %s  TCPA %s" % [str(c["nom"]) if str(c["nom"]) != "" else str(c["mmsi"]),
				texte_nm(c["cpa"]), texte_tcpa(c["tcpa"])], Protocole.ALARME_AIS_CPA])
	for c in perdues():
		lignes.append(["LOST TARGET", str(c["nom"]) if str(c["nom"]) != "" else str(c["mmsi"]),
				Protocole.ALARME_AIS_PERDUE])
	if statut_incoherent():
		lignes.append(["NAV STATUS INCORRECT", _libelle_statut(statut()), Protocole.ALARME_AIS_STATUT])
	if lignes.is_empty():
		texte(Vector2(centre.position.x + 4.0, y + 16.0), "NO ALERT", 9.0, couleur("faible"))
	for ligne: Array in lignes:
		var non_acquittee := alarme_non_acquittee(str(ligne[2]))
		var c := couleur("alarme") if non_acquittee else couleur("fort")
		if not non_acquittee or clignote():
			texte(Vector2(centre.position.x + 4.0, y + 12.0), str(ligne[0]), 9.0, c)
		texte(Vector2(centre.position.x + 4.0, y + 25.0), str(ligne[1]), 8.0, couleur("texte"))
		texte(Vector2(centre.end.x - 4.0, y + 12.0), "ACK" if not non_acquittee else "", 8.0, couleur("faible"), 1)
		y += 32.0


func _menu(centre: Rect2) -> void:
	match menu:
		MENU_RACINE:
			var y := _titre(centre, "MENU")
			for i in ENTREES_RACINE.size():
				_ligne_menu(centre, y + i * 20.0, i, "%d. %s" % [i + 1, ENTREES_RACINE[i]], "")
		MENU_STATUT:
			var y := _titre(centre, "NAV STATUS")
			var h := minf(17.0, (centre.end.y - y) / STATUTS_CHOISIS.size())
			for i in STATUTS_CHOISIS.size():
				var s := STATUTS_CHOISIS[i]
				var marque := "*" if s == statut() else ("~" if en_attente("statut") and int(_demande["statut"]) == s else "")
				_ligne_menu(centre, y + i * h, i, "%2d %s" % [s, _libelle_statut(s)], marque, h)
		MENU_VOYAGE:
			var y := _titre(centre, "VOYAGE DATA")
			for i in CHAMPS_VOYAGE.size():
				var champ := CHAMPS_VOYAGE[i]
				var valeur := texte_voyage(champ)
				if en_attente(champ) and clignote():
					valeur = ""
				_ligne_menu(centre, y + i * 34.0, i, LIBELLES_VOYAGE[i], "")
				if not edition.is_empty() and str(edition["champ"]) == champ:
					_saisie(Vector2(centre.position.x + 14.0, y + i * 34.0 + 30.0))
				else:
					texte(Vector2(centre.position.x + 14.0, y + i * 34.0 + 30.0), valeur, 10.0, couleur("fort"))
		MENU_REGLAGES:
			var y := _titre(centre, "USER SETTINGS")
			var valeurs := ["ON" if bool(reglage("alerte_collision")) else "OFF",
					("%.1f NM" % float(reglage("cpa"))), "%d min" % int(reglage("tcpa"))]
			for i in ENTREES_REGLAGES.size():
				_ligne_menu(centre, y + i * 20.0, i, ENTREES_REGLAGES[i], valeurs[i])


func _ligne_menu(centre: Rect2, y: float, i: int, libelle: String, valeur: String, h := 18.0) -> void:
	var r := Rect2(centre.position.x, y + 1.0, centre.size.x, h - 1.0)
	var choisie_ici := i == ligne_menu
	if choisie_ici:
		draw_rect(r, couleur("accent"))
	var c := couleur("fond") if choisie_ici else couleur("fort")
	texte(Vector2(r.position.x + 4.0, y + h * 0.5 + 4.0), libelle, 9.0, c)
	texte(Vector2(r.end.x - 4.0, y + h * 0.5 + 4.0), valeur, 9.0, c, 1)
	cible(r, _choisir_ligne.bind(i))


func _choisir_ligne(i: int) -> void:
	if ligne_menu == i:
		touche_ent()                       # second appui sur la ligne choisie : comme ENT
	else:
		ligne_menu = i
	queue_redraw()


## Saisie en cours : caractères, celui du curseur en vidéo inverse.
func _saisie(ou: Vector2) -> void:
	var t: String = edition["texte"]
	var curseur: int = edition["curseur"]
	var l := largeur_texte("M", 10.0)
	var affiche := t
	match str(edition["champ"]):
		"eta":
			affiche = t      # MMDDhhmm (MMJJhhmm)
		"tirant":
			affiche = t
	for i in affiche.length():
		var x := ou.x + i * l
		if i == curseur:
			draw_rect(Rect2(x - 0.5, ou.y - 10.0, l + 1.0, 13.0), couleur("fort"))
		texte(Vector2(x, ou.y), affiche[i], 10.0, couleur("fond") if i == curseur else couleur("fort"))
	var unite := {"eta": "  MMDDhhmm", "tirant": "  dm", "personnes": ""}.get(str(edition["champ"]), "") as String
	texte(Vector2(ou.x + affiche.length() * l, ou.y), unite, 8.0, couleur("faible"))


# --- Essais ----------------------------------------------------------------------------------------------------------

func preparer_essai() -> void:
	apres_etat()
	var liste := cibles()
	if not liste.is_empty() and choisie == 0:
		choisie = int(liste[0]["mmsi"])


func ouvrir_menu_essai() -> void:
	menu = MENU_VOYAGE
	ligne_menu = 0
	commencer_edition("destination")
	edition["curseur"] = 2
	queue_redraw()


func alarme_essai() -> void:
	menu = MENU_FERME
	edition = {}
	fiche = false
	ecran = TRACEUR
	poser_reglage("portee", 7)               # 12 NM : la cible dangereuse au traceur
	poser_reglage("tcpa", 20)                # TCPA de la cible d'exemple : 16 min
	apres_etat()
	_relever_alarmes()
	var danger := dangereuses()
	if not danger.is_empty():
		choisie = int(danger[0]["mmsi"])     # fiche rapide de la cible dangereuse
	queue_redraw()


## Portée du traceur (milles, point décimal comme l'appareil réel, sans zéro inutile).
static func texte_portee(portee: float) -> String:
	var t := ("%d" % int(portee)) if is_equal_approx(portee, roundf(portee)) else String.num(portee, 3)
	return t + " NM"
