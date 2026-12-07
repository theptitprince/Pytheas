<!-- ETDEL © 2026 — note de construction J6a : contacts (figeage), défenses physiques et accostage au Port de la Rade -->
# J6a — Contacts, défenses physiques et accostage au Port de la Rade

Note de construction du jalon J6a (0.13.0), parties C (contacts, décision d'ETDEL du 28/10/2026, `docs/10` § 5.10) et
D (accostage au Port de la Rade de la zone d'essai, `docs/30` § 7.5). Toutes les valeurs sont **ESTIME** (méthode
donnée ici) : aucune mesure ni fiche de défense réelle ; le port est fictif.

## 1. Principe

Aucun modèle d'avarie : un contact qui abîmerait le navire le **fige** (comme on arrête l'exercice sur un vrai
simulateur) ; seuls les contacts sans dégât sont simulés : appui sur une défense sous son énergie nominale, contact très
lent d'un ouvrage nu. Le reste du monde continue ; l'instructeur libère le navire figé.

Code :
- `pytheas/serveur/physique/contact.py` : géométrie (contour de la coque, obstacles de la zone, pénétration) et module
  de forces « contacts » (dernier du registre) ;
- `pytheas/serveur/contacts.py` : examen des contacts de tous les navires au début de chaque pas, figeage, dégagement,
  événements ;
- `pytheas/serveur/monde.py` : navires figés (ni intégrés, ordres ignorés), `Monde.liberer`, `journal_liberations`,
  `evenements` ;
- `pytheas/commun/zone.py` (`Zone.ouvrages`), `pytheas/commun/bibliotheque.py` (fiche physique des défenses),
  `pytheas/serveur/environnement/uniforme.py` (obstacles proches dans `EnvironnementLocal.obstacles`) ;
- `pytheas/serveur/publication.py` (champ `fige` de l'état), `journaux.py` (genre « liberation » du journal des ordres,
  anomalie « contact »), `pytheas/outils/rejouer.py` (libérations redéposées).

## 2. Géométrie

- **Coque** : polygone convexe de 13 sommets, celui que dessine déjà la carte de Phileas (étrave pointue, arrière à
  tableau arrondi), à l'échelle de la longueur hors tout (`[silhouette] L_OA`, sinon `[vent] L_OA`, sinon Lpp) et de la
  largeur B, centré au milieu de L_OA (`[vent] x_milieu_L_OA`, 0 sinon). E-Flexer 214,5 × 27,8 m ; ferry de 100 m
  108 × 18 m ; KVLCC2 Lpp.
- **Ouvrages** (`[[ouvrages]]` de zone.toml, le décor de J12a, désormais aussi physique) : défense (segment de son axe,
  demi-épaisseur largeur/2, face avant à largeur/2 de l'axe), quai (arête, la terre derrière), duc-d'Albe (contour
  fermé, genre `duc_d_albe`). Normale de chaque face vers l'eau, choisie au chargement (la face arrière d'une défense
  est dans un quai, une terre ou un duc-d'Albe ; un quai a la terre derrière lui).
- **Pénétration** : coque coupée à la bande du segment (Sutherland-Hodgman), δ = rayon − min((p − a)·ν) ; point de
  contact : le sommet qui réalise le minimum. Profondeur de matière prise en compte derrière une face : épaisseur de la
  défense, demi-côté du duc-d'Albe, 50 m pour un quai (le terre-plein).
- **Abordage** : intersection des deux contours (axes séparateurs). **Bouée** : disque de 1,5 m de rayon (bouée de 3 m
  de diamètre ; ESTIME).
- **Échouage** : hauteur sous quille de l'état publié (cinq points de carène, tirant d'eau, squat de Barrass) moins
  ½·B·|sin φ| (le bouchain du bord gîté ; ESTIME). Une terre a une hauteur d'eau nulle : y entrer, c'est s'échouer
  (zone avec bathymétrie ou profondeur ; une zone « eau profonde partout » n'a pas d'échouage).
- Obstacles proches : boîte de l'obstacle à moins de L_OA/2 + 50 m du milieu du navire, cherchés dans un index à mailles
  de 500 m ; loin du port, aucun.

## 3. Défenses physiques (module « contacts »)

