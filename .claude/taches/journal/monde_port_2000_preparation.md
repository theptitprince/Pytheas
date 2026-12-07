<!-- ETDEL © 2026 — compte rendu de la tâche monde_port_2000_preparation (agent monde_s57) -->
# Port 2000 : préparation (agent monde_s57, 13/11/2026)
Je n'ai fait que lire et mesurer : aucune modification dans les dépôts ni dans `sources/`, aucun téléchargement. Mes scripts et mes sorties sont dans `C:\Users\Etienne\AppData\Local\Temp\claude\3148a620a0928fbc\989c07e0-c1d9-479e-9940-accd38c59b95\scratchpad\port_2000\` : `mesures.py`, `inventaire.py`, `portiques.py`, leurs `.json` et `contours.toml` (sommets des contours). **Vue d'ensemble** (BD ORTHO avec les contours proposés) : `...\scratchpad\port_2000\vue_ensemble_contours.png`.

**1. Emprise.** D'après OSM (extrait du 02/11/2026) et la BD ORTHO du décor :
- La darse est le bassin Hubert Raoul-Duval de la maquette d'ETDEL (354,7 ha d'eau OSM). Elle s'étend entre le quai du Havre (way/261472407, 3 674 m) et la digue François le Chevalier (way/230150032, axe d'environ 5,5 km). Sa largeur va de 434 à 698 m. Au Sud, la digue fait un renflement (cercle d'évitage) qui la porte à 844 m du quai.
- L'entrée est à l'Ouest. Elle mesure 310 m, entre la tête de la digue (Oc G 4s) et la jetée de la CIM (Oc R 4s).
- Terminaux : TNMSC, TPO et Terminal de France.
- L'accès se fait par la branche à 133° du chenal (15,0 m). Le pilote la porte jusqu'à x = 603 800 (`LHV-DRGARE-0001`).
- **Port 2000 est entièrement hors du rectangle du pilote**, au Sud de y = 470 000.

Trois contours, en Lambert Manche (sommets dans `contours.toml`) :
- **A** : darse, digue et 250 m au large, terre-pleins jusqu'à mi-distance des réservoirs de la CIM, accès depuis x = 603 300.
  - Surface : 886 ha (eau 584, terre 288, digue 13).
  - Raccord avec le pilote : 500 m de limite commune sur y = 470 000.
  - Rectangle de 21 tuiles, disjoint de celui du pilote.
  - Ce qu'il laisse : un coin de 46,9 ha hors de tout patch (rive Sud-Ouest de la CIM, bouée LH20, 280 m de la limite Nord-Est du chenal).
- **B** : A plus ce coin, en reprenant les sommets du pilote (603 800/470 400 et 604 141,62/470 905,98).
  - Surface : 933 ha. Limite commune avec le pilote : 900 m.
  - Il prend 47 ha dans le rectangle du pilote. Son rectangle (x de 603 à 610 km, y de 467 à 471 km, 28 tuiles) recouvre 3 tuiles du pilote.
- **C** : B plus l'estuaire jusqu'à 150 m de la digue Basse du Nord.
  - Surface : 1 834 ha, dont 1 522 d'eau, surtout de l'estran sans usage nautique.

**Mon choix : B**, parce qu'il garde un chenal continu et la bouée LH20, que le pilote a écartée (« LH19 et LH20, de Port 2000, ne sont pas reprises »).

**2. Une zone ou deux.** Dans le code, tout se règle par la zone : fiche, `maitres/<zone>`, repères `<zone>-gel-n`, aperçus, paquet. En revanche, `build/godot` ne porte qu'une zone à la fois, et Pytheas ne charge qu'un `monde\<zone>`.
- **Étendre `le_havre`** donne un seul monde, sans couture, mais demande beaucoup :
  - `squelette` n'esquisse qu'un maître entier, et `--ecraser` perd les corrections faites à la main.
  - `ecarts_au_gel` compare tout le maître au repère : chaque objet neuf serait un écart. Il faudrait rouvrir les gels 1 à 4 et rejouer `releve_carte` et `fonds` sur toute l'eau. Au pilote, une retouche avait déplacé 4 024 mailles jusqu'à 1,9 km.
  - La fiche n'a qu'une image `[fonds.carte]`, qu'une boîte `[relief]` et qu'un ZH. Or le ZH du monde vaut −4,79 au site et de −4,82 à −4,94 dans Port 2000 (`maree/ZH.f32`).
- **Une zone à part `port_2000`** garde les outils, à deux adaptations près (points 3 et 6). Le pilote reste intact, les gels repartent de zéro. Deux contreparties :
  - le simulateur charge Port 2000 seul tant qu'aucun assemblage de zones n'est écrit ;
  - avec B, la rangée commune ferait entrer 74 bâtiments et 61 réservoirs de la BD TOPO dans les deux maîtres. On les écarte par `[terre.bati].exclus`, mécanisme qui existe déjà.
- **Recommandation : une zone à part, avec le contour B.**

**3. Sources** (part du contour B couverte) :
- **Déjà là :**
  - BD ORTHO du décor (1 m), RGE ALTI, MNS 2 m, BD TOPO : 100 %.
  - OSM et Geofabrik, balisage du SHOM (17/06/2026), épaves (0 objet), Informations portuaires (2021), HOMONIM : couvrent.
  - Litto3D : dalles sur 84,6 % de B, mais rien sous environ 1,5 m sous le ZH.
  - LiDAR HD à 0,5 m : la fenêtre `radar_port2000` existe.
  - Bibliothèque d'ETDEL : 1 modèle (`poste_de_tete_port_2000`, à 32 m de l'amer du SHOM).
  - Maquette d'ETDEL : fond de la darse à 17,0 m sous le ZH (« déduit ») et couronnement à +5,85 IGN69. Ces valeurs ne servent qu'au contrôle.
