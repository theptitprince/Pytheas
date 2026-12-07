# Consignes au propre (décisions du 16/11/2026 sur le monde) : compte rendu

Seuls les documents de `docs\` ont été touchés, par remplacements précis. Aucun § n'a été renuméroté, aucun fichier n'a été créé. Chaque document garde ses « Questions ouvertes » et ses « Références ». Tous les fichiers sont en UTF-8 sans BOM, avec leurs fins de ligne d'origine.

## 30_monde.md (168,7 ko → 139,2 ko)

**Réécrit pour suivre les décisions**
- § 7.1 et § 7.2 : un seul monde en tuiles, la base et des zones fines, un maître par lieu (plusieurs maîtres jointifs possibles par zone). Principe 3 : « le Lego se fait par tuiles ».
- § 7.3.4 : `HEIGHT` est une cote au-dessus de la PM95, bâti compris. La règle « un port, un zéro » (13/11) est sortie de l'« À faire » et posée ici.
- § 7.3.5 : U2 à U6 rattachées aux niveaux 9 à 16. Une cellule par bande et par zone.
- § 7.3.6 : grilles livrées au pas de leur niveau (« à confirmer ») et MNT maître à 5 m. Les pas de 10 m et 25 m et la ligne « patchs 5 m » sont retirés. L'ancien découpage est dit comme état réel.
- § 7.4.1 : le tracé du squelette part d'OSM (décision 9). Le mot « fenêtre » est retiré.
- § 7.5, phrase d'ouverture : la mention « § à mettre en accord » est remplacée par l'état réel (`le_havre` et `port_2000` encore à l'ancien découpage, jouables jusqu'à leur régénération). C'est la seule retouche du § 7.5.
- § 7.6 à § 7.10 : les règles tirées du Havre et de Port 2000 sont posées à leur place, chacune en une phrase, et l'état est retiré :
  - § 7.4.2 : lecture du plan en six points, et « on garde shom » contre le LiDAR ;
  - § 7.6.3 : corrections du squelette, quai de bassin à flot, bandes de quai, limite commune de deux maîtres ;
  - § 7.6.4 : contrôles, `sans_voisines_hors_patch`, sommets alignés, `fonds.caler`, portiques et réservoirs que garde le MNT ;
  - § 7.6.5 : règles de l'étape 6, portée par analogie, `HEIGHT` des feux portés par un amer, pose d'un amer hors du contour ;
  - § 7.8.1, étape 7 : élancement du bâti ; l'historique des passerelles et du pont est retiré ;
  - § 7.8.1, étapes 8 à 12 : production depuis les maîtres gelés, « rien ne se crée deux fois », habillage, petites échelles (fond du port), paquet ;
  - § 7.8.3 : titres de cellule ;
  - § 7.8.4 : `manifeste.json` couvre tout le monde ;
  - § 7.10.1 : règles de la recette.
- « Rectangle » remplacé par « tuiles de la zone » partout où il était la limite de production (`non_repris`, bâti, aide hors contour, M_COVR). Fiche de zone : tuiles, contour du maître, classement des bassins.
- § 7.11.1 : `<maître>/` et `build/paquet/`.
- § 7.12.1 : manifeste livré. Tuiles `z/x/y`. `bathy/` par tuile, la plus fine l'emportant. Ancien chemin des tuiles dit comme état réel.
- § 7.13 : la zone pilote est l'embouchure de la Seine. La base de la phase 0 est une tuile de niveau 9. Le critère « conversions testées dans les deux sens » est coché : Lambert contrôlé contre PROJ et fusionné, d'après l'ancien À faire et CLAUDE.md.
- § 7.14 : seize décisions (décisions closes reportées dans le tableau) et deux points ouverts.
- § 7.15 : Maître, Base et Patch redéfinis (Patch = emprise d'un maître, qui n'est plus la limite de production). Ajout de Pyramide, Zone fine et Anneau de raccord.
- § 7.16 : état réel (zones en édition 3, ancien découpage, carte, radar, fond au pied des ouvrages, faces de quai). Correction de « transverse de Mercator » et de « seule zone ». Deux caractères parasites corrigés (`carte\rendu_s57` et `chantiers\amers_3d`).

**À faire**
- 0.28.0 : il reste la variation WMM, le module marée avec la liste des ports, et la base (tuile de niveau 9, à son rang dans la pyramide). Retirés parce que faits ou devenus caducs : Lambert, FIDN séquentiels, registre, bâti générique de la base, générateur rodé sur le maître d'essai.
- 0.29.0 : la liste « Pyramide » passe en tête (son étape 1, la mise en accord des consignes, est faite ; il reste les pas). Le reste est rangé par maître : Le Havre, édition 4, Port 2000, relief, monde de l'embouchure, classement des bassins, estuaire de la Seine, Antifer, amers 3D. Les items durables sont gardés. Retirés :
  - l'historique des étapes 1 à 12 du Havre et de Port 2000 ;
  - les essais de modèles d'agents ;
  - la décision « zone à part `port_2000` » et la règle du bassin de décor du 14/11, remplacées par le § 7.5.2 ;
  - l'arrêt de séance ;
  - les points clos et les doublons de questions.
- 0.32.0 : « zones fines suivantes ». Le point « Port 2000 seulement » est retiré. La grille radar est faite par tuile de la pyramide.

**Gardé dans le doute**
- Liste « à trancher » du Havre (peut-être réglée en éditions 2 et 3).
- Écarts des modèles d'ETDEL (montrés ou non au gel 4) et rattachement des fronts Perret.
- « Liste des ports de marée ».
- Faces de quais encore « à livrer » (§ 7.12.1, § 7.12.5), alors que Pytheas les lit dans les cellules.
- § 7.9.3 : « le reste garde le bâti générique » (zones fines).
- § 7.8.4 : `build/godot/` ne porte qu'une zone ; étape 5, copie dans `monde\<zone>\`.

**Questions ouvertes**
- Retirées : 1, 6, 9 (closes) ; 3 (emprise de la zone pilote, décision 5) ; 12 (scénarios de marée produits, valeurs au § 7.3.4) ; 25 et 28 (décision 9) ; 31 (contour du Havre devenu limite interne, gels validés).
- Réécrites : 2 (budgets seuls) et 27 (fondu dans l'anneau de raccord).
- Ajoutée : 33 (FIDN de plusieurs maîtres, reprise de l'ancien À faire de Port 2000).
- Restent : 2, 4, 5, 7, 8, 10, 11, 13 à 24, 26, 27, 29, 30, 32, 33.

## Autres documents
- **00_cadre** § 1 (le monde) : un seul monde en tuiles, base et zones fines, l'embouchure d'abord.
- **10_physique** § 5.8 :
  - grilles des fonds par tuile, la plus fine l'emportant, et état réel ;
  - « un port, un zéro » renvoie au § 7.3.4 et non plus au § 7.13.2 ;
  - la ligne 638, seule ligne en LF dans un fichier en CRLF, est passée en CRLF par l'outil (sans autre effet).
- **50_postes** :
  - § 11.2 : tuiles `z/x/y` aux niveaux 9 à 16, avec l'ancien découpage dit comme état réel ; anneaux par niveau ;
  - § 11.3 : toutes les cellules du monde (aujourd'hui, toutes les zones de `monde\`) et affichage en Mercator directe ;
  - § 10.2 : carte en Mercator directe ;
  - À faire 0.29.0 : chargement des tuiles par niveau ;
  - titre 0.32.0.
- **90_organisation** :
  - § 14.1 : `maitres/`, base et maîtres des zones fines ;
  - § 15 : ligne « Monde » ; 0.28.0 avec la base sur une tuile de niveau 9 ; 0.29.0 avec la pyramide et un seul monde ; 0.32.0 « zones fines suivantes ».
- **20_instruments** : rien de caduc (radar « niveaux grossiers des tuiles » et « U5, U4, U3 » restent justes).
- **Périmés, mais pour d'autres raisons que les décisions, laissés tels quels** :
  - 20, À faire 0.28.0 (« plan propre à chaque zone ») ;
  - 00, À faire (Lambert « à fusionner », l. 337) ;
  - 90, À faire 0.25.0 et 0.28.0, et ligne « État » du § 15 ;
  - 00, l. 125 et 249 (« une zone par exercice », `monde\<zone>\`), en attente de la disposition du monde unique.

## Anciens termes encore présents, et pourquoi
- « 1 km », « 2, 4 et 8 km », « rectangle » : état réel des zones livrées et de la fiche d'aujourd'hui (§ 7.5, § 7.8.1 tables, § 7.12.1, § 7.16, 50 § 11.2). « Rectangle » désigne aussi l'emprise de la cellule (§ 7.8.3, sens valable) et revient dans l'ordre de reprise « à la place du rectangle ».
- « bande de raccord » : seulement dans le § 7.5.2 de référence (« remplace la bande… »).
- « bâti générique » : § 7.5.2 (texte de la décision), `x3d_gabarit` (§ 7.6.2), § 7.9.3 et § 7.9.6 (banque, zones fines), références à `bridge_command.md`.
- « patch » : redéfini au glossaire comme l'emprise d'un maître ; employé dans ce sens par la recette (« dans/hors du patch ») et dans des clés de fiche (`hors_patch`, `sans_voisines_hors_patch`).
- « U2 », « U3 » : bandes S-57, rattachées aux niveaux au § 7.3.5 (30, 20 § 6, 90 § 15).
- « fenêtre » : seulement au sens de fenêtre d'écran, de fenêtre LiDAR ou de fenêtres dessinées sur les façades. Il ne reste ni « fenêtre de la baie de Seine », ni « fenêtres A à F », ni « contour du patch ».
- `docs\recherches\` n'a pas été touché : ce sont des notes de source.

## À corriger dans CLAUDE.md (non modifié)
- « Jalon en cours » :
  - `port_2000` est en édition 3, pas 2 ;
  - « un seul monde pour Le Havre et Port 2000… » et « zones multiples suspendues, à reparler avec ETDEL » sont tranchés par les décisions du 16/11 (pyramide, un seul monde, § 7.5) ;
  - « base étendue » est remplacée par la base par tuile de niveau 9 ;
  - le chemin `.claude\taches\monde_compose_plan.md` contient une tabulation parasite.
- Règle 10 : « un maître par zone » devient « un maître par lieu, un ou plusieurs maîtres jointifs par zone fine ».

## Contradictions ou manques dans les décisions
1. « Une cellule par bande et par zone » (décision 8, § 7.5.2) contredit l'ordre de reprise, étape 2 : « les quatre cellules dans un seul `ecdis/ENC_ROOT` » (deux cellules par bande dans la même zone). Le texte est laissé tel quel.
2. Bassins à flot « hors programme » (13/11, § 7.5.2) contre « Le Havre complet » et la règle par bassin. Port 2000 contient déjà les bassins à flot Bellot et de l'Eure.
3. Seine, décisions du 15/11 (Honfleur hors de la zone, tronçons T1 à T4 en zones à part) contre celles du 16/11 (Honfleur et la Seine jusqu'à Port-Jérôme dans l'embouchure). Le 16/11 est appliqué. Le contour de l'estuaire gelé au gel 1 suit l'ancienne limite.
4. Rien ne dit comment le monde unique se range et se sert dans Pytheas : `monde\<zone>\`, `[simulation] zone` du scénario, « une zone par exercice » (00 § 4), ECDIS « toutes les zones de `monde\` ».
5. La base est au jalon 0.28.0 (§ 15) mais vient en étape 3 de la pyramide, après le générateur (0.29.0). Le contenu du jalon est à valider par ETDEL.
6. Les pas des niveaux 15 et 16 (3 m et 1,5 m) sont plus fins que le MNT maître (5 m). Le niveau 13 (12 m) est imposé aux chenaux dragués, où la physique lit les fonds : les pas sont à confirmer avec cela en vue.
7. U6 est compilée au 1:4 000 (§ 7.3.5) quand le niveau 16 est au 1:5 500 (§ 7.5.1).

## Références
### Documents utilisés
- `.claude/taches/consignes_au_propre.md` (la tâche) ; `D:\CLAUDE_CODE\_SIMU\CLAUDE.md`.
- `docs/90_organisation.md` § 14.2 ; `docs/30_monde.md` en entier ; `docs/00_cadre.md`, `10_physique.md`, `20_instruments.md`, `50_postes.md` (passages du monde).
- Sauvegarde `scratchpad\consignes_avant_2026-11-16\` (comparaison des titres et des fins de ligne).
- `.claude/taches/journal/monde_antifer.md` et `monde_seine.md` (états de reprise).
- `Pytheas\CHANGELOG.md`, section « En cours » (ce qui est fait côté Pytheas et Phileas).
### Documents utiles
- `docs/recherches/bridge_command.md` (grille radar, bâti générique).
- Journaux `monde_le_havre_*` et `monde_port_2000_*` (historique retiré des consignes).
