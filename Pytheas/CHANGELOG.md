<!-- ETDEL © 2026 — journal des versions de Pytheas -->
# Journal des versions

Toutes les livraisons de Pytheas, de la plus récente à la plus ancienne.

## Comment se lit un numéro de version

`X.Y.Z` : `0.1.0`, `0.1.1`, `0.2.0`…

- **Z** monte pour une correction.
- **Y** monte pour une fonction ou un comportement nouveau, et au moins à chaque jalon livré.
- **X** monte quand les fichiers de bibliothèque, les enregistrements ou le protocole d'une version
  précédente ne se relisent plus. `0.x` tant que le simulateur n'est pas jouable.

Le numéro vit à un seul endroit dans le code, `__version__` dans `pytheas/__init__.py` ; il est recopié
dans `Phileas/project.godot` (même dépôt), dans les deux README et ici.

---

## En cours

Travail vers 0.28.0, 0.30.0 et 0.31.0 (le jalon 0.29.0 est décrit plus bas), livré à la clôture de son jalon :
- **Un seul scénario livré** (ETDEL, 17/12/2026) : « Entrée du port du Havre — Ferry 215 m » (`bibliotheque\scenarios`) ;
  les scénarios du banc (`pytheas\banc_essais\scenarios`) ne sont plus copiés dans le dossier d'essai, les dix anciens y
  sont retirés par leur nom à la reconstruction, les fichiers posés par ETDEL sont gardés (`construire.ps1`).
- **Scénarios au poste instructeur** (ETDEL, 17/12/2026) : tout scénario se supprime, livré compris (« supprimé » écrit à
  l'accusé du serveur) ; fenêtre « Exercices » : liste triable (titre, zone, navires joués, trafic, cabines, origine ;
  description en pied), ouverture au double-clic ou par « Ouvrir » sur une seule ligne, suppression en nombre après une
  seule confirmation qui les nomme ; liste des scénarios du protocole enrichie (ajout compatible).
- **Retour des postes** (séance d'essai du 14/12/2026 : postes à fermer et rouvrir, téléphone jamais revenu) :
  - coupure du réseau ou veille : le poste s'en aperçoit (serveur muet 5 s), rouvre sa session et redemande les fichiers
    de la zone qu'il attendait ;
  - exercice arrêté : les écrans placés passent à leur écran d'attente ; rechargé : chacun reprend seul le rôle, le navire
    et les instruments configurés à l'instructeur, ECDIS et radar compris (règle d'ETDEL, 16/12/2026) ;
  - appareils laissés allumés (GP-170, DS-80…) encore allumés au rechargement : l'ECDIS a sa position dès la relance ;
  - dessiner la cabine entre deux exercices ne retire plus rôle et navire aux fenêtres libres déjà embarquées ;
  - « Écran de cabine » : bouton « Changer de rôle » pour en sortir ;
  - serveur relancé avec un autre navire dans la cabine : le poste le suit.
- **Contacts du monde** (séance d'essai du 14/12/2026 : l'E-Flexer traversait l'appontement et les ducs-d'Albe du terminal
  de Grande-Bretagne, et la plate-forme d'Antifer) :
  - ouvrages de contact tirés des cellules, en plus des quais : ducs-d'Albe et pieux, appontements, passerelles, pontons,
    digues, et murs que la grille des fonds ne porte pas
    (`zone._quais_monde`, `physique/contact.py`), nus comme un quai : simulés sous 0,4 m/s, figeage au-delà ;
  - échouage jugé sur tout le contour de la coque dans le monde livré, et non plus sur cinq points : enrochements,
    rives et murs sans face de contact arrêtent le navire où qu'il les touche ; une digue basse de Seine, couverte à pleine
    mer, se franchit selon la hauteur d'eau ;
  - gîte : chaque point de la coque s'enfonce selon sa distance à l'axe ; l'étrave n'est plus abaissée du bouchain ;
  - boucle temps réel : baisser l'accélération abandonne le retard (×1 rend tout de suite ×1).
  - calcul des contacts allégé près des ouvrages, mêmes résultats au bit près.
- **Écran lancé avec la mauvaise application** (essai du 17/12/2026 : Phileas Instruments sur une place `vue_conning`,
  restée à son écran de configuration sans que rien ne le dise) : la place est signalée par le serveur dans l'état des
  cabines (`cabines[].a_relancer`, ajout compatible du protocole), au configurateur et au lancement ; rôles impossibles
  grisés (une fenêtre libre n'est pas signalée : écrans pilotés seulement), message clair sur la fenêtre ; une telle place ne compte plus comme écran de conduite présent.
- **Journal du serveur gardé dès le démarrage** (17/12/2026) : les lignes d'avant la première session (annonce, écrans
  annoncés, préparation) sont écrites en tête de son `serveur.log`, à leur heure.
- **Un journal par application et par processus de Phileas** (17/12/2026), en plus du `godot.log` du moteur, gardé pour les échecs de démarrage.
- **Pas de physique allégé** (17/12/2026) : l'état des portes d'écluse n'est plus calculé quand aucun navire n'est à
  portée d'une porte ; un pas coûte environ 0,6 ms de moins sur le monde `manche`, mêmes résultats au bit près.
- **Feux et marques du trafic accordés au statut** (16/12/2026) : tirés à la fin du pas, après l'avance des navires ;
  l'état publié ne porte plus pendant un pas le nouveau statut avec les anciennes marques (point de route, erre, navire
  figé, départ du quai). Une session enregistrée avant, où un navire de trafic change de statut, se rejoue avec un pas
  d'écart sur ses feux et ses marques.
- **Variation magnétique du WMM2025** (17/12/2026) : sur le monde `manche`, le compas magnétique, HDG et le pilote sur
  compas prennent la variation du modèle magnétique mondial WMM2025 (NOAA NCEI et BGS, domaine public) à la position du
  navire et à la date de l'exercice (+1,4° E au Havre, +1,7° E à Douvres le 17/12/2026), au lieu de 0 ; la zone `essai`
  garde sa déclinaison déclarée. Une session `manche` enregistrée avant se rejoue avec cette variation (cap compas, et
  route suivie si le pilote était sur le compas).
- **Vrai ciel étoilé** (16/12/2026) : les 5 070 étoiles visibles à l'œil nu (catalogue HYG, CC BY-SA 4.0) à leur place
  vraie pour la date, l'heure et la position du navire, au lieu de points tirés au hasard ; orientation du ciel calculée
  par le serveur (`navires[].ciel`, ajout compatible du protocole).
- **Dépôt unique** (07/12/2026) : un seul dépôt git `_SIMU` (Pytheas, Phileas, docs, tâches et journaux), la production du
  monde dans `Pytheas\monde_production` ; zones à l'ancien découpage `le_havre` et `port_2000` supprimées (seuls le
  monde `manche` et la zone fictive `essai` restent) ; monde produit et modèles importés versionnés dans le dépôt privé.
- **Ménage** : scénario `le_havre_eflexer_maquette` retiré (doublon de `manche_eflexer_maquette`) ; lecture de
  l'index des tuiles au format 1 retirée de `pytheas/commun/zone.py` et de la vue 3D ; entrées `--zone` de `donnees_moteur`,
  `paquet`, `recette` et `preuve` retirées (un seul monde, `--monde`) ; scénarios de Port 2000 renommés
  `manche_ferry_215_darse` et `manche_ferry_215_eure` ; contrôle des fichiers suivis remis en marche
  sur le dépôt unique.
- **Navires en double retirés** (16/12/2026) : l'E-Flexer (`ferry_eflexer`) et le VLCC TI Africa (`petrolier_vlcc`) quittent
  la bibliothèque. Le navire gardé de la classe E-Flexer est le premier navire joué ; il porte chez lui chaque valeur,
  source et méthode de la physique, sans un nombre changé. Scénarios, tests, essais du banc (E1, E2, E4-7, E4-9 à E4-11,
  E4-13, E4-19) et exemples de protocole passent à lui. Famille « copie » d'`estimer_navire` et livrée à rubans retirées.
- **Navires nommés par leur type et leur longueur** (16/12/2026), aucun nom de navire réel : nom affiché, nom AIS et
  identifiant (`ferry_cote_d_opale` → `ferry_215`, « Ferry 215 m »). Tableau au document 40, § 8.3. Un scénario ou une
  session enregistrés sous un ancien identifiant se chargent avec le nouveau, message au journal ; un ancien dossier de
  navire resté sur le disque n'est plus proposé. Les scénarios du banc `*_eflexer_*` deviennent `*_ferry_215_*`.
- **Monde `manche` 618882b42f09** (0.29.0, 10/12/2026) : entrent la Seine aval (Radicatel, Port-Jérôme ; maître non
  gelé, gel 4 à poser par ETDEL) et les fenêtres de base de Poole, Southampton et du Solent ; côtés partagés des
  cellules posés sur la grille S-57 (`M_COVR`) ; isobathes des fils d'eau plus étroits qu'une maille (règle 64),
  bande d'Antifer rendue à l'estran ; quatre bouées de Poole et Southampton sur un fond juste sous la PM95. 24
  cellules de 20 fiches à l'édition suivante (10/12/2026), 4 neuves. Recette du monde conforme (574 contrôles
  passés, 8 non contrôlés : fenêtres sans cellule), preuve 27 défauts sur 27 ; distribué dans `monde\manche`.
- **Module géo Lambert Manche** (0.28.0) : plan de calcul conique conforme sur WGS84 commun à toute la Manche
  (§ 4.7), convergence du méridien comprise ; une zone du monde est calculée dans ce plan, n = y et e = x. Champ
  facultatif `zone.plan` du protocole (`{nom, proj}`) ; Phileas convertit WGS84 et plan dans les deux sens, en
  doubles.
