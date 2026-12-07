<!-- ETDEL © 2026 — compte rendu d'étude : cabine reconnectée vue « /2 », phase « vers le point N » d'un PNJ stoppé -->
# Étude : cabine reconnectée « /2 » et phase « vers le point N » (27/11/2026)

Étude seulement : aucun fichier suivi par git modifié. Copies : `chantiers\defauts_instructeur` (`pytheas.__file__` =
`D:\CLAUDE_CODE\_SIMU\chantiers\defauts_instructeur\pytheas\__init__.py`) et `chantiers\defauts_instructeur_phileas`.
Tests de reproduction dans le scratchpad `C:\Users\Etienne\AppData\Local\Temp\claude\f518d944071b6866\0fb77df3-e693-4f60-8259-b8b54d5d0754\scratchpad\`
(`test_reconnexion_slash2.py`, `test_phase_vitesse_nulle.py`). Commande, depuis la copie :
`.venv\Scripts\python.exe -m pytest -q -s -p no:cacheprovider --rootdir <scratchpad> <scratchpad>\<test>.py`

## 1. Fenêtre reconnectée vue comme « /2 »

**Reproduction** (vrai serveur en sous-processus, client TCP de `tests/serveur/conftest.py`) : `test_reconnexion_slash2.py`.
Ancienne session annoncée, placée (« conning »), un seul abonnement UDP puis muette, socket ouverte ; la même fenêtre
(même PC, appareil, écran, résolution) se reconnecte aussitôt :
```
reconnexion à t0+0.02 s : ident='PC-CABINE#0@1920x1080/2' numero=2 place=''
ancienne session vue morte à t0+5.02 s ; écran 'PC-CABINE#0@1920x1080' : présent=False place='conning' ;
  la fenêtre reste ident='PC-CABINE#0@1920x1080/2' numero=2 place=''
