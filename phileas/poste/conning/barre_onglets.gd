# ETDEL © 2026 — barre des onglets du conning : un bouton par onglet, bouton lumineux de prise de commande
#
# Normale (fenêtre conning, rôles d'onglets) : boutons de HAUTEUR px, cibles tactiles. Compacte (en tête du panneau de
# la tout-en-un, qui ne défile pas à 1 600 × 900) : une rangée de HAUTEUR_COMPACTE px, libellés courts ; un appui sur
# l'onglet ouvert le referme (retour à la carte). 0.15.1 (décision d'ETDEL) : plus de bascule du thème (sombre
# seulement).
# 0.16.0 (J9a) : un onglet par instrument : la barre normale passe sur plusieurs rangées quand les onglets ne tiennent
# pas sur une (LARGEUR_MIN px au moins chacun : lisible en 1 280 px comme sur une tablette) ; bouton lumineux COMMANDE
# à droite de la première rangée dans les fenêtres qui peuvent conduire (éclairé : cette fenêtre est aux commandes ;
# sombre sinon ; un appui demande la commande, bord qui clignote tant qu'elle n'est pas publiée ; sans mot d'état).
# 0.16.0 (remarque d'ETDEL sur la bande de vue_conning, illisible à 1 600 × 900) : barre « en rangée » de la bande
# d'instruments (`rangee`) : une seule rangée de HAUTEUR_RANGEE px, onglets de même largeur sur toute la place,
# libellés courts puis police réduite (TAILLE_RANGEE_MIN au plus petit) s'ils ne tiennent pas, bouton COMMANDE à droite.
# 0.17.0 (J9b, Android, téléphone en portrait ; `tactile`, posé par le conning à onglets) : une ou deux rangées de
# HAUTEUR_TACTILE px, onglets de LARGEUR_ONGLET_TACTILE px au moins et de HAUT_ONGLET_TACTILE px de haut (cibles de
# 48 dp), une seule rangée sur une place basse (téléphone en paysage, `rangees_max`), défilables au doigt de gauche à
# droite quand ils ne tiennent pas (l'onglet choisi est ramené en vue) ; bouton
# COMMANDE fixe à droite, sur toute la hauteur ; un onglet en alarme hors de vue allume un filet sur le bord de ce côté.
extends "res://poste/conning/panneau_dessine.gd"

signal onglet_choisi(indice: int)
signal commande_demandee

const HAUTEUR := 48.0                  # px à l'échelle 1 : cible tactile
const HAUTEUR_COMPACTE := 32.0
const LARGEUR_ONGLET := 138.0
const LARGEUR_MIN := 88.0              # px, largeur d'un onglet au moins avant de passer à la rangée suivante
const LARGEUR_COMMANDE := 150.0        # px, bouton COMMANDE
const COURTS := {"Conduite": "Cond.", "Sondeur": "Sond.", "Signaux": "Sign.", "Pilote auto": "Pilote",
		"Mouillage": "Mouil.", "Amarrage": "Amarr."}
## 0.16.0 : barre en rangée (bande de vue_conning) : hauteur, largeur au plus d'un onglet, bouton COMMANDE, police.
const HAUTEUR_RANGEE := 36.0
const LARGEUR_ONGLET_RANGEE := 132.0
const LARGEUR_COMMANDE_RANGEE := 136.0
const TAILLE_RANGEE := 15
const TAILLE_RANGEE_MIN := 12
const MARGE_LIBELLE := 6.0             # px de part et d'autre du libellé d'un onglet en rangée
## 0.17.0, barre tactile : hauteur d'une rangée, hauteur et largeur au moins d'un onglet (cible tactile de 48 dp,
## Android Developers, « Accessibility : touch target size »), bouton COMMANDE, police, filet d'alarme hors de vue.
const HAUTEUR_TACTILE := 56.0
const HAUT_ONGLET_TACTILE := 48.0
const LARGEUR_ONGLET_TACTILE := 96.0
const LARGEUR_COMMANDE_TACTILE := 120.0
const TAILLE_TACTILE := 15
const FILET_ALARME := 5.0

