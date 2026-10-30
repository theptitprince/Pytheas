# ETDEL © 2026 — transpondeur AIS de la cabine (J9a, langage OpenBridge, palette nuit)
#
# Ce que la cabine règle sur le transpondeur de son navire, et rien d'autre : émission en service ou coupée (touche
# lumineuse ÉMISSION) et statut de navigation (ITU-R M.1371-5, message 1 ; libellés Protocole.STATUTS_AIS), envoyés
# par envoyer_ais.call(en_service, statut) ; l'état publié revient par etat.ais_en_service et etat.ais_statut (touche
# éclairée ; bord qui clignote tant que l'ordre n'est pas publié). Statuts proposés : ceux qu'un transpondeur de
# classe A laisse choisir (0 à 8, 11, 12, 15) ; 9, 10 et 13 sont réservés, 14 est celui des balises AIS-SART.
# Affiche le MMSI et le nom du navire (données statiques du transpondeur).
extends "res://poste/instruments/instrument_openbridge.gd"

const INSTRUMENT := "ais"
const STATUTS_CHOISIS: Array[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 15]
const NOM_MAX := 20                        # caractères du nom AIS (ITU-R M.1371-5, message 5)

var _demande := {}                         # ordre envoyé pas encore publié : en_service, statut, instant


func titre() -> String:
	return "AIS"


## Émission en service (état publié ; en service sans état reçu).
func emission() -> bool:
	return etat == null or etat.ais_en_service


## Statut de navigation publié.
func statut() -> int:
	return 0 if etat == null else etat.ais_statut


## MMSI du navire : DescriptionNavire.mmsi s'il existe, sinon apparence["mmsi"] ; "" : inconnu.
func mmsi() -> String:
	if description == null:
		return ""
	var valeur: Variant = description.get("mmsi")
	if valeur == null:
		valeur = description.apparence.get("mmsi")
	if valeur == null:
		return ""
	if typeof(valeur) == TYPE_FLOAT:
		valeur = int(valeur)
	var texte := str(valeur).strip_edges()
	return "" if texte == "0" else texte


## Nom AIS du navire (20 caractères au plus, capitales) : nom de l'apparence, sinon titre, sinon nom de la description.
func nom_navire() -> String:
	if description == null:
		return ""
	var nom := str(description.apparence.get("nom", "")).strip_edges()
	if nom.is_empty():
		nom = description.titre.strip_edges()
	if nom.is_empty():
		nom = description.nom
	return nom.to_upper().left(NOM_MAX)


func afficher_etat(etat_navire: Protocole.EtatNavire) -> void:
	if not _demande.is_empty() and etat_navire != null and etat_navire.ais_en_service == bool(_demande["en_service"]) \
			and etat_navire.ais_statut == int(_demande["statut"]):
		_demande = {}
	super(etat_navire)


func _attente() -> bool:
	return not _demande.is_empty() and _maintenant() - float(_demande["instant"]) < DELAI_ATTENTE


func _envoyer(en_service: bool, nouveau_statut: int) -> void:
	if not envoyer_ais.is_valid():
		return
	_demande = {"en_service": en_service, "statut": nouveau_statut, "instant": _maintenant()}
	envoyer_ais.call(en_service, nouveau_statut)


## Touche ÉMISSION : émission contraire de l'état publié (ou de l'ordre en attente).
func basculer_emission() -> void:
	var actuelle := bool(_demande["en_service"]) if _attente() else emission()
	var s := int(_demande["statut"]) if _attente() else statut()
	_envoyer(not actuelle, s)


## Choix du statut de navigation (indice de Protocole.STATUTS_AIS).
func choisir_statut(nouveau: int) -> void:
	if nouveau < 0 or nouveau >= Protocole.STATUTS_AIS.size():
		return
	var en_service := bool(_demande["en_service"]) if _attente() else emission()
	_envoyer(en_service, nouveau)


func dessiner(zone: Rect2) -> void:
	var infos: Rect2
	var liste: Rect2
	if zone.size.x >= zone.size.y * 1.2:
		var l := clampf(zone.size.x * 0.38, 160.0, 420.0)
		infos = Rect2(zone.position, Vector2(l, zone.size.y))
		liste = Rect2(zone.position.x + l + ECART, zone.position.y, zone.size.x - l - ECART, zone.size.y)
	else:
		var h := clampf(zone.size.y * 0.28, 150.0, 240.0)
		infos = Rect2(zone.position, Vector2(zone.size.x, h))
		liste = Rect2(zone.position.x, zone.position.y + h + ECART, zone.size.x, zone.size.y - h - ECART)
	# MMSI, nom, touche ÉMISSION.
	var haut_touche := clampf(infos.size.y * 0.24, 48.0, 60.0)
	var champs := Rect2(infos.position, Vector2(infos.size.x, infos.size.y - haut_touche - ECART))
	var cases := grille(champs, 2, 3.0, 110.0)
	var m := mmsi()
	var n := nom_navire()
	Style.champ(self, _e, cases[0], "MMSI", [[Style.TIRETS if m.is_empty() else m, ""]], 34.0)
	Style.champ(self, _e, cases[1], "NOM", [[Style.TIRETS if n.is_empty() else n, ""]], 30.0)
	var touche := Rect2(infos.position.x, minf(infos.end.y - haut_touche, cases[1].end.y + ECART), infos.size.x,
			haut_touche)
	if liste.position.y > infos.position.y:    # disposition en hauteur : la liste suit la touche
		liste = Rect2(liste.position.x, touche.end.y + ECART, liste.size.x, zone.end.y - touche.end.y - ECART)
	var attente := _attente() and bool(_demande["en_service"]) != emission()
	Style.bouton_lumineux(self, _e, touche, "ÉMISSION", emission(), Style.MARCHE, attente, clignote(),
			envoyer_ais.is_valid(), 17.0)
	if envoyer_ais.is_valid():
		cible(touche, basculer_emission)
	_statuts(liste)


## Liste des statuts de navigation : touches lumineuses, celle du statut publié éclairée.
func _statuts(rect: Rect2) -> void:
	var n := STATUTS_CHOISIS.size()
	var colonnes := 1
	while colonnes < 4:
		var lignes := ceili(float(n) / colonnes)
		if (rect.size.y - ECART * (lignes - 1)) / lignes >= 44.0 or rect.size.x / (colonnes + 1) < 150.0:
			break
		colonnes += 1
	var lignes := ceili(float(n) / colonnes)
	var l := (rect.size.x - ECART * (colonnes - 1)) / colonnes
	var h := minf((rect.size.y - ECART * (lignes - 1)) / lignes, 60.0)
	var demande := int(_demande["statut"]) if _attente() else -1
	for i in n:
		var indice := STATUTS_CHOISIS[i]
		@warning_ignore("integer_division")
		var r := Rect2(rect.position.x + (i / lignes) * (l + ECART), rect.position.y + (i % lignes) * (h + ECART), l, h)
		var libelle := Protocole.STATUTS_AIS[indice] if indice < Protocole.STATUTS_AIS.size() else str(indice)
		Style.bouton_lumineux(self, _e, r, libelle, indice == statut(), Style.ACCENT,
				indice == demande and demande != statut(), clignote(), envoyer_ais.is_valid())
		if envoyer_ais.is_valid():
			cible(r, choisir_statut.bind(indice))
