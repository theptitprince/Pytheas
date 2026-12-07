# Taille du message TCP « navires » avec du trafic (agent principal : protocole)

## Constat (mesure du 15/11/2026, main 373ea57, sans le chantier radar)
Limite : `TAILLE_MAX_LIGNE` = 65 536 octets par ligne TCP, des deux côtés (`pytheas/commun/protocole.py:59`, `Phileas/reseau/protocole.gd:94`, lecture des lignes aux deux bouts).

Description d'un navire (`description_navire`) : de 3 059 o (chalutier 20 m) à 4 602 o (E-Flexer) ; 16 modèles jouables (kvlcc2_l7 et ferry_hiroshima_maquette, sans transmetteur, n'ont pas été mesurés seuls).
Poste le plus lourd (E-Flexer) : feux 1 709 o (37 %), apparence 935, transmetteur 471, passerelle 296, commandes 245, hélices 197, propulseurs 155.

| Navires | 16 modèles en rotation | tous E-Flexer | tous chalutier 20 m |
|---|---|---|---|
| 1 | 3 402 o | 4 636 o | 3 093 o |
| 10 | 36 749 | 46 081 | 30 651 |
| 16 | 56 602 | 73 711 | 49 023 |
| 20 | 70 717 | 92 131 | 61 271 |
| 30 | 106 225 | 138 181 | 91 891 |
| 50 | 176 719 | 230 281 | 153 131 |
| **Maximum aujourd'hui** | **18** | **14** | **21** |

Le chantier radar ajoute environ 120 o par navire : maximum 17 en rotation, 13 en E-Flexer.

## Ce qui se passe au-delà
- Serveur lancé sur un scénario trop chargé (essayé : 20 navires, zone essai, 71 830 o) : il ne démarre pas, « serveur réseau impossible à ouvrir (…) : ligne de 71830 octets (maximum 65536) ».
- Préparation au poste instructeur (navire ajouté au-delà) : lu dans le code, non lancé : la salle prend la nouvelle préparation, puis `ServeurReseau.installer` lève l'erreur ; le poste reçoit une erreur alors que la préparation a changé, et les postes gardent l'ancienne description.
- Lancement : même erreur après l'ouverture de la session et la création de la boucle, avant son départ : lancement à moitié fait.
- Ajout en direct (exercice en cours) : le navire entre au monde (`ajouter_pnj`) avant le codage de `navires` ; erreur au poste, navire présent dans les états UDP mais sans description chez les postes.
- Phileas : une ligne de plus de 65 536 o est refusée à la lecture (connexion en erreur) ; sans objet tant que le serveur refuse d'envoyer.

Trafic réaliste de la Manche (Pas de Calais, approches du Havre) : plusieurs dizaines de navires à portée radar : **la limite est atteinte**.

## Corrections possibles (à trancher par ETDEL)
A. **Limite relevée à 1 Mio** (1 048 576 o) des deux côtés. Deux constantes, la spécification du protocole ; environ 220 E-Flexer ou 300 navires mêlés. Conséquences : Pytheas et Phileas à mettre à jour ensemble (déjà le cas pour toute évolution du protocole) ; la description entière repart à chaque poste à chaque changement du trafic (230 ko pour 50 navires : rien sur le réseau local ; temps de lecture sur la tablette Android non mesuré) ; un client mal formé peut faire tamponner 1 Mio au serveur par connexion (réseau local, sans conséquence). Le message `zone`, allégé à 60 000 o à cause de la même limite, pourrait ensuite partir complet (hors de cette tâche).
B. **`navires` découpé en parties** (partie, parties), comme les états UDP depuis la 0.18.0 : aucune limite de nombre, mais réassemblage TCP à écrire dans Phileas et dans le poste instructeur.
C. **Description partagée par modèle** (modèles décrits une fois, navires réduits à nom, modèle, livrée) : divise par le nombre de répétitions, mais reste borné par le nombre de modèles différents (16 modèles ≈ 56 ko aujourd'hui) : insuffisant seul quand la bibliothèque grandira.

**Proposition de l'agent principal : A**, le plus petit changement qui règle le cas réel ; B ou C plus tard si la mesure sur tablette le demande.

**Décision d'ETDEL (15/11/2026) : A.** « 50 navires est un grand maximum », chiffre indicatif, pas une règle : aucun plafond de nombre. La feuille de route (`docs/20_instruments.md`, J21) cite un scénario ARPA de 60 navires (246 ko mesurés en mêlant E-Flexer et autres) : `TAILLE_MAX_LIGNE` = 524 288 o (512 Kio), une centaine d'E-Flexer ; contrôle `Pytheas/tests/navires/test_message_navires.py` : 60 navires du modèle le plus lourd, radar compris, tiennent dans une ligne.

## Si A est retenu
- Chantier `protocole_navires` (`nouveau_chantier.bat`), branche `chantier/protocole_navires`.
- Fichiers : `pytheas/commun/protocole.py` (constante et son commentaire), `Phileas/reseau/protocole.gd` (même constante), la spécification du protocole et la question ouverte dans `docs/`, `CHANGELOG.md`.
- Vérifications : scénario de 30 puis 50 navires en zone essai, serveur lancé 10 s ; cabine Phileas (`--role conning`) et poste instructeur connectés : `navires` reçu entier ; ajout en direct d'un navire au-delà de 65 536 o ; banc d'essais inchangé.
- Pour ETDEL : rien ne change à l'usage, sinon que les scénarios de trafic chargés se lancent.
- Hors tâche, à noter en question ouverte : l'état à moitié changé quand un message ne se code pas (préparation, lancement, ajout en direct) reste possible pour toute autre cause ; à rendre atomique plus tard.

## Références
Documents utilisés : `pytheas/commun/protocole.py`, `pytheas/serveur/commandes.py` (`description_navire`, `message_navires`), `pytheas/serveur/reseau.py` (`ServeurReseau.__init__`, `installer`, trafic en direct), `pytheas/serveur/salle.py`, `Phileas/reseau/protocole.gd`, `Phileas/reseau/client_pytheas.gd`.
Documents utiles : `docs/00_cadre.md` (§ 4, protocole et déterminisme), `docs/90_organisation.md` (§ 14.6, étapes validées).