- **Manque :**
  - LiDAR HD à 1 m : 0,3 % de B. Accord permanent ; boîte d'environ 6,7 × 3,2 km, soit environ 86 Mo par MNT ou MNS.
  - BD ORTHO à 20 cm : 13,9 % de B ; il faut environ 85 dalles de 400 m. **Accord d'ETDEL requis.**
  - Plan du SHOM à 1 m : 5,1 % de B (0 % de A) ; il faut environ 38 vues au niveau 10 (48 au pilote), prises par l'agent principal. Je n'ai pas établi que le niveau 10 couvre bien Port 2000.
  - Pub 114 et 191 : présentes mais non lues, faute de lecteur PDF dans `.venv`.

**4. Inventaire** (B ; A pareil, sans LH20 ni les 24 réservoirs de la CIM) :
- **SHOM :**
  - 18 feux sur 11 supports : bouées LH19, LH20, LH23, LH25 ; 3 balises latérales ; la cardinale LH21 ; 2 balises spéciales, dont le Q à 4 secteurs du renflement ; 1 amer qui porte le feu directionnel à 5 secteurs de 130,4° à 135,4° (h 31 m).
  - 5 voyants, 24 réservoirs-amers, 0 épave ou obstruction, 0 duc-d'Albe.
  - Postes : 10 (Informations portuaires).
- **Ce qui manque aux sources :**
  - Alignement : aucun à deux feux.
  - Ponts : aucun.
  - Fonds dragués : la branche du chenal ; la mention de la darse et du cercle est à lire sur le plan.
- **OSM :** le quai du Havre, l'appontement Boluda, 1 portique, 20 mâts.
- **BD TOPO :**
  - bâtiments : 45 dans le contour, 864 dans le rectangle ;
  - réservoirs : 30 dans le contour, 143 dans le rectangle ;
  - constructions ponctuelles : 70, dont aucune à moins de 80 m du quai.
- **Portiques :** le MNS à 2 m voit le long du quai 28 groupes d'objets de plus de 50 m. Six de ces groupes font 35 à 117 m de long, donc plusieurs portiques chacun : environ 30 à 35 portiques. C'est une estimation : les portiques bougent, et leurs positions ne concordent pas avec la BD ORTHO.
- **Bibliothèque d'ETDEL :** 6 modèles dans le rectangle. Le seul nouveau est le poste de tête.

