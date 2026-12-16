<!-- ETDEL © 2026 — note de la 0.15.1 : points de vue au bordé des plages de manœuvre, adresse du serveur aux cabines -->
# 0.15.1 — Points de vue au bordé des plages, adresse du serveur au poste instructeur

Deux demandes d'ETDEL (29/10/2026) :

- « il manque toujours les points de vue sur les côtés des plages de manœuvre plutôt qu'au centre » (prévu pour J9,
  avancé) ; et, pour le plan des points de vue : « à l'échelle, le navire est un trait étroit et les points de la
  timonerie et des ailerons se chevauchent. Comme dans la fenêtre des feux, voir pour ne pas nécessairement être à
  l'échelle » ;
- « le poste instructeur devrait indiquer sa véritable IP (plutôt que 127.0.0.1), ce qui faciliterait la connexion
  des cabines ».

## 1. Points de vue au bordé des plages de manœuvre

### 1.1 Postes

Les deux points dans l'axe des plages (J7) sont remplacés par quatre points au bordé : plage avant bâbord, plage
avant tribord, plage arrière bâbord, plage arrière tribord (`POSTES_VUE` : `plage_avant_babord`,
`plage_avant_tribord`, `plage_arriere_babord`, `plage_arriere_tribord`). Homme debout contre le pavois ou la lisse :
yeux à 1,80 m du pont de la plage (hauteur des points dans l'axe, référence OMI MSC/Circ.982 comme la timonerie),
0,3 m en dedans du bordé (épaisseur du pavois et de sa lisse, homme appuyé : ESTIME, choix d'affichage).

Position des yeux (navire.toml, `[postes_de_vue]`, paires facultatives `x_borde_plage_avant` et `y_borde_plage_avant`,
`x_borde_plage_arriere` et `y_borde_plage_arriere`, ESTIME commentée) : `y` est la demi-largeur au livet de la coque
du modèle 3D de Phileas (`navires3d/coque.gd`, `demi_largeur(x, pont − 0,05 m)`) moins 0,3 m ; `x` est celle de la
plage, sauf quand un apparaux de la plage occupe le bordé :

| Navire | Plage avant : x, y (m) | Plage arrière : x, y (m) | Remarque |
|---|---|---|---|
| ferry_cote_d_opale | 91,5 ; 11,2 (livet 11,49) | −97,0 ; 12,9 (livet 13,20) | chaumard du pavois de x = 93,0 à 94,7 m : point 1,5 m sur son arrière |
| ferry_hiroshima | 42,0 ; 4,6 (livet 4,93) | −48,0 ; 8,3 (livet 8,57) | à x = 47 m, le treuil va jusqu'à 0,4 m du bordé (livet 3,08 m) : point entre le treuil et les bittes (x = 37,9 à 39,3 m) |
| kvlcc2 | 151,5 ; 15,9 (livet 16,18) | −154,5 ; 20,0 (livet 20,32) | |

Le premier essai, au droit de la plage pour tous, plaçait les yeux de l'E-Flexer à 0,3 m du chaumard (un tiers de
l'image en regardant le travers) et ceux du ferry de 100 m au-dessus du bord du treuil : d'où l'abscisse propre aux
points au bordé.

### 1.2 Se pencher

ETDEL : « d'où l'on voit en se penchant (site jusqu'à −60°) le bordé, l'eau le long du bord, le quai et ses
défenses ». Œil 0,3 m en dedans d'un pavois de 1,0 à 1,2 m, 0,6 m plus haut : en regardant à −60° on passe à peine
au-dessus de la lisse, et le bordé (qui rentre sous le livet à l'avant) n'est jamais visible. La vue 3D fait donc se
pencher l'homme au-dessus du pavois quand il regarde vers le bas et vers l'extérieur (`Passerelle3D.penche`, ESTIME,
choix d'affichage : torse d'environ 0,6 m basculé au-dessus d'un pavois de 1,0 à 1,2 m) : yeux portés jusqu'à 0,35 m
en dehors du bordé et abaissés de 0,25 m, progressivement du site −10° au site −40°, d'autant plus que le regard est
tourné vers l'extérieur (rien en regardant vers l'intérieur ou droit devant). Aucun effet physique : le rejeu au bit
près n'est pas touché.

Regard par défaut (choix d'affichage) : le long du bord vers le milieu du navire, penché à −35° (plage avant : 150°
du côté de son bord ; plage arrière : 30°) : bordé, eau entre le bord et le quai, défenses, quai. Le regard de chaque
poste reste mémorisé (J12a). Site jusqu'à −80° à la souris et au clavier, −60° depuis l'onglet Vue.

Vérifications (phileas/tests/test_plages_au_borde.gd) : `y` publiés = livet − 0,3 m (à 6 cm près) ; pavois ou lisse
de 0,95 à 1,3 m au droit de chaque point ; aucun triangle du modèle sur le rayon central du regard (travers, 30° et
150° du bord, à −30°, −35° et −60°), ni à moins de 0,25 m des yeux debout ou penchés (plan proche de la caméra :
0,2 m).

### 1.3 Protocole et compatibilité

- `navires[].passerelle.plage_avant.borde` et `plage_arriere.borde` : objet `{x, y}` (y ≥ 0) ou null, facultatif ;
  `null` (serveur antérieur, navire sans les clés) : le poste place les points au droit de la plage, 0,3 m en dedans
  du livet de la coque de son modèle 3D (`Passerelle3D.plages_de_la_coque`).
- `POSTES_VUE` : les quatre points au bordé ; les anciens noms `plage_avant` et `plage_arriere` restent acceptés et
  relayés par le serveur (cabine 0.14.0 à 0.15.0) ; le poste les place au bordé tribord (`POSTES_VUE_ANCIENS`), de
  même que l'option `--vue plage_avant`.
- PROTOCOLE reste 1 (ajouts compatibles).

### 1.4 Plan des points de vue : schéma, pas plan à l'échelle

Comme l'onglet Feux, le plan des points de vue (incrustation de la passerelle 3D et onglet Vue du conning, même
schéma : `PlanPostes.schema`) n'est plus à l'échelle : largeur exagérée (demi-largeur = 0,19 de la longueur dessinée),
plages à des rangs fixes près de l'étrave et du tableau (points à 62 % de la demi-largeur de la silhouette),
passerelle à sa place en longueur (avant pour les ferries, arrière pour le pétrolier) mais écartée des plages d'au
moins trois rayons de point, ailerons au bord de la silhouette, arrière de la passerelle sur son arrière ; l'ordre de
l'avant à l'arrière est gardé. Chaque point est distinct (au moins 2,5 rayons) et cliquable. Plus de texte d'aide :
seul le nom court du point choisi est écrit (« Plage AV Bd »).

## 2. Adresse du serveur pour les cabines

### 2.1 Écoute

Constat : lancé par le lanceur (`Pytheas.exe`, `python -m pytheas`), le serveur écoutait sur l'adresse
`[serveur] adresse` de `config_locale.toml`, 127.0.0.1 par défaut : une cabine d'un autre PC ne pouvait pas s'y
connecter. Désormais :

- le lanceur fait écouter le serveur sur toutes les interfaces (0.0.0.0) par défaut ; `--ecoute 127.0.0.1` ou
  `[serveur] ecoute = "127.0.0.1"` de `config_locale.toml` le gardent sur ce PC ;
- `python -m pytheas.serveur` lancé seul garde 127.0.0.1 par défaut (essais, développement : aucun accès depuis le
  réseau, aucune demande du pare-feu) ;
- le poste instructeur ouvert par le serveur et la cabine d'essai (`--cabine`) se connectent par 127.0.0.1 quand
  l'écoute est générale (on ne se connecte pas à 0.0.0.0) ;
- au premier lancement en écoute non locale, la console du lanceur prévient que Windows peut demander d'autoriser
  Pytheas dans son pare-feu (repère `.pare_feu_signale` dans le dossier des enregistrements).

### 2.2 Adresses

`pytheas/serveur/adresses.py`, bibliothèque standard seulement : adresse principale = adresse source que le système
choisit pour joindre une adresse de documentation (RFC 5737, 203.0.113.1) par une socket UDP « connectée », sans rien
envoyer ; puis adresses IPv4 du nom du PC (`getaddrinfo(gethostname())`) ; gardées : IPv4 hors boucle locale
(127.0.0.0/8), hors liaison locale (169.254.0.0/16, RFC 3927 : adresse que Windows se donne sans DHCP), hors 0.0.0.0
et multidiffusion ; la principale d'abord, sans doublon. Écoute locale : aucune adresse, « local seulement ».

Publication : `bienvenue.reseau` (`{adresses, port_tcp, local}`), au poste instructeur seulement ; journal du
serveur et console du lanceur : « Cabines : 192.168.1.10 — port 47300 ». Le bandeau du poste instructeur l'écrit en
grand, à côté du voyant, à la place de l'adresse de connexion du poste (127.0.0.1, gardée en infobulle) ; titre du
bandeau raccourci en « POSTE INSTRUCTEUR — vérité » pour la place.

## 3. Options d'essai de Phileas

`--vue` : `plage_avant_babord`, `plage_avant_tribord`, `plage_arriere_babord`, `plage_arriere_tribord` (anciens
noms : bordé tribord). `--sondeur-essai=quille|surface[:TE_AV:TE_AR]|eteint` déclarée et vérifiée dans
`poste/arguments.gd` (lue par `poste/conning/onglet_sondeur.gd`).

## Références

### Documents utilisés
- Demandes d'ETDEL du 29/10/2026 (0.15.1), citées en tête.
- Cahier des charges de Pytheas : § 4.4 (réseau et protocole, découverte par `config_locale.toml`), § 4.7 (repères :
  x avant, y tribord), docs/50 § 11.2 (vue mixte statique, postes de vue fixes).
- `pytheas/commun/PROTOCOLE_RESEAU.md` (protocole 1, ligne 0.15.1).
- `docs/recherches/j7_conning_onglets.md` (plages de manœuvre de J7 : x et hauteurs des yeux).
- OMI, MSC/Circ.982 (2000), *Guidelines on ergonomic criteria for bridge equipment and layout* : hauteur d'œil de
  référence 1,80 m.
- Python — modules `socket` et `ipaddress`. https://docs.python.org/3/library/socket.html ;
  https://docs.python.org/3/library/ipaddress.html
- IETF — RFC 5737, *IPv4 Address Blocks Reserved for Documentation*, 2010. https://www.rfc-editor.org/rfc/rfc5737
- IETF — RFC 3927, *Dynamic Configuration of IPv4 Link-Local Addresses*, 2005. https://www.rfc-editor.org/rfc/rfc3927

### Documents utiles
- Microsoft — *Windows Defender Firewall with Advanced Security* (règles par programme, invite à la première écoute).
  https://learn.microsoft.com/windows/security/operating-system-security/network-security/windows-firewall/
- Godot Engine — `Geometry3D` (`ray_intersects_triangle`, essais de visibilité).
  https://docs.godotengine.org/en/stable/classes/class_geometry3d.html
