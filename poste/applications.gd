# ETDEL © 2026 — applications de Phileas (0.16.0, J9a) : Phileas Vue, Phileas Instruments, Phileas Radar, rôles admis
#
# Deux applications exportées du même projet (décision d'ETDEL, consigne J9a § 1), chacune par un préréglage d'export
# à fonction personnalisée (installation/export_presets.modele.cfg), comme « instructeur » :
#   vue          Phileas-Vue.exe : la vue 3D (rôles vue3d et vue_conning), plein écran selon sa place, sans clavier ni souris
#                nécessaires, lançable plusieurs fois sur plusieurs PC ; la tout-en-un (vérité du serveur) y reste comme
#                outil d'essai, signalée « OUTIL D'ESSAI » ;
#   instruments  Phileas-Instruments.exe : conning et onglets, instruments, feux, signaux, vue (onglet), ECDIS
#                provisoire ; sans aucune 3D (ni passerelle, ni navires 3D, ni mer : ces dossiers ne sont pas exportés),
#                légère, base du futur export Android (J9b) ;
#   radar        Phileas-Radar.exe (J20) : le seul rôle radar (client radar), sans aucune 3D.
# Projet ouvert par l'éditeur ou par les essais (aucune fonction personnalisée) : tous les rôles (COMPLETE) ; l'option
# d'essai --application vue|instruments|radar y simule une application.
extends RefCounted

const Protocole := preload("res://reseau/protocole.gd")

const VUE := "vue"
const INSTRUMENTS := "instruments"
const RADAR := "radar"
const COMPLETE := ""
const NOMS := {VUE: "Phileas Vue", INSTRUMENTS: "Phileas Instruments", RADAR: "Phileas Radar", COMPLETE: "Phileas"}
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
	return option if option in [VUE, INSTRUMENTS, RADAR] else COMPLETE


## Vrai si le rôle de fenêtre `role` (un rôle, ou des rôles d'onglets regroupés « gps,loch ») est admis par
## l'application : tous ses rôles parmi ROLES_VUE pour Phileas Vue, le seul rôle radar pour Phileas Radar, les autres
## pour Phileas Instruments.
static func role_admis(role: String, application: String) -> bool:
	var parties := Protocole.roles_fenetre(role)
	if parties.is_empty():
		return false
	if application == COMPLETE:
		return true
	for partie in parties:
		var sienne := VUE if ROLES_VUE.has(partie) else (RADAR if partie == Protocole.FENETRE_RADAR else INSTRUMENTS)
		if sienne != application:
			return false
	return true


## Rôle d'une fenêtre lancée sans --role : vue3d (Phileas Vue), conning (Phileas Instruments), radar (Phileas Radar),
## tout-en-un (projet).
static func role_defaut(application: String) -> String:
	match application:
		VUE:
			return Protocole.FENETRE_VUE3D
		INSTRUMENTS:
			return Protocole.FENETRE_CONNING
		RADAR:
			return Protocole.FENETRE_RADAR
	return Protocole.FENETRE_DEFAUT


## Vrai si l'application embarque la vue 3D (Phileas Vue, projet complet).
static func avec_3d(application: String) -> bool:
	return application == VUE or application == COMPLETE