## 0.17.0 : rangées au plus de la barre tactile (posé par le conning : une seule sur une place basse, téléphone en
## paysage).
var rangees_max := 2

var titres := PackedStringArray()
## Onglet ouvert (−1 : aucun, barre compacte refermée) ; 0.17.0 : barre tactile, ramené en vue au dessin suivant.
var choisi := 0:
	set(valeur):
		if valeur != choisi:
			_montrer_choisi = true
			queue_redraw()
		choisi = valeur
var _montrer_choisi := true
var compacte := false
## 0.16.0 : une seule rangée sur toute la largeur, bouton COMMANDE compris (bande de vue_conning).
var rangee := false
const ALARME_A_ACQUITTER := 2           # 0.15.1 : alarme d'un onglet à acquitter : titre clignotant
const ALARME_ACQUITTEE := 1             # acquittée et toujours présente : titre éclairé fixe

## 0.15.1 : alarme de chaque onglet (indice → ALARME_A_ACQUITTER ou ALARME_ACQUITTEE), posée par le conning à onglets.
var alarmes := {}
## 0.16.0 : bouton COMMANDE (fenêtre qui peut conduire), éclairé quand cette fenêtre est aux commandes ; demande
## envoyée et pas encore publiée : bord qui clignote.
var commande_visible := false
var aux_commandes := false
var commande_en_attente := false


func _init() -> void:
	super._init()
	echelle_max = 1.0
	defilement_horizontal = true          # 0.17.0 : en mode tactile seulement
	reduction_toleree = false


## Hauteur de la barre pour la largeur `largeur` (px) : une rangée de HAUTEUR par rangée d'onglets.
func hauteur(largeur := -1.0) -> float:
	if compacte:
		return HAUTEUR_COMPACTE
	if rangee:
		return HAUTEUR_RANGEE
	if tactile:
		return HAUTEUR_TACTILE * _disposition_tactile(size.x if largeur < 0.0 else largeur)["rangees"]
	return HAUTEUR * _rangees(size.x if largeur < 0.0 else largeur)


## 0.17.0 : vrai si la barre est en mode tactile (ni compacte, ni en rangée).
func est_tactile() -> bool:
	return tactile and not compacte and not rangee


## 0.17.0 : disposition tactile pour une barre de `largeur` px : {"rangees" (1 ou 2), "colonnes", "largeur_onglet",
## "largeur_onglets" (px de la bande des onglets, qui peut dépasser la place et défiler), "place" (px visibles pour les
## onglets, hors bouton COMMANDE)}.
func _disposition_tactile(largeur: float) -> Dictionary:
	var place := maxf(largeur, LARGEUR_ONGLET_TACTILE + 8.0) - 4.0 \
			- (LARGEUR_COMMANDE_TACTILE + 8.0 if commande_visible else 0.0)
	var nombre := maxi(titres.size(), 1)
	var rangees := 1 if rangees_max <= 1 or nombre * (LARGEUR_ONGLET_TACTILE + 4.0) <= place else 2
	var colonnes := ceili(float(nombre) / rangees)
	var largeur_onglet := clampf(place / colonnes - 4.0, LARGEUR_ONGLET_TACTILE, LARGEUR_ONGLET)
	return {"rangees": rangees, "colonnes": colonnes, "largeur_onglet": largeur_onglet,
			"largeur_onglets": 4.0 + colonnes * (largeur_onglet + 4.0), "place": place}


## 0.17.0 : rectangle de l'onglet `i` dans la barre tactile (px de référence, avant défilement).
func rect_onglet_tactile(i: int, disposition: Dictionary) -> Rect2:
	var colonnes: int = disposition["colonnes"]
	var largeur_onglet: float = disposition["largeur_onglet"]
	@warning_ignore("integer_division")
	var ligne := i / colonnes
	return Rect2(4.0 + (i % colonnes) * (largeur_onglet + 4.0), ligne * HAUTEUR_TACTILE + 4.0, largeur_onglet,
			HAUT_ONGLET_TACTILE)


