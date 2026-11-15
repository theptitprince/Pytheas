<!-- ETDEL © 2026 — notice : ECDIS provisoire OpenCPN 5.14.2 d'une cabine Pytheas (carte S-57, NMEA en UDP) -->
# ECDIS provisoire : OpenCPN 5.14.2 dans une cabine Pytheas

En attendant l'ECDIS de Phileas, chaque cabine peut afficher sa carte électronique dans **OpenCPN 5.14.2**, logiciel
libre de navigation (GPL). OpenCPN lit :

- la **carte vectorielle S-57** de la zone, produite par Pytheas depuis la même description de zone (zone.toml) que
  la carte 2D et le décor 3D : trait de côte, zones de profondeur et isobathes, sondes, chenaux dragués, balisage et
  feux, alignement, amers, quais, défenses et ducs-d'Albe ;
- les **mesures des instruments du navire** de la cabine (GPS, gyrocompas, AIS…), que le serveur Pytheas émet en
  NMEA 0183 sur le réseau (UDP).

OpenCPN n'est pas un ECDIS homologué. La zone d'essai est fictive : **ne pas utiliser pour la navigation**.

## 1. Installer OpenCPN

1. Télécharger l'installateur Windows d'**OpenCPN 5.14.2** sur le site officiel, https://opencpn.org (rubrique des
   téléchargements), et l'exécuter. Ne pas prendre de copie venue d'un autre site.
2. Au premier lancement, OpenCPN ouvre son assistant de configuration initiale : choisir **Profondeur : Mètres**
   (le défaut est en pieds), vitesses en nœuds, positions en degrés et minutes décimales, caps vrais.

## 2. La carte S-57 de la zone

Les cellules sont livrées avec la zone, dans son paquet : `monde\essai\paquet\ecdis\ENC_ROOT\XX5ESSAI.000` (jamais
publié). Si OpenCPN tourne sur un autre PC, y copier le dossier `ENC_ROOT` entier (par exemple dans
`D:\Pytheas\cartes\ENC_ROOT`). Après une nouvelle livraison de la zone, mettre à jour la base des cartes dans OpenCPN
(voir § 3).

Caractéristiques de la cellule : norme OHI S-57 édition 3.1, usage « Port », échelle de compilation 1:12 000, WGS 84,
sondes et hauteurs en mètres au zéro hydrographique. OpenCPN l'affiche sans signaler de zoom excessif jusqu'au 1:4 900
environ (essai) ; à plus grande échelle, il peut l'indiquer à l'écran.

## 3. Ajouter le dossier de cartes dans OpenCPN

Dans les **Options** d'OpenCPN (icône engrenage), onglet des **cartes**, liste des **fichiers de cartes** : ajouter
le dossier `ENC_ROOT`, puis valider. OpenCPN annonce la mise à jour de sa base de cartes : accepter. Au premier
affichage, il convertit la cellule dans son format interne (quelques secondes).

## 4. Créer la connexion réseau de la cabine

Toujours dans les **Options**, onglet des **connexions** : ajouter une connexion

| Réglage | Valeur |
| --- | --- |
| Type | réseau |
| Protocole | UDP |
| Adresse | `0.0.0.0` (toutes les interfaces du PC de la cabine) |
| Port de données | `10110` + (numéro de cabine − 1) |
| Sens | réception (entrée) |
| Protocole de données | NMEA 0183 |
| Contrôle de la somme | coché |

Schéma d'adresses proposé (une cabine = un navire) :

| Cabine | Port UDP | Envoi direct du serveur vers | Ou multidiffusion |
| --- | --- | --- | --- |
| 1 | 10110 | adresse du PC de la cabine (127.0.0.1 sur le même PC) | groupe 239.192.0.1 |
| 2 | 10111 | adresse du PC de la cabine | groupe 239.192.0.2 |
| 3 | 10112 | adresse du PC de la cabine | groupe 239.192.0.3 |
| n | 10110 + (n − 1) | adresse du PC de la cabine | groupe 239.192.0.n |

- **Envoi direct (par défaut)** : le serveur envoie les datagrammes de la cabine à l'adresse IP du PC de la cabine,
  sur son port ; dans OpenCPN, adresse `0.0.0.0`.
- **Multidiffusion** : dans OpenCPN, mettre comme adresse le groupe de la cabine (`239.192.0.n`) au lieu de
  `0.0.0.0` ; OpenCPN rejoint alors le groupe sur l'interface réseau principale du PC. Le serveur doit émettre sur la
  carte réseau du réseau local : la multidiffusion ne passe pas par l'adresse 127.0.0.1 sous Windows.

**Formats acceptés par OpenCPN 5.14.2** (vérifié le 30/10/2026, port 10110, adresse 0.0.0.0) :

