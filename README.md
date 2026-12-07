<!-- ETDEL © 2026 — page d'accueil du dépôt -->
# Pytheas — simulateur de passerelle et de manœuvre de navires

Simulateur de passerelle et de manœuvre pour navires de commerce, inspiré dans son fonctionnement des simulateurs professionnels (fonctions, pas noms ni interfaces). Un serveur de simulation sans écran, en Python, calcule tout ; des postes en Godot 4 affichent et transmettent les commandes.

**Version courante : 0.29.0** (monde de la Manche en pyramide de tuiles, en cours). Windows 10/11.

> **Ne pas utiliser pour la navigation.** Simulateur d'entraînement ; cartes, sondes, marées et balisage sont des reproductions de simulation.

Principe technique : **Python calcule, Godot affiche.** Tout passe par le réseau, même sur un seul PC.

## Ce que fait le simulateur aujourd'hui

- **Physique** : état 6DDL, intégration RK4 au pas fixe de 20 ms, modèle MMG (coque, hélice, safran), marche arrière et basse vitesse, roulis couplé, petits fonds (corrections h/d, squat de Barrass), contacts (échouage, abordage, défenses). Navire de validation : KVLCC2 ; ferry classe E-Flexer (estimé) ; le banc d'essais rejoue les essais de giration, zig-zag et arrêt contre les valeurs publiées et produit un rapport.
- **Navires** : bibliothèque de navires jouables et de trafic, modèles 3D, fiche PDF de manœuvre par navire générée par le banc d'essais (valeurs du simulateur, estimations marquées).
- **Environnement** : vent et rafales, courant, visibilité, marée prédite à la date de l'exercice, zones de vent, courant et visibilité dessinées par l'instructeur.
- **Instruments et appareils** : GPS, loch Doppler, anémomètre, gyrocompas, compas magnétique, clinomètre, sondeur, transpondeur AIS, pilote automatique ; appareils redessinés d'après leur description publique (AIS, sondeur, afficheur à distance, pilote, automate de signaux, tableau des feux). Les postes d'instruments ne reçoivent que des mesures (NMEA 0183, IEC 61162-450), jamais la vérité.
- **Postes** : conning, vue 3D de la passerelle et des ailerons (jour, crépuscule, nuit, brume, feux), ECDIS, radar (échos calculés depuis l'antenne), cabine à écrans multiples configurable, plusieurs navires joués, une cabine par navire.
- **Poste instructeur** : carte marine S-57, navires et routes de trafic placés d'un clic, environnement réglable à chaud, configurateur de cabine, scénarios, journaux de session et rejeu au bit près.
- **Monde** : produit à part par une chaîne dédiée (cartes S-57, fonds, décor 3D) ; la Manche, zone pilote Le Havre, arrive par étapes.

## Captures

### Passerelle et vue 3D

![Vue de la passerelle](docs/captures/monde_pyramide/21_toile_passerelle_depart.png)
Vue 3D depuis la timonerie du ferry classe E-Flexer, proue dans l'axe, Le Havre à l'horizon (monde de la Manche en pyramide, maquette).

![Timoneries](docs/captures/navires_3d/passerelles__planche_cote.jpg)
Planche des timoneries de douze navires de la bibliothèque, vues depuis le côté de la passerelle.

![Trafic](docs/captures/navires_3d/trafic__ferry_cote_d_opale__jour_tribord_ar.png)
Trois ferries de trafic en mer, vus de la passerelle de jour.

### Conning, instruments et appareils

![Conning](docs/captures/quai/conning_le_havre.png)
Conning de l'E-Flexer à quai au Havre : gyro, giration, vitesses, régime et pas de chaque ligne, leviers, safrans, propulseurs d'étrave.

![RD-50](docs/captures/appareils_0_31_0/rd50.png)
Appareil d'instrument à son image : afficheur à distance RD-50, page vent relatif (000°, 11,1 kn).

### ECDIS

![ECDIS](docs/captures/livraison_2026-11-15/ecdis_le_havre.png)
ECDIS devant la passe du Havre : cellules S-57, balisage, prédicteur de manœuvre, panneau de données de bord à gauche.

### Radar

![Radar](docs/captures/livraison_2026-11-15/radar_le_havre.png)
Radar en bande X, échelle 1,5 NM, mode H UP, au large de la jetée du Havre.

![Vidéo brute](docs/captures/radar_monde/radar_le_havre_0_75M.png)
Vidéo radar brute de la zone du Havre à 0,75 M, nord en haut (vue de contrôle du moteur de calcul, hors poste de cabine).

### Poste instructeur

![Carte instructeur](docs/captures/livraison_2026-11-15/instructeur_le_havre.png)
Poste instructeur : carte S-57 du chenal d'accès du Havre avec le navire joué, panneau d'environnement, cabines et fenêtres connectées.

![Marée](docs/captures/maree_instructeur/carte_maree_VE_0.png)
Poste instructeur, onglet Environnement : champ de marée sur la carte de la Manche et courbe de marée du Havre (coefficient 95).

![Configurateur](docs/captures/configurateur/2_place_1_radar.png)
Configurateur de cabine : plan vu de dessus avec trois écrans placés (conning, radar, ECDIS) et leurs réglages de place.

### Monde

![Le Havre](docs/captures/monde_urbanisme_panoramas_3/00_planche.png)
Planche de panoramas 3D du Havre : passe, avant-port, bassin Vauban, cap de la Hève, Port 2000, embouchure.

![Pont de Normandie](docs/captures/monde_ponts_seine/normandie_large_75.png)
Pont de Normandie vu de l'eau, en maquette grise (embouchure de la Seine).

### Navires

![Fiche de manœuvre](docs/captures/fiches/fiche_ferry_eflexer_page1.png)
Fiche de manœuvre PDF du ferry classe E-Flexer (page 1), générée par le banc d'essais ; valeurs estimées, marquées comme telles.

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