Ressort **linéaire équivalent en énergie** : la défense absorbe son énergie nominale E_nom à son écrasement nominal
δ_nom : ½·k·δ_nom² = E_nom, d'où k = 2·E_nom/δ_nom² et la réaction nominale R_nom = 2·E_nom/δ_nom. Une défense à
flambement réelle (cône, cellule) monte plus vite puis plafonne (E ≈ 0,6 à 0,7·R·δ au lieu de 0,5) : à énergie égale,
le ressort linéaire la reproduit, avec une réaction finale un peu plus forte. Amortissement réduit ζ = 0,15 (hystérésis
du caoutchouc ; c = 2ζ√(k·m), m masse du navire) ; effort normal jamais négatif (une défense ne tire pas) ; frottement
de Coulomb régularisé, μ·F_n·tanh(v_t / 0,05 m/s), μ = 0,2 (plaque frontale en polyéthylène, PIANC 2002 : 0,1 à 0,2).
Efforts dans le plan seulement (X, Y, N) : défenses près de la flottaison, moment de roulis négligé.

Valeurs du Port de la Rade (zone.toml, `energie_kJ`, `ecrasement_m`) :
- **Poste 1 et Quai du Fond** (défenses tous les 20 et 25 m, saillie 1 m) : E_nom = 400 kJ, δ_nom = 0,7 m (70 % de la
  saillie, ordre de grandeur des défenses à cône et à cellule), k = 1,63 MN/m, R_nom = 1,14 MN. Méthode : énergie
  d'accostage normale de PIANC 2002 pour l'E-Flexer, E = ½·M·V_B²·C_M·C_E·C_S·C_C, M = 22 160 t (21 617 m³ × 1,025),
  V_B = 0,15 m/s (accostage facile à abrité, navire d'environ 20 000 t), C_M = 1 + 2T/B = 1,46, C_E ≈ 0,5 (accostage au
  quart), C_S = C_C = 1 : 182 kJ ; facteur d'accostage anormal des rouliers et ferries ≈ 2 : 364 kJ, arrondi à 400 kJ.
- **Poste 2** (ducs-d'Albe d'accostage, ferry de 100 m, 4 917 t) : même méthode, C_M = 1,54 : 43 kJ, × 2 : 85 kJ,
  arrondi à **150 kJ** (marge pour un navire plus lourd), δ_nom = 0,7 m, k = 0,61 MN/m.
- Défense sans fiche dans un autre zone.toml : 400 kJ, δ_nom = 0,7 × saillie, μ = 0,2.

Énergie absorbée : celle du ressort à l'écrasement courant, E(δ) = ½·k·δ² ; au-delà de E_nom (δ > δ_nom), le navire est
figé (cause `defense`). Critère en énergie (§ 5.10) : à vitesse égale, le KVLCC2 arrive avec près de quinze fois
l'énergie de l'E-Flexer, et fige sur ces défenses dès 0,05 m/s environ.

