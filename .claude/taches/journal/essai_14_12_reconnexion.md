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

## 2. Correction
| Cause | Correction | Fichiers |
|---|---|---|
| A | Bouton « Changer de rôle » sous le grand numéro : choix gardé oublié, retour à l'accueil | `ecran_configuration.gd`, `poste.gd` (`_quitter_ecran_de_cabine`) |
| B | Dessiner la cabine ne prend plus en main une fenêtre libre qui a déjà un navire ; la bascule la prend toujours | `reseau.py` (`_configurateur`) |
| C | Serveur muet depuis 5 s : le poste lui renvoie son annonce d'écran ; connexion morte, ou 20 s sans réponse : nouvelle session. Le serveur accuse une annonce identique sans rien journaliser ni diffuser | `client_pytheas.gd`, `reseau.py` (`_ecran`) |
| D | Rien : règle d'ETDEL, question 23 du document 50 | |
| E | Le poste suit le navire qu'a maintenant sa cabine | `poste.gd` (`navire_automatique`) |
| F | Même appareil, largeur et hauteur échangées : même écran | `cabines.py` (`annoncer`) |
| G | Fichiers attendus redemandés à la nouvelle session | `client_pytheas.gd` (`_verifier_session`) |

**Protocole** : aucun message ni champ nouveau ; l'emploi répété de `ecran` et la règle de `libre` sont décrits dans `PROTOCOLE_RESEAU.md`.

**B change une règle écrite du § 11.11** (« pilotées si l'instructeur les bascule ou les place ») : à valider par ETDEL.

### Lignes touchées dans les fichiers partagés (numéros de la branche)
- `Phileas/reseau/client_pytheas.gd` : ajouts seuls, 117-121 (constantes), 230-231 (variables), 975 (réception TCP), 994-1011 (`_noter_reception`, `_surveiller_silence`), 1158 (demandes d'un autre paquet oubliées), 1318-1321 (`_verifier_session`), 1363 (réception UDP).
- `Pytheas/pytheas/serveur/reseau.py` : 317 (`_Session.annonce`), 1570-1572 et 1596 (`_ecran`), 1671-1672 (`_configurateur`). Rien dans `_direction`.

## 3. Preuves
| Contrôle | Avant | Après |
|---|---|---|
| Réseau coupé 12 s (relais qui avale tout, fermetures comprises) | « connecté » sans états jusqu'à la fin de l'essai, 30 s après le retour du réseau | revenu en 3 s au plus, même navire, même rôle, même numéro d'écran |
| Disposition changée entre deux exercices, `manche`, ECDIS, radar, conning | grand numéro, aucun état | tous trois suivent l'exercice suivant |
| Serveur tué, relancé avec un autre navire dans la cabine | attente sans fin | nouveau navire suivi |
| Cartes coupées en plein transfert | 7 sur 44 | 44 sur 44 |
| Écran de cabine gardé, bouton, relance | sans issue | accueil, embarqué en conning, relance à l'accueil |
| Rejeu d'une session avec un poste coupé puis revenu (GP-170 et DS-80 à bord) | | identique au bit près |

- `tests/serveur` : 198 passés, 0 sauté, 0 xfail, dont 4 neufs (`test_reconnexion.py`).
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
3. Arrêter, modifier la cabine, relancer, sans fermer aucun poste. Puis rallumer d'abord le GP-170.

## 5. Questions ouvertes (document 50)
- 23 : garder les afficheurs allumés d'un exercice au suivant ? Défaut : éteints, règle actuelle.
- 24 : écran de cabine resté en configuration au lancement. Défaut : rien de changé.

**Vu en passant, non corrigé** : un serveur tué net (pas arrêté) laisse tourner le processus de chaque radar en émission ; quatre orphelins trouvés après mes essais, arrêtés.

## État pour une reprise
Tout est commité sur `chantier/reconnexion`, rien ne tourne. Reste à l'orchestrateur : fusion et reconstruction.
- Recouvrements à prévoir : `client_pytheas.gd` avec `instructeur_essai` (`_preparer_paquet` et voisines) ; `docs/50_postes.md` avec `onglets` et `retrait_decoupage` ; `CHANGELOG.md` avec `contacts`.
- Bancs de reproduction (serveur réel, postes Godot sans écran, relais qui coupe le réseau) laissés au dossier temporaire de la session, non versionnés.

## Références
Documents utilisés :
- `docs/50_postes.md` § 11.10, 11.11, 11.12 ; `docs/20_instruments.md` § 6.5 ; `Pytheas/pytheas/commun/PROTOCOLE_RESEAU.md` ; `Pytheas/installation/NOTICE_ANDROID.md`.
- Sessions `2026-12-14_*_preparation` du dossier d'essai ; journal du poste instructeur du même jour.
- Rapport `essai_14_12_instructeur.md` (chantier `instructeur_essai`).

Documents utiles :
- `cabine_slash2_point_n_etude.md` (reprise d'un écran, 27/11/2026).
- RFC 9293, *Transmission Control Protocol*, § 3.5.1 : connexions à moitié ouvertes.