- **IEC 61162-450** : datagramme commençant par `UdPbC` suivi d'un octet nul, d'un bloc d'étiquette
  (`\s:GP0001,n:12*hh\`) puis d'une phrase, ou de plusieurs phrases à la suite ;
- **NMEA 0183 brut** : une ou plusieurs phrases `$…*hh` (ou `!AIVDM…`) par datagramme, sans en-tête.

Le navire a deux GPS et deux gyrocompas : au format IEC 61162-450, les sources `GP0001` et `GP0002`, `HE0001` et
`HE0002` arrivent toutes ; en NMEA 0183 brut, seulement le GPS 1 et le gyro 1.

Phrases dont l'effet a été vu dans OpenCPN : GGA, RMC, VTG (position, route et vitesse fond), HDT (cap vrai), VDM
(cible AIS).

### Générateur de configuration (pour le technicien)

```
python -m pytheas.outils.opencpn --zone essai --cabine 1
python -m pytheas.outils.opencpn --zone essai --cabine 2 --multidiffusion
```

écrit `monde\essai\paquet\ecdis\opencpn_cabine<n>.ini`, un fragment au format de la configuration
d'OpenCPN 5.14 (sections `[Settings/NMEADataSource]` et `[ChartDirectories]`), par exemple :

```
[Settings/NMEADataSource]
DataConnections=1;1;0.0.0.0;10110;0;;4800;1;1;0;;0;;0;0;0;0;1;Pytheas cabine 1;0;;0;0;
[ChartDirectories]
ChartDir1=D:\\Pytheas\\monde\\essai\\paquet\\ecdis\\ENC_ROOT
```

L'outil n'écrit jamais dans une configuration d'OpenCPN. Pour l'utiliser, **OpenCPN fermé**, recopier les deux
sections dans le fichier de configuration (une connexion déjà présente se garde : ajouter la nouvelle après un `|`).
Sous Windows, la configuration habituelle est `C:\ProgramData\opencpn\opencpn.ini`.

**Configuration séparée (recommandée pour une cabine)** : OpenCPN accepte un dossier de configuration à part, qui
laisse intacte la configuration habituelle du PC :

```
"C:\Program Files (x86)\OpenCPN\opencpn.exe" -c "D:\Pytheas\opencpn_cabine1"
```

Dans ce dossier, OpenCPN lit et écrit `opencpn.conf` (et non `opencpn.ini`). Au premier lancement, l'assistant de
configuration initiale s'ouvre une fois.

## 5. Pare-feu Windows

Sur le même PC (envoi vers 127.0.0.1), rien à régler. Si le serveur est sur un autre PC, le PC de la cabine doit
accepter l'UDP entrant sur le port de la cabine : accepter la demande de Windows, s'il la pose au premier lancement
d'OpenCPN (réseaux privés), ou, dans une console PowerShell ouverte en administrateur :

```
New-NetFirewallRule -DisplayName "Pytheas NMEA cabine 1" -Direction Inbound -Protocol UDP -LocalPort 10110 -Action Allow
```

## 6. Ce qu'OpenCPN montre, et ce qu'il ne montre pas

Montré : la carte S-57 en présentation S-52 (couleurs des zones de profondeur selon les contours de sécurité réglés
dans OpenCPN, sondes, balisage avec voyants, feux avec leur caractère et leurs secteurs, alignement, amers), le
navire propre à sa position GPS avec son cap et son vecteur route-vitesse fond, les cibles AIS et les
alarmes de rapprochement d'OpenCPN.

Pas montré : le **prédicteur de l'ECDIS de Phileas** (OpenCPN ne trace que son propre vecteur route fond), le radar et son
superposé, la vérité du serveur (OpenCPN ne voit que les mesures des instruments en service : sans GPS, plus de
position). Les autres phrases émises par le serveur (HDG, VBW, DPT, DBT, MWV, RSA, XDR, ROT) ne s'affichent pas sur la
carte ; le module « Dashboard » livré avec OpenCPN sait afficher profondeur, vent et cap (non essayé ici).

## 7. En cas de problème

- Pas de position (« SOG --- ») : vérifier le port de la connexion et son sens (réception), le pare-feu, que le
  serveur émet bien vers ce PC et que le GPS est en service sur le navire.
- Profondeurs en pieds : Options, unités, profondeur en mètres.
- Carte non mise à jour après une nouvelle production : mettre à jour la base des cartes dans les Options.

## Références

### Documents utilisés
- OpenCPN 5.14.2 pour Windows (installé) : aide de la ligne de commande (`opencpn.exe --help` : options `-c`,
  `-l`), journal `opencpn.log`, tables du catalogue S-57 installées (`s57data`), essais du 30/10/2026.
- OpenCPN — site officiel et documentation : https://opencpn.org
- OHI — *S-57, IHO Transfer Standard for Digital Hydrographic Data*, édition 3.1 (2000), parties 3 (structure) et
  appendice B.1 (spécification de produit ENC).
- OHI — *S-52, Specifications for Chart Content and Display Aspects of ECDIS* (présentation des cartes, contours de
  sécurité).
- CEI — IEC 61162-1, *Maritime navigation and radiocommunication equipment and systems — Digital interfaces —
  Single talker and multiple listeners* (phrases NMEA 0183).
- CEI — IEC 61162-450, *… Multiple talkers and multiple listeners — Ethernet interconnection* (datagrammes `UdPbC`,
  blocs d'étiquette).

### Documents utiles
- NMEA — *NMEA 0183 Standard for Interfacing Marine Electronic Devices*.
- UIT-R M.1371, *Technical characteristics for an automatic identification system* (messages AIS).
- OMI — résolution MSC.232(82), *Normes de fonctionnement des ECDIS* (ce qu'un ECDIS homologué doit faire).
- IETF — RFC 2365, *Administratively Scoped IP Multicast* (groupes 239.0.0.0/8).
