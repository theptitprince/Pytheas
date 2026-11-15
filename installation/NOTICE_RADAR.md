<!-- ETDEL © 2026 — notice : radar du serveur Pytheas (antenne et émetteur-récepteur simulés, vidéo brute en UDP) -->
# Radar du serveur Pytheas

Le serveur Pytheas fait l'antenne et l'émetteur-récepteur d'un radar de navire : il calcule les échos depuis
l'antenne, sur le monde de l'exercice (côtes, quais, bâtiments, amers, navires, balises), rayon après rayon, au fil de
la rotation de l'antenne, et émet la **vidéo brute** en UDP. L'affichage (gain, mer, pluie, rémanence, échelles,
VRM, EBL, ARPA) sera fait par **Phileas Radar**, le client radar de Phileas, qui n'est pas encore écrit : à ce stade,
la vidéo part sur le réseau sans écran pour la montrer.

La zone d'essai est fictive : **ne pas utiliser pour la navigation**.

## 1. Lancer le serveur avec le radar

Depuis le dossier `Pytheas` :

```
python -m pytheas.serveur --scenario <scénario> --radar <navire> [--radar-video adresse:port] [--radar-reglages fichier.toml]
```

- `--radar <navire>` : navire qui porte l'antenne, par son nom dans l'exercice (`propre`) ou par son modèle
  (`ferry_eflexer`). Un seul radar par serveur à ce stade. Sans cette option, le serveur ne lance aucun radar.
- `--radar-video adresse:port` : où envoyer la vidéo ; par défaut `127.0.0.1:47302` (ce PC). Pour un client radar sur
  un autre PC, donner son adresse sur le réseau local (par exemple `192.168.1.20:47302`) ; le pare-feu de Windows de ce
  PC doit laisser entrer l'UDP sur ce port (réseau privé).
- `--radar-reglages fichier.toml` : réglages de l'émetteur-récepteur, relus dès que le fichier est enregistré ; ils
  s'appliquent au rayon suivant :

```toml
emission = true           # false : veille (aucune émission, aucun rayon)
portee_milles = 6.0       # 0.25, 0.5, 0.75, 1.5, 3, 6, 12 ou 24
impulsion_us = "auto"     # « auto » (selon la portée) ou 0.07, 0.15, 0.3, 0.5, 0.7, 1.2
```

Sans fichier : émission, 6 milles, impulsion selon la portée. Une valeur refusée est signalée dans la console du
serveur et ne change rien.

Au chargement de chaque exercice, la console du serveur indique « radar de « propre » : antenne à … m, x = … m, vidéo
vers … ». À l'arrêt, une ligne « Radar : … » donne le bilan (instantanés, rayons envoyés, temps de calcul).

## 2. Ce que le radar calcule

- **Deux émetteurs-récepteurs par navire**, dont seul celui choisi par l'écran radar est calculé :
  - TX A, bande X : 9 410 MHz, 25 kW, antenne de 8 pieds (ouverture 0,95° × 20°), 24 tr/min ;
  - TX B, bande S : 3 050 MHz, 30 kW, antenne de 12 pieds (ouverture 1,8° × 25°), 26 tr/min ;
  - impulsions de 0,07 à 1,2 µs ; lobes secondaires selon le masque moyen de l'UIT-R M.1851, plafonnés par la fiche ;
  - position et hauteur lues dans la section `[[radars]]` de la fiche du navire ; à défaut, TX A 5 m au-dessus du
    toit de la timonerie et TX B 3 m plus bas (estimation).
- **Accord du récepteur** : automatique (AFC) ou manuel ; un désaccord affaiblit les échos et le fouillis, pas le
  bruit ; l'écran en reçoit l'indicateur pour sa barre TUNE.
- **Rayons** : 2 048 par tour, 1 024 cases de la position de l'antenne jusqu'à la portée ; le gisement suit l'heure
  de la simulation : en pause, plus aucun rayon ; en accéléré, l'antenne tourne plus vite avec le reste du monde.