session 2 (tests) : abonnement UDP expiré (127.0.0.1:52642, rien depuis 5 s) : poste parti sans fermer, session coupée
2 passed in 16.04s
```
(second test, garde-fou : deux fenêtres vivantes, UDP renouvelé, même identité : la seconde reste « /2 » après 8 s.)

**Cause.**
- `reseau.py` l. 1549-1551 : `presents` = toute session non terminée qui a un écran, la session morte pas encore vue
  comprise ; `cabines.py` l. 246-249 : l'identifiant pris passe à « /2 », nouveau numéro (l. 251-257), sans place.
- Détection de la mort : seulement l'expiration de l'abonnement UDP, `DUREE_ABONNEMENT` = 5 s (`protocole.py` l. 64 ;
  `reseau.py` `_expirer` l. 1970-1986) ; une session jamais abonnée (UDP bloqué) n'expire jamais (l. 1978-1979).
  Aucun battement TCP ; `DELAI_ECRITURE` ne joue que si le tampon d'émission sature.
- **Le défaut qui dure** : l'identifiant n'est jamais revu. Quand l'ancienne session tombe (l. 654-663), rien ne
  rend l'écran à la fenêtre « /2 » : elle reste « /2 », l'écran placé reste absent.
- La fenêtre ne peut se reconnecter avant 5 s que si son côté voit la coupure (adresse IP perdue au débranchement,
  Wi-Fi Android) et que le réseau revient en moins de 5 s ; au-delà, le serveur a déjà fermé, pas de « /2 ».

**Distinguer reconnexion et seconde fenêtre avec le protocole actuel : impossible au moment de l'annonce.** À la
reconnexion, Phileas renvoie le même `bonjour` (`client_pytheas.gd` l. 949-951) et la même annonce `ecran` gardée
(l. 1276). `appareil` est propre à l'installation, donc commun aux fenêtres du PC (`ecran_configuration.gd` l. 99).
`bonjour.numero` vaut 1 sans `--numero` (`poste/arguments.gd` l. 13), et ETDEL lance sans lanceur. Deux fenêtres sur
le même écran sont donc identiques champ pour champ. Seule différence côté serveur : la vie de l'ancienne session,
connue avec certitude à son expiration (5 s).

**Correctif A, sans changement de protocole (le plus petit)** : rendre l'écran à la fenêtre « /k » quand la
session qui le tenait tombe. Fichier touché : `pytheas/serveur/reseau.py` seul (≈ 15 lignes), `cabines.py` inchangé.
- `_Session.annonce` garde l'annonce lue (`_ecran`, l. 1546).
- Dans le `finally` de `_servir_client` (l. 662), l'écran `X` libéré passe à la session présente d'identifiant
  `X/k` (k le plus petit), si elle a le même `appareil` non vide et que `X/k` n'a pas de place. On rappelle
  `self.cabines.annoncer(s.annonce, presents, actuel=X)` : la branche `actuel` (l. 234) rend `X`. Puis
  `s.affectation = None`, `cabines.supprimer_ecran("X/k")` (entrée fantôme sans place, numéro libéré), et
  `diffuser_salle()` (envoie la nouvelle affectation) avec `_diffuser_cabines()`.
- Limites :
  - « /2 » visible jusqu'à 5 s : grand numéro 2, mode configuration ;
  - une ancienne session jamais abonnée en UDP ne meurt pas, et rien n'est rendu ;
  - deux fenêtres légitimes sur un écran, la seconde non placée : à la fermeture de la première, la seconde prend
    sa place et son numéro (écart à « le numéro suit la fenêtre », ETDEL 14/11/2026, dans ce seul cas).

**Correctif B, exact et immédiat : un champ de plus (changement de protocole, à décider ailleurs).**
- Le champ : `ecran.reprise` (chaîne, facultatif, `""`), identifiant de la dernière affectation reçue par la fenêtre.
  `derniere_affectation` survit à la reconnexion (`client_pytheas.gd` l. 171, l. 1052).
- Côté serveur, dans `_ecran` : si `reprise` est tenu par une autre session présente du même poste et du même
  `appareil`, celle-ci est coupée (`ecrivain.transport.abort()`) et retirée de `presents`, puis
  `annoncer(..., actuel=reprise)`.
- Une seconde fenêtre neuve n'a pas de `reprise` et prend « /2 ».
- Ajout compatible : un champ inconnu est ignoré (`PROTOCOLE_RESEAU.md`, règle 5). Mais c'est bien un changement de
  protocole.
- Fichiers : `protocole.py` (spécification d'`ECRAN`, l. 1852), `PROTOCOLE_RESEAU.md`, `reseau.py` (≈ 6 lignes), et
  côté Phileas `reseau/protocole.gd` (`ecran()`) et `client_pytheas.gd` (`annoncer_ecran`, 1 argument).

Écarté : couper à l'annonce toute session muette depuis plus de N s du même appareil. Faux positif quand ETDEL lance
plusieurs fenêtres d'un PC ensemble et que l'une gèle quelques secondes au chargement (la vue 3D) : deux fenêtres
échangent leurs écrans. Et le défaut reste pour les coupures de moins de N s.

**Essai qui prouvera** : `test_reconnexion_slash2.py`, assertions retournées.
- A : après l'expiration, la fenêtre a l'identifiant `BASE`, le numéro 1, la place « conning », et l'écran `/2` a
  disparu.
- B : dès la reconnexion, identifiant `BASE`, et l'ancienne session est fermée.
- Le garde-fou (deux fenêtres vivantes → « /2 ») et `tests/serveur/test_instructeur_cabines.py` restent verts.
  `test_fenetre_deplacee_garde_numero_et_place` porte une seconde fenêtre vivante, sans appareil, non abonnée.

## 2. Phase « vers le point N » qui reste affichée après « Vitesse ensuite 0 »

**Reproduction** (fonction pure `pas_cinematique`, 1800 s à dt 0,2 s) : `test_phase_vitesse_nulle.py`, 7 passés.

| Route | Publié | Navire |
|---|---|---|
| vitesse de route 0 (ferry_eflexer_1 du relevé) | `{point 0, route}`, « vers le point 1 » | u = 0 à n = 378 m, avant le point 1 |
| 3 points, 0 au point 2, fin continuer, stopper ou boucler (kvlcc2_1 : 3 points, « vers le point 3 », capture `captures\trafic\24_route_en_direct.png`) | `{point 2, route}`, « vers le point 3 » | u = 0 au point 2 en ligne droite ; avec un virage, au début du virage (n = 1903, 1400, 1094 selon l'angle) |
| 2 points, 0 au dernier, boucler | `{point 1, route}` | u = 0 à mi-segment |
| 2 points, 0 au dernier, stopper | `{point 1, fin}` | arrêté au point : correct |

Les quatre cas bloqués ont la même signature : `phase == "route"` et vitesse du segment
`discrets["route"]["vitesse"] == 0`.

**Cause : ni phase fausse au sens du protocole, ni poste qui lit mal.** Le serveur publie fidèlement son état
(`cinematique.py` `etat_public_route` l. 305-307 : `route`, point visé). Le poste le lit comme défini
(`route_pnj.gd` `texte_phase` l. 212-217, `LIBELLES_PHASE` l. 25). Il manque l'état lui-même : `PHASES_ROUTE`
(`protocole.py` l. 272 ; `PROTOCOLE_RESEAU.md` l. 1666) n'a aucune valeur pour « stoppé sur la route par une vitesse
nulle ». Aucune valeur existante n'est vraie pour ces cas :
- `depart` : avant l'heure de départ ;
- `attente` : à un point, pour une durée ;
- `fin` : route finie.

**Correctif à la racine : une valeur de phase nouvelle (changement de protocole, non compatible).**
- La valeur : `arret` (« arrêt avant le point %d »), posée à la publication seulement :
  `etat_public_route` publie `arret` quand `phase == route` et `vitesse == 0`.
- Ni `pas_cinematique` ni `discrets` ne changent : rejeu au bit près inchangé (§ 4.8). Un seul appelant :
  `publication.py` l. 507.
- Non compatible : un Phileas antérieur refuse une phase inconnue (`reseau/protocole.gd` l. 3607 ; exemple
  `etat_route_phase_inconnue`), donc tout l'état. Pytheas et Phileas doivent partir ensemble.
- Fichiers (≈ 6 lignes et la doc) : `cinematique.py` (l. 128, 305-307), `protocole.py` (l. 272), `PROTOCOLE_RESEAU.md`
  (l. 1666, 1952, historique), `Phileas/reseau/protocole.gd` (l. 279), `instructeur/pnj/route_pnj.gd` (l. 25).

**Sans changement de protocole** : seul le poste peut le faire, d'après la vitesse publiée (vérité, poste
instructeur). Dans `texte_phase`, `route` et u = 0 donnent « stoppé avant le point N ». Fichiers :
`route_pnj.gd` (`texte_phase`, un paramètre) et `panneau_pnj.gd` l. 557 (passer `etat_navire.u`), ≈ 4 lignes.
Limites :
- un « stoppé » fugitif au départ d'un navire à l'arrêt (une publication) ;
- un navire figé (échouage) à u = 0 dit aussi « stoppé », ce qui est vrai ;
- la cause (vitesse ordonnée nulle) n'est pas dite.

**Essai qui prouvera** :
- correctif protocole : `test_phase_vitesse_nulle.py`, dont les assertions `phase == "route"` des quatre cas bloqués
  deviennent `"arret"`, `stopper` et `continuer` étant inchangés ; puis `tests/serveur` et l'exemple de protocole
  nouveau ;
- correctif poste : essai réel au poste instructeur, liste du trafic, kvlcc2_1 à « Vitesse ensuite 0 » au point 2.

**Constat à part (non demandé)** : « Vitesse ensuite 0 » au **dernier** point avec la fin par défaut « continuer »
est ignoré. Le navire passe le point à 5 nd et continue (`{point 1, fin}`, u = 2,57 m/s, n = 4630 m) :
`cinematique.py` l. 562-565 finit la route sans `_passer`, donc sans la vitesse du point. Comportement à trancher
par ETDEL : « Garder cap et vitesse » ou « nouvelle vitesse à partir de ce point » (infobulle de `editeur_route.gd`
l. 163).

## Références
Documents utilisés :
- `D:\CLAUDE_CODE\_SIMU\CLAUDE.md` ; `docs\50_postes.md` (§ 10.2 Trafic, « À faire » 0.31.0) ;
- `pytheas\commun\PROTOCOLE_RESEAU.md` (règle 5, `etat.navires[].route`, `PHASES_ROUTE`, abonnement UDP) ;
- `pytheas\serveur\cabines.py`, `pytheas\serveur\reseau.py`, `pytheas\commun\protocole.py`,
  `pytheas\serveur\trafic\cinematique.py`, `tests\serveur\conftest.py`, `tests\serveur\test_instructeur_cabines.py` ;
- Phileas : `reseau\client_pytheas.gd`, `poste\ecran_configuration.gd`, `poste\arguments.gd`, `reseau\protocole.gd`,
  `instructeur\pnj\route_pnj.gd`, `instructeur\pnj\panneau_pnj.gd`, `instructeur\pnj\editeur_route.gd` ;
- `.claude\taches\journal\trafic_verification.md` (point 10), `captures\trafic\24_route_en_direct.png`.

Documents utiles : `docs\00_cadre.md` (§ 4.4 protocole, § 4.8 déterminisme) ; `pytheas\serveur\publication.py`
(l. 507).