- **Lambert Manche seul** (0.28.0, décision d'ETDEL du 15/11/2026) : la transverse de Mercator locale est retirée
  du moteur et des postes ; toutes les zones calculent dans le Lambert Manche. La zone d'essai garde ses positions
  WGS84 (cellule S-57 et scénarios inchangés) et se charge dans ce plan : emprise comptée depuis la projection de
  son centre, orientation des plateaux (`zone.toml` : cap vrai de l'axe) ramenée au cap grille, convergence de
  −3,56° au centre (46° N, hors de l'emprise de la région) ; le facteur d'échelle du plan n'est pas appliqué à la
  vitesse (−0,196 % de distance vraie sur la zone d'essai, ±0,013 % dans la Manche). `zone.plan` toujours envoyé,
  poste et serveur vont ensemble. Les latitudes et longitudes de la carte du poste instructeur sont justes sur une
  zone du monde ; le curseur du radar donne LAT et LON par navigation plane depuis le GPS. Les sessions archivées
  sur la zone d'essai ne se rejouent plus au bit près.
- **Zone livrée par la production du monde** (0.28.0) : `monde\<zone>\monde.json` se charge à côté du format `zone.toml`
  (bathymétrie de la grille du monde, niveaux ZH et PM 95, emprise) ; l'empreinte de la session couvre tous les
  fichiers de la zone et le rejeu la contrôle.
- **Fichiers du monde publiés aux postes** (0.28.0 et 0.29.0) : rôles `monde`, `balisage`, `tuiles`, puis `banque`
  (catalogue des modèles du balisage) ; tuiles, modèles de la banque et remarquables demandés comme fichiers
  secondaires. Un poste antérieur ne sait pas afficher une telle zone.
- **Carte et radar sur une zone du monde** (0.28.0) : les cellules S-57 livrées avec la zone (`ecdis\ENC_ROOT`)
  sont rendues au chargement pour la carte du poste instructeur (rôle `carte_s57`, rendus refaits quand la cellule
  ou le code change, dans `carte\rendu_s57`) ; le radar voit le relief de la grille des fonds, le bâti et les amers
  des cellules (sommet HEIGHT au-dessus de la PM du coefficient 95). Physique, contacts et message `zone` inchangés
  (le bâti reste au serveur) ; l'empreinte d'une zone du monde change : une session antérieure le signale au rejeu.
- **Vue 3D sur une zone du monde** (Phileas, 0.28.0 et 0.29.0) : relief et ouvrages par tuiles de 1 km, balisage et
  feux de `balisage.json` aux modèles de la banque, remarquables posés par le mobilier des tuiles.
- **Trafic nombreux** : une ligne TCP du protocole passe de 64 à 512 Kio ; le message `navires` tient une centaine
  de navires (18 au plus jusque-là : au-delà, le serveur refusait de s'ouvrir). Pytheas et Phileas à mettre à jour
  ensemble.
- **Feu de manœuvre retiré** (RIPAM r. 34 b, facultatif) : plus de lanterne au-dessus du feu de mât avant ni d'éclat
  avec le sifflet ; les feux suivants de la description publiée remontent d'un rang (éclairage des ponts : bit 11).
  Une session antérieure ne se rejoue plus au bit près si l'éclairage des ponts y était allumé.
- **Indicateurs d'angle de barre et de giration** (rôle `indicateurs`) : cadrans côte à côte, comme au plafond au
  centre d'une passerelle.
- **Écran de cabine déplacé** : une fenêtre passée sur un autre écran du PC garde son grand numéro et sa place tant
  qu'elle tourne ; relancée, elle prend ceux de l'écran où elle s'ouvre.
- **Appareils** : plus de gradation ; tous en mode nuit à pleine luminosité, touches DIM, BRILL, DAY/NT sans effet.
- **Configurateur** : bouton « Supprimer » sur un écran non attribué dont la fenêtre est fermée.
- **Poste instructeur** : carte S-57 seule, aux couleurs de jour, sondes, feux et noms écrits dès la vue d'ensemble,
  cases Sondes, Isobathes, Balisage, Feux, Noms ; particules retirées ; page « Général » limitée aux
  navires joués ; cap initial du trafic changé dans « Trafic et routes » ; un scénario enregistré porte son nom
  (plus de « Exercice en préparation »).
- **Deux GPS et deux gyrocompas** : GPS 1 et GPS 2, GYRO 1 et GYRO 2, en service ou hors service chacun au poste
  instructeur ; chaque place de cabine montre le GPS et le gyro choisis au configurateur (1 par défaut) ; sources NMEA
  GP0002 et HE0002 (NMEA 0183 brut : GPS 1 et gyro 1) ; pilote sur GYRO1, GYRO2 ou MAG. Même mesure pour les deux
  jusqu'à J16. Scénarios et configurations enregistrés aux anciens noms relus ; une session antérieure ne se rejoue
  plus au bit près (source du cap du pilote renommée).
- **Configurateur** : la sortie son, l'écran en portrait et les écrans joints d'une place ne se perdent plus au geste
  suivant.
- **Plein écran choisi par place** : case « Plein écran » au configurateur, décochée par défaut ; une fenêtre de
  cabine s'ouvre en fenêtre sur son écran, et Phileas Vue aussi, puis suit sa place ; F11 bascule toujours ; téléphone
  et tablette toujours en plein écran. Configurations enregistrées antérieures : en fenêtre.
- **Poste instructeur : échelle du texte** Ctrl + / Ctrl − (75 % à 200 %), Ctrl 0 pour celle de l'écran, gardée,
  comme en cabine.
- **Carte du poste instructeur** : le cartouche du Nord, l'échelle graphique et la légende des champs ne cachent plus
  les cotes de latitude et de longitude de la carte S-57.
- **Radar (J20, en cours)** : le serveur calcule les échos depuis l'antenne (côtes et leur ombre, quais, bâti, amers,
  navires, balises ; fouillis de mer et de pluie ; lobes secondaires) et envoie la vidéo brute en UDP. Deux
  émetteurs-récepteurs par navire : TX A en bande X et TX B en bande S, avec accord TUNE et AFC. Antennes lues dans
  `[[radars]]` de la fiche, sinon estimées, et publiées dans le message `navires`.
- **Phileas Radar** (`Phileas-Radar.exe`, rôle `radar`) : écran à la manière du BridgeMaster E. Il porte l'émission,
  les échelles et l'impulsion SP, MP ou LP (liste au clic droit), le gain, la mer, la pluie, les traînées, RM(R),
  RM(T) et TM, H UP et N UP, deux VRM, deux EBL, les index parallèles, et la case CURSOR POSITION (distance,
  relèvement, TTG, LAT/LON). Côté alarmes : un buzzer, avec BUZZER OFF dans le menu des alarmes.
- **ARPA** : acquisition manuelle, poursuite α-β, numéros des cibles (TARGET ID), vecteurs T ou R, fiche, CPA et
  TCPA, LOST TARGET et TRACKS FULL. Un grand écho (terre, jetée) est relevé sur sa partie comprise dans la porte.
- **CCRP** (MSC.192(79) § 5.9) : tout l'écran et l'ARPA sont rapportés au point de référence du navire, le GNSS en O.
  La vidéo est décalée du bras de levier de l'antenne.
- **Radar à la demande** : un radar par fenêtre Phileas Radar, démarré à sa première émission (en STBY, rien n'est
  calculé), vidéo vers la fenêtre (`port_video`). Plus d'option `--radar` au serveur.
- **Faces de quai d'une zone du monde** (décision d'ETDEL du 15/11/2026 : tous les quais de toutes les cartes) : les
  traits de quai des cellules S-57 de la zone (SLCONS, catégories quai, quai à face pleine, quai à face ajourée ;
  sans doublon d'une cellule à l'autre) sont des ouvrages de contact, quais nus faute de défenses livrées : un navire
  qui touche le quai à plus de 0,4 m/s de vitesse normale (valeur d'ETDEL, à la place de l'estimation de 0,05 m/s) est figé (« ouvrage »), plus doucement il est repoussé. Le
  côté terre de chaque face se décide sur la grille des fonds ; une face indécise serait écartée et signalée. Le message « zone » et la carte des postes ne changent pas ;
  le radar ne dessine pas ces faces sans hauteur (le relief porte déjà le quai).
- **Poste instructeur sans clé** (0.30.0) : le champ `cle` du `bonjour` est retiré (version du protocole inchangée ;
  un ancien poste qui l'envoie encore est admis). Le poste se ferme et se rouvre à volonté sur un serveur qui tourne,
  sur tout PC ; un seul à la fois : le second attend, essaie toutes les 2 s et entre dès que le premier est fermé.
  Un serveur lancé seul admet un poste instructeur.
- **Navire joué en attente de cabine** (0.31.0) : un navire ajouté sans cabine libre prend une cabine nommée d'office
  (« Cabine k »), visible au configurateur avec l'avertissement « aucun écran de conduite présent » ; la préparation
  s'enregistre ainsi. Clic sur un navire pour le choisir, glissé pour le déplacer.
- **Trafic** (0.31.0) : route hors zone refusée en préparation, nombre tapé pris sans Entrée, virgule décimale admise,
  vitesse d'un navire sans route, « Placer » et « Tracer » exclusifs. Nouveau statut **à quai** (`a_quai`, AIS 5) :
  le serveur colle le navire à la face du quai posé à moins d'une largeur de navire (écart de 5 m au plus, sinon
  refusé), il tient sa position, sans feu de navigation, éclairage des ponts la nuit ; il s'échoue à basse mer.
- **Feux du trafic et du balisage** : allumés seulement soleil sous −6° (bascule nette ; écart voulu au RIPAM r. 20 b),
  par visibilité de moins de 2 milles pour le trafic ; les feux de jour ou permanents (`exhibition` 1 et 2) restent
  allumés ; entre 0° et −6°, le navire porte ses marques sans feu. Feux du navire joué non concernés.
- **Configurateur** (0.31.0) : radar et ECDIS hors de la liste des contenus d'un écran ; l'écran radar ou ECDIS porte
  son type d'office, affiché à titre indicatif.
- **Deux-temps en manœuvre** (0.30.0) : la consigne de régime suit le tableau 5-2 de WinGD (RT-flex58T-E, § 5.4.2) par
  plage de régime : sans attente jusqu'à 45 % du MCR, 6 s pour Half, 30 s pour Full de manœuvre, puis programme de
  charge de 70 à 100 % (15 min jusqu'à 92 %, 32 min jusqu'à 100 %) ; une baisse en moitié moins de temps. Valable
  pour les sept deux-temps réversibles. Essai E4-17 du banc (20 critères par navire, conformes sur les sept) ;
  écarts consignés du KVLCC2 repris : arrêt d'urgence 18,2 L, 5,0 lancements possibles de 30 à 10 bar.
- **Conning** : flèche ▲ ▼ du sens de la vitesse longitudinale (fond et surface), valeur sans signe ; champ
  facultatif `u_eau` au message `etat` (version du protocole inchangée) ; pas des étiquettes de la jauge de régime
  adapté à l'étendue (chalutier de 20 m).
- **Consoles de la timonerie** posées dans le dossier d'essai par `construire.ps1`.
- **Plages de manœuvre aux coins extrêmes** : points au bordé des 16 fiches à plages repris d'après les modèles 3D.
  Chalutiers de 20 m et usé calés sur leur modèle reçu (dimensions, hélice, safran), gabarit « pêche » de la vue 3D.
- **Homme penché aux plages** (Phileas) : le déplacement des yeux est borné pour garder 0,25 m
  (ESTIME) entre la caméra et le modèle affiché, calculé au chargement du modèle.
- **Quatre-temps en mode combiné** (E-Flexer, Barfleur, Côte d'Opale, Pride of Kent, Coraggio) : charge de 0,10 à
  0,50 en 50 s puis à 1,0 en 180 s, urgence à 0,018/s, décharge de 30 s (MaK VM 43 C Propulsion 08.2012 § 2.4 ;
  palier à 0,50 estimé) ; le levier est retenu par le load control, le pas ne recule plus sur un coup de fouet navire
  libre. 95 % de la poussée d'En avant toute en 182 s depuis Stop, navire tenu (369 s avant). Banc : essai E4-18 et
  décharge minimale de E4-10 à 30 s ; banc complet, 262 essais, aucune non-conformité.

---

## 0.29.0 — 29/11/2026 — Monde de la Manche

Jalon clos : le monde `manche` en pyramide de tuiles remplace l'ancien découpage ; marée, portes d'écluse, fond des
quais et poste instructeur sont repris en conséquence. Pytheas et Phileas vont ensemble.

- **Monde en pyramide de tuiles** : le serveur charge le monde `manche` (tuiles par niveau de détail, fonds lus d'après
  l'index du monde) ; Le Havre et Port 2000 se jouent dessus. Mer d'un monde (masque terre-mer et cotes des fonds
  au pas de 25 m, abri des vagues dans la vue 3D). Le radar garde sa grille quand le monde ne change pas, voit le
  monde en fenêtre fine de 5 m et de 20 m jusqu'à 6 milles, et la marée.
- **Marée d'un monde** : mer, cours d'eau, plans d'eau et masques de courant évalués par le serveur, rejoués au bit près ;
  coefficient, port de référence et heure de PM réglables au poste instructeur, avant et pendant l'exercice ; coefficient
  et hauteurs d'eau des ports publiés. Marée au navire et visibilité locale aussi dans le flux `etat`.
- **Portes d'écluse** : état dérivé de la marée, forçage (ouverte ou fermée) par l'instructeur, journalisé et rejoué ;
  une porte fermée visible en cabine est un obstacle (contact) ; portes affichées sur la carte du poste instructeur
  (vert ouvertes, rouge fermées) et en maquette grise dans la vue 3D ; géométrie publiée aux postes (rôle `plans_eau`).
- **Fond au pied des faces de quai** : un point de carène lu à terre à moins d'un pas de grille d'une face prend la
  hauteur lue un pas devant elle ; un navire le long d'un quai n'est plus déclaré échoué à tort.
- **Limiteur de charge** : à grand J, le plus grand pas admis sous le pas visé au lieu de zéro ; essai E4-19 du banc
  (E-Flexer, En avant toute, Demi puis Stop en mode combiné).
- **Palier des quatre-temps** : l'enveloppe de charge part de la charge réelle, premier palier conforme au programme du
  constructeur ; essai E4-10 et E4-18 du banc ajustés.
- **Alerte d'échouage** : levée aussi tant que le navire est figé pour cause d'échouage (navire joué et trafic).
- **Bateau-feu** : nouveau genre de balise (bateau-feu LV 21), avec écho radar, symbole sur l'ECDIS, la carte S-57 et la
  carte du poste instructeur ; vue 3D : portée par défaut des feux sans portée (2 milles flotteur, 4 milles fixe).
- **Poste instructeur** : un clic choisit un navire, un glissé le déplace (cap et vitesse gardés, vitesse bornée à
  30 nd) ; une cabine reconnectée reprend son écran ; phase de route « arrêté » et vitesse du dernier point d'une
  route gardée ; trafic interpolé dans la vue 3D.
- **Scénarios** : Le Havre, Port 2000 et le bassin d'essai sur le monde `manche` ; chalutier de 20 m dans le chenal
  d'accès du Havre ; routes du radar d'essai ramenées dans la zone ; scénario du navire « mouillé » au statut mouillage.
- **Phileas** : ECDIS sans plantage sur le monde `manche`, sortie propre, message d'erreur pour un navire demandé absent
  du scénario, chargement du décor sans gel, pas de clignotement du pupitre de la timonerie.

---

## 0.27.0 — 13/11/2026 — Appareils

Jalon prévu en 0.31.0, clos le premier : livré sous le numéro suivant la 0.26.0 ; la feuille de route est renumérotée
(socle du monde 0.28.0, Le Havre 0.29.0, fonctionnement 0.30.0, instructeur et cabines 0.31.0).

- **Furuno partout** : AIS et anémomètre se lisent sur le FA-170 et le RD-33 ; rôles de fenêtre `ais`, `anemometre` et
  `magnetique` retirés (refusés par le serveur avec la fenêtre qui les remplace) ; conning complet sans doublon OpenBridge ;
  gyrocompas et compas magnétique sur une même fenêtre (GYRO / COMPASS).
- **Sondeur** : onglet ECHO SOUNDER et FE-700 communs : avant et arrière au décimètre, sous la quille ou sous la surface
  (tirants d'eau mesurés, DRAFT en lecture seule), seuil de 6 m désactivé par défaut (ALARM), MUTE ALARM ; échelle de
  profondeur graduée régulièrement à toutes les portées.
- **AIS FA-170** : ni CPA ni TCPA, ni liste des cibles dangereuses, ni alerte de cible perdue (codes `ais:cpa` et
  `ais:perdue` retirés) ; étiquette LOST de la fiche d'une cible gardée.
- **Pilote** : NAVIPILOT réglé par les touches − et + ; gain et contre-barre retirés de la cabine (réglés par navire depuis
  la 0.26.0) ; source du cap absente (instrument hors service) : AUTO et passage à cette source refusés, retour en manuel,
  alarme `pilote:source`.
- **Feux** : feu de manœuvre allumé avec chaque son du sifflet, sans mise en service, même après ALL OFF ; bouton MANOEUVRE
  de l'onglet LIGHTS retiré.
- **À bord en anglais** : conning et ses onglets, pupitre, appareils, instruments, ECDIS provisoire ; point décimal, kn,
  rpm, STBD et PORT ; le poste instructeur reste en français. Écrans des appareils ouverts de nuit, gradation à la touche
  de l'appareil.

---

## 0.26.0 — 12/11/2026 — Navires (clôture)

- **Dossier d'essai** : `installation\construire.bat` construit dans `_SIMU_ESSAI` (`Pytheas`, `Phileas`, `Phileas-Android`), à côté du dossier
  qui contient `Pytheas` et `Phileas`, et plus dans `dist\` ; depuis un chantier, dans le `dist\` du chantier.
- **Physique** : protection de survitesse (l'E-Flexer monte à 180 % du régime en réduisant le pas en route) ; pas variable :
  en mode manœuvre, le pas suit l'ordre à la vitesse hydraulique dans les deux sens (programme normal et décharge en mode
  combiné), le limiteur de charge réduit le pas, régime tenu ; E4-10 refait au banc, navire libre, dans les deux sens ;
  essais de spirale directe et inverse ; fardage de l'E-Flexer remesuré sur son modèle (gîte sous 40 nœuds de travers
  2,6° au lieu de 2,4°) ; petits fonds des chalutiers et du porte-conteneurs élancé (facteurs bornés au domaine publié),
  facteur de 1 − t_P rapporté à l'eau profonde ; Demi en avant du Marco Polo et de l'élancé sous 90 % du régime en
  10 min ; lancements alternés des deux-temps estimés ; puissance absorbée des lignes à pas fixe publiée.
- **Banc d'essais** : écarts consignés ajoutés, déviation y_s/L de l'arrêt du ferry d'Hiroshima (modèle symétrique à
  barre 0) et 5,1 lancements possibles de 30 à 10 bar du KVLCC2 ; bande de l'E5-5 relevée (0,608 et 0,537 m/s) ;
  lancements alternés de la fiche de manœuvre décrits et comptés juste (lancements tentés seuls, air mesuré jusqu'à la
  fin de chacun).
- **Tests de la physique** : DDL gelés, réduction au MMG de 2015 sans courant et invariance en courant uniforme,
  empreintes du banc au bit près sur tous les navires, critères du banc, écarts consignés en échec attendu strict.
- **Instruments** : pilote réglé par navire (gain et contre-barre de la fiche, `--regler-pilote`), réglages de départ
  notés dans la session et repris au rejeu ; type AIS 80 du KVLCC2 ; jauge LOAD des deux-temps.
- **Navires** : yeux et plages de nos modèles générés relevés dans leur timonerie ; hauteur d'œil (1,70 m au-dessus du
  plancher) et cotes de la timonerie accordées, timonerie du KVLCC2 avancée de 1,8 m ; feux de côté à 1,4 m au-dessus du
  plancher de l'aileron ; note du chalutier de 16 m retirée de sa fiche ; essai de cohérence géométrique des modèles
  générés.
- **Trafic** : statut de navigation à la création et aux points de route, feux, marques et statut AIS qui en découlent ;
  livrée modifiable en place, repeinte sans reconstruire la vue 3D ; un changement du trafic en direct n'envoie plus que
  les navires aux postes ouverts, sans recharger la zone.
- **Postes (avance de 0.31.0)** : cabines renommées et supprimées, écrans joints, orientation, afficheurs allumés,
  efforts en mode labo, suppression de scénario.

---

## 0.25.0 — 11/11/2026 — Réorganisation, conformité aux consignes, tests refaits

**Ne se rejouent plus au bit près** : les sessions enregistrées avant cette version, dès qu'il y a des rafales, du trafic
ou des phases lentes (suites aléatoires changées, calcul de la coque à basse vitesse refait).

### Réorganisation

Décision d'ETDEL : le monde du simulateur (cartes S-57, terre en 3D, décor) repart de zéro dans un projet à part, selon une
procédure de référence ; Pytheas ne garde que ce qui est validé et exploitable.

- **Projets séparés** : Phileas (poste de conduite, Godot) sort de ce dépôt avec son historique et devient un dépôt à part, à côté de
  Pytheas ; le lanceur, `installation\construire.ps1` et les messages ouvrent `..\Phileas`. Phileas cherche les modèles des navires et
  les consoles dans le dossier `Pytheas` voisin.
- **`monde\` au lieu de `zones\`** (dépôt et livrable) : une zone validée par dossier. Seule la zone d'essai synthétique reste
  (`monde\essai`) ; les zones Pas-de-Calais, baie de Seine et Calais sont retirées.
- **Outils de création des zones retirés** (26 modules de `pytheas/outils` : construction des zones, chaîne S-57, SHOM, IGN, OSM,
  LiDAR, fonds, décor 3D, scènes MSFS, amers, préparation de la marée) ; ils seront réécrits dans le projet du monde. Restent :
  lecture et rendu des cellules S-57 pour le poste instructeur, configuration d'OpenCPN, tuiles de carte, outils des navires, rejeu,
  zone d'essai. Extras `outils` et `dev` retirés de `pyproject.toml`.
- **Tests** refaits par domaine (noyau, capteurs, environnement, hydro, propulsion, navires, trafic et scénarios), hors du
  dépôt publié ; les écarts aux consignes y sont des échecs attendus stricts.
- Notices `NOTICE_ZONES_NAVIRES.md` et `NOTICE_OPENCPN.md` mises à jour.

### Prise de commande organe par organe (chantier `commande`)

Demande d'ETDEL : plus de bouton COMMANDE global au conning, la commande se prend levier par levier.

- **Boutons lumineux dans le bloc COMMANDES**, près de leurs organes, libellés TAKE COMMAND : sous les leviers (les deux machines,
  avec le mode et les drapeaux), sous chaque safran, sous les propulseurs (avec leur choix) ; **SYNCHRO** à côté de celui du
  safran bâbord. Allumé : ce poste a la commande. Seuls les boutons utiles au navire (KVLCC2 et chalutier : machine et barre ;
  ferry d'Hiroshima : machines, barre, propulseur ; E-Flexer : les cinq).
- **Organe que la fenêtre ne tient pas : grisé et sans effet** (il reste à jour), à la place du voile sur tout le pupitre.
- **Synchro, comme à bord** : SYNCHRO et TAKE COMMAND du safran tribord s'excluent, ils disent où va la commande du safran tribord.
  SYNCHRO prend aussi le safran bâbord (les deux allumés) ; le bâbord commande alors les deux safrans, le tribord s'aligne aussitôt
  et son curseur est sans effet ; TAKE COMMAND du tribord en sort, le bâbord reste. Elle est locale à la fenêtre : les deux safrans
  reçoivent la même valeur, chacun par son ordre, le serveur n'en sait rien. Le couplage de la 0.15.1 (l'un ou l'autre commandait les
  deux) est retiré.
- **Tenu par le serveur, par groupe** (`pytheas/serveur/poste_commande.py`) : plusieurs fenêtres se partagent un navire et voient la
  même chose. Au départ, personne n'a la commande ; un appui prend toujours la commande, rien ne bascule, on ne la rend pas : elle se
  perd quand un autre poste la prend ou quand le poste se ferme. La tout-en-un, exclusive, tient tout. Le pilote automatique demande
  tous les safrans (bouton TAKE COMMAND de son onglet).
- **Protocole** (PROTOCOLE reste 1) : `commande.groupe`, nouveau message `etat_commande`, `salle.fenetres[].groupes`,
  `instruments.navire.commande` retiré. Ordres refusés pour un groupe non tenu. Journal et rejeu au bit près inchangés.

### Conformité du code aux consignes

Décision d'ETDEL : les consignes sont la référence, le code s'y conforme. Revue complète puis corrections, domaine par domaine.

- **Plantages corrigés** : ordre déposé pour un navire de trafic retiré ou arrivé en fin de route au même pas (ignoré) ;
  coque sur fond sec en travers, après un échouage ; arbre débrayé dont le régime tend vers 0 sans s'annuler (limiteur
  de charge) ; sondeur au-dessus d'un fond plus haut que la quille (lit 0,0).
- **Serveur** : un navire se déplace à tout moment, en pause ou non ; éclairage publié aussitôt, journalisé au pas suivant ;
  configurateur refusé tant que l'exercice est en cours ; abonnement UDP expiré : session coupée, groupes de commande
  libérés ; une fenêtre de cabine ne reçoit de la salle que ce que son poste connaît. Sessions jamais effacées d'office :
  l'instructeur les supprime. Fiche refusée au chargement si sa courbe de déviation du compas est invalide ; courbes des
  propulseurs latéraux facultatives (toutes ou aucune). « Navire joué » défini une seule fois.
- **Mesures et protocole** : poussée latérale réelle de chaque propulseur publiée (`propulseurs[].poussee`) ;
  `PROTOCOLE_RESEAU.md` décrit ce que fait le serveur. PROTOCOLE reste 1.
- **Heure du serveur partout** : Phileas compte durées, âges, cadences, historiques et alarmes temporisées sur l'heure de
  simulation publiée (`socle/horloge.gd`), figée en pause, accélérée avec le monde ; l'horloge du PC ne sert plus qu'à
  l'interface et au réseau.
- **Cadence NMEA et AIS en temps simulé** : périodes comptées en pas, plus aucune phrase en pause ; à ×4, GGA toutes les
  secondes simulées au lieu de 4 s ; à ×20, toutes les phrases à chaque publication (2 s simulées). Canal AIS alterné A/B.
- **Générateurs aléatoires** : un par sous-système et par navire (rafales, mouvements du trafic, livrées « hasard »), état
  gardé dans l'état du navire, repris par la sauvegarde et le rejeu. **`--sans-module <module>`** au lancement du serveur
  (répétable), noté dans la session et repris par le rejeu.
- **Propulsion** : propulseurs latéraux alimentés dès qu'une ligne est dans le mode requis ; Y\* et N\* de l'arrêt
  d'urgence des navires à une hélice d'après Kitagawa (2024) ; limiteur de couple de la machine relevé par navire au lieu
  de celui du KVLCC2 (Marco Polo, élancé) ; consommation d'air de lancement recalée (12 lancements, le 13e refusé).
- **Hydro** : intégrale du flux transversal de la coque par Gauss-Legendre là où la forme fermée perdait sa précision.
- **Navires et feux selon l'annexe I du RIPAM** : feux de mât, de côté, de mouillage et colonne de signalisation des
  12 modèles reçus placés par l'import selon 2 a, 2 g, 2 i, 2 k, 3 a et 3 b, avec mâts et bras ajoutés au besoin ; mât
  arrière du Pride of Kent sorti de la cheminée ; largeurs prises sur les modèles reçus, fiches régénérées ; yeux des
  chalutiers dans leur timonerie. Phileas : plus de chandelier sous les feux portés par le modèle ; la vitrine montre le
  modèle reçu, de nuit aussi.
- **Banc d'essais** au § 5.13 : écarts consignés avec leur paragraphe et leur bande ; E4-10 du pas variable mesuré
  (régime maximal, butée arrière) ; E4-1 continuité et E4-2 non-régression.
- **Trafic** : fin de route par défaut « garder cap et vitesse » (`continuer`) ; feu de mât d'un chalutier en route
  (règle 26 b ii).
- **Scénarios** : une section inconnue à la racine est refusée (un scénario est une situation de départ, sans mission).
- **Phileas et poste instructeur** : déplacement d'un navire hors pause ; configurateur figé une fois le monde chargé ;
  RD-33 proposé à l'accueil ; bloc DERNIER SON retiré (un vrai navire ne sait ni qui sonne ni à quelle distance).
- **Ménage** : options et sections d'essai retirées de Phileas (`--exercice-essai`, `--environnement-essai`, menus d'essai
  des appareils) ; chemins `phileas/` et `zones/`, renvois aux tests et au prédicteur retirés ; `passerelle_gnomon` retiré.

### Navires, déjà fait pour 0.26.0

- **Tous les navires simulables** (0.26.0, ETDEL : chaque modèle peut être un navire de trafic ou une cabine) : plus de fiche réservée au trafic. Les 12 navires reçus ont
  leur physique complète, écrite par `python -m pytheas.outils.estimer_navire` d'après [estimation] : données publiques (machines, vitesses, hélices), Kijima 1990, Holtrop & Mennen, série B,
  surfaces de fardage mesurées sur le modèle 3D. Tous conformes aux critères OMI au banc. Dossiers renommés sans `trafic_` (`ferry_barfleur`, `conteneurs_cma_cgm_marco_polo`…). Blandine Delmas et
  Coraggio à leurs dimensions réelles. Modèles reçus gardés entiers, à flot sur leur trait de peinture ; niveaux de détail réduits seulement au loin. Faces que SketchUp n'écrit que d'un côté
  dessinées des deux, rambardes et grillages ajourés. `python -m pytheas.outils.importer_modele --fiches`.
- **Fiches de manœuvre génériques** : `python -m pytheas.banc_essais --fiches` écrit une fiche pour tout navire de la bibliothèque qui se conduit (16 aujourd'hui, pas les maquettes du banc), plus de liste de navires : le calcul suit le type de propulsion lu dans `navire.toml`,
  ce que le simulateur ne calcule pas va dans sa section `[fiche]`. Valeurs des 4 navires déjà couverts inchangées au bit près. La page 2 des navires à pas variable ne déborde plus : conditions des essais en page 3, tracés des girations à la place restante.
  Profil et vue de dessus d'après le modèle 3D du navire, à la même échelle (ETDEL), au lieu de boîtes : `godot --path ..\Phileas res://navires3d/vitrine.tscn -- --vues`, images dans le dossier du navire, jamais versionnées ; à défaut, la silhouette simple.
- **Banc des navires estimés** : arrêt d'urgence et marche arrière établie (E4-15, E4-16) pour chacun. Deux-temps : ancres du KVLCC2 (mesurées) reprises et air de freinage calculé sur le couple de l'eau,
  sinon la machine ne se relançait pas en arrière. Chalutiers : amortissement de lacet calé (`k_N_r`, signalé, question 187).
- **Passerelle des modèles reçus** : yeux relevés sur chaque modèle, dans sa timonerie. La passerelle du modèle reste montrée au trafic ; sur le navire conduit, elle laisse la place à la nôtre.
  Les grands triangles qui traversent la timonerie sont coupés à ses faces. Plus rien ne dépasse à hauteur des vitres ; une lanterne dont le mât a été retiré n'est plus dessinée. Sur un petit navire, le pont avant reste, vu par les vitres.
  Plages de manœuvre et points de vue au bordé lus sur le modèle. Feux de côté à part quand la timonerie est en avant du mât (`x_feu_cote`).
- **Rendu par défaut (Compatibilité) sans ombres portées** (ETDEL : artefacts sur l'étrave du chalutier de 20 m vue de sa passerelle) : plus de stries sur les modèles à double face, couleurs justes au lieu de surexposées (ponts, écrans des consoles), mer un peu moins saturée près des côtes. Les niveaux Standard et Élevé gardent leurs ombres.
- **Modèles à moitié retournée** (ETDEL : pont de la Blandine Delmas de deux couleurs) : normales remises du côté de la face à l'import (un tiers de la surface de certains modèles SketchUp était éclairé à l'envers). Blandine Delmas : pont rouge, bordé noir et panneaux gris des deux bords ; Coraggio : bandes bleu marine et pont gris à tribord comme à bâbord (`repeindre_zones`, clé `jumelles_de`).
- **Petits détails** (ETDEL) : retirés à l'import, antennes, haubans, montants fins, très petites pièces et petites pièces très denses ; mains courantes et tuyaux ramenés à un prisme. Le mât qui porte un feu reste.
- **Conteneurs du CMA CGM Marco Polo** (ETDEL) : un conteneur, une couleur unie, en teintes patinées variées, à la place de la texture rayée. Textures des modèles reçus en mipmaps : plus de scintillement au loin.
- **Feux et marques des modèles reçus** : feux de mât sur les mâts du modèle, sans mât ajouté ; feux de côté contre le flanc de la
  passerelle, feux de poupe et de mouillage sur un vrai pont, mouillage arrière plus bas que l'avant (annexe I 2 k), drisse sur le mât qui
  a la place, lanternes à la taille du navire. Chalutiers du trafic en feux et marques de pêche. Fenêtres éclairées la nuit. Lentille
  d'un feu cachée hors de son secteur ; vert et rouge restent colorés vus de près.
- **Consoles de passerelle** reçues (`--consoles`), écrans en images fixes : un seul pupitre par timonerie, en façade ; sur un petit
  navire, la timonerie reste à sa taille et c'est le pupitre qui est coupé. Plus de sièges, de mobilier à l'arrière ni de répétiteurs suspendus (ETDEL).
- **E-Flexer** : yeux à 25,5 m, façade reculée, feux de côté sur le toit des ailerons fermés. Plus de salissure peinte sur nos modèles.
- **Clair de lune sur le décor** : il gardait le même noir quelle que soit la lune.

---

## 0.24.0 — 05/11/2026 — Zones et navires hors du programme, simulateur livré vide

- **Un dossier par zone et par navire**, à côté du programme : `zones\<zone>\` (`zone.toml`, `paquet\`) et `navires\<navire>\`.
  L'ancienne disposition `bibliotheque\zones` et `bibliotheque\navires` reste lue en repli : un dossier déjà installé marche sans
  rien changer. Une mise à jour ne touche ni `zones\`, ni `navires\`, ni `enregistrements\`.
- **Vu sans relancer** : le serveur regarde ses dossiers toutes les 2 s ; une zone, un navire ou un scénario ajouté, retiré ou
  fini de copier est vu au poste instructeur.
- **Préparation jamais effacée** : si la zone d'une préparation avec navires disparaît, la préparation reste entière, le poste le
  dit et elle reprend au retour du dossier. Une préparation sans navire prend la zone suivante et garde ses réglages. Une zone
  abîmée n'empêche pas le serveur de démarrer.
- **Simulateur livré vide** : ni zone, ni navire, ni scénario dans `dist\Pytheas`. Il démarre sur une étendue d'eau vierge, et le
  poste instructeur dit où poser les dossiers. Les fiches des navires ne se font plus à la construction, mais à la demande
  (`Pytheas.exe banc_essais --fiches`).
- **Scénarios de départ retirés** : ceux des essais automatiques vont avec les essais, les deux du banc avec le banc, cinq
  sans usage sont supprimés. Les scénarios enregistrés par l'instructeur ne bougent pas.
- **« PNJ » devient « trafic »** pour tout ce qui se lit à l'écran : page « Trafic et routes », messages du serveur. Protocole
  et journaux inchangés : les anciennes sessions se rejouent toujours.
- **Notice** `NOTICE_ZONES_NAVIRES.md` : ajouter une zone ou un navire.

## 0.23.0 — 04/11/2026 — Cartes S-57 des ports

- **Ports refaits** : Le Havre et Port 2000, Honfleur, Trouville-Deauville, Antifer, Calais (nouveau port compris), Gravelines,
  Dunkerque Est et Ouest. Le trait de côte d'OpenStreetMap est contrôlé sur les cartes SHOM en raster : l'eau qu'il fermait est
  ouverte (l'avant-port du Havre était de la terre), la terre qui manquait est ajoutée, sans liseré ; mêmes terres au serveur, à
  la carte, aux tuiles des cabines et au décor 3D, reconstruit.
- **Toutes les écluses ouvertes** (décision d'ETDEL) : chaque bassin communique avec la mer et suit la marée de la zone ; à
  l'instructeur de jouer avec elle. Les bassins à flot à niveau entretenu de la 0.22.0 sont retirés ; les ouvrages restent dessinés.
- **Fonds des bassins** : plus de bassins en vert ni de « 3 » partout. Cotes lues sur la carte (Calais : Avant-Port et Bassin Henri
  Ravisse 9,0 m, Arrière-Port 7,2 m, Grand bassin 8,5 m ; Dunkerque : Bassin d'évolution 14,3 m, Darses…) ; à défaut, marquées ESTIME
  d'après la teinte de la carte ; un levé plus profond reste.
- **Balisage et épaves du SHOM** dans les ports (données ouvertes) : jusqu'à 7 fois plus de feux qu'OSM, caractères justes ; feux de
  brume sur la carte ; épaves et obstructions avec leur brassiage. Feu violet admis (feux de direction de Dunkerque).
- **Noms** des bassins, des quais et des ouvrages ; zones cotées (postes, souilles, zones d'évitage). **Textes de la carte du poste
  instructeur** par priorité, à plusieurs places : moins de chevauchements, encore serrés où les feux sont denses (Bassin de la Manche,
  jetée Est de Dunkerque).
- **Seine** : chenal à 6,3 m sur le tracé du SHOM (au Sud vers km 350-340, rive Nord du pont de Tancarville à Radicatel, milieu à
  Port-Jérôme et en amont). **Canal de Tancarville** corrigé.
- **Atelier** : `pytheas.outils.raster_shom` et `vectoriel_shom`, `ports_shom` ; la carte raster est facultative, tout ce qui en dérive
  reste dans `donnees/shom_extraits/`, jamais versionné. Aucune scène MSFS importée (`[decor] scenes_msfs`, faux par défaut).
- **Vue 3D des grandes zones** : plus de gel de plusieurs minutes au chargement (relief construit sur les terres simplifiées du message
  allégé, puis refait avec la carte complète) ; le relief attend la carte complète.
- Mentions : Shom, 2026, balisage (Licence Ouverte 2.0) ; ©Shom, épaves (CC BY-SA 4.0) ; ports relevés sur les cartes SHOM en raster.
  **Ne pas utiliser pour la navigation.**

## 0.22.0 — 03/11/2026 — J12 : environnement (marée, courants de marée, zones de l'instructeur, rafales, effet de berge)

- **Marée prédite** à la date et à l'heure de l'exercice sur les trois zones réelles (`calais`, `pas_de_calais`,
  `baie_de_seine`) : constantes harmoniques (43 ondes, ondes de petits fonds comprises) calculées par l'atelier sur une
  année d'observations des marégraphes REFMAR du SHOM (Calais, Dunkerque, Boulogne, Le Havre, Balise A, Honfleur,
  Fatouville, Ouistreham, Cherbourg, Brest) et du BODC (Douvres), validées sur une autre année ; hauteur par secteur
  interpolée entre les ports ; **propagation dans la Seine** en amont de Fatouville (Tancarville, Saint-Léonard,
  Aizier, Vatteville, Caudebec) par la méthode des concordances : retard et déformation de l'onde (montée courte,
  descente longue). Les sondes de la carte restent au zéro hydrographique local, la physique, le sondeur et la hauteur
  sous quille voient la vraie hauteur d'eau. Zone d'essai : marée fixe (nulle) par défaut, synthétique réglable
  (`[maree] modele = "synthetique"`). Un scénario qui écrit `maree_m` garde sa marée fixe.
- **Courants de marée** des atlas de courants 2D du SHOM (Licence Ouverte) : détroit et ports du Pas-de-Calais, baie
  de Seine et estuaire jusqu'à 0,48° E, repérés sur la pleine ou la basse mer du port de référence et sur le
  coefficient (marée de Brest) ; s'ajoutent au courant réglé. En amont de 0,48° E : aucun courant ouvert (nul).
- **Zones de vent, de courant, de visibilité et de rafales dessinées par l'instructeur** sur sa carte (souhait du
  26/10/2026), rangées dans le scénario (`[[environnement.zones]]`), réglables en préparation et en direct (rampe de
  60 s), journalisées et rejouées au bit près ; bordure de raccord réglable.
- **Rafales** : facteur de rafale réglable (rafale de 3 s sur vent moyen de 10 min ; 1,23 par défaut, mer ouverte),
  spectres NPD (longitudinal) et Kaimal (latéral), tirées de la graine de chaque navire : reproductibles au bit près ;
  l'anémomètre les mesure.
- **Effet de berge** (succion et moment d'écart de l'avant, Norrbin 1974) d'après le profil des fonds de part et
  d'autre du navire, marée comprise ; nul au bit près en eau libre.
- **Eau de la Seine** saumâtre puis douce (salinités publiées, équation d'état UNESCO) et enfoncement qui en découle ;
  **Lune calculée par le serveur** et publiée
  aux postes.
- **Poste instructeur** : champs façon Windy (courant, vent, marée ; flèches ou particules, valeur sous le curseur),
  courbes de marée des ports (PM, BM, coefficient), grandeurs locales et efforts par module de chaque navire, édition
  des zones, facteur de rafale ; vérité signalée, mentions de source, « ne pas utiliser pour la navigation ».
- **Vue 3D** : niveau de la mer qui suit la marée (décor, quais et défenses à la bonne hauteur relative), brume locale
  d'une zone, Lune du serveur.
- **Atelier** : `python -m pytheas.outils.construire_zone --zone <zone> --parties maree` (constantes, atlas, rapport de
  validation dans `paquet/maree/`).
- **Protocole** (ajouts compatibles, protocole 1) : messages `zones` (instructeur), `champs` et `marees` (serveur,
  demandés par `bonjour.champs`), `rafales`, `lune`, marée et visibilité locales dans `monde`.
- Une session enregistrée avant la 0.22.0 se rejoue telle qu'elle a été jouée (environnement uniforme, marée fixe).
- Scénarios d'exemple : `pas_de_calais_douvres_flot_ve` (arrivée à Douvres par le flot de vives-eaux),
  `baie_de_seine_montee_flot` (montée de la Seine au flot), `pas_de_calais_brume_detroit` (zone de brume dans le
  détroit).
- **Corrections de 0.21.0** : fonds de la Seine en amont du pont de Tancarville (remarque d'ETDEL : bancs découvrants
  faux au milieu du fleuve, chenal le long d'une berge, échouage en 40 s du scénario
  `baie_de_seine_montee_port_jerome`) : lit reconstruit par l'atelier (`[[atelier.lits_fleuve]]`) : chenal de 120 m à
  −6,3 m CMH sur l'axe du lit, talus de 1/20 et 3 m sous le ZH jusqu'aux berges (ESTIME, aucun levé ouvert) ; le contrôle
  de position au départ et au déplacement en pause emploie la marée du moment ; `--debut` agit sur tout l'exercice
  (marée, courants, soleil, Lune) et se rejoue ; capture de la carte de cabine : navire placé au départ du scénario (il
  était écrit en dur sur la terre, dans le script de capture : pas de défaut du simulateur).
- Ne pas utiliser pour la navigation.

- **Tableau des feux NL95** retiré du pupitre de navigation de l'exemple `exemple_pupitre_appareils` : feux et marques
  se règlent à l'onglet Feux du conning (choix d'ETDEL). Le rôle `nl95` reste disponible.
- **Scènes MSFS réelles** : le morceau JSON des glTF compilés, complété par des octets nuls, est maintenant lu
  (essayé sur les ponts de Normandie et de Tancarville, le château de Douvres et les landmarks du Havre, hors paquet).

## 0.21.0 — 03/11/2026 — J11c : zones Pas-de-Calais et baie de Seine, décor 3D réel

- **Zone `pas_de_calais`** (demande d'ETDEL du 03/11/2026) : de 10 milles au Nord de Dunkerque à 10 milles au Sud du
  cap Blanc-Nez, de Folkestone à la frontière belge (≈ 56 × 28 milles) : Dunkerque Est et Ouest, Gravelines, Calais,
  Douvres, Folkestone, bancs, dispositif de séparation du trafic du détroit, balisage et feux de l'extrait OpenSeaMap.
  La zone `calais` et ses scénarios restent tels quels.
- **Zone `baie_de_seine`** : de 10 milles au Nord d'Antifer à Deauville, et la Seine jusqu'au coude de Villequier
  (≈ 43 × 30 milles) : Antifer, Le Havre et Port 2000, Honfleur, Trouville-Deauville, l'estuaire, Tancarville et
  Port-Jérôme, où l'on va à quai.
- **Atelier de zones généralisé** : fonds de plusieurs MNT fusionnés par priorité (SHOM TANDEM, HOMONIM et Litto3D,
  EMODnet, altitudes de l'IGN) ; **plusieurs zéros hydrographiques** (sondes de la carte au ZH de chaque port,
  physique au ZH de référence de la zone, raccords dans zone.toml et dans le rapport du paquet) ; la Seine en amont du
  trait de côte en trous de la terre, chenal à la cote publiée (−6,3 m CMH) ; plans d'eau sans levé à une cote
  estimée ; extrait OpenStreetMap tiré des extraits régionaux de Geofabrik (`python -m pytheas.outils.osm_pbf`) quand
  l'API Overpass est saturée.
- **Plusieurs cellules S-57 par zone** (côtière, approches, ports ; généralisation selon l'échelle, SCAMIN) pour
  OpenCPN et le poste instructeur ; rendu de la carte marine du poste instructeur bien plus fluide (niveaux de détail,
  cellule la plus fine pour l'échelle).
- **Carte des cabines en tuiles** chargées autour du navire et dans la vue ; **décor 3D réel en tuiles** : relief et
  falaises (RGE ALTI de l'IGN, LiDAR de l'Environment Agency), orthophoto, bâtiments de la BD TOPO à leur hauteur,
  ponts de Normandie et de Tancarville, phares et amers, feux d'obstacle, lointain de toute la zone ; tuiles
  transmises par le réseau à la demande (fichiers secondaires du paquet, protocole 1 inchangé).
- **Scènes de Microsoft Flight Simulator** déposées par l'utilisateur dans `modeles_tiers/decor_msfs/` : chaîne
  d'import (décompression, modèles glTF et textures DDS, placement lu dans les fichiers de la scène, recalage,
  tuiles, retrait du décor généré en double) ; `python -m pytheas.outils.decor_msfs --zone <zone> --inventaire`.
- **Scénarios d'exemple** : appareillage de Calais pour Douvres, arrivée à Douvres, approche de Dunkerque (E-Flexer) ;
  KVLCC2 en approche d'Antifer, E-Flexer en approche du Havre, navire de 100 m montant la Seine vers Port-Jérôme et à
  quai à Port-Jérôme.
- **Répétiteur d'anémomètre à l'image du Furuno RD-33** (photo d'ETDEL du 03/11/2026), rôle `rd33` : cadran du vent
  apparent ou vrai (APP/TRUE) de 0 à 180° avec bâbord et tribord, ou de 0 à 360°, secteurs rouge et vert, direction du
  vent vrai, vitesses et angles en chiffres (DISP) ; BRILL (court : marche et gradation ; long : arrêt), menu réduit à
  l'échelle, la moyenne et l'unité ; boîtier sans étrier ; partage l'afficheur « anemometre ». Ajouté au pupitre de
  navigation de l'exemple `exemple_pupitre_appareils`.
- **Façade du FA-170 refaite d'après la photo d'ETDEL** : écran en haut, deux rangées de touches dessous, haut-parleur
  et pavé rond ; barre d'état claire ; fiche rapide d'une cible agrandie et encadrée.
- Marée fixe au niveau moyen du port principal de chaque zone en attendant la marée (J12). **Ne pas utiliser pour la
  navigation.**

## 0.20.0 — 03/11/2026 — J11b : instruments à l'image des appareils réels

- **Appareils de passerelle réels** (demande d'ETDEL du 02/11/2026), redessinés en vectoriel d'après leur description
  publique (façade, proportions, couleurs, touches, écran, typographie d'écran ; aucun logo, aucun marquage
  d'homologation, rien de recopié d'une notice), chacun dans une scène réutilisable, tactile, aussi sur Android :
  - **AIS Furuno FA-170** : traceur nord en haut (portées de 0,125 à 24 milles), liste des cibles, liste des cibles
    dangereuses, propre navire, alertes, fiche d'une cible ; **CPA et TCPA calculés par l'appareil sur les messages
    AIS reçus** (jamais sur la vérité) ; alerte de collision (seuils réglables), cible perdue, statut incohérent ;
    NAV STATUS ; **données de voyage** (destination, tirant d'eau, heure d'arrivée, personnes à bord) envoyées au
    serveur ;
  - **sondeur FE-700** : écho tracé de l'historique de la profondeur mesurée, modes NAV, DBS, HISTORY, OS DATA,
    portée, gain, AUTO, palettes, tirant (DRAFT), alarmes de petits fonds et de fond perdu (MUTE ALARM) ;
  - **afficheur à distance RD-50** : jusqu'à cinq écrans de une à quatre zones, numériques ou graphiques (vent vrai,
    théorique ou relatif avec moyenne, cap, barre et ordre de barre, giration, vitesses, fond, position, heure) ;
    plusieurs exemplaires réglés chacun sur une grandeur ;
  - **loch Doppler DS-80** : vitesse sur l'eau en chiffres à sept segments, distances totale et du voyage, moyenne,
    erreur de vitesse (« **.* ») ;
  - **GPS GP-170** : données de navigation, traceur de la trace, marques, homme à la mer (MOB), curseur ;
  - **pilote Sperry Marine NAVIPILOT 4000** : cap au bouton rotatif (au degré ou au dixième), préaffichage et
    ACCEPT, méthode de virage au taux ou au rayon, réglages de gouverne, source du cap, ligne du bas au choix, ALARM /
    OFF HDG, TAKE OVER ; sélecteur de barre HAND / AUTO ;
  - **automate de signaux sonores** (à la manière du Zöllner 10+SGA) : règles 34 et 35 présélectionnées, automatique
    à intervalle réglable, SOS, signal général d'alarme, sifflet tenu ;
  - **tableau des feux** (à la manière du Glamox / Aqua Signal NL95) : navire vu de dessus, feux au toucher, groupes
    d'allumage, ALL OFF.
  Gradation jour, crépuscule, nuit (fonds noirs et caractères rouges ou ambrés de nuit) et luminosité ; alarmes de
  l'appareil (voyant, buzzer, acquittement partagé par toutes les fenêtres du navire) ; appareil éteint ou hors
  service : écran noir (interrupteur branché sur l'afficheur de l'instrument). Ce que Pytheas ne simule pas n'apparaît
  pas ; liste dans la note du jalon.
- **Intégration** : chaque appareil est un onglet (rôle de fenêtre `fa170`, `fe700`, `rd50`, `ds80`, `gp170`,
  `navipilot`, `zoellner`, `nl95`) au choix du configurateur et de l'écran d'accueil, à côté des instruments
  OpenBridge, qui restent ; rôle `mosaique` : les appareils côte à côte sur un écran (pupitre) ; configuration
  d'exemple `exemple_pupitre_appareils`. Configurations enregistrées inchangées.
- **Pilote** (serveur) : méthode de virage au rayon (taux = vitesse / rayon), en plus du taux limite ; état et rejeu
  des sessions antérieures inchangés au bit près.
- **Protocole 1, ajouts compatibles** : rôles des appareils et `mosaique` ; message `ais` : `destination`, `tirant`,
  `eta`, `personnes` (message AIS 5 réémis à leur changement) ; message `pilote` et `etat_pilote` : `methode`,
  `rayon` ; codes d'alarme `sondeur:fond_perdu`, `ais:cpa`, `ais:perdue`, `ais:statut`.

## 0.19.0 — 03/11/2026 — J11 : Calais schématique, atelier de zones, cartes S-57 au poste instructeur

- **Atelier de zones, première version** : `python -m pytheas.outils.construire_zone --zone calais` construit le
  paquet de la zone (`bibliotheque/zones/<zone>/paquet/`, jamais versionné) depuis des sources téléchargées une fois et
  figées dans `donnees/telechargements/<source>/` (chacune avec son `source.toml` : titre, lien, licence, date, taille,
  empreinte SHA-256, vérifiée à chaque construction) : grille des fonds au zéro hydrographique (MNT rééchantillonné
  dans le plan de calcul de la zone), éléments de la zone tirés de l'extrait OpenStreetMap / OpenSeaMap (terres à
  bassins enclos, jetées et appontements, bâtiments, balisage, feux et secteurs, amers, objets de la carte), cellule
  S-57 et fragment d'OpenCPN, rendu S-57 du poste instructeur, carte complète des cabines et décor 3D (le même
  extrait : carte et décor coïncident), rapport (ce qui a été tiré, valeurs ESTIME, ce qui manque) et empreinte ;
  reconstruction partielle par parties (physique, carte). `--zone essai` : carte S-57 de la zone d'essai.
- **Calais schématique** (zone `calais`) : ancien port et Calais Port 2015 (digue et nouveau bassin), chenal d'accès
  balisé CA1 à CA6, Ridens et approches jusqu'aux bouées RCW, RCA, RCE, Dyck et DKA ; fonds du MNT TANDEM du SHOM
  (20 m, plus basses mers astronomiques ramenées au zéro hydrographique par les RAM : PBMA = 0,19 m) ; nouveau bassin
  porté à la cote de projet publiée (9 m, dossier du débat public de 2009 : le MNT précède les travaux) ; marée fixe au
  niveau moyen de Calais (4,03 m, RAM 2025), réglable par la zone ou le scénario (`[environnement] maree_m`) ;
  ce qui manque dans les données ouvertes est listé, rien n'est reconstitué de mémoire ; mention « ne pas utiliser
  pour la navigation » sur la carte, au poste instructeur et dans les cabines.
- **Cartes S-57 au poste instructeur** (demande d'ETDEL du 02/11/2026) : lecteur S-57 complet en Python (ISO 8211,
  topologie chaîne-nœud, catalogue d'objets) ; rendu dans l'esprit S-52 en fond de la carte, sous les navires et les
  routes des PNJ : zones de profondeur en quatre teintes (faible, sécurité, grande), estran, terre, bâtiments,
  ouvrages, isobathes (isobathe de sécurité renforcée), trait de côte, sondes en chiffres fins, balisage par forme et
  couleurs, feux (éclat, secteurs, caractère abrégé), amers, postes à quai, limites réglementaires en tirets ; palettes
  jour, crépuscule, nuit ; canevas de latitudes et longitudes ; traits fins antialiasés ; profondeur de sécurité
  réglable ; carte simple d'avant au choix. Toute ENC ouverte posée dans `donnees/cartes/` s'ajoute (par l'atelier).
- **Protocole 1, ajouts compatibles** : `zone.maree`, `zone.paquet` (empreinte, dossier, fichiers publiés),
  `terres[].trous` et `triangles`, `balises[].forme` et `couleurs` ; messages `fichier` (demande) et
  `fichier_morceau` (morceaux base64 de 45 000 octets) : un poste d'un autre PC reçoit la carte complète et les cartes
  S-57 du serveur et les garde en cache ; message « zone » allégé pour les zones réelles.
- **Scénarios d'exemple** : `calais_approche_eflexer` (E-Flexer à 12 nœuds dans le chenal d'accès),
  `calais_ferry_a_quai` (E-Flexer au poste 10, prêt à appareiller).
- Physique : hauteur d'eau = cote + marée ; ouvrages minces (appontements) au contact par leur contour ; zone d'essai
  identique au bit près.

## 0.18.0 — 03/11/2026 — J10 : navires PNJ à trajectoires, navire de pêche, livrées, chaîne d'import des modèles 3D

- **PNJ au poste instructeur** (navires sans cabine), en préparation **et en direct** (question 132) : page « PNJ et
  routes » du panneau de droite ; ajout (KVLCC2, ferry de 100 m, E-Flexer, chalutier de 16 m ; livrée au choix ou
  « Au hasard » ; cap, vitesse ; position d'un clic sur la carte), retrait ; en direct, le PNJ entre au monde au pas
  suivant (en pause : visible aussitôt), journalisé et rejoué au bit près.
- **Routes** : points tournants posés, déplacés et supprimés sur la carte ; vitesse par segment ; chronologie (départ à
  une heure d'exercice, attente à un point, changement de vitesse à un point) ; rayon ou angle de barre de giration au
  point tournant (automatique sinon) ; fin de route : stopper, boucler, disparaître, mouiller (J14 : stoppe en
  attendant) ; route modifiable en direct, « Sans route » (le PNJ garde cap et vitesse) ; carte : routes de tous les
  PNJ, points numérotés, point visé, phase (attend le départ, vers le point n, attend au point n, fin de route).
- **PNJ cinématiques** (décision d'ETDEL, allègement du processeur ; `pytheas/serveur/trafic/cinematique.py`,
  fonctions pures, rejouées au bit près) : vitesse fond donnée, route suivie en segments et arcs de cercle tangents
  (rayon fonction de la vitesse et de la taille), accélérations et décélérations douces, arrêt au point ; ni barre,
  ni hélice, ni modèle de manœuvre, ni vent ni courant sur la trajectoire ; roulis, tangage et pilonnement
  illustratifs, pseudo-aléatoires, selon la force du vent et l'état de la mer ; objet du monde : position et cap
  publiés, vus en 3D et par l'AIS des cabines, figés par un abordage ou un échouage comme les autres navires.
  ≈ 90 µs par pas et par PNJ au lieu de 540 à 800 µs ; un PNJ se pose en quelques millisecondes (8,9 s pour un
  E-Flexer physique). Banc géométrique des quatre navires (note `docs/recherches/j10_pnj.md`).
- **Feux et marques des PNJ** tenus par le serveur (RIPAM, règle simple) : feux de route du coucher au lever du soleil
  (heure d'éclairage) et par visibilité réduite (moins de 2 milles, ESTIME) ; échoué : deux rouges et feux de
  mouillage, trois boules ; figé par un autre contact : non maître de sa manœuvre, deux rouges, deux boules ; navire
  de pêche : feux de pêche (vert sur blanc), de côté et de poupe, deux cônes pointes réunies.
- **Navire de pêche** `peche_chalutier` (chalutier coquillier de 16 m de la Manche, d'après le *Mère du Christ II* et
  le *Télémaque* ; modèle de manœuvre estimé par les formules de Kijima, Holtrop et Mennen calé sur 9,5 nœuds) :
  jouable en cabine et en PNJ ; banc (giration, zig-zags, arrêt, marche arrière), fiche PDF, scénario
  `essai_peche_libre`, modèle 3D généré (coque à étrave inversée, timonerie, mât, portique, treuils, panneaux),
  cinq livrées ; feux d'un navire de moins de 50 m et feux de pêche (règle 26) au tableau des feux (« Pêche »), AIS
  type 30.
- **Livrées nommées** (« feuilles de style ») : cinq par modèle, inventées et sobres, sans nom ni logo ; choisies par
  l'instructeur ou tirées au hasard (tirage déterministe : deux PNJ d'un même modèle ne se ressemblent pas tant qu'il
  en reste) ; publiées au protocole (`navires[].livree`, `apparence.livrees`).
- **Carte du poste instructeur plus fine** (remarque d'ETDEL) : tous les traits antialiasés, 1 à 1,5 px, 1,75 px pour
  l'élément choisi, largeur fixe quel que soit le zoom ; quadrillage et échelle calés sur les pixels ; la cabine
  (ECDIS provisoire, mini-carte) en profite.
- **Configurateur** : chaque écran debout (contre un mur) ou **à plat sur le pupitre** (tablette, écran tactile
  couché), dessiné à plat sur le plan, enregistré dans la configuration ; un écran de vue reste debout (refusé à plat :
  une vue extérieure ne se regarde pas sur un écran couché).
- **Chaîne d'import des modèles 3D téléchargés** (rien n'est téléchargé : liste de proposition dans les questions) :
  `python -m pytheas.outils.importer_modele <navire>` (glTF, glb, Collada, kmz ; nettoyage des objets parasites,
  mise à l'échelle sur L_OA et B, orientation, flottaison, réduction et niveaux de détail, points des feux et des
  marques, **passerelle remplacée par celle de Phileas** pour les navires pilotables) ; dossier `modeles_tiers/` hors
  dépôt avec `source.toml` ; Phileas Vue prend le modèle tiers s'il est installé (menu « Réglages », « Modèles 3D
  téléchargés » ; `--modeles-tiers`), nos modèles générés restent le secours ; exporteur glb et `.pck`
  (`phileas/outils/exporter_navire.gd`). Chaîne essayée de bout en bout sur nos propres modèles exportés puis
  réimportés comme modèles tiers.
- **Protocole** (ajouts compatibles, PROTOCOLE reste 1) : messages `pnj` et `route` de l'instructeur ; objet route ;
  `preparation.navires[].livree` et `.route` ; `salle.routes` ; `salle.bibliotheque.navires[].livrees` ;
  `navires[].livree`, `apparence.livrees` ; `etat.navires[].route`, `tangage` et `pilonnement` (PNJ, aussi dans
  `monde`) ; `pose` des places du configurateur ; **découpage des datagrammes** `etat` et `monde` trop grands
  (`partie`, `parties`, question 148 : plus de limite au nombre de navires), réunis par Phileas ; journal des ordres :
  genres `pnj` et `route`, rejoués. Une session antérieure se rejoue avec ses PNJ physiques.
- Scénarios : `[[navires]] livree` et `[navires.route]` (points en WGS84) ; scénarios d'essai `essai_pnj` (E-Flexer et
  trois PNJ) et `essai_peche_libre`. Serveur `--debut` : les feux des PNJ suivent la date donnée.

## 0.17.0 — 30/10/2026 — J9b : cabine dessinée, panoramique, configurations enregistrées, Android

- **Écrans de cabine et configurateur** (idée d'ETDEL) : on lance Phileas Vue ou Phileas Instruments sur chaque
  écran de la cabine (« Écran de cabine » à l'écran d'accueil, ou `--configuration --ecran N`) ; chaque fenêtre se met
  en plein écran sur son écran, s'annonce au serveur et affiche en très grand le **numéro** qu'il lui donne, avec le
  nom du PC, l'écran et la résolution. Identité stable d'une séance à l'autre : nom du PC, numéro d'écran de Windows,
  résolution (et un identifiant d'appareil tiré au premier lancement pour deux PC du même nom) ; jamais l'adresse
  IP. Au poste instructeur, onglet **Cabines** : liste des écrans par cabine et par PC et des **écrans non
  attribués** ; **plan de la cabine vu de dessus** (œil de l'officier, chaque écran glissé, orienté, à sa distance,
  sa taille et sa hauteur) ; nom lisible de chaque place ; rôles : vue 3D ou vue + conning, ou **onglets au choix** ;
  instruments en service ; un clic sur un écran du plan fait **clignoter son numéro** sur le vrai écran ; bascule
  d'un écran, d'une cabine ou de tous en **simulation** (chaque fenêtre prend sa place d'elle-même, sans relance) ou
  en configuration — rien n'est automatique, sauf qu'un écran inconnu attend dans les non attribués. Écran absent :
  place grisée « absent » ; remplacement (un écran posé sur la place d'un autre en reprend les réglages) ; retrait ;
  lancement jamais bloqué, avertissement par cabine (« Cabine 1 : 1 écran absent : vue gauche »), en rouge si la
  cabine n'a aucun écran de conduite ; un PC rallumé reprend aussitôt sa place ; un poste aux commandes qui se
  déconnecte laisse la commande vacante (règle de J9a).
- **Exemples fournis** (`bibliotheque/cabines`, à charger au configurateur puis y glisser les écrans) : un écran (vue +
  conning), deux écrans (vue avec bande d'instruments à gauche, ECDIS à droite), poste de bureau (trois vues en haut ;
  ECDIS, conduite, radar dessous), matériel d'ETDEL (gros PC à deux vues, PC tactile, petit PC, tablette, téléphones).
- **Configurations enregistrées sur le serveur** par cabine et type de navire (ferry, pétrolier…) : nommées,
  chargées, renommées, supprimées, exportées et importées (archives zip dans `enregistrements/cabines/archives`) ;
  la disposition en vigueur est gardée : à la séance suivante, chaque écran reconnu reprend sa place.
- **Vue panoramique** : l'azimut et le champ de chaque écran de vue se **déduisent de sa place** par rapport à l'œil
  (projection décentrée exacte, calculée par le serveur) : image continue d'un écran à l'autre, écrans de tailles
  différentes compris ; regards liés (point de vue, orientation, jumelles changent ensemble, sur un ou plusieurs PC,
  pilotés par l'onglet Vue dont l'arc couvre l'ensemble des écrans) ; plusieurs écrans de vue dans une même fenêtre
  Phileas Vue si on le veut (`--panorama`, un seul monde 3D). Images par seconde sur le PC de développement (RTX
  3050, fenêtres 1 600 × 900, synchronisation coupée) : 3 vues en un processus 338 i/s en compatibilité, 198 en
  standard ; 3 processus séparés 260 et 113 à 150 chacun. Points de vue au bordé des plages vérifiés en panoramique.
- **Onglets libres** (demande d'ETDEL) : le conning n'impose plus tous les onglets ; rôle **Conduite** (instruments
  de conduite et commandes, avec la prise de commande) et chaque fenêtre choisit ses onglets parmi tous (conduite,
  pilote, sondeur, GPS, gyro, compas, loch, anémomètre, clinomètre, AIS, feux, signaux, vue, mouillage, amarrage) :
  cases à cocher de l'écran d'accueil, `--role conduite,pilote,sondeur`, configurateur ; « Conning complet » (et
  `--role conning`) garde tous les onglets.
- **Commandes redessinées dans le langage d'OpenBridge** (Web Components v1.0.1, Apache-2.0 ; palette nuit), comme
  les instruments en J9a : leviers de transmetteur et de pas (réel en remplissage, ordre en poignée), échelle AV / Stop
  / AR, cadrans de barre et des safrans, SYNCHRO, levier commun et boutons des propulseurs d'étrave, DRAPEAU,
  MANŒUVRE / COMBINÉ, manomètre de l'air de lancement du KVLCC2, pavé du pilote ; dans l'onglet Conduite, la bande de
  la vue + conning, le pupitre Tab de la tout-en-un et l'onglet Pilote ; mêmes ordres et mêmes droits ; tactiles
  (cibles de 40 px, glisser sur les leviers et les cadrans).
- **Android : Phileas Instruments seulement** (jamais la vue 3D) : préréglage d'export « Phileas Android »
  (`fr.etdel.phileas.instruments`, arm64-v8a, rendu Compatibility, écran toujours allumé, portrait et paysage) ;
  étape facultative de `construire.ps1` (APK dans `dist\Phileas-Android`, sautée sans JDK ni SDK, `-SansAndroid`) ;
  interface tactile des onglets en portrait et en paysage (barre défilable à cibles de 48 dp, onglets empilés sur
  téléphone) ; notice `installation/NOTICE_ANDROID.md`.
- **Déploiement** : notice des cabines (README, `LISEZMOI` de Phileas : copie du dossier, pare-feu en réseau privé,
  adresse du serveur affichée au poste instructeur, attente et reconnexion automatiques) et modèle
  `ecran_cabine.bat` (une fenêtre par écran du PC ; démarrage automatique proposé, pas installé).
- **Échanges entre fenêtres routés par le serveur et journalisés** ; mesure de la charge du serveur
  (`python -m pytheas.outils.mesure_charge`, PC de développement i7-14700K) : 2 cabines × 5 fenêtres, 146 Ko/s émis,
  thread réseau 3 % d'un cœur, accusés des ordres en 1,2 ms en moyenne ; 4 × 5 fenêtres, 256 Ko/s, 2,4 %.
- Protocole 1, ajouts compatibles : messages `ecran`, `affectation`, `configurateur`, `cabines` ; rôles `conduite`,
  `mouillage`, `amarrage`, `ecran` ; `bonjour.vue_liee`. Un Phileas 0.17.0 ne s'annonce pas à un serveur antérieur.

## 0.16.0 — 30/10/2026 — J9a : instruments et commandes séparés de la vue

- **Deux flux du serveur, deux applications** (idée d'ETDEL). Le serveur n'envoie à une fenêtre que ce que voit ou
  mesure son poste : les vues reçoivent le « monde » (pose de tous les navires, mer, météo visible, éclairage) ; les
  fenêtres d'instruments et de commande reçoivent l'état des commandes et les alarmes de leur navire, et les
  **mesures des seuls instruments en service en NMEA 0183, au format IEC 61162-450** — jamais la vérité. Le poste
  instructeur et la fenêtre tout-en-un (outil d'essai, signalé) gardent la vérité ; `--labo` la donne à toutes les
  fenêtres. **Phileas Vue** (`Phileas-Vue.exe` : vue 3D en plein écran, sans clavier ni souris nécessaires, lançable
  plusieurs fois ; rôle **vue + conning** sur un seul écran : vue en haut, bande d'instruments en bas) et **Phileas
  Instruments** (`Phileas-Instruments.exe` : conning, onglets, instruments, ECDIS provisoire ; sans 3D, base de
  l'Android de J9b), exportés du même projet. Trafic mesuré par fenêtre (10 Hz) : 13 Ko/s (1 navire) à 50 Ko/s
  (6 navires) de vérité avant ; après, monde 4 à 13 Ko/s, instruments 8 Ko/s et NMEA 3 à 3,5 Ko/s ; au-delà de six
  navires la vérité ne tient plus dans un datagramme, le monde en porte encore 24 (45 Ko/s).
- **Identité des fenêtres** : PC (`--poste`) et rang sur ce PC (`--numero`) annoncés au bonjour ; le poste instructeur
  liste les fenêtres par cabine et par PC.
- **NMEA et OpenCPN** : capteurs du serveur (GPS, gyrocompas, compas magnétique, loch Doppler, sondeur, anémomètre,
  clinomètre, barre) et phrases GGA, RMC, VTG, ZDA, HDT, ROT, HDG, VBW, DPT, DBT, MWV, MWD, RSA, XDR ; AIS : la cabine
  règle seulement son transpondeur (en service, statut de navigation) ; en service, le serveur diffuse ses messages 1
  et 5 (VDM aux autres cabines, VDO à la sienne). Sortie NMEA de chaque cabine vers son adresse (`[nmea]` de
  `config_locale.toml`, port 10110 + n − 1, 450 ou brut, multidiffusion possible) pour **OpenCPN 5.14.2**, ECDIS
  provisoire, vérifié sur le PC de développement ; cartes vectorielles **S-57** de la zone d'essai produites par nous
  (`python -m pytheas.outils.carte_s57 --zone essai` : encodeur ISO 8211 maison, GDAL n'étant pas installé) ;
  configuration (`python -m pytheas.outils.opencpn`) et notice `installation/NOTICE_OPENCPN.md`.
- **Instruments en service** (« on joue le vrai ») : la cabine ne voit une grandeur que par un instrument en service
  (pas de position sans GPS, pas de sonde sans sondeur, pas de vent sans anémomètre ; le courant ne se mesure pas) ;
  liste réglée par l'instructeur au chargement (tous par défaut) ; indicateur vent/courant et positions de vérité
  retirés des cabines. **Interrupteur marche/arrêt** de chaque afficheur (éteint : écran noir, pas d'alarme ; le
  capteur mesure toujours). Nouveaux instruments **dans le langage d'OpenBridge** (Web Components v1.0.1,
  Apache-2.0 ; thème nuit, tactile) : GPS, gyrocompas avec l'arc de giration au-dessus du navire, compas magnétique
  (déclinaison de la zone, déviation propre au navire, ESTIME), loch Doppler (vitesses longitudinale et transversales
  avant et arrière), anémomètre (vent apparent mesuré, vent vrai calculé comme à bord), clinomètre (assiette, gîte),
  transpondeur AIS ; conning et onglets existants harmonisés.
- **Poste aux commandes** : un seul par navire ; bouton **COMMANDE** (éclairé sur le poste aux commandes), transfert
  direct ; les autres fenêtres sont spectatrices (ordres et pilote refusés ; feux, signaux et instruments permis) ;
  poste fermé : commande vacante ; journalisé.
- **Déroulé de l'exercice en quatre temps** : chargement (temps figé, conditions initiales) ; **Lancer** ouvre
  l'exercice en pause, temps pas encore déclenché : les cabines règlent instruments et commandes, qui prennent effet
  au **Déclencher** ; en direct, météo à chaud, pause et reprise. Un réglage d'environnement avant le déclenchement est
  une condition initiale (sans rampe).
- **Deux horloges** (ETDEL) : temps de l'exercice (journal, rejeu, machines, heure UTC du GPS) et **heure
  d'éclairage**, que l'instructeur change à tout moment (fondu de quelques secondes dans les vues, défaut 5 s ESTIME),
  sans effet sur la physique ; journalisée et rejouée.
- **Pilote automatique** : cap seulement (plus de repère de route fond) ; cap à suivre **au dixième de degré**
  (« 095,3° », pavé avec virgule, boutons ±0,1) ; **source du cap gyro ou compas magnétique** ; **loi revue**
  (consigne qui part du cap et du taux mesurés, intégrale suspendue tant que l'écart ne se résorbe pas, réglage borné à
  basse vitesse) : la session d'ETDEL du 29/10 rejouée au banc passe de 8,1° de dépassement et 2° d'écart résiduel à
  0,01° et ±0,5° tenu dès la fin du virage ; ferries tenus à ±0,5° en moins de 2 min avec et sans vent de 30 nœuds ;
  KVLCC2 : dépassement < 2° mais retour lent (écarts consignés). Les sessions antérieures se rejouent avec l'ancienne
  loi.
- Protocole 1, ajouts compatibles : messages `commande`, `afficheur`, `ais`, `eclairage`, datagrammes `monde` et
  `instruments`, datagrammes NMEA, champs d'identité, de déclenchement et d'éclairage (PROTOCOLE_RESEAU.md) ; trames
  d'exemple et lecteurs Python et GDScript à jour.
- **Fenêtre vue + conning** : bande d'instruments lisible, d'une seule rangée sur toute la largeur (gyro, giration, vitesses, machines, leviers, safrans, propulseurs, prise de commande), onglets en une rangée compacte ; hauteur réglable.

## 0.15.2 — 29/10/2026 — Pause et relance, déplacement en pause, propulseurs, bandeau, acquittement, milles

- **Correction : cabines restées « en pause » après une relance.** Après Pause, Arrêter puis Lancer, les fenêtres
  Phileas (et le poste instructeur, resté « EN PAUSE », bouton « Reprendre ») écartaient tous les états du nouvel
  exercice, dont le pas repart de 0, tant qu'il n'avait pas rejoint celui de l'arrêt : bandeau « Aucun état depuis
  N s (UDP bloqué ?) », badge PAUSE. L'état publié porte maintenant le numéro de l'exercice servi (`etat.exercice`) ;
  un état d'un exercice plus récent est accepté quel que soit son pas. Pas de badge PAUSE en préparation.
- **Déplacer un navire pendant la pause** (poste instructeur, panneau « Déplacer un navire ») : n'importe quel navire,
  navire de cabine et navire figé compris ; clic sur la carte pour la nouvelle position, cap réglable (celui du navire
  par défaut), vitesse 0 nœud par défaut (réglable jusqu'à 30), « Appliquer sur place » pour le cap et la vitesse
  seuls. Les ordres de la cabine ne changent pas ; un navire figé est libéré (ordres remis à zéro, comme « Libérer »).
  Refusé hors pause, à terre, échoué ou hors de la zone ; journalisé et rejoué au bit près ; les cabines voient le
  navire déplacé aussitôt. En préparation, le clic place le navire comme avant.
- **Propulseurs d'étrave de l'E-Flexer et mode manœuvre** (ETDEL : « le mode manœuvre ne doit pas allumer les
  propulseurs ; il doit permettre de les allumer ») : au départ d'un exercice, aucun propulseur en service (boutons
  lumineux sombres) ; en mode manœuvre, l'élève les met en service un par un ; hors du mode manœuvre, la mise en
  service est refusée par le serveur (boutons sombres et sans effet) ; repasser en mode combiné les déclenche (sortis
  du service, poussée à zéro) et ils restent arrêtés au retour en manœuvre jusqu'à leur remise en service. Un scénario
  ne peut plus donner d'ordre de propulseur au départ à un tel navire. Ferry de 100 m et KVLCC2 inchangés. Banc et
  fiches : l'évitage aux propulseurs de l'E-Flexer se fait en mode manœuvre, propulseurs mis en service au début de
  l'essai (mêmes résultats). Rejeu au bit près : une session antérieure à la 0.15.2 se rejoue sans cette règle (d'après
  la version notée dans la session, comme les règles de la 0.13.2 et de la 0.15.1).
- **Bandeau du haut qui tient dans la fenêtre** (poste instructeur et cabines, de 1 280 à 1 920 px logiques, dans tous
  les états : en pause, navire figé, adresses des cabines, retard, réception interrompue) : boutons et heure toujours
  entiers ; l'adresse des cabines, l'état de l'exercice ou du navire figé, la connexion, le retard et la réception
  prennent la largeur de leur texte tant qu'il y a la place, coupés sinon (texte entier en infobulle) ; espacements
  un peu réduits. À 1 600 px et 125 % (1 280 px logiques), en pause ou navire figé, plus rien n'est coupé.
- **Acquittement des alarmes partagé** (ETDEL : « l'alarme acquittée sur une fenêtre devrait l'être sur toutes les
  fenêtres et stopper le buzzer ») : l'acquittement est tenu par le serveur, par navire et par alarme ; le bouton
  ACQUITTER d'une fenêtre (onglets Conduite, Sondeur, Pilote auto) coupe le buzzer et le clignotement de l'onglet dans
  toutes les fenêtres du navire (titre éclairé fixe tant que l'alarme dure) ; une alarme qui cesse puis revient est à
  acquitter de nouveau ; une fenêtre qui arrive reçoit les acquittements déjà faits. Journalisé et rejoué. Essai avec
  deux vraies fenêtres sur le même navire (appui sur le bouton dans l'une, buzzer arrêté dans les deux).
- **Plus d'encablures** (décision d'ETDEL : « on reste en mille et décimales de mille ») : échelle graphique et
  quadrillage de la carte (0,01 à 0,5 M, puis 1 à 10 M), relèvement-distance (« 0,46 M »), zone masquée des fiches
  (« 1 135 m (0,61 M) ») ; les mètres restent pour le tirant d'eau, la sonde et la distance au quai.
- Protocole (ajouts compatibles) : `etat.exercice`, message `deplacer` de l'instructeur ; messages `acquitter` (cabine)
  et `etat_acquittements` (serveur) ; refus d'une mise en service des propulseurs hors du mode requis.

## 0.15.1 — 29/10/2026 — Retouches de J7 et J8

- **Ferry classe E-Flexer refait d'après la classe réelle** (profils, vues de trois quarts et de dessus) : étrave
  droite inclinée sans tonture avant, pont d'amarrage avant plat enfermé par le bordé, superstructures affleurant le
  bordé, niche des embarcations sur deux ponts, courbe arrière en gradins, cheminée longue et basse à deux groupes de
  trois tuyaux, mât radar en treillis ; **ailerons fermés et couverts**, vitrés presque jusqu'au sol, avec une petite
  fenêtre au plancher ; livrée à bandes ondulées bleues et vertes dessinée pour l'occasion (sans copier un tracé
  réel), cheminée rouge et bleue, toit bleu ; salissures légères sur les trois navires.
- **Noms et logos retirés** : plus aucun nom de navire, port d'attache, nom de compagnie, logo ni texte sur les
  modèles ; seules les couleurs restent (`[apparence]` de navire.toml) ; livrées nommées préparées pour les navires
  non joués (J10).
- **Cohérence des modèles 3D** revue pièce par pièce (essai de contact de toutes les pièces) : montants de la
  timonerie posés sur l'allège jusqu'au linteau, allège continue, lanternes d'une seule pièce, supports d'ailerons du
  ferry de 100 m jusqu'à la structure, mâts, grues, bossoirs, tuyautages et passerelle du KVLCC2 raccordés ; même
  vitrage pour le modèle et la timonerie meublée ; pavois des plages à 1,2 m.
- **Marques de jour** en 3D (boule, losange, cylindre, cônes ; dimensions de l'annexe I du RIPAM), hissées à une
  drisse de la mâture avant d'après l'état publié.
- **Eau** : mer du vent par spectre (JONSWAP limité par le fetch, hauteur de la table de Beaufort de l'OMM), océan
  FFT aux niveaux standard et élevé (extension libre GodotOceanWaves, MIT), vagues de Gerstner du même spectre en
  compatibilité, avec des moutons épars et des traînées fines ; effet du courant (vent contre courant : mer plus
  courte et plus creuse) ; abri des bassins et des jetées ; moutons dosés d'après Monahan, traînées d'écume dans le
  lit du vent à partir de la force 7 ; mer aplanie dans les coques (pas encore de mouvements du navire) ; remous des
  hélices d'après les régimes publiés. Correction : la mer prenait le fetch de l'origine de la zone avant de
  connaître la position du navire (mer trop faible au départ par vent de terre).
- **Temps** : couleur du ciel, de la lumière et de la mer selon la couverture nuageuse et la pluie (ciel couvert gris,
  lumière diffuse, mer grise) ; **pluie** dans la scène, inclinée par le vent apparent, rien sur les vitres.
- **Conning en synoptique** : boutons lumineux (éclairés en service, sombres coupés, sans mot d'état), titres d'un ou
  deux mots, aucun texte d'aide ; rangée de voyants de la Conduite supprimée, pause au bandeau ; une alarme fait
  clignoter le titre de son onglet et sonner un buzzer jusqu'à l'acquittement ; compas sans route fond (route fond
  au bloc des vitesses).
- **Onglet Feux** refait : navire vu de dessus avec chaque feu et son secteur, mât de signalisation, boutons
  lumineux qui suivent l'état publié, programmes qui hissent aussi les marques de jour ; composition des **marques
  de jour** (publiées, journalisées et rejouées).
- **Pilote automatique** de base (onglet Pilote auto, rôle de fenêtre `pilote`) : modes MANUEL et CAP, cap à suivre
  (±1, ±10, ENTRÉE), changement de cap au plus court à taux de giration limité, alarme d'écart de cap, réglages de
  gouverne ; tout ordre de barre reprend la main.
- **Propulseurs d'étrave au choix** : un bouton lumineux par propulseur sur un plan de l'avant (pupitre, onglet
  Conduite, panneau de la tout-en-un), ordre commun ; la touche N passe à la combinaison suivante. **E-Flexer** : les
  propulseurs n'ont de puissance qu'en mode manœuvre (générateurs attelés, observation ETDEL) ; en mode combiné leur
  poussée retombe à zéro, boutons et levier grisés ; les sessions antérieures se rejouent sans cette règle.
- **Safrans couplés ou découplés** (SYNCHRO) sur les navires à deux safrans commandés séparément ; couplés par
  défaut, réglage gardé par fenêtre.
- **Sondeur** refait : profondeur à l'avant et à l'arrière (deux transducteurs), sous la quille ou sous la surface
  (tirants d'eau mesurés), un seul seuil d'alarme avec acquittement, alimentation.
- **ECDIS provisoire** : la fenêtre ECDIS montre la carte 2D du navire propre seul (position, vecteur, prédicteur,
  fonds, balisage), le panneau de manœuvre et un répétiteur d'anémomètre ; ni autres navires, ni courant, ni ordres.
- **Points de vue au bordé** des plages de manœuvre avant et arrière, bâbord et tribord (homme contre le pavois qui se
  penche : bordé, eau le long du bord, quai et défenses) ; plan des points de vue en schéma élargi.
- **Onglet Vue** : cercle à 360° autour du navire avec un arc épais qui montre le champ réellement vu (plus étroit aux
  jumelles), qu'on fait glisser au doigt ou à la souris (plus finement en s'éloignant du centre, molette ±1°) ; il
  suit aussi la vue changée dans la fenêtre vue 3D, qui publie désormais son point de vue.
- **Jumelles à mire** : réticule gradué en millièmes (estimer distances et hauteurs) et relèvement gyro de l'axe de
  visée au dixième de degré (cap du gyro plus azimut du regard).
- **Réglages dans la cabine** : bouton Réglages du bandeau (tout-en-un, vue 3D) pour le niveau de rendu, gardé ; un
  changement de moteur relance la fenêtre d'elle-même au même rôle et sur le même navire.
- **Poste instructeur** : nuages et pluie réglés avec le vent, le courant et la visibilité (préparation et à chaud,
  rampe de 60 s, scénarios), sans effet physique ; adresse du serveur pour les cabines affichée au bandeau
  (« Cabines : 192.168.x.y — port 47300 ») ; le lanceur écoute sur toutes les interfaces (`--ecoute 127.0.0.1` pour
  rester local) et prévient pour le pare-feu de Windows.
- **Thème sombre seul** dans le conning ; **vue 3D sans pupitre** (Tab sans effet dans une fenêtre vue 3D).
- Protocole 1, ajouts compatibles : messages `marques` et `pilote`, `etat_pilote`, `etat.navires[].marques`, `nuages`
  et `pluie` des réglages d'environnement, commande `propulseurs_choisis` et `etat.navires[].choisis`,
  `etat.navires[].sondes`, `navires[].tirants`, `passerelle.plage_*.borde`, `bienvenue.reseau` ; budgets de trame portés à 1 280 octets
  par navire et 400 octets d'en-tête.

## 0.15.0 — 29/10/2026 — J8 : navires réalistes et vue 3D améliorée

- **Navires réalistes**, générés par le code à l'échelle de leur description (aucun modèle tiers, aucune texture
  versionnée) : coque paramétrique à formes réelles (étrave, bulbe, bouchain, voûte ou tableau, tonture, gaillard et
  dunette), superstructures à fenêtres, timonerie et ailerons aux cotes de navire.toml, cheminée, mâts, embarcations,
  radeaux, grues, tuyautages et apparaux ; niveaux de détail selon la distance. **Ferry classe E-Flexer** (ponts à
  salons et garage arrière fermé, timonerie à l'avant, cheminée à l'arrière), **pétrolier KVLCC2** d'après un VLCC
  (pont vert à tuyautages et manifold, château de sept niveaux, mât avant), **ferry de 100 m** (deux cheminées) ;
  maquettes de bassin à l'échelle de leur Lpp.
- **Compagnies inventées** : Aubemer Ferries (ALCYANE et ONDELIA, port d'attache Dunkerque, logo soleil levant sur
  trois vagues), Cassitérides Maritime (CASSITERIS, Marseille, logo anneau et trois îles) ; noms peints, inscription
  de coque, logos dessinés par le code ; livrées réglées dans la section `[apparence]` de navire.toml, sans effet sur
  la physique.
- **Feux de navigation en 3D** : lanterne à la position publiée de chaque feu, allumée selon l'état publié, vue dans
  son secteur et à sa portée (loi d'Allard, visibilité) ; feu de manœuvre allumé pendant chaque son du sifflet ;
  éclairage des ponts et fenêtres éclairées la nuit. Le feu de poupe et les feux de mouillage du KVLCC2 sont placés
  au-dessus de sa dunette (ils tombaient dessous).
- **Trois niveaux de rendu** : `compatibilite` (défaut, moteur Compatibility, tout PC), `standard` et `eleve` (Forward+ :
  ombres, lueur, reflets à l'écran, occlusion ambiante) ; option `--rendu` de Phileas, du lanceur et du serveur,
  choix gardé sur l'écran d'accueil ; le projet est désormais en Compatibility : Phileas.exe ne se relance qu'aux
  niveaux `standard` et `eleve`.
- **Mer** refaite (vagues, rides et clapot, reflets du ciel, teinte des petits fonds), **sillage** (écume derrière le
  tableau et ondes divergentes de l'étrave, selon la vitesse publiée), ressac.
- **Ciel et lune** : nuages qui dérivent avec le vent, lune à sa phase et à sa place (date de l'exercice), étoiles,
  clair de lune.
- **Décor** de la zone d'essai : terres en pente, jetées en enrochements, quais équipés, bâtiments et amers détaillés,
  lampadaires et feux d'obstacle la nuit ; **balisage AISM** à taille réelle, formes, couleurs et voyants
  réglementaires.
- **Jumelles** (icône et masque des oculaires), **mini-carte** déplaçable et redimensionnable, **timonerie** meublée
  (pupitre à écrans éteints, console, fauteuils, table à cartes, répétiteurs), éclairage rouge discret la nuit.
- Protocole 1, ajout compatible : `navires[].apparence` (message `navires`) ; la trame d'état n'a pas changé.

## 0.14.0 — 29/10/2026 — J7 : conning et onglets

- **Conning compact à onglets** (Conduite, Sondeur, Feux, Signaux, Vue ; Mouillage et Amarrage à venir), dessiné à la
  taille de sa fenêtre, cibles tactiles ; thème sombre par défaut et thème clair de jour, gardés dans les réglages
  locaux.
- **Conduite** : rangée de voyants d'état et d'alarme (mode, drapeau, propulseurs en service, feux, sous quille,
  échouage, à terre, hors zone, air bas, lancement refusé, navire figé, pause) ; cadrans ronds du cap (rose qui tourne,
  route fond), de la giration, du régime et du pas de chaque ligne ; jauge de charge verticale par ligne (puissance
  sur la puissance maximale ; régime en % pour un navire qui ne publie pas sa puissance) ; vitesses et fond ; leviers,
  barre ou safrans, propulseurs avec le nombre en service (mêmes ordres qu'avant).
- **Sondeur** : hauteur sous quille et sonde, historique du fond défilant, alarmes de hauteur sous quille et de
  profondeur réglées par l'élève (voyant clignotant, bip, acquittement), réglages gardés par navire.
- **Feux de navigation** du navire propre : feux de route, mouillage et éclairage des ponts, colonne de signalisation
  (non maître de sa manœuvre, capacité de manœuvre restreinte, tirant d'eau, échoué), feu de manœuvre ; combinaisons
  du RIPAM ; état publié par le serveur, journalisé et rejoué au bit près ; positions décrites pour la 3D de J8.
- **Signaux sonores** : sifflet tenu, sons bref et prolongé, signaux du RIPAM et signaux de brume automatiques ; le
  serveur relaie le son à toutes les cabines avec la position du navire ; chaque fenêtre le joue atténué et retardé
  selon la distance (son généré par le code, fréquence du sifflet selon l'annexe III du RIPAM).
- **Vue** : point de vue (passerelle, ailerons, arrière, plages de manœuvre avant et arrière), regard par secteurs de
  45°, site, jumelles ; pilote les vues 3D du navire, même sur un autre PC ; leur clavier et leur souris restent
  utilisables.
- **Rôles de fenêtre** `sondeur`, `feux`, `signaux`, `vue`, et plusieurs onglets dans une fenêtre (`--role
  sondeur,feux`, cases à cocher de l'écran d'accueil) ; droits par organe vérifiés par le serveur. La tout-en-un garde
  son panneau (le conning en texte y reste lisible sans défilement) : barre d'onglets en tête, onglets ouverts sur la
  carte.
- **Plages de manœuvre** avant et arrière des trois navires (positions estimées, navire.toml).
- Protocole 1, ajouts compatibles : messages `feux`, `signal`, `vue` (cabine), `son` et `vue` (serveur) ; champs
  `navires[].feux`, `sifflet`, `puissance_max`, plages de la passerelle, `etat.navires[].feux`, `accuse.feux`.

## 0.13.2 — 28/10/2026 — Corrections de J6a

- **Fenêtres qui conduisent** : seules les fenêtres conning et tout-en-un donnent des ordres ; la vue 3D affiche
  seulement (pupitre en lecture seule, « AFFICHAGE ») ; refus explicite du serveur pour les autres fenêtres. Rôle de
  fenêtre `sondeur` (à venir, J7).
- **Tout-en-un exclusive** : une fenêtre tout-en-un est seule sur son navire ; le refus est dit en clair. L'écran
  d'accueil n'occupe aucun navire avant l'embarquement et envoie navire et rôle ensemble.
- **Navire libéré** : ordres remis à zéro (Stop, barre, pas et propulseurs à zéro ; nombre en service, mode et
  drapeaux gardés), journalisés et rejoués au bit près.
- **Poste instructeur** : le fermer n'arrête plus le serveur ; Entrée dans la console le rouvre, avec une nouvelle clé ;
  bouton « Arrêter le serveur » avec confirmation ; un seul poste instructeur à la fois.
- **Scénarios de l'instructeur** enregistrés dans `enregistrements/scenarios`, jamais dans la bibliothèque (un nom de
  la bibliothèque est refusé ; en cas de doublon, la bibliothèque l'emporte et c'est signalé).
- **Sonde et hauteur sous quille** publiées à toute profondeur dès que la zone a des fonds (budget de 1 250 octets
  par navire tenu) ; la case FOND du conning reste limitée à moins de 4 tirants d'eau.
- **Feuille de route** renumérotée : jalons à venir J7 à J26 dans l'ordre où ils seront faits (README, § 2).
- Protocole 1, ajouts compatibles : message `arret_serveur`, champ `cabine.fenetre`.

## 0.13.1 — 28/10/2026 — E-Flexer : lignes d'arbres en mode manœuvre

- **Pas symétrique en mode manœuvre** (observation ETDEL) : levier −x → pas arrière x % de P_D_max, de 0 à 100 % dans
  les deux sens (au lieu de 62 % au plus en arrière). Le mode combiné garde sa table.
- **Poussée arrière à l'égal de l'avant** (ESTIME, calé sur l'observation ETDEL : rapport avant/arrière « quasi 1:1 »
  en manœuvre) : nouvelle loi du pas inversé par symétrie à chaque pas (`loi_pas_arriere = "symetrie"`, clé de
  `[[helices]]`), sans pénalité de profil, charge en arrière bornée comme en avant. Propre à l'E-Flexer ; les autres
  navires sont inchangés au bit près. Une ligne à +20 % et l'autre à −20 % font maintenant craber le navire sans erre
  (0,03 nœud en avant au lieu de 2,5) ; idem à ±50 et ±100 %. Une ligne seule à +20 % fait toujours avancer.
- Propulseurs d'étrave inchangés. Fiche de manœuvre de l'E-Flexer régénérée.
- **Fenêtre conning** (remarque d'ETDEL) : le pupitre en grand au centre, le conning à droite ; le panneau de
  commandes en texte n'y est plus.
- **Rôle ECDIS « à venir »**, comme le radar : la fenêtre ECDIS de la 0.13.0 n'était qu'une carte (avec le pupitre) ;
  le vrai ECDIS viendra dans un jalon ultérieur. Rôles disponibles : tout-en-un, conning, vue 3D.

## 0.13.0 — 28/10/2026 — J6a : poste instructeur, cabines, contacts, accostage

- **Pytheas et Phileas séparés** (décision d'ETDEL du 28/10/2026). Pytheas = le serveur et le **poste instructeur**,
  une application Godot distincte (même projet que Phileas, scène et préréglage d'export à part :
  `Pytheas-Instructeur.exe`) que **le serveur ouvre lui-même** (`--instructeur`) en lui remettant une **clé secrète**
  tirée à son démarrage (fichier local temporaire) : seul ce poste a le rôle d'instructeur, aucune fenêtre Phileas ne
  peut le prendre. Phileas = la **cabine élève** seulement.
- **Poste instructeur** : carte 2D en vérité (tous les navires), zone, navires de la bibliothèque ajoutés, placés
  d'un clic sur la carte, cap et vitesse initiale, attribués à une cabine ; environnement (vent, courant, visibilité)
  et date et heure de début, réglées pendant la préparation ; lancer, pause, accélération, arrêter (retour à la
  situation de départ) ; environnement à chaud ; charger un scénario, enregistrer la préparation comme scénario ;
  libérer un navire figé ; cabines et fenêtres connectées. Il ne conduit aucun navire.
- **Cabines** : option `--role tout_en_un|ecdis|conning|vue3d` (`radar` à venir), `--navire`, écran d'accueil sans
  option (adresse, port, navire parmi ceux attribués, rôle) ; plusieurs fenêtres sur un même navire, toutes peuvent
  donner des ordres (le dernier reçu l'emporte) ; plusieurs navires joués, une cabine par navire ; chaque cabine voit
  les autres. Retirés de Phileas : panneau d'environnement (E), pause et accélération, choix du scénario.
  `--sans-reglages` (impliqué par `--capture`) : aucune écriture des réglages de l'utilisateur.
- **Protocole 1** (incompatible avec la 0.12.0) : rôles `cabine` et `instructeur` (clé), navire demandé et rôle de la
  fenêtre dans `bonjour`, `bienvenue.role` ; messages `cabine`, `preparation`, `exercice`, `liberer`, `scenario` et
  `salle` ; `accuse.navire` ; `etat.navires[].fige` et `en_service` ; refus explicites (messages d'instructeur aux
  cabines, ordres de l'instructeur, ordres hors de son navire, en préparation ou d'un navire figé). Trames d'exemple
  et lecteurs Python et GDScript à jour.
- **Contacts** (docs/10 § 5.10) : échouage (à toute vitesse, squat et gîte compris), abordage, défense chargée
  au-delà de son énergie nominale, ouvrage sans défense heurté **figent le navire touché** (état publié `fige`, cause
  et objet), le reste du monde continue ; libération par l'instructeur, journalisée et rejouée ; bouée heurtée
  journalisée. Défenses physiques (ressort-amortisseur équivalent en énergie, frottement ; valeurs ESTIME d'après
  PIANC 2002). Rejeu au bit près d'une session à deux navires joués avec un contact et une libération.
- **Port de la Rade** : ducs-d'Albe (Poste 2) et bassin d'évitage de 500 m dragué à 10 m ; scénario
  `accostage_rade` (E-Flexer en Cabine 1, ferry de 100 m en Cabine 2). Essais existants inchangés.
- **Propulseurs d'étrave à commande commune** (demande d'ETDEL) : un seul ordre de −100 à +100 % pour tous les
  propulseurs en service et un sélecteur du nombre en service (E-Flexer 1 à 3, touche N) ; nouvelle commande
  `propulseurs_en_service`, appliquée par le monde (déterministe) ; conning : ordre commun, nombre en service, poussée
  totale ; fiche de l'E-Flexer complétée.
- **Lancement et construction en deux dossiers** : `Pytheas.exe` démarre le serveur en préparation, qui ouvre le
  poste instructeur (fermer celui-ci arrête tout) ; `--scenario` donne la préparation de départ, `--cabine` ouvre en
  plus une cabine (essais), `--sans-instructeur` le serveur seul. `installation\construire.bat` produit
  `dist\Pytheas\` (serveur, poste instructeur, bibliothèque, fiches, banc, rejeu) et `dist\Phileas\` (la cabine,
  autonome). Serveur : `--preparation [scénario]`, `--instructeur`, `--cle-fichier`, `--godot`, `--rendu`.
- Construction de l'exercice en aperçu pendant la préparation (positions et vitesses de départ, sans recherche du
  point d'autopropulsion : quelques centièmes de seconde) ; l'exercice complet est construit au lancement.

## 0.12.0 — 28/10/2026 — J5b : fiches des navires

- **Fiches des navires** en PDF, une par navire joué (KVLCC2, ferry d'Hiroshima, ferry classe E-Flexer), générées par
  le banc d'essais : `python -m pytheas.banc_essais --fiches [--navire X|tous] --sortie DOSSIER` (aussi
  `Pytheas.exe banc_essais --fiches` ; `--apercus DOSSIER` écrit chaque page en PNG). Quatre pages A4 en français,
  dans l'esprit des documents de manœuvrabilité de l'OMI (Rés. A.601(15)) sans en reprendre la mise en page :
  page 1 en résumé façon affiche de timonerie, puis livret de manœuvre.
- **Contenu** : dimensions, déplacement, hauteur d'œil, silhouettes de profil et de dessus tirées de `navire.toml`,
  zone masquée sur l'avant de l'étrave (comparée à SOLAS V/22) ; machine et hélices ; vitesses par position du
  transmetteur (KVLCC2) ou du levier (ferries ; E-Flexer en modes manœuvre et combiné), avec régime, pas et puissance ;
  temps de réponse et d'inversion, air de lancement du KVLCC2 ; safrans, propulseurs d'étrave et évitage sur place ;
  girations barre toute à la vitesse de service et de manœuvre (avance, transfert, diamètre tactique, tracés) ; arrêt
  d'urgence et arrêt en erre (course, écart, temps, tracés) ; zig-zags 10°/10° et 20°/20° ; petits fonds (vitesse et
  giration à régime constant, h/T = 2 ; 1,5 ; 1,2) ; squat de Barrass du simulateur selon la vitesse et h/T ;
  conditions, notes sur les écarts consignés dont dépend une valeur, références.
- **Toutes les valeurs viennent du simulateur** à chaque génération (campagne J1, essais J4 et J5 du banc, mêmes
  fonctions) ; estimations marquées ESTIME, fiche de l'E-Flexer marquée en entier ; chaque page porte la version, la
  date et « ne pas utiliser pour la navigation ». Vent de travers limite non calculé (question à ETDEL).
- **Construction** : `installation\construire.bat` produit les fiches dans `dist\Pytheas\fiches\` avec l'exécutable
  construit (environ 8 minutes de calcul ; `construire.ps1 -SansFiches` pour s'en passer).
- **Correction** : l'hélice en quatre quadrants divisait par zéro quand le régime d'une ligne tend vers zéro sans
  l'atteindre (ordre Stop du ferry d'Hiroshima, fin de rampe arrondie de la loi d'inversion) : le calcul s'arrêtait
  sur une erreur au bout de quelques minutes (trouvé par l'arrêt en erre des fiches ; seules les valeurs publiées
  K_T et K_Q de ce cas changent).
- Matplotlib seul pour les PDF (extra « banc » existant), aucune dépendance nouvelle.

## 0.11.0 — 28/10/2026 — J12a : passerelle 3D sur la zone d'essai

- **Passerelle 3D** dans le poste (touche F3, réglable par F2) : vues fixes de la timonerie, de l'aileron bâbord et de
  l'aileron tribord (F5 F6 F7), arrière de la passerelle (F8), regard orientable sur 360° et en site (bouton droit
  tenu, touches Suppr, Pg suiv, Pg préc, Inser, Fin), molette pour le champ (jumelles). Origine flottante (le navire joué reste à l'origine de la scène), courbure de
  la Terre et réfraction (horizon de la passerelle), mer à petites vagues, ciel, soleil, **jour, crépuscule et nuit**
  selon l'heure de l'exercice, **brume** selon la visibilité (loi de Koschmieder), sillage simple.
- **Navire propre** à l'échelle de navire.toml (nouvelles sections `[postes_de_vue]` et `[silhouette]`, ESTIME) :
  coque, gaillard (mât avant du seul pétrolier), pont de pétrolier (tuyauteries, manifold) ou de ferry (brise-lames, apparaux), château,
  **timonerie intérieure** (vitres de façade inclinées et montants, allège, pupitre, plafond sombre la nuit,
  sans essuie-glaces) et **ailerons ouverts** avec pavois et main courante ; gîte appliquée à la vue.
- **Plan des points de vue** toujours affiché dans un coin (silhouette du navire, points cliquables : timonerie,
  ailerons, arrière de la passerelle), touches F5 à F8 et Ctrl + ← → ; **regard mémorisé par point de vue**, relatif au
  navire ; Fin : droit devant ; Maj + Fin : champ par défaut.
- **Feux** selon leur rythme, leurs secteurs et leur portée (loi d'Allard, AISM E-200-2) : visibles ou non selon la
  visibilité et le jour ; bouées AISM région A en forme et couleurs ; amers, bâtiments, quais et défenses ; relief des
  terres extrudé depuis le trait de côte.
- **Mini-carte ECDIS** en incrustation (F4, fermée par défaut) : la carte 2D elle-même ; pupitre vu du haut (Tab) et
  conning inchangés. La carte dessine aussi le décor (feux, amers, bâtiments, quais, alignements).
- **Zone d'essai enrichie** : Port de la Rade (bassin dragué à 10 m, jetées, terre-plein, Poste 1 et Quai du Fond avec
  défenses), alignement lumineux d'entrée, musoirs, phare, feux de toutes les bouées, amers et bâtiments, Hauteurs de
  l'Est ; aucune donnée réelle. Passe, bouées et petits fonds de la 0.10.0 inchangés.
- **Serveur** : visibilité météorologique dans l'environnement (scénario `[environnement] visibilite_milles`, message
  `environnement`, rampe de 60 s sur 1/V, sans effet sur la physique) ; position du soleil publiée dans l'état
  (`soleil`, algorithme de la NOAA) à partir de la date de début (`[simulation] debut`, option `--debut`).
- **Protocole** (version 0, ajouts compatibles) : `environnement.visibilite`, `etat.soleil`, `zone.decor`,
  `terres[].genre` et `altitude`, `navires[].passerelle` ; budget d'en-tête de l'état porté à 380 octets.
- Lanceur : option `--rendu compatibilite` (OpenGL 3.3) ; Forward+ reste le défaut.
- Mesures sur le PC de développement (RTX 3050, 1600 × 900, sans synchronisation verticale) : 800 à 1 400 images par
  seconde en Forward+, plus de 1 000 en compatibilité.

## 0.10.0 — 28/10/2026 — J5 : petits fonds, squat, chenal dragué

- **Petits fonds** : nouveau module `petits_fonds` (premier du registre), corrections selon la hauteur d'eau sous la
  coque (moyenne aux cinq points de carène) rapportée au tirant d'eau, pour les trois navires joués : Y′_v et N′_r de
  Kijima et Nakiri (1990), N′_v, Y′_r et dérivées non linéaires d'Ankudinov et al. (1990) (compilation de Taimuri et
  al. 2020), sillage et succion d'Amin et Hasegawa (2010), résistance par la perte de vitesse de Lackenby, traînée
  transversale de la coque basse vitesse. Facteurs tenus sous h/T = 1,2, raccord vers l'eau profonde de h/T = 3 à 4 ;
  **en eau profonde, calcul identique au bit près à la 0.9.0** (essais J1 à J4 inchangés).
- **Squat de Barrass** (K·C_b·V²/100, coefficient de blocage, avant ou arrière selon C_b) et hauteur sous quille ;
  alerte `echouage` quand elle devient négative (pas de contact physique avant J7).
- **Zone d'essai** : bathymétrie paramétrique fictive (section `[bathymetrie]` de `zone.toml`, `[eau] profondeur =
  "bathymetrie"`) : large à 100 m, seuil de la passe à 18 m, Chenal de la Rade dragué à 30 m dans l'axe de la passe
  balisée, rade à 32 m, petits fonds de h/T ≈ 1,2 à 2 pour chaque navire joué, plateau rocheux, talus côtier. Un
  navire échoué au départ est refusé ; le point d'autopropulsion du départ se cherche dans l'eau du départ.
- **Scénarios** : `essai_chenal_petits_fonds` (KVLCC2 dans le chenal dragué), `essai_eflexer_petits_fonds` (E-Flexer
  vers la Basse de la Rade).
- **Banc d'essais** : essais J5 dans le rapport complet (`--essais petits_fonds`) : giration et zig-zag 20°/5° du
  KVLCC2 dans les conditions de SIMMAN en petits fonds (diamètre tactique croissant quand h/T diminue, dépassement
  plus petit à h/T = 1,2), squat de Barrass des trois navires, passage en chenal, maquette du ferry d'Hiroshima contre
  Okuda et al. (2021) à h/d = 1,5 et 1,2 (giration à ±10 % du calcul publié). **Écart consigné** : vitesse à régime
  constant en petits fonds trop basse (résistance de Lackenby), sans réglage.
- **Protocole** : `zone.bathymetrie` (grille de cotes, chenaux, isobathes), `etat.sonde`, `etat.hsq`, `etat.squat`
  (au centimètre, absents à h/T ≥ 4 : un navire en eau profonde garde les trames de la 0.9.0), alerte `echouage` ;
  budget d'un navire dans la trame d'état porté à 1 250 octets.
- **Poste** : case FOND du conning (sonde, hauteur sous quille, squat), alarme de hauteur sous quille (seuil réglable
  par `--seuil-hsq`, défaut 10 % du tirant d'eau et au moins 1 m), pastilles `SOUS QUILLE` et `ÉCHOUAGE` ; carte :
  teintes des petits fonds, isobathes, chenal dragué et sondes.

## 0.9.0 — 28/10/2026 — J3 : roulis 4DDL

- **Roulis couplé** pour les navires joués (KVLCC2, ferry d'Hiroshima, E-Flexer ; clé `ddl = 4` de la nouvelle
  section `[roulis]` de `navire.toml`) : modèle MMG à 4DDL d'Okuda et al. (2019, Conf. Proc. JASNAOE 29:477-482).
  Rappel hydrostatique m·g·GM·sin φ, amortissement tiré des coefficients d'extinction a et b, moments de gîte de la
  coque, des safrans, des propulseurs latéraux et du vent, terme centrifuge et couplages d'inertie du corps rigide,
  masse ajoutée en roulis et couplage embardée-roulis. Vitesses exprimées dans le repère navire horizontal (qui suit le
  cap, pas la gîte), celui du modèle publié.
- **Effet de la gîte sur la manœuvre** : dérivées en φ publiées pour le ferry d'Hiroshima (section `[coque.gite]`) ;
  non modélisé pour le KVLCC2 et l'E-Flexer, faute de données.
- **Données** : ferry d'Hiroshima publiées (GM 1,5 m, k_xx 0,458 B, a 0,116, b 0,005/°, z_H 0,334 d, z_R 0,588 d) ;
  KVLCC2 : GM 5,71 m et k_xx 0,40 B (SIMMAN 2008), KM, amortissement et masse ajoutée estimés ; E-Flexer : tout
  estimé (GM 2,32 m, question posée à ETDEL).
- **Banc d'essais** : essais J3 dans le rapport complet (`--essais roulis`) : extinction (période comparée à
  2π·k·B/√(g·GM) et au modèle couplé), gîte en giration (côté, transitoire vers l'intérieur, formule de la gîte en
  giration, maquette du ferry contre le calcul publié : −0,72° pour −0,73°), gîte sous vent de travers. Les essais J1
  et J4 restent en 3DDL, identiques au bit près à la 0.8.0.
- **Protocole** : `etat.gite` et `etat.p` (rad, rad/s), publiés pour un navire en 4DDL ; trames de la 0.8.0
  inchangées en 3DDL.
- **Poste** : gîte au conning, à côté du taux de giration (« gîte 3,2° Td »).

## 0.8.0 — 28/10/2026 — J2 : banc d'essais complet ; diagnostic de la giration sur tribord

Aucun changement de physique ni de comportement au poste : les navires sont identiques au bit près à la 0.7.0.

- **Rapport complet par une seule commande** : `python -m pytheas.banc_essais --complet --rapport --tracer --sortie
  donnees/rapports/banc_j2` passe les cinq navires de la bibliothèque et tous les essais J1 et J4 (giration,
  zig-zag, autopropulsion, lignes d'arbres, propulseurs, vitesse, évitage ; arrêts, marche arrière, machine et air de
  lancement, modes combiné et manœuvre, coque de basse vitesse) et écrit un rapport Markdown unique : synthèse, par
  navire et par essai trajectoires et séries, tableau de conformité (mesuré, référence, tolérance, verdict), écarts
  consignés, références. Progression affichée ; `--navire` et `--essais` restreignent comme avant ; nouveaux groupes
  `arret`, `marche_arriere`, `machine`, `modes`, `basse_vitesse`. Passage complet : 25 essais, 183 mesures, 0 non
  conforme, 10 écarts consignés (les deux de J1 et ceux de J4), en 9 min environ.
- **Écart de giration sur tribord du KVLCC2 (ouvert depuis J1)** : cause établie au niveau du terme. C'est la
  correction de sillage de l'hélice en giration sur la branche β_P > 0 (C₁ = 2,0, C₂ = 1,6, Yasukawa et Yoshimura
  2015) : en giration établie sur tribord, (1 − w_P)/(1 − w_P0) atteint 1,43 (1,07 sur bâbord) et accroît surtout la
  vitesse d'entrée au safran. L'écart existe aussi sur la maquette L7, sous la tolérance ; il ne vient ni de l'échelle,
  ni de la coque de basse vitesse, ni de l'hélice quatre quadrants. Les données publiées ne permettent pas de dire
  quelle valeur diffère chez les auteurs : l'écart est consigné comme limite de reproduction de la publication,
  **aucun coefficient n'est retouché**.

## 0.7.0 — 28/10/2026 — J4 : marche arrière, quatre quadrants, coque basse vitesse, machines dynamiques ; prédicteur ECDIS du poste

Les trois navires battent en arrière, culent et manœuvrent à l'arrêt. Le KVLCC2 est identique au bit près en marche
avant (banc J1 : 18/20, mêmes écarts) ; le ferry d'Hiroshima est inchangé en avant. Construction et sources : note
`docs/recherches/j4_arriere_basse_vitesse.md` (non publiée) et commentaires des fichiers `navire.toml`.

- **Hélice en quatre quadrants** (`pytheas/serveur/physique/quatre_quadrants.py`) : angle d'avance β et coefficients
  C_T(β), C_Q(β) de Smogeli (2006), formes de la série B4-70 de Wageningen, ancrées sur l'hélice de chaque navire
  (ESTIME, méthode écrite) ; au premier quadrant, le polynôme MMG exact du navire pour J ≤ J_lim. Pas inversé des
  hélices à pas variable.
- **Coque de basse vitesse** : modèle unifié de Yoshimura, Nakao et Ishibashi (2009), traînée transversale et
  amortissement de lacet à vitesse nulle, raccordé continûment au MMG de route (bornes β 25–45°, r′ 1,0–1,4 ;
  E-Flexer 1,4–1,8) ; coefficients ESTIME par navire. Safran à grande dérive et navire culant.
- **Machines dynamiques** (`machine.py`), variation réaliste du régime pour tous les navires :
  - **KVLCC2** : deux-temps lent réversible à prise directe ; inversion par Stop, moulinet, **air de freinage** sous
    30 % du régime nominal, lancement dans l'autre sens ; **air de lancement** (pression en bar, 12 lancements depuis
    les bouteilles pleines, UR M61 de l'IACS), compresseurs et recharge ; alarmes `air_bas` et `lancement_refuse`
    (lancement refusé sous la pression minimale) ; programme de montée en charge ;
  - **ferry d'Hiroshima** : loi d'inversion d'Okuda ;
  - **E-Flexer** : pas variable dynamique, **mode combiné** (0, combinateur : régime et pas tirés du levier) et **mode
    manœuvre** (1, régime de ligne constant, le levier donne le pas) ; drapeau en 90 s ; régulation de charge par le
    couple disponible (au point fixe, levier avant toute : régime 100 %, pas réduit à 0,66) ; safran à volet porté à 45°.
- **Leviers continus** des ferries, au pour cent, de −100 à +100 % (touches tenues, molette, curseur, boutons ±1 %) ;
  sélecteur de mode au pupitre pour l'E-Flexer. Le transmetteur à crans du KVLCC2 gagne ses crans arrière.
- **Conning** : régimes et pas signés (côté arrière en orange), régime réel et ordonné, mode de chaque ligne ; case
  **air de lancement** (pression en bar, repère d'alarme, compresseurs) ; alarmes de la machine en pastilles et dans le
  bandeau de la carte.
- **Prédicteur dynamique du serveur supprimé** (option `--horizon-prediction`, message `prediction`, ouvrier et trames ;
  décision d'ETDEL : le serveur est le monde réel en direct). **Prédicteur ECDIS tracé par le poste**
  (`phileas/socle/predicteur_ecdis.gd`) à vitesse fond, dérive et taux de giration constants : silhouettes sur 3 min
  toutes les 30 s par défaut, réglables au panneau de manœuvre (M), touche V ; **vecteur courbe** en option, coupé par
  défaut ; vecteur fond droit de 6 min inchangé.
- **Mesures** : propulseur du ferry d'Hiroshima à 100 kN, avec la coque basse vitesse, cap +14,4° en 30 s et +47,4° en
  60 s ; navire stoppé pris par un courant traversier : −4 à −6° en 10 min (19,5° avant) ; E-Flexer en arrière toute :
  −13,3 nœuds.
- **Écarts consignés**, non réglés à l'œil (essais marqués « échec attendu », stricts) :
  - E4-4, arrêt du ferry d'Hiroshima : t_s +15 % ;
  - E4-5, arrêt en urgence du KVLCC2 : 18,4 L contre 15 L (seuil d'air de freinage) ;
  - E4-6, maquette L7 : X/L 4,67, Y/L 0,99 ;
  - E4-8, inversion du KVLCC2 : chute au moulinet en 13,7 s contre 6 s ; 5 lancements sur 12 en inversant une machine
    qui tourne (12/12 depuis l'arrêt) ; montée en charge plafonnée à 72,1 tr/min (désaccord entre hélice et MCR).
- **Protocole** : régimes signés, pas inversé, modes, leviers, air de lancement et alarmes de la machine ; détail à la
  ligne 0.7.0 de l'historique de `pytheas/commun/PROTOCOLE_RESEAU.md`.

---

## 0.6.0 — 27/10/2026 — Ferry classe E-Flexer estimé ; prédicteur dynamique coupé, rampe du vent et du courant, poste plus compact

Troisième navire, construit par estimation à la demande d'ETDEL, en avance sur J5 (sans petits fonds ni marche
arrière, qui viennent avec J4 et J5). Le KVLCC2 et l'E-Flexer sont identiques au bit près d'une version à l'autre ; le
ferry d'Hiroshima ne change que par la poussée de son propulseur. Le jalon J1b est clos (validé par ETDEL ; 0.4.0
poussée).

- **Ferry classe E-Flexer estimé** (`bibliotheque/navires/ferry_eflexer/`, fiche `docs/recherches/ferry_eflexer_estime.md`) :
  214,5 m, Lpp 202,5 m, B 27,8 m, d 6,4 m (sources publiques), C_b 0,60 et coque par la méthode de référence de Taimuri
  (Kijima recalé sur le ferry d'Hiroshima) ; **deux hélices à pas variable** (série B de Wageningen, coefficients de
  Barnitsas et al. 1981, petits pas et drapeau ESTIME) ; **machine** à régime constant de 172,75 tr/min et 12 600 kW par
  ligne, avec limiteur de charge ; **deux safrans séparés à volet** (coefficients du ferry d'Hiroshima appliqués safran
  par safran, qui redonnent son safran équivalent) ; **trois propulseurs d'étrave** ; fardage ESTIME ; **résistance de
  Holtrop et Mennen** en courbe R(U), calée sur un seul paramètre nommé (correction de corrélation 0,00054) : 22,4 nœuds
  à 87,6 % de 25 200 kW. Sur une ligne, l'autre hélice en drapeau : 18,3 nœuds à 12 600 kW. Giration conforme aux
  critères OMI. Scénarios `essai_eflexer_libre`, `essai_eflexer_arret`, `essai_eflexer_une_ligne`.
- **Commandes** : règle générale, un ordre sans suffixe vaut pour toutes les pièces du même genre (`barre`, `regime`,
  `pas`, `propulseur`) ; nouveaux ordres `pas_<nom>` et `drapeau_<nom>` ; protocole étendu et rétrocompatible (types
  d'hélice, safrans nommés, pas et puissance publiés).
- **Prédicteur dynamique coupé** (décision d'ETDEL : le serveur simule le monde réel en direct, une simulation en
  accéléré n'a pas sa place sur la passerelle) : plus d'ouvrier de prédiction par défaut ; `--horizon-prediction`
  le réactive provisoirement ; retrait complet et prédicteur ECDIS tracé par le poste en 0.7.0.
- **Vent et courant progressifs** : un réglage fait au poste s'applique sur 60 s de temps simulé, par interpolation des
  vecteurs (choix d'ETDEL) ; déterministe et rejoué au bit près ; l'état publie les valeurs en vigueur.
- **Ferry d'Hiroshima** : propulseur d'étrave porté de 22 à 100 kN (choix d'ETDEL ; ordre de grandeur de la puissance
  usuelle des propulseurs de ferry) : 12° d'abattée en 30 s, 28° en 1 min, navire stoppé.
- **Poste** : polices de taille fixe quand on redimensionne la fenêtre (la carte prend la place) ; taille du texte
  réglable (Ctrl + + − 0, gardée dans `affichage.cfg`) ; conning plus compact, panneau de droite sans défilement à
  1600×900 pour les trois navires ; **molette sur la commande pointée** (barre, propulseur, levier ; vers le haut =
  vers l'avant, vers tribord), la molette ne fait plus défiler le panneau par-dessus les commandes ; partie
  « Prédiction » du panneau M masquée sans prédiction ; disposition corrigée sur les fenêtres étroites.

---

## 0.5.0 — 27/10/2026 — Second navire : ferry bi-hélice de 100 m ; touches reconfigurables, pupitre vu du haut

Étape hors jalon, demandée par ETDEL : un navire à deux lignes d'arbres et propulseur d'étrave pour les essais, qui
prépare le ferry E-Flexer (J5). Le KVLCC2 est inchangé au bit près (banc J1 : 18/20, A′_D −3,1 %, D′_T −4,5 % ;
trames identiques à la 0.4.0).

- **Ferry bi-hélice de 100 m** (`bibliotheque/navires/ferry_hiroshima/`, et `ferry_hiroshima_maquette/` au 1/33,333
  pour la validation) : navire d'étude de l'université d'Hiroshima (Okuda, Yasukawa et al., 2019 et 2021, données
  en libre accès sur J-STAGE). Coefficients MMG du jeu de 2021, complétés et vérifiés valeur par valeur ; trous
  marqués ESTIME avec leur méthode. Deux valeurs imprimées se contredisent dans l'article : x′_Hβ = −0,1021 et
  Y′vvv = −1,712 sont retenues parce que ce sont celles qui redonnent le calcul publié des auteurs (justification
  chiffrée dans le fichier). Échelle réelle : R′₀ extrapolé par Schoenherr, transmetteur et section `[vent]` ESTIME.
- **Deux hélices nommées** (`[[helices]]` avec `nom`) : sillage par bord, vitesse locale de chaque hélice en giration,
  moment des poussées dissymétriques ; ordres `regime_babord`, `regime_tribord` (et `regime` pour les deux, développé
  par le serveur). **Safran équivalent** (modèle à safran unique équivalent des auteurs, a_H et x′_H fonctions de la
  dérive, bornées au domaine des essais captifs).
- **Propulseur d'étrave** (`physique/propulseurs_lateraux.py`, `[[propulseurs]]`) : ordre de −1 à +1 (> 0 pousse
  l'étrave sur tribord), poussée ∝ ordre·|ordre|, montée en 5 s, réduction avec la vitesse d'après les courbes
  publiées d'un ferry de 155 m (Yasukawa et al., 2011). Poussée maximale ESTIME : 22 kN, bas d'une fourchette de 22
  à 117 kN écrite dans le fichier, à fixer par ETDEL.
- **Validation** (`tests/validation/test_ferry_hiroshima.py`, banc d'essais bi-hélice), maquette à 8 nœuds au réel,
  contre le calcul publié Cal.(2) de 2021 : giration +35° A_D/L 2,938 pour 2,98 (−1,4 %), D_T/L 3,125 pour 3,11
  (+0,5 %) ; zig-zag 10/10 3,51° et 4,35° pour 3,5° et 4,5° ; 20/20 9,47° pour 9,6°. Écarts aux mesures consignés
  sans critère (bassin peu profond). Échelle réelle : critères OMI tenus.
- **Scénarios** `essai_ferry_libre` (15,6 nœuds en eau libre) et `essai_ferry_arret` (stoppé dans la rade).
- **Protocole** (rétrocompatible) : message `navires` avec `helices` et `propulseurs`, état avec `regimes_ordonnes` et
  `propulseurs` ; trames d'exemple nouvelles, lues à l'identique par Python et Phileas.
- **Touches reconfigurables** (`phileas/entrees/`, touche F2) : table des actions, lettres par leur place sur le
  clavier (AZERTY comme QWERTY), conflits signalés, retour aux défauts, réglable au clavier seul ; gardée dans
  `touches.cfg`. Nouvelles touches : R F (transmetteur bâbord), U J (tribord), G H B (propulseur), Tab, F2.
- **Pupitre vu du haut** (touche Tab, masqué par défaut, état gardé) : leviers du transmetteur par ligne d'arbres,
  barre ordonnée et réelle, levier du propulseur, valeurs en dessous, manœuvrables à la souris ; la carte se recentre
  au-dessus de lui. Conning à plusieurs lignes d'arbres.
- **Prédicteur** : refuse au démarrage un navire dont un actionneur serait instable au pas de prédiction.

---

## 0.4.0 — 27/10/2026 — Jalon J1b complet, à valider : vent et courant, prédicteur de manœuvre, journaux

Le poste 2D reçoit ce qui manquait au jalon J1b (vent et courant uniformes réglables) et ce qui sert à le juger :
un prédicteur de manœuvre, des journaux de session rejouables au bit près, et une spécification du protocole
vérifiée des deux côtés. **Correction de la 0.3.0** : elle se disait « J1b clos » à tort, puisque le vent et le
courant réglables, critère du jalon, n'y étaient pas ; le jalon se clôt sur la validation d'ETDEL.

- **Vent et courant uniformes** (`serveur/environnement/uniforme.py`, `serveur/physique/vent.py`). Réglés à chaud
  depuis le poste (message `environnement`, accusé avec les valeurs retenues, vent de 0 à 50 m/s, courant de 0 à
  5 m/s) ou dès le départ par la section `[environnement]` du scénario (`vent_noeuds`, `vent_direction_deg`,
  `courant_noeuds`, `courant_direction_deg`) ; vent par la direction d'où il vient, courant par la direction vers
  où il porte, directions vraies, ramenées au cap grille par la convergence à la position du navire. Chaque
  réglage est appliqué au début d'un pas et journalisé avec son numéro, comme les ordres. Efforts du vent
  d'après Fujiwara, Ueno et Ikeda (2005), coefficients recoupés avec la procédure ITTC 7.5-04-01-01.1 (2021) ;
  section `[vent]` du KVLCC2, ESTIME avec sa méthode. Avec un courant posé au départ, le navire part en équilibre
  dans la masse d'eau. Le banc J1 compare toujours le modèle publié, sans air ; dans le simulateur, la
  résistance de l'air fait passer le régime d'autopropulsion à 15,5 nœuds de 73,71 à 74,41 tr/min (En avant
  toute reste à 73,71 tr/min).
- **Prédicteur de manœuvre** (`serveur/predicteur.py`), sur le modèle d'ISSIMS : le serveur prolonge le mouvement
  du navire joué avec les commandes et l'environnement du moment, dans un processus ouvrier à part (pas de
  0,5 s, horizon de 600 s par défaut, `--horizon-prediction` de 120 à 600 s ou 0), et publie chaque seconde en UDP
  le message `prediction` (positions et caps toutes les 5 s). Le poste dessine les silhouettes prédites à
  intervalle réglable (60 s par défaut) sur une durée réglable (6 min par défaut, 9 min au plus), touche V, et le
  vecteur fond à 6 min ; pas de ligne de cap courbe ni de points de manœuvre. L'état publie les vitesses
  transversales à l'avant et à l'arrière (`v_avant`, `v_arriere`), affichées dans le panneau de manœuvre (M).
- **Panneau d'environnement** (touche E) : vent et courant par pas de 10° et de 5 nœuds (vent) ou 0,5 nœud
  (courant), envoi regroupé, valeurs retenues par le serveur reprises ; indicateur de vent et de courant en
  haut à droite de la carte.
- **Journaux de session** (`serveur/journaux.py`) : un dossier `enregistrements\sessions\AAAA-MM-JJ_hhmmss_<scénario>\`
  par exercice (30 gardés) avec `session.json` (versions, empreintes du code, du scénario, de la zone et des
  navires), copie du scénario, `journal_ordres.jsonl`, `trace_etats.csv` (1 Hz, empreinte de l'état complet),
  `anomalies.jsonl` (calcul non fini, exceptions avec leur trace, retards du temps réel, pannes du prédicteur,
  messages refusés, alertes), `serveur.log`, `lanceur.log`, `poste.log`. Toutes les écritures passent par un
  thread à part : un disque lent ne retient jamais la simulation. `--sans-journaux` pour les essais.
- **Rejeu** (`python -m pytheas.outils.rejouer <session|derniere>`, aussi `Pytheas.exe rejouer`) : l'exercice est
  reconstruit depuis la copie du scénario, ordres et réglages redéposés à leur pas, chaque ligne de trace comparée
  au bit près ; le premier écart est situé (pas, colonne). Une session arrêtée sur une exception de la physique la
  reproduit au même pas (code 3) ; une autre exception à ce pas est un écart.
- **Protocole** : la spécification fait foi dans `pytheas/commun/PROTOCOLE_RESEAU.md` (15 messages, règles de
  lecture, forme canonique, écarts au cahier dont l'UDP en JSON à 10 Hz). Trames d'exemple communes
  (`exemples_protocole/`, valides et invalides) lues au bit près de la même façon par Python et par Phileas, dont
  le nouveau lecteur JSON strict (`phileas/reseau/json_strict.gd`) rend le double le plus proche, comme Python.
  NUL, demi-codets isolés et entiers hors des doubles sont refusés des deux côtés, et le serveur n'en émet jamais.
- **Scénario `essai_libre`** : KVLCC2 à 7,5 nœuds, machine En avant toute (demande ETDEL) : le navire prend de
  l'erre dès le départ, de quoi lancer ou casser l'erre vite pour les essais.
- **Windows** : le serveur et l'ouvrier de la prédiction se retirent du bridage d'exécution EcoQoS
  (`commun/systeme.py`) ; bridé, un calcul de prédiction passait de 130 à 350 ms.
- **Construction** : `Phileas.exe` est exporté en version de débogage, pour que ses erreurs de script arrivent
  dans `poste.log`.
- **Corrections** : un calcul qui diverge avec du vent ou du courant ne fige plus la boucle physique (état publié
  `null`, anomalie consignée) ; mentions de source et bandeau d'alerte qui ne chevauchent plus l'échelle ni
  l'indicateur d'environnement.

---

## 0.3.0 — 26/10/2026 — Jalon J1b clos : poste 2D minimal

*(« clos » à tort : voir 0.4.0.)*

Premier poste jouable : le KVLCC2 se conduit au clavier sur une carte 2D, dans une zone d'essai fictive, à
travers le réseau, même sur un seul PC. Un double-clic sur `lancer_pytheas.bat` démarre le serveur puis le poste ;
fermer le poste arrête le serveur.

- **Protocole réseau v0** (`pytheas/commun/protocole.py`, qui fait foi ; pendant GDScript
  `phileas/reseau/protocole.gd`, constantes comparées automatiquement). TCP 47300 en lignes JSON pour la session :
  `bonjour`/`bienvenue`, description du monde (`zone`, `navires`), `ordres`/`accuse`, `simulation` (pause,
  accélération), `erreur`, `refus`, `fin`/`au_revoir`. UDP 47301 pour les états, publiés à 10 Hz ; le poste s'abonne
  en envoyant le jeton de sa session toutes les secondes, l'abonnement expire au bout de 5 s. NaN, infinis,
  nombres démesurés et JSON trop imbriqués sont refusés. Ordres en tout ou rien, accusés par leur id. Si le calcul
  diverge, un nombre non fini de l'état est publié `null` ; le poste écarte cet état et le signale.
- **Serveur en réseau** (`serveur/reseau.py`, `publication.py`) : `python -m pytheas.serveur --scenario <nom>`, avec
  `--zone`, `--ecoute`, `--port-tcp`/`--port-udp` (0 : port libre, annoncé par la ligne `PRET tcp=<p> udp=<q>`),
  `--acceleration`, `--pause`, `--duree`, `--periode-etats`. Arrêt propre par Ctrl+C ou Ctrl+Break : les clients
  reçoivent `fin`. Codes de sortie : 0 normal, 1 boucle physique en erreur, 2 options, scénario ou port invalides.
  Alertes publiées : `a_terre` (milieu, étrave, arrière ou flancs dans une terre), `hors_zone`. Robustesse : boucle
  asyncio `SelectorEventLoop` (sous Windows, la boucle Proactor fermait l'écoute après une connexion remise à zéro
  avant d'être acceptée), lignes découpées par le serveur (un client coupé en pleine ligne est vu), 64 connexions
  au plus, client qui ne lit plus abandonné, journal non bloquant (une sortie qui n'est plus lue ne retient ni
  accusés ni états ; les lignes perdues sont comptées), texte venu d'un client échappé dans le journal. Sans
  `--scenario`, le mode J0 (monde d'essai, rapport de tenue du pas) est inchangé.
- **Bibliothèque** : formats `zone.toml` et `scenario.toml`, validés comme `navire.toml` (`commun/bibliotheque.py`,
  `commun/zone.py`, `serveur/scenario/exercice.py`) ; racine de l'installation (`commun/chemins.py`) et
  configuration locale de chaque poste (`commun/config.py`, `config_locale.toml`, facultatif). **Zone d'essai
  fictive** au large (46° N, 6° W, ±12 km), produite par `python -m pytheas.outils.zone_essai` : passe balisée au
  090 (800 m de large, 6 km de long, région A), deux îles, une côte, un plateau rocheux entouré de quatre
  cardinales, danger isolé, eaux saines, marque spéciale, rade et quart Sud-Ouest en eau libre. **Trois
  scénarios** : `essai_libre` (10 nœuds en eau libre), `essai_chenal` (6 nœuds dans l'axe de la passe),
  `essai_arret` (stoppé dans la rade).
- **KVLCC2** : section `[transmetteur]` (Stop, Très lentement, Lentement, Demi, En avant toute : 0, 26, 38, 52 et
  73,71 tr/min ; régime maximal 76,3 tr/min), ESTIME avec sa méthode dans `navire.toml`. Marche arrière : J4.
- **Phileas, poste 2D tout-en-un** (`phileas/poste/`, `phileas/reseau/client_pytheas.gd`) : carte de la zone (terres,
  balisage, navire à l'échelle et orienté par son cap, zoom de 50 m à 40 km, suivi du navire, relèvement et
  distance sous le curseur) ; conning (position en degrés et minutes, cap vrai, vitesse et route fond, vitesse
  surface, taux de giration, barre ordonnée et réelle, régime ordonné et réel, alertes) ; commandes au clavier
  (barre par 1° ou 5°, barre à zéro, transmetteur, pause, accélération ×1 à ×20 ; chiffres reconnus aussi par leur
  position sur un clavier AZERTY, zoom arrière par la touche 6/− ; aide par F1). Mouvement interpolé entre deux
  états. Bandeau de réception : états absents (seuil de 2 s, ou 3 périodes de publication) distingués des états
  reçus mais illisibles. Sans serveur, le poste le dit, indique comment démarrer un exercice (dépôt ou version
  construite) et réessaie toutes les 2 s. Arguments : `--serveur`, `--port-tcp`, `--port-udp`, `--plein-ecran`,
  `--quitter-apres S` (ligne de bilan pour les essais automatiques), `--ordres-essai`.
- **Lanceur** (`python -m pytheas`, `lancer_pytheas.bat`, `Pytheas.exe`) : démarre le serveur, attend `PRET`, ouvre le
  poste sur les ports annoncés ; options `--scenario`, `--liste`, `--sans-poste`, `--godot`, `--port-tcp`,
  `--port-udp`, `--attente`. Godot est cherché dans `config_locale.toml`, puis `GODOT_PYTHEAS` (y compris la
  variable d'utilisateur posée après l'ouverture de la console), puis le PATH. Sous Windows, un objet tâche
  garantit que ni le serveur ni le poste ne survivent au lanceur ; un serveur arrêté par le Ctrl+Break demandé
  n'est pas compté comme une erreur.
- **Installation et construction** : `installation\installer_dependances.bat` (environnement `.venv`, paquet
  `pytheas` et ses extras, Godot ; arguments `outils`, `modeles`, `sans_pause`, `a_blanc`) ;
  `installation\construire.bat` construit `dist\Pytheas\Pytheas.exe` avec PyInstaller (bibliothèque copiée à côté ;
  `config_locale.toml` et `enregistrements\` déjà présents gardés) et `Phileas.exe` par l'export Godot quand les modèles d'export sont
  installés (`installer_godot.bat modeles`). Nouvel extra `construction` (PyInstaller).
- **Corrections** : `installer_godot.bat` en ASCII pur, comme les autres `.bat` ; aide du banc d'essais et dossier
  de ses rapports corrects dans l'exécutable construit.

**Mesures** (Ryzen 5 5500U, pendant que d'autres calculs tournaient) : publication d'un état 100 µs (556 octets
pour un navire) ; ordre → accusé 0,6 ms en médiane ; ordre → effet visible dans les états 64 ms en médiane,
113 ms au plus à ×1 (un pas plus une période de publication) ; chargement d'un exercice 10 à 20 ms ; message
`zone` de la zone d'essai 6,9 ko ; mouvement interpolé à 60 images par seconde avec 20 ms de gigue : écart de
déplacement par image de 5 % au plus. `dist\Pytheas` pèse environ 80 Mo (matplotlib compris, pour
`banc_essais --tracer`).

**Essais** : 432 essais Python (dont le serveur réel, le lanceur réel arrêté par Ctrl+Break et le vrai Ctrl+C de
console) et 193 vérifications GDScript dans Godot 4.7.2, poste contre le vrai serveur compris. Revue transversale
adversariale du jalon intégré (protocole, concurrence, géométrie, chaîne Windows, poste) : 15 défauts confirmés,
tous corrigés et revérifiés. Route fond publiée égale à la route tirée des positions publiées à 0,001° près, en
giration comme en ligne droite.

**Limites connues** : au-delà d'environ 17 navires, l'état ne tient plus dans un datagramme (découpage au jalon du
trafic) ; la profondeur d'une zone est publiée mais la physique reste en eau profonde (petits fonds : J6) ; pas
d'échouage physique (alerte seulement : le navire traverse la terre) ; pas encore de prédicteur de manœuvre (le
vecteur de la carte est le vecteur vitesse fond de 6 min, droit) ; fermer la fenêtre console du lanceur coupe le serveur sans `fin` (le poste
se reconnecte, l'objet tâche ferme le reste) ; l'export de `Phileas.exe` n'a été essayé qu'avec un modèle de
substitution, faute de modèles d'export installés.

---

## 0.2.1 — 26/10/2026 — Jalon J1 clos : KVLCC2 en eau profonde

J1 clos avec 18 grandeurs sur 20 dans les tolérances de l'article (±3 %, ±1°) et tous les critères OMI
tenus ; les deux écarts restants sont consignés, sans retouche d'aucun coefficient publié. Une revue
indépendante du modèle (coque, hélice, safran, banc), équation par équation contre l'article, n'a trouvé
aucune erreur de formule.

- **Vitesse de barre** : 2,34 °/s à l'échelle réelle et 15,8 °/s pour la maquette L7, valeurs des données
  officielles de SIMMAN 2008 (FORCE Technology, page « Geometry and Conditions » du KVLCC2), identiques aux
  rampes de barre des figures 14, 16 et 17 de l'article, et cohérentes entre elles par similitude de Froude.
  Le texte de l'article (§ 5.1) donne 1,76 °/s : valeur contredite par ses propres figures et non conforme à
  SOLAS II-1/29 (35° → 30° en 37 s) ; divergence consignée dans `navire.toml`.
- **Maquette L7** : vitesse d'essai au nombre de Froude exact du navire réel à 15,5 nœuds (0,1423426,
  U₀ = 1,1793 m/s) au lieu de l'arrondi 0,142.
- **Sources** : R′₀ = 0,022 vient du tableau 2 de l'article (maquette L3 des essais captifs), et non du
  tableau 3 ; numéros d'équations de la coque rétablis.

**Résultats** (pas de 20 ms) :

| Grandeur | Maquette L7 : calculé / publié | Échelle réelle : calculé / publié |
|---|---|---|
| A′_D, +35° / −35° | 3,23 / 3,31 · 3,25 / 3,26 | **3,51 / 3,62 (−3,1 %)** · 3,57 / 3,56 |
| D′_T, +35° / −35° | 3,27 / 3,36 · 3,26 / 3,26 | **3,54 / 3,71 (−4,5 %)** · 3,59 / 3,59 |
| Zig-zag +10/+10 (1er / 2e) | 5,2 / 5,2 · 15,1 / 15,8 | 5,8 / 5,8 · 20,0 / 20,5 |
| Zig-zag −10/−10 (1er / 2e) | 7,5 / 7,6 · 9,6 / 10,2 | 8,7 / 8,8 · 12,0 / 12,6 |
| Zig-zag +20/+20 (1er) | 10,8 / 10,9 | 11,8 / 11,8 |
| Zig-zag −20/−20 (1er) | 14,3 / 14,5 | 16,4 / 16,1 |

**Écarts consignés** : giration de 35° sur tribord à l'échelle réelle, avance −3,1 % et diamètre tactique
−4,5 %. La giration sur bâbord colle à 0,2 % près ; l'article donne une giration sur tribord plus large que
sur bâbord, le modèle la donne un peu plus serrée, aux deux échelles. Cause non établie (piste : termes qui
dépendent du bord, sillage de l'hélice C₂ et redressement de l'écoulement au safran γ_R) ; diagnostic
reporté au jalon J2. Sur la maquette, la même tendance laisse une marge faible (−2,5 % et −2,8 %).

**Coût d'un pas complet** (4 évaluations, 4 modules), mesuré seul sur un Ryzen 5 5500U : **277 µs** pour un
navire, soit ×72 en accéléré ; 1 navire joué + 20 cibles demandent environ 6 ms par pas de 20 ms. Les
720 µs indiqués pour la 0.2.0 avaient été mesurés pendant que d'autres calculs tournaient en parallèle.

---

## 0.2.0 — 26/10/2026 — Jalon J1 en cours : KVLCC2 en eau profonde

Premier navire : le KVLCC2 manœuvre dans le banc d'essais, en 3DDL, avec le modèle MMG standard
(Yasukawa et Yoshimura 2015). Jalon pas encore clos : 15 grandeurs sur 20 dans les tolérances.

- **Coque MMG** (`physique/coque_mmg.py`) : efforts sur la vitesse relative à l'eau ; résistance R′₀
  extrapolée de la maquette des essais captifs (L3) à l'échelle du navire par le frottement de Schoenherr,
  comme dans l'article (§ 5.1, 5.3) ; traitement provisoire des très basses vitesses jusqu'à J4.
- **Machine** (régime constant), **hélice FPP** (premier quadrant, sillage en giration), **safran** MMG et
  **appareil à gouverner** à vitesse limitée (`machine.py`, `helices.py`, `safrans.py`).
- **Assemblage d'un navire** (`pytheas/serveur/navire.py`) depuis `navire.toml` ; contrat des commandes,
  actionneurs et grandeurs partagées entre modules fixé dans le registre.
- **Navires** `kvlcc2` (échelle réelle) et `kvlcc2_l7` (maquette L7) : toutes les données de l'article,
  sourcées ; valeurs non publiées marquées ESTIME.
- **Banc d'essais** (`python -m pytheas.banc_essais`) : point d'autopropulsion, giration ±35°, zig-zag
  ±10/10 et ±20/20, giration initiale, comparaison aux valeurs publiées et aux critères OMI, rapport et
  graphiques.
- Les efforts utilisent la masse volumique de l'eau où se trouve le navire ; la masse du navire, celle de
  son chargement.

**Résultats** (pas de 20 ms ; tolérances ±3 % et ±1° ; écarts consignés sans retouche des coefficients) :

| Grandeur | Maquette L7 : calculé / publié | Échelle réelle : calculé / publié |
|---|---|---|
| A′_D, +35° / −35° | 3,28 / 3,31 · 3,30 / 3,26 | 3,56 / 3,62 · 3,62 / 3,56 |
| D′_T, +35° / −35° | 3,27 / 3,36 · 3,26 / 3,26 | **3,55 / 3,71 (−4,4 %)** · 3,60 / 3,59 |
| Zig-zag +10/+10 (1er / 2e) | 5,6 / 5,2 · 15,9 / 15,8 | 6,2 / 5,8 · 21,0 / 20,5 |
| Zig-zag −10/−10 (1er / 2e) | 8,0 / 7,6 · 10,2 / 10,2 | 9,3 / 8,8 · 12,7 / 12,6 |
| Zig-zag +20/+20 (1er) | **12,2 / 10,9 (+1,3°)** | **13,1 / 11,8 (+1,3°)** |
| Zig-zag −20/−20 (1er) | **15,9 / 14,5 (+1,4°)** | **18,1 / 16,1 (+2,0°)** |

Critères OMI à l'échelle réelle : tous tenus. Coût d'un pas complet (4 évaluations, 4 modules) : environ
720 µs pour un navire, soit ×28 en accéléré : sous l'objectif de ×50, optimisation à prévoir.

---

## 0.1.0 — 25/10/2026 — Jalon J0, fondations

Première version : le socle sur lequel la physique sera construite. Pas encore de navire jouable.

- **État et contrat des modules** (`pytheas/commun/types.py`) : `EtatNavire` 6DDL (`eta`, `nu`,
  `actionneurs`, `discrets`, `aleas`) avec copie et empreinte au bit près ; `Commandes`, `Efforts`,
  `EnvironnementLocal` ; contrat `ModuleForces` (fonctions pures, contexte partagé).
- **Registre des modules** (`pytheas/serveur/physique/__init__.py`) : ordre d'évaluation fixé,
  désactivation par configuration.
- **Intégrateur RK4 6DDL** (`pytheas/serveur/integrateur.py`) : cinématique complète, corps rigide sur la
  vitesse fond, masse ajoutée et hydrodynamique sur la vitesse relative à l'eau, termes C_A\* du MMG,
  degrés de liberté gelés exactement nuls, cap intégré sans bornes, actionneurs intégrés par le même RK4.
- **Monde et boucle temps réel** (`monde.py`, `boucle.py`) : pas fixe de 20 ms, commandes appliquées au
  début du pas et journalisées, sauvegarde et restauration, thread dédié avec rattrapage, accélération
  ×1 à ×20, pause.
- **Générateurs aléatoires** (`pytheas/commun/aleas.py`) : un par sous-système et par navire, état
  sauvegardable.
- **Géodésie** (`pytheas/commun/geo.py`) : transverse de Mercator locale, série de Krüger d'ordre 6,
  convergence des méridiens, conversions de cap. Écart à PROJ sur ±30 km : 3 nm en position,
  3·10⁻¹¹ ° en convergence.
- **Format `navire.toml`** (`pytheas/commun/bibliotheque.py`) et premier fichier `bibliotheque/navires/kvlcc2/`
  (identité, dimensions, masse).
- **Phileas** : squelette Godot 4.7 (`phileas/project.godot`), conversion de repère unique
  (`phileas/socle/repere.gd`).
- **Installation** : `installation/installer_godot.bat` (Godot 4.7.2, empreinte SHA-512 vérifiée).
- `pyproject.toml` (extras serveur, outils, banc, gnomon, dev), `config_locale.exemple.toml`, `.gitignore`,
  `.gitattributes`.

**Mesures consignées** (Python 3.14.7, numpy 2.5.4, Windows 11, un seul navire) :

| Configuration | Coût d'un pas RK4 (4 évaluations) |
|---|---|
| Corps libre 3DDL, sans module | 155 µs |
| 3DDL, 3 modules d'essai (dont un état discret) | 310 µs |
| 6DDL, 3 modules d'essai | 309 µs |

Boucle temps réel : 2,98 s simulées pour 3,00 s d'horloge à ×1, 39,96 s pour 2,01 s à ×20.