- **Échos** : côtes et terres avec leurs faces vues et leur ombre (horizon radar à 4/3 du rayon terrestre),
  bâtiments, quais et amers plus réfléchissants, navires selon leur déplacement, balises comme de petites cibles ;
  propagation sur mer calme (lobes du trajet réfléchi) ; étalement par l'ouverture d'antenne et la durée d'impulsion ;
  lobes secondaires des cibles fortes et proches ; fouillis de mer tiré du vent (modèle du NRL) et fouillis et
  atténuation de pluie (UIT-R P.838-3) ; bruit du récepteur. La portée de détection est réglée sur le
  minimum exigé par l'OMI (résolution MSC.192(79)).
- **Pas encore** : RACON et SART, échos indirects, secteurs d'ombre des mâts et
  superstructures du navire porteur.

## 3. Vidéo émise

Un datagramme UDP par rayon, 1 072 octets : un en-tête de 48 octets (numéro du tour, numéro du pas et heure de la
simulation, gisement depuis l'avant en 1/2048 de tour, cap vrai, portée, durée d'impulsion, échelle des niveaux) et
1 024 cases sur 8 bits, en décibels au-dessus du bruit du récepteur, sans gain ni STC ni FTC. Environ 820 rayons par
seconde, soit 0,9 Mo/s (7 Mbit/s) : sans difficulté sur ce PC ou un réseau local filaire ; à éviter sur un Wi-Fi
chargé. Un datagramme perdu ne coûte qu'un rayon, que le client garde du tour précédent. Format détaillé :
`pytheas/serveur/capteurs/radar/video.py` (repris dans le protocole réseau).

## 4. Sur un PC ou en réseau

- **Un PC** : serveur, Phileas, OpenCPN et client radar ensemble ; la vidéo va à `127.0.0.1:47302`.
- **En réseau** : le serveur sur le PC puissant, le client radar sur le PC de l'écran radar ; `--radar-video` donne
  l'adresse de ce PC. Une seule destination à ce stade.
- Cap et position du navire pour le client radar : par la sortie NMEA de la cabine (`[nmea]` de
  `config_locale.toml`, voir `NOTICE_OPENCPN.md`), comme pour OpenCPN ; le cap vrai est aussi dans chaque rayon.

## 5. Limites

- Un seul radar, un seul navire porteur, une seule destination de la vidéo.
- Réglages par fichier seulement (le client radar les enverra par le réseau) ; ils ne sont pas journalisés : le rejeu
  d'une session ne refait pas la vidéo.
- Le monde vu par le radar est fabriqué depuis la description de la zone (`zone.toml`) au pas de 5 m ; les zones
  réelles livrées par Monde auront leur propre grille.
- Si le PC ne suit pas (forte accélération), le radar saute des instantanés : l'image reste continue, la physique
  n'est jamais ralentie.

## Références

### Documents utilisés
- OMI — résolution MSC.192(79), *Normes de fonctionnement révisées du matériel radar* (2004) : tableau 2 (distances
  de détection), § 5.10 (échelles de distance), § 5.4 (distance minimale).
- Furuno — *FAR-2117/2127/2137S, Specifications* (fiche technique) : fréquence, puissance, antennes XN, rotation,
  impulsions et fréquences de répétition.
- Skolnik M. I. — *Introduction to Radar Systems*, 3e éd. (2001) : équation radar, gain d'antenne, horizon radar.
- Skolnik M. I. — *An empirical formula for the radar cross section of ships at grazing incidence*, IEEE Trans.
  AES-10 (2), 1974.
- Blake L. V. — *Radar Range-Performance Analysis* (1986) : propagation au-dessus de la mer, terre sphérique.
- Albersheim W. J. — *A closed-form approximation to Robertson's detection characteristics*, Proc. IEEE 69 (7), 1981.

### Documents utiles
- CEI 62388 — *Shipborne radar — Performance requirements, methods of testing and required test results*.
- Skolnik M. I. (dir.) — *Radar Handbook*, 3e éd. (2008) : fouillis de mer, surface équivalente des navires.
- UIT-R — *Recommandation M.1851-2* : diagrammes de rayonnement des antennes radar (lobes secondaires).
- Sperry Marine — *BridgeMaster E Radar User Guide*, 65800010A-6 (2003) : TX A / TX B, TUNE et AFC (UG 3.16).
- Nathanson F. E. — *Radar Design Principles*, 2e éd. (1991) : réflectivité de la terre et du bâti.
- `installation/NOTICE_OPENCPN.md` : sortie NMEA des cabines.
