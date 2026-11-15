<!-- ETDEL © 2026 — notice : radar du serveur Pytheas (antenne et émetteur-récepteur simulés, vidéo brute en UDP) -->
# Radar du serveur Pytheas

Le serveur Pytheas fait l'antenne et l'émetteur-récepteur d'un radar de navire : il calcule les échos depuis
l'antenne, sur le monde de l'exercice (côtes, quais, bâtiments, amers, navires, balises), rayon après rayon, au fil de
la rotation de l'antenne, et émet la **vidéo brute** en UDP. L'affichage (gain, mer, pluie, rémanence, échelles,
VRM, EBL, ARPA) est fait par **Phileas Radar**, la fenêtre radar de Phileas.

La zone d'essai est fictive : **ne pas utiliser pour la navigation**.

## 1. Ouvrir une fenêtre radar

Rien à demander au serveur : il n'a pas d'option radar. On ouvre la fenêtre radar comme les autres fenêtres de la
cabine (Vue, Instruments), sur le navire de la cabine, par exemple :

```
godot --path ..\Phileas -- --serveur 127.0.0.1 --port-tcp 47300 --role radar --navire propre [--port-radar 47302]
```

- La fenêtre démarre en veille (STBY) : le serveur ne calcule rien.
- Au premier passage en émission (TRANSMIT), le serveur lance le radar de cette fenêtre, dans un processus à part, et
  lui envoie la vidéo. Elle arrive au tour d'antenne suivant le démarrage du processus (quelques secondes la première
  fois).
- Retour en veille : plus aucun rayon calculé ni envoyé ; le processus reste ouvert, et le retour en émission est
  immédiat.
- Fermeture de la fenêtre, ou passage de la cabine sur un autre navire : le radar de la fenêtre est arrêté.
- **Un radar par fenêtre**, comme deux radars sur une passerelle : chaque fenêtre a son émetteur (TX A ou TX B), son
  échelle et son impulsion. Deux fenêtres sur un même PC prennent deux ports vidéo différents (`--port-radar 47302`
  et `--port-radar 47303`).

Dans la console du serveur :
- au démarrage d'un radar, et à chaque nouvel exercice : « radar de « propre » : TX A (X, …) à … m, x = … m, TX B
  (S, …) … ; vidéo vers adresse:port » ;
- à son arrêt : une ligne « Radar de « propre » vers adresse:port : … » donne son bilan (instantanés, rayons envoyés,
  temps de calcul par lot).

## 2. Réglages par le réseau

Les commandes de la fenêtre radar (TX A / TX B, TRANSMIT / STBY, échelle, impulsion, TUNE et AFC) partent au serveur
dans le message `radar` du protocole (`pytheas/commun/PROTOCOLE_RESEAU.md`), avec le port où la fenêtre attend la
vidéo. Elles s'appliquent au rayon suivant. Les réglages reçus en veille, avant le premier passage en émission, sont
gardés et appliqués au démarrage. Une valeur refusée (échelle ou impulsion inconnue) est rendue à la fenêtre en
erreur et ne change rien.

## 3. Ce que le radar calcule

- **Deux émetteurs-récepteurs par navire**, dont seul celui choisi par l'écran radar est calculé :
  - TX A, bande X : 9 410 MHz, 25 kW, antenne de 8 pieds (ouverture 0,95° × 20°), 24 tr/min ;
  - TX B, bande S : 3 050 MHz, 30 kW, antenne de 12 pieds (ouverture 1,8° × 25°), 26 tr/min ;
  - impulsions de 0,07 à 1,2 µs ; lobes secondaires selon le masque moyen de l'UIT-R M.1851, plafonnés par la fiche ;
  - position et hauteur lues dans la section `[[radars]]` de la fiche du navire ; à défaut, TX A 5 m au-dessus du
    toit de la timonerie et TX B 3 m plus bas (estimation).
- **Accord du récepteur** : automatique (AFC) ou manuel ; un désaccord affaiblit les échos et le fouillis, pas le
  bruit ; l'écran en reçoit l'indicateur pour sa barre TUNE.
- **Rayons** : 2 048 par tour, 1 024 cases de la position de l'antenne jusqu'à la portée ; le gisement suit l'heure
  de la simulation : en pause, ou tant que l'exercice est en préparation (pas encore lancé par le poste
  instructeur), plus aucun rayon, même en émission ; en accéléré, l'antenne tourne plus vite avec le reste du monde.
