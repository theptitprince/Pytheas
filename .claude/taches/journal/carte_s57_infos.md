<!-- ETDEL © 2026 — compte rendu de la tâche carte_s57_infos (agent instructeur) -->
# Carte S-57 du poste instructeur : sondes, textes et choix des informations (14/11/2026)
Aucun commit. Modifiés : `Phileas/instructeur/carte_marine/carte_marine.gd`, `Phileas/instructeur/instructeur.gd` (barre de la carte). Pytheas, `docs/` et `Phileas/poste/` non touchés. Scripts d'essai hors projet : `C:\Users\Etienne\AppData\Local\Temp\claude\336006df4e0be72a\e2e7763c-28dd-4a3e-ab58-77b6f17ef060\scratchpad\s57\` (`pilote.gd` : captures pilotées ; `essai_reglages.gd` : choix gardé puis relu).

**Cause.** Seuils d'échelle propres au poste, en px logiques par mètre et sans lien avec la carte : sondes au-dessus de `ECHELLE_SONDES` (0,025), noms **et caractères des feux** au-dessus de `ECHELLE_NOMS` (0,06). Sur la vue d'ensemble de la zone d'essai, l'échelle logique est de **0,0249 px/m** : la fenêtre de 1 600 px est à l'échelle de texte 1,25, donc 0,031 px/m sur la capture et 0,0249 en px logiques. Les sondes étaient donc juste sous leur seuil, les textes 2,4 fois en dessous. Mesuré avant correction par une capture pilotée : en zoomant (0,075 et 0,2 px/m), sondes et textes s'écrivaient bien. Le reste est hors de cause : SCAMIN absent de la cellule (`scamin_sondes` 0, aucun point avec SCAMIN), couleurs lisibles (SNDG1 gris sur DEPDW), police et image de la couche correctes, emprise exacte. Seule la place réservée était incomplète : les symboles ne prenaient pas la leur, et une sonde pouvait s'écrire sur une bouée.

**Corrections** (`carte_marine.gd`) :
- **Seuils retirés** (`ECHELLE_SONDES`, `ECHELLE_NOMS`). Sondes et textes s'écrivent à toute échelle où leur cellule est dessinée, comme sur un ECDIS. Ils ne sont retirés que par le SCAMIN (S-52) et le manque de place : déjà `ECART_SONDES` 30 px et aucun chevauchement. Aucun nouveau seuil d'échelle.
- **Place des symboles** : bouées et balises (corps, voyant, flottaison : 14 × 23 px), amers, postes et petits symboles (12 × 12 px) prennent leur place avant les textes et les sondes (`cadre_symbole`, `_reserver`). L'éclat et les secteurs des feux restent libres : le caractère du feu s'écrit à côté de l'éclat.
- **Sondes généralisées au plus faible** : dans chaque bloc, les sondes sont rangées de la plus faible à la plus forte ; là où la place manque, la plus faible est écrite. Une cote découvrante, que le poste n'écrit pas, ne prend plus de case. Sur la vue d'ensemble, les hauts-fonds (12₈, 14₇, 23₇) apparaissent au lieu d'une grille de « 100 ».
- **Valeurs des isobathes** (VALDCO) écrites sur leur ligne, au style des sondes, tous les `PAS_VALEURS_ISOBATHES` = 300 px de ligne à l'écran (`# ESTIME`, choix d'affichage : environ 8 cm à 0,28 mm le pixel). Elles passent après les textes et avant les sondes, sans chevauchement.

**Choix des informations affichées** : cases sur une deuxième ligne de la barre de la carte, sous « Teintes (m) » ; à 1 600 × 900 et 125 %, la carte ne fait que 636 px logiques et une seule ligne déborderait. Toutes cochées au départ :
- « Sondes » ;
- « Isobathes » : lignes et valeurs. L'isobathe de sécurité resterait tracée si elle était marquée (base d'affichage) ; au poste instructeur, elle ne l'est pas ;
- « Balisage » : bouées, balises, voyants, éclats et secteurs des feux, **avec leurs noms et caractères**, le texte suivant son objet comme sur un ECDIS ;
- « Feux » : caractères abrégés ;
- « Noms » : OBJNAM des marques, amers et lieux.

Libellés et infobulles en français (`CarteMarine.CATEGORIES`). Le choix est gardé côté poste dans `user://carte_marine.cfg`, section `affichage`, sur le modèle de `user://environnement.cfg`. Il n'est pas écrit avec `--sans-reglages` ni `--capture`, et un fichier absent ou invalide laisse tout montré. Je n'ai pas ajouté de case « Limites » (tirets réglementaires, câbles, chenaux) : le rendu sait les distinguer, à proposer si ETDEL le veut.

