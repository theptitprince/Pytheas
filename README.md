<!-- ETDEL © 2026 — page d'accueil du dépôt -->
# Pytheas — simulateur de passerelle et de manœuvre de navires

Simulateur de passerelle et de manœuvre pour navires de commerce, inspiré dans son fonctionnement des simulateurs professionnels (fonctions, pas noms ni interfaces). Un serveur de simulation sans écran, en Python, calcule tout ; des postes en Godot 4 affichent et transmettent les commandes.

**Version courante : 0.29.0** (monde de la Manche en pyramide de tuiles, en cours). Windows 10/11.

> **Ne pas utiliser pour la navigation.** Simulateur d'entraînement ; cartes, sondes, marées et balisage sont des reproductions de simulation.

Principe technique : **Python calcule, Godot affiche.** Tout passe par le réseau, même sur un seul PC.

## Ce que fait le simulateur aujourd'hui

- **Physique** : état 6DDL, intégration RK4 au pas fixe de 20 ms, modèle MMG (coque, hélice, safran), marche arrière et basse vitesse, roulis couplé, petits fonds (corrections h/d, squat de Barrass), contacts (échouage, abordage, défenses). Navire de validation : KVLCC2 ; premier navire joué : ferry du type Côte d'Opale, classe E-Flexer (estimé) ; le banc d'essais rejoue les essais de giration, zig-zag et arrêt contre les valeurs publiées et produit un rapport.
- **Navires** : bibliothèque de navires jouables et de trafic, modèles 3D, fiche PDF de manœuvre par navire générée par le banc d'essais (valeurs du simulateur, estimations marquées).
- **Environnement** : vent et rafales, courant, visibilité, marée prédite à la date de l'exercice, zones de vent, courant et visibilité dessinées par l'instructeur.
- **Instruments et appareils** : GPS, loch Doppler, anémomètre, gyrocompas, compas magnétique, clinomètre, sondeur, transpondeur AIS, pilote automatique ; appareils redessinés d'après leur description publique (AIS, sondeur, afficheur à distance, pilote, automate de signaux, tableau des feux). Les postes d'instruments ne reçoivent que des mesures (NMEA 0183, IEC 61162-450), jamais la vérité.
- **Postes** : conning, vue 3D de la passerelle et des ailerons (jour, crépuscule, nuit, brume, feux), ECDIS, radar (échos calculés depuis l'antenne), cabine à écrans multiples configurable, plusieurs navires joués, une cabine par navire.
- **Poste instructeur** : carte marine S-57, navires et routes de trafic placés d'un clic, environnement réglable à chaud, configurateur de cabine, scénarios, journaux de session et rejeu au bit près.
- **Monde** : produit à part par une chaîne dédiée (cartes S-57, fonds, décor 3D) ; la Manche, zone pilote Le Havre, arrive par étapes.

## Captures

Captures du simulateur tel qu'il est dans `main` (décembre 2026), monde de la Manche, ferry de la classe E-Flexer en route à 8 nœuds (avant son remplacement par le ferry du type Côte d'Opale).

### Passerelle et vue 3D

![Timonerie, chenal du Havre](docs/captures/accueil_2026-12/vue3d_havre_jour.png)
Vue 3D depuis la timonerie de l'E-Flexer dans le chenal d'accès du Havre, la ville et le port devant.

![Timonerie, passe du Havre](docs/captures/accueil_2026-12/vue3d_havre_passe.png)
Arrivée sur la passe du Havre : musoirs des digues Nord et Sud, clocher de l'église Saint-Joseph à gauche.

![Timonerie au crépuscule](docs/captures/accueil_2026-12/vue3d_havre_crepuscule_passe.png)
La même approche au crépuscule, feux des musoirs allumés.

![Aileron bâbord au crépuscule](docs/captures/accueil_2026-12/vue3d_havre_crepuscule_babord.png)
Vue de l'aileron bâbord au crépuscule : cap de la Hève et front de mer du Havre.

![Nuit, champ resserré](docs/captures/accueil_2026-12/vue3d_havre_nuit_jumelles.png)
De nuit depuis l'aileron bâbord, champ resserré à 20° : feux du balisage et du port du Havre.

### Conning, instruments et appareils

![Conning](docs/captures/accueil_2026-12/conning_conduite.png)
Conning, onglet CONNING : gyro, taux de giration, vitesses fond et surface, gîte, régime et pas de chaque ligne, leviers, safrans, propulseurs d'étrave.

![Pilote automatique](docs/captures/accueil_2026-12/conning_pilote.png)
Conning, onglet AUTOPILOT : mode HAND ou AUTO, source du cap (GYRO1, GYRO2, MAG), cap de consigne au clavier, limites de barre et de giration.

![Feux](docs/captures/accueil_2026-12/conning_feux.png)
Conning, onglet LIGHTS : feux de navigation sur la silhouette et le mât, programmes (en route, au mouillage, non maître de sa manœuvre…) et marques de jour.

![Signaux](docs/captures/accueil_2026-12/conning_signaux.png)
Conning, onglet SIGNALS : sifflet, signaux de manœuvre et signaux de brume automatiques.

![Indicateurs](docs/captures/accueil_2026-12/app_indicateurs.png)
Indicateurs d'angle de barre (un par safran) et de taux de giration, comme au plafond de la passerelle.

![Gyrocompas et compas](docs/captures/accueil_2026-12/instrument_gyro.png)
Gyrocompas et compas magnétique : cap, taux de giration, déviation et déclinaison.