- **Échos** : côtes et terres avec leurs faces vues et leur ombre (horizon radar à 4/3 du rayon terrestre),
  bâtiments, quais et amers plus réfléchissants, navires selon leur déplacement, balises comme de petites cibles ;
  propagation sur mer calme (lobes du trajet réfléchi) ; étalement par l'ouverture d'antenne et la durée d'impulsion ;
  lobes secondaires des cibles fortes et proches ; fouillis de mer tiré du vent (modèle du NRL) et fouillis et
  atténuation de pluie (UIT-R P.838-3) ; bruit du récepteur. La portée de détection est réglée sur le
  minimum exigé par l'OMI (résolution MSC.192(79)).
- **Pas encore** : RACON et SART, échos indirects, secteurs d'ombre des mâts et
  superstructures du navire porteur.

## 4. Vidéo émise

Un datagramme UDP par rayon, 1 072 octets : un en-tête de 48 octets (numéro du tour, numéro du pas et heure de la
simulation, gisement depuis l'avant en 1/2048 de tour, cap vrai, portée, durée d'impulsion, échelle des niveaux) et
1 024 cases sur 8 bits, en décibels au-dessus du bruit du récepteur, sans gain ni STC ni FTC. Environ 820 rayons par
seconde, soit 0,9 Mo/s (7 Mbit/s) : sans difficulté sur ce PC ou un réseau local filaire ; à éviter sur un Wi-Fi
chargé. Un datagramme perdu ne coûte qu'un rayon, que le client garde du tour précédent. Format détaillé :
`pytheas/serveur/capteurs/radar/video.py` (repris dans le protocole réseau).

## 5. Sur un PC ou en réseau

- **Un PC** : serveur et fenêtres radar ensemble ; la vidéo va à l'adresse de la fenêtre (`127.0.0.1`), sur son port.
- **En réseau** : le serveur sur le PC puissant, la fenêtre radar sur le PC de l'écran radar. Le serveur envoie la
  vidéo à l'adresse d'où la fenêtre s'est connectée, sur son port (`--port-radar`, 47302 par défaut) : rien à régler
  sur le serveur. Sur le PC de la fenêtre radar, le pare-feu de Windows doit laisser **entrer l'UDP** sur ce port
  (réseau privé) : accepter la demande du pare-feu à la première ouverture de la fenêtre radar, ou ouvrir le port à la
  main (règle entrante UDP 47302, et 47303 pour une deuxième fenêtre sur ce PC). Sans cela, la fenêtre reste vide en
  TRANSMIT, alors que le serveur compte ses rayons envoyés.
- Cap, position et vitesses du navire pour la fenêtre radar : par les instruments que le serveur envoie aux fenêtres
  de la cabine (gyro, GPS, loch), comme aux autres fenêtres ; le cap vrai est aussi dans chaque rayon.

## 6. Coût par radar en émission

Chaque fenêtre radar en émission a son processus sur le PC du serveur. Mesuré sur le PC de développement (zone
d'essai, 6 et 12 milles, deux radars en émission sur le même navire) :
- processeur : environ 13 à 16 % d'un cœur par radar ; calcul de 13 à 16 ms par lot de 0,1 s simulée ;
- réseau : 0,9 Mo/s par radar vers sa fenêtre ;
- thread physique : 3 à 6 µs par radar tous les 5 pas pour déposer un instantané ; le retard maximal du pas (pire
  cas d'un essai de 140 s, PC chargé par d'autres travaux) est passé de 5,5 à 6,3 ms sans radar à 11,5 à 19,2 ms avec
  deux radars, sous le pas de 20 ms ; le pas moyen ne change pas ;
- en veille : aucun calcul, presque rien (le processus attend).

Un radar coûte donc à peu près un sixième de cœur : deux à quatre radars en émission tiennent sur un PC de quatre
cœurs ou plus ; au-delà, ou en forte accélération, chaque radar saute des instantanés (l'image reste continue, la
physique n'est jamais ralentie).

## 7. Limites

- Navire porteur : celui de la cabine de la fenêtre radar ; port vidéo lu au premier passage en émission (le changer
  demande de fermer et rouvrir la fenêtre).
- Réglages non journalisés : le rejeu d'une session ne refait pas la vidéo.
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
- `pytheas/commun/PROTOCOLE_RESEAU.md` : message `radar` (réglages, `port_video`) et vidéo radar.
