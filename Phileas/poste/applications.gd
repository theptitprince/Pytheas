# ETDEL © 2026 — applications de Phileas (0.16.0, J9a) : Phileas Vue, Phileas Instruments, Phileas Radar, Phileas ECDIS, rôles admis
#
# Applications exportées du même projet (décision d'ETDEL, consigne J9a § 1), chacune par un préréglage d'export
# à fonction personnalisée (installation/export_presets.modele.cfg), comme « instructeur » :
#   vue          Phileas-Vue.exe : la vue 3D (rôles vue3d et vue_conning), plein écran selon sa place, sans clavier ni souris
#                nécessaires, lançable plusieurs fois sur plusieurs PC ; la tout-en-un (vérité du serveur) y reste comme
#                outil d'essai, signalée « OUTIL D'ESSAI » ;
#   instruments  Phileas-Instruments.exe : conning et onglets, instruments, feux, signaux, vue (onglet) ; sans aucune
#                3D (ni passerelle, ni navires 3D, ni mer : ces dossiers ne sont pas exportés), légère, base du futur
#                export Android (J9b) ;
#   radar        Phileas-Radar.exe (J20) : le seul rôle radar (client radar), sans aucune 3D ;
#   ecdis        Phileas-ECDIS.exe (J18) : le seul rôle ecdis (poste/ecdis/, à la manière du VisionMaster FT), sans
#                aucune 3D.
# Projet ouvert par l'éditeur ou par les essais (aucune fonction personnalisée) : tous les rôles (COMPLETE) ; l'option
# d'essai --application vue|instruments|radar|ecdis y simule une application.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")

const VUE := "vue"
const INSTRUMENTS := "instruments"
const RADAR := "radar"
const ECDIS := "ecdis"
const COMPLETE := ""
const NOMS := {VUE: "Phileas Vue", INSTRUMENTS: "Phileas Instruments", RADAR: "Phileas Radar", ECDIS: "Phileas ECDIS",
		COMPLETE: "Phileas"}
## Appareils en français (accueil, configurateur, listes du poste instructeur) : la fonction, puis la marque et le modèle
## copiés (ETDEL, 16/12/2026 ; docs/20_instruments.md § 6.8) ; à bord, en anglais : ConningOnglets.TITRES_APPAREILS.
const LIBELLES_APPAREILS := {
	Protocole.APPAREIL_NAVIPILOT: "Pilote automatique (Sperry NAVIPILOT 4000)",
	Protocole.APPAREIL_FE700: "Sondeur (Furuno FE-700)",
	Protocole.APPAREIL_GP170: "GPS (Furuno GP-170)",
	Protocole.APPAREIL_DS80: "Loch (Furuno DS-80)",
	Protocole.APPAREIL_FA170: "AIS (Furuno FA-170)",
	Protocole.APPAREIL_RD33: "Anémomètre (Furuno RD-33)",
	Protocole.APPAREIL_RD50: "Afficheur à distance (Furuno RD-50)",
	Protocole.APPAREIL_ZOELLNER: "Automate de signaux",
	Protocole.APPAREIL_INDICATEURS: "Indicateurs barre et giration",
	Protocole.APPAREIL_NL95: "Tableau des feux",
}
## Rôles de Phileas Vue (ceux qui ont la vue 3D) ; tous les autres sont ceux de Phileas Instruments.
const ROLES_VUE: Array[String] = [Protocole.FENETRE_VUE3D, Protocole.FENETRE_VUE_CONNING, Protocole.FENETRE_TOUT_EN_UN]


## Application de cet exécutable (fonction personnalisée de son préréglage d'export) ; sans elle (projet ouvert par
## l'éditeur, essais) : `option` (--application), sinon COMPLETE.
static func courante(option := "") -> String:
	if OS.has_feature(VUE):
		return VUE
	if OS.has_feature(INSTRUMENTS):
		return INSTRUMENTS
	if OS.has_feature(RADAR):
		return RADAR
	if OS.has_feature(ECDIS):
		return ECDIS
	return option if option in [VUE, INSTRUMENTS, RADAR, ECDIS] else COMPLETE


## Vrai si le rôle de fenêtre `role` (un rôle, ou des rôles d'onglets regroupés « gyro,fe700 ») est admis par
## l'application : tous ses rôles parmi ROLES_VUE pour Phileas Vue, le seul rôle radar pour Phileas Radar, le seul rôle
## ecdis pour Phileas ECDIS, les autres pour Phileas Instruments.
static func role_admis(role: String, application: String) -> bool:
	var parties := Protocole.roles_fenetre(role)
	if parties.is_empty():
		return false
	if application == COMPLETE:
		return true
	for partie in parties:
		var sienne := INSTRUMENTS
		if ROLES_VUE.has(partie):
			sienne = VUE
		elif partie == Protocole.FENETRE_RADAR:
			sienne = RADAR
		elif partie == Protocole.FENETRE_ECDIS:
			sienne = ECDIS
		if sienne != application:
			return false
	return true


## Rôle d'une fenêtre lancée sans --role : vue3d (Phileas Vue), conning (Phileas Instruments), radar (Phileas Radar),
## ecdis (Phileas ECDIS), tout-en-un (projet).
static func role_defaut(application: String) -> String:
	match application:
		VUE:
			return Protocole.FENETRE_VUE3D
		INSTRUMENTS:
			return Protocole.FENETRE_CONNING
		RADAR:
			return Protocole.FENETRE_RADAR
		ECDIS:
			return Protocole.FENETRE_ECDIS
	return Protocole.FENETRE_DEFAUT


## Vrai si l'application embarque la vue 3D (Phileas Vue, projet complet).
static func avec_3d(application: String) -> bool:
	return application == VUE or application == COMPLETE