![AIS FA-170](docs/captures/accueil_2026-12/app_fa170.png)
Transpondeur AIS à l'image du FA-170 : tracé des cibles autour du navire.

![Sondeur FE-700](docs/captures/accueil_2026-12/app_fe700.png)
Sondeur à l'image du FE-700 : 16,6 m sous les sondes avant et arrière dans le chenal, échelle 20 m, trace du fond.

![Afficheur RD-50](docs/captures/accueil_2026-12/app_rd50.png)
Afficheur à distance à l'image du RD-50, page vent relatif (099°, 7,4 kn).

![GPS GP-170](docs/captures/accueil_2026-12/app_gp170.png)
GPS à l'image du GP-170 : position, vitesse et route fond, date et heure UTC.

![Pilote NAVIPILOT](docs/captures/accueil_2026-12/app_navipilot.png)
Pilote automatique à l'image du NAVIPILOT 4000, en mode HAND, cap du gyro 1, avec son sélecteur de mode de barre.

![Automate de signaux](docs/captures/accueil_2026-12/app_zoellner.png)
Automate de signaux sonores : signaux des règles 34 et 35, période de 120 s.

![Tableau des feux](docs/captures/accueil_2026-12/app_nl95.png)
Tableau des feux de navigation : état de chaque feu sur le synoptique et programmes.

### ECDIS

![ECDIS au Havre](docs/captures/accueil_2026-12/ecdis_havre.png)
ECDIS devant la passe du Havre au 1:15 000 : cellules S-57, balisage et feux, vecteur du navire, cibles AIS, alarme de franchissement de l'isobathe de sécurité.

![ECDIS en Seine](docs/captures/accueil_2026-12/ecdis_seine.png)
ECDIS en Seine au 1:25 000, entre Honfleur et le pont de Normandie : chenal balisé, digues et amers de Honfleur.

### Radar

![Radar 3 NM](docs/captures/accueil_2026-12/radar_3nm.png)
Radar en bande X, échelle 3 NM, mode H UP : échos de la côte, des digues et du port du Havre, calculés depuis l'antenne.

![Radar 1,5 NM](docs/captures/accueil_2026-12/radar_1_5nm.png)
Le même radar à 1,5 NM à l'approche de la passe.

### Poste instructeur

![Carte du Havre](docs/captures/accueil_2026-12/instr_carte_havre.png)
Poste instructeur : carte S-57 des accès du Havre avec le navire joué et le trafic, panneau d'environnement, cabines et fenêtres connectées.

![Trafic](docs/captures/accueil_2026-12/instr_trafic.png)
Poste instructeur, page « Trafic et routes » : navires de trafic, leurs routes tracées sur la carte, ajout d'un navire d'un clic.

![Environnement et marée](docs/captures/accueil_2026-12/instr_env_courant.png)
Poste instructeur, page « Environnement » : champ de courant de marée sur la Manche, grandeurs locales du navire choisi et courbe de marée du Havre (coefficient 95).

![Configurateur de cabine](docs/captures/accueil_2026-12/instr_cabines.png)
Poste instructeur, onglet « Cabines » : configurateur de cabine avec trois écrans annoncés à placer sur le plan et les configurations enregistrées.

### Monde

![Carte de la Manche](docs/captures/accueil_2026-12/instr_carte_manche.png)
Le monde de la Manche en entier sur la carte S-57 du poste instructeur.

![Le Havre](docs/captures/accueil_2026-12/vue3d_havre_babord.png)
Le Havre vu de la mer, de jour, depuis l'aileron bâbord : cap de la Hève, Sainte-Adresse, front de mer.

![La Seine](docs/captures/accueil_2026-12/vue3d_seine_pont.png)
En Seine, à l'approche du pont de Normandie, vu de la timonerie.

### Navires

![Trafic vu de l'aileron](docs/captures/accueil_2026-12/vue3d_havre_trafic.png)
Porte-conteneurs de trafic qui suit dans le chenal, vu depuis l'aileron tribord, regard vers l'arrière, champ resserré à 25°.

## Arborescence

```
Pytheas/                serveur de simulation (Python), navires, banc d'essais
  monde/manche/         monde livré
  monde_production/     production du monde (S-57 et 3D)
Phileas/                postes de conduite (Godot 4) : vue 3D, conning, ECDIS, radar
docs/                   consignes par domaine, notes de source
  captures/             captures d'écran par sujet
```

Détail de l'arborescence : [LISEZMOI.md](LISEZMOI.md). Reprise sur un ordinateur neuf : [REPRISE.md](REPRISE.md). Présentation détaillée du serveur : [Pytheas/README.md](Pytheas/README.md).

## Références

### Documents utilisés
- `Pytheas/README.md` : présentation du serveur, version, fonctions.
- `Pytheas/CHANGELOG.md` : journal des versions.
- `CLAUDE.md` : description du projet et principes.
- `LISEZMOI.md` : organisation du dépôt.
- `docs/captures/` : captures d'écran.

### Documents utiles
- `REPRISE.md` : reprise sur un ordinateur neuf.
- `docs/00_cadre.md`, `docs/90_organisation.md` : cadre, architecture, feuille de route.
- `docs/10_physique.md`, `docs/20_instruments.md`, `docs/30_monde.md`, `docs/40_navires.md`, `docs/50_postes.md` : consignes par domaine.
