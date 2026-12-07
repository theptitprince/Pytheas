<!-- ETDEL © 2026 — compte rendu : trafic, état « à quai », étude avant de coder (lecture seule) -->
# Trafic, état « à quai » — étude (17/11/2026)

Lecture seule de `main` : Pytheas `ebd9f9d`, Phileas `24b2da3`. Rien de codé, rien de lancé, rien de commité.

## 1. Existant
- **Statuts** : `STATUTS_TRAFIC` (`pytheas/commun/protocole.py` l. 273 ; Phileas `reseau/protocole.gd` l. 309-310). Contrôle au départ et au point de route : `protocole.py` l. 1379-1389, `bibliotheque.py` l. 1671 et 1719, `protocole.gd` l. 2871-2874 et 2897-2900. Table `feux_navire.STATUTS` (l. 333-343 : feux, feux de plus en erre, marques, état AIS). Figé, il prend échoué ou non maître (`situation_pnj`, l. 351-356). AIS du trafic : `flux.py` l. 293-294, d'après `statut_ais`. Les appareils AIS savent déjà afficher l'état 5 « MOORED » (`appareil_fa170.gd` l. 53-54, `ecran_ecdis.gd` l. 249-250).
- **Feux** : `Monde._feux_pnj` (`monde.py` l. 854-870), à chaque pas, sans journal propre ; allumés de nuit **ou** par visibilité de moins de 2 milles (`feux_navire.py` l. 362). Le feu `ponts` existe déjà (l. 113), il sert au mouillage.
- **Mouvements illustratifs** : tirés au départ (`exercice._etat_pnj` l. 505-506), posés par `cinematique.etat_depart` (l. 736-738), avancés par `avancer_pnj` (l. 761-767). Le statut est pris au passage d'un point (l. 754-760).
- **Contacts d'un navire de trafic** : il n'a pas de forces de contact (`monde.py` l. 1194-1196 : il n'est pas intégré par RK4). Le figeage vaut pour lui comme pour tout navire (`contacts.py` l. 121-158). Un ouvrage ne fige qu'au-delà de 0,4 m/s de vitesse normale (l. 157), calculée sur u, v, r (`physique/contact.py` l. 244-252). **À l'arrêt, le contact avec son quai ne le fige donc jamais.** Le refus « contact au départ » (`exercice.py` l. 673-684) liste tous les contacts présents, même lents. Il n'est appelé que par `charger_exercice` (l. 466 : aperçu de préparation et lancement), jamais pour un ajout en direct (`preparer_pnj` l. 627-661) ni pour un déplacement (`salle.deplacer` l. 849-886). Ces deux gestes ne contrôlent que la position par `controler_position` (l. 1099-1124 : emprise, à terre, échoué).
- **Faces de quai d'une zone du monde** : `zone._quais_monde` (l. 798-824) lit les SLCONS de CATSLC 6, 15 et 16 en quais nus. `obstacles_zone` (`physique/contact.py` l. 404-426) les oriente vers l'eau et écarte les faces sans côté terre (l. 420-422). Elles sont indexées dans `monde.environnement.obstacles` (`uniforme.py` l. 123 et 136 ; `champs.py` l. 413). **Elles sont accessibles aux trois moments** : préparation (`_preparer_navire`), ajout en direct (même fonction, l. 642) et déplacement (`salle.deplacer`, qui tient `exercice.monde`).
- **Éclairage des ponts, vue 3D** (relu dans le code, pas vu à l'écran) :
  - feu `ponts` allumé : point lumineux (`modele_navire_3d.gd` l. 24-27, portée équivalente 3 704 m ESTIME) ;
  - de nuit, en plus, des OmniLight3D aux points `projecteurs` des gabarits (`navire_3d.gd` l. 130-142, `modele_navire_3d.gd` l. 121-123). Ces lumières n'existent pas au niveau Compatibilité, qui est le niveau par défaut : on n'y voit que le point lumineux ;
  - modèle reçu : ce sont les projecteurs du gabarit (`navire_3d.gd` l. 70-72). Rien à coder dans la vue 3D.

## 2. Solution retenue
**Un statut de plus, `a_quai`, placé en dernier dans `STATUTS_TRAFIC`.** Je l'ai comparé à un état à part : le statut donne d'un coup les feux, les marques, l'AIS, le journal, le rejeu et les listes du poste. Un état à part demanderait de retoucher `situation_pnj`, l'AIS et un champ de protocole pour l'afficher.
- **Table** : `STATUT_A_QUAI: (("ponts",), (), "", 5)`. Aucun feu de navigation, éclairage des ponts, pas de marque, AIS 5 « moored » (ITU-R M.1371-5).
- **Accostage au serveur, dans `exercice.py`** : une fonction `accoster`, appelée dans `_preparer_navire` avant `controler_position` quand le navire est cinématique et `a_quai`. Les trois moments passent ainsi par le même code. `salle.deplacer` l'appelle aussi pour un navire déjà à quai. La règle :
  - on prend la face `OUVRAGE` la plus proche du contour posé, à au plus B (décision d'ETDEL). Au-delà, refus avec motif ;
  - le cap est celui du segment ou de son opposé, le plus proche du cap posé ;
  - le milieu est le pied de sa perpendiculaire sur la face, décalé de B/2 vers l'eau. La demi-largeur du contour vaut exactement 0,5·B (`contact.py` l. 58-63) : le flanc est collé à la face ;
  - u = 0 imposé (cela règle aussi le défaut 1 de la vérification pour ces navires) ; `discrets["quai"] = True`.
- **Quai plus court que le navire** : un avant ou un arrière qui dépasse au-dessus de l'eau est admis. S'il dépasse sur la terre, il est refusé par `controler_position` tel qu'il est. S'il pénètre une autre face (coin, coude du quai), il est refusé. Le test est strict, δ > 0 : la tolérance éventuelle sera **mesurée** à l'essai de l'étape 2, jamais estimée d'avance.
- **Contacts** : `_verifier_contacts_depart` ne compte pas les contacts `ouvrage` d'un navire qui a `quai`. Dans `contacts._decider`, `ouvrage:*` ne fige pas un navire qui a `quai`. L'abordage n'est pas touché.
- **Cinématique** :
  - à quai, pilonnement, roulis et tangage restent nuls. Les phases continuent d'avancer, pour retrouver la mer établie au départ ;
  - quand u devient > 0, le statut repasse à `route`, avec l'événement « statut ». Cela couvre une route à heure de départ, une route sans heure et une route donnée en direct ;
  - `quai` est retiré au premier point de route passé. L'exemption couvre ainsi le débord du quai : la cinématique vire sur le milieu, et l'arrière balaie le quai. Sur le papier : 200 m, R = 1,5 L, 10° de cap, soit une dizaine de mètres. La vitesse normale dépasse 0,4 m/s dès u > 1,2 m/s. Non éprouvé.

## 3. Protocole et rejeu
- La valeur `a_quai` s'ajoute à `STATUTS_TRAFIC` des deux côtés ; elle est refusée à un point de route des deux côtés. Aucun champ nouveau : `quai` reste dans les discrets, non publiés.
- La version reste **1**, d'après le § 4.4 : aucun message existant ne cesse de se relire. Mais un Phileas plus ancien refuse un `etat` qui porte `a_quai` : Pytheas et Phileas se livrent ensemble.
- Trames d'exemple : `pnj_ajouter_a_quai`, `etat_statut_a_quai`, `invalides/route_statut_a_quai`.
- **Rejeu au bit près** :
  - préparation : le scénario garde la position posée, et l'accostage est refait à l'identique par `charger_exercice` ;
  - ajout en direct : l'état de départ complet est journalisé ;
  - déplacement : la position collée est journalisée ;
  - le reste est fonction pure de l'état ;
  - un navire sans `a_quai` calcule exactement comme aujourd'hui.

## 4. Poste instructeur
**Retenu : « À quai » choisi dans la liste des statuts existante avant « Placer sur la carte ».** J'écarte l'accostage d'office : il collerait au quai un navire posé en erre près d'une face. Et il faudrait de toute façon poser le statut et l'AIS.
- Le statut du navire choisi, modifiable en préparation, recolle le navire. Un glisser le reporte le long du quai.
- Rien ne change pour les autres statuts.
- Plus besoin de viser 1 m du quai ni le cap au dixième (gêne 6). La vitesse tapée est ignorée à quai.
- Limite : le cap affiché sous la liste reste le cap posé, la carte montre le cap collé.

## 5. Étapes
Code dans `chantiers\instructeur` (Pytheas) et `chantiers\instructeur_phileas` (Phileas).

| # | Agent | Fichiers | Essai court |
|---|---|---|---|
| 1 | principal | `protocole.py`, `bibliotheque.py` l. 1719, `feux_navire.py` (l. 327-343), `contacts.py` (`_decider`), `PROTOCOLE_RESEAU.md`, exemples | exemples lus ; `feux_pnj` de nuit : bit `ponts` seul, 0 de jour ; `statut_ais` = 5 |
| 2 | scenarios | `exercice.py` (`accoster`, `_preparer_navire`, `_etat_pnj`, `_verifier_contacts_depart`), `cinematique.py` (`etat_depart`, `avancer_pnj`) | serveur seul, port_2000 et le_havre, `.venv\Scripts\python.exe -m pytheas.serveur --duree 600` : navire collé, cap de la face, immobile, non figé, φ = θ = z = 0 ; route au départ à 60 s : statut `route`, non figé jusqu'au point 1 ; contrôle d'un flanc posé sur la face (`a_terre`, échoué) ; `rejouer derniere` identique |
| 3 | principal | `salle.py` (`deplacer`) | déplacement le long du quai, puis à 2 B : refus |
| 4 | interface | `reseau/protocole.gd` | exemples lus à l'identique |
| 5 | instructeur | `instructeur/pnj/route_pnj.gd` (libellé « À quai »), `editeur_route.gd` (pas d'`a_quai` au point) | poste sur port_2000 : poser à 20 m, puis à 2 B |
| 6 | principal | docs 50 (§ 9.1, 9.3, 10.2, À faire), 10 (§ 5.10), CHANGELOG | essai d'ETDEL, commit sur sa validation |

Ordre : 1, puis 2 et 4 ensemble, puis 3 après 2 et 5 après 4, enfin 6.

## 6. Questions pour ETDEL (défaut entre parenthèses)
1. Mouvements illustratifs à quai ? (aucun ; mer reprise à l'appareillage)
2. AIS à quai ? (5, « moored »)
3. Appareillage ? (statut `route` dès que le navire prend de l'erre ; le contact avec les ouvrages ne fige pas jusqu'au premier point ; l'arrière balaie le quai au premier virage, faute de débord latéral en cinématique)
4. Quai plus court, coin ou coude ? (refusé avec motif ; sinon le glisser le long de la face)
5. Éclairage des ponts aussi de jour par visibilité réduite ? (oui, règle commune du trafic)
6. « À quai » à un point de route, c'est-à-dire accostage en fin de route ? (refusé ; jalon Amarrage)
7. Déplacement en cours d'un navire à quai ? (recollé à moins de B d'une face, sinon refusé)
8. Vue 3D au niveau Compatibilité : un point lumineux seulement, sans lumière portée ? (tel quel)
9. Navire à quai à basse mer ? (s'échoue et se fige comme aujourd'hui ; non éprouvé)
10. Zone d'essai : les défenses saillent devant la face. (`a_quai` refusé contre elles jusqu'au jalon Amarrage)

## Références
**Documents utilisés** : `CLAUDE.md` ; `docs/00_cadre.md` § 4.4, 4.5, 4.8 ; `docs/90_organisation.md` § 14.1 ; `docs/50_postes.md` § 9, § 10.2, À faire 0.31.0 ; `docs/10_physique.md` § 5.10 ; `docs/40_navires.md` § 8.7 ; `.claude/taches/journal/trafic_verification.md` (6, 12, 13, 15) ; `.claude/taches/journal/defenses_quais_etude.md` § 1 ; code de `main` cité ci-dessus.
**Documents utiles** : COLREG 1972 (RIPAM), règles 20 et 30 ; ITU-R M.1371-5, message 1, état de navigation ; `pytheas/commun/PROTOCOLE_RESEAU.md` ; `docs/recherches/j10_pnj.md` ; `docs/recherches/j6a_contacts_accostage.md`.