## Place des onglets (px) dans une barre de largeur `largeur`.
func _place(largeur: float) -> float:
	if rangee:
		return maxf(largeur, 200.0) - 8.0 - (LARGEUR_COMMANDE_RANGEE + 12.0 if commande_visible else 0.0)
	return maxf(largeur, 200.0) - 8.0 - (LARGEUR_COMMANDE + 8.0 if commande_visible and not compacte else 0.0)


func _rangees(largeur: float) -> int:
	if compacte or rangee or titres.is_empty():
		return 1
	var par_rangee := maxi(1, floori((_place(largeur) + 4.0) / (LARGEUR_MIN + 4.0)))
	return ceili(float(titres.size()) / par_rangee)


func calculer_reference() -> void:
	if est_tactile():
		var disposition := _disposition_tactile(size.x)
		var commande := LARGEUR_COMMANDE_TACTILE + 8.0 if commande_visible else 0.0
		reference = Vector2(maxf(size.x, float(disposition["largeur_onglets"]) + commande), hauteur())
		return
	reference = Vector2(maxf(size.x, 200.0), hauteur())


func dessiner() -> void:
	draw_rect(Rect2(Vector2.ZERO, reference), palette.fond)
	if rangee:
		_dessiner_rangee()
		return
	if est_tactile():
		_dessiner_tactile()
		return
	var place := _place(reference.x)
	var rangees := _rangees(reference.x)
	var par_rangee := ceili(float(maxi(titres.size(), 1)) / rangees)
	var largeur_onglet := minf(LARGEUR_ONGLET, place / par_rangee - 4.0)
	var haut := HAUTEUR_COMPACTE if compacte else HAUTEUR
	var taille := 12 if compacte else 15
	for i in titres.size():
		var colonne := i % par_rangee
		var rangee := floori(float(i) / par_rangee)
		var rect := Rect2(4.0 + colonne * (largeur_onglet + 4.0), rangee * haut + 3.0, largeur_onglet, haut - 6.0)
		var etat := "choisi" if i == choisi else ""
		var alarme := int(alarmes.get(i, 0))
		if alarme == ALARME_ACQUITTEE or (alarme == ALARME_A_ACQUITTER and allumage_clignotant()):
			etat = "alerte"
		var titre := titres[i]
		if compacte:
			titre = str(COURTS.get(titre, titre))
		bouton(rect, titre, onglet_choisi.emit.bind(i), etat, taille)
	if commande_visible and not compacte:
		bouton_lumineux(Rect2(reference.x - LARGEUR_COMMANDE - 4.0, 3.0, LARGEUR_COMMANDE, HAUTEUR - 6.0), "COMMANDE",
				commande_demandee.emit, aux_commandes, palette.accent, commande_en_attente and not aux_commandes, 15)


## 0.16.0 : libellés et taille de police de la barre en rangée pour des onglets de `largeur_onglet` px : titres entiers,
## sinon courts (COURTS), à la plus grande taille (de TAILLE_RANGEE à TAILLE_RANGEE_MIN) où le plus long tient.
func libelles_rangee(largeur_onglet: float) -> Array:
	var place := largeur_onglet - 2.0 * MARGE_LIBELLE
	for courts: bool in [false, true]:
		var libelles := PackedStringArray()
		for titre: String in titres:
			libelles.append(str(COURTS.get(titre, titre)) if courts else titre)
		for taille in range(TAILLE_RANGEE, TAILLE_RANGEE_MIN - 1, -1):
			var tient := true
			for libelle: String in libelles:
				if largeur(libelle, taille) > place:
					tient = false
					break
			if tient:
				return [libelles, taille]
	var courts := PackedStringArray()
	for titre: String in titres:
		courts.append(str(COURTS.get(titre, titre)))
	return [courts, TAILLE_RANGEE_MIN]


## Largeur d'un onglet de la barre en rangée (px), pour une barre de `largeur_barre` px.
func largeur_onglet_rangee(largeur_barre: float) -> float:
	var nombre := maxi(titres.size(), 1)
	return minf(LARGEUR_ONGLET_RANGEE, (_place(largeur_barre) + 4.0) / nombre - 4.0)