**Vérifications** :
- `godot --headless --path Phileas --import` : code 0, aucune erreur.
- Serveur réel (`python -m pytheas.serveur … --port-tcp 0 --port-udp 0 --sans-journaux --sans-nmea --cle-fichier <scratchpad>`), arrêté chaque fois par son PID (`taskkill /PID <lanceur> /T`).
- Poste instructeur sans écran contre lui, `--quitter-apres 12` : **0 « SCRIPT ERROR »**, bilan `connecte=true … erreurs=0`. Captures pilotées, fenêtre qui se ferme seule : 0 « SCRIPT ERROR ».
- Choix gardé : écrit puis relu par une nouvelle carte (`sondes=false feux=false noms=true`), essai OK.
- Captures dans `D:\CLAUDE_CODE\_SIMU\captures\instructeur\` :
  - `carte_s57_infos_ensemble.png` : vue d'ensemble, 0,0249 px/m, environ 1:143 000, toutes cases cochées ;
  - `carte_s57_infos_zoom.png` : 0,075 px/m, environ 1:48 000 ;
  - `carte_s57_infos_zoom_sans_sondes.png` ;
  - `carte_s57_infos_ensemble_sans_sondes.png`.

  Balisage et isobathes décochés, feux et noms décochés : regardés dans le scratchpad, conformes.

**Ce que j'y vois encore** (non corrigé) :
- Vue d'ensemble chargée : la cellule d'essai, au 1:12 000, a 1 421 sondes en grille d'environ 640 m, vue ici à 12 fois son échelle ; l'espacement à 30 px est l'existant. La case « Sondes » sert à l'alléger.
- Textes coupés au bord droit de la carte par la colonne Environnement (Iso.W.4s, Clocher…), comme au bord d'une carte papier.
- À la vue d'ensemble, une partie des noms du chenal (Passe 1…10) et des caractères de feux manque faute de place ; certains caractères se posent sur une place secondaire, loin de l'éclat.
- La valeur d'une isobathe est écrite sur sa ligne, sans coupure du trait ; elle reste lisible, même sur le bleu DEPVS (« 5 »).
- Une sonde peut couper un tireté (alignement), comme avant.
- La barre de la carte fait environ 415 px logiques : sous environ 580 px de largeur de carte, elle recouvrirait le badge « N grille » (colonne Environnement ouverte dans une fenêtre étroite).

**Pour Pytheas (non fait)** : rien d'obligatoire. La cellule d'essai n'a aucun SCAMIN ; les cellules produites par Monde en auront (UOC 4.4.0, tableau 2.5) et alors le poste les respecte. Si l'on veut une généralisation des sondes sur toute la cellule plutôt que par bloc de 2 km, `rendu_s57.py` pourrait les ranger au plus faible avant l'écriture.

**Pour `docs/50_postes.md` § 10.2 « Carte »** (à l'agent principal) : sondes et textes à toute échelle où la cellule est dessinée, retirés seulement par le SCAMIN et la place ; cases « Sondes, Isobathes, Balisage, Feux, Noms », toutes cochées au départ, choix gardé dans `user://carte_marine.cfg` ; sondes généralisées au plus faible ; valeurs des isobathes sur leur ligne.

**À essayer par ETDEL** : vue d'ensemble puis zoom sur la zone d'essai, chaque case. Dire si la densité des sondes de la vue d'ensemble convient (espacement 30 px), si les valeurs d'isobathes doivent avoir leur propre case, et s'il veut une case « Limites ».

## Références
### Documents utilisés
- `docs/00_cadre.md`, `docs/90_organisation.md`, `docs/50_postes.md` § 10.2 (« Carte »), `docs/30_monde.md` (SCAMIN, UOC 4.4.0).
- `Pytheas/pytheas/outils/rendu_s57.py` (en-tête : format du rendu) ; `Pytheas/monde/essai/paquet/carte/rendu_s57/XX5ESSAI.json`.
- `Phileas/instructeur/carte_marine/carte_marine.gd`, `Phileas/instructeur/instructeur.gd`, `Phileas/poste/carte_2d.gd`, `Phileas/socle/echelle_texte.gd`, `Phileas/socle/reglages_locaux.gd`, `Phileas/poste/environnement.gd` (modèle de réglage gardé).
- `captures/instructeur/remarques_14_11_carte_s57_general.png`.
### Documents utiles
- OHI S-52, Bibliothèque de présentation : catégories d'affichage, groupes de textes, SCAMIN.
- OHI S-4 : généralisation des sondes sur les cartes marines.
- OMI MSC.232(82), normes de fonctionnement des ECDIS : base d'affichage (isobathe de sécurité).