Ouvrage sans défense (quai nu, musoir, duc-d'Albe d'amarrage) : contact de **pénalité** k = m·(2π/4 s)² (période
propre de 4 s : quelques centimètres d'écrasement à faible vitesse, toujours intégrable au pas de 20 ms), ζ = 0,3,
μ = 0,3 ; accident (cause `ouvrage`) au-delà d'une vitesse normale d'approche de **0,05 m/s** (≈ 0,1 nœud, le tiers d'une
vitesse d'accostage courante sur défenses), plus lentement le contact est simulé (le navire est repoussé). Raideur de
toute défense bornée à m·(2π/2 s)² : une maquette de quelques mètres reste intégrable.

## 4. Examen des contacts et figeage

Au début de chaque pas, après les libérations et les ordres du pas, sur l'état de début de pas et l'environnement local
du pas (rien de plus à calculer loin du port) ; ordre fixe des navires et des obstacles. Causes, par priorité si
plusieurs au même pas : abordage, ouvrage, défense, échouage. Navire figé : `discrets["fige"]` = {cause, objet, pas, n,
e, vitesse_normale, energie} ; vitesses nulles, position et cap gardés ; plus intégré (actionneurs compris) ; ses ordres
sont ignorés (ni appliqués ni journalisés) ; il reste un obstacle (abordage). Publication : `fige` = {cause, objet}
dans l'état du navire.

Événements (`Monde.evenements`, anomalies.jsonl, genre `contact`, champ `evenement`) : `figeage` ; `bouee` (entrée en
contact) ; `defense` (fin d'un appui : énergie maximale et vitesse d'approche du premier pas) ; `liberation`.

**Libération** (`Monde.liberer`, instructeur) : appliquée au début du pas suivant, avant les ordres du pas, journalisée
(`{"pas", "genre": "liberation", "navire"}` dans journal_ordres.jsonl), rejouée. **Règle de dégagement** : les contacts
présents au moment de la libération (échouage en cours, coques encore au contact, défense encore écrasée au-delà du
nominal, ouvrage touché) ne refigent pas le navire tant qu'ils n'ont pas cessé ; un nouveau contact le refige. Sans
elle, un navire échoué ou au contact d'un autre serait refigé au pas suivant. Le navire libéré repart avec les ordres
en cours au moment du figeage (ceux de sa cabine, inchangés depuis, ses ordres ayant été ignorés).

Départ d'un exercice : un navire au contact (coques qui se coupent, défense ou ouvrage touchés, échoué) est refusé
(ErreurBibliotheque) ; une bouée touchée est admise.

## 5. Port de la Rade (zone d'essai)

Ajouts de J6a (générateur `pytheas/outils/zone_essai.py`, zone.toml régénéré : 130 lignes ajoutées, aucune retirée) :
- **Poste 2** sur ducs-d'Albe, le long du côté sud du bassin : deux ducs-d'Albe d'accostage de 6 × 6 m (centres
  n = −570 m, e = 10 380 et 10 420 m, espacés de 40 m ≈ 0,37 L_OA du ferry de 100 m) avec une défense sur la face nord,
  et deux ducs-d'Albe d'amarrage de 5 × 5 m sans défense (n = −580 m, e = 10 320 et 10 480 m, 10 m en retrait) ; tête à
  6 m au-dessus du zéro hydrographique ; dans le bassin dragué à 10 m ;
- **bassin d'évitage** de l'avant-port : carré de 500 m dragué à 10 m devant l'entrée (chenal dragué « Bassin
  d'évitage », n = −375 m, e de 9 400 à 9 900 m, plus de deux longueurs hors tout de l'E-Flexer : règle usuelle
  d'évitage sans remorqueur) ; il approfondit l'avant-port (le chenal dragué ne remblaie jamais), sans toucher aux
  terres, à la passe, aux bouées ni aux départs des scénarios ;
- fiche physique de toutes les défenses (§ 3).

Scénario `accostage_rade` : E-Flexer (Cabine 1) et ferry de 100 m (Cabine 2) dans l'alignement d'entrée (090,
n = −300 m) à 6 nœuds, 1,7 km et 2,7 km avant l'entrée, par 32 m d'eau, sans contact au départ.

## 6. Coût et déterminisme

Sans contact, aucun état n'est changé et le module « contacts » rend −0,0 (x + (−0,0) = x au bit près) : les empreintes
J1, J4 et J5, le banc et les scénarios existants sont inchangés (essai `test_calcul_identique_loin_des_obstacles`).
Coût mesuré (PC de développement, ferry de 100 m seul, 3 000 pas) : au large, 435 µs par pas sans examen des contacts,
445 µs avec (+ 2 %, recherche des obstacles dans l'index et examen) ; dans le bassin, à 45 m du Poste 1, 12 obstacles
proches (défenses, quai) : 750 µs par pas (petits fonds compris : le bassin est à 10 m).
Chargement de l'exercice : l'E-Flexer en mode combiné demande 7 à 14 s (dichotomie du levier d'autopropulsion, J4),
sans rapport avec J6a, mais à savoir pour le poste instructeur qui reconstruit l'exercice à chaque préparation.

## 7. Questions (défauts appliqués)

Voir le rapport du jalon (consignées dans docs/questions_en_attente.md par l'agent principal).

## Références

### Documents utilisés
- PIANC (2002). *Guidelines for the Design of Fender Systems*, rapport du groupe de travail 33 de la MarCom. Bruxelles :
  PIANC (énergie d'accostage, coefficients de masse ajoutée, d'excentricité, de souplesse et de configuration, facteur
  d'accostage anormal, vitesses d'accostage de Brolsma, coefficients de frottement).
- Cahier des charges de Pytheas (ETDEL, 2026) : § 4.5 (contrat des modules), § 4.8 (déterminisme), § 5.10 (contacts,
  décision d'ETDEL du 28/10/2026), § 7.5 (zone d'essai).
- Barrass C. B. (2004). *Ship Squat and Interaction*. Witherby (squat, déjà employé en J5).
- Note de construction J12a (`docs/recherches/j12a_passerelle_3d.md`) : Port de la Rade, défenses du décor.

### Documents utiles
- PIANC (2014). *Harbour Approach Channels — Design Guidelines*, rapport 121 (bassins d'évitage).
- Puertos del Estado (1999). *ROM 3.1-99 : Recommendations for the Design of the Maritime Configuration of Ports,
  Approach Channels and Harbour Basins* (bassins d'évitage).
- Ericson C. (2005). *Real-Time Collision Detection*. Morgan Kaufmann (axes séparateurs, découpage de polygones).