**5. Ce que Port 2000 apporte de neuf**
- Une trentaine de portiques, absents des sources : par la règle de l'étape 7 (« ce que les sources ne montrent pas n'entre pas »), ils n'entrent pas au maître. C'est la question 2.
- 298 ha de terre-pleins couverts de piles de conteneurs. Ils relèvent de l'habillage (étape 10) ; la pile de conteneurs est à modéliser pour la banque (§ 7.9.6).
- Une digue de 5,5 km en enrochement. La règle est le talus (demande d'ETDEL du 10/11), coté au quantile 90 % (§ 7.6.3).
- Un chenal et une darse profonds : le relevé ne lit les tranches que jusqu'à « plus de 10 m », le fond dragué se prend à sa mention.
- De l'estran devant l'entrée et le long de la digue : « la carte prime ».
- Un feu directionnel à la place d'un alignement à deux feux : `navigation.py` exige `[navigation].alignement`, il est à adapter.
- Le quai OSM est en `man_made=quay`, que `squelette` ne lit pas (le raccourci est noté dans le code) : à adapter.
- Des navires à quai sur la BD ORTHO et le MNS : à écarter de la détection des portiques. Le quai, lui, se cote au MNT.
- Le ZH varie de 12 cm dans le contour, contre 5 cm au pilote. Par défaut, ZH −4,89 et PM du coefficient 95 à +3,16, lus au centre de la darse.
- Un MNT de 1 400 × 800 mailles, contre 1 200 × 600 au pilote.

**6. Les douze étapes**

| Étape | Outil | Ce qui est à adapter | Ce qu'ETDEL valide | Difficulté |
| --- | --- | --- | --- | --- |
| 1, fiche | `port_2000.toml` | rien | le contour | faible |
| 2, sources | `telecharger_lidar` ; vues du SHOM ; BD ORTHO sur accord | rien | — | faible à moyenne |
| 3, squelette | `squelette` | lire `man_made=quay` | gel 1 | moyenne |
| 4, fonds | `releve_carte`, `fonds` | rien | gel 2 | **forte** |
| 5, maquette | `generer`, `donnees_moteur` | rien | essai : évitage, accostage | moyenne |
| 6, navigation | `navigation` | feu directionnel ; LH19 et LH20 | gel 3 | moyenne |
| 7, terre | `terre`, `bati` | `exclus` de la rangée commune | gel 4, choix des portiques | forte |
| 8, production | outils du pilote | rien | — | moyenne |
| 9, recette | recette croisée | rien | — | faible |
| 10, habillage | `[habillage]` | portiques, piles de conteneurs | rendu | forte |
| 11, petites échelles | `exporteur` (bande 4) | rien | — | faible |
| 12, édition | `paquet` | rien | — | faible |

Au pilote, l'étape 4 (fonds et estran d'après le plan du SHOM) a demandé 8 journaux et au moins 3 relectures corrigées, avec 20, 27, 10 et 7 minutes d'agent ; le gel 2 a été reposé une fois et l'objectif sur les isobathes manqué d'abord (écarts médians de 2,1 et 2,5 m). L'étape 7 a demandé environ 8 passes, et le gel 1 a été rouvert deux fois.

**Questions à ETDEL**
1. Port 2000 en zone à part `port_2000`, avec le contour B ? Défaut : oui.
2. Les portiques en décor de l'étape 10, posés d'après le MNS du LiDAR HD et hors de la cellule ? Défaut : oui (l'autre voie : `CRANES_P` au maître).
3. Télécharger la BD ORTHO à 20 cm sur B (environ 85 dalles) ? Défaut : oui.

## Références
### Documents utilisés
- `.claude/taches/monde_port_2000_preparation.md` ; `.claude/agents/monde_s57.md`.
- `docs/30_monde.md`, § 7.2 à 7.6, 7.8.1, 7.13.2 et questions ouvertes.
- `config/zones/le_havre.toml` ; `outils/monde_s57/` (`squelette.py`, `fonds.py`, `navigation.py`, `terre.py`, `exporteur.py`, `paquet.py`) ; `outils/monde_3d/generer.py`.
- Journaux `monde_le_havre_*`, résumés par un sous-agent.
- Sources (`Monde/sources/`) :
  - OSM (extrait de la baie de Seine) ;
  - IGN : décor de la baie de Seine, LiDAR HD, BD ORTHO 20 cm ;
  - SHOM : Balisage, Épaves, Informations portuaires, Litto3D, cartes raster du Havre, RAM ;
  - `maree/ZH`, `maree/PM95` ;
  - bibliothèque d'ETDEL et sa liste des amers ; maquette LeHavre_Antifer v3.1 (`cotes_fonds_bassins.csv`, `cotes_digues.csv`).
### Documents utiles
- NGA Pub 114 (feu directionnel de Port 2000) et Pub 191 (Port 2000).
- Plan du SHOM au niveau 10 sur Port 2000 (vues à prendre).
- HAROPA Port, caractéristiques nautiques de Port 2000.

## Relecture de l'agent principal (13/11/2026)
- Première tâche de l'essai « agents en Opus 5.5 effort élevé, contrôle en Fable 5.2 » : compte rendu complet, chiffré, sans modification du dépôt (copie de travail propre vérifiée). Vue des contours regardée et envoyée à ETDEL (`captures/monde_port_2000/contours_proposes.png`).
- Non revérifié par moi : les comptes de l'inventaire et les parts de couverture des sources ; ils le seront à l'étape 2.
- Décisions demandées à ETDEL : zone à part et contour ; portiques en décor ou au maître ; accord pour la BD ORTHO à 20 cm.
