<!-- ETDEL © 2026 — rapport : reconnexion des postes au serveur (séance d'essai du 14/12/2026), diagnostic et correction -->
# Reconnexion des postes : diagnostic et correction

Chantier `reconnexion` (branche `chantier/reconnexion`, depuis `main` 88677af). Retours d'ETDEL du 16/12/2026 : le Fairphone jamais reconnecté après la première fois ; ECDIS, radar et instruments à fermer et rouvrir après l'arrêt puis la relance d'un exercice.

## 1. Diagnostic (écrit avant la correction ; lignes de `main` 88677af)

**Le serveur n'a refusé aucun poste le 14/12** : aucune ligne « refusée » ; sessions numérotées jusqu'à 45 (le début, avant 17:00, et les intervalles entre deux exercices ne sont dans aucun journal). Aucune session n'est tombée à un arrêt ni à une relance d'exercice. Les postes étaient connectés, mais ne montraient plus rien, pour quatre raisons différentes.

| | Ce qui se passe | Cause | Vu au journal | Reproduit |
|---|---|---|---|---|
| A | Téléphone devenu « écran de cabine » pour toujours : grand numéro, « non attribué » | Bouton « Écran de cabine » de l'accueil, choix gardé (`Phileas/poste/accueil.gd:358`), repris à chaque lancement sans accueil (`Phileas/poste/poste.gd:525`), sans aucun moyen d'en sortir (`Phileas/poste/ecran_configuration.gd`). Pendant l'exercice l'instructeur ne peut pas le placer (`Pytheas/pytheas/serveur/reseau.py:1609`) | 17:18:50 à 18:28 : sept ouvertures du Fairphone en `fenêtre ecran`, aucune « conduit » ; avant, `fenêtre conning` et « conduit » deux fois | oui, avec le choix gardé |
| B | Après un changement de disposition de la cabine, ECDIS, radar et instruments passent au grand numéro et ne reçoivent plus rien de tout l'exercice suivant | Toute action de disposition prend en main les fenêtres libres de la cabine (`reseau.py:1667`) ; leur écran est en mode configuration, elles perdent rôle et navire (`reseau.py:1552`) ; une fois l'exercice lancé, la bascule en simulation est refusée (`reseau.py:1609`) | « disposer » avant les relances de 17:13, 17:14 et 17:18, suivies de la réouverture de tous les postes ; aucun avant celle de 17:05, où tous ont continué ; aucun « basculer » de la journée | oui |
| C | Après une coupure du réseau ou une veille de plus de 5 s, le poste se croit connecté et n'essaie plus rien | Le serveur coupe la session muette (`reseau.py:2006`) ; si cette fermeture se perd avec le Wi-Fi, le poste ne la voit jamais : `client_pytheas.gd:960` n'a aucun contrôle de vie, et un poste au repos n'écrit jamais en TCP | Fairphone expiré à 18:17:09 et 18:21:58, revenu 2 min et 6 min plus tard, probablement rouvert ; le PC .106, lui, est revenu seul (18:00, 19:05) | oui |
| D | Après la relance, l'ECDIS n'a plus ni position ni vitesse | Règle écrite du § 6.5, pas une panne : tous les afficheurs repartent éteints, et un GP-170, DS-80, FE-700 ou FA-170 présent et éteint coupe son instrument pour toute la cabine (`Pytheas/pytheas/serveur/flux.py:343`) | Le portable .159 portait ces quatre appareils ; GP-170 rallumé à 18:59:39 puis 19:28:27, après la réouverture de l'ECDIS et de la tablette (18:58, 19:28) | oui : ECDIS sans position jusqu'au rallumage du GP-170 |

**Chemins de connexion.** ECDIS, radar, instruments et vues ont le même client (`Phileas/reseau/client_pytheas.gd`). Seule la vidéo du radar a sa voie à part (UDP 47302) ; elle suit l'exercice et a repris à chaque relance jouée.

**Ce qui marchait déjà** (rejoué sur `essai` et sur `manche`) : arrêt puis relance simples ; relance après échouage et trafic ajouté en direct ; serveur arrêté ou tué puis relancé, même navire.

**Trois autres défauts trouvés en chemin**
- E. Serveur relancé avec un navire d'un autre nom dans la même cabine : le poste revient mais attend l'ancien navire sans fin (`poste.gd:1689`). Reproduit.
- F. Téléphone tourné : 2484 × 1116 au lieu de 1116 × 2484 en fait un autre écran (écran 7 au lieu de 3 à 17:18:50), donc sans sa place (`Pytheas/pytheas/serveur/cabines.py:238`).
- G. Réseau coupé pendant le premier transfert des cartes vers un poste distant : les cartes manquantes ne sont jamais redemandées (`client_pytheas.gd:1156`). Reproduit : 7 cartes sur 44, sans fin.

**Non établi.** Les actions entre deux exercices ne sont dans aucun journal du serveur : le contenu des « disposer » d'ETDEL vient du seul journal du poste instructeur, sans la liste des écrans placés. Pour D, rien ne prouve que c'est bien l'absence de position qui a fait rouvrir l'ECDIS ; les heures concordent.

### Fenêtres fermées puis rouvertes en plein exercice (complément d'ETDEL du 16/12)
Source : `serveur.log` des 7 sessions. Les journaux Godot des postes du 14/12 sont perdus ou sur les autres appareils : ce que montrait chaque écran est déduit. Simulation en marche, sauf mention.

| Heure | Machine, rôle | Juste avant, côté serveur | Ce qui avait vidé ou figé la fenêtre |
|---|---|---|---|
| 17:01:56, 17:02:01 (pause) | .159 radar, .216 ECDIS | rien | rien : deux connexions à 20 ms du même programme (« Se connecter » touché deux fois, probablement) |
| 17:16:12 à 17:17:42 (pause dès 17:16:20) | PC .250, écrans 1 et 6, cinq ouvertures | dispositions changées avant le lancement | écran d'attente, sans place ou en configuration (B) ; place de la vue prise par Instruments (traité par `onglets`) |
| 17:20:11 à 17:21:33 | Fairphone, écran de cabine | rien | écran d'attente (A) |
| 17:59:59 | .159 radar, remplacé par Instruments | radar sain : 0 instantané jeté, 0 erreur d'envoi | pas une panne visible : changement d'usage |
| 18:00:06 | .106 conning | abonnement expiré | perte du réseau ; revenu seul en 7 s |
| 18:00:25 | .159 Instruments | rien | rouvert pour cocher d'autres onglets (clinomètre seul, puis tous) |
| 18:17:09, 18:19:37, 18:21:58, 18:28:02 | Fairphone, écran de cabine | deux expirations | veille ou Wi-Fi perdu (C), puis toujours l'écran d'attente (A) ; jamais revenu après 18:28:02 |
| 18:53:11 | .159 radar, ouvert 57 s, non rouvert | 155 instantanés jetés, file pleine, pendant les 18 s de construction de sa grille | image tardive au plus ; cause de la fermeture non établie |
| 18:58:02, 18:58:17 | .216 ECDIS, .110 tablette | exercice relancé depuis 1 min 50, GP-170 du portable éteint | plus de position, ni loch, ni sondeur, ni AIS (D) ; rallumé à 18:59:39 |
| 19:05:52 | .106 conning | abonnement expiré | perte du réseau ; revenu seul en 6 s |
| 19:28:00, 19:28:07 | .216 ECDIS, .110 tablette | exercice relancé depuis 2 à 9 s | idem (D) ; GP-170 rallumé à 19:28:27 |
| 19:35:14 | .106 conning | abonnement expiré | perte du réseau, **jamais revenu** : conforme au défaut C, ou PC éteint |

**Le retard à ×5 (19:37 à 19:46, 735 s) n'a coûté aucune fenêtre** : ECDIS, tablette, portable et vue sont restés connectés, et la tablette commandait le pilote pendant ce temps. Rejoué sur `manche` à ×5 puis ×10 (tenu ×4 à ×5, retard 160 s) : états et mesures sans trou sur ECDIS, conning et radar.

**Le gel du serveur au chargement de `manche`** (19 s ici) n'est pas pris pour une coupure : les postes attendent 25 s. Au-delà ils rouvrent leur session : serveur suspendu 40 s en plein exercice, ECDIS et conning revenus en 1 s environ après son retour.

## 2. Correction
| Cause | Correction | Fichiers |
|---|---|---|
| A | Bouton « Changer de rôle » sous le grand numéro : choix gardé oublié, retour à l'accueil | `ecran_configuration.gd`, `poste.gd` (`_quitter_ecran_de_cabine`) |
| B | **Règle d'ETDEL du 16/12/2026.** Arrêt : les écrans placés passent en attente. Lancement : ils reprennent tous la configuration de l'instructeur, fenêtre libre placée comprise si les rôles de la place sont de son application | `reseau.py` (`_direction`, `_reprendre_places`) ; bascule au lancement reprise à l'identique de `onglets` |
| B | Entre les deux, dessiner la cabine ne retire plus rôle et navire à une fenêtre libre embarquée | `reseau.py` (`_configurateur`) |
| C | Serveur muet depuis 5 s : le poste lui renvoie son annonce d'écran ; connexion morte, ou 20 s sans réponse : nouvelle session. Le serveur accuse une annonce identique sans rien journaliser ni diffuser | `client_pytheas.gd`, `reseau.py` (`_ecran`) |
| D | **Décision d'ETDEL du 16/12/2026 (« oui on garde allumé »)** : appareils laissés à l'arrêt, par cabine, rendus au lancement suivant ; éteints au premier lancement et après une relance du serveur | `salle.py` (`_garder_appareils`, `_rallumer_appareils`), `reseau.py`, `poste.gd`, `appareil.gd` (RD-50) |
| E | Le poste suit le navire qu'a maintenant sa cabine | `poste.gd` (`navire_automatique`) |
| F | Fait par la session `onglets` ; mon doublon est retiré | |
| G | Fichiers attendus redemandés à la nouvelle session | `client_pytheas.gd` (`_verifier_session`) |

**Protocole** : aucun message ni champ nouveau ; l'emploi répété de `ecran` et la règle de `libre` sont décrits dans `PROTOCOLE_RESEAU.md`.

**Consigne** écrite et datée au § 11.11 de `docs/50_postes.md`.

**Conséquence à connaître :** avant, un écran passé en simulation gardait son rôle, vide, à l'arrêt ; il montre maintenant son écran d'attente. La commande (barre, machines) et les sources choisies à l'ECDIS repartent donc à neuf à chaque rechargement.

### Lignes touchées dans les fichiers partagés (numéros de la branche)
Après la fusion de `main` (5051bb3) :
- `Phileas/reseau/client_pytheas.gd` : 117-121 (constantes), 231-232 et 236 (variables), 967 (`_commencer_presentation`), 983 (réception TCP), 1002-1020 (`_noter_reception`, `_surveiller_silence`), 1166 (demandes d'un autre paquet oubliées), 1365-1369 (`_verifier_session`), 1411 (réception UDP).
- `Pytheas/pytheas/serveur/reseau.py` : 204 et 218-219 (imports), 318 (`_Session.annonce`), 1563-1578 (`_reprendre_places`), 1586-1588 et 1614 (`_ecran`, contrôle de vie), 1679-1681 (cabine renommée), 1692-1693 (`_configurateur`), 1797 (arrêt), 1844-1845 (lancement). Identiques à `onglets` : 1608-1609 et 1789-1791.
- `Pytheas/pytheas/serveur/cabines.py` : 126-128 (`application_des_roles`), identiques à `onglets`.

## 3. Preuves
| Contrôle | Avant | Après |
|---|---|---|
| Réseau coupé 12 s (relais qui avale tout, fermetures comprises) | « connecté » sans états jusqu'à la fin de l'essai, 30 s après le retour du réseau | revenu en 3 s au plus, même navire, même rôle, même numéro d'écran |
| **Scénario d'ETDEL** : cabine avec Instruments, ECDIS, radar et un téléphone ; lancé, arrêté, rechargé, puis autre navire. Deux fenêtres Vue à part | grand numéro pendant tout l'exercice suivant | écran d'attente à l'arrêt ; rôle, navire et données repris seuls à chaque lancement, image radar comprise |
| Téléphone privé de réseau pendant l'attente, réseau rendu après le rechargement | | reprend seul le rôle configuré |
| Serveur suspendu 40 s en plein exercice | | revenus seuls |
| Serveur tué, relancé avec un autre navire dans la cabine | attente sans fin | nouveau navire suivi |
| Cartes coupées en plein transfert | 7 sur 44 | 44 sur 44 |
| Écran de cabine gardé, bouton, relance | sans issue | accueil, embarqué en conning, relance à l'accueil |
| Rejeu d'une session avec un poste coupé puis revenu (GP-170 et DS-80 à bord) | | identique au bit près |

- `tests/serveur` : 197 passés, 0 sauté, 0 xfail (`test_reconnexion.py`, 3 tests neufs, dont la règle d'arrêt et de rechargement).
- `Phileas/outils/verifier_reconnexion.gd` (neuf) : conforme ; `verifier_protocole` (211 trames, 249 invalides), `verifier_cabines_instructeur`, `verifier_configurateur_roles` : passés.
- Les autres dossiers de tests n'ont pas été rejoués : aucun de leurs fichiers n'est touché.

## 4. Propre à Android, et non vérifié
- Aucun APK construit ni essayé. L'application suspendue n'exécute rien : le contrôle repart au retour au premier plan, donc environ 5 à 10 s avant le retour des données, le temps que le Wi-Fi soit là.
- Changement de réseau (autre adresse du téléphone) : même chemin, non essayé.
- La commande (barre, machines) est rendue à la coupure (§ 11.12) : à reprendre à la main.
- Application tuée puis rouverte moins de 5 s après une perte de réseau : écran « /2 », limite connue du § 11.11, inchangée. Une fenêtre libre garde son rôle et son navire.
- Les exécutables compilés n'ont pas été essayés.

**À essayer par ETDEL, après reconstruction (APK comprise) :**
1. Fairphone embarqué : éteindre l'écran 30 s, rallumer ; puis couper et remettre le Wi-Fi. Les données doivent revenir seules.
2. S'il affiche encore un grand numéro : « Changer de rôle », puis embarquer.
3. Arrêter : les grands numéros apparaissent. Relancer, sans rien fermer : chaque fenêtre reprend sa configuration. Le GP-170, allumé avant l'arrêt, l'est encore : position à l'ECDIS sans rien toucher.

## 5. Appareils gardés allumés (ETDEL, 16/12/2026 ; question 25 close, règle aux § 6.5 et § 11.11)
- Gardé par cabine : un autre exercice ou un autre navire dans la même cabine retrouve les appareils tels que laissés ; une cabine renommée les garde.
- Fenêtre libre qui prend sa place au rechargement : ses appareils changent de nom (PC et rang, puis écran) ; le serveur et le poste suivent.
- RD-50 (interrupteur local) : tient tant que sa fenêtre reste ouverte, même si le serveur est relancé. Radar : sa fenêtre renvoie déjà son émission.
- Passé sans port : salle pilotée directement (allumé, arrêté, relancé, puis autre navire), trois sessions rejouées identiques au bit près ; RD-50 et chargement du poste sous Godot. Puis, ports libres (16/12/2026, 17 h 35) : `tests/serveur` 215 passés, 0 sauté, 0 xfail ; `verifier_reconnexion` conforme ; trois vrais postes (Instruments, ECDIS, radar), GP-170 allumé par sa touche, deux arrêts et rechargements : ECDIS avec position et radar avec image à chaque fois, rien touché.
- Limite : un GP-170 laissé allumé sur un écran retiré ensuite de la cabine compte encore comme allumé, comme aujourd'hui pendant un exercice.

**Vu en passant, non corrigé** : un serveur tué net (pas arrêté) laisse tourner le processus de chaque radar en émission ; quatre orphelins trouvés après mes essais, arrêtés.

## Fusion de `main` (5051bb3) dans la branche, 16/12/2026
- Conflits : `CHANGELOG.md` (les deux entrées gardées) et `docs/50_postes.md` (questions 21 à 24 de `main` ; la mienne passe de 23 à 25).
- `reseau.py` : aucun recouvrement. Lecture de la préparation hors de la boucle réseau : le contrôle de vie des postes est servi pendant le chargement.
- `client_pytheas.gd` : les cartes S-57 sont maintenant lues toutes à la fois ; absentes du poste, elles pouvaient être demandées avant la fin de la présentation, puis une seconde fois par `_verifier_session`. Corrigé : seuls les fichiers demandés à une session précédente sont redemandés (`_premier_id`), cas ajouté à `verifier_reconnexion.gd`.
- Passé sans ouvrir de port : ce cas, `verifier_protocole`, `verifier_cabines_instructeur`, `verifier_configurateur_roles`. `tests/serveur`, `verifier_reconnexion` entier et les trois fenêtres rejoués ensuite sur l'arbre fusionné (§ 5) ; les autres preuves du § 3 datent d'avant la fusion.

## État pour une reprise
Tout est commité sur `chantier/reconnexion`, rien ne tourne. `main` (5051bb3) y est fusionné. Reste à l'orchestrateur : fusion dans `main` et reconstruction.
- Avant cette fusion, essais à blanc : `onglets` sans conflit, `ciel_etoiles` : `CHANGELOG.md`.
- **Avec `onglets`, une assertion à changer** : `tests/serveur/test_ecrans_cales.py:64` attend « simulation » après l'arrêt ; c'est maintenant « configuration ». Essayé sur l'arbre fusionné : 32 passés, celle-là seule échoue.
- Bancs de reproduction (serveur réel, postes Godot sans écran, relais qui coupe le réseau) laissés au dossier temporaire de la session, non versionnés.

## Références
Documents utilisés :
- `docs/50_postes.md` § 11.10, 11.11, 11.12 ; `docs/20_instruments.md` § 6.5 ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` ; `Pytheas/installation/NOTICE_ANDROID.md`.
- Sessions `2026-12-14_*_preparation` du dossier d'essai ; journal du poste instructeur du même jour.
- Rapport `essai_14_12_instructeur.md` (chantier `instructeur_essai`).

Documents utiles :
- `cabine_slash2_point_n_etude.md` (reprise d'un écran, 27/11/2026).
- RFC 9293, *Transmission Control Protocol*, § 3.5.1 : connexions à moitié ouvertes.