## 0.17.0 : barre tactile (voir l'en-tête) ; échelle 1 (echelle_max), défilement horizontal (panneau_dessine.gd).
func _dessiner_tactile() -> void:
	var disposition := _disposition_tactile(size.x)
	var vu_debut := defilement().x / echelle()
	var vu_fin := vu_debut + float(disposition["place"]) / echelle()
	if _montrer_choisi and choisi >= 0 and choisi < titres.size():
		_montrer_choisi = false
		var rect_choisi := rect_onglet_tactile(choisi, disposition)
		if rect_choisi.position.x - 4.0 < vu_debut:
			faire_defiler(Vector2((rect_choisi.position.x - 4.0 - vu_debut) * echelle(), 0.0))
		elif rect_choisi.end.x + 4.0 > vu_fin:
			faire_defiler(Vector2((rect_choisi.end.x + 4.0 - vu_fin) * echelle(), 0.0))
	var alarme_gauche := false
	var alarme_droite := false
	for i in titres.size():
		var rect := rect_onglet_tactile(i, disposition)
		var etat := "choisi" if i == choisi else ""
		var alarme := int(alarmes.get(i, 0))
		if alarme == ALARME_ACQUITTEE or (alarme == ALARME_A_ACQUITTER and allumage_clignotant()):
			etat = "alerte"
		if alarme == ALARME_A_ACQUITTER:
			alarme_gauche = alarme_gauche or rect.get_center().x < vu_debut
			alarme_droite = alarme_droite or rect.get_center().x > vu_fin
		bouton(rect, titres[i], onglet_choisi.emit.bind(i), etat, TAILLE_TACTILE)
	var haut := hauteur()
	var bord_droit := vu_fin + 4.0
	if commande_visible:
		var x := (defilement().x + size.x) / echelle() - LARGEUR_COMMANDE_TACTILE - 4.0
		draw_rect(Rect2(x - 8.0, 0.0, LARGEUR_COMMANDE_TACTILE + 12.0, haut), palette.fond)
		bouton_lumineux(Rect2(x, 4.0, LARGEUR_COMMANDE_TACTILE, haut - 8.0), "COMMANDE", commande_demandee.emit,
				aux_commandes, palette.accent, commande_en_attente and not aux_commandes, TAILLE_TACTILE)
		bord_droit = x - 8.0
	# Onglet à acquitter hors de vue : filet clignotant sur le bord de son côté.
	if allumage_clignotant():
		if alarme_gauche:
			draw_rect(Rect2(vu_debut, 0.0, FILET_ALARME, haut), palette.alerte)
		if alarme_droite:
			draw_rect(Rect2(bord_droit - FILET_ALARME, 0.0, FILET_ALARME, haut), palette.alerte)


func _dessiner_rangee() -> void:
	var largeur_onglet := largeur_onglet_rangee(reference.x)
	var choix := libelles_rangee(largeur_onglet)
	var libelles: PackedStringArray = choix[0]
	var taille: int = choix[1]
	for i in titres.size():
		var rect := Rect2(4.0 + i * (largeur_onglet + 4.0), 3.0, largeur_onglet, HAUTEUR_RANGEE - 6.0)
		var etat := "choisi" if i == choisi else ""
		var alarme := int(alarmes.get(i, 0))
		if alarme == ALARME_ACQUITTEE or (alarme == ALARME_A_ACQUITTER and allumage_clignotant()):
			etat = "alerte"
		bouton(rect, libelles[i], onglet_choisi.emit.bind(i), etat, taille)
	if commande_visible:
		bouton_lumineux(Rect2(reference.x - LARGEUR_COMMANDE_RANGEE - 4.0, 3.0, LARGEUR_COMMANDE_RANGEE,
				HAUTEUR_RANGEE - 6.0), "COMMANDE", commande_demandee.emit, aux_commandes, palette.accent,
				commande_en_attente and not aux_commandes, TAILLE_RANGEE)
